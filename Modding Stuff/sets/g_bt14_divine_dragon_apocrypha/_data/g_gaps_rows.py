"""g-gaps 2026-11-29 (helper h-bt14): hand rows for the parked G-BT14 keys, as sets/g_bt14_divine_dragon_apocrypha/_data/
hand_encodings.py takes them (OWN / HIDDEN_OWN). Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_bt14_20261129.py, status per
key: g_bt14_divine_dragon_apocrypha_report.md.

Every number is the exe's own or ours already in the add-on engine:
  events   191 this card is put into your soul by your card's ability during your turn (retail D-BT08/064), 128 this card is
           bound (D-LBT01/005), 28 an attack hits in the battle this unit boosted, 37 end of the battle your unit attacked a
           vanguard (D-BT02/002), 396 your rear-guard is retired by a card's ability (DZ-BT05/043: filter on the retired card),
           917 ours: your OTHER rear-guard is retired for the cost of your card (otherev.c), 199 / 34 this unit is retired by
           your card's effect / for the cost of your card (filter on the SOURCE card), 426 your unit is placed on VC
           (DZ-BT06/034), 1961 ours: this unit {REST}s while an ability of its owner resolves (gc1.c)
  conds    1011 it is your turn, 1000 / 1001 this turn's history (subject 70 PutSoul; flags 0x10 by a card's effect), 269 this
           card is your vanguard, 28 this ability put a card into the deck, 86 the selector's unit attacked N times this turn,
           7 on zone 0x470002 = Generation Break (face-up G cards)
  filters  8 has an ability with header keyword V (22 ritual, 55 darkness, 57 brave, 69 revelation, 21 dominate), 26 / 27 power
           >= / <=, 904 ours grade == select 0's first card + V, 907 ours position mask (2 = VC, 0x7C = RC), 913 ours value
           0x100 = IS a card chosen in select 0, 918 ours the resolving ability is your row with header keyword V
  zones    high 0x2B the boosted unit, 0x2E the event card, 0x1F the units this ability called, 0x6C the units you dominate
           (retail D-SS09/018#2), 0x30 drop + soul, 0x58 the cards this ability put into soul (retail D-PR/530, DZ-LBT01/002),
           0x25 the units being attacked; low 6 other than this card, 0x3F in the column of select 0's card, the other player's
  actions  281 cannot call grade == amount from hand to GC (retail BT02/017), 300 LostAutoAbility, 308 LostThisAbility
           (DZ-BT01/010#2), 132 ride as {STAND} (D-BT06/010), 79 CannotAttackVanguard (D-BT07/052), 347 power per PutSoul result
           of this ability, 290 dominate + 291 attack request (retail D-SS09/001#1), 13 cannot be hit
Name parts (ours): 416 Altmile, 58 Regalia.
"""
ALTMILE, REGALIA = 416, 58
KW_RITUAL, KW_DARKNESS, KW_BRAVE, KW_REVELATION, KW_DOMINATE = 22, 55, 57, 69, 21
RC_MASK, VC_MASK = 0x7C, 2
IS_SEL0 = 0x100                      # filter 913 value: IS one of the cards chosen in select 0
CALLED = "0x1f0000"                  # the units this ability called
JOTUN, AKRASIEL = 26421, 26425       # our card ids (filter 1 = the same name as card id V)


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


def gb(i=0, step=0):
    """Generation Break N on condition i: the Super's 699 (count N, compare 1 kept) = kind 7 on the face-up G cards"""
    return at(f"steps[{step}].conditions[{i}]", kind=7, zone="0x470002")


def darkness(i, step=0):
    """Darkness active (a card was put into your soul this turn): our condition 1000, history type 70 (as the built G-BT14 rows)"""
    return at(f"steps[{step}].conditions[{i}]", kind=1000, zone=0, subject=70)


NO_TRIGGER_FILTER = {"triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                     "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}


def trig(i, event, join=1, **f):
    return at(f"triggers[{i}]", event=event, join=join, scope=1, **f)


# ---- the event-499 timings that are retail events ------------------------------------------------------------------------------
# G-BT14/087#0 Revolting Bolt (their timing 780)
REVOLTING_BOLT = {
    "from": "super:17606#0", "clear": ["steps[0].conditions[1]", "steps[0].conditions[2]"],
    "set": {"triggers[0].event": 191, **NO_TRIGGER_FILTER,
            **at("steps[0].conditions[0]", zone="0x20001", filters=1, filter=8, filter_value=KW_DARKNESS, kind=5, count=0,
                 count_compare=0)},
    "_note": "'When this card is put into your soul due to effects of a card during your turn' = retail event 191 (your turn and "
             "'by your card's ability' are in the event: their conditions 369 and 1001 go); 'if you have a vanguard with the "
             "darkness ability' = kind 5 on 0x20001 + filter 8 = 55; 'choose one of your units, +4000 until end of turn' as the "
             "Super row",
    "_close": "near: 191 hears your own cards' abilities only (a card of your opponent putting it into your soul is not heard)"}

