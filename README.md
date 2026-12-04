<div align="center">

<p align="center">&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<img src="https://github.com/ItzMeShadow999/My-assets/blob/main/Mxx.png?raw=true" alt="BadgeMaxxer" width="240" /></p>

# BadgeMaxxer

**Discord badge leveling: Go Live stream time, game time and game variety.**

<p align="center">
  <img src="https://img.shields.io/badge/python-3.9%2B-EDCB40?style=for-the-badge&logo=python&logoColor=white&labelColor=1a1a1a" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20Android-EDCB40?style=for-the-badge&labelColor=1a1a1a" alt="Windows | Linux | Android" />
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

## Features

- **Game Time**: two ways to send playtime, and Discord counts at most 24h of it a day. The **Endpoint run** (recommended) sends the whole detectable catalog title by title, 0.472h each, with no Discord app needed. Run it by hand, or set up a daily task (Windows Task Scheduler or Linux cron) that continues where the last run stopped. **Stand-ins** run a few real stand-in games on the Discord desktop app for hours, and default to 3 games for 10h each. See [Game Time](#game-time).
- **Game Variety**: the whole detectable catalog, short sessions. Defaults to all titles for 1h each.
- **Streaming**: real Go Live run by `Streamer/Streamer.js` (Node.js) in its own window. The stream shows a BadgeMaxxer card, or `Streamer/assets/video.mp4` with the card on top if you put a video there. The Streaming menu shows your Streaming tier and keeps the stream settings for the account: stream for a set time (to the next tier, until you stop it, or a number of minutes), or in rounds of hours on and a break (three fixed ones, or your own). The voice channel is Auto unless you enter a channel ID or link there or pick one of your servers. Start streaming opens the streamer with them. For a set time it first asks how long, the streamer itself asks nothing.
- **Level up all**: asks for Game Variety and Streaming up front, then runs them in order. Streaming goes to the next tier with the break and the voice channel from the Streaming menu. Game Time is not part of it, run it from its own menu.
- **Inspect Profile**: lists the badges currently on your account.
- **HypeSquad Picker**: joins or leaves a HypeSquad house (Bravery, Brilliance, Balance) with the same account.

## Requirements

- Python 3.9 or newer
- Windows or Linux (the fingerprint option is Windows only)
- On Linux: `curl` or `wget`, and Python with `venv` (on Debian and Ubuntu: `python3-venv`). `wl-copy`, `xclip` or `xsel` (on KDE Plasma the built-in Klipper also works) are optional, for copying the token snippet and the GitHub login code and for pasting with Ctrl+V in the token prompts. `secret-tool` is recommended so tokens go to the desktop keyring instead of a plaintext file (Debian and Ubuntu: `libsecret-tools`, Arch and Fedora: `libsecret`).
- `websockets` and `davey` (0.2.0 or newer) for the Watcher (voice and stream connection with DAVE encryption). The installers and BadgeMaxxer install them for you if missing.
- `pillow` (optional): the HypeSquad picker shows its house icons with it, on 24-bit color terminals, and installs it on its first start. Without it the picker runs without icons.
- `truststore` (Python 3.10 or newer, optional): certificates are checked through the system like in a browser. The installers add it.
- For Streaming: Node.js 22.18 or newer with `npm`, and a release build of `ffmpeg` on PATH (development builds with a version like `N-129150` break the stream). BadgeMaxxer offers to install Node.js and ffmpeg if they are missing, and installs the two npm packages from `Streamer/package.json` into `Streamer/` on first use. On x86_64 Linux the streamer needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer).

## Quick run

PowerShell:

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

This downloads BadgeMaxxer, Game Time, the Watcher, the streamer and the HypeSquad picker into `%USERPROFILE%\BadgeMaxxer`, installs the Python packages that are missing (packages you already have are skipped), and starts it. Your `session.json` is never overwritten.

Linux:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

This downloads BadgeMaxxer, Game Time, the Watcher, the streamer and the HypeSquad picker into `~/BadgeMaxxer`, installs the Python packages that are missing into a virtual environment at `~/BadgeMaxxer/.venv` (packages already there are skipped), and starts it. Your `session.json` is never overwritten. On Debian and Ubuntu it first installs missing system packages (`python3-venv`, `curl`, `nodejs`, `npm`, `ffmpeg`) with `sudo apt-get`. The Watcher and the streamer open in a new tab of the terminal BadgeMaxxer runs in (tmux, Konsole, GNOME Terminal, Ptyxis, WezTerm, kitty with remote control), otherwise in a new window of your desktop's terminal. Set `TERMINAL` to always use a new window of that terminal.

On Android, run the Linux command in Termux. Plain Termux cannot run the streamer, so for Streaming install `proot-distro` Debian and run the command inside it. Game Time Stand-ins need the Discord desktop app on the same device and do not work on a phone. The Game Time Endpoint run needs no Discord app.

### Update

