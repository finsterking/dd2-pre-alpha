"""g-gaps 2026-11-29 (helper h-cb07): hand rows for the parked G-CB07 keys, as sets/g_cb07_divas_festa/_data/hand_encodings.py
takes them (ROWS -> OWN, HIDDEN -> HIDDEN_OWN: lists indexed by ROW number, None = keep the row that is there).
Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_cb07_20261129.py; status per key: g_cb07_divas_festa_report.md.

Numbers used (the exe's own, or ours already in the add-on / G test engine):
  events   159 your other unit is placed in this unit's column (the Harmony event, as G-CB01), 24 this unit's attack hits,
           28 an attack hits in the battle this unit boosted, 30 an attack this unit boosted hits a vanguard, 32 this card is
           revealed for your drive check, 104 your drive check reveals a card (trigger filter on it), 347 end of the battle
           this unit attacked while boosted (trigger filter on the booster)
  conds    5 / 7 zone tests, 1011 it is your turn, 125 the event was caused by your card's ability, 166 this ability returned
           a card to hand, 148 this ability rode, 61 this ability's ReturnDeck results <cmp> count, 1094 (g-gaps piece R) this
           ability's results of one type by side, 18 option k was chosen (effect condition)
  actions  18 give a CONT row, 28 return to hand, 11 reveal and put into hand,
           10 put into hand, 22 put into soul, 132 ride as {STAND}, 1968 (gunits.c) the chosen G zone card Strides, 73 the
           opponent cannot call to GC from hand this battle, 71 cannot intercept, 918 stat per count (piece P7: cond_count =
           number 1917 = the cards this ability returned to hand)
  numbers  951 face-up G zone cards named as this card, as a select count (951 << 16 | mode)
  zones    high 0x36 heart, 0x1A looked-at cards, 0x47 G zone (low 3 face down), 8 soul;
           low 0x15 both players', 0x28 the same name as a card paid for this cost, 0xF7 (namesel.c) the same name as any
           card of select 0
  filters  1 the same name as card id, 2 name part, 8 has a row with header keyword V
Keywords: 146 = the Harmony ability (the Super's 46), 147 = "in harmony" marker row (the Super's 47): the 2026-11-27 renumber
(the author took 46 / 47); G-CB07 0.1.4 (2026-11-29) uses 146 / 147.
Name parts (ours): 506 Chouchou, 507 Riviere, 508 Shizuku, 478 Raindear, 407 Duo, 134 Coral.
"""
CHOUCHOU, RIVIERE, SHIZUKU, RAINDEAR, DUO, CORAL = 506, 507, 508, 478, 407, 134
TOP_IDOL, SUPER_IDOL, MERMAID_IDOL = 19101, 19108, 19121     # EB02/002, EB02/011, EB02/024 (filter 1 = every print by name)
KW_HARMONY, IN_HARMONY = 146, 147


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


NOFILT = {"triggers[0].grade": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
          "triggers[0].filter2": 0, "triggers[0].filter2_value": 0}
NOCOND = dict(zone=0, subject=0, subject_value=0, count=0, count_compare=0, filters=0, filter=0, filter_value=0)


# ---- G-CB07/002 + S01 #2 Tirua: built 2026-11-29; the forced test found the extra G-zone condition too strict ------------------
TIRUA = {"from": "super:17665#2", "clear": ["steps[0].conditions[0]"],
         "set": {"triggers[0].event": 11, "steps[0].conditions_count": 0,
                 **at("steps[1].conditions[0]", kind=61, zone=0, subject_value=0)},
         "_note": "Super row 17665#2: at the end of the battle this unit attacked (retail event 11, as every printed 'end of the "
                  "battle' AUTO; their 16 is the DELAYED-row event, which no printed row hears), up to three rear-guards to the "
                  "deck bottom (41); if this ability put three or more into the deck (retail 61, count 3, >=): {STAND} (17), "
                  "drive -2 (23). Generation Break 3 = the header keyword 31 the row already has; the importer's second GB test "
                  "(kind 7 on 0x470002 >= 3 = three face-up cards in the G ZONE) is dropped: it misses the G unit on VC"}


# ---- Harmony (their action 1065 = the 993 of G-CB01: dropped; the row grants the marker row to both units) --------------------
def harmony(sup, marker):
    return {"from": f"super:{sup}", "clear": ["steps[1].effects[0]", "steps[1].effects[1]"],
            "set": {"steps": 1, "keyword": KW_HARMONY, "triggers[0].event": 159, "triggers[0].scope": 1, **NOFILT,
                    "steps[0].effects[0].amount": marker, "steps[0].effects[1].amount": marker},
            "_note": f"Harmony, Super row {sup}: when your other unit is placed in this unit's column (event 159), this unit "
                     f"(0x210000) and that unit (0x2E0000) get hidden row {marker} (action 18, the keyword-147 'in harmony' marker) "
                     "until end of turn; their action 1065 (a signal, as G-CB01's 993) is dropped; header keyword 146 = 'has "
                     "the harmony ability' (filter 8 = 146 reads it)"}


