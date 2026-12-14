"""g-gaps 2026-11-29 (helper h-eb): hand rows for the parked G-EB02 keys, as sets/g_eb02_the_awakening_zoo/_data/
hand_encodings.py takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN rows by ROW number). Forced tests:
bench_ggaps/vgsim/tests/test_g_gaps_eb02_20261129.py; status per key: g_eb02_the_awakening_zoo_report.md.

Every spec sets by itself each field the importer's `_flagged` remap of its Super row touches, so the row is the same with or
without hand_encodings._with_remaps (the test builds both and compares the bytes).

Numbers used (the exe's own, or ours already in the add-on engine / listed in rows/NEW_PIECES.md):
  events   9 beginning of your ride phase, 186 your G unit Strides, 145 your vanguard is placed by riding (event card = the OLD
           vanguard, the trigger's grade compares it), 428 your card is put on GC by you, 21 end of the battle this unit boosted,
           35 end of turn (delayed rows), 1955 ours: this card is put into the G zone from VC (gc1.c)
  conds    5 / 6 / 7 selector has a card / none / count, 61 this ability's ReturnDeck results counted (retail), 6 on 0x100E4 Dark
           Device (ours, gc1.c), keyword 15 = Generation Break 1
  filters  8 has an ability with header keyword V (52 bloom, 66 success, 203 successful marker), 4 = 1 normal unit, 912 ours
           1 = {REST}, 907 ours position mask (0x7C = RC), 1 same name as card id V, 2 name part V (467 Honorary Professor)
  zones    low 2 face up, 3 face down, 0xE the opponent's, 0x1F same name as the last card chosen in select 0, 0x2E same name as
           your vanguard; high 0x5E RC + drop, 0x2B the boosted unit, 0x6B the unit(s) this ability called, 0x86 "that unit"
           (select 0 of the ability that scheduled the delayed row; retail BT07/003), 0x3F the cards action 174 remembered,
           0x26 a player; chooser 1 = the opponent chooses from THEIR side of the query (retail BT03/002#1), 256 = up to
  numbers  958 + S = the cards condition 0 of step S finds (gc1.c), select modes 1 choose, 2 call with a circle choice, 5 all
           of them, 15 N with the same card name, 27 N with different card names; place 5 = each to an RC in a different row
  actions  142 FaceChange (turn over), 6 Counter Charge, 7 Soul Charge, 41 to the deck bottom, 105 return to deck, 174 remember,
           65 schedule a delayed row, 15 retire, 281 cannot call grade == amount from hand to GC (retail BT02/017), 918 ours
           stat per count (5 = draw), 915 ours also regarded as select 0's first card, 1944 ours + original power of select 0's
           first card
"""
BLOOM, SUCCESS, SUCCESSFUL = 52, 66, 203
HONORARY_PROFESSOR = 467             # name part (declared by vintage_g_fc02; the Super's 749 / 787)
TIERNEY = 26021                      # filter 1 = the same card name as card id V (the SP twin 26112 has the same name)
RC_MASK = 0x7C


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def S(step, part, i, **f):
    """fields of one entry: part = conditions / costs / selects / effects"""
    return at(f"steps[{step}].{part}[{i}]", **f)


def N(step, **counts):
    return {f"steps[{step}].{k}_count": v for k, v in counts.items()}


NO_GB_COND = S(0, "conditions", 0, kind=0, count=0, count_compare=0)      # the Super's 699 slot (Generation Break = the keyword)
NO_TRIGGER_FILTER = {"triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                     "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}
CC1 = {"zone": "0x70003", "number": "0x10001"}                             # the retail Counter Charge: choose a face-down damage card


