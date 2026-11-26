"""Hand encodings for EB06 "Dazzling Divas" (Bermuda Triangle) and EB09 "Divine Dragon Progression" (Kagero), same format as
sets/bt14/_data/hand_encodings.py (read its docstring for the event / action facts used there). Every printed text is read in
full first (dump_cards.py); apply_hand.py writes these into the specs, the printed texts stay; they win over every automatic
encoding.
"""
# ACTs worded "[cost] If you have a <<X>> vanguard, ...": the check goes in step 0 (a false step-0 condition stops an ACT before paying).
BERMUDA, KAGERO = 21, 8
EXTRA_PARTS = {}
PART_JP = {}
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
MAY = {"flags": "0x10000"}
CB1, CB2, SB1, SB2, SB3 = "0x10001", "0x20001", "0x10002", "0x20002", "0x30002"
CLAN_AND = "0x10010"
PART_AND = "0x10002"
LOCK_COST = "D-SS04/001#1:steps[0].costs[1]"         # cost type 0x22 zone 0x30001
VG_CLAN = "BT04/010#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 clan
VG_PART = "BT05/014#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 name part
SOUL_NAMED = "EB03/029#0:steps[0].conditions[0]"     # kind 5 zone 0x80001 filter 1
POWER_EOT = "BT09/007#0:steps[0].effects[0]"         # this unit +N until end of turn
POWER_EOB = "BT04/010#0:steps[0].effects[0]"         # this unit +N until end of battle
CRIT_EOT = "BT09/007#0:steps[0].effects[1]"          # this unit +1 critical until end of turn
CHOSEN_POWER = "BT09/092#0:steps[0].effects[0]"      # chosen unit +N until end of turn
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N; BT09/012#1 draws 2: set amount)
SHUFFLE = "BT04/002#0:steps[0].effects[1]"           # shuffle your deck
STAND_CHOSEN = "BT01/008#1:steps[0].effects[0]"      # action 17 on the chosen unit
STAND_SELF = "PR/0079#0:steps[0].effects[0]"         # this unit, action 17
CB_COST = "BT02/057#0:steps[0].costs[0]"             # counter blast (cost value N)
DISCARD = "BT08/087#0:steps[0].costs[0]"             # discard from hand (zone 0x40001, cost 0x10003)
SOUL_COST = "BT02/048#0:steps[0].costs[0]"           # put this unit into your soul
THIS_BOTTOM = "BT09/047#0:steps[0].costs[1]"         # put this unit on the bottom of your deck (cost 0xB)
RETIRE = "BT01/033#1:steps[0].effects[0]"            # action 15 on the chosen unit
GRANT = "BT08/039#1:steps[0].effects[1]"             # action 88 on the chosen unit, until end of turn; amount = row
SELF_GRANT_BATTLE = "BT04/012#1:steps[0].effects[0]"  # action 88 on this unit, until end of battle; amount = row
SCHEDULE = "BT09/022#0:steps[2].effects[0]"          # action 65 on this card; amount = row
OPP_CHOOSES_RG = "BT03/002#1:steps[0].selects[0]"    # zone 0x30018, one, chooser 1
OPP_RG = "BT01/002#0:steps[0].selects[0]"            # zone 0x3000e, one
DECK_SEARCH = "BT04/002#0:steps[0].selects[0]"       # zone 0x50009 grade <= 1 clan, up to one, call mode
CALL = "BT04/002#0:steps[0].effects[0]"              # action 4 on the chosen card
CALL_REST = "BT09/037#0:steps[2].effects[0]"         # action 29: call at REST
LOOK = "EB03/014#1:steps[0].effects[0]"              # look at the top N (target_number)
LOOKED_CALL_SELECT = "EB03/014#1:steps[1].selects[0]"  # looked cards, clan, open RC, up to N, call mode
TURN_FACE_UP = "BT02/048#0:steps[1].selects[0]"      # face down damage card, up to one
FACE_UP = "BT02/048#0:steps[1].effects[0]"           # action 128
EOT_RETURN_BOTTOM = "BT09/022#1"                     # hidden: at the end of the turn, the units this called to the deck bottom
BREAK_RIDE = "EB01/034#2"                            # a <<clan>> rides this unit: choose your vanguard, +N / +1 crit EOT
OWN_RIDE = "EB01/016#0"                              # event 4: this unit rides X


