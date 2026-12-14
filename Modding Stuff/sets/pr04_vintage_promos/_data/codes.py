"""The VINTAGE-PR04 card list (2026-11-24, user's "Origins" / "Limit Break" / "Break Ride" rows of
notes/sets/promo_list_user_20261124.tsv). One list for fetch_dingdongdb / make_specs / fetch_images / pack_step.

PAGE = the DingDongDB page (JP number as printed); CODES = our code (the game keeps JP numbers plain). A JP number the game
already uses for another card (its EN-numbered promos, e.g. PR/0132 = Holy Edge Celestial, Malchidael) gets the card's
English promo code (Cardfight wiki set2). Daimagnum (only PR/0159, = FC02 Victoria) = PR/0159JP (coordinator 2026-11-24).
"""
# new cards of this set: our code -> DingDongDB page
PAGE = {
    "PR/0197": "PR/0197",    # Claudia
    "VZ/001": "VZ/001",      # Blaster Blade Burst (Vanguard ZERO, no PR printing)
    "PR/0076": "PR/0076",    # Epitome of Knowledge, Silvest
    "FC01/001": "FC01/001",  # Steel Spear Liberator, Bleoberis (Fighter's Collection 2013)
    "FC01/003": "FC01/003",  # Eradicator, Electric Shaper Dragon
    "FC01/004": "FC01/004",  # Story Teller
    "FC01/007": "FC01/007",  # Unrivaled Brush Wielder, Ponga
    "MB/004": "MB/004",      # Shine Spear Liberator, Reinet
    "PR/0116": "PR/0116",    # Goshawk Liberator, Cadeau
    "PR/0117": "PR/0117",    # Crimson Witch, Radish (promo print of BT11/055, user 2026-11-24: add)
    "PR/0118": "PR/0118",    # Eradicator, Spark Horn Dragon
    "PR/0120": "PR/0120",    # Dragon Undead, Malefic Dragon
    "PR/0121": "PR/0121",    # Machining Armor Beetle
    "PR/0122": "PR/0122",    # Assault Sky Knight
    "PR/0067EN": "PR/0132",  # Battle Sister, Candy (JP PR/0132 = FC02's Malchidael in the game)
    "PR/0170": "PR/0133",    # Cursed Spear Revenger, Diarmuid (its 2nd JP promo number; PR/0133 taken)
    "PR/0071EN": "PR/0134",  # Graphite Cannon Dragon (PR/0134 taken)
    "PR/0077EN": "PR/0135",  # Star-vader, Dark Band Dragon (PR/0135 taken)
    "PR/0110EN": "PR/0136",  # Indifferent Succubus (PR/0136 taken)
    "PR/0085EN": "PR/0137",  # Tear Drop Marine General, Carlos (PR/0137 taken)
    "PR/0111EN": "PR/0139",  # Sword of Hope, Richard (PR/0139 taken)
    "PR/0079EN": "PR/0140",  # Knight of Entropy, promo print of BT13/033 (PR/0140 taken)
    "PR/0153": "PR/0153",    # Thousand Name Wyvern Knight
    "PR/0158": "PR/0158",    # Papilugal
    "PR/0175": "PR/0175",    # Super Dimensional Robo, Goeagle
    "PR/0178": "PR/0178",    # Partner Edge Dragoon
    "PR/0180": "PR/0180",    # Dragon Dancer, Arabella
    "PR/0181": "PR/0181",    # Stealth Beast, Bandit Ape
    "PR/0182": "PR/0182",    # Cheer Girl, Carol
    "PR/0183": "PR/0183",    # Egg Juggler (promo print of G-TD07/013)
    "PR/0236": "PR/0236",    # Dandelion Musketeer, Mirkka
    "MB/007": "MB/007",      # Apprentice Idol, Karen
    "PR/0001": "PR/0001",    # Blaster Blade, the no-ability promo (user 2026-11-24: "PR/0001EN and jap PR/0001")
    "PR/0159JP": "PR/0159",  # Dimensional Robo, Daimagnum, promo print of BT13/032 (coordinator 2026-11-24: printed PR/0159,
                             # "JP" only avoids FC02 Victoria's plain EN PR/0159; mirrors our "EN" suffix)
    "MB/005": "MB/005",      # Dimensional Robo, Kaisergrader, the vintage promo (bug-desk 2026-11-26: the pack gave the
                             # author's D-series D-PR/1347 = D-PR/945EN; appended last so no other id moves -> 27135)
}
CODES = list(PAGE)
VANILLA_CODES = {"PR/0001": "PR/0001EN"}   # no abilities; {our code: its English printing (EN face)}
IDS = {c: 27101 + i for i, c in enumerate(CODES)}
# cards the game / our other mods already have: only listed in the pack (FC02's EN promos stay in FC02, not in this pack)
KEPT = ["PR/0154", "PR/0155", "PR/0156", "PR/0157", "PR/0235"]   # D-PR/1347 (his D-series Kaisergrader) -> our MB/005, 2026-11-26
