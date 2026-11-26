"""Hand encodings for TD14 "Seeker of Hope" (Royal Paladin, the first vintage product with Legion), same format as
sets/bt15/_data/hand_encodings.py. Vintage Legion rides on the engine's D-Legion (vgdd2_engine.c: action 441 = attach the
chosen deck card as this unit's mate, 442 = record the Legion, once per stay on VC; condition 1006 = this unit is in Legion,
1007 = it has not performed Legion yet; the power rule leader + mate while the leader attacks; stand / rest together; the mate
to soul when the leader leaves) plus legion.c (engine 10.6.73): event 483 = this unit performed Legion, condition 1093 = your
vanguard is in Legion. The Legion ACT copies DZ-BT09/008 Daikaiser's row shape: conditions (opponent's vanguard grade 3 or
greater, 1007, four cards in the drop zone), cost 0x4000b on zone 0x60001 (four drop cards to the deck bottom = "return four
cards from your drop zone into your deck"; the mate search shuffles), the mate chosen by id from the deck, effects 442, 441,
shuffle. The card text shows the engine's D-Legion badge {i:50} for the Legion seal (fix_texts.py).
"""
ROYAL_PALADIN = 2
SEEKER = 404                                           # new name part (apply_same_shape.py -> new_name_parts.json)
EXTRA_PARTS = {}
PART_JP = {"Seeker": "探索者"}
BBS, VALROD = 17445, 17444                             # TD14/005 Blaster Blade Seeker, TD14/004 Natural Talent Seeker, Valrod
MAY = {"flags": "0x10000"}
NO_LB = {"keyword": 0, "active_kind": 0, "active_value": 0}
CB1 = "0x10001"
OPP_VG_G3 = "DZ-BT04/002#1:steps[0].conditions[0]"     # kind 5 zone 0x20011 grade 3 compare 1: opponent's vanguard grade 3+
COUNT = "BT06/089#0:steps[0].conditions[0]"            # kind 7 zone 0x7000e count 3 compare 1
VG_PART = "BT05/014#0:steps[0].conditions[0]"          # kind 5 zone 0x20001 name part
THIS_BOTTOM = "BT09/047#0:steps[0].costs[1]"           # cost type 0xB (to the deck bottom)
CB_COST = "BT02/057#0:steps[0].costs[0]"               # counter blast (cost value N)
DECK_NAMED = "BT04/075#1:steps[0].selects[0]"          # zone 0x50001 filter 1 id, up to one (mode 1)
OPP_RG_GRADE = "BT04/005#1:steps[0].selects[0]"        # opponent's rear-guards by grade (zone 0x30011 grade compare)
POWER_EOT = "BT09/007#0:steps[0].effects[0]"           # this unit +N until end of turn
CALL = "BT04/002#0:steps[0].effects[0]"                # action 4 on the chosen card
SHUFFLE = "BT04/002#0:steps[0].effects[1]"             # shuffle your deck
RETIRE = "BT01/033#1:steps[0].effects[0]"              # action 15 on the chosen unit
ATTACK_VG_POWER = "BT04/018#1"                         # VC: when this unit attacks a vanguard, +2000 until end of that battle


