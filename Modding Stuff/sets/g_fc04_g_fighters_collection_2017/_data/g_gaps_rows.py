"""g-gaps helper h-misc, 2026-11-29: hand rows for the parked G-FC04 keys (forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_fc04_20261129.py, report: g_fc04_g_fighters_collection_2017_report.md).

ROWS[code][ability index] = spec (as hand_encodings.py OWN takes it), HIDDEN[code] = hidden rows (index = position after the
printed rows; a grant's amount = that row's index on the card).
Numbers (the exe's own, or ours in the G test engine; bench_ggaps/rows/NEW_PIECES.md for 1094 / 19xx / 918):
  header keyword 29 + active_value 8 = Generation Break 8 (as the imported G-FC04/001 #1); keyword 15 = GB1;
  cost 0x1001c on 0x470003 + filter 919 = turn a face-down G guardian face up (as the imported G-FC04/029 #1);
  event 6 = this unit is placed on GC, 12 = attacks a vanguard, 129 = end of the battle your vanguard attacked;
  condition 1094 = this ability's results (count = N | type << 8), numbers 1937 Soul-Blasted / 1936 returned to the deck;
  918 = stat x count of its own cond block (0x1f0000 = the units this ability called) or x a number (965 = your open RCs, P6);
  zone low 0x1f = the same name as the last card of select 0, 0x55 = the same name as this card, 0xED = your units and your
  locked cards (lockpick.c), filter 904 = grade == select 0's first card's grade + value, 907 = current position mask
  (0x64 = back row), 912 = REST (1) / STAND (0); select mode 0x17 = N with different grades (D-BT09/044), 0x15 + place 1 /
  39 + 902 + 242 = the G-BT05/007 "put a hand card on that RC as a locked card" recipe; 176 = move to GC (D-BT06/015),
  299 = call to GC at REST (EB01/025), kind 100 = different grades in a zone (D-BT09/044), entry conditions carry the
  compare in the high half of cond_kind (0x10007 = kind 7 >=, 0x20007 = <=, 0x50007 = ==; retail D-BT04/023 #0 form).
All rows start from BT01/073#0 with every field set here, so no Super-mod number is inside.
"""
BASE = "BT01/073#0"
GB8 = {"keyword": 29, "active_value": 8}
GFLIP = {"zone": 0x470003, "filters": 1, "filter": 919, "filter_value": 0, "cost": 0x1001c}   # a face-down G guardian face up
SHADOWSTITCH = 0      # Shadowstitch is a name-only keyword (g_keywords_basics.md; G-BT13/043 / 085 rows carry only their GB keyword)


def _row(hdr, steps, note, close=None):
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


def _gg(**h):
    """a G guardian's '[AUTO] GB1: when this unit is placed on GC, you may pay the cost' header"""
    return _auto(6, keyword=15, flags=0x10000, **h)


ATTACKER_IS_OPP_VG = {"kind": 5, "zone": 0x20000e, "filters": 1, "filter": 907, "filter_value": 2}   # the attacker is on VC


def athena():
    """G-FC04/006 #1"""
    return _row(_auto(12, circle_count=1, circle=1, **GB8), [
        {"s": [{"zone": 0x80001, "number": -65535, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 20},
               {"target": 0x30001, "action": 918, "amount": 1, "amount2": 2000, "duration": 1, "cond_count": 1937}]},
        {"c": [{"kind": 1094, "count": 3 | (0x25 << 8), "count_compare": 1}],
         "e": [{"target": 0x210000, "action": 1, "amount": 10000, "duration": 1},
               {"target": 0x210000, "action": 3, "amount": 1, "duration": 1}]}],
        "AUTO VC GB8, attacks a vanguard (12). Step 0: choose any number (-65535, up to = chooser 256, the Super row's select) of soul cards, put them into the drop zone "
        "(20 = Soul Blast as an effect); all your rear-guards (0x30001) +2000 until end of turn per card (918 power x number "
        "1937 = the cards this ability Soul-Blasted). Step 1: three or more Soul-Blasted (1094 type 0x25): this unit +10000 "
        "and +1 critical until end of turn")


