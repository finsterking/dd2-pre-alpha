"""Hand encodings for BT16 "Legion of Dragons & Blades ver.E" (English set: JP BT16 + BT17 + TD15 + MBT01 cards; Royal Paladin,
Gold Paladin, Narukami, Link Joker, Spike Brothers, Aqua Force) and TD16 "Divine Judgment of the Bluish Flames" (Gold Paladin),
both in mod vintage_bt16. Same format as sets/bt15/_data/hand_encodings.py; the Legion ACT is TD14's legion_act()
(sets/td14/_data/hand_encodings.py). apply_hand.py writes these into the specs; the printed texts stay.

Built 2026-11-07, checked in vgsim only (not installed: the user keeps this set out of the game for now).

Facts used (show_rows.py / find_text.py / vgsim data, 2026-11-07): events 12 this unit attacks a vanguard (BT04/018#1), 3 attacks,
14 attack hits a vanguard (TD07/005#0), 24 attack hits, 7 this unit boosts (PR/0007#0, + trigger filters), 41 boosts a vanguard
(BT05/056#0), 43 boosts a rear-guard (D-BT02/078#0), 30 an attack hits a vanguard in the battle this boosted, 21 end of the battle
this boosted (D-BT08/031#0), 123 end of the battle this attacked a vanguard, 2 placed on RC, 210 this placed on RC from the deck,
256 your other unit placed on RC from the deck (BT15/003), 6 placed on GC, 283 placed on GC from hand, 26 intercepts, 40 your
vanguard's attack hits (D-LBT01/053#0), 71 your opponent's rear-guard retired during your turn (DZ-BT06/002#1), 110 placed on RC
during your battle phase (EB03/009#0), 176 your rear-guard attacks, 310 beginning of your opponent's ride phase (EB01/002#1),
0x5010d this unit's drive check reveals (+ trigger filters, BT01/008#1), 483 this unit performed Legion (legion.c).
Zone lows: 1 yours, 6 your other, 7 your front row, 0xA same column, 0xB your other in this unit's column, 0xE opponent's,
0xF opponent's front row; high 1 units (VC + RC), 2 VC, 3 RC, 7 damage, 8 soul. Filter 0x20001 = filter 1 (name) OR the next pair
(EB02/015#0). Actions 18 amount 3 = battles all front row units (BT09/008#0), 25 schedules this card's row N at the end of that
battle (DZ-BT06/098#0), 55 / 107 power per counted card (D-BT02/114#0 / D-BT05/050#0, per_x zone 3 / 1 'other' + the effect's
filter pair), 71 cannot intercept (BT06/007#0), 74 cannot call grade 1+ from hand to GC (BT09/002#0), 138 swap two rear-guards,
182 exchange with this unit, 203 ChangeBasePower, 197 LostContAbility, 300 LostAutoAbility, 292 CannotNormalRide (EB01/002#1),
269 CONT power per counted rear-guard (BT01/001#1); condition 1064 = k or more different names (diffnames.c), 1006 / 1013 Legion.
Target high 0x20 = the attacking unit, 0x2B the boosted unit, 0x3B the unit this ability rode.

New engine numbers (engine source only, legion.c / delete.c, NOT installed; vgsim mirrors them):
  event 908      your vanguard performed Legion (any of your cards; "When your vanguard [Legion]" on RC)
  event 909      your opponent's vanguard is deleted (fired by action 905 to the deleting player's cards)
  action 905     delete: note the opponent's vanguards as deleted until the end of their next turn + event 909; the rows put the
                 game's own statuses next to it (203 base power 0, 197 lose CONT, 300 lose AUTO, duration 4)
  condition 1065 your opponent has a deleted vanguard
  condition 1066 your vanguard performed Legion this turn
"""
ROYAL_PALADIN, GOLD_PALADIN, NARUKAMI, LINK_JOKER, SPIKE_BROTHERS, AQUA_FORCE = 2, 6, 12, 15, 16, 22
# name parts: loader 193 Liberator; dzbt12's 204 Brawler, 205 Big Bang Knuckle; BT15's 401 Blue Storm, TD14's 404 Seeker;
# 405 Bluish Flame and 406 Deletor are new (apply_same_shape.py -> new_name_parts.json). Other mods' parts are declared here too
# (their mod may be off; a key the loader does not know crashes the game).
LIBERATOR, BRAWLER, BIG_BANG_KNUCKLE, BLUE_STORM, SEEKER, BLUISH_FLAME, DELETOR = 193, 204, 205, 401, 404, 405, 406
EXTRA_PARTS = {"Brawler": BRAWLER, "Big Bang Knuckle": BIG_BANG_KNUCKLE, "Blue Storm": BLUE_STORM, "Seeker": SEEKER}
PART_JP = {"Brawler": "喧嘩屋", "Big Bang Knuckle": "ビッグバンナックル", "Blue Storm": "蒼嵐", "Seeker": "探索者",
           "Bluish Flame": "青き炎", "Deletor": "根絶者"}
BLASTER_BLADE, BLASTER_BLADE_SEEKER = 15001, 17445        # BT01/002 (filter 1 = by name), TD14/005 (vintage_bt15)
EV_VG_LEGION, EV_OPP_DELETED = 908, 909
EV_FRONT_RETIRED = "0x1110047"                            # event 71 + marker 0x111 (engine 10.6.138, approxfix.c)
ACT_DELETE = 905
C_THIS_LEGION, C_VG_LEGION, C_OPP_DELETED, C_LEGION_TURN = 1006, 1093, 1065, 1066
LB4 = {"keyword": 26, "active_kind": 1, "active_value": 4}
LB5 = {"keyword": 26, "active_kind": 1, "active_value": 5}
MAY = {"flags": "0x10000"}
MAY_ONCE = {"flags": "0x10001"}                        # you may pay + cannot be used again this turn
ONCE = {"flags": 1}
CB1, CB2, CB3, SB1, SB2 = "0x10001", "0x20001", "0x30001", "0x10002", "0x20002"
CLAN_AND = "0x10010"                                   # filter 16 joined by AND to the next pair
PART_AND = "0x10002"                                   # filter 2 joined by AND to the next pair
LOCK_SELECT, LOCK = "D-SS04/001#1:steps[0].selects[0]", "D-SS04/001#1:steps[0].effects[0]"   # opponent's RG, action 242
LOCK_COST = "D-SS04/001#1:steps[0].costs[1]"           # cost type 0x22 zone 0x30001: lock one of your rear-guards
VG_CLAN = "BT04/010#0:steps[0].conditions[0]"          # kind 5 zone 0x20001 clan
VG_PART = "BT05/014#0:steps[0].conditions[0]"          # kind 5 zone 0x20001 name part
ANY_LOCKED = "DZ-BT06/088#0:steps[0].conditions[0]"    # kind 162 (its or-join is cleared with count_compare 0)
COUNT = "BT06/089#0:steps[0].conditions[0]"            # kind 7 zone 0x7000e count 3 compare 1
BATTLE_NO = "TD07/002#0:steps[0].conditions[0]"        # kind 53 count compare
MORE_RG = "BT06/079#0:steps[0].conditions[0]"          # more rear-guards than your opponent (kind 43)
ALL_RESTED = "BT01/039#0:steps[0].conditions[0]"       # all of the opponent's vanguard and rear-guards are REST (kind 281)
NOT_HIT = "DZ-BT07/123#2:steps[0].conditions[1]"       # kind 250: that attack did not hit
PREV_DID = "D-LBT04/007#1:steps[1].conditions[0]"      # kind 45: the previous step did something
POWER_EOT = "BT09/007#0:steps[0].effects[0]"           # this unit +N until end of turn
POWER_EOB = "BT04/010#0:steps[0].effects[0]"           # this unit +N until end of battle
CRIT_EOT = "BT09/007#0:steps[0].effects[1]"            # this unit +1 critical until end of turn
CRIT_EOB = "EB01/034#2:steps[0].effects[1]"            # +1 critical (set target 0x210000, duration 2)
CHOSEN_POWER = "BT09/092#0:steps[0].effects[0]"        # chosen unit +N until end of turn
DRAW = "BT09/012#1:steps[0].effects[0]"                # draw (amount N; BT09/012#1 draws 2: always set amount)
SHUFFLE = "BT04/002#0:steps[0].effects[1]"             # shuffle your deck
SC = "BT03/055#0:steps[0].effects[0]"                  # soul charge (action 7 amount N)
STAND_CHOSEN = "BT01/008#1:steps[0].effects[0]"        # action 17 on the chosen unit
STAND_SELF = "PR/0079#0:steps[0].effects[0]"           # this unit, action 17
CB_COST = "BT02/057#0:steps[0].costs[0]"               # counter blast (cost value N)
SB_COST = "PR/0005#0:steps[0].costs[0]"                # soul blast (cost value N)
DISCARD = "BT08/087#0:steps[0].costs[0]"               # discard from hand (zone 0x40001, cost 0x10003)
DISCARD_G3 = "BT04/075#1:steps[0].costs[0]"            # discard a grade 3 <clan> from hand (zone 0x40009 clan grade 3 = )
SOUL_COST = "BT02/048#0:steps[0].costs[0]"             # put this unit into your soul
RETIRE_OWN_COST = "BT04/001#1:steps[0].costs[1]"       # retire N of your <clan> rear-guards (zone 0x30001 cost 0xN0007)
SOUL_OWN_COST = "BT03/002#1:steps[0].costs[1]"         # put one of your <clan> rear-guards into soul (cost 0x10004)
THIS_BOTTOM = "BT09/047#0:steps[0].costs[1]"           # put this unit on the bottom of your deck (cost 0xB)
THIS_TOP = "BT05/022#0:steps[0].costs[0]"              # put this unit on top of your deck (cost 0xA)
RETIRE = "BT01/033#1:steps[0].effects[0]"              # action 15 on the chosen unit
GRANT = "BT08/039#1:steps[0].effects[1]"               # action 88 on the chosen unit, until end of turn; amount = row
GRANT_SELF = "BT01/004#1:steps[0].effects[1]"          # action 88 on this unit, until end of turn; amount = row
SCHEDULE = "BT09/022#0:steps[2].effects[0]"            # action 65 on this card; amount = row
OPP_CHOOSES_RG = "BT03/002#1:steps[0].selects[0]"      # zone 0x30018, one, chooser 1
OPP_RG = "BT01/002#0:steps[0].selects[0]"              # zone 0x3000e, one
DECK_SEARCH = "BT04/002#0:steps[0].selects[0]"         # zone 0x50009 grade <= 1 clan, up to one, call mode
DECK_NAMED = "BT04/075#1:steps[0].selects[0]"          # zone 0x50001 filter 1, up to one (mode 1)
HAND_CALL_SELECT = "D-LBT04/007#1:steps[0].selects[0]"  # hand, part + unit kind, place 1, up to N, call mode
DROP_SELECT = "BT06/028#0:steps[0].selects[0]"         # drop zone 0x60001 filter 1, up to one
SOUL_SELECT = "BT07/004#0:steps[0].selects[0]"         # soul 0x80001 with filters, call mode
CALL = "BT04/002#0:steps[0].effects[0]"                # action 4 on the chosen card
CALL_REST = "BT09/037#0:steps[2].effects[0]"           # action 29: call at REST
LOOK = "EB03/014#1:steps[0].effects[0]"                # look at the top N (target_number)
LOOKED_CALL_SELECT = "EB03/014#1:steps[1].selects[0]"  # looked cards, clan, open RC, up to N, call mode
TURN_FACE_UP = "BT02/048#0:steps[1].selects[0]"        # face down damage card, up to one
FACE_UP = "BT02/048#0:steps[1].effects[0]"             # action 128
TWO_FACE_UP = "BT09/011#0:steps[0].selects[0]"         # up to two face down damage cards
TO_HAND = "D-LBT01/016#0:steps[0].effects[0]"          # action 10 (set target 0x1b0000)
TO_TOP = "D-BT01/047#0:steps[1].effects[0]"            # action 39 on the chosen card
TO_BOTTOM = "EB03/028#0:steps[1].effects[1]"           # action 41 (set target 0x1b0000)
TO_SOUL_ALL = "BT07/066#1:steps[0].effects[0]"         # action 22 on a zone with filters
TOP_TO_DAMAGE_FD = "BT06/001#1:steps[0].effects[1]"    # top card face down into the damage zone (action 319)
REVEAL_THIS = "TD02/003#0:steps[0].effects[0]"         # action 8 on this card (set target 0x1b0000 for a chosen card)
REST_UNIT = "BT04/034#0:steps[0].effects[0]"           # action 94 on the chosen unit
CANNOT_STAND = "BT04/016#1:steps[0].effects[0]"        # action 146 duration 4 on the chosen unit
DEAL_DAMAGE_STEP = "DZ-BT04/002#1:1"                   # opponent's damage <= 4: choose their vanguard, deal one damage
EOT_BOTTOM = "BT09/022#1"                              # hidden: at the end of the turn the units this called -> deck bottom
DAMAGE_RETURN = "BT09/046#1"                           # hidden: at the end of the turn a damage card back to the deck, shuffle
# "_close" notes for shapes the exe check settled (no GUESS / APPROX: coverage counts them as hand encodings)
EXE_OK = "exe-checked 2026-11-07 (notes/vgsim/vgsim_exe_verify_20261107.md): "
LORD = {"from": "BT09/002#2", "_note": "Lord (BT09/002#2)"}