Close BadgeMaxxer, the Watcher and the streamer, then run the install command again. It replaces the program files with the latest release and keeps your logins, settings and streamed hours.

### Verified installs

The installer pins to a release tag, downloads that release's `SHA256SUMS`, and checks every file against it before saving. A mismatch aborts the install and nothing is written.

To pin an exact version, or to read the installer before running it:

```powershell
$env:BADGEMAXXER_TAG = "v1.3.10"
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.3.10/install.ps1 -OutFile install.ps1
notepad install.ps1
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

On Linux:

```sh
curl -fsSLO https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.3.10/install.sh
less install.sh
BADGEMAXXER_TAG=v1.3.10 sh install.sh
```

## Usage

```bash
python BadgeMaxxer.py
```

On Linux, run it with the Python from the installer's virtual environment:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

On first run it asks for your account token and a cookie (pasted, or fetched automatically), then saves them to `session.json` next to the script. Use **Refresh Credentials & Cookie** in the menu to update them later.

| Menu option | What it does |
|---|---|
| Level up all | Game Variety and Streaming in one run, Game Time has its own menu |
| Game Time | Endpoint run (daily or by hand) or long sessions on a few real stand-in games |
| Game Variety | Short sessions across many games |
| Streaming | Settings and start for a headless Go Live in a voice channel |
| Start Watcher | Opens the Watcher on an alt account in a new window |
| HypeSquad Picker | Joins or leaves a HypeSquad house |
| Inspect Discord Profile & Badges | Shows the badges on your profile |
| Refresh Credentials & Cookie | Updates cookie and analytics token |
| Configure Executable Fingerprint | Optional, Windows only |
| Exit | Quit |

## Game Time

Pick one of two modes in the **Game Time** menu. Discord counts at most 24h of Game Time a day, and nothing in this tool can lift that.

| Mode | What it does |
|---|---|
| Endpoint run (recommended) | Sends 0.472h for each title of the detectable catalog, up to 24h a day. No Discord app needed |
| Stand-ins | Runs real stand-in games on the Discord desktop app for hours |

### Endpoint run

- **Manual** runs today's batch now.
- **Auto** sets up a daily task (time of day, default 09:00) in Windows Task Scheduler or Linux cron. Each run fetches a fresh cookie, continues with the next titles and stops when every title has been submitted once. Remove the task from the same menu.
- It needs a saved account token and a passed GitHub star and follow check, so run `BadgeMaxxer.py` once and log in first.
- Progress is kept in `GameTime/gametime_auto.json`, and only one run can be active at a time.

You can also run it without the menu, for example from your own scheduler:

```bash
python GameTime/GameTime.py --run
```

| Option | Meaning |
|---|---|
| `--run` | Run today's batch now (the default) |
| `--install` | Create the daily task |
| `--remove` | Delete the daily task |
| `--status` | Show progress and whether the daily task exists |
| `--at HH:MM` | Start time for `--install` (default 09:00) |

### Stand-ins

Runs the chosen games on the Discord desktop app of the same device, the same time for every game or a different time for each. Levels: 1h (Dabbler), 3h (Regular), 10h (Grinder) or 24h (No-Lifer) per game, or custom hours up to 24. The default is 3 games for 10h each. On Linux, start BadgeMaxxer without `sudo`, because Discord only sees the games of its own user. The Mobile choice in this menu no longer counts, because Discord patched the endpoint it used.

## Streaming requirements

For stream time to count:

1. A second account or a friend must sit in the voice channel. Streaming alone in an empty channel is not counted.
2. **Use data to personalize my Discord experience** must be on (User Settings > Data & Privacy).

The streamer picks the voice channel itself (**auto**): it tries the voice channels listed under `autoJoin` in `Streamer.js` server by server in the listed order, the channels of one server in a random order. The last one is in the BadgeMaxxer server, where a Watcher already sits. It takes the first one the account can see, join and go live in, and only in servers the account is already in. It never joins a server for you. If it cannot join a channel 5 times or the stream does not start there 3 times in a row, it moves on to the next one. A channel set with `--channel` is never left.

Started on its own, `node Streamer.js` asks for the mode (Enter alone takes 10 hours on, 30 min break) and the duration. With `--mode` it asks nothing, a missing or wrong value stops it with a message (Streaming in BadgeMaxxer starts it this way):

| Option | Meaning |
|---|---|
| `--mode N` | 1 = stream for a set time, 2 = 1 hour on and 15 min break, 3 = 2 hours on and 15 min break, 4 = 10 hours on and 30 min break, 5 = your own rhythm |
| `--minutes N` | mode 1: minutes to stream, 0 = until you stop it (the default) |
| `--break M` | mode 1: break in minutes after 10 counted hours (default 60). Mode 5: break after each round. 15 or more |
| `--hours H` | mode 5: hours per round, 0.25 to 10 |
| `--channel ID` | a voice channel id or link instead of auto |
| `--debug` | also show the technical lines in the window (Debug log in the Streaming menu of BadgeMaxxer). They always go to `Streamer/streamer_debug.log`, without tokens, for when you ask for help |

## Files

| File | Purpose |
|---|---|
| `BadgeMaxxer.py` | The main tool and menu |
| `lib/secret_store.py` | Keeps tokens out of plaintext: Windows DPAPI, Linux desktop keyring, and the masked token prompt. The `lib/` folder must sit next to `BadgeMaxxer.py` |
| `lib/auto_install.py` | Installs Node.js and ffmpeg for Streaming when they are missing |
| `HypeSquad/HypeSquad_Picker.py` | The HypeSquad house picker, started from the menu |
| `GameTime/GameTime.py` | Game Time menu, Endpoint run and daily task. Also runs on its own with `--run`, `--install`, `--remove` and `--status` |
| `GameTime/StandIns.py` | Game Time Stand-ins: real games on the Discord desktop app |
| `GameTime/gametime_auto.json` | Progress of the Endpoint run, created on its first run |
| `GameTime/gametime_auto.lock` | Keeps two Endpoint runs from overlapping while one is active |
| `lib/badgemaxxer_stub_*.exe` | Small stand-in program that Stand-ins builds on first use on Windows |
| `Watcher/stream_watcher.py` | Watcher entry point, for an alt account |
| `Watcher/watcher_voice.py` | Watcher voice websocket with UDP discovery and DAVE |
| `Watcher/watcher_common.py` | Watcher constants, redacted debug log, token storage |
| `Streamer/Streamer.js` | The Go Live streamer that Streaming opens in a new window |
| `Streamer/package.json` | Node packages for the streamer, with exact versions |
| `requirements.txt` | Python packages: `websockets`, `davey`, `truststore` |
| `session.json` | Token, cookie, fingerprint and totals (created on first run) |
| `Watcher/watcher_session.json` | Alt account token for the Watcher (created on first Watcher run) |
| `Watcher/watcher_support.json` | Remembers that the Watcher's account already joined the help server |
| `Streamer/streamertoken2.json` | Account token for the streamer, only when you start `Streamer.js` yourself (Streaming in BadgeMaxxer passes its own token) |
| `Streamer/streamer_stats.json` | Hours and sessions streamed, shown in the main menu and used by Streaming when Discord's badge progress cannot be read |
| `data/games.json` | Cached games catalog from `cdn.discordapp.com/detectables/games.json`. Delete it to refresh. |

## Notes

- Badge progress usually syncs within 24 to 48 hours.
- `session.json` and `Watcher/watcher_session.json` keep the Discord tokens, cookie, analytics token, GitHub token and fingerprint encrypted with Windows DPAPI (tied to your Windows user) or in the Linux desktop keyring (needs `secret-tool` from libsecret). On Windows the files are also locked to your user with an ACL. Without `secret-tool` on Linux they fall back to plaintext with mode 0600 and a warning. Old plaintext files are migrated on the next start. This does not stop a program already running as you from asking for the secrets. Never share or commit these files.
- The GitHub login is only used to check your star and follow, and requests no scopes (public read only). To revoke it, remove the app under GitHub Settings > Applications.
- `Watcher/watcher_session.json`, `Watcher/watcher_debug.log` and `Watcher/watcher_support.json` are git-ignored. Do not commit them.
- `Streamer/streamertoken2.json` holds the streamer's token in plaintext (mode 0600 on Linux, locked to your user on Windows). Streaming from BadgeMaxxer normally does not create it: BadgeMaxxer leaves its token in `Streamer/streamertoken_handoff.json`, which `Streamer.js` reads and deletes on start (BadgeMaxxer removes it after two minutes, or when it exits, if the streamer never started). If that hand-off is missing or its token is rejected, the streamer asks for the token and saves it there. Both are git-ignored, never share or commit them.
- On every start BadgeMaxxer checks your server list and joins the BadgeMaxxer help server if the account is not in it, the Watcher joins it once per account (a captcha may open in the browser). Both fetch current Discord client properties from `cordapi.dolfi.es`.
- `CERTIFICATE_VERIFY_FAILED` on Windows: open https://github.com once in your browser so Windows downloads the missing root certificate, run the installer again to get `truststore`, or turn off HTTPS scanning in your antivirus.
- If the stream keeps restarting or the streamer stops with "the stream failed within a minute 5 times in a row", check the `[ffmpeg]` lines and run `ffmpeg -version`: a development build (version `N-...`) is the usual cause, install a release build.
- The Watcher needs all three files in `Watcher/`. `Streamer/Streamer.js`, `Streamer/package.json`, `GameTime/GameTime.py` and `GameTime/StandIns.py` must also be in the release. A release must contain every installed file in `SHA256SUMS`, or the installers stop with "no checksum listed".

## Disclaimer

This tool uses a user token and sends generated telemetry and streaming activity, which violates Discord's Terms of Service. Accounts using it can be banned. Use a throwaway account, at your own risk. This project is not affiliated with Discord.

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