# G-BT14/095#1 Pulsar, Crash Monkey (their timing 781)
CRASH_MONKEY = {
    "from": "super:17614#1",
    "set": {"triggers[0].event": 128, **NO_TRIGGER_FILTER, **gb(0)},
    "_note": "'When this card is put into your bind zone' = retail event 128 (this card is bound); GB1; [CB1] you may pay: draw",
    "_close": "near: 128 does not look at the face (a face-down bind would trigger too; no G-era card binds this face down)"}

# G-BT14/055#1 Blinking Knight, Millius (their timing 783 + filter brave)
MILLIUS = {
    "from": "super:17574#1", "steps": {"2": "super:17574#1:1"},
    "clear": ["steps[1].effects[1]"],
    "set": {"triggers[0].event": 28, **NO_TRIGGER_FILTER,
            "steps[0].conditions_count": 1,
            # card-fixer 2026-12-06 (alpha B1/B4): boosted-unit filter on triggers[0] (the exe never filters the 0x2B list); cond -> true
            **at("steps[0].conditions[0]", zone=0, filters=0, filter=0, filter_value=0, kind=0),
            "triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": KW_BRAVE,
            **at("steps[1].selects[0]", filter_value=ALTMILE, number="0x10001"),
            **at("steps[1].effects[0]", target="0x1b0000", action=11), "steps[1].effects_count": 1,
            **at("steps[2].selects[0]", filter_value=ALTMILE, number="0x10001"),
            **at("steps[2].effects[0]", target="0x1b0000", action=22), "steps[2].effects_count": 1,
            **at("steps[3].effects[0]", target=1, action=12), "steps[3].effects_count": 1, "steps": 4},
    "_note": "'When an attack hits during the battle that this unit boosted' = retail event 28; 'a unit with the brave ability' = "
             "kind 5 on 0x2b0000 (the boosted unit) + filter 8 = 57; cost: this unit into your soul; look at ten (9); their 1032 "
             "by hand: up to one Altmile card (part 416) of the looked cards revealed into your hand (11), up to one more into "
             "your soul (22); shuffle (12)",
    "_close": "near: the two picks are separate 'up to one' choices (you may put the only revealed card into the soul instead "
              "of the hand)"}

# G-BT14/042#1 Stealth Rogue of Liquidation, Sadatsugu (their timing 786)
SADATSUGU = {
    "from": "super:17561#1",
    "set": {"triggers[0].event": 37, **NO_TRIGGER_FILTER, **gb(0), "steps[0].conditions_count": 2,
            **at("steps[0].conditions[1]", zone="0x2e0006", filters=1, filter=907, filter_value=RC_MASK, kind=5),
            **at("steps[0].effects[2]", target="0x260001", action=308, amount=0, duration=1)},
    "_note": "'At the end of the battle that your other rear-guard attacked the vanguard' = retail event 37 (your unit attacked "
             "a vanguard) + kind 5 on 0x2e0006 (the event card, other than this card) with filter 907 = 0x7C (on an RC); GB1; "
             "[CB1] you may pay: retire the unit that attacked (15 on 0x2e0000), draw (5), this unit loses this ability until "
             "end of turn (their 921 -1 = retail 308 LostThisAbility on your player card, as DZ-BT01/010#2)"}

# G-BT14/059#1 Dragwizard, Iucharba (their timing 788)
IUCHARBA = {
    "from": "super:17578#1",
    "set": {**trig(0, 396, join=2, grade=0, filters=1, filter=8, filter_value=KW_RITUAL),
            **trig(1, 917, join=2, filters=1, filter=8, filter_value=KW_RITUAL),
            **gb(0),
            "steps[0].selects_count": 1, **at("steps[0].selects[0]", zone="0x2e0006", number="0x10001", chooser=256),
            **at("steps[0].effects[0]", target="0x1b0000", action=22)},
    "_note": "'When your other rear-guard with the ritual ability is retired for the effect or cost of your card' = two "
             "triggers: retail 396 (your rear-guard is retired by a card's ability) and our 917 (your OTHER rear-guard is "
             "retired for the cost of your card), each with filter 8 = 22 on the retired card; 1/turn, GB1; 'you may put that "
             "retired card into your soul' = choose up to one of 0x2e0006 (the event card, not this card), 22",
    "_close": "near: 396 also hears an opponent's ability retiring your ritual rear-guard"}