def marker(sup):
    return {"from": f"super:{sup}", "set": {"keyword": IN_HARMONY},
            "_note": "hidden 'in harmony' marker row: keyword 147 (the Super's 47, moved 2026-11-27 with G-CB01 / 03 / 05)"}


# ---- timings that are retail events ------------------------------------------------------------------------------------------
AKARI_HIT = {"from": "super:17707#1",
             "set": {"triggers[0].join": 2, "triggers[0].event": 24, "triggers[0].scope": 1, **NOFILT,
                     "triggers[1].event": 28, "triggers[1].scope": 1,
                     "steps[0].conditions[0].filter_value": IN_HARMONY,
                     "steps[1].selects[0].filter": 8, "steps[1].selects[0].filter_value": KW_HARMONY},
             "_note": "Super row 17707#1, their timing 784 = two triggers: 24 this unit's attack hits OR 28 an attack hits in the "
                      "battle this unit boosted; condition: this unit has the in-harmony marker (filter 8 = 147); cost: this unit "
                      "into the soul; draw 1; up to one rear-guard with the harmony ability (filter 8 = 146) back to hand (28)"}

RAINDEAR_CHECK = {"from": "super:17673#0",
                  "set": {"triggers[0].event": 32, **NOFILT, "steps[0].selects[0].filter_value": RAINDEAR},
                  "_note": "Super row 17673#0, their timing 766 = retail event 32 (this card is revealed for your drive check); "
                           "cost: discard a hand card; one of your units with Raindear (name part 478) +5000 / critical +1 until "
                           "end of turn"}

RUMIE_CHECK = {"from": "super:17713#1",
               "set": {"triggers[0].event": 104, "steps[0].selects[0].filter_value": RAINDEAR},
               "_note": "Super row 17713#1: their event 269 (this UNIT's drive check, wrong for a rear-guard) -> retail 104 your "
                        "drive check reveals a card, trigger filter 22 = 3 (grade 3) kept; up to one Raindear card (478) of your "
                        "drop zone to hand (10)"}

SHIBUKI = {"from": "super:17700#1",
           "set": {"triggers[0].event": 347, "triggers[0].filters": 1, "triggers[0].filter": 2, "triggers[0].filter_value": SHIZUKU,
                   "triggers[0].filter2": 0, "triggers[0].filter2_value": 0},
           "_note": "Super row 17700#1, their timing 787 = retail event 347 (end of the battle this unit attacked while boosted; "
                    "the trigger filter reads the booster): name part 508 Shizuku; cost CB1, SB1, this unit back to hand; draw 1"}

RHONE = {"from": "super:17711#1", "steps": {"1": "super:17711#1:2"},
         "clear": ["steps[0].selects[0]", "steps[1].conditions[0]"],
         "set": {"steps": 2, "flags": 0x10000, "triggers[0].event": 30, **NOFILT,
                 "steps[0].selects_count": 0, "steps[0].selects[0].filter_value": 0,
                 "steps[0].costs_count": 1,
                 **at("steps[0].costs[0]", zone="0x30001", filters=1, filter=2, filter_value=DUO, cost="0x1001a"),
                 "steps[0].effects_count": 1,
                 **at("steps[0].effects[0]", target="0x190001", target_number=7, action=9, amount=0, duration=0),
                 "steps[1].conditions_count": 0,
                 "steps[1].selects[0].zone": "0x1a0028",
                 "steps[1].effects[0].action": 11},       # their 26 = our 26 DEAL DAMAGE: must be 11 (reveal + hand)
         "_note": "Super row 17711#1, their timing 765 = retail event 30 (an attack this unit boosted hits a vanguard). 'Choose a "
                  "Duo rear-guard, you may return it to hand. If you do' = a 'you may pay' cost (flags 0x10000): return one Duo "
                  "rear-guard (407) to hand (cost 0x1A); look at seven (9); up to seven of them with the same name as a card "
                  "paid for this cost (zone low 0x28, exe case 40) revealed into the hand (11); shuffle (12)",
         "_close": "near: the return is a cost, not an effect (a 'when returned by an effect' ability would not hear it); the "
                   "seven cards are looked at, not revealed"}

