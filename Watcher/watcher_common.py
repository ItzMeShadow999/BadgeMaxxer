"""
watcher_common.py

Shared pieces for the stream watcher: dependency check, constants, the redacted
debug log, token storage, small async helpers and the gateway client properties.

Part of the Watcher package (stream_watcher.py, watcher_voice.py, watcher_common.py).
Keep the three files in the same folder.
"""

import asyncio
import atexit
import base64
import json
import os
import platform
import shutil
import sys
import textwrap
import threading
import time
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    # check certificates through the OS like a browser, so roots Windows has not downloaded yet still work
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lib"))
try:
    import secret_store
except ImportError:
    sys.exit("lib/secret_store.py is missing next to BadgeMaxxer.py (one folder up). Re-run the installer to get all files.")

missing = []
try:
    import websockets
except ImportError:
    missing.append("websockets")
try:
    import davey
    if not hasattr(davey.DaveSession, "prepare_transition"):
        missing.append('"davey>=0.2.0"')
except ImportError:
    missing.append("davey")
if missing:
    pip = "py -3 -m pip" if os.name == "nt" else f'"{sys.executable}" -m pip'
    print(f"Missing dependency. Run: {pip} install " + " ".join(missing))
    try:
        input("Press Enter to exit...")
    except EOFError:
        pass
    sys.exit(1)

GATEWAY_URL = "wss://gateway.discord.gg/?v=9&encoding=json"
ORIGIN = "https://discord.com"
LOCATE_WAIT_SECONDS = 15
STEP_TIMEOUT = 15
STREAM_JOIN_DELAY = 5
TEARDOWN_PAUSE = 1.5
STABLE_SECONDS = 60
GATEWAY_OFFLINE_LIMIT = 20 * 60
DEFAULT_MAX_ATTEMPTS = 8
MAX_SESSION_SECONDS = 9.5 * 3600

CAPABILITIES = 16381
PROPERTIES_URL = "https://cordapi.dolfi.es/api/v2/properties/windows"
FALLBACK_BUILD_NUMBER = 594031
CLIENT_PROPERTIES = {
    "os": "Windows",
    "browser": "Chrome",
    "device": "",
    "system_locale": "en-US",
    "browser_user_agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "browser_version": "124.0.0.0",
    "os_version": "10",
    "referrer": "",
    "referring_domain": "",
    "release_channel": "stable",
    "client_build_number": FALLBACK_BUILD_NUMBER,
    "client_event_source": None,
}

GATEWAY_CLOSE_CODES = {
    4004: "authentication failed (bad or expired token)",
    4003: "not authenticated",
    4002: "payload not understood",
    4005: "already authenticated",
    4007: "invalid sequence",
    4008: "rate limited",
    4009: "session timed out",
    4010: "invalid shard",
    4011: "sharding required",
    4012: "invalid API version",
    4013: "invalid intents",
    4014: "disallowed intents",
}
FATAL_GATEWAY_CODES = {4004, 4010, 4011, 4012, 4013, 4014}

VOICE_CLOSE_CODES = {
    4001: "unknown opcode",
    4002: "failed to decode payload",
    4003: "not authenticated",
    4004: "authentication failed",
    4005: "already authenticated",
    4006: "session no longer valid",
    4009: "session timeout",
    4011: "server not found",
    4012: "unknown protocol",
    4014: "disconnected",
    4015: "voice server crashed",
    4016: "unknown encryption mode",
    4017: "end-to-end encryption (DAVE) required",
    4020: "bad request",
    4021: "rate limited",
    4022: "call terminated",
}

MODES = ("aead_xchacha20_poly1305_rtpsize", "aead_aes256_gcm_rtpsize")
SECRET_KEYS = {"token", "secret_key"}
LOGGED_EVENTS = {"RESUMED", "VOICE_STATE_UPDATE", "VOICE_SERVER_UPDATE", "STREAM_CREATE", "STREAM_SERVER_UPDATE", "STREAM_DELETE"}