NO_LB = {"keyword": 0, "active_kind": 0, "active_value": 0}
OPP_VG_G3 = "DZ-BT04/002#1:steps[0].conditions[0]"     # kind 5 zone 0x20011 grade 3 compare 1: opponent's vanguard grade 3+
ATTACK_VG = "BT04/018#1"                               # VC: when this unit attacks a vanguard, +2000 until end of that battle
CB_ATTACK = "EB02/008#0"                               # VC/RC [CB1] when this unit attacks, may pay: +3000 until end of battle
ACT_POWER = "BT02/057#0"                               # ACT VC/RC [CB1] this unit +1000 until end of turn
PLACED_OTHER = "BT04/013#0"                            # placed on RC [CB2]: another of your <<clan>> units +4000 EOT
RC_EVENT_POWER = "D-LBT01/053#0"                       # RC: when your vanguard's attack hits (event 40), +5000 EOT
BOOST_VG = "BT05/056#0"                                # RC: boosts a <<clan>> vanguard (event 41) -> the boosted unit +4000 EOB
PLACED_FACE_UP = "BT01/059#0"                          # placed on RC, condition: a damage card face up (action 128)
DECK_CALL = "BT04/002#0"                               # placed on VC/RC [CB2]: deck search, call, shuffle
VC_RETIRE = "BT01/033#1"                               # VC: when this unit's attack hits (24), choose a rear-guard, retire it
INTERCEPT_SHIELD = "BT02/056#0"                        # intercepts (26), <<clan>> vanguard: shield +5000 EOB
PG = "BT09/014#1"                                      # [discard a <<clan>>] placed on GC: a <<clan>> being attacked cannot be hit
LOOK_CALL = "EB03/014#1"                               # look at N, call up to M of them, the rest to the bottom (3 steps)
LOOK_HAND = "EB02/015#0"                               # look at N, up to one named card revealed to the hand, shuffle (3 steps)
DRIVE_STAND = "BT01/008#1"                             # VC: drive check reveals (0x5010d + filters): choose a rear-guard, STAND
CANNOT_INTERCEPT = "BT06/007#0"                        # placed on VC or RC: an opponent's rear-guard cannot intercept EOT
DISCARD_DRAW = "BT08/087#0"                            # VC/RC [discard] attack hits, condition, may pay: draw
ACT_SOUL_FRAME = "BT02/048#0"                          # ACT RC [put this unit into your soul], step 1 condition / select / effect
SCHEDULE_BATTLE = "DZ-BT06/098#0:steps[0].effects[1]"  # action 25 on this unit (amount = row): at the end of that battle
SCHEDULED_ROW = "DZ-BT06/098#1"                        # the scheduled row (event 16): this unit into the soul
OPP_FRONT_RG = "DZ-BT03/096#0:steps[0].selects[0]"     # one of your opponent's front row rear-guards (0x3000f)
CRIT_CONT = "DZ-BT07/016#0:steps[0].effects[0]"        # CONT: this unit +1 critical during your turn (duration 0x80000)


def cid(n):
    """Id of BT16/NNN."""
    return 17800 + n


def td(n):
    """Id of TD16/NNN."""
    return 17760 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def cond(kind, **extra):
    """Field values for a condition entry of kind `kind` (start from COUNT and blank its zone / filters)."""
    return {"kind": kind, "zone": 0, "filters": 0, "filter": 0, "filter_value": 0, "count": 0, "count_compare": 0, **extra}


def legion_act(mates, names):
    """[Legion 20000] "mate" (TD14's legion_act): opponent's vanguard grade 3+, not yet this stay on VC (1007), four drop cards back
    into the deck (0x4000b on 0x60001), the mate by id from the deck (two possible mates: filter 1 OR filter 1), 442 + 441 + shuffle."""
    sel = {"filter_value": mates[0], "number": "0x10001", "chooser": 256}
    if len(mates) > 1:
        sel.update(filters=2, filter="0x20001", filter2=1, filter2_value=mates[1])
    return {"from": "BT09/007#0",
            "entries": {"steps[0].conditions[0]": OPP_VG_G3, "steps[0].conditions[1]": COUNT, "steps[0].conditions[2]": COUNT,
                        "steps[0].costs[0]": THIS_BOTTOM, "steps[0].selects[0]": DECK_NAMED,
                        "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CALL, "steps[0].effects[2]": SHUFFLE},
            "clear": ["steps[0].costs[1]"],
            "set": {**NO_LB, "flags": 0,
                    "steps[0].conditions[0].count_compare": "0x10000",
                    **at("steps[0].conditions[1]", **cond(1007)),
                    **at("steps[0].conditions[2]", zone="0x60001", filters=0, filter=0, filter_value=0, count=4, count_compare=1),
                    **at("steps[0].costs[0]", zone="0x60001", cost="0x4000b"),
                    **at("steps[0].selects[0]", **sel),
                    **at("steps[0].effects[0]", target="0x210000", action=442, amount=0, duration=0),
                    **at("steps[0].effects[1]", target="0x1b0000", action=441)},
            "_note": f"Legion (TD14's legion_act: DZ-BT09/008#0's shape on BT09/007#0's ACT VC frame, no LB): opponent's vanguard grade "
                     f"3+, 1007, four or more drop cards; four drop cards to the deck bottom; up to one {' or '.join(names)} "
                     f"(id {' / '.join(map(str, mates))}) from the deck: 442, 441, shuffle"}


def this_legion(slot="steps[0].conditions[0]"):
    return {"entries": {slot: COUNT}, "set": at(slot, **cond(C_THIS_LEGION))}


SQUIRM_SLOT = 2                                           # oncebattle.c battle slot (Yatagarasu uses 1)


def merge(*parts):
    """Merge partial encodings: entries / set dicts and clear lists are combined, the first "from" / "_note" win."""
    out = {}
    for p in parts:
        for k, v in p.items():
            if k in ("entries", "set", "steps"):
                out.setdefault(k, {}).update(v)
            elif k == "clear":
                out.setdefault(k, []).extend(v)
            else:
                out.setdefault(k, v)
    return out


def vc_legion_attack(amount):
    """VC: when this unit attacks a vanguard, if this unit is Legion, +N until end of that battle (TD14/002#1)."""
    return merge({"from": ATTACK_VG, "set": {"steps[0].effects[0].amount": amount},
                  "_note": f"BT04/018#1 (VC: attacks a vanguard, +N EOB) with condition 1006 (this unit is Legion), +{amount}"},
                 this_legion())


def rc_attack_vg(amount=2000):
    return {"from": ATTACK_VG, "set": {"circle": 2, "steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 on RC (+{amount} until end of that battle)"}


def rc_attack_vg_legion(amount=4000):
    """RC: when this unit attacks, if your vanguard is Legion, +4000 EOB (TD14/007)."""
    return {"from": ATTACK_VG, "entries": {"steps[0].conditions[0]": COUNT},
            "set": {"circle": 2, "triggers[0].event": 3, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                    "steps[0].effects[0].amount": amount},
            "_note": f"BT04/018#1 on RC, event 3 (attacks) with condition 1093 (your vanguard is Legion), +{amount} EOB (TD14/007)"}


def boost_vg_legion(amount=4000):
    """RC: when this unit boosts a vanguard, if your vanguard is Legion, the boosted unit +4000 EOB (TD14/012)."""
    return {"from": BOOST_VG,
            "set": {**at("triggers[0]", filters=0, filter=0, filter_value=0),
                    **at("steps[0].conditions[0]", **cond(C_VG_LEGION)), "steps[0].effects[0].amount": amount},
            "_note": "BT05/056#0 (RC: boosts a vanguard, event 41, the boosted unit +N EOB) for any vanguard with condition 1093 "
                     f"(your vanguard is Legion), +{amount} (TD14/012)"}


def hit_vg_legion_draw():
    """RC: when this unit's attack hits a vanguard, if your vanguard is Legion, draw a card."""
    return {"from": "TD07/005#0", "clear": ["steps[0].conditions[1]"],
            "set": {"circle_count": 1, "circle": 2, **at("steps[0].conditions[0]", **cond(C_VG_LEGION))},
            "_note": "TD07/005#0 (attack hits a vanguard, event 14: draw) on RC with condition 1093 (your vanguard is Legion) "
                     "instead of the clan + battle-number conditions"}


def on_event_power(event, amount, cond_kind=None, what=""):
    """RC: when <event>, this unit +N until end of turn (D-LBT01/053#0's frame)."""
    enc = {"from": RC_EVENT_POWER, "set": {"triggers[0].event": event, "steps[0].effects[0].amount": amount},
           "_note": f"D-LBT01/053#0 (RC: on an event, +N EOT) on event {event} ({what}), +{amount}"}
    if cond_kind:
        enc["entries"] = {"steps[0].conditions[0]": COUNT}
        enc["set"].update(at("steps[0].conditions[0]", **cond(cond_kind)))
        enc["_note"] += f", condition {cond_kind}"
    return enc


def placed_self_power(event, amount):
    """Placed on RC (event 2 / 210 from the deck), if your vanguard is Legion: this unit +N EOT (BT04/013#0 frame)."""
    return {"from": PLACED_OTHER, "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOT},
            "clear": ["steps[0].costs[0]", "steps[0].selects[0]"],
            "set": {"triggers[0].event": event, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                    "steps[0].effects[0].amount": amount},
            "_note": f"BT04/013#0 frame (placed on RC) on event {event}, condition 1093 (your vanguard is Legion): this unit "
                     f"+{amount} EOT"}


def pg():
    """Perfect guard with no clan: [discard a card] placed on GC: one of your units being attacked cannot be hit EOB."""
    return {"from": PG, "set": {**at("steps[0].costs[0]", filters=0, filter=0, filter_value=0),
                                **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0)},
            "_note": "BT09/014#1 (perfect guard) without the clan filters on the cost and on the unit being attacked"}


def quintet_any():
    """[CB1] placed on GC from hand: call the top five of the deck to GC (BT14/BT15's quintet() without clan or vanguard check)."""
    return {"from": "BT02/025#0",
            "steps": {"1": "DZ-BT08/054#0:2"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": "DZ-BT02/079#0:steps[0].effects[0]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**MAY, "steps": 2, "triggers[0].event": 283, "steps[0].costs[0].cost": CB1,
                    "steps[0].effects[0].target_number": 5,
                    **at("steps[1].effects[0]", target="0x1e0000", target_compare=0, target_filters=0, target_filter=0,
                         target_filter_value=0, action=136)},
            "_note": "BT02/025#0 frame on event 283 (placed on GC from hand) with [CB1] (may pay): reveal the top five "
                     "(DZ-BT02/079#0), then all revealed cards to GC (action 136 on 0x1e0000, no clan filter: the text calls "
                     "all five); BT15's quintet() without the vanguard condition",
            "_close": "APPROX: the five are called standing (the game's call-to-GC act has no REST; guardians never stand up anyway)"}


def look_call(n, number="0x10002", filt=None, rest="bottom", what=""):
    """Look at N, call up to M (filter) to an open RC, the rest to the deck bottom (EB03/014#1's three steps)."""
    sets = {"steps[0].effects[0].target_number": n, **at("steps[1].selects[0]", number=number, place=1, chooser=256)}
    if filt:
        sets.update(at("steps[1].selects[0]", filters=1, filter=filt[0], filter_value=filt[1]))
    else:
        sets.update(at("steps[1].selects[0]", filters=0, filter=0, filter_value=0))
    enc = {"from": LOOK_CALL, "set": sets, "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"]}
    if rest == "shuffle":
        enc["entries"] = {"steps[2].effects[0]": SHUFFLE}
        enc["clear"].append("steps[2].selects[0]")
        sets["steps[2].effects[0].target"] = 1
    enc["_note"] = f"EB03/014#1's three steps: look at the top {n}, up to {int(number, 16) & 0xF} {what} called to open RCs, " \
                   f"the rest {'to the deck bottom' if rest == 'bottom' else 'stay (the deck is shuffled)'}"
    return enc


