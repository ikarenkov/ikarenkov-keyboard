#!/usr/bin/env python3
"""
Draw the Glove80 layout as SVG pictures with keymap-drawer.

Reads layout.json, turns every binding into a short human label, and renders
one SVG per layer into drawings/, plus drawings/views.json with the views
(typing, gaming, system) — named groups of layers.

Usage:
    python3 scripts/draw_layout.py            # every layer listed in VIEWS
    python3 scripts/draw_layout.py Cursor     # one layer

Needs the `keymap` CLI: `uv tool install keymap-drawer`.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glove80_positions import format_binding  # noqa: E402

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
# Aliases from config/custom-defined-behaviors.dtsi
ALIASES = {
    "_COPY": "Copy", "_CUT": "Cut", "_PASTE": "Paste", "_PASTE_PLAIN": "Paste plain",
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


def key_label(code):
    """ZMK keycode (possibly wrapped in modifier functions) -> label."""
    m = re.fullmatch(r"(\w+)\((.+)\)", code)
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


def build_yaml(layout, name):
    names = layout["layer_names"]
    resolve_to = RESOLVE_TRANS.get(name)
    keys = []
    for i, b in enumerate(layout["layers"][names.index(name)]):
        if resolve_to and b["value"] == "&trans":
            b = layout["layers"][names.index(resolve_to)][i]
        keys.append(binding_label(b))
    return {"layout": {"zmk_keyboard": "glove80"}, "layers": {name: keys}}


def main():
    layout = json.loads(LAYOUT.read_text(encoding="utf-8"))
    layers = sys.argv[1:] or [n for view in VIEWS.values() for n in view]
    OUT_DIR.mkdir(exist_ok=True)
    for name in layers:
        with tempfile.NamedTemporaryFile("w", suffix=".yaml", delete=False) as f:
            # JSON is valid YAML, keymap-drawer reads it as is
            json.dump(build_yaml(layout, name), f, ensure_ascii=False)
        out = OUT_DIR / f"{name}.svg"
        subprocess.run(["keymap", "draw", f.name, "-o", str(out)], check=True)
        Path(f.name).unlink()
        print(out.relative_to(REPO_ROOT))
    (OUT_DIR / "views.json").write_text(json.dumps(VIEWS, indent=2) + "\n")


if __name__ == "__main__":
    main()