def cid(code):
    """Id of EB06/NNN, EB09/NNN."""
    s, n = code.split("/")
    return {"EB06": 17460, "EB09": 17520}[s] + int(n)


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


PRISM, PART_CORAL = 101, 134                         # retail name parts "PR♥ISM", "Coral"
LIMIT_BREAK = 26                                      # filter 8 (has an ability with header keyword V): "with {LB:4}"
TOP_IDOL_PACIFICA = 19100                             # EB02/001
LABRADOR, AURORA, SHINY, BISCAYNE, ANGELIC, FRESH = (cid(c) for c in ("EB06/002", "EB06/004", "EB06/010", "EB06/014",
                                                                        "EB06/015", "EB06/022"))
NOUVELLE_VAGUE = cid("EB09/001")
LORD = {"from": "BT09/002#2", "_note": "Lord (BT09/002#2)"}
RETURN_RG = "EB02/005#0:steps[0].selects[0]"          # another of your rear-guards (zone 0x30006), clan, one
RETURN = "EB02/005#0:steps[0].effects[0]"             # action 28 on the chosen unit: return to hand
SOUL_NAMED_POWER = "BT04/001#0"                       # CONT VC: a card named X in your soul -> +N
SB_COST = "PR/0005#0:steps[0].costs[0]"               # soul blast (cost value N)
REST_THIS = "BT04/044#0:steps[0].costs[0]"            # [REST] this unit (zone 0x210000 cost 0x10006)
DISCARD_SAME_NAME = "BT05/005#2:steps[0].costs[1]"    # discard a card with this card's name (zone 0x40055)
REVEAL_TO_TOP = "D-LBT01/035#0:steps[0].costs[0]"     # reveal a card from hand and put it on top of your deck (cost 0x10014)
NAMED_IN_SOUL = "BT08/077#1:steps[0].conditions[0]"   # kind 5 zone 0x80001 filter 1 (in your soul); zone 0x40001 = in your hand


def soul_named(card, amount):
    return {"from": SOUL_NAMED_POWER, "set": {"steps[0].conditions[0].filter_value": card, "steps[0].effects[0].amount": amount},
            "_note": f"BT04/001#0 (CONT VC: card named X in your soul -> +N) with card {card}, +{amount}"}


def returned_power():
    """[SB1] When this unit is returned to your hand from RC: another of your Bermuda Triangle +4000 until end of turn."""
    return {"from": "BT04/013#0",
            "set": {"triggers[0].event": 288, "steps[0].costs[0].cost": SB1, "steps[0].selects[0].filter_value": BERMUDA},
            "_note": "BT04/013#0 (placed on RC: [CB2] another <<clan>> +4000 EOT) on event 288 (this unit returned to your hand "
                     "from RC, EB02/006#0) with [SB1]"}


def damage_charge():
    """[CB1] placed on VC or RC, Bermuda vanguard: top of deck into damage, at the end of that turn a damage card back, shuffle."""
    return {"from": "BT07/048#0", "set": {"steps[0].conditions[0].filter_value": BERMUDA},
            "_note": "BT07/048#0 (same text, Great Nature) with Bermuda Triangle; hidden row #1 = BT07/048#1 (action 65 amount 1)"}


