# ikarenkov-keyboard

My keyboard setup for macOS. A [MoErgo Glove80](https://www.moergo.com/) split keyboard and the MacBook built-in keyboard behave the same way: the same home row mods, the same Cursor layer, and the same symbols in English and Russian.

![Glove80 typing layers](glove80/drawings/combined-typing.png)

Each key shows four layers, explained in the title line: Base in the middle, ▲ Cursor on top, ◣ Symbol bottom left, ◢ Number bottom right. Key colors are the per-key RGB the keyboard lights up with.

| Folder | What | Based on |
|---|---|---|
| [`glove80/`](glove80/README.md) | Glove80 layout (ZMK) for the MoErgo Layout Editor: `layout.json` plus custom device-tree code, scripts to edit and draw it | [sunaku/glove80-keymaps](https://github.com/sunaku/glove80-keymaps) "Glorious Engrammer", Glove80 factory macOS layout |
| [`kanata/`](kanata/README.md) | [kanata](https://github.com/jtroo/kanata) config for the MacBook built-in keyboard: home row mods and the Cursor layer from Glove80 | — |
| [`macos-layout/`](macos-layout/README.md) | "Universal ikarenkov" macOS input source (English, Russian, Ukrainian): symbol keys type the same characters in English and Russian | [tonsky/Universal-Layout](https://github.com/tonsky/Universal-Layout) 1.8 |

Layer pictures are drawn with [keymap-drawer](https://github.com/caksoylar/keymap-drawer).

# Setting up a new Mac

1. **Keyboard layout.** Install "Universal ikarenkov": [`macos-layout/README.md`](macos-layout/README.md#install). One command: `swift macos-layout/setup.swift`; run it again whenever ABC comes back. Both keyboards rely on it: the Glove80 symbol keys send Option combinations that only this layout turns into the right characters.
2. **Glove80.** Nothing to do, the layout lives in the keyboard firmware.
3. **Built-in keyboard.** Install kanata: [`kanata/README.md`](kanata/README.md#install-on-a-new-mac). It needs admin rights and a system driver extension.

# License

My own work in this repository is under the [MIT license](LICENSE). Third-party parts keep their licenses:

- `macos-layout/Universal ikarenkov.bundle` is a modified copy of Universal Layout by Nikita Prokopov, MIT: [`macos-layout/LICENSE`](macos-layout/LICENSE).
- The `UPSTREAM` section of `glove80/config/custom-defined-behaviors.dtsi`, and its copy inside `glove80/layout.json`, is adapted from Glorious Engrammer by Suraj N. Kurapati, ISC: [`glove80/LICENSE-sunaku`](glove80/LICENSE-sunaku).
