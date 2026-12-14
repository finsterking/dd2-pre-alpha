"""g-gaps 2026-11-29 (helper h-cb07): hand rows for the parked G-CB06 keys (Link Joker lock recipes CB06-L1 / L2 / L3 / L5), as
sets/g_cb06_rondeau_of_chaos_and_salvation/_data/hand_encodings.py takes them (ROWS -> OWN).
Forced tests: bench_ggaps/vgsim/tests/test_g_gaps_cb06_20261129.py; status per key: g_cb06_rondeau_of_chaos_and_salvation_report.md.

Numbers used (the exe's own, or ours already in the add-on / G test engine), modelled on G-BT05/007 Chaos Universe:
  actions  902 (facedown.c) the targets' next RC placement this turn is a put, not a call; 4 call; 242 lock; 247 unlock; 15
           retire; 5 draw; 1 power; 137 (retail, DZ-BT03/097#1) the chosen card into its owner's damage zone; 1957
           (gc1.c) turn face down; 900 (nounlock.c) the opponent's locked cards stay locked in their next end phase
  events   242 your opponent's locked card is unlocked (the event card = that card), 2 placed on RC, 3 this unit attacks
  conds    5 on the heart (0x360006), 7 count, 1085 this ability's Unlock results, 163 this ability's Retire results
  numbers  954 the face-up cards of your G zone, 966 your opponent's open RCs (P6), 1803 the opponent's cards this
           ability called (R), as a select count (number << 16 | mode)
  zones    chooser 1 = the opponent chooses, the zone is read from THEIR side (0x30001 their rear-guards, 0x60001 their drop
           zone: the retail chooser-1 shape); 0x1F0000 the units this ability called; 0x2E0000 the event card; low 0x66 any
           player's locked cards, 0x65 the opponent's locked cards, 0x15 both players'
Name parts (ours): 217 Star-vader, 454 Chaos, 273 Я. Race 62 Messiah (filter 7).
"""
STAR_VADER = 217
N_GZONE_UP = 954 << 16                   # select count = the face-up cards of your G zone


def at(prefix, **f):
    return {f"{prefix}.{k}": v for k, v in f.items()}


# CB06-L3: G-CB06/005 + S03 #1 Glueball Dragon
GLUEBALL = {"from": "super:16973#1",
            "set": {**at("steps[0].conditions[0]", kind=5, zone="0x360006", filter_value=STAR_VADER),
                    "steps[0].costs[1].filter_value": 24897,
                    "steps[0].selects_count": 1,
                    **at("steps[0].selects[0]", zone="0x30018", number=N_GZONE_UP | 1, chooser=1),
                    **at("steps[0].effects[0]", target="0x1b0000", action=242)},
            "_note": "Super row 16973#1: heart with Star-vader (their 733 -> kind 5 on the heart 0x360006, part 217); cost SB1 + "
                     "a face-down G card named as this unit (filter 1 = 24897) face up; their 1057 = your OPPONENT chooses "
                     "(zone 0x30018 = the opponent's rear-guards, the opponent chooses; chooser 1) one rear-guard per face-up card of your G zone (number "
                     "954) and those are locked (242)"}

# CB06-L1 (from the drop zone): G-CB06/023 #0 Globuladia
GLOBULADIA = {"from": "super:16991#0", "steps": {"2": "super:16991#0:1"},
              "entries": {"steps[0].effects[1]": "D-SS09/001#0:steps[1].effects[0]"},
              "clear": ["steps[1].conditions[0]"],
              "set": {"steps": 3,
                      "steps[0].conditions[0].filter_value": STAR_VADER,
                      "steps[0].selects_count": 1,
                      **at("steps[0].selects[0]", zone="0x60001", number="0x10002", chooser=1),
                      "steps[0].effects_count": 3,
                      **at("steps[0].effects[0]", target="0x1b0000", action=902, amount=0, duration=0),
                      "steps[0].effects[1].target": "0x1b0000",
                      **at("steps[0].effects[2]", target="0x210000", action=1, amount=3000, duration=1),
                      "steps[1].conditions_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
                      **at("steps[1].effects[0]", target="0x1f0000", action=242, amount=0, duration=0)},
              "_note": "Super row 16991#0: placed on RC, grade 3+ vanguard with Star-vader (217), cost CB1; their 994 = the "
                       "G-BT05/007 recipe from the drop zone: your OPPONENT chooses a card of their drop zone and an RC (chooser "
                       "1, call select), 902 makes the placement a put (no 'placed' events), 4 places it, step 1 locks the unit "
                       "this ability placed (242 on 0x1F0000); this unit +3000; step 2 (their step 1): the opponent has two or "
                       "more locked cards (kind 7 on 0x10065) -> +3000",
              "_close": "near: the card is a unit for a moment between the placement and the lock (902 stops its 'placed' "
                        "abilities); the opponent picks the RC"}

