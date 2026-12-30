<div align="center">

<p align="center">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<img src="https://github.com/ItzMeShadow999/My-assets/blob/main/Mxx.png?raw=true" alt="BadgeMaxxer" width="240" /></p>

# BadgeMaxxer

**Discord badge leveling: Go Live stream time, game time and game variety.**

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-EDCB40?style=for-the-badge&logo=python&logoColor=white&labelColor=1a1a1a" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS%20%7C%20Android-EDCB40?style=for-the-badge&labelColor=1a1a1a" alt="Windows | Linux | macOS | Android" />
  <img src="https://img.shields.io/badge/dependencies-websockets%20%7C%20davey%20%7C%20Node.js%20%7C%20ffmpeg-C9A40E?style=for-the-badge&labelColor=1a1a1a" alt="websockets | davey | Node.js | ffmpeg" />
  <a href="https://github.com/ItzMeShadow999/BadgeMaxxer/stargazers">
    <img src="https://img.shields.io/github/stars/ItzMeShadow999/BadgeMaxxer?style=for-the-badge&logo=github&logoColor=white&color=EDCB40&labelColor=1a1a1a" alt="GitHub stars" />
  </a>
</p>

<p align="center">
  <img src="https://github.com/mezotv/discord-badges/raw/main/assets/game-time/eternal.svg" alt="Game Time icon" height="20" />
  <img src="https://img.shields.io/badge/Game%20Time-Supported-EDCB40?style=flat-square&labelColor=1a1a1a" alt="Game Time" />
  <img src="https://github.com/mezotv/discord-badges/raw/main/assets/game-variety/universalist.svg" alt="Game Variety icon" height="20" />
  <img src="https://img.shields.io/badge/Game%20Variety-Supported-EDCB40?style=flat-square&labelColor=1a1a1a" alt="Game Variety" />
  <img src="https://github.com/mezotv/discord-badges/raw/main/assets/streaming/phenomenon.svg" alt="Streaming icon" height="20" />
  <img src="https://img.shields.io/badge/Go%20Live%20Streaming-Supported-EDCB40?style=flat-square&labelColor=1a1a1a" alt="Go Live Streaming" />
<a href="https://discord.gg/DTEBqvv9fb">
  <img src="https://img.shields.io/discord/1573044682051551262?label=BadgeMaxxer%20Inc.&style=flat-square&logo=discord&logoColor=white&color=EDCB40&labelColor=1a1a1a" alt="BadgeMaxxer Inc. Discord" />
</a>
  
</p>

</div>

---

## What it does

BadgeMaxxer levels three Discord profile badges from a menu in the terminal:

| Badge | Status | How |
|---|---|---|
| Game Time | Supported | Stand-in games on the Discord desktop app (recommended). Or the Endpoint run: 0.472h per title, up to 24h a day, no Discord app needed, but Discord might not count it. |
| Game Variety | Supported | Short sessions across the whole catalog of games Discord detects. |
| Go Live Streaming | Supported | A real Go Live in a voice channel, in its own window. Hours count while someone else is in the channel. |

Badge progress usually syncs within 24 to 48 hours. BadgeMaxxer also lists the badges on your profile.

## Disclaimer

This tool uses a user token and sends generated telemetry and streaming activity, which violates Discord's Terms of Service. Accounts using it can be banned. Use a throwaway account, at your own risk. This project is not affiliated with Discord.

## Install

One command per system. It downloads BadgeMaxxer, checks every file against the release checksums, installs what it needs and starts BadgeMaxxer. The guides go through it step by step.

### Windows

Open PowerShell (not Command Prompt) and run:

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