LACOL = {"from": "super:17708#0", "clear": ["steps[0].conditions[1]"],
         "set": {"steps[0].conditions_count": 1,
                 **at("steps[0].conditions[0]", kind=7, zone="0x50001", count=3, count_compare=2),
                 "steps[0].effects_count": 2,
                 **at("steps[0].effects[0]", target="0x26000e", action=73, amount=0, duration=2),
                 **at("steps[0].effects[1]", target="0x3000e", action=71, amount=0, duration=2)},
         "_note": "Super row 17708#0 (GB2 = header keyword 16): when this unit attacks (3), if your deck has three or less cards "
                  "(kind 7 on 0x50001, <= 3): their 1025 = retail 73 (the opponent cannot call from hand to GC this battle) + 71 "
                  "(the opponent's rear-guards cannot intercept) until end of that battle"}

LUCILLE = {"from": "super:17702#0", "clear": ["steps[0].conditions[2]"],
           "set": {"steps[0].conditions_count": 2,
                   **at("steps[0].conditions[0]", kind=1011, **NOCOND),
                   **at("steps[0].conditions[1]", kind=125, **NOCOND)},
           "_note": "Super row 17702#0 (GB2 = header keyword 16): placed on RC (2); their 369 count 4 = our 1011 (it is your turn); "
                    "their 1041 = retail 125 (the placement was caused by your card's ability); choose three of your units, +5000 "
                    "until end of turn",
           "_close": "near: 125 reads 'your card's ability' - a placement made by an OPPONENT's card during your turn does not "
                     "count (the printed text says 'of cards')"}


# ---- whole card names by id (their name parts 782 / 783 / 784) + their 1029 = retail ride 132 -----------------------------------
SALENA = {"from": "super:17690#0",
          "set": {"steps[0].conditions[0].filter": 1, "steps[0].conditions[0].filter_value": MERMAID_IDOL,
                  "steps[0].selects[0].filter": 1, "steps[0].selects[0].filter_value": SUPER_IDOL,
                  "steps[0].effects[0].action": 132},
          "_note": "Super row 17690#0, ACT from hand (circle 6): cost this card into the soul + discard 1; if your vanguard is "
                   "Mermaid Idol, Riviere (filter 1 = card 19121): up to one Super Idol, Riviere (19108) from the deck, ride it "
                   "(132), shuffle"}

FRIA = {"from": "super:17695#0",
        "set": {"steps[0].selects[0].filter": 1, "steps[0].selects[0].filter_value": MERMAID_IDOL,
                "steps[0].effects[0].action": 132},
        "_note": "Super row 17695#0, ACT from hand: cost this card into the soul + discard 1; if you have a grade 0 vanguard "
                 "(filter 22 = 0): up to one Mermaid Idol, Riviere (19121) from the deck, ride it (132), shuffle"}

TROIS = {"from": "super:17671#0",
         "set": {"steps[1].selects[0].filter": 1, "steps[1].selects[0].filter_value": TOP_IDOL,
                 "steps[1].effects[0].action": 132,
                 **at("steps[2].conditions[0]", kind=148, **NOCOND),
                 "steps[2].conditions[1].zone": "0x80001",
                 "steps[2].selects[0].filter_value": RIVIERE,
                 "steps[2].effects[0].action": 1968},
         "_note": "Super row 17671#0, ACT from hand: cost CB1 + a hand card to the deck; this card is called (4); if your vanguard "
                  "is grade 2 or greater: up to one Top Idol, Riviere (19101) from the deck rides as {STAND} (132); if this "
                  "ability rode (retail 148) and your soul has a grade 3 (the unit you rode from): up to one face-down Riviere "
                  "(507) G zone card Strides (gunits.c 1968); shuffle",
         "_close": "near: 'call this card' is the first effect, not a cost; 'rode from a grade 3' is read as 'a grade 3 is in "
                   "your soul' (their row read the drop zone, a slip)"}


# ---- earlier-step reference by hand (their 0x29000001) ---------------------------------------------------------------------------
HONOKA = {"from": "super:17699#0", "steps": {"2": "super:17699#0:3"},
          "set": {"steps": 3, "steps[2].conditions[0].filter": 0, "steps[2].conditions[0].filter_value": 0,
                  "steps[1].selects_count": 2,
                  **at("steps[1].selects[1]", zone=1, number="0x10004", chooser=0),
                  "steps[1].effects_count": 3,
                  **at("steps[1].effects[1]", cond_kind=18, cond_count=0, target="0x1b0000", action=10),
                  **at("steps[1].effects[2]", cond_kind=18, cond_count=1, target="0x1b0000", action=22)},
          "_note": "Super row 17699#0, ACT from hand or soul: cost this card into the drop zone; vanguard with Coral (134): look "
                   "at five; ONE step: select 0 = up to one looked-at Coral card, select 1 = the hand / soul choice (mode 4); "
                   "reveal it (8), option 0 -> hand (10), option 1 -> soul (22), both on select 0 (0x1B0000) - no earlier-step "
                   "reference needed; then shuffle (their step 3)"}


