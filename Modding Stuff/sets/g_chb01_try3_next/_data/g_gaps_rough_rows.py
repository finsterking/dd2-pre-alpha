"""g-gaps ROUGH rows, helper h-rough-a (2026-11-29/30): G-CHB01 rows that REPLACE the built INEXACT row of the same index
(paste into sets/g_chb01_try3_next/_data/hand_encodings.py OWN). Report: g_chb01_try3_next_rough_report.md. Test:
vgsim/tests/test_g_gaps_rough_chb01_20261129.py.
Numbers: 1903 (piece R: your cards this ability called, type 3) as a select count (number << 16 | mode), zone high 0x5E (exe
zone_high_resolve union RC + drop), cost type 11 (exe: put the chosen cards on the bottom of the deck, result type 0x24).
"""

ROWS = {
    "G-CHB01/001": {1: {
        "from": "super:14887#1",
        "set": {"steps[0].selects[0].filter": 8, "steps[0].selects[0].filter_value": 57, "steps[0].selects[0].place": 0,
                "steps[0].effects_count": 2,
                "steps[1].conditions[0].kind": 45, "steps[1].conditions[0].zone": 0,
                "steps[1].conditions[0].subject_value": 0, "steps[1].conditions[0].count": 0,
                "steps[1].conditions[0].count_compare": 0,
                "steps[1].selects[0].number": 1903 << 16 | 1},
        "clear": ["steps[0].effects[2]"],
        "_note": "[CB1] attacks a vanguard: up to three brave cards (filter 8 = 57) from the deck to separate RC (4), shuffle "
                 "(12); if any was called (45): choose as many hand cards as this ability called (select count number 1903 = "
                 "piece R type 3, your cards; fewer in hand = all of them) and discard them (27)",
    }},
    "G-CHB01/003": {1: {
        "from": "super:14891#1",
        "set": {"steps[0].effects_count": 0, "steps[1].selects[0].zone": "0x5e0001",
                "steps[2].effects[0].target": "0x1b0000", "steps[2].effects[0].action": 6},
        "clear": ["steps[0].effects[0]"],
        "_note": "[SB1] up to five normal units (filter 4 = 1) in total from your RC and drop zone (zone high 0x5E = RC + drop) "
                 "back to the deck (105), shuffle; if five were returned (cond 51 == 5): CC1 (6 FightActCounterCharge on the chosen "
                 "face-down damage card 0x70003, as retail BT02/048#0; the Super's 128 is not exe-proven) + SC1",
    }},
    "G-CHB01/016": {1: {
        "from": "super:14905#1",
        "entries": {"steps[0].effects[0]": "BT04/002#0:steps[0].effects[1]",
                    "steps[0].effects[1]": "BT09/012#1:steps[0].effects[0]"},
        "set": {"steps[0].conditions_count": 0, "steps[0].selects_count": 0, "steps[0].costs_count": 1,
                "steps[0].costs[0].zone": "0x40001", "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                "steps[0].costs[0].filter_value": 53, "steps[0].costs[0].cost": 2 << 16 | 11,
                "steps[0].effects_count": 2,
                "steps[0].effects[0].target": 1, "steps[0].effects[0].action": 12, "steps[0].effects[0].amount": 0,
                "steps[0].effects[1].target": 1, "steps[0].effects[1].action": 5, "steps[0].effects[1].amount": 2},
        "_note": "ACT RC 1/turn [choose two Chronojet (part 53) from your hand and put them into the deck: cost type 11 x2 on the "
                 "hand] shuffle (12), draw two (5)",
        "_close": "near: the two cards are not revealed (the cost's name filter already proves they are Chronojet; only the "
                  "opponent's sight of them is missing)",
    }},
}
HIDDEN = {}
TWINS = {}
