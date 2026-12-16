"""Linux tray icon (StatusNotifierItem + com.canonical.dbusmenu) over a small built-in D-Bus client."""

from __future__ import annotations

import itertools
import os
import socket
import struct
import sys
import threading
import time
import zlib
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable
from urllib.parse import unquote

_BUS = "org.freedesktop.DBus"
_BUS_PATH = "/org/freedesktop/DBus"
_WATCHER = "org.kde.StatusNotifierWatcher"
_WATCHER_PATH = "/StatusNotifierWatcher"
_SNI = "org.kde.StatusNotifierItem"
_MENU = "com.canonical.dbusmenu"
_ITEM_PATH = "/StatusNotifierItem"
_MENU_PATH = "/MenuBar"
_ERR = "org.freedesktop.DBus.Error."
_MATCH = f"type='signal',sender='{_BUS}',interface='{_BUS}',member='NameOwnerChanged',arg0='{_WATCHER}'"
_CALL, _RETURN, _ERROR, _SIGNAL = 1, 2, 3, 4
_NO_REPLY = 1

_FIXED = {"y": "B", "b": "I", "n": "h", "q": "H", "i": "i", "u": "I", "x": "q", "t": "Q", "d": "d"}
_ALIGN = {"y": 1, "b": 4, "n": 2, "q": 2, "i": 4, "u": 4, "x": 8, "t": 8, "d": 8,
          "s": 4, "o": 4, "g": 1, "a": 4, "v": 1, "(": 8, "{": 8}
_FIELDS = {1: ("path", "o"), 2: ("iface", "s"), 3: ("member", "s"), 4: ("error", "s"),
           5: ("reply_serial", "u"), 6: ("dest", "s"), 7: ("sender", "s"), 8: ("sig", "g")}
_COLORS = {"live": 0x3BA55C, "wait": 0xFAA61A, "error": 0xED4245, "off": 0x747F8D}
_SIZES = (16, 22, 32, 48)
_ids = itertools.count(1)


class _DBusError(Exception):
    def __init__(self, name: str, text: str = "") -> None:
        super().__init__(name, text)
        self.name, self.text = name, text


@lru_cache(maxsize=None)
def _split(sig: str) -> tuple[str, ...]:
    types, i = [], 0
    while i < len(sig):
        j = i
        while sig[j] == "a":
            j += 1
        if sig[j] in "({":
            depth = 0
            while True:
                depth += (sig[j] in "({") - (sig[j] in ")}")
                j += 1
                if not depth:
                    break
        else:
            j += 1
        types.append(sig[i:j])
        i = j
    return tuple(types)


class _Writer:
    def __init__(self) -> None:
        self.buf = bytearray()

    def pad(self, n: int) -> None:
        self.buf += bytes(-len(self.buf) % n)

    def write(self, sig: str, values) -> bytearray:
        types = _split(sig)
        if len(types) != len(values):
            raise ValueError(f"{len(values)} values for signature {sig!r}")
        for t, value in zip(types, values):
            self.put(t, value)
        return self.buf

    def put(self, t: str, value) -> None:
        c = t[0]
        if c in _FIXED:
            self.pad(_ALIGN[c])
            self.buf += struct.pack("<" + _FIXED[c], value)
        elif c in "sog":
            data = value.encode()
            if c == "g":
                self.buf.append(len(data))
            else:
                self.pad(4)
                self.buf += struct.pack("<I", len(data))
            self.buf += data + b"\0"
        elif c == "v":
            self.put("g", value[0])
            self.put(value[0], value[1])
        elif c == "a":
            self.pad(4)
            at = len(self.buf)
            self.buf += bytes(4)
            self.pad(_ALIGN[t[1]])
            start = len(self.buf)
            if t == "ay":
                self.buf += bytes(value)
            else:
                for item in value.items() if isinstance(value, dict) else value:
                    self.put(t[1:], item)
            struct.pack_into("<I", self.buf, at, len(self.buf) - start)
        elif c in "({":
            self.pad(8)
            types = _split(t[1:-1])
            if len(types) != len(value):
                raise ValueError(f"{len(value)} values for {t!r}")
            for st, item in zip(types, value):
                self.put(st, item)
        else:
            raise ValueError(f"bad type {t!r}")


