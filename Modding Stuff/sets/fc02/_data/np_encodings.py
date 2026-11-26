"""Hand encodings of the second promo batch in the FC02 mod (user 2026-11-08): the Lock Break Campaign (PR/0102-0107 EN), the Legion
pair promos (PR/0146-0149, 0166-0167, 0211, 0217-0219) and the Limit Break 4 vanguard promos (PR/0086, 0089, 0098, 0101, 0108-0109,
0115-0117, 0119, 0121-0122, 0124, 0126-0128). Imported at the END of hand_encodings.py after lc_encodings.

Codes carry "EN" (PR/0086EN): the game already has Japanese PR/0086 ... cards under the plain code. Ids: make_specs.NEW_PR_IDS.
Name parts: Jewel Knight 192, Battle Sister 169, Blaster 1, Coral 134 (loader parts); cards by id: Top Idol, Pacifica 5803,
Aurora Star, Coral 7001, Costume Idol, Alk 17002. Abilities left out of HAND stay text-only placeholders (TEXT_ONLY below).
"""
import hand_encodings as H
from hand_encodings import (ACT_POWER, CALL, CB, CB_COST, CHOSEN_POWER, COUNT, DRAW, LB4, MAY, ONCE, OPP_RG, PART, PLACED_OTHER,
                            POWER_EOB, POWER_EOT, SB_COST, SC, at, cond, deck_call_on, legion_act, merge, middle_column_attack)
from lc_encodings import legion

GAME_NOTE = "promo (EN): "
CB1, CB2, CB3, SB1, SB2 = H.CB1, H.CB2, H.CB3, H.SB1, H.SB2
C_THIS_LEGION, C_VG_LEGION = H.C_THIS_LEGION, H.C_VG_LEGION
ROYAL, ORACLE, SHADOW, GOLD, GENESIS, KAGERO, MURAKUMO, NARUKAMI, LJ, BERMUDA, MEGACOLONY, NECTAR = 2, 3, 5, 6, 7, 8, 11, 12, 15, 21, 23, 25
JEWEL, BATTLE_SISTER, BLASTER, CORAL = 192, 169, 1, 134      # loader name parts (Blaster = 1)
TOP_IDOL_PACIFICA, AURORA_STAR_CORAL = 5803, 7001
OPP_FRONT_RG = H.OPP_FRONT_RG
UNLOCK_SEL, UNLOCK_EFF = "DZ-BT06/FFR18#1:steps[0].selects[0]", "DZ-BT06/FFR18#1:steps[0].effects[0]"
LOCK = "D-SS04/001#1:steps[0].effects[0]"
RC_SEL = "BT04/013#0:steps[0].selects[0]"
TO_HAND_RC = "D-LBT01/016#0:steps[0].effects[0]"          # action 10 (set action 28 = from RC to hand)
RETIRE = H.RETIRE
RETIRE_COST = H.RETIRE_OWN_COST
TURN_FACE_UP, FACE_UP = H.TURN_FACE_UP, H.FACE_UP
CRIT_EOB = H.CRIT_EOB
N = {86: 32097, 89: 32098, 98: 32099, 101: 32100, 102: 32081, 103: 32082, 104: 32083, 105: 32084, 106: 32085, 107: 32086, 108: 32030,
     109: 32031, 115: 32032, 116: 32033, 117: 32034, 119: 32035, 121: 32036, 122: 32037, 124: 32038, 126: 32039, 127: 32040,
     128: 32051, 146: 32087, 147: 32088, 148: 32089, 149: 32090, 166: 32091, 167: 32092, 211: 32093, 217: 32094, 218: 32095, 219: 32096}


def code(n):
    return f"PR/{n:04d}EN"