# ---- this ability's results (g-gaps pieces R / P7) -------------------------------------------------------------------------------
MEER = {"from": "super:17668#1", "clear": ["steps[0].effects[0]"],
        "set": {"steps[0].effects_count": 0,
                **at("steps[0].conditions[0]", kind=5, zone="0x360006", filter_value=DUO),
                **at("steps[1].conditions[0]", kind=5, zone="0x360006", filter_value=DUO),
                "steps[1].selects_count": 2,
                **at("steps[1].selects[0]", filter_value=DUO, number="0x3b70001"),
                **at("steps[1].selects[1]", zone="0x300f7", number="0x10005", chooser=0),
                "steps[1].effects_count": 3,
                **at("steps[1].effects[0]", target="0x1c0000", action=28, amount=0, duration=0),
                **at("steps[1].effects[1]", cond_count=1917, target="0x210000", action=918, amount=0x201, amount2=5000, duration=1),
                **at("steps[1].effects[2]", cond_count=1917, target="0x210000", action=918, amount=0x203, amount2=1, duration=1)},
        "_note": "Super row 17668#1: heart with Duo (their 733 -> kind 5 on the heart 0x360006, part 407); select 0 = one Duo "
                 "rear-guard per face-up G card named as this card (number 951, their 905); select 1 = ALL your rear-guards with "
                 "the same name as any card of select 0 (low 0xF7, mode 5; the chosen ones too) -> hand (28, their 1049); this "
                 "unit +5000 / critical +1 per TWO cards this ability returned (918 per 2, number 1917)"}

ANGE = {"from": "super:17672#0",
        "set": {"steps[0].selects[0].zone": "0x30015",
                **at("steps[1].conditions[0]", kind=1094, **{**NOCOND, "count": 0x101101, "count_compare": 1}),
                **at("steps[2].conditions[0]", kind=1094, **{**NOCOND, "count": 0x1101, "count_compare": 1}),
                "steps[2].selects[0].filter": 8, "steps[2].selects[0].filter_value": 16},
        "_note": "Super row 17672#0: placed on VC (1) or your G unit Strides (186), cost SB1: up to two rear-guards of either "
                 "player (0x30015) back to hand (28); 1094: one or more of the OPPONENT's cards returned (type 0x11, side 1) -> "
                 "draw; 1094: one or more of YOUR cards returned (side 0) -> up to one card with GB2 (filter 8 = 16) from the deck, "
                 "reveal + hand (11), shuffle",
        "_close": "near: locked cards on a circle cannot be chosen (the printed text says 'cards in a circle')"}


ROWS = {
    "G-CB07/002": {2: TIRUA},
    "G-CB07/003": {1: harmony("17666#1", 4)},
    "G-CB07/014": {0: harmony("17677#0", 3)},
    "G-CB07/024": {0: harmony("17689#0", 2)},
    "G-CB07/041": {0: harmony("17707#0", 2), 1: AKARI_HIT},
    "G-CB07/043": {1: harmony("17709#1", 4)},
    "G-CB07/010": {0: RAINDEAR_CHECK},
    "G-CB07/046": {1: RUMIE_CHECK},
    "G-CB07/034": {1: SHIBUKI},
    "G-CB07/045B": {1: RHONE},
    "G-CB07/042": {0: LACOL},
    "G-CB07/036": {0: LUCILLE},
    "G-CB07/025": {0: SALENA},
    "G-CB07/029": {0: FRIA},
    "G-CB07/008": {0: TROIS},
    "G-CB07/033": {0: HONOKA},
    "G-CB07/005": {1: MEER},
    "G-CB07/009": {0: ANGE},
}
# hidden rows by ROW number (None = keep): the in-harmony marker rows with keyword 147
HIDDEN = {
    "G-CB07/003": [None, None, None, None, marker("17666#4")],
    "G-CB07/014": [None, None, None, marker("17677#3")],
    "G-CB07/024": [None, None, marker("17689#2")],
    "G-CB07/041": [None, None, marker("17707#2")],
    "G-CB07/043": [None, None, None, None, marker("17709#4")],
}
TWINS = {"G-CB07/S01": "G-CB07/002", "G-CB07/S02": "G-CB07/003", "G-CB07/S04": "G-CB07/005", "G-CB07/S07": "G-CB07/008",
         "G-CB07/S08": "G-CB07/009", "G-CB07/S09": "G-CB07/010", "G-CB07/045W": "G-CB07/045B"}
