#!/usr/bin/env python3
"""
Draw the Glove80 layout as SVG pictures with keymap-drawer.

Reads layout.json, turns every binding into a short human label, and renders
one SVG per layer into drawings/, plus drawings/views.json with the views
(typing, gaming, system) — named groups of layers.

Usage:
    python3 scripts/draw_layout.py              # every layer listed in VIEWS
    python3 scripts/draw_layout.py Cursor       # one layer
    python3 scripts/draw_layout.py --combined   # COMBINED: several layers on one picture

Needs the `keymap` CLI: `uv tool install keymap-drawer`.
"""

import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glove80_positions import format_binding  # noqa: E402
from rgb_colors import css_class, layer_colors, svg_style  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent
LAYOUT = REPO_ROOT / "layout.json"
OUT_DIR = REPO_ROOT / "drawings"

# One SVG per layer, plus drawings/views.json that groups the layers into
# views, so typing and gaming are looked at separately, not as one mess.
# View name -> layers. Gaming is an overlay on top of Base: its &trans keys are
# drawn as the Base key they fall through to, otherwise half the picture is ▽.
VIEWS = {
    "typing": ["Base", "Cursor", "Symbol", "Number", "Lower", "Function"],
    "gaming": ["Gaming"],
    "system": ["Magic"],
}
RESOLVE_TRANS = {"Gaming": "Base"}

FINGER_MODS = {"PINKY": "⌃", "RINGY": "⌥", "MIDDY": "⌘", "INDEX": "⇧"}
MODS = {"LS": "⇧", "LG": "⌘", "LA": "⌥", "LC": "⌃", "_C": "⌘", "_W": "⌥"}
MOD_KEYS = {
    "LSHFT": "⇧", "LSHIFT": "⇧", "RSHFT": "⇧", "LCTRL": "⌃", "RCTRL": "⌃",
    "LALT": "⌥", "RALT": "⌥", "LGUI": "⌘", "RGUI": "⌘",
}
KEYS = {
    "SPACE": "Space", "RET": "⏎", "BSPC": "⌫", "DEL": "⌦", "TAB": "⇥", "ESC": "Esc",
    "CAPS": "⇪", "INS": "Ins", "HOME": "Home", "END": "End", "PG_UP": "PgUp",
    "PG_DN": "PgDn", "LEFT": "←", "RIGHT": "→", "UP": "↑", "DOWN": "↓",
    "COMMA": ",", "DOT": ".", "FSLH": "/", "BSLH": "\\", "SEMI": ";", "SQT": "'",
    "GRAVE": "`", "MINUS": "-", "EQUAL": "=", "LBKT": "[", "RBKT": "]",
    "C_VOL_UP": "Vol+", "C_VOL_DN": "Vol−", "C_MUTE": "Mute", "C_NEXT": "⏭",
    "C_PREV": "⏮", "C_PP": "⏯", "C_PLAY": "▶", "C_STOP": "⏹", "C_EJECT": "⏏",
    "C_BRI_UP": "Bri+", "C_BRI_DN": "Bri−", "C_BRI_MAX": "Bri max",
    "C_BRI_MIN": "Bri min", "C_BRI_AUTO": "Bri auto", "C_MEDIA_HOME": "Media",
    "C_VOICE_COMMAND": "Voice", "K_APP": "Menu", "K_CALC": "Calc", "K_WWW": "WWW",
    "PRINTSCREEN": "PrtSc", "SCROLLLOCK": "ScrLk", "PAUSE_BREAK": "Pause",
    "KP_NUM": "NumLk", "KP_ENTER": "⏎", "KP_DOT": ".", "KP_EQUAL": "=",
    "KP_MINUS": "-", "KP_PLUS": "+", "KP_MULTIPLY": "*", "KP_SLASH": "/",
    "COPY": "Copy",
}
# What Shift + key types on the US layout
SHIFTED = {
    "COMMA": "<", "DOT": ">", "FSLH": "?", "SEMI": ":", "SQT": '"', "LBKT": "{",
    "RBKT": "}", "BSLH": "|", "GRAVE": "~", "MINUS": "_", "EQUAL": "+",
    "N1": "!", "N2": "@", "N3": "#", "N4": "$", "N5": "%", "N6": "^", "N7": "&",
    "N8": "*", "N9": "(", "N0": ")",
}
# Aliases from config/custom-defined-behaviors.dtsi
ALIASES = {
    "_COPY": "Copy", "_CUT": "Cut", "_PASTE": "Paste", "_CLIP_HISTORY": "Clips",
    "_UNDO": "Undo", "_REDO": "Redo", "_FIND": "Find", "_FIND_NEXT": "Find next",
    "_FIND_PREV": "Find prev", "_HOME": "Home", "_END": "End", "_BACKWARD": "Back",
    "_FORWARD": "Forward", "_AMPS": "&", "_AT": "@", "_BSLH": "\\", "_CARET": "^",
    "_COLON": ":", "_DLLR": "$", "_DQT": '"', "_EXCL": "!", "_FSLH": "/", "_GRAVE": "`",
    "_HASH": "#", "_LBKT": "[", "_RBKT": "]", "_LBRC": "{", "_RBRC": "}", "_LPAR": "(",
    "_RPAR": ")", "_PIPE": "|", "_PRCNT": "%", "_QMARK": "?", "_SEMI": ";", "_SQT": "'",
    "_STAR": "*", "_TILDE": "~",
}
BEHAVIORS = {
    "&select_all": "Select all", "&select_line": "Select line",
    "&select_line_left": "Select line ←", "&select_word": "Select word",
    "&select_word_left": "Select word ←", "&select_none": "Select none",
    "&extend_line": "Extend line", "&extend_line_left": "Extend line ←",
    "&extend_word": "Extend word", "&switch_lang": "Lang", "&emoji": "Emoji",
    "&magic": "Magic", "&bootloader": "Boot", "&reset": "Reset",
    "&bt_0": "BT 0", "&bt_1": "BT 1", "&bt_2": "BT 2", "&bt_3": "BT 3",
}


