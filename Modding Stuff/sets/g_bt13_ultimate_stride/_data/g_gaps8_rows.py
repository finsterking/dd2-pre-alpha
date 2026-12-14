"""g-gaps-8 2026-11-30: G-BT13/094 #2 Laser Blackguard (GB1) "[CB1 & a hand card into your soul] When this charging unit is put
into your deck from RC, you may pay the cost. If you do, search your deck for up to one non-grade 2 card with the charge
ability, call it to an open RC other than the RC this unit was on, and shuffle your deck."

The Super's own row 17136#2 with: trigger = event 445 + filter 907 0x100 (put into the deck from RC, as the importer's sub-22
map; exe read in tools/vgsim/tests/test_g_gaps8_deck_from_rc_20261130.py), GB1 = header keyword 15 (no 2nd gate), their 905
prompt dropped (header flags 0x10000 = the AUTO "may pay"), step 0 = G-BT13/022 #1's proven search (Super 17064#1: deck
0x50001, place 1 = call to an open RC, number 0x10002, chooser 256, action 4 + 12 shuffle) with grade != 2 (filter 23) instead of
<= 2 (19), and "has the charge ability" = filter 8 63 (the Charge row's header keyword, as 022).
Not kept: "this CHARGING unit" (their cond 1064): the charging marker is a granted row the game drops when the card moves, so
no state survives into the deck; "other than the RC this unit was on" (that RC is open after the move). Forced test:
tools/vgsim/tests/test_g_gaps8_deck_from_rc_20261130.py (Laser094).
"""
CLOSE = ("near: fires on any put into your deck from RC, charging or not (the charging marker does not survive the move; "
         "Charge's own end-of-battle deck bottom is the usual way); may call to the RC it left")

ROWS = {"G-BT13/094": {2: {
    "from": "super:17136#2",
    "clear": ["steps[1]", "steps[0].conditions[1]", "steps[0].conditions[0]", "steps[0].effects[0]"],
    "set": {"triggers[0].event": 445, "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 1,
            "triggers[0].filter": 907, "triggers[0].filter_value": "0x100", "keyword": 15, "steps": 1,
            "steps[0].selects_count": 1, "steps[0].selects[0].zone": "0x50001", "steps[0].selects[0].filters": 2,
            "steps[0].selects[0].filter": 23, "steps[0].selects[0].filter_value": 2,
            "steps[0].selects[0].filter2": 8, "steps[0].selects[0].filter2_value": 63,
            "steps[0].selects[0].place": 1, "steps[0].selects[0].number": "0x10002", "steps[0].selects[0].chooser": 256,
            "steps[0].effects_count": 2, "steps[0].effects[0].index": 0, "steps[0].effects[0].target": "0x1b0000",
            "steps[0].effects[0].action": 4, "steps[0].effects[0].amount": 0,
            "steps[0].effects[1].index": 1, "steps[0].effects[1].target": 1, "steps[0].effects[1].action": 12},
    "_note": "Super 17136#2 on event 445 + filter 907 0x100, GB1 keyword, step 0 = G-BT13/022 #1's search with grade != 2",
    "_close": CLOSE}}}
