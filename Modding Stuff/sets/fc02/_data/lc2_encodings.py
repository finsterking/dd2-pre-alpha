"""The Legion Campaign abilities that were text-only placeholders until 2026-11-08 (user: "ok work on that then"):
PR/0140 #2, PR/0142 #1, PR/0144 #1 #2, PR/0161 #1, PR/0162 #0, PR/0163 #2, PR/0164 #1. Imported at the end of hand_encodings.py
after lc_encodings / np_encodings; adds to their HAND / HIDDEN entries.
"""
import hand_encodings as H
from hand_encodings import (ACT_POWER, CALL, CB_COST, CHOSEN_POWER, COUNT, DISCARD, DRAW, MAY, OPP_RG, PLACED_OTHER, SB_COST, SC,
                            at, cond, cond_only)

GAME_NOTE = "Legion Campaign promo (EN): "
CB1, SB1, SB2 = H.CB1, H.SB1, H.SB2
C_THIS_LEGION, C_VG_LEGION = H.C_THIS_LEGION, H.C_VG_LEGION
ONCE = H.ONCE
TESTER_FOX, OHIRUME, EZZELL, MANDORACONGO, DARANICONGO, TRUE_DAIKAISER, ASTAROTH = 32070, 32072, 32074, 32077, 32078, 32079, 32080
AMATERASU, ALFRED = 15005, 15000
RC_SEL = "BT04/013#0:steps[0].selects[0]"
TO_HAND = "D-LBT01/016#0:steps[0].effects[0]"
NAMES = lambda a, b: {"filters": 2, "filter": "0x20001", "filter_value": a, "filter2": 1, "filter2_value": b}   # noqa: E731


def legion_cond(step=0, slot=0):
    return {"entries": {f"steps[{step}].conditions[{slot}]": COUNT}, "set": at(f"steps[{step}].conditions[{slot}]", **cond(C_THIS_LEGION))}


