"""g-gaps helper h-misc, 2026-11-29: hand rows for the parked G-CB05 keys (forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_cb05_20261129.py, report: g_cb05_prismatic_divas_report.md).

ROWS[code][ability index] = spec (as hand_encodings.py OWN takes it), HIDDEN[code] = hidden rows, TWINS[twin] = base.
Every number is the exe's own or ours in the G test engine (bench_ggaps/rows/NEW_PIECES.md for 1094 / 19xx / 918):
  cost 0x1001c on 0x470003 = turn a face-down G zone card face up (as every imported G-CB05 row), condition 5 on 0x360006 = a
  heart card (importer's map of their 733), number 958 + S = the cards condition 0 of step S finds (G-CB05/008 #1), 963 = two
  per face-up G zone card (G-CB05/004 #1), 1917 / 1817 = your / the opponent's cards this ability returned to hand, 1936 = your
  cards it returned to the deck, condition 1094 = this ability's results (count = N | type << 8 | side << 20), 918 = stat or
  action x count, zone 0x1e0000 = the cards this ability revealed, 0x3f0000 = the cards action 174 remembered, zone low 0x1f =
  the same name as the last card of select 0 (BT09/010 #1), 167 = ride as REST (D-BT06/011 #1), 148 = this ability rode,
  header circle 6 = hand (D-SS03/009 #1, with its cost 3 on 0x230000 "discard this card").
G-CB05/S52B / S52W have no row: the LB4 enabler is a card-id list in the engine (report).
count_compare 0x10000 on condition 0 of a two-condition step = the retail join flag (D-BT05 / BT-era rows with kinds 5, 0x12,
0x94 carry it the same way; 0x10001 = join + ">=").
All rows start from BT01/073#0 (a one-effect AUTO) with every field set here, so no Super-mod number is inside.
"""
BASE = "BT01/073#0"
CORAL, DUO, CHOUCHOU, HARMONY = 134, 407, 506, 146    # name parts (Coral: G-CB05/S24, Duo: G-CB05/007), Harmony keyword
PRIANI, LAPRIA = 24563, 24555                           # card ids, used by NAME (filters 1 / 3), so every print matches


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


GFLIP = {"zone": 0x470003, "cost": 0x1001c}                                   # turn a face-down G zone card face up
HEART = lambda part: {"kind": 5, "zone": 0x360006, "filters": 1, "filter": 2, "filter_value": part}   # noqa: E731
R_HAND_BOTH = lambda n: n | (0x11 << 8) | (2 << 20)                          # noqa: E731  1094 count: returned to hand, both sides
R_DECK = lambda n: n | (0x24 << 8)                                            # noqa: E731  1094 count: your cards returned to the deck


def ange():
    """G-CB05/001 + S01 #1"""
    return _row({"kind": 3, "circle_count": 1, "circle": 1, "keyword": 16, "flags": 1}, [
        {"k": [{"cost": 0x20001}, GFLIP]},
        {"s": [{"zone": 0x30019, "number": -65535, "chooser": 256}], "e": [{"target": 0x1b0000, "action": 28}]},
        {"e": [{"target": 0x210000, "action": 918, "amount": 1, "amount2": 5000, "duration": 1, "cond_count": 1917},
               {"target": 0x210000, "action": 918, "amount": 1, "amount2": 5000, "duration": 1, "cond_count": 1817}]},
        {"c": [{"kind": 1094, "count": R_HAND_BOTH(5), "count_compare": 1}], "e": [{"target": 1, "action": 5, "amount": 1}]},
        {"c": [{"kind": 1094, "count": R_HAND_BOTH(7), "count_compare": 1}],
         "e": [{"target": 0x210000, "action": 23, "amount": 1, "duration": 1}]}],
        "ACT VC 1/turn GB2 (keyword 16) [CB2 + a face-down G zone card face up]. Step 1: choose any number (-65535 + chooser 256 = up to 65535) of both "
        "players' rear-guards (0x30019), return them to hand (28). Step 2: this unit +5000 until end of turn per card returned "
        "(918 power x number 1917 yours + 1817 the opponent's). Step 3: five or more returned (1094, type 0x11, both sides): "
        "draw one. Step 4: seven or more: drive +1 (23) until end of turn",
        "near: locked cards cannot be chosen (the text says any CARD on a circle other than VC; only matters with locked cards "
        "on the board)")


