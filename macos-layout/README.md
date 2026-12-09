# Universal ikarenkov — macOS keyboard layout

A modified copy of [Universal Layout](https://github.com/tonsky/Universal-Layout) 1.8 by Nikita Prokopov. Universal Layout is a set of English, Russian and Ukrainian layouts where Option gives Latin symbols in every language, so punctuation does not depend on the active input source.

This copy changes the English and Russian layouts so that the symbol keys of my Glove80 (`../glove80/config/custom-device-tree.dtsi`) type the same characters in both languages. For example, the Glove80 `&` key sends the ISO `§` key, `|` sends Option+`/`, `\` sends Shift+Option+`/`, `` ` `` sends Option+`\`. Ukrainian is unchanged.

![English - Universal](drawings/English.png)

![Russian - Universal](drawings/Russian.png)

The title line explains the corners: the middle is the plain key, ▲ top — with Shift, ◣ bottom left — with Option, ◢ bottom right — with Shift+Option. `◌` marks a dead key: it puts the accent on the next letter. Keys are painted in the colors they light up with on the Glove80.

# Install

One command, no admin rights:

```sh
swift macos-layout/setup.swift            # add --dry-run to only see the plan
```

The same command installs, updates and cleans up, so there is nothing else to remember. It copies `Universal ikarenkov.bundle` to `~/Library/Keyboard Layouts` when it is missing or differs from the repository (after you edit the layout), moves old copies with the same identifier (the original `Universal.bundle`, an earlier renamed copy) to the Trash, registers the bundle so it works without logging out, enables "English - Universal" and "Russian - Universal", sets the language switching keys (below) and removes every other keyboard layout, ABC included. Input methods (Japanese, dictation and the like) are left alone. When the installed layouts changed, macOS loads the new key maps only after you log out and back in; the script reminds you.

**ABC came back?** Run the same command. macOS keeps one built-in Latin layout (usually ABC) and will not remove it from System Settings while it is the only Apple one, so ABC tends to return after a reboot or an update. The script works around it the way the [Universal Layout README](https://github.com/tonsky/Universal-Layout) suggests: it enables Vietnamese Simple Telex, removes ABC, then removes Simple Telex. On a clean setup it changes nothing.

**Switching the language.** The script also sets the keys that switch it:

- **F19** — "Select the previous input source" (System Settings → Keyboard → Keyboard Shortcuts → Input Sources). The Glove80 language key sends F19. Cmd+Space stays free for Raycast or Spotlight, Ctrl+Space for completion in IDEs.
- **fn/Globe** on the built-in keyboard — "Press 🌐 key to" → Change Input Source. macOS applies it after you log out and back in.

Not Globe on the Glove80: a tap of the Globe key from a third-party keyboard does not change the input source on macOS, only Globe+key chords work ([zmk#947](https://github.com/zmkfirmware/zmk/issues/947#issuecomment-1777975419)). The Glove80 Emoji key gives Globe when held with another key.

By hand instead of the script: copy the bundle, log out and back in, then System Settings → Keyboard → Text Input → Input Sources → Edit → `+`.

The bundle keeps the upstream identifier `me.tonsky.keyboardlayout.universal`: do not install it next to the original Universal Layout.

# Pictures

`python3 macos-layout/scripts/draw_layout.py` draws the layouts from the `.keylayout` files into `macos-layout/drawings/<Language>.png` with [keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`), in the style of the Glove80 combined picture. Redraw after editing a layout.

# Changes against Universal Layout 1.8

Keys are named by their position on a US ANSI keyboard. On ISO keyboards macOS swaps `§` and `` ` ``.

## English

| Modifiers | Key | 1.8 | This copy |
|---|---|---|---|
| — | `§` | `` ` `` | `&` |
| — | `` ` `` | `'` | `&` |
| — | `[` | `[` | `{` |
| — | `]` | `]` | `}` |
| — | `'` | `^` | `\|` |
| — | `/` | `&` | `/` |
| Shift | `§` | `~` | `^` |
| Shift | `` ` `` | `~` | `^` |
| Shift | `[` | `{` | `[` |
| Shift | `]` | `}` | `]` |
| Shift | `'` | `\|` | `^` |
| Shift | `;` | `\` | `$` |
| Shift | `\` | `/` | `'` |
| Shift | `/` | `` ` `` | `\` |
| Option | `§` | `` ` `` | `~` |
| Option | `` ` `` | `` ` `` | `~` |
| Option | `B` | `ß` | `\` |
| Option | `6` | `↑` | `^` |
| Option | `7` | — | `&` |
| Option | `\` | — | `` ` `` |
| Option | `/` | `…` | `\|` |
| Option | `N` | — | `n` |
| Shift+Option | `'` | — | `\|` |
| Shift+Option | `/` | — | `\` |

## Russian

| Modifiers | Key | 1.8 | This copy |
|---|---|---|---|
| — and Shift+Caps Lock | `§` | `ё` | `&` |
| — and Shift+Caps Lock | `` ` `` | `'` | `&` |
| Shift and Caps Lock | `§` | `Ё` | `^` |
| Shift and Caps Lock | `` ` `` | `~` | `^` |
| Shift | `\` | `/` | `'` |
| Option | `§` | `` ` `` | `~` |
| Option | `` ` `` | `` ` `` | `~` |
| Option | `B` | `і` | `\` |
| Option | `6` | `↑` | `^` |
| Option | `7` | — | `&` |
| Option | `\` | `ї` | `` ` `` |
| Option | `/` | `…` | `\|` |
| Option | `N` | — | `n` |
| Shift+Option | `'` | — | `\|` |
| Shift+Option | `/` | `⁄` | `\` |

The Russian layout has no `ё` anymore.

## Known quirks

- Russian Option+`S` types a capital `И`. This comes from release 1.8; upstream fixed it later in [c2af13a](https://github.com/tonsky/Universal-Layout/commit/c2af13a2).
- Option+`N` types a plain `n` in both layouts.

# License

MIT, Copyright © 2018 Nikita Prokopov: [`LICENSE`](LICENSE). My changes are under the same license.
