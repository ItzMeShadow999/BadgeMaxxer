#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import re
import select
import shutil
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import webbrowser
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Sequence

try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

STREAMER_DIR = Path(__file__).resolve().parent
ACCOUNTS_DIR = STREAMER_DIR / "accounts"
LAST_ACCOUNT_FILE = ACCOUNTS_DIR / ".last"
REPO_ROOT = STREAMER_DIR.parent
MAIN_SESSION_FILE = REPO_ROOT / "session.json"
MAIN_ACCOUNTS_DIR = REPO_ROOT / "accounts"


def _load_secret_store():
    try:
        if str(REPO_ROOT) not in sys.path:
            sys.path.insert(0, str(REPO_ROOT))
        from lib import secret_store
        return secret_store
    except Exception:
        return None

CREDENTIALS_PATH = "Manage Accounts > Refresh Token"
ESC_SEQ_TIMEOUT = 0.5

DISCORD_USERS_API = "https://discord.com/api/v9/users"
UPSTREAM_METRICS_URL = "https://cordapi.dolfi.es/api/v2/properties/windows"
DISCORD_LOGIN_URL = "https://discord.com/api/v9/auth/login"
DISCORD_MFA_URL = "https://discord.com/api/v9/auth/mfa/totp"
DISCORD_EXPERIMENTS_URL = "https://discord.com/api/v9/experiments"
DESKTOP_CLIENT_VERSION = "1.0.9253"
DESKTOP_BUILD_IDENTIFIER = 594031
PLATFORM_BUILD_IDENTIFIER = 88414
PLATFORM_OS_REVISION = "10.0.26200"
CLIENT_LOCALE = "en-GB"
CLIENT_TIMEZONE = "Europe/Oslo"
USER_AGENT_IDENTIFIER = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) discord/1.0.9253 Chrome/148.0.7778.280 "
    "Electron/42.7.1 Safari/537.36"
)
TOKEN_SNIPPET = (
    "copy(((w=webpackChunkdiscord_app).push([[Symbol()],{},o=>{try{Object.values(o.c)"
    ".some(e=>e.exports?.setToken&&(w.t=e.exports.getToken()))}catch{}}]),w.t))"
)

ANSI_RESET = "\x1b[0m"
GOLD_BOLD = "\x1b[1;38;2;237;203;64m"
MANAGE_ACCOUNTS_MENU = "Manage Accounts"
SWITCH_ACCOUNT_MENU = "Switch Account"
ADD_ACCOUNT_MENU = "Add Another Account"
FORGET_ACCOUNT_MENU = "Forget Account"
FORGET_ALL_ACCOUNTS_MENU = "Forget ALL accounts everywhere"
REFRESH_TOKEN_MENU = "Refresh Token"

MENU_ITEM_COLORS = {
    MANAGE_ACCOUNTS_MENU: "38;2;155;120;255",
    SWITCH_ACCOUNT_MENU: "38;2;155;120;255",
    ADD_ACCOUNT_MENU: "38;2;92;214;130",
    FORGET_ACCOUNT_MENU: "38;2;255;107;107",
    FORGET_ALL_ACCOUNTS_MENU: "38;2;255;107;107",
    REFRESH_TOKEN_MENU: "38;2;255;159;67",
}


def extract_account_snowflake(auth_token: str) -> str:
    try:
        prefix = auth_token.split(".", 1)[0]
        padding = "=" * (-len(prefix) % 4)
        return base64.b64decode(prefix + padding).decode("utf-8")
    except Exception:
        return ""


_TOKEN_SHAPE = re.compile(r"[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}")
_PASTE_NOISE = re.compile(r"\x1b\[20[01]~|[\u200b-\u200d\u2060\ufeff]")


def clean_token(raw: str) -> tuple[str, str]:
    val = _PASTE_NOISE.sub("", raw).strip().strip("\"'`").strip()
    val = re.sub(r"(?i)^(authorization\s*:\s*|bearer\s+)", "", val).strip().strip("\"'`")
    if "webpackChunk" in val or val.startswith("copy("):
        return "", (
            "That is the console snippet, not the token. Run it in the Discord console first "
            "(a browser may ask you to type 'allow pasting'), then paste the token it copied."
        )
    if not _TOKEN_SHAPE.fullmatch(val) or not extract_account_snowflake(val).isdigit():
        return "", "That does not look like a Discord token (three parts separated by dots, no spaces)."
    return val, ""


def masked_input(prompt: str) -> str:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return getpass.getpass(prompt)
    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars: list[str] = []
    if os.name == "nt":
        import msvcrt
        try:
            while True:
                ch = msvcrt.getwch()
                if ch in ("\r", "\n"):
                    break
                if ch == "\x03":
                    raise KeyboardInterrupt
                if ch == "\x04":
                    raise EOFError
                if ch in ("\x08", "\x7f"):
                    if chars:
                        chars.pop()
                        sys.stdout.write("\b \b")
                        sys.stdout.flush()
                    continue
                if ch in ("\x00", "\xe0"):
                    msvcrt.getwch()
                    continue
                chars.append(ch)
                sys.stdout.write("*")
                sys.stdout.flush()
        finally:
            sys.stdout.write("\n")
            sys.stdout.flush()
        return "".join(chars)

    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd, termios.TCSANOW)
        while True:
            raw = os.read(fd, 1)
            if not raw:
                raise EOFError
            if raw == b"\x1b":
                seq = b""
                while len(seq) < 8 and select.select([fd], [], [], 0.05)[0]:
                    nxt = os.read(fd, 1)
                    if not nxt:
                        break
                    seq += nxt
                    if seq.endswith((b"~", b"A", b"B", b"C", b"D")):
                        break
                continue
            ch = raw.decode("utf-8", "ignore")
            if ch in ("\r", "\n"):
                break
            if ch == "\x03":
                raise KeyboardInterrupt
            if ch == "\x04":
                if not chars:
                    raise EOFError
                break
            if ch in ("\x7f", "\x08"):
                if chars:
                    chars.pop()
                    sys.stdout.write("\b \b")
                    sys.stdout.flush()
                continue
            if raw[0] >= 0xC0:
                need = 1 if raw[0] < 0xE0 else 2 if raw[0] < 0xF0 else 3
                while need and select.select([fd], [], [], 0.05)[0]:
                    raw += os.read(fd, 1)
                    need -= 1
                ch = raw.decode("utf-8", "ignore")
            if not ch or ord(ch) < 32:
                continue
            chars.append(ch)
            sys.stdout.write("*")
            sys.stdout.flush()
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
        sys.stdout.write("\n")
        sys.stdout.flush()
    return _PASTE_NOISE.sub("", "".join(chars))