class DebugLog:
    """Writes a redacted trace to a file. Secrets never reach the file."""

    def __init__(self):
        self.fh = None
        self.path = None
        self.secrets = set()

    def open(self, path):
        self.path = os.path.abspath(path)
        try:
            fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            self.fh = os.fdopen(fd, "w", encoding="utf-8")
            if os.name != "nt":
                os.fchmod(fd, 0o600)
        except OSError:
            self.fh = None
        self.write("env", f"python {platform.python_version()} on {platform.platform()}, "
                          f"websockets {getattr(websockets, '__version__', '?')}, "
                          f"davey {getattr(davey, '__version__', '?')}")

    def add_secret(self, value):
        if value and len(str(value)) > 6:
            self.secrets.add(str(value))

    def clean_text(self, text):
        for secret in self.secrets:
            text = text.replace(secret, "<redacted>")
        return text

    def redact(self, obj):
        if isinstance(obj, dict):
            out = {}
            for key, value in obj.items():
                if key in SECRET_KEYS:
                    self.add_secret(value if isinstance(value, str) else None)
                    out[key] = "<redacted>"
                else:
                    out[key] = self.redact(value)
            return out
        if isinstance(obj, list):
            return [self.redact(v) for v in obj]
        return obj

    def write(self, kind, text):
        if not self.fh:
            return
        try:
            self.fh.write(f"{time.strftime('%H:%M:%S')} {kind:<8} {self.clean_text(text)}\n")
            self.fh.flush()
        except (OSError, ValueError):
            pass

    def frame(self, kind, direction, obj):
        try:
            text = json.dumps(self.redact(obj), separators=(",", ":"))
        except (TypeError, ValueError):
            text = repr(obj)
        if len(text) > 1500:
            text = text[:1500] + "...(cut)"
        self.write(kind, f"{direction} {text}")


DBG = DebugLog()


def _colors_on():
    if os.environ.get("NO_COLOR") or not getattr(sys.stdout, "isatty", lambda: False)():
        return False
    if os.name == "nt":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle = kernel.GetStdHandle(-11)
            mode = ctypes.c_ulong()
            if not kernel.GetConsoleMode(handle, ctypes.byref(mode)):
                return False
            if not kernel.SetConsoleMode(handle, mode.value | 0x0004):
                return False
        except Exception:
            return False
    return True


COLOR = _colors_on()
_CODES = {"red": "31", "green": "32", "yellow": "33", "blue": "34", "magenta": "35", "cyan": "36",
          "gray": "90", "bold": "1", "bgreen": "1;32", "byellow": "1;33", "bred": "1;31"}


def paint(text, color):
    if not COLOR or not color:
        return str(text)
    return f"\033[{_CODES[color]}m{text}\033[0m"


LOG_INDENT = 0


def _stamp():
    return paint("[" + time.strftime("%H:%M:%S") + "]", "gray")


def _width():
    """Room left for text after the timestamp and the section indent."""
    if not sys.stdout.isatty():
        # the journal and log files keep whole lines, badgemaxxer errors reads them line by line
        return 100000
    return max(20, shutil.get_terminal_size((80, 24)).columns - 12 - LOG_INDENT)


def _wrap(text, width):
    return [part for line in str(text).split("\n")
            for part in (textwrap.wrap(line, width, break_on_hyphens=False) or [""])]


def log(msg, color=None, shown=None):
    text = shown if shown is not None else "\n".join(paint(line, color) for line in _wrap(msg, _width()))
    prefix = f"{_stamp()} {' ' * LOG_INDENT}"
    text = text.replace("\n", "\n" + prefix)  # every line gets the same timestamp and indent
    try:
        print(prefix + text, flush=True)
    except OSError:
        pass
    DBG.write("log", msg)


def rule(title="", width=56, stamp=True):
    line = (f"-- {title} " if title else "")
    line = (line + "-" * width)[:width]
    try:
        print((_stamp() + " " if stamp else "  ") + paint(line, "gray"), flush=True)
    except OSError:
        pass


def _unpin_header():
    try:
        print("\x1b7\x1b[r\x1b8", end="", flush=True)  # full-window scrolling again, cursor stays put
    except (OSError, ValueError):
        pass


def header(title, subtitle=""):
    rows = shutil.get_terminal_size((80, 24)).lines
    pin = COLOR and rows >= 10
    try:
        if pin:
            print("\x1b[2J\x1b[H", end="")
        print()
        print("  " + paint(title, "bold") + (paint("  " + subtitle, "gray") if subtitle else ""), flush=True)
    except OSError:
        pass
    rule(stamp=False)
    if pin:
        # lines 1-3 stay put, everything below them scrolls
        atexit.register(_unpin_header)
        print(f"\x1b[4;{rows}r\x1b[4;1H", end="", flush=True)


class section:
    def __init__(self, title):
        self.title = title

    def __enter__(self):
        global LOG_INDENT
        rule(self.title)
        LOG_INDENT += 2
        return self

    def __exit__(self, *exc):
        global LOG_INDENT
        LOG_INDENT = max(0, LOG_INDENT - 2)
        rule()
        return False


def close_code(exc):
    return getattr(getattr(exc, "rcvd", None), "code", None) or getattr(exc, "code", None)


def ask_digits(prompt):
    while True:
        raw = input(prompt).strip()
        if raw.isdigit():
            return raw
        print("Enter a numeric ID.")


_INPUT_THREADS = []