# ------------------------------------------------------------------------------------------------------ shared shapes
def unlock_act():
    """[ACT](VC): [CB1] Choose one of your locked cards, and unlock it (action 247 on your locked cards, zone 0x10064)."""
    return {"from": ACT_POWER, "entries": {"steps[0].selects[0]": UNLOCK_SEL, "steps[0].effects[0]": UNLOCK_EFF},
            "set": {"circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].selects[0]", zone="0x10064", number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=247, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (VC, [CB1]) with DZ-BT06/FFR18#1's select on your locked cards (zone 0x10064) "
                     "and its unlock act (247)"}


def unlock_placed(clan):
    """[AUTO]: When this unit is placed on RC, if you have a <clan> vanguard, choose one of your locked cards, and unlock it."""
    return {"from": PLACED_OTHER,
            "entries": {"steps[0].conditions[0]": H.VG_CLAN, "steps[0].selects[0]": UNLOCK_SEL, "steps[0].effects[0]": UNLOCK_EFF},
            "clear": ["steps[0].costs[0]"],
            "set": {"triggers[0].event": 2, **at("steps[0].conditions[0]", filter_value=clan),
                    **at("steps[0].selects[0]", zone="0x10064", number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=247, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT04/013#0's frame on event 2 (placed on RC), a vanguard of the clan (BT04/010#0's condition), "
                     "the unlock select / act of DZ-BT06/FFR18#1"}


def lb4_up_to_three(clan, costs):
    """ACT VC LB4 once per turn, [costs]: up to three of your <clan> rear-guards +5000 until end of turn (FC02/011's frame)."""
    e = {"from": ACT_POWER, "entries": {"steps[0].selects[0]": RC_SEL, "steps[0].effects[0]": CHOSEN_POWER},
         "set": {**LB4, **ONCE, "circle_count": 1, "circle": 1,
                 **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=16, filter_value=clan, number="0x30001", chooser=256),
                 **at("steps[0].effects[0]", target="0x1b0000", amount=5000, duration=1)},
         "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4, once per turn): up to three of your clan's rear-guards +5000 EOT"}
    for k, (kind, cost) in enumerate(costs):
        e["set"].update(at(f"steps[0].costs[{k}]", cost=cost))
        if k:
            e["entries"][f"steps[0].costs[{k}]"] = SB_COST if kind == "sb" else CB_COST
    return e


def act_plus_2000():
    """[ACT](VC): [CB1] This unit gets +2000 until end of turn."""
    return {"from": ACT_POWER, "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 2000},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame on VC: [CB1] this unit +2000 EOT"}


def attack_steps(n, conds, power, crit_from=1, cost=None, event=12, crit_once=False):
    """VC LB4 AUTO on 'attacks a vanguard' with one step per count 1..n (a step whose condition fails is skipped; step 0's decides
    the whole ability): step k has conds(k); +power EOB each, +1 critical EOB from step crit_from."""
    steps = {str(k): "BT04/018#1:0" for k in range(1, n)}
    entries, sets = {}, {**LB4, "steps": n, "triggers[0].event": event}
    for k in range(n):
        entries[f"steps[{k}].conditions[0]"] = COUNT
        sets.update(at(f"steps[{k}].conditions[0]", **conds(k + 1)))
        sets[f"steps[{k}].effects[0].amount"] = power
        if crit_from is not None and (k == crit_from - 1 if crit_once else k >= crit_from - 1):
            entries[f"steps[{k}].effects[1]"] = CRIT_EOB
            sets.update(at(f"steps[{k}].effects[1]", target="0x210000", action=3, amount=1, duration=2))
    if cost:
        entries["steps[0].costs[0]"] = cost[0]
        sets.update(at("steps[0].costs[0]", **cost[1]))
        sets["flags"] = "0x10000"
    return {"from": "BT04/018#1", "steps": steps, "entries": entries, "set": sets}


def freed():
    """LB4 AUTO on event 1 (placed on VC), [CB1] (may pay): look at two, up to two Gold Paladin called to open RCs, the rest to the bottom."""
    e = H.look_call(2, "0x20002", (16, GOLD), "bottom", "Gold Paladin cards")
    e["clear"] = [c for c in e["clear"] if c != "steps[0].costs[0]"]
    e.setdefault("entries", {})["steps[0].costs[0]"] = CB_COST
    e["set"].update({**LB4, "flags": "0x10000", **at("triggers[0]", join=1, event=1, filters=0, filter=0, filter_value=0),
                     **at("steps[0].costs[0]", cost=CB1)})
    e["_note"] = GAME_NOTE + "EB03/014#1's three steps on event 1 (placed on VC), LB4, [CB1] (may pay): look at two, up to two Gold Paladin "                  "cards called to open RCs, the rest to the deck bottom"
    return e


def retire_all_small():
    """AUTO: when this unit is placed on VC, retire all grade 1 or less rear-guards of all fighters (BT11/004's 'all' select)."""
    return {"from": PLACED_OTHER, "steps": {"1": "BT01/033#1:0"},
            "entries": {"steps[0].selects[0]": "BT01/033#1:steps[0].selects[0]", "steps[0].effects[0]": RETIRE},
            "clear": ["steps[0].costs[0]"],
            "set": {"steps": 2, "triggers[0].event": 1,
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=19, filter_value=1, number=1, chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=15, amount=0, duration=0),
                    **at("steps[1].selects[0]", zone="0x3000e", filters=1, filter=19, filter_value=1, number=1, chooser=0)},
            "_note": GAME_NOTE + "BT04/013#0 frame on event 1 (placed on VC): all your grade 1 or less rear-guards (0x30001, filter 19, "
                     "number 1 = all) retired, then all your opponent's (0x3000e) as BT11/004's select"}


def venus():
    """LB4 [CB1] attacks a vanguard (may pay): choose one of your Neo Nectar units (remembered), look at five, up to one card
    with its name (looked cards + zone low 0x1F = same name as the last card chosen in select 0) called, shuffle."""
    e = H.look_call(5, "0x10002", None, "shuffle", "card with the chosen Neo Nectar unit's name")
    e["clear"] = [c for c in e["clear"] if c != "steps[0].costs[0]"]
    e.setdefault("entries", {}).update({"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": RC_SEL,
                                        "steps[0].effects[1]": CHOSEN_POWER})
    e["set"].update({**LB4, "flags": "0x10000", "circle_count": 1, "circle": 1,
                     **at("triggers[0]", join=1, event=12, filters=0, filter=0, filter_value=0),
                     **at("steps[0].costs[0]", cost=CB1),
                     **at("steps[0].selects[0]", zone="0x10001", filters=1, filter=16, filter_value=NECTAR, number="0x10001",
                          chooser=0),
                     **at("steps[0].effects[1]", target="0x1b0000", action=174, amount=0, duration=0),
                     "steps[1].selects[0].zone": "0x1a001f"})
    e["_note"] = (GAME_NOTE + "EB03/014#1's look / call / shuffle on event 12, LB4, [CB1] (may pay): step 0 one of your Neo Nectar "
                  "units is chosen and remembered (174), the top five looked at; step 1 up to one looked card with its name "
                  "(zone 0x1a001f) called; shuffle. 'Same name as a Neo Nectar in your VC or RC' = you choose which unit's name")
    return e


def alk():
    """LB4 VC, end of the battle this unit attacked a vanguard (may): ride a grade 3 Bermuda Triangle from hand as REST (action
    167, select mode 0xC as DZ-BT03/006#2); if this ability rode (condition 148), a Costume Idol, Alk from the soul to hand, draw."""
    return {"from": "BT09/024#0", "steps": {"1": "BT09/012#1:0"},
            "entries": {"steps[0].selects[0]": "DZ-BT03/006#2:steps[0].selects[0]",
                        "steps[0].effects[0]": "DZ-BT03/006#2:steps[0].effects[0]",
                        "steps[1].conditions[0]": COUNT, "steps[1].selects[0]": "BT04/075#1:steps[0].selects[0]",
                        "steps[1].effects[0]": TO_HAND_RC, "steps[1].effects[1]": DRAW},
            "clear": ["steps[0].conditions[0]", "steps[0].costs[0]", "steps[1].costs[0]"],
            "set": {**LB4, "flags": "0x10000", "steps": 2, "circle_count": 1, "circle": 1,
                    **at("steps[0].selects[0]", zone="0x40001", filters=2, filter=16, filter_value=BERMUDA, filter2=22,
                         filter2_value=3, number="0x1000c", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=167, amount=0, duration=0),
                    **at("steps[1].conditions[0]", **cond(148)),
                    **at("steps[1].selects[0]", zone="0x80001", filters=1, filter=1, filter_value=N[115], number="0x10001",
                         chooser=0),
                    **at("steps[1].effects[0]", target="0x1b0000", action=10, amount=0, duration=0),
                    **at("steps[1].effects[1]", target=1, action=5, amount=1, duration=0)},
            "_note": GAME_NOTE + "BT09/024#0's frame (event 123) on VC, LB4, may: a grade 3 Bermuda Triangle from your hand ridden "
                     "as REST (DZ-BT03/006#2's ride select mode 0xC + action 167); step 1, this ability rode (148): a card named "
                     "Costume Idol, Alk from your soul to your hand (10), draw one"}


def pacifica_ride():
    """LB4: when a Bermuda Triangle rides this unit, your vanguard +10000 and hidden row #3 until end of turn (FC02/024's frame)."""
    return {"from": PLACED_OTHER,
            "entries": {"steps[0].effects[0]": CHOSEN_POWER, "steps[0].effects[1]": "BT08/039#1:steps[0].effects[1]"},
            "clear": ["steps[0].costs[0]"],
            "set": {**LB4, **at("triggers[0]", event=5, filters=1, filter=16, filter_value=BERMUDA),
                    **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=1, amount=10000, duration=1),
                    **at("steps[0].effects[1]", target="0x1b0000", action=88, amount=3, duration=1)},
            "_note": GAME_NOTE + "FC02/024's frame (event 5 rode upon + Bermuda Triangle filter, LB4): your vanguard +10000 EOT and "
                     "hidden row #3 granted to it until end of turn (action 88)"}


