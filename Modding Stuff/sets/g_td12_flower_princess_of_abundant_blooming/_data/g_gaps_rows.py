"""g-gaps helper h-misc, 2026-11-29: hand row for the parked G-TD12 key (forced test:
bench_ggaps/vgsim/tests/test_g_gaps_td12_20261129.py, report: g_td12_flower_princess_of_abundant_blooming_report.md).
Numbers: gc1.c action 915 = the targets are also regarded as the FIRST card chosen in select 0 (the game's 236 with that
card's id), 174 / zone 0x3f0000 = remembered cards, zone 0x1c0000 = select 1 of the step before, select mode 5 = all of them.
"""
BASE = "BT01/073#0"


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
    if close:
        spec["_close"] = close
    return spec


def ida():
    """G-TD12/013 #2"""
    unit = {"zone": 0x10001, "number": 0x10001}
    return _row({"kind": 3, "circle_count": 1, "circle": 2}, [
        {"k": [{"zone": 0x210000, "cost": 0x10006}], "s": [dict(unit), {**unit, "index": 1}],
         "e": [{"target": 0x1c0000, "action": 915, "duration": 1}, {"target": 0x1b0000, "action": 174}]},
        {"s": [{"zone": 0x1c0000, "number": 5}], "e": [{"target": 0x3f0000, "action": 915, "duration": 1}]}],
        "ACT RC [REST this unit]. Step 0: choose a first unit (select 0) and a second unit (select 1); the second is also "
        "regarded as the first until end of turn (915 on 0x1c0000 = 236 with select 0's card id); the first is remembered (174). "
        "Step 1: select 0 becomes the second unit (all of the step before's select 1, mode 5), the remembered first unit is "
        "also regarded as it (915 on 0x3f0000)",
        "near: the two units are picked as two prompts of one each, so the same unit can be picked twice (then nothing changes)")


# TEXT ONLY since 2026-12-11: ida() uses gc1.c 915, which crashes the game (status 119 with no name, user crash on G-BT06/021
# Thuria; notes/sets/g_parked_abilities.json). Put ida() back once an engine piece names that status.
ROWS = {"G-TD12/013": {2: {"from": "D-BT05/039#1", "set": {"keyword": 0}, "_fallback": True,
                           "_note": "text only (2026-12-11): it was the hand row ida() (BT01/073#0 + gc1.c action 915 twice), "
                                    "which crashes the game",
                           "_close": "INEXACT: text only (action 915 crashed the game; needs an engine piece)"}}}
HIDDEN = {}
TWINS = {}