def look_hand(n, filt, what, grade=None):
    """Look at N, up to one card (filter) revealed into the hand, shuffle (EB02/015#0's three steps)."""
    sel = {"filters": 1, "filter": filt[0], "filter_value": filt[1], "filter2": 0, "filter2_value": 0}
    if grade:                                               # 2026-11-09 user (Menprius let any Seeker through): the retail
        sel.update(filters=0, filter=0, filter_value=0, grade=grade[0], grade_compare=grade[1],   # grade-filtered look
                   zone="0x1a0009")                         # (DZ-BT08/003#0) selects on zone 0x1A low 9, not low 0
    return {"from": LOOK_HAND, "set": {"steps[0].effects[0].target_number": n, **at("steps[1].selects[0]", **sel)},
            "_note": f"EB02/015#0 (look at N, up to one card revealed into the hand, shuffle): the top {n}, {what}"}


def with_header(enc, kind=2, event=None, circle=None, circle_count=None, flags=None, cost=None, conds=(), clear_trig=False):
    """Change the header of an encoding: trigger event (single trigger), circle, flags, costs (list of (ref, values)),
    conditions (list of (kind-or-ref, values))."""
    enc = merge(enc)
    s = enc.setdefault("set", {})
    e = enc.setdefault("entries", {})
    if event is not None:
        s.update(at("triggers[0]", join=1, event=event, filters=0, filter=0, filter_value=0))
    if circle is not None:
        s["circle_count"] = 1 if circle_count is None else circle_count
        s["circle"] = circle
    if flags is not None:
        s["flags"] = flags
    for k, (ref, vals) in enumerate(cost or ()):
        e[f"steps[0].costs[{k}]"] = ref
        s.update(at(f"steps[0].costs[{k}]", **vals))
    for k, (what, vals) in enumerate(conds):
        slot = f"steps[0].conditions[{k}]"
        if isinstance(what, int):
            e[slot] = COUNT
            s.update(at(slot, **cond(what, **vals)))
        else:
            e[slot] = what
            s.update(at(slot, **vals))
    if "clear" in enc:
        enc["clear"] = [c for c in enc["clear"] if c not in e]
    return enc


CB = lambda n, **f: (CB_COST, {"cost": f"0x{n:x}0001", **f})          # noqa: E731
SB = lambda n: (SB_COST, {"cost": f"0x{n:x}0002"})                      # noqa: E731
DISC = lambda **f: (DISCARD, f)                                        # noqa: E731
SOUL_THIS = (SOUL_COST, {})
PART = lambda p: {"filters": 1, "filter": 2, "filter_value": p}        # noqa: E731
NAMES2 = lambda a, b: {"filters": 2, "filter": "0x20001", "filter_value": a, "filter2": 1, "filter2_value": b}   # noqa: E731
# NAMES2 is "name A OR name B" for SELECTS / COSTS / conditions only: on a TRIGGER the exe ANDs every filter pair and never
# reads the join (trigger_filter_apply 0x1400b2510), so it asked for a card with both names and never fired (tester
# 2026-11-12: BT16/004 Prominence Core). A trigger's "A or B" is two trigger records on one event, one name each (join 2),
# as retail DZ-BT08/038 Cephis (Tear Dragon OR Mermaid); normalize_owner numbers the records.
NAMES2_TRIGGERS = lambda event, a, b, **kw: {  # noqa: E731
    **{f"triggers[{t}].{k}": v for t, n in ((0, a), (1, b))
       for k, v in {"join": 2, "event": event, **kw, "filters": 1, "filter": 1, "filter_value": n, "filter2": 0,
                    "filter2_value": 0}.items()}}


def middle_column_attack(amount=3000):
    """VC: when this unit attacks a vanguard, if you have another unit in your middle column, +3000 EOB."""
    return {"from": ATTACK_VG, "entries": {"steps[0].conditions[0]": COUNT},
            "set": {**at("steps[0].conditions[0]", **cond(7, zone="0x1000b", count=1, count_compare=1)),
                    "steps[0].effects[0].amount": amount},
            "_note": "BT04/018#1 (VC: attacks a vanguard) with kind 7 on zone 0x1000b (your other units in this unit's column) >= 1, "
                     f"+{amount} EOB",
            "_close": "exact (2026-11-11 APPROX audit): the zone 1 query matches the attached Legion mate (query_zone_match "
                      "case 1) and the column test reads card +0x20 = the VC circle, so the mate is 'another unit in your middle "
                      "column' as rule 6.4.3.2 says (vgsim interp zone 1 since 2026-11-11)"}


def sb_attack_vg(amount=3000):
    """VC/RC [SB1] when this unit attacks a vanguard, may pay: +3000 EOB."""
    return {"from": CB_ATTACK, "entries": {"steps[0].costs[0]": SB_COST},
            "set": {**MAY, "triggers[0].event": 12, "steps[0].costs[0].cost": SB1, "steps[0].effects[0].amount": amount},
            "_note": f"EB02/008#0 (VC/RC [cost] attacks, +N EOB) on event 12 (attacks a vanguard) with [SB1], +{amount}"}


def attack_vg_count(zone, filt, count, amount=3000, what=""):
    """VC/RC: when this unit attacks a vanguard, if (kind 7 count) ..., +N EOB (BT06/089#0)."""
    c = {"zone": zone, "count": count, "count_compare": 1 if count else 2, "filters": 0, "filter": 0, "filter_value": 0}
    if filt:
        c.update(PART(filt))
    return {"from": "BT06/089#0",
            "set": {"triggers[0].event": 12, **at("steps[0].conditions[0]", **c), "steps[0].effects[0].amount": amount},
            "_note": f"BT06/089#0 (VC/RC: attacks, kind 7 count, +3000 EOB) on event 12 with {what}"}


def act_vc_power(cost, amount, conds=(), crit=False, what=""):
    """ACT VC [cost] (conditions) this unit +N (/+1 critical) until end of turn (BT02/057#0)."""
    enc = {"from": ACT_POWER, "set": {"circle_count": 1, "circle": 1, "steps[0].effects[0].amount": amount},
           "_note": f"BT02/057#0 (ACT [CB1] +1000 EOT) on VC only: {what}, +{amount}" + (" / +1 critical" if crit else "")}
    if crit:
        enc["entries"] = {"steps[0].effects[1]": CRIT_EOT}
    return with_header(enc, cost=[cost], conds=conds)


def delete_steps(first):
    """Two steps from `first`: the game's statuses on all of your opponent's vanguards until the end of their next turn
    (203 base power 0, 197 lose CONT, 300 lose AUTO; duration 4), then action 905 (engine delete.c: note them as deleted + event 909)."""
    return {"entries": {f"steps[{first}].effects[0]": POWER_EOT, f"steps[{first}].effects[1]": POWER_EOT,
                        f"steps[{first}].effects[2]": POWER_EOT, f"steps[{first + 1}].effects[0]": POWER_EOT},
            "set": {**at(f"steps[{first}].effects[0]", target="0x2000e", action=203, amount=0, duration=4),
                    **at(f"steps[{first}].effects[1]", target="0x2000e", action=197, amount=0, duration=4),
                    **at(f"steps[{first}].effects[2]", target="0x2000e", action=300, amount=0, duration=4),
                    **at(f"steps[{first + 1}].effects[0]", target="0x2000e", action=ACT_DELETE, amount=0, duration=4)}}


DELETE_NOTE = ("delete = step with the game's own statuses on your opponent's vanguards (0x2000e) until the end of their next turn "
               "(duration 4): 203 ChangeBasePower 0, 197 LostContAbility, 300 LostAutoAbility; next step action 905 (engine "
               "delete.c, not installed: notes them as deleted for condition 1065 and fires event 909)")
DELETE_CLOSE = ("exact (engine delete.c): 905 / 1065 / 909 since 10.6.95; face down + no ACT use since 10.6.110-111, still "
                "viewable since 10.6.131 (vgsim bt16_mirror mirrors the numbers and the ACT lock)")


def lock_opp_front(event, circle=None):
    """When <event>, if your opponent has a deleted vanguard (1065): choose one of their front row rear-guards, lock it."""
    enc = {"from": CANNOT_INTERCEPT,
           "set": {**at("triggers[0]", join=1, event=event), **at("triggers[1]", join=0, event=0),
                   **at("steps[0].conditions[0]", **cond(C_OPP_DELETED)), "steps[0].selects[0].zone": "0x3000f",
                   **at("steps[0].effects[0]", action=242, duration=0)},
           "_note": f"BT06/007#0 (placed: choose an opponent's rear-guard, action) on event {event} with condition 1065 (your "
                    "opponent has a deleted vanguard, engine delete.c): one of their front row rear-guards (0x3000f) locked (242)"}
    if circle:
        enc["set"].update(circle_count=1, circle=circle)
    return enc


def deck_call_on(event, cost, filt, what, circle=2, number="0x10002", place=0, grade=(0, 0), conds=(), extra=None):
    """When <event> [cost]: search the deck for up to N (filter), call to RC, shuffle (BT04/002#0). Place 0 = any RC, 1 = an
    open RC (BT04/002#0's own place 3 is 'the same column as this unit', select place codes 0x1400b8690; vgsim 2026-11-07:
    File called nothing after going to the soul)."""
    sel = {"number": number, "place": place, "grade": grade[0], "grade_compare": grade[1], "chooser": 256,
           "filters": 0, "filter": 0, "filter_value": 0}
    if filt:
        sel.update(filt)
    enc = {"from": DECK_CALL, "clear": ["steps[0].conditions[0]"],
           "set": {**at("triggers[0]", join=1, event=event), **at("triggers[1]", join=0, event=0),
                   **at("steps[0].selects[0]", **sel), **(extra or {})},
           "_note": f"BT04/002#0 (deck search, call, shuffle) on event {event}: {what}"}
    if circle:
        enc["set"].update(circle_count=1, circle=circle)
    if cost:
        enc["set"]["flags"] = "0x10000"
    else:
        enc["clear"].append("steps[0].costs[0]")
    return with_header(enc, cost=cost or (), conds=conds)


