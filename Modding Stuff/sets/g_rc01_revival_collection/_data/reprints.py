"""G-RC01 reprints of cards we already build (C3 builder A, 2026-11-25). G-RC01 is an EN-only release: 41 of its 50 cards
are reprints of a card that already has a spec in one of our set folders (promos, BT13-BT15, G sets) or in the author's
BT10 (authors_repo; the author's stuff first). Those keep the source's rows (printed abilities + hidden rows), base,
Japanese name and Japanese text; the G-RC01 English text, stats, rarity, illustrator and face are its own.
Game cards (BT03/003 ...) are make_specs' "_reprint" (apply_preview takes every row of the game card).
Read by make_specs.py (names, JP text, base) and hand_encodings.py (rows).
"""
import json
from pathlib import Path

SETS = Path(__file__).resolve().parents[2]
AUTHOR = SETS.parent / "authors_repo" / "VGDD2-Fan-Mod" / "cards"

# G-RC01 number -> (our set folder | "author:<folder>", source code)
SOURCE = {
    "002": ("pr06_vintage_promos", "PR/0480"), "003": ("g_bt03_sovereign_star_dragon", "G-BT03/003"),
    "004": ("bt14", "BT14/005"), "006": ("author:bt10", "BT10/007"), "007": ("g_eb01_cosmic_roar", "G-EB01/003"),
    "008": ("bt13", "BT13/007"), "009": ("g_bt03_sovereign_star_dragon", "G-BT03/010"), "011": ("bt13", "BT13/016"),
    "012": ("g_bt02_soaring_ascent_of_gale_and_blossom", "G-BT02/006"), "014": ("pr06_vintage_promos", "PR/0397"),
    "015": ("bt15", "BT15/011"), "016": ("bt14", "BT14/003"), "017": ("pr06_vintage_promos", "PR/0396"),
    "018": ("g_fc01_g_fighters_collection_2015", "G-FC01/030"), "021": ("author:bt10", "BT10/008"),
    "022": ("author:bt10", "BT10/019"), "024": ("pr06_vintage_promos", "PR/0482"),
    "025": ("g_bt05_moonlit_dragonfang", "G-BT05/022"), "026": ("pr06_vintage_promos", "PR/0481"), "027": ("bt15", "BT15/019"),
    "029": ("pr06_vintage_promos", "PR/0374"), "030": ("pr06_vintage_promos", "PR/0393"), "031": ("pr06_vintage_promos", "MB/045"),
    "032": ("pr06_vintage_promos", "MB/041"), "033": ("pr06_vintage_promos", "PR/0379"), "034": ("pr_vintage_promos", "PR/0235"),
    "035": ("pr05_vintage_promos", "PR/0212"), "036": ("pr05_vintage_promos", "PR/0215"), "037": ("pr06_vintage_promos", "MB/040"),
    "038": ("pr06_vintage_promos", "MB/046"), "039": ("pr06_vintage_promos", "PR/0433"), "040": ("pr06_vintage_promos", "PR/0432"),
    "041": ("pr06_vintage_promos", "PR/0392"), "042": ("bt13", "BT13/037"), "043": ("pr06_vintage_promos", "PR/0445"),
    "044": ("pr06_vintage_promos", "MB/047"), "045": ("pr06_vintage_promos", "MB/048"), "046": ("pr06_vintage_promos", "PR/0443"),
    "047": ("bt13", "BT13/038"), "049": ("pr06_vintage_promos", "PR/0447"), "050": ("pr04_vintage_promos", "PR/0236"),
}


def source_spec(num: str):
    """the source card's spec (dict) for G-RC01/<num>, or None"""
    if num not in SOURCE:
        return None
    folder, code = SOURCE[num]
    if folder.startswith("author:"):
        paths = list((AUTHOR / folder[7:]).glob(f"{code.split('/')[1]}_*.json"))
    else:
        paths = [p for p in (SETS / folder / "cards").glob("*/*.json")
                 if json.loads(p.read_text(encoding="utf-8")).get("code") in (code, code + "EN")]
    paths = [p for p in paths if "_printing_of" not in json.loads(p.read_text(encoding="utf-8"))]
    assert len(paths) == 1, f"G-RC01/{num}: source {folder} {code}: {paths}"
    return json.loads(paths[0].read_text(encoding="utf-8"))
