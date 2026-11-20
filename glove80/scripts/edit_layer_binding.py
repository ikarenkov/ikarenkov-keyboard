#!/usr/bin/env python3
"""
Set a single key binding on one layer of a Layout Editor JSON export.

Never overwrites the input file -- always writes to a new output file, so
the original export (and whatever you already imported/checked) stays intact.

IMPORTANT: feed this a FRESH export (re-exported from the Layout Editor
right before running), otherwise you risk writing based on stale layer
data and rolling back UI edits made since that export.

Usage:
    python3 scripts/edit_layer_binding.py <input.json> <layer_name> <position_name> <binding_json> [output.json]

<binding_json> is a JSON-encoded binding object, e.g.:
    '{"value": "&none"}'
    '{"value": "Custom", "params": [{"value": "&tog LAYER_Cursor"}], "decoration": {"icon": "io-finger-print", "color": "#ffffff", "background": "#000000ff"}}'

If output.json is omitted, writes "<input> - edited.json" next to the input.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glove80_positions import POSITION_INDEX, format_binding


def main():
    if len(sys.argv) < 5:
        print(__doc__)
        sys.exit(1)

    input_path = Path(sys.argv[1])
    layer_name = sys.argv[2]
    position_name = sys.argv[3]
    binding_json = sys.argv[4]
    output_path = (
        Path(sys.argv[5])
        if len(sys.argv) >= 6
        else input_path.with_name(f"{input_path.stem} - edited.json")
    )

    if position_name not in POSITION_INDEX:
        print(f"Unknown position: {position_name}")
        sys.exit(1)
    pos_idx = POSITION_INDEX[position_name]
    new_binding = json.loads(binding_json)

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    if layer_name not in data["layer_names"]:
        print(f"Unknown layer: {layer_name}. Available: {data['layer_names']}")
        sys.exit(1)
    layer_idx = data["layer_names"].index(layer_name)

    old_binding = data["layers"][layer_idx][pos_idx]
    print(f"Layer {layer_name!r}, position {position_name!r} (index {pos_idx}):")
    print(f"  before: {format_binding(old_binding)}")
    print(f"  after:  {format_binding(new_binding)}")

    data["layers"][layer_idx][pos_idx] = new_binding

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Wrote: {output_path}")


if __name__ == "__main__":
    main()
