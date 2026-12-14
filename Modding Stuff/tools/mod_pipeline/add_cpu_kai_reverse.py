"""Reverse Kai (61, mod fighters since 2026-11-07; was dd2_rp_fighters) on the VINTAGE CPU list (user, 2026-11-03: "make reverse kai with chaos breaker as his normal deck a
vermilion blood deck as his easy"). Normal = decks/top_kai_reverse_chaos.txt (Kai's Chaos Breaker deck from Lock On Victory), recipe 290; easy =
decks/top_kai_reverse_vermillion.txt (his anime Narukami deck from Ride to Victory), recipe 291 (high ids: trial decks take the next free one). Generic AI 99, whose card table must hold both
decks (make_ai_table.py ... kai_reverse_chaos kai_reverse_vermillion). The recipes go into the shared vintage table as add_cpu_misaki.py's,
the row into this mod's achievement table as add_cpu_matt.py's: difficulty columns run hardest first (7 very hard, 8 hard, 9 normal, 10 easy).
Re-running replaces both. Run after make_custom_fighter.py (it makes the row).

python -E -X utf8 add_cpu_kai_reverse.py [--remove]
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

VINTAGE = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe" / "deck_recipe_vintage.tbb"
ACHIEVEMENT = GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
CHARACTER, SLEEVE, AI = 61, 11, 99
# (recipe, deck file key, clan, key card, first vanguard, achievement column)
DECKS = [(290, "kai_reverse_chaos", 15, "BT13/007", "BT12/071", 9),         # Link Joker, normal
         (291, "kai_reverse_vermillion", 12, "BT09/008", "BT06/094", 10)]   # Narukami, easy: WC2013 Malaysia champion list (2026-11-05)


def drop(recipes, rid):
    ids = [struct.unpack_from("<H", r)[0] for r in recipes.sections[0].rows]
    if rid in ids:
        at = ids.index(rid)
        del recipes.sections[0].rows[at]
        del recipes.sections[at + 1]


def main():
    remove = "--remove" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_kai_"), str(GAME))
    recipes = tbb.Tbb(VINTAGE.read_bytes())
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    # make_custom_fighter.py makes his STANDARD row (field 1 = 1); with recipes there he sat on the Standard list (user, 2026-11-03).
    # Vintage opponents have their own row with field 1 = 2 (Ren's, Misaki's): his recipes go there, the standard row stays empty.
    for k, r in enumerate(rows):
        f = list(struct.unpack("<12H", r))
        if f[0] == CHARACTER and f[1] == 1:
            f[7:11] = [0, 0, 0, 0]
            rows[k] = struct.pack("<12H", *f)
    at = next((k for k, r in enumerate(rows) if struct.unpack_from("<2H", r) == (CHARACTER, 2)), None)
    if at is None:
        rows.append(struct.pack("<12H", CHARACTER, 2, *[0] * 10))
        at = len(rows) - 1
    fields = list(struct.unpack("<12H", rows[at]))
    fields[7:11] = [0, 0, 0, 0]
    card = None if remove else ai.deck_card_ids()
    for k, (rid, key, clan, key_card, first, column) in enumerate(DECKS):
        drop(recipes, rid)
        if remove:
            continue
        deck = [(card[c], n) for c, n in ai.deck_file(key)]
        if sum(n for _, n in deck) != 50:
            raise SystemExit(f"{key}: {sum(n for _, n in deck)} cards, not 50")
        recipes.sections[0].rows.append(struct.pack("<18H", rid, 0, clan, card[key_card], CHARACTER, SLEEVE, 88, 42, CHARACTER,
                                                    card[first], 0, 0, 0, 0, AI, CHARACTER << 8 | (k + 1), CHARACTER, 0))
        recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
        fields[column] = rid
    rows[at] = struct.pack("<12H", *fields)
    VINTAGE.write_bytes(recipes.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipes 290 (Chaos Breaker, normal) and 291 (Vermillion, easy): character {CHARACTER} on the vintage CPU list")


if __name__ == "__main__":
    main()