HAND = {
    # ---- Aqua Force ----
    "BT16/010": {
        0: legion_act([cid(56)], ["Blue Storm Marine General, Starless"]),
        1: {"from": "TD07/002#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[1]": COUNT, "steps[0].effects[1]": CRIT_EOB},
            "set": {**MAY, "triggers[0].event": 12, "steps[0].costs[0].cost": CB1, **at("steps[0].conditions[0]", count=4),
                    **at("steps[0].conditions[1]", **cond(C_THIS_LEGION)), "steps[0].effects[0].amount": 5000,
                    **at("steps[0].effects[1]", target="0x210000", duration=2)},
            "_note": "TD07/002#0 (VC: attacks, battle number, +N EOB) on event 12 with [CB1] (may pay), fourth battle or more "
                     "(kind 53 >= 4) and condition 1006 (this unit is Legion): +5000 / +1 critical EOB"},
        2: middle_column_attack()},
    "BT16/026": {1: pg()},
    "BT16/054": {
        0: legion_act([cid(55)], ["Blue Storm Marine General, Ianis"]),
        1: {"from": DRIVE_STAND,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT, "steps[0].effects[1]": CHOSEN_POWER},
            "set": {**MAY, **NAMES2_TRIGGERS(269, cid(54), cid(55), grade=0), "steps[0].costs[0].cost": CB1,
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].selects[0]", number="0x20001", chooser=256),
                    **at("steps[0].effects[1]", target="0x1b0000", amount=5000, duration=1)},
            "_note": "BT01/008#1 (VC: drive check reveals + trigger filters: choose a rear-guard, STAND) on plain event 269 (0x5010d's "
                     "high half 5 = 'grade == N', vgsim 2026-11-07) with [CB1] (may pay), the "
                     "revealed card named Zaharias or Ianis (filter 1 OR filter 1: the two units on your VC while this unit is "
                     "Legion, condition 1006), up to two rear-guards: STAND, +5000 EOT"},
        2: act_vc_power(CB(1), 2000, what="[CB1]")},
    "BT16/055": {0: {"from": "TD07/005#0", "clear": ["steps[0].conditions[1]"],
                     "set": {"circle_count": 1, "circle": 2,
                             **at("steps[0].conditions[0]", zone=0, filters=0, filter=0, filter_value=0, kind=53, count=3,
                                  count_compare=1)},
                     "_note": "TD07/005#0 (attack hits a vanguard, event 14, draw) on RC, third battle or more (kind 53), no clan "
                              "condition"}},
    "BT16/056": {0: {"from": "BT08/007#0",
                     "set": {**at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT08/007#0 (RC: attacks a vanguard, first battle: +N EOB and at the close step exchange with a rear-guard "
                              "in this column, action 25) with condition 1093 (your vanguard is Legion) instead of the clan, +3000",
                     "_close": "APPROX: the exchange partner keeps BT08/007#1's Aqua Force filter (hidden row #1)"}},
    "BT16/142": {0: {"from": "D-BT08/031#0", "clear": ["steps[0].costs[0]"],
                     "set": {**at("steps[0].conditions[0]", **cond(C_VG_LEGION))},
                     "_note": "D-BT08/031#0 (RC: end of the battle this boosted, event 21: choose two rear-guards, swap, action "
                              "138) with condition 1093 (your vanguard is Legion), no cost"}},
    "BT16/143": {0: boost_vg_legion(4000)},
    "BT16/144": {1: {"from": "BT08/039#1",
                     "entries": {"steps[0].effects[0]": GRANT},
                     "clear": ["steps[0].effects[1]"],
                     "set": {**at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, chooser=0),
                             "steps[0].effects[0].amount": 2},
                     "_note": "BT08/039#1 (ACT RC [soul]: a unit gets a row until end of turn, action 88) choosing your vanguard, "
                              "granting hidden row #2 (BT15/029's form)"}},

    # ---- Gold Paladin ----
    "BT16/003": {
        0: legion_act([cid(16)], ["Regulation Liberator, Aglovale"]),
        1: {"from": "BT03/041#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": COUNT,
                        "steps[0].effects[0]": CRIT_EOT, "steps[0].effects[1]": GRANT_SELF},
            "set": {**MAY, **at("triggers[0]", event=256, filters=0, filter=0, filter_value=0), "steps[0].costs[0].cost": CB1,
                    **at("steps[0].costs[1]", **PART(BLUISH_FLAME)), **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    "steps[0].effects[0].target": "0x210000", "steps[0].effects[1].amount": 3},
            "_note": "BT03/041#0 (VC: your unit placed on RC) on event 256 (your other unit placed on RC from your deck) with [CB1 & "
                     "discard a card with Bluish Flame (part 405)] (may pay), condition 1006: +1 critical EOT and hidden row #3 "
                     "until end of turn (when this unit attacks: your opponent cannot call grade 1+ from hand to GC that battle)",
            "_close": "APPROX: 'your unit placed on RC from your deck' is event 256 (your OTHER unit): this card is on VC anyway"},
        2: merge({"from": ACT_POWER, "steps": {"0": "EB03/014#1:0", "1": "EB03/014#1:1", "2": "EB03/014#1:2"},
                  "entries": {"steps[0].costs[1]": CB_COST},
                  "clear": ["steps[0].conditions[0]"],
                  "set": {**ONCE, "steps": 3, "circle_count": 1, "circle": 1,
                          **at("steps[0].costs[0]", filters=0, filter=0, filter_value=0), "steps[0].costs[1].cost": CB1,
                          "steps[0].effects[0].target_number": 4,
                          **at("steps[1].selects[0]", filter=2, filter_value=LIBERATOR, number="0x10002")},
                  "_note": "BT02/057#0's ACT frame on VC with EB03/014#1's steps: [retire one of your rear-guards (0x10007, no clan) & "
                           "CB1], look at four, up to one Liberator (part 193) to RC, the rest to the bottom; once per turn"})},
    "BT16/004": {
        0: legion_act([td(6)], ["Oath Liberator, Aglovale"]),
        1: {"from": "BT03/041#0",
            "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CRIT_EOT},
            "set": {"flags": 0, **NAMES2_TRIGGERS(256, cid(4), td(6)),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)), "steps[0].effects[0].amount": 3000},
            "_note": "BT03/041#0 (VC: your unit placed on RC + trigger filters) on event 256 (placed on RC from your deck), the unit "
                     "named Prominence Core or Oath Liberator, Aglovale (the two units on VC while this unit is Legion, 1006): "
                     "+3000 / +1 critical EOT"},
        2: "COPY 003#2"},
    "BT16/016": {1: with_header(look_hand(5, (2, BLUISH_FLAME), "a card with Bluish Flame (part 405)"), event=210, flags="0x10000",
                                cost=[SB(1)]) | {"_close": "APPROX: 'look at five' uses EB02/015#0's look + select (the deck is shuffled after)"}},
    "BT16/017": {1: pg()},
    "BT16/033": {
        0: legion_act([td(5)], ["Liberator of Royalty, Phallon"]),
        1: act_vc_power(CB(2, **PART(LIBERATOR)), 5000, crit=True,
                        conds=[(C_THIS_LEGION, {}), (7, {"zone": "0x10006", "count": 4, "count_compare": 1})],
                        what="[CB2 of Liberator cards], condition 1006 and four or more other units (kind 7 on 0x10006)"),
        2: middle_column_attack()},
    "BT16/034": {
        0: legion_act([cid(36)], ["Shower Liberator, Trahern"]),
        1: merge({"from": ACT_POWER, "steps": {"0": "EB03/014#1:0", "1": "EB03/014#1:1", "2": "EB03/014#1:2"},
                  "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": COUNT,
                              "steps[1].effects[1]": CHOSEN_POWER},
                  "set": {"steps": 3, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
                          **at("steps[0].costs[1]", **NAMES2(cid(34), cid(36))), **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                          "steps[0].effects[0].target_number": 4,
                          **at("steps[1].selects[0]", filters=0, filter=0, filter_value=0, number="0x20002"),
                          **at("steps[1].effects[1]", target="0x1f0000", amount=5000, duration=1)},
                  "_note": "BT02/057#0's ACT frame on VC with EB03/014#1's steps: [CB2 & discard a card named Coil or Trahern (the "
                           "VC units while Legion)], condition 1006, look at four, up to two called to separate open RCs, +5000 "
                           "EOT, the rest to the bottom"})},
    "BT16/035": {0: with_header(look_call(3, what="card"), event=14, circle=2, flags="0x10000",
                                cost=[CB(1), SOUL_THIS])},
    "BT16/036": {0: with_header({"from": PLACED_OTHER, "clear": ["steps[0].costs[0]"],
                                 "set": {**at("steps[0].selects[0]", zone="0x10006", filters=0, filter=0, filter_value=0,
                                              number="0x20001", chooser=256), "steps[0].effects[0].amount": 3000},
                                 "_note": "BT04/013#0 (placed: another of your units +N EOT) on event 210 (from your deck), condition "
                                          "1013, up to two of your other units +3000, no cost"},
                                event=210, conds=[(C_VG_LEGION, {})])},
    "BT16/037": {0: with_header(look_call(3, filt=(2, LIBERATOR), what="Liberator (part 193)"), event=EV_VG_LEGION, circle=2)},
    "BT16/038": {1: {"from": "BT03/041#0", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOT},
                  "set": {"circle_count": 1, "circle": 2, "flags": 0, **at("triggers[0]", event=256, filters=0, filter=0, filter_value=0),
                          **at("steps[0].conditions[0]", **cond(C_VG_LEGION)), "steps[0].effects[0].amount": 3000},
                  "_note": "BT03/041#0 (your unit placed on RC) on RC, event 256 (your other unit placed on RC from your deck), "
                           "condition 1093: +3000 EOT"}},
    "BT16/039": {1: merge({"from": ACT_SOUL_FRAME, "steps": {"1": "EB03/014#1:0", "2": "EB03/014#1:1"},
                           "entries": {"steps[3].effects[0]": SHUFFLE, "steps[0].conditions[0]": COUNT},
                           "clear": ["steps[1].costs[0]", "steps[1].conditions[0]"],
                           "set": {"steps": 4, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                                   "steps[1].effects[0].target_number": 3,
                                   **at("steps[2].selects[0]", filter=2, filter_value=LIBERATOR, number="0x10002"),
                                   "steps[3].effects[0].target": 1},
                           "_note": "BT02/048#0 (ACT RC [put this unit into your soul]) with EB03/014#1's look / call steps: condition "
                                    "1013, look at three, up to one Liberator to an open RC, shuffle (DingDongDB's '{AUTO}RC' is the "
                                    "card's [ACT](RC))"})},
    "BT16/071": {0: act_vc_power(CB(1), 10000, conds=[(1064, {"zone": "0x30001", "count": 5, "count_compare": 1})],
                                 what="[CB1], five or more different names among your rear-guards (condition 1064, diffnames.c)")},
    "BT16/072": {0: {"from": CB_ATTACK, "entries": {"steps[0].costs[1]": SB_COST},
                     "set": {"flags": "0x10000", "steps[0].costs[1].cost": SB1, "steps[0].effects[0].amount": 5000},
                     "_note": "EB02/008#0 ([CB1] attacks, +3000 EOB) with SB1 added, +5000"}},
    "BT16/073": {0: sb_attack_vg()},
    "BT16/074": {0: attack_vg_count("0x10006", LIBERATOR, 4, what="four or more other units with Liberator (0x10006, part 193)")},
    "BT16/075": {0: hit_vg_legion_draw()},
    "BT16/076": {0: on_event_power(EV_VG_LEGION, 10000, what="your vanguard performed Legion")},
    "BT16/077": {0: with_header(look_call(3, what="card"), event=30, circle=2, flags="0x10000", cost=[CB(1), SOUL_THIS])},
    "BT16/078": {0: placed_self_power(210, 5000)},
    "BT16/080": {0: attack_vg_count("0x10006", LIBERATOR, 4, what="four or more other units with Liberator (0x10006, part 193)")},
    "BT16/081": {0: sb_attack_vg()},
    "BT16/082": {0: {"from": "BT03/041#0", "entries": {"steps[0].costs[0]": DISCARD, "steps[0].effects[0]": DRAW},
                     "set": {"circle_count": 1, "circle": 2, "flags": "0x10001", **at("triggers[0]", event=256, **PART(LIBERATOR)),
                             "steps[0].effects[0].amount": 1},
                     "_note": "BT03/041#0 (your unit placed on RC + trigger filter) on RC, event 256 (your other unit placed on RC from "
                              "your deck) with Liberator (part 193), [discard] (may pay): draw; once per turn (flag 1)"}},
    "BT16/083": {1: on_event_power(EV_VG_LEGION, 5000, what="your vanguard performed Legion")},
    "BT16/085": {0: {"from": "EB03/028#0", "entries": {"steps[0].costs[0]": THIS_BOTTOM, "steps[1].effects[1]": SHUFFLE},
                     "clear": ["steps[0].conditions[0]"],
                     "set": {"steps[0].effects[0].target_number": 3,
                             **at("steps[1].selects[0]", filters=1, filter=3, filter_value=cid(85)), "steps[1].effects[1].target": 1},
                     "_note": "EB03/028#0 (placed on RC from your deck, event 210, look at the top N, call one, may pay) with [put this "
                              "unit on the bottom of your deck], look at three, up to one card NOT named Ketchgal Liberator (filter 3) "
                              "called, shuffle"}},
    "TD16/001": {0: legion_act([td(6)], ["Oath Liberator, Aglovale"]),
                 1: with_header(look_call(4, filt=(2, LIBERATOR), what="Liberator (part 193)"), event=483, circle=1)},
    "TD16/003": {0: legion_act([td(4)], ["Unbending Liberator, Keredic"]), 1: vc_legion_attack(5000), 2: rc_attack_vg()},
    "TD16/006": {0: with_header(look_call(3, filt=(2, LIBERATOR), what="Liberator (part 193)"), event=2, flags="0x10000",
                                cost=[CB(1)], conds=[(VG_PART, {"filter_value": LIBERATOR})])},
    "TD16/007": {0: {"from": INTERCEPT_SHIELD, "clear": ["steps[0].conditions[0]"],
                     "_note": "BT02/056#0 (intercepts: shield +5000 EOB) without the vanguard condition"}},
    "TD16/008": {0: rc_attack_vg_legion()},
    "TD16/009": {0: {"from": DISCARD_DRAW, "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 2,
                             **at("steps[0].conditions[0]", **cond(7, zone="0x10006", count=4, count_compare=1, **PART(LIBERATOR)))},
                     "_note": "BT08/087#0 ([discard] ..., may pay: draw) on event 2 (placed on RC), four or more other units with "
                              "Liberator (kind 7 on 0x10006, part 193)"}},
    "TD16/012": {0: boost_vg_legion(4000)},
    "TD16/013": {1: {"from": BOOST_VG,
                     "set": {**at("triggers[0]", event=7, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", **cond(7, zone="0x10006", count=4, count_compare=1, **PART(LIBERATOR))),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT05/056#0 (boost, the boosted unit +N EOB) on event 7 (boosts), four or more other units with "
                              "Liberator (kind 7 on 0x10006), +3000"}},

    # ---- Link Joker ----
    "BT16/008": {
        0: legion_act([cid(46)], ["Juxtapose Deletor, Gaele"]),
        1: merge({"from": "PR/0079#0", "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD},
                  "clear": ["steps[0].conditions[0]"],
                  "set": {**MAY, "steps": 2, "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=483),
                          "steps[0].costs[0].cost": CB2},
                  "_note": "event 483 (this unit performed Legion) with [CB2 & discard] (may pay): " + DELETE_NOTE,
                  "_close": DELETE_CLOSE}, delete_steps(0))},
    "BT16/009": {
        0: merge({"from": ACT_POWER, "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SOUL_OWN_COST,
                                                 "steps[1].effects[1]": POWER_EOT},
                  "set": {"steps": 2, "circle_count": 1, "circle": 1,
                          **at("steps[0].costs[0]", cost=CB3, **PART(DELETOR)), **at("steps[0].costs[1]", filters=0, filter=0, filter_value=0),
                          **at("steps[1].effects[1]", target="0x210000", amount=10000, duration=1)},
                  "_note": "BT02/057#0's ACT frame on VC with [CB3 of Deletor cards (part 406) & put one of your rear-guards into your "
                           "soul]: " + DELETE_NOTE + "; this unit +10000 EOT",
                  "_close": DELETE_CLOSE}, delete_steps(0)),
        1: {"from": "EB01/002#1", "set": {**at("steps[0].conditions[0]", **cond(C_OPP_DELETED))},
            "_note": "EB01/002#1 (beginning of your opponent's ride phase: they may discard, if not, they cannot normal ride, "
                     "action 292) with condition 1065 (your opponent has a deleted vanguard) instead of their grade 3 vanguard"}},
    "BT16/022": {1: pg()},
    "BT16/046": {0: lock_opp_front(2)},
    "BT16/048": {0: lock_opp_front(30, circle=2)},
    "BT16/049": {0: {"from": PLACED_OTHER, "entries": {"steps[0].costs[0]": SB_COST, "steps[0].effects[0]": DRAW},
                     "clear": ["steps[0].selects[0]"],
                     "set": {"flags": "0x10000", "steps[0].costs[0].cost": SB2, "steps[0].effects[0].amount": 1},
                     "_note": "BT04/013#0 (placed on RC, [cost], may pay) with [SB2]: draw"}},
    "BT16/050": {1: {"from": PLACED_FACE_UP, "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[1]": DRAW},
                     "clear": ["steps[0].conditions[0]"],
                     "set": {"flags": "0x10000", "circle_count": 1, "circle": 2, "triggers[0].event": EV_OPP_DELETED,
                             "steps[0].effects[1].amount": 1},
                     "_note": "BT01/059#0 (a damage card face up) on RC, event 909 (your opponent's vanguard is deleted, engine "
                              "delete.c) with [put this unit into your soul] (may pay): face up + draw"}},
    "BT16/113": {0: {"from": DRIVE_STAND, "entries": {"steps[0].effects[0]": GRANT_SELF, "steps[0].effects[1]": GRANT_SELF},
                     "clear": ["steps[0].selects[0]"],
                     "set": {**at("triggers[0]", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 2,
                             "steps[0].effects_count": 2,
                             **at("steps[0].effects[1]", target="0x210000", action=904, amount=SQUIRM_SLOT, duration=0)},
                     "_note": "BT01/008#1 (VC: drive check reveals a grade 3) without the clan filter: grants hidden row #2 to this unit "
                              "(until end of turn, the longest the game allows after the close step) and marks battle slot "
                              f"{SQUIRM_SLOT} (action 904, oncebattle.c); the hidden row needs condition 1070 (engine 10.6.138: that slot "
                              "was marked in the CURRENT battle), so it only works in the battle of the drive check",
                     "_close": "exact: 'until end of that battle' = granted for the turn, but usable only in this battle (slot 2 / 1070)"}},
    "BT16/114": {0: {"from": PLACED_OTHER, "clear": ["steps[0].costs[0]"],
                     "set": {"circle_count": 1, "circle": 2, "triggers[0].event": 14,
                             **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 3000},
                     "_note": "BT04/013#0 (another of your units +N EOT) on RC, event 14 (this unit's attack hits a vanguard), +3000"}},
    "BT16/116": {0: lock_opp_front(14, circle=2)},
    "BT16/117": {0: {"from": "BT08/046#0",
                     "set": {"circle_count": 1, "circle": 1, "triggers[0].event": 12,
                             **at("steps[0].conditions[0]", count=12000, count_compare=1), "steps[0].effects[0].amount": 10000},
                     "_note": "BT08/046#0 (attacks, the battle opponent's power (kind 10 on 0x10093) compare) on VC, event 12, 12000 or "
                              "greater, +10000 EOB"},
                 1: rc_attack_vg()},
    "BT16/119": {0: {"from": PLACED_FACE_UP, "clear": ["steps[0].conditions[0]"],
                     "set": {"circle_count": 2, "circle": "0x20001", "triggers[0].event": 14},
                     "_note": "BT01/059#0 (a damage card face up) on VC/RC, event 14 (this unit's attack hits a vanguard)"}},
    "BT16/120": {0: on_event_power(EV_OPP_DELETED, 2000, what="your opponent's vanguard is deleted")},
    "BT16/121": {0: {"from": PLACED_OTHER, "clear": ["steps[0].costs[0]"],
                     "set": {**at("steps[0].selects[0]", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 2000},
                     "_note": "BT04/013#0 (placed on RC: another of your units +N EOT), no cost, +2000"}},
    "BT16/124": {0: {"from": "PR/0007#0", "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {"triggers[0].filter_value": cid(9), **at("steps[0].conditions[0]", **cond(C_OPP_DELETED)),
                             "steps[0].effects[0].amount": 5000},
                     "_note": "PR/0007#0 (boosts a named unit, the boosted unit +N EOB) for Daunting Deletor, Oksizz, condition 1065, "
                              "+5000"}},
    "BT16/125": {0: {"from": "BT01/043#0", "entries": {"steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                                                       "steps[0].effects[0]": CHOSEN_POWER},
                     "clear": ["steps[0].costs[1]"],
                     "set": {"circle_count": 1, "circle": 2, **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0),
                             **at("steps[0].effects[0]", target="0x1b0000", amount=2000, duration=1)},
                     "_note": "BT01/043#0 (ACT [REST this unit & ...]) on RC with [REST this unit] only: another of your units "
                              "(BT04/013#0's select) +2000 EOT"}},
    "BT16/126": {1: merge({"from": ACT_SOUL_FRAME, "steps": {"1": "EB02/015#0:0", "2": "EB02/015#0:1", "3": "EB02/015#0:2"},
                           "entries": {"steps[0].costs[1]": CB_COST},
                           "set": {"steps": 4, "steps[0].costs[1].cost": CB1, "steps[1].effects[0].target_number": 5,
                                   **at("steps[2].selects[0]", filters=0, filter=0, filter_value=0, filter2=0, filter2_value=0,
                                        grade=3, grade_compare=1, zone="0x1a0009")},   # zone low 9 as look_hand (2026-11-09)
                           "_note": "BT02/048#0 (ACT RC [put this unit into your soul]) with CB1 and EB02/015#0's steps: look at five, "
                                    "up to one grade 3 or greater revealed into the hand, shuffle"})},

    # ---- Narukami ----
    "BT16/005": {
        0: legion_act([cid(19)], ["Brawler, Big Bang Slash Dragon"]),
        1: with_header({"from": "BT09/008#0", "clear": ["steps[0].effects[2]"],
                        "set": {**NO_LB, "steps[0].effects[0].amount": 5000,
                                **at("steps[0].effects[1]", action=18, amount=3, duration=1)},
                        "_note": "BT09/008#0 (ACT VC: +5000 / battles all front row units, action 18 amount 3) without LB, [CB2 of "
                                 "Brawler cards (part 204)], condition 1006, no critical"},
                       cost=[CB(2, **PART(BRAWLER))], conds=[(C_THIS_LEGION, {})]),
        2: merge({"set": {"circle_count": 1, "circle": 1}}, sb_attack_vg())},
    "BT16/006": {
        0: legion_act([cid(20)], ["Brawler, Big Bang Slash Buster"]),
        1: with_header({"from": "BT09/008#0", "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[2]": "BT09/008#0:steps[0].effects[1]"},
                        "set": {**NO_LB, "steps[0].effects[0].amount": 5000,
                                **at("steps[0].selects[0]", zone="0x3000e", number="0x30001", chooser=0),
                                **at("steps[0].effects[1]", target="0x210000", action=909, amount=3, duration=0),
                                **at("steps[0].effects[2]", target="0x1b0000", action=501, amount=0, duration=1)},
                        "_note": "BT09/008#0 (ACT VC: +5000 until end of turn) without LB, [CB1 & put a card with Big Bang Knuckle (part 205) "
                                 "from your hand into your soul (cost 0x10004 on the hand)], condition 1006: choose three of your opponent's "
                                 "rear-guards (select 0x3000e, mode 1 count 3), action 909 slot 3 notes this unit (engine 10.6.138), action 501 "
                                 "= status 513 on the chosen units until end of turn: this unit's attacks also battle them (dzbt11_e3.c's "
                                 "attack-list hook, now also for the unit noted in slot 3), so the attack's own target is the fourth unit",
                        "_close": "exact in count (up to four units battled: the attack's target + three chosen rear-guards); the player "
                                  "chooses the rear-guards when the ACT resolves, not at the attack, and the vanguard cannot be one of the "
                                  "three (the attack target is the vanguard, usually)"},
                       cost=[CB(1), (SOUL_OWN_COST, {"zone": "0x40001", **PART(BIG_BANG_KNUCKLE)})], conds=[(C_THIS_LEGION, {})])},
    "BT16/007": {
        0: legion_act([cid(42)], ["Brawler, Wildfist Dragon"]),
        1: {"from": DRIVE_STAND,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOB,
                        "steps[0].effects[1]": CRIT_EOB},
            "clear": ["steps[0].selects[0]"],
            "set": {**MAY, **NAMES2_TRIGGERS(269, cid(7), cid(42), grade=0), "steps[0].costs[0].cost": CB1,
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)), "steps[0].effects[0].amount": 10000,
                    **at("steps[0].effects[1]", target="0x210000", duration=2)},
            "_note": "BT01/008#1 (VC: drive check reveals + filters) on plain event 269 with [CB1] (may pay), a card named Wild Rush or Wildfist (the VC "
                     "units while Legion, 1006): +10000 / +1 critical until end of that battle"},
        2: {"from": VC_RETIRE, "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, "steps[0].selects[0]": OPP_CHOOSES_RG},
            "set": {"flags": "0x10000", "triggers[0].event": 14, **at("steps[0].costs[0]", filters=0, filter=0, filter_value=0)},
            "_note": "BT01/033#1 (VC: attack hits: retire a chosen rear-guard) on event 14 (hits a vanguard) with [retire one of "
                     "your rear-guards] (may pay), the opponent choosing one of their rear-guards (BT03/002#1's select)"}},
    "BT16/018": {0: legion_act([cid(40)], ["Brawler, Skyhowl Dragon"]),
                 1: {"from": VC_RETIRE, "entries": {"steps[0].selects[0]": OPP_FRONT_RG},
                     "set": {"triggers[0].event": 483},
                     "_note": "BT01/033#1 (VC: retire a chosen rear-guard) on event 483 (this unit performed Legion): one of your "
                              "opponent's front row rear-guards (0x3000f)"}},
    "BT16/019": {0: {"from": RC_EVENT_POWER, "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {"steps[0].conditions[0].filter_value": BRAWLER, "steps[0].effects[0].amount": 3000},
                     "_note": "D-LBT01/053#0 (RC: your vanguard's attack hits, +N EOT) with a vanguard with Brawler (part 204), +3000"}},
    "BT16/020": {1: {"from": RC_EVENT_POWER, "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {"steps[0].conditions[0].filter_value": BIG_BANG_KNUCKLE, "steps[0].effects[0].amount": 3000},
                     "_note": "D-LBT01/053#0 with a vanguard with Big Bang Knuckle (part 205), +3000"}},
    "BT16/021": {1: quintet_any()},
    "BT16/040": {0: {"from": "BT01/002#0", "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": OPP_FRONT_RG},
                     "set": {"flags": "0x10000", "triggers[0].event": 2, "steps[0].costs[0].cost": CB1,
                             "steps[0].conditions[0].filter_value": BRAWLER},
                     "_note": "BT01/002#0 (placed, [CB], retire an opponent's rear-guard) on event 2 with [CB1] (may pay), a vanguard "
                              "with Brawler (part 204), one of their front row rear-guards (0x3000f)"}},
    "BT16/041": {0: {"from": VC_RETIRE, "entries": {"steps[0].selects[0]": OPP_FRONT_RG},
                     "set": {"circle": 2, "triggers[0].event": EV_VG_LEGION, "steps[0].selects[0].chooser": 256},
                     "_note": "BT01/033#1 on RC, event 908 (your vanguard performed Legion): up to one of your opponent's front row "
                              "rear-guards retired"}},
    "BT16/043": {0: {"from": DISCARD_DRAW, "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {"circle_count": 0, "circle": 0, "triggers[0].event": 2,
                             **at("steps[0].conditions[0]", **cond(7, zone="0x3000f", count=1, count_compare=2))},
                     "_note": "BT08/087#0 ([discard], may pay: draw) on event 2, one or less rear-guards in your opponent's front row "
                              "(kind 7 on 0x3000f <= 1)"}},
    "BT16/044": {0: {"from": "DZ-BT06/002#1", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOT},
                     "clear": ["steps[0].selects[0]"],
                     "set": {"flags": 0, "circle": 2, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "DZ-BT06/002#1 (event 71: your opponent's rear-guard retired during your turn) on RC, condition 1093: "
                              "+3000 EOT",
                     "_close": "APPROX: 'put into the drop zone' is the game's 'retired' event (71)"}},
    "BT16/045": {1: {"from": "BT08/039#1", "entries": {"steps[0].effects[0]": GRANT},
                     "clear": ["steps[0].effects[1]"],
                     "set": {**at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, chooser=0),
                             "steps[0].effects[0].amount": 2},
                     "_note": "BT08/039#1 (ACT RC [soul]: a unit gets a row until end of turn) choosing your vanguard, hidden row #2"}},
    "BT16/088": {0: legion_act([cid(89)], ["Jaillock Brawler, Kotenka"]), 1: vc_legion_attack(5000), 2: rc_attack_vg()},
    "BT16/087": {0: sb_attack_vg()},
    "BT16/090": {0: attack_vg_count("0x3000f", None, 0, what="no rear-guards in your opponent's front row (kind 7 on 0x3000f <= 0)")},
    "BT16/091": {0: {"from": CANNOT_INTERCEPT,
                     "set": {**at("triggers[0]", join=1, event=2), **at("triggers[1]", join=0, event=0),
                             **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             **at("steps[0].selects[0]", number="0x20001", chooser=256)},
                     "_note": "BT06/007#0 (an opponent's rear-guard cannot intercept EOT) on event 2, condition 1093, up to two"}},
    "BT16/092": {0: hit_vg_legion_draw()},
    "BT16/093": {0: {"from": INTERCEPT_SHIELD, "clear": ["steps[0].conditions[0]"],
                     "_note": "BT02/056#0 (intercepts: shield +5000 EOB) without the vanguard condition"}},
    "BT16/094": {0: rc_attack_vg_legion()},
    "BT16/096": {0: attack_vg_count("0x3000f", None, 0, what="no rear-guards in your opponent's front row")},
    "BT16/098": {0: rc_attack_vg()},
    "BT16/100": {0: {"from": "PR/0007#0", "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {"triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
                             **at("steps[0].conditions[0]", **cond(7, zone="0x1000a", count=1, count_compare=1, filters=1, filter=1,
                                                                   filter_value=cid(5)))},
                     "_note": "PR/0007#0 (this unit boosts, the boosted unit +4000 EOB) + a card named Brawler, Big Bang Knuckle Dragon in this unit's "
                              "column (the BT16/031 shape: kind 7 zone 0x1000a). Q776 (2026-11-12): the Legion mate counts, which the old "
                              "'boosts X' trigger filter missed (it only looked at the boosted card)"}},
    "BT16/101": {0: boost_vg_legion(4000)},
    "BT16/102": {0: {"from": PLACED_OTHER, "entries": {"steps[0].costs[0]": SB_COST},
                     "set": {"flags": "0x10000", "steps[0].costs[0].cost": SB1,
                             **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 5000},
                     "_note": "BT04/013#0 ([cost] placed on RC: another of your units +N EOT) with [SB1], +5000"}},
    "BT16/104": {1: {"from": BOOST_VG,
                     "set": {**at("triggers[0]", event=7, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", **cond(7, zone="0x3000f", count=0, count_compare=2)),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT05/056#0 (boost, boosted +N EOB) on event 7, no rear-guards in your opponent's front row, +3000"}},
    "BT16/105": {1: on_event_power(EV_VG_LEGION, 5000, what="your vanguard performed Legion")},
    "BT16/112": {0: {"from": "DZ-BT06/002#1", "entries": {"steps[0].costs[0]": "BT01/016#1:steps[0].costs[1]",
                                                         "steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": RETIRE},
                     "set": {"flags": "0x10000", "circle": 2, "triggers[0].event": EV_FRONT_RETIRED,
                             **at("steps[0].selects[0]", filters=1, filter=902, filter_value=0)},
                     "_note": "DZ-BT06/002#1 (event 71: your opponent's rear-guard retired during your turn) + marker 0x111 (engine "
                              "10.6.138: your turn, the opponent's card left a FRONT-row RC, the circle is noted) on RC with [retire this "
                              "unit] (BT01/016#1's cost, may pay): one of your opponent's rear-guards in the same column as that RC "
                              "(select filter 902) retired",
                     "_close": "exact: marker 0x111 = front row + your turn, filter 902 = the noted RC's column (approxfix.c)"}},

    # ---- Royal Paladin ----
    "BT16/001": {
        0: legion_act([BLASTER_BLADE, BLASTER_BLADE_SEEKER], ["Blaster Blade", "Blaster Blade Seeker"]),
        1: merge({"from": "D-BT13/081#2",
                  "set": {"circle": 1, **at("steps[0].effects[0]", amount2=1000, replace=2, replace_value=SEEKER)},
                  "_note": "D-BT13/081#2 (CONT during your turn: +N for each of your rear-guards, action 56 = per_x zone 3 + the "
                           "effect's (replace, replace_value) filter pair) on VC with condition 1006: +1000 for each rear-guard with "
                           "Seeker (part 404); the critical is hidden row #3",
                  "_close": "APPROX: counts your rear-guards (56's per_x zone 3), not 'other units' (the Legion mate on VC is "
                            "not counted)"}, this_legion()),
        2: {"from": ACT_POWER, "steps": {"0": "BT04/002#0:0"}, "clear": ["steps[0].conditions[0]"],
            "set": {"circle_count": 1, "circle": 1, **at("steps[0].costs[0]", **PART(SEEKER)),
                    **at("steps[0].selects[0]", filter=2, filter_value=SEEKER, grade=0, grade_compare=0, place=0)},
            "_note": "BT02/057#0's ACT frame on VC with BT04/002#0's step: [CB2 of Seeker cards (part 404)], up to one card with "
                     "Seeker called, shuffle"}},
    "BT16/002": {
        0: legion_act([BLASTER_BLADE_SEEKER], ["Blaster Blade Seeker"]),
        1: {"from": "DZ-BT03/005#1",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SB_COST, "steps[0].costs[2]": DISCARD,
                        "steps[0].conditions[0]": COUNT, "steps[2].selects[0]": SOUL_SELECT, "steps[2].effects[0]": POWER_EOT,
                        "steps[2].effects[1]": CALL, "steps[2].conditions[0]": COUNT},
            "clear": ["steps[0].effects[1]", "steps[0].effects[2]"],
            "set": {**MAY, "steps[0].costs[0].cost": CB2, "steps[0].costs[1].cost": "0x30002", "steps[0].costs[2].cost": "0x20003",
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[2].conditions[0]", **cond(148)),      # 2026-11-09 user: "if you rode a card" (DZ-BT03/005#1's own
                                                                      # step 2 gate) - without it the soul Legion ran with no ride
                    **at("steps[0].selects[0]", zone="0x50001", filter_value=cid(2)),
                    **at("steps[2].selects[0]", zone="0x80001", filters=1, filter=1, filter_value=BLASTER_BLADE_SEEKER,
                         number="0x10001", chooser=0),
                    **at("steps[2].effects[0]", target="0x3b0000", action=442, amount=0, duration=0),
                    **at("steps[2].effects[1]", target="0x1b0000", action=441)},
            "_note": "DZ-BT03/005#1 (VC: end of the battle this attacked a vanguard, event 123: search a named card, ride it as "
                     "STAND, shuffle) with [CB2 & SB3 & discard two] (may pay), condition 1006, Seeker, Thing Saver Dragon from the "
                     "deck; step 2: a card named Blaster Blade Seeker from the soul, 442 on the unit this ability rode (0x3B), 441 = "
                     "Legion with it",
            "_close": "2026-11-09 in game: the ride works; the soul Legion ran only when NO ride happened (the mate is still on its "
                      "way to the soul when step 2 selects?) -> step 2 gated by 148, engine 10.6.111 logs a 441 with no target"},
        2: None},
    "BT16/011": {
        0: legion_act([cid(29)], ["Brave Stride Seeker, Cherin"]),
        1: merge({"from": ACT_POWER, "steps": {"0": "BT04/002#0:0", "1": "BT01/059#0:0"},
                  "entries": {"steps[1].conditions[0]": MORE_RG},
                  "set": {**ONCE, "steps": 2, "circle_count": 1, "circle": 1,
                          **at("steps[0].costs[0]", **PART(SEEKER)), **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                          **at("steps[0].selects[0]", filter=2, filter_value=SEEKER, grade=0, grade_compare=0, place=0),
                          "steps[1].conditions[0].zone": "0x10001"},
                  "_note": "BT02/057#0's ACT frame on VC with BT04/002#0's step ([CB2 of Seeker cards], condition 1006, up to one "
                           "Seeker called, shuffle) and BT01/059#0's step (more units than your opponent: kind 43 on 0x10001, a "
                           "damage card face up); once per turn"}),
        2: middle_column_attack()},
    "BT16/012": {
        # 2026-11-09 vgsim describe: was still the placeholder (no effects = Legion did nothing); mate TD14/006 (id 17446)
        0: legion_act([17446], ["Full Bloom Seeker, Cerdic"]),
        1: act_vc_power(CB(2, **PART(SEEKER)), 5000, crit=True,
                        conds=[(C_THIS_LEGION, {}), (7, {"zone": "0x10006", "count": 4, "count_compare": 1, **PART(SEEKER)})],
                        what="[CB2 of Seeker cards], condition 1006, four or more other units with Seeker")},
    "BT16/013": {0: {"from": "D-BT02/114#0", "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {"flags": "0x10000", "triggers[0].event": 12, "steps[0].costs[0].cost": CB1,
                             **at("steps[0].conditions[0]", filter=1, filter_value=BLASTER_BLADE_SEEKER),
                             **at("steps[0].effects[0]", action=107, amount2=1000, replace=2, replace_value=SEEKER)},
                     # 2026-11-11 user: capped at +4000 with a full board (action 55 = rear-guards only); 107 = per_x zone 1
                     # 'other' = your other units, VC + the Legion mate (zone 1 query sees the attached mate, as the front trigger)
                     "_note": "D-BT02/114#0 (RC [cost] attacks: +N EOB, action 107 = per other unit, D-BT05/050#0) on event 12 with "
                              "[CB1], your vanguard named Blaster Blade Seeker, +1000 per other unit with Seeker (the effect's "
                              "(replace, replace_value) pair, per_x_amount)"}},
    "BT16/014": {1: pg()},
    "BT16/015": {1: quintet_any()},
    "BT16/027": {0: with_header(look_hand(5, (0, 0), "a grade 3 or greater card", grade=(3, 1)), event=14, circle="0x20001",
                                circle_count=2, flags="0x10000", cost=[CB(1)])},
    "BT16/028": {0: deck_call_on(EV_VG_LEGION, [CB(1)], PART(SEEKER), "[CB1] (may pay), up to one Seeker (part 404) called")},
    "BT16/029": {0: with_header({"from": PLACED_OTHER, "entries": {"steps[0].effects[1]": POWER_EOT},
                                 "set": {"flags": "0x10000", **at("steps[0].selects[0]", zone="0x10006", filters=0, filter=0,
                                                                  filter_value=0),
                                         "steps[0].effects[0].amount": 4000, "steps[0].effects[1].amount": 4000},
                                 "_note": "BT04/013#0 ([cost] placed on RC: another of your units +N EOT) with [CB1] (may pay), "
                                          "condition 1093: that unit and this unit +4000"},
                                cost=[CB(1)], conds=[(C_VG_LEGION, {})])},
    "BT16/030": {0: placed_self_power(2, 4000)},
    "BT16/031": {0: {"from": PLACED_FACE_UP, "entries": {"steps[0].costs[0]": "BT09/047#0:steps[0].costs[1]",
                                                         "steps[0].conditions[0]": COUNT, "steps[0].effects[1]": DRAW},
                     "set": {"flags": "0x10000", "circle_count": 1, "circle": 2, "triggers[0].event": 30,
                             **at("steps[0].costs[0]", zone="0x40001"),
                             **at("steps[0].conditions[0]", **cond(7, zone="0x1000a", count=1, count_compare=1, filters=1, filter=1,
                                                                   filter_value=BLASTER_BLADE_SEEKER)),
                             "steps[0].effects[1].amount": 1},
                     "_note": "BT01/059#0 (a damage card face up) on RC, event 30, [put a card from your hand on the bottom of your deck "
                              "(cost 0xB on the hand)] (may pay), a unit named Blaster Blade Seeker in this unit's column (kind 7 on "
                              "0x1000a): draw + face up"}},
    "BT16/032": {1: deck_call_on(EV_VG_LEGION, [SOUL_THIS], {"filters": 1, "filter": 1, "filter_value": BLASTER_BLADE_SEEKER},
                                 "[put this unit into your soul] (may pay), up to one Blaster Blade Seeker called")},
    "BT16/057": {0: sb_attack_vg()},
    "BT16/058": {0: attack_vg_count("0x10006", SEEKER, 4, what="four or more other units with Seeker (0x10006, part 404)")},
    "BT16/059": {0: hit_vg_legion_draw()},
    "BT16/060": {0: attack_vg_count("0x10007", SEEKER, 3, what="three or more front row units with Seeker (0x10007)")},
    "BT16/062": {0: attack_vg_count("0x10006", SEEKER, 4, what="four or more other units with Seeker (0x10006, part 404)")},
    "BT16/063": {0: {"from": "D-BT05/050#0", "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {"flags": "0x10000", "steps[0].costs[0].cost": SB2,
                             **at("steps[0].conditions[0]", filter=1, filter_value=BLASTER_BLADE_SEEKER),
                             **at("steps[0].effects[0]", amount2=1000, replace=2, replace_value=SEEKER)},
                     "_note": "D-BT05/050#0 ([SB1] placed on RC: +N EOT per other unit, action 107) with [SB2] (may pay), your vanguard "
                              "named Blaster Blade Seeker, +1000 per other unit with Seeker (the effect's (replace, replace_value) pair, per_x_amount)"}},
    "BT16/065": {0: {"from": PLACED_OTHER, "entries": {"steps[0].costs[0]": SB_COST},
                     "set": {"flags": "0x10000", "steps[0].costs[0].cost": SB1,
                             **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 5000},
                     "_note": "BT04/013#0 ([cost] placed on RC: another of your units +N EOT) with [SB1], +5000"}},
    "BT16/066": {1: {"from": BOOST_VG,
                     "set": {**at("triggers[0]", event=7, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", **cond(7, zone="0x10007", count=3, count_compare=1, **PART(SEEKER))),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT05/056#0 (boost) on event 7, three or more front row units with Seeker (kind 7 on 0x10007), +3000"}},
    "BT16/067": {1: on_event_power(EV_VG_LEGION, 5000, what="your vanguard performed Legion")},
    "BT16/070": {0: deck_call_on(30, [("BT01/016#1:steps[0].costs[1]", {})], None, "[retire this unit] (may pay), up to one grade 1 "
                                 "or less card called as REST (action 29)", grade=(1, 2),
                                 extra=at("steps[0].effects[0]", action=29))},

    # ---- Spike Brothers ----
    "BT16/023": {
        0: legion_act([cid(51)], ["Silver Blaze"]),
        1: deck_call_on(12, [CB(3), (SOUL_OWN_COST, {"zone": "0x40001", **NAMES2(cid(23), cid(51))})], None,
                        "[CB3 & put a card named Emerald Blaze or Silver Blaze (the VC units while Legion) from your hand into your "
                        "soul] (may pay), condition 1006, up to two cards called to separate open RCs", circle=1, number="0x20002",
                        place=1, conds=[(C_THIS_LEGION, {})]),
        2: act_vc_power(SB(2), 2000, what="[SB2]")},
    "BT16/024": {
        0: legion_act([cid(52)], ["Frozen Ogle"]),
        1: {"from": ATTACK_VG, "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[1]": SCHEDULE_BATTLE},
            "set": {**at("triggers[0]", event=176, scope=0), **at("steps[0].conditions[0]", **cond(C_LEGION_TURN)),
                    **at("steps[0].effects[0]", target="0x200000", amount=5000),
                    **at("steps[0].effects[1]", target="0x210000", amount=3)},
            "_note": "BT04/018#1 (VC: +N EOB) on event 176 (your rear-guard attacks), condition 1066 (your vanguard performed "
                     "Legion this turn, engine legion.c): the attacking unit (0x20) +5000 EOB and, at the end of that battle, "
                     "hidden row #3 (action 25 on this card, DZ-BT06/098#0's form): the attacking unit (0x20) to the deck bottom",
            "_close": "vgsim 2026-11-07: a scheduled row resolves on its own card, so 'that unit' is target 0x20 (the battle's "
                      "attacker) inside row #3 (0.1.2 put the action 25 on the attacker and sent Bloody Ogle itself to the deck)"},
        2: deck_call_on(12, [CB(2), (SOUL_OWN_COST, {"zone": "0x40001", "filters": 0, "filter": 0, "filter_value": 0})], None,
                        "[CB2 & put a card from your hand into your soul] (may pay), a card called to an open RC", circle=1,
                        number="0x10002", place=1)},
    "BT16/025": {1: quintet_any()},
    "BT16/051": {0: {"from": "DZ-BT02/047#0", "entries": {"steps[0].costs[0]": SB_COST},
                     "set": {"flags": "0x10000", **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             "steps[0].costs[0].cost": SB1, "steps[0].effects[1].amount": 1},
                     "_note": "DZ-BT02/047#0 (RC: attacks a vanguard, you may +10000 EOB, at the end of that battle hidden row N, "
                              "action 25) with [SB1] (may pay) and condition 1093; hidden row #1: this unit to the deck, shuffle"}},
    "BT16/052": {0: deck_call_on(123, [CB(1), SOUL_THIS], None, "[CB1 & put this unit into your soul] (may pay), condition 1066 (your "
                                 "vanguard performed Legion this turn), a card called to an open RC", number="0x10002", place=1,
                                 conds=[(C_LEGION_TURN, {})])},
    "BT16/053": {0: {"from": "DZ-BT06/098#0", "entries": {"steps[0].effects[0]": SCHEDULE_BATTLE},
                     "clear": ["steps[0].conditions[0]", "steps[0].effects[1]"],
                     "set": {"flags": 0, **at("triggers[0]", event=43, filters=1, filter=18, filter_value=1), **at("steps[0].effects[0]", target="0x210000", amount=1, duration=2)},
                     "_note": "event 43 (this unit boosts a rear-guard): hidden row #1 at the end of that battle (action 25, "
                              "DZ-BT06/098#0's form): [CB1] draw + the boosted unit to the deck bottom",
                     # 2026-11-11 audit: event 43 is fired with list = [the boosted attacker]; subject_this_card 0x1402d7920
                     # runs trigger_filter_apply on that list, so trigger filter 18 (grade >= 1) tests the boosted unit
                     "_close": "exact: grade 1 or greater = trigger filter 18 on the boosted unit (0.1.2 used event 21 and sent "
                               "the boosted VANGUARD to the deck in vgsim)"}},
    "BT16/133": {0: legion_act([cid(134)], ["Dudley Monty"]), 1: vc_legion_attack(5000), 2: rc_attack_vg()},
    "BT16/135": {0: {"from": "EB03/009#0", "entries": {"steps[0].effects[0]": SC, "steps[0].selects[0]": TURN_FACE_UP,
                                                       "steps[0].effects[1]": FACE_UP},
                     "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"],
                     "set": {"flags": 0, "steps[0].effects[0].amount": 1},
                     "_note": "EB03/009#0 (event 110: placed on RC during your battle phase) without cost / condition: SC1, a damage "
                              "card face up"}},
    "BT16/136": {0: rc_attack_vg_legion()},
    "BT16/137": {0: boost_vg_legion(4000)},
    "BT16/138": {1: {"from": "DZ-BT06/098#0", "entries": {"steps[0].conditions[0]": COUNT},
                     "set": {**at("triggers[0]", event=43, filters=1, filter=18, filter_value=1), **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             **at("steps[0].effects[0]", target="0x2b0000", amount=5000),
                             **at("steps[0].effects[1]", target="0x210000", amount=2)},
                     "_note": "DZ-BT06/098#0 (boosts, you may +N EOB, at the end of that battle hidden row N, action 25) on event 43 "
                              "(boosts a rear-guard), condition 1093: the boosted unit (0x2B) +5000 and hidden row #2 (the boosted "
                              "unit, 0x2B, to the deck bottom)",
                     "_close": "exact: grade 1 or greater = trigger filter 18 on the boosted unit (as BT16/053)"}},
}
HAND["BT16/004"][2] = HAND["BT16/003"][2]
HAND["BT16/002"].pop(2)
HAND["BT16/022"] = HAND["BT16/014"] = {1: pg()}