# ---- G-EB02/006 + S02 #1 Evil Governor, Darkface Gredora ---------------------------------------------------------------------
GREDORA_RIDE = {
    "from": "super:17175#1",
    "set": {"keyword": 15, **NO_GB_COND,
            **S(0, "selects", 0, zone="0x70002", filters=0, filter=0, filter_value=0, number="0x10001", chooser=1),
            **S(0, "effects", 0, target="0x1b0000", action=142),
            **S(1, "selects", 0, **CC1),
            **S(1, "effects", 0, target="0x1b0000", action=6, amount=0)},
    "_note": "[AUTO](VC) GB1 (keyword 15) [SB1] at the beginning of your ride phase (event 9), you may pay. Step 0 'your opponent "
             "chooses a face up card in his or her damage zone, turns it face down': chooser 1 = the opponent chooses from THEIR "
             "side, so the zone is 0x70002 (damage zone, face up; the Super's filter 9 0x28000003 on 0x7000e), 142 turns it over. "
             "Step 1 'you Counter-Charge 1': the retail shape, select a face-down damage card (0x70003) + action 6 (their 128)",
    "_close": "exact"}

# ---- G-EB02/009 + S05 #0 Ranunculus of Phantasmic Blue, Ahsha -------------------------------------------------------------------
AHSHA_RIDE = {
    "from": "super:17178#0",
    "steps": {"0": "super:17178#0:1", "1": "super:17178#0:2", "2": "super:17178#0:3"},
    "set": {"steps": 3, **N(0, selects=2, effects=2),
            **S(0, "selects", 0, zone="0x30001", number="0x10001", chooser=256),
            **S(0, "selects", 1, zone="0x60001", number="0x10001", chooser=256),
            **S(0, "effects", 0, target="0x1b0000", action=41),
            **S(0, "effects", 1, target="0x1c0000", action=41),
            **S(1, "conditions", 0, kind=61, zone=0, subject_value=0, count=2, count_compare=5),
            **S(2, "conditions", 0, kind=61, zone=0, subject_value=0, count=2, count_compare=5)},
    "_note": "[AUTO](VC) at the beginning of your ride phase (event 9). Step 0 'choose up to one card each from your circle other "
             "than VC and your drop zone, put them on the bottom of your deck': two selects of the one step (0x30001 your "
             "rear-guards, 0x60001 your drop zone, each up to one: their 905 -7 mask 0x408 'one each') + 41 on select 0 and on "
             "select 1. Step 1 'if you put two cards, draw a card' and step 2 'choose up to one card from your hand, call it': "
             "retail condition 61 = this ability's ReturnDeck results == 2 (their 808 subject 41)",
    "_close": "near: 'your circle other than VC' is read as your rear-guards (a locked card of yours cannot be chosen)"}

# ---- G-EB02/009 + S05 #1 -------------------------------------------------------------------------------------------------------
AHSHA_STRIDE = {
    "from": "super:17178#1", "clear": ["steps[1].conditions[1]"],
    "set": {**S(0, "selects", 0, filter=8, filter_value=BLOOM),
            **N(1, conditions=1, selects=1, effects=2),
            **S(1, "conditions", 0, kind=7, zone="0x1001f", subject_value=0, count=2, count_compare=1),
            **S(1, "selects", 0, **CC1),
            **S(1, "effects", 0, target="0x1b0000", action=6, amount=0),
            **S(1, "effects", 1, target=1, action=7, amount=1)},
    "_note": "[AUTO](VC) [CB1] when your G unit Strides (186), you may pay. Step 0: search your deck for up to one normal unit (4 = "
             "1) with the bloom ability (8 = 52), call it (4), shuffle (12). Step 1 'if the number of your units with the same "
             "card name as that unit is two or more': kind 7 on 0x1001f = your units named as the last card chosen in select 0 "
             "(the called card; their filter 9 0x29010000), count 2 or more; then CC1 (select 0x70003 + 6) / SC1 (7)",
    "_close": "exact"}

