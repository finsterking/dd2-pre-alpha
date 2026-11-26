"""Hand encodings for BT14 "Brilliant Strike" (same format as sets/bt13/_data/hand_encodings.py). Every printed text was read in
full first (dump_cards.py); apply_hand.py writes these into the specs, the printed texts stay; they win over every automatic
encoding.

Facts used here, besides BT13's file: name parts Jewel Knight 192, Liberator 193, Eradicator 194 (the author's, built into
the loader), Ezel 90, Regalia 58, Musketeer 167 (retail), Seal Dragon 215 (BT11, declared here too); events 4 this unit
rides X (EB01/016#0), 5 rode upon (+ trigger filters), 7 boosts, 11 end of the battle this attacked (not only a vanguard:
Minerva says "attacked"), 12 attacks a vanguard, 14 attack hits a vanguard, 30 hit in the battle this boosted, 119 your unit
placed on VC (+ filters, PR/0083#0), 192 this card put into the drop from the soul and 328 opponent's rear-guard put into the
drop by your card (both the author's fixes of our BT11, donor_1_13_rows.json), 193 your card put into the drop from the soul,
283 placed on GC from hand, 307 your unit's attack hits (D-SS09/010#1), 0x500a5 attacks a grade N unit (DZ-BT01/012#1 uses
0x100a5 = N or greater); "boosted by a <<clan>>" = condition kind 300 count clan (BT06/005#0); call at REST = action 29
(BT09/037#0); ride from deck = action 132 (BT01/014#0); move this unit = select 0x210000 place 1 number 0x10007, action 75
(DZ-BT03/036#1); per open RC = action 334 amount 1 (yours, DZ-LBT01/097#0), 80 amount 1 (opponent's, DZ-BT04/067#1);
grade N exactly = zone low 9 + grade N + grade_compare 5; units called by this ability, scheduled = 0x870000 (BT09/022#1).
"""
# ACTs worded "[cost] If you have a <<X>> vanguard, ...": the check is in step 0, so the game does not offer the ACT without that vanguard (user 2026-11-03: Flame Star Seal Dragon Knight was offered on a Dauntless vanguard; a false step-0 condition stops an ACT before paying).
ROYAL_PALADIN, GOLD_PALADIN, GENESIS, KAGERO, MURAKUMO, NARUKAMI, NEO_NECTAR = 2, 6, 7, 8, 11, 12, 25
REGALIA, EZEL, MUSKETEER, JEWEL_KNIGHT, LIBERATOR, ERADICATOR, SEAL_DRAGON = 58, 90, 167, 192, 193, 194, 215
# 274 Dauntless, 275 Ashlei come from apply_same_shape.py (new_name_parts.json); these are declared by this mod too
GANCELOT, SANCTUARY, SOLITARY_GANCELOT, DAUNTLESS_DRIVE, PURE_HEART_ASHLEI = 276, 277, 278, 279, 400   # 400 was 280 (DZ-LBT02 took it)
DAUNTLESS, ASHLEI = 274, 275
EXTRA_PARTS = {"Seal Dragon": SEAL_DRAGON, "Gancelot": GANCELOT, "Sanctuary of Light": SANCTUARY,
               "Solitary Liberator, Gancelot": SOLITARY_GANCELOT, "Dauntless Drive Dragon": DAUNTLESS_DRIVE,
               "Pure Heart Jewel Knight, Ashlei": PURE_HEART_ASHLEI}
PART_JP = {"Seal Dragon": "封竜", "Gancelot": "ガンスロッド", "Sanctuary of Light": "光の聖域",
           "Solitary Liberator, Gancelot": "孤高の解放者 ガンスロッド", "Dauntless Drive Dragon": "ドーントレスドライブ・ドラゴン",
           "Pure Heart Jewel Knight, Ashlei": "純真の宝石騎士 アシュレイ", "Dauntless": "ドーントレス", "Ashlei": "アシュレイ"}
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
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N)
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
# "_close" notes for shapes the exe check settled (no GUESS / APPROX: coverage counts them as hand encodings)
EXE_OK = "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): "


def cid(n):
    """Id of BT14/NNN."""
    return 17300 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def quintet(clan):
    """[CB1] placed on GC from hand, <clan> vanguard: reveal five, call all <clan> to GC, the rest into the drop zone."""
    return {"from": "BT02/025#0",
            "steps": {"1": "DZ-BT08/054#0:2"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": "DZ-BT02/079#0:steps[0].effects[0]"},
            "set": {**MAY, "steps": 2, "triggers[0].event": 283, "steps[0].conditions[0].filter_value": clan,
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].target_number": 5,
                    **at("steps[1].effects[0]", target="0x1e0000", target_compare=0, target_filters=1, target_filter=16,
                         target_filter_value=clan, action=136)},
            "_note": f"BT02/025#0 frame (placed, clan {clan} vanguard, may pay) on event 283 with [CB1]: reveal the top five "
                     "(DZ-BT02/079#0), then DZ-BT08/054#0's last step: revealed cards of the clan -> GC (action 136), the "
                     "other revealed cards -> drop (action 27)",
            "_close": EXE_OK + "0x1e (revealed cards) is a history list that goes through the target query's filters "
                               "(0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian"}


def drop_bottom_power(clan, part):
    """ACT RC [a grade 3 <part> card from the drop zone to the deck bottom] <clan> vanguard: a grade 3 <part> unit +5000 EOT."""
    return {"from": "BT02/048#0",
            "entries": {"steps[0].costs[0]": THIS_BOTTOM, "steps[0].conditions[0]": VG_CLAN,
                        "steps[1].selects[0]": "BT09/092#0:steps[0].selects[0]", "steps[1].effects[0]": CHOSEN_POWER},
            "set": {**at("steps[0].costs[0]", zone="0x60009", filters=1, filter=2, filter_value=part, grade=3,
                         grade_compare=5, cost="0x1000b"),
                    "steps[0].conditions[0].filter_value": clan,
                    "steps[1].conditions[0].filter_value": clan,
                    **at("steps[1].selects[0]", zone="0x10009", filter=2, filter_value=part, grade=3, grade_compare=5,
                         chooser=0),
                    "steps[1].effects[0].amount": 5000},
            "_note": f"BT02/048#0 (ACT RC, cost in step 0, clan {clan} vanguard in step 1): cost = a grade 3 card with part "
                     f"{part} from the drop zone to the deck bottom (cost 0xB, zone 0x60009 = 3 exactly); a grade 3 unit with "
                     "the part +5000 EOT. BT02/048#0's own step-1 condition is a Spike Brothers (16) vanguard: until 0.1.6 it "
                     "was left at 16, so the cost was paid and nothing happened (review 2026-11-04)",
            "_close": EXE_OK + "cost candidates come from the cost selector for every type (0x1402dcd80); type 0xB = "
                               "pay kind 0xc FightActReturnDeck"}


