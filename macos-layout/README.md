# Universal ikarenkov — macOS keyboard layout

A modified copy of [Universal Layout](https://github.com/tonsky/Universal-Layout) 1.8 by Nikita Prokopov. Universal Layout is a set of English, Russian and Ukrainian layouts where Option gives Latin symbols in every language, so punctuation does not depend on the active input source.

This copy changes the English and Russian layouts so that the symbol keys of my Glove80 (`../glove80/config/custom-device-tree.dtsi`) type the same characters in both languages. For example, the Glove80 `&` key sends the ISO `§` key, `|` sends Option+`/`, `\` sends Shift+Option+`/`, `` ` `` sends Option+`\`. Ukrainian is unchanged.

# Install

One command, no admin rights:

```sh
swift macos-layout/setup.swift            # add --dry-run to only see the plan
```

The same command installs, updates and cleans up, so there is nothing else to remember. It copies `Universal ikarenkov.bundle` to `~/Library/Keyboard Layouts` when it is missing or differs from the repository (after you edit the layout), moves old copies with the same identifier (the original `Universal.bundle`, an earlier renamed copy) to the Trash, registers the bundle so it works without logging out, enables "English - Universal" and "Russian - Universal", and removes every other keyboard layout, ABC included. Input methods (Japanese, dictation and the like) are left alone. When the installed layouts changed, macOS loads the new key maps only after you log out and back in; the script reminds you.

**ABC came back?** Run the same command. macOS keeps one built-in Latin layout (usually ABC) and will not remove it from System Settings while it is the only Apple one, so ABC tends to return after a reboot or an update. The script works around it the way the [Universal Layout README](https://github.com/tonsky/Universal-Layout) suggests: it enables Vietnamese Simple Telex, removes ABC, then removes Simple Telex. On a clean setup it changes nothing.

Optional, for one-key switching: System Settings → Keyboard → "Press 🌐 key to" → Change Input Source. The Glove80 language key sends Globe too.

By hand instead of the script: copy the bundle, log out and back in, then System Settings → Keyboard → Text Input → Input Sources → Edit → `+`.

The bundle keeps the upstream identifier `me.tonsky.keyboardlayout.universal`: do not install it next to the original Universal Layout.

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
