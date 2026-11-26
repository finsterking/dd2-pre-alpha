"""Play test decks for TD12 / EB07 / EB08 -> Modding Stuff/decks/. Each one holds the cards whose encodings need testing
(notes/sets/eb07_eb08_td12_20261031.md); "test" is written on top of the list. Own lists, not tournament decks.
Then: "Vintage Decks.cmd" --only eb0* and --only td12*

python -E -X utf8 make_test_decks.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parents[2] / "decks"
sys.path.insert(0, str(HERE.parents[2] / "tools" / "deck_import"))
import decklog_import as dl  # noqa: E402

LISTS = {
    "eb08_galaxy_blau": ("EB08 Galaxy Blau", "EB08/028",
        "Ride Blaujunger > Blaupanzer > Blaukluger > Stern > Galaxy. Test: Galaxy column stand on a Blau hit (limit break), Mars and "
        "Flower Ray stand + 5000 on a Blau vanguard hit, Blade Arm boost (soul blast 1), Blau Dunkelheit perfect guard.",
        "1 EB08/028, 4 EB08/033, 4 EB08/034, 4 EB08/031, 4 EB08/029, 4 EB08/026, 4 EB08/008, 3 EB08/007, 3 EB08/027, "
        "4 EB08/014, 4 EB08/006, 3 EB08/012, 4 EB08/002, 4 EB08/005"),
    "eb08_mond_pluto": ("EB08 Mond Pluto", "EB08/016",
        "Ride Pluto onto Mond for its ride skill. Test: Mond +10000 and CB1 stand all Nova Grappler rear-guards, Pluto CB3 stand up to "
        "two, Morgenrot look at three on a Blau hit.",
        "1 EB08/016, 4 EB08/033, 4 EB08/034, 4 EB08/032, 4 EB08/030, 4 EB08/008, 4 EB08/007, 3 EB08/015, 3 EB08/027, "
        "4 EB08/006, 4 EB08/011, 3 EB08/012, 4 EB08/003, 4 EB08/017"),
    "eb08_immortal_asura": ("EB08 Immortal Asura", "EB08/035",
        "Test: Immortal drive check a grade 3 Nova Grappler, then at the end of that battle CB2 + discard two to stand vanguard and a "
        "rear-guard, +10000. Daredevil and Bear Down +3000 whenever a Nova Grappler stands in the battle phase.",
        "4 EB08/035, 4 EB08/033, 4 EB08/029, 4 EB08/031, 4 EB08/008, 4 EB08/024, 3 EB08/021, 3 EB08/023, "
        "4 EB08/013, 4 EB08/020, 4 EB08/011, 4 EB08/001, 4 EB08/004"),
    "eb07_battle_sister": ("EB07 Battle Sisters", "EB07/015",
        "Test: Parfait +3000 and draw on hit with four or more in hand, its CB2 and Monaka's CB2 only take Battle Sister cards from "
        "damage, Monaka look at five, Cocotte, Caramel end of turn return, Lemonade flips two, Tetra Magus perfect guard.",
        "1 EB07/015, 4 EB07/033, 4 EB07/029, 4 EB07/031, 4 EB07/032, 4 EB07/007, 4 EB07/023, 3 EB07/025, 3 EB07/027, "
        "4 EB07/005, 4 EB07/012, 3 EB07/018, 4 EB07/002, 4 EB07/003"),
    "eb07_magus": ("EB07 Magus", "EB07/015",
        "Ride Hexagonal onto Hexagonal or Cylindre onto it for the ride skill. Test: Hexagonal look at three + 10000, Briolette draws "
        "and goes to the top of the deck, Stellar (always flips a damage: no name declaring), Crescent does nothing yet.",
        "1 EB07/015, 4 EB07/035, 4 EB07/034, 4 EB07/030, 4 EB07/032, 4 EB07/007, 4 EB07/014, 3 EB07/024, 3 EB07/022, "
        "4 EB07/004, 4 EB07/011, 3 EB07/006, 4 EB07/001, 4 EB07/016"),
    "td12_trial_deck": ("TD12 Trial Deck", "TD12/013",
        "The real 50-card trial deck, as sold in the shop.",
        "1 TD12/001, 2 TD12/002, 4 TD12/003, 4 TD12/004, 1 TD12/005, 1 TD12/006, 4 TD12/007, 2 TD12/008, 4 TD12/009, 4 TD12/010, "
        "2 TD12/011, 4 TD12/012, 1 TD12/013, 4 TD12/014, 4 TD12/015, 4 TD12/016, 4 TD12/017"),
    "td12_daikaiser_x4": ("TD12 Daikaiser x4", "TD12/013",
        "Ride Daiyusha onto Daikaiser with four damage. Test: Daikaiser CB1 +10000/+1 critical, then a grade 3 drive check retires a "
        "guardian and cancels 'cannot be hit' (try it against a perfect guard). Kaizard ride +5000, Daibrave in soul.",
        "1 TD12/013, 4 TD12/014, 4 TD12/015, 4 TD12/016, 4 TD12/017, 4 BT04/014, 4 TD12/011, 3 TD12/010, 3 TD12/012, "
        "4 TD12/004, 4 TD12/006, 3 TD12/007, 4 TD12/001, 4 TD12/002"),
}


def main():
    db = dl.CardDB(dl.GAME_DEFAULT)
    for key, (name, first, test, cards) in LISTS.items():
        lines = [f"# {test}", f"name: {name}", f"first: {first}"]
        total = 0
        for item in cards.split(", "):
            count, code = item.split()
            total += int(count)
            lines.append(f"{count} {code}   # {db.by_code[code].name}")
        if total != 50:
            raise SystemExit(f"{key}: {total} cards")
        (DECKS / f"{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(LISTS)} lists written")


if __name__ == "__main__":
    main()