# Option + arrow is a word jump on macOS (checked in the Universal keylayout:
# Opt+←/→ output the arrow itself, no symbol)
WORD_JUMPS = {
    "_W(LEFT)": "Word ←", "_W(RIGHT)": "Word →",
    "_W(LS(LEFT))": "Sel word ←", "_W(LS(RIGHT))": "Sel word →",
}


def key_label(code):
    """ZMK keycode (possibly wrapped in modifier functions) -> label."""
    if code in WORD_JUMPS:
        return WORD_JUMPS[code]
    m = re.fullmatch(r"(\w+)\((.+)\)", code)
    # Shift + key that types a symbol (US layout): draw the symbol, not ⇧,
    if m and m.group(1) in ("LS", "RS") and m.group(2) in SHIFTED:
        return SHIFTED[m.group(2)]
    if m and m.group(1) in MODS:
        return MODS[m.group(1)] + key_label(m.group(2))
    if code in ALIASES:
        return ALIASES[code]
    m = re.fullmatch(r"(LEFT|RIGHT)_(\w+)_MOD", code)
    if m:
        return FINGER_MODS[m.group(2)]
    if code in MOD_KEYS:
        return MOD_KEYS[code]
    if code in KEYS:
        return KEYS[code]
    m = re.fullmatch(r"(?:KP_)?N(\d)", code)
    if m:
        return m.group(1)
    return code


def layer_name(token):
    return token.removeprefix("LAYER_")


def binding_label(binding):
    """Binding object from layout.json -> keymap-drawer key spec."""
    text = format_binding(binding).removeprefix("Custom ").strip()
    parts = text.split()
    head, args = parts[0], parts[1:]

    if head == "&trans":
        return {"t": "▽", "type": "trans"}
    if head == "&none":
        return ""
    if head == "&kp":
        return key_label(args[0])
    if head in ("&sk", "&skq"):
        return {"t": key_label(args[0]), "h": "sticky"}
    if re.fullmatch(r"&(left|right)_(pinky|ringy|middy|index)", head):
        return {"t": key_label(args[1]), "h": key_label(args[0])}
    if head == "&mo":
        return {"t": layer_name(args[0]), "type": "held"}
    if head == "&tog":
        return {"t": "⇄ " + layer_name(args[0])}
    if head == "&to":
        return {"t": "→ " + layer_name(args[0])}
    if head == "&htr":
        return {"t": key_label(args[1]), "h": layer_name(args[0])}
    if head == "&shift_flexible_cursor":
        return {"t": "⇧ sticky", "h": layer_name(args[0])}
    if head == "&emoji_globe":
        return {"t": "Emoji", "h": "Globe"}
    if head == "&shift_caps_word":
        return {"t": "⇧", "h": "Caps word"}
    if head == "&bt":
        return args[0].replace("BT_CLR_ALL", "BT clr all").replace("BT_CLR", "BT clr")
    if head == "&out":
        return args[0].removeprefix("OUT_")
    if head == "&rgb_ug":
        return args[0].replace("RGB_", "RGB ")
    if head in BEHAVIORS:
        return BEHAVIORS[head]
    return text


