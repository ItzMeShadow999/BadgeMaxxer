#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import getpass
import http.server
import json
import os
import re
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

GAME_TIME_DIR = Path(__file__).resolve().parent
REPO_ROOT = GAME_TIME_DIR.parent
LIB_DIR = REPO_ROOT / "lib"
MAIN_SESSION_FILE = REPO_ROOT / "session.json"
ACCOUNTS_DIR = GAME_TIME_DIR / "accounts"
LAST_ACCOUNT_FILE = ACCOUNTS_DIR / ".last"
LEGACY_TOKEN_FILE = GAME_TIME_DIR / "StandInsTermuxToken.json"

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
        if not tok:
            continue
        out.append({"id": uid, "username": str(data.get("username") or uid), "token": tok})
    return out

def fetch_me(token: str, props_b64: str) -> dict[str, Any] | None:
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
                return None
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None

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
    print(f"  · Captcha page: {url} ({where}, waiting up to {int(timeout)}s)", flush=True)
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
            code = re.sub(r"\D", "", input("  2FA code: "))
            if len(code) != 6:
                print("  ✗ 2FA code must be 6 digits.")
                continue
            status, body = post(DISCORD_MFA_URL, {"code": code, "ticket": ticket, "login_source": None, "gift_code_sku_id": None})
            if body.get("token"):
                break
            print(f"  ✗ {_login_error_text(status, body)}")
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
    print("\nAdd account:")
    print("  [1] Email and password")
    print("  [2] Paste a token")
    print("  [3] Show Discord console snippet, then paste token")
    choice = (input("Pick # [1]: ").strip() or "1")
    token = ""
    if choice == "1":
        cookie = fetch_base_cookies()
        for _ in range(3):
            email = input("  email: ").strip()
            if not email:
                return None
            password = getpass.getpass("  password: ")
            if not password:
                return None
            print("  · logging in...", flush=True)
            try:
                token = discord_login(email, password, props_b64, cookie)
                break
            except Exception as exc:
                print(f"  ✗ login · {exc}", flush=True)
            finally:
                password = ""
    else:
        if choice == "3":
            print(f"\nRun this in Discord browser console (F12 -> Console):\n  {TOKEN_SNIPPET}\n")
        for _ in range(3):
            raw = getpass.getpass("  token: ")
            if not raw.strip():
                return None
            val, problem = clean_token(raw)
            if val:
                token = val
                break
            print(f"  ✗ token · {problem}", flush=True)
    if not token:
        return None
    me = fetch_me(token, props_b64)
    if not me or not me.get("id"):
        print("  ✗ login · token rejected by Discord", flush=True)
        return None
    uid = str(me["id"])
    uname = str(me.get("global_name") or me.get("username") or uid)
    save_account(uid, uname, token)
    print(f"  ✓ account · saved {uname} ({uid})", flush=True)
    return {"id": uid, "username": uname, "token": token}

def _import_if_valid(path: Path, props_b64: str) -> dict[str, str] | None:
    tok = read_token_file(path)
    if not tok:
        return None
    me = fetch_me(tok, props_b64)
    if not me or not me.get("id"):
        return None
    uid = str(me["id"])
    uname = str(me.get("global_name") or me.get("username") or uid)
    save_account(uid, uname, tok)
    return {"id": uid, "username": uname, "token": tok}

def pick_account(props_b64: str) -> dict[str, str] | None:
    if not list_accounts():
        for src in (MAIN_SESSION_FILE, LEGACY_TOKEN_FILE):
            imported = _import_if_valid(src, props_b64)
            if imported:
                print(f"  · imported {imported['username']} from {src.name}", flush=True)
                break

    while True:
        accounts = list_accounts()
        if not accounts:
            return prompt_add_account(props_b64)
        last_id = LAST_ACCOUNT_FILE.read_text(encoding="utf-8").strip() if LAST_ACCOUNT_FILE.is_file() else ""
        default_idx = next((i + 1 for i, a in enumerate(accounts) if a["id"] == last_id), 1)
        print("\nStand-ins accounts:")
        for i, a in enumerate(accounts, 1):
            mark = " (last)" if a["id"] == last_id else ""
            print(f"  [{i}] {a['username']} ({a['id']}){mark}")
        print("  [a] Add account")
        print("  [d] Forget account")
        raw = (input(f"Pick [{default_idx}]: ").strip().lower() or str(default_idx))
        if raw == "a":
            acc = prompt_add_account(props_b64)
            if acc:
                return acc
            continue
        if raw == "d":
            num = input("  Number to forget: ").strip()
            if num.isdigit() and 1 <= int(num) <= len(accounts):
                target = accounts[int(num) - 1]
                delete_account(target["id"])
                print(f"  ✓ removed {target['username']}", flush=True)
            continue
        if raw.isdigit() and 1 <= int(raw) <= len(accounts):
            chosen = accounts[int(raw) - 1]
            me = fetch_me(chosen["token"], props_b64)
            if not me:
                print(f"  ✗ token for {chosen['username']} was rejected — please log in again.", flush=True)
                delete_account(chosen["id"])
                continue
            LAST_ACCOUNT_FILE.write_text(chosen["id"], encoding="utf-8")
            return chosen

def main() -> int:
    parser = argparse.ArgumentParser(description="Multi-account login helper for GameTime/StandInsTermux.js")
    parser.add_argument("--read", help="Read and reveal token from a JSON file and print to stdout")
    parser.add_argument("--pick", help="Run interactive account picker and write {id, username, token, state_file} to this JSON path")
    args = parser.parse_args()

    if args.read:
        tok = read_token_file(Path(args.read).expanduser())
        if tok:
            print(tok, end="")
            return 0
        return 1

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
        print(f"  ✓ ready · {chosen['username']} ({chosen['id']}) · state: {state_file}", flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