# ---- G-EB02/023 #1 Master Swordsman Mutant Deity, Anguish Sword ----------------------------------------------------------------
ANGUISH_SWORD = {
    "from": "super:17192#1", "clear": ["steps[0].effects[0]"],
    "set": {**S(0, "conditions", 0, kind=6, zone="0x100E4", count=0, count_compare=0),
            **N(1, conditions=1),
            **S(1, "conditions", 0, kind=7, zone="0x1000e", filters=1, filter=912, filter_value=1, count=0, count_compare=1),
            **S(1, "selects", 0, number=hex((959 << 16) | 1)),
            **N(2, selects=1, effects=2),
            **S(2, "selects", 0, **CC1),
            **S(2, "effects", 1, target="0x1b0000", action=6, amount=0)},
    "_note": "[ACT](VC) 1/Turn Dark Device (condition 6 on 0x100E4) [CB1]. Step 1 'choose up to the same number of your units as "
             "the number of your opponent's {REST} units': select count = number 959 (958 + step 1 = the cards condition 0 of "
             "step 1 finds: the opponent's units 0x1000e with filter 912 = 1 {REST}; an always-true kind 7, count 0), up to, "
             "+4000 until end of turn. Step 2 'if you chose three or more cards' (kind 7 on 0x1b0000, 3 or more): draw, CC1 "
             "(select 0x70003 + 6; their 905 count and 'target 1 action 6')",
    "_close": "exact"}

# ---- G-EB02/033 #1 Bootcamp Cymric ---------------------------------------------------------------------------------------------
CYMRIC = {
    "from": "super:17202#1",
    "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
            **N(0, conditions=1),
            **S(0, "conditions", 0, zone="0x20001", filters=1, filter=2, filter_value=HONORARY_PROFESSOR, kind=5)},
    "_note": "[AUTO](Drop zone, circle 9) [CB1] 'when your unit with Honorary Professor in its card name is placed on VC by riding "
             "from a grade 3 unit': retail event 145 (event 0x50091, grade 3: the event card is the OLD vanguard, grade == 3); "
             "the rider's name is a step condition (kind 5, your vanguard 0x20001, name part 467; a trigger filter would test the "
             "old vanguard). You may pay: this card (0x230000) returns to your hand (10)",
    "_close": "exact"}

# ---- G-EB02/037 #1 Sacred Tree Dragon, Breakweather Dragon ---------------------------------------------------------------------
BREAKWEATHER = {
    "from": "super:17206#1",
    "steps": {"0": "super:17206#1:1", "1": "super:17206#1:2"},
    "set": {"steps": 2, "circle_count": 1, "circle": 23, "triggers[0].event": 1955, **NO_TRIGGER_FILTER,
            **S(0, "selects", 0, zone="0x5E0001", filters=1, filter=4, filter_value=1),
            **S(1, "conditions", 0, kind=61, zone=0, subject_value=0, count=5, count_compare=1),
            **N(1, selects=1, effects=3),
            **S(1, "selects", 0, **CC1),
            **S(1, "effects", 1, target="0x1b0000", action=6, amount=0),
            **S(1, "effects", 2, target=1, action=7, amount=1)},
    "_note": "[AUTO] 'when this unit is put into G zone from VC' = our event 1955 on circle 23 (the Super row's 0x2FC sub 9 is a "
             "data slip). Step 0 'choose any number of normal units with different card names from your RC and drop zone, return "
             "them to your deck, shuffle': select on zone high 0x5E (RC + drop; their 905 -7 mask 40) + filter 4 = 1, mode 27 "
             "(different card names), up to; 105 + 12. Step 1 'if you returned five or more cards' = retail condition 61 "
             "(ReturnDeck results >= 5; their kind 51): draw, CC1 (select 0x70003 + 6), SC1 (7)",
    "_close": "exact"}

# ---- G-EB02/041 #1 Repeated Cultivation Maiden, Leslie --------------------------------------------------------------------------
LESLIE = {
    "from": "super:17210#1", "clear": ["steps[0].effects[0]"],
    "set": {"keyword": 15, **NO_GB_COND,
            # card-fixer 2026-12-06 (alpha B1/B4): boosted-unit filter on triggers[0] (the exe never filters the 0x2B list); cond -> true
            **S(0, "conditions", 1, kind=0, zone=0, filters=0, filter=0, filter_value=0),
            "triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": BLOOM,
            **N(0, selects=1),
            **S(0, "selects", 0, zone="0x2b0000", number=5),
            **S(1, "selects", 0, zone="0x5001f")},
    "_note": "[AUTO](RC) GB1 [SB2 & retire this unit] at the end of the battle this unit boosted (21) a unit with the bloom ability "
             "(kind 5 on the boosted unit 0x2b0000, filter 8 = 52), you may pay. 'Search your deck for up to one card with the "
             "same card name as the unit that was boosted': step 0 select = the boosted unit itself (0x2b0000, mode 5 all of "
             "them: no prompt), step 1 deck zone 0x5001f = the same name as the last card chosen in select 0 (their 905 -6); "
             "call it, shuffle",
    "_close": "exact"}