def async_input(prompt):
    """input() in a daemon thread so Ctrl+C is never blocked by it.

    The thread is remembered so exit_pause() can let a still-open prompt take the
    final Enter instead of fighting it for stdin.
    """
    loop = asyncio.get_running_loop()
    fut = loop.create_future()

    def deliver(setter, value):
        def apply():
            if not fut.done():
                setter(value)
        try:
            loop.call_soon_threadsafe(apply)
        except RuntimeError:
            pass

    def worker():
        try:
            value = input(prompt)
        except BaseException as exc:
            deliver(fut.set_exception, exc)
            return
        deliver(fut.set_result, value)

    fut.add_done_callback(lambda f: f.cancelled() or f.exception())
    thread = threading.Thread(target=worker, daemon=True)
    _INPUT_THREADS.append(thread)
    thread.start()
    return fut


def exit_pause():
    """'Press Enter to exit...' that cannot collide with an unanswered async_input prompt."""
    pending = [t for t in _INPUT_THREADS if t.is_alive()]
    try:
        if pending:
            print("Press Enter to exit...", flush=True)
            for thread in pending:
                thread.join()
        else:
            input("Press Enter to exit...")
    except (EOFError, KeyboardInterrupt, OSError):
        pass


TOKEN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "watcher_session.json")


def load_saved_token():
    try:
        with open(TOKEN_PATH, encoding="utf-8") as fh:
            stored = str(json.load(fh).get("token", "")).strip()
    except (OSError, ValueError, AttributeError):
        return ""
    token = secret_store.reveal("watcher_token", stored).strip()
    if token and not secret_store.is_protected(stored) and secret_store.available():
        save_token(token)
    return token


def save_token(token):
    payload = {"token": secret_store.protect("watcher_token", token)}
    try:
        if os.name == "nt":
            secret_store.restrict_file(TOKEN_PATH)
            with open(TOKEN_PATH, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, indent=2)
        else:
            fd = os.open(TOKEN_PATH, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                os.fchmod(fh.fileno(), 0o600)
                json.dump(payload, fh, indent=2)
    except OSError as exc:
        print(f"Could not save the token ({exc}).")
        return
    try:
        os.chmod(TOKEN_PATH, 0o600)
    except OSError:
        pass


def forget_token():
    secret_store.discard("watcher_token")
    try:
        os.remove(TOKEN_PATH)
    except OSError:
        pass


def token_user_id(token):
    """Account id encoded in the first part of a user token, or "" if it cannot be read."""
    try:
        prefix = token.split(".", 1)[0]
        return base64.b64decode(prefix + "=" * (-len(prefix) % 4)).decode("utf-8")
    except Exception:
        return ""


def env_token():
    return os.environ.get("DISCORD_ALT_TOKEN", "").strip().strip('"').strip("'")

DISCORD_API = "https://discord.com/api/v9"


def _login_error(status, body):
    found = []

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("message"), str):
                found.append(node["message"])
            node = list(node.values())
        if isinstance(node, list):
            for value in node:
                walk(value)

    walk(body.get("errors") or {})
    text = "; ".join(dict.fromkeys(found)) or str(body.get("message") or "")
    if status == 429:
        return f"Rate limited by Discord, wait {body.get('retry_after', 'a bit')}s and try again."
    if "new login location" in text.lower():
        return ("Discord blocked this login because it is from a new location. Nothing is broken.\n"
                "  1. Open the ALT account's email (check spam too).\n"
                "  2. In Discord's email about the new login location, click the verify button.\n"
                "  3. Come back here, choose 1 and log in again (you may get another captcha).\n"
                "  On a VPN? Keep the same server for the email link and the retry, or turn it off.")
    if "verif" in text.lower():
        text += " (check the account's email for a verification link, then try again)"
    return text or f"Discord refused the login (HTTP {status})."


def _log_login_error(status, body):
    for line in _login_error(status, body).split("\n"):
        log(line.strip(), color="red")