HAND = {
    # Tester Fox #2: attacks a vanguard, choose one of your rear-guards, may +4000; if so, retire it at the end of your turn
    "PR/0140": {2: {"from": "BT07/003#0",
                    "set": {"circle_count": 1, "circle": 1,
                            **at("steps[0].selects[0]", zone="0x30001", filters=0, filter=0, filter_value=0),
                            "steps[0].effects[1].amount": 3},
                    "_note": GAME_NOTE + "retail BT07/003#0 (attacks a vanguard, may: a rear-guard +4000 EOT, schedules row #1) on VC "
                             "with any of your rear-guards (no clan); its delayed row is hidden row #3 here"}},
    # Ohirume #1: Floral Magus' declaration steps (declare.c 1050 / 520 / 1051 / 1052), then SC2 + two damage face up, and if the
    # revealed card is named like a unit on your VC (this card or its Legion mate CEO Amaterasu): draw two
    "PR/0142": {1: {"from": ACT_POWER,
                    "steps": {"1": "BT04/039#0:0", "2": "BT06/004#0:1", "3": "BT06/004#0:3", "4": "BT09/012#1:0"},
                    "entries": {"steps[0].conditions[0]": COUNT, "steps[3].selects[0]": H.TWO_FACE_UP, "steps[3].effects[0]": SC,
                                "steps[3].effects[1]": H.FACE_UP, "steps[4].conditions[1]": COUNT, "steps[4].effects[0]": DRAW},
                    "clear": ["steps[0].effects[0]", "steps[4].costs[0]", "steps[4].selects[0]"],
                    "set": {**ONCE, "steps": 5, "circle_count": 1, "circle": 1, "steps[0].effects_count": 0,
                            **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                            **cond_only(1, 1050), **cond_only(2, 1051),
                            **at("steps[1].selects[0]", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                            "steps[1].effects_count": 1, "steps[1].effects[0].action": 520, "steps[1].effects[0].target": "0x1b0000",
                            "steps[1].effects[0].amount": 0, **cond_only(3, 1052),
                            **at("steps[3].selects[0]", number="0x20001", chooser=256),
                            **at("steps[3].effects[0]", target=1, action=7, amount=2, duration=0),
                            **at("steps[3].effects[1]", target="0x1b0000", action=128, amount=0, duration=0),
                            "steps[4].conditions_count": 2, **at("steps[4].conditions[0]", **cond(1052)),
                            **at("steps[4].conditions[1]", **cond(5, zone="0x1e0000", **NAMES(OHIRUME, AMATERASU))),
                            "steps[4].effects[0].amount": 2},
                    "_note": GAME_NOTE + "BT02/057#0's ACT frame (VC, [CB1], once per turn), this unit is Legion; FC02/005's declaration "
                             "steps (declare.c: 1050 / 520 declare, 1051 reveal the top card, 1052 it is the declared card): Soul Charge 2 "
                             "and up to two face down damage cards face up; step 4, also right and the revealed card (0x1e0000) is named "
                             "like this card or its mate CEO Amaterasu: draw two",
                    "_close": "as FC02/005: the declaration picks a card of your deck (declare.c form)"}},
    # Ezzell #1: [SB2 & discard a card named like a unit on your VC] Legion: up to one grade 2, 1 and 0 card called to separate RCs
    "PR/0144": {
        1: {"from": ACT_POWER, "steps": {"1": "BT04/002#0:0", "2": "BT04/002#0:0"},
            "entries": {"steps[0].costs[0]": SB_COST, "steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": COUNT,
                        "steps[0].selects[0]": "BT04/002#0:steps[0].selects[0]", "steps[0].effects[0]": CALL},
            "clear": ["steps[1].costs[0]", "steps[1].conditions[0]", "steps[1].effects[1]", "steps[2].costs[0]", "steps[2].conditions[0]"],
            "set": {"steps": 3, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=SB2),
                    **at("steps[0].costs[1]", cost="0x10003", zone="0x40001", **NAMES(EZZELL, ALFRED)),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **{k: v for g, st in ((2, 0), (1, 1), (0, 2)) for k, v in at(
                        f"steps[{st}].selects[0]", zone="0x50009", filters=0, filter=0, filter_value=0, grade=g, grade_compare=5, place=1,
                        number="0x10002", chooser=256).items()},
                    **at("steps[0].effects[0]", target="0x1b0000", action=4, amount=0, duration=0),
                    **at("steps[1].effects[0]", target="0x1b0000", action=4), **at("steps[2].effects[0]", target="0x1b0000", action=4),
                    **at("steps[2].effects[1]", target=1, action=12)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (VC) with [SB2 & discard a card named like this card or its mate King of "
                     "Knights, Alfred], this unit is Legion: three steps of BT04/002#0's deck call (grade = 2, 1, 0 via zone low 9, "
                     "grade_compare 5), each up to one to an open RC, then shuffle"},
        2: {"from": "BT01/001#0", "entries": {"steps[0].conditions[0]": COUNT},
            "set": at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
            "_note": GAME_NOTE + "BT01/001#0 (CONT VC: your units cannot boost this unit, action 268) with condition 1006 (Legion)"}},
    # Mandoracongo #1: FC02/012's random bind of two hand cards (BT05/019#0) + one opponent rear-guard bound face up; hidden row #3
    # (BT05/019#1) gives the cards this ability bound back to their hand at the end of the turn
    "PR/0161": {1: {"from": ACT_POWER, "steps": {"1": "BT05/019#0:0"},
                    "entries": {"steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": COUNT, "steps[1].selects[1]": OPP_RG,
                                "steps[1].effects[2]": "D-PR/1128#0:steps[0].effects[0]"},
                    "clear": ["steps[0].effects[0]"],
                    "set": {"steps": 2, "circle_count": 1, "circle": 1, "steps[0].effects_count": 0, **at("steps[0].costs[0]", cost=CB1),
                            **at("steps[0].costs[1]", cost="0x10003", zone="0x40001", **NAMES(MANDORACONGO, DARANICONGO)),
                            **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                            **at("steps[1].conditions[0]", kind=7, zone="0x4000e", filters=0, filter=0, filter_value=0, count=4,
                                 count_compare=1),
                            "steps[1].selects[0].number": "0x20029",
                            **at("steps[1].selects[1]", zone="0x3000e", number="0x10001", chooser=0),
                            "steps[1].effects[1].amount": 3,
                            **at("steps[1].effects[2]", target="0x1c0000", action=49, amount=0, duration=0)},
                    "_note": GAME_NOTE + "BT02/057#0's ACT frame (VC) with [CB1 & discard a card named like this card or its mate "
                             "Daranicongo], this unit is Legion; BT05/019#0's step: opponent's hand four or more: two at random (mode 0x29) "
                             "bound face down (243), one of their rear-guards bound (49), hidden row #3 (BT05/019#1) puts the cards this "
                             "ability bound into their hand at the end of the turn"}},
    # Daranicongo #0: RC attacks a vanguard, your vanguard is Legion: +2000 and hidden row #1 until end of that battle
    "PR/0162": {0: {"from": "BT04/018#1", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[1]": "BT01/004#1:steps[0].effects[1]"},
                    "set": {"circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                            "steps[0].effects[0].amount": 2000,
                            **at("steps[0].effects[1]", target="0x210000", action=88, amount=1, duration=2)},
                    "_note": GAME_NOTE + "BT04/018#1 on RC (attacks a vanguard), your vanguard is Legion (1013): +2000 EOB and hidden "
                             "row #1 granted to this unit until end of that battle (action 88, duration 2)"}},
    # True Great Daikaiser #2: [CB1] drive check reveals a grade 3, Legion mate's critical 2+: retire an opponent's guardian,
    # its "cannot be hit" nullified (action 440, as DZ-BT09/008 #3)
    "PR/0163": {2: {"from": H.DRIVE_STAND,
                    "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT, "steps[0].effects[0]": H.RETIRE,
                                "steps[0].effects[1]": H.RETIRE},
                    "set": {**MAY, **at("triggers[0]", filters=0, filter=0, filter_value=0), **at("steps[0].costs[0]", cost=CB1),
                            **at("steps[0].conditions[0]", **cond(1060, count=2, count_compare=1)),
                            **at("steps[0].selects[0]", zone="0x5f000e", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                            **at("steps[0].effects[0]", target="0x1b0000", action=440, amount=0, duration=0),
                            **at("steps[0].effects[1]", target="0x1b0000", action=15, amount=0, duration=0)},
                    "_note": GAME_NOTE + "BT01/008#1 (VC: drive check reveals a grade 3, no clan) with [CB1] (may pay), critical 2 or "
                             "more (eb09.c condition 1060): one of your opponent's guardians (0x5f000e): its 'cannot be hit' nullified "
                             "(440, DZ-BT09/008 #3's act) and retired",
                    "_close": "APPROX: 'your legion mate's critical' is this unit's (the game's Legion mate is not a unit with its own "
                              "critical)"}},
    # Astaroth #1: CONT VC Legion: +1 critical for every ten cards in your soul (one CONT step per ten, four steps = 40 cards)
    "PR/0164": {1: {"from": "BT01/039#0", "steps": {str(k): "BT01/039#0:0" for k in (1, 2, 3)},
                    "entries": {**{f"steps[{k}].conditions[0]": COUNT for k in range(4)},
                                **{f"steps[{k}].conditions[1]": COUNT for k in range(4)},
                                **{f"steps[{k}].effects[0]": H.CRIT_CONT for k in range(4)}},
                    "set": {"steps": 4,
                            **{kk: v for k in range(4) for kk, v in {
                                f"steps[{k}].conditions_count": 2,
                                **at(f"steps[{k}].conditions[0]", **cond(C_THIS_LEGION)),
                                **at(f"steps[{k}].conditions[1]", **cond(7, zone="0x80001", count=10 * (k + 1), count_compare=1)),
                                **at(f"steps[{k}].effects[0]", target="0x210000")}.items()}},
                    "_note": GAME_NOTE + "BT01/039#0 (CONT VC) in four steps (the most a CONT applies): Legion and 10 / 20 / 30 / 40 or "
                             "more soul cards: +1 critical each (DZ-BT07/016#0's critical effect, during your turn)"}},
}

HIDDEN = {
    "PR/0140": [{"from": "BT07/003#1", "_note": "hidden row #3 (scheduled by #2): at the end of the turn retire that unit "
                 "(target 0x86 = the unit chosen by the ability that scheduled this one, retail BT07/003#1)"}],
    "PR/0161": [{"from": "BT05/019#1", "_note": "hidden row #3 (scheduled by #1): the cards this ability bound into your opponent's "
                 "hand at the end of the turn (BT05/019#1)"}],
    "PR/0162": [{"from": PLACED_OTHER,
                 "entries": {"steps[0].costs[0]": SB_COST, "steps[0].selects[0]": RC_SEL, "steps[0].effects[0]": TO_HAND},
                 "set": {"kind": 0, "flags": "0x10000", "circle_count": 1, "circle": 2, **at("triggers[0]", join=1, event=14, filters=0,
                                                                                              filter=0, filter_value=0),
                         **at("steps[0].costs[0]", cost=SB1),
                         **at("steps[0].selects[0]", zone="0x9000e", filters=0, filter=0, filter_value=0, number="0x20001", chooser=256),
                         **at("steps[0].effects[0]", target="0x1b0000", action=20, amount=0, duration=0)},
                 "_note": "hidden row #1 (granted by #0 until end of that battle): RC, this unit's attack hits a vanguard (event 14), "
                          "[SB1] (may pay): up to two cards of your opponent's bind zone (0x9000e) into their drop zone (action 20)"}],
}


def merge_into(h=H):
    for code, ab in HAND.items():
        h.HAND.setdefault(code, {}).update(ab)
    for code, rows in HIDDEN.items():
        h.HIDDEN.setdefault(code, []).extend(rows)


merge_into()
