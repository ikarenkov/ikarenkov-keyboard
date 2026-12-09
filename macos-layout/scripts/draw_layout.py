#!/usr/bin/env python3
"""
Draw the "Universal ikarenkov" macOS layouts as SVG with keymap-drawer.

Reads the .keylayout files of the bundle and draws every key of a MacBook ANSI
keyboard with four legends, laid out like the Glove80 combined picture and
explained in the title line: the plain character in the middle (letters as
capitals, like on a key cap), Shift on top (▲), Option bottom left (◣),
Shift+Option bottom right (◢). Shift is left out when it is just the capital of the letter.
Dead keys are drawn with a dotted circle (◌). Keys are painted like the kanata
pictures: the color the same key lights up with on the Glove80.

Usage:
    python3 macos-layout/scripts/draw_layout.py              # all languages
    python3 macos-layout/scripts/draw_layout.py English      # one language

Needs the `keymap` CLI: `uv tool install keymap-drawer`.
"""

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

LAYOUT_DIR = Path(__file__).resolve().parent.parent
RESOURCES = LAYOUT_DIR / "Universal ikarenkov.bundle" / "Contents" / "Resources"
OUT_DIR = LAYOUT_DIR / "drawings"
sys.path.insert(0, str(LAYOUT_DIR.parent / "glove80" / "scripts"))
import draw_layout as glove80  # noqa: E402  (write_png)
from rgb_colors import svg_style  # noqa: E402

# The kanata script paints MacBook keys in the Glove80 colors; reuse it so this
# picture looks the same as kanata/drawings in Raycast and the READMEs.
_spec = importlib.util.spec_from_file_location("kanata_draw", LAYOUT_DIR.parent / "kanata" / "scripts" / "draw_layout.py")
kanata = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kanata)

LANGUAGES = ["English", "Russian"]

# MacBook ANSI without the function row: (macOS virtual key code or None, label, width).
# Keys with a code are read from the layout; the rest are drawn as their label.
ROWS = [
    [(50, "`", 1), (18, "1", 1), (19, "2", 1), (20, "3", 1), (21, "4", 1), (23, "5", 1),
     (22, "6", 1), (26, "7", 1), (28, "8", 1), (25, "9", 1), (29, "0", 1), (27, "-", 1),
     (24, "=", 1), (None, "⌫", 1.5)],
    [(None, "⇥", 1.5), (12, "Q", 1), (13, "W", 1), (14, "E", 1), (15, "R", 1), (17, "T", 1),
     (16, "Y", 1), (32, "U", 1), (34, "I", 1), (31, "O", 1), (35, "P", 1), (33, "[", 1),
     (30, "]", 1), (42, "\\", 1)],
    [(None, "⇪", 1.75), (0, "A", 1), (1, "S", 1), (2, "D", 1), (3, "F", 1), (5, "G", 1),
     (4, "H", 1), (38, "J", 1), (40, "K", 1), (37, "L", 1), (41, ";", 1), (39, "'", 1),
     (None, "⏎", 1.75)],
    [(None, "⇧", 2.25), (6, "Z", 1), (7, "X", 1), (8, "C", 1), (9, "V", 1), (11, "B", 1),
     (45, "N", 1), (46, "M", 1), (43, ",", 1), (47, ".", 1), (44, "/", 1), (None, "⇧", 2.25)],
    [(None, "fn", 1), (None, "⌃", 1), (None, "⌥", 1), (None, "⌘", 1.25), (None, "Space", 5),
     (None, "⌘", 1.25), (None, "⌥", 1), (None, "←", 1), (None, "↓", 1), (None, "↑", 1),
     (None, "→", 1)],
]

# Modifier combination -> legend slot. Same slots, marks and text colors as the
# Glove80 combined picture (glove80.COMBINED): top middle, bottom left, bottom right.
SLOTS = {(): "t", ("shift",): "left", ("option",): "shifted", ("option", "shift"): "right"}
LEGEND = {
    "t": ("plain", None),
    "left": ("⇧ Shift", "#0f7a45"),
    "shifted": ("⌥ Option", "#0b5f8a"),
    "right": ("⇧⌥ Shift+Option", "#a05a00"),
}

# Characters that are invisible or ambiguous on a key cap
VISIBLE = {" ": "␣", " ": "nbsp", " ": "thin", " ": "nnbsp", "‑": "‑nb",
           "­": "shy", "​": "zwsp"}


def parse(path):
    """The keylayout XML with control-character references made parseable."""
    text = path.read_text(encoding="utf-8")
    # XML 1.0 forbids &#x0001; and friends; Ukelele writes them for control keys
    text = re.sub(r"&#x(00[01][0-9A-Fa-f]|007[Ff]);", "", text)
    text = re.sub(r"&#(?:[0-9]|[12][0-9]|3[01]|127);", "", text)
    return ET.fromstring(text)