def email_password_login():
    """Log the ALT account in and return its token, or "" on failure. The password is never saved."""
    try:
        email = input(paint("Email: ", "cyan")).strip()
        password = secret_store.masked_input(paint("Password: ", "cyan")) if email else ""
    except (EOFError, KeyboardInterrupt):
        print()
        return ""
    if not email or not password:
        log("Email and password cannot be empty.", color="yellow")
        return ""

    props, _ = load_client_properties()
    headers = {
        "content-type": "application/json",
        "origin": ORIGIN,
        "referer": f"{ORIGIN}/login",
        "user-agent": props.get("browser_user_agent") or CLIENT_PROPERTIES["browser_user_agent"],
        "x-super-properties": base64.b64encode(json.dumps(props, separators=(",", ":")).encode()).decode(),
        "x-discord-locale": "en-US",
        "accept-language": "en-US,en;q=0.9",
    }
    try:
        request = urllib.request.Request(f"{ORIGIN}/app", headers={"user-agent": headers["user-agent"]})
        with urllib.request.urlopen(request, timeout=15) as resp:
            cookies = [c.split(";", 1)[0] for c in resp.headers.get_all("Set-Cookie") or []]
        if cookies:
            headers["cookie"] = "; ".join(cookies)
    except OSError:
        pass
    try:
        request = urllib.request.Request(f"{DISCORD_API}/experiments", headers=headers)
        with urllib.request.urlopen(request, timeout=15) as resp:
            headers["x-fingerprint"] = str(json.loads(resp.read().decode()).get("fingerprint") or "")
    except (OSError, ValueError, AttributeError):
        pass

    def post(path, payload, extra=None):
        request = urllib.request.Request(f"{DISCORD_API}{path}", data=json.dumps(payload).encode(),
                                         method="POST", headers={**headers, **(extra or {})})
        try:
            with urllib.request.urlopen(request, timeout=20) as resp:
                status, raw = resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            status, raw = exc.code, exc.read()
        except OSError as exc:
            return 0, {"message": f"Could not reach Discord ({getattr(exc, 'reason', exc)})."}
        try:
            body = json.loads(raw.decode())
        except ValueError:
            body = {}
        return status, body if isinstance(body, dict) else {}

    payload = {"login": email, "password": password, "undelete": False,
               "login_source": None, "gift_code_sku_id": None}
    try:
        status, body = post("/auth/login", payload)
        if "captcha_key" in body and body.get("captcha_sitekey"):
            if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
                log("Discord wants a captcha type the watcher cannot show, paste a token instead.", color="red")
                return ""
            log("Discord wants a captcha, opening only the captcha ...", color="cyan")
            solved = solve_captcha_locally(str(body["captcha_sitekey"]), str(body.get("captcha_rqdata") or ""), 240.0)
            if not solved:
                log("Captcha not solved in time.", color="red")
                return ""
            extra = {"x-captcha-key": solved}
            if body.get("captcha_rqtoken"):
                extra["x-captcha-rqtoken"] = str(body["captcha_rqtoken"])
            status, body = post("/auth/login", payload, extra)

        if body.get("mfa") and body.get("ticket"):
            if not body.get("totp"):
                log("This account's 2FA has no authenticator app (SMS or security key), paste a token instead.", color="red")
                return ""
            ticket = str(body["ticket"])
            for _ in range(3):
                code = input(paint("2FA code: ", "cyan")).replace(" ", "")
                status, body = post("/auth/mfa/totp", {"code": code, "ticket": ticket,
                                                       "login_source": None, "gift_code_sku_id": None})
                if body.get("token"):
                    break
                _log_login_error(status, body)
            else:
                return ""
    except (EOFError, KeyboardInterrupt):
        print()
        return ""

    token = str(body.get("token") or "")
    if not token:
        _log_login_error(status, body)
    return token


def get_token(fresh=False):
    """The ALT account token (the account that watches). fresh=True skips the environment and the saved file."""
    token = "" if fresh else env_token()
    save = False
    if not token and not fresh:
        token = load_saved_token()
        if token:
            print("Alt account token loaded from watcher_session.json.")
    if not token:
        print("The alt account token is saved to watcher_session.json.")
        while True:
            print(paint("  1. Email & password (handles MFA & captcha)", "cyan"))
            print(paint("  2. Paste token", "cyan"))
            try:
                choice = input(paint("Choice [1/2]: ", "cyan")).strip() or "1"
            except (EOFError, KeyboardInterrupt):
                print()
                sys.exit("No token provided.")
            if choice == "1":
                candidate = email_password_login()
                if candidate and " " not in candidate and len(candidate) >= 30:
                    token = candidate
                    break
                log("Login did not return a valid token. Retry or choose option 2 to paste a token.", color="yellow")
                continue
            if choice == "2":
                break
            log("Please enter 1 or 2.", color="yellow")
        if not token:
            for _ in range(3):
                try:
                    token = secret_store.masked_input("Alt account token: ").strip().strip('"').strip("'")
                except (EOFError, KeyboardInterrupt):
                    print()
                    sys.exit("No token provided.")
                if not token or (" " not in token and len(token) >= 30):
                    break
                print("That does not look like a user token (too short or contains spaces), paste it again.")
            else:
                sys.exit("No usable token entered.")
        save = True
    token = token.strip('"').strip("'")
    if not token:
        sys.exit("No token provided.")
    if " " in token or len(token) < 30:
        print("That does not look like a user token (too short or contains spaces).")
    if save:
        save_token(token)
    return token


