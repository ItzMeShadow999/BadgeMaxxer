#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Protocol, Sequence

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
PROGRESS_PATH = Path(__file__).resolve().parent / "gametime_auto.json"
LOCK_PATH = Path(__file__).resolve().parent / "gametime_auto.lock"
STANDINS_SCRIPT = Path(__file__).resolve().parent / "StandIns.py"

AUTO_GAME_HOURS = 0.472
AUTO_DAILY_HOURS = 24.0
SCHEDULE_NAME = "BadgeMaxxer Game Time"
CRON_MARK = "# BadgeMaxxer Game Time"
SCHEDULE_DEFAULT_TIME = "09:00"

EXIT_OK = 0
EXIT_FAILED = 1
EXIT_USAGE = 2
EXIT_BUSY = 3

TerminalInterface = Any


class DetectableTitle(Protocol):
    title_id: str
    display_name: str
    binary_name: str


HOST: Any = None


def setup(host: Any) -> None:
    global HOST
    HOST = host


def _main_module(app: Any) -> Any:
    return sys.modules[type(app).__module__]


class AutoProgress:

    def __init__(self, path: Path = PROGRESS_PATH) -> None:
        self.path = path
        self.index = 0
        self.last_id = ""
        self.games = 0
        self.hours = 0.0
        self.runs = 0
        self.updated = ""
        self.last_result = ""
        self.day = ""
        self.day_hours = 0.0
        self.account = ""
        self.others = {}
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.account = str(data.get("account", ""))
            self.day = str(data.get("day", ""))
            self.day_hours = max(0.0, float(data.get("day_hours", 0.0)))
            self.index = max(0, int(data.get("index", 0)))
            self.last_id = str(data.get("last_id", ""))
            self.games = max(0, int(data.get("games", 0)))
            self.hours = max(0.0, float(data.get("hours", 0.0)))
            self.runs = max(0, int(data.get("runs", 0)))
            self.updated = str(data.get("updated", ""))
            self.last_result = str(data.get("last_result", ""))
            others = data.get("others")
            if isinstance(others, dict):
                self.others = {str(k): [max(0, int(v[0])), str(v[1]), str(v[2]), max(0.0, float(v[3]))]
                               for k, v in others.items() if isinstance(v, list) and len(v) == 4}
        except (OSError, ValueError, TypeError, AttributeError):
            pass

    def save(self) -> None:
        data = {"index": self.index, "last_id": self.last_id, "games": self.games, "hours": round(self.hours, 4),
                "runs": self.runs, "updated": self.updated, "last_result": self.last_result,
                "day": self.day, "day_hours": round(self.day_hours, 4), "account": self.account, "others": self.others}
        tmp = self.path.with_name(self.path.name + ".tmp")
        try:
            tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
            os.replace(tmp, self.path)
        except OSError:
            pass

    def resume_index(self, titles: Sequence[DetectableTitle]) -> int:
        idx = min(self.index, len(titles))
        if self.last_id and idx > 0 and titles[idx - 1].title_id != self.last_id:
            for pos, title in enumerate(titles):
                if title.title_id == self.last_id:
                    return pos + 1
        return idx

    def hours_today(self) -> float:
        return self.day_hours if self.day == time.strftime("%Y-%m-%d") else 0.0

    def titles_left_today(self) -> int:
        return max(0, int((AUTO_DAILY_HOURS - self.hours_today() + 1e-9) // AUTO_GAME_HOURS))

    def mark(self, position: int, title: DetectableTitle, ran_hours: float, credited: bool,
             advance: bool = True, save: bool = True) -> None:
        if advance:
            self.index = position + 1
            self.last_id = title.title_id
        self.day_hours = self.hours_today() + ran_hours
        self.day = time.strftime("%Y-%m-%d")
        self.hours += ran_hours
        self.games += 1 if credited else 0
        self.updated = time.strftime("%Y-%m-%d %H:%M:%S")
        if save:
            self.save()


class RunLock:

    def __init__(self, path: Path = LOCK_PATH) -> None:
        self.path = path
        self.fh: Any = None

    def acquire(self) -> bool:
        try:
            self.fh = open(self.path, "a+")
            self.fh.seek(0, 2)
            if self.fh.tell() == 0:
                self.fh.write("0")
                self.fh.flush()
            self.fh.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(self.fh.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except OSError:
            self.release()
            return False

    def release(self) -> None:
        if self.fh is None:
            return
        try:
            if os.name == "nt":
                import msvcrt
                self.fh.seek(0)
                msvcrt.locking(self.fh.fileno(), msvcrt.LK_UNLCK, 1)
        except OSError:
            pass
        try:
            self.fh.close()
        except OSError:
            pass
        self.fh = None


class GameTime:
    def __init__(self, app: Any) -> None:
        self.app = app
        self._standins: Any = None

    @property
    def terminal(self) -> TerminalInterface:
        return self.app.terminal

    @property
    def state(self) -> Any:
        return self.app.state

    def game_time_menu(self) -> None:
        T = self.terminal
        arrow_menu = getattr(HOST, "arrow_menu", None)
        if arrow_menu is None:
            self.run_auto()
            self.app._pause()
            return
        while True:
            T.display_header()
            T.log(f"{T.COLOR_MUTED}Discord caps Game Time at {AUTO_DAILY_HOURS:g}h a day on its own servers, nothing here can lift that.{T.COLOR_RESET}")
            print()
            idx = arrow_menu("Game Time", [
                f"Recommended · Endpoint run ({AUTO_GAME_HOURS:g}h per title, {AUTO_DAILY_HOURS:g}h a day, no Discord app needed)",
                "Stand-ins (real games on the Discord desktop app)",
                "Back to Main menu",
            ])
            if idx is None or idx == 2:
                return
            if idx == 0:
                if self._endpoint_menu():
                    return
                continue
            standins = self._load_standins()
            if standins is None:
                self.app._pause("go back")
                continue
            standins.game_time_menu()
            return

    def _endpoint_menu(self) -> bool:
        T = self.terminal
        while True:
            T.display_header()
            idx = HOST.arrow_menu("Endpoint run", [
                "Manual · run today's batch now",
                "Auto · send every day (scheduled task, fetches a fresh cookie each day)",
                "Back",
            ])
            if idx is None or idx == 2:
                return False
            if idx == 0:
                self.run_auto()
                self.app._pause()
                return True
            self._auto_menu()

    def _auto_menu(self) -> None:
        T = self.terminal
        bm = _main_module(self.app)
        while True:
            T.display_header()
            idx = HOST.arrow_menu("Auto send every day", [
                "Set up the daily task",
                "Remove the daily task",
                "Show status",
                "Back",
            ])
            if idx is None or idx == 3:
                return
            print()
            if idx == 0:
                at = SCHEDULE_DEFAULT_TIME
                if _schedule_supported():
                    at = input(f"  {T.COLOR_MUTED}time of day, HH:MM [{SCHEDULE_DEFAULT_TIME}]:{T.COLOR_RESET} ").strip() or SCHEDULE_DEFAULT_TIME
                install_schedule(at, bm)
            elif idx == 1:
                remove_schedule()
            else:
                show_status()
            self.app._pause("go back")

    def _load_standins(self) -> Any:
        T = self.terminal
        if self._standins is not None:
            return self._standins
        if not STANDINS_SCRIPT.is_file():
            T.failure("stand-ins", f"missing: {STANDINS_SCRIPT}, run the install command again to get all files")
            return None
        name = "badgemaxxer_standins"
        try:
            spec = importlib.util.spec_from_file_location(name, STANDINS_SCRIPT)
            if spec is None or spec.loader is None:
                raise ImportError("not a loadable python file")
            module = importlib.util.module_from_spec(spec)
            sys.modules[name] = module
            spec.loader.exec_module(module)
            module.setup(HOST)
            self._standins = module.GameTime(self.app)
        except Exception as exc:
            sys.modules.pop(name, None)
            T.failure("stand-ins", f"could not load {STANDINS_SCRIPT}: {exc}")
            return None
        return self._standins

    def run_auto(self) -> int:
        T = self.terminal
        T.display_header()
        lock = RunLock()
        if not lock.acquire():
            T.failure("game time", f"another Game Time run is already active, or {LOCK_PATH} cannot be written")
            return EXIT_BUSY
        try:
            return self._run_locked()
        finally:
            lock.release()

    def _run_locked(self) -> int:
        T = self.terminal
        bm = _main_module(self.app)
        if not self.app._star_gate(quiet=True):
            T.failure("star", "GitHub star/follow check failed. Run BadgeMaxxer.py once, log in with GitHub, then run this again.")
            return EXIT_FAILED
        if not self._prepare_credentials(bm):
            return EXIT_FAILED
        if not self.app.catalog:
            T.log("loading detectable games catalog...")
            self.app.catalog = bm.load_game_catalog()
        titles = list(self.app.catalog)
        if not titles:
            T.failure("catalog", "Could not load the games list from Discord. Check the internet connection and try again.")
            return EXIT_FAILED

        progress = AutoProgress()
        account = bm.extract_account_snowflake(self.state.token)
        if progress.account and account and progress.account != account:
            progress.others[progress.account] = [progress.index, progress.last_id, progress.day, round(progress.day_hours, 4)]
            progress.index, progress.last_id, progress.day, progress.day_hours = progress.others.pop(account, [0, "", "", 0.0])
        progress.account = account or progress.account
        start = progress.resume_index(titles)
        remaining = len(titles) - start
        if remaining <= 0:
            T.success("game time", f"every title has been submitted once: {progress.games:,d} games, {progress.hours:,.1f}h added by this automation")
            T.log("if you set up the daily task, remove it in BadgeMaxxer under Game Time > Endpoint run > Auto")
            return EXIT_OK
        per_run = progress.titles_left_today()
        if per_run <= 0:
            T.success("game time", f"today's {AUTO_DAILY_HOURS:g}h are already submitted ({progress.hours_today():,.1f}h), the next run continues tomorrow")
            return EXIT_OK
        batch = min(per_run, remaining)
        entries = [(start + i, titles[start + i]) for i in range(batch)]
        T.separator()
        T.log(f"{T.COLOR_PRIMARY}Game Time auto{T.COLOR_RESET} · titles {start + 1}-{start + batch} of {len(titles)} · "
              f"{AUTO_GAME_HOURS:g}h each · {batch * AUTO_GAME_HOURS:,.1f}h in this run, {AUTO_DAILY_HOURS:g}h a day at most")
        T.log(f"{remaining:,d} titles left, about {-(-remaining // int(AUTO_DAILY_HOURS // AUTO_GAME_HOURS)):,d} daily runs")
        T.separator()

        done, failed = self._submit(bm, entries, progress)
        hours_done = done * AUTO_GAME_HOURS
        if done:
            progress.runs += 1
            self.state.total_games_claimed += done
            self.state.total_hours_claimed += hours_done
            self.state.persist()
            T.success("completed", f"{done} title(s) submitted, {hours_done:,.1f}h added")
        progress.last_result = f"{time.strftime('%Y-%m-%d')} {done} games, {hours_done:,.1f}h" + (", failed" if failed else "")
        progress.save()
        T.log(f"{T.COLOR_MUTED}note: discord badge progression updates every 24-48h on analytics sync.{T.COLOR_RESET}")
        return EXIT_FAILED if failed else EXIT_OK

    def _submit(self, bm: Any, entries: Sequence[tuple[int, DetectableTitle]], progress: AutoProgress) -> tuple[int, bool]:
        T = self.terminal
        fabricator = self.app.fabricator
        duration_ms = round(AUTO_GAME_HOURS * 3600 * 1000)
        step = bm.DISPATCH_BATCH_LIMIT
        done = 0
        for number, first in enumerate(range(0, len(entries), step), 1):
            chunk = entries[first:first + step]
            events = [ev for _, title in chunk for ev in fabricator.assemble_complete_session(title, duration_ms)]
            status = fabricator.post_telemetry_batch(events)
            if status != 204:
                reason = f"[{status}] Authentication failed, run BadgeMaxxer and update the token or cookie in '{bm.CREDENTIALS_MENU}'" if status in (401, 403) \
                    else ("network error" if status == 0 else f"HTTP {status}")
                T.failure(f"batch {number}", f"{reason}, stopping, the next run continues from title {chunk[0][0] + 1}")
                progress.save()
                return done, True
            for position, title in chunk:
                progress.mark(position, title, AUTO_GAME_HOURS, True, save=False)
            progress.save()
            done += len(chunk)
            T.dispatched(f"batch {number}", f"{done:,d}/{len(entries):,d} titles accepted")
            time.sleep(bm.NETWORK_COOLDOWN_SEC)
        return done, False

    def _check_token(self, bm: Any) -> bool:
        try:
            self.state.fetched_at = 0
            self.app._renew_session()
            bm.synchronize_credentials(self.state, self.app.runtime_context.encoded_properties)
            return True
        except bm.TokenRejected as exc:
            self.terminal.warning("token", str(exc))
            return False

    def _prepare_credentials(self, bm: Any) -> bool:
        T = self.terminal
        state = self.state
        tries = 0
        while True:
            if state.token:
                try:
                    valid = self._check_token(bm)
                except Exception as exc:
                    T.failure("auth", str(exc))
                    return False
                if valid:
                    T.success("token", "reusing the saved token" if tries == 0 else "token accepted")
                    break
            if tries >= 3:
                T.failure("token", "no valid token after 3 tries")
                return False
            tries += 1
            before = state.token
            try:
                self.app._prompt_account_token()
            except EOFError:
                T.failure("token", "no terminal to read the token from")
                return False
            if not state.token or state.token == before:
                T.failure("token", "a valid account token is required")
                return False
        return self._fresh_cookie(bm) and bool(self.app._ensure_runtime_readiness())

    def _fresh_cookie(self, bm: Any) -> bool:
        T = self.terminal
        saved = self.state.cookie or ""
        T.log("fetching a fresh cookie from discord.com...")
        value = bm.fetch_base_cookies()
        if not value:
            if saved:
                T.warning("cookie", "could not fetch a fresh cookie, keeping the saved one")
                return True
            T.failure("cookie", f"could not fetch a cookie and none is saved, run BadgeMaxxer and set one in '{bm.CREDENTIALS_MENU}'")
            return False
        clearance = re.search(r"cf_clearance=[^;\s]+", saved)
        if clearance and "cf_clearance=" not in value:
            value += "; " + clearance.group(0)
        T.success("cookie", "fresh cookie fetched" + (" (saved cf_clearance kept)" if clearance else " (no cf_clearance)"))
        self.state.cookie = value
        self.state.persist()
        return True


def _normalize_time(text: str) -> str | None:
    m = re.fullmatch(r"(\d{1,2}):(\d{2})", text.strip())
    if not m or int(m.group(1)) > 23 or int(m.group(2)) > 59:
        return None
    return f"{int(m.group(1)):02d}:{m.group(2)}"


def _schedule_supported() -> bool:
    return sys.platform == "win32" or (sys.platform.startswith("linux") and not os.path.isdir("/data/data/com.termux"))


def _console_python() -> str:
    exe = Path(sys.executable)
    if exe.name.lower() == "pythonw.exe" and exe.with_name("python.exe").exists():
        return str(exe.with_name("python.exe"))
    return str(exe)


def _read_crontab() -> list[str]:
    if not shutil.which("crontab"):
        raise OSError("crontab was not found, install cron first")
    result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    if result.returncode != 0:
        if "no crontab" in (result.stderr or "").lower():
            return []
        raise OSError("could not read the crontab: " + (result.stderr or result.stdout).strip())
    return result.stdout.splitlines()


def _write_crontab(lines: list[str]) -> None:
    text = "\n".join(lines) + "\n" if lines else ""
    result = subprocess.run(["crontab", "-"], input=text, capture_output=True, text=True)
    if result.returncode != 0:
        raise OSError("could not write the crontab: " + (result.stderr or result.stdout).strip())


def _load_main_module() -> Any:
    path = WORKSPACE_DIR / "BadgeMaxxer.py"
    if not path.is_file():
        sys.exit(f"missing: {path}")
    spec = importlib.util.spec_from_file_location("badgemaxxer_main", path)
    if spec is None or spec.loader is None:
        sys.exit(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["badgemaxxer_main"] = module
    spec.loader.exec_module(module)
    return module


def _install_cron(when: str, script: Path, bm: Any = None) -> int:
    try:
        existing = _read_crontab()
    except OSError as exc:
        print(str(exc))
        return EXIT_FAILED
    bm = bm or _load_main_module()
    terminal = bm.find_terminal_posix()
    if not terminal or terminal == bm.TMUX_ONLY:
        print("No graphical terminal was found. Run --install from a desktop session, the daily run opens a terminal window for the token prompt.")
        return EXIT_FAILED
    uid = os.getuid()
    env = {"XDG_RUNTIME_DIR": f"/run/user/{uid}", "DBUS_SESSION_BUS_ADDRESS": f"unix:path=/run/user/{uid}/bus"}
    if os.environ.get("DISPLAY"):
        env["DISPLAY"] = os.environ["DISPLAY"]
    if os.environ.get("WAYLAND_DISPLAY"):
        env["WAYLAND_DISPLAY"] = os.environ["WAYLAND_DISPLAY"]
    if "DISPLAY" not in env and "WAYLAND_DISPLAY" not in env:
        env["DISPLAY"] = ":0"
    argv = [*terminal, "sh", "-c", 'cd "$0" && exec "$@"', str(script.parent), sys.executable, str(script), "--run"]
    hour, minute = when.split(":")
    command = " ".join([f"{k}={shlex.quote(v)}" for k, v in env.items()] + [shlex.quote(a) for a in argv])
    line = f"{int(minute)} {int(hour)} * * * {command} {CRON_MARK}".replace("%", "\\%")
    try:
        _write_crontab([ln for ln in existing if CRON_MARK not in ln] + [line])
    except OSError as exc:
        print(str(exc))
        return EXIT_FAILED
    print(f"Added a daily cron job at {when} ('{CRON_MARK[2:]}').")
    print("It opens a terminal window while you are logged in, fetches a fresh cookie by itself (and asks for the token only when it is no longer valid), then submits "
          f"up to {AUTO_DAILY_HOURS:g}h of Game Time a day ({int(AUTO_DAILY_HOURS // AUTO_GAME_HOURS)} titles at {AUTO_GAME_HOURS:g}h each).")
    print(f"Remove it with: \"{_console_python()}\" \"{script}\" --remove")
    return EXIT_OK


def install_schedule(at: str, bm: Any = None) -> int:
    when = _normalize_time(at)
    if not when:
        print(f"bad time {at!r}, use HH:MM in 24 hour time")
        return EXIT_USAGE
    script = Path(__file__).resolve()
    if sys.platform == "win32":
        command = f'"{_console_python()}" "{script}" --run'
        result = subprocess.run(
            ["schtasks", "/Create", "/TN", SCHEDULE_NAME, "/TR", command, "/SC", "DAILY", "/ST", when, "/F"],
            capture_output=True, text=True,
        )
        if result.returncode != 0:
            print("schtasks failed: " + (result.stderr or result.stdout).strip())
            return EXIT_FAILED
        print(f"Scheduled '{SCHEDULE_NAME}' daily at {when}.")
        print("It opens a console while you are logged in, fetches a fresh cookie by itself (and asks for the token only when it is no longer valid), then submits "
              f"up to {AUTO_DAILY_HOURS:g}h of Game Time a day ({int(AUTO_DAILY_HOURS // AUTO_GAME_HOURS)} titles at {AUTO_GAME_HOURS:g}h each).")
        print(f"Remove it with: schtasks /Delete /TN \"{SCHEDULE_NAME}\" /F")
        return EXIT_OK
    if _schedule_supported():
        return _install_cron(when, script, bm)
    print("The daily task is set up for Windows Task Scheduler and cron on a Linux desktop. On other systems (macOS, Android) run Manual once a day, or start --run from your own scheduler in a terminal.")
    return EXIT_USAGE


def remove_schedule() -> int:
    if sys.platform == "win32":
        result = subprocess.run(["schtasks", "/Delete", "/TN", SCHEDULE_NAME, "/F"], capture_output=True, text=True)
        if result.returncode != 0:
            print("schtasks failed: " + (result.stderr or result.stdout).strip())
            return EXIT_FAILED
        print(f"Removed '{SCHEDULE_NAME}'.")
        return EXIT_OK
    if sys.platform.startswith("linux"):
        try:
            existing = _read_crontab()
            kept = [ln for ln in existing if CRON_MARK not in ln]
            if len(kept) == len(existing):
                print("No BadgeMaxxer Game Time cron job found.")
                return EXIT_OK
            _write_crontab(kept)
        except OSError as exc:
            print(str(exc))
            return EXIT_FAILED
        print(f"Removed the '{CRON_MARK[2:]}' cron job.")
        return EXIT_OK
    print("No scheduled task on this system.")
    return EXIT_USAGE


def show_status() -> int:
    p = AutoProgress()
    print(f"titles passed : {p.index:,d}")
    print(f"games run     : {p.games:,d}")
    print(f"hours added   : {p.hours:,.1f}")
    print(f"daily runs    : {p.runs}")
    print(f"last update   : {p.updated or 'never'}")
    print(f"last result   : {p.last_result or '-'}")
    scheduled: bool | None = None
    if sys.platform == "win32":
        scheduled = subprocess.run(["schtasks", "/Query", "/TN", SCHEDULE_NAME], capture_output=True, text=True).returncode == 0
    elif sys.platform.startswith("linux"):
        try:
            scheduled = any(CRON_MARK in ln for ln in _read_crontab())
        except OSError:
            scheduled = None
    if scheduled is not None:
        print(f"daily task    : {'scheduled' if scheduled else 'not scheduled'}")
    return EXIT_OK


def run_standalone() -> int:
    bm = _load_main_module()
    try:
        code = GameTime(bm.ApplicationController()).run_auto()
    except KeyboardInterrupt:
        print("\nstopped")
        code = EXIT_OK
    except EOFError:
        print("\nno terminal to read from, start it in a console window")
        code = EXIT_FAILED
    if code != EXIT_OK and sys.stdin is not None and sys.stdin.isatty():
        try:
            input("Press enter to close ")
        except (EOFError, KeyboardInterrupt):
            pass
    return code


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="GameTime.py", description="BadgeMaxxer Game Time, automatic daily mode.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--run", action="store_true", help="run today's batch now (default)")
    mode.add_argument("--install", action="store_true", help="create the daily task (Windows Task Scheduler or Linux cron)")
    mode.add_argument("--remove", action="store_true", help="delete the daily task")
    mode.add_argument("--status", action="store_true", help="show progress")
    parser.add_argument("--at", default=SCHEDULE_DEFAULT_TIME, metavar="HH:MM", help="start time for --install (default %(default)s)")
    args = parser.parse_args(argv)
    if args.install:
        return install_schedule(args.at)
    if args.remove:
        return remove_schedule()
    if args.status:
        return show_status()
    return run_standalone()


if __name__ == "__main__":
    sys.exit(main())
