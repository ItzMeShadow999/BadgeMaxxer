# Watcher

Runs on an ALT account. It joins the voice channel of the main account that is Go Live streaming (the account BadgeMaxxer uses), then opens a viewer connection on that stream, so the stream hours count. The alt must be in the server the stream runs in.

Full guide: [docs/streaming.md](../docs/streaming.md#watcher)

Files, keep them in one folder:

- `stream_watcher.py` entry point and watcher logic
- `watcher_voice.py` voice websocket with UDP discovery and DAVE
- `watcher_common.py` constants, redacted debug log, token storage, helpers

It also needs `lib/secret_store.py` one folder up, where the installers put it.

BadgeMaxxer starts it for you from the Start Watcher menu entry, as long as all three files sit in `Watcher/` next to `BadgeMaxxer.py`. While one Watcher runs, Start Watcher does not open a second one.

To run it yourself, start it from the BadgeMaxxer folder with the Python that runs BadgeMaxxer. On Linux, macOS and Android (inside proot-distro Debian) that is the installer's virtual environment:

```
.venv/bin/python Watcher/stream_watcher.py <streaming account id> [--guild G --channel C]
```

On Windows the installer uses your normal Python, so run `py -3 Watcher\stream_watcher.py <streaming account id>` (or `python` instead of `py -3`). Without an id it asks for it.

Requirements: the Python packages `websockets` and `davey` 0.2.0 or newer. The BadgeMaxxer installers (`install.ps1`, `install.sh`) download all three files and install whichever of these packages is missing or too old, and Start Watcher does the same. On Windows the Watcher needs 64-bit x86 Python 3.11 or newer, davey has no build for older Python or for Windows on ARM. davey has no Android build either, so in Termux the Watcher runs only inside proot-distro Debian.

The alt account token is read from `DISCORD_ALT_TOKEN`, else `watcher_session.json`, else a prompt that shows `*` per character (Ctrl+V pastes). A token from `DISCORD_ALT_TOKEN` is never saved. A token that belongs to the account being watched is dropped and asked for again. `--reset-token` forgets the saved token, `--max-attempts N` sets how many failed attempts in a row end the Watcher (default 8), `--log PATH` moves the debug log (default `watcher_debug.log` next to `stream_watcher.py`), `--guild` and `--channel` take the server ID and voice channel ID instead of finding them. They only work together, and only with numeric IDs, otherwise they are ignored.

It waits for the stream to go live and watches again when the stream restarts. If it cannot find the streaming account in a voice channel within 15 seconds, it asks for the server ID and voice channel ID (Enter keeps waiting). Stop it with Ctrl+C. On Linux and macOS closing the window does the same.

While it watches, the alt shows the BadgeMaxxer bio and a custom status that switches between `Watching <name>'s Stream` and the BadgeMaxxer line after 30, 50 or 60 minutes. The alt's own bio and status are saved to `Alt-BiSa-<account id>.json.bak` first (one file per alt) and put back when the watch ends or the Watcher stops. If a run is killed before that, run `Restore-profile.py`, which the Watcher writes next to itself while the profile is changed. Details: [The alt's bio and status](../docs/streaming.md#the-alts-bio-and-status).

`watcher_session.json`, `watcher_debug.log`, `watcher_support.json`, `Alt-BiSa-*.json.bak` and `Restore-profile.py` are listed in `.gitignore`, do not commit them.

On its first start for an account the Watcher tries to join the BadgeMaxxer help server (a captcha may open in the browser) and remembers the try in `watcher_support.json`, delete that file to try again. Where no browser can open, it prints the invite to join by hand and tries again on the next start. It fetches current Discord client properties from `cordapi.dolfi.es`.

Problems: [Watcher could not install davey](../docs/troubleshooting.md#watcher-could-not-install-davey), [Watcher cannot find the stream](../docs/troubleshooting.md#watcher-cannot-find-the-stream), [The alt still shows the BadgeMaxxer bio](../docs/troubleshooting.md#the-alt-still-shows-the-badgemaxxer-bio).
