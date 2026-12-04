# Streamer

The Go Live streamer that BadgeMaxxer opens in its own window from the **Streaming** menu. It logs the main account in, joins a voice channel and Go Live streams a small video there, so the stream time counts toward the Streaming badge. Someone else has to sit in the channel for it to count, for example the [Watcher](../Watcher) on an alt account.

Files, keep them in one folder:

- `Streamer.js` the streamer
- `package.json` the Node packages, with exact versions

Created while it runs (all git-ignored except `assets/`):

- `streamertoken2.json` the account token, only if you start `Streamer.js` yourself
- `streamertoken_handoff.json` the token BadgeMaxxer hands over, read and deleted on start
- `streamer_stats.json` hours and sessions streamed
- `streamer_debug.log` every line the window shows plus the technical ones, without tokens. It rolls over to `.1` at 5 MB
- `node_modules/` and `package-lock.json`
- `assets/video.mp4` optional, you put it there (see below)

## Requirements

- Node.js 22.18 or newer with `npm`
- A release build of `ffmpeg` on `PATH` (or set `FFMPEG_PATH`) that has the `libx264` encoder. Development builds with a version like `N-129150` break the stream. For sound it also needs `libzmq` (the `azmq` filter) and `libopus`, without them the stream runs without sound
- For the BadgeMaxxer card on the stream: the `drawtext` filter and a bold font (DejaVu Sans Bold, or Arial Bold on Windows and macOS). Debian and Ubuntu: `apt install fonts-dejavu-core`
- On x86_64 Linux: glibc 2.38 or newer (Debian 13, Ubuntu 24.04, Fedora 39 or newer)

The two npm packages are `@dank074/discord-video-stream` 7.0.0 and `@lng2004/discord.js-selfbot-v13` 3.7.2. BadgeMaxxer offers to install Node.js and ffmpeg if they are missing and runs `npm install` in this folder on first use. To do it yourself:

```
cd Streamer
npm install
```

## Starting it

From BadgeMaxxer, use **Streaming > Start streaming**. It passes its token, the mode and the voice channel for you, so the streamer asks nothing.

To run it yourself, from the `Streamer` folder:

```
node Streamer.js
```

It asks for the token if none is saved (shown as `*`, Ctrl+V pastes), the mode, and the duration. Enter alone takes 10 hours on and a 30 minute break. Press Ctrl+C to stop. On an error the window waits for Enter before it closes.

## Options

With `--mode` the streamer asks nothing. A missing or wrong value stops it with a message.

| Option | Meaning |
|---|---|
| `--mode N` | 1 = stream for a set time, 2 = 1 hour on and 15 min break, 3 = 2 hours on and 15 min break, 4 = 10 hours on and 30 min break, 5 = your own rhythm |
| `--minutes N` | Mode 1: minutes to stream, 0 = until you stop it (the default) |
| `--break M` | Mode 1: break in minutes after 10 counted hours (default 60). Mode 5: break after each round. 15 or more |
| `--hours H` | Mode 5: hours per round, 0.25 to 10 |
| `--channel ID` | A voice channel id or link, or `auto` |
| `--expect ID` | Numeric id of the account BadgeMaxxer uses. A token that belongs to another account is dropped and asked for again |
| `--reset` | Forget the saved token before starting |
| `--debug` | Also show the technical lines in the window. They always go to `streamer_debug.log` |

## What it streams

A 320x180 stream at 10 fps and about 120 kbps. It shows a BadgeMaxxer card. If `assets/video.mp4` exists, that video plays with the card on top. Time counts only while someone watches, and after the counted hours of a round (10 by default) it takes a break. If the stream keeps restarting or stops with "the stream failed within a minute 5 times in a row", check the `[ffmpeg]` lines and run `ffmpeg -version`.

Settings such as the size, the frame rate, the bitrate and `autoJoin` sit in the `CONFIG` block at the top of `Streamer.js`.

## Notes

- `streamertoken2.json` holds the token in plaintext (mode 0600 on Linux, locked to your user on Windows). Never share or commit it.
- Badge progress usually syncs within 24 to 48 hours.
- Streaming with a user token violates Discord's Terms of Service, use a throwaway account. See the disclaimer in the main README.
