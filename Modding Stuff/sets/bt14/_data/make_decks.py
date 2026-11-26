"""Decks for testing BT14 -> Modding Stuff/decks/bt14_*.txt (then "Vintage Decks.cmd", or tools/deck_import/vintage_decks.py
--only "bt14_*", adds them to the game).

No 2014 tournament list fits: the official lists with BT14 cards (recipes.json in sets/bt13/_data) all need EB09 or BT15, which
the game does not have. So these are my builds from the game's pool (pool.py > pool.txt), one or two per BT14 clan, each meant
to put the new cards on the field (and the ones in notes/sets/bt14_20261103.md "Test these first"), not to be the strongest list.
Grades 8 / 11 / 14 / 17 with 16 triggers (4 heal).

python -E -X utf8 make_decks.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parents[2] / "decks"
sys.path.insert(0, str(HERE.parents[2] / "tools" / "deck_import"))
import decklog_import as dl  # noqa: E402
import vintage_decks as vd  # noqa: E402

RP_TRIGGERS = [(4, "BT14/050"), (4, "BT14/051"), (4, "BT14/052"), (4, "BT14/053")]
GP_TRIGGERS = [(4, "TD08/014"), (4, "TD08/015"), (4, "BT14/064"), (4, "BT14/065")]

# file: (deck name <= 21 chars, first vanguard, about, [(count, code)])
DECKS_BT14 = {
    "bt14_ashlei_reverse": ("Ashlei Reverse", "BT14/049",
        "Royal Paladin. Ride Pure Heart Ashlei first for Reverse's +2000; at four damage Reverse locks a Jewel Knight, retires a front "
        "row rear-guard and calls a Jewel Knight. Tilda searches on the ride, Miranda and Heloise want Jewel Knights out.",
        [(4, "BT14/001"), (2, "BT10/001"), (2, "BT14/043"), (4, "BT14/010"), (4, "BT14/022"), (3, "BT14/045"), (4, "BT14/011"),
         (3, "BT14/048"), (3, "BT14/047"), (4, "BT10/023"), (1, "BT14/049"), *RP_TRIGGERS]),
    "bt14_sanctuary_of_light": ("Sanctuary of Light", "BT14/023",
        "Royal Paladin ride chain: Planet Lancer -> Little Storm -> Determinator -> Planetal Dragon. Little Storm superior rides "
        "Determinator from the deck when a grade 2 rides it; Planetal Dragon gives every Sanctuary of Light +3000 at four damage.",
        [(4, "BT14/009"), (2, "BT14/043"), (2, "BT14/044"), (4, "BT14/021"), (3, "BT14/045"), (4, "BT10/045"), (4, "BT14/046"),
         (4, "BT14/011"), (3, "BT14/047"), (3, "BT10/023"), (1, "BT14/023"), *RP_TRIGGERS]),
    # user 2026-11-03: "this should be the zenith deck" = WC2014 Canada (Ontario) 1st Runner-Up, Jordan Chatrie,
    # https://en.cf-vanguard.com/deckrecipe/detail/WC2014_CAON (recipes.json here). Its 5 BT15 cards are not in the game yet: each has a
    # stand-in of the same grade and role, marked below; swap them back when BT15 is made.
    "bt14_gancelot_zenith": ("Gancelot Zenith", "TD08/013",
        "Gold Paladin: Jordan Chatrie's list, WC2014 Canada (Ontario) 1st Runner-Up, https://en.cf-vanguard.com/deckrecipe/detail/"
        "WC2014_CAON. BT15 is not in the game yet, so 14 cards are stand-ins: 3 Alfred -> Solitary Gancelot (also Zenith's soul "
        "+2000), 4 Balan -> Hengist, 3 Star Rain Trumpeter -> Igraine, 3 Guinevere -> Gorlois, 1 Arum -> Angelic Liberator.",
        [(4, "BT14/002"), (3, "TD08/001"), (1, "BT10/012"), (4, "TD08/005"), (4, "TD08/006"), (4, "BT14/025"), (4, "BT10/011"),
         (3, "BT12/054"), (3, "BT14/012"), (3, "BT14/061"), (1, "TD08/013"),
         (4, "BT10/059"), (4, "TD08/014"), (4, "TD08/015"), (4, "TD08/017")]),
    # user 2026-11-03: "make a better Ezel Scissors deck" (no 2014 official list plays it: 100 WC / TL 2014 pages scanned)
    "bt14_grand_ezel": ("Grand Ezel Scissors", "BT14/063",
        "Gold Paladin, my build. Fill all five rear-guard circles from the deck (Blond Ezel at LB4, Eliwood on the Ezel ride, Runebau, "
        "Caria) so Scissors gets +1000 per rear-guard and, at five, +10000 / +1 critical; Saphir and White Lion soul charge for its "
        "SB2, Platina Ezel gives the full board +5000 at LB5. Every vanguard is an Ezel for Torre, Bagdemagus, Eliwood, White Lion.",
        [(4, "BT14/003"), (2, "BT06/004"), (2, "BT09/006"), (4, "BT14/026"), (3, "BT14/057"), (2, "BT09/036"), (2, "BT10/054"),
         (4, "BT14/060"), (4, "BT14/059"), (4, "BT09/014"), (2, "EB03/031"), (1, "BT14/063"),
         (4, "BT06/087"), (4, "BT07/099"), (4, "BT09/096"), (4, "BT14/065")]),
    "bt14_dauntless_reverse": ("Dauntless Reverse", "BT14/034",
        "Kagero. Ride Dauntless Drive Dragon first for Reverse's +2000; at four damage Reverse locks a rear-guard and retires on "
        "every grade 1+ Kagero drive check. Sadegh and Calamity Tower add retires and draws.",
        [(4, "BT14/006"), (2, "BT11/005"), (2, "BT14/030"), (4, "BT14/032"), (3, "BT14/078"), (2, "BT14/079"), (2, "BT14/077"),
         (4, "BT14/033"), (4, "BT14/080"), (3, "BT14/081"), (3, "BT14/082"), (1, "BT14/034"),
         (4, "BT14/084"), (4, "BT14/085"), (4, "BT14/086"), (4, "BT14/087")]),
    "bt14_eradicator": ("Eradicator Ignition", "BT14/039",
        "Narukami. Break ride Ignition Dragon (opponent retires two, +10000), finish with Tempest Bolt (retires every rear-guard, "
        "+2000 per open circle). Lorentz Force and Ouei retire on the ride, Agatha and Nata's grant feed on retires.",
        [(4, "BT14/007"), (2, "BT14/008"), (2, "BT14/093"), (4, "BT14/017"), (3, "BT14/094"), (4, "TD09/004"), (4, "BT14/038"),
         (4, "BT14/095"), (3, "BT14/096"), (3, "BT09/016"), (1, "BT14/039"),
         (4, "TD09/014"), (4, "TD09/015"), (4, "TD09/016"), (4, "TD09/017")]),
    "bt14_minerva": ("Omniscience Minerva", "BT14/029",
        "Genesis. Ride Angelica first for Minerva's +2000; Minerva stands at the end of its battle (SB3), Yatagarasu draws and "
        "stands two (SB9) and puts guardians into the soul. The Witches and Myth Guards cash in the soul blasts. Aegis is the "
        "Quintet Wall.",
        [(4, "BT14/005"), (2, "TD13/001"), (2, "BT14/004"), (4, "BT14/028"), (3, "BT14/068"), (4, "BT14/069"), (4, "BT14/013"),
         (3, "BT14/071"), (3, "BT14/072"), (2, "BT14/073"), (2, "BT14/074"), (1, "BT14/029"),
         (4, "TD13/014"), (4, "TD13/015"), (4, "TD13/016"), (4, "TD13/017")]),
    "bt14_hyakki_vogue": ("Hyakki Vogue Reverse", "BT14/090",
        "Murakumo. Hyakki Vogue Reverse calls a copy of itself on the ride and gives up to three copies +10000; Kagura Bloome break "
        "rides for two copies of the vanguard. Grenjin and Deathly Dagger reward same-name units, Sukerock and Goemon move.",
        [(4, "BT14/015"), (2, "BT14/014"), (2, "BT14/035"), (4, "BT14/036"), (4, "BT14/088"), (3, "BT09/046"), (4, "BT14/016"),
         (3, "BT14/037"), (4, "BT14/089"), (3, "BT09/022"), (1, "BT14/090"),
         (4, "BT14/091"), (4, "BT14/092"), (4, "BT09/053"), (4, "BT09/056")]),
    "bt14_venus_trap": ("Venus Trap Reverse", "BT14/100",
        "Neo Nectar. Venus Trap Reverse locks a rear-guard to call a Neo Nectar from the top five with +5000; Master Wisteria break "
        "rides for two namesakes. Cherry Bloom and Cherry Stone call each other, Ernst and Physalis dig.",
        [(4, "BT14/018"), (2, "BT14/019"), (2, "BT08/058"), (4, "BT14/041"), (3, "BT14/040"), (4, "BT14/098"), (4, "BT14/020"),
         (4, "BT14/042"), (3, "BT14/099"), (3, "BT08/065"), (1, "BT14/100"),
         (4, "BT14/102"), (4, "BT14/101"), (4, "BT05/050"), (4, "BT08/072")]),
}


def write(db, key, name, first, about, cards):
    if sum(n for n, _ in cards) != 50:
        raise SystemExit(f"{key}: {sum(n for n, _ in cards)} cards")
    if len(name) > 21:
        raise SystemExit(f"{key}: name too long")
    found = [(n, vd.find(db, code)) for n, code in cards]
    triggers = sum(n for n, c in found if c.trigger)
    if triggers != 16:
        raise SystemExit(f"{key}: {triggers} triggers")
    lines = [f"# {about}", f"name: {name}", f"first: {vd.find(db, first).code}"]
    lines += [f"{n} {c.code}   # {c.name}" for n, c in found]
    (DECKS / f"{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    db = dl.CardDB(dl.GAME_DEFAULT)
    for key, (name, first, about, cards) in DECKS_BT14.items():
        write(db, key, name, first, about, cards)
    print(len(DECKS_BT14), "lists written to", DECKS)


if __name__ == "__main__":
    main()