HIDDEN = {
    "BT16/005": [{"from": "BT09/008#3", "_note": "hidden CONT row #3 (granted by #1, action 18 amount 3 = this card's row 3, as "
                  "BT09/008#0 grants its own #3): this unit battles all of your opponent's front row units"}],
    "BT16/056": [{"from": "BT08/007#1",
                  "_note": "hidden row #1 (scheduled by #0, action 25, at the close step of that battle): BT08/007#1 = choose another "
                           "of your Aqua Force rear-guards in this unit's column (0x3000b), exchange with this unit (action 182)"}],
    "BT16/144": [{"from": "TD07/002#0",
                  "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[1]": COUNT, "steps[0].selects[0]": OPP_RG,
                              "steps[0].effects[0]": DRAW, "steps[0].effects[1]": RETIRE},
                  "set": {**MAY, "kind": 0, "triggers[0].event": 12, "steps[0].costs[0].cost": CB1,
                          **at("steps[0].conditions[0]", count=4), **at("steps[0].conditions[1]", **cond(C_THIS_LEGION)),
                          "steps[0].effects[0].amount": 1},
                  "_note": "hidden row #2 (granted by #1): VC [CB1] attacks a vanguard, fourth battle or more, condition 1006 (may "
                           "pay): draw, one of your opponent's rear-guards retired"}],
    "BT16/045": [{"from": "DZ-BT06/002#1",
                  "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT, "steps[0].selects[0]": OPP_RG,
                              "steps[0].effects[0]": RETIRE},
                  "set": {"kind": 0, "flags": "0x10000", "steps[0].costs[0].cost": CB1, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                          "triggers[0].event": EV_FRONT_RETIRED,
                          **at("steps[0].selects[0]", filters=1, filter=902, filter_value=0)},
                  "_note": "hidden row #2 (granted by #1): VC, event 71 + marker 0x111 (your turn, your opponent's rear-guard left a "
                           "front-row RC, engine 10.6.138), [CB1] (may pay), condition 1093: one of your opponent's rear-guards in the "
                           "same column as that RC (select filter 902) retired",
                  "_close": "exact: marker 0x111 + filter 902 (approxfix.c)"}],
    "BT16/003": [{"from": "BT09/002#0", "clear": ["steps[0].costs[0]", "steps[0].effects[1]"],
                  "set": {**NO_LB, "kind": 0, "triggers[0].event": 3,
                          **at("steps[0].effects[0]", target="0x26000e", action=74, amount=1, duration=2)},
                  "_note": "hidden row #3 (granted by #1 until end of turn): VC, when this unit attacks (event 3): your opponent cannot "
                           "call grade 1 or greater from hand to GC until end of that battle (BT09/002#0's action 74)"}],
    "BT16/113": [{"from": "DZ-BT06/098#1",
                  "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, "steps[1].effects[0]": POWER_EOT,
                              "steps[0].conditions[0]": COUNT},
                  "set": {**MAY, "steps": 2, "circle_count": 1, "circle": 1, "triggers[0].event": 11,
                          **at("steps[0].conditions[0]", **cond(1070, count=SQUIRM_SLOT)),
                          **at("steps[0].costs[0]", filters=2, filter=CLAN_AND, filter_value=LINK_JOKER, filter2=2,
                               filter2_value=DELETOR, cost="0x10007", zone="0x30009"),
                          **at("steps[0].costs[0]", grade=3, grade_compare=5) },
                  "_note": "hidden row #2 (granted by #0): VC, end of the battle this unit attacked (event 11), [retire one of your "
                           "grade 3 Deletor rear-guards] (may pay): " + DELETE_NOTE,
                  "_close": DELETE_CLOSE}],
    "BT16/051": [{"from": SCHEDULED_ROW, "entries": {"steps[0].effects[1]": SHUFFLE},
                  "set": {"steps[0].effects[0].action": 39, "steps[0].effects[1].target": 1},
                  "_note": "hidden row #1 (scheduled by #0 at the end of that battle): this unit to the top of the deck (action 39), "
                           "shuffle = 'return this unit to your deck, and shuffle'"}],
    "BT16/024": [{"from": SCHEDULED_ROW, "set": {**at("steps[0].effects[0]", target="0x200000", action=41)},
                  "_note": "hidden row #3 (scheduled by #1 at the end of that battle): the attacking unit (0x20) to the deck bottom"}],
    "BT16/138": [{"from": SCHEDULED_ROW, "set": {**at("steps[0].effects[0]", target="0x2b0000", action=41)},
                  "_note": "hidden row #2 (scheduled by #1 at the end of that battle): the boosted unit (0x2B) to the deck bottom"}],
    "BT16/053": [{"from": SCHEDULED_ROW, "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": DRAW,
                                                     "steps[0].effects[1]": TO_BOTTOM},
                  "set": {"flags": "0x10000", "steps[0].costs[0].cost": CB1, "steps[0].effects[0].amount": 1,
                          "steps[0].effects[1].target": "0x2b0000"},
                  "_note": "hidden row #1 (scheduled by #0 at the end of that battle): [CB1] (may pay): draw, the boosted unit (0x2B) "
                           "to the bottom of your deck (action 41)"}],
    "BT16/001": [{"from": "DZ-BT07/016#0",
                  "entries": {"steps[0].conditions[1]": COUNT},
                  "set": {**at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                          **at("steps[0].conditions[1]", **cond(7, zone="0x30001", count=5, count_compare=1))},
                  "_note": "hidden CONT row #3 (#1's second sentence): during your turn, condition 1006 and five or more rear-guards "
                           "(kind 7 on 0x30001): +1 critical (DZ-BT07/016#0)"}],
}
# The delete rows live in steps 0-1: HIDDEN BT16/113 gets them after its cost step
HIDDEN["BT16/113"][0] = merge(HIDDEN["BT16/113"][0], delete_steps(0))
STATS = {}


