"""Matt (58, mod dd2_rp_fighters) on the STANDARD CPU list with Greedon Masques: sets/fighters/matt/deck.txt. Recipe 248, hard slot as Chrono, AI 99 (the
generic AI, whose card table must hold the deck: make_ai_table.py revengers_fr misaki_anime matt_greedon). A recipe's list is the main 50; the ride
deck is the row's four ride fields, as retail. The row goes into that mod's own achievement table, so he leaves the list when the mod is off; the
recipe itself stays in the shared table, where nothing reads it then. Re-running replaces it. Run after make_custom_fighter.py matt.

python -E -X utf8 add_cpu_matt.py [--remove]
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

STANDARD = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources" / "table" / "common" / "deck_recipe" / "deck_recipe_standard.tbb"
ACHIEVEMENT = GAME / "Modding Stuff" / "source" / "mods" / "dd2_rp_fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
CHARACTER, RECIPE, NATION, SLEEVE, AI = 58, 248, 2, 1, 99
KEY_CARD = "D-BT11/004"
RIDE = ("D-BT03/080", "D-BT03/078", "D-BT03/034", "D-BT03/003")      # G0 first vanguard .. G3


def main():
    remove = "--remove" in sys.argv
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_matt_"), str(GAME))
    standard = tbb.Tbb(STANDARD.read_bytes())
    ids = [struct.unpack_from("<H", r)[0] for r in standard.sections[0].rows]
    if RECIPE in ids:
        at = ids.index(RECIPE)
        del standard.sections[0].rows[at]
        del standard.sections[at + 1]
    ach = tbb.Tbb(ACHIEVEMENT.read_bytes())
    rows = ach.sections[1].rows
    row_at = next(k for k, r in enumerate(rows) if struct.unpack_from("<H", r)[0] == CHARACTER)
    fields = list(struct.unpack("<12H", rows[row_at]))
    fields[7:11] = [0, 0 if remove else RECIPE, 0, 0]
    rows[row_at] = struct.pack("<12H", *fields)
    if not remove:
        card = ai.deck_card_ids()
        deck = [(card[c], n) for c, n in ai.deck_file("matt_greedon") if n]
        if sum(n for _, n in deck) != 50:
            raise SystemExit(f"the deck is {sum(n for _, n in deck)} cards, not 50")
        standard.sections[0].rows.append(struct.pack("<18H", RECIPE, NATION, 0, card[KEY_CARD], CHARACTER, SLEEVE, 88, 42, CHARACTER,
                                                     *[card[c] for c in RIDE], 0, AI, CHARACTER << 8 | 1, CHARACTER, 0))
        standard.sections.insert(len(standard.sections[0].rows), tbb.Tbl(4, [struct.pack("<HH", c, n) for c, n in deck]))
    STANDARD.write_bytes(standard.build())
    ACHIEVEMENT.write_bytes(ach.build())
    print("removed" if remove else f"recipe {RECIPE}: Greedon Masques, standard CPU list = character {CHARACTER}")


if __name__ == "__main__":
    main()