def cid(n):
    """Id of TD14/NNN."""
    return 17440 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def legion_act(mate_id, mate_name):
    """[Legion 20000] "mate": opponent's vanguard grade 3+, not yet this stay on VC, four drop cards back into the deck, the mate
    from the deck onto VC (DZ-BT09/008 Daikaiser's row with one four-card cost instead of its two filtered two-card parts)."""
    return {"from": "BT09/007#0",
            "entries": {"steps[0].conditions[0]": OPP_VG_G3, "steps[0].conditions[1]": COUNT, "steps[0].conditions[2]": COUNT,
                        "steps[0].costs[0]": THIS_BOTTOM, "steps[0].selects[0]": DECK_NAMED,
                        "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CALL, "steps[0].effects[2]": SHUFFLE},
            "clear": ["steps[0].costs[1]"],
            "set": {**NO_LB, "flags": 0,
                    "steps[0].conditions[0].count_compare": "0x10000",
                    **at("steps[0].conditions[1]", kind=1007, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
                    **at("steps[0].conditions[2]", zone="0x60001", filters=0, filter=0, filter_value=0, count=4, count_compare=1),
                    **at("steps[0].costs[0]", zone="0x60001", cost="0x4000b"),
                    **at("steps[0].selects[0]", filter_value=mate_id, number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x210000", action=442, amount=0, duration=0),
                    **at("steps[0].effects[1]", target="0x1b0000", action=441)},
            "_note": f"Legion (DZ-BT09/008#0's shape on BT09/007#0's ACT VC frame, no LB): conditions opponent's vanguard grade 3 or "
                     f"greater (DZ-BT04/002#1), 1007 (not performed Legion this stay on VC), four or more cards in the drop zone "
                     f"(kind 7 on 0x60001); cost four drop cards to the deck bottom (0x4000b on 0x60001); up to one \"{mate_name}\" "
                     f"(id {mate_id}) from the deck: 442 (record), 441 (attach as the mate), shuffle"}


HAND = {
    "TD14/001": {
        0: legion_act(BBS, "Blaster Blade Seeker"),
        1: {"from": "BT04/002#0",
            "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"],
            "set": {"circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=483), **at("triggers[1]", join=0, event=0),
                    **at("steps[0].selects[0]", filter=2, filter_value=SEEKER, grade=2, grade_compare=1, place=1, number="0x10002",
                         chooser=256)},
            "_note": "BT04/002#0 (deck search, call, shuffle) on VC with event 483 (this unit performed Legion, legion.c): up to one "
                     "grade 2 or greater card with Seeker (part 284) called to an open RC, shuffle"}},
    "TD14/002": {
        0: legion_act(VALROD, "Natural Talent Seeker, Valrod"),
        1: {"from": ATTACK_VG_POWER,
            "entries": {"steps[0].conditions[0]": COUNT},
            "set": {**at("steps[0].conditions[0]", kind=1006, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
                    "steps[0].effects[0].amount": 5000},
            "_note": "BT04/018#1 (VC: attacks a vanguard -> +2000 EOB) with condition 1006 (this unit is in Legion), +5000"},
        2: {"from": ATTACK_VG_POWER, "set": {"circle": 2}, "_note": "BT04/018#1 on RC (the text's ';' is a ':')"}},
    "TD14/005": {0: {"from": "BT04/013#0",
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": OPP_RG_GRADE,
                                 "steps[0].effects[0]": RETIRE},
                     "set": {**MAY, "steps[0].costs[0].cost": CB1, "steps[0].conditions[0].filter_value": SEEKER,
                             **at("steps[0].selects[0]", grade=2, grade_compare=1, number="0x10001", chooser=0)},
                     "_note": "BT04/013#0 (placed on RC, [cost], may pay) with [CB1], a vanguard with Seeker (part 284): one of the "
                              "opponent's grade 2 or greater rear-guards (BT04/005#1's select with grade >= 2) retired"}},
    "TD14/007": {0: {"from": ATTACK_VG_POWER,
                     "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {"circle": 2, "triggers[0].event": 3,
                             **at("steps[0].conditions[0]", kind=1093, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
                             "steps[0].effects[0].amount": 4000},
                     "_note": "BT04/018#1 on RC, event 3 (attacks) with condition 1093 (your vanguard is in Legion, legion.c), +4000 EOB"}},
    "TD14/008": {0: {"from": "BT02/056#0", "clear": ["steps[0].conditions[0]"],
                     "_note": "BT02/056#0 (intercepts, Royal Paladin vanguard -> shield +5000 EOB) without the vanguard condition"}},
    "TD14/011": {0: {"from": ATTACK_VG_POWER, "set": {"circle": 2}, "_note": "BT04/018#1 on RC"}},
    "TD14/012": {0: {"from": "BT05/056#0",
                     "set": {**at("triggers[0]", filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", kind=1093, zone=0, filters=0, filter=0, filter_value=0, count=0, count_compare=0),
                             "steps[0].effects[0].amount": 4000},
                     "_note": "BT05/056#0 (RC: boosts a <<clan>> vanguard, event 41, condition -> the boosted unit +4000 EOB) boosting "
                              "any vanguard, with condition 1093 (your vanguard is in Legion)"}},
}

HIDDEN = {}
STATS = {}