def soul_discard_draw(clan):
    """ACT RC [soul & discard] <clan> vanguard: draw (BT13/097's)."""
    return {"from": "BT02/068#0",
            "entries": {"steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": VG_CLAN},
            "clear": ["steps[1].selects[0]", "steps[1].conditions[0]"],
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[1].effects[0].cond_kind": 0},
            "_note": "BT02/068#0 (ACT RC [soul]) + [discard], no 'up to' on the draw (as BT13/097)"}


def g3_to_vc(trigger_filter, value, **extra):
    """RC: when your grade 3 <filter> is placed on VC (PR/0083#0's trigger)."""
    return {"triggers[0].filters": 2, "triggers[0].filter": trigger_filter, "triggers[0].filter_value": value,
            "triggers[0].filter2": 22, "triggers[0].filter2_value": 3, **extra}


def look_one_call(trigger_set, cost_set, note):
    """PR/0070#0's 'look at the top card, search for up to one GP, call it to an open RC, the rest to the bottom'."""
    return {"from": "PR/0070#0",
            "entries": {"steps[0].costs[0]": CB_COST},
            "clear": ["steps[0].conditions[0]"],
            "set": {**MAY, "triggers[0].join": 1, "triggers[1].join": 0, "triggers[1].event": 0, **trigger_set, **cost_set},
            "_note": note}


def gp_count(counts, note):
    """Grand Ezel Scissors: +1000 on your turn for each Gold Paladin rear-guard, one CONT step per count (as BT13's Armen count).
    PR/0067#1's action 378 ("for each of your rear-guards") did nothing in game (user, 2026-11-03)."""
    counts = list(counts)
    return {"from": "BT07/083#0",
            "steps": {str(k): "BT07/083#0:0" for k in range(1, len(counts))},
            "entries": {f"steps[{k}].conditions[0]": "BT06/089#0:steps[0].conditions[0]" for k in range(len(counts))},
            "set": {"steps": len(counts), "circle_count": 1, "circle": 1,
                    **{key: value for k, n in enumerate(counts) for key, value in {
                        f"steps[{k}].conditions[0].zone": "0x30001", f"steps[{k}].conditions[0].filters": 1,
                        f"steps[{k}].conditions[0].filter": 16, f"steps[{k}].conditions[0].filter_value": GOLD_PALADIN,
                        f"steps[{k}].conditions[0].count": n + 1,
                        f"steps[{k}].effects[0].action": 1, f"steps[{k}].effects[0].amount": 1000,
                        f"steps[{k}].effects[0].amount2": 0}.items()}},
            "_note": f"BT07/083#0 (CONT, your turn) with Gold Paladin rear-guards >= N -> +1000 per step: {note}"}


def soul_named(part, amount=2000):
    return {"from": "BT04/001#0",
            "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": part,
                    "steps[0].effects[0].amount": amount},
            "_note": f"BT04/001#0 (soul holds a named card) as name part {part}, declared by this mod so it does not need "
                     "the mod of the named card"}