CRUEL_SLOT = 0                                            # approxfix.c turn slot (EB12 Nyx uses 1)
HAND = {
    # ---- EB06 Dazzling Divas (Bermuda Triangle) ----
    "EB06/001": {
        0: {"from": "EB03/001#0",
            "steps": {"1": "EB03/001#0:0"},
            "entries": {"steps[0].selects[0]": RETURN_RG, "steps[0].effects[0]": RETURN},
            "clear": ["steps[0].effects[1]", "steps[0].costs[1]", "steps[1].costs[0]", "steps[1].costs[1]"],
            "set": {"steps": 2, "steps[0].costs[0].cost": "0x30001",
                    **at("steps[0].selects[0]", filter_value=BERMUDA, number="0x20001", chooser=256),
                    **at("steps[1].selects[0]", filter_value=BERMUDA, number="0x10002", place=1)},
            "_note": "EB03/001#0 (LB4 attacks a vanguard, may pay) with [CB3]: step 0 up to two of your other Bermuda rear-guards "
                     "back to the hand (EB02/005#0's select / action 28), step 1 EB03/001#0's deck search, up to one, to RC, shuffle"},
        1: soul_named(TOP_IDOL_PACIFICA, 2000),
        2: LORD},
    "EB06/002": {
        0: {"from": "D-LBT04/007#1",
            "entries": {"steps[1].conditions[0]": "BT06/089#0:steps[0].conditions[0]",
                        "steps[1].effects[0]": "BT06/001#0:steps[0].effects[0]",
                        "steps[1].effects[1]": "EB01/034#2:steps[0].effects[1]"},
            "clear": ["steps[0].costs[0]"],
            "set": {**LB4, "steps": 2, "triggers[0].event": 12, "steps[0].selects[0].number": "0x30002",
                    **at("steps[1].conditions[0]", zone="0x6b0000", filters=0, filter=0, filter_value=0, count=3,
                         count_compare=1),
                    "steps[1].effects[0].amount": 10000, **at("steps[1].effects[1]", target="0x210000", duration=2)},
            "_note": "D-LBT04/007#1 (retail: when this unit attacks, up to two PR♥ISM units from the hand to separate open RC; "
                     "select filters part 101 + card kind unit, place 1, chooser 256) with LB4, event 12, up to three, no cost; "
                     "step 1: if this ability called three units (kind 7 count on zone 0x6b0000) this unit +10000 / +1 critical "
                     "until end of that battle. 0.1.4's own select (no card-kind filter) never prompted (user 2026-11-04)"},
        1: {"from": "BT02/059#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": RETURN, "steps[0].conditions[0]": VG_CLAN},
            "set": {"circle": 1, **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=PRISM),
                    **at("steps[0].conditions[0]", zone="0x30001", filter=2, filter_value=PRISM),
                    **at("steps[0].selects[0]", zone="0x30001", filter=2, filter_value=PRISM, number="0x10001")},
            "_note": "BT02/059#0 (ACT) on VC, [CB1 of a card with PR♥ISM in its name] (cost filter 2 part 101, as BT11/060): "
                     "one of your PR♥ISM rear-guards back to the hand (action 28). Step-0 condition: you have a PR♥ISM "
                     "rear-guard, so the ACT is not offered without one (user 2026-11-04: it was)"},
        2: LORD},
    "EB06/003": {
        0: {"from": "EB01/034#2",
            "steps": {"1": "EB01/034#2:0"},
            "entries": {"steps[0].effects[0]": DRAW, "steps[0].selects[0]": RETURN_RG, "steps[0].effects[1]": RETURN},
            "clear": ["steps[1].effects[1]"],
            "set": {**LB4, "steps": 2, "triggers[0].filter_value": BERMUDA, "steps[0].effects[0].amount": 1,
                    **at("steps[0].selects[0]", filter_value=BERMUDA, number="0x20001", chooser=256),
                    "steps[1].effects[0].amount": 10000},
            "_note": "EB01/034#2 (a <<clan>> rides this unit) with LB4: step 0 draw + up to two of your other Bermuda rear-guards "
                     "back to the hand, step 1 choose your vanguard +10000 until end of turn"},
        1: {"from": "BT07/083#0",
            "entries": {"steps[0].conditions[0]": "BT06/089#0:steps[0].conditions[0]"},
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].conditions[0]", zone="0x30001", filters=1, filter=16, filter_value=BERMUDA, count=4, count_compare=1),
                    **at("steps[0].effects[0]", action=1, amount=2000, amount2=0)},
            "_note": "BT07/083#0 (CONT, during your turn) on VC with four or more Bermuda rear-guards -> +2000 (as BT14's gp_count)"},
        2: LORD},
    "EB06/004": {
        0: {"from": "BT06/001#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": "EB02/005#0:steps[0].selects[0]",
                        "steps[0].effects[0]": "BT03/055#0:steps[0].effects[0]", "steps[0].effects[1]": RETURN,
                        "steps[0].effects[2]": "BT06/001#0:steps[0].effects[0]"},
            "set": {**MAY, "steps[0].costs[0].cost": CB2, "steps[0].selects[0].filter_value": BERMUDA},
            "_note": "BT06/001#0 (LB4 attacks a vanguard, +5000 until end of that battle) with [CB2] (may), Soul-Charge 1 "
                     "(BT03/055#0) and one of your other Bermuda rear-guards back to the hand first"},
        1: soul_named(SHINY, 1000)},
    "EB06/005": {0: returned_power()},
    "EB06/006": {0: returned_power()},
    "EB06/035": {0: returned_power()},
    "EB06/008": {
        0: {"from": "BT06/001#0", "_note": "BT06/001#0: same text"},
        1: {"from": "BT08/040#2",
            "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 12, "steps[0].conditions[0].filter_value": BERMUDA},
            "_note": "BT08/040#2 (attacks, <<clan>> vanguard -> +2000 EOB) on RC only, event 12 (attacks a vanguard)"}},
    "EB06/010": {
        0: soul_named(FRESH, 1000),
        1: {"from": "EB02/005#0",
            "steps": {"1": "EB02/005#0:0"},
            "entries": {"steps[1].conditions[0]": NAMED_IN_SOUL},
            "clear": ["steps[0].costs[0]", "steps[1].costs[0]"],
            "set": {"circle_count": 1, "circle": 1, "steps": 2,
                    **at("steps[0].selects[0]", zone="0x30007", number="0x10001", chooser=256),
                    **at("steps[1].selects[0]", zone="0x30008", number="0x10001", chooser=256),
                    "steps[1].conditions[0].filter_value": FRESH},
            "_note": "EB02/005#0 (hits a vanguard: another Bermuda rear-guard back to the hand) on VC, no cost: step 0 up to one "
                     "front row Bermuda rear-guard (zone low 7), step 1 if \"Fresh Star, Coral\" is in your soul (BT08/077#1's "
                     "soul condition) up to one back row one (low 8)"}},
    "EB06/011": {0: {"from": "BT08/040#2",
                     "set": {"circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", filter=2, filter_value=PRISM),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT08/040#2 (attacks, vanguard condition -> +N EOB) on RC, vanguard with PR♥ISM (part 101), +3000"}},
    "EB06/013": {0: {"from": "BT08/040#2",
                     "set": {"circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", filter=2, filter_value=PRISM),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "as EB06/011"}},
    "EB06/012": {0: {"from": "BT04/013#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": RETURN_RG, "steps[0].effects[0]": RETURN},
                     "set": {"steps[0].costs[0].cost": CB1, "steps[0].conditions[0].filter_value": BERMUDA,
                             "steps[0].selects[0].filter_value": BERMUDA},
                     "_note": "BT04/013#0 (placed on RC, [CB]) with [CB1], Bermuda vanguard, another of your Bermuda rear-guards "
                              "back to the hand (EB02/005#0's select, action 28)"}},
    "EB06/014": {0: {"from": "EB02/015#0",
                     "entries": {"steps[0].costs[0]": SB_COST, "steps[0].conditions[0]": VG_CLAN},
                     "set": {**MAY, "triggers[0].event": 2, "steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0, "triggers[0].filters": 0, "triggers[0].filter": 0,
                             "triggers[0].filter_value": 0, "steps[0].costs[0].cost": SB1,
                             "steps[0].conditions[0].filter_value": BERMUDA,
                             **at("steps[1].selects[0]", filters=1, filter=1, filter_value=BISCAYNE)},
                     "_note": "EB02/015#0 (look at seven, a named card to the hand, shuffle) on event 2 (placed on RC) with [SB1] "
                              "and a Bermuda vanguard, looking for \"Mirror Diva, Biscayne\""}},
    "EB06/015": {
        0: {"from": "EB02/015#0",
            "set": {"triggers[0].filter_value": FRESH,
                    **at("steps[1].selects[0]", filter_value=AURORA, filter2_value=SHINY)},
            "_note": "EB02/015#0: same text with Fresh Star / Aurora Star / Shiny Star, Coral"},
        1: {"from": "EB02/015#1", "set": {"triggers[0].filter_value": FRESH},
            "_note": "EB02/015#1: same text with \"Fresh Star, Coral\""}},
    "EB06/016": {0: {"from": "PR/0083#0", "set": {"triggers[0].filter_value": BERMUDA},
                     "_note": "PR/0083#0: same text with Bermuda Triangle"}},
    "EB06/017": {0: {"from": "BT02/038#1",
                     "set": {"circle_count": 2, "circle": "0x20001", "triggers[0].filter_value": BERMUDA,
                             "steps[0].effects[0].amount": 2000},
                     "_note": "BT02/038#1 (boosted by a <<clan>> -> +N EOB) on VC and RC, +2000"}},
    "EB06/018": {0: damage_charge()},
    "EB06/025": {0: damage_charge()},
    "EB06/019": {0: {"from": "BT08/040#2",
                     "set": {**at("steps[0].conditions[0]", zone="0x290001", filters=2, filter=16, filter_value=BERMUDA,
                                  filter2=8, filter2_value=LIMIT_BREAK),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT08/040#2 (attacks -> +N EOB if) with: you have a Bermuda vanguard or rear-guard (zone 0x29 VC+RC) "
                              "with a Limit Break ability (filter 8 keyword 26), +3000"}},
    "EB06/020": {0: {"from": "PR/0005#0",
                     "set": {**at("steps[0].costs[0]", cost=CB1, filters=1, filter=16, filter_value=BERMUDA),
                             "steps[0].conditions[0].filter_value": BERMUDA, "steps[0].effects[0].amount": 4000},
                     "_note": "PR/0005#0 ([SB1] attacks, <<clan>> vanguard -> +3000 EOB) with [CB1 of a Bermuda Triangle] "
                              "(cost filter 16, as BT11/062) and +4000"}},
    "EB06/022": {
        0: soul_named(ANGELIC, 1000),
        1: {"from": "EB02/015#0",
            "entries": {"steps[0].conditions[0]": NAMED_IN_SOUL, "steps[0].conditions[1]": VG_CLAN},
            "set": {"steps[1].selects[0].filter2": 0, "steps[1].selects[0].filter2_value": 0,
                    **at("triggers[0]", filters=2, filter="0x10003", filter_value=SHINY, filter2=16, filter2_value=BERMUDA),
                    "steps[0].conditions[0].filter_value": ANGELIC,
                    **at("steps[0].conditions[1]", filter=18, filter_value=2),
                    **at("steps[1].selects[0]", filters=1, filter=1, filter_value=SHINY),
                    "steps[1].effects[0].action": 132},
            "_note": "EB02/015#0 (look at seven, a named card) on a Bermuda not named \"Shiny Star, Coral\" riding this unit "
                     "(EB02/015#1's trigger filters), if \"Angelic Star, Coral\" is in your soul and your vanguard is now grade "
                     "2 or greater (second condition, filter 18: a grade 1 re-riding this grade 1 is a legal ride and must not "
                     "fire it; event 5 ignores the trigger grade); \"Shiny Star, Coral\" is ridden (action 132, as BT03/007#1) "
                     "instead of put into the hand"}},
    "EB06/023": {0: {"from": "TD06/012#0", "set": {"triggers[0].filter_value": LABRADOR},
                     "_note": "TD06/012#0: same text with \"PR♥ISM-Promise, Labrador\""}},
    "EB06/024": {0: {"from": "TD06/012#0",
                     "set": {**at("triggers[0]", filters=2, filter=16, filter_value=BERMUDA, filter2=8, filter2_value=LIMIT_BREAK),
                             "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 3000},
                     "_note": "TD06/012#0 ([SB1] boosts X -> boosted +N EOB) with [CB1], boosting a Bermuda with a Limit Break "
                              "ability (filter 8 keyword 26), +3000"}},
    "EB06/026": {0: {"from": "BT01/073#0", "_note": "BT01/073#0: same text"}},
    "EB06/027": {
        0: {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0)"},
        1: {"from": "BT08/066#0",
            "set": {"triggers[0].event": 124, "triggers[0].filter_value": BERMUDA},
            "_note": "BT08/066#0 (you may return this unit to the hand) on event 124 (your other rear-guard is returned to the "
                     "hand by any effect: FightActReturnHand fires it for every return, 0x1400f43ae; retail D-PR/190#0). "
                     "Until 0.1.x event 162, which the game fires only when the effect's source is on VC (0x1400f43cb)"}},
    "EB06/028": {
        0: {"from": "BT09/028#0", "_note": "Forerunner (BT09/028#0)"},
        1: {"from": "BT08/066#0",
            "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": DRAW},
            "clear": ["steps[0].selects[0]"],
            "set": {**at("triggers[0]", filters=2, filter=16, filter_value=BERMUDA, filter2=8, filter2_value=LIMIT_BREAK),
                    "steps[0].effects[0].amount": 1},
            "_note": "BT08/066#0 (hit in the battle this boosted a <<clan>>, may) with [put this unit into your soul] and draw, "
                     "boosting a Bermuda with a Limit Break ability"}},
    "EB06/034": {0: {"from": "BT02/059#0", "set": {"steps[0].selects[0].filter_value": BERMUDA},
                     "_note": "BT02/059#0: same text with Bermuda Triangle"}},

    # ---- EB09 Divine Dragon Progression (Kagero) ----
    "EB09/001": {
        0: {"from": "BT09/017#0",
            "entries": {"steps[0].costs[1]": SB_COST, "steps[0].costs[2]": "BT09/017#0:steps[0].costs[1]",
                        "steps[0].effects[0]": "BT01/009#1:steps[0].effects[0]"},
            "set": {"steps": 1, "steps[0].costs[0].cost": "0x30001", "steps[0].costs[1].cost": SB3,
                    "steps[0].costs[2].filter_value": NOUVELLE_VAGUE},
            "_note": "BT09/017#0 (ACT VC LB4) with [CB3 & SB3 & discard a card named \"Transcendence Dragon, Dragonic Nouvelle "
                     "Vague\" (BT09/017#0's own discard cost, filter 1 = same name as id; was zone 0x40055 in 0.1.2)]: retire all of "
                     "your opponent's rear-guards (BT01/009#1's effect)"},
        1: {"from": "D-BT05/039#1", "set": {"keyword": 0},
            "_note": "text row (D-BT05/039#1, keyword 0): engine 10.6.64 eb09.c skips action 226 (the trigger effect) of the "
                     "non-turn player's checked cards while the turn player's vanguard is this card (ids 17521 / 17561)"},
        2: {"from": "BT02/017#0",
            "entries": {"steps[0].conditions[0]": VG_CLAN},
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].conditions[0]", zone="0x20093", filters=0, filter=0, filter_value=0)},
            "_note": "BT02/017#0 (CONT, during the battle this unit attacks: opponent cannot call grade 0 to GC) on VC; "
                     "its vanguard condition replaced by kind 5 zone 0x20093 = the opponent's vanguard is in this battle, "
                     "so only when this unit attacks a vanguard (until 0.1.x also when it attacked a rear-guard)"},
        3: {"from": "BT08/098#0", "set": {"steps[0].effects[0].amount": -1000},
            "_note": "BT08/098#0 (CONT RC: this unit -N) with -1000"},
        4: LORD},
    "EB09/002": {
        0: {"from": "TD06/001#1",
            "entries": {"steps[0].costs[1]": SB_COST},
            "set": {**LB4, "circle_count": 1, "circle": 1, "triggers[0].event": 12, "steps[0].costs[0].cost": CB1,
                    "steps[0].costs[1].cost": SB1},
            "_note": "TD06/001#1 (opponent's grade 2 or less rear-guard retired, may pay) on VC with LB4, event 12 (attacks a "
                     "vanguard), [CB1 & SB1]"},
        1: {"from": "D-BT13/008#0",
            "entries": {"steps[0].costs[1]": REST_THIS, "steps[0].effects[0]": "TD02/003#0:steps[0].effects[0]",
                        "steps[0].effects[1]": "TD02/003#0:steps[0].effects[0]"},
            "clear": ["steps[0].conditions[0]", "steps[0].selects[0]"],
            "set": {**at("steps[0].costs[1]", zone="0x20009", filters=1, filter=16, filter_value=KAGERO, grade=2, grade_compare=1),
                    "steps[0].effects_count": 2,
                    **at("steps[0].effects[1]", action=909, target="0x230000", amount=CRUEL_SLOT, duration=0)},
            "_note": "D-BT13/008#0 (ACT from the hand, [reveal this card] = cost 0x10005 zone 0x230000) with [REST your grade 2 or "
                     "greater Kagero vanguard] (cost 0x10006 on zone 0x20009); the effect only reveals this card (TD02/003#0's action 8). "
                     "Action 909 (engine 10.6.137) marks turn slot 0 on this card. The ride is row #3, an always-on hand AUTO that needs "
                     "that mark (condition 1069: used this turn by THIS card). "
                     "Tried before: action 65 schedule (rode without a retire), action 88 grant to the card in the hand "
                     "(never fired)"},
        2: LORD},
    "EB09/003": {
        0: {"from": "PR/0093#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": "PR/0093#0:steps[0].costs[0]",
                        "steps[0].effects[1]": "EB01/034#2:steps[0].effects[1]"},
            "set": {**LB4, "triggers[0].event": 12, "steps[0].costs[0].cost": CB1, "steps[0].costs[1].filter_value": KAGERO,
                    "steps[0].effects[0].amount": 5000, **at("steps[0].effects[1]", target="0x210000", duration=2)},
            "_note": "PR/0093#0 (VC attacks, [discard a <<clan>>] -> +N EOB) with LB4, event 12, [CB1 & discard a Kagero], "
                     "+5000 and +1 critical until end of that battle"},
        1: {"from": "BT07/083#0",
            "entries": {"steps[0].conditions[0]": VG_CLAN},
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].conditions[0]", kind=1060, zone=0, filters=0, filter=0, filter_value=0, count=2, count_compare=1),
                    **at("steps[0].effects[0]", action=1, amount=5000, amount2=0)},
            "_note": "BT07/083#0 (CONT, during your turn) on VC with engine condition 1060 (10.6.64 eb09.c: this unit's "
                     "critical >= 2) -> +5000"},
        2: LORD},
    "EB09/006": {0: {"from": "PR/0087#0",
                     "entries": {"steps[0].costs[1]": "D-LBT02/034#0:steps[0].costs[0]"},
                     "set": {"steps[0].costs[0].cost": CB1, "steps[0].conditions[0].filter_value": KAGERO,
                             **at("steps[0].costs[1]", filter=1, filter_value=NOUVELLE_VAGUE),
                             "steps[0].selects[0].zone": "0x3000e"},
                     "_note": "PR/0087#0 ([CB] placed on VC or RC, <<clan>> vanguard: retire an opponent's front row rear-guard) "
                              "with [CB1 & reveal a card named Nouvelle Vague from your hand] (cost type 5 on zone 0x40001, "
                              "D-LBT02/034#0's reveal cost, filter 1 = this name), Kagero vanguard, any opponent's rear-guard. "
                              "Until 0.1.x a step condition (having it in hand, nothing shown)"}},
    "EB09/007": {0: {"from": "D-BT12/088#0",
                     "entries": {"steps[0].costs[0]": SB_COST, "steps[0].costs[1]": REST_THIS,
                                 "steps[0].effects[0]": "EB01/034#2:steps[0].effects[1]"},
                     "set": {**MAY, **at("triggers[0]", filters=2, filter=4, filter_value=1, filter2=16, filter2_value=KAGERO),
                             "steps[0].costs[0].cost": SB2, **at("steps[0].effects[0]", target="0x200000", duration=2)},
                     "_note": "D-BT12/088#0 (event 80: your other unit in this column attacks -> the attacker +N) with [SB2 & REST "
                              "this unit] (may), a Kagero normal unit (trigger filters 4 = 1, clan), +1 critical until end of that "
                              "battle"}},
    "EB09/008": {0: {"from": "BT01/015#0", "_note": "BT01/015#0 (Kagero sentinel): same text"},
                 1: {"from": "BT01/015#1", "_note": "BT01/015#1 (Kagero): same text"}},
    "EB09/010": {0: {"from": "BT02/018#0", "set": {"steps[0].conditions[0].filter_value": KAGERO},
                     "_note": "BT02/018#0: same text with Kagero"}},
    "EB09/013": {0: {"from": "TD06/012#0",
                     "clear": ["steps[0].costs[0]"],
                     "set": {"flags": 0, "triggers[0].filter_value": NOUVELLE_VAGUE, "steps[0].effects[0].amount": 3000},
                     "_note": "TD06/012#0 (boosts a named unit -> boosted +N EOB) without cost, \"Transcendence Dragon, Dragonic "
                              "Nouvelle Vague\", +3000"}},
    "EB09/014": {0: {"from": "PR/0087#0",
                     "entries": {"steps[0].costs[0]": REVEAL_TO_TOP, "steps[0].selects[0]": "BT04/075#1:steps[0].selects[0]",
                                 "steps[0].effects[0]": "BT04/075#1:steps[0].effects[0]",
                                 "steps[0].effects[1]": "BT04/075#1:steps[0].effects[1]"},
                     "set": {**MAY, **at("steps[0].costs[0]", filters=1, filter=1, filter_value=NOUVELLE_VAGUE, filter2=0,
                                         filter2_value=0),
                             "steps[0].conditions[0].filter_value": KAGERO,
                             **at("steps[0].selects[0]", zone="0x50009", filter=16, filter_value=KAGERO, grade=3, grade_compare=1,
                                  number="0x10001")},
                     "_note": "PR/0087#0 (placed on VC or RC, <<clan>> vanguard) with D-LBT01/035#0's cost (reveal a card from "
                              "the hand, put it on top of the deck; cost 0x10014) for \"Transcendence Dragon, Dragonic Nouvelle "
                              "Vague\": up to one grade 3 or greater Kagero from the deck to the hand (BT04/075#1), shuffle"}},
    "EB09/017": {0: {"from": "PR/0093#0", "set": {"steps[0].costs[0].filter_value": KAGERO},
                     "_note": "PR/0093#0: same text with Kagero"},
                 1: {"from": "PR/0093#1", "set": {"steps[0].costs[0].filter_value": KAGERO},
                     "_note": "PR/0093#1: same text with Kagero"}},
    "EB09/018": {0: {"from": "PR/0083#0", "set": {"triggers[0].filter_value": KAGERO},
                     "_note": "PR/0083#0: same text with Kagero"}},
    "EB09/022": {0: {"from": "BT03/019#0", "_note": "BT03/019#0: same text"}},
}