# ---- 2026-11-10 (testers): Thing Saver's soul Legion and Alfred Exiv's Legion mate --------------------------------------
# Thing Saver BT16/002 #1: the Legion step ran as part of the OLD vanguard's ability, and action 441 attaches the mate to the
# ability's own unit, which by then is in the soul ("attempted the Legion, then the mate went back to the soul"). The row now
# ends after the ride + shuffle; the Legion is hidden row #3 of the card, so it runs as the NEW vanguard's own ability.
_ts = HAND["BT16/002"][1]
for _part in ("set", "entries"):
    for _k in [k for k in _ts[_part] if k.startswith("steps[2].")]:
        del _ts[_part][_k]
_ts["set"]["steps"] = 2
_ts["_note"] += ". 2026-11-10: the row ends after the ride and the shuffle; the soul Legion is hidden row #3"
# 2026-11-11 (user): a normal ride over a Thing Saver with Blaster Blade Seeker in the soul Legioned too; #1 rides only at the
# end of a battle, so row #3 now needs condition 152 (your battle phase).
_ts["_close"] = ("APPROX: hidden row #3 also Legions when a Thing Saver is placed on VC by another effect during your battle phase "
                 "with a Thing Saver and Blaster Blade Seeker in the soul (the printed Legion belongs to this ability only)")