# ---- G-EB02/055 #1 Talented Rhinos ---------------------------------------------------------------------------------------------
RHINOS = {
    "from": "super:17224#1",
    "set": {"keyword": 15, **NO_GB_COND,
            **S(0, "conditions", 1, kind=7, zone="0x210000", filters=1, filter=8, filter_value=SUCCESSFUL, count=1, count_compare=1),
            **S(0, "effects", 1, target="0x26000e", action=281, amount=0, duration="0x20000")},
    "_note": "[CONT](RC) GB1 'if this unit is successful' (this unit 0x210000 has the marker row keyword 203): +4000 (1), and "
             "'your opponent cannot call grade 0 cards to GC from hand for the battle that this unit attacked' = retail 281 "
             "(status 150, grade == amount 0) on the opponent (0x26000e), CONT duration 0x20000 = during the battle this unit "
             "attacked (their 914)",
    "_close": "exact"}

# ---- G-EB02/057 #0 Matrix Code Zebra -------------------------------------------------------------------------------------------
ZEBRA = {
    "from": "super:17226#0",
    "set": {"keyword": 15, **NO_GB_COND,
            **S(2, "conditions", 0, filter=8, filter_value=SUCCESS),
            **N(2, selects=1, effects=1),
            **S(2, "selects", 0, zone="0x6b0000", number=5),
            **S(2, "effects", 0, target="0x210000", action=1944, amount=0, duration=1)},
    "_note": "[AUTO] GB1 when this unit is placed on RC (their event 19: from hand): look at the top card (9), you may call it "
             "(select the looked card, up to one, call). Step 2 'if you called a unit with the success ability' (kind 5 on the "
             "called unit 0x6b0000, filter 8 = 66): select 0 = the called unit (mode 5, no prompt), this unit gets + its original "
             "power until end of turn (our 1944; their 983 + 1). Step 3 shuffle",
    "_close": "exact"}

# ---- G-EB02/071 #0 Dragon Seed Spitter -----------------------------------------------------------------------------------------
SPITTER = {
    "from": "super:17240#0",
    "set": {**S(0, "effects", 0, target="0x210000", action=915, amount=0, duration=1),
            **S(1, "conditions", 0, zone="0x1002e", kind=7, count=3, count_compare=1)},
    "_note": "[ACT](RC) 1/Turn [CB1] choose one of your vanguards (select 0), this unit is also regarded as that card until end "
             "of turn (our 915; their 902). Step 1 'if the number of units with the same card name as your vanguard is three or "
             "more' (kind 7 on 0x1002e = your units named as your vanguard, 3 or more): this unit +5000 until end of turn",
    "_close": "exact"}
# 2026-12-11: the 915 part emptied (no select, action 0): gc1.c 915 crashes the game (status 119 with no name, user crash on
# G-BT06/021 Thuria; notes/sets/g_parked_abilities.json). Step 1's +5000 stays. Restore once an engine piece names that status.
SPITTER["set"].update({"steps[0].selects_count": 0, **S(0, "effects", 0, target=0, action=0, amount=0, duration=0)})
SPITTER["_close"] = ("INEXACT: this unit does not gain the vanguard's name (action 915 crashed the game; parked); the +5000 "
                     "exact")