HIDDEN = {
    "EB09/002": [{"from": "TD02/003#0",
                  "steps": {"1": "EB01/034#2:0"},
                  "clear": ["steps[0].effects[1]"],
                  "entries": {"steps[0].effects[0]": "TD02/003#0:steps[0].effects[1]", "steps[1].effects[1]": STAND_CHOSEN,
                              "steps[0].conditions[1]": VG_CLAN},
                  "set": {"kind": 2, "flags": 0, "steps": 2, "steps[1].effects[0].amount": -3000,
                          **at("steps[0].conditions[0]", filters=1, filter=16, filter_value=KAGERO, grade=2, grade_compare=1),
                          **at("steps[0].conditions[1]", kind=1069, zone=0, filters=0, filter=0, filter_value=0, count=CRUEL_SLOT,
                               count_compare=0)},
                  "_note": "hidden row #3, ALWAYS ON (kind 2, no text): TD02/003#0's hand AUTO (circle 6, event 27 = during your "
                           "main phase an opponent's rear-guard is put into the drop zone), if your vanguard is a grade 2+ Kagero "
                           "and THIS card used #1 this turn (engine 10.6.137 condition 1069 on turn slot 0, marked by #1's "
                           "action 909): ride this card (action 132), then choose your vanguard: -3000 until end of turn and STAND",
                  "_close": "exact: 'during the main phase of that turn' = event 27 (your main phase) + the turn slot noted on this "
                            "card (a second copy in the hand does not ride)"}],
    "EB06/018": [{"from": "BT07/048#1", "_note": "hidden row #1: at the end of the turn a damage card back to the deck, shuffle"}],
    "EB06/025": [{"from": "BT07/048#1", "_note": "hidden row #1: at the end of the turn a damage card back to the deck, shuffle"}],
}

STATS = {}