def with_color(key, color):
    """Add the key's RGB color as a CSS class (keymap-drawer puts `type` on the rect)."""
    if not color:
        return key
    spec = dict(key) if isinstance(key, dict) else {"t": key}
    spec["type"] = (spec.get("type", "") + " " + css_class(color)).strip()
    return spec


def build_yaml(layout, name, colors):
    names = layout["layer_names"]
    resolve_to = RESOLVE_TRANS.get(name)
    layer_rgb = colors.get(name, [None] * 80)
    keys = []
    for i, b in enumerate(layout["layers"][names.index(name)]):
        if resolve_to and b["value"] == "&trans":
            b = layout["layers"][names.index(resolve_to)][i]
        keys.append(with_color(binding_label(b), layer_rgb[i]))
    return {"layout": {"zmk_keyboard": "glove80"}, "layers": {name: keys}}


# Combined pictures: several layers on one keyboard. Every layer gets its own
# row on the key, so long names do not run into each other:
#   top — Cursor (the long words, full key width),
#   middle — the base layer: the modifier on home row mods, the letter dimmed,
#   bottom-left — Symbol, bottom-right — Number (both short).
# Legend slot -> (layer, text color). Background is the base layer's RGB, faded.
COMBINED = {
    "Typing": {
        "t": ("Base", None),
        "left": ("Cursor", "#0f7a45"),
        "shifted": ("Symbol", "#0b5f8a"),
        "right": ("Number", "#a05a00"),
    },
}
SLOT_MARK = {"left": "▲", "shifted": "◣", "right": "◢"}
# slot -> (x as a share of the half key, y top/bottom, text-anchor)
CORNERS = {"left": (0, -1, "middle"), "shifted": (-1, 1, "start"), "right": (1, 1, "end")}
MOD_GLYPHS = {"⌃", "⌥", "⌘", "⇧"}
# Small legends: long names get short ones
SHORT = {
    "Select word": "Sel word", "Select line": "Sel line", "Select all": "Sel all",
    "Select none": "Desel", "Extend word": "Ext word", "Extend line": "Ext line",
    "Find next": "Find ↓", "Find prev": "Find ↑",
    "Forward": "Fwd", "⇧ sticky": "⇧ stk", "Word ←": "W ←", "Word →": "W →",
    "Sel word ←": "Sel W ←",
}


def legend(key):
    if isinstance(key, dict):
        if key.get("type") == "trans":
            return None
        key = key.get("t")
    return SHORT.get(key, key) or None


def center_of(key):
    """Middle of a combined key: the modifier of a home row mod, a dimmed letter,
    or the key itself (layer keys, Esc, arrows…)."""
    spec = dict(key) if isinstance(key, dict) else {"t": key}
    spec.pop("type", None)
    hold = spec.pop("h", None)
    if hold in MOD_GLYPHS:
        return {"t": hold}, None
    text = spec.get("t") or ""
    if hold:
        # thumbs: "Space" with Symbol on hold — keep both in the middle
        spec["t"] = f"{text}/{hold}" if text else hold
    if len(text) == 1 and text.isalpha():
        return spec, "dim"
    return spec, None


def build_combined(layout, title, slots, colors):
    names = layout["layer_names"]
    base_layer = slots["t"][0]
    base = layout["layers"][names.index(base_layer)]
    base_rgb = colors.get(base_layer, [None] * 80)
    keys = []
    for i, b in enumerate(base):
        spec, extra = center_of(binding_label(b))
        seen = {spec.get("t")}
        for slot, (layer, _) in slots.items():
            if slot == "t":
                continue
            text = legend(binding_label(layout["layers"][names.index(layer)][i]))
            # the same action on two layers (Number repeats Cursor's PgUp/PgDn) is drawn once
            if text and text not in seen:
                spec["s" if slot == "shifted" else slot] = text
                seen.add(text)
        spec = with_color(spec, base_rgb[i])
        if extra:
            spec = dict(spec) if isinstance(spec, dict) else {"t": spec}
            spec["type"] = (spec.get("type", "") + " " + extra).strip()
        keys.append(spec)
    legend_line = " · ".join(
        f"{SLOT_MARK[slot]} {layer}" for slot, (layer, _) in slots.items() if slot != "t"
    )
    return {"layout": {"zmk_keyboard": "glove80"}, "layers": {f"{title}: {legend_line}": keys}}


