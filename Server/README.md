# Server

The server mode of BadgeMaxxer, Linux only. `server.py` sets up a streamer for each account you pick (and Game Time once a day, and optionally the Watcher) as systemd user services, and gives you the `badgemaxxer` command to control them: `status`, `logs`, `errors`, `start`, `stop`, `restart`, `kill`, `accounts`, `add-account`, `remove-account`, `update`, `check`, `setup`, `gametime`, `tray`, `uninstall`.

Install and set up in one go, on the server as your normal user:

```
curl -fsSL https://github.com/ItzMeShadow999/BadgeMaxxer/releases/latest/download/install.sh | sh -s -- --server
```

Then log out and back in once. Everything is explained in [Server mode](../docs/server.md).

Files, keep them in this folder:

- `server.py` the setup and the `badgemaxxer` command

Created while it runs:

- `server.json` the settings from the setup, with one entry per account (git-ignored)
- `gametime-<ID>.json` the Game Time progress of each account except the first one of the folder (git-ignored)
- `~/.config/systemd/user/badgemaxxer-streamer@.service` (one instance per account), `badgemaxxer-watcher.service`, `badgemaxxer-gametime.service` and `badgemaxxer-gametime.timer` the services
- `~/.local/bin/badgemaxxer` the command (`/usr/local/bin` as root)
- `~/.config/autostart/badgemaxxer-tray.desktop` only when you turn the tray icon on

## Requirements

Linux with systemd and a user you log in with directly, Python 3.9 or newer, and what the [Streamer](../Streamer) needs: Node.js 22.18 or newer, `ffmpeg` and glibc 2.38 or newer. Outgoing UDP must be allowed. The setup checks all of this and offers to install Node.js and `ffmpeg`.

## Notes

- The login is stored in the BadgeMaxxer folder with mode 0600, a server has no desktop keyring. Never share or commit it.
- Streaming with a user token violates Discord's Terms of Service, use a throwaway account. See the [disclaimer](../README.md#disclaimer) in the main README.
