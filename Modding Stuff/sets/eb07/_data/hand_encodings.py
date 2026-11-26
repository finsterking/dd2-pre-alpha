"""Hand encodings for TD12, EB07 and EB08 (same format as sets/bt12/_data/hand_encodings.py).
apply_hand.py writes them into the specs (the printed texts stay); they win over every automatic encoding.

Facts used here: event 294 your vanguard's attack hits a vanguard (D-LBT04/063#0), 307 your unit's attack hits, 369 your
unit stands in your battle phase, 123 end of the battle this unit attacked a vanguard, 0x5010d drive check (trigger grade +
filter); select "all" = number 1 (BT04/008#1), "up to N" = (N << 16) | 1 + chooser 256; action 39 top of deck, 41 bottom,
128 turn damage face up, 15 retire, 440 nullify "cannot be hit" (engine; Daikaiser DZ-BT09/008), opponent's guardians =
zone 0x5f000e (Daikaiser), a {CONT} grant has no duration (D-LBT03/066#0).
Declaring a card name: engine declare.c. Pick one card of the deck (condition 1050 hides its order, action 520 keeps the
card), reveal the top (condition 1051, action 8), then condition 1052 right / 1053 wrong.
"""
ORACLE_THINK_TANK, NOVA_GRAPPLER, DIMENSION_POLICE = 3, 13, 14
BATTLE_SISTER, BLAU, ASURA = 169, 260, 262
EXTRA_PARTS = {"Asura": ASURA}
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
NO_LB = {"keyword": 0, "active_kind": 0, "active_value": 0}
CB1, CB2, CB3, SB1, SB2 = "0x10001", "0x20001", "0x30001", "0x10002", "0x20002"
CB_COST = "BT02/057#0:steps[0].costs[0]"
POWER_EOT = "BT09/007#0:steps[0].effects[0]"         # this unit +N until end of turn
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N)
GRANT = "BT08/039#1:steps[0].effects[1]"             # action 88 on the chosen unit, until end of turn; amount = row
CONT_GRANT = "D-LBT03/066#0:steps[0].effects[0]"     # action 88 on this unit, no duration; amount = row
VG_PART = "BT05/014#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 name part
TOP_OF_DECK = "D-BT05/075#0:steps[2].effects[0]"     # action 39
RETIRE = "D-BT03/009#0:steps[1].effects[0]"          # action 15
LOOK, SEARCH, REST_TOP = "D-BT02/039#0:0", "D-BT05/009#0:1", "D-BT05/075#0:2"
GUESS_CB = ("exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): a cost filter limits a Counter Blast too (cost_req_candidates 0x1402dcd80)")


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def perfect_guard(clan):
    return {"from": "BT09/016#1", "set": {"steps[0].costs[0].filter_value": clan,
                                          "steps[0].selects[0].filter_value": clan},
            "_note": f"BT09/016#1 (Narukami perfect guard) with clan {clan}"}


def named_cb(n):
    """Cost: counter blast N cards with "Battle Sister" in the name."""
    return at("steps[0].costs[0]", cost=f"0x{n:x}0001", filters=1, filter=2, filter_value=BATTLE_SISTER)


def blau_hits_rc(extra):
    """Your vanguard with "Blau" hits a vanguard: event 294 (D-LBT04/063#0) with the name filter of D-PR/704#0."""
    return {"triggers[0].event": 294, "triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": BLAU,
            **extra}


def declare_steps():
    """Steps 1 and 2 of a declaration, for 'steps' of a row; the set() part is declare_set()."""
    return {"1": "BT04/039#0:0", "2": "BT06/004#0:1"}


def cond_only(step, kind):
    return at(f"steps[{step}]", conditions_count=1) | at(f"steps[{step}].conditions[0]", kind=kind, zone=0, filters=0, filter=0,
                                                          filter_value=0, count=0, count_compare=0)


def declare_set():
    return {**cond_only(1, 1050), **cond_only(2, 1051),
            **at("steps[1].selects[0]", filters=1, filter=16, filter_value=ORACLE_THINK_TANK, number="0x10001", chooser=0),
            "steps[1].effects_count": 1, "steps[1].effects[0].action": 520, "steps[1].effects[0].target": "0x1b0000",
            "steps[1].effects[0].amount": 0}