def combined_style(slots):
    rules = [
        "text.left, text.right, text.shifted { font-size: 11px; font-weight: 600; }",
        "text.tap { font-size: 16px; }",
        "text.tap.dim { fill: #9aa3ab; font-size: 13px; }",
    ]
    for slot, (_, color) in slots.items():
        if color:
            rules.append(f"text.{slot} {{ fill: {color}; }}")
    return "\n".join(rules)


def move_corners(svg, key_w):
    half = key_w / 2 - 6

    def fix(m):
        classes, slot, content = m.group(3), m.group(4), m.group(5)
        sx, sy, anchor = CORNERS[slot]
        # the SVG escapes " ' < > & as entities: count the real characters
        text = html.unescape(re.sub(r"<[^>]+>", "", content))
        # symbols and digits are one character: draw them big and bold so they
        # are seen; words keep the small size so they fit in the corner
        size = 11 if len(text) > 2 else 17
        y = -half + 10 if sy < 0 else half - 12
        style = (
            f"text-anchor: {anchor}; dominant-baseline: middle; "
            f"font-size: {size}px; font-weight: {600 if size == 11 else 700}"
        )
        return (
            f'<text x="{sx * (half - 4):.0f}" y="{y:.0f}" style="{style}" '
            f'class="key {classes}{slot}">{content}</text>'
        )

    return re.sub(
        r'<text x="(-?[\d.]+)" y="(-?[\d.]+)" class="key ([^"]*?)(left|right|shifted)">(.*?)</text>',
        fix,
        svg,
        flags=re.S,
    )


def draw(spec, config, out, tmp):
    # JSON is valid YAML, keymap-drawer reads it as is
    (tmp / "spec.yaml").write_text(json.dumps(spec, ensure_ascii=False))
    (tmp / "config.yaml").write_text(json.dumps({"draw_config": config}))
    subprocess.run(
        ["keymap", "-c", str(tmp / "config.yaml"), "draw", str(tmp / "spec.yaml"), "-o", str(out)],
        check=True,
    )
    print(out.relative_to(REPO_ROOT))


def write_png(svg):
    """PNG next to the SVG: viewers that ignore keymap-drawer's CSS classes
    (Raycast markdown in ikmac's Keyboard Layouts) need a raster copy."""
    png = svg.with_suffix(".png")
    subprocess.run(["rsvg-convert", "-z", "2", "-b", "white", str(svg), "-o", str(png)], check=True)
    return png


def main():
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    colors = layer_colors(layout["layer_names"])
    if sys.argv[1:] == ["--combined"]:
        OUT_DIR.mkdir(exist_ok=True)
        tmp = Path(tempfile.mkdtemp())
        all_colors = {c for layer in colors.values() for c in layer if c}
        for title, slots in COMBINED.items():
            config = {
                "svg_extra_style": svg_style(all_colors, fade=0.2) + "\n" + combined_style(slots),
                "key_w": 92, "key_h": 92, "inner_pad_w": 3, "inner_pad_h": 3,
            }
            spec = build_combined(layout, title, slots, colors)
            out = OUT_DIR / f"combined-{title.lower()}.svg"
            draw(spec, config, out, tmp)
            out.write_text(move_corners(out.read_text(encoding="utf-8"), config["key_w"]))
            write_png(out)
        return
    layers = sys.argv[1:] or [n for view in VIEWS.values() for n in view]
    OUT_DIR.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    all_colors = {c for layer in colors.values() for c in layer if c}
    (tmp / "config.yaml").write_text(
        json.dumps({"draw_config": {"svg_extra_style": svg_style(all_colors)}})
    )
    for name in layers:
        # JSON is valid YAML, keymap-drawer reads it as is
        (tmp / "spec.yaml").write_text(
            json.dumps(build_yaml(layout, name, colors), ensure_ascii=False)
        )
        out = OUT_DIR / f"{name}.svg"
        subprocess.run(
            ["keymap", "-c", str(tmp / "config.yaml"), "draw", str(tmp / "spec.yaml"), "-o", str(out)],
            check=True,
        )
        write_png(out)
        print(out.relative_to(REPO_ROOT))
    (OUT_DIR / "views.json").write_text(json.dumps(VIEWS, indent=2) + "\n")


if __name__ == "__main__":
    main()
