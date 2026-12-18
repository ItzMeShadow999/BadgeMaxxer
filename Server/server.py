#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import pwd
import re
import secrets
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any, Sequence

SERVER_DIR = Path(__file__).resolve().parent
WORKSPACE_DIR = SERVER_DIR.parent
CONFIG_PATH = SERVER_DIR / "server.json"
RELEASE_PATH = SERVER_DIR / "installed_release"
MAIN_SCRIPT = WORKSPACE_DIR / "BadgeMaxxer.py"
STREAMER_DIR = WORKSPACE_DIR / "Streamer"
STREAMER_SCRIPT = STREAMER_DIR / "Streamer.js"
STREAMER_STATS = STREAMER_DIR / "streamer_stats.json"
WATCHER_SCRIPT = WORKSPACE_DIR / "Watcher" / "stream_watcher.py"
GAMETIME_SCRIPT = WORKSPACE_DIR / "GameTime" / "GameTime.py"
VENV_PYTHON = WORKSPACE_DIR / ".venv" / "bin" / "python"
RELEASES = "https://github.com/ItzMeShadow999/BadgeMaxxer/releases"
USER_AGENT = "BadgeMaxxer-server"
GITHUB_DEVICE_URL = "https://github.com/login/device"

PARTS = ("streamer", "watcher", "gametime")
SERVICE = {"streamer": "badgemaxxer-streamer.service", "watcher": "badgemaxxer-watcher.service",
           "gametime": "badgemaxxer-gametime.service"}
TIMER = "badgemaxxer-gametime.timer"
ALL_UNITS = (*SERVICE.values(), TIMER)
RESTART_SEC = 60
RESTART_BURST = 5
RESTART_WINDOW_SEC = 3600
WATCH_SEC = 90
GAMETIME_DEFAULT_AT = "04:00"
SERVER_MODES = (4, 3, 2, 5)
TRAY_ID = "badgemaxxer-server"
TRAY_POLL_SEC = 5
TRAY_WAIT_SEC = 180
TRAY_GONE_SEC = 90
TRAY_ERRORS_SEC = 60
TRAY_BADGES_SEC = 1800
TRAY_ENV = ("DISPLAY", "WAYLAND_DISPLAY", "XAUTHORITY", "XDG_CURRENT_DESKTOP", "XDG_SESSION_TYPE", "DBUS_SESSION_BUS_ADDRESS")
STREAM_STATUS = re.compile(r"LIVE \((\d+) viewers?|break · back in (\d+) min|back at (\d\d:\d\d)|down \d+s|starting stream|reconnecting")
EXIT_OK, EXIT_FAILED, EXIT_USAGE = 0, 1, 2

DEFAULTS: dict[str, Any] = {
    "streamer": True, "mode": 4, "own_hours": 2.0, "own_break": 20, "channel": "", "channel_name": "Auto",
    "watcher": False, "target": "", "gametime": False, "gametime_at": GAMETIME_DEFAULT_AT,
    "account": "", "account_name": "", "slot": "", "tray": False,
}

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
BAD = re.compile(r"\b(failed|error|could not|cannot|giving up|rejected|not count(ed)?|denied|blocked|refused|timed out)\b"
                 r"|connection lost|traceback|consent · OFF", re.I)
SYSTEMD_BAD = re.compile(r"Failed with result|Start request repeated too quickly|Failed to start|start-limit-hit|"
                         r"Main process exited, code=(exited|killed|dumped), status=(?!0/)", re.I)
HINTS = (
    (re.compile(r"consent · OFF|personali[sz]ation|usage_statistics", re.I),
     "In the Discord app turn on User Settings > Data & Privacy > both 'Use data to ...' switches for this account, then: badgemaxxer restart"),
    (re.compile(r"token was rejected|rejected the account token|no working token|HTTP 401|no saved Discord login", re.I),
     "The Discord login is no longer valid. Log in again with: badgemaxxer setup"),
    (re.compile(r"verif(y|ication)|locked|40002", re.I),
     "Discord wants a verification for this account. Open Discord in a browser, finish it, then: badgemaxxer restart"),
    (re.compile(r"no connection to discord|could not reach discord|ENOTFOUND|ECONNREFUSED|ETIMEDOUT|EAI_AGAIN|internet", re.I),
     "This server could not reach Discord. Run: badgemaxxer check"),
    (re.compile(r"udp|ip discovery|voice-silent|stream-silent|voice-lost", re.I),
     "Voice traffic did not get through. Run: badgemaxxer check, and allow outgoing UDP in the provider's firewall"),
    (re.compile(r"ffmpeg", re.I),
     "ffmpeg failed. Run: badgemaxxer setup, it checks ffmpeg and offers to install it"),
    (re.compile(r"Start request repeated too quickly|start-limit-hit", re.I),
     f"It failed {RESTART_BURST} times within an hour, so it was stopped. Fix the error above, then: badgemaxxer start"),
    (re.compile(r"another Game Time run is already active", re.I),
     "A Game Time run was still going, the next daily run continues"),
)

TTY = sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def paint(code: int | str, text: str) -> str:
    return f"\x1b[{code}m{text}\x1b[0m" if TTY else text


def ok(tag: str, msg: str) -> None:
    print(f"  {paint(92, '+')} {paint(90, tag.ljust(10))} {msg}")


def warn(tag: str, msg: str) -> None:
    print(f"  {paint(93, '!')} {paint(90, tag.ljust(10))} {msg}")


def fail(tag: str, msg: str) -> None:
    print(f"  {paint(91, 'x')} {paint(90, tag.ljust(10))} {msg}")


def info(msg: str) -> None:
    print(f"    {msg}")


def title(text: str) -> None:
    print()
    print(f"  {paint('1;38;2;237;203;64', text)}")


QR_BLOCKS = {1: (10, 1, 16), 2: (16, 1, 28), 3: (26, 1, 44), 4: (18, 2, 32), 5: (24, 2, 43), 6: (16, 4, 27)}


def _gf_mul(a: int, b: int) -> int:
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        if a & 0x100:
            a ^= 0x11D
        b >>= 1
    return out


def _rs_ecc(data: Sequence[int], count: int) -> list[int]:
    gen, root = [1], 1
    for _ in range(count):
        nxt = gen + [0]
        for j, c in enumerate(gen):
            nxt[j + 1] ^= _gf_mul(c, root)
        gen, root = nxt, _gf_mul(root, 2)
    rem = list(data) + [0] * count
    for i in range(len(data)):
        if rem[i]:
            coef = rem[i]
            for j in range(1, len(gen)):
                rem[i + j] ^= _gf_mul(gen[j], coef)
    return rem[len(data):]


