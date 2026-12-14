"""g-gaps 2026-11-29 (helper h-eb): hand rows for the parked G-EB03 keys, as sets/g_eb03_the_galaxy_star_gate/_data/
hand_encodings.py takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN rows by ROW number). Forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_eb03_20261129.py; status per key: g_eb03_the_galaxy_star_gate_report.md.

Numbers used (the exe's own, or ours already in the add-on engine / rows/NEW_PIECES.md):
  events   70 beginning of your end phase, 186 your G unit Strides, 466 your opponent's unit moves to GC, 199 this unit is
           retired by your card's effect OR cost (vgsim + exe fire it whenever the retire has a source; the trigger filter tests
           the SOURCE card), 303 your vanguard's drive check reveals (0x5012f grade 3 = a grade 3), 3 this unit attacks, 1 / 2
           placed on VC / RC
  conds    1094 ours (gc1.c piece R): this ability's results of one type (count | type << 8): 0x2E Counter Charge, 0x23 Soul
           Charge, 0 Add to hand; 6 / 7 selector has none / count; 5 selector has a card
  filters  2 name part (406 Deletor, 421 Gallop, 127 Dimensional Robo), 22 grade ==, 15 name lacks part, 907 ours position mask
           (2 = VC), 903 ours power <= select 0's first card (gbt01.c)
  zones    0x5F guardians (GC), 0x6B the units this ability called, 0x1E revealed cards, 0x65 the opponent's locked cards,
           0x2000e the opponent's vanguard, 0x26000e the opponent (player)
  actions  1944 ours + original power of select 0's first card, 905 ours delete (delete.c, BT16), 281 cannot call grade ==
           amount from hand to GC (retail BT02/017), 189 CannotNormalCallFromHand, 6 Counter Charge, 7 Soul Charge, 15 retire
"""
DELETOR, GALLOP, DIM_ROBO = 406, 421, 127


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def S(step, part, i, **f):
    return at(f"steps[{step}].{part}[{i}]", **f)


def N(step, **counts):
    return {f"steps[{step}].{k}_count": v for k, v in counts.items()}


NO_GB_COND = S(0, "conditions", 0, kind=0, count=0, count_compare=0)


# ---- G-EB03/005 + S01 #1 Zubat Battler, Victor ---------------------------------------------------------------------------------
VICTOR_END = {
    "from": "super:17432#1",
    "set": {**S(2, "conditions", 0, kind=1094, zone=0, filters=0, filter=0, filter_value=0, count=0x2E01, count_compare=1),
            **S(2, "conditions", 1, kind=1094, zone=0, subject=0, subject_value=0, count=0x2301, count_compare=1)},
    "_note": "[AUTO](VC) at the end of your turn (70). Step 0 'if the number of face up cards in your damage zone is one or less, "
             "CC1' (the select's own condition kind 7 compare <= 1 on 0x70002; select 0x70003 + 6), step 1 'if the number of "
             "cards in your soul is one or less, SC1' (the effect's own condition), step 2 'if you Counter-Charged and "
             "Soul-Charged, draw' = two conditions 1094: Counter Charge results (type 0x2E) >= 1 AND Soul Charge results (0x23) "
             ">= 1 (their 913 / 808 subject 7)",
    "_close": "exact"}

# ---- G-EB03/007 + S03 #0 Bravest Viktor, Grandgallop: NOT in ROWS (report: VGSIM GAP / unverified). vgsim reads action 189 only
# as an UNCONDITIONAL card rule (engine.card_rule), and no retail row has a conditioned 189 (only D-BT07/026, FR23), so whether
# the exe honours these two conditions on a hand CONT is not known. The spec is kept for when that is checked. ----------------
GRANDGALLOP_HAND = {
    "from": "super:17434#0",
    "set": {"circle": 6, "steps[0].conditions_count": 2,
            **S(0, "conditions", 0, zone="0x20001", filters=2, filter=2, filter_value=GALLOP, filter2=22, filter2_value=4,
                filter3=0, filter3_value=0, kind=6),
            **S(0, "conditions", 1, zone="0x470002", filters=1, filter=2, filter_value=GALLOP, kind=6)},
    "_note": "[CONT](Hand, circle 6; the Super row says 9 = drop) 'if you do not have a grade 4 face up card with Gallop in its "
             "card name on your VC or G zone, this card cannot be normal called to RC' (189 on this card). The Super's one "
             "condition (zone 0x460002 + filter 9 0x2040002) = two ANDed conditions: none on your VC with part 421 AND grade 4 "
             "(filter 22), none face up in your G zone (0x470002) with part 421 (G zone cards are grade 4)",
    "_close": "exact"}