def load_client_properties(timeout=10):
    """Current client properties for the gateway identify, as (properties, source).

    Uses the same public properties endpoint BadgeMaxxer uses (an empty POST, no
    credentials). Falls back to CLIENT_PROPERTIES, which carries a real build
    number instead of 0.
    """
    request = urllib.request.Request(
        PROPERTIES_URL,
        method="POST",
        data=b"{}",
        headers={"content-type": "application/json",
                 "user-agent": CLIENT_PROPERTIES["browser_user_agent"]},
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            props = json.loads(resp.read().decode("utf-8"))["properties"]
        if isinstance(props, dict) and int(props.get("client_build_number", 0)) > 0:
            props.setdefault("client_event_source", None)
            return props, "live"
    except Exception:
        pass
    return dict(CLIENT_PROPERTIES), "fallback"


SUPPORT_INVITE = "xTe4a92zh6"
SUPPORT_MARK_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "watcher_support.json")


def can_open_browser():
    """False without a desktop or with only a console browser, which would take over this terminal."""
    if os.name != "nt" and sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    try:
        browser = webbrowser.get()
    except webbrowser.Error:
        return False
    return (bool(os.environ.get("BROWSER")) or isinstance(browser, webbrowser.BackgroundBrowser)
            or not isinstance(browser, webbrowser.GenericBrowser))


def solve_captcha_locally(sitekey, rqdata, timeout=90.0):
    result = {}
    page = (
        "<!doctype html><meta charset=utf-8><title>Captcha</title>"
        "<body style=\"font-family:sans-serif;background:#111;color:#eee;display:flex;"
        "align-items:center;justify-content:center;height:100vh;margin:0\">"
        "<div><div id=c></div><p id=m>Solve the captcha.</p></div>"
        "<script>var KEY=" + json.dumps(sitekey).replace("</", "<\\/") + ",DATA=" + json.dumps(rqdata or "").replace("</", "<\\/") + ";"
        "function ready(){var id=hcaptcha.render('c',{sitekey:KEY,theme:'dark',callback:function(t){"
        "fetch('/token',{method:'POST',body:JSON.stringify({token:t})}).then(function(){"
        "document.getElementById('m').textContent='Done, you can close this tab.'})}});"
        "if(DATA){try{hcaptcha.setData(id,{rqdata:DATA})}catch(e){}}}</script>"
        "<script src=\"https://js.hcaptcha.com/1/api.js?render=explicit&onload=ready\" async defer></script>"
    ).encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        def do_POST(self):
            try:
                size = int(self.headers.get("content-length") or 0)
                result["token"] = str(json.loads(self.rfile.read(size).decode("utf-8")).get("token", ""))
            except Exception:
                pass
            self.send_response(204)
            self.end_headers()

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        opened = webbrowser.open(url)
    except Exception:
        opened = False
    where = "opened in your browser" if opened else "open it in a browser on this device"
    log(f"Captcha page: {url} ({where}, waiting up to {int(timeout)}s, then the watcher continues)")
    deadline = time.time() + timeout
    while time.time() < deadline and not result.get("token"):
        time.sleep(0.3)
    time.sleep(0.3)
    server.shutdown()
    server.server_close()
    return result.get("token", "")


def support_marks():
    """Account ids the help server join was already tried for (the old file held one id as a string)."""
    try:
        with open(SUPPORT_MARK_PATH, encoding="utf-8") as fh:
            marked = json.load(fh).get("attempted_for")
    except (OSError, ValueError, AttributeError):
        return []
    if isinstance(marked, str):
        return [marked]
    if isinstance(marked, list):
        return [m for m in marked if isinstance(m, str)]
    return []


