---
name: draw-layout
description: Redraw or change the SVG pictures of the keyboard layouts (Glove80 layers, the combined typing picture, kanata on the MacBook, the Universal ikarenkov macOS layouts) made with keymap-drawer. Use after any change to glove80/layout.json, glove80/config/*.dtsi, kanata/kanata.kbd or macos-layout/*.keylayout, and when the user asks to change how the pictures look, add a view or a combined picture, or a label on a picture is wrong.
---

# Draw keyboard layouts

Pictures are generated, never edited by hand. Two scripts, both on top of
[keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`):

| Script | Input | Output |
|---|---|---|
| `glove80/scripts/draw_layout.py` | `glove80/layout.json` + per-key RGB from `glove80/config/custom-device-tree.dtsi` | `glove80/drawings/<Layer>.svg`, `views.json` |
| `glove80/scripts/draw_layout.py --combined` | same | `glove80/drawings/combined-typing.svg` |
| `kanata/scripts/draw_layout.py` | `kanata/kanata.kbd` + Glove80 colors | `kanata/drawings/<layer>.svg` |
| `macos-layout/scripts/draw_layout.py` | `.keylayout` files of the bundle + kanata colors | `macos-layout/drawings/<Language>.png` (English, Russian) |

```sh
cd glove80 && python3 scripts/draw_layout.py && python3 scripts/draw_layout.py --combined
cd .. && python3 kanata/scripts/draw_layout.py && python3 macos-layout/scripts/draw_layout.py
```

Every SVG gets a `.png` next to it (`write_png()`, `rsvg-convert -z 2 -b white`): ikmac's Raycast
command «Keyboard Layouts» shows the PNG, commit both.

The pictures are drawn from the working tree, so a draft `layout.json` lands in them too.
Commit drawings together with the change they show.

## How a picture is built

- **Labels.** `binding_label()` turns a binding into text: keycode tables (`KEYS`, `MOD_KEYS`),
  aliases from the `.dtsi` (`ALIASES`, labelled by the symbol they type in Igor's Universal
  macOS layout, not by the raw keycode), behaviors (`BEHAVIORS`), home row mods as tap + hold.
  `LS(x)` is drawn as the symbol it types on US (`SHIFTED`: `LS(COMMA)` → `<`), Option+arrows
  as `Word ←/→` (`WORD_JUMPS`; in the Universal keylayout Opt+arrow outputs the arrow, it is a
  word jump, not a symbol). A new alias without a label is drawn raw — add it to the table.
- **Colors.** `rgb_colors.py` reads the `underglow-layer` blocks: `layer-id` → 80 colors,
  macros resolved down to `0x…`, `&trans` falls to Base, black = off. A color becomes a CSS
  class `c-rrggbb` on the key (`type` in keymap-drawer lands on both rect and text).
  Fill is the color mixed with white (`fade`), border stronger; white keys get a grey border.
  kanata keys take the color of the Glove80 key with the same label (Cursor first, then Base).
- **Views.** `VIEWS` groups layers (typing / gaming / system). Gaming resolves `&trans` to the
  Base key (`RESOLVE_TRANS`), otherwise half the picture is ▽.

## Every picture explains itself

A picture that puts more than one thing on a key says what each place means, on the picture
itself, so it reads the same in a README and in Raycast:

- Corner legends are explained in the **title line**: the layer name keymap-drawer prints on top
  carries `▲ <what> · ◣ <what> · ◢ <what>` (`SLOT_MARK`). The marks and text colors are shared by
  the Glove80 combined picture and the macOS layouts (`COMBINED`, `LEGEND`), so ▲ ◣ ◢ always mean
  top, bottom left, bottom right.
- A new kind of legend gets its line in the title, not a paragraph somewhere in a README.
- The README that embeds a picture repeats the legend in one sentence under it.

## macOS layout pictures

`macos-layout/scripts/draw_layout.py` parses the `.keylayout` XML (control-character references
are stripped first: XML 1.0 rejects them) and resolves the modifier map, `baseMapSet` inheritance
and dead-key actions (`◌` + terminator). Middle — plain key, letters as capitals; ▲ Shift (left out
when it is just the capital); ◣ Option; ◢ Shift+Option. Keys are colored by their US cap through
the kanata script (`colored`, `glove80_colors`), corners placed by the Glove80 `move_corners`.
Only the PNGs are committed: the READMEs show them, the SVGs are ignored.

## Combined picture

One row per layer on every key, each layer its own text color (`COMBINED`):

| Where | What |
|---|---|
| top middle, full key width | Cursor — the long words |
| middle | Base: the modifier on home row mods, the letter dimmed grey, other keys as is |
| bottom left / bottom right | Symbol / Number |

- The same action on two layers is drawn once (Number repeats Cursor's PgUp/PgDn).
- Long names get short ones (`SHORT`).
- 1–2 character legends are 17px bold, words 11px — the size is chosen in `move_corners()`.
- More than 3 extra layers do not fit: Function and Lower stay on their own pictures.

## Gotchas (each cost a round of fixes)

- **keymap-drawer's CSS overrides SVG attributes.** `text.left { text-anchor: start }` beats a
  `text-anchor="…"` attribute. Position and size of corner legends are set with an inline
  `style=""` in `move_corners()` — the only thing that wins over its stylesheet.
- **Count characters after `html.unescape`.** The SVG stores `" ' < > &` as entities, so
  `&quot;` looks like a 6-letter word and gets the small font.
- **Different legend slots have different baselines**; set `dominant-baseline: middle` inline
  so both bottom corners sit at the same height.
- Glove80 physical order matches `glove80_positions.POSITION_NAMES` (checked by drawing the
  position names once). The MacBook layout is our own ANSI `info.json` in the kanata script.
- Check a change by rendering to PNG and looking at it:
  `rsvg-convert -w 1800 -b white glove80/drawings/combined-typing.svg -o /tmp/x.png`.