It installs into `%USERPROFILE%\BadgeMaxxer`. Guide: [docs/windows.md](docs/windows.md#install)

### Linux

Open a terminal and run:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

If the terminal says `curl: command not found`, install curl first (Debian and Ubuntu: `sudo apt install curl`). It installs into `~/BadgeMaxxer`. Guide: [docs/linux.md](docs/linux.md#install)

### macOS

If you do not have Python 3.9 or newer yet, install it from https://www.python.org/downloads/ first. Then open Terminal and run:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

It installs into `~/BadgeMaxxer`. Guide: [docs/macos.md](docs/macos.md#install)

### Android

In Termux, run the same command:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

A phone often breaks a long line when you copy it. The [Android guide](docs/android.md#install) has the same command in short lines, and the extra steps for Streaming, which needs proot-distro Debian.

### Server mode (Linux)

On a Linux server or VPS, BadgeMaxxer can run the streamer around the clock as a systemd user service and send Game Time once a day, also for several Discord accounts at the same time. One command installs it and asks the setup questions:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh -s -- --server
```

After the first setup, log out and back in once (over SSH: `exit`, then ssh in again), so the `badgemaxxer` command is found. Then `badgemaxxer status` shows what runs. Guide: [docs/server.md](docs/server.md#what-it-does)

### First start

The install command starts BadgeMaxxer right away. On the first start it asks you to log in with GitHub (it shows a code to enter on github.com/login/device) and checks that you starred this repo and follow ItzMeShadow999. Where a browser opens, it asks `Auto-type the code` first: with **Yes** it enters the code on the GitHub page for you, and you only click **Authorize**. Then it asks for your Discord account token (a snippet for the browser console copies it for you, or you paste it yourself) and a cookie (fetched automatically, or pasted), and saves them to `session.json` next to the script. Use **Manage Accounts** > **Refresh Credentials & Cookie** in the menu to change them later or to switch accounts.

Step by step: [Windows](docs/windows.md#first-start), [Linux](docs/linux.md#first-start), [macOS](docs/macos.md#first-start), [Android](docs/android.md#first-start)

## Start BadgeMaxxer again

No shortcut is created. On Windows, in PowerShell:

```powershell
py -3 "$env:USERPROFILE\BadgeMaxxer\BadgeMaxxer.py"
```

If `py` is not found, use `python` instead of `py -3`.

On Linux, macOS and Android (Termux):

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

If you installed it inside proot-distro Debian, run `proot-distro login debian` first. Running the install command again also works: it updates BadgeMaxxer and starts it.

## Update

Close BadgeMaxxer, the Watcher and the streamer, then run the install command again. It replaces the program files with the latest release and keeps your logins, settings, streamed hours and Game Time progress. On Android, run it in Termux and again inside proot-distro Debian if you installed it there too.

## Guides

- [Windows](docs/windows.md): [Install](docs/windows.md#install) · [First start](docs/windows.md#first-start) · [Start again](docs/windows.md#start-badgemaxxer-again) · [Update](docs/windows.md#update) · [Game Time](docs/windows.md#game-time) · [Streaming](docs/windows.md#streaming) · [Uninstall](docs/windows.md#uninstall) · [Problems](docs/windows.md#problems)
- [Linux](docs/linux.md): [Install](docs/linux.md#install) · [First start](docs/linux.md#first-start) · [Start again](docs/linux.md#start-badgemaxxer-again) · [Update](docs/linux.md#update) · [Game Time](docs/linux.md#game-time) · [Streaming](docs/linux.md#streaming) · [Uninstall](docs/linux.md#uninstall) · [Problems](docs/linux.md#problems)
- [macOS](docs/macos.md): [Install](docs/macos.md#install) · [First start](docs/macos.md#first-start) · [Start again](docs/macos.md#start-badgemaxxer-again) · [Update](docs/macos.md#update) · [Game Time](docs/macos.md#game-time) · [Streaming](docs/macos.md#streaming) · [Uninstall](docs/macos.md#uninstall) · [Problems](docs/macos.md#problems)
- [Android (Termux)](docs/android.md): [Install](docs/android.md#install) · [First start](docs/android.md#first-start) · [Start again](docs/android.md#start-badgemaxxer-again) · [Update](docs/android.md#update) · [Game Time](docs/android.md#game-time) · [Streaming](docs/android.md#streaming) · [Uninstall](docs/android.md#uninstall) · [Problems](docs/android.md#problems)
- [Streaming and the Watcher](docs/streaming.md), for every system: [Watcher](docs/streaming.md#watcher)
- [Server mode (Linux)](docs/server.md): [Install](docs/server.md#install) · [Commands](docs/server.md#commands) · [Several accounts](docs/server.md#several-accounts) · [Update](docs/server.md#update) · [Uninstall](docs/server.md#uninstall) · [Problems](docs/server.md#problems)
- [Troubleshooting](docs/troubleshooting.md): error messages, what they mean and how to fix them

## Features

- **Game Time**: two ways to send playtime, and Discord counts at most 24h of it a day. **Stand-ins** (recommended) run small stand-in programs named like real games on the Discord desktop app of the same computer for hours, and default to 3 games for 10h each. The **Endpoint run** sends the whole detectable catalog title by title, 0.472h each, with no Discord app needed, but Discord might not count it. Run it by hand, or set up a daily task (Windows Task Scheduler, or cron on a Linux desktop) that continues where the last run stopped and catches up when the computer was off. Stand-ins do not work on a phone, **Mobile Stand-ins** and the Endpoint run do. See [Game Time](#game-time).
- **Game Variety**: the whole detectable catalog, short sessions. Defaults to all titles for 1h each, titles not sent before go first.
- **Streaming**: real Go Live run by `Streamer/Streamer.js` (Node.js) in its own window. The stream shows a BadgeMaxxer card, or `Streamer/assets/video.mp4` with the card on top if you put a video there. The Streaming menu shows your Streaming tier and keeps the stream settings for the account: stream for a set time (to the next tier, until you stop it, or a number of minutes), or in rounds of hours on and a break (three fixed ones, or your own). The default is 10 hours on, 30 min break. The voice channel is Auto unless you enter a channel ID or link there or pick one of your servers. Start streaming opens the streamer with them. For a set time it first asks how long, the streamer itself asks nothing.
- **Level up all**: asks for Game Variety and Streaming up front, then runs them in order. Streaming goes to the next tier with the break and the voice channel from the Streaming menu. Game Time is not part of it, run it from its own menu.
- **Start Watcher**: opens the Watcher on a second account (an alt). It joins your stream's voice channel and watches the stream, so the hours count. While it watches, the alt shows the BadgeMaxxer bio and status, its own come back when the Watcher stops ([details](docs/streaming.md#the-alts-bio-and-status)).
- **Void Badge**: throws Orbs into Discord's Void, for the Void badge. It shows your Orb balance first and sends only after a second question, where `Cancel` is preselected. Thrown Orbs cannot be recovered. If the request fails on the way, check your balance before you try again, the Orbs may have been sent anyway.
- **Inspect Discord Profile & Badges**: lists the badges on your profile and your progress on the level badges.
- **Tray icon (Linux desktops)**: while the main menu runs, an icon shows the account, whether its streamer runs and your badge progress, with **Stop stream** and **Quit BadgeMaxxer** in its menu. Set `BADGEMAXXER_NO_TRAY=1` to turn it off ([details](docs/linux.md#tray-icon)).
- **Server mode (Linux)**: the streamer runs 24/7 on a server or VPS, see [Server mode](#server-mode-linux).

## Menu

Move with the arrow keys (or k and j), Enter selects, Esc or q goes back (in the main menu it quits BadgeMaxxer).

| Menu option | What it does |
|---|---|
| Level up all | Game Variety and Streaming in one run, Game Time has its own menu |
| Game Time | Stand-in games on the Discord desktop app, Mobile Stand-ins in real time (no Discord app needed, Node.js 22 or newer), or the Endpoint run (no Discord app needed, by hand or every day) |
| Game Variety | Short sessions across many games |
| Streaming | Settings and start for a headless Go Live in a voice channel |
| Start Watcher | Opens the Watcher on an alt account in a new window or tab |
| Void Badge | Throws Orbs into the Void for the Void badge. It shows your Orb balance, asks how many (a number or `all`), then asks again with `Cancel` preselected. Thrown Orbs cannot be recovered |
| Inspect Discord Profile & Badges | Shows the badges on your profile |
| Manage Accounts > Switch Account | Use another saved account |
| Manage Accounts > Add Another Account | Log in with another Discord account and save it |
| Manage Accounts > Forget Account | Removes the chosen account everywhere: its BadgeMaxxer, Streamer and Game Time logins, their stored tokens and its Game Time progress. The GitHub login stays |
| Manage Accounts > Refresh Credentials & Cookie | One menu: refresh with the current token and cookie, enter a new token, fetch the cookies again or paste a cookie, then it refreshes the analytics token |
| Manage Accounts > Configure Executable Fingerprint | Optional, Windows only |
| Exit | Quit, after a short closing animation ([skip it](docs/troubleshooting.md#closing-animation)) |

## Game Time

Pick one of three modes in the **Game Time** menu. Discord counts at most 24h of Game Time a day, and nothing in this tool can lift that.

| Mode | What it does |
|---|---|
| Stand-ins (recommended) | Runs real stand-in games on the Discord desktop app of the same computer for hours. Not on a phone |
| Mobile Stand-ins | Plays one game at a time in real time through Discord's servers, with the account BadgeMaxxer uses. No Discord app needed, made for phones. Needs Node.js 22 or newer ([details](docs/android.md#mobile-stand-ins)) |
| Endpoint run | Sends 0.472h for each title of the detectable catalog, up to 24h a day (50 titles). No Discord app needed, it also works on a phone. BadgeMaxxer marks it `might not work`, Discord may not count it |

Step by step for your system: [Windows](docs/windows.md#game-time), [Linux](docs/linux.md#game-time), [macOS](docs/macos.md#game-time), [Android](docs/android.md#game-time)

### Endpoint run

- **Manual** runs today's batch now.
- **Auto** sets up a daily task (time of day, default 09:00), removes it, or shows its status. The task is called `BadgeMaxxer Game Time` in Windows Task Scheduler, the full task also runs on battery and runs late when the PC was off or asleep at that time. If Windows refuses the full task, a basic form is set up that does neither (see [Windows](docs/windows.md#game-time)). On a Linux desktop it is a cron line marked `# BadgeMaxxer Game Time`, so cron has to be installed and running: it checks every hour and opens a terminal window once the time has passed, also later that day when the computer was off at that time. On macOS and Android run Manual once a day, or start `--run` from your own scheduler.
- Each run reuses your saved token, fetches a fresh cookie (a saved `cf_clearance` is kept) and continues with the next titles after the last one sent. If a batch is refused, the run stops and the next one continues from that title. A `401` or `403` means the credentials need a refresh: use **Manage Accounts** > **Refresh Credentials & Cookie**. When every title has been sent once, it says so and you can remove the daily task.
- It needs a saved account token and a passed GitHub star and follow check, so run BadgeMaxxer once and log in first.
- Progress is kept in `GameTime/gametime_auto.json`, for this install and not for a Discord account: after you switch accounts the next run goes on after the last title sent, and the 24h a day count carries over. Only one run can be active at a time.

### Without the menu

For your own scheduler or a quick check, start `GameTime/GameTime.py` with the Python that runs BadgeMaxxer. Windows (PowerShell):

```powershell
py -3 "$env:USERPROFILE\BadgeMaxxer\GameTime\GameTime.py" --run
```

Linux, macOS and Android:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/GameTime/GameTime.py --run
```

| Option | Meaning |
|---|---|
| `--run` | Run today's batch now (the default) |
| `--install` | Create the daily task |
| `--remove` | Delete the daily task |
| `--status` | Show progress and whether the daily task exists |
| `--at HH:MM` | Start time for `--install` (default 09:00) |
| `--due HH:MM` | Used by the Linux cron line: exit code 0 when that time has passed, hours are left for today and no run was started today |

Exit codes: 0 done, 1 failed, 2 wrong usage (or no daily task on this system), 3 another run is already active.

### Stand-ins

Runs the chosen games on the Discord desktop app of the same computer, the same time for every game or a different time for each. Levels: 1h (Dabbler), 3h (Regular), 10h (Grinder) or 24h (No-Lifer) per game, or custom hours up to 24, at least 10 minutes. **Quick** picks random games, 3 games for 10h each by default. For each game it copies a small harmless program into a temporary folder under the game's executable name and runs it. On Windows that program is built once with the `csc.exe` that ships with .NET Framework and kept as `lib/badgemaxxer_stub_<hash>.exe`, if that does not work it uses a system program.

The Discord desktop app has to run on that computer, logged in to the account you level. BadgeMaxxer starts it when it is closed. On Linux, start BadgeMaxxer without `sudo`, because Discord only sees the games of its own user. Stand-ins do not work on a phone (Termux), use **Mobile Stand-ins** or the Endpoint run there.

## Streaming

Streaming starts a real Go Live in a voice channel. The streamer runs in its own window and keeps going when you close BadgeMaxxer. Type `end` there, or press Ctrl+C, to stop it.

For stream time to count:

1. A second account or a friend must sit in the voice channel. Streaming alone in an empty channel is not counted. **Start Watcher** does this with your alt account. The alt must be in the server the stream runs in.
2. **Use data to improve Discord** and **Use data to personalize my Discord experience** must be on (User Settings > Data & Privacy). The streamer window tells you when one is off.

With **Auto** the streamer picks a voice channel in the BadgeMaxxer server, if the account is already in it. Watchers already sit there in a channel in Rotterdam and one in the US. It takes the channel nearer to you, or the other one when the nearer one is much fuller. It shows its pick in its `auto join:` line. It never joins a server for you. To use another channel, set it in the Streaming menu.

Where the streamer and the Watcher open:

- Windows: a new console window.
- Linux desktop: a new tab of the terminal BadgeMaxxer runs in (Konsole, GNOME Terminal, Ptyxis, WezTerm, kitty with remote control), otherwise a new window of your desktop's terminal. Set `TERMINAL` to always use a new window of that terminal.
- macOS: a new Terminal window. Started from another app (iTerm2, VS Code), macOS may ask whether that app may control Terminal. If you deny it, BadgeMaxxer prints the command and where to allow it.
- Inside tmux (Linux, macOS, Android, also over SSH): a new tmux window.
- Without a desktop and outside tmux (SSH on Linux or macOS, a Linux console, proot-distro Debian on Android): BadgeMaxxer prints the command, run it in a second terminal. The streamer started that way asks for the account token once.

Streaming needs a 64-bit system (x86_64 or arm64), Node.js 22.18 or newer and ffmpeg with libx264, BadgeMaxxer offers to install Node.js and ffmpeg. On Linux it needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer), so musl systems such as Alpine cannot stream. On macOS the stream has no sound. On Android it runs inside proot-distro Debian, not in plain Termux.

If this account already streams in another window or in the server mode, the main menu warns before it starts a second stream. To run the streamer around the clock on a server, see [docs/server.md](docs/server.md#what-it-does).

Everything about streaming and the Watcher: [docs/streaming.md](docs/streaming.md). Running the streamer by hand, with all its options: [Run the streamer by hand](docs/streaming.md#run-the-streamer-by-hand). How Auto picks and switches channels: [Auto join](docs/streaming.md#auto-join).

## Requirements

- Windows, Linux, macOS or Android (Termux). The fingerprint option is Windows only.
- Python 3.9 or newer. On Windows the installer installs Python 3.12 with winget if it finds none and winget exists (without winget it prints a message and stops), on macOS get it from python.org.
- On Linux: `curl` or `wget`, and Python with `venv` (on Debian and Ubuntu: `python3-venv`). `wl-copy`, `xclip` or `xsel` (on KDE Plasma the built-in Klipper also works) are optional, for copying the token snippet and the GitHub login code and for pasting with Ctrl+V in the token prompts. `secret-tool` is recommended so tokens go to the desktop keyring instead of a plaintext file (Debian and Ubuntu: `libsecret-tools`, Arch and Fedora: `libsecret`).
- `websockets` and `davey` (0.2.0 or newer) for the Watcher (voice and stream connection with DAVE encryption). The installers and Start Watcher install them if they are missing or too old. On Windows the Watcher needs 64-bit x86 Python 3.11 or newer, davey has no build for older Python or for Windows on ARM. davey has no build for Android either: the installer skips it in plain Termux, and the Watcher runs inside proot-distro Debian, where the ready-made package installs.
- `pillow` (optional): `Auto-type the code` at the GitHub login uses it and installs it when it is missing.
- `pyautogui` (optional): only for `Auto-type the code` at the GitHub login, installed the first time you pick **Yes**. On Linux it works through X11, and the label that follows the pointer also needs `tkinter`.
- `truststore` (Python 3.10 or newer, optional): certificates are checked through the system like in a browser. The installers add it.
- For Streaming: a 64-bit system (x86_64 or arm64), Node.js 22.18 or newer with `npm`, and a release build of `ffmpeg` with the libx264 encoder on PATH (development builds with a version like `N-129150` break the stream). When they are missing or too old, BadgeMaxxer offers to install them: winget or Chocolatey on Windows, your package manager on Linux (Node.js 24 from NodeSource on apt and dnf systems), Homebrew on macOS (Apple silicon, or an Intel Mac that already has Homebrew). It installs the two npm packages from `Streamer/package.json` into `Streamer/` on first use, and again when their versions change.
  - Fedora's `ffmpeg-free` and openSUSE's `ffmpeg` have no libx264: use ffmpeg from RPM Fusion or Packman.
  - Sound needs an ffmpeg with libzmq (the `azmq` filter) and libopus, without them the stream runs without sound. On macOS it always runs without sound.
  - The BadgeMaxxer card needs the `drawtext` filter and a bold font (Debian and Ubuntu: `fonts-dejavu-core`), otherwise the stream shows a test pattern.
  - On Linux x86_64 and arm64 the streamer needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer). musl systems such as Alpine cannot run it. Plain Termux cannot run it, use proot-distro Debian.

## What the installers do

Both download BadgeMaxxer, Game Time, the Watcher and the streamer, check them against the release's `SHA256SUMS` (see below), install the Python packages that are missing or too old (`websockets`, `davey` 0.2.0 or newer, and `truststore` on Python 3.10 or newer, packages already there are skipped), and start BadgeMaxxer in the same window. Your `session.json` is never overwritten. They do not install Node.js, BadgeMaxxer offers it when you first start Streaming.

- `install.ps1` (Windows) installs into `%USERPROFILE%\BadgeMaxxer` and uses your normal Python (`py -3`, `python` or `python3`), there is no virtual environment. If it finds no Python 3.9 or newer, it installs Python 3.12 with winget. Without winget it prints a message and stops.
- `install.sh` (Linux, macOS, Android) installs into `~/BadgeMaxxer`, with the Python packages in a virtual environment at `~/BadgeMaxxer/.venv`.
  - On Debian, Ubuntu and other apt systems it first installs the missing system packages (`python3`, `python3-venv`, `curl`, `ffmpeg`) with `sudo apt-get`. A Node.js older than 22.18 only gets a note. On other Linux distributions it installs no system packages.
  - On macOS it installs no system packages. If Node.js 22.18 or newer or ffmpeg is missing, it prints the `brew install` line for them. On an Intel Mac without Homebrew it points to nodejs.org and ffmpeg.org instead, because Homebrew no longer installs on Intel Macs.
  - In Termux it installs `python` and `curl` with pkg when they are missing, plus `python-ensurepip-wheels` when Python's bundled pip wheel is missing. It skips `davey` there.

## Verified installs

The installer pins to a release tag, downloads that release's `SHA256SUMS`, and checks every file against it before saving. A mismatch aborts the install and nothing is written.

To pin an exact version, or to read the installer before running it:

```powershell
$env:BADGEMAXXER_TAG = "v1.4.4"
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.4.4/install.ps1 -OutFile install.ps1
notepad install.ps1
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

`BADGEMAXXER_TAG` stays set in that PowerShell window, so later install commands there install the same version. Open a new window to get the latest one.

Four more variables change how BadgeMaxxer behaves: `BADGEMAXXER_NO_AUTOFILL` and `BADGEMAXXER_AUTOFILL_DELAY` ([GitHub code autofill](docs/troubleshooting.md#github-code-autofill)), `BADGEMAXXER_NO_CRT` ([Closing animation](docs/troubleshooting.md#closing-animation)) and, on Linux, `BADGEMAXXER_NO_TRAY` ([No tray icon on Linux](docs/troubleshooting.md#no-tray-icon-on-linux)).

On Linux, macOS and Android:

```sh
curl -fsSLO https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.4.4/install.sh
less install.sh
BADGEMAXXER_TAG=v1.4.4 sh install.sh
```

`install.sh` takes two options: `--server` sets up the [server mode](docs/server.md#install) instead of starting the main menu, `--no-start` only installs.

## Files

Installed:

| File | Purpose |
|---|---|
| `BadgeMaxxer.py` | The main tool and menu |
| `lib/secret_store.py` | Keeps tokens out of plaintext: Windows DPAPI, Linux desktop keyring, and the masked token prompt. The `lib/` folder must sit next to `BadgeMaxxer.py` |
| `lib/tray.py`, `lib/icon.png` | Linux only: the tray icon of the main menu and of the server mode |
| `lib/auto_install.py` | Installs Node.js and ffmpeg for Streaming when they are missing |
| `GameTime/GameTime.py` | Game Time menu, Endpoint run and daily task. Also runs on its own with `--run`, `--install`, `--remove` and `--status` |
| `GameTime/standins_login.py` | Discord login and account picker for Mobile Stand-ins started on their own (`GameTime/accounts/`) |
| `GameTime/StandIns.py` | Game Time Stand-ins: real games on the Discord desktop app |
| `GameTime/StandInsTermux.js` | Game Time Mobile Stand-ins (Node.js 22 or newer), started from the Game Time menu or on its own ([details](GameTime/README.md#mobile-stand-ins)) |
| `Watcher/stream_watcher.py` | Watcher entry point, for an alt account |
| `Watcher/watcher_voice.py` | Watcher voice websocket with UDP discovery and DAVE |
| `Watcher/watcher_common.py` | Watcher constants, redacted debug log, token storage |
| `Streamer/Streamer.js` | The Go Live streamer that Streaming opens in a new window |
| `Streamer/streamer_login.py` | Discord login and account picker for a streamer started by hand (`Streamer/accounts/`) |
| `Streamer/package.json` | Node packages for the streamer, with exact versions |
| `Server/server.py` | Linux only: the server mode, installed by `install.sh --server` ([guide](docs/server.md)) |
| `requirements.txt` | Python packages: `websockets`, `davey`, `truststore`. Only in the repo, the installers install these themselves |

Each folder has a short README: [GameTime](GameTime/README.md), [Server](Server/README.md), [Streamer](Streamer/README.md), [Watcher](Watcher/README.md).

Created while it runs:

| File | Purpose |
|---|---|
| `session.json` | Token, cookie, GitHub login, fingerprint, totals and Streaming settings (created on first run) |
| `session.json.broken-<time>` | A `session.json` that could not be read, moved aside, BadgeMaxxer then starts fresh |
| `data/games.json` | Cached games catalog from `cdn.discordapp.com/detectables/games.json`. Delete it to refresh. |
| `.venv/` | Linux, macOS and Android: the virtual environment with the Python packages (made by `install.sh`) |
| `GameTime/gametime_auto.json` | Progress of the Endpoint run for this install, created on its first run |
| `GameTime/gametime_auto.lock` | Keeps two Endpoint runs from overlapping while one is active |
| `GameTime/gametime_mobile_<account ID>.json` | Progress of Mobile Stand-ins for each account. `gametime_mobile_catalog.json` and `gametime_mobile_desktop.json` next to it are caches of the games catalog and of Discord's client version |
| `GameTime/accounts/<account ID>.json`, `<account ID>.state.json`, `.last` | Accounts saved for Mobile Stand-ins started on their own (`node StandInsTermux.js`), their progress, and the account used last time |
| `GameTime/gametime_run.cmd` | Windows only: the small starter that the daily task calls. Made when you set the task up, deleted by `--remove` |
| `lib/stubs/` | Temporary folders for Game Time stand-ins (in `~/Downloads` if `lib/` cannot be written) |
| `lib/badgemaxxer_stub_<hash>.exe` | Windows only: the small stand-in program that Stand-ins builds on first use with .NET's `csc.exe` |
| `Watcher/watcher_session.json` | Alt account token for the Watcher (created on first Watcher run) |
| `Watcher/watcher_debug.log` | The Watcher's debug log, without tokens |
| `Watcher/watcher_support.json` | Remembers every alt account the Watcher already tried to join the help server with. Delete it to try again |
| `Watcher/Alt-BiSa-<id>.json.bak` | The alt's own bio and status while the Watcher shows the BadgeMaxxer ones, one file per alt. Deleted once they are back |
| `Watcher/Restore-profile.py` | Puts a saved bio and status back by hand after a crash. Deletes itself when no backup is left |
| `Streamer/node_modules/`, `Streamer/package-lock.json` | The streamer's npm packages, installed on the first Streaming start |
| `Streamer/streamertoken_handoff.json` | BadgeMaxxer's token for the streamer, for two minutes at most (see Notes) |
| `Streamer/accounts/<account ID>.json`, `.last` | Accounts added in the streamer's own account list, and the account used last time (see Notes) |
| `Streamer/streamertoken2.json` | Account token for the streamer, only when its account list could not open and it asked for the token (see Notes) |
| `Streamer/streamer_stats.json` | Hours and sessions streamed, shown in the main menu and used by Streaming when Discord's badge progress cannot be read |
| `Streamer/streamer_debug.log` | Everything the streamer logs, also the technical lines, without tokens (`.1` holds the previous 5 MB) |
| `Streamer/assets/video.mp4` | Optional, you put it there: a video that loops under the BadgeMaxxer card |

Everything in this table is in `.gitignore`. Some of these files hold tokens: never share or commit them.

## Notes

- `session.json` and `Watcher/watcher_session.json` keep the Discord tokens, cookie, analytics token, GitHub token and fingerprint encrypted with Windows DPAPI (tied to your Windows user) or in the Linux desktop keyring (needs `secret-tool` from libsecret). On Windows the files are also locked to your user with an ACL. Without `secret-tool` on Linux, and always on macOS and Android, they are stored in plaintext with mode 0600 and a warning. Old plaintext files are migrated on the next start. This does not stop a program already running as you from asking for the secrets.
- The GitHub login is only used to check your star and follow, and requests no scopes (public read only). To revoke it, remove the app under GitHub Settings > Applications.
- `Streamer/streamertoken2.json` holds the streamer's token in plaintext (mode 0600 on Linux and macOS, locked to your user on Windows). Streaming from BadgeMaxxer normally does not create it: BadgeMaxxer leaves its token in `Streamer/streamertoken_handoff.json`, which `Streamer.js` reads and deletes on start (BadgeMaxxer removes it after two minutes, or when it exits, if the streamer never started). If that hand-off is missing or its token is rejected, or you run the printed command yourself, the streamer shows its account list instead. Accounts added there are kept in `Streamer/accounts/`, protected like `session.json`. Only when that list cannot open does the streamer ask for the token itself and save it in `Streamer/streamertoken2.json`, the next time the list opens it becomes a saved account and the file is deleted.
- While BadgeMaxxer runs, the Discord desktop app on the same computer shows what it is doing in your Discord status (Rich Presence), but only when that app is logged into the same account as BadgeMaxxer. Otherwise BadgeMaxxer leaves your status alone.
- On every start BadgeMaxxer checks your server list and joins the BadgeMaxxer help server if the account is not in it, the Watcher tries it once per account. Discord may want a captcha, which opens in your browser. Where no browser can open (SSH, Termux, proot-distro), they print the invite to join by hand and go on. BadgeMaxxer, the Watcher and the streamer fetch current Discord client properties from `cordapi.dolfi.es`.
- `CERTIFICATE_VERIFY_FAILED` on Windows: open https://github.com once in your browser so Windows downloads the missing root certificate, run the installer again to get `truststore`, or turn off HTTPS scanning in your antivirus.
- If the stream keeps restarting or the streamer stops with "the stream failed within a minute 5 times in a row", check the `[ffmpeg]` lines and run `ffmpeg -version`: a development build (version `N-...`) is the usual cause, install a release build.
- `FFMPEG_PATH` points BadgeMaxxer and the streamer to an ffmpeg that is not on PATH, BadgeMaxxer passes it on to the streamer window. If it points to something that does not run, Streaming stops with `FFMPEG_PATH points to <value>, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again`.
- When you ask for help in the Discord server, send `Streamer/streamer_debug.log` or `Watcher/watcher_debug.log`. Both are written without tokens.

## Maintainer notes

- The Watcher needs all three files in `Watcher/` and `lib/secret_store.py` one folder up. `Streamer/Streamer.js`, `Streamer/streamer_login.py`, `Streamer/package.json`, `GameTime/GameTime.py`, `GameTime/standins_login.py`, `GameTime/StandIns.py` and `GameTime/StandInsTermux.js` must also be in the release. A release must contain every installed file in `SHA256SUMS`, or the installers stop with "no checksum listed".
- The release workflow checks that `FILES` in install.sh, `$Files` in install.ps1, SHA256SUMS and the repo's `.py`/`.js` files agree, and stops before uploading anything if not. A new `.py`/`.js` file must go into both lists (or be excluded in the `git ls-files` line of that check). A release whose check failed has no installers and no `SHA256SUMS`, and running the job again does not help: fix the lists, then move the tag to the fixed commit or publish a new release.

## Contributors

<div align="center">
<table>
  <tr>
    <td align="center" width="140">
      <a href="https://discord.com/users/1065604516399026176"><img src="https://cdn.discordapp.com/avatars/1065604516399026176/43d51cebe305c472263d01a60a37b9a6.webp?size=1536" width="100" height="100" alt="literally.shadow"></a><br>
      <sub><b>literally.shadow</b></sub>
    </td>
    <td align="center" width="140">
      <a href="https://discord.com/users/722068753617125466"><img src="https://cdn.discordapp.com/avatars/722068753617125466/8560f8b26a5f59636a9e3d465a865fa1.webp?size=1280" width="100" height="100" alt="rockykln"></a><br>
      <sub><b>rockykln</b></sub>
    </td>
    <td align="center" width="140">
      <a href="https://discord.com/users/1003968507517607976"><img src="https://cdn.discordapp.com/avatars/1003968507517607976/fd40a69b246901bd7b68dc37a8612745.webp?size=1280" width="100" height="100" alt="wept"></a><br>
      <sub><b>wept</b></sub>
    </td>
  </tr>
</table>
</div>

<div align="center">

<sub>Made by <a href="https://github.com/ItzMeShadow999">ItzMeShadow999</a></sub>

</div>

<sub><sub><sub><sub><sub><b>Credits</b></sub></sub></sub></sub></sub>
<br>
<sub><sub><sub><sub><sub>BadgeMaxxer is built on the discord-badge-spoofer by revere-group</sub></sub></sub></sub></sub>
