#!/usr/bin/env python3
"""
Check that every `&behavior` referenced by a keymap binding actually exists.

Catches the failure mode where a behavior is deleted or renamed in
config/*.dtsi while some layer still binds it. The Layout Editor does not
notice; the firmware build dies late with

    devicetree error: /keymap/layer_Lower: undefined node label 'extend_word_left'

Run it after any edit that removes or renames a behavior, before asking for
an import.

Usage:
    python3 scripts/check_references.py [layout.json]

Exit status is 1 if anything is unresolved, so it can gate a workflow step.
"""

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DTSI = [
    REPO_ROOT / "config" / "custom-defined-behaviors.dtsi",
    REPO_ROOT / "config" / "custom-device-tree.dtsi",
]

# Behaviors ZMK itself provides. Everything else has to come from our .dtsi
# files or from the editor's own macros/holdTaps lists.
BUILTIN = {
    "kp", "none", "trans", "mo", "to", "tog", "lt", "sl", "df",
    "sk", "sticky_key", "caps_word", "key_repeat", "kt",
    "bt", "out", "ext_power", "rgb_ug", "ug", "ug_nl", "ug_cl", "ug_sl",
    "bootloader", "sys_reset", "soft_off", "studio_unlock",
    "mkp", "mmv", "msc", "gresc",
    # MoErgo stock behaviors provided by the Layout Editor. They live in the
    # generated keymap, not in our .dtsi and not in the JSON's macros list,
    # so they have to be listed by hand. bt_0..bt_3 and reset show up in the
    # build log as /behaviors/bt_N -- that is how you confirm a name belongs
    # here rather than being a genuine dangling reference.
    "magic", "lower", "reset", "bt_0", "bt_1", "bt_2", "bt_3",
    "macro_tap", "macro_press", "macro_release",
    "macro_pause_for_release", "macro_wait_time", "macro_tap_time",
    "macro_param_1to1", "macro_param_1to2", "macro_param_2to1",
}


def defined_names():
    """Everything we define ourselves: dtsi node labels, macros, #defines."""
    names = set()
    for path in DTSI:
        src = path.read_text(encoding="utf-8")
        src = re.sub(r"//.*", "", src)  # comments never define anything
        names |= set(re.findall(r"^\s*(\w+)\s*:\s*\w+\s*\{", src, re.M))
        names |= set(re.findall(r"ZMK_MACRO\(\s*(\w+)", src))
        names |= set(re.findall(r"^\s*#define\s+(\w+)", src, re.M))
    return names


def main():
    layout = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO_ROOT / "layout.json"
    data = json.loads(layout.read_text(encoding="utf-8"))

    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from glove80_positions import POSITION_NAMES

    known = defined_names() | BUILTIN
    for key in ("macros", "holdTaps", "combos"):
        for entry in data.get(key) or []:
            name = (entry.get("name") or "").lstrip("&")
            if name:
                known.add(name)

    unresolved = {}
    for li, layer_name in enumerate(data["layer_names"]):
        for i, binding in enumerate(data["layers"][li]):
            text = binding.get("value", "") + " " + " ".join(
                str(p.get("value")) for p in binding.get("params", [])
            )
            for ref in re.findall(r"&(\w+)", text):
                if ref not in known:
                    site = "%s/%s" % (layer_name, POSITION_NAMES[i])
                    unresolved.setdefault(ref, []).append(site)

    # A plain "&kp" binding may only carry a keycode the editor knows. Anything
    # with a modifier function -- LS(TAB), LA(N4), LC(LEFT) -- has to be wrapped
    # as a Custom pseudo-behavior instead, or the import is rejected with
    # "invalid key code". The editor only reports this at import time.
    unwrapped = []
    for li, layer_name in enumerate(data["layer_names"]):
        for i, binding in enumerate(data["layers"][li]):
            if binding.get("value") != "&kp":
                continue
            for p in binding.get("params", []):
                value = str(p.get("value"))
                if "(" in value:
                    unwrapped.append((layer_name, POSITION_NAMES[i], value))

    if not unresolved and not unwrapped:
        print("OK: every &behavior is defined and every &kp is a plain keycode.")
        return 0

    if unresolved:
        print("UNRESOLVED references -- the firmware build will fail on these:\n")
        for ref, sites in sorted(unresolved.items()):
            print("  &%s" % ref)
            for site in sites:
                print("      %s" % site)
    if unwrapped:
        print("\nMODIFIER FUNCTIONS IN A PLAIN &kp -- the editor will reject the import.")
        print("Wrap each as {\"value\": \"Custom\", \"params\": [{\"value\": \"&kp ...\"}]}:\n")
        for layer_name, pos, value in unwrapped:
            print("  %-12s %-9s &kp %s" % (layer_name, pos, value))
    return 1


if __name__ == "__main__":
    sys.exit(main())
