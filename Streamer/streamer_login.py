#!/usr/bin/env python3
"""Standalone Discord login helper for Streamer.js, matching BadgeMaxxer.py."""
from __future__ import annotations

import argparse
import base64
import getpass
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.request
import uuid
import webbrowser
from pathlib import Path
from typing import Any

try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

CREDENTIALS_PATH = "token option"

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
        return "", ("That is the console snippet, not the token. Run it in the Discord console first "
                    "(a browser may ask you to type 'allow pasting'), then paste the token it copied.")
    if not _TOKEN_SHAPE.fullmatch(val) or not extract_account_snowflake(val).isdigit():
        return "", "That does not look like a Discord token (three parts separated by dots, no spaces)."
    return val, ""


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
    return (bool(os.environ.get("BROWSER")) or isinstance(browser, webbrowser.BackgroundBrowser)
            or not isinstance(browser, webbrowser.GenericBrowser))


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
    terminal.log(f"Captcha page: {url} ({where}, waiting up to {int(timeout)}s)")
    deadline = time.time() + timeout
    while time.time() < deadline and not result.get("token"):
        time.sleep(0.3)
    time.sleep(0.3)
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
        return (f"Discord blocked the request (HTTP 403, Cloudflare). Paste a cookie with cf_clearance in "
                f"'{CREDENTIALS_PATH}' or use a private window or fresh network, then try again.")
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
        fp_req = urllib.request.Request(DISCORD_EXPERIMENTS_URL,
                                        headers={k: v for k, v in base.items() if k != "content-type"})
        with urllib.request.urlopen(fp_req, timeout=15) as resp:
            fingerprint = str(json.loads(resp.read().decode("utf-8")).get("fingerprint") or "")
    except Exception:
        fingerprint = ""
    if fingerprint:
        base["x-fingerprint"] = fingerprint

    def post(url: str, payload: dict, extra: dict | None = None) -> tuple[int, dict]:
        request = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), method="POST",
                                         headers={**base, **(extra or {})})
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

    payload = {"login": email, "password": password, "undelete": False,
               "login_source": None, "gift_code_sku_id": None}
    status, body = post(DISCORD_LOGIN_URL, payload)

    if "captcha_key" in body and body.get("captcha_sitekey"):
        if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
            raise LoginFailed("Discord wants a captcha type this script cannot show, use the token option instead.", captcha=True)
        if not can_open_browser():
            raise LoginFailed("Discord wants a captcha and no browser can open here, use the token option instead.", captcha=True)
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
            raise LoginFailed("This account uses 2FA without an authenticator app (SMS or security key). "
                              "Use an account without 2FA, or the token option.")
        ticket = str(body["ticket"])
        status, body = 0, {}
        for _ in range(3):
            code = re.sub(r"\D", "", input(f"  {terminal.COLOR_MUTED}2FA code:{terminal.COLOR_RESET} "))
            if len(code) != 6:
                terminal.failure("login", "The code is 6 digits, no spaces.")
                continue
            status, body = post(DISCORD_MFA_URL, {"code": code, "ticket": ticket,
                                                  "login_source": None, "gift_code_sku_id": None})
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


class _Terminal:
    COLOR_ALERT = "\x1b[91m" if sys.stdout.isatty() else ""
    COLOR_PRIMARY = "\x1b[38;2;237;203;64m" if sys.stdout.isatty() else ""
    COLOR_SUCCESS = "\x1b[92m" if sys.stdout.isatty() else ""
    COLOR_TEXT = "\x1b[97m" if sys.stdout.isatty() else ""
    COLOR_MUTED = "\x1b[90m" if sys.stdout.isatty() else ""
    COLOR_RESET = "\x1b[0m" if sys.stdout.isatty() else ""

    def _ts(self) -> str:
        return f"{self.COLOR_MUTED}{time.strftime('%H:%M:%S')}{self.COLOR_RESET}"

    def log(self, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_TEXT}{message}{self.COLOR_RESET}", flush=True)

    def failure(self, target: str, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_ALERT}✗{self.COLOR_RESET} {self.COLOR_TEXT}{target}{self.COLOR_RESET} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_ALERT}{message}{self.COLOR_RESET}", flush=True)

    def success(self, target: str, message: str) -> None:
        print(f"  {self._ts()} {self.COLOR_SUCCESS}✓{self.COLOR_RESET} {self.COLOR_TEXT}{target}{self.COLOR_RESET} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_SUCCESS}{message}{self.COLOR_RESET}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Discord email/password login helper for Streamer.js")
    parser.add_argument("--out", required=True, help="File path to write the resulting token to")
    args = parser.parse_args()

    T = _Terminal()
    T.log("Log in with email and password. The password goes to Discord only and is never saved, only the token it returns.")
    props_b64, _ = assemble_super_properties(str(uuid.uuid4()), str(uuid.uuid4()))

    for _ in range(3):
        try:
            email = input(f"  {T.COLOR_MUTED}email:{T.COLOR_RESET} ").strip()
            if not email:
                return 1
            password = getpass.getpass(f"  {T.COLOR_MUTED}password:{T.COLOR_RESET} ")
            if not password:
                return 1
        except (EOFError, KeyboardInterrupt):
            return 1
        cookie = fetch_base_cookies()
        T.log("logging in...")
        try:
            token = discord_login(email, password, props_b64, cookie, T)
        except LoginFailed as exc:
            T.failure("login", str(exc))
            if exc.retryable:
                continue
            return 1
        except (EOFError, KeyboardInterrupt):
            return 1
        finally:
            password = ""

        out_path = Path(args.out)
        fd = os.open(out_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(token)
        T.success("login", "Logged in, token received")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
