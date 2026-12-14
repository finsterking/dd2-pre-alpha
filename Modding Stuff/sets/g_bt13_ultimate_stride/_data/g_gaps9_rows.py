"""g-gaps-9 2026-12-01: three Tachikaze one-card timings from the parked event-499 group (their sub-events: filter 9 0x78000301 /
0x7800031b / 0x780002ff). Forced tests: tools/vgsim/tests/test_g_gaps9_timings_20261201.py.

077 #0 Fire Chase Dragon (GB1) "[Retire this unit] When your opponent's unit in the same column as this unit is retired during
    your turn, ... retire all of your opponent's rear-guards in the same column as this unit": retail event 226 (D-BT10/016 #1;
    exe dispatcher case 0x1402d5d74: your turn + the column test on the event record's +0x10, the RC the card left). The cost
    retires this unit first, so the effect's column comes from the event card: target 0xe000e + gc1.c filter 917 value 1 (same
    column as the last trigger record = the retired card's old RC, either side; G-BT09/083 Mecha Coach's shape).
078 #1 Great Cannon Dragon, Heavy Arzene (GB1) "{CB1} When this engorged unit is retired from RC for the effect or cost of your
    vanguard with the engorge ability ... look at four, call up to two grade 2 or less to separate RC, the rest to the bottom":
    retail event 202 (this unit retired from RC, the source your card on VC; effect OR cost) + trigger filter 8 62 on the source
    (the Engorge row's header keyword). INEXACT: "engorged" is not checked (the marker row is dropped on the move, as charging).
079 #0 Savage Ranger (GB1) "[SB2 & retire this unit] When your vanguard becomes engorged, ... draw a card, CC2, choose up to two of
    your units with the engorge ability, and they become engorged until end of turn": gc1.c event 915 with marker 0x103 (your
    OTHER unit; g-gaps-9 dispatch) + trigger filter 907 0x2 (the event card is on VC). Their e1 action 7 amount 2 (Soul Charge)
    is the printed {CC:2}: action 6 on target 1, rewritten by modtool._cc_on_selected. Engorged = hidden marker row 1 (keyword
    201, as 078) + gc1.c 919 on the chosen units (event 915, condition 1078).
"""
CLOSE_078 = "near: fires on any retire by your Engorge vanguard (effect or cost), engorged or not (the marker does not survive the move)"

ROWS = {
    "G-BT13/077": {0: {
        "from": "super:17119#0",
        "clear": ["steps[0].conditions[0]"],
        "set": {"triggers[0].event": 226, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 0,
                "triggers[0].filter": 0, "triggers[0].filter_value": 0, "keyword": 15,
                "steps[0].effects[0].target": "0xe000e", "steps[0].effects[0].target_filters": 1,
                "steps[0].effects[0].target_filter": 917, "steps[0].effects[0].target_filter_value": 1,
                "steps[0].effects[0].action": 15, "steps[0].effects[0].amount": 0},
        "_note": "Super 17119#0 on retail event 226 (D-BT10/016), GB1 keyword; retire 0xe000e in the event card's column (filter 917)",
        "_close": "exact (event 226 retail; filter 917 test engine)"}},
    "G-BT13/078": {1: {
        "from": "super:17120#1",
        "clear": ["steps[0].conditions[1]", "steps[0].conditions[0]"],
        "set": {"triggers[0].event": 202, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                "triggers[0].filter": 8, "triggers[0].filter_value": 62, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
                "keyword": 15,
                "steps[1].selects[0].filters": 0, "steps[1].selects[0].filter": 0, "steps[1].selects[0].filter_value": 0,
                "steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0,
                "steps[1].selects[0].filter3": 0, "steps[1].selects[0].filter3_value": 0,
                "steps[1].selects[0].grade": 2, "steps[1].selects[0].grade_compare": 2,
                "steps[2].selects[0].number": 5},
        "_note": "Super 17120#1 on retail event 202 + trigger filter 8 62 (source has Engorge), GB1 keyword; call grade <= 2 "
                 "(retail grade / grade_compare 2), rest: retail mode 5 (D-BT03/044)",
        "_close": CLOSE_078}},
    "G-BT13/079": {0: {
        "from": "super:17121#0",
        "clear": ["steps[0].conditions[0]"],
        "set": {"triggers[0].event": "0x1030393", "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
                "triggers[0].filter": 907, "triggers[0].filter_value": "0x2", "keyword": 15,
                "steps[0].effects[1].action": 6, "steps[0].effects[1].target": 1, "steps[0].effects[1].amount": 2,
                "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 8, "steps[1].selects[0].filter_value": 62,
                "steps[1].selects[0].number": "0x20001", "steps[1].selects[0].chooser": 256,
                "steps[1].effects_count": 2,
                "steps[1].effects[0].action": 88, "steps[1].effects[0].amount": 1, "steps[1].effects[0].duration": 1,
                "steps[1].effects[1].index": 1, "steps[1].effects[1].action": 919, "steps[1].effects[1].target": "0x1b0000"},
        "_note": "Super 17121#0 on gc1.c 915 + 0x103 (your other unit) + filter 907 0x2 (on VC), GB1 keyword; CC2 (printed; theirs "
                 "SC2); up to two units with Engorge get marker row 1 (keyword 201) EOT + 919 (event 915)",
        "_close": "exact (test engine: 915 + 0x103 dispatch g-gaps-9)"}},
}

HIDDEN = {"G-BT13/079": [None, {"from": "D-BT05/039#1", "set": {"keyword": 201, "kind": 0}, "_note": "engorged (state 1) marker row: keyword 201"}]}