class _Reader:
    def __init__(self, data, pos: int = 0, endian: str = "<") -> None:
        self.data, self.pos, self.endian = data, pos, endian

    def read(self, sig: str) -> list:
        return [self.get(t) for t in _split(sig)]

    def get(self, t: str):
        c = t[0]
        if c in _FIXED:
            self.pos += -self.pos % _ALIGN[c]
            value = struct.unpack_from(self.endian + _FIXED[c], self.data, self.pos)[0]
            self.pos += _ALIGN[c]
            return bool(value) if c == "b" else value
        if c in "sog":
            if c == "g":
                size = self.data[self.pos]
                self.pos += 1
            else:
                size = self.get("u")
            if self.pos + size >= len(self.data):
                raise ValueError("string past end of data")
            value = bytes(self.data[self.pos:self.pos + size]).decode()
            self.pos += size + 1
            return value
        if c == "v":
            sig = self.get("g")
            if len(_split(sig)) != 1:
                raise ValueError(f"bad variant signature {sig!r}")
            return (sig, self.get(sig))
        if c == "a":
            size = self.get("u")
            self.pos += -self.pos % _ALIGN[t[1]]
            end = self.pos + size
            if end > len(self.data):
                raise ValueError("array past end of data")
            if t == "ay":
                self.pos = end
                return bytes(self.data[end - size:end])
            items = []
            while self.pos < end:
                items.append(self.get(t[1:]))
            return dict(items) if t[1] == "{" else items
        if c in "({":
            self.pos += -self.pos % 8
            return tuple(self.get(st) for st in _split(t[1:-1]))
        raise ValueError(f"bad type {t!r}")


class _Msg:
    def __init__(self, mtype: int, flags: int = 0, body=(), **fields) -> None:
        self.mtype, self.flags, self.serial, self.body = mtype, flags, 0, list(body)
        for name, _ in _FIELDS.values():
            setattr(self, name, fields.get(name))


def _encode(msg: _Msg) -> bytes:
    body = _Writer().write(msg.sig or "", msg.body)
    fields = [(code, (sig, getattr(msg, name))) for code, (name, sig) in _FIELDS.items() if getattr(msg, name)]
    head = _Writer()
    head.write("yyyyuua(yv)", (ord("l"), msg.mtype, msg.flags, 1, len(body), msg.serial, fields))
    head.pad(8)
    return bytes(head.buf + body)


def _decode(buf: bytearray) -> tuple[_Msg, int] | None:
    if len(buf) < 16:
        return None
    endian = "<" if buf[0] == ord("l") else ">"
    body_len, serial, fields_len = struct.unpack_from(endian + "III", buf, 4)
    start = (16 + fields_len + 7) & ~7
    if len(buf) < start + body_len:
        return None
    msg = _Msg(buf[1], buf[2])
    msg.serial = serial
    for code, (_, value) in _Reader(buf, 12, endian).get("a(yv)"):
        if code in _FIELDS:
            setattr(msg, _FIELDS[code][0], value)
    if msg.sig:
        msg.body = _Reader(bytes(buf[start:start + body_len]), 0, endian).read(msg.sig)
    return msg, start + body_len


def _addresses() -> list[str]:
    found = []
    for entry in os.environ.get("DBUS_SESSION_BUS_ADDRESS", "").split(";"):
        transport, _, params = entry.partition(":")
        keys = dict(p.split("=", 1) for p in params.split(",") if "=" in p)
        if transport == "unix" and "path" in keys:
            found.append(unquote(keys["path"]))
        elif transport == "unix" and "abstract" in keys:
            found.append("\0" + unquote(keys["abstract"]))
    runtime = os.environ.get("XDG_RUNTIME_DIR")
    if not found and runtime:
        found.append(os.path.join(runtime, "bus"))
    return found


