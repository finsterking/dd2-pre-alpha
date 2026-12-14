"""g-gaps 2026-11-29 (helper h-bt1x): hand rows for the parked G-BT10 keys, as sets/g_bt10_raging_clash_of_the_blade_fangs/_data/
hand_encodings.py takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN by row number). Forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_bt10_20261129.py; status per key: g_bt10_raging_clash_of_the_blade_fangs_report.md.

Numbers used (the exe's own unless "ours"):
  events   173 this unit is rode upon, trigger filters / grade read the RIDER (retail D-BT09/075, D-BT11/094), 33 your OTHER unit
           {STAND}s by an ability, 145 your vanguard is placed by riding (event card = the OLD vanguard, grade compare on it),
           186 your G unit strides (DZ-BT06/FFR17), 426 your unit is placed on VC, 52 your unit is placed on RC, 11 end of the
           battle this unit attacked
  conds    1026 ours (dzbt10_e4.c): the event was caused by your vanguard's ability + filter pairs on that vanguard; 5 / 6 a
           card / no card of the query; 7 count; 28 this ability put a card into the deck; 1090 ours: this ability's Call
           results <cmp> N; 1094 ours (piece R, NEW_PIECES.md): this ability's results of one type <cmp> N
  filters  2 name part, 7 race, 8 header keyword (51 rush, 52 bloom), 18 grade >=, 907 ours: current position mask (0x7C = RC)
  zones    0x2E the event card, low 8 back row, low 0x4D same name as the triggering card (exe case 77), 0x1E the revealed
           cards, low 0xF7 ours (namesel.c): same name as ANY card chosen in select 0, 0x470002 face-up G zone
  numbers  954 ours: face-up cards in your G zone, 951 ours: face-up G zone cards named as this card, 958 + S ours: the cards
           condition 0 of step S finds
  actions  135 the target gets the power of the unit chosen in select 0 (retail), 88 AUTO grant, 17 stand, 6 Counter Charge
Name parts (ours, the importer's maps): 260 Blau, 459 Hyakki.  Races: 55 High Beast.
Filter 907 (ours, gc1.c) = current position mask. Header circles 4 / 5 = front-row RC / back-row RC (exe circle_check 0x140312ca0).
"""
BLAU, HYAKKI = 260, 459
HIGH_BEAST = 55
KW_RUSH, KW_BLOOM = 51, 52
RC_MASK = 0x7C
FRONT_MASK, BACK_MASK = 0x1A, 0x64                      # filter 907 bits: VC 1, BC 2, FL 3, FR 4, BL 5, BR 6
VG_PART = "BT05/014#0:steps[0].conditions[0]"          # kind 5 zone 0x20001 + name part: you have a vanguard with <part>


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def trig(i, event, join, **f):
    base = dict(join=join, scope=1, event=event, grade=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0)
    base.update(f)
    return at(f"triggers[{i}]", **base)


def cond(step, i, **f):
    base = dict(index=i, kind=0, zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, subject=0,
                subject_value=0, count=0, count_compare=0)
    base.update(f)
    return at(f"steps[{step}].conditions[{i}]", **base)


# their 699 = Generation Break: the row header already has keyword 15 / 16 (the game counts the face-up G units on VC + in the G
# zone); the importer's condition 7 on 0x470002 misses the G unit on VC, so it is cleared (kind 0)
GB = dict(kind=0, zone=0, count=0, count_compare=0)
CC1 = {**at("selects[0]", index=0, zone="0x70003", number="0x10001"), "selects_count": 1,
       **at("effects[0]", index=0, action=6, target="0x1b0000", amount=0)}          # retail Counter Charge shape


def in_step(k, fields):
    return {f"steps[{k}].{p}": v for p, v in fields.items()}


ROWS, HIDDEN = {}, {}      # HIDDEN: by ROW number on the card (None = keep the row that is there), as HIDDEN_OWN takes them