# CB06-L2: G-CB06/003 + S01 #1 Basaltis Messiah
BASALTIS = {"from": "super:16971#1",
            "set": {**at("steps[0].conditions[0]", kind=5, zone="0x360006"),
                    "steps[0].costs[1].filter_value": 24895,
                    "steps[0].selects_count": 2,
                    **at("steps[0].selects[0]", zone="0x10066", number=N_GZONE_UP | 1, chooser=256),
                    **at("steps[0].selects[1]", zone="0x30015", number=N_GZONE_UP | 1, chooser=256),
                    "steps[0].effects_count": 2,
                    **at("steps[0].effects[0]", target="0x1b0000", action=247, amount=0, duration=0),
                    **at("steps[0].effects[1]", target="0x1c0000", action=242, amount=0, duration=0),
                    **at("steps[1].conditions[0]", kind=1085, count=1, count_compare=1)},
            "_note": "Super row 16971#1: this unit attacks, heart is a Messiah (their 733 -> kind 5 on the heart 0x360006, race "
                     "filter 7 = 62 kept), cost CB1 + a face-down G card named as this unit (24895) face up; their 992 = two "
                     "selects, each 'up to the number of face-up cards in your G zone' (954): select 0 any player's locked "
                     "cards (low 0x66) -> unlock (247), select 1 either player's rear-guards (0x30015) -> lock (242); their 890 "
                     "= our 1085 (this ability unlocked one or more) -> draw",
            "_close": "near: per face-up G card the text lets you treat the locked card and the rear-guard either way; here "
                      "locked cards are unlocked and rear-guards are locked (the only moves that do anything)"}

# CB06-L5: G-CB06/007 + S05 #1 Chaos Breaker Crisis
CRISIS = {"from": "super:16975#1", "clear": ["steps[0].conditions[0]", "steps[0].conditions[1]"],
          "set": {"steps[0].conditions_count": 0},
          "_note": "Super row 16975#1: retail event 242 (your opponent's locked card is unlocked; the event card is that card), "
                   "1/Turn flag + 'you may' (flags 0x10001); retire that unit (15 on 0x2E0000); if this ability retired one "
                   "(retail 163 count 1): draw. Their 382 (a once marker) and the 0x54000000 test (the event card) are dropped",
          "_close": "near: 'if a unit was not retired by this card this turn' is the 1/Turn flag: saying no to the first unlock "
                    "of the turn also uses it up"}

# CB06-L1 (from the hand) + the damage-zone put: G-CB06/002 #1 Deluge
CALL = "D-SS09/001#0:steps[1].effects[0]"       # retail call (4), as GLOBULADIA / G-BT05/007
CHAOS = 454                                     # name part Chaos (the importer's remap of their 734)
DELUGE = {"from": "super:16969#1", "steps": {"1": "super:16969#1:1", "2": "super:16969#1:1"},
          "entries": {"steps[0].effects[1]": CALL},
          "clear": ["steps[0].conditions[1]"],
          "set": {"steps": 3,
                  "steps[0].conditions_count": 1,
                  **at("steps[0].conditions[0]", kind=5, zone="0x360006", subject=0, subject_value=0, count=0, count_compare=0,
                       filters=1, filter=2, filter_value=CHAOS),
                  "steps[0].selects_count": 1,
                  **at("steps[0].selects[0]", zone="0x40001", number="0x20002", chooser=1),
                  **at("steps[0].effects[0]", target="0x1b0000", action=902, amount=0, duration=0),
                  "steps[0].effects[1].target": "0x1b0000",
                  "steps[1].conditions_count": 0, "steps[1].selects_count": 0, "steps[1].effects_count": 1,
                  **at("steps[1].effects[0]", target="0x1f0000", action=242, amount=0, duration=0),
                  "steps[2].selects[0].chooser": 0,
                  "steps[2].effects_count": 1,
                  # retail 319 = 137 with the face-down flag (exe 0x1402fd2f0 r9=1); 137 + 1957 could land face up
                  **at("steps[2].effects[0]", target="0x1b0000", action=319, amount=0, duration=0)},
          "_note": "Super row 16969#1 (VC, 1/Turn, GB3 = header keyword 31; cost SB1 + a face-down G card face up + discard 1). "
                   "Step 0: heart with Chaos (kind 5 on the heart 0x360006, part 454): your OPPONENT chooses two cards of their "
                   "hand (chooser 1, zone 0x40001 from their side, count 2 mode 2 = choose and call to a circle; the opponent "
                   "picks the circles), 902 makes the placement a put, 4 places them; step 1 locks the units this ability placed "
                   "(242 on 0x1F0000); step 2: the opponent's damage zone has four or less (kind 7 on 0x7000E <= 4): you choose "
                   "one of the opponent's locked cards (0x10065) -> into its owner's damage zone face down (retail 319 = "
                   "137 + face-down flag; exe read g-gaps-7 2026-11-30: owner's zone, any resolved target)",
          "_close": "near: without a Chaos heart the 'Then, if four or less' part does not run either (one row per condition); "
                    "the hand cards are units for a moment between the placement and the lock (902 stops 'placed' abilities)"}