def _left(deadline: float) -> float:
    return max(deadline - time.monotonic(), 0.001)


class _Conn:
    def __init__(self, deadline: float) -> None:
        self.buf = bytearray()
        self.lock = threading.Lock()
        self.serials = itertools.count(1)
        self.on_message: Callable[[_Msg], None] = lambda msg: None
        self.sock = self._open(deadline)
        try:
            self.call(_BUS, _BUS_PATH, _BUS, "Hello", deadline=deadline)
        except Exception:
            self.close()
            raise

    @staticmethod
    def _open(deadline: float) -> socket.socket:
        for address in _addresses():
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            try:
                sock.settimeout(_left(deadline))
                sock.connect(address)
                sock.sendall(b"\0AUTH EXTERNAL " + str(os.getuid()).encode().hex().encode() + b"\r\n")
                line = b""
                while b"\r\n" not in line:
                    sock.settimeout(_left(deadline))
                    chunk = sock.recv(256)
                    if not chunk:
                        break
                    line += chunk
                if line.startswith(b"OK "):
                    sock.sendall(b"BEGIN\r\n")
                    return sock
            except OSError:
                pass
            sock.close()
        raise ConnectionError("no usable session bus")

    def send(self, msg: _Msg) -> int:
        with self.lock:
            msg.serial = next(self.serials)
            self.sock.sendall(_encode(msg))
        return msg.serial

    def recv(self, deadline: float | None = None) -> _Msg:
        while True:
            got = _decode(self.buf)
            if got:
                del self.buf[:got[1]]
                return got[0]
            self.sock.settimeout(None if deadline is None else _left(deadline))
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError("bus connection closed")
            self.buf += chunk

    def call(self, dest: str, path: str, iface: str, member: str, sig: str = "", body=(), *,
             deadline: float) -> list:
        self.sock.settimeout(_left(deadline))
        serial = self.send(_Msg(_CALL, 0, body, dest=dest, path=path, iface=iface, member=member, sig=sig))
        while True:
            msg = self.recv(deadline)
            if msg.reply_serial == serial and msg.mtype in (_RETURN, _ERROR):
                if msg.mtype == _ERROR:
                    raise _DBusError(msg.error, str(msg.body[0]) if msg.body else "")
                return msg.body
            self.on_message(msg)

    def close(self) -> None:
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.sock.close()


def _disabled() -> bool:
    flag = os.environ.get("BADGEMAXXER_NO_TRAY", "").strip().lower()
    return flag in ("1", "true", "yes") or not sys.platform.startswith("linux")


def available() -> bool:
    if _disabled():
        return False
    try:
        deadline = time.monotonic() + 0.9
        conn = _Conn(deadline)
        try:
            return bool(conn.call(_BUS, _BUS_PATH, _BUS, "NameHasOwner", "s", (_WATCHER,), deadline=deadline)[0])
        finally:
            conn.close()
    except Exception:
        return False


@dataclass
class MenuItem:
    label: str = ""
    callback: Callable[[], None] | None = None
    enabled: bool = True
    separator: bool = False
    key: str = ""


def _noop(*args) -> None:
    pass


def _run_quietly(callback: Callable[[], None]) -> None:
    try:
        callback()
    except Exception:
        pass


def _spawn(callback: Callable[[], None] | None) -> None:
    if callback:
        threading.Thread(target=_run_quietly, args=(callback,), daemon=True).start()


def _machine_id() -> str:
    for path in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
        try:
            with open(path) as f:
                return f.read().strip()
        except OSError:
            pass
    raise _DBusError(_ERR + "Failed", "no machine id")


def _props_of(ifaces: dict, iface: str) -> dict:
    if iface and iface not in ifaces:
        raise _DBusError(_ERR + "UnknownInterface", f"no interface {iface}")
    props = {}
    for name, (_, _, get) in ifaces.items():
        if iface in ("", name):
            props.update(get())
    return props


