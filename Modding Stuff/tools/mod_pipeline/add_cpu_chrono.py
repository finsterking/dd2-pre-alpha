"""Chrono Shindou (47) on the STANDARD CPU list with his Dear Days 1 deck (user, 2026-11-01): D-SS03 Chronojet, in Dear Days 2's form. A recipe's
list is the main deck only, 50 cards, and the 4 ride cards come on top (all retail recipes). The Dear Days 1 list counted them inside the 50, so
they were doubled (5 Chronojet); without them it needs 4 more cards, and this is then the same list as retail recipe 31. Hard slot, as Ren. AI 98: the retail Chronojet script of recipe 31
(Stride rules for Nextage and Faterider), whose card table holds every card of this deck; user pointed out that retail AIs Stride. Also removes
the earlier vintage test (recipe 172). Re-running replaces it. Then quick_install.py --changed shared fighters.

python -E -X utf8 add_cpu_chrono.py [--remove]
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import tbb  # noqa: E402

GAME = HERE.parents[2]
RESOURCES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe"
ACHIEVEMENT = GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
CHARACTER, RECIPE, OLD_VINTAGE, NATION, SLEEVE, AI, KEY_CARD = 47, 247, 172, 2, 1, 98, 300
RIDE = (303, 302, 301, 300)
DECK = [(3, 300), (4, 2205), (3, 304), (4, 305), (2, 306), (4, 307), (4, 308), (2, 1014), (4, 310), (4, 254),
        (1, 1015), (4, 3168), (4, 1076), (3, 2240), (4, 3171), (4, 311), (4, 312)]


def drop_recipe(table, recipe):
    ids = [struct.unpack_from("<H", r)[0] for r in table.sections[0].rows]
    if recipe in ids:
        at = ids.index(recipe)
        del table.sections[0].rows[at]
        del table.sections[at + 1]


def main():
    remove = "--remove" in sys.argv
    vintage_path, standard_path = RESOURCES / "deck_recipe_vintage.tbb", RESOURCES / "deck_recipe_standard.tbb"
    vintage, standard = tbb.Tbb(vintage_path.read_bytes()), tbb.Tbb(standard_path.read_bytes())
    drop_recipe(vintage, OLD_VINTAGE)
    drop_recipe(standard, RECIPE)
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    for at in range(len(rows) - 1, -1, -1):
        f = list(struct.unpack("<12H", rows[at]))
        if f[0] != CHARACTER:
            continue
        if f[1] == 2:                  # the vintage test's own row
            del rows[at]
        else:                          # the standard row stays at position character - 1, as the deck accessory check reads it
            f[7:11] = [0, 0 if remove else RECIPE, 0, 0]
            rows[at] = struct.pack("<12H", *f)
    if not remove:
        if sum(n for n, _ in DECK) != 58:
            raise SystemExit("the deck is not 50 + 8 G units")
        standard.sections[0].rows.append(struct.pack("<18H", RECIPE, NATION, 0, KEY_CARD, CHARACTER, SLEEVE, 88, 42, CHARACTER, *RIDE, 0, AI,
                                                     CHARACTER << 8 | 1, CHARACTER, 0))
        standard.sections.insert(len(standard.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for n, c in DECK]))
    vintage_path.write_bytes(vintage.build())
    standard_path.write_bytes(standard.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipe {RECIPE} on the standard list; vintage test gone")


if __name__ == "__main__":
    main()