# ---- G-EB02/002 #1 Poison Sickle Mutant Deity, Overwhelm ------------------------------------------------------------------------
OVERWHELM = {
    "from": "super:17171#1",
    "set": {**S(0, "effects", 0, target=1, action=918, amount=5, amount2=1, cond_zone="0x3000e", cond_filters=1, cond_filter=912,
                cond_filter_value=1, cond_kind=0),
            **S(1, "conditions", 0, filter=912, filter_value=1)},
    "_note": "[ACT](VC) 1/Turn [CB1 & turn a face-down G zone card face up]. Step 0 'draw up to the same number of cards as the "
             "number of your opponent's {REST} rear-guards': our 918 with stat 5 (draw), one per card of its own cond zone "
             "(0x3000e + filter 912 = 1; their 1300). Step 1 'if the number of your opponent's {REST} rear-guards is one or "
             "less' (kind 7, count 1, compare 2): this unit critical +1 (3) and drive +1 (23) until end of turn",
    "_close": "near: it draws exactly that number ('up to' is lost: you cannot choose to draw fewer)"}

# ---- G-EB02/021 + S12 #2 Seeding Maiden, Tierney -------------------------------------------------------------------------------
TIERNEY_BLOOM = {
    "from": "super:17190#2",
    "set": {"triggers[0].event": 428, "triggers[0].grade": 0, "triggers[0].filters": 1, "triggers[0].filter": 1,
            "triggers[0].filter_value": TIERNEY, "triggers[0].filter2": 0, "triggers[0].filter2_value": 0,
            **S(0, "selects", 0, filter=8, filter_value=BLOOM)},
    "_note": "Bloom (keyword 52) [AUTO](Drop zone, circle 9) [bind this card face up] 'when your unit with the same card name as "
             "this unit is placed on GC' = retail event 428 (your card is put on GC by you) + trigger filter 1 = this card's "
             "name (their timing 764 sub-event 16 + filter 9 0x2000080). You may pay: choose a card with the bloom ability (8 = "
             "52) from your drop zone, return it to your hand (10)",
    "_close": "exact"}

# ---- "at the end of that turn, retire that unit": the retail shape (BT07/003): the delayed row is scheduled on THIS unit (65 on
# 0x210000) and retires "that unit" = zone high 0x86, the unit(s) select 0 of the scheduling step chose. The Super rows schedule
# on the chosen unit and retire 0x210000, which is the vanguard when the scheduling card is on VC. --------------------------------
OCELOT_ATTACK = {       # G-EB02/008 + S04 #0
    "from": "super:17177#0",
    "set": {**S(0, "effects", 1, target="0x210000", action=65, amount=2)},
    "_note": "[AUTO](VC/RC) 1/Turn when this unit attacks (3): choose up to one of your other rear-guards (0x30006), +4000 until "
             "end of turn; 'at the end of that turn, retire that unit' = 65 on this unit, hidden row 2",
    "_close": "exact"}
OCELOT_ACT = {          # G-EB02/008 + S04 #1
    "from": "super:17177#1",
    "set": {"keyword": 15, **NO_GB_COND,
            **S(1, "conditions", 0, filter_value=425),
            **S(1, "effects", 1, target="0x210000", action=65, amount=3)},
    "_note": "[ACT](RC) 1/Turn GB1 [CB1] if you have a vanguard with Bigbelly (name part 425) in its card name: choose one of your "
             "other rear-guards, +4000 until end of turn; 'at the end of that turn, draw a card, and retire that unit' = 65 on "
             "this unit, hidden row 3",
    "_close": "exact"}
OCELOT_END_RETIRE = {   # hidden row 2
    "from": "super:17177#2",
    "set": {**S(0, "effects", 0, target="0x860000", action=15)},
    "_note": "hidden, scheduled by #0: at the end of the turn (35) retire that unit (0x86 = the unit #0 chose)"}
OCELOT_END_DRAW_RETIRE = {   # hidden row 3
    "from": "super:17177#3",
    "set": {**S(0, "effects", 1, target="0x860000", action=15)},
    "_note": "hidden, scheduled by #1: at the end of the turn (35) draw a card (5), retire that unit (0x86 = the unit #1 chose)"}

STATIONERY = {          # G-EB02/061 #1
    "from": "super:17230#1",
    "set": {**S(0, "selects", 0, filter=8, filter_value=SUCCESS),
            **S(0, "effects", 1, target="0x210000", action=65, amount=3)},
    "_note": "[ACT](RC) [CB1 & {REST} this unit] choose one of your rear-guards with the success ability (8 = 66), +4000 until end "
             "of turn; 'at the end of that turn, retire that unit' = 65 on this unit, hidden row 3",
    "_close": "exact"}
