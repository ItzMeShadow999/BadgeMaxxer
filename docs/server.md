# BadgeMaxxer server mode (Linux)

Run the streamer around the clock on a Linux server or VPS, and send Game Time once a day. Back to the [README](../README.md). The normal Linux guide is [Linux](linux.md), how streaming counts is in [Streaming and the Watcher](streaming.md).

## What it does

Server mode installs BadgeMaxxer in `~/BadgeMaxxer`, asks you a few questions once, and then keeps these running as systemd **user services**:

- **A streamer for each account** (`badgemaxxer-streamer@<account ID>.service`). It streams in rounds, with the same modes as the Streaming menu, and starts again by itself after an error (60 seconds later). One server can stream with several Discord accounts at the same time, each with its own mode and channel, see [Several accounts](#several-accounts).
- **Game Time**, once a day at a time you pick (`badgemaxxer-gametime.timer`), for every account that has it on, one after another. It is the Endpoint run, no Discord app is needed. Discord may not count it, BadgeMaxxer marks it `might not work` in its own menu.
- **The Watcher**, only if you ask for it (`badgemaxxer-watcher.service`). By default nobody extra is needed, see [What you need](#what-you-need).

The setup also turns on **linger**, so the services keep running after you log out and start again after a reboot. You control everything with one command, `badgemaxxer`, for example `badgemaxxer status` or `badgemaxxer logs`.

Using a user token like this breaks Discord's Terms of Service. Use a throwaway account, see the [disclaimer](../README.md#disclaimer).

## What you need

- **A Linux server with systemd** and a normal user you log in with directly (for example `ssh user@server`). `su` or `sudo -i` is not enough, the systemd user manager must be reachable. Windows, macOS and plain Termux are refused.
- **A system the streamer runs on.** 64-bit (x86_64 or arm64) with glibc 2.38 or newer: Debian 13, Ubuntu 24.04, Fedora 39 or newer. Alpine and other musl systems cannot run it. Details: [Requirements](streaming.md#requirements).
- **Python 3.9 or newer and curl.** The installer needs them, see [Before you start](linux.md#before-you-start). On Debian and Ubuntu it installs missing `python3-venv` and `ffmpeg` itself.
- **Outgoing UDP.** Discord voice does not work without it. Some providers block it by default, the setup tests it for you.
- **sudo, once or twice.** Only when something has to be installed or switched on for the whole system:
  - Node.js and `ffmpeg`, if they are missing or too old. The setup asks first (`Install now?`) and then uses `sudo`, `pkexec` or `doas`. On Arch this runs `pacman -Syu`, which updates every package.
  - Linger (`loginctl enable-linger`), if your user may not set it itself.
  - The system packages the installer adds on Debian and Ubuntu.
- **One or more Discord accounts to level**, their tokens, and a **GitHub account** that stars the repository and follows its author, same as everywhere else in BadgeMaxxer.
- **Memory.** Each streamer needs about 300 MB. With several accounts the setup compares that with the free memory of the server.
- **Someone who watches the stream.** Hours only count while a viewer is in the stream. If you leave the voice channel on Auto, the watchers of the BadgeMaxxer server do this, the account has to be in that server (see [Auto join](streaming.md#auto-join)). In a channel you pick yourself, somebody has to watch, or you run the Watcher with an alt account.

## Install

Log in to the server as your normal user (not root, not with `sudo`) and run:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh -s -- --server
```

The installer does the same as in [Install](linux.md#install) (checks every file against the release checksums, creates `~/BadgeMaxxer` and a Python environment there). Instead of the main menu it then starts the setup:

```text
  Setting up the server mode
```

The setup asks questions in your terminal, see [The setup questions](#the-setup-questions). When it is done, it lists the commands.

**Log out and back in once**, as described in [the next section](#log-out-and-back-in-once), or the `badgemaxxer` command is not found yet.

Already installed BadgeMaxxer the normal way? The same line works, it keeps your `session.json`. You can also run `~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/Server/server.py setup`.

## The setup questions

The setup needs a terminal (SSH is fine). It checks first that this is Linux and that the systemd user manager answers. If it does not, the setup tries to switch linger on (it may ask for your sudo password) and checks again. Then it prints a line like this:

```text
  + system     Debian GNU/Linux 13 (trixie) · systemd user manager running · user you
```

Running as root works, but the setup warns that a normal user is safer for the Discord tokens. The steps then run in this order. The setup numbers its steps itself, with several accounts it shows one step per account, so its numbers can differ from the ones here.

### 1. Network

It checks the public IP, DNS for `discord.com`, `gateway.discord.gg`, `cdn.discordapp.com` and `github.com`, HTTPS to Discord, a WebSocket to the gateway and outgoing UDP. The same test runs later as `badgemaxxer check`, see [Commands](#commands). If something fails, you get a menu:

```text
The network check failed
  Stop here (recommended)
  Go on anyway
```

### 2. Login

- **GitHub login.** On a server there is no browser, so it tells you to log in on your phone or PC: open `https://github.com/login/device` (or scan the QR code in the terminal), log in and type the code shown under it. The code works for 15 minutes. Then BadgeMaxxer checks the star and the follow. This is the only time the server mode checks GitHub, the daily Game Time run does not. The GitHub login is asked once, also with several accounts.
- **Which accounts.** If no Discord account is saved in this BadgeMaxxer folder yet, it first asks for a login (see the next point). Then it lists the saved accounts:

  ```text
  Which accounts should this server use?
    [x] name
    [ ] othername
    Add another account
    Done
  ```

  Enter on an account turns it on or off, `Add another account` logs in one more account and saves it in the folder, `Done` goes on. At least one account has to be on. The accounts the server already uses are preselected.
- **Discord login.** For a new account it asks how to log in: `Paste a token (recommended)` or `Email and password`. For the token it shows how to copy it, same as in the [First start](linux.md#discord-token). In a terminal you paste with Ctrl+Shift+V or Ctrl+V. With email and password, Discord may want a captcha. A server has no browser to show it, so BadgeMaxxer says so and asks for the token instead. The cookie is fetched automatically.
- **Account check**, for each account you picked. It asks Discord who the token belongs to and prints `logged in as @name (123456789012345678)`. If Discord rejects the token it asks again, up to three times.
- The BadgeMaxxer help server is joined if the account is not in it yet. If that does not work, it moves on.

There is no desktop keyring on a server, so the login is stored in the BadgeMaxxer folder with mode 0600. The setup says so. See [Keyring](linux.md#keyring).

### 3. Streaming

These questions come for each account, right after its account check. Each account keeps its own answers.

- `Stream around the clock with @name (Go Live badge)?` Yes (recommended) or No.
- `Streaming mode`:
  - `10 hours on, 30 min break, repeat (recommended)`
  - `2 hours on, 15 min break, repeat`
  - `1 hour on, 15 min break, repeat`
  - `Own rhythm`: it then asks `Hours on` (0.5 to 10) and `Break in minutes` (at least 15).
- `Voice channel`: Auto (recommended), a channel ID or link, or a pick from your servers. This is the same menu as in Streaming, see [Auto join](streaming.md#auto-join).
- If a streamer for this account already runs on this computer (started from the menu), the setup stops: the same account cannot stream twice.
- After the last account it checks Node.js, `ffmpeg` and the streamer's packages (`Checking Node.js, ffmpeg and the streamer's packages ...`). If something is missing it asks `Install now?` and installs it with sudo as described in [What you need](#what-you-need). It stops here if the system cannot run the streamer, for example with a too old glibc.
- Then, once for all accounts, `Who watches the stream?`
  - `Nobody extra, the BadgeMaxxer server's watchers watch (recommended)`. If you picked a channel yourself, the setup warns that the BadgeMaxxer server's watchers only watch its Streaming channels, so in another channel nothing counts unless somebody watches.
  - `My alt account, run the Watcher on this server too`. If several accounts stream, it asks `Which account does the alt account watch?`, the Watcher is one alt account in one voice channel. Then it asks for the alt's token (`alt token:`). The alt must not be the account it watches. Without a token the Watcher stays off.
  - `Someone else, or another device, watches`

### 4. Game Time

Asked for each account, after its streaming questions:

```text
Game Time sends up to 24 hours once a day (Endpoint run, no Discord app needed). Discord may not count it.
Game Time once a day for @name?
  Yes
  No
```

If at least one account has it on, it asks once `Time of day for Game Time, HH:MM [04:00]:`. All accounts run at that time, one after another. Enter alone takes 04:00. The time is the server's local time. If an old cron task of this folder exists, it is removed, the timer replaces it.

### 5. Tray icon

Only asked when the computer has a desktop. See [Tray icon on a desktop](#tray-icon-on-a-desktop). On a plain server this step does not appear.

### 6. Summary and services

It prints what you chose, a block per account (streamer, mode, channel, Game Time), then the Watcher and the tray icon. With more than one streaming account it adds a memory line: each streamer needs about 300 MB, and if the server has less free memory than that, it warns that streamers may crash. Accounts you turned off are listed with `no longer`, their login stays saved in the folder. Then it asks `Set it up like this?` (`Yes, set it up` or `Cancel`). With Cancel nothing is changed. With Yes it:

1. turns on linger (`linger on, runs without a login and after a reboot`). If that is not possible, it warns and prints the fix: `sudo loginctl enable-linger <user>`, then `badgemaxxer setup`.
2. saves the settings in `Server/server.json`, writes the units to `~/.config/systemd/user/` and starts them. A part you turned off is switched off, and so is the streamer of an account the server no longer uses.
3. writes the command `~/.local/bin/badgemaxxer` (`/usr/local/bin/badgemaxxer` when run as root).

### 7. First stream

It watches the streamers for up to 90 seconds and shows their lines (with several accounts each line starts with `@name`). Then, for each account, one of these:

```text
  + stream     LIVE with a viewer, the hours count
  ! stream     LIVE, but no viewer yet, so nothing counts. The BadgeMaxxer server's watchers join within a few minutes, check with: badgemaxxer status
  x stream     not live yet. See what went wrong with: badgemaxxer errors (and badgemaxxer check for the network)
```

Last it prints the commands (see [Commands](#commands)) and the log-out note.

## Log out and back in once

**After the first setup, log out and back in once.** Over SSH: type `exit`, then connect again. Only then the shell knows the `badgemaxxer` command, because `~/.local/bin` is added to your `PATH` at login.

The setup reminds you at the end:

```text
  ! command    log out and back in once (exit, then ssh in again), then the badgemaxxer commands work.
               Until then use the full path, for example: ~/.local/bin/badgemaxxer status
```

Until then use `~/.local/bin/badgemaxxer status` and so on. Everything runs without it, the services do not depend on your shell.

If your login shell does not have `~/.local/bin` on its `PATH` at all, the setup says so instead and prints the line to add once:

```text
  ! command    ~/.local/bin is not on your PATH, add it once:
               echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.profile
               then log out and back in. Until then use the full path, for example: ~/.local/bin/badgemaxxer status
```

## Commands

`badgemaxxer help` (or `badgemaxxer` alone) lists them:

```text
  badgemaxxer status                         what runs, LIVE, hours, next Game Time
  badgemaxxer logs [what]                    live log (ctrl+c stops showing it)
  badgemaxxer errors                         only errors of the last 24 hours, with hints
  badgemaxxer stop | start | restart [what]  stop stays off after a reboot, start turns it on again
  badgemaxxer kill                           hard stop when stop hangs
  badgemaxxer accounts                       the accounts of this server and their settings
  badgemaxxer add-account                    stream with one more account
  badgemaxxer remove-account <account>       stop using an account on this server
  badgemaxxer update                         newest release, then the services run again
  badgemaxxer check                          network check (IP, ports, Discord)
  badgemaxxer setup                          change these settings
  badgemaxxer uninstall                      remove the services and the command, asks whether to delete the folder
  badgemaxxer gametime [account]             send today's Game Time now
  badgemaxxer version                        show the version
  badgemaxxer <command> --help               options of one command, for example: badgemaxxer logs --help
  [what] is streamer, watcher, gametime or an account (ID, name or @name), without it: everything
```

If you turned the tray icon on, `badgemaxxer tray` is listed too (`show the tray icon again after Quit tray`). The short list at the end of the setup has `badgemaxxer help` instead of the last three commands.

`[what]` picks what a command acts on: a part (`streamer`, `watcher`, `gametime`) or an account, by its ID, its name or `@name` (upper and lower case do not matter). Several are fine, for example `badgemaxxer restart @name watcher`. `streamer` means the streamers of all accounts, an account means only its streamer.

| Command | What it does |
|---|---|
| `status` | What runs, see [Status, logs and errors](#status-logs-and-errors). |
| `logs` | Shows the log live. `-n 100` shows 100 lines of history first (default 50), `--no-follow` prints and quits, `streamer`, `watcher`, `gametime` or an account limits it to that part or that account's streamer. |
| `errors` | Only errors, with hints. `--hours 48` looks further back (default 24), `--limit 50` shows more (default 25). |
| `start` | Starts and turns autostart on. `badgemaxxer start streamer` starts one part, `badgemaxxer start @name` the streamer of one account. A part or an account whose streaming is off in the setup is refused, turn it on with `setup`. |
| `stop` | Stops and turns autostart off, so it stays off after a reboot, until `start`. `badgemaxxer stop @name` stops only that account's streamer. |
| `restart` | Restarts the streamers (and the Watcher), or only what you name. Game Time is not restarted. |
| `kill` | Kills every BadgeMaxxer service with SIGKILL and turns autostart off. Use it when `stop` hangs. Streamers you started from the menu are not services, it only warns about them. |
| `update` | See [Update](#update). |
| `check` | The network test from the setup, plus a check of the saved login of every account. `--no-account` skips the login check. It prints `this server can reach Discord` when everything passes. The voice ports are only really tested at the first stream start. |
| `setup` | See [Change the settings](#change-the-settings). |
| `gametime` | Sends today's Game Time now, in your terminal, for every account that has it on. `badgemaxxer gametime @name` only for that account. |
| `accounts` | Lists the accounts with their streamer state, mode, channel and Game Time, see [Several accounts](#several-accounts). |
| `add-account` | Adds one more account, see [Add or remove an account](#add-or-remove-an-account). |
| `remove-account` | Stops using an account on this server, see [Add or remove an account](#add-or-remove-an-account). |
| `tray` | See [Tray icon on a desktop](#tray-icon-on-a-desktop). |
| `uninstall` | See [Uninstall](#uninstall). |
| `version` | Prints the version, for example `1.4.4`. |

`badgemaxxer <command> --help` lists the options of one command. `badgemaxxer --help` lists all commands.

`start` refuses to start the streamer when a streamer for the same account already runs on this computer (for example one you opened from the menu): `a streamer for this account already runs on this computer`. The main menu warns about the same case the other way round when you pick Streaming.

## Status, logs and errors

### Status

```sh
badgemaxxer status
```

```text
  BadgeMaxxer 1.4.4 · server mode

  account    @name (123456789012345678)
  streamer   running since 16.12. 09:02 (3h 12m) · restarts 0 · autostart on
               10 hours on, 30 min break, repeat · channel Auto
               last: LIVE (1 viewer) · 03h:10m:05s counted · cap 3.17/10h (round 3.17h + cut 0.00h)

    total      12.50h streamed over 3 sessions
  watcher    not on this server (the BadgeMaxxer server's watchers watch the Auto channel)
  game time  on · next run 17.12. 04:00 · autostart on
               @name: game time · done, 50 titles sent
  autostart  on, also without a login (linger)
```

There is one block per account (`account`, `streamer` with mode, channel and the `last:` status line with what counted in this run). Per part it shows `running`, `restarting` (in 60s after an error), `failed`, or `not set up`. The `last:` line is the newest status line of the log (`LIVE (1 viewer)`, a break, `reconnecting`). `total` is the sum of all accounts of this folder. Game Time shows the result of the last run for each account that has it on. If linger is off, `autostart` says so and points to `badgemaxxer setup`. If a newer release exists, a last line says `<tag> is out, run: badgemaxxer update`.

### Logs

```sh
badgemaxxer logs
```

shows the live log of all parts from the user journal and starts with `showing the log live, ctrl+c stops showing it (BadgeMaxxer keeps running)`. Ctrl+C only ends the view. The lines of a streamer start with `badgemaxxer-streamer-<account ID>`. With several accounts, the first line says which ID is which account. `badgemaxxer logs @name` shows only that account's streamer.

### Errors

```sh
badgemaxxer errors
```

scans the log of the last 24 hours for errors and warnings, merges repeats (`(3x)`) and adds a hint line `! fix` when it knows one. An error of a streamer starts with its account, for example `@name account check failed: ...`. Without errors:

```text
  BadgeMaxxer errors, last 24 hours
  + errors     none
```

The hints it knows:

- Discord data settings off: `In the Discord app turn on User Settings > Data & Privacy > both 'Use data to ...' switches for this account, then: badgemaxxer restart`
- Token no longer valid: `The Discord login is no longer valid. Log in again with: badgemaxxer setup`
- Verification wanted: `Discord wants a verification for this account. Open Discord in a browser, finish it, then: badgemaxxer restart`
- No connection to Discord: `This server could not reach Discord. Run: badgemaxxer check`
- Voice traffic did not get through: `Voice traffic did not get through. Run: badgemaxxer check, and allow outgoing UDP in the provider's firewall`
- `ffmpeg` failed: `ffmpeg failed. Run: badgemaxxer setup, it checks ffmpeg and offers to install it`
- Restarted too often: `It failed 5 times within an hour, so it was stopped. Fix the error above, then: badgemaxxer start`
- `A Game Time run was still going, the next daily run continues`

## Update

```sh
badgemaxxer update
```

It asks GitHub for the newest release, downloads that release's `install.sh`, stops the running services, runs the installer into the same folder (your login, settings and stats stay) and starts the services again. If the installer fails, it says `the installer failed, see above. The old version stays, starting it again ...` and starts the old version.

- If you are already on that version it says `already on 1.4.4`. `--force` installs it anyway.
- **It never goes back to an older release by itself.** If your version is newer than the newest release, it says so and does nothing: `1.4.4 is newer than the newest release v1.4.3, nothing to do`.
- `badgemaxxer update --tag v1.4.3` installs exactly that release, also an older one. This is the only way to downgrade.
- After the update it checks that the streamer can run (Node.js, `ffmpeg`, packages), writes the service files again and starts what ran before. A server set up with a version before multi-account support converts itself: its account becomes the first entry in `Server/server.json` and its streamer runs as `badgemaxxer-streamer@<account ID>.service`. You do not need to run the setup again. If the streamer is not ready it says `the streamer is not ready, see above. Fix it, then: badgemaxxer start`.

The installer may ask for your sudo password on Debian and Ubuntu when a system package is missing.

## Change the settings

Run the setup again:

```sh
badgemaxxer setup
```

It asks everything again, with your current choices preselected, and applies them the same way (summary, then services). Use it to change which accounts the server uses, the mode or channel of an account, the Watcher, the Game Time time or the tray icon, to log in again after the token stopped working, and to turn linger on if it is off. Services that are already running are restarted.

## Several accounts

One server can stream with several Discord accounts at the same time. Each account gets its own streamer service, `badgemaxxer-streamer@<account ID>.service`, with its own streaming mode and voice channel. Pick the accounts in the setup ([2. Login](#2-login)), or add one later.

```sh
badgemaxxer accounts
```

lists them:

```text
  @name (123456789012345678)
    streamer   running since 16.12. 09:02 (3h 12m) · restarts 0 · autostart on
               10 hours on, 30 min break, repeat · channel Auto
    game time  every day at 04:00

  @othername (234567890123456789) · accounts/234567890123456789.json
    streamer   running since 16.12. 09:02 (3h 12m) · restarts 0 · autostart on
               2 hours on, 15 min break, repeat · channel Auto
    game time  off
```

The logins are the saved accounts of this BadgeMaxxer folder, the same ones as `Manage Accounts` > `Switch Account` in the main menu: the first one in `session.json`, the others in `accounts/<ID>.json`. Every command takes an account where it makes sense, see [Commands](#commands).

### Add or remove an account

```sh
badgemaxxer add-account
```

lists the saved accounts the server does not use yet and `Log in with another account`. Then it asks the questions of [3. Streaming](#3-streaming) and [4. Game Time](#4-game-time) for that account and starts its streamer. The other accounts keep running.

```sh
badgemaxxer remove-account @name
```

asks `Stop using @name on this server?`, then stops and disables its streamer and removes it from `Server/server.json`. Its login stays saved in the BadgeMaxxer folder, so you can add it again later. If the Watcher watched that account, it watches the next streaming account. The last account cannot be removed this way, use [Uninstall](#uninstall).

**Manage Accounts** > **Forget Account** in the main menu does not remove an account the server mode streams with. It says `the server mode streams with <name>, remove it there first: badgemaxxer remove-account <ID>`.

### Memory

Each streamer is its own Node.js process with ffmpeg and needs about 300 MB of memory. With more than one streaming account the setup and `add-account` compare that with the free memory (`MemAvailable`) and warn when it does not fit. A small VPS with 1 GB fits two streamers at most.

### Game Time with several accounts

The daily run sends Game Time for every account that has it on, one after another at the time from the setup. If one account fails, the others still run. In the log each line starts with `@name`, and `badgemaxxer status` shows the last result of each account.

The progress is kept per account. The first account of the folder (`session.json`) uses `GameTime/gametime_auto.json`, the same file as Game Time in the main menu. Every other account has its own file in `Server/gametime-<ID>.json`.

## Tray icon on a desktop

If the computer has a desktop session (a Linux PC or laptop, not a plain server), the setup asks about a tray icon. It shows whether the server mode streams, without a terminal.

- **Which desktops show it:** KDE Plasma, Ubuntu's GNOME, XFCE, Cinnamon and MATE with their tray plugin. Plain GNOME needs the AppIndicator extension. With no tray at the moment the setup says so and lets you set it up anyway, it then shows once the desktop has one.
- **The icon** has a dot that changes colour: green LIVE, yellow waiting (break, no viewer yet), red error, grey off. With several accounts it is green only when every streaming account is LIVE with a viewer, and red when any of them has an error. The tooltip shows the same.
- **Left click** opens `badgemaxxer status` in a terminal window.
- **The menu** shows a block per account (the account, its streamer state, hours counted and its badge progress: Streaming, Game Time, Game Variety, asked from Discord every 30 minutes), then the Watcher, total streamed and the next Game Time run. Below it: `Start`, `Stop`, `Restart` (they act on everything), `Status`, `Log`, `Errors (N)` (only when there are errors), `Open BadgeMaxxer` (the main menu in a terminal window) and `Quit tray`.
- **Autostart:** the setup writes `~/.config/autostart/badgemaxxer-tray.desktop`, so the icon comes back with the desktop. It does not need an open terminal.

`Quit tray` only closes the icon, the services keep running. Show it again with:

```sh
badgemaxxer tray
```

If the icon is already there it says `the tray icon already runs`. If there is no tray after waiting 3 minutes it says `no system tray was found on this desktop (plain GNOME needs the AppIndicator extension)`.

To turn the tray off, run `badgemaxxer setup` and answer No. To skip the tray question and the icon for good, set `BADGEMAXXER_NO_TRAY=1`.

The normal BadgeMaxxer has its own tray icon too, and `BADGEMAXXER_NO_TRAY=1` turns that off as well. It says when the server mode runs the streamer (`running in the server mode`), and its `Stop stream` never stops the server mode service.

## Uninstall

```sh
badgemaxxer uninstall
```

It stops and removes the services of all accounts and the timer, removes the tray autostart and icon, removes the `badgemaxxer` command and `Server/server.json`. Then it asks:

```text
The BadgeMaxxer folder /home/you/BadgeMaxxer still has your Discord login, stats and settings.
Delete that folder too? This cannot be undone
  No, keep the folder
  Yes, delete the folder and the login
```

- **No, keep the folder** (the default). Nothing else is touched. You can set it up again later with `~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/Server/server.py setup`.
- **Yes**: the whole BadgeMaxxer folder is deleted, with the Discord login (also the keyring entries of the folder, if there are any), the stats and the settings. If your terminal was inside that folder, it tells you to run `cd ~`.

Without a terminal it never deletes the folder.

**Linger stays on.** The uninstall does not turn it off, because it may be in use for other things. It tells you: `Linger stays on for <user>, turn it off with: loginctl disable-linger`.

## Problems

First `badgemaxxer errors`, then `badgemaxxer check`.

### badgemaxxer: command not found

You did not log out and back in yet, see [Log out and back in once](#log-out-and-back-in-once). Use `~/.local/bin/badgemaxxer` until then.

### The systemd user manager is not reachable

```text
  x systemd    the systemd user manager is not reachable (...)
    Log in as this user directly (ssh user@server), not with su or sudo -i, then run: badgemaxxer setup
```

Log in with `ssh user@server` as the user that runs BadgeMaxxer. If systemd is not there at all, it says `systemd was not found. Server mode needs a Linux system with systemd`.

### The network check fails

- `Cloudflare blocks this server's IP for Discord` or `Discord blocks this server's IP for a while`: streaming from this IP will not work. Ask the provider for another IP, or use another provider.
- `outgoing UDP` line: `Discord voice needs outgoing UDP, allow it in the provider's firewall`.
- `... does not resolve`: check the server's DNS settings.
- `no WebSocket to gateway.discord.gg on port 443`: outgoing port 443 is blocked.

### Node.js or glibc is too old

The setup stops with a message from the streamer check, for example that the WebRTC module needs glibc 2.38 or newer, or that Node.js is too old. See [glibc is too old](troubleshooting.md#glibc-is-too-old), [Node.js is too old](troubleshooting.md#nodejs-is-too-old) and [musl systems such as Alpine](troubleshooting.md#musl-systems-such-as-alpine). Use Debian 13 or Ubuntu 24.04.

### The login is stored in plaintext

On a server there is no desktop keyring, so the login is stored in the BadgeMaxxer folder with mode 0600. This is expected, see [Secret store says plaintext](troubleshooting.md#secret-store-says-plaintext). Do not copy or share the folder.

### The streamer service keeps failing

The service restarts itself 60 seconds after an error. After 5 failures within an hour it stops, and `badgemaxxer status` shows `failed`. Run `badgemaxxer errors`, fix what it names, then `badgemaxxer start`.

If the cause is a login problem (the saved login is missing, or Discord rejected the token or wants a verification) the service does not restart at all. Run `badgemaxxer setup` to log in again, or finish the verification in a browser and run `badgemaxxer restart`.

### LIVE, but nothing counts

`LIVE (0 viewers)` means nobody watches, so the hours are paused. With Auto, the BadgeMaxxer server's watchers join within a few minutes, and the account has to be in that server. In your own channel, somebody has to be there. More: [Hours do not count](troubleshooting.md#hours-do-not-count).

### It stops when you log out

`badgemaxxer status` says `only while you are logged in (linger is off, run: badgemaxxer setup)`. Linger needs root once. Run `badgemaxxer setup` and enter your sudo password, or run `sudo loginctl enable-linger <user>` yourself, then `badgemaxxer setup`.

### A streamer for this account already runs

`start` and the setup refuse when the same account already streams on this computer, for example from the main menu. Close that streamer first, one account cannot stream twice. See [Streamer already running](troubleshooting.md#streamer-already-running).

### The tray icon does not show

See [Tray icon on a desktop](#tray-icon-on-a-desktop): the desktop needs a tray that supports StatusNotifierItem, plain GNOME needs the AppIndicator extension.
