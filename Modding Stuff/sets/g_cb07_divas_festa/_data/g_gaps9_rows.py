"""g-gaps-9 2026-12-01: G-CB07/012 (+ S10) Luxury Wave, Elly #2 (GB2) "[SB1] When this card is put into your G zone face up, you
may pay the cost. If you do, turn this card face down." Their sub-event 0x7800030e -> gc1.c event 1967 (g-gaps-9: fired by the
Unstride hook for any card that ends in the G zone face up, so a G guardian's return row, action 207, and the G unit's end-of-
turn return), circle 23 (this card face up in the G zone, as G-SD01/001 #3), GB2 = header keyword 16 (their cond 699 dropped),
turn this card face down = gc1.c action 1957 on 0x230000. Forced test: tools/vgsim/tests/test_g_gaps9_timings_20261201.py.
"""
_ELLY2 = {
    "from": "super:17675#2",
    "clear": ["steps[0].conditions[0]"],
    "set": {"circle_count": 1, "circle": 23, "triggers[0].event": 1967, "triggers[0].scope": 0, "triggers[0].grade": 0,
            "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0, "keyword": 16,
            "steps[0].effects[0].action": 1957, "steps[0].effects[0].target": "0x230000"},
    "_note": "Super 17675#2 on gc1.c 1967 (into the G zone face up), circle 23, GB2 keyword, 1957 turns this card face down",
    "_close": "exact (test engine event 1967 g-gaps-9, action 1957)"}

ROWS = {"G-CB07/012": {2: _ELLY2}, "G-CB07/S10": {2: _ELLY2}}
