"""g-gaps 2026-11-29 (helper h-bt1x): hand rows for the parked G-BT11 keys, as sets/g_bt11_demonic_advent/_data/hand_encodings.py
takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN by row number). Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_bt11_20261129.py;
status per key: g_bt11_demonic_advent_report.md.

Numbers used (the exe's own unless "ours"):
  events   6 this unit is placed on GC, 12 this unit attacks a vanguard, 186 your G unit Strides (event card = the G unit),
           346 your rear-guard becomes {REST} (FightActRest), 181 your unit {STAND}s by your card's effect
  conds    5 a card of the query exists; 125 the event was caused by your card's ability (record type 5 flags 9)
  zones    0x2002C your vanguard is the attacked unit, 0x20000E the attacker (the opponent's), 0x2E0006 the event card other
           than this card (query low 6, as BT13/009), 0x2E0000 the event card, 0x80001 your soul, 0x10019 both players' units
  filters  2 name part, 8 has a row with header keyword (54 = the blazing marker row, 69 = revelation), 907 ours: current
           position mask (2 = VC), 917 ours (gc1.c gfix): in the same column as the event card, either side
  actions  918 ours: stat x count (amount 1 power / 2 shield / 7 Soul Charge; cond_count = number, or its cond zone),
           1944 ours (gc1.c): + the original power of select 0's first card, 5 draw, 1 power
  numbers  966 ours (P6): your opponent's open RCs, 968 ours (P6): your opponent's open BACK-row RCs
Header keyword 15 / 16 = Generation Break 1 / 2 (replaces their condition 699). Name parts (ours): 250 Amon, 418 Dragonic
Blademaster.
"""
AMON, DRAGONIC_BLADEMASTER = 250, 418
KW_BLAZING, KW_REVELATION = 54, 69


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def cond(step, i, **f):
    base = dict(index=i, kind=0, zone=0, filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0, subject=0,
                subject_value=0, count=0, count_compare=0)
    base.update(f)
    return at(f"steps[{step}].conditions[{i}]", **base)


def eff(step, i, **f):
    base = dict(index=i, cond_zone=0, cond_filters=0, cond_filter=0, cond_filter_value=0, cond_kind=0, cond_count=0, target=0,
                action=0, amount=0, amount2=0, replace=0, replace_value=0, duration=0, while_value=0)
    base.update(f)
    return at(f"steps[{step}].effects[{i}]", **base)


ROWS, HIDDEN = {}, {}

# ---- 033 / S29 #1 Abd Salam: SHIELD +10000 per opponent's open RC = 918 shield x number 966 ---------------------------------
ROWS["G-BT11/033"] = {1: {
    "from": "super:16194#1",
    "set": {**cond(0, 1, kind=5, zone="0x20000e", filters=1, filter=907, filter_value=2),
            **eff(0, 0, target="0x210000", action=918, amount=2, amount2=10000, cond_count=966, duration=2)},
    "_note": "Super row 16194#1: AUTO, placed on GC (6), may pay CB1 (0x10001); 'during the battle that your vanguard was "
             "attacked' = condition 5 on 0x2002C (your vanguard is the attacked unit); 'by your opponent's vanguard' = condition "
             "5 on 0x20000E (the attacker) + our filter 907 = 2 (on VC; their filter 9 0x2000002); SHIELD +10000 until end of "
             "that battle (duration 2) for each of your opponent's open RC = 918 stat 2, amount2 10000, number 966 (P6)"}}

# ---- 034 / S30 #1 Mbudi: draw + 2000 per opponent's open RC --------------------------------------------------------------
ROWS["G-BT11/034"] = {1: {
    "from": "super:16195#1",
    "clear": ["steps[0].conditions[1]"],
    "set": {"keyword": 16, "steps[0].conditions_count": 1,
            **cond(0, 0, kind=5, zone="0x20001", filters=2, filter=2, filter_value=DRAGONIC_BLADEMASTER, filter2=8,
                   filter2_value=KW_BLAZING),
            **eff(0, 1, target="0x210000", action=918, amount=1, amount2=2000, cond_count=966, duration=2)},
    "_note": "Super row 16195#1: AUTO RC, this unit attacks a vanguard (12), GB2 = header keyword 16 (their 699 dropped), "
             "'a blazing vanguard with Blademaster' = condition 5 on your vanguard (0x20001) with name part 418 AND filter 8 = 54 "
             "(the blazing marker row); may pay CB1: draw 1 (5); +2000 until end of that battle for each of your opponent's "
             "open RC (918 power, number 966)",
    "_close": "near: 'Blademaster' is read as name part 418 'Dragonic Blademaster' (every Blademaster vanguard of the pool "
              "carries it: test Mbudi.test_pool_blademasters)"}}

