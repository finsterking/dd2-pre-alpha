"""g-gaps 2026-11-29 (helper h-bt1x): hand rows for the parked G-BT12 keys, as sets/g_bt12_dragon_kings_awakening/_data/
hand_encodings.py takes them (ROWS -> OWN). Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_bt12_20261129.py; status per key:
g_bt12_dragon_kings_awakening_report.md.

Rows start from BT01/073#0 with every field set here (no Super number inside), except Stollen (super:16805#1 + the importer's
own flagged remaps, which ARE the per-count design: cond 7 + number 959).
Numbers used (the exe's own unless "ours"):
  header   keyword 23 + active_kind 2 / active_value GB N / active_extra Ritual N (the exe's GB + Ritual keyword), 15 GB1
  events   3 this unit attacks, 12 this unit attacks a vanguard, 2 this unit is placed on RC, 6 placed on GC, 100 this unit
           is attacked, 1962 ours (gc1.c gfix): your card is chosen by your opponent's card effect (359 re-fired), 128 this
           card is bound, 28 an attack hits in the battle this unit boosted (trigger filters read the BOOSTED unit)
  conds    5 / 6 a card / no card of the query, 43 (yours - count) <cmp> the opponent's same query (4 = <), 1094 ours (R):
           this ability's results (count | type << 8 | side << 20)
  zones    0x2E0006 the event card other than this card, 0x60018 / 0x30018 / 0x40018 the opponent's drop / RCs / hand
           chosen BY the opponent (chooser 1), 0x3000E the opponent's RCs, 0x90001 your bind zone, 0x1A00E2 the looked-at
           cards with the same name as one of your units (ours, approxfix.c), 0x5F0006 your other guardians, 0x1001F your
           units with the same name as select 0's last card, 0x1E0000 the revealed cards, 0x70003 face-down damage
  filters  2 name part, 7 race, 8 header keyword (64 = thunderstrike, as the imported G-BT12/082 #2), 16 clan, 18 / 19 / 22
           grade >= / <= / ==, 908 ours (gc1.c): previous position mask (bit n = ePosition n, 8 = deck), 913 ours: NOT (0) /
           IS (0x100) one of the cards of select 0
  actions  27 discard, 918 ours stat x count (number 1902 = cards this ability discarded), 3 critical, 23 drive, 74 the opponent
           cannot call grade >= amount from hand to GC (status 42), 7 Soul Charge, 9 look, 41 deck bottom, 4 call, 12 shuffle,
           49 bind, 6 Counter Charge (retail shape), 5 draw, 1 power, 8 reveal, 136 call to GC (FightActCallGuardian)
Name parts (ours): 169 Battle Sister, 426 Ranunculus, 487 Chronofang. Races: 34 Zodiac Time Beast. Clan 9 = Nubatama.
"""
BASE = "BT01/073#0"
BATTLE_SISTER, RANUNCULUS, CHRONOFANG = 169, 426, 487
ZODIAC = 127   # our race 127 (g_era_race_fix_20261202; the game's 34 = Pastel*Palettes)
NUBATAMA = 9
KW_THUNDERSTRIKE = 64
NOT_FROM_DECK = 0x7FFFFEFE           # filter 908: every ePosition 1-30 except 8 (deck)


def _row(hdr, steps, note, close=None):
    """as g_fc04_g_fighters_collection_2017.py: every field from here on the BT01/073#0 base"""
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


CC1 = {"s": [{"zone": 0x70003, "number": 0x10001}], "e": [{"target": 0x1b0000, "action": 6}]}     # retail Counter Charge


