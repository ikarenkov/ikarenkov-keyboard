"""
Per-key RGB colors of the Glove80 layers, read from config/custom-device-tree.dtsi.

The per-key RGB firmware (PR #36) lights every key of a layer with its own color,
defined in `underglow-layer` blocks. draw_layout.py paints the SVG keys the same
colors, so the picture looks like the keyboard does. kanata/scripts/draw_layout.py
reuses the palette (UG_* roles) for the MacBook pictures.
"""

import re
from pathlib import Path

DTSI = Path(__file__).resolve().parent.parent / "config" / "custom-device-tree.dtsi"


def _defines(text):
    out = {}
    for name, value in re.findall(r"^\s*#define\s+(\w+)\s+(.+?)\s*$", text, re.M):
        out[name] = value
    return out


def _strip_comments(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"//[^\n]*", "", text)


def resolve(token, defines, depth=0):
    """Color macro -> '#rrggbb', or None for "off" (black) / unknown."""
    if depth > 10:
        return None
    m = re.fullmatch(r"0x([0-9a-fA-F]{6})", token)
    if m:
        value = m.group(1).lower()
        return None if value == "000000" else "#" + value
    if token in defines:
        value = defines[token].split()
        # "&ug COLOR" -> COLOR; "&ug_sl OFF ON" -> OFF, the color most of the time
        if value[0].startswith("&ug"):
            value = value[1:]
        return resolve(value[0], defines, depth + 1)
    return None


def palette():
    """Role name (UG_CTRL, LETTER, ...) -> '#rrggbb'."""
    text = _strip_comments(DTSI.read_text(encoding="utf-8"))
    defines = _defines(text)
    return {name: resolve(name, defines) for name in defines}


def layer_colors(layer_names):
    """Layer name -> list of 80 '#rrggbb' or None. &trans falls through to Base."""
    text = _strip_comments(DTSI.read_text(encoding="utf-8"))
    defines = _defines(text)
    raw = {}
    for _, body, layer_id in re.findall(
        r"(\w+)\s*\{\s*bindings\s*=\s*<(.*?)>;\s*layer-id\s*=\s*<\s*([\w]+)\s*>;", text, re.S
    ):
        name = layer_names[int(layer_id)] if layer_id.isdigit() else layer_id.removeprefix("LAYER_")
        raw[name] = body.split()
    base = [resolve(t, defines) for t in raw.get("Base", [])]
    out = {}
    for name, tokens in raw.items():
        if len(tokens) != 80:
            continue
        out[name] = [
            (base[i] if base else None) if t == "&trans" else resolve(t, defines)
            for i, t in enumerate(tokens)
        ]
    return out


def tint(color, amount):
    """Mix '#rrggbb' with white; amount 0 = white, 1 = the color itself."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    mix = [round(255 + (c - 255) * amount) for c in (r, g, b)]
    return "#" + "".join(f"{c:02x}" for c in mix)


def css_class(color):
    return "c-" + color[1:]


def svg_style(colors, fade=0.35):
    """CSS for keymap-drawer: a soft fill and a stronger border per color."""
    rules = []
    for color in sorted(set(colors)):
        r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
        # white keys (Space, Tab) would vanish on the white page: grey border
        stroke = "#9a9a9a" if min(r, g, b) > 0xe0 else tint(color, 0.85)
        rules.append(
            f"rect.{css_class(color)} {{ fill: {tint(color, fade)}; "
            f"stroke: {stroke}; stroke-width: 1.5; }}"
        )
    return "\n".join(rules)
