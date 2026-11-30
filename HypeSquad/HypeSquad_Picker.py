#!/usr/bin/env python3
from __future__ import annotations

import atexit
import getpass
import json
import os
import select
import shutil
import sys
import threading
import time
import urllib.error
import urllib.request
from typing import Callable, Sequence

API_URL = "https://discord.com/api/v9/hypesquad/online"

HOUSES = {1: "Bravery", 2: "Brilliance", 3: "Balance"}

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

ESC_SEQ_TIMEOUT = 0.5

PICKER_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(PICKER_DIR)
SESSION_PATH = os.path.join(ROOT_DIR, "session.json")
LIB_DIR = os.path.join(ROOT_DIR, "lib")
SECRET_STORE_PATH = os.path.join(LIB_DIR, "secret_store.py")

BANNER_ART = r"""

   ▄▄▄  ▄▄▄                     ▄▄▄▄▄                              ▄▄▄▄▄▄
  █▀██  ██                     ██▀▀▀▀█▄                      █▄   █▀██▀▀▀█▄
    ██  ██                     ▀██▄  ▄▀                      ██     ██▄▄▄█▀▀▀       ▄▄           ▄
    ██████   ██ ██ ████▄ ▄█▀█▄   ▀██▄▄  ▄████ ██ ██ ▄▀▀█▄ ▄████     ██▀▀▀  ██ ▄███▀ ██ ▄█▀ ▄█▀█▄ ████▄
    ██  ██   ██▄██ ██ ██ ██▄█▀ ▄   ▀██▄ ██ ██ ██ ██ ▄█▀██ ██ ██   ▄ ██     ██ ██    ████   ██▄█▀ ██
  ▀██▀  ▀██▄▄▄▀██▀▄████▀▄▀█▄▄▄ ▀██████▀▄▀████▄▀██▀█▄▀█▄██▄█▀███   ▀██▀    ▄██▄▀███▄▄██ ▀█▄▄▀█▄▄▄▄█▀
               ██  ██                      ██
             ▀▀▀   ▀                        ▀
"""

GRAD_STOPS = ((144, 121, 222), (225, 113, 95), (63, 203, 179))
HOUSE_RGB = {1: GRAD_STOPS[0], 2: GRAD_STOPS[1], 3: GRAD_STOPS[2]}

ANSI_RESET = "\x1b[0m"
MUTED = "\x1b[38;2;178;178;188m"
TEXT = "\x1b[38;2;200;200;206m"


def fg(rgb: tuple[int, int, int], bold: bool = False) -> str:
    return f"\x1b[{'1;' if bold else ''}38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


ACCENT_BOLD = fg(GRAD_STOPS[1], True)
ACCENT_DIM = fg((205, 178, 195))
OK_COLOR = fg(GRAD_STOPS[2])
ERR_COLOR = fg(GRAD_STOPS[1])