def _xml(ifaces: dict, children: tuple) -> str:
    lines = ['<!DOCTYPE node PUBLIC "-//freedesktop//DTD D-BUS Object Introspection 1.0//EN"',
             ' "http://www.freedesktop.org/standards/dbus/1.0/introspect.dtd">', "<node>"]
    for name, (methods, signals, props) in ifaces.items():
        lines.append(f' <interface name="{name}">')
        for member, (sig_in, sig_out, _) in methods.items():
            args = [f'<arg type="{t}" direction="in"/>' for t in _split(sig_in)]
            args += [f'<arg type="{t}" direction="out"/>' for t in _split(sig_out)]
            lines.append(f'  <method name="{member}">{"".join(args)}</method>')
        for member, sig in signals.items():
            args = "".join(f'<arg type="{t}"/>' for t in _split(sig))
            lines.append(f'  <signal name="{member}">{args}</signal>')
        for prop, (sig, _) in props().items():
            lines.append(f'  <property name="{prop}" type="{sig}" access="read"/>')
        if props():
            # Changes are announced through NewIcon/LayoutUpdated, never PropertiesChanged.
            lines.append('  <annotation name="org.freedesktop.DBus.Property.EmitsChangedSignal" value="false"/>')
        lines.append(" </interface>")
    lines += [f' <node name="{child}"/>' for child in children] + ["</node>"]
    return "\n".join(lines)


def _object(ifaces: dict, children: tuple = ()) -> dict:
    def get(iface: str, name: str) -> list:
        props = _props_of(full, iface)
        if name not in props:
            raise _DBusError(_ERR + "UnknownProperty", f"no property {name}")
        return [props[name]]

    def set_(iface: str, name: str, value) -> None:
        raise _DBusError(_ERR + "PropertyReadOnly", f"property {name} is read-only")

    full = dict(ifaces)
    full["org.freedesktop.DBus.Properties"] = (
        {"Get": ("ss", "v", get), "GetAll": ("s", "a{sv}", lambda iface: [_props_of(full, iface)]),
         "Set": ("ssv", "", set_)}, {}, dict)
    full["org.freedesktop.DBus.Introspectable"] = ({"Introspect": ("", "s", lambda: [_xml(full, children)])}, {}, dict)
    full["org.freedesktop.DBus.Peer"] = (
        {"Ping": ("", "", _noop), "GetMachineId": ("", "s", lambda: [_machine_id()])}, {}, dict)
    return full


def _menu_props(items: list[MenuItem], ids: list[int]) -> dict:
    props = {0: {"children-display": ("s", "submenu")}}
    for n, item in zip(ids, items):
        if item.separator:
            props[n] = {"type": ("s", "separator"), "visible": ("b", True)}
        else:
            # dbusmenu treats a single underscore as a mnemonic marker.
            props[n] = {"label": ("s", item.label.replace("_", "__")), "enabled": ("b", bool(item.enabled)),
                        "visible": ("b", True)}
    return props


def _node(props: dict, i: int, names: list[str], children: list) -> tuple:
    return (i, {k: v for k, v in props[i].items() if not names or k in names}, children)