# ---- 022 #0 Vollmond Blaukluger: their event 173 IS the exe's event 173 --------------------------------------------------------
ROWS["G-BT10/022"] = {0: {
    "from": "super:15592#0",
    "set": {"triggers[0].filter_value": BLAU},
    "_note": "Super row 15592#0 as it is (LB4 = keyword 26 1/4, may CB1): event 173 = the exe's own 'this unit is rode upon' "
             "(retail D-BT09/075; the trigger filter reads the RIDER: name part 260 Blau); choose one of your vanguards "
             "(0x20001): +10000 until end of turn (1) and the AUTO of hidden row 2 (88 amount 2 = the card's existing hidden row "
             "'attacks a vanguard, three or more {STAND} rear-guards: no sentinels to GC', 144)"}}

# ---- 092 #0 Venus Blaukluger: their 499 sub 12 + 802 count 17 -> event 33 + our condition 1026 ------------------------------
ROWS["G-BT10/092"] = {0: {
    "from": "super:15753#0",
    "set": {**trig(0, 33, 1, filters=1, filter=907, filter_value=RC_MASK),
            "steps[0].conditions_count": 1,
            **cond(0, 0, kind=1026, filters=1, filter=2, filter_value=BLAU)},
    "_note": "Super row 15753#0 (RC, GB1 = keyword 15, 1/turn = flags 1): 'when your other rear-guard {STAND}s' = event 33 (your "
             "OTHER unit stands by an ability; trigger filter 907 = 0x7C: it is on an RC); 'due to the effect of your vanguard "
             "with Blau' = condition 1026 (by your vanguard's ability, filter pair 2 = 260 on that vanguard); {STAND} this unit "
             "(17), +3000 until end of turn (1)"}}

# ---- 038 #0 Uranus Blaukluger: 'by riding or Stride from a grade 3' = events 145 (grade 3) + 186 ---------------------------
ROWS["G-BT10/038"] = {0: {
    "from": "super:15700#0",
    "entries": {"steps[0].conditions[0]": VG_PART},
    "set": {**trig(0, 145 | (5 << 16), 2, grade=3), **trig(1, 186, 2),
            "steps[0].conditions_count": 2, "steps[0].conditions[0].filter_value": BLAU,
            "steps[0].conditions[0].count_compare": 0x20000,
            **cond(0, 1, kind=5, zone="0x360006", filters=1, filter=2, filter_value=BLAU)},
    "_note": "Super row 15700#0 (RC): their 499 sub 19 = two retail triggers: 145 (your vanguard is placed by riding; the event "
             "card is the OLD vanguard, trigger grade == 3 = 'from a grade 3 unit') and 186 (your G unit strides: a Stride is "
             "only possible on a grade 3 or greater vanguard); 'your unit with Blau' = condition 5: you have a vanguard with "
             "name part 260 (after a ride) OR (count_compare 0x20000 = the OR join) condition 5 on 0x360006: your heart has name part "
             "260 (after a Stride the G unit has its heart's name). Effects as theirs: +5000 until end of turn (1), "
             "the AUTO of hidden row 1 (88 amount 1 = the card's existing hidden row)",
    "_close": "near: a Stride over a grade 4 heart (does not exist in this pool) would also count"}}

# ---- 103 #0 Maiden of Cucumber: their 499 sub 14 -> events 426 + 52; 'same name as the placed unit' = zone low 0x4D -----------
_BLOOM_G1 = dict(filters=2, filter=8, filter_value=KW_BLOOM, filter2=18, filter2_value=1)
ROWS["G-BT10/103"] = {0: {
    "from": "super:15739#1",                               # a clean header (RC, 'you may pay'); the steps are 15763#0's
    "steps": {"0": "super:15763#0:0", "1": "super:15763#0:1", "2": "super:15763#0:2"},
    "clear": ["steps[0].effects[0]"],
    "set": {"kind": 2, "circle_count": 1, "circle": 2, "flags": "0x10000", "keyword": 0, "steps": 3,
            **trig(0, 426, 2, **_BLOOM_G1), **trig(1, 52, 2, **_BLOOM_G1),
            "steps[0].effects_count": 0,
            "steps[1].selects[0].zone": "0x6004d",
            "steps[2].conditions_count": 1, **cond(2, 0, kind=28)},
    "_note": "Super row 15763#0 on a clean header (their third trigger filter slot held the carrier): triggers 426 (your unit "
             "is placed on VC) and 52 (on RC), each with filter 8 = 52 (bloom) AND 18 = 1 (grade 1 or greater); cost CB1; "
             "choose up to one drop card with the same name as the triggering card (zone low 0x4D, exe case 77) and put it on "
             "the bottom of your deck (41); if this ability put a card into the deck (condition 28): +3000 until end of turn"}}

