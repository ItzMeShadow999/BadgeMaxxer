#!/usr/bin/env python3
from __future__ import annotations

import atexit
import base64
import codecs
import glob
import hashlib
import importlib
import importlib.util
import json
import math
import os
import platform
import random
import re
import select
import shlex
import shutil
import signal
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Iterator, Sequence

try:
    import truststore
    truststore.inject_into_ssl()
except Exception:
    pass

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "lib"))
try:
    import secret_store
except ImportError:
    sys.exit("lib/secret_store.py is missing next to BadgeMaxxer.py. Re-run the installer to get all files.")

try:
    import auto_install
except ImportError:
    auto_install = None

SECRET_FIELDS = ("token", "cookie", "analytics_token", "github_token", "fingerprint")

SYSTEM_PYTHON_POSIX = os.name != "nt" and sys.prefix == sys.base_prefix


def _install_package(name: str) -> bool:
    try:
        result = run_with_loader(
            name,
            [sys.executable, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", name],
            timeout=300,
        )
    except Exception:
        return False
    return result.returncode == 0


WORKSPACE_DIR = Path(__file__).resolve().parent
LIB_DIR = WORKSPACE_DIR / "lib"
STATE_STORAGE_PATH = WORKSPACE_DIR / "session.json"
WATCHER_DIR = WORKSPACE_DIR / "Watcher"
WATCHER_SCRIPT = WATCHER_DIR / "stream_watcher.py"
WATCHER_FILES = ("stream_watcher.py", "watcher_voice.py", "watcher_common.py")
WATCHER_PACKAGES = ("websockets", "davey")
STREAMER_DIR = WORKSPACE_DIR / "Streamer"
STREAMER_SCRIPT = STREAMER_DIR / "Streamer.js"
STREAMER_STATS = STREAMER_DIR / "streamer_stats.json"
STREAMER_HANDOFF = STREAMER_DIR / "streamertoken_handoff.json"
STREAMER_HANDOFF_TTL = 120.0
STREAMER_PINS = {"@lng2004/discord.js-selfbot-v13": "3.7.2", "@dank074/discord-video-stream": "7.0.0"}
STREAMER_PACKAGES = tuple(STREAMER_PINS)
STREAMER_NODE_MIN = (22, 18)
STREAMER_GLIBC_MIN = (2, 38)
HYPESQUAD_DIR = WORKSPACE_DIR / "HypeSquad"
HYPESQUAD_SCRIPT = HYPESQUAD_DIR / "HypeSquad_Picker.py"
HYPESQUAD_MENU = "HypeSquad Picker"
HYPESQUAD_STOPS = ((144, 121, 222), (225, 113, 95), (63, 203, 179))  
DATABASE_STORAGE_PATH = WORKSPACE_DIR / "data" / "games.json"

REST_IDENTITY_URL = "https://discord.com/api/v9/users/@me?with_analytics_token=true"
DISCORD_USERS_API = "https://discord.com/api/v9/users"
DISCORD_INVITES_API = "https://discord.com/api/v9/invites"
DISCORD_GUILDS_API = "https://discord.com/api/v9/guilds"
SUPPORT_INVITE_CODE = "GB5uSAKRq9"
SUPPORT_GUILD_ID = "1573044682051551262"
SUPPORT_INVITE_URL = f"https://discord.gg/{SUPPORT_INVITE_CODE}"
TELEMETRY_INGEST_URL = "https://discord.com/api/v9/science"
UPSTREAM_METRICS_URL = "https://cordapi.dolfi.es/api/v2/properties/windows"
DISCORD_CATALOG_URL = "https://cdn.discordapp.com/detectables/games.json"

DISPATCH_BATCH_LIMIT = 50
TIME_DEFAULT_GAMES = 3
TIME_DEFAULT_HOURS = 10.0
GAME_TIME_MENU = "Game Time"
MAX_GAME_HOURS = 24.0
MIN_GAME_MINUTES = 10
MIN_GAME_HOURS = MIN_GAME_MINUTES / 60
GAME_TIME_LEVELS = (
    (1, "Dabbler", 1.0),
    (2, "Regular", 3.0),
    (3, "Grinder", 10.0),
    (4, "No-Lifer", 24.0),
    (5, "Legend", 50.0),
)
VARIETY_DEFAULT_HOURS = 1.0
NETWORK_COOLDOWN_SEC = 0.3
TOKEN_EXPIRY_THRESHOLD_SEC = 12 * 3600
TOKEN_SNIPPET = (
    "copy(((w=webpackChunkdiscord_app).push([[Symbol()],{},o=>{try{Object.values(o.c)"
    ".some(e=>e.exports?.setToken&&(w.t=e.exports.getToken()))}catch{}}]),w.t))"
)
COOKIE_HELP = (
    "How to get your cookie (it is in the @me request in the Network tab):",
    "1. Open https://discord.com/app in your browser and log in.",
    "2. Press F12 (Ctrl+Shift+I) and open the Network tab.",
    "3. Type @me in the filter box, then reload the page (F5) so the request shows up.",
    "4. Click the @me request (discord.com/api/v9/users/@me).",
    "5. Headers > Request Headers > find cookie and copy its whole value.",
    "   Or: right-click the @me request > Copy > Copy as cURL (bash) and paste that, the cookie is picked out for you.",
    "Not in the list? Cloudflare only sets it after a challenge. Try a private window or a fresh network.",
    "It is tied to your IP and this script's User-Agent, and it expires. Use 'Refresh Credentials & Cookie' in the menu to update it.",
)
TOKEN_HELP = (
    "Or get your token from the Network tab:",
    "1. Open https://discord.com/app in your browser and log in.",
    "2. Press F12 (Ctrl+Shift+I) and open the Network tab.",
    "3. Type /api in the filter box, then click around Discord (switch a channel) to trigger requests.",
    "4. Click any request to discord.com/api (for example library, science or messages).",
    "5. Headers > Request Headers > find authorization and copy its value.",
    "Never share your token. Anyone with it has full access to the account.",
)
BACK_TO_MENU = -1.0
CREDENTIALS_MENU = "Refresh Credentials & Cookie"
LEVEL_BADGE_IDS = (20, 21, 19, 18)
STREAMING_BADGE_ID = 19
ESC_SEQ_TIMEOUT = 0.5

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

_POWERSHELL_PE_ANALYZER = r'''
param(
  [int]$ProcessId = 0,
  [string]$Path,
  [Parameter(Mandatory = $true)][string]$UserId
)

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public static class CertPubKeyHash {
  const uint X509_ASN_ENCODING = 0x00000001;
  const uint PKCS_7_ASN_ENCODING = 0x00010000;
  const uint CALG_SHA_256 = 0x0000800C;

  [StructLayout(LayoutKind.Sequential)] struct Blob { public uint cbData; public IntPtr pbData; }
  [StructLayout(LayoutKind.Sequential)] struct AlgId { public IntPtr pszObjId; public Blob Parameters; }
  [StructLayout(LayoutKind.Sequential)] struct BitBlob { public uint cbData; public IntPtr pbData; public uint cUnusedBits; }
  [StructLayout(LayoutKind.Sequential)] struct PubKeyInfo { public AlgId Algorithm; public BitBlob PublicKey; }
  [StructLayout(LayoutKind.Sequential)] struct FileTime { public uint Low; public uint High; }
  [StructLayout(LayoutKind.Sequential)]
  struct CertInfo {
    public uint Version; public Blob SerialNumber; public AlgId SignatureAlgorithm; public Blob Issuer;
    public FileTime NotBefore; public FileTime NotAfter; public Blob Subject;
    public PubKeyInfo SubjectPublicKeyInfo; public BitBlob IssuerUniqueId; public BitBlob SubjectUniqueId;
    public uint ExtensionCount; public IntPtr Extensions;
  }
  [StructLayout(LayoutKind.Sequential)]
  struct CertContext {
    public uint EncodingType; public IntPtr Encoded; public uint EncodedSize;
    public IntPtr CertInfo; public IntPtr Store;
  }

  [DllImport("crypt32.dll", SetLastError = true)]
  static extern bool CryptHashPublicKeyInfo(
    IntPtr provider, uint algid, uint flags, uint encoding, ref PubKeyInfo info, byte[] hash, ref uint hashSize);

  public static byte[] Hash(IntPtr certContext) {
    var ctx = Marshal.PtrToStructure<CertContext>(certContext);
    var info = Marshal.PtrToStructure<CertInfo>(ctx.CertInfo);
    var hash = new byte[32];
    uint hashSize = 32;
    if (!CryptHashPublicKeyInfo(IntPtr.Zero, CALG_SHA_256, 0, X509_ASN_ENCODING | PKCS_7_ASN_ENCODING, ref info.SubjectPublicKeyInfo, hash, ref hashSize) || hashSize != 32)
      throw new InvalidOperationException("CryptHashPublicKeyInfo failed");
    return hash;
  }
}
"@

if (!$Path) {
  if (!$ProcessId) { throw "Pass -Path <exe> or -ProcessId <pid>." }
  $Path = (Get-Process -Id $ProcessId).Path
}
if (!$Path) { throw "Could not resolve executable path." }

$fs = [IO.File]::Open($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete)
try {
  $fileSize = [UInt64]$fs.Length
  $readSize = [int][Math]::Min($fs.Length, 0x10000)
  $buf = [byte[]]::new($readSize)
  $read = $fs.Read($buf, 0, $readSize)
  if ($read -lt 0x40) { throw "File prefix is too small." }
  if ($read -ne $readSize) { [Array]::Resize([ref]$buf, $read) }
} finally {
  $fs.Dispose()
}

if ([BitConverter]::ToUInt16($buf, 0) -ne 0x5A4D) { throw "Not an MZ executable." }
$pe = [BitConverter]::ToInt32($buf, 0x3C)
if ($pe -lt 0 -or [BitConverter]::ToUInt32($buf, $pe) -ne 0x4550) { throw "Not a PE executable." }

$fh = $pe + 4
$sections = [BitConverter]::ToUInt16($buf, $fh + 2)
$timestamp = [BitConverter]::ToUInt32($buf, $fh + 4)
$optSize = [BitConverter]::ToUInt16($buf, $fh + 16)
$opt = $fh + 20
$isPe32Plus = [BitConverter]::ToUInt16($buf, $opt) -eq 0x20B
if (!$isPe32Plus) { throw "Discord only fingerprints PE32+." }
$sizeOfImage = [BitConverter]::ToUInt32($buf, $opt + 56)

$sectionTable = $opt + $optSize
$sha256 = [Security.Cryptography.SHA256]::Create()
$headerHash = $sha256.ComputeHash([byte[]]$buf[0..($sectionTable - 1)])
$sectionHash = $sha256.ComputeHash([byte[]]$buf[$sectionTable..($sectionTable + $sections * 40 - 1)])

$machineGuid = (Get-ItemProperty -Path "HKLM:\SOFTWARE\Microsoft\Cryptography" -Name MachineGuid).MachineGuid
$machineUserHash = $sha256.ComputeHash([Text.Encoding]::UTF8.GetBytes($machineGuid + $UserId))

$sig = Get-AuthenticodeSignature -LiteralPath $Path
$signed = $sig.Status -eq "Valid" -and $sig.SignerCertificate
if ($signed) {
  $name = $sig.SignerCertificate.GetNameInfo([Security.Cryptography.X509Certificates.X509NameType]::SimpleName, $false)
  $certHash = $sha256.ComputeHash([Text.Encoding]::UTF8.GetBytes($name) + [CertPubKeyHash]::Hash($sig.SignerCertificate.Handle))
} else {
  $certHash = [byte[]]::new(32)
}

$flags = 0
if ($signed) { $flags += 1 }
if ($isPe32Plus) { $flags += 2 }

$out = [byte[]](@(1, [byte]$flags) +
  [BitConverter]::GetBytes($fileSize) +
  [BitConverter]::GetBytes($timestamp) +
  [BitConverter]::GetBytes($sizeOfImage) +
  $headerHash + $machineUserHash + $sectionHash + $certHash)

$key = $sha256.ComputeHash([Text.Encoding]::UTF8.GetBytes($UserId + "https://discord.com/careers"))
for ($i = 1; $i -lt $out.Length; $i++) {
  $out[$i] = $out[$i] -bxor $key[($i - 1) -band 31]
}

[Convert]::ToBase64String($out)
'''


def extract_account_snowflake(auth_token: str) -> str:
    try:
        prefix = auth_token.split(".", 1)[0]
        padding = "=" * (-len(prefix) % 4)
        return base64.b64decode(prefix + padding).decode("utf-8")
    except Exception:
        return ""


_TOKEN_SHAPE = re.compile(r"[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}")
_PASTE_NOISE = re.compile(r"\x1b\[20[01]~|[​-‍⁠﻿]")


def clean_token(raw: str) -> tuple[str, str]:
    val = _PASTE_NOISE.sub("", raw).strip().strip("\"'`").strip()
    val = re.sub(r"(?i)^(authorization\s*:\s*|bearer\s+)", "", val).strip().strip("\"'`")
    if "webpackChunk" in val or val.startswith("copy("):
        return "", ("That is the console snippet, not the token. Run it in the Discord console first "
                    "(a browser may ask you to type 'allow pasting'), then paste the token it copied.")
    if not _TOKEN_SHAPE.fullmatch(val) or not extract_account_snowflake(val).isdigit():
        return "", "That does not look like a Discord token (three parts separated by dots, no spaces)."
    return val, ""


def build_binary_signature(account_id: str, file_path: str = "", active_pid: int = 0) -> str:
    if os.name != "nt":
        raise RuntimeError("Fingerprint generation requires a Windows runtime.")
    temp_script = Path(tempfile.gettempdir()) / f"sig_gen_{uuid.uuid4().hex}.ps1"
    temp_script.write_text(_POWERSHELL_PE_ANALYZER, encoding="utf-8")
    try:
        cmd = [
            "powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
            "-File", str(temp_script), "-UserId", account_id
        ]
        cmd += (["-ProcessId", str(active_pid)] if active_pid else ["-Path", file_path])
        execution = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    finally:
        try:
            temp_script.unlink()
        except OSError:
            pass
    if execution.returncode != 0:
        err_msg = (execution.stderr or execution.stdout or "").strip().splitlines()
        raise RuntimeError(err_msg[-1] if err_msg else "PowerShell fingerprint generation failed.")
    lines = [line.strip() for line in execution.stdout.splitlines() if line.strip()]
    if not lines:
        raise RuntimeError("Fingerprint generator yielded empty output.")
    return lines[-1]


BANNER_ART = r"""
 ███████████                █████                   ██████   ██████
▒▒███▒▒▒▒▒███              ▒▒███                   ▒▒██████ ██████
 ▒███    ▒███  ██████    ███████   ███████  ██████  ▒███▒█████▒███   ██████   █████ █████ █████ █████  ██████  ████████
 ▒██████████  ▒▒▒▒▒███  ███▒▒███  ███▒▒███ ███▒▒███ ▒███▒▒███ ▒███  ▒▒▒▒▒███ ▒▒███ ▒▒███ ▒▒███ ▒▒███  ███▒▒███▒▒███▒▒███
 ▒███▒▒▒▒▒███  ███████ ▒███ ▒███ ▒███ ▒███▒███████  ▒███ ▒▒▒  ▒███   ███████  ▒▒▒█████▒   ▒▒▒█████▒  ▒███████  ▒███ ▒▒▒
 ▒███    ▒███ ███▒▒███ ▒███ ▒███ ▒███ ▒███▒███▒▒▒   ▒███      ▒███  ███▒▒███   ███▒▒▒███   ███▒▒▒███ ▒███▒▒▒   ▒███
 ███████████ ▒▒████████▒▒████████▒▒███████▒▒██████  █████     █████▒▒████████ █████ █████ █████ █████▒▒██████  █████
▒▒▒▒▒▒▒▒▒▒▒   ▒▒▒▒▒▒▒▒  ▒▒▒▒▒▒▒▒  ▒▒▒▒▒███ ▒▒▒▒▒▒  ▒▒▒▒▒     ▒▒▒▒▒  ▒▒▒▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒ ▒▒▒▒▒  ▒▒▒▒▒▒  ▒▒▒▒▒
                                  ███ ▒███
                                 ▒▒██████
                                  ▒▒▒▒▒▒
"""

ANSI_RESET = "\x1b[0m"
GOLD = "\x1b[38;2;237;203;64m"
GOLD_BOLD = "\x1b[1;38;2;237;203;64m"

INSPECT_MENU = "Inspect Discord Profile & Badges"
FINGERPRINT_MENU = "Configure Executable Fingerprint"
EXIT_MENU = "Exit"
MENU_ITEM_COLORS = {
    INSPECT_MENU: "38;2;88;101;242",      
    CREDENTIALS_MENU: "38;2;255;159;67",  
    FINGERPRINT_MENU: "38;2;46;196;182",  
    EXIT_MENU: "91",                      
}
GOLD_DIM = "\x1b[38;2;201;164;14m"
GOLD_STOPS = ((237, 203, 64), (201, 164, 14))
SPIN_FRAMES = ("⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏")


def gold_at(t: float) -> tuple[int, int, int]:
    t = max(0.0, min(1.0, t))
    s = t * (len(GOLD_STOPS) - 1)
    i = min(int(s), len(GOLD_STOPS) - 2)
    f = s - i
    a, b = GOLD_STOPS[i], GOLD_STOPS[i + 1]
    return (int(a[0] + (b[0] - a[0]) * f), int(a[1] + (b[1] - a[1]) * f), int(a[2] + (b[2] - a[2]) * f))


def gold_fg(rgb: tuple[int, int, int]) -> str:
    return f"\x1b[38;2;{rgb[0]};{rgb[1]};{rgb[2]}m"


def gold_text(text: str) -> str:
    span = max(1, len(text) - 1)
    out: list[str] = []
    last = -1
    for c, ch in enumerate(text):
        if ch == " ":
            out.append(ch)
            continue
        q = round(c / span * 24)
        if q != last:
            out.append(gold_fg(gold_at(q / 24)))
            last = q
        out.append(ch)
    out.append(ANSI_RESET)
    return "".join(out)


def hypesquad_text(text: str) -> str:
    span = max(1, len(text) - 1)
    out: list[str] = []
    for c, ch in enumerate(text):
        s = c / span * (len(HYPESQUAD_STOPS) - 1)
        i = min(int(s), len(HYPESQUAD_STOPS) - 2)
        r, g, b = (int(x + (y - x) * (s - i)) for x, y in zip(HYPESQUAD_STOPS[i], HYPESQUAD_STOPS[i + 1]))
        out.append(f"\x1b[1;38;2;{r};{g};{b}m{ch}")
    return "".join(out) + ANSI_RESET


class Banner:

    SUBTITLE = "Discord badge leveling  ·  Game Time  ·  Game Variety  ·  Streaming"
    MIN_ROWS_FULL = 28
    MIN_ROWS_BODY = 10

    def __init__(self) -> None:
        self.art = [ln.rstrip() for ln in BANNER_ART.strip("\n").split("\n")]
        self.art_width = max(len(ln) for ln in self.art)
        self.region_top = 1

    def build(self, cols: int, rows: int) -> list[str]:
        if cols > self.art_width and rows >= self.MIN_ROWS_FULL:
            height = len(self.art)
            lines: list[str] = []
            credit_row = height - 2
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
                        out.append(gold_fg(gold_at(q / 24)))
                        last = q
                    out.append(ch)
                out.append(ANSI_RESET)
                if with_credit:
                    out.append(self.credit_link())
                lines.append("".join(out))
            lines.append(GOLD_DIM + "  " + self.SUBTITLE[: max(0, cols - 3)] + ANSI_RESET)
            return lines
        width = max(20, min(cols - 2, 64))
        sub_room = max(0, cols - 2 - 13)
        sub = ("  ·  " + self.SUBTITLE)[:sub_room]
        tail = ("  " + self.credit_link()) if sub_room >= len("  ·  " + self.SUBTITLE) + 2 + len(self.CREDIT) else ""
        return [
            gold_text("━" * width),
            "  " + gold_text("BadgeMaxxer") + GOLD_DIM + sub + ANSI_RESET + tail,
            gold_text("━" * width),
        ]

    CREDIT = "- By ItzMeShadow999"
    CREDIT_URL = "https://github.com/ItzMeShadow999"

    def credit_link(self) -> str:
        return f"\x1b]8;;{self.CREDIT_URL}\x1b\\{GOLD}{self.CREDIT}{ANSI_RESET}\x1b]8;;\x1b\\"

    def draw(self) -> None:
        if not sys.stdout.isatty():
            print("BadgeMaxxer")
            return
        cols, rows = shutil.get_terminal_size((120, 30))
        lines = self.build(cols, rows)
        top = len(lines) + 1
        self.region_top = 1
        out = "\x1b]0;BadgeMaxxer\x07\x1b[r\x1b[2J\x1b[3J\x1b[H" + "\n".join(lines) + "\n"
        if rows - top >= self.MIN_ROWS_BODY:
            out += f"\x1b[{top};{rows}r\x1b[{top};1H"
            self.region_top = top
        sys.stdout.write(out)
        sys.stdout.flush()

    def clear_screen(self) -> None:
        """Wipe the banner and menu (and scrollback) and give the terminal back clean."""
        if sys.stdout.isatty():
            try:
                sys.stdout.write("\x1b[r\x1b[2J\x1b[3J\x1b[H\x1b[?25h")
                sys.stdout.flush()
            except Exception:
                pass

    def release(self) -> None:
        if sys.stdout.isatty():
            try:
                sys.stdout.write("\x1b[r\x1b[?25h")
                sys.stdout.flush()
            except Exception:
                pass


BANNER = Banner()
atexit.register(BANNER.release)

TERMINAL_ZOOM_OUT_MAX = 10


def banner_fits() -> bool:
    cols, rows = shutil.get_terminal_size((120, 30))
    return cols > BANNER.art_width and rows >= BANNER.MIN_ROWS_FULL


def zoom_out_terminal() -> None:
    if os.name != "nt" or not sys.stdout.isatty() or banner_fits():
        return
    try:
        cols, rows = shutil.get_terminal_size((120, 30))
        os.system(f"mode con: cols={max(cols, BANNER.art_width + 2)} lines={max(rows, BANNER.MIN_ROWS_FULL + 1)}")
    except Exception:
        pass


TERMINAL_ZOOM_IN_MAX = 30


def _wt_zoom(vk: int) -> bool:
    import ctypes
    user32 = ctypes.windll.user32
    user32.GetAncestor.argtypes = (ctypes.c_void_p, ctypes.c_uint)
    user32.GetAncestor.restype = ctypes.c_void_p
    user32.GetForegroundWindow.restype = ctypes.c_void_p
    ctypes.windll.kernel32.GetConsoleWindow.restype = ctypes.c_void_p
    console = ctypes.windll.kernel32.GetConsoleWindow()
    if not console or user32.GetAncestor(console, 3) != user32.GetForegroundWindow():
        return False
    keybd = user32.keybd_event
    before = shutil.get_terminal_size((120, 30))
    keybd(0x11, 0, 0, 0)
    keybd(vk, 0, 0, 0)
    keybd(vk, 0, 2, 0)
    keybd(0x11, 0, 2, 0)
    for _ in range(50):
        time.sleep(0.01)
        if shutil.get_terminal_size((120, 30)) != before:
            time.sleep(0.04)
            return True
    return False


def fit_terminal_zoom() -> None:
    if os.name != "nt" or not sys.stdout.isatty() or not os.environ.get("WT_SESSION"):
        zoom_out_terminal()
        return
    try:
        for _ in range(TERMINAL_ZOOM_OUT_MAX):
            if banner_fits():
                break
            if not _wt_zoom(0xBD):
                break
        if banner_fits():
            for _ in range(TERMINAL_ZOOM_IN_MAX):
                if not _wt_zoom(0xBB):
                    break
                if not banner_fits():
                    _wt_zoom(0xBD)
                    break
        time.sleep(0.05)
    except Exception:
        pass


def force_black_console() -> None:
    if os.name != "nt" or not sys.stdout.isatty() or os.environ.get("WT_SESSION"):
        return
    try:
        import ctypes
        from ctypes import wintypes

        class COORD(ctypes.Structure):
            _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

        class SMALL_RECT(ctypes.Structure):
            _fields_ = [("Left", ctypes.c_short), ("Top", ctypes.c_short),
                        ("Right", ctypes.c_short), ("Bottom", ctypes.c_short)]

        class CONSOLE_SCREEN_BUFFER_INFOEX(ctypes.Structure):
            _fields_ = [
                ("cbSize", ctypes.c_ulong),
                ("dwSize", COORD),
                ("dwCursorPosition", COORD),
                ("wAttributes", ctypes.c_ushort),
                ("srWindow", SMALL_RECT),
                ("dwMaximumWindowSize", COORD),
                ("wPopupAttributes", ctypes.c_ushort),
                ("bFullscreenSupported", ctypes.c_int),
                ("ColorTable", ctypes.c_ulong * 16),
            ]

        kernel = ctypes.windll.kernel32
        kernel.GetStdHandle.restype = wintypes.HANDLE
        handle = kernel.GetStdHandle(-11)
        info = CONSOLE_SCREEN_BUFFER_INFOEX()
        info.cbSize = ctypes.sizeof(info)
        if not kernel.GetConsoleScreenBufferInfoEx(handle, ctypes.byref(info)):
            return
        if (info.wAttributes >> 4) & 0xF == 0 and info.ColorTable[0] == 0:
            return
        info.ColorTable[0] = 0
        fg = info.wAttributes & 0x0F
        info.wAttributes = fg if fg else 0x07
        info.srWindow.Right += 1
        info.srWindow.Bottom += 1
        kernel.SetConsoleScreenBufferInfoEx(handle, ctypes.byref(info))
    except Exception:
        pass


POSIX_TERMINALS = {
    "x-terminal-emulator": ["-e"],
    "gnome-terminal": ["--"],
    "ptyxis": ["--"],
    "kgx": ["--"],
    "konsole": ["-e"],
    "xfce4-terminal": ["-x"],
    "mate-terminal": ["-x"],
    "lxterminal": ["-e"],
    "qterminal": ["-e"],
    "terminator": ["-x"],
    "kitty": [],
    "alacritty": ["-e"],
    "foot": [],
    "wezterm": ["start", "--"],
    "ghostty": ["-e"],
    "xterm": ["-e"],
}
DESKTOP_TERMINALS = {
    "KDE": ["konsole"],
    "GNOME": ["ptyxis", "kgx", "gnome-terminal"],
    "XFCE": ["xfce4-terminal"],
    "MATE": ["mate-terminal"],
    "LXQT": ["qterminal"],
    "LXDE": ["lxterminal"],
    "X-CINNAMON": ["gnome-terminal"],
}


TMUX_ONLY = ["tmux"]


def find_terminal_posix() -> list[str] | None:
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        in_tmux = os.environ.get("TMUX") and not os.environ.get("TERMINAL", "").strip() and shutil.which("tmux")
        return TMUX_ONLY if in_tmux else None
    candidates = list(POSIX_TERMINALS.items())
    for desktop in reversed(os.environ.get("XDG_CURRENT_DESKTOP", "").upper().split(":")):
        for name in reversed(DESKTOP_TERMINALS.get(desktop, [])):
            candidates.insert(0, (name, POSIX_TERMINALS[name]))
    try:
        preferred = shlex.split(os.environ.get("TERMINAL", ""))
    except ValueError:
        preferred = []
    if preferred:
        name, extra = preferred[0], preferred[1:]
        candidates.insert(0, (name, extra or POSIX_TERMINALS.get(os.path.basename(name), ["-e"])))
    for name, args in candidates:
        path = shutil.which(name)
        if path:
            return [path, *args]
    return None


class PosixWatcherProcess:
    def __init__(self, terminal: subprocess.Popen, cmd: list[str]) -> None:
        self.terminal = terminal
        self.cmdline = "\0".join(cmd)
        self.started = time.time()

    def _watcher_pids(self) -> list[int]:
        pids = []
        try:
            entries = os.listdir("/proc")
        except OSError:
            return pids
        for entry in entries:
            if not entry.isdigit():
                continue
            try:
                with open(f"/proc/{entry}/cmdline", "rb") as fh:
                    if fh.read().decode("utf-8", "ignore").rstrip("\0") == self.cmdline:
                        pids.append(int(entry))
            except OSError:
                pass
        return pids

    def poll(self) -> int | None:
        if self.terminal.poll() is None or self._watcher_pids() or time.time() - self.started < 15:
            return None
        return self.terminal.poll()

    def terminate(self) -> None:
        for pid in self._watcher_pids():
            try:
                os.kill(pid, signal.SIGTERM)
            except OSError:
                pass
        if self.terminal.poll() is None:
            self.terminal.terminate()


def open_tab_posix(argv: list[str], cwd: str, title: str) -> tuple[subprocess.Popen, str] | None:
    """Runs argv in a new tab of the terminal BadgeMaxxer runs in. None when that terminal is unknown,
    $TERMINAL is set or the tab could not be opened."""
    env = os.environ
    if not sys.platform.startswith("linux") or env.get("TERMINAL", "").strip():
        return None
    if env.get("TMUX"):
        tab, where = ["tmux", "new-window", "-c", cwd, "-n", title], "tmux window"
    elif env.get("KONSOLE_VERSION") or env.get("KONSOLE_DBUS_SERVICE"):
        tab, where = ["konsole", "--new-tab", "--workdir", cwd, "-e"], "Konsole tab"
    elif env.get("GNOME_TERMINAL_SCREEN") or env.get("GNOME_TERMINAL_SERVICE"):
        tab, where = ["gnome-terminal", "--tab", f"--working-directory={cwd}", "--"], "GNOME Terminal tab"
    elif env.get("PTYXIS_VERSION"):
        tab, where = ["ptyxis", "--tab", f"--working-directory={cwd}", "--"], "Ptyxis tab"
    elif env.get("WEZTERM_PANE"):
        tab, where = ["wezterm", "cli", "spawn", "--cwd", cwd, "--"], "WezTerm tab"
    elif env.get("KITTY_WINDOW_ID"):
        tab, where = ["kitty", "@", "launch", "--type=tab", f"--cwd={cwd}", f"--tab-title={title}"], "kitty tab"
    else:
        return None
    path = shutil.which(tab[0])
    if not path:
        return None
    try:
        proc = subprocess.Popen([path, *tab[1:], *argv], cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        code = proc.wait(timeout=3)
    except OSError:
        return None
    except subprocess.TimeoutExpired:
        return proc, "window"
    return (proc, where) if code == 0 else None


def open_terminal_posix(terminal: list[str], cmd: list[str], cwd: str, title: str) -> tuple[PosixWatcherProcess, str]:
    argv = ["sh", "-c", 'cd "$0" && exec "$@"', cwd, *cmd]
    tab = open_tab_posix(argv, cwd, title)
    if tab:
        return PosixWatcherProcess(tab[0], cmd), f"a new {tab[1]}"
    if terminal == TMUX_ONLY:
        raise OSError("tmux could not open a new window")
    window = subprocess.Popen(terminal + argv, cwd=cwd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return PosixWatcherProcess(window, cmd), "a new window"


def copy_to_clipboard_posix(text: str) -> bool:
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
    if shutil.which("gdbus"):
        try:
            subprocess.run(["gdbus", "call", "--session", "--dest", "org.kde.klipper", "--object-path", "/klipper",
                            "--method", "org.kde.klipper.klipper.setClipboardContents", text],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=5)
            return True
        except Exception:
            pass
    return False


def copy_to_clipboard(text: str) -> bool:
    if os.name == "nt":
        try:
            subprocess.run(["clip"], input=text.encode("utf-8"), check=True, timeout=5)
            return True
        except Exception:
            return False
    return copy_to_clipboard_posix(text)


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


def arrow_menu(title: str, options: Sequence[str], hint: str = "↑/↓ move · enter select", start: int = 0) -> int | None:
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

    def paint(first: bool) -> None:
        buf: list[str] = []
        if not first:
            buf.append(f"\x1b[{view}A")
        room = max(20, shutil.get_terminal_size((120, 30)).columns - 8)
        for i in range(off, off + view):
            raw = options[i]
            opt = raw if len(raw) <= room else raw[: room - 1] + "…"
            base = GOLD_BOLD if i == sel else "\x1b[37m"
            if opt.startswith("Recommended"):
                opt = "\x1b[92mRecommended" + base + opt[len("Recommended"):]
            more = ""
            if view < n:
                if i == off and off > 0:
                    more = " \x1b[90m▲"
                elif i == off + view - 1 and off + view < n:
                    more = " \x1b[90m▼"
            item_color = MENU_ITEM_COLORS.get(raw)
            if i == sel and raw == HYPESQUAD_MENU:
                buf.append(f"\r\x1b[2K   {hypesquad_text('› ' + opt)}{more}{ANSI_RESET}\n")
            elif item_color and i == sel:
                buf.append(f"\r\x1b[2K   \x1b[1;{item_color}m› {opt}{more}{ANSI_RESET}\n")
            elif i == sel:
                buf.append(f"\r\x1b[2K   {GOLD_BOLD}› {opt}{more}{ANSI_RESET}\n")
            else:
                buf.append(f"\r\x1b[2K     {base}{opt}{more}{ANSI_RESET}\n")
        sys.stdout.write("".join(buf))
        sys.stdout.flush()

    sys.stdout.write("\x1b[?25l")
    sys.stdout.write(f"  {GOLD_BOLD}{title}{ANSI_RESET}  \x1b[90m{hint}{ANSI_RESET}\n")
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
        sys.stdout.write(f"\x1b[{view + 1}A\r\x1b[J\x1b[?25h")
        sys.stdout.flush()


def _cells(text: str) -> int:
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


def _fit_cells(text: str, width: int) -> str:
    if _cells(text) > width:
        out, used = [], 0
        for ch in text:
            w = 2 if unicodedata.east_asian_width(ch) in "WF" else 1
            if used + w > width - 1:
                break
            out.append(ch)
            used += w
        text = "".join(out) + "…"
    return text + " " * max(0, width - _cells(text))


class LineLoader:

    def __init__(self) -> None:
        self.enabled = sys.stdout.isatty()
        self.frame = 0
        self.last_draw = 0.0
        self.active = False
        self.pct: float = 0.0
        self.dl_mb: float = 0.0
        self.total_mb: float = 0.0
        self.sub: str = ""
        self.cur: str = ""
        self.force_bar: bool = False
        self.indeterminate: bool = False
        self.show_size: bool = True
        self._rows: int = 1

    @staticmethod
    def _width() -> int:
        return max(40, shutil.get_terminal_size((80, 24)).columns)

    def _bar(self, fill: int, width: int) -> str:
        if self.indeterminate:
            seg = max(4, width // 6)
            span = width - seg
            pos = self.frame % (2 * span) if span > 0 else 0
            pos = pos if pos <= span else 2 * span - pos
            return f"\x1b[90m{'░' * pos}{GOLD}{'█' * seg}\x1b[90m{'░' * (width - seg - pos)}{ANSI_RESET}"
        done = round(fill * width)
        done = max(0, min(done, width))
        filled = "█" * done
        empty  = "░" * (width - done)
        return f"{GOLD}{filled}\x1b[90m{empty}{ANSI_RESET}"

    def _size_str(self, mb: float) -> str:
        if mb < 1.0:
            return f"{mb * 1024:.0f} KB"
        return f"{mb:.1f} MB"

    def update(self, name: str, tail: str, force: bool = False, prefix: str = "Fetching ") -> None:
        if not self.enabled:
            return
        now = time.time()
        if not force and now - self.last_draw < 0.06:
            return
        self.last_draw = now

        w = self._width()
        line_w = min(w, 100) - 5
        end = (tail[:-5] if tail.endswith(" done") else tail).rjust(10)
        name_w = max(8, line_w - len(prefix) - 5 - len(end))
        label = f"{prefix}{_fit_cells(name, name_w)}.... {end}"
        spin = SPIN_FRAMES[self.frame % len(SPIN_FRAMES)]
        self.frame += 1

        if not self.active:
            sys.stdout.write("\x1b[?25l")
            self.active = True

        show_bar = self.force_bar or self.pct > 0.0 or self.dl_mb > 0.0
        rows = [f"  {GOLD}{spin}{ANSI_RESET} \x1b[37m{_fit_cells(label, w - 5)}{ANSI_RESET}"]

        if show_bar:
            pct_str = "" if self.indeterminate else f"{int(self.pct * 100)}%"
            if self.total_mb > 0:
                size_str = f"{self._size_str(self.dl_mb)} / {self._size_str(self.total_mb)}"
            else:
                size_str = self._size_str(self.dl_mb)
            right_part = f"  {pct_str.rjust(4)}" + (f"  {size_str}" if self.show_size else "")
            bar_avail = max(10, w - 4 - len(right_part) - 2)
            if self.sub:
                sub = self.sub if len(self.sub) <= w - 8 else self.sub[: w - 9] + "…"
                rows.append(f"    \x1b[90m↳ {ANSI_RESET}\x1b[37m{sub}{ANSI_RESET}")
            rows.append(f"    {self._bar(self.pct, bar_avail)}{ANSI_RESET}\x1b[90m{right_part}{ANSI_RESET}")
        elif self.sub:
            sub = self.sub if len(self.sub) <= w - 8 else self.sub[: w - 9] + "…"
            rows.append(f"    \x1b[90m↳ {sub}{ANSI_RESET}")

        if self._rows > 1:
            sys.stdout.write(f"\x1b[{self._rows - 1}A")
        sys.stdout.write("\r")
        if len(rows) != self._rows:
            sys.stdout.write("\x1b[J")
        sys.stdout.write("\r\n".join("\x1b[2K" + r for r in rows))
        self._rows = len(rows)
        sys.stdout.flush()

    def clear(self) -> None:
        if not self.enabled or not self.active:
            return
        w = self._width()
        blank = "\r" + " " * (w - 1) + "\r"
        if self._rows > 1:
            sys.stdout.write(f"\r\x1b[{self._rows - 1}A\x1b[J\x1b[?25h")
            self._rows = 1
        else:
            sys.stdout.write(f"{blank}\x1b[?25h")
        sys.stdout.flush()
        self.active = False


_NPM_FETCH_RE = re.compile(r"http (?:fetch GET \d+ |cache (?:\S+@)?)(https?://\S+)", re.IGNORECASE)
_NPM_RUN_RE = re.compile(r"\binfo run (\S+@\S+) (\w+) (?!\{)")
_NPM_TGZ_VER_RE = re.compile(r"-(\d[\w.+-]*)\.tgz$")


class NpmProgress:
    def __init__(self) -> None:
        self.looked: set[str] = set()
        self.got: set[str] = set()
        self.cur = ""
        self.script = ""


def _parse_npm_progress(line: str, loader: "LineLoader", prog: "NpmProgress") -> None:
    run = _NPM_RUN_RE.search(line)
    if run:
        prog.script = f"{run.group(1)} {run.group(2)}"
        return
    m = _NPM_FETCH_RE.search(line)
    if not m:
        return
    path = urllib.parse.unquote(m.group(1).split("://", 1)[-1].split("/", 1)[-1])
    if "/-/" in path:
        name, rest = path.split("/-/", 1)
        v = _NPM_TGZ_VER_RE.search(rest)
        prog.got.add(path)
        prog.cur = f"{name}@{v.group(1)}" if v else name
    elif path:
        prog.looked.add(path)
        prog.cur = path


def _npm_expected_from_lock(cwd: str | None) -> int:
    try:
        lock = json.loads(Path(cwd or os.getcwd(), "package-lock.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0
    mach = platform.machine().lower()
    cpu = {"amd64": "x64", "x86_64": "x64", "aarch64": "arm64", "arm64": "arm64", "i386": "ia32", "i686": "ia32", "x86": "ia32"}.get(
        mach, "arm" if mach.startswith("arm") else mach)
    libc = None
    if sys.platform.startswith("linux"):
        libc = "musl" if "musl" in (platform.libc_ver()[0] or "").lower() or Path("/etc/alpine-release").exists() else "glibc"

    def fits(values: object, current: str | None) -> bool:
        if not values or current is None:
            return True
        values = [str(v) for v in values] if isinstance(values, list) else [str(values)]
        if "!" + current in values:
            return False
        wanted = [v for v in values if not v.startswith("!")]
        return not wanted or current in wanted

    count = 0
    for key, entry in (lock.get("packages") or {}).items():
        if not key or not isinstance(entry, dict) or entry.get("dev") or entry.get("link"):
            continue
        if Path(cwd or os.getcwd(), key, "package.json").is_file():
            continue
        if fits(entry.get("os"), sys.platform) and fits(entry.get("cpu"), cpu) and fits(entry.get("libc"), libc):
            count += 1
    return count


def _scan_modules(root: str) -> float:
    size = 0
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            try:
                size += os.path.getsize(os.path.join(dp, f))
            except OSError:
                pass
    return size / 1_048_576


def run_with_loader(label: str, cmd: list[str], *, cwd: str | None = None, timeout: float | None = None,
                    prefix: str = "Installing ", parser: Any = None, watch_file: str | None = None) -> subprocess.CompletedProcess:
    loader = LineLoader()
    is_npm = bool(cmd) and os.path.basename(str(cmd[0])).lower().split(".")[0] == "npm"
    prog = NpmProgress()
    expected = _npm_expected_from_lock(cwd) if is_npm else 0
    if is_npm:
        loader.force_bar = True
        loader.indeterminate = True
        loader.sub = "resolving dependencies"
    elif parser or watch_file:
        loader.force_bar = True
        loader.indeterminate = True
        loader.show_size = False

    if is_npm:
        verbose_cmd = [str(c) for c in cmd]
        if "--loglevel" not in " ".join(verbose_cmd):
            verbose_cmd = [verbose_cmd[0]] + ["--loglevel=verbose"] + verbose_cmd[1:]
        proc = subprocess.Popen(
            verbose_cmd, cwd=cwd, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            encoding="utf-8", errors="replace",
        )
    else:
        proc = subprocess.Popen(
            cmd, cwd=cwd, stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
            encoding="utf-8", errors="replace",
        )

    stderr_lines: list[str] = []
    stdout_lines: list[str] = []

    def _feed(raw: str) -> None:
        text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", raw).strip()
        if not text or "stable CLI interface" in text:
            return
        if parser:
            try:
                parser(text, loader)
            except Exception:
                pass
        else:
            loader.sub = text

    def _drain(stream, store: list, parse: bool) -> None:
        for raw in stream:
            store.append(raw)
            if parse:
                _parse_npm_progress(raw, loader, prog)
            elif not is_npm:
                _feed(raw)

    if is_npm:
        t_err = threading.Thread(target=_drain, args=(proc.stderr, stderr_lines, True), daemon=True)
        t_out = threading.Thread(target=_drain, args=(proc.stdout, stdout_lines, False), daemon=True)
        t_err.start()
        t_out.start()
    else:
        t_out = threading.Thread(target=_drain, args=(proc.stdout, stdout_lines, False), daemon=True)
        t_out.start()

    stop_mon = threading.Event()

    def _monitor() -> None:
        nm = os.path.join(cwd or os.getcwd(), "node_modules")
        base_mb = _scan_modules(nm)
        while not stop_mon.is_set():
            mb = _scan_modules(nm)
            loader.dl_mb = max(0.0, mb - base_mb)
            loader.total_mb = 0.0
            got, looked = len(prog.got), len(prog.looked)
            total = expected or (max(looked, got) if got else 0)
            if got and total:
                loader.indeterminate = False
                loader.pct = max(loader.pct, min(got / total, 0.99))
                step = f"running {prog.script}" if prog.script else prog.cur
                loader.sub = f"{step}  ({min(got, total)}/{total} packages)"
            elif prog.script:
                loader.indeterminate = True
                loader.sub = f"running {prog.script}"
            elif got:
                loader.indeterminate = True
                loader.sub = f"{prog.cur}  ({got} packages)"
            elif looked:
                loader.indeterminate = True
                loader.sub = f"resolving dependencies  ({looked} looked up)"
            stop_mon.wait(0.35)

    if is_npm:
        threading.Thread(target=_monitor, daemon=True).start()

    def _tail(path: str) -> None:
        decoder = codecs.getincrementaldecoder("utf-8-sig")("replace")
        pos, buf = 0, ""
        while True:
            last = stop_mon.is_set()
            try:
                with open(path, "rb") as fh:
                    fh.seek(pos)
                    chunk = fh.read()
                pos += len(chunk)
            except OSError:
                chunk = b""
            if chunk:
                parts = re.split(r"[\r\n]+", buf + decoder.decode(chunk))
                buf = parts.pop()
                for part in parts:
                    _feed(part)
            if last:
                if buf:
                    _feed(buf)
                return
            stop_mon.wait(0.15)

    tail_thread = None
    if watch_file:
        tail_thread = threading.Thread(target=_tail, args=(watch_file,), daemon=True)
        tail_thread.start()

    start = time.time()
    timed_out = False
    try:
        while True:
            loader.update(label, prefix.strip().lower(), prefix=prefix)
            try:
                proc.wait(timeout=0.08)
                break
            except subprocess.TimeoutExpired:
                if timeout is not None and time.time() - start > timeout:
                    proc.kill()
                    proc.wait()
                    timed_out = True
                    break
        stop_mon.set()
        if tail_thread:
            tail_thread.join(timeout=3)
        if is_npm and not timed_out:
            loader.indeterminate = False
            loader.sub = "done"
            loader.pct = 1.0
        elif (parser or watch_file) and not timed_out and proc.returncode == 0:
            loader.indeterminate = False
            loader.pct = 1.0
        loader.update(label, "timed out" if timed_out else "done", force=True, prefix=prefix)
    except KeyboardInterrupt:
        stop_mon.set()
        try:
            proc.kill()
        except Exception:
            pass
        raise
    finally:
        loader.clear()

    if is_npm:
        t_err.join(timeout=2)
        t_out.join(timeout=2)
    else:
        t_out.join(timeout=2)

    output = "".join(stdout_lines) + "".join(stderr_lines)
    if timed_out:
        raise subprocess.TimeoutExpired(cmd, timeout, output=output)
    return subprocess.CompletedProcess(cmd, proc.returncode, stdout=output, stderr="")


class TerminalInterface:
    COLOR_ALERT = "\x1b[91m"
    COLOR_PRIMARY = "\x1b[38;2;237;203;64m"
    COLOR_SUCCESS = "\x1b[92m"
    COLOR_NOTICE = "\x1b[93m"
    COLOR_TEXT = "\x1b[97m"
    COLOR_MUTED = "\x1b[90m"
    COLOR_RESET = "\x1b[0m"
    DIVIDER = "─" * 46

    def __init__(self) -> None:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
        if sys.platform == "win32":
            self._activate_vt_processing()
            force_black_console()

    @staticmethod
    def _activate_vt_processing() -> None:
        import ctypes
        kernel = ctypes.windll.kernel32
        stdout_handle = kernel.GetStdHandle(-11)
        flags = ctypes.c_uint32()
        if kernel.GetConsoleMode(stdout_handle, ctypes.byref(flags)):
            kernel.SetConsoleMode(stdout_handle, flags.value | 0x0004)

    def _render_timestamp(self) -> str:
        return f"{self.COLOR_MUTED}{time.strftime('%H:%M:%S')}{self.COLOR_RESET}"

    def write_status(self, symbol: str, target: str, message: str, color: str) -> None:
        print(f"  {self._render_timestamp()} {symbol} {self.COLOR_TEXT}{target}{self.COLOR_RESET} "
              f"{self.COLOR_MUTED}·{self.COLOR_RESET} {color}{message}{self.COLOR_RESET}")

    def success(self, target: str, message: str) -> None:
        self.write_status(f"{self.COLOR_SUCCESS}✓{self.COLOR_RESET}", target, message, self.COLOR_SUCCESS)

    def dispatched(self, target: str, message: str) -> None:
        self.write_status(f"{self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_SUCCESS}posted{self.COLOR_RESET}", target, message, self.COLOR_SUCCESS)

    def warning(self, target: str, message: str) -> None:
        self.write_status(f"{self.COLOR_NOTICE}!{self.COLOR_RESET}", target, message, self.COLOR_NOTICE)

    def failure(self, target: str, message: str) -> None:
        self.write_status(f"{self.COLOR_ALERT}✗{self.COLOR_RESET}", target, message, self.COLOR_ALERT)

    def log(self, message: str) -> None:
        print(f"  {self._render_timestamp()} {self.COLOR_MUTED}·{self.COLOR_RESET} {self.COLOR_TEXT}{message}{self.COLOR_RESET}")

    def separator(self) -> None:
        print(f"  {self.COLOR_MUTED}{self.DIVIDER}{self.COLOR_RESET}")

    def display_header(self) -> None:
        BANNER.draw()


_HELP_TOKENS = re.compile(
    r"(?P<url>https://[^\s,]+?(?=[.,]?(?:\s|$)))"
    r"|(?P<key>Ctrl\+Shift\+I|F12|cookie|Network tab|Request Headers|authorization|@me)"
)


def print_cookie_help(T: "TerminalInterface", lines: "tuple[str, ...] | None" = None) -> None:
    R, TXT, GOLD_C = T.COLOR_RESET, T.COLOR_TEXT, T.COLOR_PRIMARY
    CYAN, GREEN, YEL = "\x1b[96m", T.COLOR_SUCCESS, T.COLOR_NOTICE

    def paint(m: "re.Match[str]") -> str:
        return f"{CYAN if m.lastgroup == 'url' else GREEN}{m.group(0)}{TXT}"

    for i, line in enumerate(lines or COOKIE_HELP):
        ts = T._render_timestamp()
        if i == 0:
            print(f"  {ts} {GOLD_C}\x1b[1m{line}{R}")
        elif line.startswith(("Not in the list", "It is tied", "Never share")):
            print(f"  {ts} {YEL}{line}{R}")
        else:
            body = _HELP_TOKENS.sub(paint, line)
            if line[:2] in ("1.", "2.", "3.", "4.", "5."):
                body = f"{GOLD_C}{line[:2]}{TXT}{body[2:]}"
            print(f"  {ts} {TXT}{body}{R}")


_COOKIE_IN_PASTE = re.compile(
    r"""(?:cookie:\s*|(?:-b|--cookie)\s+\^?["'])([^'"^\r\n]+)""", re.I
)


def read_pasted_line(prompt: str) -> str:
    parts = [input(prompt)]
    while parts[-1].rstrip().endswith(("\\", "^")):
        try:
            parts.append(input())
        except EOFError:
            break
    return " ".join(p.rstrip().rstrip("\\^").strip() for p in parts)


def extract_cookie_header(raw: str) -> str:
    raw = raw.strip()
    m = _COOKIE_IN_PASTE.search(raw)
    if not m and raw.lower().startswith("curl "):
        return ""
    val = (m.group(1) if m else raw).strip()
    if len(val) > 1 and val[0] == val[-1] and val[0] in "'\"":
        val = val[1:-1].strip()
    return val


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


@dataclass
class AccountSessionState:
    token: str = ""
    cookie: str = ""
    fingerprint: str = ""
    analytics_token: str = ""
    fetched_at: int = 0
    used_games: list[str] = field(default_factory=list)
    total_games_claimed: int = 0
    total_hours_claimed: float = 0.0
    total_stream_hours_claimed: float = 0.0
    total_stream_sessions: int = 0
    last_guild_id: str = ""
    last_channel_id: str = ""
    github_user: str = ""
    github_token: str = ""
    stream_mode: int = 4
    stream_break_min: int = 60
    stream_own_hours: float = 2.0
    stream_own_break_min: int = 20
    stream_channel_id: str = ""
    stream_channel_name: str = ""
    stream_debug: bool = False

    @classmethod
    def restore(cls) -> "AccountSessionState":
        if STATE_STORAGE_PATH.exists():
            try:
                raw_data = json.loads(STATE_STORAGE_PATH.read_text(encoding="utf-8-sig"))
                if not isinstance(raw_data, dict):
                    raise ValueError("not a JSON object")
            except ValueError as exc:
                broken = STATE_STORAGE_PATH.with_name(f"{STATE_STORAGE_PATH.name}.broken-{int(time.time())}")
                try:
                    os.replace(STATE_STORAGE_PATH, broken)
                    print(f"  session.json could not be read ({exc}), moved it to {broken.name} and started fresh.", file=sys.stderr)
                except OSError:
                    pass
                return cls()
            except OSError:
                return cls()
            try:
                known_keys = set(cls().__dict__.keys())
                instance = cls(**{k: v for k, v in raw_data.items() if k in known_keys and k != "used_games"})
                instance.used_games = raw_data.get("used_games", [])
                for key, kind in (("total_games_claimed", int), ("total_hours_claimed", float),
                                  ("total_stream_hours_claimed", float), ("total_stream_sessions", int)):
                    value = getattr(instance, key)
                    ok = isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0
                    setattr(instance, key, kind(value) if ok else kind())
                migrate = False
                unreadable = set()
                for key in SECRET_FIELDS:
                    stored = str(getattr(instance, key) or "")
                    migrate = migrate or bool(stored and not secret_store.is_protected(stored) and secret_store.available())
                    value = secret_store.reveal(key, stored)
                    if not value and secret_store.is_protected(stored):
                        unreadable.add(key)
                    setattr(instance, key, value)
                instance._unreadable = unreadable
                if migrate:
                    try:
                        instance.persist()
                    except OSError:
                        pass
                return instance
            except Exception:
                pass
        return cls()

    def persist(self) -> None:
        existing = {}
        if STATE_STORAGE_PATH.exists():
            try:
                existing = json.loads(STATE_STORAGE_PATH.read_text(encoding="utf-8-sig"))
            except Exception:
                pass
        if not isinstance(existing, dict):
            existing = {}
        unreadable = {key for key in getattr(self, "_unreadable", set()) if not getattr(self, key)}
        kept = {key: existing[key] for key in unreadable if existing.get(key)}
        self._unreadable = unreadable
        existing.update(asdict(self))
        for key in SECRET_FIELDS:
            existing[key] = secret_store.protect(key, str(existing.get(key) or ""))
        existing.update(kept)
        tmp = STATE_STORAGE_PATH.with_name(STATE_STORAGE_PATH.name + ".tmp")
        try:
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                if os.name != "nt":
                    os.fchmod(fh.fileno(), 0o600)
                fh.write(json.dumps(existing, indent=2))
                fh.flush()
                os.fsync(fh.fileno())
            if os.name == "nt":
                secret_store.restrict_file(tmp, force=True)
            for attempt in range(5):
                try:
                    os.replace(tmp, STATE_STORAGE_PATH)
                    break
                except PermissionError:
                    if os.name != "nt" or attempt == 4:
                        raise
                    time.sleep(0.2)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise

    @property
    def requires_refresh(self) -> bool:
        return not self.analytics_token or (time.time() - self.fetched_at) > TOKEN_EXPIRY_THRESHOLD_SEC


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


class TokenRejected(RuntimeError):
    pass


def request_analytics_credential(auth_token: str, super_properties_b64: str) -> str:
    network_req = urllib.request.Request(
        REST_IDENTITY_URL,
        headers={
            "authorization": auth_token,
            "user-agent": USER_AGENT_IDENTIFIER,
            "x-super-properties": super_properties_b64,
        }
    )
    try:
        with urllib.request.urlopen(network_req, timeout=15) as net_resp:
            parsed = json.loads(net_resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise TokenRejected("Discord rejected the account token (HTTP 401). It is incomplete or Discord reset it "
                                "(logout, password change), a fresh token is needed.") from exc
        raise RuntimeError(f"Authentication rejected by endpoint (HTTP {exc.code})") from exc

    credential = parsed.get("analytics_token")
    if not credential:
        raise RuntimeError("Upstream response omitted analytics_token field.")
    return credential


def synchronize_credentials(state: AccountSessionState, super_props_b64: str) -> None:
    if not state.requires_refresh:
        return
    state.analytics_token = request_analytics_credential(state.token, super_props_b64)
    state.fetched_at = int(time.time())
    state.persist()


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
    terminal.log(f"Captcha page: {url} (opened in your browser, waiting up to {int(timeout)}s)")
    try:
        webbrowser.open(url)
    except Exception:
        pass
    deadline = time.time() + timeout
    while time.time() < deadline and not result.get("token"):
        time.sleep(0.3)
    time.sleep(0.3)
    server.shutdown()
    server.server_close()
    return result.get("token", "")


def in_support_server(state: AccountSessionState, super_props: str) -> bool | None:
    """None when Discord's server list could not be read."""
    query = "limit=200"
    for _ in range(5):
        request = urllib.request.Request(
            f"{DISCORD_USERS_API}/@me/guilds?{query}",
            headers={
                "authorization": state.token,
                "user-agent": USER_AGENT_IDENTIFIER,
                "x-super-properties": super_props,
                "x-discord-locale": CLIENT_LOCALE,
            },
        )
        try:
            with urllib.request.urlopen(request, timeout=15) as resp:
                ids = [str(guild["id"]) for guild in json.loads(resp.read().decode("utf-8"))]
            if SUPPORT_GUILD_ID in ids:
                return True
            if len(ids) < 200:
                return False
            query = f"limit=200&after={max(ids, key=int)}"
        except Exception:
            return None
    return None


def join_support_server(state: AccountSessionState, super_props: str, terminal) -> None:
    member = in_support_server(state, super_props)
    if member is None:
        terminal.log(f"{terminal.COLOR_MUTED}Help server check skipped, your server list did not load.{terminal.COLOR_RESET}")
        return
    if member:
        return
    terminal.log(f"Joining the BadgeMaxxer help server ({SUPPORT_INVITE_URL}) ...")

    def attempt(captcha_key: str = "", rqtoken: str = "") -> tuple[int, dict]:
        headers = {
            "authorization": state.token,
            "content-type": "application/json",
            "origin": "https://discord.com",
            "referer": f"https://discord.com/invite/{SUPPORT_INVITE_CODE}",
            "user-agent": USER_AGENT_IDENTIFIER,
            "x-super-properties": super_props,
            "x-context-properties": base64.b64encode(
                json.dumps({"location": "Join Guild", "location_guild_id": None,
                            "location_channel_id": None, "location_channel_type": None},
                           separators=(",", ":")).encode("utf-8")).decode("ascii"),
            "x-discord-locale": "en-US",
            "x-discord-timezone": "UTC",
            "accept-language": "en-US,en;q=0.9",
            **({"cookie": state.cookie} if state.cookie else {}),
        }
        if captcha_key:
            headers["x-captcha-key"] = captcha_key
        if rqtoken:
            headers["x-captcha-rqtoken"] = rqtoken
        request = urllib.request.Request(
            f"{DISCORD_INVITES_API}/{SUPPORT_INVITE_CODE}",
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
            except Exception:
                pass
        except Exception as exc:
            terminal.warning("support", f"could not reach Discord ({exc}), will try again next start")
            return -1, {}
        return status, body if isinstance(body, dict) else {}

    status, body = attempt()
    if status == -1:
        return
    if "captcha_key" in body and body.get("captcha_sitekey"):
        if str(body.get("captcha_service") or "hcaptcha") != "hcaptcha":
            terminal.warning("support", f"unsupported captcha type, join manually: {SUPPORT_INVITE_URL}")
            return
        terminal.log("Discord wants a captcha, opening only the captcha ...")
        token = solve_captcha_locally(str(body["captcha_sitekey"]), str(body.get("captcha_rqdata") or ""), terminal)
        if not token:
            terminal.warning("support", "captcha not solved in time, will try again next start")
            return
        status, body = attempt(token, str(body.get("captcha_rqtoken") or ""))
        if status == -1:
            return

    detail = ""
    if body:
        detail = str(body.get("message") or body.get("captcha_key") or body)[:160]
    if status == 200:
        terminal.success("support", "Joined the BadgeMaxxer help server")
    elif status in (401, 429):
        terminal.warning("support", f"join skipped (HTTP {status}), will try again next start")
    elif "captcha_key" in body:
        terminal.warning("support", f"captcha rejected by Discord, join manually: {SUPPORT_INVITE_URL}")
    elif status == 403 or status == 0:
        terminal.warning("support", f"blocked (HTTP {status}) {detail}, check your cookie in the credentials menu, will try again next start. Manual: {SUPPORT_INVITE_URL}")
    else:
        terminal.warning("support", f"could not join (HTTP {status}) {detail}, join manually: {SUPPORT_INVITE_URL}")


@dataclass(frozen=True)
class RuntimeClientContext:
    heartbeat_session_id: str
    launch_signature_id: str
    encoded_properties: str

    @classmethod
    def initialize(cls) -> "RuntimeClientContext":
        hb_session = str(uuid.uuid4())
        launch_sig = str(uuid.uuid4())
        encoded, _raw = assemble_super_properties(launch_sig, hb_session)
        return cls(hb_session, launch_sig, encoded)


@dataclass(frozen=True)
class DetectableTitle:
    title_id: str
    display_name: str
    binary_name: str


WINDOWS_DEVICE_NAMES = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def is_safe_binary_name(name: object) -> bool:
    """True for a relative 'folder/game.exe' name that cannot point outside the stub folder on any OS."""
    if not isinstance(name, str) or not name:
        return False
    return all(part and part not in (".", "..") and part == part.rstrip(". ")
               and part.split(".")[0].upper() not in WINDOWS_DEVICE_NAMES
               and not any(c in '<>:"\\|?*' or ord(c) < 32 for c in part) for part in name.split("/"))


def identify_windows_binary(game_record: dict) -> str:
    for target in game_record.get("executables", []):
        if target.get("os") == "win32" and is_safe_binary_name(target.get("name")):
            return target["name"]
    return "game.exe"


def fetch_remote_catalog() -> str:
    loader = LineLoader()
    decoder = codecs.getincrementaldecoder("utf-8")()
    json_dec = json.JSONDecoder()
    raw = bytearray()
    text = ""
    pos = 0
    started = False
    count = 0
    name = "games data"
    req = urllib.request.Request(DISCORD_CATALOG_URL, headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            total = int(resp.headers.get("Content-Length") or 0)
            loader.update(name, "0% done" if total else "...", force=True)
            while True:
                chunk = resp.read(16384)
                if not chunk:
                    break
                raw.extend(chunk)
                text += decoder.decode(chunk)
                pct = min(99, int(len(raw) * 100 / total)) if total else None
                if not started:
                    k = text.find("[")
                    if k != -1:
                        started = True
                        pos = k + 1
                while started:
                    while pos < len(text) and text[pos] in " \t\r\n,":
                        pos += 1
                    if pos >= len(text) or text[pos] == "]":
                        break
                    try:
                        obj, pos = json_dec.raw_decode(text, pos)
                    except json.JSONDecodeError:
                        break
                    if isinstance(obj, dict) and obj.get("name"):
                        name = str(obj["name"])
                        count += 1
                        loader.update(name, f"{pct}% done" if pct is not None else f"{count} games")
                text = text[pos:]
                pos = 0
                loader.update(name, f"{pct}% done" if pct is not None else f"{count} games")
            loader.update(name, "100% done", force=True)
            if loader.enabled:
                time.sleep(0.25)
        content = bytes(raw).decode("utf-8")
    finally:
        loader.clear()
    try:
        DATABASE_STORAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        DATABASE_STORAGE_PATH.write_text(content, encoding="utf-8")
    except OSError:
        pass
    return content


def parse_catalog_entries(raw_json: str) -> list[DetectableTitle]:
    payload = json.loads(raw_json)
    catalog: list[DetectableTitle] = []
    registered_ids: set[str] = set()

    for item in payload:
        record_id = str(item.get("id", ""))
        if not record_id.isdigit() or record_id in registered_ids:
            continue
        if not any(entry.get("os") == "win32" and is_safe_binary_name(entry.get("name")) for entry in item.get("executables", [])):
            continue
        registered_ids.add(record_id)
        catalog.append(DetectableTitle(record_id, item.get("name", "Unknown Game"), identify_windows_binary(item)))

    return catalog


def load_game_catalog() -> list[DetectableTitle]:
    try:
        titles = parse_catalog_entries(DATABASE_STORAGE_PATH.read_text(encoding="utf-8"))
        if titles:
            return titles
    except (OSError, ValueError, AttributeError, TypeError):
        pass
    try:
        return parse_catalog_entries(fetch_remote_catalog())
    except Exception:
        return []


def _stub_work_base() -> str | None:
    """Folder where per-game stand-in exes are created: BadgeMaxxer/lib/stubs (Downloads only if that is not writable)."""
    for base in (LIB_DIR / "stubs", Path.home() / "Downloads"):
        try:
            base.mkdir(parents=True, exist_ok=True)
            return str(base)
        except Exception:
            continue
    return None


STUB_PREFIX = "badgemaxxer_stub_"
LEGACY_STUB_NAME = "badgemaxxer_stub_v2.exe"
GAME_TIME_STUB_SOURCE = r'''using System;
using System.Drawing;
using System.Windows.Forms;
static class P {
  static Icon MakeStarIcon() {
    var bmp = new Bitmap(32, 32);
    using (var g = Graphics.FromImage(bmp)) {
      g.Clear(Color.Transparent);
      g.SmoothingMode = System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
      PointF c = new PointF(16f, 16f);
      float outerR = 15f, innerR = 6f;
      PointF[] pts = new PointF[10];
      for (int i = 0; i < 10; i++) {
        double angle = Math.PI / 2 * 3 + i * Math.PI / 5;
        float r = (i % 2 == 0) ? outerR : innerR;
        pts[i] = new PointF(c.X + (float)(r * Math.Cos(angle)), c.Y + (float)(r * Math.Sin(angle)));
      }
      using (var brush = new SolidBrush(Color.Gold))
        g.FillPolygon(brush, pts);
    }
    return Icon.FromHandle(bmp.GetHicon());
  }
  [STAThread] static void Main(string[] a) {
    Application.EnableVisualStyles();
    Form f = new Form();
    f.Text = System.IO.Path.GetFileNameWithoutExtension(Application.ExecutablePath);
    f.Icon = MakeStarIcon();
    f.ClientSize = new Size(320, 90);
    f.StartPosition = FormStartPosition.CenterScreen;
    f.WindowState = FormWindowState.Minimized;
    Label l = new Label(); l.Text = "Running"; l.Dock = DockStyle.Fill;
    l.TextAlign = ContentAlignment.MiddleCenter; f.Controls.Add(l);
    Application.Run(f);
  }
}
'''
OWN_STUB_NAME = f"{STUB_PREFIX}{hashlib.sha256(GAME_TIME_STUB_SOURCE.encode('utf-8')).hexdigest()[:10]}.exe"


def _find_csc() -> str | None:
    windir = os.environ.get("SystemRoot", r"C:\Windows")
    for fw in ("Framework64", "Framework"):
        path = os.path.join(windir, "Microsoft.NET", fw, "v4.0.30319", "csc.exe")
        if os.path.exists(path):
            return path
    return None


def _drop_old_stubs(keep: Path) -> None:
    """Remove compiled stubs from older versions (including the one that used to sit next to the script)."""
    for old in list(LIB_DIR.glob(STUB_PREFIX + "*.exe")) + [WORKSPACE_DIR / LEGACY_STUB_NAME]:
        if old != keep:
            try:
                old.unlink()
            except OSError:
                pass


def ensure_own_stub() -> Path | None:
    """Compile the small star-icon window exe once into BadgeMaxxer/lib with the .NET compiler built into Windows."""
    if os.name != "nt":
        return None
    out = LIB_DIR / OWN_STUB_NAME
    if out.exists() and out.stat().st_size > 0:
        return out
    csc = _find_csc()
    if not csc:
        return None
    src = LIB_DIR / "badgemaxxer_stub.cs"
    try:
        LIB_DIR.mkdir(parents=True, exist_ok=True)
        src.write_text(GAME_TIME_STUB_SOURCE, encoding="utf-8")
        cmd = [csc, "/nologo", "/optimize+", "/target:winexe",
               "/r:System.Windows.Forms.dll", "/r:System.Drawing.dll", f"/out:{out}", str(src)]
        res = subprocess.run(
            cmd, capture_output=True, text=True, timeout=90,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if res.returncode != 0 or not out.exists():
            return None
        _drop_old_stubs(out)
        return out
    except Exception:
        return None
    finally:
        try:
            src.unlink()
        except Exception:
            pass


def _stub_candidates(show_window: bool = True) -> list[tuple[str, list[str], bool]]:
    """Return (binary to copy, args, needs_stdin_pipe) in order of preference."""
    out: list[tuple[str, list[str], bool]] = []
    if show_window:
        own = ensure_own_stub()
        if own:
            out.append((str(own), [], False))
    if os.name == "nt":
        sys32 = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32")
        for exe, args, pipe in (
            ("ping.exe", ["-t", "127.0.0.1"], False),
            ("findstr.exe", ["x"], True),
            ("sort.exe", [], True),
            ("find.exe", ["x"], True),
        ):
            path = os.path.join(sys32, exe)
            if os.path.exists(path):
                out.append((path, args, pipe))
    else:
        sleep = shutil.which("sleep")
        if sleep:
            out.append((sleep, ["2147483647"], False))
    out.append((sys.executable, ["-c", "import time; time.sleep(10**9)"], False))
    return out


class FakeGame:
    """A stand-in process copied to a path Discord's local scanner reads as the game's own executable."""

    def __init__(self, name: str, exe: str, show_window: bool = True) -> None:
        self.name = name
        self.exe = exe
        self.show_window = show_window
        self.root: Path | None = None
        self.proc: subprocess.Popen | None = None
        self.path = ""
        self.stub = ""

    def start(self) -> None:
        if not is_safe_binary_name(self.exe):
            raise RuntimeError(f"unsafe executable name {self.exe!r}")
        errors: list[str] = []
        for stub, args, pipe in _stub_candidates(self.show_window):
            self.root = Path(tempfile.mkdtemp(prefix="bm_", dir=_stub_work_base()))
            target = self.root / self.exe
            try:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(stub, target)
                if os.path.basename(stub).startswith(STUB_PREFIX):
                    with open(target, "ab") as fh:
                        fh.write(os.urandom(random.randint(256, 4096)))
                if os.name != "nt":
                    target.chmod(0o755)
                flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
                si: subprocess.STARTUPINFO | None = None
                if os.name == "nt" and not self.show_window:
                    si = subprocess.STARTUPINFO()
                    si.dwFlags = subprocess.STARTF_USESHOWWINDOW
                    si.wShowWindow = 0
                self.proc = subprocess.Popen(
                    [str(target), *args],
                    cwd=str(target.parent),
                    stdin=subprocess.PIPE if pipe else subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    creationflags=flags,
                    startupinfo=si,
                )
                time.sleep(1.0)
                if self.proc.poll() is None:
                    self.path = str(target)
                    self.stub = os.path.basename(stub)
                    return
                errors.append(f"{os.path.basename(stub)} exited with code {self.proc.returncode}")
            except Exception as exc:
                errors.append(f"{os.path.basename(stub)}: {exc}")
            self.stop()
        raise RuntimeError("; ".join(errors) or "no stand-in binary available")

    def alive(self) -> bool:
        return self.proc is not None and self.proc.poll() is None

    def stop(self) -> None:
        if self.proc is not None:
            try:
                if self.proc.stdin:
                    self.proc.stdin.close()
            except Exception:
                pass
            try:
                self.proc.terminate()
                try:
                    self.proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
                    self.proc.wait(timeout=3)
            except Exception:
                pass
            self.proc = None
        if self.root is not None:
            for _ in range(10):
                try:
                    shutil.rmtree(self.root)
                    break
                except Exception:
                    time.sleep(0.3)
            else:
                shutil.rmtree(self.root, ignore_errors=True)
            self.root = None


ACTIVE_STAND_INS: list[FakeGame] = []
ACTIVE_STAND_INS_LOCK = threading.Lock()


def _cleanup_stand_ins() -> None:
    with ACTIVE_STAND_INS_LOCK:
        items = list(ACTIVE_STAND_INS)
        ACTIVE_STAND_INS.clear()
    for item in items:
        item.stop()


atexit.register(_cleanup_stand_ins)


STUBS_DIR_LOCK: Any = None


def _lock_stubs_dir(exclusive: bool) -> bool:
    """Every running BadgeMaxxer keeps a shared lock on lib/stubs/.lock, so the exclusive one fails while another uses it.

    Windows has no flock, and a running stand-in exe cannot be deleted there anyway.
    """
    global STUBS_DIR_LOCK
    if os.name == "nt":
        return True
    import fcntl
    try:
        if STUBS_DIR_LOCK is None:
            (LIB_DIR / "stubs").mkdir(parents=True, exist_ok=True)
            STUBS_DIR_LOCK = open(LIB_DIR / "stubs" / ".lock", "a")
        fcntl.flock(STUBS_DIR_LOCK, (fcntl.LOCK_EX | fcntl.LOCK_NB) if exclusive else fcntl.LOCK_SH)
        return True
    except BlockingIOError:
        return False
    except OSError:
        return True


def _purge_stale_stubs() -> None:
    """Delete per-game stub folders left in lib/stubs by a run that was killed, not those of another running BadgeMaxxer."""
    if _lock_stubs_dir(exclusive=True):
        with ACTIVE_STAND_INS_LOCK:
            live = {str(f.root) for f in ACTIVE_STAND_INS if f.root is not None}
        for folder in (LIB_DIR / "stubs").glob("bm_*"):
            if str(folder) not in live:
                shutil.rmtree(folder, ignore_errors=True)
    _lock_stubs_dir(exclusive=False)


DISCORD_START_TIMEOUT = 120.0


def is_native_termux() -> bool:
    return (sys.platform == "android" or bool(os.environ.get("TERMUX_VERSION"))
            or "com.termux" in os.environ.get("PREFIX", ""))


def is_android() -> bool:
    """Native Termux, or a proot-distro Linux on an Android phone (Termux's data folder is mounted there)."""
    return is_native_termux() or os.path.isdir("/data/data/com.termux")


ANDROID_NO_GAME_TIME = "Game Time needs the Discord desktop app on this device, the phone app cannot see these stand-in games"
DISCORD_SETTLE_SECONDS = 8.0
DISCORD_PROCESS_NAMES = ("discord.exe", "discordptb.exe", "discordcanary.exe", "discorddevelopment.exe")
DISCORD_PGREP_PATTERN = "discord|discordptb|discordcanary|discord-ptb|discord-canary|discord ptb|discord canary"


def discord_running() -> bool:
    try:
        if os.name == "nt":
            out = subprocess.run(
                ["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, errors="ignore", timeout=20,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            ).stdout.lower()
            return any(f'"{name}"' in out for name in DISCORD_PROCESS_NAMES)
        uid = str(os.geteuid())
        if subprocess.run(["pgrep", "-u", uid, "-ix", DISCORD_PGREP_PATTERN], capture_output=True, timeout=10).returncode == 0:
            return True
        return subprocess.run(["pgrep", "-u", uid, "-f", r"discord(-ptb|-canary)?/(resources/)?app\.asar"],
                              capture_output=True, timeout=10).returncode == 0
    except Exception:
        return False


def discord_can_see_games(T: TerminalInterface) -> bool:
    """Linux: Discord only scans /proc of its own user, and Flatpak/Snap sandboxes hide the stand-ins from it."""
    if os.name == "nt" or not os.path.isdir("/proc"):
        return True
    try:
        pids = subprocess.run(["pgrep", "-ix", DISCORD_PGREP_PATTERN], capture_output=True, text=True, timeout=10).stdout.split()
    except Exception:
        return True
    kinds = set()
    for pid in pids:
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as fh:
                exe = fh.read().decode("utf-8", "ignore")
            with open(f"/proc/{pid}/cgroup", encoding="utf-8", errors="ignore") as fh:
                cgroup = fh.read()
            with open(f"/proc/{pid}/status", encoding="utf-8", errors="ignore") as fh:
                uid = next(int(line.split()[1]) for line in fh if line.startswith("Uid:"))
        except (OSError, ValueError, StopIteration):
            continue
        if exe.startswith("/app/") or "app-flatpak-" in cgroup:
            kinds.add("flatpak")
        elif uid != os.geteuid():
            kinds.add("user")
        elif exe.startswith("/snap/") or "snap.discord" in cgroup:
            kinds.add("snap")
        else:
            kinds.add("native")
    if not kinds or "native" in kinds:
        return True
    if "snap" in kinds:
        T.warning("discord", "Snap Discord only sees games after: snap connect discord:system-observe")
        return True
    if "user" in kinds:
        T.failure("discord", "Discord runs as another user, it only sees games of its own user, start BadgeMaxxer without sudo")
    else:
        T.failure("discord", "Flatpak Discord cannot see other programs, so it never detects games, use the .deb/.rpm/.tar.gz app")
    return False


OTHER_DISCORD_CLIENTS = ("Vesktop", "Equibop", "Legcord", "ArmCord", "WebCord")


def other_discord_client() -> str:
    """Name of a running third-party client (POSIX). Their game detection is not known to count for Game Time."""
    if os.name == "nt":
        return ""
    for name in OTHER_DISCORD_CLIENTS:
        try:
            if subprocess.run(["pgrep", "-if", name.lower()], capture_output=True, timeout=10).returncode == 0:
                return name
        except Exception:
            return ""
    return ""


def discord_ipc_ready() -> bool:
    """The Discord client opens its local discord-ipc pipe/socket once it has finished loading."""
    try:
        if os.name == "nt":
            try:
                if any(n.lower().startswith("discord-ipc-") for n in os.listdir("\\\\.\\pipe\\")):
                    return True
            except OSError:
                pass
            return any(os.path.exists(f"\\\\.\\pipe\\discord-ipc-{i}") for i in range(10))
        runtimes = [os.environ.get("XDG_RUNTIME_DIR"), os.environ.get("TMPDIR"), "/tmp"]
        tmpdir = os.environ.get("TMPDIR")
        if sys.platform == "darwin" and tmpdir:
            runtimes.append(os.path.dirname(tmpdir.rstrip("/")))
        found = [os.path.normpath(path) for runtime in dict.fromkeys(r for r in runtimes if r) for parts in (
            ("discord-ipc-*",), ("snap.discord", "discord-ipc-*"),
            ("app", "com.discordapp.Discord", "discord-ipc-*"), ("app", "com.discordapp.DiscordCanary", "discord-ipc-*"),
        ) for path in glob.glob(os.path.join(runtime, *parts))]
        listening = _listening_unix_sockets()
        if listening is None:
            return bool(found)
        return any(path in listening for path in found)
    except Exception:
        return False


def _listening_unix_sockets() -> set[str] | None:
    """Paths of listening unix sockets from /proc/net/unix (a crashed Discord leaves its socket file behind), None without /proc."""
    try:
        with open("/proc/net/unix", encoding="utf-8", errors="replace") as fh:
            rows = fh.read().splitlines()[1:]
    except OSError:
        return None
    paths = set()
    for row in rows:
        cols = row.split(None, 7)
        if len(cols) == 8 and int(cols[3], 16) & 0x10000:
            paths.add(os.path.normpath(cols[7]))
    return paths


DISCORD_VARIANTS = (
    ("discord", "Discord", ("discord", "Discord")),
    ("discordptb", "Discord PTB", ("discord-ptb", "DiscordPTB")),
    ("discordcanary", "Discord Canary", ("discord-canary", "DiscordCanary")),
)


def _discord_variants_by_last_use() -> list[tuple[str, str, tuple[str, ...]]]:
    """Stable, PTB and Canary, the one started last first (each start and exit changes its profile folder's SingletonLock)."""
    if sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")

    def last_use(variant: tuple[str, str, tuple[str, ...]]) -> float:
        try:
            return (base / variant[0]).stat().st_mtime
        except OSError:
            return 0.0

    return sorted(DISCORD_VARIANTS, key=last_use, reverse=True)


def launch_discord(use_link: bool = True) -> bool:
    """Start the installed Discord app. Windows uses its Update.exe launcher, then the discord:// link."""
    quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    try:
        if os.name == "nt":
            local = os.environ.get("LOCALAPPDATA")
            detached = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            if local:
                for folder, exe in (("Discord", "Discord.exe"), ("DiscordPTB", "DiscordPTB.exe"),
                                    ("DiscordCanary", "DiscordCanary.exe")):
                    updater = Path(local) / folder / "Update.exe"
                    if updater.exists():
                        subprocess.Popen([str(updater), "--processStart", exe], creationflags=detached, close_fds=True, **quiet)
                        return True
            os.startfile("discord://")
            return True
        variants = _discord_variants_by_last_use()
        if sys.platform == "darwin" and shutil.which("open"):
            for _, app, _ in variants:
                if subprocess.run(["open", "-a", app], timeout=20, **quiet).returncode == 0:
                    return True
        for _, _, names in variants:
            for name in names:
                path = shutil.which(name)
                if path:
                    subprocess.Popen([path], start_new_session=True, **quiet)
                    return True
        opener = shutil.which("xdg-open")
        if opener and use_link:
            subprocess.Popen([opener, "discord://"], start_new_session=True, **quiet)
            return True
    except Exception:
        pass
    return False


def ensure_discord_ready(T: TerminalInterface) -> bool:
    """Make sure the Discord app is open before the stand-in games start. If it is closed, start it and wait."""
    if is_android():
        T.failure("discord", ANDROID_NO_GAME_TIME)
        return False
    if discord_running():
        if not discord_can_see_games(T):
            return False
        T.success("discord", "app is open")
        return True
    if os.name != "nt" and os.geteuid() == 0:
        T.failure("discord", "BadgeMaxxer runs as root (sudo), Discord only sees games of its own user, start it without sudo")
        return False
    other = other_discord_client()
    if other:
        T.warning("discord", f"{other} is open, but Game Time is only known to count with the official Discord app")
    T.warning("discord", "app is not open, starting it")
    if not launch_discord(use_link=not other):
        if other:
            T.warning("discord", "the official Discord app (Stable, PTB or Canary) was not found, get it from discord.com/download")
        T.warning("discord", "could not find the app to start, open Discord yourself, waiting for it")
    start = time.time()
    try:
        while not discord_running():
            if time.time() - start > DISCORD_START_TIMEOUT:
                T.failure("discord", f"Discord did not start within {DISCORD_START_TIMEOUT:g}s")
                other = other_discord_client()
                if other:
                    T.warning("discord", f"{other} is open, but Game Time is only known to count with the official Discord app")
                return False
            time.sleep(1.0)
        if not discord_can_see_games(T):
            return False
        T.log("Discord started, waiting for it to finish loading")
        last = time.time()
        while not discord_ipc_ready():
            waited = time.time() - start
            if waited > DISCORD_START_TIMEOUT:
                T.warning("discord", "it never reported ready, continuing anyway")
                break
            if time.time() - last >= 10:
                T.log(f"{T.COLOR_MUTED}still loading... {waited:.0f}s{T.COLOR_RESET}")
                last = time.time()
            time.sleep(1.0)
        time.sleep(DISCORD_SETTLE_SECONDS)
    except KeyboardInterrupt:
        T.warning("discord", "cancelled")
        return False
    T.success("discord", "app is ready")
    return True


def folder_variant(title: DetectableTitle) -> str | None:
    """Path ending of the form 'Game Folder/exe', used by Discord for folder-name matching."""
    folder = "".join(c for c in title.display_name if c not in '<>:"/\\|?*').strip().rstrip(".")
    base = title.binary_name.split("/")[-1]
    if not folder or not base:
        return None
    cand = f"{folder}/{base}"
    return cand if cand.lower() != title.binary_name.lower() else None


class TelemetryEventFabricator:
    def __init__(self, state: AccountSessionState, context: RuntimeClientContext) -> None:
        self.state = state
        self.context = context
        self._sequence_index = 0

    def _increment_sequence(self) -> int:
        self._sequence_index += 1
        return self._sequence_index

    def construct_launch_payload(self, title: DetectableTitle) -> dict:
        timestamp_now = int(time.time() * 1000)
        attributes = {
            "client_track_timestamp": timestamp_now,
            "client_heartbeat_session_id": self.context.heartbeat_session_id,
            "event_sequence_number": self._increment_sequence(),
            "game": title.display_name,
            "game_id": title.title_id,
            "verified": True,
            "elevated": False,
            "is_launcher": False,
            "game_platform": "desktop",
            "detection_method": "verified_game",
            "is_overlay_enabled": False,
            "is_overlay_game_enabled": True,
            "is_overlay_game_source": "OOP_DEFAULT_DATABASE",
            "fullscreen_type": "UNKNOWN",
            "hardware_display_count": 1,
            "overlay_method": "Disabled",
            "activity_status_enabled": True,
            "activity_status_shared_guilds": [],
            "current_user_status": "online",
            "game_detection_enabled": True,
            "executable_path": title.binary_name,
            "voice_channel_id": None,
            "voice_channel_type": None,
            "voice_channel_bitrate": None,
            "voice_channel_guild_id": None,
            "hidden_by_distributor": False,
            "game_metadata": None,
            "executable_fingerprint": self.state.fingerprint,
            "client_performance_cpu": None,
            "client_performance_memory": None,
            "cpu_core_count": None,
            "accessibility_features": 0,
            "rendered_locale": CLIENT_LOCALE,
            "launch_signature": self.context.launch_signature_id,
            "client_rtc_state": None,
            "client_app_state": "focused",
            "client_send_timestamp": timestamp_now,
        }
        if not self.state.fingerprint:
            attributes.pop("executable_fingerprint", None)
        return {"type": "launch_game", "properties": attributes}

    def construct_heartbeat_payload(
        self,
        title: DetectableTitle,
        duration_ms: int,
        session_token: str,
        is_initial: bool,
        is_final: bool,
        event_time_ms: int | None = None
    ) -> dict:
        tracked_time = int(time.time() * 1000) if event_time_ms is None else event_time_ms
        return {
            "type": "running_game_heartbeat",
            "properties": {
                "client_track_timestamp": tracked_time,
                "client_heartbeat_session_id": self.context.heartbeat_session_id,
                "event_sequence_number": self._increment_sequence(),
                "game_id": title.title_id,
                "game_name": title.display_name,
                "game_metadata": None,
                "game_executable": title.binary_name,
                "game_detection_enabled": True,
                "initial_heartbeat": is_initial,
                "final_heartbeat": is_final,
                "game_session_id": session_token,
                "duration_tracked_ms": duration_ms,
                "rtc_connection_id": None,
                "media_session_id": None,
                "launch_signature": self.context.launch_signature_id,
                "client_app_state": "focused",
                "client_send_timestamp": tracked_time,
            },
        }

    def assemble_complete_session(self, title: DetectableTitle, duration_ms: int) -> list[dict]:
        session_id = str(uuid.uuid4())
        current_time = int(time.time() * 1000)
        origin_time = current_time - duration_ms
        if origin_time < 0:
            origin_time = current_time

        return [
            self.construct_heartbeat_payload(title, 0, session_id, is_initial=True, is_final=False, event_time_ms=origin_time),
            self.construct_launch_payload(title),
            self.construct_heartbeat_payload(title, duration_ms, session_id, is_initial=False, is_final=True, event_time_ms=current_time),
        ]

    def post_telemetry_batch(self, events: Sequence[dict]) -> int:
        envelope = {"token": self.state.analytics_token, "events": list(events)}
        encoded_body = json.dumps(envelope).encode("utf-8")
        network_headers = {
            "accept": "*/*",
            "accept-language": CLIENT_LOCALE,
            "authorization": self.state.token,
            "content-type": "application/json",
            "cookie": self.state.cookie,
            "origin": "https://discord.com",
            "referer": "https://discord.com/channels/@me",
            "user-agent": USER_AGENT_IDENTIFIER,
            "x-debug-options": "bugReporterEnabled",
            "x-discord-locale": CLIENT_LOCALE,
            "x-discord-timezone": CLIENT_TIMEZONE,
            "x-super-properties": self.context.encoded_properties,
        }

        request_handle = urllib.request.Request(TELEMETRY_INGEST_URL, data=encoded_body, method="POST", headers=network_headers)
        for attempt in range(3):
            last = attempt == 2
            try:
                with urllib.request.urlopen(request_handle, timeout=15) as response:
                    return response.status
            except urllib.error.HTTPError as error:
                if error.code == 429 and not last:
                    try:
                        wait = float(error.headers.get("Retry-After") or json.loads(error.read() or b"{}").get("retry_after") or 5)
                    except (ValueError, AttributeError, TypeError):
                        wait = 5.0
                    time.sleep(min(max(wait, 1.0), 60.0))
                    continue
                if error.code >= 500 and not last:
                    time.sleep(2.0 * (attempt + 1))
                    continue
                return error.code
            except Exception:
                if not last:
                    time.sleep(2.0 * (attempt + 1))
                    continue
                return 0
        return 0


def segment_collection(items: Sequence[DetectableTitle], chunk_size: int) -> Iterator[Sequence[DetectableTitle]]:
    for idx in range(0, len(items), chunk_size):
        yield items[idx:idx + chunk_size]


class IngestionPipeline:
    def __init__(self, fabricator: TelemetryEventFabricator, terminal: TerminalInterface) -> None:
        self.fabricator = fabricator
        self.terminal = terminal
        self.accepted_ids: list[str] = []

    def execute_stream(self, titles: Sequence[DetectableTitle], session_builder) -> int:
        total_records = len(titles)
        processed_successfully = 0

        for batch_index, partition in enumerate(segment_collection(titles, DISPATCH_BATCH_LIMIT), start=1):
            accumulated_events = []
            for target in partition:
                accumulated_events.extend(session_builder(target))

            http_status = self.fabricator.post_telemetry_batch(accumulated_events)
            if http_status == 204:
                processed_successfully += len(partition)
                self.accepted_ids.extend(target.title_id for target in partition)
                self.terminal.dispatched(f"batch {batch_index}", f"{processed_successfully}/{total_records} titles accepted")
            elif http_status in (401, 403):
                self.terminal.failure(
                    f"batch {batch_index}",
                    f"[{http_status}] Authentication failed. Use '{CREDENTIALS_MENU}' in the menu to update your token/cookie."
                )
                return processed_successfully
            else:
                reason = "network error" if http_status == 0 else f"HTTP {http_status}"
                self.terminal.warning(f"batch {batch_index}", f"{reason}, batch skipped")

            time.sleep(NETWORK_COOLDOWN_SEC)

        return processed_successfully


STREAM_TIERS = [
    (1, "Newcomer", 1),
    (2, "Fledgling", 5),
    (3, "Breakout", 20),
    (4, "Standout", 75),
    (5, "Trendsetter", 150),
    (6, "Headliner", 300),
    (7, "Star", 500),
    (8, "Sensation", 1000),
    (9, "Visionary", 2000),
    (10, "Phenomenon", 5000),
]
STREAM_MODES = (
    ("Stream for a set time", "Stream for a set time, or until you stop it"),
    ("1 hour on, 15 min break, repeat", "1 hour on, 15 min break, repeat"),
    ("2 hours on, 15 min break, repeat", "2 hours on, 15 min break, repeat"),
    ("10 hours on, 30 min break, repeat", "10 hours on, 30 min break, repeat"),
    ("Own rhythm", "Own rhythm (you pick the hours and the break)"),
)
GUILD_PAGES_MAX = 25
STREAM_BREAK_MAX = 525_600
STREAM_CAP_HOURS = 10


def voice_channel_ref(raw: str) -> str:
    """The channel id in a pasted id or discord.com/channels/<server>/<channel> link, read like the streamer reads it."""
    link = re.search(r"channels/(?:[0-9]+|@me)/([0-9]{17,21})", raw)
    if link:
        return link.group(1)
    ids = re.findall(r"[0-9]{17,21}", raw)
    return ids[-1] if ids else ""


class Console:
    RED = "\x1b[91m"
    GREEN = "\x1b[92m"
    YELLOW = "\x1b[93m"
    WHITE = "\x1b[97m"
    GREY = "\x1b[90m"
    RESET = "\x1b[0m"

    def __init__(self) -> None:
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
        if sys.platform == "win32":
            self._enable_ansi()

    @staticmethod
    def _enable_ansi() -> None:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.GetStdHandle(-11)
        mode = ctypes.c_uint32()
        if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
            kernel32.SetConsoleMode(handle, mode.value | 0x0004)

    def _stamp(self) -> str:
        return f"{self.GREY}{time.strftime('%H:%M:%S')}{self.RESET}"

    def _line(self, glyph: str, target: str, detail: str, color: str) -> None:
        print(f"  {self._stamp()} {glyph} {self.WHITE}{target}{self.RESET} {self.GREY}·{self.RESET} {color}{detail}{self.RESET}")

    def ok(self, target: str, detail: str) -> None:
        self._line(f"{self.GREEN}✓{self.RESET}", target, detail, self.GREEN)

    def warn(self, target: str, detail: str) -> None:
        self._line(f"{self.YELLOW}!{self.RESET}", target, detail, self.YELLOW)

    def err(self, target: str, detail: str) -> None:
        self._line(f"{self.RED}✗{self.RESET}", target, detail, self.RED)

    def info(self, detail: str) -> None:
        print(f"  {self._stamp()} {self.GREY}·{self.RESET} {self.WHITE}{detail}{self.RESET}")


STAR_REPO = "ItzMeShadow999/BadgeMaxxer"
FOLLOW_USER = "ItzMeShadow999"


GITHUB_CLIENT_ID = "Ov23liu4TVIYMEPe5ArO"
STAR_ERROR = ""


def _github_request(url: str, data: dict | None = None, token: str = "",
                    accept: str = "application/vnd.github+json") -> tuple[int, Any]:
    global STAR_ERROR
    STAR_ERROR = ""
    headers = {"user-agent": "BadgeMaxxer", "accept": accept}
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
        headers["content-type"] = "application/x-www-form-urlencoded"
    if token:
        headers["authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status, raw = resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        status = exc.code
        try:
            raw = exc.read().decode("utf-8", "replace")
        except Exception:
            raw = ""
        STAR_ERROR = f"GitHub rate limit hit (HTTP {status}), try again in a while" if status in (403, 429) else f"HTTP {status}"
    except Exception as exc:
        if isinstance(getattr(exc, "reason", exc), ssl.SSLCertVerificationError) or "CERTIFICATE_VERIFY_FAILED" in str(exc):
            STAR_ERROR = ("GitHub's certificate could not be verified. Open https://github.com once in your browser, "
                          "turn off HTTPS scanning in your antivirus or disconnect a VPN, then try again")
        else:
            STAR_ERROR = f"{type(exc).__name__}: {exc}"
        return 0, {}
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, {}


def can_open_browser() -> bool:
    if os.name != "nt" and sys.platform != "darwin" and not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        return False
    try:
        browser = webbrowser.get()
    except webbrowser.Error:
        return False
    return (bool(os.environ.get("BROWSER")) or isinstance(browser, webbrowser.BackgroundBrowser)
            or not isinstance(browser, webbrowser.GenericBrowser))


def github_device_login(T: "TerminalInterface") -> str:
    st, d = _github_request("https://github.com/login/device/code", data={"client_id": GITHUB_CLIENT_ID, "scope": ""}, accept="application/json")
    if st != 200 or not isinstance(d, dict) or "device_code" not in d:
        reason = (d.get("error_description") if isinstance(d, dict) else "") or STAR_ERROR or st
        T.failure("github", f"could not start GitHub login ({reason})")
        return ""
    url = d.get("verification_uri", "https://github.com/login/device")
    T.log(f"Open {T.COLOR_PRIMARY}{url}{T.COLOR_TEXT} and enter the code {T.COLOR_PRIMARY}{d['user_code']}{T.COLOR_TEXT}")
    copied = copy_to_clipboard(str(d["user_code"]))
    opened = False
    if can_open_browser():
        try:
            opened = webbrowser.open(url)
        except Exception:
            pass
    if opened and copied:
        T.log("The page is opening in your browser and the code is in your clipboard, paste it there.")
    elif opened:
        T.log("The page is opening in your browser.")
    elif copied:
        T.log("The code is in your clipboard, paste it on the GitHub page.")
    T.log("waiting for you to approve in the browser...")
    interval = int(d.get("interval", 5))
    deadline = time.time() + int(d.get("expires_in", 900))
    while time.time() < deadline:
        time.sleep(interval)
        st, r = _github_request(
            "https://github.com/login/oauth/access_token",
            data={"client_id": GITHUB_CLIENT_ID, "device_code": d["device_code"],
                  "grant_type": "urn:ietf:params:oauth:grant-type:device_code"},
            accept="application/json",
        )
        if st == 429:
            interval += 5
            continue
        if st == 0 or st >= 500:
            continue
        if isinstance(r, dict) and r.get("access_token"):
            return str(r["access_token"])
        err = r.get("error") if isinstance(r, dict) else None
        if err == "authorization_pending":
            continue
        if err == "slow_down":
            interval = int(r.get("interval", interval + 5))
            continue
        if err == "access_denied":
            T.failure("github", "login was cancelled")
            return ""
        if err == "expired_token":
            break
        T.failure("github", f"login failed ({err or st})")
        return ""
    T.failure("github", "login timed out, run BadgeMaxxer again")
    return ""


def check_star(token: str) -> tuple[bool | None, int]:
    st, _ = _github_request(f"https://api.github.com/user/starred/{STAR_REPO}", token=token)
    if st == 204:
        return True, st
    if st == 404:
        return False, st
    return None, st


def check_follow(token: str) -> tuple[bool | None, str, int]:
    st, me = _github_request("https://api.github.com/user", token=token)
    login = me.get("login", "") if isinstance(me, dict) else ""
    if st != 200 or not login:
        return None, "", st
    if login.lower() == FOLLOW_USER.lower():
        return True, login, 204
    st, _ = _github_request(f"https://api.github.com/users/{login}/following/{FOLLOW_USER}", token=token)
    if st == 204:
        return True, login, st
    if st == 404:
        return False, login, st
    return None, login, st


DISCORD_RPC_APP_ID = os.environ.get("BADGEMAXXER_RPC_APP_ID", "1577634841107767296")


HYPESQUAD_ICON_URL = ("https://media3.giphy.com/media/v1.Y2lkPTc5MGI3NjExdHN5cTZoaW82MnJjYjZtY2pvMzVndDF0eHY0cXg1M2oyd3YxZDJ4YyZl"
                      "cD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9cw/gbB06yJAj52yVTMXqG/giphy.gif")


STREAMING_PRESENCE = ("Leveling Streaming Badge", "https://i.postimg.cc/wRJstg1b/monitor.png", "Streaming")


class DiscordPresence:
    """Rich Presence over the desktop app's local IPC. Silent no-op without an app ID or a running desktop Discord."""

    def __init__(self, app_id: str) -> None:
        self.app_id, self.conn, self.start = app_id, None, int(time.time())
        atexit.register(self.close)

    @staticmethod
    def _frame(op: int, payload: dict) -> bytes:
        data = json.dumps(payload).encode("utf-8")
        return struct.pack("<II", op, len(data)) + data

    def _activity(self, activity: dict | None) -> bytes:
        return self._frame(1, {"cmd": "SET_ACTIVITY", "nonce": str(uuid.uuid4()),
                               "args": {"pid": os.getpid(), "activity": activity}})

    def _connect(self) -> bool:
        if os.name == "nt":
            paths = [rf"\\.\pipe\discord-ipc-{i}" for i in range(10)]
        else:
            roots = [os.environ.get("XDG_RUNTIME_DIR"), os.environ.get("TMPDIR"), "/tmp"]
            paths = [p for r in dict.fromkeys(x for x in roots if x)
                     for sub in ("", "snap.discord", "app/com.discordapp.Discord")
                     for p in sorted(glob.glob(os.path.join(r, sub, "discord-ipc-*")))]
        for path in paths:
            try:
                if os.name == "nt":
                    conn = open(path, "r+b", buffering=0)
                else:
                    sock = socket.socket(socket.AF_UNIX)
                    sock.settimeout(3)
                    sock.connect(path)
                    conn = sock.makefile("rwb", buffering=0)
                    sock.close()
                conn.write(self._frame(0, {"v": 1, "client_id": self.app_id}))
                op, size = struct.unpack("<II", conn.read(8))
                if op != 1 or json.loads(conn.read(size)).get("evt") != "READY":
                    conn.close()
                    continue
                self.conn = conn
                return True
            except (OSError, struct.error, ValueError):
                continue
        return False

    def set(self, details: str, small_image: str = "", small_text: str = "") -> None:
        if not self.app_id:
            return
        activity = {"details": details, "state": "BadgeMaxxer", "timestamps": {"start": self.start},
                    "buttons": [{"label": "Download", "url": "https://github.com/ItzMeShadow999/BadgeMaxxer"},
                                {"label": "Join Server", "url": "https://discord.gg/6mvHyxbPvk"}]}
        if small_image:
            activity["assets"] = {"small_image": small_image, "small_text": small_text}
        for _ in range(2):
            try:
                if self.conn is None and not self._connect():
                    return
                self.conn.write(self._activity(activity))
                return
            except OSError:
                self.close()

    def close(self) -> None:
        conn, self.conn = self.conn, None
        if conn:
            for step in (lambda: conn.write(self._activity(None)), conn.close):
                try:
                    step()
                except OSError:
                    pass


class ApplicationController:
    def __init__(self) -> None:
        self.terminal = TerminalInterface()
        self.stream_console = Console()
        self.state = AccountSessionState.restore()
        self.runtime_context: RuntimeClientContext | None = None
        self.fabricator: TelemetryEventFabricator | None = None
        self.catalog: list[DetectableTitle] = []

    def _star_gate(self, quiet: bool = False) -> bool:
        T = self.terminal
        token = self.state.github_token
        for _ in range(2):
            if not token:
                if quiet:
                    T.failure("star", "GitHub login is no longer valid.")
                    return False
                T.log(f"BadgeMaxxer needs you to log in with GitHub and star https://github.com/{STAR_REPO}")
                token = github_device_login(T)
                if not token:
                    return False
                self.state.github_token = token
                self.state.persist()
            elif not quiet:
                T.log("checking your star...")
            starred, st = check_star(token)
            if st != 401:
                break
            self.state.github_token = ""
            self.state.persist()
            token = ""
        else:
            T.failure("star", "GitHub rejected the login, run BadgeMaxxer again.")
            return False
        if starred is None:
            T.failure("star", f"could not verify your star ({STAR_ERROR or st}). BadgeMaxxer needs this check to run.")
            return False
        if not starred:
            T.failure("star", f"you have not starred {STAR_REPO}. Star it, then run BadgeMaxxer again.")
            return False
        followed, login, fst = check_follow(token)
        if followed is None:
            T.failure("follow", f"could not verify your follow ({STAR_ERROR or fst}). BadgeMaxxer needs this check to run.")
            return False
        if not followed:
            T.failure("follow", f"you are not following {FOLLOW_USER}. Follow https://github.com/{FOLLOW_USER}, then run BadgeMaxxer again.")
            return False
        if login and login != self.state.github_user:
            self.state.github_user = login
            self.state.persist()
        if not quiet:
            T.success("star", "verified, thanks for the star")
            T.success("follow", f"verified, thanks for following {FOLLOW_USER}")
        return True

    def start(self) -> None:
        fit_terminal_zoom()
        self.terminal.display_header()
        time.sleep(0.3)

        if not self._star_gate():
            self.terminal.failure("star", "Star the repo and follow ItzMeShadow999 to use BadgeMaxxer.")
            self._pause("exit")
            return

        if not self.state.token:
            self._prompt_account_token()
        else:
            self.terminal.success("auth", "User token loaded from state")

        if not self.state.token:
            self.terminal.failure("token", "Account token is required.")
            self._pause("exit")
            return

        if not self.state.cookie:
            self._choose_cookie()
        else:
            self.terminal.success("auth", "Clearance cookie loaded from state")

        if not self.state.cookie:
            self.terminal.failure("cookie", "cf_clearance cookie is required.")
            self._pause("exit")
            return

        self.terminal.log("loading detectable games catalog...")
        self.catalog = load_game_catalog()
        if not self.catalog:
            self.terminal.failure("catalog", "Unable to retrieve detectable games catalog.")
            self._pause("exit")
            return
        self.terminal.success("catalog", f"{len(self.catalog)} verified titles loaded")

        if not self.state.fingerprint and os.name == "nt":
            self.terminal.warning("fingerprint", "Executable fingerprint not set (optional for hours, recommended for variety).")

        self.terminal.log("synchronizing analytics credentials...")
        self._renew_session()
        try:
            self._synchronize_or_ask_token()
        except Exception as exc:
            self.terminal.failure("auth", str(exc))
            self.terminal.warning("auth", f"Opening the menu anyway, use '{CREDENTIALS_MENU}' to fix your token or cookie.")
            self._pause("continue")
        else:
            self.terminal.success("auth", "Ingestion pipeline initialized")
            join_support_server(self.state, self.runtime_context.encoded_properties, self.terminal)

        time.sleep(0.5)
        self.render_main_menu()

    def _renew_session(self) -> None:
        self.runtime_context = RuntimeClientContext.initialize()
        self.fabricator = TelemetryEventFabricator(self.state, self.runtime_context)

    def _prompt_account_token(self) -> None:
        T = self.terminal
        T.log("Fetch the token with the Discord console snippet?")
        T.log(TOKEN_SNIPPET)
        print_cookie_help(T, TOKEN_HELP)
        if arrow_menu("Use snippet", ["Yes", "No (enter manually)"]) == 0:
            T.log("Copied to clipboard." if copy_to_clipboard(TOKEN_SNIPPET) else "Copy the snippet above manually.")
            T.log("Open Discord (web or desktop), press Ctrl+Shift+I, open Console, paste, press Enter.")
            T.log("A browser may refuse the paste until you type: allow pasting. On Linux the desktop app has no console, use the browser.")
            T.log("The snippet copies your token to the clipboard itself. Come back here and paste it below.")
        else:
            T.log("Paste your Discord account authorization token:")
        val = ""
        for _ in range(3):
            raw = secret_store.masked_input(f"  {T.COLOR_MUTED}token:{T.COLOR_RESET} ")
            if not raw.strip():
                break
            val, problem = clean_token(raw)
            if val:
                break
            T.failure("token", problem)
        if val:
            if val != self.state.token:
                self.state.fetched_at = 0
            self.state.token = val
            self.state.persist()
            self.terminal.success("token", "Saved to local state")

    def _choose_cookie(self, choice: int = -1) -> None:
        T = self.terminal
        if choice < 0:
            choice = arrow_menu("Cookie", ["Auto fetch cookies", "Paste your cookie"])
        if choice == 0:
            T.log("fetching base cookies from discord.com...")
            base = fetch_base_cookies()
            if base:
                self.state.cookie = base
                self.state.persist()
                T.success("cookie", "Base cookies fetched and saved (no cf_clearance)")
                T.log("If requests get blocked (403), choose 'Paste your cookie' and use the cookie from the @me request.")
            else:
                T.failure("cookie", "Could not fetch cookies, choose 'Paste your cookie' instead.")
        elif choice == 1:
            self._prompt_clearance_cookie()

    def _prompt_clearance_cookie(self) -> None:
        print_cookie_help(self.terminal)
        self.terminal.log("Paste your cf_clearance cookie header value:")
        val = extract_cookie_header(read_pasted_line(f"  {self.terminal.COLOR_MUTED}cookie:{self.terminal.COLOR_RESET} "))
        if val:
            self.state.cookie = val
            self.state.persist()
            self.terminal.success("cookie", "Saved to local state")
        else:
            self.terminal.failure("cookie", "No cookie found in the paste, nothing was saved.")

    def _reconfigure_credentials(self) -> None:
        T = self.terminal
        old_id = extract_account_snowflake(self.state.token)
        if arrow_menu("Token", ["Keep current token", "Enter a new token"]) == 1:
            self._prompt_account_token()
            if self.state.fingerprint and extract_account_snowflake(self.state.token) != old_id:
                T.warning("fingerprint", "This token is another account, run 'Configure Executable Fingerprint' again.")
        sel = arrow_menu("Cookie", ["Keep current cookie", "Auto fetch cookies", "Paste your cookie"])
        if sel in (1, 2):
            self._choose_cookie(sel - 1)

        T.log("Refreshing analytics token from Discord...")
        try:
            self.state.fetched_at = 0
            self._synchronize_or_ask_token()
        except Exception as exc:
            T.failure("auth", str(exc))
            self._pause()
            return
        self._renew_session()
        self.state.persist()
        T.success("auth", "Credentials refreshed successfully")
        time.sleep(1)

    def _synchronize_or_ask_token(self) -> None:
        for attempt in range(3):
            try:
                synchronize_credentials(self.state, self.runtime_context.encoded_properties)
                return
            except TokenRejected as exc:
                if attempt == 2:
                    raise
                self.terminal.failure("auth", str(exc))
                if arrow_menu("Token rejected", ["Enter a new token now", "Skip"]) != 0:
                    raise TokenRejected("The account token was not changed.") from exc
                old = self.state.token
                self._prompt_account_token()
                if self.state.token == old:
                    raise TokenRejected("The account token was not changed.") from exc

    def _ensure_runtime_readiness(self) -> bool:
        if not self.state.cookie:
            self.terminal.failure("cookie", f"Missing cookie. Use '{CREDENTIALS_MENU}' in the menu to configure.")
            return False
        if self.state.requires_refresh:
            try:
                self._synchronize_or_ask_token()
            except Exception as exc:
                self.terminal.failure("auth", str(exc))
                return False
            self._renew_session()
        return bool(self.state.analytics_token)

    def _pause(self, action: str = "return to menu") -> None:
        T = self.terminal
        T.separator()
        input(f"  {T.COLOR_PRIMARY}›{T.COLOR_RESET} Press enter to {action}")

    def _ask_hours(self, label: str, default: float, allow_zero: bool = False) -> float | None:
        T = self.terminal
        raw = input(f"  {T.COLOR_MUTED}{label} [{default:g}]:{T.COLOR_RESET} ").strip()
        if not raw:
            return default
        try:
            value = float(raw)
        except ValueError:
            T.failure("input", f"Invalid hours specified: {raw}")
            return None
        if not math.isfinite(value) or value < 0 or (value == 0 and not allow_zero):
            T.failure("input", "Hours must be greater than 0.")
            return None
        return value

    def _ask_number(self, label: str, current: float, low: float, high: float = math.inf, whole: bool = True) -> float:
        """Asks until the answer is in range, blank keeps the current value."""
        T = self.terminal
        rule = f"{low:g} to {high:g}" if math.isfinite(high) else f"{low:g} or more"
        shown = f"{current:d}" if whole else f"{current:g}"
        while True:
            raw = input(f"  {T.COLOR_MUTED}{label}, {rule} [{shown}]:{T.COLOR_RESET} ").strip()
            if not raw:
                return current
            try:
                if not re.fullmatch(r"[0-9]+\.?[0-9]*|\.[0-9]+", raw):
                    raise ValueError(raw)
                value = int(raw) if whole else float(raw)
            except ValueError:
                value = math.nan
            if low <= value <= high:
                return value
            T.failure("input", f"Enter a {'whole ' if whole else ''}number, {rule}.")

    def _pick_number(self, title: str, presets: list, fmt, default, ask_custom):
        options = [fmt(v) for v in presets] + ["Custom...", "Back to Main menu"]
        idx = arrow_menu(title, options, start=presets.index(default) if default in presets else 0)
        if idx is None or idx == len(presets) + 1:
            return BACK_TO_MENU
        if idx == len(presets):
            return ask_custom()
        return presets[idx]

    def _ask_claim_params(self, label: str, default_games: int | None, default_hours: float):
        T = self.terminal
        total = len(self.catalog)
        T.log(f"{T.COLOR_PRIMARY}{label}{T.COLOR_RESET}")

        def custom_games() -> int | None:
            raw = input(f"  {T.COLOR_MUTED}Games count (1-{total}):{T.COLOR_RESET} ").strip()
            if not raw.isdecimal() or int(raw) < 1:
                T.failure("input", "Game count must be a whole number of at least 1.")
                return None
            return min(int(raw), total)

        game_presets = sorted({v for v in (1, 3, 5, 10, 25, 50, 100) if v < total} | {total})
        count = self._pick_number(
            "How many games?", game_presets,
            lambda v: f"All ({v})" if v == total else f"{v} game{'s' if v != 1 else ''}",
            min(default_games or total, total), custom_games,
        )
        if count == BACK_TO_MENU or count is None:
            return count
        hour_presets = [v for v in (0.5, 1.0, 2.0, 5.0, 10.0, 24.0, 50.0, 100.0) if v <= MAX_GAME_HOURS]

        def custom_hours() -> float | None:
            value = self._ask_hours(f"Hours per game (max {MAX_GAME_HOURS:g})", min(default_hours, MAX_GAME_HOURS))
            if value is not None and value > MAX_GAME_HOURS:
                T.failure("input", f"Hours per game is capped at {MAX_GAME_HOURS:g}.")
                return None
            return value

        hours = self._pick_number(
            "Hours per game?", hour_presets, lambda v: f"{v:g}h per game", min(default_hours, MAX_GAME_HOURS),
            custom_hours,
        )
        if hours == BACK_TO_MENU or hours is None:
            return hours
        return count, hours

    def _run_claim(self, count: int, hours: float) -> int:
        T = self.terminal
        if hours > MAX_GAME_HOURS:
            T.warning("cap", f"{hours:g}h per game exceeds the {MAX_GAME_HOURS:g}h limit, using {MAX_GAME_HOURS:g}h.")
            hours = MAX_GAME_HOURS
        selected_titles = self._filter_title_selection(count)
        if not selected_titles:
            T.failure("catalog", "No titles selected.")
            return 0

        duration_ms = int(hours * 3600 * 1000)
        total_aggregate = len(selected_titles) * hours
        print()
        T.log(f"Submitting {T.COLOR_PRIMARY}{hours:g}h{T.COLOR_TEXT} across {T.COLOR_PRIMARY}{len(selected_titles)}{T.COLOR_TEXT} titles ({total_aggregate:,.1f}h total)")
        T.separator()

        engine = IngestionPipeline(self.fabricator, self.terminal)
        accepted = engine.execute_stream(
            selected_titles,
            lambda title: self.fabricator.assemble_complete_session(title, duration_ms)
        )

        picked = {title.title_id for title in selected_titles}
        accepted_ids = set(engine.accepted_ids)
        self.state.used_games = [gid for gid in self.state.used_games if gid not in picked or gid in accepted_ids]

        print()
        T.success("completed", f"{accepted}/{len(selected_titles)} titles processed ({accepted * hours:,.1f}h total)")
        self.state.total_games_claimed += accepted
        self.state.total_hours_claimed += accepted * hours
        self.state.persist()

        T.log(f"{T.COLOR_MUTED}note: discord badge progression updates every 24-48h on analytics sync.{T.COLOR_RESET}")
        return accepted

    def trigger_playtime_ingestion(self, default_games: int | None = None, default_hours: float = 1.0, label: str = "Game Time") -> None:
        if not self._star_gate(quiet=True):
            self.terminal.failure("star", f"Star/follow check failed, {label} stopped.")
            self._pause()
            return
        if not self._ensure_runtime_readiness():
            self._pause()
            return
        self.terminal.display_header()
        params = self._ask_claim_params(label, default_games, default_hours)
        if params == BACK_TO_MENU:
            return
        if params:
            self._run_claim(*params)
        self._pause()

    def _select_games_for_time(self) -> list[DetectableTitle] | None:
        T = self.terminal
        chosen: list[DetectableTitle] = []
        chosen_ids: set[str] = set()
        term = ""
        while True:
            pool = [g for g in self.catalog if g.title_id not in chosen_ids]
            if term:
                needle = term.lower()
                pool = [g for g in pool if needle in g.display_name.lower()]
            pool = pool[: max(1, menu_capacity() - 3)]

            options = [g.display_name for g in pool]
            search_idx = len(options)
            options.append(f"Search by name... (last: {term})" if term else "Search by name...")
            done_idx = None
            if chosen:
                done_idx = len(options)
                options.append(f"Done ({len(chosen)} selected)")
            back_idx = len(options)
            options.append("Back to Main menu")

            heading = "Pick games for Game Time"
            if chosen:
                heading += f" · {len(chosen)} picked"
            idx = arrow_menu(heading, options)
            if idx is None or idx == back_idx:
                return None
            if done_idx is not None and idx == done_idx:
                return chosen
            if idx == search_idx:
                term = input(f"  {T.COLOR_MUTED}search:{T.COLOR_RESET} ").strip()
                continue
            pick = pool[idx]
            chosen.append(pick)
            chosen_ids.add(pick.title_id)
            T.success("added", pick.display_name)
            term = ""

    def _pick_game_time_level(self, label: str = "What level?") -> float | None:
        T = self.terminal
        presets = [hours for _, _, hours in GAME_TIME_LEVELS if hours <= MAX_GAME_HOURS]
        names = {hours: name for _, name, hours in GAME_TIME_LEVELS}
        tiers = {hours: tier for tier, _, hours in GAME_TIME_LEVELS}

        def custom() -> float | None:
            value = self._ask_hours(f"Custom hours (max {MAX_GAME_HOURS:g})", TIME_DEFAULT_HOURS)
            if value is not None and value > MAX_GAME_HOURS:
                T.failure("input", f"Hours is capped at {MAX_GAME_HOURS:g}.")
                return None
            return value

        return self._pick_number(
            label, presets,
            lambda v: f"Level {tiers[v]} · {names[v]} ({v:g}h per game)", presets[0], custom,
        )

    def _pick_game_time_plan(self, titles: Sequence[DetectableTitle]):
        """Ask for one shared time, or a separate time for each picked game.

        Returns a float (same hours for every game), a {title_id: hours} dict (per game),
        BACK_TO_MENU, or None on bad input.
        """
        T = self.terminal
        idx = arrow_menu("How much time per game?", [
            "Same time for every game",
            "Different time for each game",
            "Back to Main menu",
        ])
        if idx is None or idx == 2:
            return BACK_TO_MENU
        if idx == 0:
            return self._pick_game_time_level()
        plan: dict[str, float] = {}
        for n, title in enumerate(titles, 1):
            T.log(f"{T.COLOR_PRIMARY}[{n}/{len(titles)}]{T.COLOR_RESET} {title.display_name}")
            hours = self._pick_game_time_level(f"Time for {title.display_name}?")
            if hours == BACK_TO_MENU:
                return BACK_TO_MENU
            if hours is None:
                return None
            plan[title.title_id] = hours
        return plan

    def _launch_real_stand_in(self, name: str, exe: str, show_window: bool = True) -> FakeGame | None:
        T = self.terminal
        fake = FakeGame(name, exe, show_window)
        with ACTIVE_STAND_INS_LOCK:
            ACTIVE_STAND_INS.append(fake)
        try:
            fake.start()
        except Exception as exc:
            with ACTIVE_STAND_INS_LOCK:
                ACTIVE_STAND_INS.remove(fake)
            T.failure("game time", f"{name}: {exc}")
            return None
        T.success("started", f"{name} via {fake.stub} pid={fake.proc.pid if fake.proc else '?'}")
        return fake

    def run_real_game_time(self, titles: Sequence[DetectableTitle], hours: float | dict[str, float]) -> list[DetectableTitle]:
        """Run the picked titles ONE BY ONE (never two games at once).

        hours is either one number used for every game, or {title_id: hours} for a different time per game.
        """
        T = self.terminal
        T.display_header()
        too_short: set[float] = set()

        def hours_for(title: DetectableTitle) -> float:
            value = hours.get(title.title_id, TIME_DEFAULT_HOURS) if isinstance(hours, dict) else hours
            if value > MAX_GAME_HOURS:
                T.warning("cap", f"{title.display_name}: {value:g}h exceeds the {MAX_GAME_HOURS:g}h limit, using {MAX_GAME_HOURS:g}h.")
                value = MAX_GAME_HOURS
            if value < MIN_GAME_HOURS:
                if value not in too_short:
                    too_short.add(value)
                    T.warning("pace", f"{value:g}h per game is under {MIN_GAME_MINUTES} min, using {MIN_GAME_MINUTES} min "
                                      f"(at most {60 // MIN_GAME_MINUTES} game starts an hour).")
                value = MIN_GAME_HOURS
            return value

        plan: list[tuple[DetectableTitle, float]] = []
        seen_exes: set[str] = set()
        for title in titles:
            exe_key = title.binary_name.lower()
            if exe_key in seen_exes:
                T.warning("skip", f"{title.display_name} uses {title.binary_name}, already queued for another pick")
                continue
            seen_exes.add(exe_key)
            plan.append((title, hours_for(title)))

        total_hours = sum(h for _, h in plan)
        mode = "same time for each" if not isinstance(hours, dict) else "custom time per game"
        T.log(f"{T.COLOR_PRIMARY}Game Time{T.COLOR_RESET} · {len(plan)} title(s) one by one · {total_hours:,.1f}h total ({mode})")
        T.separator()
        if not plan:
            T.failure("game time", "no titles to run")
            self._pause()
            return []

        if not ensure_discord_ready(T):
            self._pause()
            return []

        _purge_stale_stubs()
        self.presence.close()
        launched_titles: list[DetectableTitle] = []
        hours_done = 0.0
        credited = 0
        stopped = False
        next_start = 0.0
        exits_in_row = 0
        try:
            for number, (title, game_hours) in enumerate(plan, 1):
                if stopped:
                    break
                wait = next_start - time.monotonic()
                if wait > 0:
                    T.log(f"next game in {wait / 60:.0f} min (at most {60 // MIN_GAME_MINUTES} game starts an hour, Ctrl+C to stop)")
                    try:
                        time.sleep(wait)
                    except KeyboardInterrupt:
                        T.warning("game time", "stopped early")
                        stopped = True
                        break
                T.log(f"{T.COLOR_PRIMARY}[{number}/{len(plan)}]{T.COLOR_RESET} {title.display_name} · {game_hours:g}h")
                running: list[FakeGame] = []
                try:
                    fake = self._launch_real_stand_in(title.display_name, title.binary_name)
                    if fake:
                        running.append(fake)
                        alt_exe = folder_variant(title)
                        if alt_exe:
                            alt = self._launch_real_stand_in(title.display_name, alt_exe, show_window=False)
                            if alt:
                                running.append(alt)
                except KeyboardInterrupt:
                    _cleanup_stand_ins()
                    T.warning("game time", "stopped early")
                    stopped = True
                    break
                if not running:
                    continue
                launched_titles.append(title)
                next_start = time.monotonic() + MIN_GAME_MINUTES * 60

                target = game_hours * 3600
                played = gone = 0.0
                exited = False
                last = time.monotonic()
                try:
                    while played < target:
                        left = target - played
                        alive = sum(f.alive() for f in running)
                        T.log(f"{title.display_name}: {alive}/{len(running)} process(es) alive · {left / 3600:,.2f}h left · game {number}/{len(plan)} (Ctrl+C to stop)")
                        nap = min(30.0, max(1.0, left))
                        time.sleep(nap)
                        now = time.monotonic()
                        step, last = min(now - last, nap + 60.0), now
                        if not any(f.alive() for f in running):
                            T.warning("game time", f"{title.display_name}: stand-in process exited, moving on")
                            exited = True
                            break
                        if not discord_running():
                            gone += step
                            if gone > DISCORD_START_TIMEOUT:
                                T.warning("discord", "app was closed, stopping Game Time")
                                stopped = True
                                break
                            continue
                        gone = 0.0
                        played += step
                except KeyboardInterrupt:
                    T.warning("game time", "stopped early")
                    stopped = True
                finally:
                    for f in running:
                        f.stop()
                        with ACTIVE_STAND_INS_LOCK:
                            if f in ACTIVE_STAND_INS:
                                ACTIVE_STAND_INS.remove(f)
                ran = min(game_hours, played / 3600)
                hours_done += ran
                credited += ran > 0
                exits_in_row = exits_in_row + 1 if exited else 0
                if exits_in_row >= 3:
                    T.failure("game time", "the stand-ins keep exiting on their own (antivirus?), stopping Game Time")
                    stopped = True
                if not stopped:
                    T.success("done", f"{title.display_name} ran for {round(ran, 2):g}h")
        except KeyboardInterrupt:
            _cleanup_stand_ins()
            T.warning("game time", "stopped early")
            stopped = True

        if not launched_titles:
            if not stopped:
                T.failure("game time", "No stand-in process could be started for any selected title.")
            self._pause()
            return []

        T.success("completed", f"{credited} title(s) ran one by one for about {hours_done:,.1f}h total")
        self.state.total_games_claimed += credited
        self.state.total_hours_claimed += hours_done
        self.state.persist()
        T.log(f"{T.COLOR_MUTED}note: discord badge progression updates every 24-48h on analytics sync.{T.COLOR_RESET}")
        self._pause()
        return launched_titles

    def trigger_quick_game_time(self, default_games: int, default_hours: float) -> None:
        """Quick Game Time: random titles run as real stand-in processes, same method as 'Pick games & level'."""
        T = self.terminal
        if not self._star_gate(quiet=True):
            T.failure("star", "Star/follow check failed, Game Time stopped.")
            self._pause()
            return
        T.display_header()
        params = self._ask_claim_params("Game Time", default_games, default_hours)
        if params == BACK_TO_MENU:
            return
        if not params:
            self._pause()
            return
        count, hours = params
        titles = self._filter_title_selection(count, shuffle=True)
        if not titles:
            T.failure("catalog", "No titles selected.")
            self._pause()
            return
        started = self.run_real_game_time(titles, hours)
        picked = {title.title_id for title in titles}
        started_ids = {title.title_id for title in started}
        self.state.used_games = [gid for gid in self.state.used_games if gid not in picked or gid in started_ids]
        self.state.persist()

    def game_time_menu(self) -> None:
        T = self.terminal
        while True:
            T.display_header()
            device = arrow_menu("What are you using Discord on?", [
                "Desktop (real stand-in games)",
                "Mobile",
                "Back to Main menu",
            ])
            if device is None or device == 2:
                return
            if device == 1:
                T.failure("game time", "Discord has patched the endpoint Game Time used on mobile, so it no longer counts.")
                T.log("Use a desktop to level Game Time.")
                self._pause("go back")
                continue
            if is_android():
                T.failure("discord", f"{ANDROID_NO_GAME_TIME}. Choose Mobile instead.")
                self._pause("go back")
                continue
            self._game_time_desktop_menu()
            return

    def _game_time_desktop_menu(self) -> None:
        T = self.terminal
        if not self._ensure_runtime_readiness():
            self._pause()
            return
        while True:
            T.display_header()
            idx = arrow_menu(GAME_TIME_MENU, [
                "Pick games & level",
                "Quick (random games, same hours each, one by one)",
                "Back to Main menu",
            ])
            if idx is None or idx == 2:
                return
            if idx == 0:
                titles = self._select_games_for_time()
                if titles is None:
                    continue
                hours = self._pick_game_time_plan(titles)
                if hours == BACK_TO_MENU or hours is None:
                    continue
                if not self._star_gate(quiet=True):
                    T.failure("star", "Star/follow check failed, Game Time stopped.")
                    self._pause()
                    continue
                self.run_real_game_time(titles, hours)
                return
            if idx == 1:
                self.trigger_quick_game_time(TIME_DEFAULT_GAMES, TIME_DEFAULT_HOURS)
                return

    def _stream_goal(self) -> tuple[int, str, str]:
        """Minutes to the next Streaming tier (0 at the highest), that tier, and a progress line to show."""
        T = self.terminal
        badge, done = {}, math.nan
        try:
            badges = self._fetch_badges(self.runtime_context.encoded_properties)
            badge = next(b for b in badges if isinstance(b, dict) and b.get("badge_id") == STREAMING_BADGE_ID)
            done = float(badge["progress"][0]["current"])
        except Exception:
            pass
        source = ""
        if not math.isfinite(done):
            badge, done = {}, self._streamer_totals()[0]
            source = " (from the hours counted here)"
        try:
            numbers = {name: n for n, name, _ in STREAM_TIERS}
            tiers = [(numbers.get(str(t["name"]), n), str(t["name"]), float(t["requirements"][0]["threshold"]), t.get("key"))
                     for n, t in enumerate(badge["tiers"], 1)]
        except Exception:
            tiers = []
        tiers = tiers or [(n, name, float(req), None) for n, name, req in STREAM_TIERS]
        keyed = {t[3]: t for t in tiers if t[3] is not None}
        upcoming = keyed.get(badge.get("next_tier"))
        if upcoming is None or upcoming[2] <= done:
            upcoming = next((t for t in tiers if t[2] > done), None)
        reached = tiers[:tiers.index(upcoming)] if upcoming else tiers
        now = f"Tier {reached[-1][0]} {reached[-1][1]}" if reached else "no tier yet"
        line = f"{T.COLOR_PRIMARY}Streaming{T.COLOR_RESET} · {now} · {done:,.1f}h streamed{source}"
        if upcoming is None:
            return 0, "", f"{line} · highest tier reached"
        minutes = max(1, math.ceil(round((upcoming[2] - done) * 60, 6)))
        return minutes, f"Tier {upcoming[0]}", f"{line} · Tier {upcoming[0]} {upcoming[1]} at {upcoming[2]:,g}h, {minutes:,d} minutes to go"

    def _stream_settings(self) -> AccountSessionState:
        """The account state, with stream settings a hand-edited session.json got wrong put back to their defaults."""
        s = self.state
        for name, low, high in (("stream_mode", 1, len(STREAM_MODES)), ("stream_break_min", 15, STREAM_BREAK_MAX),
                                ("stream_own_hours", 0.25, 10), ("stream_own_break_min", 15, STREAM_BREAK_MAX)):
            value = getattr(s, name)
            kind = (int, float) if name == "stream_own_hours" else int
            if isinstance(value, bool) or not isinstance(value, kind) or not low <= value <= high:
                setattr(s, name, getattr(AccountSessionState, name))
        if not (isinstance(s.stream_channel_id, str) and re.fullmatch(r"[0-9]{17,21}", s.stream_channel_id)):
            s.stream_channel_id = ""
        if not s.stream_channel_id:
            s.stream_channel_name = "Auto"
        elif not (isinstance(s.stream_channel_name, str) and s.stream_channel_name):
            s.stream_channel_name = f"ID {s.stream_channel_id}"
        if not isinstance(s.stream_debug, bool):
            s.stream_debug = False
        return s

    def _stream_args(self, mode: int, minutes: int = 0, tier: str = "") -> tuple[list[str], str]:
        """Streamer.js arguments for this mode and the saved settings, and a line that says what they start."""
        s = self._stream_settings()
        args, plan = ["--mode", str(mode)], STREAM_MODES[mode - 1][0]
        if mode == 1:
            args += ["--minutes", str(minutes), "--break", str(s.stream_break_min)]
            plan += f" · {minutes:,d} min{f' to {tier}' if tier else ''}" if minutes else " · until you stop it"
        elif mode == 5:
            args += ["--hours", f"{s.stream_own_hours:g}", "--break", str(s.stream_own_break_min)]
            plan += f" · {s.stream_own_hours:g}h on, {s.stream_own_break_min} min break"
        args += ["--channel", s.stream_channel_id or "auto"] + (["--debug"] if s.stream_debug else [])
        return args, f"{plan} · voice channel {s.stream_channel_name}"

    def _pick_stream_channel(self) -> None:
        T = self.terminal
        s = self.state
        T.log(f"{T.COLOR_MUTED}Auto picks one of a few known voice channels this account can already use, "
              f"the BadgeMaxxer server's one last. It never joins a server for you.{T.COLOR_RESET}")
        idx = arrow_menu("Voice channel", ["Auto (recommended)", "Channel ID or link...", "Pick from your servers...", "Back"])
        if idx == 0:
            s.stream_channel_id, s.stream_channel_name = "", "Auto"
        elif idx == 1:
            while True:
                raw = input(f"  {T.COLOR_MUTED}Voice channel ID or link, blank keeps {s.stream_channel_name}:{T.COLOR_RESET} ").strip()
                if not raw:
                    return
                channel = voice_channel_ref(raw)
                if channel:
                    s.stream_channel_id, s.stream_channel_name = channel, f"ID {channel}"
                    return
                T.failure("input", "Enter a voice channel ID (17 to 21 digits) or a discord.com/channels/... link.")
        elif idx == 2:
            picked = self._pick_server_channel()
            if picked:
                s.stream_channel_id, s.stream_channel_name = picked

    def _pick_server_channel(self) -> tuple[str, str] | None:
        T = self.terminal
        props = self.runtime_context.encoded_properties if self.runtime_context else ""

        def why(exc: Exception) -> str:
            if isinstance(exc, urllib.error.HTTPError):
                return f"HTTP {exc.code}"
            return "no connection to Discord" if isinstance(exc, OSError) else "Discord sent an unexpected answer"

        T.log("Loading your servers...")
        try:
            guilds, after = [], ""
            for _ in range(GUILD_PAGES_MAX):
                page = self._discord_get(f"{DISCORD_USERS_API}/@me/guilds?limit=200{after}", props)
                guilds += page
                if len(page) < 200:
                    break
                after = f"&after={max(int(g['id']) for g in page)}"
            guilds = sorted(((str(g["id"]), str(g.get("name") or g["id"])) for g in guilds), key=lambda g: g[1].lower())
        except Exception as exc:
            T.failure("servers", f"could not load your servers ({why(exc)})")
            self._pause("go back")
            return None
        if not guilds:
            T.failure("servers", "this account is not in any server")
            self._pause("go back")
            return None
        while True:
            pick = arrow_menu("Your servers", [name for _, name in guilds] + ["Back"])
            if pick is None or pick == len(guilds):
                return None
            guild_id, guild_name = guilds[pick]
            try:
                channels = self._discord_get(f"{DISCORD_GUILDS_API}/{guild_id}/channels", props)
                folders = {c.get("id"): c.get("position") or 0 for c in channels if c.get("type") == 4}
                voice = sorted((c for c in channels if c.get("type") in (2, 13)),
                               key=lambda c: (folders.get(c.get("parent_id"), -1), c.get("position") or 0))
                voice = [(str(c["id"]), str(c.get("name") or c["id"]) + (" (stage)" if c["type"] == 13 else "")) for c in voice]
            except Exception as exc:
                T.failure("servers", f"could not load the channels of {guild_name} ({why(exc)})")
                continue
            if not voice:
                T.warning("servers", f"{guild_name} has no voice channel this account can see, pick another server")
                continue
            pick = arrow_menu(f"Voice channels in {guild_name}", [name for _, name in voice] + ["Back"])
            if pick is not None and pick < len(voice):
                return voice[pick][0], f"{guild_name} / {voice[pick][1]}"

    def _pick_stream_minutes(self, minutes: int) -> int | None:
        """Minutes for a set time, 0 streams until it is stopped, None goes back."""
        options = ["Until I stop it", "Custom minutes...", "Back"]
        if minutes:
            options.insert(0, f"Until the next tier ({minutes:,d} min)")
        idx = arrow_menu("How long?", options)
        if idx is None or options[idx] == "Back":
            return None
        if options[idx] == "Until I stop it":
            return 0
        if options[idx] == "Custom minutes...":
            return self._ask_number("Minutes that count for the badge", minutes or 60, 1)
        return minutes

    def trigger_streaming(self) -> None:
        T = self.terminal
        if not self._star_gate(quiet=True):
            T.failure("star", "Star/follow check failed, Streaming stopped.")
            self._pause()
            return
        if not self._ensure_runtime_readiness():
            self._pause()
            return
        T.display_header()
        minutes, tier, goal = self._stream_goal()
        s = self._stream_settings()
        sel = 0
        while True:
            T.display_header()
            T.log(goal)
            print()
            rows = [("start", "Start streaming"), ("mode", f"Mode · {STREAM_MODES[s.stream_mode - 1][0]}"),
                    ("channel", f"Voice channel · {s.stream_channel_name}")]
            if s.stream_mode == 1:
                rows.append(("break", f"Break after {STREAM_CAP_HOURS}h · {s.stream_break_min} min"))
            if s.stream_mode == 5:
                rows.append(("rhythm", f"Hours and break · {s.stream_own_hours:g}h on, {s.stream_own_break_min} min break"))
            rows.append(("debug", f"Debug log · {'on' if s.stream_debug else 'off'}"))
            rows.append(("back", "Back to Main menu"))
            idx = arrow_menu("Streaming", [label for _, label in rows], start=sel)
            if idx is None or rows[idx][0] == "back":
                return
            sel, row = idx, rows[idx][0]
            if row == "start":
                chosen = self._pick_stream_minutes(minutes) if s.stream_mode == 1 else 0
                if chosen is None:
                    continue
                self.run_gateway_live_streamer(*self._stream_args(s.stream_mode, chosen, tier if chosen == minutes else ""))
                return
            if row == "mode":
                pick = arrow_menu("Mode", [text for _, text in STREAM_MODES] + ["Back"], start=s.stream_mode - 1)
                if pick is None or pick == len(STREAM_MODES):
                    continue
                s.stream_mode = pick + 1
            elif row == "channel":
                self._pick_stream_channel()
            elif row == "break":
                s.stream_break_min = self._ask_number(f"Break after {STREAM_CAP_HOURS}h in minutes", s.stream_break_min, 15, STREAM_BREAK_MAX)
            elif row == "rhythm":
                s.stream_own_hours = self._ask_number("Hours per round", s.stream_own_hours, 0.25, 10, whole=False)
                s.stream_own_break_min = self._ask_number("Break per round in minutes", s.stream_own_break_min, 15, STREAM_BREAK_MAX)
            elif row == "debug":
                s.stream_debug = not s.stream_debug
            s.persist()

    def level_up_all(self) -> None:
        T = self.terminal
        if not self._ensure_runtime_readiness():
            self._pause()
            return
        T.display_header()
        T.log("Level up all: press enter to accept each default")
        T.warning("game time", f"not included here, it runs real games for hours. Use '{GAME_TIME_MENU}' in the main menu.")
        print()
        variety_params = self._ask_claim_params("Game Variety", None, VARIETY_DEFAULT_HOURS)
        if variety_params == BACK_TO_MENU:
            return
        if not variety_params:
            self._pause()
            return
        print()
        minutes, tier, goal = self._stream_goal()
        T.log(goal)
        stream = arrow_menu("Stream in this run?", [
            f"Stream to the next tier ({minutes:,d} min)" if minutes else "Stream until you stop it",
            "Skip streaming",
            "Back to Main menu",
        ])
        if stream is None or stream == 2:
            return

        print()
        T.separator()
        T.log(f"{T.COLOR_PRIMARY}Game Variety{T.COLOR_RESET}")
        if not self._star_gate(quiet=True):
            T.failure("star", "Star/follow check failed before Game Variety, stopping.")
            self._pause()
            return
        self._run_claim(*variety_params)
        if stream == 0:
            T.separator()
            T.log(f"{T.COLOR_PRIMARY}Streaming{T.COLOR_RESET}")
            if not self._star_gate(quiet=True):
                T.failure("star", "Star/follow check failed before Streaming, stopping.")
                self._pause()
                return
            self.run_gateway_live_streamer(*self._stream_args(1, minutes, tier))
        else:
            self._pause()

    def _filter_title_selection(self, desired_amount: int, shuffle: bool = False) -> list[DetectableTitle]:
        existing_pool = {item.title_id for item in self.catalog}
        used = set(self.state.used_games)
        unprocessed = [item.title_id for item in self.catalog if item.title_id not in used]
        if shuffle:
            random.shuffle(unprocessed)
        processed = [gid for gid in self.state.used_games if gid in existing_pool]

        if len(unprocessed) >= desired_amount:
            chosen = unprocessed[:desired_amount]
        else:
            chosen = unprocessed
            if processed:
                needed = desired_amount - len(chosen)
                chosen.extend(processed[:needed])

        chosen_set = set(chosen)
        self.state.used_games = [gid for gid in self.state.used_games if gid not in chosen_set] + chosen
        registry = {item.title_id: item for item in self.catalog}
        return [registry[gid] for gid in chosen if gid in registry]

    def configure_executable_fingerprint(self) -> None:
        T = self.terminal
        account_id = extract_account_snowflake(self.state.token)
        if not account_id:
            T.failure("fingerprint", "Valid token required to derive user identity.")
            self._pause()
            return
        if os.name != "nt":
            T.failure("fingerprint", "Fingerprint generation requires Windows OS.")
            self._pause()
            return

        T.log("Generate executable fingerprint bound to account and machine.")
        T.log(f"Account Snowflake: {T.COLOR_PRIMARY}{account_id}{T.COLOR_RESET}")
        T.log("Provide an executable (.exe) path or active game Process ID (PID):")
        raw_input = input(f"  {T.COLOR_MUTED}path or PID:{T.COLOR_RESET} ").strip().strip('"')
        if not raw_input:
            T.log("Operation cancelled.")
            time.sleep(1)
            return

        target_pid = int(raw_input) if raw_input.isdecimal() else 0
        target_path = "" if target_pid else raw_input
        if target_path and not Path(target_path).exists():
            T.failure("fingerprint", f"File path does not exist: {target_path}")
            self._pause()
            return

        T.log("Generating signature via PowerShell PE analyzer...")
        try:
            signature = build_binary_signature(account_id, file_path=target_path, active_pid=target_pid)
        except Exception as exc:
            T.failure("fingerprint", str(exc))
            self._pause()
            return

        self.state.fingerprint = signature
        self.state.persist()
        T.success("fingerprint", f"Assigned ({len(signature)} chars) · saved to state")
        time.sleep(1.5)

    def inspect_profile(self) -> None:
        T = self.terminal
        if not self.state.token:
            T.failure("auth", "No user token configured.")
            self._pause("continue")
            return

        T.log("Retrieving profile data from Discord...")
        uid = extract_account_snowflake(self.state.token)
        encoded_props = self.runtime_context.encoded_properties if self.runtime_context else ""
        if not uid:
            try:
                probe_request = urllib.request.Request(
                    REST_IDENTITY_URL,
                    headers={
                        "authorization": self.state.token,
                        "user-agent": USER_AGENT_IDENTIFIER,
                        "x-super-properties": encoded_props,
                    },
                )
                with urllib.request.urlopen(probe_request, timeout=10) as resp:
                    uid = json.loads(resp.read().decode("utf-8")).get("id", "")
            except Exception:
                pass

        if not uid:
            T.failure("profile", "Unable to resolve account identity snowflake.")
            self._pause("continue")
            return

        target_url = f"{DISCORD_USERS_API}/{uid}/profile?with_mutual_guilds=false&with_mutual_friends_count=false"
        try:
            profile_payload = self._discord_get(target_url, encoded_props)
            user_obj = profile_payload.get("user", {})
            badges_list = profile_payload.get("badges", [])
            T.separator()
            user_handle = user_obj.get("username", "Unknown")
            global_name = user_obj.get("global_name")
            display_name = f"{global_name} (@{user_handle})" if global_name else f"@{user_handle}"
            T.success("account", f"{display_name} · ID: {uid}")

            if badges_list:
                T.log(f"Profile Badges ({len(badges_list)}):")
                for badge in badges_list:
                    bid = badge.get("id", "badge")
                    desc = badge.get("description", "")
                    T.log(f"  {T.COLOR_PRIMARY}•{T.COLOR_RESET} {T.COLOR_TEXT}{bid}{T.COLOR_RESET}: {desc}")
            else:
                T.log("No public badges equipped on profile.")
            self._show_badge_progress(encoded_props)
        except Exception as exc:
            T.failure("profile", f"Failed to retrieve profile: {exc}")

        self._pause("continue")

    def _discord_get(self, url: str, encoded_props: str):
        request = urllib.request.Request(
            url,
            headers={
                "authorization": self.state.token,
                "user-agent": USER_AGENT_IDENTIFIER,
                "x-super-properties": encoded_props,
                "x-discord-locale": "en-US",
                "accept-language": "en-US,en;q=0.9",
            },
        )
        with urllib.request.urlopen(request, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def _fetch_badges(self, encoded_props: str) -> list:
        return self._discord_get(f"{DISCORD_USERS_API}/@me/badges", encoded_props).get("badges") or []

    def _show_badge_progress(self, encoded_props: str) -> None:
        T = self.terminal
        try:
            badges = self._fetch_badges(encoded_props)
        except urllib.error.HTTPError as exc:
            T.log(f"{T.COLOR_MUTED}Badge progress is not available (HTTP {exc.code}).{T.COLOR_RESET}")
            return
        except Exception as exc:
            T.log(f"{T.COLOR_MUTED}Badge progress is not available ({exc}).{T.COLOR_RESET}")
            return
        by_id = {b.get("badge_id"): b for b in badges if isinstance(b, dict)}
        rows = [by_id[i] for i in LEVEL_BADGE_IDS if i in by_id]
        if not rows:
            return
        T.log("Badge progress:")
        for badge in rows:
            tiers = {t.get("key"): t for t in badge.get("tiers") or [] if isinstance(t, dict)}
            current = (tiers.get(badge.get("current_tier")) or {}).get("name") or "none"
            line = f"{badge.get('name')}: {badge.get('info_label') or '-'} · tier {current}"
            upcoming = tiers.get(badge.get("next_tier"))
            if upcoming:
                need = (upcoming.get("requirements") or [{}])[0]
                line += f" · next {upcoming.get('name')} at {need.get('threshold')} {need.get('unit', '')}".rstrip()
            elif badge.get("current_tier"):
                line += " · highest tier"
            if badge.get("hidden"):
                line += " · hidden on profile"
            T.log(f"  {T.COLOR_PRIMARY}•{T.COLOR_RESET} {line}")

    def run_gateway_live_streamer(self, args: list[str], plan: str) -> None:
        C = self.stream_console
        proc = self._open_streamer(args)
        if proc is not None:
            self.streamer_proc = proc
            self.presence.set(*STREAMING_PRESENCE)
            C.info(plan)
            C.info("The stream and its hour totals are handled in the streamer window.")
            C.info("Once it is live, use 'Start Watcher' in the main menu so the alt watches it.")
        self._pause()

    def _ensure_system_deps(self) -> None:
        C = self.stream_console
        if auto_install is None:
            C.warn("streamer", "lib/auto_install.py is missing, re-run the installer to get all files.")
            return
        auto_install.refresh_path()
        need = auto_install.missing(STREAMER_NODE_MIN)
        if not need:
            return
        C.warn("streamer", f"missing on this system: {', '.join(need)}. Installing them needs administrator/root rights.")
        note = auto_install.upgrade_note()
        if note:
            C.warn("streamer", note)
        if arrow_menu("Install now?", ["Yes, install automatically", "No, I will install them myself"]) != 0:
            return
        def log(level: str, msg: str) -> None:
            if level == "info":
                C.info(msg)
            else:
                {"ok": C.ok, "warn": C.warn, "err": C.err}[level]("install", msg)
        auto_install.install(need, log, runner=run_with_loader)
        left = auto_install.missing(STREAMER_NODE_MIN)
        if left:
            C.err("install", f"still missing: {', '.join(left)}. You may need to restart this terminal, or install manually:")
            for line in auto_install.manual_help(left):
                C.info(line)
        else:
            C.ok("install", f"installed {', '.join(need)}")

    def _streamer_preflight(self) -> str | None:
        C = self.stream_console
        if is_native_termux():
            C.err("streamer", "the streamer does not run in plain Termux (node-av has no Android build), use proot-distro Debian: "
                              "pkg install proot-distro && proot-distro install debian && proot-distro login debian")
            return None
        if not STREAMER_SCRIPT.is_file():
            C.warn("streamer", f"missing: {STREAMER_SCRIPT} (put Streamer.js in the Streamer folder next to BadgeMaxxer.py)")
            return None
        self._ensure_system_deps()
        node = shutil.which("node")
        if not node:
            C.err("streamer", f"Node.js was not found on PATH, install Node.js {STREAMER_NODE_MIN[0]}.{STREAMER_NODE_MIN[1]} or newer from https://nodejs.org and run BadgeMaxxer again")
            return None
        out = ""
        try:
            out = subprocess.run([node, "--version"], capture_output=True, text=True, timeout=15).stdout.strip()
            version = tuple(int(part) for part in out.lstrip("v").split(".")[:2])
        except Exception:
            version = ()
        if version and version < STREAMER_NODE_MIN:
            C.err("streamer", f"Node.js {out} is too old, the streamer needs Node.js {STREAMER_NODE_MIN[0]}.{STREAMER_NODE_MIN[1]} or newer")
            return None
        if sys.platform.startswith("linux") and platform.machine() == "x86_64":
            try:
                libc = (os.confstr("CS_GNU_LIBC_VERSION") or "").split()
                glibc = tuple(int(x) for x in libc[1].split(".")[:2]) if len(libc) == 2 and libc[0] == "glibc" else ()
            except (ValueError, OSError, IndexError):
                glibc = ()
            if glibc and glibc < STREAMER_GLIBC_MIN:
                C.err("streamer", f"this system has glibc {glibc[0]}.{glibc[1]}, the streamer's WebRTC module needs glibc "
                                  f"{STREAMER_GLIBC_MIN[0]}.{STREAMER_GLIBC_MIN[1]} or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer)")
                return None
        missing = [p for p in STREAMER_PACKAGES if not (STREAMER_DIR / "node_modules" / p / "package.json").is_file()]
        if missing:
            npm = shutil.which("npm")
            specs = [f"{p}@{STREAMER_PINS[p]}" for p in missing]
            if not npm:
                C.err("streamer", f"npm was not found, run in {STREAMER_DIR}: npm install {' '.join(specs)}")
                return None
            if not (STREAMER_DIR / "package-lock.json").is_file():
                lock_cmd = [npm, "install", "--package-lock-only", "--ignore-scripts", "--prefix", str(STREAMER_DIR),
                            "--no-audit", "--no-fund"]
                if not (STREAMER_DIR / "package.json").is_file():
                    lock_cmd += specs
                try:
                    run_with_loader("dependency list", lock_cmd, cwd=str(STREAMER_DIR), timeout=300, prefix="Resolving ")
                except Exception:
                    pass
            cmd = [npm, "install", "--prefix", str(STREAMER_DIR), "--no-audit", "--no-fund"]
            if not (STREAMER_DIR / "package.json").is_file():
                cmd += specs
            try:
                result = run_with_loader(", ".join(missing), cmd, cwd=str(STREAMER_DIR), timeout=900)
            except Exception as exc:
                C.err("streamer", f"npm install failed: {exc}")
                return None
            if result.returncode != 0:
                lines = [ln.strip() for ln in (result.stdout or "").splitlines() if ln.strip()]
                errors = [ln for ln in lines if re.match(r"npm (error|ERR!)", ln) and "complete log" not in ln]
                tail = (errors[:4] or lines[-3:])
                C.err("streamer", f"npm install failed, run in {STREAMER_DIR}: npm install {' '.join(specs)}")
                for line in tail:
                    C.info(line)
                return None
            C.ok("streamer", f"installed {', '.join(missing)}")
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            C.err("streamer", "ffmpeg was not found on PATH, the streamer needs it to make the video feed. Install it from https://ffmpeg.org/download.html and run BadgeMaxxer again")
            return None
        try:
            ff_version = subprocess.run([ffmpeg, "-version"], capture_output=True, text=True, timeout=15).stdout.split("\n", 1)[0]
        except Exception:
            ff_version = ""
        dev = re.match(r"ffmpeg version (N-\S+)", ff_version)
        if dev:
            C.warn("streamer", f"ffmpeg {dev.group(1)} is a development build, the stream usually fails with it. "
                               "Install a release build of ffmpeg if the stream keeps restarting")
        return node

    def _open_streamer(self, args: Sequence[str] = ()):
        C = self.stream_console
        node = self._streamer_preflight()
        if not node:
            return None
        cmd = [node, str(STREAMER_SCRIPT)]
        account = extract_account_snowflake(self.state.token)
        if account.isdigit():
            cmd += ["--expect", account]
        cmd += args
        terminal = None
        if os.name != "nt":
            terminal = find_terminal_posix()
            if not terminal:
                C.warn("streamer", f"run it in another terminal: cd \"{STREAMER_DIR}\" && node Streamer.js {' '.join(cmd[2:])}".rstrip())
                return None
        handed = self._hand_token_to_streamer()
        where = "a new window"
        try:
            if os.name == "nt":
                proc = subprocess.Popen(cmd, cwd=str(STREAMER_DIR), creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                proc, where = open_terminal_posix(terminal, cmd, str(STREAMER_DIR), "streamer")
        except OSError as exc:
            self._drop_streamer_handoff()
            C.err("streamer", f"could not open a terminal window ({exc})")
            return None
        except BaseException:
            self._drop_streamer_handoff()
            raise
        if handed:
            C.ok("streamer", f"opened in {where} with this account's token")
        else:
            C.ok("streamer", f"opened in {where}, it asks for the account token there once (saved to Streamer/streamertoken2.json)")
        return proc

    def _hand_token_to_streamer(self) -> bool:
        """Leaves this account's token for Streamer.js, which reads and deletes the file on start.
        Removed here too if the streamer never picks it up."""
        token = (self.state.token or "").strip()
        if not token:
            return False
        if getattr(self, "_handoff_timer", None):
            self._handoff_timer.cancel()
        self._drop_streamer_handoff()
        try:
            fd = os.open(STREAMER_HANDOFF, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                if os.name == "nt":
                    secret_store.restrict_file(STREAMER_HANDOFF, force=True)
                fh.write(json.dumps({"token": token}))
        except OSError as exc:
            self._drop_streamer_handoff()
            self.stream_console.warn("streamer", f"could not pass the token to the streamer ({exc}), it asks for it instead")
            return False
        timer = self._handoff_timer = threading.Timer(STREAMER_HANDOFF_TTL, self._drop_streamer_handoff)
        timer.daemon = True
        timer.start()
        atexit.register(self._drop_streamer_handoff)
        return True

    @staticmethod
    def _drop_streamer_handoff() -> None:
        try:
            STREAMER_HANDOFF.unlink()
        except OSError:
            pass

    def _streamer_totals(self) -> tuple[float, int]:
        try:
            data = json.loads(STREAMER_STATS.read_text(encoding="utf-8"))
            hours = float(data.get("totalHours") or 0.0)
            if not math.isfinite(hours):
                raise ValueError(hours)
            return hours, int(data.get("sessions") or 0)
        except Exception:
            return self.state.total_stream_hours_claimed, self.state.total_stream_sessions

    def _watcher_preflight(self):
        C = self.stream_console
        absent = [name for name in WATCHER_FILES if not (WATCHER_DIR / name).is_file()]
        if absent:
            C.warn("watcher", f"missing in {WATCHER_DIR}: {', '.join(absent)} (the watcher needs all of {', '.join(WATCHER_FILES)})")
            return None
        target = extract_account_snowflake(self.state.token)
        if not target:
            C.err("watcher", "could not read this account's id from the token")
            return None
        terminal = None
        if os.name != "nt":
            terminal = find_terminal_posix()
            if not terminal:
                C.warn("watcher", f"run it in another terminal: \"{sys.executable}\" \"{WATCHER_SCRIPT}\" {target}")
                return None
        for package in WATCHER_PACKAGES:
            if importlib.util.find_spec(package) is None:
                if not _install_package(package):
                    hint = "use install.sh to set it up in a virtual environment" if SYSTEM_PYTHON_POSIX else f"run: pip install {package}"
                    C.err("watcher", f"could not install {package}, {hint}")
                    return None
                C.ok("watcher", f"installed {package}")
                importlib.invalidate_caches()
        return target, terminal

    def _open_watcher(self, guild_id: str = "", channel_id: str = ""):
        C = self.stream_console
        ready = self._watcher_preflight()
        if not ready:
            return None
        target, terminal = ready
        cmd = [sys.executable, str(WATCHER_SCRIPT), target]
        if guild_id and channel_id:
            cmd += ["--guild", guild_id, "--channel", channel_id]
        where = "a new window"
        try:
            if os.name == "nt":
                proc = subprocess.Popen(cmd, cwd=str(WATCHER_DIR), creationflags=subprocess.CREATE_NEW_CONSOLE)
            else:
                proc, where = open_terminal_posix(terminal, cmd, str(WATCHER_DIR), "watcher")
        except OSError as exc:
            C.err("watcher", f"could not open a terminal window ({exc})")
            return None
        C.ok("watcher", f"opened in {where}, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)")
        return proc

    def start_watcher(self) -> None:
        T = self.terminal
        T.display_header()
        T.log(f"{T.COLOR_PRIMARY}Start Watcher{T.COLOR_RESET}")
        T.log("Opens the watcher on an ALT account. It joins the voice channel of this account and watches its stream.")
        T.log("The alt must be in the same server as this account. The watcher asks for the alt's token in its own window.")
        T.log("Go Live on this account in the Discord app, the watcher then finds the stream by itself.")
        T.log("If it cannot find it within 15s it asks for the server and voice channel ids.")
        self._open_watcher()
        self._pause()

    def open_hypesquad_picker(self) -> None:
        T = self.terminal
        if not HYPESQUAD_SCRIPT.is_file():
            T.failure("hypesquad", f"missing: {HYPESQUAD_SCRIPT}")
            self._pause()
            return
        self.presence.set("Picking HypeSquad Badge", HYPESQUAD_ICON_URL, "HypeSquad")
        try:
            code = subprocess.run([sys.executable, str(HYPESQUAD_SCRIPT)], cwd=str(HYPESQUAD_DIR)).returncode
        except KeyboardInterrupt:
            return
        if code != 0:
            T.failure("hypesquad", f"picker exited with code {code}")
            self._pause()

    def render_main_menu(self) -> None:
        T = self.terminal
        options = [
            "Level up all",
            GAME_TIME_MENU,
            "Game Variety",
            "Streaming",
            "Start Watcher",
            HYPESQUAD_MENU,
            INSPECT_MENU,
            CREDENTIALS_MENU,
            FINGERPRINT_MENU,
            EXIT_MENU,
        ]
        self.presence = presence = DiscordPresence(DISCORD_RPC_APP_ID)
        while True:
            T.display_header()
            streamer = getattr(self, "streamer_proc", None)
            if streamer is not None and streamer.poll() is None:
                presence.set(*STREAMING_PRESENCE)
            else:
                presence.set("Idling in the main menu")
            T.log(f"Detectable Titles: {T.COLOR_PRIMARY}{len(self.catalog)}{T.COLOR_TEXT}")
            T.log(f"Cumulative Logged: {T.COLOR_PRIMARY}{self.state.total_games_claimed}{T.COLOR_TEXT} titles · {T.COLOR_PRIMARY}{self.state.total_hours_claimed:,.1f}h{T.COLOR_TEXT} playtime")
            stream_hours, stream_sessions = self._streamer_totals()
            T.log(f"Total Stream Hours: {T.COLOR_PRIMARY}{stream_hours:,.1f}h{T.COLOR_TEXT} ({stream_sessions} sessions)")
            print()

            choice = arrow_menu("Select what badge to level", options)
            print()
            if choice is None or choice == 9:
                BANNER.clear_screen()
                break
            presence.set("Leveling badges")
            if choice == 0:
                self.level_up_all()
            elif choice == 1:
                self.game_time_menu()
            elif choice == 2:
                presence.set("Leveling Game Variety", "https://i.postimg.cc/Q9vTxHdw/controller.png", "Game Variety")
                self.trigger_playtime_ingestion(None, VARIETY_DEFAULT_HOURS, "Game Variety")
            elif choice == 3:
                self.trigger_streaming()
            elif choice == 4:
                self.start_watcher()
            elif choice == 5:
                self.open_hypesquad_picker()
            elif choice == 6:
                self.inspect_profile()
            elif choice == 7:
                self._reconfigure_credentials()
            elif choice == 8:
                self.configure_executable_fingerprint()


def execute_entrypoint() -> None:
    try:
        ApplicationController().start()
    except KeyboardInterrupt:
        BANNER.clear_screen()
        TerminalInterface().warning("exit", "Execution halted by user.")
    except EOFError:
        print()
        TerminalInterface().warning("exit", "No interactive terminal (stdin closed). Run BadgeMaxxer from a terminal window.")
        sys.exit(1)


if __name__ == "__main__":
    execute_entrypoint()
