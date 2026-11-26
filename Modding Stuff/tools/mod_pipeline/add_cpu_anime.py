"""Anime / EX fighters on the vintage CPU list (user 2026-11-18: "Anime fighters first"; ideas in
notes/ai/cpu_deck_ideas_20261118.md). Each fighter gets a NEW vintage row at the end of the list with its decks from
decks/top_<key>.txt: the anime deck from the 3DS games + an updated / tournament list. Same recipe layout as add_cpu_misaki.py.
Generic AI 99, whose card table must hold the decks (make_ai_table.py ... + these keys, last); own_ai.py gives each its own
file 6000 + recipe. Columns run hardest first (7 very hard ... 10 easy). Recipe ids 720+ (RP fighters use 700-710).
Re-running replaces the rows and recipes.

python -E -X utf8 add_cpu_anime.py [--remove]     (build_rp_fighters.py runs it, then quick_install)
"""
import struct
import sys
import tempfile

import add_cpu_deck as cpu
import make_ai_table as ai
import modtool
import tbb

SLEEVE = 11
# character: [(recipe, deck file key, clan, key card, first vanguard, column)]; clans as vgsim/textcheck.CLANS
FIGHTERS = {
    69: [(720, "leon_maelstrom", 22, "BT08/005", "BT08/093", 9),     # Leon Soryu: Maelstrom (Ride to Victory), normal
         (721, "tetra_drive_sg", 22, "BT13/008", "BT13/098", 8)],    # Tetra-drive (TL2014 SG winner), hard
}
DECK_KEYS = [d[1] for decks in FIGHTERS.values() for d in decks]    # for make_ai_table.py


def main():
    remove = "--remove" in sys.argv
    recipes = tbb.Tbb(cpu.RECIPES.read_bytes())
    ach = tbb.Tbb(cpu.ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    for decks in FIGHTERS.values():
        for rid, *_ in decks:
            cpu.RECIPE = rid
            cpu.drop_recipe(recipes)
    rows[:] = [r for r in rows if struct.unpack_from("<2H", r) not in {(c, 2) for c in FIGHTERS}]
    if not remove:
        modtool.set_home(tempfile.mkdtemp(prefix="cpu_anime_"), str(cpu.GAME))
        ids = ai.deck_card_ids()
        for chara, decks in FIGHTERS.items():
            fields = [chara, 2] + [0] * 10
            for k, (rid, key, clan, key_card, first, column) in enumerate(decks):
                deck = [(ids[code], n) for code, n in ai.deck_file(key)]
                if sum(n for _, n in deck) != 50:
                    raise SystemExit(f"{key}: {sum(n for _, n in deck)} cards, not 50")
                recipes.sections[0].rows.append(struct.pack("<18H", rid, 0, clan, ids[key_card], chara, SLEEVE, 88, 42, chara,
                                                            ids[first], 0, 0, 0, 0, cpu.AI, chara << 8 | (k + 1), chara, 0))
                recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
                fields[column] = rid
            rows.append(struct.pack("<12H", *fields))
    cpu.RECIPES.write_bytes(recipes.build())
    cpu.ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else "; ".join(f"{c}: " + ", ".join(f"{d[0]} {d[1]}" for d in ds) for c, ds in FIGHTERS.items()))


if __name__ == "__main__":
    main()