def _read_png(path: str) -> tuple[int, int, bytes] | None:
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except OSError:
        return None
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    pos, head, idat = 8, None, bytearray()
    while pos + 8 <= len(data):
        length, kind = struct.unpack(">I4s", data[pos:pos + 8])
        chunk = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if kind == b"IHDR" and length == 13:
            head = struct.unpack(">IIBBBBB", chunk)
        elif kind == b"IDAT":
            idat += chunk
        elif kind == b"IEND":
            break
    if not head or head[2:] != (8, 6, 0, 0, 0):
        return None
    width, height, stride = head[0], head[1], head[0] * 4
    try:
        raw = zlib.decompress(bytes(idat))
    except zlib.error:
        return None
    if len(raw) != height * (stride + 1):
        return None
    out, prev = bytearray(), bytearray(stride)
    for y in range(height):
        kind, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        if kind > 4:
            return None
        for i in range(stride if kind else 0):
            a, b, c = (line[i - 4] if i >= 4 else 0), prev[i], (prev[i - 4] if i >= 4 else 0)
            if kind == 1:
                line[i] = (line[i] + a) & 255
            elif kind == 2:
                line[i] = (line[i] + b) & 255
            elif kind == 3:
                line[i] = (line[i] + (a + b) // 2) & 255
            else:
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        out += line
        prev = line
    return width, height, bytes(out)


@lru_cache(maxsize=None)
def _logo() -> dict[int, bytes]:
    image = _read_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), "icon.png"))
    if not image or image[:2] != (sum(_SIZES), max(_SIZES)):
        return {}
    width, _, rgba = image
    found, left = {}, 0
    for size in _SIZES:
        found[size] = b"".join(rgba[(y * width + left) * 4:(y * width + left + size) * 4] for y in range(size))
        left += size
    return found