# ---- 096 #1 Petit Ace: 'that unit' = our filter 913 IS; + this unit's power = retail 135 -------------------------------------
ROWS["G-BT10/096"] = {1: {
    "from": "super:15757#1",
    "set": {"steps[1].selects[1].filter": 913, "steps[1].selects[1].filter_value": 0x100,
            "steps[1].selects[1].number": 1,
            "steps[1].effects[0].cond_filter": 8, "steps[1].effects[0].cond_filter_value": KW_RUSH},
    "_note": "Super row 15757#1 (ACT RC, GB1 = keyword 15, CB1 + {REST} this unit): step 0 choose one of your rear-guards, "
             "{STAND} it (17); step 1 select 0 = this unit, select 1 = the unit chosen in step 0 (filter 913 value 0x100 = IS a "
             "card of the previous select 0; number 1 = all of them, no prompt); if select 1's unit has rush (entry condition 5 "
             "+ filter 8 = 51) it gets the power of select 0's unit = this unit (retail action 135) until end of turn; retire "
             "this unit (15)"}}

# ---- 077 #1 Stealth Dragon, Katonslayer: 'placed on the same row as this unit' = one row per row of the board ---------------
_KATON_SETS = {"steps[0].conditions_count": 1, **in_step(0, CC1)}
ROWS["G-BT10/077"] = {1: {
    "from": "super:15739#1",
    "set": {"circle": 4, **trig(0, 52, 2, filters=1, filter=2, filter_value=HYAKKI),
            **trig(1, 426, 2, filters=1, filter=2, filter_value=HYAKKI),
            **cond(0, 0, kind=5, zone="0x2e0000", filters=1, filter=907, filter_value=FRONT_MASK), **_KATON_SETS},
    "_note": "Super row 15739#1, FRONT row half (header circle 4 = front-row RC): your unit with Hyakki (part 459) is placed on "
             "RC (52) or VC (426) and the event card is in the front row (condition 5 on 0x2E0000 + our filter 907 = 0x1A: VC, FL, FR); cost: this unit into "
             "your soul + a drop card to the deck bottom; Counter Charge 1 in the retail shape. The BACK row half is the "
             "always-on hidden row below (kind 2, not granted)"}}
HIDDEN["G-BT10/077"] = [None, None, {
    "from": "super:15739#1",
    "set": {"circle": 5, **trig(0, 52, 1, filters=1, filter=2, filter_value=HYAKKI),
            **cond(0, 0, kind=5, zone="0x2e0000", filters=1, filter=907, filter_value=BACK_MASK), **_KATON_SETS},
    "_note": "ALWAYS ON (kind 2, no grant), the BACK row half of #1 (header circle 5 = back-row RC): your unit with Hyakki is "
             "placed on RC (52) and the event card is in the back row (condition 5 on 0x2E0000 + filter 907 = 0x64: BC, BL, BR); same cost and Counter Charge"}]

# ---- 004 / S02 #1 Garmore: their 905 on the revealed zone = number 958 + S ------------------------------------------------
GARMORE = {
    "from": "super:15574#1",
    "steps": {"1": "super:15574#1:2"},
    "clear": ["steps[2]"],
    "set": {"steps": 2, **at("steps[0].conditions[0]", **GB), "steps[0].conditions_count": 0,
            "steps[1].conditions_count": 1,
            **cond(1, 0, kind=7, zone="0x1e0000", filters=1, filter=7, filter_value=HIGH_BEAST, count=0, count_compare=1),
            "steps[1].selects[0].number": ((958 + 1) << 16) | 1},
    "_note": "Super row 15574#1 (ACT VC 1/turn, GB2 = header keyword 16, cost: a drop card to the deck bottom): "
             "step 0 reveal six (8); step 1 (their step 2; their 905 helper step dropped): condition 0 = an always-true count "
             "of the revealed <<High Beast>> (zone 0x1E0000, filter 7 = 55), the select takes number 959 (= what condition 0 "
             "of step 1 finds) of your units: +4000 until end of turn (1); four or more chosen: this unit critical +1 (3); "
             "shuffle (12)"}
