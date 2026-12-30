# BadgeMaxxer on Windows

Step by step for Windows 10 and Windows 11. Back to the [README](../README.md).

Menu and setting names are given in English. On Windows set to another language they show up translated.

## Before you start

- **Read this first:** BadgeMaxxer uses a Discord user token and sends generated activity, which breaks Discord's Terms of Service. Accounts that use it can be banned. Use a throwaway account, at your own risk.
- You need a **GitHub account**. BadgeMaxxer only runs after you log in with GitHub, star the repository and follow its author. Do both now, then the first start goes through in one go:
  - Star: https://github.com/ItzMeShadow999/BadgeMaxxer (button **Star** at the top)
  - Follow: https://github.com/ItzMeShadow999 (button **Follow**)
- You need the **Discord account** you want to level. BadgeMaxxer shows you how to copy its token on the first start.
- For **Streaming**, someone has to watch the stream: a second Discord account (an "alt") for the [Watcher](#watcher), or a friend.
- For **Game Time with Stand-ins**, the Discord desktop app must be installed on this PC. The Endpoint run needs no Discord app.
- You do **not** need to install Python first. The installer does it if Python is missing.
- You do **not** need to run PowerShell as administrator. Windows asks for permission (a UAC prompt, click **Yes**) when BadgeMaxxer installs Node.js and ffmpeg for Streaming, and it may ask when the installer installs Python.

### Open PowerShell

BadgeMaxxer installs from **PowerShell**. The older Command Prompt (cmd) does not work.

1. Press the **Windows key**.
2. Type `powershell`.
3. Click **Windows PowerShell**. You do not need "Run as administrator".
4. Check the line where you type: it must start with `PS`, for example `PS C:\Users\you>`. If it starts without `PS` (like `C:\Users\you>`), you are in cmd. Close it and open PowerShell as above.

On Windows 11 you can also right-click the Start button and click **Terminal**. It opens PowerShell unless you changed it.

## Install

1. Open PowerShell (see [above](#open-powershell)).
2. Copy this line and paste it into PowerShell (Ctrl+V or a right click), then press Enter:

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

3. Wait. You should see lines like these (the version and the user name differ):

```text
  BadgeMaxxer installer

  Release v1.4.4, fetching SHA256SUMS ...
  Fetching BadgeMaxxer.py ....
  Verified BadgeMaxxer.py (sha256 897e316b6811d531...)
  ...
  Files saved to C:\Users\you\BadgeMaxxer (your session.json is never touched)
  Installing missing Python packages: websockets, davey, truststore ...
  Starting BadgeMaxxer
```

4. BadgeMaxxer starts by itself in the same window. Go on with [First start](#first-start).

### What the installer does

1. It finds the newest release on GitHub and downloads its `SHA256SUMS` list. You can pick another version, see [A specific version](#a-specific-version).
2. It looks for Python 3.9 or newer, in this order: `py -3`, `python`, `python3`.
3. If there is none, it prints `Python 3.9 or newer not found, installing it with winget ...` and installs Python 3.12 with winget (`Python.Python.3.12`). This takes a minute or two.
4. It downloads 10 files into `%USERPROFILE%\BadgeMaxxer` (for example `C:\Users\you\BadgeMaxxer`): BadgeMaxxer, Game Time, the Watcher, the streamer and the helper files in `lib`. Every file is checked against `SHA256SUMS` before anything is saved. If one file does not match, nothing is installed.
5. It installs the Python packages that are missing into that Python: `websockets`, `davey` (0.2.0 or newer, an older one is upgraded) and `truststore` (only on Python 3.10 or newer). There is no virtual environment on Windows.
6. It starts BadgeMaxxer in the same window.

The installer does **not** install Node.js or ffmpeg. BadgeMaxxer offers that the first time you start Streaming ([Streaming](#streaming)).

### Python and the Microsoft Store

On a Windows without Python, typing `python` opens the Microsoft Store or prints:

```text
Python was not found; run without arguments to install from the Microsoft Store, or disable this shortcut from Settings > Manage App Execution Aliases.
```

That is only a Store shortcut, not Python. The installer skips it and installs Python 3.12 with winget. You do not have to change anything.

## First start

Status lines start with the time. `✓` means done, `!` is a warning, `✗` is an error. On the first start it asks for everything once, in this order. Use ↑ and ↓ to move in a menu and Enter to pick.

BadgeMaxxer may make the text smaller or larger (in Windows Terminal) or the window bigger (in the older PowerShell window) so that its banner fits. In Windows Terminal, Ctrl+0 sets the text size back.

### GitHub login

BadgeMaxxer shows:

```text
BadgeMaxxer needs you to log in with GitHub, star https://github.com/ItzMeShadow999/BadgeMaxxer and follow https://github.com/ItzMeShadow999
Open https://github.com/login/device and enter the code ABCD-1234
The page is opening in your browser and the code is in your clipboard, paste it there.
waiting for you to approve in the browser...
```

1. Your browser opens the GitHub page. Log in to GitHub if it asks.
2. Paste the code (Ctrl+V), click **Continue**, then **Authorize**.
3. Back in BadgeMaxxer you should see:

```text
✓ star · verified, thanks for the star
✓ follow · verified, thanks for following ItzMeShadow999
```

If you have not starred or followed yet, it stops with `✗ star · you have not starred ItzMeShadow999/BadgeMaxxer. Star it, then run BadgeMaxxer again.` or `✗ follow · you are not following ItzMeShadow999. Follow https://github.com/ItzMeShadow999, then run BadgeMaxxer again.` Star or follow, then [start BadgeMaxxer again](#start-badgemaxxer-again). The GitHub login is saved, later starts only show `checking your star...`.

The login asks for no permissions on your GitHub account, it is only used to check the star and the follow. The code is valid for about 15 minutes, after that BadgeMaxxer says `login timed out, run BadgeMaxxer again`.

BadgeMaxxer first asks `Auto-type the code` with two choices: `Yes (I am logged in to GitHub in my browser)` and `No (I will paste it)`. The question only appears where a browser can open, and you can turn it off, see [GitHub code autofill](troubleshooting.md#github-code-autofill). **No** is the way described in the steps above.

With **Yes**, BadgeMaxxer opens the page, moves the mouse and types the code for you. It waits 6 seconds for the page first. Take your hands off the mouse and keyboard until it is done, and move the mouse into a screen corner to stop it. It looks at the screen for GitHub's green buttons, types the code and clicks **Continue**. You still click **Authorize** yourself: BadgeMaxxer only moves the pointer onto that button. When it is done you see `✓ github · code entered, click Authorize in the browser if it asks`. The first time, it installs two Python packages for this (`pyautogui` and `pillow`).

If it cannot find the buttons it says `! github · could not find the GitHub buttons on screen, typing the code instead` and types the code without looking. If typing fails altogether it says `! github · could not type the code (<reason>), paste it from your clipboard`, and you paste the code as in the steps above. That message only appears when the typing itself fails. If `pyautogui` cannot be installed or loaded, BadgeMaxxer types nothing and you paste the code yourself.

On Windows a small blue label follows the mouse pointer while this runs (`Detecting`, `Autofilling`, `Click this`). BadgeMaxxer draws it with a small hidden PowerShell window.

### Discord token

BadgeMaxxer shows `Fetch the token with the Discord console snippet?`, a long line of code (the snippet) and a second way through the Network tab. Then a menu **Use snippet**:

- **Yes**: BadgeMaxxer copies the snippet (`Copied to clipboard.`).
  1. Open https://discord.com/app in your browser (Edge, Chrome, Firefox) and log in to the account you want to level.
  2. Press F12 (or Ctrl+Shift+I) and click the **Console** tab.
  3. Paste (Ctrl+V) and press Enter. If the browser refuses the paste, type `allow pasting`, press Enter and paste again.
  4. The snippet copies your token to the clipboard by itself.
- **No (enter manually)**: copy the token yourself, for example with the Network tab steps BadgeMaxxer shows.

Then BadgeMaxxer asks:

```text
token:
```

Paste the token with Ctrl+V or a right click and press Enter. You see one `*` per character, never the token itself. You should see `✓ token · Saved to local state`.

If you pasted the snippet instead of the token, it says `That is the console snippet, not the token. ...`. If the text is not a token, it says `That does not look like a Discord token (three parts separated by dots, no spaces).` You get three tries. An empty line ends BadgeMaxxer with `Account token is required, start BadgeMaxxer again and paste your token.`

Never share the token. Anyone who has it can use the account.

### Cookie

A menu **Cookie** follows:

- **Auto fetch cookies** (try this first): `fetching base cookies from discord.com...`, then `✓ cookie · Base cookies fetched and saved (no cf_clearance)`.
- **Paste your cookie**: BadgeMaxxer shows how to copy the cookie from the `@me` request in the browser's Network tab, then asks `Paste the whole cookie value, or the Copy as cURL text:` and `cookie:`. You should see `✓ cookie · Saved to local state`.

If Discord blocks requests later (HTTP 403), use **Manage Accounts** > **Refresh Credentials & Cookie** > **Paste your cookie** in the main menu.

### Then it runs by itself

1. `loading detectable games catalog...` (a download the first time), then `✓ catalog · <number> verified titles loaded`.
2. `! fingerprint · Executable fingerprint not set (optional for hours, recommended for variety).` This shows on Windows at every start until you set one. It is optional. The menu entry **Manage Accounts** > **Configure Executable Fingerprint** asks for the path of a game's `.exe` or the process ID (PID) of a running game.
3. `synchronizing analytics credentials...`, then `✓ auth · Ingestion pipeline initialized`.
4. BadgeMaxxer checks whether the account is in the BadgeMaxxer help server and joins it if not. This happens at every start. If Discord wants a captcha, a small captcha page opens in your browser and BadgeMaxxer waits up to 240 seconds.
5. The main menu **Select what badge to level** opens.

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
| Manage Accounts > Configure Executable Fingerprint | Optional, Windows only |
| Exit | Quit (Esc or q in the main menu does the same) |

Esc or q goes back one menu. Ctrl+C in a menu quits BadgeMaxxer (`Execution halted by user.`).

### Where your logins are saved

Everything stays in `%USERPROFILE%\BadgeMaxxer`:

- `session.json` holds the Discord token, the cookie, the analytics token, the GitHub login and the fingerprint. These are encrypted with Windows DPAPI, which ties them to your Windows user, and the file is locked to your user. Another Windows user or another PC cannot read them, so copying `session.json` to another PC does not take your login with it: you log in again there.
- `Watcher\watcher_session.json` holds the alt account's token for the Watcher, protected the same way.
- When Streaming starts, BadgeMaxxer hands its token to the streamer through a short-lived file that the streamer deletes at once. If you start the streamer yourself, accounts you add in its account list are kept in `Streamer\accounts\`, protected the same way. Only when that list cannot open and the streamer asks for the token itself does it save it in `Streamer\streamertoken2.json` (plain text, locked to your user).

Never share or upload these files. If DPAPI fails, BadgeMaxxer warns `Windows DPAPI failed, secrets are stored in plaintext.`

### Discord status

While BadgeMaxxer runs, your Discord profile can show a BadgeMaxxer status (what it is doing, with **Download** and **Join Server** buttons). It only shows when the Discord desktop app on this PC is logged in to the **same account** as BadgeMaxxer. If the app runs another account, BadgeMaxxer leaves that account's status alone and tries again later, at most once a minute. There is no setting to turn it off. It ends when you close BadgeMaxxer, and it pauses while Game Time Stand-ins run.

## Start BadgeMaxxer again

The installer starts BadgeMaxxer with the Python it found (`py -3`, `python` or `python3`). If you have the Python launcher, use `py -3` in PowerShell, from any folder:

```powershell
py -3 "$env:USERPROFILE\BadgeMaxxer\BadgeMaxxer.py"
```

If PowerShell says `The term 'py' is not recognized`, use `python` instead:

```powershell
python "$env:USERPROFILE\BadgeMaxxer\BadgeMaxxer.py"
```

Running the [install command](#install) again also starts BadgeMaxxer, and updates it on the way.

Later starts skip the questions: you should see `checking your star...`, the two `✓` lines for star and follow, `✓ auth · User token loaded from state` and `✓ auth · Clearance cookie loaded from state`.

### Close BadgeMaxxer

Pick **Exit** in the main menu, or press Ctrl+C. When you pick **Exit** or press Ctrl+C, BadgeMaxxer plays a short shutdown animation: the banner, a bar with `CLOSING PROCESSES` and a percent counter, then the screen clears. It takes a few seconds, only plays in a real terminal window and stops at once with Ctrl+C. To skip it, set `BADGEMAXXER_NO_CRT` to `1`, `true` or `yes` (see [Closing animation](troubleshooting.md#closing-animation)).

## Update

1. Close everything that belongs to BadgeMaxxer:
   - BadgeMaxxer: **Exit** in the main menu.
   - The streamer window: type `end` and press Enter, then Enter again to close it.
   - The Watcher window: press Ctrl+C, then Enter.

   While the Watcher runs, Windows does not let pip replace the Python packages it uses.
2. Run the install command again in PowerShell:

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.ps1 | iex
```

3. You should see `Python packages already installed: websockets, davey, truststore` (or a list of packages it installs), then `Starting BadgeMaxxer`.

The update replaces only the program files. It keeps your logins (`session.json`, `Watcher\watcher_session.json`), your settings, your streamed hours (`Streamer\streamer_stats.json`), the streamer's Node packages (`Streamer\node_modules`) and your Game Time progress.

### A specific version

To install or go back to one exact version, run these two lines in the same PowerShell window. The versions (tags) are on the [Releases page](https://github.com/ItzMeShadow999/BadgeMaxxer/releases). Put the same tag into both lines, `v1.4.4` is only an example:

```powershell
$env:BADGEMAXXER_TAG = "v1.4.4"
```

```powershell
irm https://github.com/ItzMeShadow999/BadgeMaxxer/releases/download/v1.4.4/install.ps1 | iex
```

The setting stays until you close this PowerShell window. To go back to the newest version in the same window:

```powershell
Remove-Item Env:BADGEMAXXER_TAG
```

## Game Time

Main menu > **Game Time**. The menu shows `Stand-ins: Discord still caps Game Time at 24h a day on its own servers, and nothing in this tool can lift that.` and three ways:

- `Recommended · Stand-ins (real games on the Discord desktop app)`
- `Mobile Stand-ins (Termux & Android)`: plays one game at a time in real time through Discord's servers, no Discord app needed, needs Node.js 22 or newer. It is made for phones, see [Mobile Stand-ins](android.md#mobile-stand-ins).
- `Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work`

Stand-ins are the recommended way. When you pick the Endpoint run, BadgeMaxxer warns you with `! endpoint · this method might not work, Discord may not count it. Stand-ins are the recommended way.` It may still be worth a try, but Discord may not count it.

Discord updates badge progress every 24 to 48 hours, so it does not show at once.

### Endpoint run

Needs no Discord app. Open **Game Time** > **Endpoint run (0.472h per title, 24h a day, no Discord app needed) · might not work**:

- **Manual · run today's batch now**: sends up to 50 titles at 0.472 h each (24 h a day at most), from where the last run stopped. You should see `Game Time auto · titles 1-50 of <number> ...`, then `✓ completed · 50 title(s) submitted, 23.6h added`. If today's 24 h are already sent, it says `today's 24h are already submitted ..., the next run continues tomorrow`. Run it once a day.
- **Auto · send every day** sets this up as a daily task, see [Daily task](#daily-task).

The progress is saved in `GameTime\gametime_auto.json`. It belongs to this install, not to a Discord account: after you switch accounts (Manage Accounts), the next run goes on after the last title sent, and the 24 h a day count carries over. Older versions kept the progress for each account, that is gone.

### Daily task

On Windows the daily task is a Windows Task Scheduler task named `BadgeMaxxer Game Time`.

1. **Game Time** > **Endpoint run** > **Auto · send every day** > **Set up the daily task**.
2. Type a time and press Enter, or just press Enter for 09:00:

```text
time of day, HH:MM [09:00]:
```

3. You should see:

```text
Scheduled 'BadgeMaxxer Game Time' daily at 09:00. Next run: <date and time>.
It opens a console while you are logged in, fetches a fresh cookie by itself (and asks for the token only when it is no longer valid), then submits up to 24h of Game Time a day (50 titles at 0.472h each).
It also runs on battery, and runs late when the PC was off or asleep at that time.
Test it now with: schtasks /Run /TN "BadgeMaxxer Game Time"
Remove it with: python "C:\Users\you\BadgeMaxxer\GameTime\GameTime.py" --remove
```

BadgeMaxxer writes a small launcher, `GameTime\gametime_run.cmd`, and the task starts that. If Windows refuses the full task definition, BadgeMaxxer says `schtasks refused the full task definition (<reason>), trying the basic form.` and creates a plain daily task. Then it adds `Note: the basic form does not run on battery power and does not catch up after a missed start. Open Task Scheduler and change those two options on the task if you need them.`

At that time a console window opens and runs the batch. It closes by itself when the run went fine and stays open on an error. Windows runs the task only while you are logged in. If the PC was off or asleep at that time, the task runs late, as soon as Windows can start it again. The basic form of the task does not catch up, run **Manual** then.

- **Show status** shows the progress and `daily task    : scheduled` or `not scheduled`. For a scheduled task it also shows `next run      : <time>` and `task last run : <time> (result <code>, 0 is ok, 267011 means it has not run yet)`.
- **Remove the daily task** removes it (`Removed 'BadgeMaxxer Game Time'.`). It also deletes the launcher `GameTime\gametime_run.cmd`. You can also remove it in PowerShell:

```powershell
schtasks /Delete /TN "BadgeMaxxer Game Time" /F
```

When every title has been sent once, the run says `remove the daily task with: python "<path>\GameTime\GameTime.py" --remove`.

### Stand-ins

Stand-ins start small programs named like real games, one after another, so that the Discord desktop app on this PC sees them as running games.

- You need the official Discord desktop app (Stable, PTB or Canary) on this PC. Discord counts the games for the account that is **logged in to the Discord app**, so log the app in to the account you want to level.
- If the app is closed, BadgeMaxxer starts it and waits up to 120 seconds for it.

1. **Game Time** > **Recommended · Stand-ins (real games on the Discord desktop app)**.
2. Pick one:
   - **Pick games & level**: pick games from the list (or **Search by name...**), then **Done**. Then **Same time for every game** or **Different time for each game**, and a level: `Level 1 · Dabbler (1h per game)`, `Level 2 · Regular (3h per game)`, `Level 3 · Grinder (10h per game)`, `Level 4 · No-Lifer (24h per game)` or **Custom...** (up to 24 h).
   - **Quick (random games, same hours each, one by one)**: starts at once with 3 random games at 10 h each, no questions.
3. The games run one by one, at most 6 game starts an hour. A stand-in usually shows as a small minimized window that says "Running". Ctrl+C stops Game Time (`stopped early`).

Closing BadgeMaxxer's window also ends the stand-ins. Their temporary folders are in `%USERPROFILE%\BadgeMaxxer\lib\stubs` and are removed after each game. If your antivirus keeps stopping them, see [Antivirus stops the stand-ins](#antivirus-stops-the-stand-ins).

## Game Variety

Main menu > **Game Variety**.

1. **How many games?**: 1, 3, 5, 10, 25, 50, 100, `All (<number>)` (the default) or **Custom...**. Titles you have not used yet come first.
2. **Hours per game?**: 0.5h, 1h (the default), 2h, 5h, 10h, 24h or **Custom...** (24 h at most).
3. BadgeMaxxer sends them in batches of 50 and shows `posted batch <n> · <x>/<y> titles accepted` for each batch, then `✓ completed · <x>/<y> titles processed (<h>h total)`.

Press Enter on a menu to take the highlighted default. **Back** returns to the main menu.

**Level up all** in the main menu asks the same two questions, then **Stream in this run?** (`Stream to the next tier (<n> min)`, or `Stream until you stop it` at the top tier, `Skip streaming` or `Back to Main menu`), and runs Game Variety and then Streaming. Game Time is not part of it.

## Streaming

Streaming opens a Go Live stream in a voice channel in its own window. Everything about modes, voice channels and counting is in [Streaming and the Watcher](streaming.md). This part covers what is special on Windows.

For hours to count, someone else must be in the voice channel (the [Watcher](#watcher) on an alt, or a friend), and both **Use data to personalize my Discord experience** and **Use data to improve Discord** must be on (Discord: User Settings > Data & Privacy).

1. Main menu > **Streaming**. The page shows your Streaming tier and the settings: **Mode** (default `10 hours on, 30 min break, repeat`), **Voice channel** (default `Auto`), **Debug log**.
2. Pick **Start streaming**. In the mode `Stream for a set time`, it asks **How long?** first.
3. The first time, BadgeMaxxer installs what the streamer needs (see below).
4. A new window opens with the streamer. BadgeMaxxer shows `✓ streamer · opened in a new window with this account's token`, the plan and `Once it is live, use 'Start Watcher' in the main menu so the alt watches it.` Press Enter to go back to the menu.

You can keep using BadgeMaxxer or close it, the streamer keeps running in its window.

### Node.js and ffmpeg

The streamer needs Node.js 22.18 or newer (with npm) and ffmpeg. If one is missing or too old, BadgeMaxxer shows for example:

```text
! streamer · missing or too old on this system: node, ffmpeg. Installing them needs administrator/root rights.
```

and a menu **Install now?**:

- **Yes, install automatically**: BadgeMaxxer says `Windows will ask for administrator permission (UAC). Approve it, an installer window opens.` Click **Yes** in the Windows prompt. A PowerShell window opens and installs with winget: Node.js LTS (`OpenJS.NodeJS.LTS`) and ffmpeg (`Gyan.FFmpeg`). Without winget it uses Chocolatey if you have it. When it is done you should see `✓ install · installed node, ffmpeg`.
- **No, I will install them myself**: run these in PowerShell, then close PowerShell, open a new one and start BadgeMaxxer again:

```powershell
winget install -e --id OpenJS.NodeJS.LTS
```

```powershell
winget install -e --id Gyan.FFmpeg
```

Then BadgeMaxxer installs the streamer's two Node packages into `%USERPROFILE%\BadgeMaxxer\Streamer` (`✓ streamer · installed ...`). This happens once and can take a few minutes.

BadgeMaxxer also checks the ffmpeg: it must have the libx264 encoder, and a development build (version starting with `N-`) gets a warning because the stream usually fails with it. The winget build `Gyan.FFmpeg` is a release build.

### The streamer window

The streamer logs in with BadgeMaxxer's token by itself and asks nothing. It shows which voice channel it joined (`voice · auto join: <server> / <channel>`) and every 10 seconds a line like `LIVE (1 viewer) · 00h:12m:30s counted ...`. With nobody watching it says `LIVE (0 viewers, hours paused)`.

To stop it:

1. Bring the streamer window to the front (click its title bar or its button in the taskbar), type `end` and press Enter (Ctrl+C works too).
2. Wait for the summary (`ended · <time> counted streaming time this run`).
3. Press Enter to close the window (`press enter to close this window`).

Do not close it with the X: Windows then gives it only a few seconds before it ends it, often too short for a clean stop. Time it had not saved yet is added on the next start (`recovered <time> from a run that did not shut down cleanly`).

Starting Streaming again for the same account while its window runs is refused: `already running for this account in its window, stop it there first (type end, then press enter to close it)`.

## Watcher

The Watcher runs on a second Discord account (an alt). It joins the voice channel of your streaming account and watches the stream, so the hours count. Details: [Watcher](streaming.md#watcher).

On Windows the Watcher needs **Python 3.11 or newer**, because its `davey` package has no Windows build for older Python. With Python 3.9 or 3.10 BadgeMaxxer stops with:

```text
✗ watcher · the Watcher needs Python 3.11 or newer on Windows (davey has no build for older Python)
```

See [Watcher needs Python 3.11](#watcher-needs-python-311) for the fix. `davey` also has no build for the ARM version of Python. On a Windows on ARM PC with ARM Python, BadgeMaxxer stops with:

```text
✗ watcher · the Watcher needs 64-bit x86 Python on Windows (davey has no build for Windows on ARM)
```

The fix is the same, with the 64-bit x86 (x64) Python, see [Watcher needs Python 3.11](#watcher-needs-python-311).

1. Start Streaming first (or Go Live in the Discord app). The alt must be in the server the stream runs in: the streamer window shows it in its `auto join:` line.
2. Main menu > **Start Watcher**.
3. If they are missing, BadgeMaxxer installs `websockets` and `davey` 0.2.0 or newer into its Python (`✓ watcher · installed davey`).
4. A new window opens. BadgeMaxxer shows `✓ watcher · opened in a new window, it asks for an ALT account token there once, the alt is the one that watches (hidden, saved to Watcher/watcher_session.json)`.
5. In the Watcher window, type `2` at `Choice [1/2]:` (`1` logs in with the alt's email and password instead), then paste the **alt's** token at `Alt account token:` (Ctrl+V or a right click, you see `*`) and press Enter. Not the token of the streaming account.
6. If the alt is not in the BadgeMaxxer help server yet, the Watcher joins it (`Joined the BadgeMaxxer help server.`). If Discord wants a captcha, a captcha page opens in your browser and the Watcher waits up to 90 seconds, then goes on.
7. You should see `Logged in as <alt> (...)`, then `Watching the stream. Press Ctrl+C to stop.`

To stop the Watcher press Ctrl+C, wait for `Stopped.`, then press Enter. Closing the window with the X on Windows ends it without leaving the voice channel properly.

A second **Start Watcher** while one runs is refused: `The watcher is already running in another window.`

To start the Watcher yourself, replace `YOUR_ACCOUNT_ID` with the ID of the streaming account (main menu > **Inspect Discord Profile & Badges** shows it):

```powershell
py -3 "$env:USERPROFILE\BadgeMaxxer\Watcher\stream_watcher.py" YOUR_ACCOUNT_ID
```

## Uninstall

1. If you set up the Game Time daily task, remove it first. In BadgeMaxxer: **Game Time** > **Endpoint run** > **Auto · send every day** > **Remove the daily task**. Or in PowerShell:

```powershell
schtasks /Delete /TN "BadgeMaxxer Game Time" /F
```

2. Close BadgeMaxxer, the streamer window (`end`) and the Watcher window (Ctrl+C).
3. Delete the BadgeMaxxer folder. This also deletes your saved logins, the Watcher's token, your streamed-hours count and your Game Time progress:

```powershell
Remove-Item -Recurse -Force "$env:USERPROFILE\BadgeMaxxer"
```

   Or in File Explorer: type `%USERPROFILE%` in the address bar, press Enter and delete the `BadgeMaxxer` folder.

4. Optional: remove the Python packages BadgeMaxxer installed:

```powershell
py -3 -m pip uninstall -y websockets davey truststore pillow pyautogui
```

5. Optional: remove programs that were installed for BadgeMaxxer, only if nothing else on the PC needs them. Python only if the installer installed it (`installing it with winget`):

```powershell
winget uninstall --id OpenJS.NodeJS.LTS
```

```powershell
winget uninstall --id Gyan.FFmpeg
```

```powershell
winget uninstall --id Python.Python.3.12
```

6. Optional: revoke the GitHub login under GitHub Settings > Applications > Authorized OAuth Apps.
7. Optional: leave the BadgeMaxxer help server in Discord. The Discord token you pasted keeps working until Discord resets it, for example when you log out of that browser session or change the password.

## Problems

More messages and fixes for every system: [Troubleshooting](troubleshooting.md).

### irm is not recognized

```text
'irm' is not recognized as an internal or external command, operable program or batch file.
```

You are in the Command Prompt (cmd), not in PowerShell. [Open PowerShell](#open-powershell) and paste the command there.

### Running scripts is disabled

If you downloaded `install.ps1` and started it as a file, Windows may say `running scripts is disabled on this system`. The `irm ... | iex` line from [Install](#install) does not have this problem. To run the downloaded file, use:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

### Could not load release checksums

```text
Could not load release checksums, nothing was installed: could not reach github.com to find the latest release (<reason>). Check your connection, or set BADGEMAXXER_TAG to a tag from the Releases page.
```

The installer could not reach github.com. Check the internet connection, a VPN or a proxy, then run the command again. You can also name the version yourself, see [A specific version](#a-specific-version).

Right after a new release its files may not be uploaded yet: `irm` then fails with an error that contains `404`, or the installer says `SHA256SUMS of release <tag> is missing or unreadable`. Wait a minute and run the command again.

`Could not install <file> : checksum mismatch ...` means a download was damaged or changed. Run the command again. Nothing was installed.

### Python 3.9 or newer is required

```text
Python 3.9 or newer is required. Install it from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then run this again.
```

The installer found no Python and could not install it with winget (winget is missing, or the install failed). Install Python from https://www.python.org/downloads/, tick **Add python.exe to PATH** in the first screen of the setup, then close PowerShell, open a new one and run the install command again.

### py is not recognized

`The term 'py' is not recognized ...` means the Python launcher is not installed. Use `python` instead of `py -3` in every command, see [Start BadgeMaxxer again](#start-badgemaxxer-again). If `python` only prints the Microsoft Store message, Python is not installed: run the [install command](#install), it installs Python.

### pip could not install every package

```text
pip could not install every package, BadgeMaxxer will try again when it needs them.
```

Usually the internet connection, or Python 3.9 or 3.10, for which `davey` has no Windows build (pip then tries to build davey itself and prints a long error). BadgeMaxxer itself runs. The Watcher installs its packages again when you start it, see [Watcher needs Python 3.11](#watcher-needs-python-311).

### CERTIFICATE_VERIFY_FAILED

BadgeMaxxer stops at the GitHub login or the star check with:

```text
✗ star · could not verify your star (GitHub's certificate could not be verified. Open https://github.com once in your browser, turn off HTTPS scanning in your antivirus or disconnect a VPN, then try again). BadgeMaxxer needs this check to run.
```

or a Discord request fails with `[SSL: CERTIFICATE_VERIFY_FAILED]`. Windows has not downloaded a root certificate yet, or an antivirus or VPN replaces the certificates. Try these in order:

1. Open https://github.com and https://discord.com once in Edge or Chrome, then start BadgeMaxxer again.
2. Run the [install command](#install) again. With Python 3.10 or newer it installs `truststore` if it is missing, which makes Python check certificates the way Windows and your browser do.
3. Turn off HTTPS scanning (also called SSL or web scanning) in your antivirus, or disconnect the VPN.

### Watcher needs Python 3.11

The Watcher needs Python 3.11 or newer on Windows. Install Python 3.12 in PowerShell:

```powershell
winget install -e --id Python.Python.3.12
```

Then close PowerShell, open a new one and run the [install command](#install) again. `py -3` now picks the newest Python, and the installer puts the packages there. Start BadgeMaxxer with `py -3` from then on.

On a Windows on ARM PC, install the x64 Python instead, the Watcher cannot use the ARM one:

```powershell
winget install -e --id Python.Python.3.12 --architecture x64
```

If an ARM Python is installed too, `py -3` may still pick it. Uninstall the ARM Python (Settings > Apps > Installed apps), then run the [install command](#install) again.

### Missing files

`missing: C:\Users\you\BadgeMaxxer\GameTime\GameTime.py, run the install command again to get all files` (or another file) means the install is incomplete. Run the [install command](#install) again.

### Node.js or ffmpeg still missing

```text
✗ install · still missing: node. You may need to restart this terminal, or install manually:
```

1. Close BadgeMaxxer and PowerShell, open a new PowerShell and [start BadgeMaxxer again](#start-badgemaxxer-again). A new window sees the programs that were just installed.
2. If it still says missing, install them yourself with the two `winget` commands under [Node.js and ffmpeg](#nodejs-and-ffmpeg).
3. `Neither winget nor Chocolatey was found.` means this Windows has no winget. Install **App Installer** from the Microsoft Store, or install Node.js LTS from https://nodejs.org and ffmpeg from https://ffmpeg.org/download.html yourself.

If ffmpeg is not on PATH, you can point BadgeMaxxer to it. Change the path to your `ffmpeg.exe`, run this, then open a new PowerShell:

```powershell
[Environment]::SetEnvironmentVariable("FFMPEG_PATH", "C:\ffmpeg\bin\ffmpeg.exe", "User")
```

BadgeMaxxer passes it on to the streamer window. If the path is wrong, Streaming stops with `FFMPEG_PATH points to <value>, which was not found or does not run. Fix or remove FFMPEG_PATH and run BadgeMaxxer again`.

### Antivirus stops the stand-ins

```text
✗ game time · the stand-ins keep exiting on their own (antivirus?), stopping Game Time
```

The stand-ins are small programs named like games, and some antivirus programs stop them. You can use the [Endpoint run](#endpoint-run) instead, it starts no programs, but Discord might not count it. Or, if you trust it, allow the folder `%USERPROFILE%\BadgeMaxxer\lib` in your antivirus.

### Window frozen

In the older PowerShell window, a click into the window selects text and pauses BadgeMaxxer, the streamer or the Watcher. The window title then starts with `Select`. Press Esc to go on. Windows Terminal does not pause on a click.

### Discord status does not show

The BadgeMaxxer status only shows when the Discord desktop app on this PC is logged in to the same account as BadgeMaxxer, see [Discord status](#discord-status). This is on purpose: it never changes the status of another account.
