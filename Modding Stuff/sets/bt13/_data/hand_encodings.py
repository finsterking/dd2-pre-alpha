"""Hand encodings for BT13 "Catastrophic Outbreak" (same format as sets/bt12/_data/hand_encodings.py). Every printed text was read
in full first (dump_cards.py); apply_hand.py writes these into the specs, the printed texts stay; they win over every automatic encoding.

Facts used here, besides the BT12 file's: face up cards in your damage zone = zone 0x70002 (BT09/005#0); opponent's damage
0x7000e, hand 0x4000e, bind 0x9000e; "your opponent chooses" = zone low 0x18 + chooser 1 (BT01/035#1, BT03/002#1); bind all of the
opponent's rear-guards = target 0xe000e action 49 (EB03/007#0); bind a hand card face down = action 243 (BT05/019#0); cards bound by
this ability = 0x4b000e, action 10 to hand (D-BT08/001#2); to drop = action 20 (DZ-BT03/003#1); chosen card to damage = action 137
on 0x1b0000 (DZ-BT03/097#1); top card to damage = action 319 (BT06/001#1); exchange two rear-guards = action 138 (D-BT08/031#0);
battle number = condition kind 53, compare 1 = or more, 5 = exactly (BT08/007#0); events: 9 beginning of ride phase, 21 end of the
battle this boosted, 30 attack hits a vanguard in the battle this boosted, 70 end of your turn, 81 placed on RC from drop, 123 end
of the battle this attacked a vanguard, 176 your rear-guard attacks, 242 a locked card is unlocked, 266 beginning of attack step,
342 this unit stands in your battle phase, 390 your end phase put into drop from RC, 391 a card is put into your damage zone,
0x1010d drive check grade N or greater, 0x5010d drive check grade N; a rear-guard attacking your opponent's vanguard = condition
kind 5 zone 0x20093; the event's card = zone 0x2e0000 (BT07/001#0, BT09/091#1), opponent's = 0x2e000e; "at the end of that battle"
= action 25 + hidden row on event 16 (DZ-BT06/031#0, #2); counter blast with zone low 6 = other than this card (as DZ-BT05/025#1's SB).
Reverse and Extreme have name parts because a soul check must not match their own longer names (filter 15 = name lacks a part).
"""
ANGEL_FEATHER, AQUA_FORCE, DIMENSION_POLICE, GRANBLUE, GREAT_NATURE = 4, 22, 14, 20, 24
LINK_JOKER, NOVA_GRAPPLER, NUBATAMA = 15, 13, 9
STEALTH, DIMENSIONAL_ROBO, DAIYUSHA, BEAST_DEITY, CELESTIAL, STAR_VADER = 22, 127, 132, 162, 214, 217
RAMIEL, ETHICS_BUSTER, BUSTER_EXTREME, REVERSE_MARK = 270, 271, 272, 273
# parts these specs use besides new_name_parts.json. Declared by this mod too: its rows must not depend on the BT11 / BT12 mods
# being on (a key the loader does not know crashes the game).
EXTRA_PARTS = {"Celestial": CELESTIAL, "Star-vader": STAR_VADER, "Prophecy Celestial, Ramiel": RAMIEL,
               "Beast Deity, Ethics Buster": ETHICS_BUSTER, "Buster Extreme": BUSTER_EXTREME, "Я": REVERSE_MARK}
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
MAY = {"flags": "0x10000"}
GADRIEL_SLOT = 4                                     # approxfix.c turn slot (EB09 Cruel Dragon 0, EB12 Nyx 1, BT16 multi 3)
CB1, CB2, SB1 = "0x10001", "0x20001", "0x10002"
CLAN_AND = "0x10010"                                 # filter 16 joined by AND to the next pair (PR/0083#0)
PART_AND = "0x10002"                                 # filter 2 joined by AND to the next pair (DZ-BT03/097#1)
LB_KEYWORD = 26
LOCK_SELECT, LOCK = "D-SS04/001#1:steps[0].selects[0]", "D-SS04/001#1:steps[0].effects[0]"
LOCK_COST = "D-SS04/001#1:steps[0].costs[1]"         # cost type 0x22 zone 0x30001
VG_CLAN = "BT04/010#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 clan
VG_PART = "BT05/014#0:steps[0].conditions[0]"        # kind 5 zone 0x20001 name part
SOUL_NAMED = "EB03/029#0:steps[0].conditions[0]"     # kind 5 zone 0x80001 filter 1
ANY_LOCKED = "DZ-BT06/088#0:steps[0].conditions[0]"  # kind 162 (its or-join is cleared with count_compare 0)
# "your opponent has a locked card" = kind 5 zone 0x10065 (the opponent's locked units, 0x1400b7d59). Kind 162 reads only YOUR
# rear-guards in the game (query player = the owner, 0x1402e3f94), so the BT13 cards that used it never saw the opponent's locks.
OPP_LOCKED = "D-SS04/T01#3:steps[0].conditions[0]"  # kind 5 zone 0x10065
COUNT = "BT06/089#0:steps[0].conditions[0]"          # kind 7 zone 0x7000e count 3 compare 1
BATTLE_NO = "TD07/002#0:steps[0].conditions[0]"      # kind 53 count compare
POWER_EOT = "BT09/007#0:steps[0].effects[0]"         # this unit +N until end of turn
POWER_EOB = "BT04/010#0:steps[0].effects[0]"         # this unit +N until end of battle
CRIT_EOT = "BT09/007#0:steps[0].effects[1]"          # this unit +1 crit until end of turn
DRAW = "BT09/012#1:steps[0].effects[0]"              # draw (amount N)
STAND_SELF = "PR/0079#0:steps[0].effects[0]"         # this unit, action 17
CB_COST = "BT02/057#0:steps[0].costs[0]"             # counter blast (cost value N)
DISCARD = "BT08/087#0:steps[0].costs[0]"             # discard from hand (zone 0x40001, cost 0x10003)
SOUL_COST = "BT02/048#0:steps[0].costs[0]"           # put this unit into your soul
MILL = "BT02/003#0:steps[0].costs[0]"                # top N into the drop zone: grade field and cost high half = N
RETIRE = "BT01/033#1:steps[0].effects[0]"            # action 15 on the chosen unit
RETIRE_SELF = "BT09/019#1:steps[0].effects[0]"       # action 15 on this unit
GRANT = "BT08/039#1:steps[0].effects[1]"             # action 88 on the chosen unit, until end of turn; amount = row
SELF_GRANT_BATTLE = "BT04/012#1:steps[0].effects[0]"  # action 88 on this unit, until end of battle; amount = row
SCHEDULE = "BT09/022#0:steps[2].effects[0]"          # action 65 on this card (it may have left the circle); amount = row
SCHEDULE_UNIT = "BT02/039#0:steps[0].effects[1]"     # action 65 on this unit; amount = row
CALL_SELF_SELECT = "BT05/034#0:steps[0].selects[0]"  # this card, up to one, mode 2
CALL = "BT05/034#0:steps[0].effects[0]"              # action 4 on the chosen card
OPP_CHOOSES_HAND = "BT01/035#1:steps[0].selects[0]"  # zone 0x40018, one, chooser 1
OPP_CHOOSES_RG = "BT03/002#1:steps[0].selects[0]"    # zone 0x30018, one, chooser 1
OPP_RG = "BT01/002#0:steps[0].selects[0]"            # zone 0x3000e, one
TO_HAND_BOUND = "D-BT08/001#2"                       # hidden: at the end of that turn, 0x4b000e to the opponent's hand
# "_close" notes for shapes the exe check settled (no GUESS / APPROX: coverage counts them as hand encodings)
EXE_OK = "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): "