def coral():
    """G-CB05/003 + S03 #1"""
    return _row({"kind": 3, "circle_count": 1, "circle": 1, "flags": 1}, [
        {"k": [{**GFLIP, "filters": 1, "filter": 2, "filter_value": CORAL}]},
        {"c": [HEART(CORAL)], "s": [{"zone": 0x30001, "number": 0x10001, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 28}]},
        {"c": [HEART(CORAL)], "s": [{"zone": 0x50001, "number": 0x10001, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 22}, {"target": 0x210000, "action": 1, "amount": 10000, "duration": 1}]},
        {"c": [{"kind": 7, "zone": 0x80001, "filters": 1, "filter": 2, "filter_value": CORAL, "count": 1, "count_compare": 0x10001},
               HEART(CORAL)],
         "s": [{"zone": 0x30001, "number": (961 << 16) | 1, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 1, "amount": 2000, "duration": 1}]},
        {"e": [{"target": 1, "action": 12}]}],
        "ACT VC 1/turn [a face-down Coral G zone card face up]. Steps 1-3 need a Coral heart (kind 5 on 0x360006). Step 1: up to "
        "one rear-guard to hand (28). Step 2: search the deck for a card, into the soul (22); this unit +10000 until end of turn. "
        "Step 3: up to as many rear-guards as Coral cards in your soul (select count 961 = the cards condition 0 of step 3 "
        "finds: soul + name part Coral; the step is skipped at zero) +2000 until end of turn. Step 4: shuffle")


def lapria():
    """G-CB05/005 + S05 #1"""
    return _row(_auto(3, circle_count=1, circle=1, flags=0x10000), [
        {"k": [{"cost": 0x10001}, {**GFLIP, "filters": 1, "filter": 1, "filter_value": LAPRIA}],
         "s": [{"zone": 0x30001, "number": (963 << 16) | 1, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 41}]},
        {"e": [{"target": 1, "action": 918, "amount": 5, "amount2": 1, "cond_count": 1936},
               {"target": 1, "action": 5, "amount": 1, "cond_zone": 0x360006, "cond_filters": 1, "cond_filter": 2,
                "cond_filter_value": CHOUCHOU, "cond_kind": 5}]},
        {"c": [{**HEART(CHOUCHOU), "count_compare": 0x10000}, {"kind": 1094, "count": R_DECK(3), "count_compare": 1}],
         "s": [{"zone": 0x40001, "number": 0x50002, "chooser": 256}], "e": [{"target": 0x1b0000, "action": 4}]}],
        "AUTO VC, this unit attacks (3), may pay [CB1 + a face-down G zone card named as this unit face up]. Step 0: up to two "
        "rear-guards per face-up G zone card (select count 963, the card just turned counts) to the deck bottom (41). Step 1: "
        "draw as many as were put (918 draw x number 1936); with a Chouchou heart draw one more. Step 2: Chouchou heart and "
        "three or more were put (1094 type 0x24 = four or more drawn in total): up to five hand cards to separate RC (4)",
        "near: the cards go to the deck bottom in the order they were chosen (no second 'any order' prompt)")


def eleanor():
    """G-CB05/015 + S14 #1"""
    return _row(_auto(288, keyword=15, flags=0x10000), [
        {"k": [{"cost": 0x10001}, {"cost": 0x10002}]},
        {"c": [{"kind": 7, "zone": 0x10001, "filters": 1, "filter": 8, "filter_value": HARMONY, "count": 1, "count_compare": 1}],
         "e": [{"target": 0x190001, "target_number": 959, "action": 9}]},
        {"s": [{"zone": 0x1a0000, "number": 0x10001, "chooser": 256}], "e": [{"target": 0x1b0000, "action": 10}]},
        {"s": [{"zone": 0x1a0000, "number": 5}], "e": [{"target": 0x1b0000, "action": 41}]}],
        "AUTO GB1 (keyword 15), this unit is returned to hand from RC (288), may pay [CB1 + SB1]. Step 1: look at as many deck-top "
        "cards (9, target_number 959 = the cards condition 0 of step 1 finds) as your units with the harmony ability (filter 8 "
        "= keyword 146); no such unit: nothing is looked at. Step 2: up to one of them to hand (10). Step 3: the rest to the "
        "deck bottom in any order (mode 5, 41)")


def priani():
    """G-CB05/013B, 013W, S49B, S49W #0"""
    return _row(_auto(70, circle_count=1, circle=1, flags=0x10000), [
        {"k": [{"cost": 0x10002}]},
        {"s": [{"zone": 0x40001, "filters": 1, "filter": 2, "filter_value": DUO, "number": 0x10001, "chooser": 256}]},
        {"s": [{"zone": 0x4001f, "number": -65535}], "e": [{"target": 0x1b0000, "action": 8}]},
        {"c": [{"kind": 7, "zone": 0x1e0000, "count": 2, "count_compare": 1}],
         "s": [{"zone": 0x50009, "grade": 3, "grade_compare": 5, "filters": 2, "filter": 2, "filter_value": DUO, "filter2": 3,
                "filter2_value": PRIANI, "number": 0x1000c, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 167}, {"target": 1, "action": 12}]},
        {"c": [{"kind": 148, "count_compare": 0x10000}, {"kind": 7, "zone": 0x1e0000, "count": 3, "count_compare": 1}],
         "e": [{"target": 1, "action": 5, "amount": 1}]}],
        "AUTO VC, end of your turn (70), may pay [SB1]. 'Two or more Duo cards with the same card name' in two picks: step 1 "
        "choose up to one Duo card in your hand (it only names the card), step 2 reveal (8) any number of hand cards with that "
        "name (zone low 0x1f, the named card itself too). Step 3: two or more revealed (kind 7 on 0x1e0000): search the deck for "
        "up to one grade 3 Duo not named Priani (filter 3), ride it as REST (167), shuffle. Step 4: this ability rode (148) and "
        "three or more revealed: draw one")


