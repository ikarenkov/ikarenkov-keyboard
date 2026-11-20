#!/usr/bin/env python3
"""
Check a layout for the three things the Layout Editor will not tell you about
until it is too late:

1. `&behavior` references that no longer resolve. Happens when a behavior is
   deleted or renamed in config/*.dtsi while some layer still binds it. The
   editor imports it happily; the firmware build dies much later with

       devicetree error: /keymap/layer_Lower: undefined node label 'extend_word_left'

2. Modifier functions inside a plain `&kp`. `LS(TAB)` and friends have to be
   wrapped as a Custom pseudo-behavior; otherwise the import is rejected.

3. Icon names the editor does not ship. It bundles its own set of ~100 SVGs
   rather than all of FontAwesome, and an unknown name silently renders as a
   question mark on the key -- visible only by eye, after the import.

Run it after any edit that removes or renames a behavior, or that adds icons.

Usage:
    python3 scripts/check_references.py [layout.json]

Exit status is 1 if anything is wrong, so it can gate a workflow step.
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

# The icons the Layout Editor actually ships, harvested from its JS bundle:
#
#   [...new Set([...bundle.matchAll(/\/src\/resources\/icons\/_(\w+)\/([\w-]+)\.svg/g)]
#       .map(m => m[1] + '-' + m[2]))].sort()
#
# It is a curated set of ~100, NOT the FontAwesome library, and the prefixes
# are per-pack directories -- only `_fa` exists, so an `io-` name never
# resolves no matter how real the Ionicons icon is. A name outside this list
# renders as a question mark on the key and nothing warns you.
#
# Regenerate the list the same way if the editor ships new icons.
EDITOR_ICONS = set("""
fa-0 fa-1 fa-2 fa-3 fa-4 fa-5 fa-6 fa-7 fa-8 fa-9 fa-a fa-add fa-adjust
fa-alarm-clock fa-align-center fa-align-justify fa-align-left fa-align-right
fa-allergies fa-american-sign-language-interpreting fa-angle-double-down
fa-angle-double-left fa-angle-double-right fa-angle-double-up fa-angle-down
fa-angle-left fa-angle-right fa-angry fa-ankh fa-apple-whole
fa-arrow-left-rotate fa-arrow-right-rotate fa-arrow-right-to-file
fa-asl-interpreting fa-asterisk fa-at fa-austral-sign fa-b fa-backspace
fa-bacon fa-beer fa-bell fa-bell-slash fa-bitcoin-sign fa-bold fa-bolt fa-bomb
fa-camera-retro fa-camera-rotate fa-cancel fa-cannabis fa-certificate fa-circle
fa-circle-check fa-circle-dot fa-cloud-arrow-down fa-cloud-arrow-up fa-code
fa-coffee fa-comment-dots fa-copy fa-cut fa-delete-left fa-diamond fa-envelope
fa-equals fa-file fa-film-simple fa-folder fa-gamepad fa-gear fa-gears
fa-genderless fa-ghost fa-grin-alt fa-hashtag fa-headphones fa-heart fa-home
fa-minus fa-paste fa-phone fa-plus fa-power-off fa-quidditch-broom-ball
fa-radiation fa-record-vinyl fa-recycle fa-redo fa-remove fa-screwdriver-wrench
fa-search fa-search-minus fa-search-plus fa-shield-blank fa-stroopwafel fa-undo
fa-user fa-wand-magic-sparkles fa-warning fa-web-awesome fa-wifi fa-yin-yang
""".split())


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

    # Icons the editor cannot draw. Silent failure -- the key just shows "?".
    missing_icons = []
    for li, layer_name in enumerate(data["layer_names"]):
        for i, binding in enumerate(data["layers"][li]):
            icon = (binding.get("decoration") or {}).get("icon")
            if icon and icon not in EDITOR_ICONS:
                missing_icons.append((layer_name, POSITION_NAMES[i], icon))

    if not unresolved and not unwrapped and not missing_icons:
        print("OK: behaviors resolve, every &kp is a plain keycode, "
              "every icon exists in the editor.")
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
    if missing_icons:
        print("\nICONS THE EDITOR DOES NOT SHIP -- these keys will show a question mark.")
        print("Pick a replacement from EDITOR_ICONS at the top of this script:\n")
        for layer_name, pos, icon in missing_icons:
            print("  %-12s %-9s %s" % (layer_name, pos, icon))
    return 1


if __name__ == "__main__":
    sys.exit(main())
