#!/usr/bin/env python3
"""
Print a human-readable diff between two Layout Editor JSON exports: which
layers changed, and on each changed layer, which named positions differ
(before -> after), plus whether custom_devicetree/custom_defined_behaviors
changed (size only, not full text diff -- use `git diff` on the .dtsi files
for that).

Usage:
    python3 scripts/diff_layout.py <old.json> <new.json>
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glove80_positions import POSITION_NAMES, format_binding


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)

    with open(sys.argv[1], encoding="utf-8") as f:
        old = json.load(f)
    with open(sys.argv[2], encoding="utf-8") as f:
        new = json.load(f)

    for field in ("custom_devicetree", "custom_defined_behaviors"):
        if old.get(field) != new.get(field):
            print(f"{field}: changed ({len(old.get(field, ''))} -> {len(new.get(field, ''))} chars)")

    old_layers = dict(zip(old["layer_names"], old["layers"]))
    new_layers = dict(zip(new["layer_names"], new["layers"]))

    all_layer_names = list(dict.fromkeys(old["layer_names"] + new["layer_names"]))
    for lname in all_layer_names:
        if lname not in old_layers:
            print(f"\n=== Layer {lname!r}: NEW LAYER ===")
            continue
        if lname not in new_layers:
            print(f"\n=== Layer {lname!r}: REMOVED ===")
            continue
        ob, nb = old_layers[lname], new_layers[lname]
        diffs = [i for i in range(80) if ob[i] != nb[i]]
        if not diffs:
            continue
        print(f"\n=== Layer {lname!r}: {len(diffs)} position(s) changed ===")
        for i in diffs:
            print(f"  {POSITION_NAMES[i]:10s} {format_binding(ob[i])!r:40s} -> {format_binding(nb[i])!r}")

    if not any(
        lname in old_layers and lname in new_layers and
        any(old_layers[lname][i] != new_layers[lname][i] for i in range(80))
        for lname in all_layer_names
    ) and old.get("custom_devicetree") == new.get("custom_devicetree") and \
       old.get("custom_defined_behaviors") == new.get("custom_defined_behaviors"):
        print("No differences.")


if __name__ == "__main__":
    main()