HAND = {
    # ---- Genesis ----
    "BT14/004": {
        0: {"from": "BT09/002#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": "BT01/008#1:steps[0].selects[0]",
                        "steps[0].effects[0]": DRAW, "steps[0].effects[1]": STAND_CHOSEN},
            "set": {**LB4, **MAY, "steps[0].costs[0].cost": "0x90002", "steps[0].effects[0].amount": 2,
                    **at("steps[0].selects[0]", filters=1, filter=16, filter_value=GENESIS, number="0x20001", chooser=256)},
            "_note": "BT09/002#0 (VC attacks a vanguard, may pay) with LB4, [SB9]: draw two, up to two Genesis rear-guards stand"},
        1: {"from": "D-BT13/061#0",
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].effects[0]", target="0x5f0001", target_filters=1, target_filter=16,
                         target_filter_value=GENESIS, amount=3)},
            "_note": "D-BT13/061#0 (a CONT granting a row to other cards, action 88) on VC: your Genesis guardians get hidden "
                     "row #3 (put into the drop from GC -> into the soul, only in a battle where your vanguard is attacked, "
                     "one per battle through engine 10.6.91 condition 1063 / action 904; every such guardian until 0.1.14)",
            "_close": EXE_OK + "CONT targets go through the query (0x5f = GC) and action 88 is status 47 "
                               "AppendAutoAbility, as retail D-BT13/061#0's CONT grant"},
    },
    "BT14/005": {0: {
        "from": "PR/0079#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": CB_COST, "steps[0].costs[2]": DISCARD},
        "clear": ["steps[0].conditions[0]"],
        "set": {**LB4, "flags": "0x10001", "circle": 1, "steps[0].costs[0].cost": CB1, "steps[0].costs[1].cost": SB3,
                **at("steps[0].costs[2]", filters=1, filter=16, filter_value=GENESIS, cost="0x30003"),
                "steps[0].effects[1].amount": 5000},
        "_note": "PR/0079#0 (end of the battle this attacked, event 11 as printed 'attacked', 1/turn, stand) on VC with LB4, "
                 "[CB1 & SB3 & discard three Genesis], +5000"}},
    "BT14/013": {1: quintet(GENESIS)},
    "BT14/027": {
        0: {"from": "BT06/001#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[1]": CRIT_EOT},
            "set": {"flags": "0x10000", "steps[0].costs_count": 1, "steps[0].costs[0].cost": SB3, "steps[0].effects_count": 2,
                    "steps[0].effects[1].duration": 2},
            "_note": "TD13/002#0 (the same card): BT06/001#0 with may SB3 and +1 critical"},
        1: {"from": "BT02/004#0", "set": {"steps[0].effects[0].duration": 2},
            "_note": "BT02/004#0's row says until end of turn; this card's text says until end of that battle (as TD13/002)"}},
    "BT14/029": {1: {
        "from": "BT05/076#0",
        "clear": ["steps[0].conditions[0]"],
        "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 7, "triggers[0].filters": 2,
                "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": GENESIS, "triggers[0].filter2": 22,
                "triggers[0].filter2_value": 3, "steps[0].effects[0].amount": 1},
        "_note": "BT05/076#0 (may Soul Charge) on RC, event 7 boosts a Genesis AND grade 3 (filter 22), SC1"}},
    **{code: {0: {"from": "BT05/076#0", "set": {"triggers[0].event": 192, "steps[0].conditions[0].filter_value": GENESIS},
                  "_note": "BT05/076#0 (may SC2, clan vanguard) on event 192 (this card from the soul to the drop, the author's "
                           "BT11/028 fix)"}}
       for code in ("BT14/068", "BT14/071")},
    **{code: {0: {"from": "BT02/005#0",
                  "entries": {"steps[0].conditions[0]": VG_CLAN},
                  "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 907, "triggers[0].filters": 1,
                          "triggers[0].filter": 1, "triggers[0].filter_value": card,
                          "steps[0].conditions[0].filter_value": GENESIS},
                  "_note": "BT02/005#0 (+3000 EOT) on RC, engine event 907 (10.6.92 otherev.c: the game's 192 'this card "
                           "from the soul to the drop' for any of your cards) filtered to this card's name, Genesis vanguard. "
                           "Until 0.1.15 on event 193, which reaches only the card itself: never triggered (vgsim exe check)"}}
       for code, card in (("BT14/069", cid(69)), ("BT14/072", cid(72)))},
    "BT14/074": {0: drop_bottom_power(GENESIS, REGALIA)},
    "BT14/075": {1: soul_discard_draw(GENESIS)},
    # ---- Gold Paladin ----
    "BT14/002": {
        0: {"from": "PR/0070#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": THIS_BOTTOM,
                        "steps[1].effects[1]": CHOSEN_POWER, "steps[1].effects[2]": "PR/0070#0:steps[1].effects[1]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, **MAY, "circle_count": 1, "circle": 1, "triggers[0].event": 12, "triggers[0].join": 1, "triggers[1].join": 0, "triggers[1].event": 0,
                    **at("steps[0].costs[0]", filters=1, filter=2, filter_value=LIBERATOR, cost=CB1),
                    **at("steps[0].costs[1]", zone="0x30009", grade=2, grade_compare=2, cost="0x1000b"),
                    "steps[1].effects[1].amount": 10000, "steps[1].effects[1].target": "0x1f0000"},
            "_note": "PR/0070#0 (look at the top card, up to one GP to an open RC, the rest to the bottom) on VC event 12 with "
                     "LB4, [CB1-Liberator & a grade 2 or less rear-guard to the deck bottom]; the called unit +10000 EOT",
            "_close": EXE_OK + "the cost selector's zone (0x30009) gives the candidates for every type (0x1402dcd80)"},
        1: soul_named(SOLITARY_GANCELOT)},
    "BT14/003": {
        0: {"from": "BT09/007#0",
            "steps": {"1": "BT09/007#0:0"},
            "entries": {"steps[0].costs[1]": CB_COST, "steps[0].effects[0]": "DZ-BT06/FFR18#1:steps[0].effects[0]",
                        "steps[0].selects[0]": "DZ-BT06/FFR18#1:steps[0].selects[0]",
                        "steps[1].conditions[0]": "BT06/089#0:steps[0].conditions[0]",
                        "steps[1].effects[2]": SCHEDULE},
            "clear": ["steps[0].effects[1]", "steps[1].costs[0]", "steps[1].costs[1]"],
            "set": {**LB4, "steps": 2, "steps[0].costs[0].cost": CB2, "steps[0].costs[1].cost": SB2,
                    "steps[0].selects[0].zone": "0x10064", "steps[0].selects[0].number": "0x5",
                    "steps[0].selects[0].chooser": 0,
                    **at("steps[1].conditions[0]", zone="0x30001", filters=1, filter=16, filter_value=GOLD_PALADIN, count=5,
                         count_compare=5),
                    "steps[1].effects[2].amount": 3},
            "_note": "BT09/007#0 (ACT LB4, +10000 / +1 crit EOT) with [CB2 & SB2]: step 0 unlocks your locked cards "
                     "(DZ-BT06/FFR18#1's 'any number of locked cards' select on zone 0x10064 = YOUR locked cards, exe "
                     "0x1400b7d49; 0x10066 until 0.1.14 was any player's, so the opponent's could be unlocked too), step 1 "
                     "if you have exactly five Gold Paladin rear-guards: +10000 / +1 crit and hidden row #3 at the end of "
                     "the turn. The select is mode 5 (all of them, as EB07/005's rest): every locked card of yours is "
                     "unlocked (until 0.1.16 mode 1 with count 0xFFFF: you chose which)"},
        1: gp_count(range(4), "steps 1 .. 4 of five; hidden row #4 holds the fifth (a CONT applies four steps at most)")},
    "BT14/012": {1: quintet(GOLD_PALADIN)},
    "BT14/024": {0: look_one_call({"circle_count": 1, "circle": 1, "triggers[0].event": "0x5010d", "triggers[0].grade": 3,
                                   "triggers[0].filters": 1, "triggers[0].filter": 16, "triggers[0].filter_value": GOLD_PALADIN},
                                  {"steps[0].costs[0].cost": CB1},
                                  "PR/0070#0's look-and-call on PR/0003#0's trigger (drive check grade 3 <<clan>>) with [CB1]"),
                 1: {"from": "BT02/004#0", "set": {"steps[0].effects[0].duration": 2},
                     "_note": "BT02/004#0's row says until end of turn; this card's text says until end of that battle"}},
    "BT14/026": {0: look_one_call({"circle_count": 1, "circle": 2, "triggers[0].event": 119, **g3_to_vc(PART_AND, EZEL)},
                                  {"steps[0].costs[0].cost": CB1},
                                  "PR/0070#0's look-and-call on PR/0083#0's trigger (event 119) with part Ezel AND grade 3, [CB1]")},
    "BT14/056": {0: {
        "from": "BT02/005#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": VG_CLAN, "steps[0].costs[0]": CB_COST},
        "set": {**MAY, "triggers[0].event": 905, "triggers[0].filters": 1, "triggers[0].filter": 2,
                "triggers[0].filter_value": LIBERATOR, "steps[0].conditions[0].filter_value": GOLD_PALADIN,
                **at("steps[0].conditions[1]", zone="0x20093", filters=0, filter=0, filter_value=0),
                "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 5000},
        "_note": "BT02/005#0 (+N EOT) on engine event 905 (10.6.92 otherev.c: the game's 307 'your unit's attack hits a "
                 "vanguard' for your OTHER units only) filtered to Liberator; conditions: Gold Paladin vanguard, the "
                 "opponent's vanguard was attacked; [CB1]. Until 0.1.15 on 307 (this unit too: Dolgal is a Liberator) with "
                 "a step condition 0x2e0006 that no retail row uses",
        "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): the hit event is read during the battle, so 'the opponent's vanguard is being attacked' names the unit that was hit; both codes pass the exe checks"}},
    "BT14/058": {0: {"from": "PR/0083#0", "set": {"triggers[0].filter_value": GOLD_PALADIN},
                     "_note": "PR/0083#0 with clan 6"}},
    "BT14/060": {0: {
        "from": "BT09/046#0",
        "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].effects[2]": "BT05/076#0:steps[0].effects[0]"},
        "set": {**MAY, "triggers[0].join": 1, "triggers[0].event": 2, "triggers[1].join": 0, "triggers[1].event": 0,
                "steps[0].conditions[0].filter_value": EZEL, "steps[0].effects[2].amount": 1},
        "_note": "BT09/046#0 ([CB1] top card to damage, hidden row #1 returns one at the end of the turn) on event 2 only, "
                 "vanguard with Ezel, SC1"}},
    "BT14/061": {0: drop_bottom_power(GOLD_PALADIN, GANCELOT)},
    "BT14/062": {0: {
        "from": "BT02/025#0",
        "entries": {"steps[0].selects[0]": TURN_FACE_UP, "steps[0].effects[0]": FACE_UP},
        "set": {**MAY, "steps[0].conditions[0].filter_value": GOLD_PALADIN, "steps[0].selects[0].number": "0x20001"},
        "_note": "BT02/025#0 ([SB2] placed on RC, clan vanguard, may pay) with BT02/048#0's 'turn face up', up to two"}},
    "BT14/063": {1: {
        "from": "BT08/091#0",
        "steps": {"1": "EB03/014#1:1", "2": "BT09/037#0:3"},
        "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": LOOK, "steps[1].effects[0]": CALL_REST,
                    "steps[0].conditions[0]": VG_PART},
        "set": {"steps": 3, "triggers[0].filter": 2, "triggers[0].filter_value": EZEL,
                **at("steps[0].conditions[0]", zone="0x2002c", filter_value=EZEL),
                "steps[0].effects[0].target_number": 2, "steps[1].selects[0].filter_value": GOLD_PALADIN},
        "_note": "BT08/091#0 (event 30, hit in the battle this boosted X) filtered to Ezel, [soul]: look at two (EB03/014#1), up "
                 "to two Gold Paladin called at REST (action 29), then the rest to the bottom in its OWN step (BT09/037#0's step 3, "
                 "action 41 on the looked cards). 0.1.6 had the 41 in the call's step (PR/0070#0's shape, which calls with "
                 "action 4): the user saw the rest stay on top (2026-11-06); every retail row with a REST call (29) puts the 41 "
                 "in a later step. Step-0 condition kind 5 zone 0x2002c + Ezel = your vanguard with Ezel is in this "
                 "battle (zone low 0x2c, 0x1400b7739), so the boosted unit is that vanguard (until 0.1.16 an Ezel "
                 "rear-guard counted too)"}},
    # ---- Kagero ----
    "BT14/006": {
        0: {"from": "BT08/002#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": LOCK_COST,
                        "steps[0].effects[0]": SELF_GRANT_BATTLE},
            "clear": ["steps[0].selects[0]"],
            "set": {"steps[0].costs[0].cost": CB1, **at("steps[0].costs[1]", filters=1, filter=16, filter_value=KAGERO),
                    "steps[0].effects[0].duration": 1, "steps[0].effects[0].amount": 3},
            "_note": "BT08/002#0 (ACT VC LB4, 1/turn) with [CB1 & lock a Kagero rear-guard]: grants hidden row #3 to this unit "
                     "until end of turn"},
        1: soul_named(DAUNTLESS_DRIVE)},
    "BT14/031": {0: {"from": "BT08/046#0",
                     "set": {"circle_count": 1, "circle": 1, "triggers[0].event": 12, "steps[0].conditions[0].count": 12000,
                             "steps[0].conditions[0].count_compare": 1, "steps[0].effects[0].amount": 10000},
                     "_note": "BT08/046#0 (battle opponent's power) on VC, attacks a vanguard, 12000 or greater, +10000"}},
    "BT14/033": {0: {"from": "TD06/012#0",
                     "set": {**MAY, "triggers[0].filter": 2, "triggers[0].filter_value": DAUNTLESS,
                             "steps[0].costs[0].cost": SB1, "steps[0].effects[0].amount": 6000},
                     "_note": "TD06/012#0 (boosts X -> boosted +N) with part Dauntless, [SB1], +6000"}},
    "BT14/034": {1: {
        "from": "BT02/005#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].costs[0]": SOUL_COST,
                    "steps[0].selects[0]": OPP_CHOOSES_RG, "steps[0].effects[0]": RETIRE},
        "set": {**MAY, "circle_count": 1, "circle": 2, "triggers[0].event": 328,
                "steps[0].conditions[0].filter_value": KAGERO},
        "_note": "BT02/005#0 on RC, event 328 (the author's 'put into the drop by your card'), Kagero vanguard, [soul]: your "
                 "opponent chooses a rear-guard and retires it"}},
    "BT14/077": {0: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_PART,
                    "steps[1].effects[0]": "BT02/006#0:steps[0].effects[0]"},
        "clear": ["steps[1].selects[0]", "steps[1].conditions[0]"],
        "set": {"circle_count": 2, "circle": "0x20001", "steps[0].costs[0].cost": CB1,
                "steps[0].conditions[0].filter_value": SEAL_DRAGON, "steps[1].effects[0].duration": 1},
        "_note": "BT02/048#0 (ACT, vanguard check in step 1) on VC/RC with [CB1]: BT02/006#0's 'opponent's units cannot "
                 "intercept' until end of turn"}},
    "BT14/078": {0: {"from": "PR/0083#0", "set": {"triggers[0].filter_value": KAGERO},
                     "_note": "PR/0083#0 with clan 8"}},
    "BT14/081": {0: {"from": "BT04/010#0",
                     "set": {"circle_count": 2, "circle": "0x20001", "triggers[0].event": "0x500a5", "triggers[0].grade": 2,
                             "steps[0].conditions[0].filter_value": KAGERO, "steps[0].effects[0].amount": 3000},
                     "_note": "BT04/010#0 on VC/RC, event 0x500a5 (attacks a grade 2 unit; DZ-BT01/012#1's event 165 with "
                              "'= grade'), Kagero vanguard, +3000"}},
    "BT14/083": {1: soul_discard_draw(KAGERO)},
    # ---- Murakumo ----
    "BT14/014": {0: {
        "from": "BT09/022#0",
        "entries": {"steps[0].selects[0]": BREAK_RIDE + ":steps[0].selects[0]",
                    "steps[0].effects[0]": BREAK_RIDE + ":steps[0].effects[0]"},
        "clear": ["steps[0].conditions[0]"],
        "set": {**LB4, **MAY, "triggers[0].event": 5, "triggers[0].filters": 1, "triggers[0].filter": 16,
                "triggers[0].filter_value": MURAKUMO, "triggers[0].join": 1, "triggers[1].join": 0, "triggers[1].event": 0, "steps[0].effects[0].amount": 10000,
                "steps[1].selects[0].number": "0x20002", "steps[2].effects[0].amount": 3},
        "_note": "BT09/022#0 ([CB1] choose a unit, search up to N with the same name, call, return at the end of the turn: "
                 "hidden row #3) on EB01/034#2's trigger (a Murakumo rides this unit), LB4; the chosen unit is your vanguard "
                 "and gets +10000; up to two",
        "_close": EXE_OK + "zone low 0x1f = same name as select 0's chosen card (0x1400b60ac, list kept until the "
                           "next select starts); 0x6b at the end of the turn = this turn's Call history by this card"}},
    "BT14/015": {
        0: {"from": "BT09/007#0",
            "entries": {"steps[0].costs[0]": LOCK_COST, "steps[0].selects[0]": "BT09/092#0:steps[0].selects[0]",
                        "steps[0].effects[0]": CHOSEN_POWER},
            "clear": ["steps[0].costs[1]", "steps[0].effects[1]"],
            "set": {**at("steps[0].costs[0]", filters=1, filter=16, filter_value=MURAKUMO, cost="0x20022"),
                    **at("steps[0].selects[0]", zone="0x10001", filter=1, filter_value=cid(15), number="0x30001"),
                    "steps[0].effects[0].amount": 10000},
            "_note": "BT09/007#0 (ACT VC LB4) with [lock two Murakumo rear-guards]: up to three of your units named this "
                     "card +10000 EOT"},
        1: {"from": "BT09/022#0",
            "entries": {"steps[1].selects[0]": "BT09/047#0:steps[0].selects[0]"},
            "clear": ["steps[0].conditions[0]", "steps[0].selects[0]"],
            "set": {**MAY, "triggers[0].join": 1, "triggers[0].event": 1, "triggers[1].join": 0, "triggers[1].event": 0, "steps[0].costs[0].cost": CB2,
                    "steps[1].selects[0].filter_value": cid(15), "steps[2].effects[0].amount": 3},
            "_note": "BT09/022#0 on event 1 (placed on VC), [CB2]: a card named this card from the deck to RC, shuffle, "
                     "hidden row #3 returns it to the hand at the end of the turn"}},
    "BT14/016": {1: quintet(MURAKUMO)},
    "BT14/036": {0: {
        "from": "BT06/038#0",
        "steps": {"1": "BT09/022#0:1", "2": "BT09/022#0:2"},
        "entries": {"steps[0].conditions[1]": "BT06/005#0:steps[0].conditions[0]", "steps[0].costs[0]": CB_COST,
                    "steps[1].selects[0]": "BT09/047#0:steps[0].selects[0]"},
        "clear": ["steps[0].selects[0]", "steps[0].effects[0]"],
        "set": {**MAY, "steps": 3, "steps[0].conditions[0].filter_value": MURAKUMO, "steps[0].conditions[1].count": MURAKUMO,
                "steps[0].conditions[1].count_compare": 0, "steps[0].costs[0].cost": CB1,
                "steps[1].selects[0].filter_value": cid(36), "steps[2].effects[0].amount": 1},
        "_note": "BT06/038#0 (VC/RC hits a vanguard, clan vanguard) + BT06/005#0's 'boosted by a <<clan>>' (kind 300), [CB1]: "
                 "this card's name from the deck to RC, shuffle (BT09/022#0), hidden row #1 puts it on the deck bottom "
                 "at the end of the turn (BT09/022#1)"}},
    **{code: {i: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_CLAN,
                    "steps[1].selects[0]": "DZ-BT03/036#1:steps[1].selects[0]",
                    "steps[1].effects[0]": "DZ-BT03/036#1:steps[1].effects[0]"},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps[0].costs[0].cost": SB1, "steps[0].conditions[0].filter_value": MURAKUMO},
        "_note": "BT02/048#0 (ACT RC, vanguard check in step 1) with [SB1]: move this unit to an open RC (DZ-BT03/036#1, "
                 "action 75)"}} for code, i in (("BT14/037", 0), ("BT14/090", 1))},
    "BT14/089": {0: {
        "from": "TD06/012#0",
        "steps": {"0": "DZ-BT01/017#1:0", "1": "DZ-BT01/017#1:1"},
        "entries": {"steps[1].conditions[0]": "BT03/035#0:steps[0].conditions[0]",
                    "steps[1].effects[0]": "TD06/012#0:steps[0].effects[0]"},
        "clear": ["steps[1].conditions[1]"],
        "set": {"flags": 0, "steps": 2, "triggers[0].filter": 16, "triggers[0].filter_value": MURAKUMO,
                **at("steps[0].selects[0]", zone="0x2b0000", number="0x5"),
                **at("steps[1].conditions[0]", zone="0x1001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                     count=2, count_compare=1),
                "steps[1].effects[0].amount": 3000},
        "_note": "TD06/012#0's trigger (boosts a <<clan>>) on DZ-BT01/017#1's two steps (a select, then a condition on "
                 "it): step 0 takes the boosted unit (0x2b0000, mode 5), step 1 counts your units with the same name as "
                 "that chosen card (zone low 0x1f, 0x1400b60ac) >= 2 -> the boosted unit +3000 EOB. Until 0.1.16 zone "
                 "low 0x5d, which is 'a different name from this card': true on almost every board"}},
    # ---- Narukami ----
    "BT14/007": {0: {
        "from": BREAK_RIDE,
        "steps": {"1": "BT03/002#1:0"},
        "entries": {"steps[0].costs[0]": CB_COST, "steps[1].effects[0]": RETIRE},
        "clear": ["steps[0].effects[1]", "steps[1].costs[0]", "steps[1].costs[1]"],
        "set": {**LB4, **MAY, "steps": 2, "triggers[0].filter_value": NARUKAMI, "steps[0].costs[0].cost": CB1,
                "steps[0].effects[0].amount": 10000, "steps[1].selects[0].number": "0x20001"},
        "_note": "Break Ride EB01/034#2 with [CB1]: your vanguard +10000 EOT; step 1 your opponent chooses two rear-guards "
                 "(BT03/002#1) and retires them"}},
    "BT14/008": {
        0: {"from": "BT09/007#0",
            "entries": {"steps[0].effects[0]": "BT01/009#1:steps[0].effects[0]",
                        "steps[0].effects[1]": "BT01/009#1:steps[0].effects[0]"},
            "clear": ["steps[0].costs[1]"],
            "set": {**at("steps[0].costs[0]", filters=1, filter=2, filter_value=ERADICATOR, cost="0x30001"),
                    "steps[0].effects[1].target": "0xe0001"},
            "_note": "BT09/007#0 (ACT VC LB4) with [CB3-Eradicator]: retire the opponent's rear-guards (BT01/009#1, 0xe000e) "
                     "and yours (0xe0001)",
            "_close": EXE_OK + "zone high 0xe resolves like 3 (rear-guards) in zone_high_resolve 0x1400b8980"},
        1: {"from": "PR/0067#1",
            "entries": {"steps[0].effects[0]": "DZ-LBT01/097#0:steps[0].effects[0]",
                        "steps[0].effects[1]": "DZ-BT04/067#1:steps[0].effects[0]"},
            "set": {**at("steps[0].effects[0]", target="0x210000", amount=1, amount2=2000, duration="0x80000"),
                    **at("steps[0].effects[1]", amount2=2000, duration="0x80000")},
            "_note": "PR/0067#1 (CONT VC during your turn) with +2000 per your open RC (action 334, DZ-LBT01/097#0) and per "
                     "your opponent's open RC (action 80, DZ-BT04/067#1)",
            "_close": EXE_OK + "actions 334 / 80 are status 1 Power with a per-x amount (action -> status table), "
                               "which a CONT applies like any status"}},
    "BT14/017": {0: {"from": "PR/0083#0",
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": OPP_CHOOSES_RG, "steps[0].effects[0]": RETIRE},
                     "set": {**MAY, **g3_to_vc(PART_AND, ERADICATOR), "steps[0].costs[0].cost": CB1},
                     "_note": "PR/0083#0's trigger with part Eradicator AND grade 3, [CB1]: your opponent retires one of "
                              "his or her rear-guards"}},
    "BT14/038": {0: {"from": "PR/0083#0",
                     "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": RETIRE},
                     "set": {**MAY, "triggers[0].filter_value": NARUKAMI, "steps[0].selects[0].zone": "0x3000f"},
                     "_note": "PR/0083#0 (clan 12, grade 3) with [soul]: retire one of your opponent's front row rear-guards"}},
    "BT14/039": {1: {
        "from": "BT02/048#0",
        "entries": {"steps[1].selects[0]": "EB01/034#2:steps[0].selects[0]", "steps[1].effects[0]": GRANT},
        "clear": ["steps[1].conditions[0]"],
        "set": {**at("steps[1].selects[0]", filters=1, filter=2, filter_value=ERADICATOR), "steps[1].effects[0].amount": 2},
        "_note": "BT02/048#0 (ACT RC [soul]): choose your vanguard with Eradicator, grant hidden row #2 until end of turn"}},
    "BT14/095": {0: {
        "from": "BT02/005#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].costs[0]": CB_COST,
                    "steps[0].selects[0]": "BT09/092#0:steps[0].selects[0]", "steps[0].effects[0]": CHOSEN_POWER},
        "set": {**MAY, "circle_count": 1, "circle": 2, "triggers[0].event": 328, "steps[0].conditions[0].filter_value": NARUKAMI,
                "steps[0].costs[0].cost": SB1, "steps[0].selects[0].filter_value": NARUKAMI, "steps[0].selects[0].chooser": 0},
        "_note": "BT02/005#0 on RC, event 328, Narukami vanguard, [SB1]: another Narukami +3000 EOT"}},
    "BT14/096": {0: {"from": "BT04/029#0", "set": {"steps[0].selects[0].filter_value": NARUKAMI},
                     "_note": "BT04/029#0 (as BT13/096) with clan 12"}},
    "BT14/097": {1: soul_discard_draw(NARUKAMI)},
    # ---- Neo Nectar ----
    "BT14/018": {
        0: {"from": "BT09/007#0",
            "steps": {"1": "EB03/014#1:1"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": LOCK_COST, "steps[0].effects[0]": LOOK,
                        "steps[1].effects[1]": CHOSEN_POWER, "steps[1].effects[2]": SHUFFLE},
            "clear": ["steps[0].effects[1]"],
            "set": {"steps": 2, "steps[0].costs[0].cost": CB1,
                    **at("steps[0].costs[1]", filters=1, filter=16, filter_value=NEO_NECTAR),
                    "steps[0].effects[0].target_number": 5,
                    **at("steps[1].selects[0]", filter_value=NEO_NECTAR, place=0, number="0x10002"),
                    "steps[1].effects[1].amount": 5000, "steps[1].effects[1].target": "0x1f0000"},
            "_note": "BT09/007#0 (ACT VC LB4) with [CB1 & lock a Neo Nectar rear-guard]: look at five, up to one Neo Nectar "
                     "to RC (EB03/014#1), shuffle, it gets +5000 EOT"},
        1: {"from": "BT02/057#0", "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 2000},
            "_note": "BT02/057#0 on VC, +2000 (as BT13/010#1)"}},
    "BT14/019": {0: {
        "from": "BT09/010#1",
        "steps": {"2": BREAK_RIDE + ":0"},
        "entries": {"steps[1].selects[1]": "BT09/010#1:steps[1].selects[0]",
                    "steps[1].effects[1]": "BT09/010#1:steps[1].effects[0]",
                    "steps[1].effects[2]": "BT09/010#1:steps[1].effects[1]"},
        "clear": ["steps[2].effects[1]"],
        "set": {**LB4, **MAY, "kind": 2, "circle_count": 0, "circle": 0, "steps": 3, "triggers[0].join": 1,
                "triggers[0].event": 5, "triggers[0].filters": 1, "triggers[0].filter": 16, "triggers[0].filter_value": NEO_NECTAR,
                **at("steps[0].selects[0]", filters=1, filter=16, filter_value=NEO_NECTAR, filter2=0, filter2_value=0,
                     number="0x20001", chooser=256),
                "steps[1].selects[0].number": "0x10002",
                **at("steps[1].selects[1]", zone="0x500f6", number="0x10002"),
                "steps[1].effects[1].target": "0x1c0000", "steps[2].effects[0].amount": 10000},
        "_note": "BT09/010#1 ([CB1] choose rear-guards, search the same name, call, shuffle) on EB01/034#2's trigger (a Neo "
                 "Nectar rides this unit), LB4: up to two Neo Nectar rear-guards (step 0); step 1 has two deck selects, up to "
                 "one each, called: select 0 on zone low 0x1f (the game's: the same name as the LAST chosen rear-guard, "
                 "0x1400b60fe) and select 1 on zone low 0xF6 (engine 10.6.93 namesel.c: the same name as the FIRST one, only "
                 "when two were chosen), then shuffle; step 2 your vanguard +10000 EOT. Until 0.1.17 one select of up to two "
                 "on 0x1f: only the second chosen rear-guard's name could be found"}},
    "BT14/041": {0: {
        "from": "BT06/038#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": CB_COST,
                    "steps[0].selects[0]": "BT09/047#0:steps[0].selects[0]", "steps[0].effects[0]": CALL_REST,
                    "steps[0].effects[1]": SHUFFLE},
        "set": {**MAY, "steps[0].conditions[0].filter_value": NEO_NECTAR, "steps[0].costs[0].cost": CB1,
                "steps[0].costs[1].cost": SB1, "steps[0].selects[0].filter_value": cid(42)},
        "_note": "BT06/038#0 (VC/RC hits a vanguard, clan vanguard) with [CB1 & SB1]: Maiden of Cherry Stone from the deck "
                 "called at REST (action 29), shuffle"}},
    "BT14/042": {0: {
        "from": "BT08/091#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].costs[0]": THIS_BOTTOM,
                    "steps[0].selects[0]": "BT09/047#0:steps[0].selects[0]", "steps[0].effects[0]": CALL_REST,
                    "steps[0].effects[1]": SHUFFLE},
        "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                "steps[0].conditions[0].filter_value": NEO_NECTAR, "steps[0].costs[0].cost": "0x1000a",
                "steps[0].selects[0].filter_value": cid(41)},
        "_note": "BT08/091#0 (event 30) with [this unit on top of the deck: cost type 0xA on this unit, as retail "
                 "BT05/022#0], Neo Nectar vanguard: Maiden of Cherry Bloom from the deck called at REST, shuffle. Until "
                 "0.1.16 cost 0x14 (reveal + deck: pay kind 0x11 sets no top flag, maybe the bottom)"}},
    "BT14/098": {0: {"from": "PR/0005#0",
                     "set": {"steps[0].conditions[0].filter_value": NEO_NECTAR, "steps[0].costs[0].cost": CB1,
                             "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 16,
                             "steps[0].costs[0].filter_value": NEO_NECTAR, "steps[0].effects[0].amount": 4000},
                     "_note": "PR/0005#0 with clan 25, [CB1] filtered to the clan, +4000 (as BT13/063)"}},
    "BT14/099": {0: {"from": "TD07/010#0", "set": {"steps[0].selects[0].filter_value": NEO_NECTAR},
                     "_note": "TD07/010#0 (as BT13/047) with clan 25"}},
    "BT14/100": {1: {
        "from": "BT08/091#0",
        "steps": {"1": "EB03/014#1:1"},
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": LOOK,
                    "steps[1].effects[0]": CALL_REST, "steps[1].effects[1]": SHUFFLE},
        "set": {"steps": 2, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                "steps[0].conditions[0].filter_value": NEO_NECTAR, "steps[0].effects[0].target_number": 5,
                **at("steps[1].selects[0]", zone="0x1a0009", filter_value=NEO_NECTAR, grade=1, grade_compare=5, place=0,
                     number="0x10002")},
        "_note": "BT08/091#0 (event 30), Neo Nectar vanguard, [soul]: look at five, up to one grade 1 Neo Nectar called at "
                 "REST, shuffle"}},
    "BT14/102": {0: {
        "from": "BT09/047#0",
        "steps": {"1": "EB03/014#1:1"},
        "entries": {"steps[0].effects[0]": LOOK, "steps[1].effects[1]": SHUFFLE},
        "clear": ["steps[0].selects[0]", "steps[0].effects[1]"],
        "set": {"steps": 2, "steps[0].conditions[0].filter_value": NEO_NECTAR, "steps[0].effects[0].target_number": 4,
                **at("steps[1].selects[0]", filter=2, filter_value=MUSKETEER, place=0, number="0x10002")},
        "_note": "BT09/047#0 (ACT RC [CB1 & this unit to the deck bottom], clan vanguard): look at four, up to one Musketeer "
                 "to RC (EB03/014#1), shuffle"}},
    # ---- Royal Paladin ----
    "BT14/001": {
        0: {"from": "BT08/002#0",
            "steps": {"1": "BT04/002#0:0"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": LOCK_COST, "steps[0].effects[0]": RETIRE},
            "clear": ["steps[1].conditions[0]", "steps[1].costs[0]"],
            "set": {"steps": 2, "steps[0].costs[0].cost": CB1,
                    **at("steps[0].costs[1]", filters=1, filter=2, filter_value=JEWEL_KNIGHT),
                    "steps[0].selects[0].zone": "0x3000f", "steps[0].selects[0].chooser": 256,
                    **at("steps[1].selects[0]", zone="0x50001", filter=2, filter_value=JEWEL_KNIGHT, grade=0, grade_compare=0,
                         place=0)},
            "_note": "BT08/002#0 (ACT VC LB4, 1/turn) with [CB1 & lock a Jewel Knight rear-guard]: retire up to one of your "
                     "opponent's front row rear-guards; step 1 a Jewel Knight from the deck to RC, shuffle (BT04/002#0)"},
        1: soul_named(PURE_HEART_ASHLEI)},
    "BT14/009": {
        0: {"from": "BT04/010#0",
            "entries": {"steps[0].effects[0]": "D-BT02/095#0:steps[0].effects[0]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, "circle": 1, "steps[0].effects[0].target_filter_value": SANCTUARY,
                    "steps[0].effects[0].amount": 3000},
            "_note": "BT04/010#0 (attacks a vanguard) on VC with LB4: all your units with Sanctuary of Light +3000 EOT "
                     "(D-BT02/095#0's target)"},
        1: {"from": "BT04/002#0",
            "set": {**MAY, "triggers[0].join": 1, "triggers[0].event": 1, "triggers[1].join": 0, "triggers[1].event": 0,
                    **at("steps[0].selects[0]", zone="0x50001", filter=2, filter_value=SANCTUARY, grade=0, grade_compare=0,
                         place=0)},
            "clear": ["steps[0].conditions[0]"],
            "_note": "BT04/002#0 ([CB2] search, call, shuffle) on event 1 only, no vanguard check: a card with Sanctuary of "
                     "Light"}},
    "BT14/010": {1: {"from": "BT05/074#0",
                     "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {"steps[0].conditions[0].filter_value": ASHLEI, "steps[0].selects[0].filter_value": ROYAL_PALADIN},
                     "_note": "BT05/074#0 (RC hits a vanguard: a <<clan>> +3000) with a vanguard with Ashlei"}},
    "BT14/011": {1: quintet(ROYAL_PALADIN)},
    "BT14/021": {1: {
        "from": OWN_RIDE,
        "entries": {"steps[0].conditions[0]": SOUL_NAMED, "steps[0].selects[0]": DECK_SEARCH, "steps[0].effects[0]": CALL,
                    "steps[0].effects[1]": SHUFFLE},
        "set": {"triggers[0].filter": 1, "triggers[0].filter_value": cid(46), "steps[0].conditions[0].filter_value": cid(23),
                **at("steps[0].selects[0]", zone="0x50001", filter=2, filter_value=SANCTUARY, grade=0, grade_compare=0,
                     place=0)},
        "_note": "EB01/016#0 (event 4: this unit rides X) with Little Storm, Planet Lancer in the soul: a Sanctuary of Light "
                 "from the deck to RC, shuffle (as BT12/031)"}},
    "BT14/022": {0: {"from": "PR/0083#0",
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": DECK_SEARCH, "steps[0].effects[0]": CALL,
                                 "steps[0].effects[1]": SHUFFLE},
                     "set": {**MAY, **g3_to_vc(PART_AND, JEWEL_KNIGHT), "steps[0].costs[0].cost": CB1,
                             "steps[0].selects[0].filter_value": ROYAL_PALADIN, "steps[0].selects[0].place": 0},
                     "_note": "PR/0083#0's trigger with Jewel Knight AND grade 3, [CB1]: a grade 1 or less Royal Paladin "
                              "from the deck to RC, shuffle (BT04/002#0)"}},
    "BT14/023": {
        0: {"from": "BT06/026#0",
            "set": {"triggers[0].filter_value": cid(46), "steps[1].selects[0].filter_value": cid(9),
                    "steps[1].selects[0].filter2_value": cid(21)},
            "_note": "BT06/026#0 (a named card rides this: look at seven, one of two named cards to the hand) with Little Storm, "
                     "Planetal Dragon or Determinator"},
        1: {"from": "BT09/023#1",
            "set": {"triggers[0].filter_value": cid(46), "triggers[0].filter2_value": ROYAL_PALADIN},
            "_note": "BT09/023#1 (a <<clan>> not named X rides this: may call this card) with Royal Paladin, Little Storm"}},
    "BT14/046": {1: {
        "from": "BT06/026#0",
        "entries": {"steps[0].conditions[0]": SOUL_NAMED, "steps[1].effects[0]": "BT01/014#0:steps[0].effects[0]",
                    "steps[0].conditions[1]": VG_CLAN},
        "set": {"triggers[0].filters": 2, "triggers[0].filter": "0x10003", "triggers[0].filter_value": cid(21),
                "steps[0].conditions[1].filter_value": ROYAL_PALADIN,
                "triggers[0].filter2": 22, "triggers[0].filter2_value": 2, "steps[0].conditions[0].filter_value": cid(23),
                **at("steps[1].selects[0]", filters=1, filter=1, filter_value=cid(21), filter2=0, filter2_value=0)},
        "_note": "BT06/026#0 (rode upon: look at seven, a named card) with 'not named Determinator AND grade 2', Planet Lancer "
                 "in the soul: Determinator ridden (action 132, BT01/014#0), shuffle. The rider's clan: step-0 condition "
                 "Royal Paladin vanguard (the rider IS the vanguard when this resolves; two trigger filters at most)"}},
    "BT14/048": {0: drop_bottom_power(ROYAL_PALADIN, ASHLEI)},
    "BT14/049": {1: {
        "from": "TD06/012#0",
        "entries": {"steps[0].conditions[0]": "BT03/035#0:steps[0].conditions[0]"},
        "clear": ["steps[0].costs[0]"],
        "set": {"flags": 0, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                **at("steps[0].conditions[0]", zone="0x30006", filter=2, filter_value=JEWEL_KNIGHT, grade=0, grade_compare=0,
                     count=3, count_compare=1),
                "steps[0].effects[0].amount": 3000},
        "_note": "TD06/012#0 (boosts -> boosted +N) on any boost with BT03/035#0's count: three or more of your other "
                 "Jewel Knight rear-guards"}},
}