STATIONERY_END_RETIRE = {   # hidden row 3
    "from": "super:17230#3",
    "set": {**S(0, "effects", 0, target="0x860000", action=15)},
    "_note": "hidden, scheduled by #1: at the end of the turn (35) retire that unit (0x86 = the unit #1 chose)"}

BALAURL = {             # G-EB02/003 #1
    "from": "super:17172#1",
    "set": {**S(0, "effects", 1, action=918, cond_kind=0),
            **S(0, "effects", 2, target="0x210000", target_filters=0, target_filter=0, target_filter_value=0, action=65, amount=3)},
    "_note": "[ACT](VC) 1/Turn [SB1 & turn a face-down G zone card face up] choose all of the units in your front row (0x10007, "
             "mode 5): until end of turn they get the hidden AUTO row 2 (88) and +4000 for each face-up card in your G zone (our "
             "918 on cond zone 0x470002); 'at the end of that turn, retire those rear-guards' = 65 on this unit, hidden row 3",
    "_close": "exact"}
BALAURL_GRANTED = {     # hidden row 2
    "from": "super:17172#2",
    "_note": "hidden, granted by #1: [AUTO](VC/RC) 1/Turn when this unit's attack hits a vanguard (14), draw a card"}
BALAURL_END_RETIRE = {  # hidden row 3
    "from": "super:17172#3",
    "set": {**S(0, "effects", 0, target="0x860000", target_filters=1, target_filter=907, target_filter_value=RC_MASK, action=15)},
    "_note": "hidden, scheduled by #1: at the end of the turn (35) retire those units (0x86 = the units #1 chose) that are "
             "rear-guards (filter 907, mask 0x7C = on an RC): the vanguard stays"}

# ---- G-EB02/004 #1 Flower Princess of Four Seasons, Velhemina -------------------------------------------------------------------
VELHEMINA = {
    "from": "super:17173#1",
    "set": {"steps": 2,
            **S(0, "selects", 0, filter3=8, filter3_value=BLOOM, place=0, number="0x2000f", chooser=256),
            **N(0, effects=1),
            **S(0, "effects", 0, target="0x1b0000", action=174, amount=0),
            **N(1, selects=1, effects=2),
            **S(1, "selects", 0, zone="0x3F0000", place=5, number="0x20002", chooser=256),
            **S(1, "effects", 0, target="0x1b0000", action=4),
            **S(1, "effects", 1, target=1, action=12)},
    "_note": "[AUTO](VC) [CB1 & turn a face-down G zone card face up] when this unit attacks (3), you may pay. Step 0 'search your "
             "deck for up to two grade 2 or less (19) normal units (4 = 1) with the bloom ability (8 = 52) and the same card "
             "names': select mode 15 (N with the same card name), up to two, remembered (174). Step 1 'call them to separate RC "
             "on the front row and back row': select the remembered cards (zone high 0x3F, retail D-SS09/001) with the call "
             "mode 2 and place 5 (each to an RC in a different row), call (4); shuffle (12). The Super row called from a "
             "choose-mode select (no circle choice)",
    "_close": "exact"}


ROWS = {
    "G-EB02/002": {1: OVERWHELM},
    "G-EB02/003": {1: BALAURL},
    "G-EB02/004": {1: VELHEMINA},
    "G-EB02/006": {1: GREDORA_RIDE},
    "G-EB02/008": {0: OCELOT_ATTACK, 1: OCELOT_ACT},
    "G-EB02/009": {0: AHSHA_RIDE, 1: AHSHA_STRIDE},
    "G-EB02/021": {2: TIERNEY_BLOOM},
    "G-EB02/023": {1: ANGUISH_SWORD},
    "G-EB02/033": {1: CYMRIC},
    "G-EB02/037": {1: BREAKWEATHER},
    "G-EB02/041": {1: LESLIE},
    "G-EB02/055": {1: RHINOS},
    "G-EB02/057": {0: ZEBRA},
    "G-EB02/061": {1: STATIONERY},
    "G-EB02/071": {0: SPITTER},
}
# hidden rows by ROW number on the card (None = keep the row that is there), as HIDDEN_OWN takes them
HIDDEN = {
    "G-EB02/003": [None, None, BALAURL_GRANTED, BALAURL_END_RETIRE],
    "G-EB02/008": [None, None, OCELOT_END_RETIRE, OCELOT_END_DRAW_RETIRE],
    "G-EB02/061": [None, None, None, STATIONERY_END_RETIRE],
}
# SP twins: the same rows (and hidden rows) as the base card
TWINS = {"G-EB02/S02": "G-EB02/006", "G-EB02/S04": "G-EB02/008", "G-EB02/S05": "G-EB02/009", "G-EB02/S12": "G-EB02/021"}