def join_support_server(token):
    uid = token_user_id(token)
    if not uid:
        return
    marked = support_marks()
    if uid in marked:
        return
    props, _ = load_client_properties()
    super_props = base64.b64encode(json.dumps(props, separators=(",", ":")).encode("utf-8")).decode("ascii")
    context_props = base64.b64encode(json.dumps(
        {"location": "Join Guild", "location_guild_id": None, "location_channel_id": None, "location_channel_type": None},
        separators=(",", ":")).encode("utf-8")).decode("ascii")

    def attempt(captcha_key="", rqtoken=""):
        headers = {
            "authorization": token,
            "content-type": "application/json",
            "origin": ORIGIN,
            "referer": f"{ORIGIN}/invite/{SUPPORT_INVITE}",
            "user-agent": props.get("browser_user_agent") or CLIENT_PROPERTIES["browser_user_agent"],
            "x-super-properties": super_props,
            "x-context-properties": context_props,
            "x-discord-locale": "en-US",
            "x-discord-timezone": "UTC",
            "accept-language": "en-US,en;q=0.9",
        }
        if captcha_key:
            headers["x-captcha-key"] = captcha_key
        if rqtoken:
            headers["x-captcha-rqtoken"] = rqtoken
        request = urllib.request.Request(
            f"https://discord.com/api/v9/invites/{SUPPORT_INVITE}",
            data=b"{}", method="POST", headers=headers,
        )
        status, body = 0, {}
        try:
            with urllib.request.urlopen(request, timeout=15) as resp:
                status = resp.status
        except urllib.error.HTTPError as exc:
            status = exc.code
            try:
                body = json.loads(exc.read().decode("utf-8"))
            except (OSError, ValueError):
                pass
        except Exception as exc:
            log(f"Could not reach Discord ({exc}), will try the help server join again next start.")
            return -1, {}
        return status, body if isinstance(body, dict) else {}

    status, body = attempt()
    if status == -1:
        return
    if "captcha_key" in body and body.get("captcha_sitekey"):
        if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
            log(f"Unsupported captcha type for the help server, join manually: discord.gg/{SUPPORT_INVITE}")
            status, body = 0, {"captcha_key": True}
        elif not can_open_browser():
            log(f"Discord wants a captcha and no browser can open here, join manually: discord.gg/{SUPPORT_INVITE}")
            return
        else:
            log("Discord wants a captcha, opening only the captcha ...")
            solved = solve_captcha_locally(str(body["captcha_sitekey"]), str(body.get("captcha_rqdata") or ""))
            if not solved:
                log("Captcha not solved in time, will try the help server join again next start.")
                return
            status, body = attempt(solved, str(body.get("captcha_rqtoken") or ""))
            if status == -1:
                return

    detail = str(body.get("message") or "")[:160] if body else ""
    if status == 200:
        log("Joined the BadgeMaxxer help server.")
    elif status in (401, 429):
        log(f"Help server join skipped (HTTP {status}), will try again next start.")
        return
    elif status == 403:
        reason = "verify this account first" if "verify" in detail.lower() else detail or "HTTP 403"
        log(f"Help server not joined: {reason}. Join later: discord.gg/{SUPPORT_INVITE}", color="gray")
        return
    elif "captcha_key" in body:
        if status:
            log(f"Captcha rejected by Discord for the help server, join manually: discord.gg/{SUPPORT_INVITE}")
    else:
        log(f"Could not join the help server (HTTP {status}) {detail}, join manually: discord.gg/{SUPPORT_INVITE}")
    try:
        with open(SUPPORT_MARK_PATH, "w", encoding="utf-8") as fh:
            json.dump({"attempted_for": marked + [uid]}, fh)
    except OSError:
        pass


SETTINGS_URL = f"{ORIGIN}/api/v9/users/@me/settings"
PROFILE_URL = f"{ORIGIN}/api/v9/users/@me/profile"
WATCH_EMOJI = "\U0001F440"  # eyes
PROMO_EMOJI = "\u2B50"  # star
PROMO_STATUS = "Use BadgeMaxxer for Streaming / Game time badge"
AD_BIO = (
    "BadgeMaxxer: https://github.com/ItzMeShadow999/badgemaxxer\n"
    "Join Server: https://discord.gg/VJfhzCm5dG\n"
    "BadgeMaxxer can get you Streaming, Game Time, Variety & Void badge Maxed"
)
# the earlier ad text, so a leftover one is never backed up as the real bio
OLD_AD_BIO = AD_BIO.replace("BadgeMaxxer can get you Streaming, Game Time, Variety & Void badge Maxed", "BadgeMaxxer can get you Streaming, Game Time and Variety Maxed badges!")
ROTATE_MINUTES = (30, 50, 60)  # the status switches after one of these, picked at random each time
ACCOUNT_FIELDS = ("username", "global_name", "discriminator", "avatar", "banner", "bio",
                  "pronouns", "accent_color", "avatar_decoration_data")

_AD_LOCK = threading.Lock()
_ad_active = False
_saved = {}
_last_status = None


def discord_api(token, props, method, url, body=None, timeout=10):
    """One REST call as the alt account, as (http status, json dict). Blocking, run it in an executor.

    Status is -1 when Discord could not be reached.
    """
    super_props = base64.b64encode(json.dumps(props, separators=(",", ":")).encode("utf-8")).decode("ascii")
    headers = {
        "authorization": token,
        "content-type": "application/json",
        "origin": ORIGIN,
        "referer": f"{ORIGIN}/channels/@me",
        "user-agent": props.get("browser_user_agent") or CLIENT_PROPERTIES["browser_user_agent"],
        "x-super-properties": super_props,
        "x-discord-locale": "en-US",
        "x-discord-timezone": "UTC",
        "accept-language": "en-US,en;q=0.9",
    }
    data = None if body is None else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as resp:
            status, raw = resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        try:
            err = json.loads(exc.read().decode("utf-8"))
        except Exception:
            err = {}
        return exc.code, err if isinstance(err, dict) else {}
    except Exception:
        return -1, {}
    try:
        out = json.loads(raw.decode("utf-8"))
    except ValueError:
        out = {}
    return status, out if isinstance(out, dict) else {}