# ---- G-EB03/008 + S04 #0 Super Dimensional Robo, Dainexus -----------------------------------------------------------------------
DAINEXUS = {
    "from": "super:17435#0",
    "set": {**N(2, selects=2, effects=2),
            **S(2, "selects", 0, zone="0x6b0000", number=5, chooser=0),
            **S(2, "selects", 1, zone="0x20001", number="0x10001", chooser=0),
            **S(2, "effects", 0, target="0x1c0000", action=1944, amount=0, duration=1),
            **S(2, "effects", 1, target=1, action=12, amount=0, duration=0)},
    "_note": "[AUTO](VC) [CB1 & a grade 3 Dimensional Robo from the drop to the deck bottom] when your G unit Strides (186): look "
             "at four, call up to one Dimensional Robo (part 127) from among them. Step 2 'choose one of your vanguards, it gets "
             "the original power of the called unit until end of turn': select 0 = the called unit (0x6b0000, mode 5: no "
             "prompt), select 1 = your vanguard, our 1944 (+ the original power of select 0's first card; their 983 + 1) on "
             "select 1; shuffle",
    "_close": "exact"}

# ---- G-EB03/015 + S09 #1 Dimensional Robo Battle Commander, Magna Daibird: the granted row (hidden #2) ---------------------------
DAIBIRD_GRANTED = {
    "from": "super:17442#2",
    "set": {"triggers[0].event": 1960,
            **S(2, "conditions", 0, kind=1094, zone=0, count=0x0001, count_compare=1),
            **S(2, "selects", 0, zone="0x5f000e")},
    "_note": "hidden, granted by #1 (88 amount 2): [AUTO](VC) [SB1] when your opponent places a guardian = our event 1960 (gc1.c: "
             "428 re-fired to the attacker: your opponent puts a card on GC during the battle THIS unit attacked; the Super's 466 "
             "is the exe's FightActMoveGuardian = intercepts only), you may pay: reveal "
             "three (8). Step 1 'if all of them are Dimensional Robo' (kind 6 on the revealed 0x1e0000 with filter 15 = none "
             "lacks part 127), up to one grade 3 of them to your hand. Step 2 'if you do' = condition 1094 (Add to hand results "
             ">= 1; their kind 19): choose one of your opponent's guardians (0x5f000e; the Super's 0xd000e took the vanguard "
             "too), retire it. Step 3 shuffle",
    "_close": "near: heard only in the battles this unit attacks (a guardian called against your rear-guard's attack is not "
              "heard); exact needs an event 'your opponent places a guardian' (428 re-fired to the other player's cards)"}

# ---- G-EB03/021 + S12 #0 Hack Deletor, Greigiil ----------------------------------------------------------------------------------
GREIGIIL_PLACED = {
    "from": "super:17448#0",
    "clear": ["steps[1].effects[1]", "steps[1].effects[2]"],
    "set": {**S(0, "costs", 0, filter_value=DELETOR),
            **S(1, "conditions", 0, filter=907, filter_value=2),
            **S(1, "effects", 0, target="0x2000e", action=905, amount=0, duration=4)},
    "_note": "[AUTO] [SB2 - cards with Deletor (part 406)] when this unit is placed on VC or RC (1 / 2), you may pay: +5000 until "
             "end of turn. Step 1 'if this unit is on your VC' (kind 5 on this unit, filter 907 = 2 VC; their filter 9 "
             "0x2000002), delete all of your opponent's vanguards (our 905, delete.c, as the importer maps it)",
    "_close": "exact"}

# ---- G-EB03/021 + S12 #1 / G-EB03/043 #1: retired for the effect or cost of your Deletor card ------------------------------------
RETIRED_BY_DELETOR = {"triggers[0].event": 199, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 2,
                      "triggers[0].filter_value": DELETOR}