def pacifica_granted():
    return merge(deck_call_on(162, None, {"filters": 1, "filter": 16, "filter_value": BERMUDA},
                              "granted by #0: your other Bermuda Triangle unit returned to hand from RC: up to one Bermuda "
                              "Triangle from the deck called, shuffle (once per turn)", circle=1, number="0x10002",
                              extra={"kind": 0, "flags": 1, **at("triggers[0]", filters=1, filter=16, filter_value=BERMUDA)}),
                 {"_note": "hidden row #3 (granted by #0): event 162 + Bermuda Triangle filter, once per turn: deck search, call, "
                           "shuffle"})


def pacifica_soul_act():
    """[ACT](Soul): [CB1 & a Top Idol, Pacifica from your RC into the soul] this card to hand, a Bermuda RG back to hand."""
    return {"from": ACT_POWER,
            "entries": {"steps[0].costs[1]": H.SOUL_OWN_COST, "steps[0].selects[0]": RC_SEL, "steps[0].effects[0]": TO_HAND_RC,
                        "steps[0].effects[1]": TO_HAND_RC},
            "set": {"circle_count": 1, "circle": 7, **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].costs[1]", cost="0x10004", zone="0x30001", filters=1, filter=1, filter_value=TOP_IDOL_PACIFICA),
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=16, filter_value=BERMUDA, number="0x10001",
                         chooser=0),
                    **at("steps[0].effects[0]", target="0x230000", action=10),
                    **at("steps[0].effects[1]", target="0x1b0000", action=28)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame in the soul (circle 7), [CB1 & a rear-guard named Top Idol, Pacifica into "
                     "the soul (0x10004, filter 1)]: this card to your hand (10 on 0x230000), one Bermuda Triangle rear-guard "
                     "back to your hand (28)"}


