#!/usr/bin/env python3
"""
Print a human-readable diff between two Layout Editor JSON exports: which
layers changed, and on each changed layer, which named positions differ
(before -> after), plus whether custom_devicetree/custom_defined_behaviors
changed (size only, not full text diff -- use `git diff` on the .dtsi files
for that).

Either side may be a file path or a git revision, so the usual "what am I
about to import?" check needs no temp files:

    python3 scripts/diff_layout.py                       # HEAD vs working layout.json
    python3 scripts/diff_layout.py <new.json>            # HEAD vs that file
    python3 scripts/diff_layout.py <old.json> <new.json> # two files
    python3 scripts/diff_layout.py HEAD~3 layout.json    # any revision
"""

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glove80_positions import POSITION_NAMES, format_binding

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LAYOUT = "layout.json"


def load(spec, default_path):
    """Load a layout from a file path, or from git if no such file exists.

    A bare revision ("HEAD", "HEAD~3") is completed with default_path -- the
    other side of the diff -- so `diff_layout.py HEAD` means HEAD's copy of
    whatever file we are comparing against.
    """
    if Path(spec).exists():
        return json.loads(Path(spec).read_text(encoding="utf-8")), spec

    rev = spec if ":" in spec else f"{spec}:./{default_path}"
    result = subprocess.run(
        ["git", "show", rev],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        print(f"Neither a file nor a git revision: {spec!r}")
        print(result.stderr.strip())
        sys.exit(1)
    return json.loads(result.stdout), rev


def main():
    args = sys.argv[1:]
    if len(args) == 0:
        old_spec, new_spec = "HEAD", DEFAULT_LAYOUT
    elif len(args) == 1:
        old_spec, new_spec = "HEAD", args[0]
    elif len(args) == 2:
        old_spec, new_spec = args
    else:
        print(__doc__)
        sys.exit(1)

    new, new_label = load(new_spec, DEFAULT_LAYOUT)
    old, old_label = load(old_spec, new_spec if Path(new_spec).exists() else DEFAULT_LAYOUT)
    print(f"--- {old_label}\n+++ {new_label}\n")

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