def read_key() -> str:
    if os.name == "nt":
        import msvcrt
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            return {"H": "up", "P": "down", "K": "left", "M": "right"}.get(msvcrt.getwch(), "")
        if ch in ("\r", "\n"):
            return "enter"
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch == "\x1b":
            return "esc"
        return ch.lower()
    import termios
    import tty
    fd = sys.stdin.fileno()
    old = termios.tcgetattr(fd)
    try:
        tty.setraw(fd, termios.TCSANOW)
        raw = os.read(fd, 1)
        if raw and raw[0] >= 0xC0:
            need = 1 if raw[0] < 0xE0 else 2 if raw[0] < 0xF0 else 3
            while need and select.select([fd], [], [], ESC_SEQ_TIMEOUT)[0]:
                raw += os.read(fd, 1)
                need -= 1
        ch = raw.decode("utf-8", "ignore")
        if raw and not ch:
            return ""
        if ch == "\x1b":
            seq = ""
            while len(seq) < 2 and select.select([fd], [], [], ESC_SEQ_TIMEOUT)[0]:
                part = os.read(fd, 1)
                if not part:
                    break
                seq += part.decode("utf-8", "ignore")
            if not seq:
                return "esc"
            return {"[A": "up", "[B": "down", "[C": "right", "[D": "left", "OA": "up", "OB": "down"}.get(seq, "")
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old)
    if not ch:
        return "esc"
    if ch in ("\r", "\n"):
        return "enter"
    if ch == "\x03":
        raise KeyboardInterrupt
    return ch.lower()


def _cells(text: str) -> int:
    return sum(2 if ord(ch) > 127 else 1 for ch in text)


def _fit_line(text: str, width: int) -> str:
    if width <= 4:
        return text[:max(0, width)]
    out, used = [], 0
    for ch in text:
        w = 2 if ord(ch) > 127 else 1
        if used + w > width - 1:
            out.append("…")
            break
        out.append(ch)
        used += w
    return "".join(out)


_HEADER_DRAWN = False


def draw_header(subtitle: str = "") -> None:
    if not sys.stdout.isatty():
        print("BadgeMaxxer · Streamer")
        return
    cols = shutil.get_terminal_size((80, 24)).columns
    w = max(20, min(cols - 2, 64))
    bar = "\x1b[38;2;237;203;64m" + ("━" * w) + ANSI_RESET
    title = "\x1b[1;38;2;237;203;64mBadgeMaxxer\x1b[0m\x1b[38;2;201;164;14m  ·  Streamer\x1b[0m"
    if subtitle:
        room = max(0, w - 26)
        if room > 3:
            title += f"  \x1b[90m·  {_fit_line(subtitle, room)}{ANSI_RESET}"
    global _HEADER_DRAWN
    clear = "" if _HEADER_DRAWN else "\x1b[r\x1b[2J\x1b[3J\x1b[H"
    _HEADER_DRAWN = True
    sys.stdout.write(f"{clear}{'' if clear else chr(10)}{bar}\n  {title}\n{bar}\n\n")
    sys.stdout.flush()


