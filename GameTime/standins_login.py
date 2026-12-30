#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import getpass
import http.server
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
from pathlib import Path
from typing import Any

_USE_COLOR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
ANSI_RESET = "\x1b[0m" if _USE_COLOR else ""
GOLD = "\x1b[38;2;237;203;64m" if _USE_COLOR else ""
GOLD_BOLD = "\x1b[1;38;2;237;203;64m" if _USE_COLOR else ""
GOLD_DIM = "\x1b[38;2;201;164;14m" if _USE_COLOR else ""
MUTED = "\x1b[90m" if _USE_COLOR else ""
GREEN = "\x1b[92m" if _USE_COLOR else ""
RED = "\x1b[91m" if _USE_COLOR else ""
WHITE = "\x1b[37m" if _USE_COLOR else ""
ESC_SEQ_TIMEOUT = 0.05

def _ansi_strip(text: str) -> str:
    return re.sub(r"\x1b\[[0-9;]*m", "", text)

def _ui_info(msg: str) -> None:
    print(f"  {MUTED}·{ANSI_RESET} {msg}", flush=True)

def _ui_ok(msg: str) -> None:
    print(f"  {GREEN}✓{ANSI_RESET} {msg}", flush=True)

def _ui_err(msg: str) -> None:
    print(f"  {RED}✗{ANSI_RESET} {msg}", flush=True)

def _draw_header(subtitle: str = "Stand-ins · Multi-account") -> None:
    cols = shutil.get_terminal_size((60, 24)).columns
    width = max(28, min(56, cols - 4))
    rule = "─" * width
    print()
    print(f"  {GOLD_BOLD}BadgeMaxxer{ANSI_RESET}  {MUTED}{subtitle}{ANSI_RESET}")
    print(f"  {GOLD_DIM}{rule}{ANSI_RESET}")

def _prompt_text(label: str) -> str:
    return input(f"  {GOLD}›{ANSI_RESET} {label}").strip()

def _prompt_secret(label: str) -> str:
    return getpass.getpass(f"  {GOLD}›{ANSI_RESET} {label}")

def _read_key() -> str:
    if os.name == "nt":
        import msvcrt
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            nxt = msvcrt.getwch()
            return {"H": "up", "P": "down", "M": "right", "K": "left"}.get(nxt, "")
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
        tty.setraw(fd)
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

