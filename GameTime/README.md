# GameTime

Levels the Game Time badge. BadgeMaxxer opens it from the **Game Time** menu entry. It has two modes: the **Endpoint run** (recommended) and **Stand-ins**. Discord counts at most 24 hours of Game Time a day on its own servers, and nothing in this tool can lift that.

Files, keep them in one folder next to `BadgeMaxxer.py` and the `lib/` folder:

- `GameTime.py` the Game Time menu, the Endpoint run and the daily task. It also runs on its own
- `StandIns.py` the Stand-ins mode

Created while it runs:

- `gametime_auto.json` progress of the Endpoint run
- `gametime_auto.lock` keeps two Endpoint runs from overlapping

## Endpoint run

Sends 0.472 hours of play for each title of the detectable games catalog, one title after another, up to 24 hours a day (50 titles). It needs no Discord app. Every title is sent once. When all of them are done it says so and you can remove the daily task.

In the **Game Time** menu pick **Endpoint run**:

- **Manual** runs today's batch now.
- **Auto** sets up a daily task (time of day, default 09:00), removes it, or shows its status.

Each run reuses your saved token, fetches a fresh cookie from discord.com (a saved `cf_clearance` is kept) and continues with the next titles after the last one sent. If a batch is refused, the run stops and the next one continues from that title. A `401` or `403` means the credentials need a refresh: run `BadgeMaxxer.py` and use **Refresh Credentials & Cookie**. The run also needs the GitHub star and follow check to have passed once, so run `BadgeMaxxer.py` and log in with GitHub first.

### Without the menu

For your own scheduler or a quick check:

```
python GameTime/GameTime.py --run
```

| Option | Meaning |
|---|---|
| `--run` | Run today's batch now (the default) |
| `--install` | Create the daily task |
| `--remove` | Delete the daily task |
| `--status` | Show progress and whether the daily task exists |
| `--at HH:MM` | Start time for `--install` (default 09:00) |

The daily task is called `BadgeMaxxer Game Time` in Windows Task Scheduler. On Linux it is a cron line marked `# BadgeMaxxer Game Time`, so `crontab` has to be installed. On other systems start `--run` from your own scheduler in a terminal.

Exit codes: 0 done, 1 failed, 2 wrong usage, 3 another run is already active.

## Stand-ins

Runs real stand-in games on the Discord desktop app of the same device, so Discord sees you playing them. For each game it copies a small harmless program into a temporary folder under the game's executable name and runs it. On Windows the program is built once from source with the `csc.exe` that ships with .NET Framework and kept as `lib/badgemaxxer_stub_<hash>.exe`. If that does not work it falls back to a system program.

- Pick the same time for every game or a different time for each. Levels are 1h (Dabbler), 3h (Regular), 10h (Grinder) and 24h (No-Lifer) per game, or custom hours up to 24 with 10 minutes as the minimum. The default is 3 games for 10 hours each.
- The Discord desktop app has to be open, and BadgeMaxxer checks that it sees the games. On Linux, start BadgeMaxxer without `sudo`, because Discord only sees the games of its own user.
- It does not work on a phone (Termux). Use the Endpoint run there.
- The **Mobile** choice in this menu no longer counts, because Discord patched the endpoint it used.

## Notes

- Badge progress usually syncs within 24 to 48 hours.
- **Level up all** in BadgeMaxxer does not include Game Time, run it from its own menu.
- Sending playtime that was not played violates Discord's Terms of Service. Use a throwaway account. See the disclaimer in the main README.
