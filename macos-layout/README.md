# Universal ikarenkov — macOS keyboard layout

A modified copy of [Universal Layout](https://github.com/tonsky/Universal-Layout) 1.8 by Nikita Prokopov. Universal Layout is a set of English, Russian and Ukrainian layouts where Option gives Latin symbols in every language, so punctuation does not depend on the active input source.

This copy changes the English and Russian layouts so that the symbol keys of my Glove80 (`../glove80/config/custom-device-tree.dtsi`) type the same characters in both languages. For example, the Glove80 `&` key sends the ISO `§` key, `|` sends Option+`/`, `\` sends Shift+Option+`/`, `` ` `` sends Option+`\`. Ukrainian is unchanged.

# Install

1. Copy the bundle: `cp -R "macos-layout/Universal ikarenkov.bundle" ~/Library/Keyboard\ Layouts/`. No admin rights needed.
2. Log out and back in.
3. System Settings → Keyboard → Text Input → Input Sources → Edit → `+`: add "English - Universal" (under English) and "Russian - Universal" (under Russian).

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