def asura_stand():
    return {"from": "BT04/074#0",
            "entries": {"steps[0].conditions[0]": VG_PART},
            "set": {"triggers[0].event": 369, "triggers[0].scope": 1, "triggers[0].filters": 1, "triggers[0].filter": 16,
                    "triggers[0].filter_value": NOVA_GRAPPLER, "steps[0].conditions_count": 1,
                    "steps[0].conditions[0].filter_value": ASURA},
            "_note": "BT04/074#0 (+3000 when this unit stands in the battle phase) with event 369 (your unit), clan 13, "
                     "vanguard with Asura",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): event 369 = your unit stands in your battle phase (turn + phase checks); the clan is a "
                      "trigger filter on that unit (record_filter_pairs)"}


HAND = {
    # ---------------------------------------------------------------- EB07 Oracle Think Tank
    "EB07/001": {
        0: {"from": "EB01/034#2",
            "steps": {"0": LOOK, "1": SEARCH, "2": REST_TOP, "3": "EB01/034#2:0"},
            "clear": ["steps[3].effects[1]"],
            "set": {**LB4, "steps": 4, "triggers[0].filter_value": ORACLE_THINK_TANK,
                    "steps[1].selects[0].chooser": 0,
                    "steps[3].effects_count": 1, "steps[3].effects[0].amount": 10000},
            "_note": "EB01/034#2 (ride) LB4; look 3, one to hand, rest on top (D-BT05/075#0 step 2), vanguard +10000"}},
    "EB07/002": {
        0: {"from": "TD04/002#0",
            "entries": {"steps[0].effects[1]": CONT_GRANT},
            "set": {**LB4, "steps[0].effects_count": 2, "steps[0].effects[0].amount": 3000,
                    "steps[0].effects[1].amount": 3},
            "_note": "TD04/002#0 LB4 +3000 and {CONT} grant of hidden row #3 (D-LBT03/066#0)"},
        1: {"from": "EB05/002#0",
            "set": {**NO_LB, **named_cb(2),
                    **at("steps[0].conditions[0]", filters=0, filter=0, filter_value=0, count=3, count_compare=2,
                         zone="0x40001"),
                    "steps[0].effects[0].amount": 1},
            "_note": "EB05/002#0 with CB2 of Battle Sister, hand three or less, draw 1", "_close": GUESS_CB}},
    "EB07/003": {
        0: {"from": "BT09/007#1",
            "steps": {"1": LOOK, "2": SEARCH},
            "set": {**LB4, "steps[0].costs[1].filter_value": 14653, "steps[1].effects[0].target_number": 5,
                    "steps[2].selects[0].number": "0x20001"},
            "_note": "BT09/007#1 LB4 (CB1 + discard Monaka); look 5, up to two to hand, rest on the bottom",
            "_close": "printed 'search for two' is built as up to two"},
        1: {"from": "EB05/002#0",
            "entries": {"steps[0].effects[0]": POWER_EOT},
            "set": {**NO_LB, **named_cb(2), "steps[0].conditions_count": 0, "steps[0].effects[0].amount": 5000},
            "_note": "EB05/002#0 with CB2 of Battle Sister, this unit +5000", "_close": GUESS_CB}},
    "EB07/004": {
        0: {"from": "BT01/059#0",
            "steps": {**declare_steps(), "3": "BT06/004#0:3", "4": "BT01/059#0:0"},
            "entries": {"steps[0].costs[0]": CB_COST},
            "clear": ["steps[0].selects[0]", "steps[0].effects[0]", "steps[3].effects[1]"],
            "set": {"steps": 5, "circle_count": 2, "circle": "0x20001", "triggers[0].event": 12, "flags": "0x10000",
                    "steps[0].conditions[0].filter_value": ORACLE_THINK_TANK, "steps[0].costs_count": 1,
                    "steps[0].costs[0].cost": CB1, "steps[0].selects_count": 0, "steps[0].effects_count": 0,
                    **declare_set(), **cond_only(3, 1052), **cond_only(4, 1053),
                    "steps[3].selects[0].place": 0, "steps[3].selects[0].number": "0x10001", "steps[3].effects_count": 1,
                    "steps[3].effects[0].action": 10,
                    "steps[4].conditions_count": 1,
                    "steps[4].conditions[0].kind": 1053},
            "_note": "CB1 on attack; declare (engine declare.c), reveal; right: to hand, wrong: a damage face up"}},
    "EB07/014": {
        0: {"from": "TD04/009#0",
            "steps": {**declare_steps(), "3": "TD04/009#0:0"},
            "set": {"steps": 4, "steps[0].conditions[0].zone": "0x20001", "steps[0].conditions[0].kind": 5,
                    "steps[0].conditions[0].filters": 1, "steps[0].conditions[0].filter": 16,
                    "steps[0].conditions[0].filter_value": ORACLE_THINK_TANK, "steps[0].conditions[0].count": 0,
                    "steps[0].conditions[0].count_compare": 0, "steps[0].effects_count": 0,
                    **declare_set(), **cond_only(3, 1052), "steps[3].effects[0].amount": 3000},
            "_note": "TD04/009#0 boost; declare (engine declare.c), reveal; right: boosted unit +3000"}},
    "EB07/005": {
        0: {"from": "BT06/098#0",
            "entries": {"steps[0].costs[0]": CB_COST},
            "set": {"flags": "0x10000", "steps[0].conditions[0].filter_value": ORACLE_THINK_TANK,
                    "steps[0].costs_count": 1, **named_cb(1), "steps[0].effects[0].target_number": 1,
                    "steps[1].selects[0].filter": 2, "steps[1].selects[0].filter_value": BATTLE_SISTER},
            "_note": "BT06/098#0 with CB1 of Battle Sister, look 1, Battle Sister to hand, else bottom",
            "_close": GUESS_CB}},
    "EB07/006": {
        0: {"from": "BT05/072#0",
            "entries": {"steps[1].effects[0]": DRAW, "steps[1].effects[1]": TOP_OF_DECK},
            "set": {"steps[0].costs[0].cost": SB1, "steps[1].conditions[0].filter_value": ORACLE_THINK_TANK,
                    "steps[1].effects_count": 2, "steps[1].effects[0].amount": 1,
                    "steps[1].effects[1].target": "0x210000"},
            "_note": "BT05/072#0 with SB1: draw, this unit to the top of the deck",
            "_close": "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): action 39 builds the deck-return act on its targets (0x1402ffb40, top flag 0x800)"}},
    "EB07/007": {1: perfect_guard(ORACLE_THINK_TANK)},
    "EB07/018": {
        0: {"from": "BT09/070#0", "set": {"steps[0].conditions[0].filter_value": ORACLE_THINK_TANK},
            "_note": "BT09/070#0 with clan 3; hidden row #1 is the end of turn return"}},
    # reprints the same-text search missed (apply_preview stopped at EB07/033: EB05/033 has no row #0), left with no row at all
    "EB07/033": {0: {"from": "BT01/027#0", "_note": "the heal reminder text row"}},
    "EB07/034": {0: {"from": "BT02/068#0", "_note": "reprint: same text"}},
    "EB07/035": {0: {"from": "BT01/027#0", "_note": "reprint: same text"}, 1: {"from": "BT01/027#1", "_note": "reprint: same text"},
                 2: {"from": "BT01/027#2", "_note": "reprint: same text; hidden row #3"}},
    "EB07/027": {
        0: {"from": "PR/0100#0",
            "set": {"triggers[0].event": 2, "steps[0].conditions[0].filter_value": ORACLE_THINK_TANK,
                    "steps[0].costs[0].cost": SB2},
            "_note": "PR/0100#0 placed on RC, SB2, clan 3, up to two damage face up"}},
    # ---------------------------------------------------------------- EB08 Nova Grappler
    "EB08/001": {
        0: {"from": "PR/0003#0",
            "entries": {"steps[0].effects[0]": GRANT},
            "set": {**LB4, "flags": 1, "triggers[0].filter_value": NOVA_GRAPPLER,
                    "steps[0].effects[0].target": "0x210000", "steps[0].effects[0].amount": 3,
                    "steps[0].effects[0].duration": 2},
            "_note": "PR/0003#0 LB4, once per turn: grants hidden row #3 until end of battle"}},
    "EB08/002": {
        0: {"from": "BT04/008#1",
            "clear": ["steps[0].effects[1]"],
            "set": {**LB4, "flags": 1, "triggers[0].event": 307, "triggers[0].filters": 1, "triggers[0].filter": 2,
                    "triggers[0].filter_value": BLAU, "steps[0].effects_count": 1},
            "_note": "BT04/008#1 (stand the column) LB4, once per turn, event 307 with Blau",
            "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): the exe trigger-filter check tests the pair on event 307 (your unit's attack hits a vanguard, sub_1402d7aa0)"}},
    "EB08/003": {
        0: {"from": "EB01/034#2",
            "entries": {"steps[0].effects[1]": GRANT},
            "set": {**LB4, "triggers[0].filter_value": NOVA_GRAPPLER, "steps[0].effects[0].amount": 10000,
                    "steps[0].effects[1].amount": 3},
            "_note": "EB01/034#2 LB4: vanguard +10000 and hidden row #3 until end of turn"}},
    "EB08/006": {0: {"from": "D-PR/704#0",
                     "set": blau_hits_rc({"flags": 0, "steps[0].costs[0].cost": CB1, "steps[0].effects[1].amount": 5000}),
                     "_note": "D-PR/704#0 event 294 with Blau, CB1, stand and +5000"}},
    "EB08/007": {0: {"from": "D-PR/704#0",
                     "set": blau_hits_rc({"flags": 0, "steps[0].costs[0].cost": CB1, "steps[0].effects[1].amount": 5000}),
                     "_note": "D-PR/704#0 event 294 with Blau, CB1, stand and +5000"}},
    "EB08/008": {1: perfect_guard(NOVA_GRAPPLER)},
    "EB08/013": {0: asura_stand()},
    "EB08/016": {
        1: {"from": "PR/0107#0",
            "set": blau_hits_rc({"circle_count": 1, "circle": 2, "steps[0].effects[0].target_number": 3,
                                 **at("steps[1].selects[0]", zone="0x1a0000", filter=2, filter_value=BLAU, grade=0,
                                      grade_compare=0)}),
            "_note": "PR/0107#0 from RC on event 294 with Blau: look 3, Blau to hand, shuffle"}},
    "EB08/017": {
        1: {"from": "BT07/040#0",
            "set": {"steps[0].costs[0].cost": CB3, "steps[0].selects[0].filter_value": NOVA_GRAPPLER,
                    "steps[0].selects[0].number": "0x20001", "steps[0].selects[0].chooser": 256},
            "_note": "BT07/040#0 with CB3, up to two Nova Grappler rear-guards"}},
    "EB08/024": {0: asura_stand()},
    "EB08/027": {
        0: {"from": "PR/0011#0", "set": {"triggers[0].filter_value": BLAU},
            "_note": "PR/0011#0 with Blau",
            "_close": "the source text has no cost; SB1 kept, as every card of this shape prints"}},
    # ---------------------------------------------------------------- TD12 Dimension Police
    "TD12/001": {
        0: {"from": "EB01/034#2",
            "steps": {"1": "EB01/034#2:0"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[2]": GRANT, "steps[1].effects[0]": GRANT},
            "set": {**LB4, "flags": "0x10000", "triggers[0].filter_value": DIMENSION_POLICE,
                    "steps[0].costs_count": 1, "steps[0].costs[0].cost": CB1, "steps[0].effects_count": 3,
                    "steps[0].effects[0].amount": 10000, "steps[0].effects[2].amount": 3,
                    "steps": 2, "steps[1].effects_count": 1, "steps[1].effects[0].amount": 4},   # three effects a step
            "_note": "EB01/034#2 LB4 CB1: vanguard +10000/+1 crit and hidden rows #3 + #4 until end of turn"}},
    "TD12/006": {
        0: {"from": "EB01/034#2",
            "clear": ["steps[0].effects[1]"],
            "set": {"triggers[0].filter_value": DIMENSION_POLICE, "steps[0].effects_count": 1},
            "_note": "EB01/034#2 with clan 14, no critical"}},
    "TD12/011": {
        0: {"from": "BT08/048#0",
            "entries": {"steps[0].effects[0]": GRANT},
            "set": {"steps[0].selects[0].chooser": 256, "steps[0].effects[0].amount": 1},
            "_note": "BT08/048#0 (soul to drop): up to one Dimension Police vanguard gets hidden row #1"}},
}

HIDDEN = {
    # drive check grade 3 Dimension Police: choose a guardian, retire it. Chooser 256 so the choice always shows.
    # The retire fires row #4 (same event as DZ-BT09/008 Daikaiser): action 440 needs the retired guardian as its target.
    "TD12/001": [{"from": "PR/0003#0",
                  "steps": {"0": "D-BT03/009#0:1"},
                  "entries": {"steps[0].effects[0]": RETIRE},
                  "set": {"kind": 0, "triggers[0].filter_value": DIMENSION_POLICE, "steps[0].conditions_count": 0,
                          "steps[0].selects[0].zone": "0x5f000e", "steps[0].selects[0].number": "0x10001",
                          "steps[0].selects[0].chooser": 256, "steps[0].effects_count": 1},
                  "_note": "hidden row #3 granted to the vanguard"},
                 {"from": "D-SS02/021#0",
                  "set": {"kind": 0, "circle": 1, "triggers[0].join": 1, "triggers[0].event": "0x0102014d",
                          "triggers[1].join": 0, "triggers[1].event": 0, "steps[0].effects[0].action": 440,
                          "triggers[1].scope": 0, "triggers[1].card": 0, "triggers[1].index": 0},
                  "_note": "hidden row #4 granted to the vanguard: the guardian this unit retired, its cannot be hit is nullified"}],
    "TD12/011": [{"from": "BT07/040#0",
                  "entries": {"steps[0].effects[0]": DRAW},
                  "set": {"kind": 0, "steps[0].costs[0].cost": CB1, "steps[0].selects_count": 0,
                          "steps[0].effects[0].amount": 1},
                  "_note": "hidden row #1 granted to the vanguard: hit, CB1, draw"}],
    "EB07/002": [{"from": "BT07/040#0",
                  "entries": {"steps[0].effects[0]": DRAW},
                  "set": {"kind": 0, "steps[0].costs_count": 0, "steps[0].selects_count": 0,
                          "steps[0].effects[0].amount": 1},
                  "_note": "hidden row #3 granted to the vanguard: hit, draw"}],
    "EB07/018": [{"from": "BT09/070#1", "_note": "hidden row #1: end of turn, damage back to the deck, shuffle"}],
    "EB07/035": [{"from": "BT01/027#3", "_note": "hidden row #3: end of turn, back to the deck"}],
    "EB07/009": [{"from": "BT05/019#1", "_note": "hidden row #1 of the exact-text retail ability"}],
    "EB08/035": [{"from": "BT01/032#2", "_note": "hidden row #2 of the exact-text retail ability"}],
    # end of the battle: CB2 + discard two Nova Grappler, stand vanguard + one rear-guard, this unit +10000
    "EB08/001": [{"from": "BT04/008#1",
                  "steps": {"1": "BT07/040#0:0"},
                  "entries": {"steps[0].effects[1]": POWER_EOT},
                  "set": {"kind": 0, "steps": 2, "triggers[0].event": 123, "steps[0].selects[0].zone": "0x20001",
                          "steps[0].selects[0].number": "0x10001", "steps[0].effects[1].amount": 10000,
                          "steps[1].costs_count": 0, "steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0,
                          "steps[1].selects[0].filter_value": 0},
                  "_note": "hidden row #3 granted to the vanguard until end of battle"}],
    # attacks a vanguard: CB1, stand all Nova Grappler rear-guards
    "EB08/003": [{"from": "BT07/040#0",
                  "set": {"kind": 0, "triggers[0].event": 12, "steps[0].costs[0].cost": CB1,
                          "steps[0].selects[0].filter_value": NOVA_GRAPPLER, "steps[0].selects[0].number": 1},
                  "_note": "hidden row #3 granted to the vanguard until end of turn"}],
}

STATS = {}