# G-BT14/062#1 Dragwizard, Vicreau (their timing 789)
VICREAU = {
    "from": "super:17581#1",
    "set": {**trig(0, 199, join=2, grade=0, filters=1, filter=8, filter_value=KW_RITUAL),
            **trig(1, 34, join=2, filters=1, filter=8, filter_value=KW_RITUAL)},
    "_note": "'When this unit is retired from RC for the effect or cost of your card with the ritual ability' = two triggers, "
             "retail 199 (by your card's effect) and 34 (for the cost of your card), each with filter 8 = 22 on the SOURCE "
             "card; Ritual 3 (three grade 1 in the drop zone); cost: this card into your soul; Counter Charge 1 (128)"}

# ---- filter 9 forms ----------------------------------------------------------------------------------------------------------


def brave_7000(super_row, what):
    """G-BT14/029#0 Septgal / 031#0 Ascanius: their filter 0x69001B58 (power == 7000) = filters 26 and 27"""
    return {"from": super_row,
            "set": {"steps[0].costs[1].filter_value": ALTMILE,
                    **at("steps[0].selects[0]", filters=3, filter=8, filter_value=KW_BRAVE, filter2=26, filter2_value=7000,
                         filter3=27, filter3_value=7000)},
            "_note": what + "; cost part 2: reveal an Altmile card (part 416) from your hand; 'search your deck for up to one "
                            "{POWER}7000 card with the brave ability' = filter 8 = 57 and power >= 7000 (26) and <= 7000 (27); "
                            "call (4), shuffle (12)"}


SEPTGAL = brave_7000("super:17548#0", "placed on VC (1) or placed on RC from hand (19), [SB1 + reveal] you may pay")
ASCANIUS = brave_7000("super:17550#0", "placed on RC from hand (19), [CB1 + reveal] you may pay")

# G-BT14/010#2 (S05) Shiranui "Rinne" CONT: their 0x6A000000 "is dominated"
RINNE_CONT = {
    "from": "super:17529#2",
    "set": {**gb(0),
            **at("steps[0].effects[0]", target="0x6c0000", target_filters=0, target_filter=0, target_filter_value=0),
            **at("steps[0].effects[1]", target="0x6c0000", target_filters=0, target_filter=0, target_filter_value=0)},
    "_note": "[CONT](VC) GB3: 'all dominated units get +10000 / critical +1' = actions 1 / 3 on zone high 0x6C (the units you "
             "dominate, retail D-SS09/018#2's target)",
    "_close": "near: 0x6C holds the units YOU dominate (a unit your opponent dominates gets nothing; only Nubatama dominates)"}

# G-BT14/014#1 (S09) Chronojet Dragon Z: their 0x6C000001 "grade +1 than the card put"
CHRONOJET_Z = {
    "from": "super:17533#1",
    "set": {**at("steps[1].conditions[0]", kind=28, zone=0, subject_value=0, count=0, count_compare=0),
            **at("steps[1].selects[0]", zone="0x50089", filters=1, filter=7, filter_value=127, filter2=0, filter2_value=0,
                 grade_compare=5)},
    "_note": "your G unit Strides (186), [SB1] you may pay: choose up to one of any player's rear-guards (0x30019), bottom of "
             "the deck (41); 'if you put one card' = retail condition 28 (this ability put a card into the deck); 'search for "
             "up to one <Zodiac Time Beast> with grade +1 than the card put' = deck zone low 0x89 grade compare 5 (grade == 1 + "
             "the last card this ability chose: retail D-PR/676 Chronojet's order, same bottom-then-call shape) + race 34; "
             "call (4), shuffle (12)"}

# G-BT14/008#1 (S03) Dragfall, Luard: their 0x16000001 "in the same column as that unit"
DRAGFALL = {
    "from": "super:17527#1",
    "set": {**at("steps[1].conditions[0]", zone=CALLED, filters=1, filter=8, filter_value=KW_RITUAL, kind=5),
            **at("steps[1].selects[0]", zone="0x3003f", filters=0, filter=0, filter_value=0)},
    "_note": "your G unit Strides (186), [CB1] you may pay: search for up to one grade 1 or lower card (filter 19 = 1), call "
             "(4), shuffle (12); 'if that unit has the ritual ability' = kind 5 on 0x1f0000 (the unit this ability called) + "
             "filter 8 = 22; 'one of your opponent's rear-guards in the same column as that unit' = zone low 0x3F (in the "
             "column of the card chosen in select 0, the other player's); retire (15)"}