def kuna():
    """G-CB05/020B, 020W, S48B, S48W #1"""
    search = {"zone": 0x5001f, "number": 0x10001, "chooser": 256}
    return _row(_auto(14, circle_count=1, circle=1), [
        {"s": [{"zone": 0x40001, "number": 0x20001}],
         "e": [{"target": 0x1b0000, "action": 8}, {"target": 0x1b0000, "action": 174}]},
        {"s": [{"zone": 0x3f0000, "number": 0x10001, "chooser": 1}]},
        {"c": [{"kind": 5, "zone": 0x1b0000, "filters": 1, "filter": 2, "filter_value": DUO}],
         "s": [search, {"zone": 0x70003, "number": 0x10001}],
         "e": [{"target": 0x1c0000, "action": 6, "cond_zone": 0x1b0000, "cond_kind": 5},
               {"target": 0x1b0000, "action": 11}, {"target": 1, "action": 12}]},
        {"c": [{"kind": 5, "zone": 0x1b0000, "filters": 1, "filter": 15, "filter_value": DUO}],
         "s": [search], "e": [{"target": 0x1b0000, "action": 11}, {"target": 1, "action": 12}]}],
        "AUTO VC, this unit's attack hits a vanguard (14). Step 0: choose two hand cards, reveal them (8), remember them (174). "
        "Step 1: your opponent (chooser 1) chooses one of the remembered cards (zone 0x3f0000, as D-BT06/045 #1). Step 2 (the "
        "card they chose has Duo): search the deck for up to one card with its name (zone low 0x1f), reveal it into your hand "
        "(11), shuffle, and Counter Charge 1 (6 on the face-down damage card of select 1) if a card was found. Step 3 (the card "
        "they chose has no Duo, filter 15): the same search without the Counter Charge",
        "near: in the Duo branch the face-down damage card is picked together with the deck card (before the card is in your "
        "hand); no card found = no Counter Charge")


def paytonia():
    """G-CB05/028B, 028W #0"""
    return _row({"kind": 3, "circle_count": 1, "circle": 6}, [
        {"k": [{"filters": 1, "filter": 2, "filter_value": DUO, "cost": 0x10001}, {"zone": 0x230000, "cost": 0x10003}],
         "s": [{"zone": 0x30009, "grade": 2, "grade_compare": 1, "filters": 1, "filter": 2, "filter_value": DUO,
                "number": 0x10001}],
         "e": [{"target": 0x1b0000, "action": 174}]},
        {"s": [{"zone": 0x5001f, "number": 0x10001, "chooser": 256}],
         "e": [{"target": 0x1b0000, "action": 11}, {"target": 0x3f0000, "action": 28}, {"target": 1, "action": 12}]},
        {"s": [{"zone": 0x40001, "number": 0x10001}], "e": [{"target": 0x1b0000, "action": 27}]}],
        "ACT in hand (header circle 6, as D-SS03/009 #1) [CB1 with a Duo card (filter 2 on the cost) + discard this card (cost 3 "
        "on 0x230000)]. Step 0: choose a grade 2 or greater Duo rear-guard, remember it (174). Step 1: search the deck for up to "
        "one card with its name (zone low 0x1f) into your hand (11), the chosen rear-guard returns to hand (28 on 0x3f0000), "
        "shuffle. Step 2: discard a hand card (27)",
        "near: the rear-guard returns to hand right after the search instead of before it (it must still be on its circle for "
        "the name; both end in your hand before the discard)")


ROWS = {
    "G-CB05/001": {1: ange()},
    "G-CB05/003": {1: coral()},
    "G-CB05/005": {1: lapria()},
    "G-CB05/015": {1: eleanor()},
    "G-CB05/013B": {0: priani()},
    "G-CB05/020B": {1: kuna()},
    "G-CB05/028B": {0: paytonia()},
}
HIDDEN = {}
TWINS = {"G-CB05/S01": "G-CB05/001", "G-CB05/S03": "G-CB05/003", "G-CB05/S05": "G-CB05/005", "G-CB05/S14": "G-CB05/015",
         "G-CB05/013W": "G-CB05/013B", "G-CB05/S49B": "G-CB05/013B", "G-CB05/S49W": "G-CB05/013B",
         "G-CB05/020W": "G-CB05/020B", "G-CB05/S48B": "G-CB05/020B", "G-CB05/S48W": "G-CB05/020B",
         "G-CB05/028W": "G-CB05/028B"}