def luard():
    """G-BT12/001 #1"""
    return _row(_auto(3, circle_count=1, circle=1, keyword=23, active_kind=2, active_value=2, active_extra=7, flags=0x10000), [
        {"k": [{"zone": 0x30001, "cost": 0x20007}],
         "s": [{"zone": 0x40001, "number": -65535, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 27},
               {"target": 0x210000, "action": 918, "amount": 1, "amount2": 3000, "duration": 1, "cond_count": 1902}]},
        {"c": [{"kind": 1094, "count": 2 | (0x02 << 8), "count_compare": 1}],
         "e": [{"target": 0x210000, "action": 3, "amount": 1, "duration": 2},
               {"target": 0x210000, "action": 23, "amount": 1, "duration": 2},
               {"target": 0x26000e, "action": 74, "amount": 1, "duration": 2}]}],
        "AUTO VC, this unit attacks (3), GB2 + Ritual 7 = header keyword 23 (active_kind 2, value 2 = GB2, extra 7 = seven grade 1 "
        "in the drop), may pay [retire two of your rear-guards (0x20007 on 0x30001)]. Step 0: choose any number (-65535) of hand "
        "cards, discard them (27); this unit +3000 per card (918 power x number 1902 = the cards this ability discarded). Step 1: "
        "two or more discarded (1094 type 2 >= 2): until end of that battle critical +1 (3), drive +1 (23), your opponent cannot "
        "call grade 1 or greater from hand to GC (74 amount 1 on 0x26000E)",
        "near: the +3000s last until end of turn (the text gives no duration; the Super row had 'until end of the fight')")


STOLLEN = {
    "from": "super:16805#1",
    "set": {"steps[0].selects[0].zone": 1, "steps[0].selects[0].number": "0x10004", "steps[0].selects[0].chooser": 0,
            "steps[0].effects[0].cond_kind": 18, "steps[0].effects[0].cond_count": 0,
            "steps[2].selects[0].number": -65535, "steps[2].selects[0].chooser": 256},
    "_note": "Super row 16805#1 with the importer's own remaps (super_hand.json _flagged: G zone flip filter 1 = 24753, their 938 "
             "-> step 1 condition 7 on 0x30001 + part 169 Battle Sister, look (9) target_number 959 = the cards condition 0 of "
             "step 1 finds). ACT VC 1/turn [CB1 + a face-down same-name G card face up]. Step 0 'you may SC1' = an option "
             "select (zone 1, mode 4, as G-CB07 Coral): option 0 runs the Soul Charge (cond_kind 18 / 0), option 1 nothing. "
             "Step 1: look at as many deck-top cards as your Battle Sister rear-guards. Step 2: choose any number of them (any "
             "number, -65535) and put them on the bottom (41); the rest stay on top",
    "_close": "near: the cards left on top keep their order and the bottom ones go in the order chosen (no free 'any order' "
              "for the top)"}


def sharl():
    """G-BT12/011 #0"""
    return _row(_auto(12, circle_count=1, circle=2, flags=0x10000), [
        {"c": [{"kind": 5, "zone": 0x20001, "filters": 1, "filter": 2, "filter_value": RANUNCULUS}],
         "e": [{"target": 0x190001, "target_number": 7, "action": 9}]},
        {"s": [{"zone": 0x1a00e2, "place": 1, "number": 0x10002, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 4}]},
        {"e": [{"target": 1, "action": 12}]}],
        "AUTO RC, this unit attacks a vanguard (12), a vanguard with Ranunculus (part 426), you may: look at seven (9). Step 1: "
        "up to one looked-at card (0x1A) with the same name as ONE OF your units (zone low 0xE2, approxfix.c 10.6.143: VC, "
        "Legion mate, RC 2-6, names joined with OR; G-TD03/004's piece) called to an open RC (place 1, 4). Step 2: shuffle")


def grizel():
    """G-BT12/018 #0"""
    return _row({"kind": 2, "circle_count": 1, "circle": 2, "triggers[0].join": 2, "triggers[0].event": 100,
                 "triggers[1].join": 2, "triggers[1].event": 1962}, [
        {"c": [{"kind": 6, "zone": 0x2e0006}],
         "s": [{"zone": 0x60018, "number": 0x10001, "chooser": 1}],
         "e": [{"target": 0x1b0000, "action": 49}]}],
        "AUTO RC: this unit is attacked (100) OR your card is chosen by your opponent's card effect (ours 1962); condition 6 on "
        "0x2E0006 = no event card other than this card, i.e. the chosen card IS this unit (for 100 the event card is this unit "
        "anyway). Your opponent (chooser 1) chooses a card from their drop zone (0x60018) and binds it face up (49)",
        "near: 1962 fires on effect selects only (gfix-engine-2), as the text wants; INFERRED there, not exe-read")