# ---- name by card id -----------------------------------------------------------------------------------------------------------


def jotun(card_id=JOTUN):
    """G-BT14/021#2 (S11) Regalia of Frost, Jotun: their name part 789 = the whole card name -> filter 1 + card id"""
    return {"from": "super:17540#2",
            "set": {**gb(0), **at("steps[0].conditions[1]", kind=1011, zone=0, count=0, count_compare=0),
                    "steps[0].conditions[2].filter_value": REGALIA,
                    **at("steps[0].selects[0]", filter=1, filter_value=card_id)},
            "_note": "GB1; 'When this card is put into the drop zone from your soul' (192) 'during your turn' (1011), 'if you "
                     "have a vanguard with Regalia' (kind 5, 0x20001, part 58); cost: bind this card; 'choose a Regalia of "
                     "Frost, Jotun from your drop zone, you may return it to your hand' = up to one card of 0x60001 with "
                     "filter 1 = this card's id (same name), 10"}


def akrasiel(card_id=AKRASIEL):
    """G-BT14/025#2 Akrasiel: their zone low 0x6A (drop or soul) + name part 781 = zone high 0x30 + filter 1 + card id"""
    return {"from": "super:17544#2",
            "set": {"circle": 9, "keyword": 16,
                    **at("steps[0].conditions[0]", kind=0, count=0, count_compare=0), **darkness(1),
                    **at("steps[0].costs[1]", zone="0x300082", filters=0, filter=0, filter_value=0, filter2=0,
                         filter2_value=0)},
            "_note": "[ACT](drop zone: header circle 9, retail D-BT02/110) GB2 (keyword 16) Darkness (1000 / 70); cost: CB1 + "
                     "'choose one of your other Akrasiel from your drop zone or soul, bind it' = cost 9 on zone 0x300082 (drop "
                     "+ soul, low 0x82 = other than this card with this card's name, exe oracle low, retail DZ-BT02/061); return this card to your hand (10 on "
                     "0x230000)"}


# ---- cond 369 rows that failed for another number --------------------------------------------------------------------------------
# G-BT14/011#0 (S06) Shiranui "Zanki" (their cond 1015 "that unit is your opponent's")
ZANKI = {
    "from": "super:17530#0", "clear": ["steps[1].conditions[1]"],
    "set": {**at("steps[0].conditions[0]", kind=1011, zone=0, count=0, count_compare=0),
            **at("steps[1].conditions[0]", zone="0x3000e", filters=1, filter=913, filter_value=IS_SEL0, kind=5),
            **at("steps[1].effects[0]", target="0x1b0000", action=290, amount=0),
            **at("steps[1].effects[1]", target="0x1b0000", action=291, amount=0)},
    "_note": "Dominate (keyword 21); 'during your turn' (1011) 'when this unit is placed on VC (1) or your G unit Strides (186), "
             "choose up to one of any player's rear-guards (0x30019), +2000 until end of turn'; 'if that unit is your "
             "opponent's rear-guard' = kind 5 on 0x3000e + our filter 913 value 0x100 (IS the card chosen in select 0); "
             "'{STAND} and dominate it, and attack your opponent's other unit' = retail 290 + 291 (D-SS09/001#1)"}

# G-BT14/079#0 Stealth Dragon, Ouzai (their cond 1014 "the unit being attacked is a vanguard")
OUZAI = {
    "from": "super:17598#0",
    "set": {**at("steps[0].conditions[0]", kind=1011, zone=0, count=0, count_compare=0),
            **at("steps[0].conditions[1]", zone="0x25000e", filters=1, filter=907, filter_value=VC_MASK, kind=5)},
    "_note": "'When other dominated units attack' (302, as the built 076 / 078 / 080) 'a vanguard' = kind 5 on 0x25000e (the "
             "opponent's units being attacked) + filter 907 = 2 (on VC) 'during your turn' (1011); [SB1] you may pay: that unit "
             "+3000 until end of that battle; step 2 'if you have a grade 4 vanguard' (0x20001, filter 18 = 4): this unit "
             "+3000 until end of turn"}

# ---- plain twins ---------------------------------------------------------------------------------------------------------------
# G-BT14/007#1 (S02) Dragabyss, Luard (their cond 808 subject 4 + filter ritual)
DRAGABYSS = {
    "from": "super:17526#1",
    "set": {**at("steps[1].conditions[0]", zone=CALLED, filters=1, filter=8, filter_value=KW_RITUAL, kind=7, subject_value=0,
                 count=2, count_compare=1)},
    "_note": "[ACT](VC) 1/turn, cost SB1 + a face-down card with this unit's name in the G zone face up + retire a rear-guard; "
             "search for up to two grade 1 cards, call to separate RC (mode 2), shuffle; 'if you called two units with the "
             "ritual ability' = kind 7 on 0x1f0000 (the units this ability called) + filter 8 = 22, count 2 or more; retire "
             "one of your opponent's rear-guards"}