HIDDEN.setdefault("BT16/002", []).append(
    {"from": CANNOT_INTERCEPT,
     "entries": {"steps[0].conditions[0]": COUNT, "steps[0].conditions[1]": COUNT, "steps[0].conditions[2]": COUNT,
                 "steps[0].selects[0]": SOUL_SELECT, "steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CALL},
     "set": {"flags": 0, "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=1), **at("triggers[1]", join=0, event=0),
             **at("steps[0].conditions[0]", **cond(7, zone="0x80001", filters=1, filter=1, filter_value=cid(2), count=1, count_compare=1)),
             **at("steps[0].conditions[1]", **cond(1007)),
             **at("steps[0].conditions[2]", **cond(152)),
             **at("steps[0].selects[0]", zone="0x80001", filters=1, filter=1, filter_value=BLASTER_BLADE_SEEKER, number="0x10001", chooser=0),
             **at("steps[0].effects[0]", target="0x210000", action=442, amount=0, duration=0),
             **at("steps[0].effects[1]", target="0x1b0000", action=441)},
     "_note": "hidden row #3: BT06/007#0's frame on event 1 (this unit placed on VC), a Thing Saver in your soul (kind 7 on 0x80001, "
              "by name) and 1007 (this unit has not performed Legion): a card named Blaster Blade Seeker from the soul, 442 on this "
              "unit, 441 = Legion with it (legion_act's effects, the mate from the soul)"})
# Alfred Exiv BT16/001 #1: action 56 counts rear-guards; the Legion mate on VC is "another unit with Seeker" too when it is
# Blaster Blade Seeker (testers: 16000 where the card says 17000). Hidden CONT row #4 adds that +1000.
HIDDEN["BT16/001"].append(
    {"from": "D-BT08/088#0", "entries": {"steps[0].conditions[1]": COUNT},
     "set": {"circle_count": 1, "circle": 1,
             **at("steps[0].conditions[0]", **cond(C_THIS_LEGION), grade=0, grade_compare=0),
             **at("steps[0].conditions[1]", **cond(5, zone="0x20001", filters=1, filter=1, filter_value=BLASTER_BLADE_SEEKER)),
             "steps[0].effects[0].amount": 1000},
     "_note": "hidden CONT row #4: D-BT08/088#0 (during your turn, condition, +N) on VC with 1006 and kind 5 on 0x20001 (a card "
              "named Blaster Blade Seeker on your VC = the Legion mate): +1000, the mate's share of #1's 'each other Seeker unit'"})
HAND["BT16/001"][1]["_close"] = ("the Legion mate's +1000 is hidden row #4 (action 56 counts rear-guards)")
