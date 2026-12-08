#!/usr/bin/env python3
"""
Draw the kanata layers of the MacBook built-in keyboard as SVG with keymap-drawer.

Parses kanata.kbd (defsrc, deflayer, defalias), lays the keys out on a MacBook
ANSI keyboard and renders one SVG per layer into drawings/.

Usage:
    python3 kanata/scripts/draw_layout.py

Needs the `keymap` CLI: `uv tool install keymap-drawer`.
"""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

KANATA_DIR = Path(__file__).resolve().parent.parent
GLOVE80_SCRIPTS = KANATA_DIR.parent / "glove80" / "scripts"
sys.path.insert(0, str(GLOVE80_SCRIPTS))
import draw_layout as glove80  # noqa: E402
from rgb_colors import css_class, layer_colors, svg_style  # noqa: E402
CONFIG = KANATA_DIR / "kanata.kbd"
OUT_DIR = KANATA_DIR / "drawings"

# MacBook ANSI, without the function row: (kanata key name, label, width)
ROWS = [
    [("grv", "`", 1), ("1", "1", 1), ("2", "2", 1), ("3", "3", 1), ("4", "4", 1),
     ("5", "5", 1), ("6", "6", 1), ("7", "7", 1), ("8", "8", 1), ("9", "9", 1),
     ("0", "0", 1), ("-", "-", 1), ("=", "=", 1), ("bspc", "⌫", 1.5)],
    [("tab", "⇥", 1.5), ("q", "Q", 1), ("w", "W", 1), ("e", "E", 1), ("r", "R", 1),
     ("t", "T", 1), ("y", "Y", 1), ("u", "U", 1), ("i", "I", 1), ("o", "O", 1),
     ("p", "P", 1), ("[", "[", 1), ("]", "]", 1), ("\\", "\\", 1)],
    [("caps", "⇪", 1.75), ("a", "A", 1), ("s", "S", 1), ("d", "D", 1), ("f", "F", 1),
     ("g", "G", 1), ("h", "H", 1), ("j", "J", 1), ("k", "K", 1), ("l", "L", 1),
     (";", ";", 1), ("'", "'", 1), ("ret", "⏎", 1.75)],
    [("lsft", "⇧", 2.25), ("z", "Z", 1), ("x", "X", 1), ("c", "C", 1), ("v", "V", 1),
     ("b", "B", 1), ("n", "N", 1), ("m", "M", 1), (",", ",", 1), (".", ".", 1),
     ("/", "/", 1), ("rsft", "⇧", 2.25)],
    [("fn", "fn", 1), ("lctl", "⌃", 1), ("lalt", "⌥", 1), ("lmet", "⌘", 1.25),
     ("spc", "Space", 5), ("rmet", "⌘", 1.25), ("ralt", "⌥", 1),
     ("left", "←", 1), ("down", "↓", 1), ("up", "↑", 1), ("right", "→", 1)],
]

MODS = {"M": "⌘", "A": "⌥", "C": "⌃", "S": "⇧"}
MOD_KEYS = {"lmet": "⌘", "rmet": "⌘", "lalt": "⌥", "ralt": "⌥", "lctl": "⌃",
            "rctl": "⌃", "lsft": "⇧", "rsft": "⇧"}
KEYS = {name: label for row in ROWS for name, label, _ in row}
KEYS.update({"pgup": "PgUp", "pgdn": "PgDn", "spc": "Space", "bspc": "⌫", "del": "⌦", "esc": "Esc"})
# Chords that have a name on the Mac
NAMED = {
    "M-left": "Home", "M-right": "End", "M-x": "Cut", "M-c": "Copy", "M-v": "Paste",
    "M-S-v": "Clips", "M-a": "Select all", "M-z": "Undo", "M-S-z": "Redo",
    "M-[": "Back", "M-]": "Forward", "M-spc": "⌘Space",
}
# Aliases that are not home row mods
ALIASES = {
    "cur": {"t": "Cursor", "type": "held"},
    "sft": {"t": "⇧", "h": "sticky"},
    "rsf": {"t": "⇧", "h": "sticky"},
    "osft": {"t": "⇧", "h": "sticky"},
    "swrd": "Select word",
    "slin": "Select line",
    "elin": "Extend line",
    "ewrd": "Extend word",
    "ctab": "⌘⇥",
}


def tokens(text):
    text = re.sub(r";;.*", "", text)
    return re.findall(r"\(|\)|[^\s()]+", text)


def blocks(toks):
    """Top-level (name ...) forms -> list of (name, flat token list)."""
    out, depth, cur = [], 0, None
    for t in toks:
        if t == "(":
            depth += 1
            if depth == 1:
                cur = []
                continue
        elif t == ")":
            depth -= 1
            if depth == 0:
                out.append((cur[0], cur[1:]))
                continue
        cur.append(t)
    return out


