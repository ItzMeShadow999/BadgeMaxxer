# HypeSquad

A terminal picker that joins or leaves a HypeSquad house on your account. BadgeMaxxer starts it from the **HypeSquad Picker** menu entry.

Files, keep them in one folder:

- `HypeSquad_Picker.py` the picker
- `icons/` the animated house icons (`bravery_spin.gif`, `brilliance_spin.gif`, `balance_spin.gif`) and the `Leave.png` and `Exit.png` icons

## Using it

From BadgeMaxxer, pick **HypeSquad Picker** in the main menu.

To run it yourself, start it from the BadgeMaxxer folder with the Python that runs BadgeMaxxer. On Linux that is the installer's virtual environment:

```
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/HypeSquad/HypeSquad_Picker.py
```

On Windows: `python HypeSquad\HypeSquad_Picker.py`.

The menu has five entries, move with the arrow keys and press Enter:

| Entry | What it does |
|---|---|
| Bravery | Joins house 1 |
| Brilliance | Joins house 2 |
| Balance | Joins house 3 |
| Leave house | Leaves HypeSquad |
| Exit | Closes the picker |

The result of each action is printed under the banner.

## Token

If `session.json` sits next to `BadgeMaxxer.py`, the picker reads the saved token from it (decrypted through `lib/secret_store.py`), checks it and uses that account. Otherwise, or if the saved token is rejected, it asks for a token, shown as `*` while you type. The folder `lib/` must sit next to `HypeSquad/` for the saved token to be read.

It sends `POST` or `DELETE` to `discord.com/api/v9/hypesquad/online`. A rate limit is waited out (up to 30 seconds, 3 tries). Errors are shown as `401` (token rejected), `403` (blocked by a Cloudflare challenge or an account restriction), a network error, or the HTTP status.

## Requirements

- Python 3.9 or newer
- `pillow` for the icons. The picker installs it on its first start when the `icons/` folder is there. Without it the picker runs without icons
- `truststore` on Python 3.10 or newer, installed the same way, so certificates are checked through the system

The icons need a terminal with 24-bit color. They are switched on automatically where it is detected. Set `BADGEMAXXER_ICONS=1` to force them on or `BADGEMAXXER_ICONS=0` to turn them off.

## Notes

- Changing HypeSquad with a user token violates Discord's Terms of Service. Use a throwaway account. See the disclaimer in the main README.
- Never share or commit `session.json`.
