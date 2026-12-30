# BadgeMaxxer on Linux

Step by step for Linux desktops (GNOME, KDE Plasma and others) and for servers you reach over SSH. Back to the [README](../README.md).

## Before you start

- **Read this first:** BadgeMaxxer uses a Discord user token and sends generated activity, which breaks Discord's Terms of Service. Accounts that use it can be banned. Use a throwaway account, at your own risk.
- You need a **GitHub account**. BadgeMaxxer only runs after you log in with GitHub, star the repository and follow its author. Do both now, then the first start goes through in one go:
  - Star: https://github.com/ItzMeShadow999/BadgeMaxxer (button **Star** at the top)
  - Follow: https://github.com/ItzMeShadow999 (button **Follow**)
- You need the **Discord account** you want to level. BadgeMaxxer shows you how to copy its token on the first start.
- For **Streaming**, someone has to watch the stream: a second Discord account (an "alt") for the [Watcher](#watcher), or a friend.
- Install BadgeMaxxer as your **normal user**. Do not put `sudo` in front of the install command, it would install into root's home folder.
- You need **Python 3.9 or newer** and **curl**. The commands for your distribution are below.

**Streaming** needs more than the rest of BadgeMaxxer: a 64-bit system (x86_64 or arm64) with **glibc 2.38 or newer**. That is Debian 13, Ubuntu 24.04, Fedora 39 or newer, and current Arch, Manjaro and openSUSE Tumbleweed. On Debian 12 and Ubuntu 22.04 everything works except Streaming. To see your version, type this in a terminal:

```sh
ldd --version
```

The first line ends with the version, for example `ldd (Debian GLIBC 2.41-12) 2.41`.

Now install what your distribution needs, then go on with [Install](#install). Type the commands in a terminal. `sudo` asks for your password (you see nothing while you type it), and the package manager asks before it installs: answer `y` and press Enter.

### Debian, Ubuntu

The installer installs Python, `python3-venv` and `ffmpeg` by itself when they are missing. It only needs `curl` to start. Ubuntu does not have it by default, so install it first:

```sh
sudo apt install curl
```

Optional, for a desktop (see [Keyring](#keyring) and [Clipboard](#clipboard)):

```sh
sudo apt install libsecret-tools wl-clipboard xclip
```

### Fedora

```sh
sudo dnf install python3 curl
```

Optional, for a desktop:

```sh
sudo dnf install libsecret wl-clipboard xclip
```

### Arch, Manjaro

```sh
sudo pacman -S --needed python curl
```

Optional, for a desktop:

```sh
sudo pacman -S --needed libsecret wl-clipboard xclip
```

### openSUSE

On openSUSE `sudo` asks for the **root** password, not your own, unless you changed that.

```sh
sudo zypper install python3 curl
```

Optional, for a desktop:

```sh
sudo zypper install secret-tool wl-clipboard xclip
```

### Alpine

Everything except Streaming works on Alpine (see [Streaming on Alpine](#streaming-on-alpine)). Run as root, or with `doas` as shown:

```sh
doas apk add python3 curl
```

Optional, for a desktop:

```sh
doas apk add libsecret wl-clipboard xclip
```

### Other distros

Install with your package manager:

- Python 3.9 or newer, with its `venv` module (some distributions ship it as a separate package).
- `curl` (or `wget`, then use `wget -qO- <link> | sh` instead of `curl -fsSL <link> | sh` in [Install](#install)).
- Optional: `secret-tool` (part of libsecret) and a clipboard tool (`wl-clipboard`, `xclip` or `xsel`).

### Keyring

BadgeMaxxer keeps your Discord token, the cookie and the GitHub login in `~/BadgeMaxxer/session.json`, the Watcher keeps the alt token in `~/BadgeMaxxer/Watcher/watcher_session.json`.

- With `secret-tool` installed and your desktop keyring unlocked (for example GNOME Keyring or KDE Wallet), the secrets go into the keyring. They show up there as "BadgeMaxxer token", "BadgeMaxxer cookie" and so on, and `session.json` only points to them.
- Without `secret-tool`, the secrets stay in the file as plain text that only your user can read (mode 0600). BadgeMaxxer says so when it saves them:

```text
secret store: install libsecret's secret-tool to keep secrets in the desktop keyring, until then they are stored in plaintext with mode 0600.
```

- With `secret-tool` but a locked keyring, or no desktop session (for example over SSH), it saves to the file instead:

```text
secret store: could not reach the desktop keyring (locked or no session), secrets are stored in plaintext with mode 0600.
```

- If you install `secret-tool` later, BadgeMaxxer moves the secrets into the keyring at its next start.
- If the keyring is locked when BadgeMaxxer starts, it cannot read the saved secrets and asks for them again. Unlock the keyring (or log in to the desktop) and start BadgeMaxxer again:

```text
secret store: could not read from the desktop keyring (locked, no session or secret-tool missing). Saved secrets stay there and are used again once the keyring can be reached.
```

A warning that comes up while BadgeMaxxer loads your saved logins is shown again under the banner as `! startup · ...`. On a server without a desktop, plain text with mode 0600 is normal.

Accounts you add in the streamer's own account list are kept in `~/BadgeMaxxer/Streamer/accounts/`, the same way as BadgeMaxxer's login. Only when that list cannot open and the streamer asks for the token itself, it saves it in `~/BadgeMaxxer/Streamer/streamertoken2.json`, always plain text with mode 0600.

### Clipboard

With a clipboard tool, BadgeMaxxer copies the token snippet and the GitHub code for you, and Ctrl+V pastes into its token prompts:

- Wayland desktops: `wl-clipboard`
- X11 desktops: `xclip` (or `xsel`)
- KDE Plasma: its own clipboard works without them.

Without one, select and copy by hand, and paste into the terminal with Ctrl+Shift+V or a right click. If you press Ctrl+V in a token prompt and no tool works, BadgeMaxxer says:

```text
Could not read the clipboard, paste with Ctrl+Shift+V or a right click.
```

## Install

1. Open a terminal as your normal user.
2. Copy this line, paste it into the terminal (Ctrl+Shift+V or a right click) and press Enter:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

3. On Debian and Ubuntu `sudo` may ask for your password, when the installer adds missing system packages.
4. Wait. You should see lines like these (the version and the user name differ):

```text
  BadgeMaxxer installer

  Installing system packages: python3-venv ffmpeg ...
  System packages installed: python3-venv ffmpeg
  Release v1.4.4, fetching SHA256SUMS ...
  Fetching BadgeMaxxer.py ....
  Verified BadgeMaxxer.py (sha256 897e316b6811d531...)
  ...
  Files saved to /home/you/BadgeMaxxer (your session.json is never touched)
  Installing missing Python packages: websockets davey truststore ...
  Starting BadgeMaxxer
```

The two `System packages` lines only show on Debian and Ubuntu, and only when something was missing. apt prints many lines of its own between them, that is normal.

5. BadgeMaxxer starts by itself in the same terminal. Go on with [First start](#first-start).

### What the installer does

1. On Debian, Ubuntu and other systems with `apt-get`, it installs what is missing of `python3`, `python3-venv`, `curl` and `ffmpeg` with `sudo apt-get`, and nothing else. On all other distributions it installs no system packages.
2. It never installs Node.js. If an older Node.js is already there (on apt systems), it only prints a note, BadgeMaxxer checks again when you start Streaming:

```text
  Node.js v20.19.2 is too old for the Streamer (needs 22.18 or newer), BadgeMaxxer checks this again when you start Streaming
```

3. It finds the newest release on GitHub, downloads its `SHA256SUMS` list and then 10 files into `~/BadgeMaxxer`: BadgeMaxxer, Game Time, the Watcher and the streamer. Every file is checked against `SHA256SUMS` before anything is saved. If one file does not match, nothing is installed.
4. It creates a Python virtual environment in `~/BadgeMaxxer/.venv` and installs the Python packages that are missing into it: `websockets`, `davey` (0.2.0 or newer, an older one is upgraded) and `truststore` (only on Python 3.10 or newer). Your system Python is not changed.
5. It starts BadgeMaxxer in the same terminal.

It creates no menu entry and no desktop shortcut. To start BadgeMaxxer later, see [Start BadgeMaxxer again](#start-badgemaxxer-again).

### Read it first

To read the installer before it runs, download it, look at it, then run it:

```sh
curl -fsSLO https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh
```

```sh
less install.sh
```

```sh
sh install.sh
```

To install one exact version, put `BADGEMAXXER_TAG=` and a tag from the Releases page in front, for example `BADGEMAXXER_TAG=v1.4.4 sh install.sh`.

## First start

Every line BadgeMaxxer prints starts with the time. `✓` means done, `!` is a warning, `✗` is an error. On the first start it asks for everything once, in this order. Use ↑ and ↓ (or j and k) to move in a menu and Enter to pick.

### GitHub login

BadgeMaxxer shows:

```text
BadgeMaxxer needs you to log in with GitHub, star https://github.com/ItzMeShadow999/BadgeMaxxer and follow https://github.com/ItzMeShadow999
Open https://github.com/login/device and enter the code ABCD-1234
The page is opening in your browser and the code is in your clipboard, paste it there.
waiting for you to approve in the browser...
```

1. On a desktop your browser opens the GitHub page. Without a desktop (over SSH) nothing opens: open https://github.com/login/device on any device, your phone works too.
2. Log in to GitHub if it asks, enter the code (it is in your clipboard if you have a [clipboard tool](#clipboard)), click **Continue**, then **Authorize**.
3. Back in BadgeMaxxer you should see:

```text
✓ star · verified, thanks for the star
✓ follow · verified, thanks for following ItzMeShadow999
```

If you have not starred or followed yet, it stops with `✗ star · you have not starred ItzMeShadow999/BadgeMaxxer. Star it, then run BadgeMaxxer again.` or `✗ follow · you are not following ItzMeShadow999. Follow https://github.com/ItzMeShadow999, then run BadgeMaxxer again.` Star or follow, then [start BadgeMaxxer again](#start-badgemaxxer-again). The GitHub login is saved, later starts only show `checking your star...`.

The login asks for no permissions on your GitHub account, it is only used to check the star and the follow. The code is valid for about 15 minutes, after that BadgeMaxxer says `login timed out, run BadgeMaxxer again`.

BadgeMaxxer first asks `Auto-type the code` with two choices: `Yes (I am logged in to GitHub in my browser)` and `No (I will paste it)`. The question only appears where a browser can open, and you can turn it off, see [GitHub code autofill](troubleshooting.md#github-code-autofill). **No** is the way described in the steps above.

With **Yes**, BadgeMaxxer opens the page, moves the mouse and types the code for you. It waits 6 seconds for the page first. Take your hands off the mouse and keyboard until it is done, and move the mouse into a screen corner to stop it. It looks at the screen for GitHub's green buttons, types the code and clicks **Continue**. You still click **Authorize** yourself: BadgeMaxxer only moves the pointer onto that button. When it is done you see `✓ github · code entered, click Authorize in the browser if it asks`. The first time, it installs two Python packages for this (`pyautogui` and `pillow`).

If it cannot find the buttons it says `! github · could not find the GitHub buttons on screen, typing the code instead` and types the code without looking. If typing fails altogether it says `! github · could not type the code (<reason>), paste it from your clipboard`, and you paste the code as in the steps above.

On Linux a small blue label follows the pointer while this runs. It needs an X11 desktop and `tkinter`. Without them you get `! tag · the Detecting tag needs an X11 desktop (no DISPLAY found)` or `! tag · the Detecting tag needs tkinter, install it with: sudo apt install python3-tk (Debian/Ubuntu), sudo dnf install python3-tkinter (Fedora) or sudo pacman -S tk (Arch)`. The autofill goes on without the label. Over SSH no browser opens, so the question does not appear.

### Discord token

BadgeMaxxer shows `Fetch the token with the Discord console snippet?`, a long line of code (the snippet) and a second way through the Network tab. Then a menu **Use snippet**:

- **Yes**: BadgeMaxxer copies the snippet (`Copied to clipboard.`, or `Copy the snippet above manually.` without a clipboard tool).
  1. Open https://discord.com/app in your browser (Firefox, Chrome, Chromium) and log in to the account you want to level. Use the browser, not the Discord app.
  2. Press F12 (or Ctrl+Shift+I) and click the **Console** tab.
  3. Paste (Ctrl+V) and press Enter. If the browser refuses the paste, type `allow pasting`, press Enter and paste again.
  4. The snippet copies your token to the clipboard by itself.
- **No (enter manually)**: copy the token yourself, for example with the Network tab steps BadgeMaxxer shows.

Then BadgeMaxxer asks:

```text
token:
```

Paste the token with Ctrl+Shift+V or a right click (Ctrl+V works with a [clipboard tool](#clipboard)) and press Enter. You see one `*` per character, never the token itself. You should see `✓ token · Saved to local state`.

If you pasted the snippet instead of the token, it says `That is the console snippet, not the token. ...`. If the text is not a token, it says `That does not look like a Discord token (three parts separated by dots, no spaces).` You get three tries. An empty line ends BadgeMaxxer with `Account token is required, start BadgeMaxxer again and paste your token.`

Never share the token. Anyone who has it can use the account.

### Cookie

A menu **Cookie** follows:

- **Auto fetch cookies** (try this first): `fetching base cookies from discord.com...`, then `✓ cookie · Base cookies fetched and saved (no cf_clearance)`.
- **Paste your cookie**: BadgeMaxxer shows how to copy the cookie from the `@me` request in the browser's Network tab, then asks `Paste the whole cookie value, or the Copy as cURL text:` and `cookie:`. You should see `✓ cookie · Saved to local state`.

If Discord blocks requests later (HTTP 403), use **Manage Accounts** > **Refresh Credentials & Cookie** > **Paste your cookie** in the main menu.

### Then it runs by itself

1. `loading detectable games catalog...` (a download the first time), then `✓ catalog · <number> verified titles loaded`.
2. `synchronizing analytics credentials...`, then `✓ auth · Ingestion pipeline initialized`.
3. BadgeMaxxer checks whether the account is in the BadgeMaxxer help server and joins it if not. This happens at every start. If Discord wants a captcha, a small captcha page opens in your browser and BadgeMaxxer waits up to 240 seconds. Without a desktop it cannot open a browser, so it prints `Discord wants a captcha and no browser can open here, join manually:` with the invite link and goes on at once.
4. The main menu **Select what badge to level** opens.

If Discord rejects the token here (`Discord rejected the account token (HTTP 401) ...`), a menu **Token rejected** offers `Enter a new token now` or `Skip`.

### The main menu

| Entry | What it does |
|---|---|
| Level up all | Game Variety and Streaming in one run, see [Game Variety](#game-variety) |
| Game Time | [Game Time](#game-time) |
| Game Variety | [Game Variety](#game-variety) |
| Streaming | [Streaming](#streaming) |
| Start Watcher | [Watcher](#watcher) |
| Inspect Discord Profile & Badges | Shows the account's name, ID and badges |
| Manage Accounts > Switch Account | Use another saved account |
| Manage Accounts > Add Another Account | Log in with another Discord account and save it |
| Manage Accounts > Forget Account | Removes the chosen account everywhere: its BadgeMaxxer, Streamer and Game Time logins, their stored tokens and its Game Time progress (`No, keep it` is preselected). An account the [server mode](server.md#several-accounts) streams with has to be removed there first |
| Manage Accounts > Refresh Credentials & Cookie | One menu: refresh with the current token and cookie, enter a new token, fetch the cookies again or paste a cookie |
| Manage Accounts > Configure Executable Fingerprint | Windows only, on Linux it says `Fingerprint generation requires Windows OS.` |
| Exit | Quit (Esc or q in the main menu does the same) |

Esc or q goes back one menu. Ctrl+C in a menu quits BadgeMaxxer (`Execution halted by user.`).

Above the menu, the account line shows the name and the ID of the account you level, and how many accounts are saved when there is more than one:

```text
Account: Example · ID 123456789012345678 · 2 saved
```

### Tray icon

On a Linux desktop, BadgeMaxxer shows a tray icon while the main menu runs, one icon for each BadgeMaxxer window. The tooltip says `BadgeMaxxer · <account name>`. A green dot on the icon means this account's streamer runs, grey means it does not. Left click opens the menu:

- the account name and ID
- `Streamer: running`, `Streamer: running in the server mode` or `Streamer: not running`
- your badge progress (Streaming, Game Time, Game Variety). It is read at the start and again every 30 minutes, and a line that rose shows `(+N since HH:MM)`.
- `Total streamed: <hours>h over <number> sessions`
- **Stop stream**: ends the streamer window of this account cleanly, like `end` in it. It does nothing to the [server mode](server.md), and is greyed out when no streamer window runs.
- **Quit BadgeMaxxer**: closes BadgeMaxxer.

The icon needs a tray that supports StatusNotifierItem: KDE Plasma, Ubuntu's GNOME, and XFCE, Cinnamon or MATE with their tray plugin. Plain GNOME shows nothing unless the AppIndicator extension is on. Without a desktop (SSH, a console) nothing happens, and BadgeMaxxer works as before. To turn the icon off, start BadgeMaxxer with `BADGEMAXXER_NO_TRAY=1`:

```sh
BADGEMAXXER_NO_TRAY=1 ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

No icon: see [No tray icon](troubleshooting.md#no-tray-icon-on-linux).

### Discord status

While BadgeMaxxer runs, your Discord profile can show a BadgeMaxxer status (what it is doing, with **Download** and **Join Server** buttons). It only shows when the Discord desktop app on this computer (also the Flatpak or Snap app) is logged in to the **same account** as BadgeMaxxer. If the app runs another account, BadgeMaxxer leaves that account's status alone and tries again later, at most once a minute. There is no setting to turn it off.

## Start BadgeMaxxer again

Type this in a terminal, from any folder. It works the same in bash, zsh and fish:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

Your logins are saved, so after `checking your star...` it goes straight to the main menu.

Always start it with the Python in `~/BadgeMaxxer/.venv`. Your system's `python3` does not have the packages the Watcher needs.

Running the [install command](#install) again also works: it updates BadgeMaxxer first, then starts it.

### Shortcut

To start it with one word, `badgemaxxer`, add a shortcut (an alias) to your shell once. Not sure which shell you use? `echo $SHELL` shows it.

bash (most distributions):

```sh
echo "alias badgemaxxer='~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py'" >> ~/.bashrc
```

zsh:

```sh
echo "alias badgemaxxer='~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py'" >> ~/.zshrc
```

fish:

```fish
alias --save badgemaxxer '~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py'
```

Open a new terminal, then type:

```sh
badgemaxxer
```

Run the line only once. To remove the shortcut, see [Uninstall](#uninstall).

### Close BadgeMaxxer

Pick **Exit** in the main menu, or press Ctrl+C. When you pick **Exit** or press Ctrl+C, BadgeMaxxer plays a short shutdown animation: the banner, a bar with `CLOSING PROCESSES` and a percent counter, then the screen clears. It takes a few seconds, only plays in a real terminal window and stops at once with Ctrl+C. To skip it, set `BADGEMAXXER_NO_CRT` to `1`, `true` or `yes` (see [Closing animation](troubleshooting.md#closing-animation)).

## Update

1. Close BadgeMaxxer (**Exit**), stop the streamer (type `end` in its window) and the Watcher (Ctrl+C in its window).
2. Run the install command again:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

3. It replaces the program files with the newest release and starts BadgeMaxxer. The virtual environment is reused, so you should see `Python packages already installed: websockets davey truststore`.

Kept: your logins (`session.json` and the keyring entries), the Watcher's alt token, the streamer's hours and settings, the streamer's Node packages, the games catalog and the Game Time progress. When a new version needs other Node package versions, the next **Start streaming** installs them by itself.

## Game Time

Main menu > **Game Time**. BadgeMaxxer shows `Stand-ins: Discord still caps Game Time at 24h a day on its own servers, and nothing in this tool can lift that.` and three ways:

- **Recommended · Stand-ins (real games on the Discord desktop app)**: needs a desktop with the official Discord app (see [Stand-ins](#stand-ins)).
- **Mobile Stand-ins (Termux & Android)**: plays one game at a time in real time through Discord's servers, no Discord app needed, needs Node.js 22 or newer. It is made for phones, see [Mobile Stand-ins](android.md#mobile-stand-ins).
- **Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work**: works on any Linux, also on a server over SSH. When you pick it, BadgeMaxxer warns you with `! endpoint · this method might not work, Discord may not count it. Stand-ins are the recommended way.` Discord may not count it.

### Endpoint run

Pick **Endpoint run**, then:

- **Manual · run today's batch now**: sends up to 24 hours of Game Time for today (about 50 titles at 0.472 hours each), starting where the last run stopped. It fetches a fresh cookie first and keeps a saved `cf_clearance`. When today's 24 hours are already sent, it says so and the next run continues tomorrow.
- **Auto · send every day (scheduled task, fetches a fresh cookie each day)**: a daily task, see [Daily task](#daily-task).

Only one run at a time. A second one says `another Game Time run is already active, ...`.

The progress is kept in `GameTime/gametime_auto.json`. It belongs to this install, not to a Discord account: after you switch accounts (Manage Accounts), the next run goes on after the last title sent, and the 24 h a day count carries over. Older versions kept the progress for each account, that is gone.

### Daily task

The daily task runs the Endpoint run once a day with cron. It works on a Linux desktop: once the set time has passed it opens a terminal window, so you must be logged in to the desktop then. Cron checks once an hour, at the minute of the time you pick. If the computer was off or asleep at that time, the next hourly check after it is on and you are logged in runs the batch.

1. Install cron once (the program that runs scheduled tasks). Debian, Ubuntu:

```sh
sudo apt install cron
```

Fedora:

```sh
sudo dnf install cronie
```

```sh
sudo systemctl enable --now crond
```

Arch, Manjaro:

```sh
sudo pacman -S --needed cronie
```

```sh
sudo systemctl enable --now cronie
```

openSUSE:

```sh
sudo zypper install cronie
```

```sh
sudo systemctl enable --now cron
```

2. Start BadgeMaxxer from a terminal on your desktop (not over SSH).
3. Pick **Game Time** > **Endpoint run** > **Auto · send every day** > **Set up the daily task**.
4. At `time of day, HH:MM [09:00]:` type a time in 24 hour format, for example `18:30`, or press Enter for 09:00.
5. You should see:

```text
Added a cron job ('BadgeMaxxer Game Time'): it checks every hour at minute 00 and opens the terminal once a day, from 09:00 on.
It opens a terminal window while you are logged in, fetches a fresh cookie by itself (and asks for the token only when it is no longer valid), then submits up to 24h of Game Time a day (50 titles at 0.472h each).
If the PC was off at that time, the next hourly check after it is on and logged in runs the batch.
Remove it with: "/home/you/BadgeMaxxer/.venv/bin/python" "/home/you/BadgeMaxxer/GameTime/GameTime.py" --remove
```

If no cron service looks active, a line `Warning: no cron service looks active. Start it, for example: sudo systemctl enable --now cron (crond on Fedora, cronie on Arch).` comes before the last two lines. If BadgeMaxxer cannot find the job in the crontab afterwards, it says `The crontab was written but the job is not listed, check it with: crontab -l`.

The cron line first runs `GameTime.py --due 09:00`. That says yes only when the time has passed, hours are left for today and no run was started today. Only then the terminal opens. A run that stopped on an error is not started again the same day, run **Manual** to try again.

The task opens the terminal BadgeMaxxer found when you set it up (see [Which window opens](#which-window-opens)). If you change your terminal or switch between X11 and Wayland, set it up again, it replaces the old one.

**Show status** prints the progress and `daily task    : scheduled`. If cron is not running it adds `cron service  : not active, the daily task will not run until it is started`.

To remove the task, pick **Remove the daily task** in the same menu, or type:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/GameTime/GameTime.py --remove
```

You should see `Removed the 'BadgeMaxxer Game Time' cron job.` To check, `crontab -l` must not show a line ending in `# BadgeMaxxer Game Time` any more.

Over SSH or without a desktop, the setup stops with `No graphical terminal was found. Run --install from a desktop session, the daily run opens a terminal window for the token prompt.` Without cron it says `crontab was not found, install cron first`.

### Stand-ins

Pick **Recommended · Stand-ins (real games on the Discord desktop app)**. BadgeMaxxer starts small stand-in programs with the names of real games, one by one, and the Discord desktop app on this computer reports them as played.

Before you start:

- Use the **official Discord app** (Stable, PTB or Canary) from https://discord.com/download (`.deb` or `.tar.gz`) or your distribution's `discord` package, logged in to the same account as BadgeMaxxer. Discord's new desktop app (it runs as `discord-phoenix`) counts as the official app too.
- **Flatpak Discord does not work**, it cannot see other programs: `✗ discord · Flatpak Discord cannot see other programs, so it never detects games, use the .deb/.rpm/.tar.gz app`.
- **Snap Discord** works after you allow it once:

```sh
sudo snap connect discord:system-observe
```

- Start BadgeMaxxer **without sudo**. As root it stops with `BadgeMaxxer runs as root (sudo), Discord only sees games of its own user, start it without sudo`. If Discord already runs as another user, it stops with `Discord runs as another user, it only sees games of its own user, start BadgeMaxxer without sudo`.
- Other clients (Vesktop, Equibop, Legcord, ArmCord, WebCord) work when their **Rich Presence (arRPC)** is on, it is what detects the games there: `✓ discord · Vesktop is open, it detects the games through its Rich Presence`. With it off, BadgeMaxxer stops with `Vesktop is open but its Rich Presence is off, turn on arRPC (Rich Presence) in Vesktop's settings, it detects the games`. Their Flatpak versions cannot see other programs either.

Then:

1. If Discord is not open, BadgeMaxxer starts it and waits up to 120 seconds (`✗ discord · Discord did not start within 120s` if it never comes).
2. Pick **Pick games & level** (search and pick games, then the hours) or **Quick (random games, same hours each, one by one)** (3 games, 10 hours each by default).
3. The games run one by one, at most 6 game starts an hour. BadgeMaxxer shows how much time is left. Ctrl+C stops early (`! game time · stopped early`), the stand-ins are closed.

## Game Variety

Main menu > **Game Variety**. This works the same on every system, needs no Discord app and also works over SSH.

1. **How many games?**: pick a number, `All (<number>)` (the default), or **Custom...**.
2. **Hours per game?**: pick 0.5 to 24 hours (default 1) or **Custom...**.
3. BadgeMaxxer sends the sessions in batches of 50 (`posted batch 1 · 50/50 titles accepted`) and ends with `✓ completed · ...`.

Badge progress usually shows on your profile within 24 to 48 hours.

## Streaming

How streaming counts, the modes, the voice channel and the streamer window are explained in [Streaming and the Watcher](streaming.md). This section is about what Linux needs.

**What you need:**

- 64-bit Linux (x86_64 or arm64) with glibc 2.38 or newer, see [Before you start](#before-you-start).
- Node.js 22.18 or newer with npm.
- ffmpeg **with libx264**. Check with `ffmpeg -hide_banner -encoders | grep libx264`, it must print a line.
- Someone watching: the [Watcher](#watcher) on an alt account, or a friend in the voice channel.

BadgeMaxxer installs Node.js and ffmpeg for you if you let it, see your distribution below.

**Start:**

1. Main menu > **Streaming**. Change **Mode** or **Voice channel** if you like ([details](streaming.md)), then pick **Start streaming**.
2. The first time, BadgeMaxxer checks Node.js and ffmpeg. If something is missing or too old:

```text
! streamer · missing or too old on this system: node, ffmpeg. Installing them needs administrator/root rights.
```

3. A menu **Install now?** follows. Pick **Yes, install automatically**. BadgeMaxxer says `Using sudo, it may ask for your password in this terminal.` (or pkexec or doas when there is no sudo), installs, and ends with `✓ install · installed node, ffmpeg`. With **No, I will install them myself** it stops, install them as shown for your distribution, then start Streaming again.
4. It installs the streamer's two Node packages into `~/BadgeMaxxer/Streamer` (`Resolving dependency list`, then a progress bar), once: `✓ streamer · installed @lng2004/discord.js-selfbot-v13, @dank074/discord-video-stream`.
5. The streamer opens in a new tab or window (see [Which window opens](#which-window-opens)), with this account's token:

```text
✓ streamer · opened in a new Konsole tab with this account's token
```

6. Start the [Watcher](#watcher), so someone watches and the hours count.

BadgeMaxxer stops before the window opens when the system cannot stream:

- 32-bit system: `✗ streamer · the streamer needs a 64-bit system (x86_64 or arm64), this one is <arch>`
- musl system such as Alpine: `✗ streamer · the streamer does not run on musl systems such as Alpine (its video library needs glibc), use a glibc distro like Debian 13 or Ubuntu 24.04`
- glibc older than 2.38: `✗ streamer · this system has glibc 2.36, the streamer's WebRTC module needs glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer)`
- `FFMPEG_PATH` set to something that does not run: `✗ streamer · FFMPEG_PATH points to /opt/ffmpeg/bin/ffmpeg, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again`
- ffmpeg without libx264: `✗ streamer · this ffmpeg has no libx264 encoder, the stream needs it. Install a full ffmpeg build (Fedora: ffmpeg from RPM Fusion instead of ffmpeg-free, openSUSE: ffmpeg from Packman) and run BadgeMaxxer again`
- Node.js too old: `✗ streamer · Node.js v20.19.2 is too old, the streamer needs Node.js 22.18 or newer`

### Streaming on Debian, Ubuntu

**Debian 12 and Ubuntu 22.04 cannot stream** (glibc 2.36 and 2.35). BadgeMaxxer stops with the glibc message above and installs nothing. Everything else works there, the [Watcher](#watcher) too: stream from another computer and run the Watcher here.

Debian 13 has Node.js 20 and Ubuntu 24.04 has Node.js 18, both too old. Their ffmpeg is fine. **Yes, install automatically** runs these steps with sudo:

1. `apt-get update`
2. `apt-get install -y curl ca-certificates`
3. `curl -fsSL https://deb.nodesource.com/setup_24.x | bash -` (adds the NodeSource package source for Node.js 24)
4. `apt-get install -y nodejs`
5. `apt-get install -y ffmpeg`, only when ffmpeg is missing

If you installed your distribution's own `nodejs` and `npm` before, the NodeSource `nodejs` replaces them. Afterwards `node --version` shows `v24.` and a number.

### Streaming on Fedora

Fedora's own ffmpeg (`ffmpeg-free`) has no libx264. Install the full ffmpeg from RPM Fusion **before** you start Streaming. Add RPM Fusion:

```sh
sudo dnf install https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm
```

Then switch to its ffmpeg. This replaces `ffmpeg-free`, and also works when `ffmpeg-free` is not installed:

```sh
sudo dnf swap ffmpeg-free ffmpeg --allowerasing
```

Node.js: Fedora's own is new enough (Fedora 42 has 22.22):

```sh
sudo dnf install nodejs npm
```

If you skip that, **Yes, install automatically** installs Node.js 24 from NodeSource instead (`dnf install -y curl ca-certificates`, `curl -fsSL https://rpm.nodesource.com/setup_24.x | bash -`, `dnf install -y nodejs`). Without RPM Fusion it would also install `ffmpeg-free`, and Streaming then stops with the libx264 message.

### Streaming on Arch, Manjaro

Everything comes from the normal repositories, and Arch's ffmpeg has libx264. Before the **Install now?** menu BadgeMaxxer warns:

```text
! streamer · Arch: the install runs pacman -Syu, which updates every package on this system, Arch does not support installing without it.
```

**Yes, install automatically** runs `pacman -Syu --noconfirm --needed` with what is missing of `nodejs npm ffmpeg`. To do it yourself instead:

```sh
sudo pacman -Syu --needed nodejs npm ffmpeg
```

### Streaming on openSUSE

openSUSE's own ffmpeg has no libx264. Install the full ffmpeg from Packman **before** you start Streaming. The `opi` tool does it:

```sh
sudo zypper install opi
```

```sh
opi codecs
```

Answer `y` to `Do you want to install codecs from Packman repository?` and pick a mirror near you by its number. It adds the Packman repository and switches ffmpeg and the media libraries to Packman's builds. The question about openh264 codecs that follows does not matter for BadgeMaxxer.

Node.js: **Yes, install automatically** runs `zypper --non-interactive install nodejs24 npm24` (with `ffmpeg` added when it is missing). To do it yourself:

```sh
sudo zypper install nodejs24 npm24
```

### Streaming on Alpine

**Alpine cannot stream.** BadgeMaxxer installs and runs on Alpine, but the streamer's video module only has builds for glibc systems, and Alpine uses musl. When you pick **Start streaming**, BadgeMaxxer stops before it installs anything:

```text
✗ streamer · the streamer does not run on musl systems such as Alpine (its video library needs glibc), use a glibc distro like Debian 13 or Ubuntu 24.04
```

Stream from another computer. The Watcher only needs Python, its packages install on Alpine.

### Streaming on other distros

Install Node.js 22.18 or newer with npm, and ffmpeg with libx264, with your package manager or from https://nodejs.org and https://ffmpeg.org/download.html, then start Streaming. Check:

```sh
node --version
```

```sh
ffmpeg -hide_banner -encoders | grep libx264
```

BadgeMaxxer's automatic install knows apt, dnf (or yum), pacman, zypper and apk. On other systems it says `No supported package manager found (apt, dnf/yum, pacman, zypper, apk).`

If your ffmpeg with libx264 is not the one on PATH, set `FFMPEG_PATH` to its full path, for example `export FFMPEG_PATH=/opt/ffmpeg/bin/ffmpeg` in `~/.bashrc`. Both BadgeMaxxer and the streamer use it, BadgeMaxxer passes it on to the streamer window and puts it into the printed command. If it points to something that does not run, Streaming stops with `FFMPEG_PATH points to <value>, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again`.

### Sound and the card

The stream shows a BadgeMaxxer card with text. Two things are optional:

- **Sound** needs an ffmpeg with `azmq` (libzmq) and `libopus`. Without them the streamer says `this ffmpeg is built without libzmq (no azmq filter) or libopus, streaming without sound` and streams without sound.
- **The text on the card** needs the font DejaVu Sans Bold. Without it the streamer says `promo stamp skipped: no bold font found (...)` and streams a test picture instead. Install it with `sudo apt install fonts-dejavu-core` (Debian, Ubuntu), `sudo dnf install dejavu-sans-fonts` (Fedora), `sudo pacman -S --needed ttf-dejavu` (Arch), `sudo zypper install dejavu-fonts` (openSUSE).

### Which window opens

BadgeMaxxer opens the streamer and the [Watcher](#watcher) in their own terminal, in this order:

1. If the environment variable `TERMINAL` is set (on a desktop): a new window of that terminal. If that program is not installed, BadgeMaxxer goes on with step 4, and prints the command when it finds no terminal at all.
2. Inside tmux: a new tmux window.
3. A new tab of the terminal BadgeMaxxer runs in: Konsole, GNOME Terminal, Ptyxis, WezTerm, or kitty (kitty only with `allow_remote_control yes` in `kitty.conf`).
4. Otherwise a new window of your desktop's terminal: Konsole on KDE, Ptyxis, GNOME Console or GNOME Terminal on GNOME, GNOME Terminal on Cinnamon, the XFCE, MATE, LXQt or LXDE terminal on those desktops, else the first one found of `x-terminal-emulator`, gnome-terminal, ptyxis, kgx, konsole, xfce4-terminal, mate-terminal, lxterminal, qterminal, terminator, kitty, alacritty, foot, wezterm, ghostty and xterm.

BadgeMaxxer says where it opened it, for example `opened in a new GNOME Terminal tab` or `opened in a new window`.

To always get a new window of one terminal, start BadgeMaxxer with `TERMINAL` set, for example:

```sh
TERMINAL=alacritty ~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

If the window cannot open, BadgeMaxxer prints `✗ streamer · could not open a terminal window (...)` and the command to run by hand, see [Over SSH](#over-ssh).

Closing BadgeMaxxer does not stop the streamer or the Watcher, they keep running in their windows.

### Over SSH

To run the streamer around the clock on a server or VPS, use the [server mode](server.md) instead of tmux.

Without a desktop (a server, or SSH) BadgeMaxxer cannot open a window. Use **tmux**, then the streamer and the Watcher open as tmux windows and keep running after you log out.

1. Install tmux once. Debian, Ubuntu: `sudo apt install tmux`, Fedora: `sudo dnf install tmux`, Arch: `sudo pacman -S --needed tmux`, openSUSE: `sudo zypper install tmux`.
2. Start tmux:

```sh
tmux
```

3. Start BadgeMaxxer inside it:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

4. **Start streaming** and **Start Watcher** now open new tmux windows named `streamer` and `watcher` (`opened in a new tmux window`).

tmux keys: press Ctrl+B, let go, then press:

- `n` for the next window, `p` for the previous one, `w` for a list.
- `d` to leave tmux. Everything keeps running, you can log out.

To come back later, after logging in again:

```sh
tmux attach
```

Without tmux, BadgeMaxxer prints the command instead:

```text
! streamer · run it in another terminal, pick this account there once: cd "/home/you/BadgeMaxxer/Streamer" && /usr/bin/node Streamer.js --expect 123456789012345678 --mode 4 --channel auto
· Tip: start BadgeMaxxer inside tmux and it opens the streamer in a new tmux window by itself.
```

Open a second SSH session and paste that line. The streamer shows `Who is streaming today?` once, pick the account BadgeMaxxer uses. It stops when that SSH session closes, so tmux is the better way.

Also over SSH: the GitHub login page and the help server captcha do not open, see [First start](#first-start). The keyring is usually not reachable, so the secrets are saved in plain text with mode 0600 ([Keyring](#keyring)).

## Watcher

The Watcher sits on an alt account in the voice channel and watches your stream, so the stream hours count. How it works and what it shows: [Watcher](streaming.md#watcher).

1. Start streaming first (or right after).
2. Main menu > **Start Watcher**. The first time, BadgeMaxxer installs or updates `websockets` and `davey` in `~/BadgeMaxxer/.venv` if needed (`✓ watcher · installed davey`).
3. The Watcher opens like the streamer (see [Which window opens](#which-window-opens)):

```text
✓ watcher · opened in a new Konsole tab, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)
```

4. In the Watcher window, type `2` at `Choice [1/2]:` (`1` logs in with the alt's email and password instead), then paste the **alt** account's token at `Alt account token: `. It is saved (see [Keyring](#keyring)) and not asked again.
5. To stop it, press Ctrl+C in its window, then Enter. On Linux, closing the window does the same and leaves the voice channel cleanly.

A second **Start Watcher** while one runs says `The watcher is already running in another window.`

The alt must be in the server the stream runs in. The Watcher needs neither Node.js nor glibc 2.38. On Debian 12 or Alpine you can run the Watcher and stream from another computer.

Without a desktop and without tmux, BadgeMaxxer prints the command to run in a second terminal, with the right Python and your account ID:

```text
! watcher · run it in another terminal, it asks for the alt account's token once: "/home/you/BadgeMaxxer/.venv/bin/python" "/home/you/BadgeMaxxer/Watcher/stream_watcher.py" 123456789012345678
```

The Watcher writes a debug log without tokens to `~/BadgeMaxxer/Watcher/watcher_debug.log`. Send it when you ask for help.

## Uninstall

1. If you set up the Game Time [daily task](#daily-task), remove it first:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/GameTime/GameTime.py --remove
```

2. Close BadgeMaxxer, stop the streamer (`end` in its window) and the Watcher (Ctrl+C).
3. If you use a keyring, remove BadgeMaxxer's entries. In your keyring app (for example "Passwords and Keys" on GNOME, KWalletManager on KDE) delete the entries named "BadgeMaxxer token", "BadgeMaxxer cookie", "BadgeMaxxer analytics_token", "BadgeMaxxer github_token" and "BadgeMaxxer watcher_token". Accounts you added with **Manage Accounts** > **Add Another Account** have entries with the same labels, so delete all of them. Or with the keyring unlocked, in a terminal:

```sh
secret-tool clear service badgemaxxer
```

It prints nothing. It removes the BadgeMaxxer entries of every BadgeMaxxer folder of your user, not only of `~/BadgeMaxxer`, and of every saved account. Each entry has the attributes `service badgemaxxer` and a `name` like `token@<12 characters>` for the first account and `token@<12 characters>/<account ID>` for an added one, so `secret-tool search --all service badgemaxxer` lists them.

4. Delete the folder with everything in it (program, logins, settings, stream hours):

```sh
rm -rf ~/BadgeMaxxer
```

5. If you added the [shortcut](#shortcut), remove it. bash:

```sh
sed -i '/alias badgemaxxer=/d' ~/.bashrc
```

zsh:

```sh
sed -i '/alias badgemaxxer=/d' ~/.zshrc
```

fish:

```fish
rm ~/.config/fish/functions/badgemaxxer.fish
```

6. Optional: remove the GitHub login under GitHub > Settings > Applications > Authorized OAuth Apps, and leave the BadgeMaxxer help server in Discord.

Programs installed for Streaming stay installed: Node.js, ffmpeg, cron, and on Debian, Ubuntu and Fedora the NodeSource package source. Remove them with your package manager if nothing else needs them. For Node.js from NodeSource, on Debian and Ubuntu:

```sh
sudo apt purge nodejs
```

```sh
sudo rm -f /etc/apt/sources.list.d/nodesource.sources /usr/share/keyrings/nodesource.gpg /etc/apt/preferences.d/nodejs /etc/apt/preferences.d/nsolid
```

On Fedora:

```sh
sudo dnf remove nodejs
```

```sh
sudo rm /etc/yum.repos.d/nodesource*.repo
```

npm and pip keep download caches in `~/.npm` and `~/.cache/pip`. You can delete them if no other program of yours uses npm or pip.

## Problems

More problems and fixes for all systems: [Troubleshooting](troubleshooting.md).

### Could not load release checksums

`Could not load release checksums, nothing was installed: could not find the latest release on github.com. ...`: the installer could not reach GitHub. Check your internet connection and run the install command again. If it keeps failing, name the version yourself. Take the newest tag from https://github.com/ItzMeShadow999/BadgeMaxxer/releases, for example:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | BADGEMAXXER_TAG=v1.4.4 sh
```

`Could not install <file> : download failed` or `... checksum mismatch ...` means a file did not arrive or arrived broken. Nothing was changed, run the install command again.

### Could not create a virtual environment

`Could not create a virtual environment in /home/you/BadgeMaxxer/.venv. On Debian or Ubuntu install python3-venv, ...`: the installer could not install `python3-venv` (for example because your user may not use sudo). Install it, then run the install command again, it repairs the half made `.venv`:

```sh
sudo apt install python3-venv
```

### Python 3.9 or newer is required

The installer found no Python. Install it as shown in [Before you start](#before-you-start), then run the install command again.

### Missing system packages

The installer could not add packages on Debian or Ubuntu:

- `Missing system packages: ... Run as root: apt-get install ...`: there is no `sudo` on this system. On Debian this is the case when you set a root password during the setup. Type `su -`, enter the root password, run the shown `apt-get install` line, type `exit`, then run the install command again as your normal user.
- `apt could not install: ... Install them yourself: sudo apt install ...`: sudo or apt failed, for example because your user may not use sudo, or there was no internet. Run the shown line yourself (as root without `sudo`), then run the install command again.

### No window opens

- Over SSH or on a server: use tmux, see [Over SSH](#over-ssh).
- `could not open a terminal window (...)`: set `TERMINAL` to a terminal you have, see [Which window opens](#which-window-opens), or run the printed command in a second terminal.
- kitty opens a window instead of a tab: add `allow_remote_control yes` to `kitty.conf`.

### Secret store warnings

`secret store: ...` lines are explained in [Keyring](#keyring). To use the keyring, install `secret-tool` and unlock the keyring, then start BadgeMaxxer again.

### Streaming stops before the window opens

- `this system has glibc 2.36 ...` (or 2.35): this system cannot stream, see [Streaming on Debian, Ubuntu](#streaming-on-debian-ubuntu).
- `the streamer needs a 64-bit system ...` or `the streamer does not run on musl systems ...`: this system cannot stream, use another computer. See [Streaming on Alpine](#streaming-on-alpine).
- `FFMPEG_PATH points to ...`: fix or remove `FFMPEG_PATH`, see [Streaming on other distros](#streaming-on-other-distros).
- `this ffmpeg has no libx264 encoder ...`: install the full ffmpeg, see [Streaming on Fedora](#streaming-on-fedora) or [Streaming on openSUSE](#streaming-on-opensuse).
- `Node.js was not found on PATH ...` or `ffmpeg was not found on PATH ...`: you picked **No, I will install them myself**. Install them as shown for your distribution under [Streaming](#streaming), then start Streaming again.
- `still missing: node. Install manually:`: the automatic install failed. Read the lines above it, then install Node.js as shown for your distribution.
- `sudo failed (wrong password or no sudo rights), nothing was installed.`: your user may not use sudo. Install Node.js and ffmpeg as root, then start Streaming again.

### Watcher packages missing

`could not install davey>=0.2.0, use install.sh to set it up in a virtual environment` (or `websockets`): BadgeMaxxer was started with the system Python. Start it with the `.venv` Python, see [Start BadgeMaxxer again](#start-badgemaxxer-again). If you run the Watcher by hand, use `~/BadgeMaxxer/.venv/bin/python` too.

### Stand-ins are not detected

Use the official Discord app, or another client with Rich Presence (arRPC) on, not Flatpak, connect `system-observe` for Snap, and do not use sudo, see [Stand-ins](#stand-ins).

### Daily task does not run

Check that cron runs (`sudo systemctl enable --now cron`, `crond` or `cronie`, see [Daily task](#daily-task)), that you are logged in to the desktop at that time, and that `crontab -l` shows the `# BadgeMaxxer Game Time` line. Set the task up again after you change your terminal.