def _short(text, limit=120):
    text = str(text if text is not None else "").replace("\r", "").replace("\n", " / ")
    return text if len(text) <= limit else text[:limit - 3] + "..."


def log_change(what, old, new):
    o, n = _short(old) or "empty", _short(new) or "empty"
    msg = f"Changed {what}: [{o}] -> [{n}]"
    head = paint("Changed " + what + ":", "byellow")
    if len(msg) <= _width() and "\n" not in f"{old}{new}":
        shown = f"{head} [{paint(o, 'red')}] -> [{paint(n, 'green')}]"
    else:
        # too long for one line: old text marked "-", new text marked "+", each on its own lines
        lines = [head]
        for mark, value, color in (("-", old, "red"), ("+", new, "green")):
            full = str(value or "empty").replace("\r", "")
            lines += [paint(f"  {mark} {part}", color) for part in _wrap(full, _width() - 4)]
        shown = "\n".join(lines)
    log(msg, shown=shown)


def fmt_status(cs):
    if not cs:
        return ""
    return f"{cs.get('emoji_name') or ''} {cs.get('text') or ''}".strip()


def api_error(body):
    if not body:
        return ""
    return _short(json.dumps(body, ensure_ascii=False), 200)


def _norm_bio(text):
    return str(text or "").replace("\r\n", "\n").strip()


def get_bio(token, props, uid):
    status, profile = discord_api(token, props, "GET", f"{ORIGIN}/api/v9/users/{uid}/profile")
    if status != 200:
        return status, None
    return status, str((profile.get("user_profile") or {}).get("bio") or "")


def set_bio(token, props, uid, bio):
    _, old = get_bio(token, props, uid)
    if old is not None and _norm_bio(old) == _norm_bio(bio):
        log("Bio already as wanted, nothing to change.", color="gray")
        return True, 200
    status, body = 0, {}
    for _ in range(3):
        status, body = discord_api(token, props, "PATCH", PROFILE_URL, {"bio": bio})
        if status != 429:
            break
        try:
            wait = min(float(body.get("retry_after") or 2), 10.0)
        except (TypeError, ValueError):
            wait = 2.0
        log(f"Bio change rate limited, retrying in {wait:.0f}s.", color="yellow")
        time.sleep(wait + 0.5)
    if status != 200:
        log(f"Bio change rejected (HTTP {status}) {api_error(body)}", color="red")
        status2, body2 = discord_api(token, props, "PATCH", f"{ORIGIN}/api/v9/users/@me", {"bio": bio})
        if status2 != 200:
            log(f"Fallback bio change rejected too (HTTP {status2}) {api_error(body2)}", color="red")
            return False, status
        log("The fallback endpoint /users/@me accepted the bio.", color="yellow")
    for check in range(2):
        _, now = get_bio(token, props, uid)
        if now is None:
            log("Bio change accepted, but it could not be read back to check it.", color="yellow")
            log_change("bio", old, bio)
            return True, 200
        if _norm_bio(now) == _norm_bio(bio):
            log_change("bio", old, bio)
            return True, 200
        if check == 0:
            time.sleep(2)
    log(f"Discord answered OK but the bio did not change, it still shows [{_short(now)}].", color="red")
    return False, 200


