"""Hao (60, mod dd2_rp_fighters) on the STANDARD CPU list with Cloudwater Flitfoot Stealth Rogue, Shojodoji (user, 2026-11-05: "for hao
its Shojodoji"). Deck: sets/fighters/hao/deck_shojodoji.txt (50 main + ride deck as count 0), recipe 295,
Normal column (9). Generic AI 99, whose card table must hold the deck (make_ai_table.py ... hao_shojodoji). The recipe goes into the
shared standard table as add_cpu_harvey.py does; the row into this mod's achievement table (field 1 = 1 = standard). Difficulty columns run
hardest first (7 very hard, 8 hard, 9 normal, 10 easy). Re-running replaces it.

python -E -X utf8 add_cpu_hao.py [--remove]
"""
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import make_ai_table as ai  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

TABLES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe"
ACHIEVEMENT = GAME / "Modding Stuff" / "source" / "mods" / "dd2_rp_fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
CHARACTER, AI, COLUMN = 60, 99, 9
RECIPE, DECK, NATION, SLEEVE, KEY = 295, "hao_shojodoji", 1, 1, "DZ-BT03/001"               # nation 1 = Dragon Empire
RIDE = ("D-BT08/060", "D-BT08/058", "D-BT08/055", "DZ-BT03/001")                            # G0 first vanguard .. G3


def drop(recipes, rid):
    ids = [struct.unpack_from("<H", r)[0] for r in recipes.sections[0].rows]
    if rid in ids:
        at = ids.index(rid)
        del recipes.sections[0].rows[at]
        del recipes.sections[at + 1]


def main():
    remove = "--remove" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_hao_"), str(GAME))
    standard = tbb.Tbb((TABLES / "deck_recipe_standard.tbb").read_bytes())
    drop(standard, RECIPE)
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    at = next((k for k, r in enumerate(rows) if struct.unpack_from("<2H", r) == (CHARACTER, 1)), None)
    if at is None:
        rows.append(struct.pack("<12H", CHARACTER, 1, *[0] * 10))
        at = len(rows) - 1
    f = list(struct.unpack("<12H", rows[at]))
    f[7:11] = [0, 0, 0, 0]
    if not remove:
        f[COLUMN] = RECIPE
        card = ai.deck_card_ids()
        deck = [(card[c], n) for c, n in ai.deck_file(DECK) if n]
        if sum(n for _, n in deck) != 50:
            raise SystemExit(f"{DECK}: {sum(n for _, n in deck)} cards, not 50")
        standard.sections[0].rows.append(struct.pack("<18H", RECIPE, NATION, 0, card[KEY], CHARACTER, SLEEVE, 88, 42, CHARACTER,
                                                      *[card[c] for c in RIDE], 0, AI, CHARACTER << 8 | 1, CHARACTER, 0))
        standard.sections.insert(len(standard.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
    rows[at] = struct.pack("<12H", *f)
    (TABLES / "deck_recipe_standard.tbb").write_bytes(standard.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipe {RECIPE} (Cloudwater Flitfoot Shojodoji, standard): character {CHARACTER}, Normal")


if __name__ == "__main__":
    main()
