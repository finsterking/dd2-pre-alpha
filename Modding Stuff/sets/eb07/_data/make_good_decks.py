"""Good decks for TD12 / EB07 / EB08 -> Modding Stuff/decks/.
top_*: real Team League 2014 lists from the official recipes (https://en.cf-vanguard.com/deckrecipe/detail/<page>). The site
numbers its English printings differently from the game, so cards are matched by name. "swap" = a card the game does not have.
good_*: my builds for archetypes with no real list.

python -E -X utf8 make_good_decks.py
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DECKS = HERE.parents[2] / "decks"
sys.path.insert(0, str(HERE.parents[2] / "tools" / "deck_import"))
import decklog_import as dl  # noqa: E402
import vintage_decks as vd  # noqa: E402

# file: (deck name, first vanguard, about, [(count, code or name)])
DECK_LISTS = {
    "top_hexagonal_magus": ("Hexagonal Magus (CA)", "Battle Sister, Eclair",
        "Team League 2014 Canada, Tyler Yu: TL2014_CA_2. Swap: 3 Pentagonal Magus (not in the game) -> 3 Cylindre Magus.",
        [(4, "EB07/001"), (3, "EB07/016"), (2, "Silent Tom"), (4, "EB07/004"), (2, "EB07/006"), (4, "EB07/011"), (4, "EB07/007"),
         (4, "EB07/014"), (3, "EB07/021"), (3, "EB07/024"), (1, "Battle Sister, Eclair"), (4, "EB07/035"), (4, "EB07/029"),
         (4, "EB07/031"), (4, "EB07/034")]),
    "top_great_daiyusha": ("Great Daiyusha (MX)", "Warrior of Destiny, Dai",
        "Team League 2014 Mexico champions, Jose Francisco Casas Palido: TL2014_MX_1. Exact list.",
        [(2, "BT03/020"), (4, "Ultimate Dimensional Robo, Great Daiyusha"), (4, "TD12/001"), (4, "Dimensional Robo, Daidragon"),
         (4, "TD12/006"), (1, "TD12/008"), (4, "Diamond Ace"), (4, "Commander Laurel"), (2, "Dimensional Robo, Dailander"),
         (4, "TD12/011"), (1, "Warrior of Destiny, Dai"), (3, "Justice Cobalt"), (1, "Gem Monster, Jewelmine"),
         (4, "Dimensional Robo, Daibattles"), (4, "TD12/015"), (4, "TD12/017")]),
    "top_galaxy_blau_my": ("Galaxy Blau (MY)", "EB08/016",
        "Team League 2014 Malaysia, Lim Hua Lim: TL2014_MY_2. Swap: 1 Energy Charger (BT13) -> 1 Tough Boy.",
        [(4, "EB08/002"), (3, "EB08/003"), (1, "EB08/005"), (4, "EB08/006"), (4, "EB08/011"), (3, "EB08/014"),
         (4, "Screamin' and Dancin' Announcer, Shout"), (2, "Stoic Hani"), (1, "EB08/021"), (1, "Rocket Hammer Man"),
         (4, "EB08/008"), (2, "EB08/023"), (1, "EB08/016"), (2, "Red Lightning"), (2, "EB08/029"), (4, "EB08/031"),
         (4, "EB08/033"), (4, "Shining Lady")]),
    "top_galaxy_blau_sg": ("Galaxy Blau (SG)", "EB08/016",
        "Team League 2014 Singapore, Tee Han Yong: TL2014_SG_2. Swap: 1 Energy Charger (BT13) -> 1 Tough Boy.",
        [(4, "EB08/002"), (4, "EB08/003"), (4, "EB08/014"), (3, "EB08/006"), (4, "EB08/011"), (1, "Stoic Hani"), (3, "EB08/021"),
         (4, "EB08/008"), (4, "EB08/023"), (2, "Screamin' and Dancin' Announcer, Shout"), (1, "EB08/016"), (4, "Red Lightning"), (4, "EB08/031"), (4, "EB08/033"),
         (4, "Shining Lady")]),
    "top_amaterasu_mirror": ("Magical Mirror (PH)", "EB07/015",
        "Team League 2014 Philippines, Beau Edbert L. Estiandan: TL2014_PH_2. Exact list.",
        [(3, "CEO Amaterasu"), (3, "Goddess of the Sun, Amaterasu"), (2, "EB07/001"), (3, "Maiden of Libra"), (3, "Silent Tom"),
         (3, "Battle Deity, Susanoo"), (2, "EB07/010"), (2, "Battle Sister, Cocoa"), (3, "Battle Sister, Chocolat"),
         (4, "Oracle Guardian, Gemini"), (1, "Weather Girl, Milk"), (1, "White Hare of Inaba"), (2, "Battle Maiden, Sayorihime"),
         (1, "EB07/007"), (1, "EB07/015"), (3, "Lozenge Magus"), (3, "Emergency Alarmer"), (3, "Psychic Bird"), (1, "Dream Eater"),
         (1, "EB07/031"), (3, "EB07/032"), (1, "Sphere Magus"), (1, "Victory Maker")]),
    "good_parfait_sisters": ("Parfait Sisters", "Battle Sister, Eclair",
        "Oracle Think Tank, my build, no real list found. Keep four or more in hand: Parfait at limit break hits for +3000 and draws. "
        "Monaka refills with her look at five.",
        [(4, "EB07/002"), (4, "EB07/003"), (4, "EB07/005"), (4, "EB07/012"), (3, "EB07/017"), (4, "EB07/007"), (4, "EB07/021"),
         (3, "EB07/023"), (3, "Battle Sister, Chocolat"), (1, "Battle Sister, Eclair"), (4, "EB07/033"), (4, "EB07/029"),
         (4, "EB07/031"), (4, "EB07/032")]),
    "good_immortal_asura": ("Immortal Asura", "EB08/035",
        "Nova Grappler, my build, no real list found. Drive a grade 3 with Immortal, then at the end of that battle stand the vanguard "
        "and a rear-guard and attack again. Daredevil and Bear Down grow with every stand.",
        [(4, "EB08/001"), (4, "EB08/004"), (4, "EB08/013"), (4, "EB08/011"), (4, "EB08/020"), (4, "EB08/008"),
         (4, "Screamin' and Dancin' Announcer, Shout"), (3, "EB08/024"), (3, "EB08/021"), (4, "EB08/035"), (4, "EB08/033"),
         (4, "EB08/029"), (4, "EB08/031")]),
}


def main():
    db = dl.CardDB(dl.GAME_DEFAULT)
    for key, (name, first, about, cards) in DECK_LISTS.items():
        total = sum(n for n, _ in cards)
        if total != 50:
            raise SystemExit(f"{key}: {total} cards")
        lines = [f"# {about}", f"name: {name}", f"first: {vd.find(db, first).code}"]
        lines += [f"{n} {vd.find(db, text).code}   # {vd.find(db, text).name}" for n, text in cards]
        (DECKS / f"{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(len(DECK_LISTS), "lists written")


if __name__ == "__main__":
    main()
