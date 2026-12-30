# Troubleshooting

One section per problem. Each one shows what you see, why it happens and how to fix it.

- Messages are shown without the time at the start of the line. Parts in `<...>` change (paths, versions, numbers). In BadgeMaxxer, `✓` means done, `!` a warning, `✗` an error and `·` a note.
- Commands for Windows go into **PowerShell**. Commands for Linux and macOS go into a **Terminal**. Phone commands go into **Termux**, or into Debian inside Termux where it says so.
- Install guides: [Windows](windows.md), [Linux](linux.md), [macOS](macos.md), [Android](android.md). Streaming and the Watcher: [Streaming](streaming.md).
- Still stuck? Ask in the BadgeMaxxer Discord server (link at the top of the [README](../README.md)) and paste the whole message.

**Install**

- [Installer says HTTP 403](#installer-says-http-403)
- [Installer cannot find the latest release](#installer-cannot-find-the-latest-release)
- [Installer checksum error](#installer-checksum-error)
- [Python is missing or too old](#python-is-missing-or-too-old)
- [Could not create a virtual environment](#could-not-create-a-virtual-environment)
- [CERTIFICATE_VERIFY_FAILED](#certificate_verify_failed)

**First start**

- [Secret store says plaintext](#secret-store-says-plaintext)
- [GitHub login, star and follow](#github-login-star-and-follow)
- [Captcha and no browser](#captcha-and-no-browser)
- [Token or cookie rejected](#token-or-cookie-rejected)
- [Ctrl+V does not paste the token](#ctrlv-does-not-paste-the-token)
- [GitHub code autofill](#github-code-autofill)
- [Closing animation](#closing-animation)

**Game Time**

- [Game Time says missing](#game-time-says-missing)
- [Stand-ins on a phone](#stand-ins-on-a-phone)

**Before the stream starts**

- [Streaming in plain Termux](#streaming-in-plain-termux)
- [Node.js is too old](#nodejs-is-too-old)
- [Node.js does not start](#nodejs-does-not-start)
- [ffmpeg is missing](#ffmpeg-is-missing)
- [ffmpeg has no libx264](#ffmpeg-has-no-libx264)
- [ffmpeg development build](#ffmpeg-development-build)
- [glibc is too old](#glibc-is-too-old)
- [musl systems such as Alpine](#musl-systems-such-as-alpine)
- [32-bit devices](#32-bit-devices)
- [Terminal window does not open](#terminal-window-does-not-open)

**While streaming**

- [Stream keeps restarting](#stream-keeps-restarting)
- [Streamer already running](#streamer-already-running)
- [Stuck in a break](#stuck-in-a-break)
- [Stream waits for your other device](#stream-waits-for-your-other-device)
- [Hours do not count](#hours-do-not-count)
- [Stream has no sound](#stream-has-no-sound)
- [Break and voice channel settings](#break-and-voice-channel-settings)

**Server mode and tray (Linux)**

- [badgemaxxer: command not found](#badgemaxxer-command-not-found)
- [Server mode streamer stops or keeps restarting](#server-mode-streamer-stops-or-keeps-restarting)
- [No tray icon on Linux](#no-tray-icon-on-linux)
- [Already streams warning](#already-streams-warning)

**Watcher**

- [Watcher already running](#watcher-already-running)
- [Watcher needs Python 3.11 on Windows](#watcher-needs-python-311-on-windows)
- [Watcher on Windows on ARM](#watcher-on-windows-on-arm)
- [Watcher could not install davey](#watcher-could-not-install-davey)
- [Watcher cannot find the stream](#watcher-cannot-find-the-stream)

**Phone (Termux)**

- [Commands break on a phone](#commands-break-on-a-phone)
- [Command not found in Termux](#command-not-found-in-termux)

---

## Installer says HTTP 403

**You see** (Windows, older installer):

```text
Could not load release checksums, nothing was installed: The remote server returned an error: (403) Forbidden.
```

The end of the line can also be another text with `403` or `rate limit` in it.

Linux, macOS and Termux, older installer:

```text
Could not load release checksums, nothing was installed: could not find the latest release (set BADGEMAXXER_TAG to pick one)
```

**Why:** Installers up to v1.3.10 asked GitHub's API for the newest version first. Without a GitHub login the API answers only 60 of these questions per hour for each internet connection. Shared networks, VPNs and repeated tries use them up. Nothing is wrong with the release.

**Fix:** Run the install command again. It downloads the current installer, which no longer asks the API.

Windows (PowerShell):

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

Linux, macOS, Termux (Terminal):

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

On a phone, use the [short lines](#commands-break-on-a-phone) instead.

If you run an installer file you saved earlier, name the version yourself, then it skips the lookup. See [Installer cannot find the latest release](#installer-cannot-find-the-latest-release), step 3.

## Installer cannot find the latest release

**You see** (Linux, macOS, Termux):

```text
curl: (6) Could not resolve host: github.com
  Could not load release checksums, nothing was installed: could not find the latest release on github.com. Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page.
```

The first line comes from curl and names the reason, it can look different.

Windows:

```text
Could not load release checksums, nothing was installed: could not reach github.com to find the latest release (<reason>). Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page.
```

or

```text
Could not load release checksums, nothing was installed: could not find the latest release on github.com. Set BADGEMAXXER_TAG to a tag from the Releases page.
```

**Why:** The installer asks https://github.com which version is the newest. It got no answer (no connection, blocked network, proxy, a Wi-Fi login page) or an answer without a version.

**Fix:**

1. Open https://github.com/ItzMeShadow999/BadgeMaxxer/releases in a browser on the same device. If the page does not load, fix the connection first: try another network, or turn a VPN off (or on).
2. Run the install command again (see [Installer says HTTP 403](#installer-says-http-403) for the commands).
3. Still failing although the page loads: name the version yourself. The newest version is at the top of the Releases page, it looks like `v1.4.4`. Replace `v1.4.4` below with it.

   Windows (PowerShell), two commands:

   ```powershell
   $env:BADGEMAXXER_TAG = "v1.4.4"
   ```

   ```powershell
   irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
   ```

   The version stays set until you close this PowerShell window.

   Linux, macOS (Terminal):

   ```sh
   curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | BADGEMAXXER_TAG=v1.4.4 sh
   ```

   Termux: first this line, then the [short lines](#commands-break-on-a-phone):

   ```sh
   export BADGEMAXXER_TAG=v1.4.4
   ```

Name the newest version. An older one can miss files the installer expects, then you get a [checksum error](#installer-checksum-error).

## Installer checksum error

**You see** one of these:

```text
Could not load release checksums, nothing was installed: SHA256SUMS of release <tag> is missing or unreadable. Check that the tag exists on https://github.com/ItzMeShadow999/badgemaxxer/releases and that github.com is reachable.
```

```text
Could not install <file> : no checksum listed for <file> in SHA256SUMS
```

```text
Could not install <file> : checksum mismatch (expected <64 letters and digits>, got <64 letters and digits>)
```

```text
Could not install <file> : download failed
```

```text
Could not load release checksums, nothing was installed: invalid release tag '<tag>'
```

On Windows a failed download shows Windows' own reason after `Could not install <file> :`.

**Why:** The installer checks every file against the list of checksums of the release (`SHA256SUMS`) before it puts anything in place. If one check fails it stops and changes nothing. Your old files and your logins stay as they were.

- `SHA256SUMS of release <tag> is missing or unreadable`: the list could not be downloaded. The tag does not exist (a typo in `BADGEMAXXER_TAG`), github.com could not be reached, or the release is brand new: right after a new release GitHub needs about a minute until it is there.
- `no checksum listed`: the version you install does not have that file. This happens when `BADGEMAXXER_TAG` names an older version than the installer expects, for example `v1.3.9`, which has no `GameTime` files.
- `checksum mismatch`: the downloaded file is not the released one. A broken download, a proxy or an antivirus changed it.
- `download failed`: https://raw.githubusercontent.com could not be reached, or the file does not exist in that tag (HTTP 404, for example with a very old version).
- `invalid release tag`: `BADGEMAXXER_TAG` has a typo.

**Fix:**

1. Wait a few minutes, then run the install command again (see [Installer says HTTP 403](#installer-says-http-403)).
2. If you set `BADGEMAXXER_TAG`, remove it. Windows: close PowerShell and open a new one. Linux, macOS, Termux:

   ```sh
   unset BADGEMAXXER_TAG
   ```

3. `checksum mismatch` again: try another network, and turn off HTTPS scanning in your antivirus. If it still fails, report it in the Discord server with the whole message. Do not try to get around the check.
4. `SHA256SUMS of release <tag> is missing or unreadable` for more than an hour although that tag is on the Releases page: report it, the release itself is incomplete.

## Python is missing or too old

**You see** (Linux, macOS, Termux):

```text
Python 3.9 or newer is required. Install it with your package manager (for example: sudo apt install python3 python3-venv, sudo dnf install python3 or sudo pacman -S python), on macOS from https://www.python.org/downloads/, then run this again.
```

Windows: the installer first tries to install Python itself:

```text
Python 3.9 or newer not found, installing it with winget ...
```

and if that does not work:

```text
Python 3.9 or newer is required. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again.
```

Termux: `Missing packages: python. Run: pkg install python` when the command `pkg` is missing, or `pkg could not install: python. Run it yourself: pkg install python` when `pkg install` fails.

**Why:** BadgeMaxxer needs Python 3.9 or newer. The installer looks for `python3` and `python` (Windows: `py -3`, `python`, `python3`) and found none that is new enough.

**Fix:** Install Python, then run the install command again (see [Installer says HTTP 403](#installer-says-http-403)).

Check which Python you have. Windows (PowerShell):

```powershell
py -3 --version
```

Linux, macOS:

```sh
python3 --version
```

Windows (PowerShell). Python 3.12 is a good choice, the [Watcher needs 3.11 or newer](#watcher-needs-python-311-on-windows):

```powershell
winget install -e --id Python.Python.3.12
```

Then close PowerShell and open a new one. Without winget: download Python from https://www.python.org/downloads/ and tick **Add python.exe to PATH** in the first screen of the setup.

Debian, Ubuntu:

```sh
sudo apt install python3 python3-venv
```

Fedora:

```sh
sudo dnf install python3
```

Arch:

```sh
sudo pacman -S python
```

openSUSE:

```sh
sudo zypper install python3
```

macOS: download Python from https://www.python.org/downloads/ and install it, then open a new Terminal window.

Termux:

```sh
pkg install python
```

## Could not create a virtual environment

**You see:**

```text
Could not create a virtual environment in /home/<you>/BadgeMaxxer/.venv. On Debian or Ubuntu install python3-venv, on Termux python-ensurepip-wheels, then run this again.
```

Above it Python often says `The virtual environment was not created successfully because ensurepip is not available.` On Debian and Ubuntu the installer also said at the start:

```text
Missing system packages: python3-venv. Run as root: apt-get install python3-venv
```

or `apt could not install: python3-venv. Install them yourself: sudo apt install python3-venv`.

**Why:** On Linux, macOS and Termux the installer puts BadgeMaxxer's Python packages into its own folder, `~/BadgeMaxxer/.venv`. Debian and Ubuntu ship the part of Python that makes this folder as a separate package (`python3-venv`), Termux too (`python-ensurepip-wheels`). The installer adds it by itself when it can (with sudo, or as root). It cannot when your user has no sudo rights or apt failed.

**Fix:**

Debian, Ubuntu:

```sh
sudo apt install python3-venv
```

No sudo rights: ask the person who runs the computer to install `python3-venv`.

Termux, two lines:

```sh
P=python-ensurepip-wheels
```

```sh
pkg install $P
```

Then run the install command again (see [Installer says HTTP 403](#installer-says-http-403)). It repairs a half-made `.venv` by itself.

## CERTIFICATE_VERIFY_FAILED

**You see:**

```text
✗ github · could not start GitHub login (GitHub's certificate could not be verified. Open https://github.com once in your browser, turn off HTTPS scanning in your antivirus or disconnect a VPN, then try again)
```

or the same text inside `✗ star · could not verify your star (...). BadgeMaxxer needs this check to run.`, or a message with `[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate`, for example:

```text
✗ auth · Could not reach Discord ([SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate (_ssl.c:<number>)), check the internet connection
```

**Why:** Python could not check the certificate of github.com or discord.com. Windows downloads some root certificates only when a browser needs them the first time. Antivirus programs with HTTPS scanning, some VPNs and company proxies replace the certificates with their own. With Python 3.10 or newer, BadgeMaxxer uses the package `truststore`, which checks certificates the way your system and your browser do. Python 3.9 cannot use it.

**Fix:** Try these in order.

1. Open https://github.com and https://discord.com once in your browser (Windows: Edge or Chrome), then start BadgeMaxxer again.
2. Run the install command again (see [Installer says HTTP 403](#installer-says-http-403)). With Python 3.10 or newer it installs `truststore` when it is missing.
3. Turn off HTTPS scanning (also called SSL or web scanning) in your antivirus, or disconnect the VPN.
4. Python 3.9: install a newer Python, see [Python is missing or too old](#python-is-missing-or-too-old), then run the install command again.
5. macOS with Python from python.org: open Finder > Applications > the Python 3 folder and double-click **Install Certificates.command**, then start BadgeMaxxer again.

## Secret store says plaintext

**You see** a line that starts with `secret store:` (often right before the banner) or, under the banner, `! startup · `, followed by one of these:

Linux without `secret-tool`:

```text
install libsecret's secret-tool to keep secrets in the desktop keyring, until then they are stored in plaintext with mode 0600.
```

Linux, keyring locked or not reachable (for example over SSH):

```text
could not reach the desktop keyring (locked or no session), secrets are stored in plaintext with mode 0600.
```

```text
could not read from the desktop keyring (locked, no session or secret-tool missing). Saved secrets stay there and are used again once the keyring can be reached.
```

macOS, Termux and Debian inside Termux:

```text
no keyring BadgeMaxxer can use on this system, secrets are stored in plaintext with mode 0600.
```

Debian inside Termux may show the `secret-tool` line instead.

Windows (rare): `Windows DPAPI failed, secrets are stored in plaintext.`, `could not read the Windows user name, file permissions were not tightened.` or `could not tighten permissions on <file>.`

**Why:** BadgeMaxxer saves your Discord token, cookie and GitHub login in `session.json` in the BadgeMaxxer folder. On Windows they are encrypted for your Windows user. On Linux they go into the desktop keyring through the program `secret-tool`. Where neither is possible they are written as plain text into `session.json`, and only your user can read the file (mode 0600). BadgeMaxxer works the same in both cases.

**Fix:**

- **macOS, Termux, Debian in Termux:** nothing to fix, this is expected. A phone has no desktop keyring, so ignore the `secret-tool` line there. Never share `session.json`, `Watcher/watcher_session.json`, `Streamer/streamertoken2.json` or the files in `Streamer/accounts/` and `GameTime/accounts/`.
- **Windows:** nothing to fix. BadgeMaxxer still works.
- **Linux desktop, secret-tool missing:** install it, then start BadgeMaxxer again. It moves the saved secrets into the keyring by itself. It needs a running keyring, for example GNOME Keyring or KWallet.

  Debian, Ubuntu:

  ```sh
  sudo apt install libsecret-tools
  ```

  Fedora:

  ```sh
  sudo dnf install libsecret
  ```

  Arch:

  ```sh
  sudo pacman -S libsecret
  ```

  openSUSE:

  ```sh
  sudo zypper install secret-tool
  ```

- **Linux, keyring locked or not reachable:** unlock the keyring (log in to your desktop, or open your keyring app and unlock it), then start BadgeMaxxer again. Over SSH the desktop keyring is usually not reachable. If BadgeMaxxer asked for your token again although you entered it before, this was the reason.

### session.json could not be read

```text
! startup · session.json could not be read (<reason>), moved it to session.json.broken-<number> and started fresh.
```

The file was damaged, for example by editing it by hand or a crash while it was written. BadgeMaxxer keeps the old file next to it and starts like the first time: log in with GitHub and enter your token and cookie again.

## GitHub login, star and follow

**You see** at the start:

```text
· BadgeMaxxer needs you to log in with GitHub, star https://github.com/ItzMeShadow999/BadgeMaxxer and follow https://github.com/ItzMeShadow999
· Open https://github.com/login/device and enter the code <XXXX-XXXX>
· waiting for you to approve in the browser...
```

and then one of these:

```text
✗ star · you have not starred ItzMeShadow999/BadgeMaxxer. Star it, then run BadgeMaxxer again.
✗ follow · you are not following ItzMeShadow999. Follow https://github.com/ItzMeShadow999, then run BadgeMaxxer again.
✗ github · login timed out, run BadgeMaxxer again
✗ github · login was cancelled
✗ github · could not start GitHub login (<reason>)
✗ star · could not verify your star (<reason>). BadgeMaxxer needs this check to run.
✗ star · GitHub rejected the login, run BadgeMaxxer again.
✗ star · GitHub login is no longer valid, run BadgeMaxxer again to log in.
```

**Why:** BadgeMaxxer only runs for GitHub accounts that star the repository and follow its author. It checks both at every start. The login asks GitHub for no permissions, it only tells BadgeMaxxer which GitHub account you are.

**Fix:**

1. Open https://github.com/login/device on any device where you are logged in to GitHub, your phone works too. Type the code from the terminal. If you picked `Yes` at `Auto-type the code` and it did not work, see [GitHub code autofill](#github-code-autofill). Over SSH and in Termux the page does not open by itself, type the code by hand. Approve within 15 minutes, otherwise you get `login timed out`.
2. Star: open https://github.com/ItzMeShadow999/BadgeMaxxer and click **Star** at the top right.
3. Follow: open https://github.com/ItzMeShadow999 and click **Follow**.
4. Use the same GitHub account for all three steps. Start BadgeMaxxer again. It shows `✓ star · verified, thanks for the star` and `✓ follow · verified, thanks for following ItzMeShadow999`.

Other reasons in brackets:

- `GitHub rate limit hit (HTTP 403), try again in a while`: wait about an hour.
- `GitHub's certificate could not be verified ...`: see [CERTIFICATE_VERIFY_FAILED](#certificate_verify_failed).
- `GitHub login is no longer valid` or `GitHub rejected the login`: the access was removed or ran out. Start BadgeMaxxer again, it asks you to log in again.
- Logged in with the wrong GitHub account: on GitHub open Settings > Applications > Authorized OAuth Apps, revoke BadgeMaxxer there, then start BadgeMaxxer again and log in with the right account.

## GitHub code autofill

**You see** at the GitHub login, before your browser opens:

```text
Auto-type the code
Yes (I am logged in to GitHub in my browser)
No (I will paste it)
```

After you pick **Yes**, one of these:

```text
Hands off the mouse and keyboard while the code is entered (mouse into a screen corner aborts)
✓ github · code entered, click Authorize in the browser if it asks
! github · could not read the screen (<reason>)
! github · could not find the GitHub buttons on screen, typing the code instead
! github · code did not land, typing it again
! github · could not type the code (<reason>), paste it from your clipboard
! tag · the Detecting tag needs an X11 desktop (no DISPLAY found)
! tag · the Detecting tag needs tkinter, install it with: sudo apt install python3-tk (Debian/Ubuntu), sudo dnf install python3-tkinter (Fedora) or sudo pacman -S tk (Arch)
! tag · could not start the Detecting tag (<reason>)
```

**Why:** The autofill is optional. It uses `pyautogui` to move the mouse and type, and `pillow` to look for GitHub's green buttons on your screen. BadgeMaxxer installs both on first use. It only works when the GitHub page is in front, you are logged in to GitHub in that browser, and the buttons are visible. Another window on top of the page, a very small or very large browser zoom, or a locked or switched-off screen can hide them. On Linux, desktops without X11 may not let it read the screen or type. The small blue label next to the pointer (`Detecting`, `Autofilling`, `Click this`) needs PowerShell on Windows and an X11 desktop with `tkinter` on Linux. macOS draws none. BadgeMaxxer never clicks **Authorize** for you, it only moves the pointer onto that button.

**Fix:**

1. Take your hands off the mouse and keyboard until it says `code entered`. Moving the mouse into a screen corner stops it, you then paste the code yourself (it is in your clipboard).
2. If the page opens slowly and the code lands too early, raise the wait. The default is 6 seconds, the lowest value is 2. Windows (PowerShell), stays set in that window:

```powershell
$env:BADGEMAXXER_AUTOFILL_DELAY = "12"
```

Linux and macOS:

```sh
BADGEMAXXER_AUTOFILL_DELAY=12 ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

3. To never be asked, set `BADGEMAXXER_NO_AUTOFILL` to `1`, `true` or `yes` the same way. BadgeMaxxer then opens the page and you paste the code. You can also just pick **No** each time.
4. For the Linux label only: install `tkinter` with the command in the message. The autofill works without the label.

## Closing animation

**You see** after **Exit** or Ctrl+C: the banner, then a bar with `CLOSING PROCESSES` and a percent counter, then the screen clears.

**Why:** It is a short shutdown animation. It plays only in a real terminal window that is at least 10 columns wide and 4 rows high, otherwise the screen is just cleared. Over a slow SSH connection or in a small window it can take longer than a few seconds.

**Fix:** Press Ctrl+C to stop it at once. To skip it, set `BADGEMAXXER_NO_CRT` to `1`, `true` or `yes` before you start BadgeMaxxer. Windows (PowerShell), stays set in that window:

```powershell
$env:BADGEMAXXER_NO_CRT = "1"
```

Linux, macOS and Termux:

```sh
BADGEMAXXER_NO_CRT=1 ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

## Captcha and no browser

**You see** at the start, over SSH, in Termux or without a desktop:

```text
· Joining the BadgeMaxxer help server (<invite link>) ...
! support · Discord wants a captcha and no browser can open here, join manually: <invite link>
```

The Watcher window shows `Discord wants a captcha and no browser can open here, join manually: <invite link>`.

With a browser the captcha page opens instead:

```text
· Captcha page: http://127.0.0.1:<port>/ (opened in your browser, waiting up to 240s)
```

or `(open it in a browser on this device, waiting up to 240s)`. The Watcher waits up to 90 seconds and then goes on. Older versions said `opened in your browser` even when nothing opened, and waited 4 minutes.

**Why:** At the start BadgeMaxxer joins its help server with your account, the Watcher does it once with the alt. Sometimes Discord wants a captcha first. The captcha page runs only on this device (`127.0.0.1`), another device cannot open it. Without a browser BadgeMaxxer skips the join at once and goes on.

**Fix:**

- Nothing is needed for BadgeMaxxer to work. It tries again at the next start.
- To join anyway: open the link at the end of the message in the Discord app or in a browser, logged in with the same account. For the Watcher message use the alt account. The alt has to be in the server where the stream runs, see [Watcher cannot find the stream](#watcher-cannot-find-the-stream).
- With a browser: solve the captcha before the time runs out. The page then says `Done, you can close this tab.`

Other help server messages, all harmless:

```text
! support · captcha not solved in time, will try again next start
! support · captcha rejected by Discord, join manually: <invite link>
! support · join skipped (HTTP 429), will try again next start
! support · blocked (HTTP 403) <detail>, check your cookie in 'Manage Accounts > Refresh Credentials & Cookie', will try again next start. Manual: <invite link>
```

For `blocked (HTTP 403)` see [Token or cookie rejected](#token-or-cookie-rejected).

## Token or cookie rejected

**You see** in BadgeMaxxer:

```text
✗ auth · Discord rejected the account token (HTTP 401). It is incomplete or Discord reset it (logout, password change), a fresh token is needed.
```

followed by the menu **Token rejected** with `Enter a new token now` and `Skip`. Or:

```text
✗ auth · Discord refused the account check (HTTP 403), update the cookie or token in 'Manage Accounts > Refresh Credentials & Cookie'
✗ batch <n> · [403] Authentication failed, update the token or cookie in 'Manage Accounts > Refresh Credentials & Cookie'
```

In the Game Time Endpoint run:

```text
✗ batch <n> · [401] Authentication failed, run BadgeMaxxer once and refresh the credentials, stopping, the next run continues from title <number>
```

In the streamer window:

```text
login failed: <reason>
BadgeMaxxer's token was rejected, enter the token here
```

or `gateway  · discord does not accept the token any more (code 4004), stopping. ...`

In the Watcher window:

```text
Gateway closed the connection: 4004 authentication failed (bad or expired token)
Saved token removed. Run the watcher again to enter a new one.
```

**Why:** Discord makes a token invalid when you log out of that session, change the password, or after a security check. `401` means the token is no longer valid. `403` usually means Discord's protection (Cloudflare) blocked the request: the cookie expired or belongs to another network.

**Fix:**

1. Get a fresh token as in the first start of your guide: [Windows](windows.md#first-start), [Linux](linux.md#first-start), [macOS](macos.md#first-start), [Android](android.md#first-start).
2. At the **Token rejected** menu pick `Enter a new token now` and paste it. Later: main menu > **Manage Accounts** > **Refresh Credentials & Cookie** > `Enter a new token`.
3. For `403`: main menu > **Manage Accounts** > **Refresh Credentials & Cookie** > `Paste your cookie`. BadgeMaxxer prints the steps to copy the cookie from the `@me` request in your browser.
4. Streamer window: paste the new token there when it asks. If it stopped with code 4004, start Streaming in BadgeMaxxer again after step 2.
5. Watcher: start it again (Start Watcher) and paste the alt account's new token.

## Ctrl+V does not paste the token

**You see** in the streamer window, after you press Ctrl+V at a token prompt:

```text
ctrl+v needs a clipboard tool (Termux: pkg install termux-api + the Termux:API app, Linux: xclip or wl-clipboard). long-press paste and Ctrl+Shift+V still work
```

**Why:** The streamer reads every key itself, so that the token stays hidden. For Ctrl+V it asks a clipboard program for the text. On Linux and in Termux that program may be missing.

**Fix:** Paste the way your terminal does it, that always works:

- Linux: Ctrl+Shift+V, or right-click > Paste.
- Phone: long-press in Termux, then **Paste**.
- Windows: right-click in the window.

Or install a clipboard program, then Ctrl+V works too. Debian, Ubuntu with Wayland:

```sh
sudo apt install wl-clipboard
```

Debian, Ubuntu with X11:

```sh
sudo apt install xclip
```

## Game Time says missing

**You see** when you pick **Game Time**:

```text
✗ game time · missing: <BadgeMaxxer folder>/GameTime/GameTime.py, run the install command again to get all files
```

Version 1.3.9 shows the same line without the part after the comma. Or:

```text
✗ stand-ins · missing: <BadgeMaxxer folder>/GameTime/StandIns.py
```

Version 1.4.0 and newer show the stand-ins line without a hint. The cure is the same.

**Why:** The installers of version 1.3.9 did not download the `GameTime` folder. Later installers do.

**Fix:** Pick **Exit** in BadgeMaxxer, close any streamer or Watcher window, then run the install command again. It keeps your logins and settings.

Windows (PowerShell):

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

Linux, macOS, Termux (Terminal):

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

On a phone use the [short lines](#commands-break-on-a-phone). Game Time works on a phone too, with the Endpoint run, see [Stand-ins on a phone](#stand-ins-on-a-phone).

## Stand-ins on a phone

**You see** when you pick **Stand-ins** in Termux:

```text
✗ discord · Stand-ins need the Discord desktop app on this device, on a phone use the Endpoint run
```

Older versions asked `What are you using Discord on?` and said for Mobile: `Discord has patched the endpoint Game Time used on mobile, so it no longer counts.` That text is out of date.

**Why:** Stand-ins start small programs that the Discord desktop app on the same computer sees as games. The Discord app on a phone cannot see other programs. The first entry of the Game Time menu, `Recommended · Stand-ins`, is the recommended way on a computer, not on a phone.

**Fix:** Use the Endpoint run or [Mobile Stand-ins](android.md#mobile-stand-ins), neither needs the Discord app. For the Endpoint run (BadgeMaxxer marks it `might not work` and warns that Discord may not count it):

1. Main menu > **Game Time** > `Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work`.
2. Pick `Manual · run today's batch now`.
3. Run it once a day. The daily task (`Auto`) only works on Windows (Task Scheduler) and on Linux with cron, not in Termux.

## Streaming in plain Termux

**You see:**

```text
✗ streamer · the streamer does not run in plain Termux. Run these one by one: pkg install proot-distro, proot-distro install debian, proot-distro login debian, then run the install command again inside Debian (it is a separate install, you log in there once more)
```

The installer already says in Termux: `Plain Termux cannot run the Streamer (no Android build of node-av), use proot-distro Debian for Streaming`.

**Why:** The streamer's video part has no build for Android, and Termux's Node.js is an Android program. Debian inside Termux (proot-distro) is a normal Linux, there it works. Only on 64-bit phones, see [32-bit devices](#32-bit-devices).

**Fix:** In Termux, one line at a time:

```sh
pkg install proot-distro
```

```sh
proot-distro install debian
```

```sh
proot-distro login debian
```

You are now inside Debian. Install curl:

```sh
apt update
```

```sh
apt install -y curl
```

Then install BadgeMaxxer again with the [short lines](#commands-break-on-a-phone). This is a second, separate install: you log in with GitHub and enter your token and cookie once more. In BadgeMaxxer pick **Streaming** > **Start streaming**. When it offers Node.js and ffmpeg, pick `Yes, install automatically`.

Every new Termux session starts outside Debian. Type `proot-distro login debian` first, see [Command not found in Termux](#command-not-found-in-termux).

## Node.js is too old

**You see** after **Streaming** > **Start streaming**:

```text
! streamer · missing or too old on this system: node. Installing them needs administrator/root rights.
```

with the menu **Install now?** (`Yes, install automatically`, `No, I will install them myself`). On macOS the line ends with `BadgeMaxxer installs them with Homebrew.` If Node.js is still too old after that:

```text
✗ streamer · Node.js v<version> is too old, the streamer needs Node.js 22.18 or newer
```

```text
✗ streamer · Node.js was not found on PATH, install Node.js 22.18 or newer from https://nodejs.org and run BadgeMaxxer again
```

The installer already warns. Debian and Ubuntu:

```text
Node.js v<version> is too old for the Streamer (needs 22.18 or newer), BadgeMaxxer checks this again when you start Streaming
```

macOS:

```text
Streaming needs Node.js 22.18 or newer and ffmpeg. Install with Homebrew (https://brew.sh): brew install node ffmpeg
```

On an Intel Mac without Homebrew:

```text
Streaming needs Node.js 22.18 or newer (https://nodejs.org) and ffmpeg with libx264 (https://ffmpeg.org/download.html). Homebrew does not install on Intel Macs any more.
```

**Why:** The streamer needs Node.js 22.18 or newer. Many systems ship an older one: Debian 12 has 18, Debian 13 has 20, Ubuntu 22.04 has 12, Ubuntu 24.04 has 18.

**Fix:** Pick `Yes, install automatically`. What it does:

- **Windows:** installs Node.js LTS with winget. Windows asks for administrator permission (UAC), approve it.
- **Debian, Ubuntu, Debian in Termux:** adds the NodeSource package source and installs Node.js 24 with apt.
- **Fedora:** the same with dnf.
- **Arch:** `pacman -Syu nodejs npm`. This updates every package on the system, BadgeMaxxer says so before it asks.
- **openSUSE:** `zypper install nodejs24 npm24`.
- **macOS:** `brew install node`. Without Homebrew you see `Homebrew was not found, BadgeMaxxer uses it to install Node.js and ffmpeg on macOS. ...`: install Homebrew from https://brew.sh, then start Streaming again. On an Intel Mac without Homebrew you see `Homebrew does not install on Intel Macs any more. Install Node.js 22.18 or newer from https://nodejs.org and a release build of ffmpeg with libx264 (https://ffmpeg.org/download.html), put ffmpeg on your PATH or set FFMPEG_PATH, then start Streaming again`. Homebrew no longer installs there, install Node.js and ffmpeg yourself as in [macOS: Intel Macs](macos.md#intel-macs).

On Linux it asks for your password (`Using sudo, it may ask for your password in this terminal.`). `sudo failed (wrong password or no sudo rights), nothing was installed.` means your user may not use sudo.

If it says afterwards:

```text
✗ install · still missing: node. You may need to restart this terminal, or install manually:
```

(Windows), close BadgeMaxxer and PowerShell, open a new PowerShell and start BadgeMaxxer again. A new window sees the new program.

Two more messages end the automatic install without changing anything. On Windows: `Neither winget nor Chocolatey was found. Install App Installer (winget) from the Microsoft Store, or install manually.` Install App Installer from the Microsoft Store, or install Node.js yourself as below. On Linux: `Root is needed but neither sudo, pkexec nor doas exists. Run BadgeMaxxer as root or install manually.` Run BadgeMaxxer as root, or install Node.js yourself as below.

To install it yourself instead, then start Streaming again:

Windows (PowerShell), then open a new PowerShell window:

```powershell
winget install -e --id OpenJS.NodeJS.LTS
```

macOS:

```sh
brew install node
```

Fedora (its own Node.js is new enough on Fedora 42):

```sh
sudo dnf install nodejs npm
```

Arch:

```sh
sudo pacman -Syu --needed nodejs npm
```

openSUSE:

```sh
sudo zypper install nodejs24 npm24
```

Debian, Ubuntu: let BadgeMaxxer do it, or use the Node.js 24 setup from https://nodejs.org.

Check the version, it must be `v22.18.0` or higher:

```sh
node --version
```

If it still shows an old version, an older Node.js comes first on your PATH (for example from nvm or an old download). Show all of them. Linux, macOS:

```sh
which -a node
```

Windows (PowerShell):

```powershell
where.exe node
```

## Node.js does not start

**You see** after **Streaming** > **Start streaming**, for example:

```text
✗ streamer · Node.js at /usr/bin/node does not start (node: error while loading shared libraries: libsimdjson.so.39: cannot open shared object file: No such file or directory). Repair or reinstall Node.js and run BadgeMaxxer again
```

In the brackets is what Node.js itself said, `exit code <n>` when it said nothing, or `no answer within 15 seconds`.

**Why:** Node.js is installed, but it does not run. On Arch-based systems this can happen after an update when Node.js comes from one repository and a library it needs comes in an older version from another one (seen on CachyOS with simdjson). A Node.js built for another processor type does not run either (`Exec format error`). BadgeMaxxer does not offer to install Node.js here, installing over it does not help.

**Fix:** Run `node --version` in a terminal, it shows the same error. Then:

- **Arch, CachyOS, Manjaro:** update again with `sudo pacman -Syu`. If a library is still missing, install it from the same repository as Node.js, on CachyOS for simdjson: `sudo pacman -S extra/simdjson`.
- **Other systems:** reinstall Node.js as under [Node.js is too old](#nodejs-is-too-old).

When `node --version` shows a version, start Streaming again.

## ffmpeg is missing

**You see** after **Streaming** > **Start streaming**:

```text
! streamer · missing or too old on this system: ffmpeg. Installing them needs administrator/root rights.
```

and if it is still missing:

```text
✗ streamer · ffmpeg was not found on PATH, the streamer needs it to make the video feed. Install it from https://ffmpeg.org/download.html and run BadgeMaxxer again
```

In the streamer window:

```text
ffmpeg could not be started (ffmpeg: ENOENT). Install ffmpeg, or point FFMPEG_PATH to it, then start again
```

**Why:** The streamer makes its video with the program ffmpeg. `pip install ffmpeg` does not help: it installs an unrelated Python package, not the program.

**Fix:** Pick `Yes, install automatically` at **Install now?**. On Fedora and openSUSE this gives you an ffmpeg with libx264 only if RPM Fusion (Fedora) or Packman (openSUSE) is already set up, otherwise install it as in [ffmpeg has no libx264](#ffmpeg-has-no-libx264). Or install it yourself, then start Streaming again:

Windows (PowerShell), then open a new PowerShell window:

```powershell
winget install -e --id Gyan.FFmpeg
```

Debian, Ubuntu:

```sh
sudo apt install ffmpeg
```

Debian in Termux:

```sh
apt install -y ffmpeg
```

Arch:

```sh
sudo pacman -S ffmpeg
```

macOS:

```sh
brew install ffmpeg
```

Fedora and openSUSE: their own ffmpeg has no libx264, install it as in [ffmpeg has no libx264](#ffmpeg-has-no-libx264).

Check that it works, the first line shows the version:

```sh
ffmpeg -version
```

If ffmpeg is installed in a folder that is not on PATH, you can set the environment variable `FFMPEG_PATH` to the full path of the ffmpeg program, in your shell profile (Windows: as a user variable). BadgeMaxxer passes it on to the streamer window. If it points to something that does not run, Streaming stops before it installs anything:

```text
✗ streamer · FFMPEG_PATH points to <value>, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again
```

Fix the path, or remove `FFMPEG_PATH` to use the ffmpeg on PATH.

## ffmpeg has no libx264

**You see** after **Streaming** > **Start streaming**, before any window opens:

```text
✗ streamer · this ffmpeg has no libx264 encoder, the stream needs it. Install a full ffmpeg build (Fedora: ffmpeg from RPM Fusion instead of ffmpeg-free, openSUSE: ffmpeg from Packman) and run BadgeMaxxer again
```

The streamer window shows the same text ending in `, then start again`.

**Why:** The stream is H.264 video made with the encoder libx264. Some systems build ffmpeg without it: Fedora's `ffmpeg-free` (a plain `dnf install ffmpeg` installs that one) and openSUSE's own ffmpeg.

Check your ffmpeg. Linux, macOS (it must print a line with `libx264`, nothing means it is missing):

```sh
ffmpeg -hide_banner -encoders | grep libx264
```

Windows (PowerShell):

```powershell
ffmpeg -hide_banner -encoders | findstr libx264
```

**Fix:**

Fedora: add RPM Fusion, then install its ffmpeg. It replaces `ffmpeg-free`.

```sh
sudo dnf install https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm
```

```sh
sudo dnf install --allowerasing ffmpeg
```

openSUSE: install the ffmpeg from Packman with the `opi` tool:

```sh
sudo zypper install opi
```

```sh
opi codecs
```

Answer yes and pick a mirror. It adds the Packman repository and switches ffmpeg and the media libraries to Packman's builds.

Windows: `winget install -e --id Gyan.FFmpeg` (see [ffmpeg is missing](#ffmpeg-is-missing)). macOS: `brew install ffmpeg`. Debian, Ubuntu and Arch: their own ffmpeg has libx264.

Run the check again, then start Streaming again.

## ffmpeg development build

**You see** after **Streaming** > **Start streaming**:

```text
! streamer · ffmpeg N-<build> is a development build, the stream usually fails with it. Install a release build of ffmpeg if the stream keeps restarting
```

**Why:** Development builds (daily or "master" builds, their version starts with `N-`) change things the streamer's video part does not expect. They were the usual cause of streams that restart again and again. This is only a warning, the stream may still work.

**Fix:** If the [stream keeps restarting](#stream-keeps-restarting), install a release build.

Windows (PowerShell), then open a new PowerShell window:

```powershell
winget install -e --id Gyan.FFmpeg
```

Linux and macOS: use your system's package or Homebrew (see [ffmpeg is missing](#ffmpeg-is-missing)).

Check: the first line must show a version number like `ffmpeg version 7.1.4`, not `N-`:

```sh
ffmpeg -version
```

Still `N-`? Another ffmpeg comes first on PATH. Show all of them, then remove the development build or its folder from PATH. Windows (PowerShell):

```powershell
where.exe ffmpeg
```

Linux, macOS:

```sh
which -a ffmpeg
```

## glibc is too old

**You see** after **Streaming** > **Start streaming**:

```text
✗ streamer · this system has glibc 2.36, the streamer's WebRTC module needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer)
```

Older versions did not check this, the streamer window stopped with an error that contains `GLIBC_2.38' not found`.

**Why:** A prebuilt part of the streamer (WebRTC) needs the system library glibc 2.38 or newer. This applies to Linux on x86_64 and on arm64, Debian inside Termux included. Debian 12 has 2.36, Ubuntu 22.04 has 2.35.

Check your version, the last number counts:

```sh
ldd --version | head -n 1
```

**Fix:**

- **PC:** upgrade to Debian 13, Ubuntu 24.04, Fedora 39 or newer, or stream from another computer. Everything else in BadgeMaxxer works on this system, the Watcher too.
- **Phone:** the Debian inside Termux is too old. Replace it with a new one. This deletes everything inside Debian, BadgeMaxxer there too. In Termux, one line at a time:

  ```sh
  pkg upgrade
  ```

  ```sh
  proot-distro remove debian
  ```

  ```sh
  proot-distro install debian
  ```

  ```sh
  proot-distro login debian
  ```

  Check `ldd --version | head -n 1` again inside Debian. Then continue with `apt update` as in [Streaming in plain Termux](#streaming-in-plain-termux).

## musl systems such as Alpine

**You see** after **Streaming** > **Start streaming**:

```text
✗ streamer · the streamer does not run on musl systems such as Alpine (its video library needs glibc), use a glibc distro like Debian 13 or Ubuntu 24.04
```

BadgeMaxxer stops before it installs anything.

**Why:** The streamer's video library only has builds for Linux systems with glibc. Alpine and other musl systems use another C library.

**Fix:** Stream from a glibc system (Debian 13, Ubuntu 24.04, Fedora 39 or newer). Everything else in BadgeMaxxer works on Alpine, the Watcher too.

## 32-bit devices

**You see** after **Streaming** > **Start streaming**:

```text
✗ streamer · the streamer needs a 64-bit system (x86_64 or arm64), this one is <arch>
```

BadgeMaxxer stops before it installs anything. In plain Termux you see the [plain Termux](#streaming-in-plain-termux) message first.

**Why:** The video part and the WebRTC part of the streamer exist only for 64-bit systems (x86_64 and arm64).

Check. Linux, Termux, Debian in Termux:

```sh
uname -m
```

`x86_64` or `aarch64` is 64-bit. `i686`, `i386`, `armv7l` or `armv8l` is 32-bit. Windows: Settings > System > About > System type.

**Fix:** There is no way to stream from this device. Game Variety, the Game Time Endpoint run and Inspect work. Stream from a 64-bit computer or phone.

## Terminal window does not open

**You see** after **Start streaming** or **Start Watcher**:

```text
! streamer · run it in another terminal, pick this account there once: cd "<BadgeMaxxer folder>/Streamer" && <node> Streamer.js --expect <id> --mode 4 --channel auto
· Tip: start BadgeMaxxer inside tmux and it opens the streamer in a new tmux window by itself.
```

```text
! watcher · run it in another terminal, it asks for the alt account's token once: "<python>" "<BadgeMaxxer folder>/Watcher/stream_watcher.py" <id>
```

or

```text
✗ streamer · could not open a terminal window (<reason>)
```

followed by the same `run it in another terminal` line.

**Why:** BadgeMaxxer opens the streamer and the Watcher in their own window or tab. On Windows that always works. On Linux it needs a desktop and a terminal program it knows, or tmux. On macOS it opens a Terminal window. Over SSH (on Linux and on a Mac), in Termux and in Debian inside Termux there is no desktop, so outside tmux it prints the command. The tip line only shows outside tmux.

**Fix for every system:** open a second terminal and run the whole line after `run it in another terminal, ...:` there. The streamer then shows its account list once (`Who is streaming today?`), pick the account that streams. The Watcher asks for the alt account. Or use one of the ways below so it opens by itself.

### Linux desktop window

BadgeMaxxer knows these terminals: GNOME Terminal, Ptyxis, GNOME Console (kgx), Konsole, Xfce Terminal, MATE Terminal, LXTerminal, QTerminal, Terminator, kitty, Alacritty, foot, WezTerm, Ghostty, xterm, and `x-terminal-emulator`. When BadgeMaxxer itself runs in Konsole, GNOME Terminal, Ptyxis, WezTerm, kitty or tmux, it opens a tab there instead of a new window.

Another terminal: tell BadgeMaxxer with the variable `TERMINAL`. Replace `tilix` with your terminal program:

```sh
env TERMINAL=tilix ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

BadgeMaxxer adds `-e` before the command. If your terminal needs another option, write it into the variable, for example `TERMINAL="myterm -x"`. To keep it, add `export TERMINAL=tilix` to `~/.profile` and log in again.

### SSH and tmux

Over SSH there is no desktop. Start BadgeMaxxer inside tmux, then the streamer and the Watcher open as tmux windows, and they keep running when the SSH connection drops.

Install tmux. Debian, Ubuntu:

```sh
sudo apt install tmux
```

Fedora: `sudo dnf install tmux`. Arch: `sudo pacman -S tmux`. openSUSE: `sudo zypper install tmux`. macOS: `brew install tmux`.

Start tmux, then BadgeMaxxer inside it:

```sh
tmux
```

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

In tmux, Ctrl+B then N goes to the next window, Ctrl+B then W lists them. Ctrl+B then D leaves tmux running in the background, `tmux attach` brings it back.

`could not open a terminal window (tmux could not open a new window)`: open a new tmux window yourself with Ctrl+B then C and run the printed line there.

### macOS Terminal window

BadgeMaxxer opens a new Terminal window (the Terminal app), also when you run BadgeMaxxer in iTerm2 or VS Code. Inside tmux it opens a tmux window instead. Over SSH (outside tmux) it prints the command, see [SSH and tmux](#ssh-and-tmux). The first time, macOS asks whether the app you use may control Terminal. Click **OK**.

If that was refused, you see:

```text
✗ streamer · could not open a terminal window (macOS did not allow it, let the app you run BadgeMaxxer in control Terminal under System Settings > Privacy & Security > Automation)
```

Open System Settings > Privacy & Security > Automation, find the app you run BadgeMaxxer in, turn on **Terminal** below it, then start Streaming again. Or open a new Terminal window (Cmd+N) and run the printed line there.

### Termux windows

Termux has no windows BadgeMaxxer can open. Two ways, both inside Debian:

**tmux:** install it, start it, then start BadgeMaxxer inside it. Switch windows with Ctrl+B then N (Ctrl is in the extra keys row).

```sh
apt install -y tmux
```

```sh
tmux
```

```sh
cd ~/BadgeMaxxer
```

```sh
P=.venv/bin/python
```

```sh
$P BadgeMaxxer.py
```

**Second session:** swipe from the left edge of Termux, tap **NEW SESSION**, type `proot-distro login debian`, then run the printed line. If the long line breaks when you copy it, start the streamer with short lines instead. It then asks for the mode, and for the token if none is saved:

```sh
cd ~/BadgeMaxxer/Streamer
```

```sh
node Streamer.js
```

## Stream keeps restarting

**You see** in the streamer window:

```text
stream   · restarting in <n>s
hint     · the stream keeps failing within a minute (<reasons>), check the [ffmpeg] lines above, and that `ffmpeg -version` shows a release (not a build starting with N-)
```

and after the fifth time:

```text
stream   · the stream failed within a minute 5 times in a row (<reasons>), stopping
hint     · check the [ffmpeg] lines above, and that `ffmpeg -version` shows a release (not a build starting with N-)
```

If Discord closed the stream connection each time (`stream-lost`), the hint is `discord keeps closing the stream connection, check the network and try again later`.

**Why:** Each try ended within a minute. When ffmpeg failed, the red `[ffmpeg] ...` lines above say why. The usual cause is an ffmpeg [development build](#ffmpeg-development-build) or an ffmpeg [without libx264](#ffmpeg-has-no-libx264). With `stream-lost` the network or Discord ended the connection.

**Fix:**

1. Read the `[ffmpeg]` lines in the window.
2. Check that `ffmpeg -version` shows a release, see [ffmpeg development build](#ffmpeg-development-build).
3. `stream-lost`: check the internet connection, turn a VPN off, try later or another voice channel (see [Break and voice channel settings](#break-and-voice-channel-settings)).
4. Start Streaming in BadgeMaxxer again.
5. Still failing: ask in the Discord server and paste the `[ffmpeg]` and `hint` lines.

## Streamer already running

**You see** in BadgeMaxxer:

```text
! streamer · already running for this account in its window, stop it there first (type end, then press enter to close it)
```

or in a streamer window:

```text
ledger   · another streamer window may be streaming this account, checking for up to a minute
ledger   · another streamer window is streaming this account, its hours are not counted here
```

**Why:** One account can run one streamer. BadgeMaxxer remembers the streamer window it opened for this account and does not open a second one. A second streamer of the same account would fight over the voice channel. Another account (after **Manage Accounts** > **Refresh Credentials & Cookie** with its token) may start its own.

**Fix:**

1. Go to the streamer window, type `end` and press Enter.
2. Wait for the summary, then press Enter to close the window.
3. Change the settings and pick **Start streaming** again.

Closing BadgeMaxxer does not stop the streamer. After a restart BadgeMaxxer does not know the old window. If you see the `ledger` lines, two windows stream the same account: stop one of them with `end`.

## Stuck in a break

**You see** right after the streamer starts, and it does not join the voice channel:

```text
stream   · break · back in <minutes> min
```

The line repeats every 5 minutes. After a round it said `cap      · <h>h counted, leaving voice. those hours now wait for the badge and do not count toward the next <n>h. back at <time> (<m> min break), the round starts at 0`.

**Why:** The streamer keeps a running break when you stop it and start it again, so a restart does not skip the break. Older versions also kept a long break from an earlier run (for example one typed as 1440 minutes), even when you then started a mode with a short break. Now a break left from an earlier run is cut to the break of the mode you start.

**Fix:**

1. Update: run the install command again (see [Game Time says missing](#game-time-says-missing) for the commands).
2. In the mode `Stream for a set time`, type `release` and press Enter in the streamer window. It ends the break, sets the round and the cut back to zero and joins again (`ledger   · released: counter back to zero, new session`).
3. In the other modes `release` does not work (`duration and release only work when streaming for a set time, in this mode only end works`). Type `end`, pick a mode with a shorter break, then start again.
4. Set shorter breaks in BadgeMaxxer, see [Break and voice channel settings](#break-and-voice-channel-settings). Breaks can be 15 to 525600 minutes.

## Stream waits for your other device

**You see** in the streamer window:

```text
voice    · your account is in a voice channel of <server> on another device, the stream starts when it leaves (one voice channel per server)
voice    · your account joined a voice channel of this server on another device, the stream waits until it leaves (one voice channel per server)
voice    · still waiting until your account leaves the voice channel on the other device
```

With Auto: `voice    · auto join: your account is in a voice channel of <server> on another device, so not there`.

**Why:** The streamer uses your account. When the same account sits in a voice channel of that server on your phone or PC, the streamer leaves and waits, so the two do not throw each other out.

**Fix:** Leave the voice channel on the other device, or use voice in another server meanwhile. Then you see `voice    · your account left the voice channel on the other device` and the stream goes on. With the voice channel set to Auto, the streamer avoids that server when it picks a channel.

## Hours do not count

**You see** in the streamer window:

```text
stream   · LIVE (0 viewers, hours paused) · 00h:00m:00s counted · cap 0.00/10h (round 0.00h + cut 0.00h) · waiting for a viewer
```

and at the end:

```text
stream   · ended · nothing counted, nobody else joined the voice channel
hint     · use Start Watcher in BadgeMaxxer, or have a friend join the voice channel, so someone watches the stream
```

or `ended · 0.00h counted (0 viewers were present, so hours were paused)`. Or near the start:

```text
consent  · OFF: usage_statistics (streaming badge progress will not count)
consent  · turn on User Settings > Data & Privacy > Use data to improve Discord, then start again
```

**Why:** Streaming hours count only while someone else is in the voice channel and watches. Discord also needs the privacy settings named in the `consent` line turned on.

**Fix:**

1. Start the Watcher on an alt account (main menu > **Start Watcher**, see [Watcher](streaming.md#watcher)), or have a friend join the voice channel.
2. If a `consent` line shows up: in the Discord app open User Settings > Data & Privacy, turn on the settings it names, then start Streaming again.
3. Discord shows the progress on the badge 24 to 48 hours later.

## Stream has no sound

**You see** in the streamer window:

```text
ffmpeg   · this ffmpeg is built without libzmq (no azmq filter) or libopus, streaming without sound
```

or on macOS:

```text
ffmpeg   · streaming without sound on macOS
```

On macOS the first line comes instead if your ffmpeg has no libzmq, for example the one from Homebrew.

**Why:** For sound the streamer needs an ffmpeg with the parts libzmq (azmq filter) and libopus. Some builds leave them out. On macOS the streamer always streams without sound: its library controls the sound through a local address that macOS does not allow.

**Fix:** Nothing is needed, the stream works without sound. For sound on Windows and Linux use a full ffmpeg build (Windows: `winget install -e --id Gyan.FFmpeg`, Fedora and openSUSE: see [ffmpeg has no libx264](#ffmpeg-has-no-libx264)).

## Break and voice channel settings

Main menu > **Streaming**. The rows that matter here:

- `Mode · <mode>`: `Stream for a set time`, `1 hour on, 15 min break, repeat`, `2 hours on, 15 min break, repeat`, `10 hours on, 30 min break, repeat` or `Own rhythm`.
- `Break after 10h · <n> min`: only in `Stream for a set time`.
- `Hours and break · <h>h on, <n> min break`: only in `Own rhythm`.
- `Voice channel · <Auto, ID or server / channel>`: `Auto (recommended)`, `Channel ID or link...` or `Pick from your servers...`. Auto picks a voice channel from a short built-in list, only in servers this account is already in. If one does not work, it tries the next.

BadgeMaxxer saves these settings and uses them at the next **Start streaming**.

## badgemaxxer: command not found

**You see** after the server mode setup:

```text
badgemaxxer: command not found
```

**Why:** The setup puts the `badgemaxxer` command into `~/.local/bin`. Your login shell only adds that folder to its PATH when you log in, so a session that was open during the setup does not know it yet.

**Fix:** Log out and back in once (over SSH: `exit`, then ssh in again). Until then the full path works:

```sh
~/.local/bin/badgemaxxer status
```

If it is still not found after logging in again, `~/.local/bin` is not on your PATH at all. The setup then prints `~/.local/bin is not on your PATH, add it once:`. Run:

```sh
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.profile
```

Then log out and back in. More in the [server mode guide](server.md#log-out-and-back-in-once).

## Server mode streamer stops or keeps restarting

**You see:** `badgemaxxer status` shows the streamer as not running, or it starts again and again.

**Why:** The streamer is a systemd user service. It stops for a reason the log shows, for example a rejected Discord login, an ffmpeg failure, no connection to Discord, or voice traffic (UDP) that does not get through. After too many failures within an hour systemd stops it for good. With several accounts each account has its own streamer service, and too little memory (each streamer needs about 300 MB) can also make them fail.

**Fix:** Look at the errors of the last 24 hours, `errors` adds a fix hint for the common ones:

```sh
badgemaxxer errors
```

```sh
badgemaxxer status
```

With several accounts each error line starts with its account (`@name`), `badgemaxxer logs @name` shows only that account's streamer and `badgemaxxer start @name` starts it again. `badgemaxxer logs` shows the live log. `badgemaxxer check` tests the network (IP, ports, Discord) and the login of every account. If `stop` hangs, `badgemaxxer kill` stops it hard. Causes and fixes: [Problems in the server mode guide](server.md#problems). A streamer that restarts after every break or error is explained in [Stream keeps restarting](#stream-keeps-restarting).

## No tray icon on Linux

**You see:** BadgeMaxxer runs, but no icon shows up in the panel.

**Why:** The icon needs a tray that supports StatusNotifierItem: KDE Plasma, Ubuntu's GNOME, and XFCE, Cinnamon or MATE with their tray plugin. Plain GNOME has no tray, so it needs the AppIndicator extension. Without a desktop (SSH, a console), or when `BADGEMAXXER_NO_TRAY` is set to `1`, `true` or `yes`, BadgeMaxxer shows no icon and works as before. There is no icon on Windows, macOS and Android.

**Fix:**

1. Check that the variable is not set:

```sh
echo "$BADGEMAXXER_NO_TRAY"
```

2. On GNOME, install and turn on the AppIndicator extension (on Ubuntu it is already on), then log out and back in.
3. Start BadgeMaxxer from a terminal inside the desktop session, not over SSH.

More in [Tray icon](linux.md#tray-icon).

## Already streams warning

**You see** when you pick **Start streaming**:

```text
! streamer · this account already streams in another window (process 4242). Stop it there first.
· Two streams on one account get in each other's way and neither counts reliably.
```

or:

```text
! streamer · this account already streams in the BadgeMaxxer server mode on this machine.
· Stop that stream first with: badgemaxxer stop
· Two streams on one account get in each other's way and neither counts reliably.
```

followed by `Stream anyway?`.

**Why:** The same account already streams, in another streamer window or in the [server mode](server.md#what-it-does) on this machine. Two streams of one account fight over the voice channel.

**Fix:** Pick **No, back to the Main menu**. Then stop the other stream: type `end` in its window, use **Stop stream** in the tray menu, or run `badgemaxxer stop` for the server mode. Start streaming again afterwards. For the warning that this BadgeMaxxer window already runs a streamer, see [Streamer already running](#streamer-already-running).

## Watcher already running

**You see** after **Start Watcher**:

```text
! watcher · The watcher is already running in another window.
```

**Why:** BadgeMaxxer opens one Watcher at a time. A second one for the same alt would push the first out of the voice channel.

**Fix:** Use the Watcher window that is open. To restart it: press Ctrl+C in it, press Enter to close it, then pick **Start Watcher** again. On Linux and macOS BadgeMaxxer may need about 15 seconds to notice that the window is closed.

## Watcher needs Python 3.11 on Windows

**You see** after **Start Watcher**:

```text
✗ watcher · the Watcher needs Python 3.11 or newer on Windows (davey has no build for older Python)
```

Started by hand, the Watcher says `Missing dependency. Run: py -3 -m pip install davey`, and pip then fails.

**Why:** The Watcher needs the package `davey` for Discord's voice encryption. On Windows it exists only for Python 3.11 and newer.

**Fix:** In PowerShell:

1. Check your version:

   ```powershell
   py -3 --version
   ```

2. Install Python 3.12:

   ```powershell
   winget install -e --id Python.Python.3.12
   ```

3. Close PowerShell and open a new one. `py -3 --version` now shows 3.12.
4. Run the install command again. It installs the packages for the new Python and starts BadgeMaxxer. Your logins and settings stay.

   ```powershell
   irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
   ```

5. From now on start BadgeMaxxer with `py -3`:

   ```powershell
   py -3 "$env:USERPROFILE\BadgeMaxxer\BadgeMaxxer.py"
   ```

## Watcher on Windows on ARM

**You see** after **Start Watcher**:

```text
✗ watcher · the Watcher needs 64-bit x86 Python on Windows (davey has no build for Windows on ARM)
```

**Why:** BadgeMaxxer runs with the ARM version of Python, and `davey` has no build for it. The x64 Python, which Windows on ARM runs by emulation, can use it.

**Fix:** Install the 64-bit x86 Python and run the install command again with it:

1. Install Python 3.12 for x64:

   ```powershell
   winget install -e --id Python.Python.3.12 --architecture x64
   ```

2. Uninstall the ARM Python (Settings > Apps > Installed apps), so `py -3` picks the x64 one.
3. Close PowerShell, open a new one and run the install command again, then start BadgeMaxxer with `py -3` as in [Watcher needs Python 3.11 on Windows](#watcher-needs-python-311-on-windows).

## Watcher could not install davey

**You see** after **Start Watcher**:

```text
✗ watcher · could not install davey>=0.2.0, use install.sh to set it up in a virtual environment
```

or `✗ watcher · could not install <package>, run: <pip command>`. When you start the Watcher by hand: `Missing dependency. Run: <pip command>`.

In plain Termux:

```text
✗ watcher · the Watcher does not run in plain Termux (davey has no Android build), run it inside proot-distro Debian like the streamer
```

**Why:** The Watcher needs the packages `websockets` and `davey` 0.2.0 or newer in the same Python that runs BadgeMaxxer. Start Watcher installs them by itself. That fails when BadgeMaxxer runs with the system Python on Linux or macOS instead of the installer's `.venv` (the system blocks pip there), or when pip has no connection.

**Fix:**

- **Linux, macOS:** start BadgeMaxxer with the Python of its `.venv`, or run the install command again:

  ```sh
  ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
  ```

- **Windows:** run the printed `py -3 -m pip install ...` command in PowerShell. With Python 3.9 or 3.10 see [Watcher needs Python 3.11 on Windows](#watcher-needs-python-311-on-windows). `davey` has packages for Windows only in the 64-bit version. Check yours:

  ```powershell
  py -3 -c "import struct; print(struct.calcsize('P')*8)"
  ```

  It must show `64`. With `32`, install 64-bit Python 3.12 as in [Watcher needs Python 3.11 on Windows](#watcher-needs-python-311-on-windows).
- **Phone:** `davey` has no Android build, the installer leaves it out in Termux. Run the Watcher inside Debian, see [Android: Watcher](android.md#watcher).
- **Watcher started by hand on Linux or macOS:** use the same Python:

  ```sh
  cd ~/BadgeMaxxer
  ```

  ```sh
  .venv/bin/python Watcher/stream_watcher.py <id of the streaming account>
  ```

## Watcher cannot find the stream

**You see** in the Watcher window after 15 seconds:

```text
The target is not in a voice channel the alt account can see (maybe a break between rounds).
Press Enter to keep waiting, or enter the server ID and voice channel ID (Discord: turn on Developer Mode, then right-click > Copy ID).
Server ID:
```

**Why:** The alt account sees only servers it is a member of. The stream runs in the server the streamer joined. Or the streamer is on a break or not live yet.

**Fix:**

1. Look in the streamer window which server it joined: `voice    · auto join: <server> / <channel>` or `joined <server> / <channel>, going live`.
2. Join that server with the alt account.
3. Press Enter in the Watcher. It keeps waiting and finds the stream once it is live.
4. Or type the IDs: in Discord turn on User Settings > Advanced > Developer Mode, right-click the server icon > Copy Server ID, right-click the voice channel > Copy Channel ID.

If the stream runs in the BadgeMaxxer help server, the alt joins it once by itself. If a captcha stopped that, see [Captcha and no browser](#captcha-and-no-browser).

## The alt still shows the BadgeMaxxer bio

**You see** on the alt's profile after the Watcher stopped: the BadgeMaxxer bio, or the status `Watching <name>'s Stream` or `Use BadgeMaxxer for Streaming / Game time badge`. Or in the Watcher window:

```text
Could not restore the status/bio (HTTP <code>/<code>), they stay in Alt-BiSa-<alt account ID>.json.bak.
```

**Why:** The Watcher puts the alt's own bio and status back when a watch ends or it stops. Here it could not: the computer lost power, the Watcher crashed, its window was closed on Windows, or Discord did not answer.

**Fix:** The alt's own bio and status are still saved in `Watcher/Alt-BiSa-<alt account ID>.json.bak`. Stop the Watcher if it still runs, then run `Restore-profile.py`.

Linux, macOS and proot-distro Debian:

```
cd ~/BadgeMaxxer
```

```
.venv/bin/python Watcher/Restore-profile.py
```

Windows, in PowerShell:

```
py -3 "$env:USERPROFILE\BadgeMaxxer\Watcher\Restore-profile.py"
```

It uses the saved alt token and says `Previous status and bio restored.`, then `Restore-profile.py deleted itself.` If another alt still has a backup, it says `Another alt still has a backup, Restore-profile.py stays for it.` instead. `Not restored, run it again later.` means Discord did not answer, run it again later.

When the alt had no bio or status of its own, there is no backup. It then says `No Alt-BiSa-<alt account ID>.json.bak found for this account.` and asks `Clear this account's status and bio instead? [y/N]`. Type `y` to clear the BadgeMaxxer ones.

If `Restore-profile.py` is gone: start the Watcher again and stop it with Ctrl+C once it says `Watching the stream.` It finds the backup and puts the alt's bio and status back.

## Commands break on a phone

**You see** in Termux after pasting a command, for example:

```text
curl: no URL specified!
```

or parts of a link run as commands (`No such file or directory`), or `unexpected EOF while looking for matching`.

**Why:** Copying from Discord on a phone can put line breaks into long lines (at about 30 characters), and can turn straight quotes `'` `"` into curly ones, which the shell does not accept.

**Fix:** Paste one line at a time and check that it stayed one line before you press Enter. Type quotes with the keyboard.

Install with short lines. Each line has at most 30 characters, together they make the normal install command. They work in Termux and inside Debian:

```sh
G=https://github.com
```

```sh
R=$G/ItzMeShadow999
```

```sh
U=$R/BadgeMaxxer/releases
```

```sh
U=$U/latest/download
```

```sh
curl -fsSL $U/install.sh | sh
```

Start BadgeMaxxer again (inside Debian: first `proot-distro login debian`):

```sh
cd ~/BadgeMaxxer
```

```sh
P=.venv/bin/python
```

```sh
$P BadgeMaxxer.py
```

**Broken `.bashrc` inside Debian:** every `proot-distro login debian` prints errors about `.bashrc`, and your shortcuts do not work. A line landed there broken. Restore the default file (your own lines in it are gone), inside Debian:

```sh
cp /etc/skel/.bashrc ~/
```

Then type `exit` and `proot-distro login debian` again.

## Command not found in Termux

**You see:** `command not found` for `node`, for a shortcut you made, or for `proot-distro`.

**Why:** Every new Termux session starts outside Debian. The streamer and the Debian install of BadgeMaxxer only exist after `proot-distro login debian`. Shortcuts work only if they are in Debian's `.bashrc` and that file is not broken (see [Commands break on a phone](#commands-break-on-a-phone)).

**Fix:** Log in to Debian first:

```sh
proot-distro login debian
```

`proot-distro: command not found`: install it in Termux with `pkg install proot-distro`.

Start BadgeMaxxer without shortcuts:

```sh
cd ~/BadgeMaxxer
```

```sh
P=.venv/bin/python
```

```sh
$P BadgeMaxxer.py
```

Start only the streamer, it asks for the mode, and for the token if none is saved:

```sh
cd ~/BadgeMaxxer/Streamer
```

```sh
node Streamer.js
```