def cid(n):
    """Id of BT13/NNN."""
    return 14830 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def perfect_guard(clan):
    return {"from": "BT09/016#1", "set": {"steps[0].costs[0].filter_value": clan,
                                          "steps[0].selects[0].filter_value": clan},
            "_note": f"BT09/016#1 (Narukami perfect guard) with clan {clan}"}


def forerunner_soul_power(clan, amount):
    """ACT RC [soul]: your <clan> vanguard +N."""
    return {"from": "BT09/092#0",
            "set": at("steps[0].selects[0]", zone="0x20001", filter_value=clan, chooser=0) | {"steps[0].effects[0].amount": amount},
            "_note": f"BT09/092#0 ([soul] +N) on your vanguard, clan {clan}, no 'up to'"}


def lb_attacker(clan):
    """VC/RC attacks, a <clan> vanguard or rear-guard with LB4 -> +3000."""
    return {"from": "BT08/040#2",
            "set": {**at("steps[0].conditions[0]", zone="0x10001", filters=2, filter=CLAN_AND, filter_value=clan,
                         filter2=8, filter2_value=LB_KEYWORD),
                    "steps[0].effects[0].amount": 3000},
            "_note": f"BT08/040#2 (VC/RC attacks) +3000; condition: one of your units with clan {clan} and an ability "
                     "of keyword 26 (filter 8 = Limit Break)",
            "_close": EXE_OK + "selector filter 8 = has an ability with header keyword V (0x1400b9060); 26 = Limit Break"}


def lb_booster(clan):
    """[CB1] RC boosts a <clan> with LB4 -> boosted +3000."""
    return {"from": "TD06/012#0",
            "set": {"triggers[0].filters": 2, "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": clan,
                    "triggers[0].filter2": 8, "triggers[0].filter2_value": LB_KEYWORD,
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 3000},
            "_note": f"TD06/012#0 (boosts X -> boosted +N) with trigger clan {clan} + filter 8 = 26, [CB1], +3000",
            "_close": EXE_OK + "trigger filter 8 = card_has_keyword on the event card's live card (record_filter_pairs 0x1400b200b)"}


def lb_soul_draw(clan):
    """[soul] an attack hits a VG in the battle this boosted a <clan> with LB4 -> draw."""
    return {"from": "BT08/091#0",
            "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": DRAW},
            "set": {"triggers[0].filters": 2, "triggers[0].filter": CLAN_AND, "triggers[0].filter_value": clan,
                    "triggers[0].filter2": 8, "triggers[0].filter2_value": LB_KEYWORD,
                    "steps[0].effects[0].amount": 1},
            "_note": f"BT08/091#0 (event 30) with trigger clan {clan} + filter 8 = 26, cost soul, draw 1",
            "_close": EXE_OK + "trigger filter 8 = card_has_keyword on the event card's live card (record_filter_pairs 0x1400b200b)"}


def paid_attack(clan):
    """[CB1-<clan>] VC/RC attacks, <clan> vanguard -> +4000."""
    return {"from": "PR/0005#0",
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[0].costs[0].cost": CB1,
                    "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 16,
                    "steps[0].costs[0].filter_value": clan, "steps[0].effects[0].amount": 4000},
            "_note": f"PR/0005#0 with clan {clan}, [CB1] filtered to the clan, +4000 (the same as BT12's)"}


def armen_count():
    """+2000 for each face up "Operation Celestial, Armen" in your damage zone: one CONT step per card, four copies at most."""
    return {"from": "BT07/083#0",
            "steps": {str(k): "BT07/083#0:0" for k in range(1, 4)},
            "entries": {f"steps[{k}].conditions[0]": COUNT for k in range(4)},
            "set": {"steps": 4, **{key: value for k in range(4) for key, value in {
                f"steps[{k}].conditions[0].zone": "0x70002", f"steps[{k}].conditions[0].filters": 1,
                f"steps[{k}].conditions[0].filter": 1, f"steps[{k}].conditions[0].filter_value": cid(21),
                f"steps[{k}].conditions[0].count": k + 1,
                f"steps[{k}].effects[0].action": 1, f"steps[{k}].effects[0].amount": 2000,
                f"steps[{k}].effects[0].amount2": 0}.items()}},
            "_note": "BT07/083#0 (CONT, your turn) as four steps: Armen face up in damage >= 1 .. 4 -> +2000. A deck holds four, so "
                     "the steps cover every case"}


def second_battle(clan):
    return {"from": "TD07/006#0",
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[0].conditions[1].count": 2,
                    "steps[0].conditions[1].count_compare": 5},
            "_note": "TD07/006#0 (third battle or more) with exactly the second battle (compare 5)"}


# Event 242 (a locked card is unlocked) fires for both players with the card as the event card. Engine trigger marker: high half
# 0x101 = AND "the event card is your opponent's" (disp_hook, real use DZ-BT09/046). A step-0 condition on zone 0x2e000e did not work:
# Chaos Breaker never went off (user test 2026-11-02), and a false step-0 condition blocks the whole AUTO.
OPPONENT_UNLOCKED = "0x10100f2"


# The event's card directly, no select (real: target 0x2e0000 on D-LBT01/016#0, DZ-BT01/006#1). Event 242 fires before the card is unlocked
# (0x1400eaf6a, the flip is the next state), and a select on 0x2e0000 found nothing: both costs were paid and no unit changed (log 2026-11-02).
EVENT_CARD = "0x2e0000"
# engine 10.6.94 (unlocktarget.c): action 174 on EVENT_CARD remembers EVERY unit noted for this card's unlock that can still be
# reached; a select on the remembered cards (zone 0x3F, as DZ-BT03/035#1 step 1) lets the player choose one (user 2026-11-07:
# "ask the player what unit they want to retire with cbd and relock with pall"). Number mode 1 = choose 1; D-SS09/001#0's
# select on the same zone is mode 2 = choose a circle and call (check_refs refused it).
REMEMBER = "D-SS09/001#0:steps[0].effects[0]"             # action 174: remember the targets (slot 0)
REMEMBERED_SELECT = "DZ-BT03/035#1:steps[1].selects[0]"   # zone 0x3f0000, number 0x10001 (choose 1), chooser 0 = you


