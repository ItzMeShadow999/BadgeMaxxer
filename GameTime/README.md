# GameTime

Levels the Game Time badge. BadgeMaxxer opens it from the **Game Time** menu entry. It has three modes: **Stand-ins** (recommended), **Mobile Stand-ins** and the **Endpoint run**, which BadgeMaxxer marks `might not work` because Discord may not count it. Discord counts at most 24 hours of Game Time a day on its own servers, and nothing in this tool can lift that.

Files, keep them in one folder next to `BadgeMaxxer.py` and the `lib/` folder:

- `GameTime.py` the Game Time menu, the Endpoint run and the daily task. It also runs on its own
- `StandIns.py` the Stand-ins mode
- `StandInsTermux.js` the Mobile Stand-ins mode, needs Node.js 22 or newer
- `standins_login.py` multi-account login and picker helper for Mobile Stand-ins

Created while it runs:

- `gametime_auto.json` progress of the Endpoint run, for this install and not for a Discord account
- `gametime_auto.lock` keeps two Endpoint runs from overlapping
- `gametime_mobile_<account ID>.json` progress of Mobile Stand-ins for each account, with the caches `gametime_mobile_catalog.json` and `gametime_mobile_desktop.json`
- `gametime_run.cmd` Windows only: a small starter that the daily task calls. Made when you set the task up, deleted by `--remove`
- `accounts/<account ID>.json`, `accounts/<account ID>.state.json` and `accounts/.last` the accounts saved for Mobile Stand-ins started on their own, their progress, and the account used last time

## Endpoint run

Sends 0.472 hours of play for each title of the detectable games catalog, one title after another, up to 24 hours a day (50 titles). It needs no Discord app, also not on a phone. **Manual** runs today's batch now, **Auto** sets up a daily task (Windows Task Scheduler, or cron on a Linux desktop).

To run it without the menu, start it from the BadgeMaxxer folder with the Python that runs BadgeMaxxer. On Linux, macOS and Android:

```
.venv/bin/python GameTime/GameTime.py --run
```

On Windows: `py -3 GameTime\GameTime.py --run` (or `python` instead of `py -3`). `--install`, `--remove` and `--status` handle the daily task, `--at HH:MM` sets its time. All options and exit codes: [Without the menu](../README.md#without-the-menu).

## Stand-ins

Runs real stand-in games on the Discord desktop app of the same computer, so Discord sees you playing them. It does not work on a phone (Termux), use **Mobile Stand-ins** or the Endpoint run there.

## Mobile Stand-ins

Plays one game at a time in real time through Discord's servers, with the account BadgeMaxxer is logged in with, so it needs no Discord app. BadgeMaxxer passes the token to `StandInsTermux.js` in memory. One hour of Game Time takes one hour. Type `change` and Enter to pick other games, Ctrl+C stops it and sends the last minutes first. Started on its own with `node StandInsTermux.js`, it asks which saved account to use or lets you add one, the accounts are kept in `GameTime/accounts/`. A token an older version kept in `~/.toker-token-2` becomes a saved account at the next start and the file is deleted, its progress moves from `~/.toker-gametime2-state.json` to `accounts/<account ID>.state.json`. Started on its own it exits with 2 when Discord does not accept the token, 3 when no account was picked, 4 when Discord closed the connection for good (the reason is in the log), and 130 after Ctrl+C before it started playing. Step by step: [Mobile Stand-ins](../docs/android.md#mobile-stand-ins).

## Guides

- The modes, the daily task and where the progress is kept: [Game Time](../README.md#game-time)
- Step by step: [Windows](../docs/windows.md#game-time), [Linux](../docs/linux.md#game-time), [macOS](../docs/macos.md#game-time), [Android](../docs/android.md#game-time)
- Problems: [Game Time says missing](../docs/troubleshooting.md#game-time-says-missing), [Stand-ins on a phone](../docs/troubleshooting.md#stand-ins-on-a-phone)

## Notes

- Badge progress usually syncs within 24 to 48 hours.
- **Level up all** in BadgeMaxxer does not include Game Time, run it from its own menu.
- Sending playtime that was not played violates Discord's Terms of Service. Use a throwaway account. See the [disclaimer](../README.md#disclaimer) in the main README.