def _qr_penalty(grid: list[list[int]]) -> int:
    size, score = len(grid), 0
    lines = grid + [list(col) for col in zip(*grid)]
    for line in lines:
        run = 1
        for i in range(1, size + 1):
            if i < size and line[i] == line[i - 1]:
                run += 1
                continue
            if run >= 5:
                score += run - 2
            run = 1
        text = "".join(map(str, line))
        score += 40 * (text.count("10111010000") + text.count("00001011101"))
    for r in range(size - 1):
        for c in range(size - 1):
            if grid[r][c] == grid[r][c + 1] == grid[r + 1][c] == grid[r + 1][c + 1]:
                score += 3
    dark = sum(map(sum, grid))
    return score + 10 * (abs(dark * 100 // (size * size) - 50) // 5)


def qr_matrix(text: str) -> list[list[int]]:
    data = text.encode("utf-8")
    version = next((v for v, (_, blocks, per) in QR_BLOCKS.items() if len(data) + 2 <= blocks * per), 0)
    if not version:
        raise ValueError("text too long for a QR code")
    ecc, blocks, per = QR_BLOCKS[version]
    bits = "0100" + format(len(data), "08b") + "".join(format(b, "08b") for b in data)
    bits += "0" * min(4, blocks * per * 8 - len(bits))
    bits += "0" * (-len(bits) % 8)
    words = [int(bits[i:i + 8], 2) for i in range(0, len(bits), 8)]
    words += [0xEC, 0x11] * ((blocks * per - len(words)) // 2) + [0xEC] * ((blocks * per - len(words)) % 2)
    chunks = [words[i * per:(i + 1) * per] for i in range(blocks)]
    codes = [chunk[i] for i in range(per) for chunk in chunks]
    codes += [e for parity in zip(*(_rs_ecc(chunk, ecc) for chunk in chunks)) for e in parity]

    size = 17 + 4 * version
    grid = [[0] * size for _ in range(size)]
    fixed = [[False] * size for _ in range(size)]

    def put(r: int, c: int, dark: int) -> None:
        grid[r][c], fixed[r][c] = dark, True

    for top, left in ((0, 0), (0, size - 7), (size - 7, 0)):
        for r in range(-1, 8):
            for c in range(-1, 8):
                if 0 <= top + r < size and 0 <= left + c < size:
                    ring = max(abs(r - 3), abs(c - 3))
                    put(top + r, left + c, int(ring != 2 and ring != 4))
    for i in range(8, size - 8):
        put(6, i, int(i % 2 == 0))
        put(i, 6, int(i % 2 == 0))
    if version > 1:
        at = size - 7
        for r in range(-2, 3):
            for c in range(-2, 3):
                put(at + r, at + c, int(max(abs(r), abs(c)) != 1))
    for i in range(9):
        fixed[8][i] = fixed[i][8] = True
    for i in range(8):
        fixed[8][size - 1 - i] = fixed[size - 1 - i][8] = True

    order = []
    col, upward = size - 1, True
    while col > 0:
        if col == 6:
            col -= 1
        for k in range(size):
            r = size - 1 - k if upward else k
            for c in (col, col - 1):
                if not fixed[r][c]:
                    order.append((r, c))
        upward, col = not upward, col - 2
    stream = "".join(format(b, "08b") for b in codes)
    for i, (r, c) in enumerate(order):
        grid[r][c] = int(stream[i]) if i < len(stream) else 0

    masks = (lambda r, c: (r + c) % 2 == 0, lambda r, c: r % 2 == 0, lambda r, c: c % 3 == 0,
             lambda r, c: (r + c) % 3 == 0, lambda r, c: (r // 2 + c // 3) % 2 == 0,
             lambda r, c: (r * c) % 2 + (r * c) % 3 == 0, lambda r, c: ((r * c) % 2 + (r * c) % 3) % 2 == 0,
             lambda r, c: ((r + c) % 2 + (r * c) % 3) % 2 == 0)
    best: list[list[int]] = []
    best_score = -1
    for number, mask in enumerate(masks):
        cand = [row[:] for row in grid]
        for r, c in order:
            if mask(r, c):
                cand[r][c] ^= 1
        fmt = number
        rem = fmt
        for _ in range(10):
            rem = (rem << 1) ^ ((rem >> 9) * 0x537)
        fmt = ((fmt << 10) | rem) ^ 0x5412
        bit = [(fmt >> i) & 1 for i in range(15)]
        for i in range(6):
            cand[i][8] = bit[i]
        cand[7][8], cand[8][8], cand[8][7] = bit[6], bit[7], bit[8]
        for i in range(9, 15):
            cand[8][14 - i] = bit[i]
        for i in range(8):
            cand[8][size - 1 - i] = bit[i]
        for i in range(8, 15):
            cand[size - 15 + i][8] = bit[i]
        cand[size - 8][8] = 1
        score = _qr_penalty(cand)
        if best_score < 0 or score < best_score:
            best, best_score = cand, score
    return best


def qr_lines(text: str) -> list[str]:
    grid = qr_matrix(text)
    quiet = 2
    size = len(grid) + 2 * quiet
    padded = [[0] * size for _ in range(quiet)] + [[0] * quiet + row + [0] * quiet for row in grid] \
        + [[0] * size for _ in range(quiet + 1)]
    out = []
    for r in range(0, size, 2):
        pairs = zip(padded[r], padded[r + 1])
        if TTY:
            row = "".join({(1, 1): "█", (1, 0): "▀", (0, 1): "▄", (0, 0): " "}[p] for p in pairs)
            out.append(f"\x1b[30;107m{row}\x1b[0m")
        else:
            out.append("".join({(0, 0): "█", (0, 1): "▀", (1, 0): "▄", (1, 1): " "}[p] for p in pairs))
    return out


def server_github_login(bm: Any) -> None:
    original = bm.github_device_login

    def login(T: Any) -> str:
        if not bm.can_open_browser():
            info("This server has no browser, so log in to GitHub on your phone or PC:")
            info(f"open {paint(1, GITHUB_DEVICE_URL)} (or scan the code below), log in there")
            info("and type the code shown under it. The code works for 15 minutes.")
            print()
            for line in qr_lines(GITHUB_DEVICE_URL):
                print(f"    {line}")
            print()
        return original(T)

    bm.github_device_login = login


def slot_path(cfg: dict[str, Any]) -> Path | None:
    slot = str(cfg.get("slot") or "")
    return WORKSPACE_DIR / slot if slot else None


def open_app(bm: Any, cfg: dict[str, Any] | None = None) -> Any:
    path = slot_path(load_config() if cfg is None else cfg)
    bm.STATE_STORAGE_PATH = path if path is not None else bm.PRIMARY_STATE_PATH
    return bm.ApplicationController()


def load_bm() -> Any:
    if "badgemaxxer_main" in sys.modules:
        return sys.modules["badgemaxxer_main"]
    if not MAIN_SCRIPT.is_file():
        sys.exit(f"missing: {MAIN_SCRIPT}, run the installer again")
    spec = importlib.util.spec_from_file_location("badgemaxxer_main", MAIN_SCRIPT)
    if spec is None or spec.loader is None:
        sys.exit(f"cannot load {MAIN_SCRIPT}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["badgemaxxer_main"] = module
    spec.loader.exec_module(module)
    store = getattr(module, "secret_store", None)
    if store is not None and not store._keyring_tool_present():
        store._warned.setdefault("nostore", "no desktop keyring here, the login is stored in plaintext with mode 0600")
    return module


def installed_release() -> str:
    try:
        return RELEASE_PATH.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def app_version() -> str:
    try:
        found = re.search(r'^APP_VERSION = "([^"]+)"', MAIN_SCRIPT.read_text(encoding="utf-8"), re.M)
    except OSError:
        found = None
    return found.group(1) if found else "?"


def load_config() -> dict[str, Any]:
    cfg = dict(DEFAULTS)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            cfg.update({k: v for k, v in data.items() if k in DEFAULTS})
    except (OSError, ValueError):
        pass
    return cfg


def save_config(cfg: dict[str, Any]) -> None:
    tmp = CONFIG_PATH.with_suffix(".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump({k: cfg[k] for k in DEFAULTS}, fh, indent=2)
    os.replace(tmp, CONFIG_PATH)


def configured() -> bool:
    return CONFIG_PATH.is_file()


def wanted_units(cfg: dict[str, Any]) -> list[str]:
    units = []
    if cfg["streamer"]:
        units.append(SERVICE["streamer"])
    if cfg["watcher"]:
        units.append(SERVICE["watcher"])
    if cfg["gametime"]:
        units.append(TIMER)
    return units


def os_name() -> str:
    try:
        found = re.search(r'^PRETTY_NAME="?([^"\n]+)', Path("/etc/os-release").read_text(encoding="utf-8"), re.M)
    except OSError:
        found = None
    return found.group(1) if found else sys.platform


def user_name() -> str:
    try:
        return pwd.getpwuid(os.getuid()).pw_name
    except KeyError:
        return os.environ.get("USER", "")


def user_env() -> dict[str, str]:
    env = dict(os.environ)
    run = f"/run/user/{os.getuid()}"
    if not env.get("XDG_RUNTIME_DIR") and os.path.isdir(run):
        env["XDG_RUNTIME_DIR"] = run
    if not env.get("DBUS_SESSION_BUS_ADDRESS") and os.path.exists(f"{run}/bus"):
        env["DBUS_SESSION_BUS_ADDRESS"] = f"unix:path={run}/bus"
    return env


def sc(*args: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["systemctl", "--user", *args], capture_output=True, text=True, env=user_env(), timeout=60)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(args, 1, "", str(exc))


def user_manager() -> tuple[bool, str]:
    if not shutil.which("systemctl"):
        return False, "systemd was not found. Server mode needs a Linux system with systemd (Debian, Ubuntu, Fedora, Arch ...)"
    state = sc("is-system-running")
    answer = (state.stdout or "").strip()
    if answer in ("running", "degraded", "starting", "initializing", "maintenance"):
        return True, answer
    why = (state.stderr or "").strip().splitlines()
    return False, why[0] if why else (answer or "offline")


def linger_on() -> bool:
    name = user_name()
    if Path(f"/var/lib/systemd/linger/{name}").exists():
        return True
    try:
        done = subprocess.run(["loginctl", "show-user", name, "--property=Linger", "--value"],
                              capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.stdout.strip() == "yes"


def enable_linger() -> bool:
    if linger_on():
        return True
    try:
        subprocess.run(["loginctl", "enable-linger", user_name()], timeout=120, capture_output=True)
    except (OSError, subprocess.TimeoutExpired):
        pass
    if linger_on():
        return True
    if os.geteuid() != 0 and shutil.which("sudo"):
        info("Keeping BadgeMaxxer running after you log out needs root once (loginctl enable-linger), sudo may ask for your password:")
        try:
            subprocess.run(["sudo", "loginctl", "enable-linger", user_name()], timeout=300)
        except (OSError, subprocess.TimeoutExpired):
            pass
    return linger_on()


def unit_info(unit: str) -> dict[str, str]:
    props = "LoadState,ActiveState,SubState,UnitFileState,Result,ActiveEnterTimestamp,NRestarts,ExecMainStatus," \
            "NextElapseUSecRealtime,LastTriggerUSec"
    done = sc("show", unit, f"--property={props}")
    out = {}
    for line in (done.stdout or "").splitlines():
        key, _, value = line.partition("=")
        out[key] = value
    return out


def unit_text_quote(arg: str) -> str:
    text = arg.replace("%", "%%").replace("$", "$$")
    if not text or re.search(r'[\s"\'\\;]', text):
        text = '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return text


def python_path() -> str:
    return str(VENV_PYTHON if VENV_PYTHON.is_file() else Path(sys.executable))


def service_env() -> list[str]:
    folders = [p for p in os.environ.get("PATH", "").split(os.pathsep) if p]
    folders += [str(Path.home() / ".local" / "bin"), "/usr/local/bin", "/usr/bin", "/bin"]
    lines = [f"Environment={unit_text_quote('PATH=' + os.pathsep.join(dict.fromkeys(folders)))}",
             "Environment=NO_COLOR=1", "Environment=PYTHONUNBUFFERED=1"]
    if os.environ.get("FFMPEG_PATH"):
        lines.append(f"Environment={unit_text_quote('FFMPEG_PATH=' + os.environ['FFMPEG_PATH'])}")
    return lines


def unit_files(cfg: dict[str, Any]) -> dict[str, str]:
    run = f"{unit_text_quote(python_path())} {unit_text_quote(str(Path(__file__).resolve()))} run"
    env = "\n".join(service_env())

    def service(part: str, description: str, folder: Path, restart: bool) -> str:
        limits = (f"StartLimitIntervalSec={RESTART_WINDOW_SEC}\nStartLimitBurst={RESTART_BURST}\n") if restart else ""
        body = (f"Type=simple\nRestart=always\nRestartSec={RESTART_SEC}\nRestartPreventExitStatus={EXIT_USAGE}\n"
                f"TimeoutStopSec=30\n") if restart else "Type=oneshot\nTimeoutStartSec=4h\n"
        install = "\n[Install]\nWantedBy=default.target\n" if restart else ""
        return (f"[Unit]\nDescription={description}\n{limits}\n[Service]\n{body}"
                f"WorkingDirectory={str(folder).replace('%', '%%')}\n{env}\nExecStart={run} {part}\n"
                f"SyslogIdentifier=badgemaxxer-{part}\n{install}")

    files = {
        SERVICE["streamer"]: service("streamer", "BadgeMaxxer streamer (Go Live)", STREAMER_DIR, True),
        SERVICE["watcher"]: service("watcher", "BadgeMaxxer Watcher (alt account watches the stream)", WATCHER_SCRIPT.parent, True),
        SERVICE["gametime"]: service("gametime", "BadgeMaxxer Game Time (daily Endpoint run)", WORKSPACE_DIR, False),
        TIMER: (f"[Unit]\nDescription=BadgeMaxxer Game Time, every day at {cfg['gametime_at']}\n\n"
                f"[Timer]\nOnCalendar=*-*-* {cfg['gametime_at']}:00\nPersistent=true\n\n"
                f"[Install]\nWantedBy=timers.target\n"),
    }
    return files


def unit_dir() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "systemd" / "user"


def write_units(cfg: dict[str, Any]) -> None:
    folder = unit_dir()
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in unit_files(cfg).items():
        (folder / name).write_text(text, encoding="utf-8")
    sc("daemon-reload")


def remove_units() -> str:
    units = known(ALL_UNITS)
    done = sc("disable", "--now", *units) if units else None
    if done and done.returncode:
        return (done.stderr or "").strip() or "systemctl failed"
    for name in ALL_UNITS:
        try:
            (unit_dir() / name).unlink()
        except OSError:
            pass
    sc("daemon-reload")
    sc("reset-failed", *ALL_UNITS)
    return ""


def launcher_path() -> Path:
    if os.geteuid() == 0:
        return Path("/usr/local/bin/badgemaxxer")
    return Path.home() / ".local" / "bin" / "badgemaxxer"


def write_launcher() -> Path:
    path = launcher_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    quote = lambda s: "'" + s.replace("'", "'\\''") + "'"
    path.write_text(f"#!/bin/sh\nexec {quote(python_path())} {quote(str(Path(__file__).resolve()))} \"$@\"\n", encoding="utf-8")
    path.chmod(0o755)
    return path


def on_path(path: Path) -> bool:
    return str(path.parent) in os.environ.get("PATH", "").split(os.pathsep)


def login_path_has(folder: Path) -> bool | None:
    shell = os.environ.get("SHELL") or "/bin/sh"
    try:
        done = subprocess.run([shell, "-lc", 'echo "$PATH"'], capture_output=True, text=True, timeout=10,
                              stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = done.stdout.strip().splitlines()
    if done.returncode or not lines:
        return None
    return str(folder) in re.split(r"[:\s]+", lines[-1])


def path_hint(launcher: Path) -> list[str]:
    if on_path(launcher):
        return []
    short = str(launcher).replace(str(Path.home()), "~", 1)
    if login_path_has(launcher.parent) is False:
        return [f"{short.rsplit('/', 1)[0]} is not on your PATH, add it once:",
                "  echo 'export PATH=\"$HOME/.local/bin:$PATH\"' >> ~/.profile",
                "then log out and back in. Until then use the full path, for example: " + f"{short} status"]
    return ["log out and back in once (exit, then ssh in again), then the badgemaxxer commands work.",
            f"Until then use the full path, for example: {short} status"]


def command_rows(cfg: dict[str, Any], full: bool) -> list[tuple[str, str]]:
    rows = [("badgemaxxer status", "what runs, LIVE, hours, next Game Time"),
            ("badgemaxxer logs", "live log (ctrl+c stops showing it)"),
            ("badgemaxxer errors", "only errors of the last 24 hours, with hints"),
            ("badgemaxxer stop | start | restart", "stop stays off after a reboot, start turns it on again"),
            ("badgemaxxer kill", "hard stop when stop hangs"),
            ("badgemaxxer update", "newest release, then the services run again"),
            ("badgemaxxer check", "network check (IP, ports, Discord)")]
    if cfg["tray"]:
        rows.append(("badgemaxxer tray", "show the tray icon again after Quit tray"))
    rows += [("badgemaxxer setup", "change these settings"),
             ("badgemaxxer uninstall", "remove the services and the command, asks whether to delete the folder")]
    if full:
        rows += [("badgemaxxer gametime", "send today's Game Time now"),
                 ("badgemaxxer version", "show the version"),
                 ("badgemaxxer <command> --help", "options of one command, for example: badgemaxxer logs --help")]
    else:
        rows.append(("badgemaxxer help", "all commands"))
    return rows


def print_commands(cfg: dict[str, Any], full: bool) -> None:
    for cmd, what in command_rows(cfg, full):
        print(f"  {paint(92, cmd.ljust(36))} {what}")
    hint = path_hint(launcher_path())
    if hint:
        print()
        warn("command", hint[0])
        for line in hint[1:]:
            info(" " * 11 + line)


def cmd_help(args: argparse.Namespace) -> int:
    title(f"BadgeMaxxer {app_version()} · server mode, commands")
    if not configured():
        warn("setup", "not set up yet, start with: badgemaxxer setup")
    print_commands(load_config(), full=True)
    print()
    return EXIT_OK


def stream_args(cfg: dict[str, Any]) -> list[str]:
    mode = cfg["mode"] if cfg["mode"] in SERVER_MODES else 4
    args = ["--mode", str(mode)]
    if mode == 5:
        args += ["--hours", f"{float(cfg['own_hours']):g}", "--break", str(int(cfg["own_break"]))]
    return args + ["--channel", cfg["channel"] or "auto"]


def mode_label(cfg: dict[str, Any]) -> str:
    labels = {2: "1 hour on, 15 min break, repeat", 3: "2 hours on, 15 min break, repeat",
              4: "10 hours on, 30 min break, repeat"}
    if cfg["mode"] == 5:
        return f"{float(cfg['own_hours']):g} hours on, {int(cfg['own_break'])} min break, repeat"
    return labels.get(cfg["mode"], labels[4])


def menu_streamers(account: str) -> list[int]:
    found = []
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            argv = (entry / "cmdline").read_bytes().split(b"\0")
            if (entry / "status").read_text().find(f"\nUid:\t{os.getuid()}\t") < 0:
                continue
        except OSError:
            continue
        try:
            if SERVICE["streamer"] in (entry / "cgroup").read_text():
                continue
        except OSError:
            pass
        words = [a.decode("utf-8", "replace") for a in argv if a]
        if any(w.endswith("Streamer.js") for w in words) and (not account or account in words or "--expect" not in words):
            found.append(int(entry.name))
    return found


def http_get(url: str, headers: dict[str, str] | None = None, timeout: float = 15) -> tuple[int, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(65536).decode("utf-8", "replace"), resp.geturl()
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read(65536).decode("utf-8", "replace")
        except Exception:
            body = ""
        return exc.code, body, url
    except Exception as exc:
        reason = getattr(exc, "reason", exc)
        return 0, str(reason), url


def blocked_page(status: int, body: str) -> str:
    low = body.lower()
    if status in (403, 429, 503) and ("cloudflare" in low or re.search(r"error code:? ?10(0[69]|1[05]|20)", low)):
        code = re.search(r"error code:? ?(\d{4})", low)
        return f"Cloudflare blocks this server's IP for Discord (HTTP {status}{', error ' + code.group(1) if code else ''})"
    if status == 429 and "you are being blocked" in low:
        return "Discord blocks this server's IP for a while, it made too many requests (HTTP 429)"
    return ""


def stun_check(host: str = "stun.cloudflare.com", port: int = 3478) -> tuple[bool, str]:
    try:
        infos = socket.getaddrinfo(host, port, socket.AF_INET, socket.SOCK_DGRAM)
    except OSError as exc:
        return False, f"could not resolve {host} ({exc})"
    tid = secrets.token_bytes(12)
    packet = struct.pack(">HHI", 0x0001, 0, 0x2112A442) + tid
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(3)
        for _ in range(3):
            try:
                sock.sendto(packet, infos[0][4])
                data, _ = sock.recvfrom(2048)
            except OSError:
                continue
            if len(data) < 20 or data[8:20] != tid:
                continue
            pos = 20
            while pos + 4 <= len(data):
                kind, size = struct.unpack(">HH", data[pos:pos + 4])
                value = data[pos + 4:pos + 4 + size]
                if kind == 0x0020 and len(value) >= 8 and value[1] == 1:
                    port_x = struct.unpack(">H", value[2:4])[0] ^ 0x2112
                    addr = struct.unpack(">I", value[4:8])[0] ^ 0x2112A442
                    return True, f"{socket.inet_ntoa(struct.pack('>I', addr))}:{port_x}"
                pos += 4 + size + (-size % 4)
            return True, "answer without address"
    return False, f"no answer from {host}:{port} over UDP"


def gateway_check() -> tuple[bool, str]:
    try:
        from websockets.sync.client import connect
    except Exception:
        return True, "skipped (websockets is not installed in this Python)"
    try:
        with connect("wss://gateway.discord.gg/?v=10&encoding=json", open_timeout=15, close_timeout=3,
                     user_agent_header=USER_AGENT) as ws:
            hello = json.loads(ws.recv(timeout=15))
    except Exception as exc:
        first = (str(exc).splitlines() or [type(exc).__name__])[0]
        return False, f"no WebSocket to gateway.discord.gg on port 443 ({first[:120]})"
    if hello.get("op") != 10:
        return False, f"unexpected first message from the gateway (op {hello.get('op')})"
    return True, f"connected, heartbeat every {int(hello.get('d', {}).get('heartbeat_interval', 0)) / 1000:g} s"


def account_check(app: Any) -> tuple[bool, str, dict[str, Any]]:
    bm = load_bm()
    try:
        app._renew_session()
        me = app._discord_get(f"{bm.DISCORD_USERS_API}/@me", app.runtime_context.encoded_properties)
    except urllib.error.HTTPError as exc:
        try:
            body = exc.read().decode("utf-8", "replace")
        except Exception:
            body = ""
        blocked = blocked_page(exc.code, body)
        if blocked:
            return False, blocked, {}
        code = ""
        try:
            code = str(json.loads(body).get("code", ""))
        except ValueError:
            pass
        if exc.code == 401:
            return False, "Discord rejected the saved token (HTTP 401), it is no longer valid", {}
        if code == "40002" or exc.code == 403:
            return False, f"Discord wants a verification for this account before it can be used (HTTP {exc.code}{', code ' + code if code else ''})", {}
        return False, f"Discord answered HTTP {exc.code}{' code ' + code if code else ''}", {}
    except Exception as exc:
        return False, f"could not reach Discord ({getattr(exc, 'reason', exc)})", {}
    if not isinstance(me, dict) or not me.get("id"):
        return False, "Discord sent an unexpected answer", {}
    return True, f"logged in as @{me.get('username', '?')} ({me['id']})", me


def network_check(app: Any = None) -> bool:
    good = True
    status, body, _ = http_get("https://www.cloudflare.com/cdn-cgi/trace", timeout=10)
    trace = dict(line.split("=", 1) for line in body.splitlines() if "=" in line) if status == 200 else {}
    if trace.get("ip"):
        extra = " · through Cloudflare WARP" if trace.get("warp") in ("on", "plus") else ""
        ok("ip", f"{trace['ip']} ({trace.get('loc', '?')}){extra}")
    else:
        warn("ip", "could not read this server's public IP (www.cloudflare.com not reachable)")
    for host in ("discord.com", "gateway.discord.gg", "cdn.discordapp.com", "github.com"):
        try:
            socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            fail("dns", f"{host} does not resolve ({exc.strerror or exc}), check the server's DNS settings")
            good = False
    status, body, _ = http_get("https://discord.com/api/v9/gateway")
    blocked = blocked_page(status, body)
    if status == 200 and '"url"' in body:
        ok("https", "discord.com answers on port 443")
    elif blocked:
        fail("https", blocked)
        info("Streaming from this IP will not work. Ask the provider for another IP, or use another provider.")
        good = False
    else:
        fail("https", f"discord.com did not answer as expected ({status or body})")
        good = False
    passed, detail = gateway_check()
    (ok if passed else fail)("gateway", detail)
    good = good and passed
    passed, detail = stun_check()
    if passed:
        ok("udp", f"outgoing UDP works (seen from outside as {detail})")
    else:
        fail("udp", f"{detail}. Discord voice needs outgoing UDP, allow it in the provider's firewall")
        good = False
    if app is not None and getattr(app.state, "token", ""):
        passed, detail, _ = account_check(app)
        (ok if passed else fail)("account", detail)
        good = good and passed
    return good


def journal(units: Sequence[str], *extra: str) -> list[str]:
    cmd = ["journalctl", "--user", "--no-pager", *extra]
    for unit in units:
        cmd += ["-u", unit]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, env=user_env(), timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return []
    lines = [l for l in (done.stdout or "").splitlines() if l and not l.startswith("-- ")]
    if lines:
        return lines
    cmd = ["journalctl", "--no-pager", *extra] + [f"_SYSTEMD_USER_UNIT={u}" for u in units]
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return []
    return [l for l in (done.stdout or "").splitlines() if l and not l.startswith("-- ")]


def last_line(unit: str, pattern: re.Pattern) -> str:
    for line in reversed(journal([unit], "-o", "cat", "-n", "400")):
        if pattern.search(line):
            return ANSI.sub("", line).strip()
    return ""


def parse_stamp(stamp: str) -> datetime | None:
    try:
        return datetime.strptime(" ".join(stamp.split()[1:3]), "%Y-%m-%d %H:%M:%S")
    except (ValueError, IndexError):
        return None


def fmt_time(stamp: str) -> str:
    when = parse_stamp(stamp)
    return f"{when:%d.%m. %H:%M}" if when else ""


def since(stamp: str) -> str:
    start = parse_stamp(stamp)
    if not start:
        return stamp
    mins = int((datetime.now() - start).total_seconds() // 60)
    return f"{start:%d.%m. %H:%M} ({mins // 60}h {mins % 60:02d}m)"


def newer(tag: str, current: str) -> bool:
    def parts(text: str) -> tuple[int, ...]:
        return tuple(int(x) for x in re.findall(r"\d+", text)[:3])
    try:
        return parts(tag) > parts(current)
    except ValueError:
        return False


def describe(unit: str) -> str:
    st = unit_info(unit)
    if st.get("LoadState") in ("", "not-found"):
        return paint(90, "not set up")
    active, sub = st.get("ActiveState", ""), st.get("SubState", "")
    auto = "autostart on" if st.get("UnitFileState") == "enabled" else "autostart off"
    if active == "active" and unit.endswith(".timer"):
        return f"{paint(92, 'on')} · next run {fmt_time(st.get('NextElapseUSecRealtime', '')) or '?'} · {auto}"
    if active == "active":
        restarts = st.get("NRestarts", "0")
        return f"{paint(92, 'running')} since {since(st.get('ActiveEnterTimestamp', ''))} · restarts {restarts} · {auto}"
    if active == "activating" and sub == "auto-restart":
        return f"{paint(93, 'restarting')} in {RESTART_SEC}s after an error · see: badgemaxxer errors"
    if active == "failed":
        return f"{paint(91, 'failed')} ({st.get('Result', '?')}) · see: badgemaxxer errors"
    return f"{paint(90, active or 'stopped')} · {auto}"


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    title(f"BadgeMaxxer {app_version()} · server mode")
    if not configured():
        warn("setup", "not set up yet, run: badgemaxxer setup")
        return EXIT_FAILED
    if cfg["account_name"]:
        info(f"account   @{cfg['account_name']} ({cfg['account']})")
    print()
    if cfg["streamer"]:
        print(f"  streamer   {describe(SERVICE['streamer'])}")
        info(f"           {mode_label(cfg)} · channel {cfg['channel_name'] or 'Auto'}")
        live = last_line(SERVICE["streamer"], re.compile(r"\b(LIVE|break|reconnecting|starting stream|down \d+s)\b"))
        if live:
            info(f"           last: {live}")
        try:
            stats = json.loads(STREAMER_STATS.read_text(encoding="utf-8"))
            info(f"           total {float(stats.get('totalHours') or 0):.2f}h over {int(stats.get('sessions') or 0)} sessions")
        except (OSError, ValueError, TypeError):
            pass
    else:
        print(f"  streamer   {paint(90, 'off in setup')}")
    if cfg["watcher"]:
        print(f"  watcher    {describe(SERVICE['watcher'])}")
    else:
        print(f"  watcher    {paint(90, 'not on this server')} (the BadgeMaxxer server's watchers watch the Auto channel)")
    if cfg["gametime"]:
        print(f"  game time  {describe(TIMER)}")
        done = last_line(SERVICE["gametime"], re.compile(r"game time|already submitted|titles left|failed", re.I))
        if done:
            info(f"           last: {done}")
    else:
        print(f"  game time  {paint(90, 'off in setup')}")
    print(f"  autostart  {'on, also without a login (linger)' if linger_on() else paint(93, 'only while you are logged in (linger is off, run: badgemaxxer setup)')}")
    latest = latest_tag(quiet=True)
    if latest and latest != installed_release() and newer(latest, app_version()):
        print(f"  update     {paint(93, latest)} is out, run: badgemaxxer update")
    print()
    return EXIT_OK


def parts_of(names: Sequence[str], cfg: dict[str, Any]) -> list[str]:
    picked = list(names) or [p for p in PARTS if cfg[p]]
    bad = [p for p in picked if p not in PARTS]
    if bad:
        raise SystemExit(f"unknown part: {', '.join(bad)} (use streamer, watcher or gametime)")
    return picked


def units_for(parts: Sequence[str]) -> list[str]:
    return [TIMER if p == "gametime" else SERVICE[p] for p in parts]


def known(units: Sequence[str]) -> list[str]:
    return [u for u in units if unit_info(u).get("LoadState") not in ("", "not-found")]


def need_setup() -> bool:
    if configured():
        return False
    fail("setup", "BadgeMaxxer is not set up as a server yet, run: badgemaxxer setup")
    return True


def cmd_start(args: argparse.Namespace) -> int:
    if need_setup():
        return EXIT_FAILED
    cfg = load_config()
    parts = parts_of(args.parts, cfg)
    off = [p for p in parts if not cfg[p]]
    if off:
        fail("start", f"{', '.join(off)} is off in the setup, turn it on with: badgemaxxer setup")
        return EXIT_FAILED
    if "streamer" in parts:
        others = menu_streamers(cfg["account"])
        if others:
            warn("streamer", f"a streamer for this account already runs on this computer (PID {', '.join(map(str, others))}), "
                             "stop it first, the same account cannot stream twice")
            return EXIT_FAILED
    units = units_for(parts)
    sc("reset-failed", *units)
    done = sc("enable", "--now", *units)
    if done.returncode:
        fail("start", (done.stderr or "").strip() or "systemctl failed")
        return EXIT_FAILED
    for part in parts:
        ok(part, f"on, every day at {cfg['gametime_at']}" if part == "gametime" else "started, autostart on")
    if not linger_on():
        warn("autostart", "linger is off, it stops when you log out. Run: badgemaxxer setup")
    return EXIT_OK


def cmd_stop(args: argparse.Namespace) -> int:
    if need_setup():
        return EXIT_FAILED
    cfg = load_config()
    parts = parts_of(args.parts, cfg) if args.parts else list(PARTS)
    units = known(units_for(parts) + ([SERVICE["gametime"]] if "gametime" in parts else []))
    done = sc("disable", "--now", *units) if units else None
    if done and done.returncode:
        fail("stop", (done.stderr or "").strip() or "systemctl failed")
        return EXIT_FAILED
    for part in parts:
        if cfg[part] or args.parts:
            ok(part, "stopped, stays off until: badgemaxxer start")
    return EXIT_OK


def cmd_restart(args: argparse.Namespace) -> int:
    if need_setup():
        return EXIT_FAILED
    cfg = load_config()
    parts = [p for p in parts_of(args.parts, cfg) if p != "gametime"]
    units = units_for(parts)
    sc("reset-failed", *units)
    done = sc("restart", *units)
    if done.returncode:
        fail("restart", (done.stderr or "").strip() or "systemctl failed")
        return EXIT_FAILED
    for part in parts:
        ok(part, "restarted")
    return EXIT_OK


def cmd_kill(args: argparse.Namespace) -> int:
    services = known(SERVICE.values())
    if services:
        sc("kill", "--signal=SIGKILL", *services)
    if services or known([TIMER]):
        sc("disable", "--now", *services, *known([TIMER]))
        sc("reset-failed", *services)
    ok("kill", "every BadgeMaxxer service was killed and stays off until: badgemaxxer start")
    others = menu_streamers(load_config()["account"])
    if others:
        warn("kill", f"streamers started from the menu still run (PID {', '.join(map(str, others))}), they are not services")
    return EXIT_OK


def cmd_logs(args: argparse.Namespace) -> int:
    cfg = load_config()
    parts = parts_of(args.parts, cfg) if args.parts else list(PARTS)
    cmd = ["journalctl", "--user", "--no-pager", "-o", "short", "-n", str(args.lines)]
    if not args.no_follow:
        cmd.append("-f")
    for part in parts:
        cmd += ["-u", SERVICE[part]]
    if not args.no_follow:
        print(paint(90, "  showing the log live, ctrl+c stops showing it (BadgeMaxxer keeps running)"))
    try:
        os.execvpe("journalctl", cmd, user_env())
    except OSError as exc:
        fail("logs", f"journalctl could not be started ({exc})")
        return EXIT_FAILED


def clean_message(line: str) -> str:
    msg = ANSI.sub("", line.split(": ", 1)[1] if ": " in line else line).strip()
    return re.sub(r"^\d\d:\d\d:\d\d\s+", "", msg)


def find_errors(hours: int) -> dict[str, list[Any]]:
    lines = journal(list(SERVICE.values()) + [TIMER], "-o", "short", f"--since=-{hours}h")
    found: dict[str, list[Any]] = {}
    for line in lines:
        msg = clean_message(line)
        if not (BAD.search(msg) or SYSTEMD_BAD.search(msg)):
            continue
        key = re.sub(r"\d+(\.\d+)?", "#", msg)
        stamp = " ".join(line.split()[:3])
        entry = found.setdefault(key, [stamp, msg, 0])
        entry[0], entry[1], entry[2] = stamp, msg, entry[2] + 1
    return found


def cmd_errors(args: argparse.Namespace) -> int:
    found = find_errors(args.hours)
    title(f"BadgeMaxxer errors, last {args.hours} hours")
    if not found:
        ok("errors", "none")
        return EXIT_OK
    shown = sorted(found.values(), key=lambda e: e[0])[-args.limit:]
    for stamp, msg, count in shown:
        times = f" {paint(90, f'({count}x)')}" if count > 1 else ""
        print(f"  {paint(90, stamp)}  {paint(91, msg[:220])}{times}")
    hints = []
    for pattern, hint in HINTS:
        if any(pattern.search(msg) for _, msg, _ in shown) and hint not in hints:
            hints.append(hint)
    if hints:
        print()
        for hint in hints:
            warn("fix", hint)
    print()
    return EXIT_OK


def cmd_check(args: argparse.Namespace) -> int:
    title("BadgeMaxxer network check")
    app = None
    if args.account:
        bm = load_bm()
        app = open_app(bm)
    good = network_check(app)
    print()
    if good:
        ok("check", "this server can reach Discord. The voice ports are tested at the first stream start (badgemaxxer status shows LIVE)")
    else:
        fail("check", "fix the points above first, streaming will not work like this")
    return EXIT_OK if good else EXIT_FAILED


def latest_tag(quiet: bool = False) -> str:
    req = urllib.request.Request(f"{RELEASES}/latest", headers={"User-Agent": USER_AGENT}, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            final = resp.geturl()
    except Exception as exc:
        if not quiet:
            fail("update", f"could not ask GitHub for the newest release ({getattr(exc, 'reason', exc)})")
        return ""
    found = re.search(r"/releases/tag/([A-Za-z0-9._-]+)$", final)
    return found.group(1) if found else ""


def cmd_update(args: argparse.Namespace) -> int:
    title("BadgeMaxxer update")
    tag = args.tag or latest_tag()
    if not tag:
        return EXIT_FAILED
    current = app_version()
    if (tag.lstrip("v") == current or tag == installed_release()) and not args.force:
        ok("update", f"already on {current}")
        return EXIT_OK
    if not args.tag and newer(current, tag):
        ok("update", f"{current} is newer than the newest release {tag}, nothing to do (an older one: badgemaxxer update --tag {tag})")
        return EXIT_OK
    info(f"{current} -> {tag}")
    running = [u for u in ALL_UNITS if unit_info(u).get("ActiveState") in ("active", "activating")]
    with tempfile.TemporaryDirectory() as tmp:
        script = Path(tmp) / "install.sh"
        status, body, _ = http_get(f"{RELEASES}/download/{tag}/install.sh", timeout=30)
        if status != 200 or not body.startswith("#!"):
            fail("update", f"could not download install.sh of {tag} (HTTP {status}), nothing was changed")
            return EXIT_FAILED
        script.write_text(body, encoding="utf-8")
        services = [u for u in running if u.endswith(".service")]
        if services:
            info("stopping the services for the update ...")
            sc("stop", *services)
        env = dict(os.environ, BADGEMAXXER_TAG=tag, BADGEMAXXER_DIR=str(WORKSPACE_DIR))
        done = subprocess.run(["sh", str(script), "--no-start"], env=env)
    if done.returncode:
        fail("update", "the installer failed, see above. The old version stays, starting it again ...")
        if services:
            sc("start", *services)
        return EXIT_FAILED
    os.execv(python_path(), [python_path(), str(Path(__file__).resolve()), "post-update", *running])


def cmd_post_update(args: argparse.Namespace) -> int:
    cfg = load_config()
    if configured() and cfg["streamer"]:
        bm = load_bm()
        app = open_app(bm, cfg)
        if not app._streamer_preflight():
            fail("update", "the streamer is not ready, see above. Fix it, then: badgemaxxer start")
            return EXIT_FAILED
    if configured():
        write_units(cfg)
    if args.units:
        sc("reset-failed", *args.units)
        sc("start", *args.units)
    ok("update", f"now on {app_version()}" + (", the services run again" if args.units else ""))
    return EXIT_OK


def cmd_gametime(args: argparse.Namespace) -> int:
    argv = [python_path(), str(Path(__file__).resolve()), "run", "gametime-child"]
    return subprocess.run(argv, cwd=str(WORKSPACE_DIR)).returncode


def cmd_uninstall(args: argparse.Namespace) -> int:
    title("BadgeMaxxer server mode, uninstall")
    error = remove_units()
    if error:
        fail("services", f"could not stop them, nothing was removed: {error}")
        return EXIT_FAILED
    ok("services", "stopped and removed")
    removed = remove_autostart()
    if stop_tray() or removed:
        ok("tray", "the tray icon is off and does not start with the desktop any more")
    path = launcher_path()
    try:
        if path.is_file() and str(Path(__file__).resolve()) in path.read_text(encoding="utf-8"):
            path.unlink()
            ok("command", f"removed {path}")
    except OSError:
        pass
    try:
        CONFIG_PATH.unlink()
    except OSError:
        pass
    if ask_delete_folder():
        error = delete_workspace()
        if error:
            fail("folder", error)
        else:
            ok("folder", f"deleted {WORKSPACE_DIR} with the login, stats and settings")
            if str(Path(os.environ.get("PWD", "/"))).startswith(str(WORKSPACE_DIR)):
                info("This terminal was inside that folder, run: cd ~")
    else:
        info(f"The BadgeMaxxer folder {WORKSPACE_DIR} stays, with your login and stats.")
    if linger_on():
        info(f"Linger stays on for {user_name()}, turn it off with: loginctl disable-linger")
    return EXIT_OK


def ask_delete_folder() -> bool:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return False
    info(f"The BadgeMaxxer folder {WORKSPACE_DIR} still has your Discord login, stats and settings.")
    try:
        bm = load_bm()
        return bm.arrow_menu("Delete that folder too? This cannot be undone",
                             ["No, keep the folder", "Yes, delete the folder and the login"], 0) == 1
    except Exception:
        return False


def delete_workspace() -> str:
    folder = WORKSPACE_DIR.resolve()
    if folder in (Path.home().resolve(), Path("/")) or not (folder / "BadgeMaxxer.py").is_file() \
            or not (folder / "Server" / "server.py").is_file():
        return f"{folder} does not look like a BadgeMaxxer folder, nothing was deleted"
    try:
        bm = load_bm()
        for name in (*bm.SECRET_FIELDS, "watcher_token"):
            bm.secret_store.discard(name)
        for slot in bm.account_slots():
            if slot != bm.PRIMARY_STATE_PATH:
                for name in bm.SECRET_FIELDS:
                    bm.secret_store.discard(name, slot.stem)
    except Exception:
        pass
    try:
        shutil.rmtree(folder)
    except OSError as exc:
        return f"could not delete it completely ({exc})"
    return ""


def run_streamer() -> int:
    cfg = load_config()
    bm = load_bm()
    path = slot_path(cfg)
    if path is not None and not path.is_file():
        print(f"the account picked in setup is no longer saved ({cfg['slot']}). Run: badgemaxxer setup")
        return EXIT_USAGE
    app = open_app(bm, cfg)
    token = (app.state.token or "").strip()
    if not token:
        print("no saved Discord login (session.json), or the keyring is locked. Run: badgemaxxer setup")
        return EXIT_USAGE
    passed, detail, me = account_check(app)
    if not passed:
        print(f"account check failed: {detail}")
        return EXIT_USAGE if "rejected" in detail or "verification" in detail else EXIT_FAILED
    node = shutil.which("node")
    if not node:
        print("node was not found, run: badgemaxxer setup")
        return EXIT_USAGE
    if not STREAMER_SCRIPT.is_file():
        print(f"missing: {STREAMER_SCRIPT}, run: badgemaxxer update --force")
        return EXIT_USAGE
    if not app._hand_token_to_streamer():
        print("could not pass the login to the streamer")
        return EXIT_FAILED
    timer = getattr(app, "_handoff_timer", None)
    if timer:
        timer.cancel()
    argv = [node, str(STREAMER_SCRIPT), "--expect", str(me["id"]), *stream_args(cfg)]
    print(f"starting the streamer for @{me.get('username', '?')}: {' '.join(argv[2:])}", flush=True)
    os.chdir(STREAMER_DIR)
    os.execv(node, argv)


def run_watcher() -> int:
    cfg = load_config()
    if not (WATCHER_SCRIPT.parent / "watcher_session.json").is_file():
        print("no alt account token saved for the Watcher, run: badgemaxxer setup")
        return EXIT_USAGE
    if not cfg["target"]:
        print("the account to watch is not known, run: badgemaxxer setup")
        return EXIT_USAGE
    argv = [python_path(), str(WATCHER_SCRIPT), str(cfg["target"])]
    os.chdir(WATCHER_SCRIPT.parent)
    os.execv(argv[0], argv)


def run_gametime_child() -> int:
    bm = load_bm()
    path = slot_path(load_config())
    if path is not None:
        bm.STATE_STORAGE_PATH = path
    bm.ApplicationController._star_gate = lambda self, quiet=False: True
    spec = importlib.util.spec_from_file_location("badgemaxxer_gametime", GAMETIME_SCRIPT)
    if spec is None or spec.loader is None:
        print(f"cannot load {GAMETIME_SCRIPT}")
        return EXIT_FAILED
    module = importlib.util.module_from_spec(spec)
    sys.modules["badgemaxxer_gametime"] = module
    spec.loader.exec_module(module)
    module._load_main_module = lambda: bm
    return module.run_standalone()


def run_gametime() -> int:
    argv = [python_path(), str(Path(__file__).resolve()), "run", "gametime-child"]
    proc = subprocess.Popen(argv, cwd=str(WORKSPACE_DIR),
                            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            env=dict(os.environ, NO_COLOR="1"))
    assert proc.stdout is not None
    for raw in proc.stdout:
        text = ANSI.sub("", raw.decode("utf-8", "replace")).replace("\r", "\n")
        for line in text.splitlines():
            if line.strip():
                print(line.rstrip(), flush=True)
    return proc.wait()


def cmd_run(args: argparse.Namespace) -> int:
    return {"streamer": run_streamer, "watcher": run_watcher, "gametime": run_gametime,
            "gametime-child": run_gametime_child}[args.part]()


def remove_own_cron() -> bool:
    try:
        lines = subprocess.run(["crontab", "-l"], capture_output=True, text=True, timeout=15).stdout.splitlines()
        mine = [ln for ln in lines if "# BadgeMaxxer Game Time" in ln and str(GAMETIME_SCRIPT) in ln]
        if not mine:
            return False
        rest = "".join(ln + "\n" for ln in lines if ln not in mine)
        subprocess.run(["crontab", "-"], input=rest, text=True, timeout=15, check=True, capture_output=True)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def ask_time(default: str) -> str:
    while True:
        raw = input(f"  {paint(90, f'Time of day for Game Time, HH:MM [{default}]:')} ").strip() or default
        found = re.fullmatch(r"(\d{1,2}):(\d{2})", raw)
        if found and int(found.group(1)) < 24 and int(found.group(2)) < 60:
            return f"{int(found.group(1)):02d}:{found.group(2)}"
        fail("input", "use hours and minutes like 04:00")


def ask_alt_token(bm: Any, target: str) -> bool:
    sys.path.insert(0, str(WATCHER_SCRIPT.parent))
    try:
        import watcher_common
    except Exception as exc:
        fail("watcher", f"could not load the Watcher ({exc}), run: badgemaxxer update --force")
        return False
    saved = watcher_common.load_saved_token()
    if saved and watcher_common.token_user_id(saved) not in ("", target):
        if bm.arrow_menu("Alt account", ["Keep the saved alt account", "Use another alt account"]) == 0:
            return True
    info("Paste the token of the alt account that watches (not the streaming account):")
    for _ in range(3):
        raw = bm.secret_store.masked_input(f"  {paint(90, 'alt token:')} ")
        if not raw.strip():
            return False
        token, problem = bm.clean_token(raw)
        if not token:
            fail("token", problem)
            continue
        if watcher_common.token_user_id(token) == target:
            fail("token", "that is the streaming account, the Watcher needs a different (alt) account")
            continue
        watcher_common.save_token(token)
        ok("watcher", "alt token saved")
        return True
    return False


def pick_account(bm: Any, app: Any, cfg: dict[str, Any]) -> bool:
    slots = [path for path in bm.account_slots() if bm.read_slot_token(path)]
    if len(slots) < 2:
        if slots and slots[0] != bm.STATE_STORAGE_PATH:
            app._activate_slot(slots[0])
        cfg["slot"] = "" if not slots or slots[0] == bm.PRIMARY_STATE_PATH else str(slots[0].relative_to(WORKSPACE_DIR))
        return True
    info("checking your saved accounts ...")
    accounts = bm.list_accounts(app._account_props())
    start = next((i for i, acc in enumerate(accounts) if acc["id"] == cfg.get("account")), 0)
    pick = app._account_menu("Which account should this server use?", accounts, start=start, mark_current=False)
    if pick is None:
        return False
    chosen = accounts[pick]["path"]
    if chosen != bm.STATE_STORAGE_PATH:
        app._activate_slot(chosen)
    cfg["slot"] = "" if chosen == bm.PRIMARY_STATE_PATH else str(chosen.relative_to(WORKSPACE_DIR))
    return True


def ask_tray(bm: Any, desktop: str, current: bool) -> bool:
    if desktop == "tray":
        info("This computer has a desktop with a system tray. The icon shows whether it streams, its menu has")
        info("Start, Stop, Log and Errors. It starts with the desktop and does not need a terminal.")
        return bm.arrow_menu("Show BadgeMaxxer in the system tray?", ["Yes (recommended)", "No"], 0 if current or not configured() else 1) == 0
    if desktop == "no-tray":
        info("A desktop session runs, but it has no system tray for app icons right now.")
        info("Plain GNOME needs the AppIndicator extension for that, KDE, Cinnamon, XFCE and MATE have one.")
        return bm.arrow_menu("Set up the tray icon anyway? It shows once the desktop has a tray", ["No", "Yes"], 1 if current else 0) == 1
    info("This computer has a desktop, but you are not logged in to it right now.")
    return bm.arrow_menu("Show BadgeMaxxer in the system tray when you log in to the desktop?", ["Yes", "No"], 0 if current else 1) == 0


def setup_login(bm: Any, app: Any, cfg: dict[str, Any]) -> dict[str, Any] | None:
    server_github_login(bm)
    if not app._star_gate():
        return None
    if not pick_account(bm, app, cfg):
        return None
    for attempt in range(3):
        if not app.state.token:
            app._prompt_account_token(token_first=True)
            if not app.state.token:
                fail("token", "a Discord account token is needed")
                return None
        if not app.state.cookie:
            app._choose_cookie(0)
            if not app.state.cookie:
                fail("cookie", "could not fetch a cookie from discord.com, run BadgeMaxxer.py once and set one in the credentials menu")
                return None
        passed, detail, me = account_check(app)
        if passed:
            ok("account", detail)
            if "nostore" in bm.secret_store._warned:
                info("the login is stored in the BadgeMaxxer folder with mode 0600, a server has no desktop keyring")
            return me
        fail("account", detail)
        if "rejected" not in detail:
            return None
        app.state.token = ""
        app.state.persist()
    return None


def setup_streaming(bm: Any, app: Any, cfg: dict[str, Any]) -> bool:
    names = {4: "10 hours on, 30 min break, repeat (recommended)", 3: "2 hours on, 15 min break, repeat",
             2: "1 hour on, 15 min break, repeat", 5: "Own rhythm"}
    start = SERVER_MODES.index(cfg["mode"]) if cfg["mode"] in SERVER_MODES else 0
    pick = bm.arrow_menu("Streaming mode", [names[m] for m in SERVER_MODES], start)
    if pick is None:
        return False
    cfg["mode"] = SERVER_MODES[pick]
    if cfg["mode"] == 5:
        cfg["own_hours"] = app._ask_number("Hours on", float(cfg["own_hours"]), 0.5, 10, whole=False)
        cfg["own_break"] = int(app._ask_number("Break in minutes", int(cfg["own_break"]), 15, bm.STREAM_BREAK_MAX))
    app.state.stream_channel_id, app.state.stream_channel_name = cfg["channel"], cfg["channel_name"] or "Auto"
    app._pick_stream_channel()
    cfg["channel"], cfg["channel_name"] = app.state.stream_channel_id or "", app.state.stream_channel_name or "Auto"
    ok("channel", cfg["channel_name"])
    choices = ["Nobody extra, the BadgeMaxxer server's watchers watch (recommended)",
               "My alt account, run the Watcher on this server too",
               "Someone else, or another device, watches"]
    if cfg["channel"]:
        warn("watcher", "the BadgeMaxxer server's watchers only watch its Streaming channels (Auto). "
                        "In another channel somebody has to watch, or nothing counts")
    pick = bm.arrow_menu("Who watches the stream?", choices, 1 if cfg["watcher"] else 0)
    if pick is None:
        return False
    cfg["watcher"] = pick == 1
    if cfg["watcher"] and not ask_alt_token(bm, cfg["account"]):
        warn("watcher", "no alt token, the Watcher stays off")
        cfg["watcher"] = False
    cfg["target"] = cfg["account"]
    return True


def watch_first_start(since_ts: float) -> bool:
    info(f"watching the streamer for up to {WATCH_SEC} seconds ...")
    stamp = datetime.fromtimestamp(since_ts).strftime("%Y-%m-%d %H:%M:%S")
    seen, live, deadline = 0, "", time.time() + WATCH_SEC
    while time.time() < deadline:
        time.sleep(3)
        lines = journal([SERVICE["streamer"]], "-o", "cat", f"--since={stamp}")
        for line in lines[seen:]:
            text = ANSI.sub("", line).strip()
            if text:
                print(f"    {paint(90, '|')} {text[:200]}")
        seen = len(lines)
        found = [ANSI.sub("", l) for l in lines if re.search(r"\bLIVE \(\d+ viewers?\)", l)]
        if found:
            live = found[-1]
            if not re.search(r"\bLIVE \(0 viewers", live):
                break
        state = unit_info(SERVICE["streamer"])
        if state.get("ActiveState") == "failed" or state.get("SubState") == "auto-restart":
            break
    if live and not re.search(r"\bLIVE \(0 viewers", live):
        ok("stream", "LIVE with a viewer, the hours count")
        return True
    if live:
        warn("stream", "LIVE, but no viewer yet, so nothing counts. The BadgeMaxxer server's watchers join within a few "
                       "minutes, check with: badgemaxxer status")
        return True
    fail("stream", "not live yet. See what went wrong with: badgemaxxer errors (and badgemaxxer check for the network)")
    return False


def cmd_setup(args: argparse.Namespace) -> int:
    title(f"BadgeMaxxer {app_version()} · server setup")
    if not sys.platform.startswith("linux"):
        fail("system", "server mode runs on Linux with systemd. On Windows and macOS use BadgeMaxxer's menu")
        return EXIT_FAILED
    if not sys.stdin.isatty():
        fail("setup", "setup asks a few questions, run it in a terminal (over SSH is fine)")
        return EXIT_USAGE
    bm = load_bm()
    if bm.is_native_termux():
        fail("system", "plain Termux has no systemd. On Android follow the Android guide instead")
        return EXIT_FAILED
    up, detail = user_manager()
    if not up and enable_linger():
        time.sleep(2)
        up, detail = user_manager()
    if not up:
        fail("systemd", f"the systemd user manager is not reachable ({detail})")
        info("Log in as this user directly (ssh user@server), not with su or sudo -i, then run: badgemaxxer setup")
        return EXIT_FAILED
    ok("system", f"{os_name()} · systemd user manager {detail} · user {user_name()}")
    if os.geteuid() == 0:
        warn("system", "running as root works, a normal user is safer for the Discord tokens")

    step = iter(range(1, 20))
    title(f"{next(step)}. Network")
    if not network_check():
        if bm.arrow_menu("The network check failed", ["Stop here (recommended)", "Go on anyway"]) != 1:
            return EXIT_FAILED

    title(f"{next(step)}. Login")
    app = bm.ApplicationController()
    cfg = load_config()
    me = setup_login(bm, app, cfg)
    if not me:
        return EXIT_FAILED
    cfg["account"], cfg["account_name"] = str(me["id"]), str(me.get("username") or me["id"])
    try:
        bm.join_support_server(app.state, app.runtime_context.encoded_properties, app.terminal)
    except Exception:
        pass

    title(f"{next(step)}. Streaming")
    cfg["streamer"] = bm.arrow_menu("Stream around the clock (Go Live badge)?",
                                    ["Yes (recommended)", "No"], 0 if cfg["streamer"] else 1) == 0
    if cfg["streamer"]:
        if not setup_streaming(bm, app, cfg):
            return EXIT_FAILED
        others = menu_streamers(cfg["account"])
        if others:
            fail("streamer", f"a streamer for this account already runs on this computer (PID {', '.join(map(str, others))}). "
                             "Stop it first, the same account cannot stream twice")
            return EXIT_FAILED
        info("Checking Node.js, ffmpeg and the streamer's packages ...")
        if not app._streamer_preflight():
            fail("streamer", "the streamer cannot run on this system yet, see above")
            return EXIT_FAILED
        ok("streamer", "ready")

    title(f"{next(step)}. Game Time")
    info("Sends up to 24 hours of Game Time once a day (Endpoint run, no Discord app needed). Discord may not count it.")
    cfg["gametime"] = bm.arrow_menu("Game Time once a day?", ["Yes", "No"], 0 if cfg["gametime"] or not configured() else 1) == 0
    if cfg["gametime"]:
        cfg["gametime_at"] = ask_time(cfg["gametime_at"])

    desktop = desktop_state()
    if desktop:
        title(f"{next(step)}. Tray icon")
        cfg["tray"] = ask_tray(bm, desktop, cfg["tray"])
    else:
        cfg["tray"] = False

    title(f"{next(step)}. Summary")
    info(f"account     @{cfg['account_name']} ({cfg['account']})")
    info(f"streamer    {'on · ' + mode_label(cfg) + ' · channel ' + cfg['channel_name'] if cfg['streamer'] else 'off'}")
    info(f"watcher     {'alt account on this server' if cfg['watcher'] else 'not on this server'}")
    info(f"game time   {'every day at ' + cfg['gametime_at'] if cfg['gametime'] else 'off'}")
    if desktop:
        info(f"tray icon   {'on, starts with the desktop' if cfg['tray'] else 'off'}")
    info("runs as systemd user services, starts again after a reboot")
    if bm.arrow_menu("Set it up like this?", ["Yes, set it up", "Cancel"]) != 0:
        warn("setup", "cancelled, nothing was changed")
        return EXIT_FAILED

    title(f"{next(step)}. Services")
    if not enable_linger():
        warn("autostart", "linger could not be turned on, the services stop when you log out "
                          f"(fix: sudo loginctl enable-linger {user_name()}, then badgemaxxer setup)")
    else:
        ok("autostart", "linger on, runs without a login and after a reboot")
    if cfg["gametime"] and remove_own_cron():
        ok("game time", "removed the old cron task of this folder, the service timer replaces it")
    save_config(cfg)
    write_units(cfg)
    unused = [u for p, u in (("streamer", SERVICE["streamer"]), ("watcher", SERVICE["watcher"]), ("gametime", TIMER))
              if not cfg[p]]
    unused = known(unused)
    if unused:
        sc("disable", "--now", *unused)
    started = time.time()
    units = wanted_units(cfg)
    if units:
        running = [u for u in units if u.endswith(".service") and unit_info(u).get("ActiveState") in ("active", "activating")]
        sc("reset-failed", *units)
        done = sc("enable", "--now", *units)
        if running:
            sc("restart", *running)
        if done.returncode:
            fail("services", (done.stderr or "").strip() or "systemctl failed")
            return EXIT_FAILED
        ok("services", ", ".join(units))
    launcher = write_launcher()
    ok("command", f"{launcher}" + ("" if on_path(launcher) else " (see the note at the end)"))
    if cfg["tray"]:
        write_autostart()
        if desktop != "tray":
            ok("tray", "set up, the icon shows when you log in to the desktop")
        elif start_tray():
            ok("tray", "the icon is in the system tray now and starts with the desktop")
        else:
            warn("tray", "set up for the next login, it could not be started now (try: badgemaxxer tray)")
    else:
        removed = remove_autostart()
        if stop_tray() or removed:
            ok("tray", "the tray icon is off")

    if cfg["streamer"]:
        title(f"{next(step)}. First stream")
        watch_first_start(started)

    title("Done. Commands:")
    print_commands(cfg, full=False)
    print()
    return EXIT_OK


def load_tray() -> Any:
    folder = str(WORKSPACE_DIR / "lib")
    if folder not in sys.path:
        sys.path.insert(0, folder)
    try:
        import tray
    except ImportError:
        return None
    return tray


def use_session_bus() -> None:
    for key, value in user_env().items():
        if key in ("XDG_RUNTIME_DIR", "DBUS_SESSION_BUS_ADDRESS") and not os.environ.get(key):
            os.environ[key] = value


def graphical_session() -> bool:
    try:
        done = subprocess.run(["loginctl", "show-user", user_name(), "--property=Sessions", "--value"],
                              capture_output=True, text=True, timeout=15)
        for session in done.stdout.split():
            kind = subprocess.run(["loginctl", "show-session", session, "--property=Type", "--value"],
                                  capture_output=True, text=True, timeout=15).stdout.strip()
            if kind in ("x11", "wayland", "mir"):
                return True
    except (OSError, subprocess.TimeoutExpired):
        pass
    return False


def desktop_state() -> str:
    tray = load_tray()
    if tray is None or os.environ.get("BADGEMAXXER_NO_TRAY", "").strip().lower() in ("1", "true", "yes"):
        return ""
    use_session_bus()
    if tray.available():
        return "tray"
    if graphical_session():
        return "no-tray"
    sessions = [Path("/usr/share/xsessions"), Path("/usr/share/wayland-sessions")]
    return "desktop" if any(any(folder.glob("*.desktop")) for folder in sessions if folder.is_dir()) else ""


def autostart_path() -> Path:
    base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(base) / "autostart" / "badgemaxxer-tray.desktop"


def desktop_quote(arg: str) -> str:
    text = arg
    if not text or re.search(r"[\s\"'\\<>~|&;$*?#()`]", text):
        text = '"' + re.sub(r'(["`$\\])', r"\\\1", text) + '"'
    return text.replace("\\", "\\\\").replace("%", "%%")


def write_autostart() -> Path:
    path = autostart_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    command = " ".join(desktop_quote(a) for a in (python_path(), str(Path(__file__).resolve()), "tray"))
    path.write_text("[Desktop Entry]\nType=Application\nName=BadgeMaxxer tray\n"
                    "Comment=Shows the BadgeMaxxer server mode in the system tray\n"
                    f"Exec={command}\nTerminal=false\nNoDisplay=true\nX-GNOME-Autostart-enabled=true\n", encoding="utf-8")
    return path


def remove_autostart() -> bool:
    path = autostart_path()
    try:
        if str(Path(__file__).resolve()) in path.read_text(encoding="utf-8"):
            path.unlink()
            return True
    except OSError:
        pass
    return False


def tray_pid_path() -> Path:
    return Path(user_env().get("XDG_RUNTIME_DIR") or tempfile.gettempdir()) / f"badgemaxxer-tray-{os.getuid()}.pid"


def tray_pid() -> int:
    try:
        pid = int(tray_pid_path().read_text(encoding="utf-8").strip())
        words = [w.decode("utf-8", "replace") for w in Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0")]
    except (OSError, ValueError):
        return 0
    return pid if str(Path(__file__).resolve()) in words and "tray" in words else 0


def tray_lock() -> Any:
    import fcntl
    path = tray_pid_path()
    try:
        fh = open(path, "a+", encoding="utf-8")
    except OSError:
        return None
    try:
        fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    fh.seek(0)
    fh.truncate()
    fh.write(str(os.getpid()))
    fh.flush()
    return fh


def stop_tray() -> bool:
    pid = tray_pid()
    if not pid:
        return False
    try:
        os.kill(pid, signal.SIGTERM)
    except OSError:
        return False
    return True


def graphical_env() -> dict[str, str]:
    env = user_env()
    for key in ("TMUX", "TMUX_PANE"):
        env.pop(key, None)
    for line in (sc("show-environment").stdout or "").splitlines():
        key, _, value = line.partition("=")
        if key in TRAY_ENV and not env.get(key) and not value.startswith("$'"):
            env[key] = value
    return env


def start_tray() -> bool:
    if tray_pid():
        return True
    argv = [python_path(), str(Path(__file__).resolve()), "tray"]
    run = shutil.which("systemd-run")
    for cmd in ([run, "--user", "--scope", "--quiet", "--collect", *argv] if run else None, argv):
        if not cmd:
            continue
        try:
            subprocess.Popen(cmd, cwd=str(WORKSPACE_DIR), env=graphical_env(), stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError:
            continue
        for _ in range(20):
            time.sleep(0.25)
            if tray_pid():
                return True
    return False


def stamp_epoch(stamp: str) -> float:
    when = parse_stamp(stamp)
    return when.timestamp() if when else 0.0


def streamer_status(started: float) -> tuple[str, list[str]]:
    lines = journal([SERVICE["streamer"]], "-o", "short-unix", "-n", "300", f"--since=@{int(started)}")
    for line in reversed(lines):
        try:
            when = float(line.split(None, 1)[0])
        except (ValueError, IndexError):
            continue
        msg = clean_message(line)
        found = STREAM_STATUS.search(msg)
        if not found:
            continue
        counted = re.search(r"(\d+:\d\d:\d\d) counted", msg)
        rnd = re.search(r"round ([\d.]+)/(\d+)h", msg)
        extra = []
        if counted or rnd:
            extra.append("Counted: " + " · ".join(
                ([f"{counted.group(1)} this run"] if counted else []) + ([f"round {rnd.group(1)} of {rnd.group(2)}h"] if rnd else [])))
        viewers, back_in, back_at = found.group(1), found.group(2), found.group(3)
        if viewers is not None and int(viewers) > 0:
            return "live", [f"Streamer: LIVE, {viewers} viewer{'' if viewers == '1' else 's'}", *extra]
        if viewers is not None:
            return "wait", ["Streamer: LIVE, waiting for a viewer (hours paused)", *extra]
        if back_in:
            return "wait", [f"Streamer: break until {datetime.fromtimestamp(when + int(back_in) * 60):%H:%M}"]
        if back_at:
            return "wait", [f"Streamer: break until {back_at}"]
        word = found.group(0)
        text = "internet down, rejoins when it is back" if word.startswith("down") else word
        return "wait", [f"Streamer: {text}", *extra]
    return "wait", ["Streamer: starting"]


class ServerTray:
    def __init__(self, tray: Any, stop: threading.Event) -> None:
        self.stop, self.wake, self.busy = stop, threading.Event(), threading.Lock()
        self.note, self.note_at = "", 0.0
        self.errors, self.errors_at = 0, 0.0
        self.badges: list[tuple[str, str]] = []
        self.badges_due, self.badges_busy = 0.0, False
        self.badges_seen: dict[int, tuple[float, str]] = {}
        self.bm: Any = None
        self.bm_lock = threading.Lock()
        self.icon = tray.Tray(TRAY_ID, "BadgeMaxxer", on_activate=lambda: self.terminal("status", hold=True))
        self.tray = tray

    def main_module(self) -> Any:
        with self.bm_lock:
            if self.bm is None:
                self.bm = load_bm()
            return self.bm

    def fetch_badges(self) -> None:
        try:
            bm = self.main_module()
            self.badges = bm.tray_badges(open_app(bm, load_config()), self.badges_seen)
        except (Exception, SystemExit) as exc:
            self.badges = [("badge:error", f"Badges: not available ({exc})")]
        finally:
            self.badges_busy = False
            self.wake.set()

    def check_badges(self) -> None:
        if self.badges_busy or time.monotonic() < self.badges_due or not load_config()["account"]:
            return
        self.badges_busy, self.badges_due = True, time.monotonic() + TRAY_BADGES_SEC
        threading.Thread(target=self.fetch_badges, name="badges", daemon=True).start()

    def view(self) -> tuple[str, str, list[tuple[str, str]], dict[str, str]]:
        cfg = load_config()
        states = {u: unit_info(u) for u in wanted_units(cfg)}
        lines = [("account", f"Account: {cfg['account_name'] or 'unknown'} · ID {cfg['account']}" if cfg["account"] else "Account: not set up")]
        state, head = "off", "off"
        st = states.get(SERVICE["streamer"], {})
        active, sub = st.get("ActiveState", ""), st.get("SubState", "")
        if not cfg["streamer"]:
            lines.append(("streamer", "Streamer: off in the setup"))
        elif st.get("LoadState") in ("", "not-found"):
            lines.append(("streamer", "Streamer: not set up, run: badgemaxxer setup"))
        elif active == "failed":
            state, head = "error", "error"
            lines.append(("streamer", f"Streamer: stopped after errors ({st.get('Result', '?')}), see Errors"))
        elif active == "activating" and sub == "auto-restart":
            state, head = "error", "error"
            lines.append(("streamer", f"Streamer: error, starts again in {RESTART_SEC}s"))
        elif active in ("active", "activating", "reloading"):
            state, more = streamer_status(stamp_epoch(st.get("ActiveEnterTimestamp", "")))
            head = "LIVE" if state == "live" else "waiting"
            lines += [("streamer" if n == 0 else "counted", text) for n, text in enumerate(more)]
        else:
            lines.append(("streamer", "Streamer: stopped"))
        if cfg["watcher"]:
            wt = states.get(SERVICE["watcher"], {})
            lines.append(("watcher", f"Watcher: {wt.get('ActiveState') or 'not set up'}"))
            if wt.get("ActiveState") == "failed" and state != "error":
                state, head = "error", "Watcher error"
        lines += self.badges
        try:
            stats = json.loads(STREAMER_STATS.read_text(encoding="utf-8"))
            lines.append(("total", f"Total streamed: {float(stats.get('totalHours') or 0):.2f}h over {int(stats.get('sessions') or 0)} sessions"))
        except (OSError, ValueError, TypeError, AttributeError):
            pass
        if cfg["gametime"]:
            timer = states.get(TIMER, {})
            nxt = fmt_time(timer.get("NextElapseUSecRealtime", "")) if timer.get("ActiveState") == "active" else ""
            lines.append(("gametime", f"Daily Game Time run: {nxt}" if nxt else "Daily Game Time run: off"))
        if self.note and time.monotonic() - self.note_at < 180:
            lines.append(("note", self.note))
        return state, head, lines, {u: i.get("ActiveState", "") for u, i in states.items()}

    def refresh(self) -> None:
        state, head, lines, active = self.view()
        on = [u for u, a in active.items() if a in ("active", "activating", "reloading")]
        failed = [u for u, a in active.items() if a == "failed"]
        services = [u for u in on + failed if u.endswith(".service")]
        if time.monotonic() - self.errors_at > TRAY_ERRORS_SEC:
            self.errors, self.errors_at = len(find_errors(24)), time.monotonic()
        item = self.tray.MenuItem
        self.icon.set_state(state)
        self.icon.set_tooltip(f"BadgeMaxxer · {head}", [text for _, text in lines])
        self.icon.set_menu([*(item(text, enabled=False, key=f"info:{key}") for key, text in lines),
                            item(separator=True),
                            item("Start", lambda: self.action("start"), enabled=len(on) < len(active)),
                            item("Stop", lambda: self.action("stop"), enabled=bool(on or failed)),
                            item("Restart", lambda: self.action("restart"), enabled=bool(services)),
                            item(separator=True),
                            item("Status", lambda: self.terminal("status", hold=True)),
                            item("Log", lambda: self.terminal("logs")),
                            *((item(f"Errors ({self.errors})", lambda: self.terminal("errors", hold=True), key="errors"),)
                              if self.errors else ()),
                            item("Open BadgeMaxxer", self.open_menu),
                            item(separator=True),
                            item("Quit tray", self.quit)])

    def say(self, text: str) -> None:
        self.note, self.note_at = text, time.monotonic()
        self.wake.set()

    def action(self, name: str) -> None:
        if not self.busy.acquire(blocking=False):
            return
        try:
            self.say(f"{name.capitalize()}: running ...")
            try:
                done = subprocess.run([python_path(), str(Path(__file__).resolve()), name], capture_output=True, text=True,
                                      stdin=subprocess.DEVNULL, env=dict(user_env(), NO_COLOR="1"), timeout=300)
                output, code = (done.stdout or "") + (done.stderr or ""), done.returncode
            except (OSError, subprocess.TimeoutExpired) as exc:
                output, code = str(exc), 1
            failed = [m.group(1) for m in re.finditer(r"^\s+x\s+\S+\s+(.+)$", ANSI.sub("", output), re.M)]
            self.errors_at = 0.0
            self.say(f"{name.capitalize()}: " + ("done" if code == 0 else (failed[0] if failed else f"failed (exit {code})"))[:160])
        finally:
            self.busy.release()

    def open_window(self, argv: list[str], hold: bool = False) -> None:
        try:
            if self.bm is None:
                self.bm = load_bm()
            terminal = self.bm.find_terminal_posix()
        except (Exception, SystemExit) as exc:
            self.say(f"No terminal: {exc}")
            return
        if not terminal or terminal in (self.bm.TMUX_ONLY, self.bm.MACOS_TERMINAL):
            self.say("No terminal program found to open a window")
            return
        if hold:
            argv = ["sh", "-c", '"$@"; printf "\\n  Press Enter to close this window. "; read _', "sh", *argv]
        try:
            subprocess.Popen([*terminal, "sh", "-c", 'cd "$0" && exec "$@"', str(WORKSPACE_DIR), *argv],
                             cwd=str(WORKSPACE_DIR), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL, start_new_session=True)
        except OSError as exc:
            self.say(f"The terminal could not be opened ({exc})")

    def terminal(self, command: str, hold: bool = False) -> None:
        self.open_window([python_path(), str(Path(__file__).resolve()), command], hold)

    def open_menu(self) -> None:
        self.open_window([python_path(), str(MAIN_SCRIPT)])

    def quit(self) -> None:
        self.stop.set()
        self.wake.set()

    def run(self) -> int:
        gone = 0.0
        while not self.stop.is_set() and configured():
            self.check_badges()
            self.refresh()
            if self.icon.start() and self.icon.visible():
                gone = 0.0
            elif not gone:
                gone = time.monotonic()
            elif time.monotonic() - gone > TRAY_GONE_SEC:
                break
            self.wake.wait(TRAY_POLL_SEC)
            self.wake.clear()
        self.icon.stop()
        return EXIT_OK


def cmd_tray(args: argparse.Namespace) -> int:
    if need_setup():
        return EXIT_FAILED
    tray = load_tray()
    if tray is None:
        fail("tray", "lib/tray.py is missing, run: badgemaxxer update")
        return EXIT_FAILED
    use_session_bus()
    os.environ.pop("TMUX", None)
    lock = tray_lock()
    if lock is None:
        ok("tray", "the tray icon already runs")
        return EXIT_OK
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    deadline = time.monotonic() + TRAY_WAIT_SEC
    while not tray.available():
        if time.monotonic() > deadline:
            fail("tray", "no system tray was found on this desktop (plain GNOME needs the AppIndicator extension)")
            return EXIT_FAILED
        if stop.wait(3):
            return EXIT_OK
    app = ServerTray(tray, stop)
    signal.signal(signal.SIGTERM, lambda *_: app.quit())
    ok("tray", "the icon is in the system tray, its menu has Quit tray")
    try:
        return app.run()
    finally:
        app.icon.stop()
        lock.close()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="badgemaxxer", description="BadgeMaxxer server mode: runs the streamer and "
                                     "Game Time as systemd user services on a Linux server.")
    sub = parser.add_subparsers(dest="command", metavar="command")
    sub.add_parser("setup", help="set up or change the server mode (asks a few questions)")
    for name, text in (("start", "start and turn on autostart"), ("stop", "stop and turn off autostart"),
                       ("restart", "restart the streamer (and Watcher)")):
        cmd = sub.add_parser(name, help=text)
        cmd.add_argument("parts", nargs="*", metavar="part", help="streamer, watcher or gametime (default: all set up)")
    sub.add_parser("status", help="what runs, LIVE, hours, next Game Time, updates")
    logs = sub.add_parser("logs", help="show the log live")
    logs.add_argument("parts", nargs="*", metavar="part", help="streamer, watcher or gametime (default: all)")
    logs.add_argument("-n", "--lines", type=int, default=50, help="lines of history first (default 50)")
    logs.add_argument("--no-follow", action="store_true", help="print and quit")
    errors = sub.add_parser("errors", help="only errors and warnings, with hints")
    errors.add_argument("--hours", type=int, default=24, help="look back this many hours (default 24)")
    errors.add_argument("--limit", type=int, default=25, help="show at most this many (default 25)")
    sub.add_parser("kill", help="hard stop of every BadgeMaxxer service")
    update = sub.add_parser("update", help="install the newest release and restart the services")
    update.add_argument("--tag", default="", help="install this release tag instead of the newest")
    update.add_argument("--force", action="store_true", help="install even if it is the same version")
    check = sub.add_parser("check", help="network check: IP, DNS, HTTPS, gateway, UDP")
    check.add_argument("--no-account", dest="account", action="store_false", help="skip the check with the saved login")
    sub.add_parser("gametime", help="send today's Game Time now")
    sub.add_parser("tray", help="show the server mode in the system tray of this desktop")
    sub.add_parser("uninstall", help="remove the services, then asks whether to delete the BadgeMaxxer folder")
    sub.add_parser("version", help="show the version")
    sub.add_parser("help", help="all commands in short")
    run = sub.add_parser("run")
    run.add_argument("part", choices=(*PARTS, "gametime-child"))
    post = sub.add_parser("post-update")
    post.add_argument("units", nargs="*")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command in (None, "help"):
        return cmd_help(args)
    if args.command == "version":
        print(app_version())
        return EXIT_OK
    handlers = {"setup": cmd_setup, "start": cmd_start, "stop": cmd_stop, "restart": cmd_restart, "status": cmd_status,
                "logs": cmd_logs, "errors": cmd_errors, "kill": cmd_kill, "update": cmd_update, "check": cmd_check,
                "gametime": cmd_gametime, "tray": cmd_tray, "uninstall": cmd_uninstall, "run": cmd_run, "post-update": cmd_post_update}
    try:
        return handlers[args.command](args)
    except KeyboardInterrupt:
        print()
        return EXIT_FAILED
    except EOFError:
        print("\nno input, stopped")
        return EXIT_FAILED


if __name__ == "__main__":
    sys.exit(main())