def arrow_menu(title: str, options: Sequence[str], start: int = 0) -> int | None:
    n = len(options)
    if not n:
        return None
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(f"  {title}")
        for i, opt in enumerate(options, 1):
            print(f"    {i}. {opt}")
        raw = input("  › ").strip()
        return int(raw) - 1 if raw.isdecimal() and 1 <= int(raw) <= n else None

    sel = start if 0 <= start < n else 0
    rows = shutil.get_terminal_size((120, 30)).lines
    view = min(n, max(3, rows - 6))
    off = max(0, min(sel - view // 2, n - view))

    def paint(first: bool) -> None:
        buf: list[str] = []
        if not first:
            buf.append(f"\x1b[{view}A")
        room = max(16, shutil.get_terminal_size((80, 24)).columns - 8)
        for i in range(off, off + view):
            raw = options[i]
            opt = raw if _cells(raw) <= room else _fit_line(raw, room)
            base = GOLD_BOLD if i == sel else "\x1b[37m"
            more = ""
            if view < n:
                if i == off and off > 0:
                    more = " \x1b[90m▲"
                elif i == off + view - 1 and off + view < n:
                    more = " \x1b[90m▼"
            item_color = MENU_ITEM_COLORS.get(raw)
            if item_color and i == sel:
                buf.append(f"\r\x1b[2K   \x1b[1;{item_color}m› {opt}{more}{ANSI_RESET}\n")
            elif i == sel:
                buf.append(f"\r\x1b[2K   {GOLD_BOLD}› {opt}{more}{ANSI_RESET}\n")
            else:
                buf.append(f"\r\x1b[2K     {base}{opt}{more}{ANSI_RESET}\n")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()

    sys.stdout.write("\x1b[?25l")
    cols = shutil.get_terminal_size((80, 24)).columns
    hint = "  \x1b[90m↑/↓ move · enter select\x1b[0m" if cols >= len(title) + 28 else ""
    sys.stdout.write(f"  {GOLD_BOLD}{_fit_line(title, max(16, cols - 4))}{ANSI_RESET}{hint}\n")
    paint(True)
    try:
        while True:
            key = read_key()
            if key in ("up", "k"):
                sel = (sel - 1) % n
            elif key in ("down", "j"):
                sel = (sel + 1) % n
            elif key == "enter":
                return sel
            elif key in ("esc", "q"):
                return None
            else:
                continue
            if sel < off:
                off = sel
            elif sel >= off + view:
                off = sel - view + 1
            paint(False)
    finally:
        sys.stdout.write("\x1b[?25h")
        sys.stdout.flush()


def copy_to_clipboard(text: str) -> bool:
    if os.name == "nt":
        try:
            subprocess.run(["clip"], input=text.encode("utf-8"), check=True, timeout=5)
            return True
        except Exception:
            return False
    commands = []
    if sys.platform == "darwin":
        commands.append(["pbcopy"])
    if os.environ.get("WAYLAND_DISPLAY"):
        commands.append(["wl-copy"])
    if os.environ.get("DISPLAY"):
        commands += [["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]]
    for cmd in commands:
        if shutil.which(cmd[0]):
            try:
                subprocess.run(cmd, input=text.encode("utf-8"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=5)
                return True
            except Exception:
                continue
    return False


def fetch_base_cookies(url: str = "https://discord.com/app") -> str:
    req = urllib.request.Request(url, headers={"user-agent": USER_AGENT_IDENTIFIER})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.headers.get_all("Set-Cookie") or []
    except urllib.error.HTTPError as exc:
        raw = exc.headers.get_all("Set-Cookie") or []
    except Exception:
        return ""
    pairs = [c.split(";", 1)[0].strip() for c in raw]
    return "; ".join(p for p in pairs if "=" in p)


def generate_fallback_properties() -> dict:
    return {
        "os": "Windows",
        "browser": "Discord Client",
        "release_channel": "stable",
        "client_version": DESKTOP_CLIENT_VERSION,
        "os_version": PLATFORM_OS_REVISION,
        "os_arch": "x64",
        "app_arch": "x64",
        "system_locale": CLIENT_LOCALE,
        "has_client_mods": False,
        "browser_user_agent": USER_AGENT_IDENTIFIER,
        "browser_version": "42.7.1",
        "os_sdk_version": "26200",
        "client_build_number": DESKTOP_BUILD_IDENTIFIER,
        "native_build_number": PLATFORM_BUILD_IDENTIFIER,
        "client_event_source": None,
        "client_app_state": "focused",
    }


def assemble_super_properties(signature_id: str, session_id: str) -> tuple[str, dict]:
    try:
        network_req = urllib.request.Request(
            UPSTREAM_METRICS_URL,
            method="POST",
            data=b"{}",
            headers={"content-type": "application/json", "user-agent": USER_AGENT_IDENTIFIER}
        )
        with urllib.request.urlopen(network_req, timeout=10) as net_resp:
            properties_payload = json.loads(net_resp.read().decode("utf-8"))["properties"]
        if not isinstance(properties_payload, dict):
            raise ValueError("properties is not an object")
    except Exception:
        properties_payload = generate_fallback_properties()

    properties_payload["client_launch_id"] = str(uuid.uuid4())
    properties_payload["launch_signature"] = signature_id
    properties_payload["client_heartbeat_session_id"] = session_id
    serialized = json.dumps(properties_payload, separators=(",", ":")).encode("utf-8")
    return base64.b64encode(serialized).decode("ascii"), properties_payload


def can_open_browser() -> bool:
    if os.name != "nt" and sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    try:
        browser = webbrowser.get()
    except webbrowser.Error:
        return False
    return (
        bool(os.environ.get("BROWSER"))
        or isinstance(browser, webbrowser.BackgroundBrowser)
        or not isinstance(browser, webbrowser.GenericBrowser)
    )


def solve_captcha_locally(sitekey: str, rqdata: str, terminal, timeout: float = 240.0) -> str:
    import http.server
    result: dict[str, str] = {}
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

    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args: Any) -> None:
            pass

        def do_GET(self) -> None:
            self.send_response(200)
            self.send_header("content-type", "text/html; charset=utf-8")
            self.send_header("content-length", str(len(page)))
            self.end_headers()
            self.wfile.write(page)

        def do_POST(self) -> None:
            try:
                size = int(self.headers.get("content-length") or 0)
                result["token"] = str(json.loads(self.rfile.read(size).decode("utf-8")).get("token", ""))
            except Exception:
                pass
            self.send_response(204)
            self.end_headers()

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{port}/"
    try:
        opened = can_open_browser() and webbrowser.open(url)
    except Exception:
        opened = False
    where = "opened in your browser" if opened else "open it in a browser on this device"
    terminal.log(f"Captcha page: {url} ({where}, waiting up to {int(timeout)}s, Ctrl+C stops waiting)")
    if not opened:
        terminal.log(f"Over SSH, forward the port first (ssh -L {port}:127.0.0.1:{port} ...) and open the page on your computer, or stop waiting and paste a token.")
    deadline = time.time() + timeout
    try:
        while time.time() < deadline and not result.get("token"):
            time.sleep(0.3)
        time.sleep(0.3)
    except KeyboardInterrupt:
        terminal.log("Stopped waiting for the captcha.")
    finally:
        server.shutdown()
        server.server_close()
    return result.get("token", "")


class LoginFailed(RuntimeError):
    def __init__(self, message: str, retryable: bool = False, captcha: bool = False) -> None:
        super().__init__(message)
        self.retryable = retryable
        self.captcha = captcha


def _login_messages(node: Any, out: list[str]) -> None:
    if isinstance(node, dict):
        if isinstance(node.get("message"), str) and node["message"]:
            out.append(node["message"])
        for value in node.values():
            if isinstance(value, (dict, list)):
                _login_messages(value, out)
    elif isinstance(node, list):
        for value in node:
            _login_messages(value, out)


def _login_error_text(status: int, body: dict) -> str:
    found: list[str] = []
    _login_messages(body.get("errors") or {}, found)
    text = "; ".join(dict.fromkeys(found)) or str(body.get("message") or "")
    if status == 429:
        wait = body.get("retry_after")
        return f"Rate limited by Discord, wait {wait}s and try again." if wait else "Rate limited by Discord, wait a bit and try again."
    if status == 403 and not text:
        return (
            f"Discord blocked the request (HTTP 403, Cloudflare). Paste a cookie with cf_clearance in "
            f"'{CREDENTIALS_PATH}' or use a private window or fresh network, then try again."
        )
    if not text:
        return f"Discord refused the login (HTTP {status})."
    if "verif" in text.lower():
        text += " (check the account's email for a verification link, then try again)"
    return text


def discord_login(email: str, password: str, props_b64: str, cookie: str, terminal) -> str:
    base = {
        "content-type": "application/json",
        "origin": "https://discord.com",
        "referer": "https://discord.com/login",
        "user-agent": USER_AGENT_IDENTIFIER,
        "x-super-properties": props_b64,
        "x-discord-locale": CLIENT_LOCALE,
        "x-discord-timezone": CLIENT_TIMEZONE,
        "accept-language": "en-US,en;q=0.9",
    }
    if cookie:
        base["cookie"] = cookie
    try:
        fp_req = urllib.request.Request(
            DISCORD_EXPERIMENTS_URL,
            headers={k: v for k, v in base.items() if k != "content-type"},
        )
        with urllib.request.urlopen(fp_req, timeout=15) as resp:
            fingerprint = str(json.loads(resp.read().decode("utf-8")).get("fingerprint") or "")
    except Exception:
        fingerprint = ""
    if fingerprint:
        base["x-fingerprint"] = fingerprint

    def post(url: str, payload: dict, extra: dict | None = None) -> tuple[int, dict]:
        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={**base, **(extra or {})},
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as resp:
                status, raw = resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            status, raw = exc.code, exc.read()
        except OSError as exc:
            raise LoginFailed(f"Could not reach Discord ({getattr(exc, 'reason', exc)}), check the internet connection.") from exc
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            body = {}
        return status, body if isinstance(body, dict) else {}

    payload = {
        "login": email,
        "password": password,
        "undelete": False,
        "login_source": None,
        "gift_code_sku_id": None,
    }
    status, body = post(DISCORD_LOGIN_URL, payload)

    if "captcha_key" in body and body.get("captcha_sitekey"):
        if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
            raise LoginFailed("Discord wants a captcha type this script cannot show, use the token option instead.", captcha=True)
        terminal.log("Discord wants a captcha, opening only the captcha ...")
        solved = solve_captcha_locally(str(body["captcha_sitekey"]), str(body.get("captcha_rqdata") or ""), terminal)
        if not solved:
            raise LoginFailed("Captcha not solved in time.")
        extra = {"x-captcha-key": solved}
        if body.get("captcha_rqtoken"):
            extra["x-captcha-rqtoken"] = str(body["captcha_rqtoken"])
        status, body = post(DISCORD_LOGIN_URL, payload, extra)

    if body.get("mfa") and body.get("ticket"):
        if not body.get("totp"):
            raise LoginFailed(
                "This account uses 2FA without an authenticator app (SMS or security key). "
                "Use an account without 2FA, or the token option."
            )
        ticket = str(body["ticket"])
        status, body = 0, {}
        for _ in range(3):
            code = re.sub(r"\D", "", input(f"  {terminal.COLOR_MUTED}2FA code:{terminal.COLOR_RESET} "))
            if len(code) != 6:
                terminal.failure("login", "The code is 6 digits, no spaces.")
                continue
            status, body = post(
                DISCORD_MFA_URL,
                {"code": code, "ticket": ticket, "login_source": None, "gift_code_sku_id": None},
            )
            if body.get("token"):
                break
            terminal.failure("login", _login_error_text(status, body))
        else:
            raise LoginFailed("2FA code was not accepted.")

    token = str(body.get("token") or "")
    if not token:
        raise LoginFailed(_login_error_text(status, body), retryable=(status == 400))
    val, problem = clean_token(token)
    if not val:
        raise LoginFailed(f"Discord returned a token in an unexpected shape. {problem}")
    return val


def account_slots() -> list[Path]:
    try:
        return sorted(p for p in ACCOUNTS_DIR.glob("*.json") if p.is_file())
    except OSError:
        return []


def read_slot(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def shared_main_slots() -> list[Path]:
    out: list[Path] = []
    if MAIN_SESSION_FILE.is_file():
        out.append(MAIN_SESSION_FILE)
    try:
        out.extend(sorted(p for p in MAIN_ACCOUNTS_DIR.glob("*.json") if p.is_file()))
    except OSError:
        pass
    return out


def read_slot_token(path: Path) -> str:
    stored = str(read_slot(path).get("token") or "").strip()
    if not stored:
        return ""
    ss = _load_secret_store()
    if ss and ss.is_protected(stored):
        return str(ss.reveal("token", stored) or "").strip()
    return stored


def write_slot(sid: str, token: str, name: str = "") -> Path:
    ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)
    target = ACCOUNTS_DIR / f"{sid}.json"
    existing = read_slot(target)
    ss = _load_secret_store()
    stored_token = ss.protect("token", token, f"streamer_{sid}") if ss else token
    payload = {
        "id": sid,
        "token": stored_token,
        "name": name or str(existing.get("name") or ""),
        "updated_at": int(time.time()),
    }
    tmp = target.with_name(target.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            if os.name != "nt":
                os.fchmod(fh.fileno(), 0o600)
            fh.write(json.dumps(payload, indent=2))
            fh.flush()
            os.fsync(fh.fileno())
        if ss and os.name == "nt":
            ss.restrict_file(tmp, force=True)
        os.replace(tmp, target)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise
    return target


def read_last_account() -> str:
    try:
        return LAST_ACCOUNT_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def write_last_account(sid: str) -> None:
    if not sid:
        return
    try:
        ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)
        LAST_ACCOUNT_FILE.write_text(sid, encoding="utf-8")
    except OSError:
        pass


def fetch_account_name(token: str, props_b64: str) -> tuple[str, str]:
    req = urllib.request.Request(
        f"{DISCORD_USERS_API}/@me",
        headers={
            "authorization": token,
            "user-agent": USER_AGENT_IDENTIFIER,
            "x-super-properties": props_b64,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        return "", "token rejected" if exc.code == 401 else f"HTTP {exc.code}"
    except Exception:
        return "", "offline"
    name = str(data.get("username") or "")
    disc = str(data.get("discriminator") or "0")
    if name and disc not in ("0", ""):
        name += f"#{disc}"
    return name, ("" if name else "no username")


def list_accounts(props_b64: str) -> list[dict[str, Any]]:
    entries, tokens, seen = [], [], set()
    candidates = [(p, False) for p in account_slots()] + [(p, True) for p in shared_main_slots()]
    for path, is_shared in candidates:
        token = read_slot_token(path)
        sid = extract_account_snowflake(token)
        if not token or not sid or sid in seen:
            continue
        seen.add(sid)
        entries.append((path, is_shared))
        tokens.append(token)
    if not entries:
        return []
    with ThreadPoolExecutor(max_workers=min(8, len(entries))) as pool:
        names = list(pool.map(lambda t: fetch_account_name(t, props_b64), tokens))
    out: list[dict[str, Any]] = []
    for (path, is_shared), token, (name, problem) in zip(entries, tokens, names):
        sid = extract_account_snowflake(token)
        saved_name = str(read_slot(path).get("name") or "")
        out.append({
            "path": path,
            "id": sid,
            "token": token,
            "name": name or saved_name,
            "problem": problem,
            "shared": is_shared,
        })
    out.sort(key=lambda a: (not a["name"], a["name"].lower()))
    return out


def account_title(acc: dict[str, Any]) -> str:
    return acc["name"] or (f"ID {acc['id']}" if acc["id"] else "unknown account")


def _write_token_out(out_path: Path, token: str) -> None:
    fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(token)


class _Terminal:
    COLOR_ALERT = "\x1b[91m" if sys.stdout.isatty() else ""
    COLOR_PRIMARY = "\x1b[38;2;237;203;64m" if sys.stdout.isatty() else ""
    COLOR_SUCCESS = "\x1b[92m" if sys.stdout.isatty() else ""
    COLOR_NOTICE = "\x1b[93m" if sys.stdout.isatty() else ""
    COLOR_TEXT = "\x1b[97m" if sys.stdout.isatty() else ""
    COLOR_MUTED = "\x1b[90m" if sys.stdout.isatty() else ""
    COLOR_RESET = "\x1b[0m" if sys.stdout.isatty() else ""

    def _ts(self) -> str:
        return f"{self.COLOR_MUTED}{time.strftime('%H:%M:%S')}{self.COLOR_RESET}"

    def log(self, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_TEXT}{message}{self.COLOR_RESET}", flush=True)

    def warning(self, target: str, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_NOTICE}!{self.COLOR_RESET} {self.COLOR_TEXT}{target}{self.COLOR_RESET} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_NOTICE}{message}{self.COLOR_RESET}", flush=True)

    def failure(self, target: str, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_ALERT}✗{self.COLOR_RESET} {self.COLOR_TEXT}{target}{self.COLOR_RESET} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_ALERT}{message}{self.COLOR_RESET}", flush=True)

    def success(self, target: str, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_SUCCESS}✓{self.COLOR_RESET} {self.COLOR_TEXT}{target}{self.COLOR_RESET} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_SUCCESS}{message}{self.COLOR_RESET}", flush=True)


def ask_email_login(props_b64: str, T: _Terminal) -> str:
    T.log("Log in with email and password. The password goes to Discord only and is never saved, only the token it returns.")
    for _ in range(3):
        try:
            email = input(f"  {T.COLOR_MUTED}email:{T.COLOR_RESET} ").strip()
            if not email:
                return ""
            password = masked_input(f"  {T.COLOR_MUTED}password:{T.COLOR_RESET} ")
            if not password:
                return ""
        except EOFError:
            return ""
        cookie = fetch_base_cookies()
        T.log("logging in...")
        try:
            token = discord_login(email, password, props_b64, cookie, T)
        except LoginFailed as exc:
            T.failure("login", str(exc))
            if exc.retryable:
                continue
            if exc.captcha:
                raise
            return ""
        except EOFError:
            return ""
        finally:
            password = ""
        T.success("login", "Logged in, token received")
        return token
    return ""


def ask_token_value(props_b64: str, T: _Terminal, token_first: bool = False) -> str:
    draw_header("Login")
    methods = ["Paste a token (recommended)", "Email and password"] if token_first else ["Email and password", "Paste a token"]
    method = arrow_menu("Login", methods)
    if method is None:
        return ""
    if methods[method] == "Email and password":
        try:
            val = ask_email_login(props_b64, T)
            if val:
                return val
            if arrow_menu("Email login did not work", ["Paste a token instead", "Cancel"]) != 0:
                return ""
        except LoginFailed:
            T.log("Paste a token instead.")
    T.log("Fetch the token with the Discord console snippet?")
    T.log(TOKEN_SNIPPET)
    if arrow_menu("Use snippet", ["Yes", "No (enter manually)"]) == 0:
        T.log("Copied to clipboard." if copy_to_clipboard(TOKEN_SNIPPET) else "Copy the snippet above manually.")
        T.log("Open https://discord.com/app in your browser, press F12 (Ctrl+Shift+I, Cmd+Option+I on a Mac), open Console, paste, press Enter.")
        T.log("A browser may refuse the paste until you type: allow pasting.")
        T.log("The snippet copies your token to the clipboard itself. Come back here and paste it below.")
    else:
        T.log("Paste your Discord account authorization token:")
    for _ in range(3):
        try:
            raw = masked_input(f"  {T.COLOR_MUTED}token:{T.COLOR_RESET} ")
        except EOFError:
            return ""
        if not raw.strip():
            return ""
        val, problem = clean_token(raw)
        if val:
            return val
        T.failure("token", problem)
    return ""


def _account_menu(title: str, accounts: list[dict[str, Any]], start: int = 0, current_id: str = "") -> int | None:
    rows = []
    for acc in accounts:
        tag = "current" if current_id and acc["id"] == current_id else (acc["problem"] or ("BadgeMaxxer" if acc.get("shared") else ""))
        rows.append(account_title(acc) + (f"  ·  {tag}" if tag else ""))
    return arrow_menu(title, rows, start=start)


def add_and_save_account(props_b64: str, T: _Terminal, current_id: str = "") -> dict[str, Any] | None:
    token = ask_token_value(props_b64, T)
    if not token:
        T.failure("token", "No token entered, nothing was added.")
        return None
    sid = extract_account_snowflake(token)
    if current_id and sid != current_id:
        T.failure("token", f"That token belongs to another account (ID {sid}), nothing was changed.")
        return None
    T.log("checking the token...")
    name, problem = fetch_account_name(token, props_b64)
    if problem == "token rejected":
        T.failure("token", "Discord rejected that token, nothing was added.")
        return None
    if problem:
        T.warning("token", f"Could not verify the token ({problem}), saving it anyway.")
    target = write_slot(sid, token, name)
    title = name or f"ID {sid}"
    T.success("account", f"Saved {title}")
    return {"path": target, "id": sid, "token": token, "name": name, "problem": problem}


def _unlink_if_exists(path: Path) -> None:
    try:
        path.unlink()
    except OSError:
        pass


def _clear_last_if_matches(last_file: Path, sid: str) -> None:
    try:
        if not sid or last_file.read_text(encoding="utf-8").strip() == sid:
            last_file.unlink()
    except OSError:
        pass


def server_mode_accounts() -> set[str]:
    try:
        data = json.loads((REPO_ROOT / "Server" / "server.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return set()
    accounts = data.get("accounts") if isinstance(data, dict) else None
    if not isinstance(accounts, list):
        return set()
    return {str(a["id"]) for a in accounts if isinstance(a, dict) and a.get("id")}


GITHUB_FIELDS = ("github_user", "github_token", "github_refresh_token")
STREAMER_TOKEN_FILE = STREAMER_DIR / "streamertoken2.json"


def _discard(ss, name: str, slot: str, stored: str, label: str, warnings: list[str]) -> None:
    if ss and ss.discard(name, slot) is False and ss.is_protected(stored):
        warnings.append(f"could not clear keyring entry {label} (keyring locked?)")


def _keep_github_only(path: Path) -> None:
    data = read_slot(path)
    kept = {k: data[k] for k in GITHUB_FIELDS if isinstance(data.get(k), str) and data[k]}
    if not kept.get("github_token"):
        _unlink_if_exists(path)
        return
    tmp = path.with_name(path.name + ".tmp")
    try:
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(kept, indent=2))
        os.replace(tmp, path)
    except OSError:
        _unlink_if_exists(tmp)
        _unlink_if_exists(path)


def _drop_streamer_token(sid: str = "") -> None:
    if not sid or extract_account_snowflake(str(read_slot(STREAMER_TOKEN_FILE).get("token") or "")) == sid:
        _unlink_if_exists(STREAMER_TOKEN_FILE)


def _forget_account_everywhere(sid: str) -> list[str]:
    warnings: list[str] = []
    ss = _load_secret_store()
    secret_fields = ("token", "cookie", "analytics_token", "github_token", "github_refresh_token", "fingerprint")
    # 1. Streamer slot + keyring
    own = ACCOUNTS_DIR / f"{sid}.json"
    _discard(ss, "token", f"streamer_{sid}", str(read_slot(own).get("token") or ""), f"streamer_{sid}", warnings)
    _unlink_if_exists(own)
    _clear_last_if_matches(LAST_ACCOUNT_FILE, sid)
    _drop_streamer_token(sid)
    # 2. BadgeMaxxer main session.json / accounts/<sid>.json + keyring
    main_slots = shared_main_slots()
    for main_path in main_slots:
        tok = read_slot_token(main_path)
        msid = extract_account_snowflake(tok)
        stored = read_slot(main_path)
        if not tok:
            raw_id = str(stored.get("id") or stored.get("user_id") or "")
            stored_tok = str(stored.get("token") or "")
            if raw_id:
                msid = raw_id
            elif main_path == MAIN_SESSION_FILE and ss and stored_tok and ss.is_protected(stored_tok):
                warnings.append("session.json could not be checked because the keyring is locked")
                continue
        if not msid:
            msid = "" if main_path == MAIN_SESSION_FILE else main_path.stem
        if msid != sid:
            continue
        slot = "" if main_path == MAIN_SESSION_FILE else main_path.stem
        for k in secret_fields:
            if main_path == MAIN_SESSION_FILE and k in GITHUB_FIELDS:
                continue
            _discard(ss, k, slot, str(stored.get(k) or ""), k, warnings)
        if main_path == MAIN_SESSION_FILE:
            _keep_github_only(main_path)
        else:
            _unlink_if_exists(main_path)
    _clear_last_if_matches(MAIN_ACCOUNTS_DIR / ".last", sid)
    # 3. GameTime slots + state files + keyring
    gt_dir = REPO_ROOT / "GameTime"
    gt_accounts = gt_dir / "accounts"
    _discard(ss, "token", f"gametime_{sid}", str(read_slot(gt_accounts / f"{sid}.json").get("token") or ""), f"gametime_{sid}", warnings)
    legacy_gt = gt_dir / "StandInsTermuxToken.json"
    if legacy_gt.is_file():
        ltok = read_slot_token(legacy_gt)
        if extract_account_snowflake(ltok) == sid:
            _discard(ss, "token", "StandInsTermuxToken", str(read_slot(legacy_gt).get("token") or ""), "StandInsTermuxToken", warnings)
            _unlink_if_exists(legacy_gt)
    _unlink_if_exists(gt_accounts / f"{sid}.json")
    _unlink_if_exists(gt_accounts / f"{sid}.state.json")
    _unlink_if_exists(gt_dir / f"gametime_mobile_{sid}.json")
    _clear_last_if_matches(gt_accounts / ".last", sid)
    return warnings


def forget_all_accounts_everywhere() -> list[str]:
    warnings: list[str] = []
    ss = _load_secret_store()
    secret_fields = ("token", "cookie", "analytics_token", "github_token", "github_refresh_token", "fingerprint")
    # Streamer
    for p in account_slots():
        _discard(ss, "token", f"streamer_{p.stem}", str(read_slot(p).get("token") or ""), f"streamer_{p.stem}", warnings)
        _unlink_if_exists(p)
    _unlink_if_exists(LAST_ACCOUNT_FILE)
    _drop_streamer_token()
    # BadgeMaxxer main
    for p in shared_main_slots():
        slot = "" if p == MAIN_SESSION_FILE else p.stem
        stored = read_slot(p)
        for k in secret_fields:
            _discard(ss, k, slot, str(stored.get(k) or ""), k, warnings)
        _unlink_if_exists(p)
    _unlink_if_exists(MAIN_ACCOUNTS_DIR / ".last")
    # GameTime
    gt_dir = REPO_ROOT / "GameTime"
    gt_accounts = gt_dir / "accounts"
    try:
        for p in gt_accounts.glob("*.json"):
            if not p.name.endswith(".state.json"):
                _discard(ss, "token", f"gametime_{p.stem}", str(read_slot(p).get("token") or ""), f"gametime_{p.stem}", warnings)
            _unlink_if_exists(p)
    except OSError:
        pass
    legacy_gt = gt_dir / "StandInsTermuxToken.json"
    _discard(ss, "token", "StandInsTermuxToken", str(read_slot(legacy_gt).get("token") or ""), "StandInsTermuxToken", warnings)
    _unlink_if_exists(legacy_gt)
    try:
        for p in gt_dir.glob("gametime_mobile_*.json"):
            _unlink_if_exists(p)
    except OSError:
        pass
    _unlink_if_exists(gt_accounts / ".last")
    return warnings


def forget_account_flow(props_b64: str, T: _Terminal) -> None:
    accounts = list_accounts(props_b64)
    if not accounts:
        T.warning("account", "No saved accounts found.")
        return
    rows = [account_title(a) + (f"  ·  {a['problem'] or ('BadgeMaxxer' if a.get('shared') else '')}" if (a["problem"] or a.get("shared")) else "") for a in accounts]
    rows.append(FORGET_ALL_ACCOUNTS_MENU)
    pick = arrow_menu("Forget which account?", rows)
    if pick is None:
        return
    if pick == len(accounts):
        srv = server_mode_accounts()
        if srv:
            T.warning("account", f"the server mode streams with {', '.join(sorted(srv))}, remove them there first: badgemaxxer remove-account <id>")
            return
        if arrow_menu("Wipe ALL saved accounts & tokens across BadgeMaxxer, Streamer, and GameTime?", ["No, keep them", "Yes, wipe ALL tokens"]) != 1:
            return
        warnings = forget_all_accounts_everywhere()
        for msg in warnings:
            T.warning("account", msg)
        if warnings:
            T.warning("account", "Wiped local files, but some keyring entries could not be cleared (unlock keyring and retry).")
        else:
            T.success("account", "Wiped all saved accounts and tokens everywhere.")
        return
    acc = accounts[pick]
    title = account_title(acc)
    if acc["id"] and acc["id"] in server_mode_accounts():
        T.warning("account", f"the server mode streams with {title}, remove it there first: badgemaxxer remove-account {acc['id']}")
        return
    if arrow_menu(f"Forget {title} everywhere (BadgeMaxxer, Streamer, GameTime)?", ["No, keep it", f"Yes, forget {title}"]) != 1:
        return
    warnings = _forget_account_everywhere(acc["id"])
    if warnings:
        for msg in warnings:
            T.warning("account", msg)
        T.warning("account", f"Forgot {title} partially (see keyring warnings above).")
    else:
        T.success("account", f"Forgot {title} everywhere.")


def manage_accounts_flow(props_b64: str, T: _Terminal) -> dict[str, Any] | None:
    while True:
        draw_header(MANAGE_ACCOUNTS_MENU)
        accounts = list_accounts(props_b64)
        T.log(f"Saved accounts: {len(accounts)}")
        print()
        options = [
            SWITCH_ACCOUNT_MENU,
            ADD_ACCOUNT_MENU,
            REFRESH_TOKEN_MENU,
            FORGET_ACCOUNT_MENU,
            "Back",
        ]
        choice = arrow_menu(MANAGE_ACCOUNTS_MENU, options)
        if choice is None or options[choice] == "Back":
            return None
        picked = options[choice]
        if picked == SWITCH_ACCOUNT_MENU:
            if not accounts:
                T.warning("account", f"No saved accounts yet, use '{ADD_ACCOUNT_MENU}'.")
                continue
            last = read_last_account()
            start = next((i for i, a in enumerate(accounts) if a["id"] == last), 0)
            pick = _account_menu("Switch to", accounts, start=start)
            if pick is not None:
                return accounts[pick]
        elif picked == ADD_ACCOUNT_MENU:
            acc = add_and_save_account(props_b64, T)
            if acc and arrow_menu("Use it now?", [f"Use {account_title(acc)}", "Back to Manage Accounts"]) == 0:
                return acc
        elif picked == REFRESH_TOKEN_MENU:
            if not accounts:
                T.warning("account", "No saved accounts to refresh.")
                continue
            pick = _account_menu("Refresh which account?", accounts)
            if pick is None:
                continue
            acc = add_and_save_account(props_b64, T, current_id=accounts[pick]["id"])
            if acc and arrow_menu("Use it now?", [f"Use {account_title(acc)}", "Back to Manage Accounts"]) == 0:
                return acc
        elif picked == FORGET_ACCOUNT_MENU:
            forget_account_flow(props_b64, T)


def select_account_flow(props_b64: str, T: _Terminal) -> dict[str, Any] | None:
    while True:
        draw_header("Accounts")
        accounts = list_accounts(props_b64)
        if not accounts:
            return add_and_save_account(props_b64, T)
        last = read_last_account()
        start = next((i for i, a in enumerate(accounts) if a["id"] == last), 0)
        rows = [account_title(a) + (f"  ·  {a['problem']}" if a["problem"] else "") for a in accounts]
        rows += [ADD_ACCOUNT_MENU, MANAGE_ACCOUNTS_MENU]
        pick = arrow_menu("Who is streaming today?", rows, start=start)
        if pick is None:
            return None
        if pick < len(accounts):
            return accounts[pick]
        if rows[pick] == ADD_ACCOUNT_MENU:
            acc = add_and_save_account(props_b64, T)
            if acc:
                return acc
        else:
            chosen = manage_accounts_flow(props_b64, T)
            if chosen:
                return chosen


def import_legacy_token() -> None:
    # a token typed at the old token question becomes a saved account
    tok, _ = clean_token(str(read_slot(STREAMER_TOKEN_FILE).get("token") or ""))
    sid = extract_account_snowflake(tok)
    if not tok or not sid.isdigit():
        return
    target = ACCOUNTS_DIR / f"{sid}.json"
    if read_slot_token(target) != tok:
        try:
            write_slot(sid, tok, str(read_slot(target).get("name") or ""))
        except OSError:
            return
    if not read_last_account():
        write_last_account(sid)
    _unlink_if_exists(STREAMER_TOKEN_FILE)


def drop_rejected(token: str, T: _Terminal) -> None:
    sid = extract_account_snowflake(token)
    path = ACCOUNTS_DIR / f"{sid}.json"
    # a slot that was refreshed in the meantime holds another token and stays
    if not sid.isdigit() or not token or read_slot_token(path) != token:
        return
    warnings: list[str] = []
    _discard(_load_secret_store(), "token", f"streamer_{sid}", str(read_slot(path).get("token") or ""), f"streamer_{sid}", warnings)
    for msg in warnings:
        T.warning("account", msg)
    _unlink_if_exists(path)
    _clear_last_if_matches(LAST_ACCOUNT_FILE, sid)


def last_account() -> dict[str, Any] | None:
    sid = read_last_account()
    if not sid:
        return None
    for path in [ACCOUNTS_DIR / f"{sid}.json", *shared_main_slots()]:
        tok = read_slot_token(path)
        if tok and extract_account_snowflake(tok) == sid:
            return {"id": sid, "token": tok}
    return None


EXIT_CANCELLED, EXIT_FAILED, EXIT_NO_LAST = 4, 3, 5


def main() -> int:
    parser = argparse.ArgumentParser(description="Discord login & multi-account helper for Streamer.js")
    parser.add_argument("--out", help="File path to write the selected token to")
    parser.add_argument("--manage", action="store_true", help="Open Manage Accounts directly")
    parser.add_argument("--last", action="store_true", help="Write the token of the last used account without asking")
    parser.add_argument("--drop", action="store_true", help="Forget the saved account whose token (read from stdin) Discord rejected")
    parser.add_argument("--keep-screen", action="store_true", help="Do not clear the screen, the messages above it still matter")
    args = parser.parse_args()
    global _HEADER_DRAWN
    _HEADER_DRAWN = _HEADER_DRAWN or args.keep_screen

    T = _Terminal()
    if args.drop:
        drop_rejected(sys.stdin.readline().strip(), T)
        return 0
    try:
        import_legacy_token()
    except Exception:
        pass
    if args.last:
        chosen = last_account()
        if not chosen:
            return EXIT_NO_LAST
        if args.out:
            _write_token_out(Path(args.out), chosen["token"])
        return 0

    props_b64, _ = assemble_super_properties(str(uuid.uuid4()), str(uuid.uuid4()))
    try:
        if args.manage and not args.out:
            manage_accounts_flow(props_b64, T)
            return 0
        chosen = manage_accounts_flow(props_b64, T) if args.manage else None
        if not chosen:
            chosen = select_account_flow(props_b64, T)
    except (EOFError, KeyboardInterrupt):
        print()
        return EXIT_CANCELLED
    except Exception as exc:
        T.failure("accounts", f"the account helper stopped: {exc}")
        return EXIT_FAILED

    if not chosen or not chosen.get("token"):
        return EXIT_CANCELLED

    write_last_account(chosen["id"])
    T.success("account", f"Using {account_title(chosen)}")
    if args.out:
        _write_token_out(Path(args.out), chosen["token"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