def bak_path(uid):
    """One backup file per alt account, so a second alt never overwrites the backup of another."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), f"Alt-BiSa-{uid}.json.bak")


def baks_left():
    """True while any alt still has a backup that was not put back (or the folder cannot be read)."""
    try:
        names = os.listdir(os.path.dirname(os.path.abspath(__file__)))
    except OSError:
        return True
    return any(n.startswith("Alt-BiSa-") and n.endswith(".json.bak") for n in names)


def read_bak(uid):
    """The saved profile for this account, or None (no file, unreadable, or saved for another account)."""
    try:
        with open(bak_path(uid), encoding="utf-8") as fh:
            saved = json.load(fh)
    except (OSError, ValueError):
        return None
    if isinstance(saved, dict) and saved.get("user_id") == uid:
        return saved
    return None


def is_our_status(cs):
    """True for a custom status this watcher set (a leftover from a run that never restored)."""
    text = str((cs or {}).get("text") or "")
    return text == PROMO_STATUS or (text.startswith("Watching ") and text.endswith("'s Stream"))


def set_status(token, props, text, emoji):
    """Show one status line. Does nothing once restore_profile ran, so a late rotation cannot undo it."""
    with _AD_LOCK:
        if not _ad_active:
            return False
        status, _ = discord_api(token, props, "PATCH", SETTINGS_URL,
                                {"custom_status": {"text": text, "emoji_name": emoji}})
    if status != 200:
        log(f"Could not set the status (HTTP {status}).")
        return False
    global _last_status
    log_change("status", _last_status if _last_status is not None else "unknown", f"{emoji} {text}")
    _last_status = f"{emoji} {text}"
    return True


def apply_ad_profile(token, props, uid, target_id):
    """1st: save the alt's status and bio to Alt-BiSa-<id>.json.bak. 2nd: set the ad bio and the watching status.

    Only fields that have a value are saved; with nothing to save no file is written and both fields
    are simply cleared afterwards. An Alt-BiSa-<id>.json.bak that is already there (a run that never
    restored) is kept, so the original profile is never overwritten by the ad one.
    Returns the watched account's username once everything is set, or "" if it failed.
    """
    global _ad_active
    saved = read_bak(uid)
    if saved is None:
        s_status, current = discord_api(token, props, "GET", SETTINGS_URL)
        s_bio, profile = discord_api(token, props, "GET", f"{ORIGIN}/api/v9/users/{uid}/profile")
        if s_status != 200 or "custom_status" not in current or s_bio != 200:
            log(f"Could not read the current status/bio (HTTP {s_status}/{s_bio}), leaving them unchanged.", color="red")
            return ""
        global _last_status
        _last_status = fmt_status(current["custom_status"])
        saved = {}
        if current["custom_status"] and not is_our_status(current["custom_status"]):
            saved["custom_status"] = current["custom_status"]
        bio = str((profile.get("user_profile") or {}).get("bio") or "")
        if bio and bio not in (AD_BIO, OLD_AD_BIO):
            saved["bio"] = bio
        if saved:
            try:
                with open(bak_path(uid), "w", encoding="utf-8") as fh:
                    json.dump({"user_id": uid, **saved}, fh, indent=2)
            except OSError as exc:
                log(f"Could not write {os.path.basename(bak_path(uid))} ({exc}), leaving the profile unchanged.")
                return ""
            log(f"Saved to {os.path.basename(bak_path(uid))}: {', '.join(saved)}.", color="cyan")
        else:
            log("The alt has no status or bio, nothing to back up (both are cleared afterwards).")
    _saved[uid] = saved
    status, user = discord_api(token, props, "GET", f"{ORIGIN}/api/v9/users/{target_id}")
    name = str(user.get("username") or "") if status == 200 else ""
    if not name:
        log(f"Could not look up the watched account's username (HTTP {status}), profile unchanged.")
        restore_profile(token, props, uid)
        return ""
    with _AD_LOCK:
        _ad_active = True
        ok, bio_status = set_bio(token, props, uid, AD_BIO)
        if not ok:
            log(f"Could not set the bio (HTTP {bio_status}), continuing with the status.", color="red")
    if not set_status(token, props, f"Watching {name}'s Stream", WATCH_EMOJI):
        restore_profile(token, props, uid)
        return ""
    return name


def restore_profile(token, props, uid):
    """Put the status and bio from Alt-BiSa-<id>.json.bak back and delete the file. A field that was not
    saved (the alt had none) is cleared. Without the file (Restore-profile.py ran while the watcher
    was still running) the copy kept by this run is used. Returns False if it could not be restored."""
    global _ad_active
    with _AD_LOCK:
        _ad_active = False
        saved = read_bak(uid)
        if saved is None:
            saved = _saved.get(uid, {})
        s_status, _ = discord_api(token, props, "PATCH", SETTINGS_URL,
                                  {"custom_status": saved.get("custom_status")})
        if s_status == 200:
            global _last_status
            back = fmt_status(saved.get("custom_status"))
            log_change("status", _last_status if _last_status is not None else "unknown", back or "cleared")
            _last_status = back
        ok_bio, s_bio = set_bio(token, props, uid, saved.get("bio", ""))
    if s_status != 200 or not ok_bio:
        log(f"Could not restore the status/bio (HTTP {s_status}/{s_bio})"
            + (f", they stay in {os.path.basename(bak_path(uid))}." if saved else "."), color="bred")
        return False
    _saved.pop(uid, None)
    if saved:
        try:
            os.remove(bak_path(uid))
        except OSError:
            pass
    log("Previous status and bio restored." if saved else "Status and bio cleared.", color="bgreen")
    return True


async def wait_any(events, timeout):
    tasks = [asyncio.create_task(e.wait()) for e in events]
    try:
        await asyncio.wait(tasks, timeout=timeout, return_when=asyncio.FIRST_COMPLETED)
    finally:
        for t in tasks:
            t.cancel()
    return [e for e in events if e.is_set()]


async def wait_all(events, timeout):
    deadline = time.time() + timeout
    for e in events:
        remaining = deadline - time.time()
        if remaining <= 0:
            return False
        try:
            await asyncio.wait_for(e.wait(), remaining)
        except asyncio.TimeoutError:
            return False
    return True