HAND = {
    # ---- Angel Feather ----
    "BT13/001": {
        0: {"from": "BT08/002#0",
            "steps": {"1": "BT08/002#0:0", "2": "BT08/002#0:0"},
            "entries": {"steps[0].costs[0]": LOCK_COST,
                        "steps[0].effects[0]": "BT02/004#1:steps[0].effects[0]",
                        "steps[1].conditions[0]": COUNT, "steps[1].selects[0]": OPP_RG,
                        "steps[1].effects[0]": "DZ-BT03/003#1:steps[0].effects[0]",
                        "steps[2].conditions[0]": COUNT, "steps[2].selects[0]": OPP_CHOOSES_RG,
                        "steps[2].effects[0]": "DZ-BT03/097#1:steps[1].effects[0]"},
            "clear": ["steps[1].costs[0]", "steps[2].costs[0]"],
            "set": {"flags": 0, "steps": 3, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                    "steps[0].costs[0].filter_value": CELESTIAL, "steps[0].costs[0].cost": "0x20022",
                    **at("steps[0].selects[0]", zone="0x10007", filters=1, filter=2, filter_value=CELESTIAL, number="0x30001", chooser=256),
                    **{f"steps[{k}].conditions[0].{f}": v for k in (1, 2) for f, v in {
                        "zone": "0x70002", "filters": 1, "filter": 1, "filter_value": cid(1), "count": 1}.items()},
                    "steps[1].selects[0].zone": "0x7000e"},
            "_note": "BT08/002#0 (ACT VC LB4) with [lock two Celestial RGs]; up to three front row Celestial +5000 EOT; steps 1-2: this "
                     "name face up in damage -> opponent's damage card to drop (action 20), opponent chooses a RG, into damage (137)",
            "_close": EXE_OK + "action 137 builds FightActPutDamageZone on its targets (any zone)"},
        1: {"from": "EB03/029#0",
            "set": {"steps[0].conditions[0].filter": 2, "steps[0].conditions[0].filter_value": RAMIEL,
                    "steps[0].effects[0].amount": 2000},
            "_note": "EB03/029#0 (a card in soul -> +N), name part because BT11 is another mod"},
    },
    "BT13/009": {0: {
        "from": "BT06/001#1",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": CALL_SELF_SELECT,
                    "steps[0].effects[1]": "BT07/048#0:steps[0].effects[0]"},
        "set": {"circle_count": 1, "circle": 19, **at("triggers[0]", event="0x1040187"),
                "steps[0].conditions[0].filter_value": ANGEL_FEATHER,
                **at("steps[0].costs[0]", zone=6, filters=1, filter=2, filter_value=CELESTIAL),
                "steps[0].selects[0].chooser": 0},
        "_note": "BT06/001#1 (call from damage, then the top card into damage, BT07/048#0) on event 391 from the damage "
                 "zone (circle 19, BT09/076#0), Angel Feather vanguard, [CB1] another Celestial (zone low 6, as DZ-BT05/025#1), this "
                 "card called (BT05/034#0). 2026-11-12 donor DZ-LBT02.2.1: the author's row, trigger event 0x1040187 = event 391 + "
                 "their engine marker 0x104 (the event card is ANOTHER card than this one, live cards compared, and this card is "
                 "face up), so no step condition and no trigger filter. (Ours until 0.1.21: trigger filter 3 + circle 19.)"}},
    "BT13/021": {0: armen_count()},
    "BT13/022": {0: {"from": "BT06/011#0",
                     "set": {"steps[0].conditions[0].filter_value": ANGEL_FEATHER, "steps[0].costs[0].filter": 2,
                             "steps[0].costs[0].filter_value": CELESTIAL},
                     "_note": "BT06/011#0 with the hand card limited to Celestial"}},
    "BT13/043": {0: {"from": "BT08/087#0", "set": {"steps[0].conditions[0].filter_value": ANGEL_FEATHER},
                     "_note": "BT08/087#0, clan 4"}},
    "BT13/044": {0: armen_count()},
    "BT13/046": {0: armen_count()},
    "BT13/047": {0: {"from": "TD07/010#0", "set": {"steps[0].selects[0].filter_value": ANGEL_FEATHER},
                     "_note": "TD07/010#0, clan 4"}},
    "BT13/048": {1: {
        "from": "BT09/070#0",
        "entries": {"steps[0].costs[1]": SOUL_COST, "steps[0].effects[1]": SCHEDULE},
        "set": {**MAY, "circle_count": 1, "circle": 2, "triggers[0].join": 1, "triggers[0].event": 9, "triggers[1].join": 0,
                "triggers[1].event": 0, "steps[0].conditions[0].filter_value": ANGEL_FEATHER,
                **at("steps[0].effects[1]", action=909, target="0x230000", amount=GADRIEL_SLOT, duration=0)},
        "_note": "BT09/070#0 ([CB1] top card into damage) on event 9 on RC, [CB1 & soul], then action 909 marks turn slot 4 on "
                 "this card (engine 10.6.142); hidden row #2 returns the damage card at the end of the turn. 2026-11-12 user: "
                 "with action 65 on this card (status-35 delayed row) the return never happened in game"}},
    # ---- Aqua Force ----
    "BT13/008": {
        0: {"from": "BT09/024#0",
            "entries": {"steps[0].conditions[0]": BATTLE_NO, "steps[0].effects[0]": SELF_GRANT_BATTLE},
            "clear": ["steps[0].costs[0]", "steps[0].selects[0]"],
            "set": {**LB4, "circle": 1, "steps[0].conditions[0].count": 2, "steps[0].conditions[0].count_compare": 5,
                    "steps[0].effects[0].duration": 1, "steps[0].effects[0].amount": 3},
            "_note": "BT09/024#0 (event 123) on VC, LB4, exactly the second battle: grants hidden row #3 until end of turn"},
        1: {"from": "BT02/057#0", "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 2000},
            "_note": "BT02/057#0 on VC, +2000"},
    },
    "BT13/018": {
        0: {"from": "D-BT07/090#0",
            "entries": {"steps[0].conditions[1]": "BT08/007#0:steps[0].conditions[0]",
                        "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CRIT_EOT},
            "set": {**LB4, "circle": 1, "steps[0].conditions[0].count": 3, "steps[0].conditions[0].count_compare": 1,
                    **at("steps[0].conditions[1]", zone="0x20093", filters=0, filter=0, filter_value=0, count_compare=0),
                    "steps[0].effects[0].amount": 2000},
            "_note": "D-BT07/090#0 (event 176, your RG attacks) on VC, LB4, third battle or more, the attacked unit is the opponent's "
                     "vanguard (zone 0x20093), this unit +2000 / +1 crit EOT"},
        1: {"from": "TD07/002#0",
            "set": {"triggers[0].event": 12, "steps[0].conditions[0].count": 4, "steps[0].effects[0].amount": 5000},
            "_note": "TD07/002#0 (VC, third or more, +3000) on event 12, fourth or more, +5000"},
    },
    # The retail row of the same text (PR/0079#0, Benedict) uses event 11, any battle: user test 2026-11-03, it stood after
    # attacking a rear-guard. Event 123 = the end of the battle this unit attacked a VANGUARD (BT09/024#0).
    "BT13/038": {0: {"from": "PR/0079#0", "set": {"triggers[0].event": 123},
                     "_note": "PR/0079#0 (1/turn, Aqua Force vanguard: stand, -5000) on event 123 instead of 11"}},
    "BT13/039": {0: {
        "from": "D-BT08/031#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN},
        "set": {"steps[0].conditions[0].filter_value": AQUA_FORCE, "steps[0].costs[0].cost": CB1,
                "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 16, "steps[0].selects[0].filter_value": AQUA_FORCE},
        "_note": "D-BT08/031#0 (event 21, two rear-guards exchange: action 138) with [CB1], Aqua Force vanguard, Aqua Force only"}},
    "BT13/040": {1: {
        "from": "BT02/068#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[1].selects[0]": "BT08/039#1:steps[0].selects[0]",
                    "steps[1].effects[0]": GRANT},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps[0].conditions[0].filter_value": AQUA_FORCE, "steps[1].selects[0].chooser": 0, "steps[1].effects[0].amount": 2},
        "_note": "BT02/068#0 (ACT RC [soul]) + BT08/039#1's grant of hidden row #2; vanguard check in step 0, so the ACT is not offered without that vanguard (user 2026-11-03, as BT14's Flame Star)"}},
    "BT13/088": {0: {"from": "BT01/008#1", "set": {"triggers[0].filter_value": AQUA_FORCE},
                     "_note": "BT01/008#1, clan 22"}},
    "BT13/090": {0: {
        "from": "BT08/018#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": "BT09/013#0:steps[0].effects[0]",
                    "steps[0].effects[1]": "BT09/013#0:steps[0].effects[1]"},
        "set": {**MAY, **at("steps[0].selects[0]", zone="0x30006", filters=1, filter=16, filter_value=AQUA_FORCE),
                "steps[0].effects[1].amount": 5000},
        "_note": "BT08/018#0 (hits a vanguard, fourth or more) with [CB1], another Aqua Force RG stands and gets +5000 EOT (BT09/013#0)"}},
    "BT13/092": {0: second_battle(AQUA_FORCE)},
    "BT13/093": {0: {
        "from": "BT09/087#0",
        "set": {"steps[1].conditions[0].filter_value": AQUA_FORCE,
                "steps[2].conditions[0].filter_value": AQUA_FORCE, "steps[2].conditions[1].filter_value": AQUA_FORCE,
                "steps[3].conditions[0].filter_value": AQUA_FORCE, "steps[3].conditions[1].filter_value": AQUA_FORCE},
        "_note": "BT09/087#0 (reveal the top card, a grade 1 or 2 of the clan is called) with clan 22 everywhere"}},
    "BT13/094": {0: {
        "from": "BT08/038#0",
        "entries": {"steps[0].costs[0]": DISCARD, "steps[0].effects[0]": DRAW},
        "set": {**MAY, "steps[0].effects[0].amount": 1},
        "_note": "BT08/038#0 (boosts an Aqua Force, Aqua Force vanguard, fourth or more) with [discard], draw"}},
    "BT13/095": {0: second_battle(AQUA_FORCE)},
    "BT13/097": {1: {
        "from": "BT02/068#0",
        "entries": {"steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": VG_CLAN},
        "clear": ["steps[1].selects[0]", "steps[1].conditions[0]"],
        "set": {"steps[0].conditions[0].filter_value": AQUA_FORCE, "steps[1].effects[0].cond_kind": 0},
        "_note": "BT02/068#0 (ACT RC [soul]) + [discard], no 'up to' on the draw; vanguard check in step 0, so the ACT is not offered without that vanguard (user 2026-11-03, as BT14's Flame Star)"}},
    # ---- Dimension Police ----
    "BT13/005": {0: {
        "from": "BT08/002#0",
        "entries": {"steps[0].costs[1]": LOCK_COST},
        "set": {"steps[0].costs[0].cost": CB1, "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 2,
                "steps[0].costs[1].filter_value": DIMENSIONAL_ROBO, "steps[0].costs[1].cost": "0x20022",
                "steps[0].effects[0].action": 1, "steps[0].effects[0].amount": -10000, "steps[0].effects[0].amount2": 0},
        "_note": "BT08/002#0 (ACT VC LB4 1/turn, opponent's vanguard loses power) with [CB1 & lock two Dimensional Robo RGs], -10000 EOT"}},
    "BT13/006": {0: {
        "from": "EB01/034#2",
        "steps": {"1": "BT08/002#0:0"},
        "clear": ["steps[0].effects[1]", "steps[1].costs[0]"],
        "set": {**LB4, "steps": 2, "triggers[0].filter_value": DIMENSION_POLICE, "steps[0].effects[0].amount": 10000,
                "steps[1].effects[0].action": 1, "steps[1].effects[0].amount": -5000, "steps[1].effects[0].amount2": 0},
        "_note": "Break Ride template EB01/034#2: your vanguard +10000, opponent's vanguard -5000 EOT (BT08/002#0's select)"}},
    "BT13/014": {1: perfect_guard(DIMENSION_POLICE)},
    "BT13/029": {0: {
        "from": "BT04/026#0",
        "set": {"steps[0].conditions[0].count": 13000, "steps[0].effects[0].amount": 1},
        "_note": "BT04/026#0 (beginning of attack step, power >= N, grants a row until end of battle) with 13000, hidden row #1"}},
    "BT13/031": {0: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[1]": "EB04/028#1:steps[0].costs[0]", "steps[0].selects[0]": "EB01/034#2:steps[0].selects[0]",
                    "steps[0].effects[0]": "EB01/034#2:steps[0].effects[1]"},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps": 1, "steps[0].costs[1].filter_value": DIMENSIONAL_ROBO, "steps[0].costs[1].cost": "0x10004",
                "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 2, "steps[0].selects[0].filter_value": DAIYUSHA},
        "_note": "BT02/048#0 (ACT RC [soul]) + [another Dimensional Robo RG into soul] (zone 0x30006, cost type 4); your vanguard with "
                 "Daiyusha +1 crit EOT (EB01/034#2)"}},
    "BT13/032": {1: forerunner_soul_power(DIMENSION_POLICE, 4000)},
    "BT13/070": {0: {
        "from": "BT04/010#0",
        "entries": {"steps[0].conditions[1]": "BT08/046#0:steps[0].conditions[0]", "steps[0].effects[0]": SELF_GRANT_BATTLE},
        "set": {"circle_count": 2, "circle": "0x20001", "steps[0].conditions[0].filter_value": DIMENSION_POLICE,
                "steps[0].effects[0].amount": 1},
        "_note": "BT04/010#0 (attacks a vanguard) on VC/RC, clan 14 vanguard, battle opponent's power <= 8000 (BT08/046#0), "
                 "grants hidden row #1 until end of battle"}},
    "BT13/071": {0: lb_attacker(DIMENSION_POLICE)},
    "BT13/072": {0: {"from": "BT08/046#0", "set": {"circle_count": 1, "circle": 2},
                     "_note": "BT08/046#0 on RC only"}},
    "BT13/073": {0: lb_booster(DIMENSION_POLICE)},
    "BT13/074": {1: lb_soul_draw(DIMENSION_POLICE)},
    # ---- Granblue ----
    "BT13/016": {0: {
        "from": "EB01/034#2",
        "steps": {"1": "BT09/017#0:1"},
        "entries": {"steps[1].effects[2]": SCHEDULE},
        "clear": ["steps[0].effects[1]"],
        "set": {**LB4, "steps": 2, "triggers[0].filter_value": GRANBLUE, "steps[0].effects[0].amount": 10000,
                **at("steps[1].selects[0]", zone="0x60001", filter_value=GRANBLUE, number="0x20002"),
                "steps[1].effects[1].amount": 5000, "steps[1].effects[2].amount": 3},
        "_note": "Break Ride template: your vanguard +10000; up to two Granblue from drop called (BT09/017#0, target 0x6b0000 for the "
                 "power), hidden row #3 retires them at the end of that turn",
        "_close": EXE_OK + "0x6b = this turn's Call history by the source card (target_collect 0x1400b2e39, delayed: the "
                "granting card), so the end-of-turn row finds them"}},
    "BT13/017": {0: {
        "from": "BT09/017#0",
        "entries": {"steps[0].costs[0]": MILL, "steps[0].costs[1]": LOCK_COST},
        "clear": ["steps[0].effects[0]"],
        "set": {"steps[0].costs[0].grade": 3, "steps[0].costs[0].cost": "0x3000c",
                "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 16, "steps[0].costs[1].filter_value": GRANBLUE,
                **at("steps[1].selects[0]", zone="0x60001", filter_value=GRANBLUE, chooser=0),
                "steps[1].effects[1].target": "0x1f0000", "steps[1].effects[1].amount": 3000},
        "_note": "BT09/017#0 (ACT VC LB4, call from soul, +N to the called unit; 0x1f0000 instead of its 0x6b0000, which stacks on every unit called this turn) with [top three into drop & lock a Granblue RG], from drop"}},
    "BT13/036": {0: {
        "from": "BT07/013#0",
        "set": {"triggers[0].filter_value": GRANBLUE, "steps[0].costs[0].filter_value": GRANBLUE,
                "steps[0].costs[0].cost": "0x10007",
                **at("steps[0].selects[0]", zone="0x60001", filter_value=GRANBLUE)},
        "_note": "BT07/013#0 (drive check grade 3, a G3+ RG pays, call to an open RC) with [retire] (type 7) and the drop zone"}},
    "BT13/037": {0: {"from": "BT07/020#0",
                     "set": {"triggers[0].event": 81, "steps[0].conditions[0].filter_value": GRANBLUE},
                     "_note": "BT07/020#0 ([SB1] placed on RC from deck, draw) on event 81 (from drop)"}},
    "BT13/085": {0: {"from": "EB01/021#0",
                     "set": {"triggers[0].event": 81, "steps[0].conditions[0].filter_value": GRANBLUE},
                     "_note": "EB01/021#0 (+3000 placed from soul) on event 81 (from drop)"}},
    "BT13/086": {1: {
        "from": "BT02/068#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": MILL, "steps[0].costs[2]": SOUL_COST,
                    "steps[0].conditions[0]": VG_CLAN},
        "clear": ["steps[1].selects[0]", "steps[1].conditions[0]"],
        "set": {"steps[0].conditions[0].filter_value": GRANBLUE, "steps[1].effects[0].cond_kind": 0},
        "_note": "BT02/068#0 with [CB1 & top two into drop & soul] (BT02/003#0's mill), no 'up to' on the draw; vanguard check in step 0, so the ACT is not offered without that vanguard (user 2026-11-03, as BT14's Flame Star)"}},
    # ---- Great Nature ----
    "BT13/019": {0: {
        "from": "BT08/002#0",
        "entries": {"steps[0].costs[0]": LOCK_COST, "steps[0].selects[0]": "BT02/039#0:steps[0].selects[0]",
                    "steps[0].effects[0]": "BT09/013#0:steps[0].effects[1]", "steps[0].effects[1]": GRANT,
                    "steps[0].effects[2]": GRANT},
        "set": {"flags": 0, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 16,
                "steps[0].costs[0].filter_value": GREAT_NATURE, "steps[0].selects[0].number": "0x20001",
                "steps[0].selects[0].chooser": 256, "steps[0].effects[1].amount": 3, "steps[0].effects[2].amount": 4},
        "_note": "BT08/002#0 (ACT VC LB4) with [lock a GN RG]: up to two GN RGs +4000 and hidden rows #3 (end of turn, retire) and #4 "
                 "(end phase into drop, call this card)",
        "_close": EXE_OK + "two action-88 grants in one step = two statuses 47; retail BT08/102#2 for the drop-zone row"}},
    "BT13/020": {0: {
        "from": "EB01/034#2",
        "entries": {"steps[0].effects[1]": GRANT},
        "set": {**LB4, "triggers[0].filter_value": GREAT_NATURE, "steps[0].effects[0].amount": 10000,
                "steps[0].effects[1].amount": 3},
        "_note": "Break Ride template: your vanguard +10000 and hidden row #3"}},
    "BT13/041": {0: {
        "from": "BT07/001#1",
        "set": {"triggers[0].event": "0x5010d", "triggers[0].grade": 3, "triggers[0].filters": 1, "triggers[0].filter": 16,
                "triggers[0].filter_value": GREAT_NATURE, "steps[0].selects[0].zone": "0x30001",
                "steps[0].selects[0].number": "0x20001", "steps[0].effects[1].amount": 1},
        "_note": "BT07/001#1 (choose RG, you may +4000, retired at the end of the turn) on a grade 3 GN drive check, two rear-guards"}},
    "BT13/042": {0: {
        "from": "BT07/065#0",
        "entries": {"steps[0].costs[1]": "BT07/007#0:steps[0].costs[0]"},
        "set": {"steps[0].conditions[0].filter_value": GREAT_NATURE,
                **at("steps[0].costs[1]", zone="0x60009", filters=2, filter=CLAN_AND, filter_value=GREAT_NATURE, filter2=3,
                     filter2_value=cid(42), grade=1, grade_compare=1, cost="0x3000b"),
                "steps[0].selects[0].filter_value": cid(42)},
        "_note": "BT07/065#0 ([CB1] end phase into drop, search a named card) with + [three G1+ GN other than this name from drop to "
                 "the bottom of the deck] (type 0xB, BT07/007#0), searching this card's name",
        "_close": EXE_OK + "cost candidates come from the cost selector for every type (cost_req_candidates 0x1402dcd80); "
                "type 0xB = pay kind 0xc FightActReturnDeck (bottom)"}},
    "BT13/100": {0: paid_attack(GREAT_NATURE)},
    "BT13/101": {1: {
        "from": "BT02/080#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": "BT02/080#0:steps[0].costs[0]"},
        "set": {"steps[0].effects[1].amount": 2},
        "_note": "BT02/080#0 ([rest] +4000, retired at the end of the turn: hidden row #2) with [CB1 & rest]"}},
    # ---- Link Joker ----
    "BT13/007": {
        0: {"from": "BT04/010#0",
            "steps": {"1": "BT04/010#0:0"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": REMEMBER,
                        "steps[1].selects[0]": REMEMBERED_SELECT, "steps[1].effects[0]": RETIRE, "steps[2].effects[0]": DRAW},
            "clear": ["steps[0].conditions[0]", "steps[1].conditions[0]"],
            "set": {**LB4, **MAY, "circle": 1, "steps": 3, "triggers[0].event": OPPONENT_UNLOCKED,
                    "steps[0].effects[0].target": EVENT_CARD,
                    "steps[0].costs[0].cost": SB1, "steps[0].costs[0].filters": 1, "steps[0].costs[0].filter": 2,
                    "steps[0].costs[0].filter_value": STAR_VADER,
                    "steps[1].selects[0].chooser": 0, "steps[2].effects[0].amount": 1},
            "_note": "event 242 (a locked card is unlocked) on VC, LB4, marker 0x101 (the card is the opponent's), [SB1-Star-vader]; "
                     "step 0 (no condition) remembers every unit unlocked for this card that can still be reached (action 174 on "
                     "0x2e0000, engine 10.6.94), step 1: you choose one of them (zone 0x3F), it is retired; step 2: draw on its own "
                     "step, so an empty choice cannot take it away. As donor DZ-LBT02.3.0 (2026-11-13): condition 1062 removed, "
                     "'do as much as you can' (Palladium relocking the unit first no longer stops Chaos Breaker). Until 0.1.15 the "
                     "engine retired the oldest unlocked unit without asking (user 2026-11-07: ask the player)",
            "_close": "the choice is the player's per activation; by the rules each activation is tied to one unlocked unit, and "
                      "the player orders the activations, which comes to the same choice"},
        1: {"from": "BT08/002#0",
            "entries": {"steps[0].costs[1]": DISCARD, "steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK},
            "clear": [],
            "set": {"steps[0].costs[0].cost": CB1, "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 2,
                    "steps[0].costs[1].filter_value": STAR_VADER},
            "_note": "BT08/002#0 (ACT VC 1/turn) without LB (cleared by set below) with [CB1 & discard a Star-vader], lock an "
                     "opponent's RG"},
    },
    "BT13/015": {0: {
        "from": "BT05/003#0",
        "entries": {"steps[0].conditions[1]": OPP_LOCKED},
        "set": {"triggers[0].join": 1, "triggers[0].event": 2, "triggers[1].join": 0, "triggers[1].event": 0,
                "steps[0].conditions[0].filter_value": LINK_JOKER, "steps[0].conditions[1].count_compare": 0,
                "steps[0].costs[0].cost": CB1, "steps[0].selects[0].filter_value": STAR_VADER, "steps[0].selects[0].grade": 1},
        "_note": "BT05/003#0 on event 2, Link Joker vanguard + the opponent has a locked card (kind 5 zone 0x10065, D-SS04/T01#3), "
                 "[CB1], a G1- Star-vader called, shuffle. Until 0.1.15 kind 162, which the game reads on your own rear-guards"}},
    "BT13/033": {1: {
        "from": "BT06/003#1",
        "entries": {"steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK},
        "_note": "BT06/003#1 ([CB2] placed on VC) locking an opponent's RG"}},
    "BT13/035": {1: {
        "from": "BT02/015#0",
        "entries": {"steps[0].effects[0]": "BT05/030#0:steps[0].effects[0]"},
        "set": {**MAY, "triggers[0].event": 590, "steps[0].conditions[0].filter_value": LINK_JOKER,
                "steps[0].effects[0].cond_kind": 0},
        "_note": "BT02/015#0 (AUTO RC, <<clan>> vanguard; the original author's BT12/063 frame) on engine event 590 (bt12_e1.c: "
                 "your opponent's rear-guard is locked due to an effect from one of your cards), Link Joker vanguard, you may "
                 "(0x10000) return this unit to hand (BT05/030#0's effect). Until 0.1.12 an ACT approximation (1/turn while a "
                 "card is locked)"}},
    "BT13/080": {0: {
        "from": "BT04/010#0",
        "entries": {"steps[0].conditions[0]": OPP_LOCKED},
        "set": {"steps[0].conditions[0].count_compare": 0, "steps[0].effects[0].amount": 4000},
        "_note": "BT04/010#0 with 'your opponent has a locked card' (kind 5 zone 0x10065, D-SS04/T01#3), +4000. Until 0.1.15 "
                 "kind 162 (your own rear-guards in the game)"}},
    "BT13/081": {0: {
        "from": "BT04/010#0",
        "steps": {"1": "BT04/010#0:0"},
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SOUL_COST, "steps[0].effects[0]": REMEMBER,
                    "steps[1].selects[0]": REMEMBERED_SELECT, "steps[1].effects[0]": LOCK},
        "clear": ["steps[1].conditions[0]"],
        "set": {**MAY, "steps": 2, "triggers[0].event": OPPONENT_UNLOCKED, "steps[0].conditions[0].filter_value": LINK_JOKER,
                "steps[0].effects[0].target": EVENT_CARD,
                "steps[1].selects[0].chooser": 0},
        "_note": "event 242 on RC, marker 0x101 (the card is the opponent's), Link Joker vanguard, [CB1 & soul]; step 0 remembers "
                 "every unit unlocked for this card that can still be reached (action 174 on 0x2e0000, engine 10.6.94), step 1: you "
                 "choose one of them (zone 0x3F), it is locked again. As donor DZ-LBT02.3.0 (2026-11-13): condition 1062 removed "
                 "('do as much as you can': offered even when Chaos Breaker retired the unit first; paying then only puts this unit "
                 "into soul). Until 0.1.15 the engine locked the oldest unlocked unit without asking (user 2026-11-07)",
        "_close": "the choice is the player's per activation (see BT13/007#0)"}},
    "BT13/082": {0: {"from": "BT05/039#0", "_note": "BT05/039#0: the same ability, the text only differs in spelling"}},
    "BT13/083": {0: {
        "from": "BT04/045#0",
        "entries": {"steps[0].conditions[0]": OPP_LOCKED},
        "set": {"triggers[0].filter_value": cid(7), "steps[0].conditions[0].count_compare": 0,
                "steps[0].effects[0].target": "0x210000", "steps[0].effects[0].amount": 5000},
        "_note": "BT04/045#0 (boosts a named unit) with Chaos Breaker Dragon, the opponent has a locked card (kind 5 zone "
                 "0x10065): THIS unit +5000 EOB, as printed. Until 0.1.15 kind 162 (your own rear-guards in the game)"}},
    # ---- Nova Grappler ----
    "BT13/003": {
        0: {"from": "BT01/008#1",
            "set": {**LB4, "triggers[0].event": "0x1010d", "triggers[0].grade": 1, "triggers[0].filter": 2,
                    "triggers[0].filter_value": BEAST_DEITY, "steps[0].selects[0].filters": 1, "steps[0].selects[0].filter": 16,
                    "steps[0].selects[0].filter_value": NOVA_GRAPPLER},
            "_note": "BT01/008#1 on a drive check of a G1+ with Beast Deity, LB4, a Nova Grappler RG stands"},
    },
    "BT13/004": {0: {
        "from": "BT08/002#0",
        "entries": {"steps[0].costs[1]": DISCARD, "steps[0].costs[2]": LOCK_COST, "steps[0].effects[0]": "BT04/026#0:steps[0].effects[0]"},
        "clear": ["steps[0].selects[0]"],
        "set": {"flags": 0,
                **at("steps[0].costs[1]", filters=1, filter=2, filter_value=BEAST_DEITY, cost="0x20003"),
                **at("steps[0].costs[2]", filters=1, filter=16, filter_value=NOVA_GRAPPLER, cost="0x20022"),
                "steps[0].effects[0].duration": 1, "steps[0].effects[0].amount": 3},
        "_note": "BT08/002#0 (ACT VC LB4) with [CB2 & discard two Beast Deity & lock two Nova Grappler RGs], grants hidden row #3 "
                 "until end of turn"}},
    "BT13/012": {0: {
        "from": "BT02/008#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN},
        "set": {"circle_count": 2, "circle": "0x20001", "steps[0].conditions[0].filter_value": NOVA_GRAPPLER,
                **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=BEAST_DEITY),
                "steps[0].selects[0].zone": "0x30006"},
        "_note": "BT02/008#0 (hits a vanguard, a RG stands) on VC/RC, Nova Grappler vanguard, [CB1-Beast Deity], another RG"}},
    "BT13/013": {1: perfect_guard(NOVA_GRAPPLER)},
    "BT13/026": {0: {
        "from": "BT05/006#0",
        "entries": {"steps[0].costs[0]": CB_COST},
        "set": {**MAY, "steps[0].conditions[0].filter_value": NOVA_GRAPPLER,
                **at("steps[0].costs[0]", filters=1, filter=2, filter_value=BEAST_DEITY),
                **at("steps[0].selects[0]", zone="0x30006", filters=1, filter=16, filter_value=NOVA_GRAPPLER)},
        "_note": "BT05/006#0 (stands in your battle phase, a RG stands) with [CB1-Beast Deity], another Nova Grappler RG, any column"}},
    "BT13/063": {0: paid_attack(NOVA_GRAPPLER)},
    "BT13/064": {0: {"from": "EB05/005#0", "set": {"steps[0].conditions[0].filter_value": BEAST_DEITY},
                     "_note": "EB05/005#0 with part Beast Deity"}},
    "BT13/065": {1: {"from": "BT04/074#0", "_note": "BT04/074#0: the same ability"}},
    # ---- Nubatama ----
    "BT13/002": {
        0: {"from": "EB01/034#2",
            "steps": {"1": "BT01/035#1:0", "2": "BT01/035#1:0"},
            "entries": {"steps[2].effects[0]": "BT05/019#0:steps[0].effects[0]", "steps[2].effects[1]": SCHEDULE},
            "clear": ["steps[0].effects[1]", "steps[1].conditions[0]", "steps[1].costs[0]", "steps[2].conditions[0]",
                      "steps[2].costs[0]"],
            "set": {**LB4, "steps": 3, "triggers[0].filter_value": NUBATAMA, "steps[0].effects[0].amount": 10000,
                    "steps[2].effects[1].amount": 3},
            "_note": "Break Ride template: your vanguard +10000; your opponent discards a card of their choice (BT01/035#1); they choose a card, "
                     "bound face down (243), back to hand at the end of the turn (hidden row #3)"},
        1: {"from": "BT03/019#0",
            "set": {"circle_count": 1, "circle": 1, "steps[0].conditions[0].zone": "0x4000e", "steps[0].conditions[0].count": 3,
                    "steps[0].effects[0].amount": 2000},
            "_note": "BT03/019#0 (attacks, a count <= N) on VC: opponent's hand <= 3, +2000"},
    },
    "BT13/010": {
        0: {"from": "BT09/013#0",
            "steps": {"1": "BT09/013#1:0", "2": "BT02/039#0:0"},
            "entries": {"steps[0].effects[0]": "EB03/007#0:steps[0].effects[0]", "steps[1].conditions[0]": COUNT,
                        "steps[1].effects[0]": POWER_EOB, "steps[2].conditions[0]": COUNT, "steps[2].effects[0]": SCHEDULE_UNIT},
            "clear": ["steps[0].selects[0]", "steps[0].effects[1]", "steps[0].effects[2]", "steps[2].costs[0]",
                      "steps[2].selects[0]", "steps[2].effects[1]"],
            "set": {**MAY, "steps": 3, "steps[0].costs[0].cost": CB1,
                    "steps[1].conditions[0].zone": "0x9000e", "steps[1].effects[0].amount": 10000,
                    "steps[2].conditions[0].zone": "0x9000e", "steps[2].effects[0].amount": 3},
            "_note": "BT09/013#0 (VC LB4, attacks a vanguard, cost) with [CB1]: bind all opponent's RGs (EB03/007#0); opponent's bind zone >= 3 "
                     "-> +10000 EOB; hidden row #3 returns them at the end of the turn "
                     "(Q485, corrected 2024-09-05: only with >= 3 bound, so step 2 repeats the count condition)"},
        1: {"from": "BT02/057#0", "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": 2000},
            "_note": "BT02/057#0 on VC, +2000"},
    },
    "BT13/011": {1: perfect_guard(NUBATAMA)},
    "BT13/024": {0: {
        "from": "BT06/007#0",
        "entries": {"steps[0].effects[0]": "DZ-SS07/009#0:steps[0].effects[0]", "steps[0].effects[1]": SCHEDULE_UNIT},
        "set": {"steps[0].conditions[0].filter_value": NUBATAMA, "steps[0].effects[1].amount": 1},
        "_note": "BT06/007#0 (placed on VC or RC, clan vanguard, choose an opponent's RG): bound face up (DZ-SS07/009#0), hidden row #1 "
                 "returns it at the end of the turn"}},
    "BT13/025": {1: {
        "from": "EB02/013#0",
        "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].effects[0]": "DZ-BT03/003#1:steps[0].effects[0]"},
        "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                "steps[0].conditions[0].filter_value": NUBATAMA, "steps[0].costs[0].cost": SB1,
                **at("steps[0].selects[0]", zone="0x9000e", filters=0, filter=0, filter_value=0, number="0x20001", chooser=256)},
        "_note": "EB02/013#0 (event 30, hits a vanguard in the battle this boosted) any unit, [SB1], Nubatama vanguard, up to two cards of "
                 "the opponent's bind zone to drop"}},
    "BT13/050": {0: {
        "from": "BT02/015#0",
        "set": {"triggers[0].event": 900, "steps[0].conditions[0].filter_value": NUBATAMA, "steps[0].effects[0].amount": 2000},
        "_note": "BT02/015#0 (AUTO RC, <<clan>> vanguard, this unit +N until end of turn; the frame of the original author's "
                 "event-590 cards) on engine event 900 (10.6.91 oppbind.c: during your turn, your opponent's card is put into "
                 "his or her bind zone, any card and any cause, fired per bound card from the bind act), Nubatama vanguard, "
                 "+2000. Until 0.1.12 a CONT approximation (+2000 per bound card while they stay bound)"}},
    "BT13/051": {0: lb_attacker(NUBATAMA)},
    "BT13/053": {0: {
        "from": "BT02/048#0",
        "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SOUL_COST, "steps[0].conditions[0]": VG_CLAN,
                    "steps[0].conditions[1]": COUNT, "steps[1].selects[0]": "BT05/019#0:steps[0].selects[0]",
                    "steps[1].effects[0]": "BT05/019#0:steps[0].effects[0]", "steps[1].effects[1]": SCHEDULE},
        "clear": ["steps[1].conditions[0]"],
        "set": {"steps[0].conditions[0].filter_value": NUBATAMA, "steps[0].conditions[1].zone": "0x4000e",
                "steps[1].effects[1].amount": 1},
        "_note": "BT02/048#0 (ACT RC) with [CB1 & soul]; Nubatama vanguard, opponent's hand >= 3 in step 0 ('if ..., you may pay the "
                 "cost': a false step-0 condition stops the ACT before paying): a random card of their hand bound face down "
                 "(BT05/019#0), hidden row #1 returns it at the end of the turn"}},
    "BT13/055": {0: lb_booster(NUBATAMA)},
    "BT13/056": {1: lb_soul_draw(NUBATAMA)},
}

