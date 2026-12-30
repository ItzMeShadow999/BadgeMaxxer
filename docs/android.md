# BadgeMaxxer on Android

BadgeMaxxer runs in Termux, a terminal app for Android. You type everything into Termux on the phone. Only your Discord token needs a computer once (see [Your Discord token](#your-discord-token)).

There are two places to run it:

- **Termux**: Game Variety, Game Time (Endpoint run) and Inspect.
- **Debian inside Termux** (with proot-distro): all of that, plus Streaming and the Watcher. Needs a 64-bit phone and more space.

Start with Termux and add Debian later, or go straight to [Streaming](#streaming) and use only Debian.

Back to the [README](../README.md).

## Before you start

### What works where

| | Termux | Debian in Termux |
|---|---|---|
| Game Variety | yes | yes |
| Game Time, Endpoint run | yes | yes |
| Game Time, Stand-ins | no | no |
| Inspect Discord Profile & Badges | yes | yes |
| Streaming | no | yes, 64-bit phones only |
| Watcher | no | yes, 64-bit phones only |

Stand-ins need the Discord desktop app on the same device, so they never work on a phone. The Endpoint run does.

### What you need

- Android 7 or newer.
- Free space: about 1 GB for Termux with BadgeMaxxer, about 2 GB more for Debian with Streaming.
- A GitHub account. BadgeMaxxer only runs after you star [the BadgeMaxxer repository](https://github.com/ItzMeShadow999/BadgeMaxxer) and follow [its author](https://github.com/ItzMeShadow999). Do both in your phone's browser before the first start.
- The token of the Discord account you want to level.
- For the Watcher: a second Discord account (an alt) and its token.

### Your Discord token

BadgeMaxxer asks for the token of your Discord account. Both ways it shows (a snippet for the browser console, or the Network tab) need the developer tools of a browser on a computer (F12). Phone browsers do not have them. Get the token on a computer once. You paste it into Termux and BadgeMaxxer saves it.

Never share your token. Anyone who has it can use your account.

### Get Termux

Install Termux from [F-Droid](https://f-droid.org/en/packages/com.termux/) or from [GitHub](https://github.com/termux/termux-app/releases) (there, the file ending in `universal.apk`). Not from the Play Store: that is a separate, experimental build with missing features.

- On F-Droid you do not need the F-Droid app. Tap **Download APK** under the newest version.
- If Termux from another source is already on the phone, uninstall it first. Builds from different sources cannot update each other.

### Typing on the phone

- Paste in Termux: long-press the screen, then tap **Paste**.
- Copy the commands from this page one line at a time. After pasting, check that it is still one line, then press Enter. Phones often break long lines when copying, that is why every command here is short.
- No command in this guide needs quotes.
- The key row above the keyboard has **ESC**, **CTRL** and the arrow keys. "CTRL, then c" means: tap **CTRL**, then type `c`.
- BadgeMaxxer's menus: ↑ and ↓ move, Enter picks, ESC goes back.

## Install

This installs BadgeMaxxer in Termux. For Streaming you install it a second time inside Debian, see [Streaming](#streaming).

1. Open Termux. The first time it sets itself up. Wait until you see the `~ $` prompt.
2. Update Termux:

   ```
   pkg upgrade -y
   ```

   (`pkg update` only refreshes the package list, `pkg upgrade` also updates the packages.) If it asks about a configuration file, press Enter.
3. Type these five lines, one by one. The first four store the download address in short pieces, the fifth downloads the installer and runs it:

   ```
   G=https://github.com
   ```

   ```
   R=$G/ItzMeShadow999
   ```

   ```
   U=$R/BadgeMaxxer/releases
   ```

   ```
   U=$U/latest/download
   ```

   ```
   curl -fsSL $U/install.sh | sh
   ```

4. What you see:
   - `Installing Termux packages: python ...` the first time (a download of about 120 MB).
   - `Plain Termux cannot run the Streamer (no Android build of node-av), use proot-distro Debian for Streaming`. A note, not an error.
   - `Fetching ...` and `Verified ...` for every file, then `Files saved to /data/data/com.termux/files/home/BadgeMaxxer (your session.json is never touched)`.
   - `Installing missing Python packages: websockets truststore ...`. In Termux it leaves out `davey`, which has no Android build. davey is only for the Watcher, which runs inside Debian.
   - `Starting BadgeMaxxer`. BadgeMaxxer starts, go on with [First start](#first-start).

BadgeMaxxer is now in `~/BadgeMaxxer`. In Termux, `~` is `/data/data/com.termux/files/home`.

## First start

The installer starts BadgeMaxxer. The first start asks for three things. After that it remembers them.

### GitHub login

BadgeMaxxer shows:

```
BadgeMaxxer needs you to log in with GitHub, star https://github.com/ItzMeShadow999/BadgeMaxxer and follow https://github.com/ItzMeShadow999
Open https://github.com/login/device and enter the code ABCD-1234
waiting for you to approve in the browser...
```

1. Open [github.com/login/device](https://github.com/login/device) in your phone's browser and log in.
2. Type the code that BadgeMaxxer shows and approve.
3. Switch back to Termux. It shows `✓ star · verified, thanks for the star` and `✓ follow · verified, thanks for following ItzMeShadow999`.

If you have not starred or followed yet, it says so and stops. Star and follow, then [start it again](#start-badgemaxxer-again). It does not ask for a new code.

BadgeMaxxer does not ask `Auto-type the code` on a phone, because no browser opens from Termux. You always type the code yourself.

### Discord token

1. BadgeMaxxer prints a snippet and the Network tab steps, then the menu **Use snippet**. On a phone pick **No (enter manually)**.
2. At `token:` paste your token (long-press, **Paste**). It shows stars. Press Enter.
3. It shows `✓ token · Saved to local state`.

### Cookie

In the menu **Cookie** pick **Auto fetch cookies**. It shows `✓ cookie · Base cookies fetched and saved (no cf_clearance)`.

### Then it runs by itself

- `loading detectable games catalog...`, then `✓ catalog · <number> verified titles loaded`.
- `✓ auth · Ingestion pipeline initialized`.
- If the account is not in the BadgeMaxxer help server, it joins it. When Discord wants a captcha, BadgeMaxxer cannot show it on a phone and says `Discord wants a captcha and no browser can open here, join manually:` followed by a discord.gg link. It goes on at once. Open the link in the Discord app if you want to join, or ignore it, it tries again on the next start.
- Then the main menu opens.

### Where your logins are saved

On Android you see this line when BadgeMaxxer saves your logins. It is normal:

```
secret store: no keyring BadgeMaxxer can use on this system, secrets are stored in plaintext with mode 0600.
```

Your token, cookie and GitHub login are saved as plain text in `~/BadgeMaxxer/session.json`. Mode 0600 means only Termux can read the file. Never share it, it holds your token.

### The main menu

`Select what badge to level`:

- Level up all
- Game Time
- Game Variety
- Streaming
- Start Watcher
- Inspect Discord Profile & Badges
- Manage Accounts
  - Switch Account
  - Add Another Account
  - Forget Account (removes the chosen account everywhere: its BadgeMaxxer, Streamer and Game Time logins, their stored tokens and its Game Time progress)
  - Refresh Credentials & Cookie (one menu: keep the token and cookie, enter a new token, fetch the cookies again or paste a cookie)
  - Configure Executable Fingerprint (Windows only)
- Exit

## Start BadgeMaxxer again

After you closed Termux, open it and type:

```
cd ~/BadgeMaxxer
```

```
P=.venv/bin/python
```

```
$P BadgeMaxxer.py
```

Running the five install lines again also works. That updates BadgeMaxxer and starts it.

For the Debian install, type `proot-distro login debian` first (see [Start streaming again](#start-streaming-again)).

### Shortcut

To start it with one word, `bmx`, make a small file once. Type these lines one by one:

```
B=$PREFIX/bin/bmx
```

```
echo cd ~/BadgeMaxxer > $B
```

```
P=.venv/bin/python
```

```
echo $P BadgeMaxxer.py >> $B
```

```
chmod +x $B
```

From now on this starts BadgeMaxxer:

```
bmx
```

This shortcut belongs to the Termux install. Debian gets its own, see [Shortcut in Debian](#shortcut-in-debian).

### Close BadgeMaxxer

Pick **Exit**, or press ESC in the main menu. CTRL, then c stops it at any time. ESC and **Exit** both play the shutdown animation (a bar with `CLOSING PROCESSES`) for a few seconds, and CTRL, then c stops the animation at once. To skip it, set `BADGEMAXXER_NO_CRT` to `1`, `true` or `yes` before you start BadgeMaxxer (see [Closing animation](troubleshooting.md#closing-animation)).

## Update

1. Stop the streamer (type `end` in its window) and the Watcher (CTRL, then c), then exit BadgeMaxxer.
2. In Termux, type the five install lines from [Install](#install) step 3 again.
3. If you use Debian too: type `proot-distro login debian`, then the five lines again in there. Each install only updates itself.

Your logins, settings and streamed hours stay.

## Game Time

On a phone two ways work, neither needs the Discord app: the **Endpoint run** and **Mobile Stand-ins**. Do not pick the first entry of the Game Time menu, `Recommended · Stand-ins`, it does not work on a phone.

### Endpoint run

BadgeMaxxer marks it `might not work` and warns you when you pick it: `! endpoint · this method might not work, Discord may not count it. Stand-ins are the recommended way.`

1. Main menu > **Game Time**.
2. Pick `Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work`.
3. Pick `Manual · run today's batch now`.

It sends up to 24 hours a day (Discord counts no more than that), 0.472 hours per title, and goes on with the next titles the next day. Run it once a day. The progress is kept in `GameTime/gametime_auto.json`, for this install and not for a single Discord account. Discord updates the badge progress within 24 to 48 hours.

- **Auto · send every day** (the daily task) is not available on Android. Setting it up ends with a message and nothing is scheduled, for example `crontab was not found, install cron first`, `No graphical terminal was found. ...` or `The daily task is set up for Windows Task Scheduler and Linux cron. On other systems start --run from your own scheduler in a terminal.` Run Manual once a day instead.
- **Stand-ins** do not work on a phone. They say `✗ discord · Stand-ins need the Discord desktop app on this device, on a phone use the Endpoint run` and go back.

### Mobile Stand-ins

Plays one game at a time in real time through Discord's servers, with the account BadgeMaxxer is logged in with. One hour of Game Time takes one hour, so the phone has to stay on with Termux open (it keeps the phone awake while it runs).

1. Node.js 22 or newer: type `pkg install nodejs` in Termux. Without it BadgeMaxxer says `Node.js is not installed.`, with an older one `Node.js <version> found, Node.js 22 or newer is required ...`.
2. Main menu > **Game Time** > `Mobile Stand-ins (Termux & Android)`.
3. It asks `How many games? [3] (0 = unlimited)`, `Hours per game? [10] (0 = unlimited)` and `Search a game name or press Enter for random unplayed games`. Enter takes the value in brackets.
4. It shows `playing <game>` and every 5 minutes a line with `(+5m credited)`.

- Type `change` and Enter to pick other games or hours.
- CTRL, then c stops it. It sends the last minutes to Discord before it ends, and the next start asks `Resume saved run? ... (Y/n)`.
- The progress is kept for each account in `GameTime/gametime_mobile_<account ID>.json`. **Manage Accounts** > **Forget Account** deletes it with the account.
- If Discord does not accept the account any more, it stops with `Discord did not accept this account's token, log in again (Manage Accounts > Switch Account or Add Another Account).`

## Game Variety

1. Main menu > **Game Variety**.
2. **How many games?**: pick a number, or `All (<number>)` for every game.
3. **Hours per game?**: `1h per game` is preselected.
4. It sends them and ends with `✓ completed · <n>/<n> titles processed (<hours>h total)`.

**Level up all** does the same and then offers Streaming. In Termux pick **Skip streaming**.

## Streaming

Streaming runs only inside Debian in Termux. Plain Termux says:

```
✗ streamer · the streamer does not run in plain Termux. Run these one by one: pkg install proot-distro, proot-distro install debian, proot-distro login debian, then run the install command again inside Debian (it is a separate install, you log in there once more)
```

This section does exactly that, step by step. How streaming counts, the modes and the commands in the streamer window are explained in [Streaming and the Watcher](streaming.md).

### Check your phone

In Termux:

```
uname -m
```

It must show `aarch64` (64-bit). With `armv7l` or `armv8l` (32-bit) Streaming cannot run: the streamer's video modules have no 32-bit build, see [Streaming on a 32-bit phone](#streaming-on-a-32-bit-phone). Everything in plain Termux still works.

### Set up Debian

In Termux:

```
pkg install -y proot-distro
```

```
proot-distro install debian
```

It downloads Debian (about 50 MB) and ends with `Start shell: proot-distro login debian`.

```
proot-distro login debian
```

The prompt changes to `root@localhost:~#`. You are now inside Debian. Check its version:

```
cat /etc/debian_version
```

It must start with `13` or higher. With `12.something` the streamer cannot run, see [Debian 12 (glibc too old)](#debian-12-glibc-too-old).

### Install BadgeMaxxer in Debian

Inside Debian (prompt `root@localhost:~#`):

```
apt update
```

```
apt install -y curl tmux
```

```
apt install -y python3-venv
```

Debian needs its own curl and Python. Without them the installer can pick up Termux's copies, and BadgeMaxxer then acts as if it ran in plain Termux.

Start tmux, so that BadgeMaxxer can later open the streamer and the Watcher in windows of their own:

```
tmux
```

A green bar appears at the bottom. Now type the five install lines from [Install](#install) step 3. The installer installs ffmpeg (`Installing system packages: ffmpeg ...`), the program files and the Python packages, then starts BadgeMaxxer.

This is a second, separate install in `/root/BadgeMaxxer`. Log in again like in [First start](#first-start): GitHub, token, cookie.

### Shortcut in Debian

Inside Debian, once, one line at a time:

```
B=/usr/local/bin/bmx
```

```
echo cd ~/BadgeMaxxer > $B
```

```
P=.venv/bin/python
```

```
echo $P BadgeMaxxer.py >> $B
```

```
chmod +x $B
```

From now on `bmx` inside Debian starts the Debian install.

### Start streaming

Inside Debian and tmux, in BadgeMaxxer:

1. Main menu > **Streaming**. The page shows your mode (preselected: `10 hours on, 30 min break, repeat`) and the voice channel (`Auto`). Change them there if you want, see [streaming.md](streaming.md#pick-a-mode).
2. Pick **Start streaming**. With the mode `Stream for a set time` it first asks **How long?**.
3. The first time, Node.js is missing:

   ```
   ! streamer · missing or too old on this system: node. Installing them needs administrator/root rights.
   ```

   Pick **Yes, install automatically**. You are root in Debian, so no password is asked. It ends with `✓ install · installed node`, then installs the streamer's packages: `✓ streamer · installed @lng2004/discord.js-selfbot-v13, @dank074/discord-video-stream`.
4. BadgeMaxxer opens the streamer in a new tmux window (`opened in a new tmux window with this account's token`) and Termux shows that window. The streamer logs in with BadgeMaxxer's account, joins a voice channel and goes live.

To stop the stream, type `end` in the streamer window and press Enter.

### Switch windows

tmux keeps several windows in one Termux screen. The bar at the bottom lists them with a number and a name. BadgeMaxxer is window `0`, the streamer window is called `streamer`.

To switch, tap **CTRL**, type `b`, then type the window number. CTRL, b, 0 goes back to BadgeMaxxer, which waits with `Press enter to return to menu`.

### Keep it running

- Leave Termux open in the background. Do not tap **Exit** in the Termux notification, that ends everything.
- Pull down the notification shade, find the Termux notification and tap **Acquire wakelock**, so Android does not pause Termux while the screen is off.
- If you join a voice channel with the same account on the phone, in the server the stream uses, the stream waits until you leave. Use voice in another server meanwhile.

### Start streaming again

After you closed Termux:

```
proot-distro login debian
```

```
tmux attach
```

If it says `no sessions`, start a new one, then BadgeMaxxer:

```
tmux
```

```
bmx
```

Then **Streaming** > **Start streaming**.

### Without tmux

You can also run the streamer in a second Termux session.

1. In BadgeMaxxer inside Debian, pick **Streaming** > **Start streaming** once, so it installs Node.js and the streamer's packages. Without tmux it then prints `! streamer · run it in another terminal, it asks for this account's token once: cd "/root/BadgeMaxxer/Streamer" && /usr/bin/node Streamer.js ...`. That line is too long to copy on a phone, use the short commands below.
2. Swipe in from the left edge of the screen and tap **NEW SESSION**.
3. In the new session:

   ```
   proot-distro login debian
   ```

   ```
   cd ~/BadgeMaxxer/Streamer
   ```

   ```
   node Streamer.js
   ```

4. It shows `Who is streaming today?`. Pick the same account as in BadgeMaxxer (not the alt) and press Enter.
5. Pick a mode with ↑ ↓ and Enter (preselected: `10 hours on, 30 min break, repeat`). It joins a voice channel by itself.

Swipe in from the left to switch between sessions.

Optional shortcut `stream` for the streamer, inside Debian, once:

```
B=/usr/local/bin/stream
```

```
S=~/BadgeMaxxer/Streamer
```

```
echo cd $S > $B
```

```
echo node Streamer.js >> $B
```

```
chmod +x $B
```

Then `stream` (inside Debian) starts the streamer.

## Watcher

The Watcher logs in with a second account (an alt), joins the voice channel of your stream and watches it. Details: [streaming.md](streaming.md#watcher).

It runs only inside Debian. It needs the `davey` package, which has no Android build. In plain Termux, **Start Watcher** says `✗ watcher · the Watcher does not run in plain Termux (davey has no Android build), run it inside proot-distro Debian like the streamer`.

The alt must be in the server where the stream runs. The streamer window shows that server in `voice · auto join: <server> / <channel>`.

### Start the Watcher

Inside Debian and tmux, with the stream running:

1. Go to BadgeMaxxer's window (CTRL, b, 0) and press Enter to get to the main menu.
2. Pick **Start Watcher**.
3. It opens a new tmux window: `opened in a new tmux window, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)`.
4. In that window, at `Choice [1/2]:`, type `1` to log the alt in with its email and password, or `2` and paste the alt's token at `Alt account token:`. Press Enter.
5. It finds the stream by itself. If it does not within 15 seconds, it says so: press Enter to keep waiting, or type the server ID and the voice channel ID.

To stop the Watcher, press CTRL, then c in its window. A second **Start Watcher** while one runs says `The watcher is already running in another window.`

The Watcher also tries to put the alt into the help server. Without a browser it says `Discord wants a captcha and no browser can open here, join manually:` and a discord.gg link. Open that link in the Discord app with the alt if the alt should join.

### Watcher without tmux

Without tmux, **Start Watcher** prints `! watcher · run it in another terminal, it asks for the alt account's token once: ...`. The long number at the end of that line is your account's user ID. Note it.

Swipe in from the left, tap **NEW SESSION**, then:

```
proot-distro login debian
```

```
cd ~/BadgeMaxxer
```

```
P=.venv/bin/python
```

```
$P Watcher/stream_watcher.py
```

At `User ID of the account to watch:` type that number, then pick `1` or `2` at `Choice [1/2]:` as in [Start the Watcher](#start-the-watcher).

## Uninstall

### Termux install

```
cd ~
```

```
rm -rf BadgeMaxxer
```

If you made the shortcut:

```
rm $PREFIX/bin/bmx
```

### Debian

In Termux, not inside Debian (type `exit` to leave Debian):

```
proot-distro remove debian
```

This deletes Debian with everything in it: BadgeMaxxer, Node.js and the logins saved there. Then delete the downloaded Debian image:

```
proot-distro clear-cache
```

### Everything at once

Uninstall the Termux app in Android's settings. That deletes all of the above.

### GitHub and Discord

- BadgeMaxxer keeps its GitHub login until you remove it: on GitHub, Settings > Applications > Authorized OAuth Apps.
- Your Discord token keeps working until Discord changes it, for example when you change your password.

## Problems

More error messages for all systems: [Troubleshooting](troubleshooting.md).

### A pasted line breaks apart

- Symptom: `curl: no URL specified`, `No such file or directory` for a piece of an address, or a command that does nothing.
- Cause: copying on the phone split the line in two.
- Fix: paste one line at a time and check it is one line before you press Enter. Use the short lines from this guide. If you type a quote yourself, use the keyboard's plain `'` or `"`, not a curly one.

### Errors about .bashrc in Debian

- Symptom: every `proot-distro login debian` prints bash errors that name `.bashrc`, and `bmx` or `stream` do not work.
- Cause: a shortcut line from an older guide landed in `.bashrc` broken (cut in two, or with curly quotes).
- Fix, inside Debian:

  ```
  cp /etc/skel/.bashrc ~/
  ```

  This puts back Debian's default file, old shortcuts in it are gone. Then make the shortcuts from this guide ([Shortcut in Debian](#shortcut-in-debian)). They do not touch `.bashrc`.

### bmx or stream: command not found

- You are in plain Termux. `stream` and Debian's `bmx` exist only inside Debian: type `proot-distro login debian` first.
- Or the shortcut was never made. Make it ([Shortcut](#shortcut), [Shortcut in Debian](#shortcut-in-debian)), or use the direct commands from [Start BadgeMaxxer again](#start-badgemaxxer-again) and [Without tmux](#without-tmux).

### Watcher does not run in plain Termux

- Symptom: in Termux, **Start Watcher** says `✗ watcher · the Watcher does not run in plain Termux (davey has no Android build), run it inside proot-distro Debian like the streamer`.
- Cause: davey, which the Watcher needs, has no Android build. The installer leaves it out in Termux.
- Fix: run the Watcher inside Debian, see [Watcher](#watcher).

### Streaming says plain Termux inside Debian

- Symptom: inside Debian (prompt `root@localhost`) Streaming says `the streamer does not run in plain Termux`.
- Cause: Termux's Python runs instead of Debian's.
- If you started it with `bmx`: inside Debian, `bmx` is still the Termux shortcut. Make the [Shortcut in Debian](#shortcut-in-debian).
- Otherwise the installer ran before Debian had its own Python. Fix, inside Debian:

  ```
  apt install -y python3-venv
  ```

  ```
  rm -rf ~/BadgeMaxxer/.venv
  ```

  Then type the five install lines again. Your logins in Debian stay.

### Debian 12 (glibc too old)

- Symptom: `✗ streamer · this system has glibc 2.36, the streamer's WebRTC module needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer)`.
- Cause: Debian 12, from an older proot-distro. `cat /etc/debian_version` shows `12.something`.
- Fix: install Debian again, then follow [Set up Debian](#set-up-debian) and the steps after it. The logins inside Debian are lost, you log in again. In Termux (type `exit` to leave Debian):

  ```
  proot-distro remove debian
  ```

  ```
  proot-distro install debian
  ```

### Native bindings for android

- Symptom: Streaming in Debian fails with `native bindings are not compiled for your platform (android-arm64)`.
- Cause: Termux's own Node.js runs the streamer instead of Debian's.
- Fix: inside Debian, `which node` must show `/usr/bin/node`. If it shows a path that starts with `/data/data/com.termux`, leave Debian (`exit`) and remove Termux's Node.js:

  ```
  pkg uninstall nodejs
  ```

  Then, inside Debian, **Streaming** > **Start streaming** again. BadgeMaxxer offers to install Node.js for Debian.

### Streaming on a 32-bit phone

- Symptom: inside Debian, **Start streaming** stops before it installs anything with `✗ streamer · the streamer needs a 64-bit system (x86_64 or arm64), this one is <arch>`.
- Cause: the streamer's video modules have builds only for 64-bit (`aarch64`, `x86_64`).
- Fix: none on this phone. Stream from a 64-bit phone or a computer. `armv8l` means 32-bit Android or a 32-bit Termux build on a 64-bit processor. Only in the second case does a new Termux from the `universal.apk` help (see [Get Termux](#get-termux); uninstalling Termux deletes everything in it).

### Process completed (signal 9)

- Symptom: `[Process completed (signal 9) - press Enter]`, the stream or the Debian session ends by itself.
- Cause: Android 12 and newer stops extra processes of apps, and the stream needs several.
- Fix: tap **Acquire wakelock** in the Termux notification. On Android 14 and newer also turn on Settings > System > Developer options > **Disable child process restrictions** (Developer options appear after tapping **Build number** in About phone 7 times). For older Android versions see [Termux issue 2366](https://github.com/termux/termux-app/issues/2366).

### Stream ends with nothing counted

- Symptom: `stream · ended · nothing counted, nobody else joined the voice channel`.
- Cause: nobody watched the stream.
- Fix: run the [Watcher](#watcher) on an alt, or have a friend join the voice channel. See [streaming.md](streaming.md#how-streaming-counts).

### Paste with CTRL, then v does not work

- Symptom: at a token prompt `Could not read the clipboard, paste with Ctrl+Shift+V or a right click.` (BadgeMaxxer) or `ctrl+v needs a clipboard tool ...` (streamer).
- Fix: paste with a long-press on the screen and **Paste**.

### Installer cannot find the release

- Symptom: `Could not load release checksums, nothing was installed: could not find the latest release on github.com. Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page.`
- Cause: no connection to github.com, or GitHub did not answer.
- Fix: check the internet connection and try again. Or name the version yourself: look up the newest tag on the [Releases page](https://github.com/ItzMeShadow999/BadgeMaxxer/releases), type it like this (with that tag), then the five install lines again:

  ```
  export BADGEMAXXER_TAG=v1.4.4
  ```