HIDDEN = {
    "BT14/004": [{"from": "DZ-BT06/048#1",
                  "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": VG_CLAN,
                              "steps[0].effects[1]": "DZ-BT06/048#1:steps[0].effects[0]"},
                  "set": {"flags": 0, "steps[0].conditions_count": 2, "steps[0].effects_count": 2,
                          **at("steps[0].conditions[0]", zone="0x2002c", filters=0, filter=0, filter_value=0),
                          **at("steps[0].conditions[1]", kind=1063, zone=0, filters=0, filter=0, filter_value=0, count=1,
                               count_compare=0),
                          **at("steps[0].effects[0]", action=904, target="0x230000", amount=1)},
                  "_note": "hidden row #3 granted to Genesis guardians: put into the drop from GC -> into the soul (DZ-BT06/048#1, "
                           "as TD13/012's), if your vanguard is the attacked unit (zone 0x2002c) and slot 1 is not used in this "
                           "battle (engine 10.6.91 oncebattle.c: condition 1063 count 1; effects[0] = action 904 amount 1 marks "
                           "it, on this card (0x230000) before effects[1] moves it): one guardian per battle, as printed"}],
    "BT14/003": [{"from": "BT01/028#0",
                  "set": {"kind": 0, "circle_count": 0, "circle": 0, "triggers[0].event": 35},
                  "_note": "hidden row #3: at the end of the turn, SC1 and a damage card face up (BT01/028#0's steps)"},
                 {**gp_count(range(4, 5), "hidden row #4: the fifth Gold Paladin rear-guard (CONT rows apply four steps)"),
                  "_note": "hidden row #4: +1000 with five Gold Paladin rear-guards, the step #1 has no room for"}],
    "BT14/006": [{"from": "PR/0003#0",
                  "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": RETIRE, "steps[0].effects[1]": POWER_EOT},
                  "set": {"kind": 0, "triggers[0].event": "0x1010d", "triggers[0].grade": 1,
                          "triggers[0].filter_value": KAGERO,
                          **at("steps[0].selects[0]", zone="0x30011", grade=1, grade_compare=2, chooser=256),
                          "steps[0].effects[1].amount": 3000},
                  "_note": "hidden row #3: drive check grade 1+ Kagero: retire up to one opponent's grade 1 or less "
                           "rear-guard, this unit +3000 EOT"}],
    "BT14/014": [{"from": "BT09/022#1", "set": {"steps[0].effects[0].action": 28, "steps[0].effects[0].target": "0x6b0000"},
                  "_note": "hidden row #3: the called units back to the hand at the end of the turn (BT09/022#1 with "
                           "action 28, target 0x6b0000: 0x870000 left them on RC, user 2026-11-04)"}],
    "BT14/015": [{"from": "BT09/022#1", "set": {"steps[0].effects[0].action": 28, "steps[0].effects[0].target": "0x6b0000"},
                  "_note": "hidden row #3: the called unit back to the hand at the end of the turn"}],
    "BT14/036": [{"from": EOT_RETURN_BOTTOM, "set": {"steps[0].effects[0].target": "0x6b0000"},
                  "_note": "hidden row #1: the called unit to the deck bottom at the end of the turn. Target 0x6b0000 (every unit "
                           "this ability called this turn), not BT09/022#1's 0x870000: 0x87 also keeps only cards in the "
                           "schedule record's list (resolver case 0x1400b45af, list 0x1400abb30 +0x70/+0x78), and after this "
                           "battle-phase call the unit stayed on RC (user 2026-11-04)"}],
    "BT14/039": [{"from": "BT02/005#0",
                  "set": {"kind": 0, "circle_count": 1, "circle": 1, "triggers[0].event": 328},
                  "_note": "hidden row #2: opponent's rear-guard put into the drop by your card: this unit +3000 EOT"}],
    "BT14/045": [{"from": "BT09/046#1", "_note": "hidden row #1: a damage card back to the deck, shuffle (BT09/046#0's)"}],
    "BT14/047": [{"from": "BT09/046#1", "_note": "hidden row #1: a damage card back to the deck, shuffle (BT09/046#0's)"}],
    "BT14/060": [{"from": "BT09/046#1", "_note": "hidden row #1: a damage card back to the deck, shuffle (BT09/046#0's)"}],
}