def mandala(hidden_index=2):
    """G-FC04/010 #1 + its hidden Shadowstitch row"""
    main = _row({"kind": 3, "circle_count": 1, "circle": 1, "flags": 1, **GB8}, [
        {"k": [{"zone": 0x60001, "cost": 0x2000b}],
         "s": [{"zone": 0x50055, "number": 0x20002, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 4},
               {"target": 0x1f0000, "action": 88, "amount": hidden_index, "duration": 1},
               {"target": 1, "action": 12}]}],
        "ACT VC 1/turn GB8 [two drop zone cards to the deck (cost 0xb)]: search the deck for up to two cards with this unit's "
        "name (zone low 0x55), call them to separate RC (mode 2), they get the hidden Shadowstitch AUTO until end of turn (88 "
        "on the units just called, amount = the hidden row's index), shuffle")
    stitch = _row(_auto(129, circle_count=1, circle=2, flags=0x10000, keyword=SHADOWSTITCH), [
        {"c": [{"kind": 1077}], "k": [{"zone": 0x40001, "cost": 0x30003}],
         "e": [{"target": 0x210000, "action": 132, "cond_zone": 0x210000, "cond_filters": 1, "cond_filter": 912,
                "cond_filter_value": 0, "cond_kind": 5}]}],
        "hidden, granted by #1: Shadowstitch [AUTO](RC), end of the battle your vanguard attacked (129), the attack did not hit "
        "(1077), may pay [discard three hand cards]: if this unit is STAND (filter 912 = 0) it rides onto your VC as STAND (132)")
    return main, stitch


def altwilder():
    """G-FC04/014 #1"""
    def lock_step(n):
        return {"c": [{"kind": 7, "zone": 0x7000e, "count": n, "count_compare": 1}],
                "s": [{"zone": 0xe, "number": 0x10015, "place": 1, "chooser": 256},
                      {"zone": 0x40001, "number": 0x10002, "chooser": 1, "place": 39, "index": 1}],
                "e": [{"target": 0x1c0000, "action": 902}, {"target": 0x1c0000, "action": 4},
                      {"target": 0x1f0000, "action": 242}]}
    steps = [lock_step(n) for n in range(1, 6)]
    steps[0]["k"] = [{"cost": 0x10001}, {"zone": 0x40001, "cost": 0x20003}]
    return _row({"kind": 3, "circle_count": 1, "circle": 1, "flags": 1, **GB8}, steps,
                "ACT VC 1/turn GB8 [CB1 + discard two]. Step n (n = 1..5) runs while your opponent's damage zone has n or more "
                "cards: you choose up to one of your opponent's open RC (mode 0x15, place 1), your opponent (chooser 1) chooses "
                "a card of their hand, it is put on that RC (place 39) face down (902 + 4) and locked (242) = the G-BT05/007 "
                "Chaos Universe recipe, once per damage card",
                "near: the ACT cannot be used while your opponent has no damage (step 0 needs one card; it would do nothing); "
                "the circles are chosen one at a time")


def lindroos():
    """G-FC04/024 #1"""
    per = lambda t: {"target": t, "action": 918, "amount": 1, "amount2": 10000, "duration": 1, "cond_zone": 0x1f0000}   # noqa: E731
    return _row(_auto(12, circle_count=1, circle=1, flags=0x10000, **GB8), [
        {"k": [{"zone": 0x60001, "filters": 1, "filter": 4, "filter_value": 1, "cost": 0x3000b}],
         "s": [{"zone": 0x10001, "number": 0x10001}]},
        {"s": [{"zone": 0x5001f, "number": 0x30002, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 4}, per(0x1f0000), per(0x210000)]},
        {"e": [{"target": 1, "action": 12}]}],
        "AUTO VC GB8, attacks a vanguard (12), may pay [three normal units from the drop zone to the deck]. Step 0: choose one "
        "of your units. Step 1: search the deck for up to three cards with its name (zone low 0x1f), call them to separate RC; "
        "the called units and this unit +10000 until end of turn per called unit (918 counting 0x1f0000 = the units this "
        "ability called). Step 2: shuffle")