# G-BT14/010#1 (S05) Shiranui "Rinne" ACT (their 921 amount 2)
OPP_CALL_NOTE = ("the opponent's call in the shape of the built G-TD13/005#0 Oboro / G-BT11/019#0 Fuurai rows: action 174 "
                 "remembers the chosen cards, then a select on zone 0x3f0000 (the remembered cards) in call mode 2 with chooser "
                 "1 (the opponent picks the circles) + call 4")
RINNE_ACT = {
    "from": "super:17529#1", "clear": ["steps[0].effects[1]", "steps[0].effects[2]"],
    "set": {**at("steps[0].selects[0]", zone="0x40001"), **at("steps[0].effects[0]", target="0x1b0000", action=174),
            "steps[1].selects_count": 1, **at("steps[1].selects[0]", zone="0x3f0000", number="0x20002", chooser=1),
            **at("steps[1].effects[0]", target="0x1b0000", action=4, amount=0, duration=0),
            **at("steps[1].effects[1]", target=CALLED, action=1, amount=5000, duration=1),
            **at("steps[1].effects[2]", target=CALLED, action=290, amount=0, duration=0), "steps[1].effects_count": 3,
            **at("steps[2].effects[0]", target=CALLED, action=300, amount=0, duration=1),
            **at("steps[2].effects[1]", target=CALLED, action=291, amount=0, duration=0), "steps[2].effects_count": 2,
            "steps": 3},
    "_note": "Dominate [ACT](VC) 1/turn, cost CB1 + a face-down card with this unit's name in the G zone face up; 'your opponent "
             "chooses two cards from their hand' = select on 0x40001, two, chooser 1 (the opponent chooses from THEIR side of "
             "the query, as retail Corner Citrus 0x60001 'from their drop'; the Super's 0x4000e would be your own hand), then " + OPP_CALL_NOTE +
             "; +5000 until end of turn on 0x1f0000 (the units this ability called); 'dominate them' = 290; 'your opponent "
             "cannot activate the AUTO abilities of cards called due to this effect' = their 921 amount 2 = retail 300 "
             "LostAutoAbility until end of turn; 'attack' = 291",
    "_close": "near: 291 lets you pick which of your opponent's other units each one attacks (the text says their vanguard)"}


# G-BT14/011#1 (S06) Shiranui "Zanki" ride phase (their 921 amount 2)
ZANKI_RIDE = {
    "from": "super:17530#1", "clear": ["steps[2].effects[1]"],
    "set": {**at("steps[1].selects[0]", number="0x10002"),
            **at("steps[2].selects[0]", zone="0x40001", number="0x10001"),
            **at("steps[2].effects[0]", target="0x1b0000", action=174),
            "steps[3].selects_count": 1, **at("steps[3].selects[0]", zone="0x3f0000", number="0x10002", chooser=1),
            **at("steps[3].effects[0]", target="0x1b0000", action=4),
            **at("steps[3].effects[1]", target=CALLED, target_filters=1, target_filter=199, target_filter_value=0, action=300,
                 duration=1), "steps[3].effects_count": 2, "steps": 4},
    "_note": "beginning of your ride phase (9), [SB1] you may pay: draw (5); 'all fighters choose a card from their hands and "
             "call them to RC' = your select on 0x40001 in call mode 2, then your opponent's: select on 0x40001 chooser 1 (their side), " +
             OPP_CALL_NOTE + "; 'your opponent cannot activate the AUTO abilities of cards called due to this effect' = retail "
             "300 LostAutoAbility until end of turn on 0x1f0000 (every unit this ability called) + filter 199 = 0 (owned by the "
             "other player: the opponent's card only)"}


# G-BT14/012#2 (S07) Balaam CONT / G-BT14/084#0 Baleful Repressor (their 914)
BALAAM_CONT = {
    "from": "super:17531#2",
    "set": {"keyword": 31, **at("steps[0].conditions[0]", kind=0, count=0, count_compare=0), **darkness(1),
            **at("steps[0].effects[0]", action=281, amount=1)},
    "_note": "[CONT](VC) GB3 (keyword 31) Darkness (1000 / 70), 'if the number of cards in your soul is thirteen or more' (kind "
             "7 on 0x80001): 'your opponent cannot call grade 1 cards from hand to GC' = their 914 amount 1 = retail 281 "
             "amount 1 on 0x26000e (BT02/017)"}
