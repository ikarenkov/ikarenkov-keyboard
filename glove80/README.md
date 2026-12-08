# MoErgo Glove80 — my configuration

Configuration of the [Glove80](https://www.moergo.com/), a wireless split contoured keyboard running ZMK. Most of the layout is edited in the MoErgo web Layout Editor. This folder keeps the layout itself as `layout.json` and the **custom code** (Custom Device-Tree and Custom Defined Behaviors) that is easier to edit by hand.

Symbol keys rely on the "Universal ikarenkov" macOS layout from [`../macos-layout`](../macos-layout/README.md): install it on every Mac the keyboard is used with.

## My setup

- **Layout (Layout Editor):** https://my.moergo.com/glove80/#/layout/user/297b5632-5581-4d83-a77c-d7ca4877bdc4
- **Based on:** [sunaku/glove80-keymaps](https://github.com/sunaku/glove80-keymaps) (site mirror: [sunaku.github.io/moergo-glove80-keyboard.html](https://sunaku.github.io/moergo-glove80-keyboard.html)), the "Glorious Engrammer" keymap: Miryoku-style layers, home row mods, a magic/adjust layer. The layout started from the Glove80 factory layout for macOS.
- **Firmware:** a custom build from [moergo-sc/zmk#36](https://github.com/moergo-sc/zmk/pull/36) with **per-key RGB** to show the active layer. It is picked right in the editor settings (firmware from that PR). The current v25 release is not installed yet.
- **Browser for the editor:** Safari.

## Files

| File | Layout Editor field | Purpose |
|------|---------------------|---------|
| [`config/custom-defined-behaviors.dtsi`](config/custom-defined-behaviors.dtsi) | **Custom Defined Behaviors** | Custom ZMK behaviors (mod-morph, tap-dance, macros). Injected inside the root nodes. |
| [`config/custom-device-tree.dtsi`](config/custom-device-tree.dtsi) | **Custom Device-Tree** | Overrides of existing nodes (`&mt`, `&caps_word` and so on) and symbol aliases for the Universal layout. Injected at the top level. |

## Workflow: JSON import instead of copy-paste

The Layout Editor exports and imports the whole layout as JSON: `custom_devicetree` and `custom_defined_behaviors` as strings, the key layout (`layers`) and other metadata.

`layout.json` is the **source of truth for the layout** and the only layout file. Edits go straight into it, and git plays the role of "draft vs confirmed": the working tree is an edit not checked yet, `HEAD` is the state confirmed in the browser. Rollback is `git checkout layout.json`. Detailed rules are in [CLAUDE.md](../CLAUDE.md) and the `.claude/skills/update-layout/` skill; agents use them automatically when asked to change a key binding.

[`scripts/build_import_json.py`](scripts/build_import_json.py) puts the current content of both `.dtsi` files into the layout, so the two text fields never have to be copied into the editor by hand. It reads the whole input before opening the output, so it can write over the source:

```sh
python3 scripts/build_import_json.py layout.json layout.json
python3 scripts/diff_layout.py    # what changed against the last commit
```

**Important:** the script only touches `custom_devicetree` and `custom_defined_behaviors` and copies `layers` from the input as is. Key bindings are changed by [`edit_layer_binding.py`](scripts/edit_layer_binding.py).

## Custom code cheat sheet

### Custom Defined Behaviors

Definitions go inside a `behaviors { }` block. A mod-morph example:

```dts
behaviors {
    gresc: grave_escape {
        compatible = "zmk,behavior-mod-morph";
        #binding-cells = <0>;
        bindings = <&kp ESC>, <&kp GRAVE>;
        mods = <(MOD_LGUI|MOD_LSFT|MOD_RGUI|MOD_RSFT)>;
    };
};
```

To bind it to a key, pick **"Custom pseudo-behavior"** in the key editor and enter `&gresc`.

**Generated symbols** (use them instead of hardcoded values, they survive renaming layers and positions):
- Layers: `LAYER_<LayerName>` (for example `LAYER_Lower`)
- Key positions: `POS_LH_<..>` / `POS_RH_<..>` (for example `POS_LH_T1`)

### Custom Device-Tree

Injected at the top level. Its main purpose is overriding parameters of existing nodes through `&label`:

```dts
&mt {
    tapping-term-ms = <400>;
};

&caps_word {
    continue-list = <UNDERSCORE MINUS>;
};
```

> Defining new behaviors here is **not recommended**: Custom Defined Behaviors is meant for that.

### RGB (from PR #36)

New bindings available with the custom firmware:

| Binding | Purpose |
|---------|---------|
| `&ug COLOR` | set the underglow color directly |
| `&ug_nl COLOR_OFF COLOR_ON` | NumLock indicator |
| `&ug_cl COLOR_OFF COLOR_ON` | CapsLock indicator |
| `&ug_sl COLOR_OFF COLOR_ON` | ScrollLock indicator |
| `&trans` | takes the color of the next visible RGB layer in the stack |

Indicators on a split keyboard need `CONFIG_ZMK_SPLIT_PERIPHERAL_HID_INDICATORS`. For the battery, `ZMK_RGB_UNDERGLOW_AUTO_OFF_IDLE` is useful: it turns the lights off after an idle timeout.

## Useful links

- [MoErgo Docs — Custom Defined Behaviors](https://docs.moergo.com/layout-editor-guide/advanced-usage-custom-defined-behaviors/)
- [MoErgo Docs — Custom Device-Tree](https://docs.moergo.com/layout-editor-guide/advanced-usage-custom-device-tree/)
- [Official glove80-zmk-config](https://github.com/moergo-sc/glove80-zmk-config)
- [ZMK documentation](https://zmk.dev/docs)

## Layout pictures

`python3 scripts/draw_layout.py` (run from `glove80/`) draws the layers from `layout.json` into `drawings/<layer>.svg` with [keymap-drawer](https://github.com/caksoylar/keymap-drawer) (`uv tool install keymap-drawer`). Layers are grouped into views (`VIEWS` in the script, a copy in `drawings/views.json`): `typing` — Base, Cursor, Symbol, Number, Lower, Function; `gaming` — Gaming, where transparent keys show the Base keys; `system` — Magic. Keys are painted in the colors they light up with on the keyboard: `scripts/rgb_colors.py` reads per-key RGB from `config/custom-device-tree.dtsi`. `--combined` draws the summary picture `drawings/combined-typing.svg` with every layer in its own row and label color: Cursor on top, Base in the middle (home row mods show the modifier, letters are pale), Symbol bottom left, Number bottom right. Key labels live in the script dictionaries; a new alias from a `.dtsi` without a label is drawn as is.

## License

My work is under the [MIT license](../LICENSE). The `UPSTREAM` section of `config/custom-defined-behaviors.dtsi` (and its copy in `layout.json`) is adapted from sunaku's Glorious Engrammer under the ISC license: [`LICENSE-sunaku`](LICENSE-sunaku).