def pulsar():
    """G-BT12/022 #0: one step per grade of the bound card (one row per condition; a row holds five steps)"""
    bound = {"kind": 5, "zone": 0x90001, "filters": 2, "filter": 913, "filter_value": 0x100}
    steps = [{"c": [{"kind": 5, "zone": 0x20001, "filters": 2, "filter": 7, "filter_value": ZODIAC, "filter2": 18,
                     "filter2_value": 3}],
              "k": [{"cost": 0x10002}],
              "e": [{"target": 0x190001, "target_number": 1, "action": 9}]},
             {"s": [{"zone": 0x1a0000, "number": 0x10001}], "e": [{"target": 0x1b0000, "action": 49}]}]
    for k, (gf, opp) in enumerate(((22, (19, 1)), (22, (19, 2)), (18, None)), 1):
        sel = {"zone": 0x3000e, "number": 0x10001, "chooser": 256}
        if opp:
            sel.update(filters=1, filter=opp[0], filter_value=opp[1])
        steps.append({"c": [{**bound, "filter2": 7, "filter2_value": ZODIAC},
                            {**bound, "filter2": gf, "filter2_value": min(k, 3)}],
                      "s": [sel], "e": [{"target": 0x1b0000, "action": 41}]})
    return _row(_auto(2, flags=0x10000), steps,
                "AUTO, placed on RC (2), a grade 3 or greater Zodiac Time Beast vanguard (kind 5 on 0x20001, race 34 AND grade >= 3), "
                "may pay SB1 (0x10002). Steps 0-1: bind the top card face up = look at the top card (9) + select it from the "
                "looked-at cards (0x1A) + bind (49) (the lead's G-BT11/096 shape, so select 0 = that card). Steps 2-4, one per "
                "grade of the bound card (your bind zone 0x90001 + 913 IS select 0's card): it is a Zodiac Time Beast AND has "
                "grade 1 / 2 / 3 or more (filter 22 / 22 / 18; two conditions, both with 913): choose one of your opponent's "
                "rear-guards with grade <= 1 / <= 2 / any (filter 19), it goes to the bottom of their deck (41)",
                "near: a grade 0 Zodiac Time Beast bound does nothing (should take a grade 0 rear-guard; a row has only five "
                "steps)")


def adadoapura():
    """G-BT12/043 #0"""
    return _row(_auto(2, keyword=15, flags=0x10000), [
        {"c": [{"kind": 5, "zone": 0x20001, "filters": 1, "filter": 2, "filter_value": CHRONOFANG}],
         "k": [{"cost": 0x10001}, {"zone": 0x30006, "cost": 0x10009}, {"zone": 0x190001, "grade": 1, "cost": 0x10009}],
         "e": [{"target": 1, "action": 5, "amount": 1}, {"target": 0x210000, "action": 1, "amount": 3000, "duration": 1}]},
        {"s": [{"zone": 0x30018, "number": 0x10001, "chooser": 1}], "e": [{"target": 0x1b0000, "action": 41}]},
        {"c": [{"kind": 1094, "count": 0 | (0x24 << 8) | (1 << 20), "count_compare": 5}], **CC1}],
        "AUTO GB1 (keyword 15), placed on RC (2), a Chronofang vanguard (part 487), may pay [CB1 + bind another of your "
        "rear-guards face up (0x30006, 0x10009) + bind the top card face up (0x190001)]: draw 1, this unit +3000 until end of "
        "turn. Step 1: your opponent chooses one of their rear-guards (0x30018, chooser 1) and puts it on the bottom of their "
        "deck (41). Step 2: none of the opponent's cards went to the deck (1094 type 0x24 side 1 == 0): Counter Charge 1 "
        "(retail shape, alone in its step)")


def gear_tiger():
    """G-BT12/044 #0"""
    return _row(_auto(128, flags=0x10000, **{"triggers[0].filters": 1, "triggers[0].filter": 908,
                                              "triggers[0].filter_value": NOT_FROM_DECK}), [
        {"c": [{"kind": 5, "zone": 0x20001, "filters": 1, "filter": 2, "filter_value": CHRONOFANG}],
         "k": [{"zone": 0x190001, "grade": 1, "cost": 0x10009}],
         "e": [{"target": 1, "action": 7, "amount": 1}]}],
        "AUTO, this card is bound (128) and its previous position was NOT the deck (our trigger filter 908, mask of every "
        "position but bit 8; the importer's 0x800100 = 'from the deck', its NOT flag is not read), a Chronofang vanguard, may "
        "pay [bind the top card of your deck face up]: Soul Charge 1",
        "near: 128 also fires for a face-down bind (no G-era card binds a Gear Tiger face down from hand / RC)")


