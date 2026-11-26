"""Misaki Tokura (57) on the vintage CPU list, three decks (user, 2026-11-10: "Misaki needs 2 more decks and to replace her oot with a
moon build ... a goddess of the full moon tsukuyomi deck a Omniscience Regalia, Minerva vintage deck and a Cosmic Regalia, CEO Yggdrasil
deck"). Lists from the 3DS games, in decks/top_misaki_<key>.txt:
  173 Tsukuyomi (her anime deck, Ride to Victory; replaced her Amaterasu anime deck, decks/top_misaki_anime.txt), easy (column 10)
  292 Minerva (Lock On Victory "Genesis 2"), normal (column 9)
  296 Yggdrasil (3DS G game Genesis Legion deck), hard (column 8)
Columns run hardest first (7 very hard ... 10 easy). Generic AI 99, whose card table must hold the decks (make_ai_table.py ...
misaki_tsukuyomi misaki_minerva misaki_yggdrasil); own_cpu_ai gives each its own file 6000 + recipe. Her row keeps its place on the
list (changed in place). Re-running replaces it.

python -E -X utf8 add_cpu_misaki.py [--remove]     then quick_install.py --changed shared fighters own_cpu_ai
"""
import struct
import sys
import tempfile

import add_cpu_deck as cpu
import make_ai_table as ai
import modtool
import tbb

CHARACTER, SLEEVE = 57, 11
# (recipe, deck file key, clan, key card, first vanguard, achievement column); clans: 3 Oracle Think Tank, 7 Genesis
DECKS = [(173, "misaki_tsukuyomi", 3, "BT03/006", "BT03/038", 10),
         (292, "misaki_minerva", 7, "BT14/005", "BT14/029", 9),
         (296, "misaki_yggdrasil", 7, "EB12/001", "EB12/016", 8)]


def main():
    remove = "--remove" in sys.argv
    recipes = tbb.Tbb(cpu.RECIPES.read_bytes())
    ach = tbb.Tbb(cpu.ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    for rid, *_ in DECKS:
        cpu.RECIPE = rid
        cpu.drop_recipe(recipes)
    at = next((k for k, r in enumerate(rows) if struct.unpack_from("<2H", r) == (CHARACTER, 2)), None)
    if remove:
        if at is not None:
            del rows[at]
    else:
        if at is None:
            rows.append(struct.pack("<12H", CHARACTER, 2, *[0] * 10))
            at = len(rows) - 1
        fields = list(struct.unpack("<12H", rows[at]))
        fields[7:11] = [0, 0, 0, 0]
        modtool.set_home(tempfile.mkdtemp(prefix="cpu_misaki_"), str(cpu.GAME))
        ids = ai.deck_card_ids()
        for k, (rid, key, clan, key_card, first, column) in enumerate(DECKS):
            deck = [(ids[code], n) for code, n in ai.deck_file(key)]
            if sum(n for _, n in deck) != 50:
                raise SystemExit(f"{key}: {sum(n for _, n in deck)} cards, not 50")
            recipes.sections[0].rows.append(struct.pack("<18H", rid, 0, clan, ids[key_card], CHARACTER, SLEEVE, 88, 42, CHARACTER,
                                                        ids[first], 0, 0, 0, 0, cpu.AI, CHARACTER << 8 | (k + 1), CHARACTER, 0))
            recipes.sections.insert(len(recipes.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
            fields[column] = rid
        rows[at] = struct.pack("<12H", *fields)
    cpu.RECIPES.write_bytes(recipes.build())
    cpu.ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else "Misaki (57): " + ", ".join(f"{rid} {key}" for rid, key, *_ in DECKS))


if __name__ == "__main__":
    main()