def arrow_menu(title: str, options: list[str], start: int = 0, allow_back: bool = True) -> int | None:
    n = len(options)
    if n == 0:
        return None
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(f"  {title}")
        for i, opt in enumerate(options, 1):
            print(f"    {i}. {_ansi_strip(opt)}")
        raw = input("  › ").strip()
        return int(raw) - 1 if raw.isdecimal() and 1 <= int(raw) <= n else None

    sel = start if 0 <= start < n else 0
    rows = shutil.get_terminal_size((80, 24)).lines
    view = min(n, max(3, rows - 6))
    off = max(0, min(sel - view // 2, n - view))
    hint = "↑/↓ move · enter select" + (" · esc back" if allow_back else "")

    def paint(first: bool) -> None:
        buf: list[str] = []
        if not first:
            buf.append(f"\x1b[{view}A")
        room = max(20, shutil.get_terminal_size((80, 24)).columns - 8)
        for i in range(off, off + view):
            plain = _ansi_strip(options[i])
            opt = options[i] if len(plain) <= room else plain[: room - 1] + "…"
            more = ""
            if view < n:
                if i == off and off > 0:
                    more = f" {MUTED}▲{ANSI_RESET}"
                elif i == off + view - 1 and off + view < n:
                    more = f" {MUTED}▼{ANSI_RESET}"
            if i == sel:
                buf.append(f"\r\x1b[2K   {GOLD_BOLD}› {opt}{ANSI_RESET}{more}\n")
            else:
                buf.append(f"\r\x1b[2K     {WHITE}{opt}{ANSI_RESET}{more}\n")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()

    sys.stdout.write("\x1b[?25l")
    sys.stdout.write(f"\n  {GOLD_BOLD}{title}{ANSI_RESET}  {MUTED}{hint}{ANSI_RESET}\n")
    paint(True)
    try:
        while True:
            key = _read_key()
            if key in ("up", "k"):
                sel = (sel - 1) % n
            elif key in ("down", "j"):
                sel = (sel + 1) % n
            elif key == "enter":
                return sel
            elif key in ("esc", "q") and allow_back:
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


GAME_TIME_DIR = Path(__file__).resolve().parent
REPO_ROOT = GAME_TIME_DIR.parent
LIB_DIR = REPO_ROOT / "lib"
MAIN_SESSION_FILE = REPO_ROOT / "session.json"
ACCOUNTS_DIR = GAME_TIME_DIR / "accounts"
LAST_ACCOUNT_FILE = ACCOUNTS_DIR / ".last"
LEGACY_TOKEN_FILE = GAME_TIME_DIR / "StandInsTermuxToken.json"
HOME_TOKEN_FILE = Path.home() / ".toker-token-2"
HOME_STATE_FILE = Path.home() / ".toker-gametime2-state.json"

UPSTREAM_METRICS_URL = "https://cordapi.dolfi.es/api/v2/properties/windows"
DISCORD_USERS_ME_URL = "https://discord.com/api/v9/users/@me"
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

_TOKEN_SHAPE = re.compile(r"[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}")
_PASTE_NOISE = re.compile(r"\x1b\[20[01]~|[\u200b-\u200f\ufeff]")

def _load_secret_store():
    if (LIB_DIR / "secret_store.py").is_file():
        try:
            sys.path.insert(0, str(LIB_DIR))
            import secret_store
            return secret_store
        except Exception:
            return None
    return None

def extract_account_snowflake(auth_token: str) -> str:
    try:
        prefix = auth_token.split(".", 1)[0]
        padding = "=" * (-len(prefix) % 4)
        return base64.b64decode(prefix + padding).decode("utf-8")
    except Exception:
        return ""

def clean_token(raw: str) -> tuple[str, str]:
    val = _PASTE_NOISE.sub("", raw).strip().strip("\"'`").strip()
    val = re.sub(r"(?i)^(authorization\s*:\s*|bearer\s+)", "", val).strip().strip("\"'`")
    if "webpackChunk" in val or val.startswith("copy("):
        return "", "That is the console snippet, not the token. Run it in Discord console first."
    if not _TOKEN_SHAPE.fullmatch(val) or not extract_account_snowflake(val).isdigit():
        return "", "That does not look like a Discord token (three dot-separated parts, no spaces)."
    return val, ""

def _write_json_secure(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        if os.name != "nt":
            os.fchmod(fh.fileno(), 0o600)
        json.dump(data, fh, indent=2)
        fh.flush()
        os.fsync(fh.fileno())
    ss = _load_secret_store()
    if os.name == "nt" and ss is not None:
        try:
            ss.restrict_file(tmp, force=True)
        except Exception:
            pass
    os.replace(tmp, path)

def read_token_file(path: Path) -> str:
    if not path.is_file():
        return ""
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return ""
    if not isinstance(data, dict):
        return ""
    stored = str(data.get("token") or "").strip()
    if not stored:
        return ""
    ss = _load_secret_store()
    if ss is not None:
        try:
            if ss.is_protected(stored):
                return str(ss.reveal("token", stored) or "").strip()
        except Exception:
            return ""
    val, _ = clean_token(stored)
    return val

def save_account(user_id: str, username: str, token: str) -> Path:
    ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)
    path = ACCOUNTS_DIR / f"{user_id}.json"
    stored = token
    ss = _load_secret_store()
    if ss is not None:
        try:
            stored = ss.protect("token", token, f"gametime_{user_id}")
        except Exception:
            stored = token
    _write_json_secure(path, {"id": user_id, "username": username, "token": stored})
    LAST_ACCOUNT_FILE.write_text(user_id, encoding="utf-8")
    return path

def delete_account(user_id: str) -> None:
    path = ACCOUNTS_DIR / f"{user_id}.json"
    ss = _load_secret_store()
    if ss is not None:
        try:
            ss.discard("token", f"gametime_{user_id}")
        except Exception:
            pass
    for target in (path, ACCOUNTS_DIR / f"{user_id}.state.json"):
        try:
            target.unlink()
        except OSError:
            pass
    if LAST_ACCOUNT_FILE.is_file() and LAST_ACCOUNT_FILE.read_text(encoding="utf-8").strip() == user_id:
        try:
            LAST_ACCOUNT_FILE.unlink()
        except OSError:
            pass

def list_accounts() -> list[dict[str, str]]:
    if not ACCOUNTS_DIR.is_dir():
        return []
    out: list[dict[str, str]] = []
    for p in sorted(ACCOUNTS_DIR.glob("*.json")):
        if p.name.endswith(".state.json"):
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8-sig"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        uid = str(data.get("id") or p.stem).strip()
        if not uid.isdigit():
            continue
        tok = read_token_file(p)
        stored = str(data.get("token") or "")
        ss = _load_secret_store()
        locked = not tok and ss is not None and ss.is_protected(stored)
        if not tok and not locked:
            continue
        out.append({"id": uid, "username": str(data.get("username") or uid), "token": tok, "problem": "keyring locked" if locked else ""})
    return out

def fetch_me(token: str, props_b64: str) -> tuple[dict[str, Any] | None, int]:
    req = urllib.request.Request(
        DISCORD_USERS_ME_URL,
        headers={
            "authorization": token,
            "user-agent": USER_AGENT_IDENTIFIER,
            "x-super-properties": props_b64,
            "x-discord-locale": CLIENT_LOCALE,
            "x-discord-timezone": CLIENT_TIMEZONE,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if resp.status != 200:
                return None, resp.status
            return json.loads(resp.read().decode("utf-8")), 200
    except urllib.error.HTTPError as exc:
        return None, exc.code
    except Exception:
        return None, 0


def _rejected(status: int) -> bool:
    return status in (401, 403)


def _reach_text(status: int) -> str:
    return f"Discord answered HTTP {status}" if status else "no connection to Discord"

def generate_fallback_properties() -> dict[str, Any]:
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

def assemble_super_properties() -> str:
    try:
        req = urllib.request.Request(
            UPSTREAM_METRICS_URL,
            method="POST",
            data=b"{}",
            headers={"content-type": "application/json", "user-agent": USER_AGENT_IDENTIFIER},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            props = json.loads(resp.read().decode("utf-8"))["properties"]
        if not isinstance(props, dict):
            raise ValueError("properties is not an object")
    except Exception:
        props = generate_fallback_properties()
    props["client_launch_id"] = str(uuid.uuid4())
    props["launch_signature"] = str(uuid.uuid4())
    props["client_heartbeat_session_id"] = str(uuid.uuid4())
    return base64.b64encode(json.dumps(props, separators=(",", ":")).encode("utf-8")).decode("ascii")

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

def _open_url(url: str) -> bool:
    if shutil.which("termux-open-url"):
        try:
            subprocess.Popen(["termux-open-url", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except OSError:
            pass
    try:
        return bool(webbrowser.open(url))
    except Exception:
        return False

def solve_captcha_locally(sitekey: str, rqdata: str = "", timeout: float = 240.0) -> str:
    result: dict[str, str] = {}
    page = (
        "<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
        "<title>Captcha</title>"
        "<body style='font-family:sans-serif;background:#111;color:#eee;display:flex;"
        "align-items:center;justify-content:center;height:100vh;margin:0;text-align:center'>"
        "<div><div id=c></div><p id=m>Solve the captcha.</p></div>"
        "<script>var KEY=" + json.dumps(sitekey).replace("</", "<\\/") + ",DATA=" + json.dumps(rqdata or "").replace("</", "<\\/") + ";"
        "function ready(){var id=hcaptcha.render('c',{sitekey:KEY,theme:'dark',callback:function(t){"
        "fetch('/token',{method:'POST',body:JSON.stringify({token:t})}).then(function(){"
        "document.getElementById('m').textContent='Done, you can close this tab.'})}});"
        "if(DATA){try{hcaptcha.setData(id,{rqdata:DATA})}catch(e){}}}</script>"
        "<script src='https://js.hcaptcha.com/1/api.js?render=explicit&onload=ready' async defer></script>"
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
    opened = _open_url(url)
    where = "opened in your browser" if opened else "open it in a browser on this device"
    _ui_info(f"Captcha page: {GOLD}{url}{ANSI_RESET} {MUTED}({where}, waiting up to {int(timeout)}s){ANSI_RESET}")
    deadline = time.time() + timeout
    while time.time() < deadline and not result.get("token"):
        time.sleep(0.3)
    time.sleep(0.3)
    server.shutdown()
    server.server_close()
    return result.get("token", "")

def _login_error_text(status: int, body: dict[str, Any]) -> str:
    found: list[str] = []

    def walk(node: Any) -> None:
        if isinstance(node, dict):
            if isinstance(node.get("message"), str) and node["message"]:
                found.append(node["message"])
            for v in node.values():
                if isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(node, list):
            for v in node:
                walk(v)

    walk(body.get("errors") or {})
    text = "; ".join(dict.fromkeys(found)) or str(body.get("message") or "")
    if status == 429:
        wait = body.get("retry_after")
        return f"Rate limited by Discord, wait {wait}s and try again." if wait else "Rate limited by Discord, try again soon."
    return text or f"Discord refused the login (HTTP {status})."

def discord_login(email: str, password: str, props_b64: str, cookie: str) -> str:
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
            fp = str(json.loads(resp.read().decode("utf-8")).get("fingerprint") or "")
        if fp:
            base["x-fingerprint"] = fp
    except Exception:
        pass

    def post(url: str, payload: dict[str, Any], extra: dict[str, str] | None = None) -> tuple[int, dict[str, Any]]:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            method="POST",
            headers={**base, **(extra or {})},
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                status, raw = resp.status, resp.read()
        except urllib.error.HTTPError as exc:
            status, raw = exc.code, exc.read()
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            body = {}
        return status, body if isinstance(body, dict) else {}

    payload = {"login": email, "password": password, "undelete": False, "login_source": None, "gift_code_sku_id": None}
    status, body = post(DISCORD_LOGIN_URL, payload)

    if "captcha_key" in body and body.get("captcha_sitekey"):
        if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
            raise RuntimeError("Discord wants a captcha type this script cannot show; use the token option.")
        solved = solve_captcha_locally(str(body["captcha_sitekey"]), str(body.get("captcha_rqdata") or ""))
        if not solved:
            raise RuntimeError("Captcha not solved in time.")
        extra = {"x-captcha-key": solved}
        if body.get("captcha_rqtoken"):
            extra["x-captcha-rqtoken"] = str(body["captcha_rqtoken"])
        status, body = post(DISCORD_LOGIN_URL, payload, extra)

    if body.get("mfa") and body.get("ticket"):
        if not body.get("totp"):
            raise RuntimeError("Non-TOTP 2FA is not supported; use the token option.")
        ticket = str(body["ticket"])
        for _ in range(3):
            raw_code = _prompt_text("2FA code (blank to cancel): ")
            if not raw_code:
                return ""
            code = re.sub(r"\D", "", raw_code)
            if len(code) != 6:
                _ui_err("2FA code must be 6 digits.")
                continue
            status, body = post(DISCORD_MFA_URL, {"code": code, "ticket": ticket, "login_source": None, "gift_code_sku_id": None})
            if body.get("token"):
                break
            _ui_err(_login_error_text(status, body))
        else:
            raise RuntimeError("2FA code was not accepted.")

    token = str(body.get("token") or "")
    if not token:
        raise RuntimeError(_login_error_text(status, body))
    val, problem = clean_token(token)
    if not val:
        raise RuntimeError(f"Unexpected token format: {problem}")
    return val

def prompt_add_account(props_b64: str) -> dict[str, str] | None:
    idx = arrow_menu(
        "Add account",
        [
            "Email and password",
            "Paste a token",
            "Show Discord console snippet, then paste token",
            f"{MUTED}Back{ANSI_RESET}",
        ],
        start=0,
    )
    if idx is None or idx == 3:
        return None
    choice = str(idx + 1)
    token = ""
    if choice == "1":
        cookie = fetch_base_cookies()
        for _ in range(3):
            email = _prompt_text("Email (blank to go back): ")
            if not email:
                return None
            password = _prompt_secret("Password: ")
            if not password:
                return None
            _ui_info("Logging in...")
            try:
                token = discord_login(email, password, props_b64, cookie)
                if not token:
                    return None
                break
            except Exception as exc:
                _ui_err(f"login · {exc}")
            finally:
                password = ""
    else:
        if choice == "3":
            print(f"\n  {MUTED}Run this in Discord browser console (F12 → Console):{ANSI_RESET}")
            print(f"  {GOLD}{TOKEN_SNIPPET}{ANSI_RESET}\n")
        for _ in range(3):
            raw = _prompt_secret("Token (blank to go back): ")
            if not raw.strip():
                return None
            val, problem = clean_token(raw)
            if val:
                token = val
                break
            _ui_err(f"token · {problem}")
    if not token:
        return None
    me, status = fetch_me(token, props_b64)
    if not me or not me.get("id"):
        _ui_err("login · token rejected by Discord" if _rejected(status) else f"login · could not check the token ({_reach_text(status)}), nothing was saved, try again")
        return None
    uid = str(me["id"])
    uname = str(me.get("global_name") or me.get("username") or uid)
    save_account(uid, uname, token)
    _ui_ok(f"account · saved {GOLD}{uname}{ANSI_RESET} {MUTED}({uid}){ANSI_RESET}")
    return {"id": uid, "username": uname, "token": token}

def _import_if_valid(path: Path, props_b64: str) -> dict[str, str] | None:
    tok = read_token_file(path)
    if not tok:
        return None
    me, _ = fetch_me(tok, props_b64)
    if not me or not me.get("id"):
        return None
    uid = str(me["id"])
    uname = str(me.get("global_name") or me.get("username") or uid)
    save_account(uid, uname, tok)
    return {"id": uid, "username": uname, "token": tok}

def _import_home_token(props_b64: str) -> None:
    # standalone 1.4.3 kept one plaintext token and its progress in the home folder
    try:
        raw = HOME_TOKEN_FILE.read_text(encoding="utf-8-sig")
    except OSError:
        return
    tok, _ = clean_token(raw)
    known = {a["id"]: a for a in list_accounts()}
    sid = extract_account_snowflake(tok)
    if tok and sid in known:
        uid = sid
    elif tok:
        me, status = fetch_me(tok, props_b64)
        if not me or not me.get("id"):
            if not _rejected(status):
                return
            uid = ""
        else:
            uid = str(me["id"])
            uname = str(me.get("global_name") or me.get("username") or uid)
            save_account(uid, uname, tok)
            _ui_info(f"imported {GOLD}{uname}{ANSI_RESET} {MUTED}from {HOME_TOKEN_FILE}{ANSI_RESET}")
    else:
        uid = ""
    target = ACCOUNTS_DIR / f"{uid}.state.json"
    if uid and HOME_STATE_FILE.is_file() and not target.exists():
        try:
            ACCOUNTS_DIR.mkdir(parents=True, exist_ok=True)
            os.replace(HOME_STATE_FILE, target)
        except OSError:
            pass
    try:
        HOME_TOKEN_FILE.unlink()
    except OSError:
        pass


def pick_account(props_b64: str) -> dict[str, str] | None:
    _draw_header("Stand-ins · Multi-account")
    _import_home_token(props_b64)
    rejected: set[str] = set()
    if not list_accounts():
        for src in (MAIN_SESSION_FILE, LEGACY_TOKEN_FILE):
            imported = _import_if_valid(src, props_b64)
            if imported:
                _ui_info(f"imported {GOLD}{imported['username']}{ANSI_RESET} {MUTED}from {src.name}{ANSI_RESET}")
                break

    while True:
        accounts = list_accounts()
        if not accounts:
            return prompt_add_account(props_b64)
        last_id = LAST_ACCOUNT_FILE.read_text(encoding="utf-8").strip() if LAST_ACCOUNT_FILE.is_file() else ""
        default_idx = next((i for i, a in enumerate(accounts) if a["id"] == last_id), 0)
        options = [
            f"{a['username']} {MUTED}({a['id']}){ANSI_RESET}" + (f"  {GREEN}(last){ANSI_RESET}" if a["id"] == last_id else "")
            + (f"  {RED}({a['problem'] or 'token rejected'}){ANSI_RESET}" if a.get("problem") or a["id"] in rejected else "")
            for a in accounts
        ]
        add_idx = len(options)
        forget_idx = add_idx + 1
        exit_idx = forget_idx + 1
        options.append(f"{GOLD}+ Add account{ANSI_RESET}")
        options.append(f"{MUTED}- Forget account{ANSI_RESET}")
        options.append(f"{MUTED}Exit{ANSI_RESET}")
        sel = arrow_menu("Stand-ins accounts", options, start=default_idx)
        if sel is None or sel == exit_idx:
            return None
        if sel == add_idx:
            acc = prompt_add_account(props_b64)
            if acc:
                return acc
            continue
        if sel == forget_idx:
            del_opts = [f"{a['username']} {MUTED}({a['id']}){ANSI_RESET}" for a in accounts]
            del_opts.append(f"{MUTED}Back{ANSI_RESET}")
            del_sel = arrow_menu("Forget account", del_opts, start=0)
            if del_sel is not None and del_sel < len(accounts):
                target = accounts[del_sel]
                confirm = arrow_menu(
                    f"Forget {target['username']}?",
                    ["Cancel", f"{RED}Forget account{ANSI_RESET}"],
                    start=0,
                )
                if confirm == 1:
                    delete_account(target["id"])
                    _ui_ok(f"removed {target['username']}")
            continue
        chosen = accounts[sel]
        if chosen.get("problem"):
            _ui_err(f"the token for {chosen['username']} is in the desktop keyring, unlock the keyring and pick it again.")
            continue
        me, status = fetch_me(chosen["token"], props_b64)
        if _rejected(status):
            rejected.add(chosen["id"])
            _ui_err(f"Discord rejected the saved token for {chosen['username']}, add the account again or forget it.")
            continue
        if not me:
            _ui_info(f"could not check {chosen['username']} right now ({_reach_text(status)}), starting anyway")
        LAST_ACCOUNT_FILE.write_text(chosen["id"], encoding="utf-8")
        return chosen

def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-account login helper for GameTime/StandInsTermux.js")
    parser.add_argument("--pick", help="Run interactive account picker and write {id, username, token, state_file} to this JSON path")
    args = parser.parse_args()

    props_b64 = assemble_super_properties()
    try:
        chosen = pick_account(props_b64)
    except (EOFError, KeyboardInterrupt):
        return 1
    if not chosen:
        return 1

    state_file = str(ACCOUNTS_DIR / f"{chosen['id']}.state.json")
    if args.pick:
        _write_json_secure(Path(args.pick), {**chosen, "state_file": state_file})
    else:
        _ui_ok(f"ready · {GOLD}{chosen['username']}{ANSI_RESET} {MUTED}({chosen['id']}) · state: {state_file}{ANSI_RESET}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
