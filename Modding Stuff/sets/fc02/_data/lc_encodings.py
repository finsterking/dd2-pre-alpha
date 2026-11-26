"""Hand encodings of the Legion Campaign promos in the FC02 mod (PR/0130-0144, 0159-0164; user 2026-11-08: "add them to our fc02
pack"). Imported at the END of hand_encodings.py (the helpers there exist by then) and merged into its HAND / HIDDEN.

Ids: PR/0130 32060 .. PR/0144 32074 (n - 130), PR/0159 32075 .. PR/0164 32080 (n - 159 + 32075). Legion mates that are
retail cards are named by their card id (filter 1 = same name, so every printing counts): CEO Amaterasu 15005, Top Idol, Riviere
19101, King of Knights, Alfred 15000, Ultimate Dimensional Robo, Great Daiyusha 16400, Demon World Marquis, Amon 15401.
Abilities left out of HAND stay text-only placeholders (listed in coverage.md): see TEXT_ONLY below.
"""
import hand_encodings as H
from hand_encodings import (ACT_POWER, CALL, CANNOT_STAND, CB_COST, CHOSEN_POWER, COUNT, DECK_CALL, DISC, MAY, OPP_RG, PART,
                            PLACED_OTHER, POWER_EOT, RC_EVENT_POWER, SB_COST, SC, VG_PART, at, cond, deck_call_on, legion_act,
                            merge, middle_column_attack, on_event_power)

C_THIS_LEGION, C_VG_LEGION = H.C_THIS_LEGION, H.C_VG_LEGION
ONCE, MAY_ONCE = H.ONCE, H.MAY_ONCE
CB1, CB2, CB3, SB1, SB2 = H.CB1, H.CB2, H.CB3, H.SB1, H.SB2
SEEKER, DUO, DIMENSIONAL_ROBO, MACHINING = H.SEEKER, H.DUO, H.DIMENSIONAL_ROBO, 116
GAME_NOTE = "Legion Campaign promo (EN): "


def lid(n):
    return 32060 + n - 130 if n < 150 else 32075 + n - 159


LIGHT_BLAZE, MALCHIDAEL, ASMODEL = lid(131), lid(132), lid(133)
SEIMEI, KUZUNOHA, SKY_TIGER = lid(134), lid(135), lid(137)
TARANTULA, HORNET, TESTER_FOX, RESEARCHER_FOX = lid(138), lid(139), lid(140), lid(141)
QUANCY, DARANICONGO = lid(160), lid(162)
AMATERASU, TOP_IDOL, SUPER_IDOL, ALFRED, DAIYUSHA, AMON = 15005, 19101, 19108, 15000, 16400, 15401
NAMES = lambda a, b: {"filters": 2, "filter": "0x20001", "filter_value": a, "filter2": 1, "filter2_value": b}   # noqa: E731
# NAMES is "A OR B" for selects / costs only: a TRIGGER's filter pairs are all ANDed by the exe (trigger_filter_apply
# 0x1400b2510 never reads the join), so on a trigger it never fired (2026-11-12, BT16/004 tester report). A trigger's "A or
# B" = two trigger records on one event, one name each, join 2 (retail DZ-BT08/038 Cephis).
NAMES_TRIGGERS = lambda event, a, b, **kw: {  # noqa: E731
    f"triggers[{t}].{k}": v for t, n in ((0, a), (1, b))
    for k, v in {"join": 2, "event": event, **kw, "filters": 1, "filter": 1, "filter_value": n, "filter2": 0, "filter2_value": 0}.items()}


def legion(mate, name):
    return legion_act([mate], [name])


def soul_search_call_step():
    return {}