def matches(spec, pressed):
    """Does one <modifier keys="..."> spec match exactly the pressed modifiers?"""
    covered = set()
    for token in spec.split():
        optional = token.endswith("?")
        name = token.rstrip("?").lower()
        mod = "shift" if "shift" in name else "option" if "option" in name else name
        if mod in pressed:
            covered.add(mod)
        elif not optional:
            return False
    return covered == set(pressed)


def map_index(root, pressed):
    modmap = root.find("modifierMap")
    for select in modmap.findall("keyMapSelect"):
        if any(matches(m.get("keys", ""), pressed) for m in select.findall("modifier")):
            return select.get("mapIndex")
    return modmap.get("defaultIndex")


def key_maps(root):
    """keyMapSet id -> mapIndex -> {code: element}, with baseMapSet inheritance resolved."""
    sets = {s.get("id"): s for s in root.iter("keyMapSet")}

    def resolve(set_id, index):
        km = next(k for k in sets[set_id].findall("keyMap") if k.get("index") == index)
        keys = {}
        if km.get("baseMapSet"):
            keys.update(resolve(km.get("baseMapSet"), km.get("baseIndex")))
        keys.update({int(k.get("code")): k for k in km.findall("key")})
        return keys

    return resolve


def output(root, key):
    """What a key types, '◌x' for a dead key whose terminator is x."""
    if key is None:
        return ""
    if key.get("output") is not None:
        return key.get("output")
    action = root.find(f"actions/action[@id='{key.get('action')}']")
    if action is None:
        return ""
    none = next((w for w in action.findall("when") if w.get("state") == "none"), None)
    if none is None:
        return ""
    if none.get("output") is not None:
        return none.get("output")
    state = none.get("next")
    term = root.find(f"terminators/when[@state='{state}']")
    return "◌" + (term.get("output", "") if term is not None else state)


def label(text):
    return VISIBLE.get(text, text)


def draw(language):
    root = parse(RESOURCES / f"{language} - Universal.keylayout")
    first = root.find("layouts/layout")  # the ANSI hardware group comes first
    resolve = key_maps(root)
    maps = {slot: resolve(first.get("mapSet"), map_index(root, list(mods)))
            for mods, slot in SLOTS.items()}

    colors = kanata.glove80_colors()
    positions, keys = [], []
    for y, row in enumerate(ROWS):
        x = 0.0
        for code, cap, w in row:
            positions.append({"x": x, "y": y, "w": w})
            x += w
            if code is None:
                keys.append(kanata.colored(cap, colors))
                continue
            legends = {slot: output(root, maps[slot].get(code)) for slot in SLOTS.values()}
            if legends["t"].isalpha():
                if legends["left"] == legends["t"].upper():
                    legends["left"] = ""
                legends["t"] = legends["t"].upper()
            key = {("s" if slot == "shifted" else slot): label(text) for slot, text in legends.items() if text}
            # color by the physical key (its US cap), as on the kanata picture
            color_key = kanata.colored(cap, colors)
            if isinstance(color_key, dict) and "type" in color_key:
                key["type"] = color_key["type"]
            keys.append(key)

    tmp = Path(tempfile.mkdtemp())
    info = {"layouts": {"LAYOUT": {"layout": positions}}}
    (tmp / "macbook.json").write_text(json.dumps(info))
    config = {
        "svg_extra_style": svg_style({c for c in colors.values() if c}, fade=0.2)
        + "\n" + glove80.combined_style(LEGEND),
        "key_w": 92, "key_h": 92, "inner_pad_w": 3, "inner_pad_h": 3,
    }
    title = f"{language}: " + " · ".join(
        f"{glove80.SLOT_MARK[slot]} {name}" for slot, (name, _) in LEGEND.items() if slot != "t")
    (tmp / "config.yaml").write_text(json.dumps({"draw_config": config}))
    spec = {"layout": {"qmk_info_json": str(tmp / "macbook.json")}, "layers": {title: keys}}
    (tmp / "spec.yaml").write_text(json.dumps(spec, ensure_ascii=False))
    OUT_DIR.mkdir(exist_ok=True)
    out = OUT_DIR / f"{language}.svg"
    subprocess.run(["keymap", "-c", str(tmp / "config.yaml"), "draw", str(tmp / "spec.yaml"), "-o", str(out)],
                   check=True)
    out.write_text(glove80.move_corners(out.read_text(encoding="utf-8"), config["key_w"]))
    glove80.write_png(out)
    print(out.relative_to(LAYOUT_DIR.parent))


def main():
    for language in sys.argv[1:] or LANGUAGES:
        draw(language)


if __name__ == "__main__":
    main()