def lemone():
    """G-BT12/048 #2"""
    same = {"kind": 5, "zone": 0x1001f, "filters": 1, "filter": 913, "filter_value": 0}
    return _row(_auto(6, flags=0x10000), [
        {"k": [{"zone": 0x60001, "cost": 0x1000b}], "s": [{"zone": 0x5f0006, "number": 0x10001, "chooser": 256}]},
        {"c": [same], "e": [{"target": 0x190001, "target_number": 2, "action": 8}]},
        {"c": [same], "e": [{"target": 0x1e0000, "action": 136}]}],
        "AUTO, placed on GC (6), may pay [a drop card to the deck bottom (0x1000B)]. Step 0: choose one of your other guardians "
        "(0x5F0006). Steps 1-2: if you have another unit with that unit's name (kind 5 on 0x1001F + 913 NOT select 0's card): "
        "reveal the top two (8) and call them to GC (136 FightActCallGuardian on the revealed cards)",
        "near: the two cards are revealed on the way; 'other units' = your units on VC / RC (0x1001F), another same-name "
        "guardian on GC is not seen")


def dreadmaster():
    """G-BT12/074 #0 (not in the Super pool)"""
    return _row(_auto(28, circle_count=1, circle=2, flags=0x10000,
                      **{"triggers[0].filters": 1, "triggers[0].filter": 16, "triggers[0].filter_value": NUBATAMA}), [
        {"c": [{"kind": 43, "zone": 0x40001, "count": 0, "count_compare": 4}],
         "k": [{"cost": 0x10001}],
         "s": [{"zone": 0x40018, "number": 0x10001, "chooser": 1}],
         "e": [{"target": 0x1b0000, "action": 27}]}],
        "AUTO RC, an attack hits in the battle this unit boosted (28; the trigger filter reads the boosted unit: clan 16 = 9 "
        "Nubatama), your hand < your opponent's hand (condition 43 on 0x40001: yours - 0 < theirs), may pay CB1: your opponent "
        "chooses a card from their hand (0x40018, chooser 1, retail BT01/035#1) and discards it (27)")


def hardrod():
    """G-BT12/082 #1"""
    none_bound = {"kind": 1094, "count": 0 | (0x14 << 8) | (1 << 20), "count_compare": 5}
    return _row({"kind": 3, "circle_count": 1, "circle": 2}, [
        {"k": [{"zone": 0x210000, "cost": 0x10006}],
         "s": [{"zone": 0x60018, "number": 0x10001, "chooser": 1}],
         "e": [{"target": 0x1b0000, "action": 49}]},
        {"c": [none_bound], **CC1},
        {"c": [none_bound],
         "s": [{"zone": 0x10001, "filters": 1, "filter": 8, "filter_value": KW_THUNDERSTRIKE, "number": 0x10001, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 1, "amount": 3000, "duration": 1}]}],
        "ACT RC [{REST} this unit]: your opponent chooses a card from their drop zone (0x60018, chooser 1) and binds it face "
        "up (49). Steps 1-2 'if your opponent could not bind' = 1094 type 0x14 (Bind) side 1 == 0: Counter Charge 1 (retail "
        "shape, alone); then choose one of your units with the thunderstrike ability (filter 8 = 64): +3000 until end of turn")


ROWS = {"G-BT12/001": {1: luard()}, "G-BT12/003": {1: STOLLEN}, "G-BT12/011": {0: sharl()}, "G-BT12/018": {0: grizel()},
        "G-BT12/022": {0: pulsar()}, "G-BT12/043": {0: adadoapura()}, "G-BT12/044": {0: gear_tiger()},
        "G-BT12/048": {2: lemone()}, "G-BT12/074": {0: dreadmaster()}, "G-BT12/082": {1: hardrod()}}
HIDDEN = {}
TWINS = {"G-BT12/S01": "G-BT12/003", "G-BT12/S09": "G-BT12/011"}
