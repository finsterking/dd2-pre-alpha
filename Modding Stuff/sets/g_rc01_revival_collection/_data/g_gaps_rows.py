"""g-gaps helper h-misc, 2026-11-29: hand rows for the parked G-RC01 keys (forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_rc01_20261129.py, report: g_rc01_revival_collection_report.md).
None of these cards is in the Super pool: every row starts from BT01/073#0 with every field set here.
Numbers: event 58 = beginning of your main phase (D-BT03/077), 1 = placed on VC (a Stride too), 0x10091 = event 145 "your
vanguard is placed by riding from a grade N or greater" (D-BT06/032 uses 0x50091 grade 3); condition 1090 = this ability's
Call results <cmp> count (gc1.c); number 958 + S = the cards condition 0 of step S finds; header keyword 26 + active_kind 1 +
active_value 5 = Limit Break 5 (BT09/002); 74 = no guardians of grade >= amount from hand, 281 = none of grade == amount
(BT02/017: grade 0), both on 0x26000e = your opponent.
"""
BASE = "BT01/073#0"
BATTLE_SISTER, EZEL = 169, 90                 # name parts (G-CHB02/011 trigger filter, G-BT07/057)


def _row(hdr, steps, note, close=None):
    """hdr = header fields, steps = [{"c": [conditions], "k": [costs], "s": [selects], "e": [effects]}] -> spec"""
    s = {"kind": 2, "circle_count": 0, "circle": 0, "triggers[0].join": 0, "triggers[0].event": 0, **hdr, "steps": len(steps)}
    for i, st in enumerate(steps):
        for key, name in (("c", "conditions"), ("k", "costs"), ("s", "selects"), ("e", "effects")):
            ents = st.get(key, [])
            s[f"steps[{i}].{name}_count"] = len(ents)
            for j, e in enumerate(ents):
                for f, v in e.items():
                    s[f"steps[{i}].{name}[{j}].{f}"] = v
    spec = {"from": BASE, "set": s, "_note": note}
    if not steps[0].get("e"):
        spec["clear"] = ["steps[0].effects[0]"]
    else:
        for f in ("target", "action"):
            assert f in steps[0]["e"][0], "step 0 effect 0 must set target and action (the base row has them)"
    if close:
        spec["_close"] = close
    return spec


def _auto(event, **h):
    return {"kind": 2, "triggers[0].join": 1, "triggers[0].event": event, **h}


def arc_saver():
    """G-RC01/002 + S02 #0"""
    one = lambda z: {"zone": z, "filters": 1, "filter": 10, "filter_value": 1, "number": 0x10002, "chooser": 256}   # noqa: E731
    return _row(_auto(58, circle_count=1, circle=1, flags=0x10000), [
        {"k": [{"cost": 0x30001}, {"cost": 0x30002}]},
        {"s": [one(0x50001), {**one(0x80001), "index": 1}, {**one(0x60001), "index": 2}],
         "e": [{"target": 0x1b0000, "action": 4}, {"target": 0x1c0000, "action": 4}, {"target": 0x1d0000, "action": 4}]},
        {"c": [{"kind": 1090, "count": 2, "count_compare": 2}], "s": [one(0x70001)],
         "e": [{"target": 0x1b0000, "action": 4}]},
        {"e": [{"target": 1, "action": 12}]}],
        "AUTO VC, beginning of your main phase (58), may pay [CB3 + SB3]. Step 1: up to one unit card each from your deck, soul "
        "and drop zone (three call selects, mode 2), call them to RC (4). Step 2 (two or less called so far: 1090 <= 2 = 'up to "
        "a total of three'): up to one from your damage zone, call it. Step 3: shuffle",
        "near: 'separate RC' is not enforced between the four picks (each pick chooses its own circle; the same circle twice "
        "replaces the first call), and the damage-zone card is picked after the first three were called")


def gelato():
    """G-RC01/014 #1"""
    part = {"filters": 1, "filter": 2, "filter_value": BATTLE_SISTER}
    return _row(_auto(1, flags=0x10000), [
        {"c": [{"kind": 5, "zone": 0x360006, **part}], "k": [{"cost": 0x10002}]},
        {"c": [{"kind": 7, "zone": 0x10001, **part, "count": 1, "count_compare": 1}],
         "e": [{"target": 0x190001, "target_number": 959, "action": 9}]},
        {"s": [{"zone": 0x1a0000, "number": 0x10001, "chooser": 256}], "e": [{"target": 0x1b0000, "action": 10}]},
        {"s": [{"zone": 0x1a0000, "number": 5}], "e": [{"target": 0x1b0000, "action": 41}]}],
        "AUTO, placed on VC (1), a Battle Sister heart (kind 5 on 0x360006), may pay [SB1]. Step 1: look at as many deck-top "
        "cards (9, target_number 959 = the cards condition 0 of step 1 finds) as your units with Battle Sister in their names "
        "(0x10001, this unit too). Step 2: one of them to hand (10). Step 3: the rest to the deck bottom in any order")


def ezel():
    """G-RC01/017 #0"""
    return _row({**_auto(0x10091, circle_count=1, circle=1, keyword=26, active_kind=1, active_value=5), "triggers[0].grade": 3}, [
        {"c": [{"kind": 5, "zone": 0x80009, "grade": 3, "grade_compare": 1, "filters": 1, "filter": 2, "filter_value": EZEL}],
         "e": [{"target": 0x210000, "action": 1, "amount": 10000, "duration": 1},
               {"target": 0x26000e, "action": 74, "amount": 2, "duration": 1},
               {"target": 0x26000e, "action": 281, "amount": 0, "duration": 1}]}],
        "AUTO VC LB5 (keyword 26, active 1 / 5), your vanguard is placed by riding from a grade 3 or greater unit (event 145, "
        ">= 3; on VC that vanguard is this unit) and a grade 3 or greater Ezel is in your soul: until end of turn this unit "
        "+10000, your opponent cannot call grade 2 or greater (74 amount 2) nor grade 0 (281 amount 0) cards from hand to GC "
        "= only grade 1",
        "near: 'from a grade 3+ Ezel' is read as 'rode from a grade 3+' AND 'a grade 3+ Ezel is in your soul' (the ride event "
        "only tells the grade): wrong only when you ride from a non-Ezel grade 3 with another grade 3 Ezel deeper in the soul")


ROWS = {"G-RC01/002": {0: arc_saver()}, "G-RC01/014": {1: gelato()}, "G-RC01/017": {0: ezel()}}
HIDDEN = {}
TWINS = {"G-RC01/S02": "G-RC01/002"}
