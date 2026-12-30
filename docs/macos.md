# BadgeMaxxer on macOS

Step by step for Macs with Apple silicon (M1 and newer) and Intel Macs. Back to the [README](../README.md).

Menu and setting names are given in English. On a Mac set to another language they show up translated, for example System Settings > Privacy & Security.

## Before you start

- **Read this first:** BadgeMaxxer uses a Discord user token and sends generated activity, which breaks Discord's Terms of Service. Accounts that use it can be banned. Use a throwaway account, at your own risk.
- You need a **GitHub account**. BadgeMaxxer only runs after you log in with GitHub, star the repository and follow its author. Do both now, then the first start goes through in one go:
  - Star: https://github.com/ItzMeShadow999/BadgeMaxxer (button **Star** at the top)
  - Follow: https://github.com/ItzMeShadow999 (button **Follow**)
- You need the **Discord account** you want to level. BadgeMaxxer shows you how to copy its token on the first start.
- You need **Python 3.9 or newer**. The installer does not install Python on macOS. Get it from python.org, see [Install Python](#install-python).
- For **Streaming** you also need Node.js 22.18 or newer and ffmpeg. On Apple silicon, Homebrew installs both. You can do this later, see [Install Node.js and ffmpeg](#install-nodejs-and-ffmpeg). Homebrew needs a Mac user with administrator rights.
- For **Streaming**, someone has to watch the stream: a second Discord account (an "alt") for the [Watcher](#watcher), or a friend.
- For **Game Time with Stand-ins**, the Discord desktop app must be installed on this Mac. The Endpoint run needs no Discord app.

Apple silicon or Intel? Click the Apple menu > **About This Mac**. **Chip** with "Apple M…" means Apple silicon. **Processor** with "Intel" means an Intel Mac.

### Open Terminal

All commands in this guide go into the **Terminal** app.

1. Press Cmd+Space, type `Terminal` and press Return. Or open Finder > **Applications** > **Utilities** > **Terminal**.
2. A window opens. The line where you type ends with `%`.
3. To run a command from this guide: copy it, click into the Terminal window, paste with Cmd+V and press Return.

### Install Python

1. Check which Python you have. Type this in Terminal:

```sh
python3 --version
```

2. What you see:
   - `Python 3.13.1` or another number of 3.10 or higher: you are done here. Go to [Install](#install).
   - `Python 3.9.6`: this Python comes with Apple's Command Line Tools. BadgeMaxxer runs with it, but a newer Python is better: with Python 3.10 or newer the installer adds `truststore`, which checks certificates the way your browser does. Install Python from python.org (step 3).
   - `command not found: python3`, or a window that offers to install the command line developer tools: you have no Python yet. You can close that window. Install Python from python.org (step 3).
3. Open https://www.python.org/downloads/ in your browser and click the yellow **Download Python 3.x.y** button. It downloads a `.pkg` file.
4. Open the downloaded file and click through the installer (**Continue**, **Agree**, **Install**). Enter your Mac password when it asks.
5. When it is done, quit Terminal (Cmd+Q) and open it again. A new window finds the new Python.
6. Check again:

```sh
python3 --version
```

You should see the version you just installed, for example `Python 3.15.2`.

## Install

1. Open Terminal (see [above](#open-terminal)).
2. Copy this line, paste it into Terminal and press Return:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

3. Wait. You should see lines like these (the version, the checksums and the user name differ):

```text
  BadgeMaxxer installer

  Streaming needs Node.js 22.18 or newer and ffmpeg. Install with Homebrew (https://brew.sh): brew install node ffmpeg
  Release v1.4.4, fetching SHA256SUMS ...
  Fetching BadgeMaxxer.py ....
  Verified BadgeMaxxer.py (sha256 897e316b6811d531...)
  ...
  Files saved to /Users/you/BadgeMaxxer (your session.json is never touched)
  Installing missing Python packages: websockets davey truststore ...
  Starting BadgeMaxxer
```

4. BadgeMaxxer starts by itself in the same window. Go on with [First start](#first-start).

The yellow line `Streaming needs Node.js 22.18 or newer and ffmpeg ...` is a hint, not an error. It only shows when Node.js 22.18 or newer or ffmpeg is missing, and it names only what is missing (for example `brew install ffmpeg`). On an Intel Mac without Homebrew it says instead: `Streaming needs Node.js 22.18 or newer (https://nodejs.org) and ffmpeg with libx264 (https://ffmpeg.org/download.html). Homebrew does not install on Intel Macs any more.` You need them only for Streaming, see [Install Node.js and ffmpeg](#install-nodejs-and-ffmpeg) or [Intel Macs](#intel-macs).

### What the installer does

1. It finds the newest release on GitHub and downloads its `SHA256SUMS` list. You can pick another version, see [A specific version](#a-specific-version).
2. On macOS it installs no programs. It checks for Node.js and ffmpeg and prints the `brew install` line if one is missing (on an Intel Mac without Homebrew, the links to nodejs.org and ffmpeg.org).
3. It looks for Python 3.9 or newer: first `python3`, then `python`.
4. It downloads 10 files into `~/BadgeMaxxer` (for example `/Users/you/BadgeMaxxer`): BadgeMaxxer, Game Time, the Watcher and the streamer. Every file is checked against `SHA256SUMS` before anything is saved. If one file does not match, nothing is installed.
5. It creates a virtual environment in `~/BadgeMaxxer/.venv` and installs the Python packages there: `websockets`, `davey` (0.2.0 or newer) and `truststore` (only with Python 3.10 or newer). Your Python itself is not changed.
6. It starts BadgeMaxxer in the same window.

### A specific version

To install or go back to one exact version, put its tag into this line. The tags are on the [Releases page](https://github.com/ItzMeShadow999/BadgeMaxxer/releases). Use the same tag in both places, `v1.4.4` is only an example:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.4.4/install.sh | BADGEMAXXER_TAG=v1.4.4 sh
```

## First start

Every line BadgeMaxxer prints starts with the time. `✓` means done, `!` is a warning, `✗` is an error. On the first start it asks for everything once, in this order. Use ↑ and ↓ to move in a menu and Return to pick.

### GitHub login

BadgeMaxxer shows:

```text
BadgeMaxxer needs you to log in with GitHub, star https://github.com/ItzMeShadow999/BadgeMaxxer and follow https://github.com/ItzMeShadow999
Open https://github.com/login/device and enter the code ABCD-1234
The page is opening in your browser and the code is in your clipboard, paste it there.
waiting for you to approve in the browser...
```

1. Your browser opens the GitHub page. Log in to GitHub if it asks.
2. Paste the code (Cmd+V), click **Continue**, then **Authorize**.
3. Back in Terminal you should see:

```text
✓ star · verified, thanks for the star
✓ follow · verified, thanks for following ItzMeShadow999
```

If you have not starred or followed yet, it stops with `✗ star · you have not starred ItzMeShadow999/BadgeMaxxer. Star it, then run BadgeMaxxer again.` or `✗ follow · you are not following ItzMeShadow999. Follow https://github.com/ItzMeShadow999, then run BadgeMaxxer again.` Star or follow, then [start BadgeMaxxer again](#start-badgemaxxer-again). The GitHub login is saved, later starts only show `checking your star...`.

The login asks for no permissions on your GitHub account, it is only used to check the star and the follow. The code is valid for about 15 minutes, after that BadgeMaxxer says `login timed out, run BadgeMaxxer again`.

BadgeMaxxer first asks `Auto-type the code` with two choices: `Yes (I am logged in to GitHub in my browser)` and `No (I will paste it)`. The question only appears where a browser can open, and you can turn it off, see [GitHub code autofill](troubleshooting.md#github-code-autofill). **No** is the way described in the steps above.

With **Yes**, BadgeMaxxer opens the page, moves the mouse and types the code for you. It waits 6 seconds for the page first. Take your hands off the mouse and keyboard until it is done, and move the mouse into a screen corner to stop it. It looks at the screen for GitHub's green buttons, types the code and clicks **Continue**. You still click **Authorize** yourself: BadgeMaxxer only moves the pointer onto that button. When it is done you see `✓ github · code entered, click Authorize in the browser if it asks`. The first time, it installs two Python packages for this (`pyautogui` and `pillow`).

If it cannot find the buttons it says `! github · could not find the GitHub buttons on screen, typing the code instead` and types the code without looking. If typing fails altogether it says `! github · could not type the code (<reason>), paste it from your clipboard`, and you paste the code as in the steps above.

On macOS no pointer label is drawn. The autofill is the same otherwise.

macOS only lets an app press keys if it is allowed under System Settings > **Privacy & Security** > **Accessibility**. If nothing is typed although BadgeMaxxer says `code entered, ...`, allow the app BadgeMaxxer runs in (for example Terminal) there, or choose **No** and paste the code: it is in your clipboard.

### No keyring on macOS

When BadgeMaxxer saves the GitHub login, it prints:

```text
secret store: no keyring BadgeMaxxer can use on this system, secrets are stored in plaintext with mode 0600.
```

This is expected on macOS. BadgeMaxxer does not use the macOS Keychain, so it saves your logins as plain text in files that only your Mac user can read (that is what mode 0600 means). It can show again on later starts, sometimes as `! startup · no keyring ...`. See [Where your logins are saved](#where-your-logins-are-saved).

### Discord token

BadgeMaxxer shows `Fetch the token with the Discord console snippet?`, a long line of code (the snippet) and a second way through the Network tab. Then a menu **Use snippet**:

- **Yes**: BadgeMaxxer copies the snippet (`Copied to clipboard.`).
  1. Open https://discord.com/app in Chrome, Firefox or Edge and log in to the account you want to level. In Safari, first turn on Safari > **Settings** > **Advanced** > **Show features for web developers**.
  2. Press Cmd+Option+I and click the **Console** tab.
  3. Paste (Cmd+V) and press Return. If the browser refuses the paste, type `allow pasting`, press Return and paste again.
  4. The snippet copies your token to the clipboard by itself.
- **No (enter manually)**: copy the token yourself, for example with the Network tab steps BadgeMaxxer shows.

Then BadgeMaxxer asks:

```text
token:
```

Paste the token with Cmd+V and press Return. You see one `*` per character, never the token itself. You should see `✓ token · Saved to local state`.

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
3. BadgeMaxxer checks whether the account is in the BadgeMaxxer help server and joins it if not. This happens at every start. If Discord wants a captcha, a small captcha page opens in your browser and BadgeMaxxer waits up to 240 seconds.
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
| Manage Accounts > Configure Executable Fingerprint | Windows only. On macOS it says `Fingerprint generation requires Windows OS.` You do not need it |
| Exit | Quit (Esc or q in the main menu does the same) |

Esc or q goes back one menu. Ctrl+C (Control, not Cmd) in a menu quits BadgeMaxxer (`Execution halted by user.`).

### Where your logins are saved

Everything stays in `~/BadgeMaxxer`:

- `session.json` holds the Discord token, the cookie, the analytics token and the GitHub login.
- `Watcher/watcher_session.json` holds the alt account's token for the Watcher.
- When Streaming starts, BadgeMaxxer hands its token to the streamer through a short-lived file that the streamer deletes at once. If you start the streamer yourself, accounts you add in its account list are kept in `Streamer/accounts/`. Only when that list cannot open and the streamer asks for the token itself does it save it in `Streamer/streamertoken2.json`.

On macOS all of these are plain text with mode 0600: only your Mac user can open them, but anyone who uses your Mac user or gets a copy of the files (for example from a backup of your home folder) can read the tokens. Never share or upload these files.

### Discord status

While BadgeMaxxer runs, your Discord profile can show a BadgeMaxxer status (what it is doing, with **Download** and **Join Server** buttons). It only shows when the Discord desktop app on this Mac is logged in to the **same account** as BadgeMaxxer. If the app runs another account, BadgeMaxxer leaves that account's status alone and tries again later, at most once a minute. There is no setting to turn it off. It ends when you close BadgeMaxxer, and it pauses while Game Time Stand-ins run.

## Start BadgeMaxxer again

No shortcut is created. Open Terminal and run this, from any folder:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py
```

Later starts skip the questions: you should see `checking your star...`, the two `✓` lines for star and follow, `✓ auth · User token loaded from state` and `✓ auth · Clearance cookie loaded from state`.

Running the [install command](#install) again also starts BadgeMaxxer, and updates it on the way.

### A shorter command

Optional. This adds the command `badgemaxxer` to Terminal. Run it **once**, every run adds the line again:

```sh
echo "alias badgemaxxer='~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/BadgeMaxxer.py'" >> ~/.zshrc
```

Open a new Terminal window (Cmd+N). From now on this starts BadgeMaxxer:

```sh
badgemaxxer
```

This works in zsh, the shell Terminal uses on current macOS.

### Close BadgeMaxxer

Pick **Exit** in the main menu, or press Ctrl+C. When you pick **Exit** or press Ctrl+C, BadgeMaxxer plays a short shutdown animation: the banner, a bar with `CLOSING PROCESSES` and a percent counter, then the screen clears. It takes a few seconds, only plays in a real terminal window and stops at once with Ctrl+C. To skip it, set `BADGEMAXXER_NO_CRT` to `1`, `true` or `yes` (see [Closing animation](troubleshooting.md#closing-animation)).

## Update

1. Close everything that belongs to BadgeMaxxer:
   - BadgeMaxxer: **Exit** in the main menu.
   - The streamer window: type `end` and press Return, then Return again.
   - The Watcher window: press Ctrl+C, then Return.
2. Run the install command again in Terminal:

```sh
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh
```

3. You should see `Python packages already installed: websockets davey truststore` (or a list of packages it installs), then `Starting BadgeMaxxer`.

The update replaces only the program files. It keeps your logins (`session.json`, `Watcher/watcher_session.json`), your settings, your streamed hours (`Streamer/streamer_stats.json`), the streamer's Node packages (`Streamer/node_modules`), your Game Time progress and the virtual environment `.venv`. Because it keeps `.venv`, it also keeps the Python it was made with. To move to a newer Python, see [Use a newer Python](#use-a-newer-python).

## Game Time

Main menu > **Game Time**. The menu shows `Stand-ins: Discord still caps Game Time at 24h a day on its own servers, and nothing in this tool can lift that.` and three ways:

- `Recommended · Stand-ins (real games on the Discord desktop app)`
- `Mobile Stand-ins (Termux & Android)`: plays one game at a time in real time through Discord's servers, no Discord app needed, needs Node.js 22 or newer. It is made for phones, see [Mobile Stand-ins](android.md#mobile-stand-ins).
- `Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work`

Stand-ins are the recommended way. When you pick the Endpoint run, BadgeMaxxer warns you with `! endpoint · this method might not work, Discord may not count it. Stand-ins are the recommended way.` It may still be worth a try, but Discord may not count it.

Badge progress usually shows on Discord within 24 to 48 hours.

### Endpoint run

Needs no Discord app. Open **Game Time** > **Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work** > **Manual · run today's batch now**.

It sends up to 50 titles at 0.472 h each (24 h a day at most), from where the last run stopped. You should see `Game Time auto · titles 1-50 of <number> ...`, then `✓ completed · 50 title(s) submitted, 23.6h added`. If today's 24 h are already sent, it says `today's 24h are already submitted ..., the next run continues tomorrow`.

Run it once a day. You can also start it straight from Terminal, without the menu:

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/GameTime/GameTime.py --run
```

The progress is saved in `GameTime/gametime_auto.json`. It belongs to this install, not to a Discord account: after you switch accounts (Manage Accounts), the next run goes on after the last title sent, and the 24 h a day count carries over. Older versions kept the progress for each account, that is gone.

### No daily task on macOS

BadgeMaxxer sets up the daily task only on Windows (Task Scheduler) and on Linux (cron). On macOS, **Auto · send every day** > **Set up the daily task** still asks `time of day, HH:MM [09:00]:`. Type a time or press Return, then it shows:

```text
The daily task is set up for Windows Task Scheduler and Linux cron. On other systems start --run from your own scheduler in a terminal.
```

**Remove the daily task** says `No scheduled task on this system.` **Show status** shows the progress of the Endpoint run.

### Stand-ins

Stand-ins start small programs named like real games, one after another, so that the Discord desktop app on this Mac sees them as running games.

- You need the official Discord desktop app (Stable, PTB or Canary) on this Mac. Discord counts the games for the account that is **logged in to the Discord app**, so log the app in to the account you want to level.
- If the app is closed, BadgeMaxxer starts it (`discord · app is not open, starting it`) and waits up to 120 seconds for it. If it cannot find the app, it says `could not find the app to start, open Discord yourself, waiting for it`. If another Discord client (Vesktop, Equibop, Legcord, ArmCord or WebCord) is open instead, it uses that one when its **Rich Presence (arRPC)** is on: `discord · Vesktop is open, it detects the games through its Rich Presence`. With it off, it stops and tells you to turn on arRPC in that client's settings.

1. **Game Time** > **Recommended · Stand-ins (real games on the Discord desktop app)**.
2. Pick one:
   - **Pick games & level**: pick games from the list (or **Search by name...**), then **Done**. Then **Same time for every game** or **Different time for each game**, and a level: `Level 1 · Dabbler (1h per game)`, `Level 2 · Regular (3h per game)`, `Level 3 · Grinder (10h per game)`, `Level 4 · No-Lifer (24h per game)` or **Custom...** (up to 24 h).
   - **Quick (random games, same hours each, one by one)**: how many games (default 3) and hours per game (default 10).
3. The games run one by one, at most 6 game starts an hour. Ctrl+C stops Game Time (`stopped early`).

The stand-ins run without a window. Their temporary folders are in `~/BadgeMaxxer/lib/stubs` and are removed after each game.

## Game Variety

Main menu > **Game Variety**.

1. **How many games?**: a number, or `All (<number>)` (the default). Titles you have not used yet come first.
2. **Hours per game?**: pick 0.5, 1, 2, 5, 10 or 24 h (default 1 h), or **Custom...** for any value above 0 up to 24 h.
3. BadgeMaxxer sends them in batches of 50 and shows `posted batch <n> · <x>/<y> titles accepted`, then `✓ completed · ...`.

Press Return on a menu to take the highlighted default. **Back** returns to the main menu.

**Level up all** in the main menu asks the same two questions, then **Stream in this run?** (`Stream to the next tier (<n> min)`, `Skip streaming` or `Back to Main menu`), and runs Game Variety and then Streaming. Game Time is not part of it.

## Streaming

Streaming opens a Go Live stream in a voice channel in its own Terminal window. Everything about modes, voice channels and counting is in [Streaming and the Watcher](streaming.md). This part covers what is special on macOS.

For hours to count, someone else must be in the voice channel (the [Watcher](#watcher) on an alt, or a friend), and both **Use data to personalize my Discord experience** and **Use data to improve Discord** must be on (Discord: User Settings > Data & Privacy).

**On macOS the stream has no sound.** The streaming library sends the sound through a random local address like 127.45.6.7, and macOS only allows 127.0.0.1. The streamer window says `ffmpeg · streaming without sound on macOS`. If your ffmpeg is built without libzmq, as the Homebrew one is, it says `ffmpeg · this ffmpeg is built without libzmq (no azmq filter) or libopus, streaming without sound` instead. Both are normal.

### Install Node.js and ffmpeg

The streamer needs Node.js 22.18 or newer (with npm) and ffmpeg with the libx264 encoder. On Apple silicon, install both with Homebrew. On an Intel Mac, see [Intel Macs](#intel-macs).

If you already have Homebrew, skip to step 7.

1. Open Terminal and run the Homebrew installer from https://brew.sh:

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

2. It says ``Checking for `sudo` access (which may request your password)...``. Type your Mac password and press Return. You see nothing while you type, that is normal.
3. It lists what it will do and asks `Press RETURN/ENTER to continue or any other key to abort:`. Press Return.
4. If the Command Line Tools are missing, it says `The Xcode Command Line Tools will be installed.` and downloads them. This can take a while.
5. At the end it says `Installation successful!` and, under `Next steps:`, shows commands that add Homebrew to your PATH. Run them one by one. With the zsh of current macOS they are these three:

```sh
echo >> ~/.zprofile
```

```sh
echo 'eval "$(/opt/homebrew/bin/brew shellenv zsh)"' >> ~/.zprofile
```

```sh
eval "$(/opt/homebrew/bin/brew shellenv zsh)"
```

   If Homebrew shows other lines, run the ones it shows.
6. Check Homebrew:

```sh
brew --version
```

   You should see a line that starts with `Homebrew`.
7. Install Node.js and ffmpeg. This takes a few minutes, ffmpeg brings many libraries with it:

```sh
brew install node ffmpeg
```

8. Check both:

```sh
node --version
```

   You should see `v22.18.0` or a higher number.

```sh
ffmpeg -version
```

   The first line starts with `ffmpeg version`.

Or let BadgeMaxxer do step 7: once Homebrew is installed, pick **Start streaming**. BadgeMaxxer shows

```text
! streamer · missing or too old on this system: node, ffmpeg. BadgeMaxxer installs them with Homebrew.
```

and a menu **Install now?**. Pick **Yes, install automatically**. It runs `brew install` and you should see `✓ install · installed node, ffmpeg`. If Homebrew is not installed yet, it says `✗ install · Homebrew was not found, BadgeMaxxer uses it to install Node.js and ffmpeg on macOS. ...`: do steps 1 to 6, then pick **Start streaming** again. On an Intel Mac without Homebrew it says `✗ install · Homebrew does not install on Intel Macs any more. ...`, see [Intel Macs](#intel-macs).

The first time you start Streaming, BadgeMaxxer also installs the streamer's two Node packages into `~/BadgeMaxxer/Streamer` (`✓ streamer · installed ...`). This happens once and can take a few minutes.

### Intel Macs

Homebrew no longer installs on Intel Macs, its installer stops with `Homebrew on macOS is only supported on Apple Silicon processors!`. If Homebrew is already installed on your Intel Mac, BadgeMaxxer still uses it: pick **Yes, install automatically**, or run `brew install node ffmpeg` (step 7 above). Without Homebrew, BadgeMaxxer says:

```text
✗ install · Homebrew does not install on Intel Macs any more. Install Node.js 22.18 or newer from https://nodejs.org and a release build of ffmpeg with libx264 (https://ffmpeg.org/download.html), put ffmpeg on your PATH or set FFMPEG_PATH, then start Streaming again
```

Then install the two programs yourself:

1. Node.js: open https://nodejs.org, download the macOS installer (`.pkg`) of the LTS version, open it and click through.
2. ffmpeg: open https://ffmpeg.org/download.html, click the Apple logo and follow the link to the static builds for macOS. Download the ffmpeg release build (not a snapshot), a `.zip` file, and open it in Finder. You get a file named `ffmpeg` in Downloads.
3. Make a folder for it:

```sh
mkdir -p ~/ffmpeg
```

4. Move ffmpeg there:

```sh
mv ~/Downloads/ffmpeg ~/ffmpeg/
```

5. Tell BadgeMaxxer and the streamer where it is:

```sh
echo 'export FFMPEG_PATH="$HOME/ffmpeg/ffmpeg"' >> ~/.zprofile
```

6. Quit Terminal (Cmd+Q), open it again and check:

```sh
"$FFMPEG_PATH" -version
```

   The first line starts with `ffmpeg version`. If macOS blocks ffmpeg because it cannot check it, open System Settings > **Privacy & Security**, click **Open Anyway** next to the ffmpeg message and run the check again. Check that it has libx264, this prints a line with `libx264`:

```sh
"$FFMPEG_PATH" -hide_banner -encoders | grep libx264
```

7. Check Node.js:

```sh
node --version
```

   You should see `v22.18.0` or a higher number.

8. Start BadgeMaxxer again from this new Terminal window and pick **Start streaming**. BadgeMaxxer passes `FFMPEG_PATH` on to the streamer window. If the path is wrong, it stops with `FFMPEG_PATH points to <value>, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again`.

### Start streaming

1. Main menu > **Streaming**. The page shows your Streaming tier and the settings: **Mode** (default `10 hours on, 30 min break, repeat`), **Voice channel** (default `Auto`), **Debug log**.
2. Pick **Start streaming**. In the mode `Stream for a set time`, it asks **How long?** first.
3. A new **Terminal** window opens with the streamer. BadgeMaxxer shows `✓ streamer · opened in a new Terminal window with this account's token`, the plan and `Once it is live, use 'Start Watcher' in the main menu so the alt watches it.` Press Return to go back to the menu.

The streamer always opens in Terminal, also when you run BadgeMaxxer in iTerm2 or another app. In the new window you first see the command line BadgeMaxxer typed into it, then the streamer starts. If you run BadgeMaxxer inside tmux, the streamer opens in a new tmux window instead. Over SSH (outside tmux) BadgeMaxxer prints the command to run in a second terminal, see [No desktop](streaming.md#no-desktop).

You can keep using BadgeMaxxer or close it, the streamer keeps running in its window.

### Terminal permission

If you run BadgeMaxxer in another app than Terminal (for example iTerm2 or the terminal in VS Code), macOS asks once whether that app may control Terminal. Click **Allow**.

If you did not allow it, BadgeMaxxer shows:

```text
✗ streamer · could not open a terminal window (macOS did not allow it, let the app you run BadgeMaxxer in control Terminal under System Settings > Privacy & Security > Automation)
```

and then the command to run by hand (`! streamer · run it in another terminal, ...`). To fix it:

1. Open System Settings > **Privacy & Security** > **Automation**.
2. Find the app you run BadgeMaxxer in and turn on **Terminal** below it.
3. Pick **Start streaming** again.

Or open a new Terminal window (Cmd+N in Terminal) and paste the printed command there. Started this way, the streamer shows its account list once (`Who is streaming today?`), pick the account BadgeMaxxer uses.

### The streamer window

The streamer logs in with BadgeMaxxer's token by itself and asks nothing. It shows which voice channel it joined (`voice · auto join: <server> / <channel>`) and every 10 seconds a line like `LIVE (1 viewer) · 00h:12m:30s counted ...`. With nobody watching it says `LIVE (0 viewers, hours paused)`.

To stop it:

1. Click into the streamer window, type `end` and press Return (Ctrl+C works too).
2. Wait for the summary (`ended · ... counted streaming hours this run`).
3. At `press enter to close this window` press Return. If the window stays open, close it with Cmd+W.

Closing the streamer window while it runs also stops it cleanly. Terminal asks whether to terminate the running process first: click **Terminate**.

Starting Streaming again for the same account while its window runs is refused: `already running for this account in its window, stop it there first (type end, then press enter to close it)`.

## Watcher

The Watcher runs on a second Discord account (an alt). It joins the voice channel of your streaming account and watches the stream, so the hours count. Details: [Watcher](streaming.md#watcher).

1. Start Streaming first (or Go Live in the Discord app). The alt must be in the server the stream runs in: the streamer window shows it in its `auto join:` line.
2. Main menu > **Start Watcher**.
3. If a package is missing, BadgeMaxxer installs `websockets` and `davey` 0.2.0 or newer into `~/BadgeMaxxer/.venv` first (`✓ watcher · installed ...`).
4. A new Terminal window opens. BadgeMaxxer shows `✓ watcher · opened in a new Terminal window, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)`.
5. In the Watcher window, type `2` at `Choice [1/2]:` (`1` logs in with the alt's email and password instead), then paste the **alt's** token at `Alt account token:` (Cmd+V, you see `*`) and press Return. Not the token of the streaming account. It is saved as plain text with mode 0600, like `session.json`.
6. The first time for that alt it joins the BadgeMaxxer help server. If Discord wants a captcha, a page opens in your browser and the Watcher waits up to 90 seconds, then goes on.
7. You should see `Logged in as <alt> (...)`, then `Watching the stream. Press Ctrl+C to stop.`

If macOS did not allow the window (see [Terminal permission](#terminal-permission)), BadgeMaxxer shows:

```text
✗ watcher · could not open a terminal window (macOS did not allow it, let the app you run BadgeMaxxer in control Terminal under System Settings > Privacy & Security > Automation)
```

and the command for the Watcher (`! watcher · run it in another terminal, ...`). Allow it in System Settings > **Privacy & Security** > **Automation** and pick **Start Watcher** again, or paste that command into a new Terminal window.

To stop the Watcher press Ctrl+C, wait for `Stopped.`, then press Return at `Press Enter to exit...`. Closing its window also stops it cleanly.

A second **Start Watcher** while one runs is refused: `The watcher is already running in another window.`

To start the Watcher yourself, replace `YOUR_ACCOUNT_ID` with the ID of the streaming account (main menu > **Inspect Discord Profile & Badges** shows it):

```sh
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/Watcher/stream_watcher.py YOUR_ACCOUNT_ID
```

## Uninstall

1. Close BadgeMaxxer, the streamer window (`end`) and the Watcher window (Ctrl+C).
2. Delete the BadgeMaxxer folder. This also deletes your saved logins, the Watcher's token, your streamed-hours count, your Game Time progress and the virtual environment with its Python packages:

```sh
rm -rf ~/BadgeMaxxer
```

3. If you added the `badgemaxxer` command, remove it. This opens the file in TextEdit:

```sh
open -e ~/.zshrc
```

   Delete the line that starts with `alias badgemaxxer=`, save (Cmd+S) and close TextEdit.

4. Optional: remove Node.js and ffmpeg, only if nothing else on the Mac needs them:

```sh
brew uninstall node ffmpeg
```

```sh
brew autoremove
```

   The second command removes the libraries ffmpeg brought along that nothing else uses. To remove Homebrew itself, follow "Uninstall Homebrew" on https://github.com/Homebrew/install.
5. Optional: if you set up ffmpeg by hand on an Intel Mac, delete the folder `~/ffmpeg` (`rm -rf ~/ffmpeg`) and the line that starts with `export FFMPEG_PATH=` in `~/.zprofile` (`open -e ~/.zprofile`).
6. Optional: if you allowed an app to control Terminal, turn it off again in System Settings > **Privacy & Security** > **Automation**.
7. Optional: revoke the GitHub login under GitHub Settings > Applications > Authorized OAuth Apps.
8. Optional: leave the BadgeMaxxer help server in Discord. The Discord token you pasted keeps working until Discord resets it, for example when you log out of that browser session or change the password.

Python from python.org can stay installed.

## Problems

More messages and fixes for every system: [Troubleshooting](troubleshooting.md).

### Python 3.9 or newer is required

```text
Python 3.9 or newer is required. Install it with your package manager (for example: sudo apt install python3 python3-venv, sudo dnf install python3 or sudo pacman -S python), on macOS from https://www.python.org/downloads/, then run this again.
```

The installer found no Python 3.9 or newer. [Install Python](#install-python) from python.org, quit Terminal (Cmd+Q), open it again and run the [install command](#install) again.

### Use a newer Python

The virtual environment in `~/BadgeMaxxer/.venv` keeps the Python it was made with, also after you install a newer one. To switch, for example from Apple's Python 3.9 to Python from python.org:

1. [Install Python](#install-python) from python.org and check `python3 --version` in a new Terminal window.
2. Remove the old virtual environment (your logins and settings stay):

```sh
rm -rf ~/BadgeMaxxer/.venv
```

3. Run the [install command](#install) again. It makes a new `.venv` with the new Python.

### Could not load release checksums

```text
Could not load release checksums, nothing was installed: could not find the latest release on github.com. Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page.
```

The installer could not reach github.com. Check the internet connection, a VPN or a proxy, then run the command again. You can also name the version yourself, see [A specific version](#a-specific-version).

Right after a new release its files may not be uploaded yet: `curl` then fails with `The requested URL returned error: 404`, or the installer says `SHA256SUMS of release <tag> is missing or unreadable`. Wait a minute and run the command again.

`Could not install <file> : checksum mismatch ...` means a download was damaged or changed. Run the command again. Nothing was installed.

### CERTIFICATE_VERIFY_FAILED

BadgeMaxxer stops at the GitHub login or the star check with:

```text
✗ star · could not verify your star (GitHub's certificate could not be verified. Open https://github.com once in your browser, turn off HTTPS scanning in your antivirus or disconnect a VPN, then try again). BadgeMaxxer needs this check to run.
```

or a Discord request fails with `[SSL: CERTIFICATE_VERIFY_FAILED]`. Try these in order:

1. Make sure BadgeMaxxer runs with Python 3.10 or newer, then the installer adds `truststore`, which uses the certificates of macOS. See [Use a newer Python](#use-a-newer-python).
2. With Python from python.org: open Finder > **Applications** > **Python 3.x** and double-click **Install Certificates.command**. Then start BadgeMaxxer again.
3. Turn off HTTPS scanning in your antivirus, or disconnect the VPN.

### Missing files

`missing: /Users/you/BadgeMaxxer/GameTime/GameTime.py, run the install command again to get all files` (or another file) means the install is incomplete. Run the [install command](#install) again.

### Homebrew was not found

```text
✗ install · Homebrew was not found, BadgeMaxxer uses it to install Node.js and ffmpeg on macOS. Install it from https://brew.sh (or run in Terminal: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"), then start Streaming again.
```

Install Homebrew, steps 1 to 6 under [Install Node.js and ffmpeg](#install-nodejs-and-ffmpeg). If you installed it but Terminal says `zsh: command not found: brew`, you skipped the `Next steps` commands: run the three commands from step 5, then open a new Terminal window.

On an Intel Mac without Homebrew you see this instead, see [Intel Macs](#intel-macs):

```text
✗ install · Homebrew does not install on Intel Macs any more. Install Node.js 22.18 or newer from https://nodejs.org and a release build of ffmpeg with libx264 (https://ffmpeg.org/download.html), put ffmpeg on your PATH or set FFMPEG_PATH, then start Streaming again
```

`Homebrew refuses to run as root. Start BadgeMaxxer as your normal user.` means BadgeMaxxer was started with `sudo`. Start it without `sudo`.

### Node.js is too old

```text
✗ streamer · Node.js v22.15.1 is too old, the streamer needs Node.js 22.18 or newer
```

(the version differs), or BadgeMaxxer offers to install `node` again every time you start Streaming. Often an older Node.js from nodejs.org in `/usr/local/bin` comes before the one from Homebrew. Check which one Terminal finds:

```sh
which node
```

On Apple silicon it should be `/opt/homebrew/bin/node`. If it is `/usr/local/bin/node`, run the three `Next steps` commands from step 5 under [Install Node.js and ffmpeg](#install-nodejs-and-ffmpeg) and open a new Terminal window. On an Intel Mac, install the current LTS version from https://nodejs.org again.

### Node.js or ffmpeg still missing

```text
✗ install · still missing: node, ffmpeg. Install manually:
```

`brew install` failed, BadgeMaxxer shows the last lines of its output above. Run `brew install node ffmpeg` in Terminal yourself and read what it says. Then open a new Terminal window and [start BadgeMaxxer again](#start-badgemaxxer-again).

### The streamer window does not open

`could not open a terminal window (macOS did not allow it, ...)` means macOS did not let your terminal app control Terminal. See [Terminal permission](#terminal-permission).

### Fingerprint generation requires Windows OS

`✗ fingerprint · Fingerprint generation requires Windows OS.` shows when you pick **Manage Accounts** > **Configure Executable Fingerprint**. The fingerprint is Windows only and optional. You do not need it on macOS.

### Discord status does not show

The BadgeMaxxer status only shows when the Discord desktop app on this Mac is logged in to the same account as BadgeMaxxer, see [Discord status](#discord-status). This is on purpose: it never changes the status of another account.