HAND = {
    # ---- Royal Paladin: Seeker, Light Saver Dragon / Seeker, Light Blaze Dragon ----
    "PR/0130": {
        0: legion(LIGHT_BLAZE, "Seeker, Light Blaze Dragon"),
        1: {"from": ACT_POWER,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT,
                        "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]", "steps[0].effects[0]": CHOSEN_POWER},
            "set": {**ONCE, "circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=CB2, **PART(SEEKER)),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].selects[0]", zone="0x10001", filters=0, filter=0, filter_value=0, number="0x30001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", amount=5000, duration=1)},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame, once per turn, [CB2 of Seeker cards], this unit is Legion (1006): up to "
                     "three of your units (zone 0x10001, up to 3) +5000 EOT"},
        2: deck_call_on(14, [DISC()], PART(SEEKER), "[discard a card] (may pay), this unit's attack hits a vanguard (event 14): up "
                        "to one Seeker card called, shuffle", circle=1)},
    "PR/0131": {0: {"from": "TD07/005#0",
                    "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                                "steps[0].effects[0]": CHOSEN_POWER},
                    "clear": ["steps[0].conditions[1]"],
                    "set": {"circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", filter_value=SEEKER),
                            **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0, chooser=256),
                            **at("steps[0].effects[0]", target="0x1b0000", action=1, amount=5000, duration=1)},
                    "_note": GAME_NOTE + "TD07/005#0 (attack hits a vanguard, event 14) on RC, a vanguard with Seeker: one of your "
                             "other units (zone 0x10006) +5000 EOT"}},
    # ---- Angel Feather: Holy Edge Celestial, Malchidael / Dosage Celestial, Asmodel ----
    "PR/0132": {
        0: legion(ASMODEL, "Dosage Celestial, Asmodel"),
        1: {"from": "BT01/039#0", "steps": {"1": "BT01/039#0:0"},
            "entries": {"steps[0].conditions[0]": COUNT, "steps[1].conditions[0]": COUNT},
            "set": {"steps": 2, **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].effects[0]", target="0x10007", action=1, amount=2000, duration="0x80000"),
                    **at("steps[1].conditions[0]", **cond(5, zone="0x70002", **NAMES(MALCHIDAEL, ASMODEL))),
                    **at("steps[1].effects[0]", target="0x10007", action=1, amount=2000, duration="0x80000")},
            "_note": GAME_NOTE + "BT01/039#0 (CONT VC, your turn) in two steps: Legion -> all your front row units (0x10007) +2000; "
                     "a face up damage card (0x70002) named like this card or its mate -> +2000 more",
            "_close": "APPROX: the second step also counts a damage card named like the mate when this unit is not Legion"},
        2: middle_column_attack(3000)},
    "PR/0133": {0: {"from": "TD07/005#0",
                    "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": "BT09/092#0:steps[0].selects[0]",
                                "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CALL},
                    "clear": ["steps[0].conditions[0]", "steps[0].conditions[1]"],
                    "set": {**MAY, "circle_count": 1, "circle": 2, **at("steps[0].costs[0]", cost=CB1),
                            **at("steps[0].selects[0]", zone="0x70002", filters=0, filter=0, filter_value=0, number="0x10002",
                                 chooser=256),
                            **at("steps[0].effects[0]", target="0x210000", action=137, amount=0, duration=0),
                            **at("steps[0].effects[1]", target="0x1b0000", action=4, amount=0, duration=0)},
                    "_note": GAME_NOTE + "TD07/005#0 (attack hits a vanguard) on RC, [CB1] (may pay): a face up damage card is chosen "
                             "(select 0x70002, before this unit moves, so it is never this card), then this unit is put into the "
                             "damage zone (action 137, FightActPutDamageZone) and the chosen card is called",
                    "_close": "APPROX: putting this unit into the damage zone is an effect after the cost, not part of the cost"}},
    # ---- Murakumo: Onmyo Stealth Rogue, Seimei / Transformation Stealth Rogue, Kuzunoha ----
    "PR/0134": {
        0: legion(KUZUNOHA, "Transformation Stealth Rogue, Kuzunoha"),
        1: {"from": ACT_POWER, "steps": {"1": "BT04/002#0:0"},
            "entries": {"steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]", "steps[0].conditions[0]": COUNT,
                        "steps[1].effects[2]": H.SCHEDULE},
            "clear": ["steps[1].conditions[0]", "steps[1].costs[0]"],
            "set": {"steps": 2, "circle_count": 1, "circle": 1, **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=174, amount=0, duration=0),
                    **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         place=0, number="0x20002", chooser=256),
                    **at("steps[1].effects[2]", target="0x210000", amount=3)},
            "_note": GAME_NOTE + "Kasumi Rogue #1's shape (FC02/013 #1) with [CB1], this unit is Legion: step 0 remembers your "
                     "vanguard (action 174), step 1 up to two deck cards with its name called, shuffle; hidden row #3 puts the called "
                     "units on the deck bottom at the end of the turn",
            "_close": "'separate RC' and 'in any order' are the game's own call / bottom acts"},
        2: {"from": "BT01/039#0", "entries": {"steps[0].conditions[0]": COUNT},
            "set": {**at("steps[0].conditions[0]", **cond(5, zone="0x30001", **NAMES(SEIMEI, KUZUNOHA))),
                    "steps[0].effects[0].amount": 3000},
            "_note": GAME_NOTE + "BT01/039#0 (CONT VC, your turn: this unit +N) with a rear-guard named like this card or its mate "
                     "(kind 5 on 0x30001), +3000",
            "_close": "APPROX: 'a unit on your VC' = either name; with only this unit on VC a rear-guard named like the mate counts too"}},
    "PR/0135": {0: {"from": PLACED_OTHER, "steps": {"1": "BT04/002#0:0"},
                    "entries": {"steps[0].costs[0]": SB_COST, "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                                "steps[0].conditions[0]": COUNT, "steps[1].effects[2]": H.SCHEDULE},
                    "clear": ["steps[1].conditions[0]", "steps[1].costs[0]"],
                    "set": {**MAY, "steps": 2, "triggers[0].event": 2, **at("steps[0].costs[0]", cost=SB1),
                            **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                            **at("steps[0].selects[0]", zone="0x30006", filters=1, filter=3, filter_value=KUZUNOHA, number="0x10001",
                                 chooser=0),
                            **at("steps[0].effects[0]", target="0x1b0000", action=174, amount=0, duration=0),
                            **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                                 place=0, number="0x10002", chooser=256),
                            **at("steps[1].effects[2]", target="0x210000", amount=1)},
                    "_note": GAME_NOTE + "BT04/002#0's search frame on event 2 (placed on RC) with [SB1] (may pay), your vanguard is "
                             "Legion (1013): one of your other rear-guards is remembered (174), up to one deck card with its name called, "
                             "shuffle; hidden row #1 puts the called unit on the deck bottom at the end of the turn",
                    # 2026-11-11 audit: filter 3 = different name from card id V (as BT16's filter 3 select)
                    "_close": "exact: 'not named Kuzunoha' = select filter 3 (different name from Kuzunoha's id)"}},
    # ---- Pale Moon: Cracking Beast Tamer / Barking Sky Tiger ----
    "PR/0136": {
        0: legion(SKY_TIGER, "Barking Sky Tiger"),
        1: {"from": "BT04/002#0", "steps": {"1": "BT04/002#0:0"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": SC, "steps[1].selects[0]": H.SOUL_SELECT,
                        "steps[1].effects[0]": CALL},
            "clear": ["steps[0].conditions[0]", "steps[0].selects[0]", "steps[0].effects[1]", "steps[1].conditions[0]", "steps[1].costs[0]",
                      "steps[1].effects[1]"],
            "set": {**MAY, "steps": 2, "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=483),
                    **at("triggers[1]", join=0, event=0), **at("steps[0].costs[0]", cost=CB2),
                    **at("steps[0].effects[0]", target=1, action=7, amount=2, duration=0),
                    **at("steps[1].selects[0]", filters=0, filter=0, filter_value=0, place=0, number="0x30002", chooser=0),
                    **at("steps[1].effects[0]", target="0x1b0000", action=4, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT04/002#0's frame on event 483 (this unit Legions) with [CB2] (may pay): SC2 (action 7), then up to "
                     "three cards of your soul called (BT07/004#0's soul select)"},
        2: merge(on_event_power(395, 3000, what="your unit placed on RC from the soul"), {"set": {"circle": 1}})},
    "PR/0137": {0: merge(on_event_power(906, 3000, cond_kind=C_VG_LEGION, what="another of your units placed on RC from the soul"),
                         {"set": {"circle": 2}})},
    # ---- Megacolony: Machining Tarantula mk II / Machining Hornet mk II ----
    "PR/0138": {
        0: legion(HORNET, "Machining Hornet mk II"),
        1: {"from": H.DRIVE_STAND,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT, "steps[0].effects[0]": CANNOT_STAND},
            "clear": ["steps[0].selects[0]"],
            "set": {**MAY, **at("steps[0].costs[0]", cost=CB1), **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **NAMES_TRIGGERS("0x5010d", TARANTULA, HORNET, grade=3),   # BT01/008#1's own event + grade on both records
                    **at("steps[0].effects[0]", target="0x2000e", action=146, amount=0, duration=4)},
            "_note": GAME_NOTE + "BT01/008#1 (VC: drive check reveals + trigger filters) with [CB1] (may pay), this unit is Legion: the "
                     "revealed card is named like this card or its mate (a unit on VC in Legion); all your opponent's vanguards "
                     "(0x2000e) cannot stand (146, duration 4)"},
        2: {"from": ACT_POWER,
            "entries": {"steps[0].costs[0]": SB_COST, "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": CANNOT_STAND},
            "set": {"circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=SB2, **PART(MACHINING))},
            "_note": GAME_NOTE + "BT02/057#0's ACT frame on VC with [SB2 of Machining cards (part 116)]: one of your opponent's "
                     "rear-guards cannot stand (146)"}},
    "PR/0139": {0: {"from": PLACED_OTHER,
                    "entries": {"steps[0].conditions[0]": COUNT, "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": CANNOT_STAND},
                    "clear": ["steps[0].costs[0]"],
                    "set": {"triggers[0].event": 2, **at("steps[0].conditions[0]", **cond(C_VG_LEGION))},
                    "_note": GAME_NOTE + "BT04/013#0's frame on event 2 (placed on RC), your vanguard is Legion (1013): one of your "
                             "opponent's rear-guards cannot stand (146)"}},
    # ---- Great Nature: Magic Scientist, Tester Fox / Illusion Scientist, Researcher Fox ----
    "PR/0140": {
        0: legion(RESEARCHER_FOX, "Illusion Scientist, Researcher Fox"),
        1: {"from": RC_EVENT_POWER, "steps": {"1": "BT09/012#1:0"},
            "entries": {"steps[0].conditions[0]": COUNT, "steps[0].selects[0]": H.TURN_FACE_UP, "steps[0].effects[0]": H.FACE_UP,
                        "steps[0].conditions[1]": COUNT, "steps[1].conditions[1]": COUNT,
                        "steps[1].conditions[0]": COUNT, "steps[1].effects[0]": H.DRAW,
                        "steps[1].selects[0]": H.DROP_SELECT, "steps[1].effects[1]": H.TO_BOTTOM},
            "clear": ["steps[1].costs[0]"],
            "set": {"steps": 2, "circle": 1, "triggers[0].event": 298,
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[1].conditions[0]", **cond(5, zone="0x2e0000", **NAMES(TESTER_FOX, RESEARCHER_FOX))),
                    "steps[0].conditions_count": 2, "steps[1].conditions_count": 2,
                    **at("steps[0].conditions[1]", **cond(1022)), **at("steps[1].conditions[1]", **cond(1022)),
                    "steps[1].effects[0].amount": 1, "steps[1].effects_count": 2,
                    **at("steps[1].selects[0]", filters=0, filter=0, filter_value=0, number="0x2000C"),   # mode 0xC = choose (2 = card + circle)
                    **at("steps[1].effects[1]", target="0x1b0000")},
            "_note": GAME_NOTE + "FC02/026 #1's frame (event 298: during your turn your rear-guard goes to the drop zone) + 1022 (your end phase): this unit is "
                     "Legion: a face down damage card face up; step 1: the unit (0x2e0000) is named like this card or its mate: "
                     "draw one, up to two drop cards (BT06/028#0's select, mode 0xC, up to 2) to the deck bottom (EB03/028#0's action 41)",
            "_close": "exact: 'during your end phase' = engine condition 1022 (your end phase) on both steps"}},
    "PR/0141": {0: {"from": "TD07/005#0", "steps": {"1": "BT04/002#0:0"},
                    "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                                "steps[0].conditions[0]": COUNT, "steps[1].effects[0]": H.TO_HAND},
                    "clear": ["steps[0].conditions[1]", "steps[1].conditions[0]", "steps[1].costs[0]"],
                    "set": {**MAY, "steps": 2, "circle": 2, "triggers[0].event": 390, **at("steps[0].costs[0]", cost=CB1),
                            **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                            **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, number="0x10001",
                                 chooser=0),
                            **at("steps[0].effects[0]", target="0x1b0000", action=174, amount=0, duration=0),
                            **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                                 place=0, number="0x10001", chooser=256),
                            **at("steps[1].effects[0]", target="0x1b0000", action=10, amount=0, duration=0)},
                    "_note": GAME_NOTE + "event 390 (during your end phase this unit goes from RC to the drop zone) with [CB1] (may "
                             "pay), your vanguard is Legion: a unit on your VC is remembered (174), up to one deck card with its name "
                             "goes to your hand (10), shuffle"}},
    # ---- Oracle Think Tank / Bermuda Triangle / Royal Paladin: Legion with a mate from a main set ----
    "PR/0142": {0: legion(AMATERASU, "CEO Amaterasu")},
    "PR/0143": {
        0: legion(TOP_IDOL, "Top Idol, Riviere"),
        1: {"from": "BT09/024#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": H.DISCARD, "steps[0].conditions[0]": COUNT,
                        "steps[0].effects[0]": H.STAND_SELF},
            "clear": ["steps[0].selects[0]"],
            "set": {**H.MAY_ONCE, "circle": 1, **at("steps[0].costs[0]", cost=CB3),
                    **at("steps[0].costs[1]", cost="0x30003", filters=0, filter=0, filter_value=0),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].effects[0]", target="0x20001", action=17, amount=0, duration=0)},
            "_note": GAME_NOTE + "BT09/024#0's frame (event 123: end of the battle this unit attacked a vanguard) on VC, once per "
                     "turn, [CB3 & discard three cards] (may pay), this unit is Legion: STAND your vanguards (action 17 on 0x20001)"},
        2: deck_call_on(4, None, {"filters": 1, "filter": 1, "filter_value": TOP_IDOL}, "this unit rides a card named Super Idol, "
                        "Riviere (event 4 + trigger filter): up to one Top Idol, Riviere to your hand, shuffle", circle=None, number="0x10001",
                        extra={**at("triggers[0]", filters=1, filter=1, filter_value=SUPER_IDOL),
                               **at("steps[0].effects[0]", target="0x1b0000", action=10)})},
    "PR/0144": {0: legion(ALFRED, "King of Knights, Alfred")},
    # ---- Bermuda Triangle: Duo Falling Heart, Victoria / Duo Falling Heart, Quancy ----
    "PR/0159": {
        0: legion(QUANCY, "Duo Falling Heart, Quancy"),
        1: {"from": DECK_CALL,
            "entries": {"steps[0].effects[0]": "D-LBT01/016#0:steps[0].effects[0]",
                        "steps[0].effects[1]": "D-LBT01/045#0:steps[0].effects[0]",
                        "steps[0].effects[2]": "D-LBT01/045#0:steps[0].effects[1]",
                        "steps[0].selects[1]": "BT07/017#1:steps[1].selects[0]"},
            "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"],
            "set": {"steps": 1, "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=483), **at("triggers[1]", join=0, event=0),
                    "steps[0].selects_count": 2, "steps[0].effects_count": 3,
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=2, filter_value=DUO, grade=0, grade_compare=0,
                         place=0, number="0x10001", chooser=256),
                    **at("steps[0].selects[1]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         place=0, number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=28),
                    **at("steps[0].effects[1]", target="0x1c0000", action=11),
                    **at("steps[0].effects[2]", target=1, action=12)},
            "_note": GAME_NOTE + "event 483 (this unit Legions); ONE step like D-LBT01/045 (gfix-engine-5 2026-11-22: chosen lists "
                     "purge moved cards before every select, the old 2-step row found nothing in game): select 0 = one of your "
                     "rear-guards with Duo (part 407), select 1 = up to one deck card with its name (zone low 0x1F); list 0 back "
                     "to your hand (28), list 1 revealed to the hand (11), shuffle (12)",
            "_close": "exact (zone low 0x1f reads the name from the LIVE card of the last chosen record, exe-checked 2026-11-09)"},
        2: middle_column_attack(3000)},
    "PR/0160": {0: {"from": PLACED_OTHER,
                    "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SB_COST, "steps[0].effects[0]": H.DRAW},
                    "clear": ["steps[0].selects[0]"],
                    "set": {**MAY, "triggers[0].event": 288, **at("steps[0].costs[0]", cost=CB1), **at("steps[0].costs[1]", cost=SB1),
                            "steps[0].effects[0].amount": 1},
                    "_note": GAME_NOTE + "BT04/013#0's frame on event 288 (this unit returned to hand from RC) with [CB1 & SB1] "
                             "(may pay): draw a card"}},
    "PR/0161": {
        0: legion(DARANICONGO, "Shura Stealth Dragon, Daranicongo"),
        2: middle_column_attack(3000)},
    "PR/0163": {
        0: legion(DAIYUSHA, "Ultimate Dimensional Robo, Great Daiyusha"),
        1: {"from": "BT01/039#0",
            "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT, "steps[0].effects[0]": H.CRIT_CONT},
            "set": {"steps[0].conditions_count": 2, **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].conditions[1]", **cond(7, zone="0x80001", count=3, count_compare=1, **PART(DIMENSIONAL_ROBO))),
                    **at("steps[0].effects[0]", target="0x210000")},
            "_note": GAME_NOTE + "BT01/039#0 (CONT VC, your turn) with Legion (1006) AND three or more Dimensional Robo cards in the "
                     "soul (kind 7 on 0x80001): +1 critical (DZ-BT07/016#0's effect, during your turn)"}},
    "PR/0164": {
        0: legion(AMON, "Demon World Marquis, Amon"),
        2: {"from": RC_EVENT_POWER, "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": SC},
            "set": {**ONCE, "circle": 1, "triggers[0].event": 328,
                    **at("steps[0].conditions[0]", **cond(7, zone="0x1000b", count=1, count_compare=1, filters=1, filter=1,
                                                          filter_value=AMON)),
                    **at("steps[0].effects[0]", target=1, action=7, amount=3, duration=0)},
            "_note": GAME_NOTE + "D-LBT01/053#0's frame on VC, event 328 (your opponent's rear-guard put into the drop zone by your "
                     "card's effect), once per turn, another unit named Demon World Marquis, Amon in this unit's column (0x1000b): SC3",
            "_close": "APPROX: 'a unit with Amon in its card name in your middle column' is the mate (named by id) in this unit's column"}},
}

HIDDEN = {
    "PR/0134": [{"from": H.EOT_BOTTOM, "set": {"steps[0].effects[0].target": "0x6b0000"},
                 "_note": "hidden row #3 (scheduled by #1): the units this ability called to the deck bottom at the end of the turn"}],
    "PR/0135": [{"from": H.EOT_BOTTOM, "set": {"steps[0].effects[0].target": "0x6b0000"},
                 "_note": "hidden row #1 (scheduled by #0): the unit this ability called to the deck bottom at the end of the turn"}],
}

TEXT_ONLY = {}       # all done since 2026-11-08: lc2_encodings.py


def merge_into(h=H):
    for code, ab in HAND.items():
        h.HAND[code] = ab
    for code, rows in HIDDEN.items():
        h.HIDDEN.setdefault(code, []).extend(rows)


merge_into()