BALEFUL = {
    "from": "super:17603#0",
    "set": {**gb(0), **darkness(1),
            **at("steps[0].effects[1]", action=281, amount=0, duration=2)},
    "_note": "[AUTO](RC) GB2 Darkness, when this unit attacks (3), soul eight or more: +10000 until end of that battle and 'your "
             "opponent cannot call grade 0 cards from hand to GC' = retail 281 amount 0 on 0x26000e until end of that battle"}

# G-BT14/037#1 Goddess of Karmic Wind, Ningal (their cond 1001)
NINGAL = {
    "from": "super:17556#1",
    "set": {**at("steps[0].conditions[0]", kind=1001, zone=0, subject=70, subject_value="0x10", count=0, count_compare=0)},
    "_note": "[CONT](VC / RC) 'if no card was put into your soul during this turn due to card effects' = our condition 1001 (not "
             "1000): no history record of type 70 (PutSoul) with flag 0x10 (by a card's effect); 'this unit cannot attack a "
             "vanguard' = retail 79 on this unit"}

# G-BT14/052#0 Knight of Connection, Pictus (their 1029 + cond 1013)
PICTUS = {
    "from": "super:17571#0",
    "set": {"triggers[1].join": 2, "triggers[1].scope": 1,
            **at("steps[0].selects[0]", filter_value=ALTMILE),
            **at("steps[1].conditions[0]", kind=269, count=0), **at("steps[1].effects[0]", action=132),
            **at("steps[2].conditions[0]", zone="0x210000", filters=1, filter=907, filter_value=RC_MASK, kind=5, count=0)},
    "_note": "placed on VC (1) or RC (2), [discard a card] you may pay: search for up to one Altmile card (part 416), reveal it "
             "(8); 'if this unit is placed on VC' = retail condition 269 (this card is your vanguard): ride it as {STAND} "
             "(their 1029 = retail 132); 'if this unit is placed on RC' = kind 5 on this unit + filter 907 = 0x7C: into your "
             "hand (10); shuffle (12)"}

# G-BT14/013#0 (S08) Scharhrot (their cond 808 subject 7 "if you Soul Charged")
SCHARHROT = {
    "from": "super:17532#0",
    "set": {**at("steps[1].conditions[0]", kind=1094, zone=0, subject_value=0, count="0x2301", count_compare=1),
            **at("steps[1].selects[0]", filter=8, filter_value=KW_DARKNESS)},
    "_note": "your G unit Strides (186), you may (flags 0x10000) Soul Charge 2 (7); 'if you do' = our condition 1094 (piece R: "
             "this ability's results, type 0x23 Soul Charge, one or more); choose a card with the darkness ability (filter 8 = "
             "55) from your soul, into your hand (10); choose up to one card from your hand, into your soul (22)"}

# G-BT14/035#1 Ultimate Regalia of Crimson, Muspell (their 981 + 905 count + cond 808 subject 981)
MUSPELL = {
    "from": "super:17554#1", "clear": ["steps[0].effects[1]"],
    "set": {**at("steps[0].effects[0]", action=20),
            **at("steps[1].selects[0]", number="0x3bc0001"),
            **at("steps[2].conditions[0]", kind=1080, zone=0, subject_value=0, count=3, count_compare=1)},
    "_note": "[ACT](VC) 1/turn, cost: a face-down G zone card face up; 'Soul Blast any number of cards' = choose any number "
             "of your soul (as the Super row) and put them into the drop zone (their 981 = retail 20); 'choose one of your "
             "rear-guards for each card' = select count number 956 (the cards this ability put into the drop zone), +4000 until "
             "end of turn; 'if you Soul Blast three or more' = our condition 1080 (those cards, three or more): draw or "
             "Counter Charge 1 (the Super row's choice)",
    "_close": "near: the soul cards go to the drop zone by action 20, not as a Soul Blast (no Soul Blast act: Soul Blast events / "
              "history are not written, e.g. 'when this card is Soul-Blasted' AUTOs do not trigger)"}

# G-BT14/012#1 (S07) One who Hunts Souls, Balaam (their 1003 + 1027)
BALAAM_ACT = {
    "from": "super:17531#1",
    "set": {**at("steps[0].effects[0]", target="0x210000", action=1944, amount=0, duration=1),
            **at("steps[1].effects[0]", target=1, action=918, amount=7, amount2=2, cond_zone="0x470002")},
    "_note": "[ACT](VC) 1/turn, cost CB1 + a face-down card with this unit's name in the G zone face up; choose one of your "
             "opponent's rear-guards; 'this unit gets the {POWER} of that unit' = our 1944 (+ the original power of the card "
             "chosen in select 0) until end of turn; drive +1 (23); retire that unit (15); 'Soul Charge 2 for each face up card "
             "in your G zone' = our 918 (piece P7) amount 7 (Soul Charge), 2 each, per card of 0x470002",
    "_close": "near: the ORIGINAL power of the chosen unit (not its current power), and the Soul Charge is not optional"}

