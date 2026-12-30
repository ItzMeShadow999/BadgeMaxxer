# Streaming and the Watcher

BadgeMaxxer levels the Streaming badge with a real Go Live stream. Two small programs do the work:

- The **streamer** (`Streamer/Streamer.js`, Node.js) logs in with your account, joins a voice channel and goes live. It runs in its own window.
- The **Watcher** (`Watcher/stream_watcher.py`, Python) logs in with a second account (your alt), joins the same voice channel and watches the stream, so the time counts.

This page is the same for every system. Install steps per system: [Windows](windows.md#streaming), [Linux](linux.md#streaming), [macOS](macos.md#streaming), [Android](android.md#streaming). Error messages: [Problems](troubleshooting.md).

## How streaming counts

For the Streaming badge to move, two things must be true:

1. **Someone else is in the voice channel.** That is your alt with the [Watcher](#watcher), or a friend. Streaming alone in an empty channel counts nothing.
2. **Both Data & Privacy settings are on** for the account that streams (the account BadgeMaxxer uses). In the Discord app open **User Settings > Data & Privacy** and turn on:
   - **Use data to personalize my Discord experience**
   - **Use data to improve Discord**

The streamer checks both settings at every start. It never changes them for you. If one is off, the streamer window shows:

```
consent · OFF: usage_statistics (streaming badge progress will not count)
consent · turn on User Settings > Data & Privacy > Use data to improve Discord, then start again
```

In that line `personalization` means "Use data to personalize my Discord experience" and `usage_statistics` means "Use data to improve Discord". Turn the setting on, then stop the streamer and start it again.

The streamer counts time only while the stream is live and at least one other person or account is in the channel. You see it in the status line:

- `LIVE (1 viewer) · 00h:12m:30s counted` means time counts.
- `LIVE (0 viewers, hours paused)` means nobody else is there and nothing counts.

Discord usually shows the counted time on your badge within 24 to 48 hours.

## Requirements

For the streamer:

- **A 64-bit device**: x86_64 (x64) or arm64. The streamer's video and WebRTC modules have no 32-bit builds. On a 32-bit system BadgeMaxxer stops before it installs anything: `the streamer needs a 64-bit system (x86_64 or arm64), this one is <arch>`.
- **Node.js 22.18 or newer**, with npm.
- **ffmpeg with the libx264 encoder**, a release build (a version like `7.1` or `8.0`). Development builds (version `N-…`) usually break the stream.
- **Linux on x86_64 and arm64: glibc 2.38 or newer.** That is Debian 13, Ubuntu 24.04, Fedora 39 or newer. Debian 12 and Ubuntu 22.04 cannot stream. musl systems such as Alpine cannot stream either, BadgeMaxxer stops there with `the streamer does not run on musl systems such as Alpine (its video library needs glibc), use a glibc distro like Debian 13 or Ubuntu 24.04`.
- **Android: only inside proot-distro Debian.** Plain Termux cannot run the streamer. proot-distro Debian is a second, separate BadgeMaxxer install. See [Android](android.md#streaming).
- **macOS streams without sound**, because the streaming library sends its sound through a random local address like 127.45.6.7 and macOS only allows 127.0.0.1. The window says `ffmpeg · streaming without sound on macOS`.

You do not have to check this yourself. When you pick **Start streaming**, BadgeMaxxer checks everything, offers to install Node.js and ffmpeg when they are missing or too old, and installs the streamer's two npm packages into `Streamer/`.

For the Watcher: the Python packages `websockets` and `davey` 0.2.0 or newer. The installers add them, and Start Watcher installs or updates them when needed. On Windows the Watcher needs 64-bit x86 Python 3.11 or newer. On Android it runs inside proot-distro Debian.

### What BadgeMaxxer installs

When it asks **Install now?** and you pick **Yes, install automatically**:

| System | Node.js | ffmpeg |
|---|---|---|
| Windows | Node.js LTS with winget (or Chocolatey) | `Gyan.FFmpeg` with winget (or `ffmpeg` with Chocolatey) |
| Debian, Ubuntu | Node.js 24 from NodeSource (the system's own `nodejs` is too old) | `ffmpeg` with apt (the installer adds it already) |
| Fedora | Node.js 24 from NodeSource | `dnf install ffmpeg` gives Fedora's `ffmpeg-free`, which has no libx264. Install ffmpeg from RPM Fusion instead |
| openSUSE | `nodejs24` and `npm24` with zypper | openSUSE's own `ffmpeg` has no libx264. Install ffmpeg from Packman instead |
| Arch | `nodejs` and `npm` with pacman | `ffmpeg` with pacman |
| macOS | `brew install node` | `brew install ffmpeg` (needs Homebrew from https://brew.sh). On an Intel Mac without Homebrew, see [macOS: Intel Macs](macos.md#intel-macs) |
| Android | inside proot-distro Debian, like Debian | like Debian |

- Windows asks for administrator permission (UAC). Approve it, an installer window opens.
- On Linux it uses sudo (or pkexec or doas) and may ask for your password in the same terminal.
- On Arch the install runs `pacman -Syu`, which updates every package on the system.

The exact steps for RPM Fusion, Packman and Homebrew are in the guide for your system: [Linux](linux.md#streaming), [macOS](macos.md#streaming).

### Check by hand

Type these in a terminal (PowerShell on Windows, Terminal on Linux and macOS).

```
node --version
```

You should see `v22.18.0` or a higher number.

```
ffmpeg -hide_banner -encoders
```

The list must have a line with `libx264`. On Linux, check glibc:

```
ldd --version
```

The first line ends with the version, for example `ldd (Debian GLIBC 2.41-12+deb13u3) 2.41`. It must be 2.38 or higher.

If you want BadgeMaxxer and the streamer to use a certain ffmpeg, set the environment variable `FFMPEG_PATH` to its full path. BadgeMaxxer passes it on to the streamer window, and the printed command for running it by hand includes it. If it points to something that does not run, Streaming stops before it installs anything:

```
✗ streamer · FFMPEG_PATH points to /opt/ffmpeg/bin/ffmpeg, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again
```

## Start streaming

### Open the Streaming menu

1. Start BadgeMaxxer (see "Start BadgeMaxxer again" in the guide for your system).
2. In the main menu pick **Streaming**. Use the arrow keys and Enter. Esc or `q` goes back.
3. The top line shows your tier and what is left, for example:

   ```
   Streaming · Tier 3 Breakout · 25.0h streamed · Tier 4 Standout at 75h, 3,000 minutes to go
   ```

   If BadgeMaxxer cannot read the number from Discord, it shows the hours counted on this computer and adds `(from the hours counted here)`.

The menu has these rows. BadgeMaxxer saves your choices for the next time.

| Row | What it does |
|---|---|
| Start streaming | Opens the streamer with the settings below |
| Mode · … | How long, and in which rhythm |
| Voice channel · … | Auto, or a channel you pick |
| Break after 10h · 60 min | Only in the mode "Stream for a set time" |
| Hours and break · 2h on, 20 min break | Only in the mode "Own rhythm" |
| Debug log · off | `on` also shows the technical lines in the streamer window |
| Back to Main menu | |

### Pick a mode

Pick the **Mode** row. The modes:

| Mode | What it does |
|---|---|
| Stream for a set time, or until you stop it | Stops after the minutes you choose when you start, or runs until you stop it. After every 10 counted hours it takes a break (row **Break after 10h**, default 60 min) |
| 1 hour on, 15 min break, repeat | Runs until you stop it |
| 2 hours on, 15 min break, repeat | Runs until you stop it |
| 10 hours on, 30 min break, repeat | Runs until you stop it. This is the default |
| Own rhythm (you pick the hours and the break) | Row **Hours and break**: 0.25 to 10 hours per round, a break of 15 to 525600 minutes |

Good to know:

- The hours are counted hours. While nobody else is in the channel the round does not move on.
- Every start begins a new round at 0. Counted hours of the last run that your badge does not show yet move to the cut, and a lost connection moves the round there too. The cut still counts toward the hours of the round (10, or the hours of the mode), so a restart does not skip the break. It shrinks as the badge shows those hours, and goes back to zero after the break or when you type `release` in the streamer window (only in "Stream for a set time").

The break and hour rows ask for a number, for example:

```
Break after 10h in minutes, 15 to 525600 [60]:
```

Type a number and press Enter. Enter alone keeps the value in brackets.

### Pick the voice channel

Pick the **Voice channel** row. BadgeMaxxer says: `Auto picks the BadgeMaxxer server's Watcher channel nearest to you, if this account is in that server. It never joins a server for you.`

- **Auto (recommended)**: the streamer picks the channel itself. See [Auto join](#auto-join).
- **Channel ID or link...**: paste a voice channel ID (17 to 21 digits) or a link like `https://discord.com/channels/<server ID>/<channel ID>`. In Discord, right-click the voice channel and pick **Copy Link**. For **Copy Channel ID** turn on Developer Mode first (User Settings > Advanced > Developer Mode). Enter alone keeps the current channel.
- **Pick from your servers...**: shows your servers, then the voice channels in the one you pick. Stage channels show `(stage)`. The BadgeMaxxer server comes first, marked `Recommended`. In it you only pick `Streaming`, which is the same as Auto: the streamer takes the Watcher channel nearest to you, see [Auto join](#auto-join).
- **Back**

A channel you pick yourself is never switched, only a move by someone else changes it. Your alt with the Watcher, or your friend, must be in the same server.

### Start

1. Pick **Start streaming**.
2. Only in the mode "Stream for a set time" BadgeMaxxer asks **How long?**:
   - **Until the next tier (3,000 min)**, only when there is a next tier.
   - **Until I stop it**
   - **Custom minutes...**, then `Minutes that count for the badge, 1 to 525600 [...]:`
   - **Back**

   These are counted minutes: time while someone else is in the channel.
3. BadgeMaxxer checks what the streamer needs (see [Requirements](#requirements)). If something is missing it says, for example:

   ```
   ! streamer · missing or too old on this system: node, ffmpeg. Installing them needs administrator/root rights.
   ```

   On macOS the second sentence is `BadgeMaxxer installs them with Homebrew.` Pick **Yes, install automatically**, or **No, I will install them myself**.
4. The first time, it downloads the streamer's npm packages into `Streamer/`. This takes a minute or two and needs the internet.
5. The streamer opens (see the next section), and BadgeMaxxer shows:

   ```
   ✓ streamer · opened in a new window with this account's token
   · Stream for a set time · 3,000 min to Tier 4 · voice channel Auto
   · The stream and its hour totals are handled in the streamer window.
   · Once it is live, use 'Start Watcher' in the main menu so the alt watches it.
   ✓ streamer · You can close this BadgeMaxxer window now, the stream keeps running in its own window.
   · Or press enter to go back to the main menu.
   ```

   Before the last two lines it waits a few seconds (`Waiting for the streamer to take the token`). If it says `Keep this window open until the streamer window shows 'logged in as', it still needs the token from here.`, wait for that line in the streamer window before you close BadgeMaxxer.

6. Press Enter to go back to the menu, or close the BadgeMaxxer window.
7. Wait until the streamer window shows `joined <server> / <channel>, going live`. Then start the [Watcher](#watcher), or ask your friend to join that channel.

You can use the other menus or exit BadgeMaxxer now. The streamer keeps running in its own window.

If you pick **Start streaming** again while the streamer of this account still runs, BadgeMaxxer says `already running for this account in its window, stop it there first (type end, then press enter to close it)`. Another account (after **Manage Accounts** > **Refresh Credentials & Cookie**) may start its own streamer.

If the same account already streams in another window, or in the [server mode](server.md#what-it-does) on this machine, BadgeMaxxer warns before it starts a second stream:

```
! streamer · this account already streams in another window (process 4242). Stop it there first.
· Two streams on one account get in each other's way and neither counts reliably.
```

For the server mode the first line is `this account already streams in the BadgeMaxxer server mode on this machine.`, followed by `Stop that stream first with: badgemaxxer stop`. It then asks `Stream anyway?`: **No, back to the Main menu** (the default) or **Yes, start a second stream**. Pick No, two streams of one account do not count reliably ([Troubleshooting](troubleshooting.md#already-streams-warning)).

To run the streamer around the clock on a Linux server or VPS, use the [server mode](server.md#what-it-does).

**Level up all** in the main menu can stream too. It uses "Stream for a set time" up to the next tier, with the break and the voice channel from the Streaming menu.

### Where the streamer window opens

The streamer and the Watcher open in the same way:

| Where BadgeMaxxer runs | The streamer opens in |
|---|---|
| Windows | a new window |
| Linux desktop, inside tmux | a new tmux window |
| Linux desktop, in Konsole, GNOME Terminal, Ptyxis, WezTerm or kitty | a new tab of that terminal (kitty only with remote control turned on, otherwise a new window) |
| Linux desktop, any other terminal | a new window of your desktop's terminal |
| Linux desktop with the `TERMINAL` variable set | always a new window of that terminal, also inside tmux. If that program is not installed: a new window of another terminal it finds, else it prints the command |
| macOS | a new Terminal window, also when BadgeMaxxer runs in iTerm2 or another app. Inside tmux: a new tmux window. Over SSH: see [No desktop](#no-desktop) |
| No desktop (SSH on Linux or macOS, Linux console, proot-distro Debian on Android) | inside tmux a new tmux window, otherwise BadgeMaxxer prints the command (see below) |

BadgeMaxxer tells you where it went, for example `opened in a new Konsole tab with this account's token` or `opened in a new Terminal window with this account's token`.

### macOS Terminal permission

If you run BadgeMaxxer in another app than Terminal (for example iTerm2 or the terminal in VS Code), macOS asks once whether that app may control Terminal. Allow it.

If you did not allow it, BadgeMaxxer shows:

```
✗ streamer · could not open a terminal window (macOS did not allow it, let the app you run BadgeMaxxer in control Terminal under System Settings > Privacy & Security > Automation)
```

and then the command to run by hand. To fix it:

1. Open **System Settings > Privacy & Security > Automation**.
2. Find the app you run BadgeMaxxer in and turn on **Terminal** below it.
3. Pick **Start streaming** again.

### No desktop

Over SSH (on Linux and on a Mac), on a Linux console or in proot-distro Debian, BadgeMaxxer cannot open a window. Outside tmux it prints the command instead:

```
! streamer · run it in another terminal, pick this account there once: cd "/home/you/BadgeMaxxer/Streamer" && /usr/bin/node Streamer.js --expect 123456789012345678 --mode 4 --channel auto
· Tip: start BadgeMaxxer inside tmux and it opens the streamer in a new tmux window by itself.
```

The Watcher prints its command the same way, without the tip and without `cd`.

1. Open a second terminal: a second SSH session, or on Android a new Termux session followed by `proot-distro login debian`.
2. Paste the whole command (for the streamer from `cd` to the end) and press Enter.
3. The streamer shows `Who is streaming today?` with the account BadgeMaxxer uses in it. Pick that account (not the alt) and press Enter. The next time it streams with that account without asking. The Watcher asks for the alt instead, see [Start the Watcher](#start-the-watcher).

Easier: start `tmux` first and BadgeMaxxer inside it. Then the streamer and the Watcher open as tmux windows by themselves, and they keep running when your SSH connection closes. In tmux, Ctrl+B then N switches to the next window. Install tmux with your package manager, for example inside Debian:

```
apt install tmux
```

## While it streams

### What the window shows

After the start the streamer window looks like this (your names, times and numbers differ):

```
  BadgeMaxxer  streamer
  ──────────────────────────────────────────────────────────
  logged in as yourname
  14:02:11  mode     │ 10 hours on, 30 min break, repeat · commands: end
  14:02:12  badge    │ streaming hours: 25
  14:02:12  ledger   │ counted this round 0.00h of 10h · badge 25
  14:02:12  voice    │ auto join: <server> / <channel>
  14:02:12  stream   │ 10 hours on, 30 min break, repeat · type end to stop (the other commands only work when streaming for a set time) · ctrl+c also works
  14:02:12  stream   │ settling 30s...
  ── stream 1 · 14:02:42 ─────────────────────────────
  14:02:42  voice    │ joining...
joined <server> / <channel>, going live
  14:02:50  stream   │ live: <server> / <channel> · key …
  14:03:00  stream   │ LIVE (1 viewer) · 00h:00m:10s counted · cap 0.00/10h (round 0.00h + cut 0.00h) · science on · watching 1
```

The `auto join:` line names the server and channel. Your alt or your friend must be in that server.

### The status line

Every 10 seconds the streamer prints one status line:

```
stream   · LIVE (1 viewer) · 00h:12m:30s counted · cap 3.71/10h (round 2.21h + cut 1.50h) · science on · watching 1
```

| Part | Meaning |
|---|---|
| `LIVE (1 viewer)` | The stream is live. Viewers are the other people and accounts in the channel or watching the stream |
| `00h:12m:30s counted` | Time counted since the stream last started |
| `cap 3.71/10h (round 2.21h + cut 1.50h)` | Hours that count toward the round: the counted hours of this round plus the cut, hours of earlier runs that the badge does not show yet. At 10 (or the hours of the mode) the streamer takes its break |
| `science on` | Discord took the start of the stream, time counts. `sending` or `waiting` means not yet |
| `watching 1` | Accounts that opened the stream itself, like the Watcher |

Other status lines:

| Line | Meaning |
|---|---|
| `LIVE (0 viewers, hours paused) · … · waiting for a viewer` | Live, but nobody else is there. Nothing counts |
| `starting stream · …` | In the voice channel, the stream is starting |
| `reconnecting · …` | Joining the voice channel again |
| `net · down 20s · left voice, rejoining when it is back · …` | No internet. It rejoins by itself |
| `break · back in 15 min` | Break between rounds (shown every 5 minutes) |

### Commands in the window

Click into the streamer window, type a command and press Enter.

| Command | Works in | What it does |
|---|---|---|
| `end` | every mode | Stops the stream cleanly, same as Ctrl+C |
| `duration` | Stream for a set time | Shows the set length and the minutes counted so far |
| `duration 90` | Stream for a set time | Stops after 90 counted minutes in this run |
| `duration +30` | Stream for a set time | Adds 30 minutes to the set length |
| `duration 0` | Stream for a set time | No limit, runs until you stop it |
| `release` | Stream for a set time | Sets the round and the cut back to zero and ends a running break. A new round starts |

In the other modes `duration` and `release` only answer `duration and release only work when streaming for a set time, in this mode only end works`.

The window shows the technical lines only when **Debug log** is `on` in the Streaming menu before you start (or when you start by hand with `--debug`), you cannot switch them on while it runs. They always go to `Streamer/streamer_debug.log`, with tokens hidden.

### Breaks

At the end of a round (in "Stream for a set time" after 10 counted hours, cut included) the streamer leaves the voice channel:

```
cap      · 2.00h counted, leaving voice. those hours now wait for the badge and do not count toward the next 2h. back at 16:20:05 (15 min break), the round starts at 0
stream   · break · back in 15 min
ledger   · break over, rejoining
```

Leave the streamer and the Watcher open. Both come back by themselves after the break.

If you stop during a break and start again, the rest of the old break is kept, but never longer than the break of the mode you start now.

### Lines you may see

| Line in the streamer window | What to do |
|---|---|
| `LIVE (0 viewers, hours paused)` | Start the [Watcher](#watcher), or ask a friend to join the channel |
| `consent · OFF: …` | Turn on the setting it names, see [How streaming counts](#how-streaming-counts) |
| `voice · your account is in a voice channel of <server> on another device, the stream starts when it leaves (one voice channel per server)` | Your account is in voice on your phone or in the Discord app in that server. Leave that voice channel there, the stream then goes on |
| `net · connection lost (…), leaving voice now` | Nothing. It rejoins when the internet is back |
| `stream · restarting in 4s` | Nothing. It restarts the stream |
| `the stream failed within a minute 5 times in a row (…), stopping` | Read the `[ffmpeg]` lines above it and run `ffmpeg -version`. A development build (`N-…`) is the usual cause. See [Problems](troubleshooting.md) |
| `ffmpeg · this ffmpeg is built without libzmq (no azmq filter) or libopus, streaming without sound` | Nothing needed. For sound use a full ffmpeg build |
| `ffmpeg · streaming without sound on macOS` | Normal on macOS |
| `feed · promo stamp skipped: no bold font found (Debian/Ubuntu: apt install fonts-dejavu-core)` | The stream shows a test pattern instead of the BadgeMaxxer card. Install the font for the card |
| `feed · promo stamp skipped: this ffmpeg has no drawtext filter` | Same result, the card is missing. Install an ffmpeg build that includes the `drawtext` filter (a full build, not a minimal one) |
| `ledger · another streamer window is streaming this account, its hours are not counted here` | Two streamer windows run for one account. Type `end` in one of them |
| `ledger · a streamer window in the other mode is streaming this account, its round stays there` | Two streamer windows run for one account, one in "Stream for a set time" and one in another mode. Type `end` in one of them |
| `cap · from the last run: 1.50h moved to cut (the badge has not shown them yet), the round starts at 0 · cut 1.50h of 10h` | Nothing. The hours of the last run still count toward this round until the badge shows them |
| `cap · disconnected (net-down): the round's 1.50h move to cut, the round restarts at 0 · cap: 1.50h of 10h` | Nothing. The connection dropped, the hours of the round still count toward the break |
| `error · the streamer library (…) could not read something Discord sent, Discord probably changed something on their side, the stream goes on …` and `error · the error: …` below it | Nothing at first. The stream goes on and restarts by itself if this broke it. If the line keeps coming back, update BadgeMaxxer, and report it with `Streamer/streamer_debug.log` if that does not help |
| `error · the streamer ran into an unexpected error, stopping` | Report it with the `the error: …` line below it and `Streamer/streamer_debug.log` |
| `gateway · discord does not accept the token any more (code 4004), stopping. …` | Discord reset the token. Get a new token, use **Manage Accounts** > **Refresh Credentials & Cookie** in BadgeMaxxer, start streaming again |

The streamer stops right at the start with one of these:

| Line | What to do |
|---|---|
| `this ffmpeg has no libx264 encoder, the stream needs it. …` | Install an ffmpeg with libx264, see [Requirements](#requirements) |
| `no voice channel to join, set one in BadgeMaxxer under Streaming` | Auto found no channel. Pick one in Streaming > Voice channel |
| `--channel: <ID> is not a voice channel this account can see, set another one in BadgeMaxxer under Streaming` | The channel you set is gone or hidden. Pick another one |
| `cannot read the badge progress, so there is no baseline. …` | Only in "Stream for a set time". Check the internet, or pick one of the repeat modes, they do not need it |
| `voice · giving up after 5 attempts` | It could not join the channel. Check that the account may join it, or pick another one |

More messages and fixes: [Problems](troubleshooting.md).

## Stop streaming

1. Click into the streamer window.
2. Type `end` and press Enter. Ctrl+C does the same. Press Ctrl+C a second time only if it hangs, then it stops at once without a clean end.
3. Wait a few seconds. It leaves the voice channel and prints a summary:

   ```
   stream   · ended · 01h:02m:10s (1.04h) counted streaming hours this run
   stream   · total claimed 12.50h over 9 sessions · round counter 1.04h of 10h · badge progression typically syncs within 24-48 hours
   ```

4. At `press enter to close this window` press Enter.

With a set time it stops by itself: `stream · 90 counted min done`, then `done` and the summary.

Other end lines:

| Line | Meaning |
|---|---|
| `ended · 00h:00m:05s counted streaming time this run` | Less than 10 seconds counted |
| `ended · nothing counted, nobody else joined the voice channel` | Nobody else was there. The next line says: `use Start Watcher in BadgeMaxxer, or have a friend join the voice channel, so someone watches the stream` |
| `ended · 0.00h counted (0 viewers were present, so hours were paused)` | The stream was live and somebody was in the voice channel, but no time was counted, for example because they left again within seconds or Discord did not accept the start (`science · started events were not accepted, trying again`). The next line says: `have an alt or friend sit in the voice channel so hours count` |
| `session ended` | It never went live |

Good to know:

- The main menu has no button to stop the streamer, and exiting BadgeMaxxer does not stop it either. On a Linux desktop with a [tray icon](linux.md#tray-icon), **Stop stream** in the tray menu ends this account's streamer window cleanly.
- In tmux, switch to the streamer window first (Ctrl+B then N), then type `end`.
- Linux and macOS: closing the streamer window stops it cleanly, like `end`. If the streamer is a tab in the same window as BadgeMaxxer, closing that whole window stops it too.
- Windows: use `end` or Ctrl+C. Closing the window can end it before it has finished. The streamer saves the counted time every 20 seconds, so the next start adds what was saved and says `recovered … from a run that did not shut down cleanly`.
- The Watcher keeps waiting for the next stream. [Stop it](#stop-the-watcher) as well when you are done.

## Watcher

The Watcher runs on a second Discord account, your alt. It joins the voice channel your main account streams in (muted) and watches the stream. Then the streamer shows `LIVE (1 viewer)` and the time counts.

It watches the account BadgeMaxxer is logged in with. It also finds a Go Live you start yourself in the Discord app on that account.

### What you need

- **A second Discord account (the alt).** Not the account BadgeMaxxer uses.
- **The alt must be in the server the stream runs in.** With Auto, the streamer window names it in the `auto join:` line.
- **The alt's token.** Get it the same way as the token of your main account (see "First start" in the guide for your system), but logged in as the alt. A private browser window helps. Close it when you are done, but do not log out: logging out makes the token invalid.
- **The Python packages `websockets` and `davey` 0.2.0 or newer.** Start Watcher installs or updates them before it opens the window.
- **Windows: 64-bit x86 Python 3.11 or newer.** With older Python, BadgeMaxxer says `the Watcher needs Python 3.11 or newer on Windows (davey has no build for older Python)`. On a Windows on ARM PC with ARM Python it says `the Watcher needs 64-bit x86 Python on Windows (davey has no build for Windows on ARM)`, see [Troubleshooting](troubleshooting.md#watcher-on-windows-on-arm).
- **Android: run the Watcher inside proot-distro Debian** too, or on another device. `davey` has no Android build, so in plain Termux Start Watcher says `the Watcher does not run in plain Termux (davey has no Android build), run it inside proot-distro Debian like the streamer`.

### Start the Watcher

1. Start streaming first. Wait until the streamer window shows `joined <server> / <channel>, going live`.
2. In BadgeMaxxer's main menu pick **Start Watcher**.
3. The Watcher opens where the streamer opens (see [the table](#where-the-streamer-window-opens)). BadgeMaxxer shows:

   ```
   ✓ watcher · opened in a new window, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)
   ```

4. In the Watcher window it asks `Choice [1/2]:`. `1` (or Enter alone) logs the alt in with its email and password, also with a 2FA code. `2` asks `Alt account token:`: paste the alt's token and press Enter. It shows one `*` per character. Paste with Ctrl+V, Ctrl+Shift+V or a right click. Ctrl+C at either question stops with `No token provided.`
5. The Watcher logs in, finds the stream and watches it:

   ```
   [14:05:10] Logged in as youralt (234567890123456789)
   [14:05:10] Target is in voice channel 345678901234567890 (server 456789012345678901), streaming.
   [14:05:11] Attempt 1/8: joining voice channel (muted).
   [14:05:16] Requesting to watch the stream.
   ...
   [14:05:19] NOTE: the bio and status are temporary. They go back to normal when the watcher stops.
   [14:05:19] NOTE: if they do not (crash, closed window), run Restore-profile.py: .venv/bin/python Watcher/Restore-profile.py
   [14:05:19] Watching the stream. Press Ctrl+C to stop.
   ```

   Where the `...` is, a `Profile` block shows what it changed on the alt, see [The alt's bio and status](#the-alts-bio-and-status).

6. Leave the Watcher window open.

Next time it uses the saved token and says `Alt account token loaded from watcher_session.json.`

It keeps going on its own: during a break it says `Target left voice.` and waits, after the break it watches again. When the stream restarts it says `Stream ended. Waiting for the target to go live again.` Every 9.5 hours it renews its connection.

Token problems in the Watcher window:

| Line | What to do |
|---|---|
| `That token belongs to the account being watched. The watcher needs the token of a different (alt) account.` | You pasted the token of your main account. Paste the alt's token |
| `That does not look like a user token (too short or contains spaces), paste it again.` | Copy the whole token again. After 3 tries it stops with `No usable token entered.` |
| `Saved token removed. Run the watcher again to enter a new one.` | Discord did not accept the saved alt token. Start the Watcher again and paste a new one |

### If it cannot find the stream

After 15 seconds without the stream the Watcher asks:

```
The target is not in a voice channel the alt account can see (maybe a break between rounds).
Press Enter to keep waiting, or enter the server ID and voice channel ID (Discord: turn on Developer Mode, then right-click > Copy ID).
Server ID:
```

- Press Enter to keep waiting, for example during a break or while the streamer still says `settling 30s...`.
- Or type the server ID, press Enter, then the voice channel ID, press Enter. In Discord turn on Developer Mode (User Settings > Advanced > Developer Mode), then right-click the server icon > **Copy Server ID** and the voice channel > **Copy Channel ID**.

The usual cause: the alt is not in the server the stream runs in. Join the alt to that server, or pick a voice channel in a server both accounts are in (Streaming > Voice channel).

### One Watcher at a time

While the Watcher runs, a second **Start Watcher** says `The watcher is already running in another window.` Stop the first one, then start it again.

### The help server and captchas

The first time an alt starts the Watcher, the Watcher joins the BadgeMaxxer help server with it: `Joining the BadgeMaxxer help server (discord.gg/<invite>) ...`. Discord may want a captcha for that:

- **With a browser on this device**: `Discord wants a captcha, opening only the captcha ...`, then

  ```
  Captcha page: http://127.0.0.1:<port>/ (opened in your browser, waiting up to 90s, then the watcher continues)
  ```

  Solve the captcha in the browser tab. If you do not solve it within 90 seconds, it says `Captcha not solved in time, will try the help server join again next start.` and goes on.
- **No browser** (SSH, Termux, proot-distro Debian, no desktop): it says `Discord wants a captcha and no browser can open here, join manually: discord.gg/<invite>`, goes on at once and tries again at the next start.

Watching works either way. Once the join is done, or failed for good, `Watcher/watcher_support.json` remembers it for each alt. Delete that file to try the join again.

### The alt's bio and status

While the Watcher watches, it changes the alt's Discord profile:

- **Bio:** the BadgeMaxxer bio with a link to the repo and the help server.
- **Custom status:** `Watching <name>'s Stream` with an eyes emoji, `<name>` is the username of the account that streams. After 30, 50 or 60 minutes, picked at random each time, it switches to `Use BadgeMaxxer for Streaming / Game time badge` with a star and back.

Before it changes anything it saves the alt's own bio and status to `Watcher/Alt-BiSa-<alt account ID>.json.bak`, one file per alt. A bio or status the alt does not have is not saved, it is just cleared afterwards. It also writes `Watcher/Restore-profile.py`.

It puts the saved bio and status back and deletes the backup each time a watch ends: when the stream ends, at a break, when the connection drops, at the 9.5-hour renewal, and when you stop the Watcher with Ctrl+C (on Linux and macOS also when you close its window). It says `Previous status and bio restored.` (or `Status and bio cleared.` when the alt had none) and sets the BadgeMaxxer ones again when it watches the next time.

If the alt still shows the BadgeMaxxer bio or status after the Watcher stopped, see [The alt still shows the BadgeMaxxer bio](troubleshooting.md#the-alt-still-shows-the-badgemaxxer-bio).

### Stop the Watcher

1. Click into the Watcher window and press Ctrl+C.
2. It puts the alt's bio and status back, leaves the stream and the voice channel and says `Stopped.`
3. At `Press Enter to exit...` press Enter.

On Linux and macOS, closing the Watcher window does the same. On Windows use Ctrl+C: closing the window ends the Watcher without leaving the voice channel cleanly and without putting the alt's bio and status back.

The Watcher does not stop when the stream ends, it waits for the next one. Stop it when you are done.

After 8 failed tries in a row it gives up and prints what happened:

```
Giving up after 8 attempts. What happened:
...
Debug log (tokens removed): /home/you/BadgeMaxxer/Watcher/watcher_debug.log
```

Send that log when you ask for help.

### Run the Watcher by hand

Do this when BadgeMaxxer prints the command instead of opening a window, or to run the Watcher on another computer with BadgeMaxxer installed.

Linux, macOS and proot-distro Debian, in the terminal:

```
cd ~/BadgeMaxxer
```

```
.venv/bin/python Watcher/stream_watcher.py 123456789012345678
```

Windows, in PowerShell:

```
py -3 "$env:USERPROFILE\BadgeMaxxer\Watcher\stream_watcher.py" 123456789012345678
```

(If `py` is missing, use `python` instead of `py -3`.)

Replace `123456789012345678` with the user ID of the account that streams. BadgeMaxxer shows it in the command it prints. In Discord with Developer Mode on: right-click that account > **Copy User ID**. Without the number the Watcher asks `User ID of the account to watch:`.

| Option | What it does |
|---|---|
| `--guild ID --channel ID` | Server ID and voice channel ID of the stream, both together. The Watcher then does not search |
| `--max-attempts N` | How many failed tries in a row before it gives up (default 8) |
| `--log PATH` | Where the debug log goes (default `Watcher/watcher_debug.log`) |
| `--reset-token` | Forget the saved alt token and ask again |

The environment variable `DISCORD_ALT_TOKEN` gives the alt token without saving it. A token from it that Discord does not accept is not deleted, the Watcher says `The token in DISCORD_ALT_TOKEN was rejected, set a new one.`

If a package is missing the Watcher says, for example, `Missing dependency. Run: "/home/you/BadgeMaxxer/.venv/bin/python" -m pip install websockets davey` (on Windows `py -3 -m pip install websockets davey`). Run that command, then start the Watcher again.

## Run the streamer by hand

BadgeMaxxer normally starts the streamer for you. Start it yourself when BadgeMaxxer printed the command, or to stream without BadgeMaxxer, for example on a server over SSH.

The streamer needs its npm packages. Pick **Start streaming** in BadgeMaxxer once on this computer, it installs them. Or run `npm install` in the `Streamer` folder. Without them the streamer says `the streamer's packages are missing, run npm install in <folder> (Streaming in BadgeMaxxer does it for you)`.

Linux, macOS and proot-distro Debian, in the terminal:

```
cd ~/BadgeMaxxer/Streamer
```

```
node Streamer.js
```

Windows, in PowerShell:

```
cd "$env:USERPROFILE\BadgeMaxxer\Streamer"
```

```
node Streamer.js
```

Without options it asks, in this order:

1. `Who is streaming today?`, a list of the saved accounts with `Add Another Account` and `Manage Accounts` below. The accounts you logged in with in BadgeMaxxer are in it too, the one used last time is selected. Pick with the arrow keys and Enter. With no saved account it goes straight to `Login`: `Email and password`, or `Paste a token` of the account that streams (not the alt). Ctrl+C quits.
2. `modes:`, a list. Pick with the arrow keys and Enter, or type the number. Enter alone takes 4 (10 hours on, 30 min break).
3. For Own rhythm: `hours per round (0.25 to 10):` and `break length in minutes (15 to 525600):`.
4. A voice channel, only when Auto finds none: `voice channel id or link (blank = pick from your servers):`. In the list the BadgeMaxxer server comes first as `<server> / Streaming (auto join picks the channel nearest to you)`, which is the same as Auto.
5. For "Stream for a set time": `duration in minutes that count for the badge (blank or 0 = until Ctrl+C):`. When you leave it blank, or it does not fit into what is left of the 10-hour round, it also asks `break length in minutes after 10h counted (15 to 525600):`. A long time is split into rounds, for example `20h will be divided into 10h and 10h sessions, with 45 min breaks in between`.

With `--mode` it asks nothing and streams with the account used last time. Only when there is none and it runs in a terminal it shows `Who is streaming today?`. A missing or wrong value stops it with a message.

| Option | What it does |
|---|---|
| `--mode N` | 1 = stream for a set time, 2 = 1 hour on and 15 min break, 3 = 2 hours on and 15 min break, 4 = 10 hours on and 30 min break, 5 = own rhythm |
| `--minutes N` | Mode 1: counted minutes, 0 to 525600. 0 means until you stop it (the default) |
| `--break M` | Mode 1: break after 10 counted hours (default 60). Mode 5: break after each round. 15 to 525600 minutes |
| `--hours H` | Mode 5: hours per round, 0.25 to 10. Mode 5 needs `--hours` and `--break` |
| `--channel auto`, `--channel ID`, `--channel link` | The voice channel. `auto` is the default, see [Auto join](#auto-join) |
| `--accounts` | Opens `Manage Accounts` first: switch to, add, refresh or forget a saved account. `Back` goes on to `Who is streaming today?` |
| `--badge-base N` | Sets the badge reading the streamer counts from to N hours. Only needed when the first reading came while Discord showed a dropped number (the window then says `if the badge is dropped right now, restart with --badge-base=<number before the drop>`). Each number counts once: starting again with the same number says `--badge-base N was already applied before, ignored` |
| `--reset` | Deletes `Streamer/streamertoken2.json` and shows `Who is streaming today?`, also with `--mode` |
| `--debug` | Also show the technical lines in the window |
| `--expect ID` | BadgeMaxxer adds this to its command. The streamer then only accepts the token of that account. You do not need it when you start the streamer yourself |

Examples:

```
node Streamer.js --mode 1 --minutes 600 --break 60
```

```
node Streamer.js --mode 5 --hours 2 --break 20
```

A wrong option stops it with a message and the usage line, for example:

```
--break: enter a number from 15 to 525600
usage: node Streamer.js [--mode 1-5] [--minutes N] [--break M] [--hours H] [--channel auto|id|link] [--badge-base N] [--accounts] [--expect ID] [--reset] [--debug]
```

There is no help option. `node Streamer.js --help` answers `unknown option --help` and prints the usage line.

Environment variables: `FFMPEG_PATH` points to the ffmpeg to use, `NO_COLOR` turns the colors off.

Where the token comes from:

1. When BadgeMaxxer opened the window, it passes its token through `Streamer/streamertoken_handoff.json`. The streamer reads that file and deletes it at once.
2. In a terminal without `--mode`, the account you pick in `Who is streaming today?`.
3. With `--mode`, or without a terminal, `Streamer/streamertoken2.json` if it exists, otherwise the account used last time. With `--mode` and no terminal to ask in, and neither of them, it stops with `no working token, and with --mode the streamer does not ask for one. log in again in BadgeMaxxer and start Streaming there, or run node Streamer.js without --mode`.

Accounts you add in the list are kept in `Streamer/accounts/`, protected like BadgeMaxxer's own login. `Streamer/streamertoken2.json` holds a token in plain text and only comes from the token question below. The next time the list opens, that token becomes a saved account and the file is deleted.

When the list cannot open, the streamer says why, for example `Python 3.9 or newer was not found, asking for the token here instead`, and asks `token of the account that streams:`. Paste the token of the account that streams (not the alt) and press Enter. Ctrl+Shift+V or a right click always pastes. Ctrl+V needs a clipboard tool on Linux (`wl-clipboard` or `xclip`) and on Termux (`termux-api` and the Termux:API app).

If the token belongs to another account than BadgeMaxxer's (`--expect`), the streamer says `this token belongs to @<name>, BadgeMaxxer uses another account` and asks for the right one. If Discord does not accept the token of an account saved for the streamer, it forgets that account (or deletes `Streamer/streamertoken2.json`) and asks again. BadgeMaxxer's own logins are not touched.

## Auto join

With Auto (the default) the streamer picks the voice channel like this:

1. It has a short list of known voice channels (`autoJoin` in the `CONFIG` block at the top of `Streamer/Streamer.js`): the two Watcher channels of the BadgeMaxxer server, one with its voice server in Rotterdam and one in the US, each with its own Watcher.
2. It only uses servers this account is already in. It never joins a server for you.
3. It skips channels this account cannot see, join or go live in, for example `voice · auto join: this account cannot go live in <server> / <channel>`.
4. It avoids a server where your account already sits in a voice channel on another device (your phone or the Discord app). One account can be in only one voice channel per server. If that server is the only choice at the start, it takes it and waits until you leave voice there.
5. It picks one of the two Watcher channels (see below).
6. It names its pick: `voice · auto join: <server> / <channel>`.

How it picks between the two Watcher channels:

- The US channel only counts while someone is in it. While it is empty, its Watcher is not there and the streamer takes the Rotterdam channel.
- It asks Discord for your best voice region and takes the channel nearer to it. Europe, Africa, the Middle East and Asia get Rotterdam, North and South America and Australia get the US channel.
- If that channel has more than 15 people more in it than the other one, it takes the other one (`autoJoinGap` in the `CONFIG` block).
- If Discord does not tell the region, it takes the Rotterdam channel, unless that one has more than 15 people more.
- It writes what it saw: `voice · auto join: your best voice region is <region>, <channel> (<region>) has <n> in voice, <channel> (<region>) has <n> in voice`.

The pick holds for the whole run, breaks and new rounds included. If someone moves your account to another voice channel of the same server, the streamer stays there: `voice · moved to <server> / <channel>, staying there`. A move into the AFK channel does not count, it goes back: `voice · moved out of <server> / <channel>, going back`.

It switches to the next channel in the list when:

- joining failed 5 times in a row (each try waits up to 60 seconds, the pause between tries grows up to 30 seconds): `could not join <server> / <channel> 5 times, switching to <server> / <channel>`
- the stream did not start 3 times in a row: `the stream did not start in <server> / <channel> 3 times in a row, switching to <server> / <channel>`

It only moves on to channels further down the list, and never into a server where your account is in voice on another device. When there is no next channel:

- at the first join it stops: `voice · giving up after 5 attempts`
- later it keeps trying the same channel: `could not join <server> / <channel> 5 times in a row, still trying. check that the channel still exists and this account may join it`

When Auto finds no channel at all, a streamer started from BadgeMaxxer stops with `no voice channel to join, set one in BadgeMaxxer under Streaming`. Started by hand without `--mode`, it asks you for a channel.

Your alt with the Watcher, or your friend, must be in the server Auto picked. If the alt is not in it, pick a channel yourself in Streaming > Voice channel, in a server both accounts are in. A channel you pick yourself is never switched, only a move by someone else changes it.

## Files

All in the BadgeMaxxer folder (`%USERPROFILE%\BadgeMaxxer` on Windows, `~/BadgeMaxxer` elsewhere). Never share the token files.

| File | What it is | Safe to delete? |
|---|---|---|
| `Streamer/streamer_stats.json` | Hours and sessions counted on this computer (Total Stream Hours in the main menu, and the Streaming menu when Discord's number cannot be read). Per account also the round counter and a running break | Only while no streamer runs. It clears these totals, the round counter and the break. Your badge at Discord stays as it is |
| `Streamer/streamer_stats.json.bad` | Copy of a stats file the streamer could not read | Yes |
| `Streamer/accounts/<account ID>.json` | An account added in the streamer's account list, its token protected like BadgeMaxxer's login. `Streamer/accounts/.last` names the account used last time | Better use **Manage Accounts** > **Forget Account** in the list, on Linux it also removes the token from the desktop keyring |
| `Streamer/streamertoken2.json` | Token of the account that streams, as plain text that only your user can read. Only there when the account list could not open and the streamer asked for the token. The next time the list opens it becomes a saved account and the file is deleted | Yes. The streamer asks again (same as `--reset`) |
| `Streamer/streamertoken_handoff.json` | BadgeMaxxer's token for a streamer window that is starting. The streamer deletes it when it starts, BadgeMaxxer after 2 minutes or when it exits | Yes, when no streamer is starting |
| `Streamer/streamer_debug.log` | Every line of the streamer window plus the technical lines, tokens hidden. At 5 MB it moves to `streamer_debug.log.1` and starts a new file | Yes |
| `Streamer/node_modules/`, `Streamer/package-lock.json` | The streamer's npm packages | Yes. Start streaming installs them again (needs the internet) |
| `Streamer/assets/video.mp4` | Optional, you add it yourself. The stream then loops this video with the BadgeMaxxer card on top | Yes |
| `Watcher/watcher_session.json` | The alt token. On Windows encrypted for your Windows user, on Linux with `secret-tool` in the desktop keyring, otherwise plain text that only your user can read | Yes. The Watcher asks again (same as `--reset-token`) |
| `Watcher/watcher_debug.log` | The Watcher's log, tokens removed. Starts new at every Watcher start | Yes |
| `Watcher/watcher_support.json` | Remembers every alt the Watcher tried the help server join with | Yes. The Watcher tries the join again |
| `Watcher/Alt-BiSa-<alt account ID>.json.bak` | The alt's own bio and status while the Watcher shows the BadgeMaxxer ones, one file per alt. Deleted once they are back | No. Without it the alt's own bio and status are lost. Put them back first (see [Troubleshooting](troubleshooting.md#the-alt-still-shows-the-badgemaxxer-bio)) |
| `Watcher/Restore-profile.py` | Puts a saved bio and status back by hand. Deletes itself when no backup is left | Yes, when no `Alt-BiSa-*.json.bak` is left. The Watcher writes it again when it needs it |

Your streaming settings (mode, break, voice channel, debug log) are saved in `session.json` next to `BadgeMaxxer.py`. Do not delete that file, it holds your login.

The two debug logs contain no tokens, but they do show your account ID and the names of servers and channels. They are the files to send when you ask for help.
