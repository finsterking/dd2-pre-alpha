"""g-gaps ROUGH rows, helper h-rough-b, 2026-11-30: G-BT09 rough rows (forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_rough_bt09_20261129.py, report: g_bt09_divine_dragon_caper_rough_report.md).
ROWS[code][ability index] = spec (REPLACES the built row; pasted into hand_encodings OWN as is).
The row starts from BT01/073#0 (a one-effect AUTO) with every field set here (no Super-mod number inside).
"""
BASE = "BT01/073#0"
RAGING = 485                                  # name part "Raging" (the built row's own filter value)
EV_RETIRED_BY_EFFECT, OTHER = 396, 0x103      # retail 396: your rear-guard is retired by an effect (FightActRetreat, src set:
#                                               effects AND costs); 0x103 = the author's 'the event card is another card'

ROWS = {
    "G-BT09/058": {0: {
        "from": BASE,
        "set": {"kind": 2, "circle_count": 1, "circle": 2, "keyword": 0, "flags": 0,
                "triggers[0].join": 1, "triggers[0].scope": 0, "triggers[0].event": (OTHER << 16) | EV_RETIRED_BY_EFFECT,
                "triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                "steps": 1,
                "steps[0].conditions_count": 1,
                "steps[0].conditions[0].kind": 5, "steps[0].conditions[0].zone": 0x20001, "steps[0].conditions[0].filters": 1,
                "steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": RAGING,
                "steps[0].conditions[0].count": 0, "steps[0].conditions[0].count_compare": 0,
                "steps[0].costs_count": 0, "steps[0].selects_count": 0,
                "steps[0].effects_count": 1,
                "steps[0].effects[0].target": 0x210000, "steps[0].effects[0].action": 1, "steps[0].effects[0].amount": 3000,
                "steps[0].effects[0].amount2": 0, "steps[0].effects[0].duration": 1, "steps[0].effects[0].target_number": 0,
                "steps[0].effects[0].cond_zone": 0, "steps[0].effects[0].cond_kind": 0, "steps[0].effects[0].cond_count": 0},
        "_note": "RC AUTO: when your OTHER rear-guard (0x103) is retired from RC by a card's effect or cost (retail event 396, "
                 "FightActRetreat with an effect source: a call-over or a battle retire does not fire it; one trigger only, so a "
                 "cost retire fires it once), if your vanguard has 'Raging' in its name (kind 5 on 0x20001, part 485): this unit "
                 "+3000 until end of turn",
        "_close": "near: a retire by your OPPONENT's card effect also counts (no 'by your card' event reaches your other "
                  "rear-guards). Was 415 + 0x103: every retire counted, call-over and battle included",
    }},
}
HIDDEN = {}
TWINS = {}