# G-BT14/071#1 Regalia of Dawn, Daylight Angel (their cond 808 subject 22 + name filter)
DAYLIGHT = {
    "from": "super:17590#1",
    "set": {**at("steps[3].conditions[0]", zone="0x580006", filters=1, filter=2, filter_value=REGALIA, kind=5, subject_value=0,
                 count=0, count_compare=0)},
    "_note": "[ACT](RC) cost CB1 + this unit into your soul; reveal three (8), up to one of them into your soul (22), the rest "
             "into the drop zone (20); 'if you put a card with Regalia in its card name into your soul' = kind 5 on zone "
             "0x580006 (the cards this ability put into soul, retail D-PR/530, other than this card: the cost put this unit "
             "there too) + part 58: draw"}

# G-BT14/066#0 Regalia of Poem, Bragi (their 912 0x401 per card put into soul)
BRAGI = {
    "from": "super:17585#0",
    "set": {**gb(0), "steps[0].conditions[1].filter_value": REGALIA, "steps[0].selects[0].filter_value": REGALIA,
            **at("steps[1].effects[0]", cond_zone=0, cond_grade=0, cond_kind=0, action=347, amount=1, amount2=3000),
            **at("steps[1].effects[1]", cond_zone=0, cond_grade=0, cond_kind=0, action=347, amount=1, amount2=3000)},
    "_note": "GB1, placed on RC (2), Regalia vanguard: choose up to two Regalia cards from your drop zone, into your soul (22); "
             "choose one of your vanguards; 'that unit and this unit get +3000 until end of turn for each card put with this "
             "effect' = retail action 347 (power + amount2 per PutSoul result of this ability) on the chosen vanguard and on "
             "this unit"}

# G-BT14/100#0 Shadow Elemental, Bikkun (their cond 814)
BIKKUN = {
    "from": "super:17619#0",
    "set": {**at("steps[0].conditions[0]", zone="0x2000e", kind=86, count=2, count_compare=1)},
    "_note": "placed on GC (6), 'if your opponent's vanguard attacked two or more times during this turn' = retail condition 86 "
             "(the selector's unit attacked N or more times this turn, history AttackNum) on 0x2000e; choose one of your units, "
             "it cannot be hit until end of that battle (13)",
    "_close": "near: 86 counts the attacks of the card that is their vanguard NOW (attacks of an earlier vanguard, before a "
              "ride or Stride in the same turn, are not counted)"}


# ---- revelation rests (their 0x2FC sub-event 9 + cond 1017) ----------------------------------------------------------------------
def by_revelation(super_row, what):
    return {"from": super_row,
            "set": {"triggers[0].grade": 0, "triggers[0].event": 1961, "triggers[0].filters": 1, "triggers[0].filter": 918,
                    "triggers[0].filter_value": KW_REVELATION,
                    **at("steps[0].conditions[0]", zone="0x20001", filters=1, filter=8, filter_value=KW_REVELATION, kind=5),
                    "steps[0].conditions_count": 1},
            "clear": ["steps[0].conditions[1]"],
            "_note": "'When this unit {REST}s due to the effect of the revelation ability' = our event 1961 (this unit rests "
                     "while an ability of its owner resolves) + trigger filter 918 = 69 (the resolving ability is your row "
                     "with header keyword 69); 'if you have a vanguard with the revelation ability' = kind 5 on 0x20001 + "
                     "filter 8 = 69; " + what,
            "_close": "near: 'of your OTHER unit' is not tested (this unit's own revelation resting it triggers too)"}


DEEMED_ANGEL = by_revelation("super:17587#1", "[CB1] you may pay: draw (5)")
TINKLING_ANGEL = by_revelation("super:17591#2", "1/turn: {STAND} this unit (17)")

