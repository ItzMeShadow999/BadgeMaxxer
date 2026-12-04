# HypeSquad

A terminal picker that joins or leaves a HypeSquad house on your account. BadgeMaxxer starts it from the **HypeSquad Picker** menu entry.

Files, keep them in one folder:

- `HypeSquad_Picker.py` the picker
- `icons/` the animated house icons (`bravery_spin.gif`, `brilliance_spin.gif`, `balance_spin.gif`) and the `Leave.png` and `Exit.png` icons

## Using it

From BadgeMaxxer, pick **HypeSquad Picker** in the main menu. Move with the arrow keys and press Enter: **Bravery**, **Brilliance** or **Balance** joins that house, **Leave house** leaves HypeSquad, **Exit** closes the picker. The result of each action is printed under the banner.

To run it yourself, start it with the Python that runs BadgeMaxxer. On Linux, macOS and Android:

```
~/BadgeMaxxer/.venv/bin/python ~/BadgeMaxxer/HypeSquad/HypeSquad_Picker.py
```

On Windows, from the BadgeMaxxer folder: `py -3 HypeSquad\HypeSquad_Picker.py` (or `python` instead of `py -3`).

It uses the token saved in `session.json` next to `BadgeMaxxer.py`, read through `lib/secret_store.py`, so `lib/` must sit next to `HypeSquad/`. Without a saved token, or when Discord rejects it, it asks for one and hides it while you type.

## Icons

The icons need `pillow` and a terminal with 24-bit color. The picker installs `pillow`, and `truststore` on Python 3.10 or newer, on its first start (no `pillow` in Termux). Without `pillow` it runs without icons. Set `BADGEMAXXER_ICONS=1` to force the icons on or `BADGEMAXXER_ICONS=0` to turn them off.

Step by step: [Windows](../docs/windows.md#hypesquad), [Linux](../docs/linux.md#hypesquad), [macOS](../docs/macos.md#hypesquad), [Android](../docs/android.md#hypesquad)

## Notes

- It sends `POST` or `DELETE` to `discord.com/api/v9/hypesquad/online`. A rate limit is waited out (up to 30 seconds, 3 tries). Errors show as `401` (token rejected), `403` (blocked by a Cloudflare challenge or an account restriction), a network error, or the HTTP status.
- Changing HypeSquad with a user token violates Discord's Terms of Service. Use a throwaway account. See the [disclaimer](../README.md#disclaimer) in the main README.
- Never share or commit `session.json`.
