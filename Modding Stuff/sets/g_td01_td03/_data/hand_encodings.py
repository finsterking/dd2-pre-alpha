"""Hand encodings for the G-TD01 / G-TD02 / G-TD03 trial decks (Gear Chronicle, Royal Paladin, Neo Nectar; Feb 2015) in mod
vintage_g_td01_td03. Same format as sets/bt17/_data/hand_encodings.py (its helpers are in encode_lib.py); apply_hand.py writes
these into the specs, the printed texts stay. G-TD02/001 and G-TD03/001 use their OLD printed text (make_specs.OLD_TEXT).

Facts used (show_rows.py, 2026-11-12): Stride = kind 8 row with cost 0x3001b (DZ-BT06/005#0, on the "(cannot be in your main
deck)" paragraph; the Stride paragraph itself has no row, as on retail DZ-BT06/005). Generation Break = header keyword 15 (GB1) /
16 (GB2) (D-SS03/006#0, D-SS03/001#0), counted by the game on face-up G units on VC + G zone. Event 186 your G unit strides
during your turn (DZ-BT06/FFR17#1), 14 this unit's attack hits a vanguard, 12 attacks a vanguard, 41 boosts a vanguard,
26 intercepts, 100 is attacked (EB01/034#1), 1 placed on VC, 2 placed on RC, 330 forerunner. Deck zone 0x5007f after action 174
= same name as the unit chosen before (BT08/028#1); 0x5001f / 0x1001f = same name as the card chosen in select 0 (BT09/010#1);
zone low 0x82 = other than this card + the same name as it (exe oracle zonelows; DZ-BT02/061#0 uses 0x30082).
Zone low 0xE2 (ours, engine 10.6.143 approxfix.c) = the same name as one of your units (VC, Legion mate, RC). CONT grant of a row to units = action 18, amount = row
(DZ-LBT01/001#0). Select grade compare 1 >=, 2 <=, 5 =; filter 3 = different name from card id V, 19 = grade <= V.
"""
from encode_lib import *  # noqa: F401,F403

GEAR_CHRONICLE, NEO_NECTAR = 19, 25
KNIGHT_OF_TWIN_SWORD = 31026            # G-TD02/006 (this mod)
BOOSTED = ("DZ-BT08/070#1:steps[0].conditions[0]", NOF)                 # this unit is boosted (its name filter cleared)
STRIDE_TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0},
               "_note": "the Stride rule's text; its row (kind 8, cost 0x3001b, DZ-BT06/005#0) is on paragraph #0, as on retail DZ-BT06/005",
               "_close": "exact: Stride works from the #0 row (engine gunits.c, user-confirmed 2026-10-30 on G-TD01/001)"}


def gb(n, enc):
    enc = merge(enc)
    enc.setdefault("set", {})["keyword"] = 14 + n
    enc["_note"] = enc.get("_note", "") + f"; Generation Break {n} = keyword {14 + n}"
    return enc