def chord_label(tok):
    if tok in NAMED:
        return NAMED[tok]
    *mods, key = tok.split("-") if re.fullmatch(r"([MACS]-)+.+", tok) else [tok]
    return "".join(MODS[m] for m in mods) + KEYS.get(key, MOD_KEYS.get(key, key))


def glove80_colors():
    """Key label -> color, taken from how Glove80 lights the same key.

    Cursor goes first (editing actions), then Base (letters, mods, digits), so a
    MacBook key gets the color of the matching Glove80 key.
    """
    layout = json.loads(glove80.LAYOUT.read_text(encoding="utf-8"))
    colors = layer_colors(layout["layer_names"])
    names = layout["layer_names"]
    out = {}
    for layer in ("Cursor", "Base"):
        for b, color in zip(layout["layers"][names.index(layer)], colors.get(layer, [])):
            spec = glove80.binding_label(b)
            label = spec.get("t") if isinstance(spec, dict) else spec
            if color and label and label != "▽":
                out.setdefault(label, color)
    # Glove80 shows the HRM letter; here the plain modifier key needs the same color
    for label, hold in (("A", "⌃"), ("S", "⌥"), ("D", "⌘"), ("F", "⇧")):
        out.setdefault(hold, out.get(label))
    out["Cursor"] = out.get("⇧ sticky")
    out["⌘Space"] = out.get("Space")
    out["⌘⇥"] = out.get("⇥")
    return out


def colored(key, colors):
    label = key.get("t") if isinstance(key, dict) else key
    color = colors.get(label)
    if isinstance(key, dict) and key.get("h") in ("⌃", "⌥", "⌘", "⇧"):
        color = colors.get(key["h"])
    if not color:
        return key
    spec = dict(key) if isinstance(key, dict) else {"t": key}
    spec["type"] = (spec.get("type", "") + " " + css_class(color)).strip()
    return spec


def main():
    colors = glove80_colors()
    forms = blocks(tokens(CONFIG.read_text(encoding="utf-8")))
    src = next(body for name, body in forms if name == "defsrc")
    # "off" (pause) and "fnrow" (F1–F12 while fn is held) have nothing to draw:
    # the picture has no function row
    layers = [(body[0], body[1:]) for name, body in forms if name == "deflayer" and body[0] not in ("off", "fnrow")]

    hrm = {}
    for name, body in forms:
        if name != "defalias":
            continue
        text = " ".join(body)
        for alias, tap, hold in re.findall(r"(\S+) \( t! hrm \$\w+ (\S+) (\S+) \)", text):
            hrm[alias] = {"t": KEYS.get(tap, tap), "h": MOD_KEYS[hold]}

    positions = []
    for y, row in enumerate(ROWS):
        x = 0.0
        for name, label, w in row:
            positions.append((name, label, {"x": x, "y": y, "w": w}))
            x += w
    info = {"layouts": {"LAYOUT": {"layout": [p for _, _, p in positions]}}}

    OUT_DIR.mkdir(exist_ok=True)
    tmp = Path(tempfile.mkdtemp())
    (tmp / "macbook.json").write_text(json.dumps(info))
    style = svg_style({c for c in colors.values() if c})
    (tmp / "config.yaml").write_text(json.dumps({"draw_config": {"svg_extra_style": style}}))
    for layer, body in layers:
        mapping = dict(zip(src, body))
        keys = []
        for name, label, _ in positions:
            tok = mapping.get(name)
            if tok == "XX":
                # no-op key: empty, not the raw token
                keys.append("")
            elif tok is None or tok == "_":
                keys.append(label if layer == layers[0][0] else {"t": label, "type": "trans"})
            elif tok.startswith("@"):
                alias = tok[1:]
                keys.append(hrm.get(alias) or ALIASES.get(alias, alias))
            else:
                keys.append(chord_label(tok))
        keys = [colored(k, colors) for k in keys]
        spec = {"layout": {"qmk_info_json": str(tmp / "macbook.json")}, "layers": {layer: keys}}
        (tmp / "spec.yaml").write_text(json.dumps(spec, ensure_ascii=False))
        out = OUT_DIR / f"{layer}.svg"
        subprocess.run(
            ["keymap", "-c", str(tmp / "config.yaml"), "draw", str(tmp / "spec.yaml"), "-o", str(out)],
            check=True,
        )
        glove80.write_png(out)
        print(out.relative_to(KANATA_DIR))


if __name__ == "__main__":
    main()
