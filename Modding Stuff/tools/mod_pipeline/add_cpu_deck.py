"""Test: a new vintage CPU opponent at the bottom of the list, with a real deck (notes/ai/cpu_ai_research_20261030.md).

Adds recipe 170 to deck_recipe_vintage.tbb (shared mod) and a last vintage row to achievement.tbb (fighters mod). AI 99 = the generic
AI, whose card table must hold the deck: run make_ai_table.py with the same deck first. Re-running replaces both.
The cards need vintage_td10_td11 + vintage_bt12 on, and the opponent only exists with fighters on: this is a test of the live
selection. The tables are not yet made per selection, so do this properly before a full preset build.

python -E make_ai_table.py revengers_fr
python -E add_cpu_deck.py          then quick_install.py --changed shared fighters
python -E add_cpu_deck.py --remove
"""
import json
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
TOOLS = HERE.parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool"), str(HERE.parents[1] / "sets" / "bt12" / "_data")]
import make_top_decks  # noqa: E402
import tbb  # noqa: E402

RECIPES = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe" / "deck_recipe_vintage.tbb"
ACHIEVEMENT = GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
BACKUP = HERE.parents[1] / "output" / "backups" / "before_cpu_test_20261030"
RECIPE = 170
CHARACTER = 50         # Ren Suzugamori: fan fighter (user, 2026-10-31). Eight fan fighters in the list crashed it; Chrono alone worked, and this keeps the list length
SLEEVE = 11            # his standard recipe 75
AI = 99
DECK = "revengers_fr"
CLAN = 5               # Shadow Paladin, as recipe 159 (TD10)
KEY_CARD = "TD10/001"
FIRST_VANGUARD = "BT12/023"


def card_ids():
    ids = {}
    for mod in ("vintage_td10_td11", "vintage_bt12"):
        for card in json.loads((GAME / "Modding Stuff" / "source" / "mods" / mod / "data" / "cards.json").read_text(encoding="utf-8-sig")):
            ids[card["card_number"]] = card["card_id"]
    return ids


def drop_recipe(recipes):
    ids = [struct.unpack_from("<H", r)[0] for r in recipes.sections[0].rows]
    if RECIPE in ids:
        at = ids.index(RECIPE)
        del recipes.sections[0].rows[at]
        del recipes.sections[at + 1]


def drop_opponent(rows):
    """Remove the recipe from every row: a row that held only it goes, a shared row just loses the slot."""
    for at in range(len(rows) - 1, -1, -1):
        fields = list(struct.unpack("<12H", rows[at]))
        if RECIPE in fields[7:11]:
            fields[7:11] = [0 if f == RECIPE else f for f in fields[7:11]]
            if any(fields[7:11]):
                rows[at] = struct.pack("<12H", *fields)
            else:
                del rows[at]


def main():
    remove = "--remove" in sys.argv
    if not BACKUP.exists():
        BACKUP.mkdir(parents=True)
        shutil.copyfile(RECIPES, BACKUP / RECIPES.name)
        shutil.copyfile(ACHIEVEMENT, BACKUP / ACHIEVEMENT.name)
    recipes = tbb.Tbb(RECIPES.read_bytes())
    drop_recipe(recipes)
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    drop_opponent(ach.sections[1].rows)
    if not remove:
        ids = card_ids()
        deck = [(ids[t.split(":")[0].replace("_", "/")], int(t.split(":")[1])) for t in make_top_decks.TOP[DECK][3].split()]
        if sum(n for _, n in deck) != 50:
            raise SystemExit("the deck is not 50 cards")
        row = struct.pack("<18H", RECIPE, 0, CLAN, ids[KEY_CARD], CHARACTER, SLEEVE, 88, 42, CHARACTER, ids[FIRST_VANGUARD],
                          0, 0, 0, 0, AI, CHARACTER << 8 | 1, CHARACTER, 0)
        recipes.sections[0].rows.append(row)
        recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
        ach.sections[1].rows.append(struct.pack("<12H", CHARACTER, 2, 0, 0, 0, 0, 0, 0, RECIPE, 0, 0, 0))
    RECIPES.write_bytes(recipes.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipe {RECIPE}: {make_top_decks.TOP[DECK][0]}, last vintage opponent = character {CHARACTER}")


if __name__ == "__main__":
    main()
