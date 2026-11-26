"""My own builds for clans with no tournament list using the new cards -> Modding Stuff/decks/good_*.txt (then "Vintage Decks.cmd" --only good_*).
Each deck is one list per grade: 1 starting vanguard + triggers + G1 + G2 + G3 = 50 (usually 16 / 14 / 11 / 8).

python -E make_good_decks.py
"""
from pathlib import Path

DECKS = Path(__file__).resolve().parents[3] / "decks"

GOOD = {
    "schwarzschild_lock": ("Schwarzschild Lock", "BT12/034", """Link Joker: ride Micro-hole -> Gravity Ball -> Gravity Collapse -> Schwarzschild; lock everything, Nebula Lord
gets +3000 per locked card on your front row""",
        ["4 TD11/014", "4 TD11/015", "4 TD11/016", "4 TD11/017"],
        ["4 BT12/067", "4 BT12/014", "4 BT12/068", "2 BT12/032"],
        ["4 BT12/031", "4 BT12/063", "3 BT12/065"],
        ["4 BT12/006", "4 BT12/005"]),
    "dungaree": ("Dungaree Unlimited", "BT12/029", """Narukami: ride Sealed Demon Dragon, Dungaree, then Unlimited over it; bind from the top of the deck for power""",
        ["4 TD09/014", "4 TD09/015", "4 TD09/016", "4 TD09/017"],
        ["4 BT10/017", "4 BT12/028", "3 BT12/058", "3 BT10/037"],
        ["4 BT12/025", "4 BT12/013", "3 BT11/088"],
        ["4 BT08/008", "4 BT12/004"]),
    "seal_dragon": ("Blockade Seal Dragon", "BT11/068", """Kagero: ride Seal Dragon, Blockade, then Inferno over it (+2000 with Blockade in soul), clear grade 2 rear-guards""",
        ["4 BT11/071", "4 BT11/072", "4 BT11/073", "4 BT11/074"],
        ["4 BT11/011", "4 BT11/064", "3 BT11/065", "3 BT11/066"],
        ["4 BT11/031", "4 BT11/060", "3 BT11/032"],
        ["4 BT11/010", "4 BT11/004"]),
    "ancient_dragon": ("Ancient Dragon Rage", "BT11/082", """Tachikaze: retire your own rear-guards for huge power, Babyrex and Iguanogorg bring them back""",
        ["4 BT11/084", "4 BT11/085", "4 BT11/086", "4 BT11/087"],
        ["4 BT11/015", "4 BT11/079", "3 BT11/037", "3 BT11/080"],
        ["4 BT11/035", "4 BT11/036", "3 BT11/076"],
        ["4 BT11/012", "4 BT11/013"]),
    "ripple": ("Ripple Trans-core", "BT11/042", """Aqua Force: ride Alecs -> Sotirio -> Pavroth -> Genovious, Trans-core Break Ride, attack over and over""",
        ["4 BT09/062", "4 BT11/100", "4 BT11/101", "4 BT11/102"],
        ["4 BT11/020", "4 BT11/095", "3 BT11/096", "3 BT11/097"],
        ["4 BT11/041", "4 BT11/019", "3 BT11/093"],
        ["4 BT11/018", "4 BT11/007"]),
    "sailor_swarm": ("Sailor Swarm x16", "BT11/098", """Aqua Force for fun: sixteen Mass Production Sailors (+1000 for each Sailor on your side) with Revonn""",
        ["16 BT11/102"],
        ["4 BT11/020", "4 BT11/096", "3 BT11/095", "3 BT11/097"],
        ["4 BT11/093", "4 BT11/019", "3 BT11/094"],
        ["4 BT11/008", "4 BT11/007"]),
    "fortuna": ("Fortuna Witches", "BT11/057", """Genesis: soul charge, Chamomile and Melissa return from the soul, Pineapple Law's damage swap, Fortuna's extra drive""",
        ["4 BT10/072", "4 BT10/075", "4 BT10/076", "4 BT10/078"],
        ["4 BT10/015", "4 BT11/029", "4 BT11/056", "2 BT10/068"],
        ["4 BT11/028", "4 BT10/028", "3 BT10/065"],
        ["4 BT11/003", "4 BT11/027"]),
}


def main():
    for key, (name, first, about, trig, g1, g2, g3) in GOOD.items():
        lines = [f"# {line}" for line in about.splitlines()] + [f"name: {name}", f"first: {first}", f"1 {first}"]
        for title, cards in (("triggers", trig), ("grade 1", g1), ("grade 2", g2), ("grade 3", g3)):
            lines += [f"# {title}", *cards]
        (DECKS / f"good_{key}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(GOOD)} lists written")


if __name__ == "__main__":
    main()