# ------------------------------------------------------------------------------------------------------ HAND
HAND = {
    # ---- Lock Break Campaign ----
    "PR/0102EN": {0: lb4_up_to_three(ROYAL, [("cb", CB2), ("sb", SB2)]), 1: unlock_act()},
    "PR/0103EN": {0: unlock_placed(GOLD)},
    "PR/0104EN": {0: lb4_up_to_three(GENESIS, [("sb", "0x60002")]), 1: unlock_act()},
    "PR/0105EN": {
        0: merge(attack_steps(5, lambda k: cond(7, zone="0x3000e", filters=1, filter=22, filter_value=2, count=k, count_compare=1),
                              5000, crit_from=2, crit_once=True),
                 {"_note": GAME_NOTE + "BT04/018#1 (VC: attacks a vanguard) with LB4 in five steps, one per opponent grade 2 rear-guard "
                           "(kind 7 on 0x3000e, grade = 2, k or more): +5000 EOB each, +1 critical from the second step on",
                  "_close": "exact up to five opponent rear-guards (the most they can have)"}),
        1: unlock_act()},
    "PR/0106EN": {
        0: {"from": H.DRIVE_STAND,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": OPP_FRONT_RG, "steps[0].effects[0]": RETIRE,
                        "steps[0].effects[1]": POWER_EOB},
            "set": {**LB4, **MAY, **at("steps[0].costs[0]", cost=CB1), **{f"triggers[0].{k}": v for k, v in
                                                                         {"filter_value": NARUKAMI}.items()},
                    **at("steps[0].selects[0]", number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=15, amount=0, duration=0),
                    **at("steps[0].effects[1]", target="0x210000", action=1, amount=5000, duration=2)},
            "_note": GAME_NOTE + "BT01/008#1 (VC: drive check reveals, grade 3 <Narukami>) with LB4 and [CB1] (may pay): one of your "
                     "opponent's front row rear-guards retired, this unit +5000 EOB"},
        1: unlock_act()},
    "PR/0107EN": {0: unlock_placed(MURAKUMO)},
    # ---- Legion pairs ----
    "PR/0146EN": {
        0: legion(N[147], "Psychic of Dust, Izaya"),
        1: {"from": "BT04/018#1", "steps": {"1": "BT09/092#0:0"},
            "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT, "steps[1].conditions[0]": COUNT,
                        "steps[1].selects[0]": RC_SEL},
            "clear": ["steps[1].costs[0]"],
            "set": {"steps": 2, "steps[0].conditions_count": 2,
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].conditions[1]", **cond(7, zone="0x80001", count=6, count_compare=1)),
                    "steps[0].effects[0].amount": 5000,
                    **at("steps[1].conditions[0]", **cond(7, zone="0x80001", count=10, count_compare=1)),
                    **at("steps[1].selects[0]", zone="0x10001", filters=0, filter=0, filter_value=0, number="0x20001", chooser=256),
                    **at("steps[1].effects[0]", target="0x1b0000", action=1, amount=5000, duration=1)},
            "_note": GAME_NOTE + "BT04/018#1 (VC: attacks a vanguard) in two steps: Legion and six or more soul cards (kind 7 on 0x80001): "
                     "+5000 EOB; step 1, ten or more: two of your units +5000 EOT"},
        2: {"from": ACT_POWER, "entries": {"steps[0].costs[0]": SB_COST, "steps[0].effects[0]": SC},
            "set": {**ONCE, "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[0]", cost="0x10002", filters=1, filter=22, filter_value=0),
                    **at("steps[0].effects[0]", target=1, action=7, amount=2, duration=0)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame, once per turn, [SB1 of a grade 0 card]: Soul Charge 2"}},
    "PR/0148EN": {
        0: legion(N[149], "Battle Sister, Pudding"),
        1: {"from": ACT_POWER, "steps": {"1": "BT09/012#1:0", "2": "BT09/012#1:0", "3": "BT09/012#1:0"},
            "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": DRAW, "steps[1].conditions[0]": COUNT,
                        "steps[1].effects[0]": DRAW, "steps[2].conditions[0]": COUNT, "steps[2].effects[0]": DRAW,
                        "steps[3].selects[0]": "BT04/075#1:steps[0].selects[0]", "steps[3].effects[0]": CALL},
            "clear": ["steps[1].costs[0]", "steps[1].selects[0]", "steps[2].costs[0]", "steps[2].selects[0]", "steps[3].costs[0]",
                      "steps[3].conditions[0]", "steps[3].effects[1]", "steps[3].effects[2]"],
            "set": {"steps": 4, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB3),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    "steps[0].effects[0].amount": 1,
                    **at("steps[1].conditions[0]", **cond(7, zone="0x1000b", filters=1, filter=2, filter_value=BATTLE_SISTER,
                                                          count=1, count_compare=1)),
                    "steps[1].effects[0].amount": 1,
                    **at("steps[2].conditions[0]", **cond(7, zone="0x1000b", filters=1, filter=2, filter_value=BATTLE_SISTER,
                                                          count=2, count_compare=1)),
                    "steps[2].effects[0].amount": 1,
                    **at("steps[3].selects[0]", zone="0x40001", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                    **at("steps[3].effects[0]", target="0x1b0000", action=27, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame on VC, [CB3], this unit is Legion: draw one (this unit), one more for each other "
                     "Battle Sister (part 169) in this unit's column (kind 7 on 0x1000b, steps 1-2: the Legion mate Pudding and "
                     "the back centre; the zone 1 query sees the mate, 2026-11-11 APPROX audit), then discard a card (step 3)",
            },
        2: middle_column_attack(3000)},
    "PR/0149EN": {0: {"from": "TD07/005#0", "steps": {"1": "BT04/013#0:0"},
                      "entries": {"steps[0].conditions[0]": H.VG_PART, "steps[0].selects[0]": TURN_FACE_UP, "steps[0].effects[0]": FACE_UP,
                                  "steps[1].selects[0]": RC_SEL, "steps[1].effects[0]": CHOSEN_POWER},
                      "clear": ["steps[0].conditions[1]", "steps[1].costs[0]"],
                      "set": {"steps": 2, "circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", filter_value=BATTLE_SISTER),
                              **at("steps[1].selects[0]", zone="0x10006", filters=0, filter=0, filter_value=0, number="0x10001",
                                   chooser=256),
                              **at("steps[1].effects[0]", target="0x1b0000", action=1, amount=3000, duration=1)},
                      "_note": GAME_NOTE + "TD07/005#0 (RC: attack hits a vanguard) with a vanguard with Battle Sister (part 169): a face "
                               "down damage card face up (BT02/048#0's select / act), one of your other units +3000 EOT"}},
    "PR/0166EN": {
        0: legion(N[167], "Jewel Knight, Swordmy"),
        1: {"from": "BT04/018#1", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT,
                                               "steps[0].effects[1]": CRIT_EOB},
            "set": {"steps[0].conditions_count": 2, **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].conditions[1]", **cond(7, zone="0x10001", count=6, count_compare=1, **PART(JEWEL))),
                    "steps[0].effects[0].amount": 5000,
                    **at("steps[0].effects[1]", target="0x210000", action=3, amount=1, duration=2)},
            "_note": GAME_NOTE + "BT04/018#1 (VC: attacks a vanguard), this unit is Legion and you have six or more units with Jewel "
                     "Knight (part 192): +5000 and +1 critical EOB"}},
    "PR/0167EN": {0: deck_call_on(2, [CB(1, **PART(JEWEL))], PART(JEWEL), "[CB1 of a Jewel Knight card] (may pay): up to one grade 1 or "
                                  "less Jewel Knight card from the deck called, shuffle", circle=None, grade=(1, 2), number="0x10002")},
    "PR/0211EN": {
        0: legion(N[217], "Dream Team, Dios"),
        1: merge(H.on_event_power(162, 5000, cond_kind=C_THIS_LEGION, what="your other unit is returned to hand from RC"),
                 {"set": {"circle": 1}}),
        2: {"from": ACT_POWER, "entries": {"steps[0].costs[1]": SB_COST, "steps[0].selects[0]": RC_SEL, "steps[0].effects[0]": TO_HAND_RC},
            "set": {**ONCE, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB1), **at("steps[0].costs[1]", cost=SB1),
                    **at("steps[0].selects[0]", zone="0x30001", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=28)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame, once per turn, [CB1 & SB1]: one of your rear-guards back to your hand (28)"}},
    "PR/0217EN": {0: {"from": PLACED_OTHER, "steps": {"1": "BT02/048#0:1"},
                      "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": SC},
                      "clear": ["steps[0].costs[0]", "steps[0].selects[0]", "steps[1].conditions[0]", "steps[1].costs[0]"],
                      "set": {"steps": 2, "triggers[0].event": 288, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                              **at("steps[0].effects[0]", target=1, action=7, amount=1, duration=0)},
                      "_note": GAME_NOTE + "event 288 (this unit returned to hand from RC), your vanguard is Legion: Soul Charge 1, then a "
                               "face down damage card face up (BT02/048#0 step 1)"}},
    "PR/0218EN": {0: H.hit_vg_legion_draw()},
    "PR/0219EN": {0: H.boost_vg_legion(4000)},
    # ---- Limit Break 4 vanguards ----
    "PR/0086EN": {0: deck_call_on(123, [CB(2)], PART(JEWEL), "LB4, [CB2] (may pay), end of the battle this unit attacked a vanguard: as "
                                  "many Jewel Knight cards as this unit's critical (select count 119) called to separate RCs (place 0 as retail "
                                  "EB02/001; 2026-11-15, was place 1 = open RCs only), shuffle", circle=1, place=0, number="0x770002",
                                  extra={**LB4})},
    "PR/0089EN": {
        0: {"from": ACT_POWER,
            "steps": {},
            "entries": {"steps[0].costs[1]": SB_COST, "steps[0].selects[0]": OPP_FRONT_RG, "steps[0].selects[1]": OPP_FRONT_RG,
                        "steps[0].effects[0]": LOCK, "steps[0].effects[1]": LOCK},
            "set": {**LB4, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB2), **at("steps[0].costs[1]", cost=SB2),
                    **at("steps[0].selects[0]", number="0x10001", chooser=256),
                    **at("steps[0].selects[1]", zone="0x30010", number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=242),
                    **at("steps[0].effects[1]", target="0x1c0000", action=242)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4, [CB2 & SB2]): one front row (0x3000f) and one back row (0x30010) rear-guard "
                     "of your opponent locked (action 242, D-SS04/001#1)"},
        1: {"from": H.CB_ATTACK, "entries": {"steps[0].costs[0]": H.SOUL_OWN_COST},
            "set": {"flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    **at("steps[0].costs[0]", cost="0x10004", filters=1, filter=16, filter_value=LJ), "steps[0].effects[0].amount": 5000},
            "_note": GAME_NOTE + "EB02/008#0 on VC, event 12, [put one of your Link Joker rear-guards into the soul] (may pay): +5000 EOB"}},
    "PR/0098EN": {0: {"from": PLACED_OTHER, "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": LOCK,
                                                          "steps[0].effects[1]": POWER_EOT},
                      "set": {**LB4, **MAY, "triggers[0].event": 1, **at("steps[0].costs[0]", cost=CB1),
                              **at("steps[0].selects[0]", number="0x10001", chooser=256),
                              **at("steps[0].effects[0]", target="0x1b0000", action=242),
                              **at("steps[0].effects[1]", target="0x210000", action=1, amount=5000, duration=1)},
                      "_note": GAME_NOTE + "BT04/013#0 frame on event 1 (placed on VC), LB4, [CB1] (may pay): one of your opponent's "
                               "rear-guards locked, this unit +5000 EOT"}},
    "PR/0101EN": {
        0: {"from": ACT_POWER, "entries": {"steps[0].costs[1]": H.DISCARD_G3, "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": RETIRE},
            "set": {**LB4, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].costs[1]", cost="0x20003", zone="0x40001", filters=2, filter=16, filter_value=KAGERO, filter2=18,
                         filter2_value=3, grade=0, grade_compare=0),
                    **at("steps[0].selects[0]", number="0x30001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=15)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4): [CB1 & discard two grade 3 or greater Kagero]: up to three of your "
                     "opponent's rear-guards retired"},
        1: merge(H.look_hand(5, (16, KAGERO), "up to one grade 3 or greater Kagero card", None),
                 {"entries": {"steps[0].costs[0]": RETIRE_COST},
                  "set": {"flags": "0x10000", "circle_count": 1, "circle": 1,
                          **at("triggers[0]", event=24, filters=0, filter=0, filter_value=0),     # EB02/015#0's own name filter off
                          **at("steps[0].costs[0]", cost="0x10007", filters=1, filter=16, filter_value=KAGERO),
                          **at("steps[1].selects[0]", filters=2, filter=16, filter_value=KAGERO, filter2=18, filter2_value=3)}})},
    "PR/0108EN": {0: venus(), 1: act_plus_2000()},
    "PR/0147EN": {0: merge(H.on_event_power(281, 3000, cond_kind=C_VG_LEGION, what="a card is put into your soul during your main phase"), {"set": {"circle": 2}})},
    "PR/0116EN": {0: pacifica_ride(), 1: pacifica_soul_act()},
    "PR/0109EN": {
        0: {"from": PLACED_OTHER,
            "entries": {"steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]", "steps[0].effects[0]": DRAW, "steps[0].effects[1]": SC,
                        "steps[0].effects[2]": CHOSEN_POWER},
            "set": {**LB4, **MAY, **at("triggers[0]", event=5, filters=1, filter=16, filter_value=GENESIS), **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target=1, action=5, amount=1, duration=0),
                    **at("steps[0].effects[1]", target=1, action=7, amount=3, duration=0),
                    **at("steps[0].effects[2]", target="0x1b0000", action=1, amount=10000, duration=1)},
            "_note": GAME_NOTE + "FC02/024's frame (event 5 rode upon + clan filter, LB4, [CB1]): draw one, Soul Charge 3, your vanguard "
                     "+10000 EOT"},
        1: {"from": "BT04/018#1", "entries": {"steps[0].effects[1]": SC},
            "set": {"steps[0].effects[0].amount": 1000, **at("steps[0].effects[1]", target=1, action=7, amount=1, duration=0)},
            "_note": GAME_NOTE + "BT04/018#1 (VC: attacks a vanguard): Soul Charge 1 and this unit +1000 EOB"}},
    "PR/0115EN": {0: alk(), 1: {"from": PLACED_OTHER, "entries": {"steps[0].costs[0]": SB_COST, "steps[0].selects[0]": RC_SEL,
                                                          "steps[0].effects[0]": TO_HAND_RC, "steps[0].effects[1]": POWER_EOT},
                      "set": {**MAY, "triggers[0].event": 1, **at("steps[0].costs[0]", cost=SB1),
                              **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=16, filter_value=BERMUDA, number="0x10001",
                                   chooser=256),
                              **at("steps[0].effects[0]", target="0x1b0000", action=28),
                              **at("steps[0].effects[1]", target="0x210000", action=1, amount=5000, duration=1)},
                      "_note": GAME_NOTE + "BT04/013#0 frame on event 1 (placed on VC), [SB1] (may pay): up to one Bermuda Triangle "
                               "rear-guard back to your hand (28), this unit +5000 EOT"}},
    "PR/0117EN": {
        0: {"from": ACT_POWER,
            "steps": {"1": "BT04/075#1:0", "2": "BT09/012#1:0"},
            "entries": {"steps[0].costs[1]": SB_COST, "steps[0].selects[0]": RC_SEL, "steps[0].effects[0]": TO_HAND_RC,
                        "steps[0].effects[1]": POWER_EOT, "steps[1].selects[0]": "BT04/075#1:steps[0].selects[0]",
                        "steps[1].effects[0]": CALL, "steps[2].conditions[0]": COUNT, "steps[2].effects[0]": DRAW},
            "clear": ["steps[1].costs[0]", "steps[1].conditions[0]", "steps[1].effects[1]", "steps[1].effects[2]", "steps[2].costs[0]",
                      "steps[2].selects[0]"],
            "set": {**LB4, **ONCE, "steps": 3, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].costs[1]", cost=SB1),
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=16, filter_value=BERMUDA, number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=28),
                    **at("steps[0].effects[1]", target="0x210000", action=1, amount=3000, duration=1),
                    **at("steps[1].selects[0]", zone="0x40001", filters=1, filter=2, filter_value=CORAL, number="0x10001", chooser=256),
                    **at("steps[1].effects[0]", target="0x1b0000", action=22, amount=0, duration=0),
                    **at("steps[2].conditions[0]", **cond(80)), "steps[2].effects[0].amount": 2},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4, once per turn, [CB1 & SB1]): one Bermuda Triangle rear-guard back to your "
                     "hand, this unit +3000 EOT; up to one card with Coral (part 134) from your hand into the soul; if you did, draw two"},
        1: {"from": "BT01/039#0", "entries": {"steps[0].conditions[0]": COUNT},
            "set": {**at("steps[0].conditions[0]", **cond(5, zone="0x80001", filters=1, filter=1, filter_value=AURORA_STAR_CORAL)),
                    "steps[0].effects[0].amount": 2000, "steps[0].effects[0].duration": 0},
            "_note": GAME_NOTE + "BT01/039#0 (CONT on VC) with a card named Aurora Star, Coral in your soul (kind 5 on 0x80001): "
                     "+2000, duration 0 = always (as BT01/004#0)"}},
    "PR/0119EN": {
        0: merge(attack_steps(5, lambda k: cond(7, zone="0x80001", filters=1, filter=2, filter_value=BLASTER, count=k, count_compare=1),
                              0, crit_from=1, cost=(CB_COST, {"cost": CB1})),
                 {"entries": {"steps[0].costs[1]": RETIRE_COST, "steps[0].effects[0]": "D-BT07/019#0:steps[0].effects[0]"},
                  "set": {**at("steps[0].costs[1]", cost="0x30007", filters=1, filter=16, filter_value=SHADOW),
                          **at("steps[0].effects[0]", target="0x210000", action=45, amount=1, amount2=5000, replace=2,
                               replace_value=BLASTER, duration=2)},
                  "_note": GAME_NOTE + "BT04/018#1 with LB4, [CB1 & retire three of your Shadow Paladin rear-guards] (may pay) in five "
                           "steps: +5000 per card with Blaster (part 1) in your soul (action 45 + the effect's filter pair, any number), +1 "
                           "critical EOB per card in steps 1-5 (a sixth critical changes nothing: six damage is the game)"}),
        1: {"from": "BT04/018#1", "entries": {"steps[0].conditions[0]": COUNT},
            "set": {"triggers[0].event": 3, **at("steps[0].conditions[0]", **cond(7, zone="0x80001", filters=1, filter=2,
                                                                                    filter_value=BLASTER, count=1, count_compare=1)),
                    "steps[0].effects[0].amount": 2000},
            "_note": GAME_NOTE + "BT04/018#1 on event 3 (this unit attacks) with a card with Blaster in the soul: +2000 EOB"}},
    "PR/0121EN": {0: freed()},
    "PR/0122EN": {
        0: {"from": "BT09/024#0", "entries": {"steps[0].costs[1]": RETIRE_COST, "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": RETIRE},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, "flags": "0x10000", "circle": 1, **at("steps[0].costs[0]", cost=CB1),
                    **at("steps[0].costs[1]", cost="0x20007", filters=1, filter=16, filter_value=SHADOW),
                    **at("steps[0].selects[0]", zone="0x3000e", filters=0, filter=0, filter_value=0, number="0x20001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=15, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT09/024#0's frame (event 123, VC), LB4, [CB1 & retire two Shadow Paladin rear-guards] (may pay): up to "
                     "two of your opponent's rear-guards retired"},
        1: act_plus_2000()},
    "PR/0124EN": {
        0: {"from": ACT_POWER, "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[1]": H.CANNOT_STAND},
            "set": {**LB4, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB2), "steps[0].effects[0].amount": 10000,
                    **at("steps[0].selects[0]", number="0x10001", chooser=256),
                    **at("steps[0].effects[1]", target="0x1b0000", action=146, amount=0, duration=4)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4, [CB2]): this unit +10000 EOT, one of your opponent's rear-guards cannot "
                     "stand in their next stand phase (action 146, duration 4)"},
        1: retire_all_small()},
    "PR/0126EN": {
        0: {"from": ACT_POWER, "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT, "steps[0].costs[1]": SB_COST,
                                          "steps[0].selects[0]": "BT04/002#0:steps[0].selects[0]", "steps[0].effects[0]": CALL,
                                          "steps[0].effects[1]": H.SHUFFLE},
            "set": {**LB4, "circle_count": 1, "circle": 1, "steps[0].conditions_count": 2,
                    **at("steps[0].conditions[0]", **cond(7, zone="0x30001", count=4, count_compare="0x10001")),
                    **at("steps[0].conditions[1]", **cond(7, zone="0x30001", count=4, count_compare=2)),
                    **at("steps[0].costs[0]", cost=CB1), **at("steps[0].costs[1]", cost=SB1),
                    **at("steps[0].selects[0]", zone="0x50001", filters=1, filter=16, filter_value=ROYAL, grade=0, grade_compare=0,
                         place=1, number="0x10002", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=4),
                    **at("steps[0].effects[1]", target=1, action=12)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame (LB4, [CB1 & SB1]), you have exactly four rear-guards (kind 7 on 0x30001, "
                     "4 or more AND 4 or less): up to one Royal Paladin from the deck called to an open RC, shuffle"},
        1: unlock_act()},
    "PR/0127EN": {0: {"from": H.CB_ATTACK, "entries": {"steps[0].costs[0]": RETIRE_COST},
                      "set": {**LB4, "flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                              **at("steps[0].costs[0]", cost="0x10007", filters=1, filter=16, filter_value=SHADOW),
                              "steps[0].effects[0].amount": 10000},
                      "_note": GAME_NOTE + "EB02/008#0 on VC, event 12, LB4, [retire one of your Shadow Paladin rear-guards] (may pay): "
                               "+10000 EOB"}},
    "PR/0128EN": {0: {"from": PLACED_OTHER,
                      "entries": {"steps[0].costs[0]": H.DISCARD_G3, "steps[0].selects[0]": OPP_RG, "steps[0].selects[1]": RC_SEL,
                                  "steps[0].effects[0]": LOCK, "steps[0].effects[1]": CHOSEN_POWER},
                      "set": {**LB4, **MAY, **at("triggers[0]", event=5, filters=1, filter=16, filter_value=LJ),
                              **at("steps[0].costs[0]", cost="0x10003", zone="0x40009", filters=0, filter=0, filter_value=0, grade=3,
                                   grade_compare=1),
                              **at("steps[0].selects[0]", number="0x30001", chooser=256),
                              **at("steps[0].selects[1]", zone="0x20001", filters=0, filter=0, filter_value=0, number="0x10001", chooser=0),
                              **at("steps[0].effects[0]", target="0x1b0000", action=242),
                              **at("steps[0].effects[1]", target="0x1c0000", action=1, amount=10000, duration=1)},
                      "_note": GAME_NOTE + "FC02/024's frame (event 5 + clan filter, LB4): [discard a grade 3 or greater card] (may pay): up to "
                               "three of your opponent's rear-guards locked, your vanguard +10000 EOT"}},
}

HIDDEN = {
    "PR/0116EN": [pacifica_granted()],
}

TEXT_ONLY = {
    "PR/0147EN #0": "a card is put into your soul during your main phase (no event for 'any card into the soul')",
    "PR/0108EN #0": "search a card with the same name as a Neo Nectar in your VC / RC (no 'same name as a unit in a zone' filter)",
    "PR/0115EN #0": "ride a grade 3 Bermuda Triangle from the hand as rest, then the soul card back and draw",
    "PR/0116EN #0 #1": "grants an AUTO to the vanguard; the soul ACT that swaps with Top Idol, Pacifica",
}


def merge_into(h=H):
    for c, ab in HAND.items():
        h.HAND[c] = ab
    for c, rows in HIDDEN.items():
        if rows:
            h.HIDDEN.setdefault(c, []).extend(rows)


merge_into()