ROWS["G-BT10/004"] = {1: GARMORE}

# ---- 010 / S08 #1 Selfina: counts 954 / 951, 'same name as those units' = zone low 0xF7, 'called two or more' = 1090 ------
SELFINA = {
    "from": "super:15580#1",
    "clear": ["steps[0].effects[0]", "steps[0].effects[1]"],
    "set": {"steps[0].effects_count": 0,
            "steps[1].selects[0].number": (954 << 16) | 1,
            "steps[2].selects[0].zone": "0x500f7", "steps[2].selects[0].filters": 0, "steps[2].selects[0].filter": 0,
            "steps[2].selects[0].filter_value": 0, "steps[2].selects[0].number": (951 << 16) | 2,
            **cond(3, 0, kind=1090, count=2, count_compare=1)},
    "_note": "Super row 15580#1 (ACT VC 1/turn, CB1 + a face-down G card face up): step 1 choose as many rear-guards as "
             "face-up cards in your G zone (number 954): +2000 until end of turn; step 2 search the deck for up to as many "
             "cards as face-up G zone cards named as this card (number 951) with the same name as ANY unit chosen in step 1 "
             "(zone low 0xF7), call them to separate RC (4), shuffle (12); step 3 two or more called (1090): critical +1"}
ROWS["G-BT10/010"] = {1: SELFINA}

# ---- 002 #1 Favorite Champ, Victor: 'stood three or more' / 'discarded three' = piece R ------------------------------------
_STOOD3 = dict(kind=1094, count=0x1303, count_compare=1)             # three or more Stand results (type 0x13)
_DISC3 = dict(kind=1094, count=0x0204, count_compare=1)              # four Discard results (type 2): the cost's one + three
ROWS["G-BT10/002"] = {1: {
    "from": "super:15571#1",
    "steps": {"2": "super:15571#1:3", "3": "super:15571#1:4", "4": "super:15571#1:4"},
    "clear": ["steps[0].effects[0]", "steps[3].effects[1]", "steps[3].effects[2]", "steps[4].effects[0]"],
    "set": {"steps": 5, **at("steps[0].conditions[0]", **GB), "steps[0].conditions_count": 0, "steps[0].effects_count": 0,
            "steps[1].selects[0].number": (954 << 16) | 1, "steps[1].selects[0].chooser": 256,
            **cond(2, 0, **_STOOD3), "steps[2].selects[0].number": "0x30001", "steps[2].selects[0].chooser": 256,
            **cond(3, 0, **_DISC3), **in_step(3, CC1), "steps[3].effects_count": 1,
            **cond(4, 0, **_DISC3), "steps[4].effects_count": 2,
            **at("steps[4].effects[0]", index=0, target="0x210000", action=17, amount=0, duration=0),
            **at("steps[4].effects[1]", index=1, target="0x210000", action=23, amount=-2, duration=1)},
    "_note": "Super row 15571#1 (AUTO VC, GB2 = header keyword 16, end of the battle this unit attacked = event 11, may CB2 + discard a card): "
             "step 1 choose up to as many rear-guards as face-up G zone cards (number 954), {STAND} them (17); step 2 if this "
             "ability stood three or more (1094 count 0x1303): choose up to three hand cards, discard them (27); step 3 if four "
             "cards were discarded by this ability (1094 count 0x0204: the cost's card + the three): Counter Charge 1 (retail "
             "shape, alone in its step); step 4 same condition: {STAND} this unit (17), drive -2 until end of turn (23)",
    "_close": "near: 'choose three, you may discard them' is 'discard up to three' (one or two discarded: nothing more happens)"}}

TWINS = {"G-BT10/S02": "G-BT10/004", "G-BT10/S08": "G-BT10/010"}
