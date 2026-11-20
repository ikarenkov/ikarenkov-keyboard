#!/usr/bin/env python3
"""
Merge config/custom-device-tree.dtsi and config/custom-defined-behaviors.dtsi
into a fresh Layout Editor JSON export, producing a file ready to import back.

Only the "custom_devicetree" and "custom_defined_behaviors" fields are
touched. Everything else (layers, macros, holdTaps, combos, metadata) is
passed through unchanged from the input export -- this script never writes
to key layer bindings, since the Layout Editor UI is the source of truth
for those, not this repo.

IMPORTANT: always feed this a FRESH export (re-export from the Layout
Editor right before running), otherwise you risk re-importing stale
`layers`/other data and rolling back UI edits made since your last export.

Usage:
    python3 scripts/build_import_json.py <fresh-export.json> [output.json]

If output.json is omitted, writes "<input> - import ready.json" next to
the input file.
"""

import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEVICETREE_PATH = REPO_ROOT / "config" / "custom-device-tree.dtsi"
BEHAVIORS_PATH = REPO_ROOT / "config" / "custom-defined-behaviors.dtsi"


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)

    input_path = Path(sys.argv[1])
    if len(sys.argv) >= 3:
        output_path = Path(sys.argv[2])
    else:
        output_path = input_path.with_name(f"{input_path.stem} - import ready.json")

    with open(input_path, encoding="utf-8") as f:
        data = json.load(f)

    with open(DEVICETREE_PATH, encoding="utf-8") as f:
        data["custom_devicetree"] = f.read()
    with open(BEHAVIORS_PATH, encoding="utf-8") as f:
        data["custom_defined_behaviors"] = f.read()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"Wrote: {output_path}")
    print(f"Layers: {data.get('layer_names')}")
    print(f"custom_devicetree: {len(data['custom_devicetree'])} chars")
    print(f"custom_defined_behaviors: {len(data['custom_defined_behaviors'])} chars")


if __name__ == "__main__":
    main()
