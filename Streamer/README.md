# Streamer

The Go Live streamer that BadgeMaxxer opens in its own window from the **Streaming** menu. It logs the main account in, joins a voice channel and Go Live streams a small video there, so the stream time counts toward the Streaming badge. Someone else has to sit in the channel for it to count, for example the [Watcher](../Watcher) on an alt account.

Files, keep them in one folder:

- `Streamer.js` the streamer
- `streamer_login.py` shared account login and picker helper
- `package.json` the Node packages, with exact versions (`@dank074/discord-video-stream` 7.0.0 and `@lng2004/discord.js-selfbot-v13` 3.7.2)

Created while it runs (all git-ignored):

- `streamertoken2.json` the account token in plain text, only when the account list could not open and the streamer asked for it. The next time the list opens it becomes a saved account and the file is deleted
- `streamertoken_handoff.json` the token BadgeMaxxer hands over, read and deleted on start
- `accounts/<account ID>.json` the accounts added in the account list, `accounts/.last` the one used last time
- `streamer_stats.json` hours and sessions streamed
- `streamer_debug.log` every line the window shows plus the technical ones, without tokens. It rolls over to `.1` at 5 MB
- `node_modules/` and `package-lock.json`
- `assets/video.mp4` optional, you put it there: the stream then loops it with the BadgeMaxxer card on top

## Requirements

A 64-bit system (x86_64 or arm64), Node.js 22.18 or newer with `npm`, and a release build of `ffmpeg` with the `libx264` encoder, on `PATH` or set in `FFMPEG_PATH`. On Linux glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer), musl systems such as Alpine cannot run it. On Android only inside proot-distro Debian. On macOS the stream has no sound. BadgeMaxxer checks all of this, offers to install Node.js and ffmpeg and runs `npm install` in this folder on first use. Details: [Requirements](../docs/streaming.md#requirements).

## Starting it

From BadgeMaxxer, use **Streaming > Start streaming**. It passes its token, the mode and the voice channel, so the streamer asks nothing.

To run it yourself, from the `Streamer` folder:

```
node Streamer.js
```

It asks which account streams (`streamer_login.py` lists the saved accounts, BadgeMaxxer's included, and logs new ones in), then the mode and what that mode needs. Enter alone takes 10 hours on and a 30 minute break. With `--mode` it asks nothing and streams with the account used last time. `--accounts` opens **Manage Accounts** first, with Forget Account and Forget ALL accounts everywhere. Type `end` or press Ctrl+C to stop. When it stops, also after an error, the window waits for Enter before it closes. All options: [Run the streamer by hand](../docs/streaming.md#run-the-streamer-by-hand).

## What it streams

A 320x180 stream at 10 fps and about 120 kbps with a BadgeMaxxer card. The card text needs a bold font: DejaVu Sans Bold on Linux and Android, Arial Bold on Windows and macOS. Without one the stream still runs, but without the card, and the log says `promo stamp skipped`. If `assets/video.mp4` exists, that video plays with the card on top. Time counts only while someone watches, and after the counted hours of a round (10 by default) it takes a break. Settings such as the size, the frame rate, the bitrate and `autoJoin` (the voice channels Auto tries, see [Auto join](../docs/streaming.md#auto-join)) sit in the `CONFIG` block at the top of `Streamer.js`.

More: [Streaming and the Watcher](../docs/streaming.md), [Stream keeps restarting](../docs/troubleshooting.md#stream-keeps-restarting), [Hours do not count](../docs/troubleshooting.md#hours-do-not-count).

## Notes

- `streamertoken2.json` holds the token in plaintext (mode 0600 on Linux and macOS, locked to your user on Windows). `accounts/<account ID>.json` keeps each token protected like BadgeMaxxer's login (`lib/secret_store.py`). Never share or commit any of them.
- Badge progress usually syncs within 24 to 48 hours.
- Streaming with a user token violates Discord's Terms of Service, use a throwaway account. See the [disclaimer](../README.md#disclaimer) in the main README.