def laurier():
    """G-FC04/030 #1"""
    unit = {"filters": 1, "filter": 4, "filter_value": 1}
    return _row(_gg(), [
        {"k": [GFLIP], "s": [{"zone": 0x300001, **unit, "number": 0x10001}]},
        {"s": [{"zone": 0x300001, "filters": 2, "filter": 4, "filter_value": 1, "filter2": 904, "filter2_value": 0,
                "number": 0x30001, "chooser": 256}]},
        {"c": [{"kind": 7, "zone": 0x1b0000, "count": 2, "count_compare": 1}],
         "e": [{"target": 0x1b0000, "action": 105},
               {"target": 0x210000, "action": 918, "amount": 2, "amount2": 5000, "duration": 2, "cond_count": 1936},
               {"target": 1, "action": 12}]}],
        "G guardian AUTO GB1, placed on GC (6), may pay [a face-down G guardian face up]. 'Two or more, up to three, normal "
        "units with the same grade from your drop zone or soul' in two picks: step 0 choose one normal unit there (0x300001: "
        "it only fixes the grade), step 1 choose up to three normal units there with that grade (filter 904 value 0). Step 2 "
        "(two or more chosen): return them to the deck (105), this unit +5000 shield until end of that battle per card "
        "returned (918 shield x number 1936), shuffle",
        "near: choosing fewer than two in step 1 does nothing (the text makes you choose two or more when you can)")


def bullish():
    """G-FC04/033 #1"""
    return _row(_gg(), [{"k": [GFLIP], "e": [{"target": 0x210000, "action": 918, "amount": 2, "amount2": 5000, "duration": 2,
                                              "cond_count": 965}]}],
                "G guardian AUTO GB1, placed on GC (6), may pay [a face-down G guardian face up]: +5000 shield until end of "
                "that battle for each of your open circles (918 shield x number 965 = your open RCs, P6; the VC is never open)")


def dolphin():
    """G-FC04/037 #1"""
    return _row(_gg(), [
        {"c": [ATTACKER_IS_OPP_VG], "k": [GFLIP],
         "e": [{"target": 0x210000, "action": 918, "amount": 2, "amount2": 5000, "duration": 2, "cond_zone": 0x30001}]},
        {"c": [{"kind": 7, "zone": 0x30001, "count": 3, "count_compare": 1}],
         "s": [{"zone": 0x70003, "number": 0x10001}],
         "e": [{"target": 0x1b0000, "action": 6}, {"target": 1, "action": 7, "amount": 1}]}],
        "G guardian AUTO GB1, placed on GC (6) while the attacker is a vanguard (kind 5 on 0x20000e + filter 907 = VC), may pay "
        "[a face-down G guardian face up]: +5000 shield until end of that battle per rear-guard (918 shield counting 0x30001). "
        "Step 1: 'if this unit's shield is 30000 or greater' = three or more rear-guards (15000 + 3 x 5000): CC1 (6) / SC1 (7)",
        "near: the 30000 test counts rear-guards (3+), so another effect that changed this guardian's shield is not seen "
        "(exact needs a shield compare: no condition reads a unit's shield)")


def carina():
    """G-FC04/038 #1"""
    return _row(_gg(), [
        {"k": [{"cost": 0x10001}, GFLIP],
         "s": [{"zone": 0x210000, "number": 0x10001}, {"zone": 0x30001, "number": 0x30001, "chooser": 256}]},
        {"c": [{"kind": 7, "zone": 0x1c0000, "count": 1, "count_compare": 1}],
         "s": [{"zone": 0x30018, "filters": 1, "filter": 907, "filter_value": 0x64, "number": (959 << 16) | 1, "chooser": 1}],
         "e": [{"target": 0x1c0000, "action": 242}, {"target": 0x1b0000, "action": 242}]}],
        "G guardian AUTO GB1, placed on GC (6), may pay [CB1 + a face-down G guardian face up]. Step 0: select 0 = this unit "
        "(a fixed pick: it keeps select 0 free for step 1), select 1 = up to three of your rear-guards. Step 1 (one or more "
        "chosen): your opponent (chooser 1) chooses as many of their back-row units (0x30018 + filter 907 mask 0x64 = BC / BL "
        "/ BR) as you chose (select count 959 = the cards condition 0 of step 1 finds = step 0's select 1), then yours "
        "(0x1c0000) and theirs (0x1b0000) are locked (242). The locks come after the count: a locked card leaves the chosen "
        "list (vgsim _purge_moved_chosen = the exe's ability_select_state)",
        "near: your units are locked after your opponent chose, and the count is the rear-guards you chose (a unit that "
        "cannot be locked still counts)")


