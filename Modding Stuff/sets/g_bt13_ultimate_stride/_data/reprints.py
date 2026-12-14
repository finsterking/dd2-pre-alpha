"""G-BT13 reprints of cards we already build (C3 builder A, 2026-11-26; same scheme as sets/g_rc01_revival_collection/_data/reprints.py): these cards keep the source's rows (printed + hidden), base, Japanese name and Japanese text; the G-BT13 English text, stats, rarity, illustrator and face are their own. Read by make_specs.py and hand_encodings.py.
"""
import json
from pathlib import Path

SETS = Path(__file__).resolve().parents[2]
AUTHOR = SETS.parent / "authors_repo" / "VGDD2-Fan-Mod" / "cards"

SET = "G-BT13"
# number -> (our set folder | "author:<folder>", source code)
SOURCE = {
    "032": ('g_bt04_soul_strike_against_the_supreme', 'G-BT04/027'),
    "040": ('g_tcb01_the_reckless_rampage', 'G-TCB01/033'),
    "044": ('g_bt03_sovereign_star_dragon', 'G-BT03/035'),
    "050": ('g_cb02_commander_of_the_incessant_waves', 'G-CB02/007'),
    "051": ('g_bt02_soaring_ascent_of_gale_and_blossom', 'G-BT02/031'),
    "108": ('g_cb02_commander_of_the_incessant_waves', 'G-CB02/024'),
}


def source_spec(num: str):
    """the source card's spec (dict) for <SET>/<num>, or None"""
    if num not in SOURCE:
        return None
    folder, code = SOURCE[num]
    if folder.startswith("author:"):
        paths = list((AUTHOR / folder[7:]).glob(f"{code.split('/')[1]}_*.json"))
    else:
        paths = [p for p in (SETS / folder / "cards").glob("*/*.json")
                 if json.loads(p.read_text(encoding="utf-8")).get("code") in (code, code + "EN")]
    paths = [p for p in paths if "_printing_of" not in json.loads(p.read_text(encoding="utf-8"))]
    assert len(paths) == 1, f"{SET}/{num}: source {folder} {code}: {paths}"
    return json.loads(paths[0].read_text(encoding="utf-8"))
