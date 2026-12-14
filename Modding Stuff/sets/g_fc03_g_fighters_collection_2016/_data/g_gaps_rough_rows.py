"""g-gaps ROUGH rows, helper h-rough-b, 2026-11-30: G-FC03 rough rows (forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_rough_fc03_20261129.py, report: g_fc03_g_fighters_collection_2016_rough_report.md).
ROWS[code][ability index] = spec (REPLACES the built row; pasted into hand_encodings OWN as is).
"""

ROWS = {
    "G-FC03/007": {1: {
        "from": "super:31105#1",
        "clear": ['steps[0].effects[0]', 'steps[0].effects[1]'],
        "set": {'steps[0].effects[0].target_filter_value': 22548,
 'steps': 3,
 'steps[0].effects_count': 0,
 'steps[1].conditions_count': 0,
 'steps[1].costs_count': 0,
 'steps[1].selects_count': 1,
 'steps[1].selects[0].zone': '0x600e3',
 'steps[1].selects[0].filters': 1,
 'steps[1].selects[0].filter': 4,
 'steps[1].selects[0].filter_value': 1,
 'steps[1].selects[0].grade': 4,
 'steps[1].selects[0].grade_compare': 2,
 'steps[1].selects[0].number': 62324770,
 'steps[1].selects[0].chooser': 256,
 'steps[1].effects_count': 1,
 'steps[1].effects[0].cond_kind': 0,
 'steps[1].effects[0].cond_zone': 0,
 'steps[1].effects[0].cond_grade': 0,
 'steps[1].effects[0].cond_count': 0,
 'steps[1].effects[0].replace_value': 0,
 'steps[1].effects[0].amount2': 0,
 'steps[1].effects[0].target': '0x1b0000',
 'steps[1].effects[0].action': 4,
 'steps[1].effects[0].amount': 0,
 'steps[1].effects[0].duration': 0,
 'steps[2].conditions_count': 0,
 'steps[2].costs_count': 0,
 'steps[2].selects_count': 0,
 'steps[2].effects_count': 1,
 'steps[2].effects[0].target': '0x210000',
 'steps[2].effects[0].action': 918,
 'steps[2].effects[0].amount': 3,
 'steps[2].effects[0].amount2': 1,
 'steps[2].effects[0].duration': 1,
 'steps[2].effects[0].cond_kind': 0,
 'steps[2].effects[0].cond_zone': 0,
 'steps[2].effects[0].cond_grade': 0,
 'steps[2].effects[0].cond_count': 1903,
 'steps[2].effects[0].replace_value': 0},
        "_note": "ACT VC 1/turn, costs as built (CB1, a G zone card face up, discard 1). Step 1: up to N normal units (filter 4 = 1) "
                 "from the drop zone with grade sum <= 4 (zone low 0xE3, mode 34, grade 4 cmp 2), N = number 951 (face-up Maread "
                 "22548 in the G zone), called to separate RCs (4). Step 2: this unit critical +1 for each card this ability called "
                 "(918 amount 3 (critical) amount2 1 x number 1903 = your cards this ability called), until end of turn. Every "
                 "printed normal unit has original critical 1, so the sum of the original criticals = the number called. Was three "
                 "steps on condition 1090 >= 1 / 2 / 3 (at most +3)",
    }},
}
HIDDEN = {}
TWINS = {}
