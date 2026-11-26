"""Decks for testing BT13 -> Modding Stuff/decks/ (then "Vintage Decks.cmd", or tools/deck_import/vintage_decks.py, adds them to the game).

top_*: real 2014 lists from the official recipes (recipes.json, fetch_recipes.py): Team League 2014 and World Championship 2014
qualifiers, https://en.cf-vanguard.com/deckrecipe/detail/<page>. Cards are matched by number, then by name (the site numbers some
BT03 / BT06 printings differently from the game). Lists that need BT14 / BT15 / EB09 cards are not here.
good_*: my builds for the clans that have no 2014 list with BT13 cards (Granblue, Great Nature, Nubatama), from the game's pool
(pool.py); each deck is meant to put the new cards on the field, not to be the strongest list.

python -E -X utf8 make_decks.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parents[2] / "decks"
sys.path.insert(0, str(HERE.parents[2] / "tools" / "deck_import"))
import decklog_import as dl  # noqa: E402
import vintage_decks as vd  # noqa: E402

# file: (deck name <= 21 chars, first vanguard, recipe title in recipes.json)
TOP = {
    "top_tetra_drive_sg": ("Tetra-drive (SG)", "Battle Siren, Mallika", "TL2014_SG_1: Team Ninja Master M, Paddy Ang - Tidal's Assault"),
    "top_tetra_drive_de": ("Tetra-drive (DE)", "Battle Siren, Mallika", "TL2014_DE_2: Team Hey, da ist ein Hase!, Sascha Jedlicka - Ugly Sleeves OP"),
    "top_ramiel_reverse": ("Ramiel Reverse (ID)", "Puncture Celestial, Gadriel", "TL2014_ID_1: Team Nyan-Mansion, Firdaus Ibnu Romadhon - Celestial Reverse"),
    "top_ethics_reverse": ("Ethics Reverse (ID)", "Beast Deity, Riot Horn", "TL2014_ID_2: Team Wings of Despair, Syainaldi Muttaqien - Wrath of Despair"),
    "top_chaos_breaker_eu": ("Chaos Breaker (EU)", "Star-vader, Dust Tail Unicorn", "TL2014_EU_1: Team S.B. ANARCHISTS, Daniel Pickering - Resistance is Futile"),
    "top_chaos_breaker_pr": ("Chaos Breaker (PR)", "Star-vader, Dust Tail Unicorn", "WC2014_PR: Champion, Pereira Cabral Armando Luis - Barrowed Deck"),
    "top_daiyusha_reverse": ("Daiyusha Reverse (EU)", "Dimensional Robo, Goyusha", "TL2014_EU_1: Team S.B. ANARCHISTS, William Adams - Corrupt Justice"),
}

# file: (deck name, first vanguard, about, [(count, code)])
GOOD = {
    "good_cocytus_reverse": ("Cocytus Reverse", "BT06/071",
        "Granblue, my build. Nightkid and Evil Shade fill the drop zone; Cocytus Reverse mills three, locks a rear-guard and calls from "
        "the drop zone every turn, Dragon Corrode and Sea Strolling Banshee reward the call. Ride Cocytus first for Reverse's +2000.",
        [(4, "BT13/017"), (4, "BT06/003"), (4, "BT13/085"), (4, "BT02/003"), (3, "BT06/028"), (4, "BT02/014"), (4, "BT02/051"),
         (4, "BT13/037"), (2, "BT02/050"), (1, "BT06/071"), (4, "BT06/073"), (4, "BT02/052"), (4, "BT06/074"), (4, "BT06/075")]),
    "good_nightmist": ("Seven Seas Nightmist", "BT06/071",
        "Granblue, my build. Break ride Barbaros or Cocytus Reverse over Nightmist at four damage: +10000 and two units from the drop "
        "zone with +5000; Barbaros calls another on a grade 3 drive check. Deadly Spirit comes back on its own.",
        [(4, "BT13/016"), (2, "BT13/036"), (2, "BT13/017"), (4, "BT13/085"), (4, "BT06/029"), (3, "BT02/003"), (4, "BT02/014"),
         (4, "BT13/037"), (4, "BT02/051"), (2, "BT02/050"), (1, "BT06/071"), (4, "BT06/073"), (4, "BT02/052"), (4, "BT06/074"),
         (4, "BT06/075")]),
    "good_leopald_reverse": ("Leo-pald Reverse", "BT13/101",
        "Great Nature, my build. Leo-pald Reverse locks one rear-guard to give two others +4000 and bring them back at the end of the turn; "
        "Wash Up Racoon and Coiling Duckbill make the retires pay. Ride School Hunter first for the +2000.",
        [(4, "BT13/019"), (4, "BT07/001"), (4, "BT13/100"), (4, "BT07/003"), (3, "BT13/099"), (4, "BT07/012"), (4, "BT13/042"),
         (3, "BT08/042"), (3, "BT07/027"), (1, "BT13/101"), (4, "BT13/102"), (4, "BT07/060"), (4, "BT07/061"), (4, "BT07/064")]),
    "good_chatnoir": ("Chatnoir Break Ride", "BT13/101",
        "Great Nature, my build. Break ride Abacus Bear over Chatnoir: every rear-guard attack gives +4000 and a draw at the end of the "
        "turn; Abacus Bear's grade 3 drive check pumps two more. Hula Hoop Capybara and Lamp Camel draw on hits.",
        [(4, "BT13/020"), (4, "BT13/041"), (4, "BT13/100"), (4, "BT07/003"), (3, "BT07/010"), (4, "BT07/012"), (4, "BT13/042"),
         (4, "BT08/042"), (2, "BT07/057"), (1, "BT13/101"), (4, "BT13/102"), (4, "BT07/060"), (4, "BT07/061"), (4, "BT07/064")]),
    "good_kabukicongo": ("Kabukicongo", "BT13/025",
        "Nubatama, my build (the clan has 22 vintage cards in the game). Break ride Kabukicongo over Kujikiricongo at four damage, then "
        "its attack binds every opponent's rear-guard: Kokujyo grows, Kuroko drops two bound cards for good. Fuuki steals from the hand.",
        [(4, "BT13/010"), (4, "BT13/002"), (4, "BT13/024"), (4, "BT13/050"), (3, "BT13/051"), (4, "BT13/011"), (4, "BT13/053"),
         (3, "BT13/055"), (3, "BT13/052"), (1, "BT13/025"), (4, "BT13/057"), (4, "BT13/058"), (4, "BT13/060"), (4, "BT13/059")]),
    "good_daidarahoushi": ("Stealth Fiends", "BT13/056",
        "Nubatama, my build: the rest of the clan. Daidarahoushi and Gozuou hit harder at limit break; Shutenmaru and Mezuou feed off a "
        "limit break vanguard; Voidmaster and Chigasumi grow while your hand is bigger than the opponent's.",
        [(4, "BT13/023"), (2, "BT13/010"), (2, "BT01/035"), (4, "BT13/051"), (4, "BT13/024"), (3, "BT01/068"), (4, "BT13/011"),
         (4, "BT13/055"), (3, "BT13/054"), (3, "BT01/069"), (1, "BT13/056"), (4, "BT13/057"), (4, "BT13/058"), (4, "BT13/060"),
         (4, "BT13/059")]),
}


def card(db, code, name=""):
    """By name first (the site's PR / BT03 / BT06 numbers are not the game's: its PR/0052 is Benedict, the game's is Mahoraga)."""
    if name:
        try:
            return vd.find(db, name)
        except LookupError:
            pass
    return vd.find(db, code)


def write(db, key, name, first, about, cards):
    if sum(n for n, _ in cards) != 50:
        raise SystemExit(f"{key}: {sum(n for n, _ in cards)} cards")
    if len(name) > 21:
        raise SystemExit(f"{key}: name too long")
    lines = [f"# {about}", f"name: {name}", f"first: {card(db, first).code}"]
    lines += [f"{n} {c.code}   # {c.name}" for n, c in cards]
    (DECKS / f"{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    db = dl.CardDB(dl.GAME_DEFAULT)
    recipes = json.loads((HERE / "recipes.json").read_text(encoding="utf-8"))
    for key, (name, first, title) in TOP.items():
        page, _, who = title.partition(": ")
        cards = [(n, card(db, code, cname)) for code, cname, n in recipes[title]]
        write(db, key, name, first, f"{who}: https://en.cf-vanguard.com/deckrecipe/detail/{page}. Exact list.", cards)
    for key, (name, first, about, cards) in GOOD.items():
        write(db, key, name, first, about, [(n, card(db, code)) for n, code in cards])
    print(len(TOP) + len(GOOD), "lists written to", DECKS)


if __name__ == "__main__":
    main()
