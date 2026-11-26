"""Hand encodings for TD13 "Successor of the Sacred Regalia" (same format as sets/bt13/_data/hand_encodings.py). Every printed text was read in full first.
The other abilities are same-shape or same-text rows of game cards (apply_preview.py, apply_same_shape.py, then these).
"""
GENESIS, REGALIA = 7, 58
EXTRA_PARTS = {}
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
SB3, CB2 = "0x30002", "0x20001"
CB_COST = "BT02/057#0:steps[0].costs[0]"             # counter blast (cost value N)
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N)
SOUL_CHARGE = "BT07/031#0:steps[0].effects[0]"       # action 7 (amount N)
POWER_EOB = "BT04/010#0:steps[0].effects[0]"         # this unit +N until end of battle
CRIT_EOT = "BT09/007#0:steps[0].effects[1]"          # this unit +1 crit until end of turn; duration 2 = that battle
VG_PART = "BT05/014#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 name part
GUARDIAN_SELECT = "D-BT11/065#0:steps[0].selects[0]"

HAND = {
    "TD13/001": {
        0: {"from": "EB01/034#2",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": DRAW,
                        "steps[0].effects[1]": "EB01/034#2:steps[0].effects[0]"},
            "set": {**LB4, "flags": "0x10000", "triggers[0].filter_value": GENESIS, "steps[0].costs_count": 1, "steps[0].costs[0].cost": SB3,
                    "steps[0].effects[0].amount": 2, "steps[0].effects[1].amount": 10000},
            "_note": "EB01/034#2 (a clan rides this unit: choose your vanguard, +N until end of turn) with LB4, may SB3, draw two first"},
        1: {"from": "BT04/018#1",
            "entries": {"steps[0].effects[0]": SOUL_CHARGE, "steps[0].effects[1]": POWER_EOB},
            "set": {"steps[0].effects_count": 2, "steps[0].effects[0].amount": 1, "steps[0].effects[1].amount": 1000},
            "_note": "BT04/018#1 (VC attacks a vanguard): SC1, then +1000 until end of that battle"}},
    "TD13/002": {
        0: {"from": "BT06/001#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[1]": CRIT_EOT},
            "set": {"flags": "0x10000", "steps[0].costs_count": 1, "steps[0].costs[0].cost": SB3, "steps[0].effects_count": 2,
                    "steps[0].effects[1].duration": 2},
            "_note": "BT06/001#0 (LB4, attacks a vanguard, +5000 until end of that battle) with may SB3 and +1 critical"},
        1: {"from": "BT02/004#0", "set": {"steps[0].effects[0].duration": 2},
            "_note": "BT02/004#0's row says until end of turn; this card's text says until end of that battle"}},
    "TD13/003": {
        0: {"from": "BT06/001#0", "_note": "same text as BT06/001#0; the same-text search had picked a printing with an empty row"}},
    "TD13/009": {
        0: {"from": "BT07/031#0",
            "entries": {"steps[0].costs[0]": CB_COST},
            "set": {"triggers[0].filter_value": GENESIS, "steps[0].costs_count": 1, "steps[0].costs[0].cost": CB2, "steps[0].effects[0].amount": 3},
            "_note": "BT07/031#0 (hit in the battle this boosted a clan) with may CB2, SC3"}},
    "TD13/012": {
        0: {"from": "DZ-BT06/048#0",
            "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": GUARDIAN_SELECT},
            "clear": ["steps[0].effects[1]"],
            "set": {"triggers[0].event": 283, "steps[0].conditions[0].filter_value": REGALIA, "steps[0].selects_count": 1,
                    "steps[0].selects[0].zone": "0x5f0001", "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 16,
                    "steps[0].selects[0].filter_value": GENESIS, "steps[0].selects[0].number": "0x1", "steps[0].selects[0].chooser": 0,
                    "steps[0].effects_count": 1, "steps[0].effects[0].target": "0x1b0000", "steps[0].effects[0].amount": 1},
            "_note": "event 283 (put on GC from hand); the game has no event for another card's guardian going to the drop, so the row goes on every Genesis guardian",
            "_close": "printed on the vanguard; here each Genesis guardian on the circle when Cider resolves gets it. A guardian called later in that battle does not."}},
}

HIDDEN = {
    "TD13/012": [{"from": "DZ-BT06/048#1", "set": {"flags": 0}, "_note": "hidden row #1 granted to the guardians: put into the drop from GC, into the soul"}],
}

STATS = {}