# ---- 064 #2 Jaugo: CONT +2000 per opponent's open back-row RC --------------------------------------------------------------
ROWS["G-BT11/064"] = {2: {
    "from": "super:16339#2",
    "clear": ["steps[0].conditions[1]"],
    "set": {"keyword": 15, "steps[0].conditions_count": 1,
            **cond(0, 0, kind=5, zone="0x20001", filters=1, filter=8, filter_value=KW_BLAZING),
            **eff(0, 0, target="0x210000", action=918, amount=1, amount2=2000, cond_count=968)},
    "_note": "Super row 16339#2: CONT VC/RC, GB1 = header keyword 15 (their 699 dropped), your vanguard is blazing = condition "
             "5 on 0x20001 + filter 8 = 54; +2000 for each of your opponent's open back-row RC = 918 power, number 968 (P6)"}}

# ---- 040 #1 Agares: Soul Charge as many as the soul = 918 stat 7 counting the soul ----------------------------------------
ROWS["G-BT11/040"] = {1: {
    "from": "super:16315#1",
    "clear": ["steps[1]"],
    "set": {"steps": 1, "triggers[0].filter": 2, "triggers[0].filter_value": AMON,
            **eff(0, 0, target=1, action=918, amount=7, amount2=1, cond_zone="0x80001")},
    "_note": "Super row 16315#1: AUTO VC, your G unit Strides (186) and it has Amon in its name (trigger filter 2 = 250 on the "
             "event card = the G unit; their 0x20000221 = ORIGINAL-name part 545), may pay CB1: Soul Charge once for each card "
             "in your soul (918 stat 7, amount2 1, counting the cond zone 0x80001 = your soul once, at resolution; their 938 + "
             "step 1 merged)",
    "_close": "near: reads the G unit's current name, not its original name (differs only if a card gives the G unit another "
              "name; none in the pool)"}}

# ---- 029 / S35 #1 Ninnil: your other rear-guard rests by your card -> + its original power ---------------------------------
ROWS["G-BT11/029"] = {1: {
    "from": "super:16190#1",
    "clear": ["steps[0].effects[1]"],
    "set": {"keyword": 15, "triggers[0].event": 346, "triggers[0].grade": 0, "triggers[0].filters": 0,
            "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            "steps[0].conditions_count": 3,
            **cond(0, 0, kind=125),
            **cond(0, 1, kind=5, zone="0x20001", filters=1, filter=8, filter_value=KW_REVELATION),
            **cond(0, 2, kind=5, zone="0x2e0006"),
            "steps[0].selects_count": 1, **at("steps[0].selects[0]", index=0, zone="0x2e0000", number=5, chooser=0),
            "steps[0].effects_count": 1,
            **eff(0, 0, target="0x210000", action=1944, duration=1)},
    "_note": "Super row 16190#1: AUTO RC, GB1 = header keyword 15; 'your other rear-guard {REST} due to the effect of your card' "
             "= event 346 (your rear-guard becomes rest) + condition 125 (caused by your card's ability) + condition 5 on "
             "0x2E0006 (the event card, other than this card: query low 6) (decode B sub-event 28); 'a vanguard with the "
             "revelation ability' = condition 5 on 0x20001 + filter 8 = 69; may pay CB1; select 0 = the event card (mode 5, no "
             "prompt), this unit + its ORIGINAL power until end of turn (our 1944; their 983 + 1)"}}

# ---- 083 #0 Daruma Collapse: a unit stands by an effect in your turn -> units in its column +2000, draw ---------------------
ROWS["G-BT11/083"] = {0: {
    "from": "super:16358#0",
    "set": {"keyword": 15, "triggers[0].event": 181, "triggers[0].grade": 0, "triggers[0].filters": 0,
            "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            "steps[0].conditions_count": 1, **cond(0, 0, kind=1011),
            "steps[0].selects[0].filter": 917, "steps[0].selects[0].filter_value": 0},
    "_note": "Super row 16358#0: AUTO RC, GB1 = header keyword 15 (their 699 dropped), cost retire this unit (0x10007 on 0x21); "
             "trigger = retail 181 (your unit {STAND}s by your card's effect) + our condition 1011 (it is your turn); choose any "
             "number (-65535) of both players' units (0x10019) in the same column as the event card (our filter 917, either "
             "side; their 0x16000003): +2000 until end of turn; step 1 one or more chosen (5 on 0x1B0000): draw 1",
    "_close": "exact for the pool: the text also counts an opponent's unit, or a stand by the opponent's card, but no card "
              "stands an opponent's unit (g-gaps-7 scan 2026-11-30, action 17 on opponent lows / chosen opponent units: 0)"}}

TWINS = {"G-BT11/S29": "G-BT11/033", "G-BT11/S30": "G-BT11/034", "G-BT11/S35": "G-BT11/029"}
