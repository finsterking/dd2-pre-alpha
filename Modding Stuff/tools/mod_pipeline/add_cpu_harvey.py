"""Harvey (62, mod dd2_rp_fighters) on BOTH CPU lists (user, 2026-11-05: "for his standard deck wants Alestiel and for his vintage deck
wants dungaree"). Standard: sets/fighters/harvey/deck_alestiel.txt (50 main + ride deck as count 0), recipe 249. Vintage:
decks/top_harvey_dungaree.txt, recipe 293 (292 was taken; trial decks take max+1). Both on the Normal column (9). Generic AI 99, whose card
table must hold both decks (make_ai_table.py ... harvey_alestiel harvey_dungaree). Recipes go into the shared tables as add_cpu_matt.py /
add_cpu_kai_reverse.py; the rows into this mod's achievement table: his standard row (field 1 = 1, made by make_custom_fighter.py) and a
vintage row (field 1 = 2). Difficulty columns run hardest first (7 very hard, 8 hard, 9 normal, 10 easy). Re-running replaces both.

python -E -X utf8 add_cpu_harvey.py [--remove]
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
CHARACTER, AI, COLUMN = 62, 99, 9
STD = dict(recipe=249, deck="harvey_alestiel", nation=6, sleeve=1, key="D-SS05/FFR07",
           ride=("D-LBT01/SP42", "D-LBT01/082", "D-LBT01/SP40", "D-SS05/FFR07"))     # G0 first vanguard .. G3: the user's own deck (2026-11-05)
VIN = dict(recipe=293, deck="harvey_dungaree", clan=12, sleeve=11, key="BT12/004", first="BT12/029")


def drop(recipes, rid):
    ids = [struct.unpack_from("<H", r)[0] for r in recipes.sections[0].rows]
    if rid in ids:
        at = ids.index(rid)
        del recipes.sections[0].rows[at]
        del recipes.sections[at + 1]


def add(recipes, row, deck):
    recipes.sections[0].rows.append(row)
    recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))


def row_of(rows, regulation):
    at = next((k for k, r in enumerate(rows) if struct.unpack_from("<2H", r) == (CHARACTER, regulation)), None)
    if at is None:
        rows.append(struct.pack("<12H", CHARACTER, regulation, *[0] * 10))
        at = len(rows) - 1
    return at


def main():
    remove = "--remove" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_harvey_"), str(GAME))
    standard = tbb.Tbb((TABLES / "deck_recipe_standard.tbb").read_bytes())
    vintage = tbb.Tbb((TABLES / "deck_recipe_vintage.tbb").read_bytes())
    drop(standard, STD["recipe"])
    drop(vintage, VIN["recipe"])
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    for regulation, rid in ((1, STD["recipe"]), (2, VIN["recipe"])):
        at = row_of(rows, regulation)
        f = list(struct.unpack("<12H", rows[at]))
        f[7:11] = [0, 0, 0, 0]
        if not remove:
            f[COLUMN - 0] = rid
        rows[at] = struct.pack("<12H", *f)
    if not remove:
        card = ai.deck_card_ids()
        deck = [(card[c], n) for c, n in ai.deck_file(STD["deck"]) if n]
        if sum(n for _, n in deck) != 50:
            raise SystemExit(f"{STD['deck']}: {sum(n for _, n in deck)} cards, not 50")
        add(standard, struct.pack("<18H", STD["recipe"], STD["nation"], 0, card[STD["key"]], CHARACTER, STD["sleeve"], 88, 42, CHARACTER,
                                  *[card[c] for c in STD["ride"]], 0, AI, CHARACTER << 8 | 1, CHARACTER, 0), deck)
        deck = [(card[c], n) for c, n in ai.deck_file(VIN["deck"])]
        if sum(n for _, n in deck) != 50:
            raise SystemExit(f"{VIN['deck']}: {sum(n for _, n in deck)} cards, not 50")
        add(vintage, struct.pack("<18H", VIN["recipe"], 0, VIN["clan"], card[VIN["key"]], CHARACTER, VIN["sleeve"], 88, 42, CHARACTER,
                                 card[VIN["first"]], 0, 0, 0, 0, AI, CHARACTER << 8 | 2, CHARACTER, 0), deck)
    (TABLES / "deck_recipe_standard.tbb").write_bytes(standard.build())
    (TABLES / "deck_recipe_vintage.tbb").write_bytes(vintage.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipes {STD['recipe']} (Alestiel, standard) and {VIN['recipe']} (Dungaree, vintage): character {CHARACTER}, Normal")


if __name__ == "__main__":
    main()