def _draw(size: int, dot: int) -> bytes:
    steps = 4
    base = _logo().get(size, bytes(size * size * 4))
    out = bytearray()
    for y in range(size):
        for x in range(size):
            i = (y * size + x) * 4
            under = (base[i + 3], base[i], base[i + 1], base[i + 2])
            total = [0, 0, 0, 0]
            for sy in range(steps):
                for sx in range(steps):
                    d = ((x + (sx + 0.5) / steps) / size - 0.80) ** 2 + ((y + (sy + 0.5) / steps) / size - 0.22) ** 2
                    if d < 0.19 ** 2:
                        alpha, r, g, b = 255, dot >> 16, dot >> 8 & 255, dot & 255
                    elif d < 0.24 ** 2:
                        alpha, r, g, b = 255, 0x1E, 0x1F, 0x22
                    else:
                        alpha, r, g, b = under
                    total[0] += alpha
                    total[1] += r * alpha
                    total[2] += g * alpha
                    total[3] += b * alpha
            alpha = total[0]
            out += bytes((alpha // steps ** 2, *(total[k] // alpha if alpha else 0 for k in (1, 2, 3))))
    return bytes(out)


@lru_cache(maxsize=None)
def _pixmaps(state: str) -> list:
    return [(size, size, _draw(size, _COLORS[state])) for size in _SIZES]


class Tray:
    def __init__(self, item_id: str, title: str, on_activate: Callable[[], None] | None = None) -> None:
        self.item_id, self.title, self.on_activate = item_id, title, on_activate
        self._lock = threading.Lock()
        self._state = "wait"
        self._tip: tuple[str, list[str]] = (title, [])
        self._menu: tuple[int, dict, dict[int, MenuItem]] = (1, _menu_props([], []), {})
        self._ids: dict[tuple, int] = {}
        self._last_id = 0
        self._conn: _Conn | None = None
        self._thread: threading.Thread | None = None
        self._name = ""
        self._host = False
        item_methods = {
            "Activate": ("ii", "", lambda x, y: _spawn(self.on_activate)),
            "SecondaryActivate": ("ii", "", _noop),
            "ContextMenu": ("ii", "", _noop),
            "Scroll": ("is", "", _noop),
            "ProvideXdgActivationToken": ("s", "", _noop),
        }
        item_signals = {"NewIcon": "", "NewToolTip": "", "NewTitle": "", "NewStatus": "s"}
        menu_methods = {
            "GetLayout": ("iias", "u(ia{sv}av)", self._layout),
            "GetGroupProperties": ("aias", "a(ia{sv})", self._group),
            "GetProperty": ("is", "v", self._property),
            "Event": ("isvu", "", self._event),
            "EventGroup": ("a(isvu)", "ai", lambda events: [[e[0] for e in events if not self._click(e[0], e[1])]]),
            "AboutToShow": ("i", "b", lambda i: [False]),
            "AboutToShowGroup": ("ai", "aiai", lambda ids: [[], [i for i in ids if i not in self._menu[1]]]),
        }
        menu_signals = {"LayoutUpdated": "ui", "ItemsPropertiesUpdated": "a(ia{sv})a(ias)"}
        menu_props = {"Version": ("u", 3), "TextDirection": ("s", "ltr"), "Status": ("s", "normal"),
                      "IconThemePath": ("as", [])}
        self._objects = {
            "/": _object({}, ("StatusNotifierItem", "MenuBar")),
            _ITEM_PATH: _object({_SNI: (item_methods, item_signals, self._item_props)}),
            _MENU_PATH: _object({_MENU: (menu_methods, menu_signals, lambda: menu_props)}),
        }

    def start(self) -> bool:
        if self._thread and self._thread.is_alive():
            return True
        if _disabled():
            return False
        conn = None
        try:
            deadline = time.monotonic() + 3
            conn = _Conn(deadline)
            conn.on_message = self._dispatch
            self._conn = conn
            name = f"{_SNI}-{os.getpid()}-{next(_ids)}"
            if conn.call(_BUS, _BUS_PATH, _BUS, "RequestName", "su", (name, 4), deadline=deadline)[0] != 1:
                raise ConnectionError(f"{name} is taken")
            self._name = name
            conn.call(_BUS, _BUS_PATH, _BUS, "AddMatch", "s", (_MATCH,), deadline=deadline)
            conn.call(_WATCHER, _WATCHER_PATH, _WATCHER, "RegisterStatusNotifierItem", "s", (name,), deadline=deadline)
            self._host = True
        except Exception:
            self._conn = None
            if conn:
                conn.close()
            return False
        self._thread = threading.Thread(target=self._loop, args=(conn,), name="tray", daemon=True)
        self._thread.start()
        return True

    def stop(self) -> None:
        conn, thread = self._conn, self._thread
        self._conn = self._thread = None
        if conn:
            conn.close()
        if thread and thread is not threading.current_thread():
            thread.join(2)

    def visible(self) -> bool:
        thread = self._thread
        return bool(thread and thread.is_alive() and self._host)

    def set_state(self, state: str) -> None:
        if state not in _COLORS:
            raise ValueError(f"unknown tray state {state!r}")
        with self._lock:
            changed, self._state = state != self._state, state
        if changed:
            self._emit(_ITEM_PATH, _SNI, "NewIcon")

    def set_tooltip(self, title: str, lines: list[str]) -> None:
        tip = (title, list(lines))
        with self._lock:
            changed, self._tip = tip != self._tip, tip
        if changed:
            self._emit(_ITEM_PATH, _SNI, "NewToolTip")

    def set_menu(self, items: list[MenuItem]) -> None:
        items = list(items)
        keys, seen = [], {}
        for item in items:
            base = ("-",) if item.separator else ("item", item.key or item.label)
            seen[base] = seen.get(base, -1) + 1
            keys.append((*base, seen[base]))
        with self._lock:
            # Ids must never change type: hosts keep a known id's type and only update its label.
            for key in keys:
                if key not in self._ids:
                    self._last_id += 1
                    self._ids[key] = self._last_id
            self._ids = {key: self._ids[key] for key in keys}
            ids = [self._ids[key] for key in keys]
            props = _menu_props(items, ids)
            revision, old, _ = self._menu
            changed = props != old
            if changed:
                revision += 1
            self._menu = (revision, props, dict(zip(ids, items)))
        if changed:
            self._emit(_MENU_PATH, _MENU, "LayoutUpdated", "ui", (revision, 0))

    def _item_props(self) -> dict:
        title, lines = self._tip
        return {
            "Category": ("s", "ApplicationStatus"),
            "Id": ("s", self.item_id),
            "Title": ("s", self.title),
            "Status": ("s", "Active"),
            "WindowId": ("i", 0),
            "IconName": ("s", ""),
            "IconPixmap": ("a(iiay)", _pixmaps(self._state)),
            "OverlayIconName": ("s", ""),
            "OverlayIconPixmap": ("a(iiay)", []),
            "AttentionIconName": ("s", ""),
            "AttentionIconPixmap": ("a(iiay)", []),
            "AttentionMovieName": ("s", ""),
            "ToolTip": ("(sa(iiay)ss)", ("", [], title, "\n".join(lines))),
            "ItemIsMenu": ("b", self.on_activate is None),
            "Menu": ("o", _MENU_PATH),
        }

    def _layout(self, parent: int, depth: int, names: list[str]) -> list:
        revision, props, _ = self._menu
        if parent not in props:
            raise _DBusError(_ERR + "InvalidArgs", f"no menu item {parent}")
        children = []
        if parent == 0 and depth != 0:
            children = [("(ia{sv}av)", _node(props, i, names, [])) for i in props if i]
        return [revision, _node(props, parent, names, children)]

    def _group(self, ids: list[int], names: list[str]) -> list:
        props = self._menu[1]
        return [[_node(props, i, names, [])[:2] for i in ids or props if i in props]]

    def _property(self, i: int, name: str) -> list:
        props = self._menu[1]
        if name not in props.get(i, {}):
            raise _DBusError(_ERR + "InvalidArgs", f"no property {name} on menu item {i}")
        return [props[i][name]]

    def _event(self, i: int, event: str, data, timestamp: int) -> None:
        if not self._click(i, event):
            raise _DBusError(_ERR + "InvalidArgs", f"no menu item {i}")

    def _click(self, i: int, event: str) -> bool:
        item = self._menu[2].get(i)
        if item and event == "clicked" and item.enabled and not item.separator:
            _spawn(item.callback)
        return i == 0 or item is not None

    def _emit(self, path: str, iface: str, member: str, sig: str = "", body=()) -> None:
        self._send(_Msg(_SIGNAL, 0, body, path=path, iface=iface, member=member, sig=sig))

    def _send(self, msg: _Msg) -> None:
        conn = self._conn
        if conn:
            try:
                conn.send(msg)
            except OSError:
                pass

    def _loop(self, conn: _Conn) -> None:
        try:
            while True:
                self._dispatch(conn.recv())
        except Exception:
            pass
        finally:
            conn.close()

    def _dispatch(self, msg: _Msg) -> None:
        if msg.mtype == _SIGNAL:
            if (msg.sender == _BUS and msg.member == "NameOwnerChanged" and msg.sig == "sss"
                    and msg.body[0] == _WATCHER):
                self._host = bool(msg.body[2])
                if self._host:
                    self._send(_Msg(_CALL, _NO_REPLY, (self._name,), dest=_WATCHER, path=_WATCHER_PATH,
                                    iface=_WATCHER, member="RegisterStatusNotifierItem", sig="s"))
            return
        if msg.mtype != _CALL:
            return
        try:
            sig, body = self._handle(msg)
            reply = _Msg(_RETURN, 0, body, sig=sig)
        except Exception as e:
            name, text = (e.name, e.text) if isinstance(e, _DBusError) else (_ERR + "Failed", str(e))
            reply = _Msg(_ERROR, 0, (text,), error=name, sig="s")
        if not msg.flags & _NO_REPLY:
            reply.dest, reply.reply_serial = msg.sender, msg.serial
            self._send(reply)

    def _handle(self, msg: _Msg) -> tuple[str, list]:
        for iface, (methods, _, _) in self._objects.get(msg.path, {}).items():
            if msg.iface in (None, iface) and msg.member in methods:
                sig_in, sig_out, handler = methods[msg.member]
                if (msg.sig or "") != sig_in:
                    raise _DBusError(_ERR + "InvalidArgs", f"expected signature {sig_in!r}")
                return sig_out, handler(*msg.body) or []
        raise _DBusError(_ERR + "UnknownMethod", f"no method {msg.iface}.{msg.member} on {msg.path}")