# ---- Burai (check_refs: the Super row calls without a circle) --------------------------------------------------------------------
BURAI = {
    "from": "super:17600#1", "clear": ["steps[0].effects[2]"],
    "set": {"triggers[0].event": 426, "triggers[0].filters": 1, "triggers[0].filter": 8, "triggers[0].filter_value": KW_DOMINATE,
            **at("steps[0].effects[1]", target="0x1b0000", action=174),
            "steps[1].selects_count": 1, **at("steps[1].selects[0]", zone="0x3f0000", number="0x10002", chooser=1),
            **at("steps[1].effects[0]", target="0x1b0000", action=4),
            **at("steps[1].effects[1]", target=CALLED, action=65, amount=2, duration=1), "steps[1].effects_count": 2,
            "steps": 2},
    "_note": "[AUTO](RC) 'when your vanguard with the dominate ability is placed on VC' = retail event 426 (your unit is placed "
             "on VC) + filter 8 = 21; cost: this unit into your soul; draw (5); 'choose a card from your opponent's drop zone' "
             "(0x6000e), 'your opponent calls that card to RC' = " + OPP_CALL_NOTE + "; 'at the end of that turn, retire that "
             "unit' = 65 amount 2 on the called unit (g-gaps-6: was 25 = end of BATTLE) (the card's existing hidden row #2: end of turn, retire the event card)"}

# G-BT14/048#1 Pulsar, Metal Party Dragon: their 0x6D00000A "grade 1 or 3, one of each"
METAL_PARTY = {
    "from": "super:17567#1",
    "set": {**gb(0), "steps[0].selects_count": 2,
            **at("steps[0].selects[0]", zone="0x90002", filters=2, filter=7, filter_value=127, filter2=22, filter2_value=3,
                 place=0, number="0x10002", chooser=256),
            **at("steps[0].selects[1]", zone="0x90002", filters=2, filter=7, filter_value=127, filter2=22, filter2_value=1,
                 place=0, number="0x10002", chooser=256),
            **at("steps[0].effects[1]", target="0x1c0000", action=4), "steps[0].effects_count": 2},
    "_note": "[AUTO](RC) GB1, end of the battle this unit was boosted (21); cost CB1 + bind this unit face up; 'call up to one "
             "face up grade 3 and grade 1 <Zodiac Time Beast> from your bind zone to separate RC' = two selects in the step "
             "on zone 0x90002 (your bind zone, face up), race 34 + grade == 3 / == 1 (filter 22), each up to one in call mode "
             "2; call (4) on select 0 and select 1",
    "_close": "near: 'separate RC in the same column' is not enforced (no exe place puts two calls into one column; the player "
              "picks both circles and could pick one circle twice)"}


ROWS = {
    "G-BT14/087": {0: REVOLTING_BOLT},
    "G-BT14/095": {1: CRASH_MONKEY},
    "G-BT14/055": {1: MILLIUS},
    "G-BT14/042": {1: SADATSUGU},
    "G-BT14/059": {1: IUCHARBA},
    "G-BT14/062": {1: VICREAU},
    "G-BT14/029": {0: SEPTGAL},
    "G-BT14/031": {0: ASCANIUS},
    "G-BT14/010": {1: RINNE_ACT, 2: RINNE_CONT},
    "G-BT14/014": {1: CHRONOJET_Z},
    "G-BT14/008": {1: DRAGFALL},
    "G-BT14/021": {2: jotun()},
    "G-BT14/025": {2: akrasiel()},
    "G-BT14/011": {0: ZANKI, 1: ZANKI_RIDE},
    "G-BT14/079": {0: OUZAI},
    "G-BT14/007": {1: DRAGABYSS},
    "G-BT14/012": {2: BALAAM_CONT},   # #1 BALAAM_ACT: NEEDS P7 + current power (report)
    "G-BT14/084": {0: BALEFUL},
    "G-BT14/037": {1: NINGAL},
    "G-BT14/052": {0: PICTUS},
    "G-BT14/013": {0: SCHARHROT},
    "G-BT14/035": {1: MUSPELL},
    # G-BT14/071 #1 DAYLIGHT: unproven (report), not in ROWS
    "G-BT14/066": {0: BRAGI},
    "G-BT14/100": {0: BIKKUN},
    "G-BT14/068": {1: DEEMED_ANGEL},
    "G-BT14/072": {2: TINKLING_ANGEL},
    "G-BT14/081": {1: BURAI},
    "G-BT14/048": {1: METAL_PARTY},
}
HIDDEN = {}
TWINS = {"G-BT14/S02": "G-BT14/007", "G-BT14/S03": "G-BT14/008", "G-BT14/S05": "G-BT14/010", "G-BT14/S06": "G-BT14/011",
         "G-BT14/S07": "G-BT14/012", "G-BT14/S08": "G-BT14/013", "G-BT14/S09": "G-BT14/014", "G-BT14/S11": "G-BT14/021",
         "G-BT14/S12": "G-BT14/024", "G-BT14/SR01": "G-BT14/002", "G-BT14/SR02": "G-BT13/001"}
