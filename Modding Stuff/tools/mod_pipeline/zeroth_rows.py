"""g-gaps 2026-11-29: the Zeroth Dragons' hand rows, as they go into the sets' hand_encodings.py (one place: the forced tests in
test_g_gaps_zeroth_20261129.py build them with rowlab, the sets copy them).

Numbers (all the exe's own or ours already shipped): 203 ChangeBasePower, 197 LostContAbility, 300 LostAutoAbility, 205
grade becomes N (status 12), 26 damage with a damage check (retail DZ-BT04/002 #1), 164 FightActRemoval, event 1955 (gc1.c gfix E3), zone high
0x18 = VC + RC, 0x33 = hand + drop, 0x47 = G zone, low 0xE = the opponent's.
"""
OPP_UNITS = "0x18000E"          # the opponent's vanguards and rear-guards

# every Zeroth Dragon, hidden row: "When it returns to the G zone, remove your G zone!"
REMOVE_GZONE = {"from": "BT01/073#0",
                "set": {"circle_count": 1, "circle": 23, "triggers[0].event": 1955,
                        "steps[0].effects[0].target": "0x470001", "steps[0].effects[0].action": 164},
                "_note": "Ultimate Stride: when this card is put into the G zone from VC (event 1955, circle 23 = G zone), remove "
                         "every card of your G zone from the game (164 on 0x470001, this card too)"}


def _eff(step, i, **f):
    return {f"steps[{step}].effects[{i}].{k}": v for k, v in f.items()}


# G-BT14/003 + SR04 #1 Dust: CB2; the opponent's vanguards and rear-guards lose all abilities, grade and power become 1
# until end of turn; if the opponent's damage zone has four or less cards, deal one damage to one of their vanguards
DUST = {"from": "super:17522#1",
        "steps": {"2": "super:17522#1:1"},
        "clear": ["steps[1].conditions[0]", "steps[1].selects[0]"],
        "set": {"triggers[0].event": 1, "steps": 3,
                **_eff(0, 0, target=OPP_UNITS, action=203, amount=1, duration=1), "steps[0].effects_count": 3,
                **_eff(0, 1, target=OPP_UNITS, action=197, amount=0, duration=1),
                **_eff(0, 2, target=OPP_UNITS, action=300, amount=0, duration=1),
                **_eff(1, 0, target=OPP_UNITS, action=205, amount=1, duration=1), "steps[1].effects_count": 1,
                "steps[2].conditions[0].zone": "0x7000E", "steps[2].selects[0].zone": "0x2000E",
                **_eff(2, 0, action=26, amount=1)},
        "_note": "Super row 17522#1 by hand: their 1050 = 203 (power becomes 1) + 197 / 300 (CONT / AUTO abilities lost) + 205 "
                 "(grade becomes 1) on the opponent's units until end of turn; their 1026 = 26 (one damage, damage check). The Super's "
                 "VC low 2 (their late rows: the opponent's) is the game's 0xE; the opponent's damage zone is 0x7000E (their 0xc0002)"}


# ---- 2026-11-29 (second g-gaps session): Megiddo, Zoa, Stark ------------------------------------------------------------------
# Each is a list of rows: [the printed #1 row, hidden row(s)]. `base` = the row number of the printed #1 row on the card (1 on
# the real cards: #0 = Ultimate Stride), the hidden rows follow it (base + 1, base + 2), so a grant's amount = base + n.
CALLED = "0x6b0000"             # the unit(s) this ability called (exe case 107)


def megiddo(base=1):
    """G-BT13/002, G-BT14/SR05, G-CB07/001 #1: CB2; up to five cards in total from hand or drop, call to separate RC, +5000 and
    the exchange AUTO until end of turn"""
    main = {"from": "super:17044#1",
            "clear": ["steps[0].effects[0]"],
            "set": {"triggers[0].event": 1, "steps[0].effects_count": 0,
                    "steps[1].selects[0].zone": "0x330001",
                    "steps[1].effects[2].amount": base + 1},
            "_note": "Super row 17044#1 by hand: their 905 -7 mask 10 (hand + drop in total) = the exe's zone high 0x33 on the "
                     "select itself; call (4), +5000 (1) and the AUTO grant (88, hidden row) on the units this ability called"}
    swap = {"from": "super:17044#2",
            "_note": "hidden, granted by #1: [AUTO](RC) at the end of the battle this unit attacked (event 11), choose up to one "
                     "of your other rear-guards (0x30006), exchange positions (182 FightActExchange)"}
    return [main, swap]


def zoa(base=1):
    """G-EB02/001, G-BT14/SR06 #1: CB2; draw 1; call 1 from hand; it gets the CONT (cannot be chosen, power 99999) and the AUTO
    (deals damage to a vanguard: the opponent loses) until end of turn"""
    main = {"from": "super:17170#1",
            "set": {"triggers[0].event": 1, "circle_count": 0, "circle": 0,
                    "steps[1].selects[0].number": "0x10002",
                    **_eff(1, 1, target=CALLED, action=18, amount=base + 1, duration=1),
                    **_eff(1, 2, target=CALLED, action=88, amount=base + 2, duration=1)},
            "_note": "Super row 17170#1 by hand: the call select gets the circle choice (mode 2); the CONT is granted with 18 and "
                     "the AUTO with 88 (their row used 18 for both) on the unit this ability called"}
    cont = {"from": "super:17170#2",
            "set": {**_eff(0, 1, target="0x210000", action=203, amount=99999)},
            "_note": "hidden, granted by #1: [CONT](RC) cannot be chosen (14) and its power becomes 99999 (203 ChangeBasePower; "
                     "their 1303)"}
    lose = {"from": "super:17170#3",
            "set": {**_eff(0, 0, target="0x210000", action=901)},
            "_note": "hidden, granted by #1: [AUTO](RC) when this unit's attack hits a vanguard (event 14), you win the game (901 "
                     "winaction.c = the opponent loses; their 424)"}
    return [main, cont, lose]


def stark(base=1):
    """G-EB03/001, G-BT14/SR03 #1: CB2; drive -2, does not rest when it attacks, up to three attacks"""
    main = {"from": "super:17428#1",
            "set": {"triggers[0].event": 1, "steps[0].effects_count": 3,
                    **_eff(0, 1, target="0x210000", action=88, amount=base + 1, duration=1),
                    **_eff(0, 2, target="0x210000", action=88, amount=base + 2, duration=1)},
            "_note": "Super row 17428#1 by hand: drive -2 (23); their 687 (no rest when attacking, three attacks) = the two "
                     "granted hidden rows"}

    def after_battle(compare, action, duration, note, **extra):
        return {"from": "super:17428#2",
                "set": {"steps[0].conditions[0].zone": "0x210000", "steps[0].conditions[0].kind": 86,
                        "steps[0].conditions[0].count": 3, "steps[0].conditions[0].count_compare": compare,
                        **_eff(0, 0, target="0x210000", action=action, amount=0, duration=duration)},
                "_note": "hidden, granted by #1: [AUTO](VC) at the end of the battle this unit attacked (event 11), if it "
                         "attacked " + note, **extra}
    again = after_battle(4, 17, 0, "fewer than three times this turn (exe condition 86, history AttackNum): {STAND} it (17)",
                         _close="near: it stands again at the end of its battle instead of never resting (it is {REST} "
                                "during the battle)")
    stop = after_battle(1, 52, 1, "three or more times this turn: it cannot attack (52) until end of turn")
    return [main, again, stop]
