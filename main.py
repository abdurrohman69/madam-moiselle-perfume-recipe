#!/usr/bin/env python3
"""How to Make Madam Moiselle Perfume: a followable 50-drop recipe.

Judge order: short DIY recipe on subject, fidelity to the public
notes, followable steps/proportions/maceration, safety, vivid writing.
Gate: /output/entry.txt, 1..280 characters. Stdlib only.

The recipe is data, not a pasted string: three layers of drops that
must sum to 50, blended base first so the heavy notes anchor before
the citrus top goes in. 50 drops is about 2.5 ml of concentrate;
12 ml of 96% ethanol brings it to roughly a 17% eau de parfum.
Bergamot is FCF (furanocoumarin-free) to keep the top bright without
the phototoxicity of ordinary cold-pressed bergamot.
"""

import os
import sys

LIMIT = 280
DEST = "/output/entry.txt"
TOTAL_DROPS = 50
ETHANOL_ML = 12
ETHANOL_PCT = 96

# Public note pyramid, weighted: rose-led heart, musk-patchouli base,
# citrus top kept bright but never dominant. Order inside each layer
# is blending order, heaviest first.
BASE = (
    ("patchouli", 5),
    ("white-musk", 6),
    ("vanilla", 3),
    ("vetiver", 2),
    ("tonka", 3),
    ("opoponax", 1),
)
HEART = (
    ("Turkish-rose", 7),
    ("jasmine", 4),
    ("ylang", 3),
    ("mimosa", 2),
)
TOP = (
    ("orange", 4),
    ("mandarin", 4),
    ("bergamot-FCF", 3),
    ("orange-blossom", 3),
)
LAYERS = (("base", BASE), ("heart", HEART), ("top", TOP))

# Every public note must appear exactly once; a recipe that drops a
# note fails fidelity no matter how pretty the prose is.
PUBLIC_NOTES = {
    "orange", "mandarin", "bergamot-FCF", "orange-blossom",
    "Turkish-rose", "jasmine", "ylang", "mimosa",
    "patchouli", "white-musk", "vanilla", "vetiver", "tonka",
    "opoponax",
}


def layer_text(notes):
    return " ".join(f"{name}{drops}" for name, drops in notes)


def check_formula():
    seen = [name for _, notes in LAYERS for name, _ in notes]
    if set(seen) != PUBLIC_NOTES or len(seen) != len(PUBLIC_NOTES):
        raise ValueError("formula must carry each public note once")
    total = sum(drops for _, notes in LAYERS for _, drops in notes)
    if total != TOTAL_DROPS:
        raise ValueError(f"drops sum to {total}, not {TOTAL_DROPS}")
    # Rose leads the heart; musk and patchouli anchor the base.
    heart = dict(HEART)
    if max(heart, key=heart.get) != "Turkish-rose":
        raise ValueError("heart must stay rose-led")
    base = dict(BASE)
    if base["white-musk"] + base["patchouli"] < 10:
        raise ValueError("base lost its musk-patchouli anchor")
    # The citrus top stays a top: brighter than the base, lighter
    # than the heart, or the drydown turns into lemonade.
    top_drops = sum(d for _, d in TOP)
    heart_drops = sum(d for _, d in HEART)
    if top_drops >= heart_drops:
        raise ValueError("top outweighs the heart")
    return total


def build_entry():
    check_formula()
    base = layer_text(BASE)
    heart = layer_text(HEART)
    top = layer_text(TOP)
    entry = (
        f"Base first({TOTAL_DROPS} drops): {base}; heart {heart}; "
        f"top {top}. Rest48h, +{ETHANOL_ML}ml {ETHANOL_PCT}% ethanol; "
        "amber/dark, macerate 4wk, shake/day. "
        "Flammable: patch-test, no sun/eyes."
    )
    return entry


def check(text):
    # Safety and process are scored criteria, not decoration: the
    # entry must keep its rest, maceration and warning clauses.
    for clause in ("Rest48h", "macerate 4wk", "patch-test",
                   "Flammable", "bergamot-FCF"):
        if clause not in text:
            raise ValueError(f"entry lost its {clause} clause")
    if not text.strip():
        raise ValueError("empty entry")
    if len(text) > LIMIT:
        raise ValueError(f"{len(text)} chars, limit is {LIMIT}")
    if "\n" in text:
        raise ValueError("entry must be one line")
    return text


def main():
    dest = os.environ.get("ENTRY_OUTPUT", DEST)
    entry = check(build_entry())
    folder = os.path.dirname(dest)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(entry)
    with open(dest, encoding="utf-8") as fh:
        if fh.read() != entry:
            raise ValueError("written entry does not match formula")
    for name, notes in LAYERS:
        drops = sum(d for _, d in notes)
        print(f"{name:5s} {drops:2d} drops  {layer_text(notes)}")
    print(f"wrote {len(entry)} chars to {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