# Я units under Star-vader, "Omega" Glendios (BT15/000 #3) or Star-vader, "Яeverse" Cradle (BT15/006 #1) on VC: "your
# rear-guards with Я are also a <<Link Joker>>". Their own rows used action 382 on 0x30001 + filter, and the game put that
# status on ONE unit only (engine log 2026-11-06: Leo-pald had it, Cocytus and Venus Trap did not, so Lord kept them from
# attacking). Here every Я unit carries retail BT09/019#2's own-card form (382 on this card), on RC, while your vanguard is
# named Omega Glendios (id 17600) or Яeverse Cradle (id 17606; filter 1 = same name, so the SPs count). Hidden: no text.
REVERSE_VG = (17600, 17606)


def also_link_joker(vanguard_id):
    return {"from": "BT09/019#2",
            "entries": {"steps[0].conditions[0]": "BT05/014#0:steps[0].conditions[0]"},
            "set": {"circle_count": 1, "circle": 2, "steps[0].effects[0].amount": 15,
                    **at("steps[0].conditions[0]", filter=1, filter_value=vanguard_id)},
            "_note": f"hidden: on RC, this unit is also a <<Link Joker>> (BT09/019#2, action 382 on this card) while your "
                     f"vanguard is named as card {vanguard_id} (Omega Glendios / Яeverse Cradle grant it to Я rear-guards)"}


for _code in ['BT14/006', 'BT14/015', 'BT14/018', 'BT14/001']:
    HIDDEN.setdefault(_code, []).extend(also_link_joker(v) for v in REVERSE_VG)

# Edict Star-vader, Halcion (FC02/018): the same units get Boost / Intercept / a 5000 Shield auto and are also Link Joker
# while Halcion is your vanguard (tools/mod_pipeline/halcion_rows.py; the three hidden rows come after the Omega / Cradle ones)
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from halcion_rows import HALCION_ROWS  # noqa: E402
for _code in ['BT14/006', 'BT14/015', 'BT14/018', 'BT14/001']:
    HIDDEN.setdefault(_code, []).extend(HALCION_ROWS)


STATS = {}
