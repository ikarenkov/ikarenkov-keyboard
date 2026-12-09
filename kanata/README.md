# kanata — Glove80 layout on the MacBook built-in keyboard

[kanata](https://github.com/jtroo/kanata) repeats the Glove80 home row mods and Cursor layer (`../glove80`) on the built-in keyboard ("Apple Internal Keyboard / Trackpad"). kanata does not touch the Glove80.

Symbols come from the "Universal ikarenkov" macOS layout: [`../macos-layout`](../macos-layout/README.md).

- `kanata.kbd` — the config, the symlink `~/.config/kanata/kanata.kbd` points to it.
- `launchd/` — autostart: the driver daemon and kanata itself. The config path in `local.kanata.plist` is written with `/Users/ikarenkov`: fix it on a Mac with another user name.
- `scripts/` — step-by-step install.

# Layout

![kanata base layer](drawings/base.png)

![kanata Cursor layer](drawings/cursor.png)

The small legend under a home row key is the modifier it gives when held.

## Home row mods

A S D F / J K L ; — Ctrl Opt Cmd Shift / Shift Cmd Opt Ctrl, with the same timings and misfire protection as on the Glove80. Details are in the header of `kanata.kbd`.

## Shift

- Both Shifts: tap — sticky Shift for 1 second until the next key, hold — regular Shift.
- Right Cmd is Backspace, under the thumb, as on the Glove80. Cmd on the right is K (HRM).
- fn + right Cmd and fn + Delete are Forward Delete: they delete the character to the right of the cursor.

## Caps Lock

Caps Lock is Esc, both in the base layer and in Cursor. Caps Lock itself is fn+Caps.

## Cursor layer

Active while left Cmd is held. Right Cmd and Delete delete to the right (Forward Delete), with S (Opt) — the word to the right. Left Cmd + Space stays Cmd+Space, left Cmd + Tab is the app switcher: Cmd stays held until left Cmd is released.

Selecting a line or a word and extending the selection is the right inner column (6, Y, H, N), as on the Glove80. With Shift they select to the left.

| Row | Keys |
|---|---|
| Numbers | 1 Home, 2 PgDn, 3 PgUp, 4 End, 5 clipboard history (Cmd+Shift+V), 6 extend line |
| Top | Tab Cmd+Tab, Q W E R ← ↓ ↑ →, T cut, Y select line, U Home, I PgUp, O PgDn, P End |
| Home | Caps Esc, A S D F Ctrl Opt Cmd Shift, G copy, H select word, J K L ; ← ↑ ↓ →, `'` sticky Shift |
| Bottom | Z X C V — Cmd+Z, Cmd+X, Cmd+C, Cmd+V (as with Cmd held: Cursor is held by left Cmd), B paste, N extend word, M back, `,` undo, `.` redo, `/` forward |

# Install on a new Mac

1. `zsh kanata/scripts/0-install-kanata.sh` — kanata 1.13-prerelease from GitHub into `/usr/local/bin` (Homebrew still has 1.12, which does not work with the 8.x driver) and the config symlink.
2. `sudo zsh kanata/scripts/1-install-driver.sh` — the Karabiner-DriverKit-VirtualHIDDevice 8.5.0 driver and its daemon. kanata 1.12 and driver 6.x use the old protocol and are incompatible with 8.x: update them only together. Allow the driver: System Settings → General → Login Items & Extensions → Driver Extensions.
3. Trial run: `sudo kanata -c ~/.config/kanata/kanata.kbd`. The terminal needs two permissions in Privacy & Security: **Input Monitoring** and **Device Control and Data Access** (Accessibility in older macOS). Exit with Ctrl+C or the physical `lctl+spc+esc`. Close the Keyboard Setup Assistant window about the pqrs device with Quit.
4. `sudo zsh kanata/scripts/3-enable-autostart.sh` — kanata in launchd. Grant the same two permissions to `/usr/local/bin/kanata` (Cmd+Shift+G in the file picker). After replacing the binary macOS may keep the old entry: remove it and add it again.

# Daily use

- Check the config: `kanata --check -c kanata/kanata.kbd`.
- Restart after an edit: `sudo launchctl kickstart -k system/local.kanata`.
- Turn off: `sudo launchctl bootout system/local.kanata`.
- Log: `/Library/Logs/Kanata/kanata.log`.
- Pause (all keys regular, layer `off`): `ikmac kbd pause`, resume — `ikmac kbd resume`, toggle — `ikmac kbd toggle`; also `ikmac kbd status` (checks) and `ikmac kbd reload` (re-read the config). `ikmac` is my separate macOS toolkit, not part of this repository. It talks to kanata over TCP without sudo, so kanata must run with `--port 127.0.0.1:5829`: `launchd/local.kanata.plist` already has it, add it for a manual run. From Raycast — "Mac Modes" → "Keyboard (kanata)" and "Toggle Keyboard Remap".

# Karabiner-Elements

Do not install it: it grabs the keyboard and replaces the driver with its own version on install. If it got installed, remove it without the driver: `sudo bash "/Library/Application Support/org.pqrs/Karabiner-Elements/uninstall_core.sh"`. Its regular uninstaller (in the app menu) also removes the shared driver; after it, run step 2 again.

# Layout pictures

`python3 kanata/scripts/draw_layout.py` draws the layers from `kanata.kbd` into `kanata/drawings/<layer>.svg` with [keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`). Colors come from the Glove80: a MacBook key is painted the same as the key with the same label lights up on the Glove80 (Cursor and Base layers). Each SVG gets a PNG next to it (the ikmac Raycast command "Keyboard Layouts" shows it). Redraw after editing `kanata.kbd` or the Glove80 colors.