# Soul-check rows with a name part: the name must not be only the longer Extreme / Reverse name.
for code in ("BT13/003", "BT13/004"):
    HAND[code][1] = {
        "from": "EB03/029#0",
        "set": {**at("steps[0].conditions[0]", filters=3, filter=PART_AND, filter_value=ETHICS_BUSTER, filter2="0x1000f",
                     filter2_value=BUSTER_EXTREME, filter3=15, filter3_value=REVERSE_MARK),
                "steps[0].effects[0].amount": 2000},
        "_note": "EB03/029#0 (a card in soul -> +N): name part Ethics Buster, without Extreme or Я. The card is BT10/008 and S08, "
                 "in mod vintage_bt10: a name part, because that mod may be off",
        "_close": EXE_OK + "a selector holds three (filter, value) pairs, each added by query_filter_pair 0x1400b9060 "
                           "(build_card_query 0x1400b9740), joined by their high half"}
# Chaos Breaker Dragon's ACT has no Limit Break
HAND["BT13/007"][1]["set"].update({"keyword": 0, "active_kind": 0, "active_value": 0})

# hidden rows (kind 0, no printed text), appended after the printed abilities; the index is what action 65 / 88 uses
HIDDEN = {
    "BT13/048": [{"from": "BT09/070#1",
                  "entries": {"steps[0].conditions[0]": "BT09/070#0:steps[0].conditions[0]"},
                  "set": {"kind": 2, "flags": 0, "circle_count": 2, "circle": "0x90007",
                          **at("steps[0].conditions[0]", kind=1069, zone=0, filters=0, filter=0, filter_value=0,
                               count=GADRIEL_SLOT, count_compare=0)},
                  "_note": "hidden row #2, ALWAYS ON (kind 2, no text, header circles 7 soul / 9 drop: where #1's cost put it, or "
                           "a Soul Blast after it; copies in the deck / hand never trigger-check): BT09/070#1 "
                           "(event 35, choose a damage card, back to the deck, shuffle) if THIS card used #1 this turn (engine "
                           "10.6.142 condition 1069 on turn slot 4; every copy that marked it counts)",
                  "_close": "exact: no delayed status on the card, so Soul Blasting Gadriel later that turn changes nothing"}],
    # Tetra-drive's grant: fires when your rear-guard attacks your opponent's vanguard in exactly the fourth battle, and the stand waits for
    # the end of that battle, because no event says "at the end of the battle your rear-guard attacked"
    "BT13/008": [
        {"from": "D-BT07/090#0",
         "entries": {"steps[0].conditions[1]": "BT08/007#0:steps[0].conditions[0]",
                     "steps[0].effects[0]": "DZ-BT06/031#0:steps[0].effects[1]"},
         "set": {"kind": 0, "circle": 1, "steps[0].conditions[0].count": 4, "steps[0].conditions[0].count_compare": 5,
                 **at("steps[0].conditions[1]", zone="0x20093", filters=0, filter=0, filter_value=0, count_compare=0),
                 "steps[0].effects[0].amount": 4},
         "_note": "hidden row #3: event 176 on VC, exactly the fourth battle, the opponent's vanguard is attacked: schedule row #4 at the end "
                  "of the battle (action 25, event 16)"},
        {"from": "DZ-BT06/031#2",
         "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD, "steps[0].effects[0]": STAND_SELF},
         "set": {**MAY, "steps[0].costs[0].cost": CB2, "steps[0].costs[1].filters": 1, "steps[0].costs[1].filter": 16,
                 "steps[0].costs[1].filter_value": AQUA_FORCE, "steps[0].costs[1].cost": "0x20003"},
         "_note": "hidden row #4: [CB2 & discard two Aqua Force] stand this unit",
         "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): retail scheduled rows carry costs too (D-BT07/015#1, D-BT09/014#2)"},
    ],
    # Bubble Edge's grant
    "BT13/040": [{"from": "TD07/002#0",
                  "entries": {"steps[0].effects[0]": DRAW},
                  "set": {"kind": 0, "circle_count": 2, "circle": "0x20001", "triggers[0].event": 12, "steps[0].conditions[0].count": 4,
                          "steps[0].effects[0].amount": 1},
                  "_note": "hidden row #2: attacks a vanguard, fourth battle or more, draw"}],
    # Daiheart's grant
    "BT13/029": [{"from": "BT04/026#1",
                  "entries": {"steps[0].costs[0]": "EB03/001#0:steps[0].costs[1]", "steps[0].effects[1]": "BT05/003#0:steps[0].effects[1]"},
                  "set": {**MAY, **at("steps[0].costs[0]", filters=2, filter=PART_AND, filter_value=DIMENSIONAL_ROBO, filter2=22,
                                      filter2_value=3, cost="0x20004"),
                          **at("steps[0].selects[0]", zone="0x50001", filters=2, filter=PART_AND, filter_value=DIMENSIONAL_ROBO, filter2=22,
                               filter2_value=3, number="0x1000c", chooser=256),
                          "steps[0].effects[0].action": 167},
                  "_note": "hidden row #1: hits a vanguard, [two G3 Dimensional Robo from hand into soul] (EB03/001#0), search one, ride as {REST} "
                           "(action 167, number mode 0xC as DZ-BT03/006#2), shuffle",
                  "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): action 167 = action 132's handler with the rest flag (0x1403001a0) - the action's handler takes the effect's target list (effect dispatcher 0x1402f5140: [rbp+0x11b0])"}],
    # Bugreed's grant
    "BT13/070": [{"from": "BT08/087#0",
                  "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"],
                  "set": {"kind": 0, "flags": 0},
                  "_note": "hidden row #1: this unit's attack hits, draw"}],
    "BT13/016": [{"from": "BT05/034#2", "set": {"steps[0].effects[0].action": 15},
                  "_note": "hidden row #3: at the end of that turn, the units this ability called are retired"}],
    "BT13/019": [
        {"from": "BT08/102#2",
         "entries": {"steps[0].effects[0]": RETIRE_SELF},
         "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 70},
         "_note": "hidden row #3: at the end of your turn, retire this unit"},
        {"from": "BT08/102#2",
         "entries": {"steps[0].selects[0]": CALL_SELF_SELECT, "steps[0].effects[0]": CALL},
         "set": {"steps[0].selects[0].chooser": 0, "steps[0].selects[0].place": 1},
         "_note": "hidden row #4: your end phase, put into drop from RC, call this card to an open RC"},
    ],
    "BT13/020": [
        {"from": "D-BT07/090#0",
         "entries": {"steps[0].conditions[0]": "BT08/007#0:steps[0].conditions[0]", "steps[0].selects[0]": "BT02/039#0:steps[0].selects[0]",
                     "steps[0].effects[0]": "BT09/013#0:steps[0].effects[1]", "steps[0].effects[1]": GRANT},
         "set": {"kind": 0, "circle": 1, "triggers[0].filters": 1, "triggers[0].filter": 16, "triggers[0].filter_value": GREAT_NATURE,
                 **at("steps[0].conditions[0]", zone="0x20093", filters=0, filter=0, filter_value=0, count_compare=0),
                 "steps[0].effects[1].amount": 4},
         "_note": "hidden row #3: event 176 on VC, a GN attacks the opponent's vanguard: a GN RG +4000 and hidden row #4 EOT. "
                  "Not action 65 + 0x860000: from a granted row the 'chosen unit' comes up empty (in game 2026-11-10: draw, no retire)"},
        {"from": "BT08/102#2",
         "entries": {"steps[0].effects[0]": DRAW, "steps[0].effects[1]": RETIRE_SELF},
         "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 70, "steps[0].effects[0].amount": 1},
         "_note": "hidden row #4 (granted to the chosen RG): at the end of your turn, draw a card and retire this unit (as BT13/019 #3)"},
    ],
    "BT13/041": [{"from": "BT07/003#1", "_note": "hidden row #1: at the end of the turn, retire the chosen units"}],
    "BT13/101": [{"from": "BT02/080#1", "_note": "hidden row #2: at the end of the turn, retire the chosen unit"}],
    "BT13/002": [{"from": TO_HAND_BOUND, "_note": "hidden row #3: the bound card back to the opponent's hand"}],
    "BT13/010": [{"from": TO_HAND_BOUND, "_note": "hidden row #3: the bound cards back to the opponent's hand"}],
    "BT13/024": [{"from": TO_HAND_BOUND, "_note": "hidden row #1: the bound card back to the opponent's hand"}],
    "BT13/053": [{"from": TO_HAND_BOUND, "_note": "hidden row #1: the bound card back to the opponent's hand"}],
    "BT13/004": [{"from": "BT09/024#0",
                  "entries": {"steps[0].effects[0]": STAND_SELF},
                  "clear": ["steps[0].conditions[0]", "steps[0].costs[0]", "steps[0].selects[0]"],
                  "set": {"kind": 0, "circle": 1, "flags": 1},
                  "_note": "hidden row #3: at the end of the battle this attacked a vanguard, stand this unit, once a turn"}],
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


for _code in ['BT13/001', 'BT13/005', 'BT13/017', 'BT13/019', 'BT13/004']:
    HIDDEN.setdefault(_code, []).extend(also_link_joker(v) for v in REVERSE_VG)

# Edict Star-vader, Halcion (FC02/018): the same units get Boost / Intercept / a 5000 Shield auto and are also Link Joker
# while Halcion is your vanguard (tools/mod_pipeline/halcion_rows.py; the three hidden rows come after the Omega / Cradle ones)
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from halcion_rows import HALCION_ROWS  # noqa: E402
for _code in ['BT13/001', 'BT13/005', 'BT13/017', 'BT13/019', 'BT13/004']:
    HIDDEN.setdefault(_code, []).extend(HALCION_ROWS)


STATS = {}
