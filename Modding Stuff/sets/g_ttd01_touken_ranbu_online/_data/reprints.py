"""G-TTD01 reprints of cards we already build (C3 builder A, 2026-11-26; same scheme as sets/g_rc01_revival_collection/_data/reprints.py): these cards keep the source's rows (printed + hidden), base, Japanese name and Japanese text; the G-TTD01 English text, stats, rarity, illustrator and face are their own. Read by make_specs.py and hand_encodings.py.
"""
import json
from pathlib import Path

SETS = Path(__file__).resolve().parents[2]
AUTHOR = SETS.parent / "authors_repo" / "VGDD2-Fan-Mod" / "cards"

SET = "G-TTD01"
# number -> (our set folder | "author:<folder>", source code)
SOURCE = {
    "004": ('g_tb01_touken_ranbu_online', 'G-TB01/027'),
    "005": ('g_tb01_touken_ranbu_online', 'G-TB01/011'),
    "006": ('g_tb01_touken_ranbu_online', 'G-TB01/016'),
    "009": ('g_tb01_touken_ranbu_online', 'G-TB01/019'),
    "010": ('g_tb01_touken_ranbu_online', 'G-TB01/032'),
    "013": ('g_tb01_touken_ranbu_online', 'G-TB01/036'),
    "014": ('g_tb01_touken_ranbu_online', 'G-TB01/037'),
    "015": ('g_tb01_touken_ranbu_online', 'G-TB01/038'),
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