def linus():
    """G-FC04/039 #1"""
    return _row(_gg(), [
        {"k": [GFLIP], "s": [{"zone": 0x30001, "number": 0x10001, "chooser": 256}], "e": [{"target": 0x1b0000, "action": 22}]},
        {"e": [{"target": 0x210000, "action": 918, "amount": 2 | (2 << 8), "amount2": 10000, "duration": 2, "cond_count": 965}]}],
        "G guardian AUTO GB1, placed on GC (6), may pay [a face-down G guardian face up]. Step 0: up to one rear-guard into "
        "your soul (22). Step 1: +10000 shield until end of that battle for every two of your open circles (918 shield, per 2 "
        "= amount bits 8-15, x number 965 = your open RCs, P6)")


def negronora():
    """G-FC04/043 #1"""
    unit = {"filters": 1, "filter": 10, "filter_value": 1}
    return _row(_gg(), [
        {"k": [{"cost": 0x10002}, GFLIP], "s": [{"zone": 0, "number": 0x10020}]},
        {"c": [{"kind": 18, "count_compare": 0x10000}, {"kind": 100, "zone": 0x60001, **unit, "count": 2, "count_compare": 1}],
         "s": [{"zone": 0x60001, **unit, "number": 0x20017}], "e": [{"target": 0x1b0000, "action": 299}]}],
        "G guardian AUTO GB1, placed on GC (6), may pay [SB1 + a face-down G guardian face up]. Step 0: 'you may' prompt (select "
        "0x10020). Step 1 (yes = kind 18, and the drop zone holds units of two or more grades = kind 100): choose two unit "
        "cards with different grades (mode 0x17) from the drop zone and call them to GC (299)")


def kosterina():
    """G-FC04/048 #1"""
    return _row(_gg(), [
        {"k": [{"cost": 0x10001}, GFLIP], "s": [{"zone": 0x40001, "number": 0x10002, "chooser": 256}],
         "e": [{"target": 0x210000, "action": 2, "amount": 5000, "duration": 2},
               {"target": 0x210000, "action": 2, "amount": 10000, "duration": 2, "cond_zone": 0x1001f, "cond_kind": 0x10007,
                "cond_count": 1},
               {"target": 0x1b0000, "action": 4}]}],
        "G guardian AUTO GB1, placed on GC (6), may pay [CB1 + a face-down G guardian face up]: +5000 shield until end of that "
        "battle; choose up to one hand card and call it to RC (mode 2, action 4); 'two or more units with the called unit's "
        "name' is read just before the call as 'one or more of your units has the chosen card's name' (entry condition kind 7 "
        ">= 1 on 0x1001f): +10000 shield",
        "near: the same-name count is taken before the call (the chosen card + one unit already there = two); a call that "
        "replaces the only same-name unit still counts")


_MANDALA = mandala()
ROWS = {
    "G-FC04/006": {1: athena()},
    "G-FC04/010": {1: _MANDALA[0]},
    "G-FC04/014": {1: altwilder()},
    "G-FC04/024": {1: lindroos()},
    "G-FC04/030": {1: laurier()},
    "G-FC04/033": {1: bullish()},
    "G-FC04/037": {1: dolphin()},
    "G-FC04/038": {1: carina()},
    "G-FC04/039": {1: linus()},
    "G-FC04/043": {1: negronora()},
    "G-FC04/048": {1: kosterina()},
}
HIDDEN = {"G-FC04/010": [_MANDALA[1]]}
TWINS = {}
