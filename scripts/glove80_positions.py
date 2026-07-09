"""
Position-name mapping for the Glove80's 80-key layout, matching the order
Layout Editor JSON exports use for each layer's flat binding array (index 0-79),
and matching the POS_LH_*/POS_RH_* macros auto-generated in exported .keymap files.

LH/RH = left/right half. C1-C6 = columns (C1 innermost/index-side, C6 outermost/
pinky-side). R1-R6 = rows (R1 top). T1-T6 = thumb cluster keys.
"""

POSITION_NAMES = [
    "LH_C6R1", "LH_C5R1", "LH_C4R1", "LH_C3R1", "LH_C2R1",
    "RH_C2R1", "RH_C3R1", "RH_C4R1", "RH_C5R1", "RH_C6R1",
    "LH_C6R2", "LH_C5R2", "LH_C4R2", "LH_C3R2", "LH_C2R2", "LH_C1R2",
    "RH_C1R2", "RH_C2R2", "RH_C3R2", "RH_C4R2", "RH_C5R2", "RH_C6R2",
    "LH_C6R3", "LH_C5R3", "LH_C4R3", "LH_C3R3", "LH_C2R3", "LH_C1R3",
    "RH_C1R3", "RH_C2R3", "RH_C3R3", "RH_C4R3", "RH_C5R3", "RH_C6R3",
    "LH_C6R4", "LH_C5R4", "LH_C4R4", "LH_C3R4", "LH_C2R4", "LH_C1R4",
    "RH_C1R4", "RH_C2R4", "RH_C3R4", "RH_C4R4", "RH_C5R4", "RH_C6R4",
    "LH_C6R5", "LH_C5R5", "LH_C4R5", "LH_C3R5", "LH_C2R5", "LH_C1R5",
    "LH_T1", "LH_T2", "LH_T3", "RH_T3", "RH_T2", "RH_T1",
    "RH_C1R5", "RH_C2R5", "RH_C3R5", "RH_C4R5", "RH_C5R5", "RH_C6R5",
    "LH_C6R6", "LH_C5R6", "LH_C4R6", "LH_C3R6", "LH_C2R6",
    "LH_T4", "LH_T5", "LH_T6", "RH_T6", "RH_T5", "RH_T4",
    "RH_C2R6", "RH_C3R6", "RH_C4R6", "RH_C5R6", "RH_C6R6",
]

assert len(POSITION_NAMES) == 80, f"expected 80 positions, got {len(POSITION_NAMES)}"

POSITION_INDEX = {name: i for i, name in enumerate(POSITION_NAMES)}


def format_binding(b):
    """Render a binding object as readable ZMK-ish text, e.g. '&kp LG(SPACE)'."""
    v = b["value"]
    params = b.get("params", [])
    if not params:
        return v
    parts = []
    for p in params:
        pv = p["value"]
        pparams = p.get("params", [])
        if pparams:
            pv += "(" + ",".join(format_binding(pp) for pp in pparams) + ")"
        parts.append(str(pv))
    return v + " " + " ".join(parts)