def vc_attack_vg(amount):
    return {"from": ATTACK_VG, "set": {"steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 (VC: attacks a vanguard, +N until end of that battle), +{amount}"}


def rc_gb1_attack(amount=3000):
    return gb(1, {"from": ATTACK_VG, "set": {"circle": 2, "steps[0].effects[0].amount": amount},
                  "_note": f"BT04/018#1 on RC: attacks a vanguard, +{amount} until end of that battle"})


INTERCEPT = {"from": "BT02/056#0", "clear": ["steps[0].conditions[0]"],
             "_note": "BT02/056#0 (intercepts: shield +5000 until end of that battle) without its clan-vanguard condition"}
ATTACKED = {"from": "EB01/034#1", "clear": ["steps[0].conditions[0]"], "set": {"circle_count": 2, "circle": "0x20001"},
            "_note": "EB01/034#1 (event 100 this unit is attacked, +5000 until end of that battle) on VC and RC, no boost condition"}
BOOST4 = gb(1, {"from": "BT05/056#0", "clear": ["steps[0].conditions[0]"],
                "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0},
                "_note": "BT05/056#0 (RC: boosts a vanguard, event 41: the boosted unit +4000 until end of that battle) without "
                         "its clan filter and hand condition"})
SENTINEL = {"from": "BT01/011#0", "_note": "Sentinel (BT01/011#0)"}
FORERUNNER = {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0, event 330)"}
OPP_G2 = {"steps[0].selects[0].zone": "0x30011", "steps[0].selects[0].grade": 2, "steps[0].selects[0].grade_compare": 2}   # low 0x11 = opponent's + grade (0x0e never reads the grade, exe check)


def same_name_call(event, circle, cost=(), conds=(), sel_zone="0x30001", plus=None, what=""):
    """Choose one of your rear-guards, search the deck for up to one card with the same name, call it to RC, shuffle
    (BT08/028#1's two steps: select + action 174, then deck zone 0x5007f + call + shuffle); plus = that unit +N EOT."""
    enc = {"from": "BT08/028#1", "clear": [] if conds else ["steps[0].conditions[0]"],
           "set": {"kind": 2, **at("steps[0].selects[0]", zone=sel_zone, **NOF)},
           "_note": f"BT08/028#1 (choose a rear-guard, same-name deck search, call, shuffle) on event {event}: {what}"}
    if plus:
        # 0x1f0000 = the card the effect just before called (check_refs), so the power goes between the call and the shuffle
        ent(enc, "steps[1].effects[1]", CHOSEN_POWER, target="0x1f0000", amount=plus, duration=1)
        ent(enc, "steps[1].effects[2]", SHUFFLE, target=1)
        enc["_note"] += f", the called unit +{plus} until end of turn"
    if cost:
        enc["set"].update(MAY)
    return with_header(enc, event=event, circle=circle, cost=cost, conds=conds)


def deck_grade_call(event, circle, grade, cost=(), conds=(), filt=None, what=""):
    return deck_call_on(event, list(cost), filt, what, circle=circle, number="0x10002", place=0, grade=grade, conds=conds)


HAND = {
    # ---- G-TD01 Gear Chronicle ----
    "G-TD01/001": {1: STRIDE_TEXT,
                   2: {"from": "BT06/005#0", "clear": ["steps[0].conditions[0]", "steps[0].conditions[1]", "steps[0].costs[0]",
                                                       "steps[1].conditions[1]", "steps[2].conditions[0]", "steps[2].selects[0]"],
                       "entries": {"steps[1].conditions[0]": "DZ-BT07/112#0:steps[0].conditions[0]",
                                   "steps[1].costs[0]": CB_COST, "steps[2].effects[0]": SHUFFLE},
                       "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].target_number": 4,
                               **at("steps[1].conditions[0]", zone="0x1e0000"),
                               "steps[1].costs[0].cost": "0x40001",
                               **at("steps[1].effects[0]", action=ACT_EXTRA_TURN, target="0x210000", target_number=0,
                                    amount=0, duration=0)},
                       "_note": "BT06/005#0's frame (VC: attack hits a vanguard, event 14, may pay): reveal the top 4 (action 8 on "
                                "0x190001); if the revealed cards (0x1e0000) have 4 or more different grades (DZ-BT07/112#0's "
                                "condition 100), [CB4], action 910 = you get an additional turn (engine 10.6.149 extraturn.c, "
                                "the game's own turn queue, as retail Liael=Odium); then shuffle (BT04/002#0's action 12). The "
                                "reveal is not optional (the text's 'you may reveal' only gives away information)",
                       "_close": "exact once engine 10.6.149 is installed (action 910); an older engine ignores the turn"}},
    "G-TD01/002": {0: {"from": "D-SS03/001#0", "_note": "retail Chronojet's GB2 row (D-SS03/001#0, same wording)"},
                   1: {"from": "DZ-BT06/FFR17#1", "set": MAY,
                       "_note": "retail Chronojet's Stride row (DZ-BT06/FFR17#1, event 186), may pay"}},
    "G-TD01/004": {0: gb(1, vc_attack_vg(6000)),
                   1: {"from": "DZ-BT06/FFR17#1", "set": {**MAY, "circle_count": 0, "circle": 0, "triggers[0].event": 1,
                                                         "steps[0].costs[0].cost": CB2, **OPP_G2},
                       "_note": "DZ-BT06/FFR17#1 on event 1 (placed on VC) with [CB2]: an opponent's grade 2 or less rear-guard to "
                                "the bottom of their deck"}},
    "G-TD01/006": {0: gb(1, {"from": "DZ-BT06/FFR17#1", "entries": {"steps[0].conditions[0]": BOOSTED[0]},
                             "set": {**MAY, "circle": 2, "triggers[0].event": 12, **at("steps[0].conditions[0]", **NOF), **OPP_G2},
                             "_note": "DZ-BT06/FFR17#1 ([CB1] opponent's rear-guard to the deck bottom) on RC, event 12, if boosted "
                                      "(DZ-BT08/070#1's condition, no name filter), grade 2 or less"})},
    "G-TD01/007": {0: rc_gb1_attack()},
    "G-TD01/008": {0: INTERCEPT},
    "G-TD01/010": {0: rc_gb1_attack()},
    "G-TD01/011": {0: ATTACKED},
    "G-TD01/012": {0: BOOST4},
    "G-TD01/013": {0: SENTINEL, 1: pg()},
    "G-TD01/014": {0: FORERUNNER,
                   1: gb(1, {"from": "BT02/030#0", "clear": ["steps[1].conditions[0]"],
                             "entries": {"steps[1].selects[0]": "DZ-BT04/034#0:steps[0].selects[0]"},
                             "set": at("steps[1].selects[0]", **NOF),
                             "_note": "BT02/030#0 (ACT RC [CB1 & this into soul]: deck search, reveal, to hand, shuffle) with "
                                      "DZ-BT04/034#0's grade 3 select (no name filter)"})},
    "G-TD01/019": {0: {"from": "BT02/059#0", "set": {"steps[0].selects[0].filter_value": GEAR_CHRONICLE},
                       "_note": "BT02/059#0 (ACT RC [this into soul]: up to one <<clan>> +3000 EOT) for Gear Chronicle"}},

    # ---- G-TD02 Royal Paladin ----
    "G-TD02/001": {1: STRIDE_TEXT,
                   2: deck_grade_call(14, 1, (2, 1), what="VC: attack hits a vanguard, up to one grade 2 or greater card")},
    "G-TD02/002": {
        0: gb(2, {"from": "EB01/004#2", "entries": {"steps[0].effects[1]": "EB01/004#2:steps[0].effects[0]"},
                  "set": {**at("steps[0].effects[0]", target_filters=0, target_filter=0, target_filter_value=0, amount=5000),
                          **at("steps[0].effects[1]", target="0x210000", target_filters=0, target_filter=0, target_filter_value=0,
                               amount=5000)},
                  "_note": "EB01/004#2 (CONT VC during your turn: front row rear-guards 0x30007 +N) without its clan filter, +5000, "
                           "and the same on this unit (0x210000): all units in the front row"}),
        1: fr("DZ-BT06/FFR17#1", flags="0x10000", cost=[CB(1)],
              sel=(HAND_CALL_SELECT, {"filters": 0, "filter": 0, "filter_value": 0, "filter2": 0, "filter2_value": 0,
                                      "place": 0, "number": "0x20002", "chooser": 256}),
              eff=[(CALL, {})], steps={"1": "BT09/092#0:0"},
              sets={"steps": 2, **at("steps[1].selects[0]", zone="0x10001", **NOF, number="0x20001", chooser=256),
                    "steps[1].effects[0].amount": 5000},
              clear=["steps[1].costs[0]"],
              note="DZ-BT06/FFR17#1 (VC: your G unit strides during your turn, [CB1], may pay): up to two cards from hand called "
                   "(D-LBT04/007#1's hand select, no filters), then BT09/092#0's step: up to two of your units +5000 EOT",
              close="exact: 'call them to separate RC' = place 0 in call mode, as retail BT02/011#1, EB02/001#2, BT09/001#0 "
                    "(place 1 = open RC only, D-LBT04/007#1)")},
    "G-TD02/003": {0: gb(1, vc_attack_vg(6000)),
                   1: deck_grade_call(1, None, (2, 1), cost=[CB(2)], what="placed on VC [CB2], up to one grade 2 or greater card")},
    "G-TD02/006": {0: gb(1, deck_grade_call(12, 2, (2, 5), cost=[CB(1)], conds=[BOOSTED],
                                            filt={"filters": 1, "filter": 3, "filter_value": KNIGHT_OF_TWIN_SWORD},
                                            what="RC: attacks a vanguard, if boosted [CB1]: up to one grade 2 card not named "
                                                 "Knight of Twin Sword (filter 3 = different name from id 31026)"))},
    "G-TD02/007": {0: rc_gb1_attack()},
    "G-TD02/008": {0: INTERCEPT},
    "G-TD02/010": {0: rc_gb1_attack()},
    "G-TD02/011": {0: ATTACKED},
    "G-TD02/012": {0: BOOST4},
    "G-TD02/013": {0: SENTINEL, 1: pg()},
    "G-TD02/014": {0: FORERUNNER,
                   1: gb(1, {"from": "BT02/030#0", "clear": ["steps[1].conditions[0]"],
                             "entries": {"steps[1].selects[0]": DECK_SEARCH, "steps[1].effects[0]": CALL},
                             "set": at("steps[1].selects[0]", **NOF, grade=2, grade_compare=5, place=0, number="0x10002", chooser=256),
                             "_note": "BT02/030#0 (ACT RC [CB1 & this into soul], deck search, shuffle) with BT04/002#0's grade "
                                      "select: up to one grade 2 card, called to RC (action 4)"})},

    # ---- G-TD03 Neo Nectar ----
    "G-TD03/001": {1: STRIDE_TEXT,
                   2: same_name_call(14, 1, plus=2000, what="VC: attack hits a vanguard")},
    "G-TD03/002": {
        0: gb(2, {"from": "DZ-LBT01/001#0", "set": {"steps[0].effects[0].target": "0xc0001", "steps[0].effects[0].amount": 2},
                  "_note": "DZ-LBT01/001#0 (CONT VC: units get row N, action 18) on all of your units (0xc0001): hidden row #2",
                  "_close": "exact: hidden row #2 on every unit of yours (zone 0xc0001, as DZ-LBT01/001#0's 0xc0015 for both players)"}),
        1: same_name_call(186, 1, cost=[CB(1)], plus=2000, what="VC: your G unit strides during your turn [CB1]")},
    "G-TD03/004": {0: gb(1, vc_attack_vg(6000)),
                   1: with_header(merge({"_note": "EB03/014#1's three steps: look at the top 5, up to 2 cards called, the rest "
                                                  "stay (the deck is shuffled); event 1 (placed on VC) [CB2], may pay: the looked cards with the same name "
                                                  "as one of your units (zone low 0xE2, engine 10.6.143 approxfix.c), called to "
                                                  "separate RCs (place 0 in call mode)",
                                         "_close": "exact once engine 10.6.143 is installed (zone low 0xE2: vanguard, Legion mate "
                                                   "and rear-guards, names joined with OR); an older engine reads 0xE2 as no "
                                                   "name filter",
                                         "set": {**MAY, "steps[1].selects[0].zone": "0x1a00e2"}},
                                        look_call(5, "0x20002", rest="shuffle"),
                                        {"set": {"steps[1].selects[0].place": 0}}),    # look_call's place 1 = open RC
                                  event=1, cost=[CB(2)])},
    "G-TD03/006": {0: rc_gb1_attack()},
    "G-TD03/007": {0: gb(1, same_name_call(12, 2, cost=[CB(1)], conds=[BOOSTED], sel_zone="0x30006",
                                           what="RC: attacks a vanguard, if boosted [CB1], one of your OTHER rear-guards"))},
    "G-TD03/008": {0: INTERCEPT},
    "G-TD03/010": {0: rc_gb1_attack()},
    "G-TD03/011": {0: BOOST4},
    "G-TD03/012": {0: SENTINEL, 1: pg()},
    "G-TD03/013": {0: ATTACKED},
    "G-TD03/014": {0: FORERUNNER,
                   1: gb(1, {"from": "BT02/030#0", "steps": {"1": "BT09/010#1:1"},
                             "entries": {"steps[0].selects[0]": "BT09/010#1:steps[0].selects[0]"},
                             "clear": ["steps[1].effects[2]"],
                             "set": at("steps[0].selects[0]", zone="0x30006", filters=1, filter=19, filter_value=2,
                                       filter2=0, filter2_value=0),
                             "_note": "BT02/030#0's ACT RC [CB1 & this into soul] with BT09/010#1's steps: one of your other "
                                      "grade 2 or less rear-guards (filter 19 grade <= 2), same-name deck search (0x5001f), "
                                      "call, shuffle"})},
    "G-TD03/019": {0: gb(1, {"from": "BT08/028#1", "clear": ["steps[0].conditions[0]"],
                             "entries": {"steps[0].costs[0]": THIS_TOP, "steps[1].selects[0]": "BT09/092#0:steps[0].selects[0]",
                                         "steps[1].effects[0]": CHOSEN_POWER},
                             "set": {**MAY, **at("triggers[0]", join=1, event=2, filters=0, filter=0, filter_value=0),
                                     **at("steps[0].selects[0]", zone="0x10001", **NOF),
                                     **at("steps[1].selects[0]", zone="0x1001f", **NOF, number="0x20001", chooser=256),
                                     **at("steps[1].effects[0]", target="0x1b0000", amount=5000, duration=1)},
                             "_note": "BT08/028#1's two steps on event 2 (placed on RC), [put this unit on top of your deck] "
                                      "(BT05/022#0's cost), may pay: choose one of your units; up to two of your units with the "
                                      "same name as it (0x1001f) +5000 EOT; shuffle"})},
}

HIDDEN = {
    # Ahsha's granted CONT (row #2): VC / RC, during your turn, if you have another unit with the same name, this unit +5000
    "G-TD03/002": [{"from": "DZ-BT02/061#0",
                    "set": {"kind": 0, "circle_count": 2, "circle": "0x20001",
                            **at("steps[0].conditions[0]", kind=7, zone="0x10082", count=1, count_compare=1),
                            **at("steps[0].effects[0]", target="0x210000", target_compare=0, amount=5000)},
                    "_note": "DZ-BT02/061#0 (CONT, kind 6 none of 0x30082) turned to kind 7 count >= 1 on 0x10082 = your units "
                             "(VC + RC) other than this card with its name, effect on this unit +5000 during your turn",
                    "_close": "exact: zone low 0x82 = q+0x61d other than this card + q+0x62c same name (vgsim oracle zonelows "
                              "2026-11-12), zone high 1 = your VC and RCs"}],
}
STATS = {}
