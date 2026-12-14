"""g-gaps 2026-11-29 (helper h-bt1x): hand row for the parked G-BT03 key, as sets/g_bt03_sovereign_star_dragon/_data/
hand_encodings.py takes it (ROWS -> OWN). Forced test: bench_ggaps/vgsim/tests/test_g_gaps_bt03_20261129.py; status:
g_bt03_sovereign_star_dragon_report.md.

G-BT03/018 #1 is NOT reminder text: the printed card (DingDongDB G-BT03/018EN txt; our spec's own text_jp of #1) has a second
ability "[AUTO](VC): When this unit attacks a vanguard, this unit gets [Power] +2000 until end of that battle". The two
reminder sentences belong to #0's text. The Super row 5455#1 is that ability with the exe's own numbers only (rebuilt on BT01/073#0, every field set): header circle 1
(VC), event 12 (this unit attacks a vanguard), action 1 power +2000, duration 2 (until end of that battle).
"""
ROWS = {"G-BT03/018": {1: {
    "from": "BT01/073#0",
    "set": {"kind": 2, "circle_count": 1, "circle": 1, "keyword": 0, "flags": 0, "triggers[0].join": 1, "triggers[0].event": 12,
            "triggers[0].scope": 0, "triggers[0].grade": 0, "triggers[0].filters": 0, "steps": 1,
            "steps[0].conditions_count": 0, "steps[0].costs_count": 0, "steps[0].selects_count": 0, "steps[0].effects_count": 1,
            "steps[0].effects[0].target": "0x210000", "steps[0].effects[0].action": 1, "steps[0].effects[0].amount": 2000,
            "steps[0].effects[0].amount2": 0, "steps[0].effects[0].duration": 2},
    "text": "{AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle.",
    "_note": "the Super row 5455#1 rebuilt on the BT01/073#0 base (all exe numbers; 5455#1 is not in the importer's row store): AUTO VC, this unit attacks a vanguard (12): this unit +2000 until "
             "end of that battle (1, duration 2). The spec's #1 text (reminder) moves to #0; this is the printed 2nd ability"}}}
HIDDEN = {}
TWINS = {}