def grad_at(t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    s = t * (len(GRAD_STOPS) - 1)
    i = min(int(s), len(GRAD_STOPS) - 2)
    f = s - i
    a, b = GRAD_STOPS[i], GRAD_STOPS[i + 1]
    return (int(a[0] + (b[0] - a[0]) * f), int(a[1] + (b[1] - a[1]) * f), int(a[2] + (b[2] - a[2]) * f))


def grad_text(text: str) -> str:
    span = max(1, len(text) - 1)
    out: list[str] = []
    last = -1
    for c, ch in enumerate(text):
        if ch == " ":
            out.append(ch)
            continue
        q = round(c / span * 24)
        if q != last:
            out.append(fg(grad_at(q / 24)))
            last = q
        out.append(ch)
    out.append(ANSI_RESET)
    return "".join(out)


class Loader:
    FRAMES = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    WIDTH = 28

    def __init__(self, title: str) -> None:
        self.title = title
        self.pct = 0.0
        self.shown = 0.0
        self.sub = ""
        self.indeterminate = True
        self.tail: list[str] = []
        self.tty = sys.stdout.isatty()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def bar(self, tick: int) -> str:
        w = self.WIDTH
        out: list[str] = []
        if self.indeterminate:
            head = tick % (w + 8) - 4
            for i in range(w):
                d = i - head
                out.append(f"{fg(grad_at(i / (w - 1)))}━" if 0 <= d < 5 else f"{MUTED}─")
        else:
            fill = int(self.shown * w)
            for i in range(w):
                out.append(f"{fg(grad_at(i / (w - 1)))}█" if i < fill else f"{MUTED}░")
        return "".join(out) + ANSI_RESET

    def line(self, tick: int) -> str:
        spin = f"{fg(grad_at((tick % 30) / 29))}{self.FRAMES[tick % len(self.FRAMES)]}{ANSI_RESET}"
        pct = "" if self.indeterminate else f" {TEXT}{int(self.shown * 100):3d}%{ANSI_RESET}"
        room = max(0, shutil.get_terminal_size((100, 30)).columns - (self.WIDTH + 24 + len(self.title)))
        sub = f" {MUTED}{self.sub[:room]}{ANSI_RESET}" if self.sub and room > 8 else ""
        return f"  {spin} {ACCENT_BOLD}{self.title}{ANSI_RESET} {self.bar(tick)}{pct}{sub}"

    def _run(self) -> None:
        tick = 0
        while not self._stop.wait(0.08):
            self.shown = min(self.pct, self.shown + 0.03)
            sys.stdout.write(f"\r\x1b[2K{self.line(tick)}")
            sys.stdout.flush()
            tick += 1

    def start(self) -> None:
        if self.tty:
            sys.stdout.write("\x1b[?25l")
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
        else:
            print(f"{self.title}...")

    def stop(self, ok: bool, msg: str) -> None:
        if ok and self._thread:
            self.indeterminate = False
            self.pct = 1.0
            for _ in range(100):
                if self.shown >= 1.0:
                    break
                time.sleep(0.05)
            time.sleep(0.3)
        self._stop.set()
        if self._thread:
            self._thread.join(1.0)
        mark = f"{OK_COLOR}▪ {msg}" if ok else f"{ERR_COLOR}▪ {msg}"
        sys.stdout.write(f"\r\x1b[2K  {mark}{ANSI_RESET}\n" + ("\x1b[?25h" if self.tty else ""))
        sys.stdout.flush()


def run_with_loader(loader: Loader, cmd: list[str], parser: Callable[[str, Loader], None] | None = None) -> int:
    import subprocess

    try:
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", bufsize=1)
    except OSError as err:
        loader.tail.append(str(err))
        return 1
    for raw in proc.stdout or []:
        line = raw.rstrip()
        if line:
            loader.tail = (loader.tail + [line])[-20:]
            if parser:
                parser(line, loader)
    return proc.wait()


def parse_pip(line: str, loader: Loader) -> None:
    for key, frac in (("Collecting", 0.15), ("Downloading", 0.4), ("Installing collected", 0.75), ("Successfully installed", 0.99)):
        if line.startswith(key):
            loader.indeterminate = False
            loader.pct = max(loader.pct, frac)
            loader.sub = line[:60]
            return


def ensure_packages() -> None:
    import importlib
    import importlib.util

    wanted = [("PIL", "pillow")] + ([("truststore", "truststore")] if sys.version_info >= (3, 10) else [])
    need = [pkg for module, pkg in wanted if not importlib.util.find_spec(module)]
    if not need:
        return
    loader = Loader("Installing " + ", ".join(need))
    loader.start()
    if not importlib.util.find_spec("pip"):
        loader.sub = "pip is missing, setting it up"
        if run_with_loader(loader, [sys.executable, "-m", "ensurepip", "--upgrade"]) != 0:
            hint = "sudo apt install python3-pip" if sys.platform.startswith("linux") else "reinstall Python with pip included"
            loader.stop(False, f"pip is not installed and could not be set up ({hint}), then run: pip install {' '.join(need)}")
            time.sleep(2.5)
            return
        importlib.invalidate_caches()
        loader.sub = ""
    cmd = [sys.executable, "-m", "pip", "install", "--disable-pip-version-check", *need]
    code = run_with_loader(loader, cmd, parse_pip)
    if code != 0 and any("externally-managed" in ln for ln in loader.tail):
        loader.pct, loader.indeterminate = 0.0, True
        code = run_with_loader(loader, cmd + ["--break-system-packages"], parse_pip)
    importlib.invalidate_caches()
    if code == 0:
        loader.pct = 1.0
        loader.stop(True, "Installed " + ", ".join(need))
        time.sleep(1.0)
    else:
        loader.stop(False, f"Could not install {', '.join(need)}, the picker still runs without it. Try: pip install {' '.join(need)}")
        time.sleep(1.5)


ensure_packages()

try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass


ICONS_DIR = os.path.join(PICKER_DIR, "icons")
ICON_NAMES = {1: "bravery", 2: "brilliance", 3: "balance"}
ICON_EXTS = (".png", ".webp", ".gif", ".jpg", ".jpeg")
ICON_COLS = 20
ICON_ROWS = 10
ICON_GAP = 6
CELL_ROWS = 3


QUAD = "▘▝▀▖▌▞▛▗▚▐▜▄▙▟█"


def cell_glyph(mask: int, gy: int) -> str:
    if gy == 2:
        return QUAD[mask - 1]
    if mask == 21:
        return "▌"
    if mask == 42:
        return "▐"
    if mask == 63:
        return "█"
    return chr(0x1FB00 + mask - 1 - (mask > 21) - (mask > 42))


def cell_to_ansi(img, cols: int, rows: int, gy: int) -> list[str]:
    from PIL import Image

    img = img.convert("RGBA")
    w, h = img.size
    sc = min(cols / w, rows * 2 / h)
    cw = max(1, round(w * sc))
    cr = max(1, round(h * sc / 2))
    px = img.resize((cw * 2, cr * gy), Image.LANCZOS).load()
    full = (1 << (2 * gy)) - 1
    lines: list[str] = []
    for y in range(cr):
        row: list[str] = []
        for x in range(cw):
            col = []
            for i in range(2 * gy):
                c = px[2 * x + i % 2, y * gy + i // 2]
                col.append((c[0] * c[3] // 255, c[1] * c[3] // 255, c[2] * c[3] // 255) if c[3] >= 64 else None)
            on = [i for i in range(2 * gy) if col[i]]
            if not on:
                row.append(" ")
                continue

            def avg(idx):
                return tuple(sum(col[i][k] for i in idx) // len(idx) for k in range(3))

            def err(idx):
                m = avg(idx)
                return sum((col[i][k] - m[k]) ** 2 for i in idx for k in range(3))

            if len(on) < 2 * gy:
                row.append(f"{fg(avg(on))}{cell_glyph(sum(1 << i for i in on), gy)}{ANSI_RESET}")
                continue
            best, mask = err(on), full
            if best > 300:
                for m in range(1, full, 2):
                    a = [i for i in range(2 * gy) if m >> i & 1]
                    b = [i for i in range(2 * gy) if not m >> i & 1]
                    e = err(a) + err(b)
                    if e + 300 < best:
                        best, mask = e, m
            if mask == full:
                row.append(f"{fg(avg(on))}█{ANSI_RESET}")
            else:
                a = [i for i in range(2 * gy) if mask >> i & 1]
                bg = avg([i for i in range(2 * gy) if not mask >> i & 1])
                row.append(f"{fg(avg(a))}\x1b[48;2;{bg[0]};{bg[1]};{bg[2]}m{cell_glyph(mask, gy)}{ANSI_RESET}")
        lines.append("".join(row) + " " * (cols - cw))
    return lines


def pil_to_ansi(img, cols: int, rows: int) -> list[str]:
    if CELL_ROWS:
        return cell_to_ansi(img, cols, rows, CELL_ROWS)
    from PIL import Image

    img = img.convert("RGBA")
    w, h = img.size
    scale = min(cols / w, rows * 2 / h)
    cw = max(1, round(w * scale))
    ch = max(2, round(h * scale))
    ch += ch % 2
    px = img.resize((cw, ch), Image.LANCZOS).load()
    lines: list[str] = []
    for y in range(0, ch, 2):
        row: list[str] = []
        for x in range(cw):
            t, b = px[x, y], px[x, y + 1]
            top, bot = t[3] >= 128, b[3] >= 128
            if top and bot:
                row.append(f"{fg(t[:3])}\x1b[48;2;{b[0]};{b[1]};{b[2]}m▀{ANSI_RESET}")
            elif top:
                row.append(f"{fg(t[:3])}▀{ANSI_RESET}")
            elif bot:
                row.append(f"{fg(b[:3])}▄{ANSI_RESET}")
            else:
                row.append(" ")
        lines.append("".join(row) + " " * (cols - cw))
    return lines


def image_to_ansi(path: str, cols: int, rows: int) -> list[str]:
    from PIL import Image

    return pil_to_ansi(Image.open(path), cols, rows)


def gif_to_ansi(path: str, cols: int, rows: int) -> tuple[list[list[str]], list[float]]:
    from PIL import Image, ImageSequence

    raws = []
    delays: list[float] = []
    with Image.open(path) as img:
        for fr in ImageSequence.Iterator(img):
            delays.append(max(0.02, fr.info.get("duration", 100) / 1000.0))
            raws.append(fr.convert("RGBA"))
    if not raws:
        raise ValueError("no frames")
    boxes = [b for b in (f.getchannel("A").point(lambda v: 255 if v >= 128 else 0).getbbox() for f in raws) if b]
    if boxes:
        crop = (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))
        raws = [f.crop(crop) for f in raws]
    frames = [pil_to_ansi(f, cols, rows) for f in raws]
    return frames, delays


def load_spins(rows: int) -> tuple[dict[int, tuple[list[list[str]], list[float]]], str]:
    spins: dict[int, tuple[list[list[str]], list[float]]] = {}
    err = ""
    for hid, name in ICON_NAMES.items():
        gif_path = os.path.join(ICONS_DIR, name + "_spin.gif")
        try:
            if os.path.isfile(gif_path):
                spins[hid] = gif_to_ansi(gif_path, ICON_COLS, rows)
        except ImportError:
            return {}, "found icons but Pillow is missing, run: pip install pillow"
        except Exception as e:
            err = f"{name}_spin: {e}"
    return spins, err


def load_icons(rows: int) -> tuple[dict[int, list[str]], str]:
    icons: dict[int, list[str]] = {}
    err = ""
    for hid, name in ICON_NAMES.items():
        for ext in ICON_EXTS:
            path = os.path.join(ICONS_DIR, name + ext)
            if not os.path.isfile(path):
                continue
            try:
                icons[hid] = image_to_ansi(path, ICON_COLS, rows)
            except ImportError:
                return {}, "found icons but Pillow is missing, run: pip install pillow"
            except Exception as e:
                err = f"{name}{ext}: {e}"
            break
    return icons, err


class Banner:

    SUBTITLE = "Discord HypeSquad house picker  ·  Bravery  ·  Brilliance  ·  Balance"
    TITLE = "HypeSquad Picker"
    MIN_ROWS_FULL = 16
    MIN_ROWS_BODY = 9
    CREDIT = "- By ItzMeShadow999"
    CREDIT_URL = "https://github.com/ItzMeShadow999"

    def __init__(self) -> None:
        lines = [ln.rstrip() for ln in BANNER_ART.strip("\n").split("\n")]
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        self.art = lines
        self.art_width = max(len(ln) for ln in self.art)
        self.region_top = 1

    def credit_link(self) -> str:
        return f"\x1b]8;;{self.CREDIT_URL}\x1b\\{fg((130, 228, 210))}{self.CREDIT}{ANSI_RESET}\x1b]8;;\x1b\\"

    def fits(self) -> bool:
        cols, rows = shutil.get_terminal_size((120, 30))
        return cols > self.art_width and rows >= self.MIN_ROWS_FULL

    def build(self, cols: int, rows: int) -> list[str]:
        if cols > self.art_width and rows >= self.MIN_ROWS_FULL:
            height = len(self.art)
            lines: list[str] = []
            credit_row = height - 1
            for r, raw in enumerate(self.art):
                credit_col = self.art_width - len(self.CREDIT) - 5
                with_credit = r == credit_row and len(raw) < credit_col - 2
                line = raw.ljust(credit_col if with_credit else self.art_width)
                out: list[str] = []
                last = -1
                for c, ch in enumerate(line):
                    if ch == " ":
                        out.append(" ")
                        continue
                    q = round(((c / self.art_width) * 0.85 + (r / height) * 0.15) * 24)
                    if q != last:
                        out.append(fg(grad_at(q / 24)))
                        last = q
                    out.append(ch)
                out.append(ANSI_RESET)
                if with_credit:
                    out.append(self.credit_link())
                lines.append("".join(out))
            lines.append(ACCENT_DIM + "  " + self.SUBTITLE[: max(0, cols - 3)] + ANSI_RESET)
            return lines
        width = max(20, min(cols - 2, 64))
        sub_room = max(0, cols - 2 - len(self.TITLE) - 2)
        sub = ("  ·  " + self.SUBTITLE)[:sub_room]
        tail = ("  " + self.credit_link()) if sub_room >= len("  ·  " + self.SUBTITLE) + 2 + len(self.CREDIT) else ""
        return [
            grad_text("━" * width),
            "  " + grad_text(self.TITLE) + ACCENT_DIM + sub + ANSI_RESET + tail,
            grad_text("━" * width),
        ]

    def draw(self) -> None:
        if not sys.stdout.isatty():
            print(self.TITLE)
            return
        cols, rows = shutil.get_terminal_size((120, 30))
        lines = self.build(cols, rows)
        top = len(lines) + 1
        self.region_top = 1
        out = f"\x1b]0;{self.TITLE}\x07\x1b[r\x1b[2J\x1b[3J\x1b[H" + "\n".join(lines) + "\n"
        if rows - top >= self.MIN_ROWS_BODY:
            out += f"\x1b[{top};{rows}r\x1b[{top};1H"
            self.region_top = top
        sys.stdout.write(out)
        sys.stdout.flush()

    def release(self) -> None:
        if sys.stdout.isatty():
            try:
                sys.stdout.write("\x1b[r\x1b[?25h")
                sys.stdout.flush()
            except Exception:
                pass


BANNER = Banner()
atexit.register(BANNER.release)


def prepare_terminal() -> None:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if sys.platform == "win32":
        try:
            import ctypes
            kernel = ctypes.windll.kernel32
            handle = kernel.GetStdHandle(-11)
            flags = ctypes.c_uint32()
            if kernel.GetConsoleMode(handle, ctypes.byref(flags)):
                kernel.SetConsoleMode(handle, flags.value | 0x0004)
        except Exception:
            pass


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


def menu_capacity() -> int:
    rows = shutil.get_terminal_size((120, 30)).lines
    return max(3, rows - BANNER.region_top - 1)


def arrow_menu(
    title: str,
    options: Sequence[str],
    hint: str = "↑/↓ move · enter select · esc exit",
    start: int = 0,
    colors: Sequence[tuple[int, int, int] | None] | None = None,
    side: Callable[[int], Sequence[str]] | None = None,
    anim: float = 0.0,
    side_rows: int = 0,
) -> int | None:
    n = len(options)
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(f"  {title}")
        for i, opt in enumerate(options, 1):
            print(f"    {i}. {opt}")
        raw = input("  › ").strip()
        return int(raw) - 1 if raw.isdecimal() and 1 <= int(raw) <= n else None

    sel = start if 0 <= start < n else 0
    view = min(n, menu_capacity())
    off = max(0, min(sel - view // 2, n - view))
    room_rows = min(side_rows, menu_capacity())
    step = max(1, room_rows // n) if view == n else 1
    box = max(view * step, room_rows)
    label_w = max(len(o) for o in options)

    lock = threading.Lock()

    def draw_side() -> list[str]:
        art = side(sel) if side else []
        col = 5 + label_w + ICON_GAP
        if not art or col + ICON_COLS >= shutil.get_terminal_size((120, 30)).columns:
            return []
        out = [f"\x1b[{box}A"]
        for r in range(box):
            out.append(f"\r\x1b[{col}G{art[r] if r < len(art) else ''}{ANSI_RESET}\x1b[B")
        return out

    def paint(first: bool) -> None:
        buf: list[str] = []
        if not first:
            buf.append(f"\x1b[{box}A")
        room = max(20, shutil.get_terminal_size((120, 30)).columns - 8)
        for i in range(off, off + view):
            raw = options[i]
            opt = raw if len(raw) <= room else raw[: room - 1] + "…"
            rgb = colors[i] if colors and colors[i] else GRAD_STOPS[1]
            more = ""
            if view < n:
                if i == off and off > 0:
                    more = f" {MUTED}▲"
                elif i == off + view - 1 and off + view < n:
                    more = f" {MUTED}▼"
            buf.append("\r\x1b[2K\n" * (step // 2))
            if i == sel:
                buf.append(f"\r\x1b[2K   {fg(rgb, True)}› {opt}{more}{ANSI_RESET}\n")
            else:
                buf.append(f"\r\x1b[2K     {TEXT}{opt}{more}{ANSI_RESET}\n")
            buf.append("\r\x1b[2K\n" * (step - 1 - step // 2))
        buf.append("\r\x1b[2K\n" * (box - view * step))
        with lock:
            buf.extend(draw_side())
            sys.stdout.write("".join(buf))
            sys.stdout.flush()

    sys.stdout.write("\x1b[?25l")
    sys.stdout.write(f"  {ACCENT_BOLD}{title}{ANSI_RESET}  {MUTED}{hint}{ANSI_RESET}\n")
    paint(True)
    stop = threading.Event()
    spinner = None
    if side and anim > 0:
        def spin() -> None:
            shown = None
            while not stop.wait(anim / 3):
                art = side(sel)
                if art is shown:
                    continue
                shown = art
                seq = draw_side()
                if seq:
                    try:
                        with lock:
                            sys.stdout.write("".join(seq))
                            sys.stdout.flush()
                    except Exception:
                        return

        spinner = threading.Thread(target=spin, daemon=True)
        spinner.start()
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
        stop.set()
        if spinner:
            spinner.join(1.0)
        sys.stdout.write(f"\x1b[{box + 1}A\r\x1b[J\x1b[?25h")
        sys.stdout.flush()


def call(method: str, token: str, body: dict | None = None) -> tuple[int, str]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {
        "Authorization": token,
        "User-Agent": USER_AGENT,
        "Accept": "*/*",
        "Origin": "https://discord.com",
        "Referer": "https://discord.com/channels/@me",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"

    request = urllib.request.Request(API_URL, data=data, method=method, headers=headers)

    for _ in range(3):
        try:
            with urllib.request.urlopen(request, timeout=15) as resp:
                return resp.status, resp.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as err:
            text = err.read().decode("utf-8", errors="replace")
            if err.code == 429:
                wait = 2.0
                try:
                    wait = float(json.loads(text).get("retry_after", wait))
                except (ValueError, AttributeError, TypeError):
                    pass
                print(f"  {MUTED}Rate limited, waiting {wait:.1f}s{ANSI_RESET}")
                time.sleep(min(wait, 30.0) + 0.2)
                continue
            return err.code, text
        except urllib.error.URLError as err:
            return 0, str(err.reason)
    return 429, "Still rate limited after retries"


def result_line(status: int, text: str, success_msg: str) -> str:
    if status in (200, 204):
        return f"  {OK_COLOR}▪ {success_msg}{ANSI_RESET}"
    if status == 401:
        msg = "401: token rejected (invalid or expired)."
    elif status == 403:
        msg = "403: blocked (Cloudflare challenge or account restriction)."
    elif status == 0:
        msg = "Network error: " + text
    else:
        msg = f"HTTP {status}: {text[:300]}"
    return f"  {ERR_COLOR}▪ {msg}{ANSI_RESET}"


def validate_token(token: str) -> tuple[bool, str]:
    request = urllib.request.Request(
        "https://discord.com/api/v9/users/@me",
        method="GET",
        headers={
            "Authorization": token,
            "User-Agent": USER_AGENT,
            "Accept": "*/*",
            "Origin": "https://discord.com",
            "Referer": "https://discord.com/channels/@me",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=15) as resp:
            info = json.loads(resp.read().decode("utf-8", errors="replace"))
            name = info.get("global_name") or info.get("username") or "unknown"
            return True, name
    except urllib.error.HTTPError as err:
        if err.code == 401:
            return False, "401: token rejected (invalid or expired)."
        if err.code == 403:
            return False, "403: blocked (Cloudflare challenge or account restriction)."
        if err.code == 429:
            return False, "429: rate limited, wait a bit and try again."
        return False, f"HTTP {err.code}"
    except urllib.error.URLError as err:
        return False, f"Network error: {err.reason}"
    except (ValueError, AttributeError):
        return False, "Unexpected response while checking the token."


TOKEN_KEYS = ("token", "user_token", "discord_token", "main_token", "authorization")
ACCOUNT_KEYS = ("main", "main_account", "account", "accounts")


def extract_token(data: object) -> tuple[str, str]:
    if isinstance(data, dict):
        for key in TOKEN_KEYS:
            value = data.get(key)
            if isinstance(value, str) and value.strip():
                return key, value.strip().strip('"')
        for key in ACCOUNT_KEYS:
            found = extract_token(data.get(key))
            if found[1]:
                return found
    elif isinstance(data, list):
        for item in data:
            found = extract_token(item)
            if found[1]:
                return found
    return "", ""


def decrypt_stored(field: str, stored: str) -> tuple[str, str]:
    if not stored.startswith(("dpapi1:", "keyring:")):
        return stored, ""
    if not os.path.isfile(SECRET_STORE_PATH):
        return "", f"token is encrypted but {SECRET_STORE_PATH} was not found."
    try:
        import importlib.util
        for folder in (ROOT_DIR, LIB_DIR):
            if folder not in sys.path:
                sys.path.insert(0, folder)
        spec = importlib.util.spec_from_file_location("badgemaxxer_secret_store", SECRET_STORE_PATH)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    except Exception as err:
        return "", f"could not load secret_store.py ({err})."
    names = [field] + [k for k in TOKEN_KEYS if k != field]
    for name in names:
        try:
            plain = module.reveal(name, stored)
        except Exception:
            plain = ""
        if plain:
            return plain.strip().strip('"'), ""
    return "", "could not decrypt the token (wrong Windows user, locked keyring, or different install folder)."


def load_session_token() -> tuple[str, str, str]:
    if not os.path.isfile(SESSION_PATH):
        return "", "", f"not found at {SESSION_PATH}"
    try:
        with open(SESSION_PATH, "r", encoding="utf-8") as fh:
            field, stored = extract_token(json.load(fh))
    except (OSError, ValueError) as err:
        return "", "", f"could not read it ({err})."
    if not stored:
        return "", "", "no token found in it."
    token, why = decrypt_stored(field, stored)
    if token:
        return token, SESSION_PATH, ""
    return "", "", why


def masked_input(prompt: str) -> str:
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        return getpass.getpass(prompt)

    sys.stdout.write(prompt)
    sys.stdout.flush()
    chars: list[str] = []

    def handle(ch: str) -> bool:
        if ch in ("\r", "\n"):
            return True
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch == "\x04" and not chars:
            raise EOFError
        if ch in ("\x7f", "\b"):
            if chars:
                chars.pop()
                sys.stdout.write("\b \b")
                sys.stdout.flush()
            return False
        if ch.isprintable():
            chars.append(ch)
            sys.stdout.write("*")
            sys.stdout.flush()
        return False

    if os.name == "nt":
        import msvcrt
        while True:
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):
                msvcrt.getwch()
                continue
            if handle(ch):
                break
    else:
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            buf = b""
            done = False
            while not done:
                buf += os.read(fd, 1)
                try:
                    text = buf.decode("utf-8")
                except UnicodeDecodeError:
                    continue
                buf = b""
                for ch in text:
                    if handle(ch):
                        done = True
                        break
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)
    sys.stdout.write("\n")
    sys.stdout.flush()
    return "".join(chars)


def ask_token() -> str:
    print(f"  {ACCENT_BOLD}Token{ANSI_RESET}  {MUTED}paste it and press enter{ANSI_RESET}")
    token = masked_input("  › ").strip().strip('"')
    if not token:
        raise SystemExit("No token. Exiting.")
    return token


def main() -> None:
    prepare_terminal()
    BANNER.draw()
    token = ""
    saved, _path, note = load_session_token()
    if note and not saved:
        print(f"  {ERR_COLOR}▪ session.json: {note}{ANSI_RESET}")
        print(f"  {MUTED}Falling back to manual entry.{ANSI_RESET}")
        print()
    if saved:
        print(f"  {MUTED}Found session.json, checking saved token...{ANSI_RESET}")
        ok, info = validate_token(saved)
        if ok:
            token = saved
            print(f"  {OK_COLOR}▪ Using main account from session.json: {info}.{ANSI_RESET}")
            time.sleep(1.0)
        else:
            print(f"  {ERR_COLOR}▪ session.json token failed: {info}{ANSI_RESET}")
            print(f"  {MUTED}Falling back to manual entry.{ANSI_RESET}")
            print()

    while not token:
        candidate = ask_token()
        print(f"  {MUTED}Checking token...{ANSI_RESET}")
        ok, info = validate_token(candidate)
        if ok:
            token = candidate
            print(f"  {OK_COLOR}▪ Token valid, logged in as {info}.{ANSI_RESET}")
            time.sleep(1.0)
            break
        print(f"  {ERR_COLOR}▪ {info}{ANSI_RESET}")
        print()

    options = [HOUSES[1], HOUSES[2], HOUSES[3], "Leave house", "Exit"]
    colors = [HOUSE_RGB[1], HOUSE_RGB[2], HOUSE_RGB[3], None, None]
    last = ""
    start = 0
    icons, icon_err = load_icons(ICON_ROWS)
    spins, spin_err = load_spins(ICON_ROWS)
    if icon_err or spin_err:
        last = f"  {ERR_COLOR}▪ icons: {icon_err or spin_err}{ANSI_RESET}"

    def side(i: int) -> Sequence[str]:
        spin = spins.get(i + 1)
        if spin:
            frames, delays = spin
            t = time.monotonic() % sum(delays)
            for frame, delay in zip(frames, delays):
                if t < delay:
                    return frame
                t -= delay
            return frames[-1]
        return icons.get(i + 1, [])

    anim = min(min(d) for _f, d in spins.values()) if spins else 0.0
    while True:
        BANNER.draw()
        if last:
            print(last)
            print()
        choice = arrow_menu(
            "HypeSquad", options, start=start, colors=colors,
            side=side if (icons or spins) else None,
            anim=anim, side_rows=ICON_ROWS,
        )
        if choice is None or choice == 4:
            return
        start = choice
        if choice in (0, 1, 2):
            house_id = choice + 1
            status, text = call("POST", token, {"house_id": house_id})
            last = result_line(status, text, f"HypeSquad {HOUSES[house_id]} applied.")
        else:
            status, text = call("DELETE", token)
            last = result_line(status, text, "Left HypeSquad.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