GREIGIIL_RETIRED = {
    "from": "super:17448#1", "clear": ["steps[0].conditions[1]"],
    "set": {**RETIRED_BY_DELETOR,
            **S(0, "conditions", 0, zone="0x40001", kind=7, subject=0, subject_value=0, count=3, count_compare=2)},
    "_note": "[AUTO] 'when this unit is retired from RC for the effect or cost of your card with Deletor in its card name' = retail "
             "event 199 (this unit is retired, the source is your card: fired for effects AND costs, filter 2 = 406 on the "
             "source; their 144 + 802 count 9). 'If the number of cards in your hand is three or less' (kind 7 on 0x40001, <= 3): "
             "draw",
    "_close": "exact"}
ELINGE_RETIRED = {
    "from": "super:17470#1",
    "set": {**RETIRED_BY_DELETOR, "steps[0].conditions_count": 0},
    "_note": "[AUTO] 'when this unit is retired from RC for the effect or cost of your card with Deletor' = retail event 199 + "
             "filter 2 = 406 on the source (their 144 + 802 count 9); you may (select 0x10020) put this card into your soul (22 "
             "on 0x230000)",
    "_close": "exact"}

# ---- G-EB03/025 #0 Extreme Battler, Sever-temper ---------------------------------------------------------------------------------
SEVER_TEMPER = {
    "from": "super:17452#0", "clear": ["steps[0].effects[0]"],
    "set": {"keyword": 15, **NO_GB_COND,
            **N(0, selects=1),
            **S(0, "selects", 0, zone="0x210000", number=5),
            **S(1, "selects", 0, filters=1, filter=903, filter_value=0)},
    "_note": "[AUTO](RC) GB1 (keyword 15) when your drive check reveals a grade 3 (303, grade 3). Step 0 select 0 = this unit "
             "(mode 5, no prompt). Step 1 'choose one of your opponent's front row rear-guards (0x3000f) with power equal to or "
             "less than this unit's power' = our filter 903 (power <= select 0's first card; their 905 -16), retire it",
    "_close": "exact"}

# ---- G-EB03/071 #0 Star-vader, Vela Junior Dragon ----------------------------------------------------------------------------------
VELA_JUNIOR = {
    "from": "super:17498#0",
    "set": {**S(0, "effects", 0, action=281, amount=0)},
    "_note": "[AUTO](RC) when this unit attacks (3), if your opponent has two or more locked cards (kind 7 on 0x10065), your "
             "opponent (0x26000e) cannot call grade 0 cards from hand to GC until end of that battle (retail 281, amount = grade "
             "0, duration 2; their 914)",
    "_close": "exact"}


DAIBIRD_ACT = {
    "from": "super:17442#1",
    "set": {**S(0, "costs", 0, filter_value=26215)},
    "_note": "[ACT](VC) 1/Turn [turn a face-down card with the same card name as this unit (filter 1 = our id 26215; the SP twin "
             "26309 has the same name) from your G zone face up]: this unit gets the hidden AUTO row 2 (88 amount 2), as imported",
    "_close": "exact"}

ROWS = {
    "G-EB03/005": {1: VICTOR_END},
    "G-EB03/008": {0: DAINEXUS},
    "G-EB03/021": {0: GREIGIIL_PLACED, 1: GREIGIIL_RETIRED},
    "G-EB03/025": {0: SEVER_TEMPER},
    "G-EB03/043": {1: ELINGE_RETIRED},
    "G-EB03/071": {0: VELA_JUNIOR},
}
# G-EB03/015 (+ S09) is NOT shipped: the report has it as NEEDS (event "your opponent places a guardian" in any battle). The rows
# above (DAIBIRD_ACT + DAIBIRD_GRANTED on 1960) are the tested candidate; CANDIDATES holds them for the forced test.
HIDDEN = {}
CANDIDATES = {"G-EB03/015": ({1: DAIBIRD_ACT}, [None, None, DAIBIRD_GRANTED])}
TWINS = {"G-EB03/S01": "G-EB03/005", "G-EB03/S04": "G-EB03/008", "G-EB03/S12": "G-EB03/021"}