# ---- G-EB02/016 + S09 #1 Honorary Professor, Chaverite --------------------------------------------------------------------------
CHAVERITE = {
    "from": "super:17185#1",
    "set": {"triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": HONORARY_PROFESSOR,
            # 2026-12-11: + step-0 condition "a card on your VC other than this card (the striding G unit) has Honorary
            # Professor in its ORIGINAL name" (kind 5 on 0x360006 + filter 33). The trigger's filter 2 also matches any G unit
            # on this heart (a heart gives its name), so every Stride onto Chaverite fired it; the exe's trigger filter table
            # stops at 0x1f (oracle.filter_type_used: 33 'past the table'), its select / condition query builds 33 (oracle)
            "steps[0].conditions_count": 1,
            **S(0, "conditions", 0, kind=5, zone="0x360006", filters=1, filter=33, filter_value=HONORARY_PROFESSOR, count=1,
                count_compare=1),
            **S(0, "selects", 0, filter=22, filter_value=3),
            **S(0, "effects", 0, target="0x1b0000", action=1963),
            **S(1, "conditions", 0, zone="0x360006", filters=1, filter=913, filter_value=0x100, kind=5)},
    "_note": "[AUTO](VC: this card is the heart) [CB1] when your G unit with Honorary Professor in its ORIGINAL card name Strides "
             "(186 + trigger filter 2 = part 467; no retail trigger uses filter 33 (original name), so the exe's trigger filter switch is not known to read it), you may pay: search your deck for up to one grade "
             "3 card (22 = 3), put it on your VC as a heart (our 1963, gunits.c; their 979), shuffle. Step 1 'if you put a card' "
             "(kind 5 on 0x360006 = the cards on your VC other than the G unit, filter 913 0x100 = IS the card chosen in select "
             "0): this card returns to your hand (10 on 0x230000)",
    "_close": "exact (step-0 condition: the striding G unit's ORIGINAL name, filter 33; was 'near': every G unit striding onto "
              "this heart has its name and fired it)"}

# ---- G-EB02/031 #1 Immortality Professor, Sankalpa ------------------------------------------------------------------------------
_OPEN_RC_4000 = dict(action=918, amount=1, amount2=4000, duration=2, cond_zone=0, cond_kind=0, cond_count=965)
SANKALPA = {
    "from": "super:17200#1",
    "set": {**S(0, "effects", 0, target="0x1b0000", **_OPEN_RC_4000),
            **S(0, "effects", 1, target="0x20001", **_OPEN_RC_4000),
            **S(1, "conditions", 0, filter=913, filter_value=0x100)},
    "_note": "[AUTO] [CB1] when this unit is placed on GC (6), you may pay: choose one of your rear-guards (select 0); it and your "
             "vanguard (0x20001) get +4000 until end of that battle for each of your open circles = our 918 (stat 1, amount2 "
             "4000) with cond_count 965 = your open RCs (gc1.c P6; their 912 0x2001). Step 1 'if the chosen rear-guard's power "
             "is 20000 or greater' (kind 5 on 0x30001, filter 913 0x100 = IS select 0's card AND filter 26 >= 20000): draw",
    "_close": "exact (the vanguard circle is never open, so 'your open circles' = your open RCs)"}

ROWS["G-EB02/016"] = {1: CHAVERITE}
ROWS["G-EB02/031"] = {1: SANKALPA}
TWINS["G-EB02/S09"] = "G-EB02/016"