# CB06-L4 as an effect: G-CB06/024 #0 Photosphere
PHOTOSPHERE = {"from": "super:16992#0", "steps": {"1": "super:16992#0:0"},
               "entries": {"steps[0].effects[1]": CALL},
               "clear": ["steps[0].costs[0]", "steps[1].costs[0]", "steps[1].conditions[0]", "steps[1].conditions[1]"],
               "set": {"steps": 2,
                       **at("steps[0].conditions[0]", kind=7, zone="0x40001", count=1, count_compare=1),
                       "steps[0].costs_count": 0,
                       "steps[0].selects_count": 1,
                       **at("steps[0].selects[0]", zone="0x40001", number="0x10002", chooser=0),
                       "steps[0].effects_count": 2,
                       **at("steps[0].effects[0]", target="0x1b0000", action=902, amount=0, duration=0),
                       "steps[0].effects[1].target": "0x1b0000",
                       "steps[1].conditions_count": 0, "steps[1].costs_count": 0, "steps[1].effects_count": 2,
                       **at("steps[1].effects[0]", target="0x1f0000", action=242, amount=0, duration=0),
                       **at("steps[1].effects[1]", target="0x210000", action=1, amount=9000, duration=2)},
               "_note": "Super row 16992#0 (RC, GB1 = header keyword 15, 'you may' flag 0x10000): this unit attacks a vanguard "
                        "(12); your vanguard is a Messiah (kind 5 on VC, race filter 7 = 62) and you have a hand card (kind 7 on "
                        "0x40001 >= 1: the 'can pay' test); their cost 990 done as the G-BT05/007 effect recipe on your own hand: "
                        "choose one hand card (mode 2, call to a circle), 902 + 4 = put on RC, step 1 locks it (242 on 0x1F0000) "
                        "and this unit +9000 until end of that battle (duration 2). Their extra 699 GB test (kind 7 on the G zone) "
                        "is dropped: the header keyword gates GB",
               "_close": "near: the put + lock is the first effect, not a cost (an ability that hears costs paid would not "
                         "see it); the card is a unit for a moment before the lock"}

# CB06-L1 (from the damage zone) + drop refill + nounlock: G-CB06/004 + S02 #1 Glendios
GLENDIOS = {"from": "super:16972#1", "steps": {"1": "super:16972#1:0", "2": "super:16972#1:0"},
            "entries": {"steps[0].effects[1]": CALL},
            "clear": ["steps[1].costs[0]", "steps[1].costs[1]", "steps[2].costs[0]", "steps[2].costs[1]"],
            "set": {"steps": 3,
                    "steps[0].selects_count": 1,
                    **at("steps[0].selects[0]", zone="0x70001", number=hex((966 << 16) | 2), chooser=1),
                    **at("steps[0].effects[0]", target="0x1b0000", action=902, amount=0, duration=0),
                    "steps[0].effects[1].target": "0x1b0000", "steps[0].effects[1].amount": 0,
                    "steps[0].effects[1].action": 4,          # the importer remap 941 -> 906 would override the call entry
                    "steps[1].costs_count": 0, "steps[1].effects_count": 2,
                    **at("steps[1].effects[0]", target="0x1f0000", action=242, amount=0, duration=0),
                    **at("steps[1].effects[1]", target=1, action=900, amount=0, duration=0),
                    "steps[2].costs_count": 0, "steps[2].selects_count": 1,
                    **at("steps[2].selects[0]", zone="0x60001", number=hex((1803 << 16) | 1), chooser=1),
                    "steps[2].effects_count": 1,
                    **at("steps[2].effects[0]", target="0x1b0000", action=137, amount=0, duration=0)},
            "_note": "Super row 16972#1 (VC, 1/Turn; cost a face-down G card named as this unit (24896) face up + retire two "
                     "Я rear-guards (part 273)). Step 0: your OPPONENT chooses from their damage zone (chooser 1, 0x70001 from "
                     "their side) as many cards as they have open RCs (select count number 966 = your opponent's open RCs, "
                     "mode 2 = to a circle), 902 + 4 = put on RC; step 1: lock them (242 on 0x1F0000) and the opponent's locked "
                     "cards stay locked in their next end phase (nounlock.c 900, as BT15); step 2: the opponent chooses as many "
                     "cards of their drop zone as the cards put (number 1803 = the opponent's cards this ability called) -> "
                     "their damage zone face up (retail 137)",
            "_close": "near: 'as many as possible' is read as one per OPEN RC (decode A); the count of step 2 assumes the "
                      "902 put still writes the Call result (vgsim does; exe not re-checked)"}

ROWS = {
    "G-CB06/005": {1: GLUEBALL},
    "G-CB06/023": {0: GLOBULADIA},
    "G-CB06/003": {1: BASALTIS},
    "G-CB06/007": {1: CRISIS},
    "G-CB06/002": {1: DELUGE},
    "G-CB06/024": {0: PHOTOSPHERE},
    "G-CB06/004": {1: GLENDIOS},
}
HIDDEN = {}
TWINS = {"G-CB06/S02": "G-CB06/004", "G-CB06/S03": "G-CB06/005", "G-CB06/S01": "G-CB06/003", "G-CB06/S05": "G-CB06/007"}
