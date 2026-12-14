"""Hand encodings for BT17 "Legion of Dragons & Blades ver.E" (English set: JP BT17 + BT17 + TD15 + MBT01 cards; Royal Paladin,
Gold Paladin, Narukami, Link Joker, Spike Brothers, Aqua Force) and TD17 "Divine Judgment of the Bluish Flames" (Gold Paladin),
both in mod vintage_bt17. Same format as sets/bt15/_data/hand_encodings.py; the Legion ACT is TD14's legion_act()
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
EXTRA_PARTS = {"Star-vader": 217, "Ancient Dragon": 219}     # other mods' parts this set reads (their mod may be off)
PART_JP = {"Star-vader": "星輝兵", "Ancient Dragon": "古代竜", "Metalborg": "鋼闘機", "Perdition": "煉獄", "Raizer": "ライザー"}
BLASTER_BLADE, BLASTER_BLADE_SEEKER = 15001, 17445        # BT01/002 (filter 1 = by name), TD14/005 (vintage_bt15)
EV_VG_LEGION, EV_OPP_DELETED = 908, 909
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
    """Id of BT17/NNN."""
    return 12700 + n


def td(n):
    """Id of TD17/NNN."""
    return 12660 + n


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
# a trigger's "A or B": the exe ANDs trigger pairs and never reads the join (notes/vgsim/trigger_filter_join_20261112.md), so
# two trigger records on one event, one name each, join 2 (retail DZ-BT08/038 Cephis; bt16 hand_encodings NAMES2_TRIGGERS)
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


# ---- BT17 "Blazing Perdition ver.E" + TD17 "Will of the Locked Dragon" (2026-11-09, vgsim only, not installed) ----------
# Facts used (show_rows.py on retail rows, earlier sets' encodings): events 49 end of the battle this attacked a rear-guard
# (D-BT03/023#0), 81 placed on RC from drop (DZ-BT01/113#0), 25 your vanguard attacks (D-BT01/026#0), 27 an opponent's rear-guard
# put into the drop zone during your main phase (BT02/005#0), 71 the same during your turn, 298 your rear-guard put into the drop
# zone during your turn (PR/0140), 144 this from RC into the drop zone, 590 an opponent's rear-guard locked by your effect,
# 0x5012f your vanguard's drive check reveals (+ trigger grade, BT03/039#0). Zone lows: 0x12 your opponent's units in this unit's
# column (D-BT02/061#0), 0x1d the column of the unit chosen in the step before (D-BT01/106#0), 0x65 your opponent's locked cards,
# 4 REST (DZ-BT01/041#0), 0x55 same name as this card, 0x2e same name as your vanguard, 0x1f same name as the last chosen card.
# Condition kinds: 6 none in zone, 7 count, 10 this unit's power (BT04/004#1). Actions: 74 cannot call grade 1+ to GC, 298 cannot be
# retired (DZ-BT01/051#0), 27 top N of the deck into the drop zone (D-BT01/023#0), 900 your opponent's locked cards stay locked in
# their next end phase (nounlock.c, BT15's), 132 ride as STAND (DZ-BT03/005#1).
import json as _json
from pathlib import Path as _Path

METALBORG, PERDITION, RAIZER, STAR_VADER, ANCIENT_DRAGON, MUSKETEER = 413, 414, 415, 217, 219, 167
_SETS = _Path(__file__).resolve().parents[2]
_SPECS = {}


def _spec(code):
    if not _SPECS:
        for f in _SETS.glob("*/cards/*/*.json"):
            s = _json.loads(f.read_text(encoding="utf-8"))
            if "_printing_of" not in s:
                _SPECS.setdefault(s["code"], s)
    return _SPECS[code]


def other(code, i, note=None):
    """The encoding another set's spec already has for the same printed text (the builder copies only retail rows, so the
    encoding itself is copied)."""
    a = _spec(code)["abilities"][i]
    enc = {k: v for k, v in a.items() if k not in ("text", "text_jp", "_hand", "_todo", "_preview", "_hidden")}
    enc.setdefault("_note", note or f"same printed text as {code}#{i}: its encoding")
    return enc


def fr(frm, event=None, circle=None, flags=None, cost=(), conds=(), sel=None, eff=(), clear=(), steps=None, sets=None,
       note="", close=None):
    """An encoding from frame row `frm`: step 0's select / effects as (ref, values) entries, header via with_header()."""
    enc = {"from": frm, "entries": {}, "set": dict(sets or {}), "clear": list(clear), "_note": note}
    if steps:
        enc["steps"] = steps
    if sel:
        enc["entries"]["steps[0].selects[0]"] = sel[0]
        enc["set"].update(at("steps[0].selects[0]", **sel[1]))
    for k, (ref, vals) in enumerate(eff):
        enc["entries"][f"steps[0].effects[{k}]"] = ref
        enc["set"].update(at(f"steps[0].effects[{k}]", **vals))
    if close:
        enc["_close"] = close
    both = circle == "both"
    enc = with_header(enc, event=event, circle=None if both else circle, flags=flags, cost=cost, conds=conds)
    if both:
        enc["set"].update(circle_count=2, circle="0x20001")
    return enc


def ent(enc, slot, ref, **vals):
    """Add one entry (ref + values) to an encoding at `slot`."""
    enc.setdefault("entries", {})[slot] = ref
    enc.setdefault("set", {}).update(at(slot, **vals))
    return enc


NOF = {"filters": 0, "filter": 0, "filter_value": 0}
C_LEGION, C_VGL, C_TURN = (C_THIS_LEGION, {}), (C_VG_LEGION, {}), (C_LEGION_TURN, {})
C_ANYLOCK = (ANY_LOCKED, {"count_compare": 0})
C_BATTLE = (1067, {})                                                # engine 10.6.128 bt17.c: it is your battle phase
C_NO_COL = (6, {"zone": "0x30012"})                                  # your opponent has no rear-guard in this unit's column
locked = lambda n, cmp=1: (7, {"zone": "0x10065", "count": n, "count_compare": cmp})          # noqa: E731
vg_part = lambda p: (VG_PART, {"filter_value": p})                                             # noqa: E731
power_ge = lambda n: (10, {"zone": "0x210000", "count": n, "count_compare": 1})               # noqa: E731
col_other = lambda p=None: (7, {"zone": "0x1000b", "count": 1, "count_compare": 1, **(PART(p) if p else {})})   # noqa: E731
E_SELF = lambda n, eot=True: (POWER_EOT if eot else POWER_EOB, {"amount": n})                 # noqa: E731
E_ZONE = lambda zone, n: (POWER_EOT, {"target": zone, "amount": n, "duration": 1})            # noqa: E731
E_CHOSEN = lambda n: (CHOSEN_POWER, {"target": "0x1b0000", "amount": n, "duration": 1})       # noqa: E731
E_CRIT_EOB = (CRIT_EOB, {"target": "0x210000", "duration": 2})
E_RETIRE, E_LOCK, E_CALL, E_STAND, E_FACE, E_SHUFFLE = (RETIRE, {}), (LOCK, {}), (CALL, {}), (STAND_CHOSEN, {}), (FACE_UP, {}), (SHUFFLE, {})
E_DRAW = (DRAW, {"amount": 1})
E_OMEGA = (RETIRE, {"target": 1, "action": 900})
E_GRANT = lambda row: (GRANT, {"amount": row})                                                 # noqa: E731
E_GRANT_EOB = lambda row: ("BT04/012#1:steps[0].effects[0]", {"amount": row})                 # noqa: E731
E_THIS_SOUL = ("DZ-BT06/098#1:steps[0].effects[0]", {})
S_OPP = lambda zone="0x3000e", n=1, upto=False: (OPP_RG, {"zone": zone, "number": f"0x{n}0001", "chooser": 256 if upto else 0})   # noqa: E731
S_LOCK = lambda zone="0x3000e", n=1, upto=False: (LOCK_SELECT, {"zone": zone, "number": f"0x{n}0001", "chooser": 256 if upto else 0})   # noqa: E731
S_OWN = lambda n=1, zone="0x30001", **f: ("BT01/008#1:steps[0].selects[0]", {"zone": zone, "number": f"0x{n}0001", "chooser": 256 if n > 1 else 0, **f})   # noqa: E731
S_VG = ("D-SS04/001#1:steps[1].selects[0]", {})
S_OTHER = ("BT04/013#0:steps[0].selects[0]", NOF)
S_DROP_CALL = ("BT07/013#0:steps[0].selects[0]", {"zone": "0x60001", **NOF, "place": 0, "chooser": 256})
S_FACE = (TURN_FACE_UP, {})
COLUMN_SEL = ("D-BT02/098#0:steps[0].selects[0]", {})          # choose a column (select mode 3)
REST_THIS = ("BT02/080#0:steps[0].costs[0]", {})
RET_OWN = lambda n=1, zone="0x30001", **f: (RETIRE_OWN_COST, {"zone": zone, "cost": f"0x{n}0007", **NOF, **f})   # noqa: E731
BOTTOM_DROP = lambda n, p: ("BT07/007#0:steps[0].costs[0]", {"zone": "0x60001", "filters": 2, "filter": PART_AND, "filter_value": p,   # noqa: E731
                                                              "filter2": 4, "filter2_value": 1, "cost": f"0x{n}000b"})
COLUMN_NOTE = None                # exact since engine 10.6.127: trigger marker 0x110 (bt17.c) = the opponent's card left an RC in this unit's column
EV_COL_TURN, EV_COL_MAIN = "0x1100047", "0x110001b"     # events 71 / 27 with marker 0x110
E_STAY_LOCKED = (RETIRE, {"action": 906})                # engine 10.6.127 bt17.c: the chosen locked cards stay locked
S_LOCKED = lambda n=1: ("DZ-BT06/FFR18#1:steps[0].selects[0]", {"zone": "0x10065", "number": f"0x{n}0001", "chooser": 256 if n > 1 else 0})   # noqa: E731
OMEGA_NOTE = "APPROX: action 900 keeps ALL of your opponent's locked cards locked in their next end phase (the text chooses which)"
VC_NOTE = "'units on your VC' = effect on zone 0x20001 (all of your vanguards, the mate included)"


def grant_hit(event=24):
    return {"from": VC_RETIRE, "entries": {"steps[0].selects[0]": OPP_RG}, "set": {"kind": 0, "triggers[0].event": event},
            "_note": f"hidden granted row: BT01/033#1 (when this unit's attack hits, event {event}) choosing one of your opponent's "
                     "rear-guards (BT01/002#0's select), retire"}


def look_steps(enc, first, n, number, zone="0x1a0000", filt=None):
    """EB03/014#1's look / call steps at `first`, then a shuffle step (FC02/027#1's form)."""
    enc.setdefault("steps", {}).update({str(first): "EB03/014#1:0", str(first + 1): "EB03/014#1:1"})
    enc.setdefault("clear", []).extend([f"steps[{first}].conditions[0]", f"steps[{first}].costs[0]"])
    enc.setdefault("entries", {})[f"steps[{first + 2}].effects[0]"] = SHUFFLE
    enc.setdefault("set", {}).update({"steps": first + 3, f"steps[{first}].effects[0].target_number": n,
                                      **at(f"steps[{first + 1}].selects[0]", zone=zone, number=number, place=0, chooser=256,
                                           **(filt or NOF)),
                                      f"steps[{first + 2}].effects[0].target": 1})
    return enc


def two_locks(enc):
    """Steps 0 / 1 = D-SS04/001#1's lock step on your opponent's front row (0x3000f) and back row (0x30010), TD11/001's form."""
    enc.setdefault("steps", {}).update({"0": "D-SS04/001#1:0", "1": "D-SS04/001#1:0"})
    enc.setdefault("clear", []).extend(["steps[0].costs[0]", "steps[0].costs[1]", "steps[1].costs[0]", "steps[1].costs[1]"])
    enc.setdefault("set", {}).update({"steps": 2, "steps[0].selects[0].zone": "0x3000f", "steps[1].selects[0].zone": "0x30010"})
    return enc


def keep_cost(enc):
    """two_locks() clears the lock step's own costs: keep the cost entry this encoding sets."""
    enc["clear"].remove("steps[0].costs[0]")
    return enc


def per_locked(enc, first, sel_ref, eff_ref, zone, eff_vals=None):
    """Steps first..first+3: exactly 1 / 2 / 3 / four or more of your opponent's cards are locked -> choose up to that many."""
    for j, (n, cmp) in enumerate(((1, 5), (2, 5), (3, 5), (4, 1))):
        k = first + j
        enc.setdefault("steps", {})[str(k)] = "BT01/008#1:0"
        ent(enc, f"steps[{k}].conditions[0]", COUNT, **cond(7, zone="0x10065", count=n, count_compare=cmp))
        ent(enc, f"steps[{k}].selects[0]", sel_ref, zone=zone, number=f"0x{n if cmp == 5 else 5}0001", chooser=256, **NOF)
        ent(enc, f"steps[{k}].effects[0]", eff_ref, **(eff_vals or {}))
    enc.setdefault("set", {})["steps"] = first + 4
    return enc


def blackboi():
    """ACT RC [CB2 & four Metalborg rear-guards into the soul]: ride a grade 3 Metalborg from the deck as STAND (DZ-BT03/005#1's
    steps, as BT16/002 Thing Saver), shuffle, then Legion with the mate in the soul (one step per Legion pair of this set)."""
    enc = {"from": ACT_POWER, "steps": {"0": "DZ-BT03/005#1:0", "1": "DZ-BT03/005#1:1", "2": "DZ-BT03/005#1:2",
                                         "3": "DZ-BT03/005#1:2", "4": "DZ-BT03/005#1:2"},
           "clear": ["steps[0].effects[1]", "steps[0].effects[2]"],
           "set": {"steps": 5, "circle_count": 1, "circle": 2,
                   **at("steps[0].selects[0]", zone="0x50009", filters=1, filter=2, filter_value=METALBORG, grade=3, grade_compare=5)},
           "_note": "BT02/057#0's ACT frame on RC with DZ-BT03/005#1's steps (as BT16/002 Thing Saver): [CB2 & four Metalborg "
                    "rear-guards into your soul (0x40004)]; up to one grade 3 Metalborg from the deck rides as STAND (132), shuffle; "
                    "steps 2-4, one per Legion pair (Sin Buster + Ur Buster, Drion + Lionetter, Scissorion + Diggerion): your "
                    "vanguard has that name and the mate is in the soul -> 442 on the ridden unit, 441 on the mate",
           "_close": "APPROX: any grade 3 Metalborg can be chosen for the ride (the text: one that can Legion with the grade 2 on "
                     "your VC); the Legion happens only if its mate is in the soul"}
    enc = with_header(enc, cost=[CB(2), (SOUL_OWN_COST, {"zone": "0x30001", "cost": "0x40004", **PART(METALBORG)})])
    for k, (lead, mate) in enumerate(((5, 39), (19, 40), (103, 104)), 2):
        ent(enc, f"steps[{k}].conditions[0]", COUNT, **cond(5, zone="0x20001", filters=1, filter=1, filter_value=cid(lead)))
        ent(enc, f"steps[{k}].conditions[1]", COUNT, **cond(7, zone="0x80001", filters=1, filter=1, filter_value=cid(mate), count=1, count_compare=1))
        ent(enc, f"steps[{k}].selects[0]", SOUL_SELECT, zone="0x80001", filters=1, filter=1, filter_value=cid(mate), number="0x10001", chooser=0,
            filter2=0, filter2_value=0, filter3=0, filter3_value=0)   # 2026-12-04: SOUL_SELECT's pairs 2-3 past filters 1 (ignored) cleared
        ent(enc, f"steps[{k}].effects[0]", POWER_EOT, target="0x3b0000", action=442, amount=0, duration=0)
        ent(enc, f"steps[{k}].effects[1]", CALL, target="0x1b0000", action=441)
    return enc


def musk_look(enc, first, n, number, zone="0x1a0000", part=MUSKETEER):
    return look_steps(enc, first, n, number, zone=zone, filt=PART(part) if part else None)


LB4_TEXT_ONLY = None      # "Your vanguard's LB4 is active at three or less damage": text only, as BT16's four (no game act)

HAND = {
    # ---- Dimension Police ----
    "BT17/005": {
        1: fr(ATTACK_VG, conds=[C_LEGION, power_ge(30000)], eff=[(POWER_EOB, {"target": "0x26000e", "action": 74, "amount": 1, "duration": 2})],
              note="BT04/018#1 (VC: attacks a vanguard) with 1006 (Legion) and kind 10 (this unit's power >= 30000): action 74 on "
                   "0x26000e (your opponent cannot call grade 1+ from hand to GC) until end of that battle, BT09/002#0's effect"),
        2: fr(ATTACK_VG, conds=[power_ge(20000)], eff=[E_GRANT_EOB(3)],
              note="BT04/018#1 with kind 10 (power >= 20000): this unit gets hidden row #3 until end of that battle (action 88, "
                   "BT04/012#1's effect)")},
    "BT17/019": {
        1: fr(ATTACK_VG, conds=[C_LEGION, power_ge(30000)], eff=[E_CRIT_EOB],
              note="BT04/018#1 with 1006 and kind 10 (power >= 30000): +1 critical until end of that battle")},
    "BT17/039": {
        0: fr(PLACED_OTHER, event=EV_VG_LEGION, circle=2, flags=0, sel=S_VG, eff=[E_CHOSEN(4000), E_GRANT(1)], clear=["steps[0].costs[0]"],
              note="BT04/013#0 frame on RC, event 908 (your vanguard Legion): one of your vanguards +4000 EOT and hidden row #1 "
                   "until end of turn (action 88)")},
    "BT17/041": {
        0: fr(PLACED_OTHER, flags="0x10000", cost=[CB(1)], sel=S_VG, eff=[E_GRANT(1)],
              note="BT04/013#0 (placed on RC [CB], may pay) with [CB1]: one of your vanguards gets hidden row #1 until end of turn")},
    "BT17/042": {1: blackboi()},
    "BT17/105": {
        0: fr(CB_ATTACK, event=12, circle=2, flags="0x10000", eff=[E_ZONE("0x20001", 3000)],
              note="EB02/008#0 ([CB1] attacks, may pay) on RC, event 12: " + VC_NOTE + " +3000 EOT")},
    "BT17/108": {
        0: fr(PLACED_OTHER, flags="0x10000", cost=[CB(1)], eff=[E_ZONE("0x20001", 4000)], clear=["steps[0].selects[0]"],
              note="BT04/013#0 (placed on RC [CB], may pay) with [CB1]: " + VC_NOTE + " +4000 EOT")},
    "BT17/115": {
        0: fr(ACT_POWER, circle=2, cost=[SOUL_THIS], eff=[E_ZONE("0x20001", 3000)],
              note="BT02/057#0's ACT on RC with [put this unit into your soul]: " + VC_NOTE + " +3000 EOT")},

    # ---- Granblue ----
    "BT17/023": {
        1: fr(VC_RETIRE, event=483, flags="0x10000", eff=[(POWER_EOT, {"target": "0x190001", "target_number": 3, "action": 27, "amount": 0, "duration": 0})],
              clear=["steps[0].selects[0]"], steps={"1": "BT07/013#0:0"},
              sets={"steps": 2, **at("steps[1].selects[0]", zone="0x60001", **NOF, place=0, chooser=256)},
              note="BT01/033#1's VC frame on event 483 (this unit Legion), may: the top three of your deck into the drop zone "
                   "(action 27, D-BT01/023#0), then BT07/013#0's call step on your drop zone (0x60001)",
              close="APPROX: the three cards are an effect step, not a cost (no retail 'top of deck into drop' cost type was found)")},
    "BT17/051": {
        1: fr(ATTACK_VG, flags="0x10000", cost=[CB(1), RET_OWN()], conds=[C_LEGION], sel=S_DROP_CALL, eff=[E_CALL],
              note="BT04/018#1 with [CB1 & retire one of your rear-guards] (may pay), 1006: a card from your drop zone called to RC")},
    "BT17/052": {
        0: {"from": "D-BT08/027#1", "clear": ["steps[0].conditions[0]"],
            "set": {**MAY, "circle_count": 1, "circle": 9, **at("triggers[0]", event=EV_VG_LEGION, scope=0)},
            "_note": "D-BT08/027#1 ([CB1]: call this card to RC, as BT11/037) in the drop zone (circle 9) on event 908 (your vanguard Legion)",
            "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): retail drop-zone AUTOs have this shape (D-BT04/110#0: circle 9, select 0x230000, call; D-BT06/008#1 with [CB1]); event 908 goes out through the game's own fire_event, which reaches the drop zone as for those rows"}},
    "BT17/053": {
        0: fr(PLACED_OTHER, event=81, flags=0, eff=[(GRANT_SELF, {"amount": 1})], clear=["steps[0].costs[0]", "steps[0].selects[0]"],
              note="BT04/013#0 frame on event 81 (placed on RC from drop): this unit gets hidden row #1 until end of turn")},
    "BT17/130": {
        0: fr(PLACED_OTHER, event=81, flags=0, eff=[E_SELF(3000)], clear=["steps[0].costs[0]", "steps[0].selects[0]"],
              note="BT04/013#0 frame on event 81 (placed on RC from drop): this unit +3000 EOT")},
    "BT17/133": {
        1: fr(VC_RETIRE, event=EV_VG_LEGION, circle=2, flags="0x10000", cost=[SOUL_THIS], sel=S_DROP_CALL, eff=[E_CALL],
              sets={"triggers[0].scope": 0},
              note="BT01/033#1's frame on RC, event 908, [put this unit into your soul] (may pay): a card from your drop zone called to RC")},
    "BT17/136": {
        0: fr(PLACED_OTHER, flags=0, steps={"0": "BT06/071#1:0", "1": "BT06/071#1:1"}, clear=["steps[0].costs[0]", "steps[0].costs[1]"],
              sets={"steps": 2, **at("steps[1].selects[0]", **NOF)},
              note="BT04/013#0 frame (placed on RC) with BT06/071#1's steps: look at the top ten, up to one card into the drop "
                   "zone, shuffle (no clan filter)")},

    # ---- Kagero ----
    "BT17/001": {
        1: fr(ATTACK_VG, event=49, flags="0x10001", cost=[CB(1), DISC(cost="0x20003")], conds=[C_LEGION],
              eff=[(STAND_SELF, {"target": "0x20001"})],
              note="BT04/018#1's VC frame on event 49 (end of the battle this unit attacked a rear-guard, D-BT03/023#0) with [CB1 & "
                   "discard two] (may pay, once per turn), 1006: STAND (17) all of your vanguards (0x20001)"),
        2: fr(VC_RETIRE, flags="0x10000", cost=[RET_OWN(**NAMES2(cid(1), cid(11)))], sel=S_OPP(), eff=[E_RETIRE],
              note="BT01/033#1 (VC: attack hits) with [retire one of your rear-guards named Dragonic Overlord the Great or Dragonic "
                   "Neoflame] (may pay): one of your opponent's rear-guards retired",
              close="APPROX: 'same card name as a unit on your VC' = this card or its mate by name (the mate counts before Legion too)")},
    "BT17/002": {
        1: fr(VC_RETIRE, event=483, flags="0x10000", cost=[CB(1)], sel=COLUMN_SEL, clear=["steps[0].effects[0]"],
              steps={"1": "D-BT02/098#0:1"}, sets={"steps": 2, "steps[1].effects[0].action": 15},
              note="BT01/033#1's VC frame on event 483 (this unit Legion) [CB1] (may pay): D-BT02/098#0's two steps: choose a column (select mode 3), all of "
                   "your opponent's rear-guards in it (zone 0x30022) retired (15) instead of 'to the deck bottom'",
              close="APPROX: the player chooses the column, not a rear-guard in it (the same units are retired)")},
    "BT17/003": {
        1: fr(ACT_POWER, circle=1, flags=1, cost=[CB(2), DISC(**NAMES2(cid(3), cid(30)))], conds=[C_LEGION],
              sel=(OPP_RG, {"zone": "0x30011", "grade": 2, "grade_compare": 2, "number": "0x20001", "chooser": 256}), eff=[E_RETIRE],
              steps={"1": DEAL_DAMAGE_STEP},
              sets={"steps": 2, **at("steps[1].effects[1]", target="0x1b0000", action=26, amount=1, duration=0),
                    **at("steps[1].effects[0]", target=1, action=907, amount=0, duration=0)},
              note="BT02/057#0's ACT on VC [CB2 & discard a card named Vortex Dragonewt or Whirlwind Dragon], 1006, once per turn: up "
                   "to two of your opponent's grade 2 or less rear-guards (zone 0x30011 + grade) retired; step 1 = DZ-BT04/002#1's "
                   "'opponent's damage four or less: deal one damage to their vanguard' with action 907 first (engine bt17.c: the "
                   "trigger effect of your opponent's next check this turn is nullified)")},
    "BT17/011": {
        0: fr(PLACED_OTHER, flags=0, eff=[(GRANT_SELF, {"amount": 1})], clear=["steps[0].costs[0]", "steps[0].selects[0]"],
              note="BT04/013#0 frame (placed on RC): this unit gets hidden row #1 until end of turn")},
    "BT17/012": {
        0: fr(PLACED_OTHER, flags="0x10000", cost=[CB(1)], conds=[vg_part(PERDITION)], sel=S_OPP("0x30012"), eff=[E_RETIRE],
              note="BT04/013#0 (placed on RC [CB1], may pay), a Perdition vanguard (part 414): one of your opponent's rear-guards in "
                   "this unit's column (zone 0x30012, D-BT02/061#0) retired")},
    "BT17/027": {
        1: fr(ACT_POWER, circle=1, cost=[CB(3)], conds=[C_LEGION], sel=COLUMN_SEL, clear=["steps[0].effects[0]"],
              steps={"1": "D-BT02/098#0:1", "2": "BT02/048#0:1"},
              sets={"steps": 3, "steps[1].effects[0].action": 15,
                    **at("steps[2].conditions[0]", kind=7, zone="0x3000e", **NOF, count=2, count_compare=2)},
              note="BT02/057#0's ACT on VC [CB3], 1006: D-BT02/098#0's steps: choose a column, all of your opponent's rear-guards "
                   "in it (0x30022) retired; step 2 = BT02/048#0's 'a damage card face up' with kind 7: your opponent has two "
                   "or less rear-guards",
              close="APPROX: the player chooses the column, not a rear-guard in it (as BT17/002)")},
    "BT17/028": {
        0: fr(VC_RETIRE, event=EV_VG_LEGION, circle=2, sel=S_OPP("0x30012"), eff=[E_RETIRE], sets={"triggers[0].scope": 0},
              note="BT01/033#1's frame on RC, event 908 (as BT16/041): one of your opponent's rear-guards in this unit's column retired")},
    "BT17/029": {0: on_event_power(EV_COL_TURN, 5000, C_VG_LEGION, "71 + marker 0x110: your opponent's rear-guard in this unit's column put into the drop zone")},
    "BT17/031": {
        1: fr(RC_EVENT_POWER, event=30, flags="0x10000", cost=[CB(1)], conds=[C_VGL],
              eff=[(RETIRE, {"target": "0x30012"}), E_THIS_SOUL],
              note="D-LBT01/053#0's RC frame on event 30 (an attack hits a vanguard in the battle this boosted) [CB1] (may pay), "
                   "1013: retire (15) all of your opponent's rear-guards in this unit's column (0x30012), this unit into the soul")},
    "BT17/032": {
        1: fr(PLACED_OTHER, event=EV_VG_LEGION, circle=2, flags="0x10000", cost=[SOUL_THIS], sel=S_VG, eff=[E_GRANT(2)],
              note="BT04/013#0 frame on RC, event 908, [put this unit into your soul] (may pay): one of your vanguards gets hidden row "
                   "#2 until end of turn (as BT16/144)")},
    "BT17/060": {
        0: fr("BT03/039#0", circle="both", flags="0x10000", cost=[CB(1)], sel=S_OPP("0x30012"), eff=[E_RETIRE],
              sets=at("triggers[0]", **NOF),
              note="BT03/039#0 (RC: your vanguard's drive check reveals a grade 3, event 0x5012f) on VC/RC without the clan, [CB1] "
                   "(may pay): one of your opponent's rear-guards in this unit's column retired",
              close="exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): event 303 is dispatcher case 0x1402d52f0 'your card (this one too)', so it also fires for this unit on VC; the exe trigger check honours the grade")},
    "BT17/062": {
        0: fr(CANNOT_INTERCEPT, flags="0x10000", cost=[SB(1)], conds=[C_NO_COL], sel=S_OTHER, eff=[E_CHOSEN(4000)],
              note="BT06/007#0 (placed on VC or RC) with [SB1] (may pay), kind 6 on 0x30012 (your opponent has no rear-guard in "
                   "this unit's column): another of your units +4000 EOT")},
    "BT17/069": {0: "COPY 062#0"},
    "BT17/063": {
        0: fr("BT06/089#0", event=12, conds=[C_NO_COL], sets={"steps[0].effects[0].amount": 3000},
              note="BT06/089#0 (VC/RC: attacks, condition, +3000 EOB) on event 12 with kind 6 on 0x30012")},
    "BT17/067": {
        0: fr(RC_EVENT_POWER, event=EV_COL_MAIN, flags="0x10000", cost=[SB(1)], conds=[vg_part(PERDITION)], sel=S_FACE, eff=[E_FACE],
              note="D-LBT01/053#0's RC frame on event 27 + marker 0x110 (your opponent's rear-guard in this unit's column put into "
                   "the drop zone, main phase) [SB1] (may pay), a Perdition vanguard: a damage card face up")},
    "BT17/068": {0: on_event_power(EV_COL_MAIN, 3000, None, "27 + marker 0x110: your opponent's rear-guard in this unit's column put into the drop zone, main phase")},
    "BT17/072": {
        0: fr(BOOST_VG, event=7, conds=[C_NO_COL], sets={"steps[0].effects[0].amount": 3000},
              note="BT05/056#0 (RC: boosts, the boosted unit +N EOB) on event 7 (this unit boosts) with kind 6 on 0x30012, +3000")},

    # ---- Link Joker ----
    "BT17/006": {
        1: fr(ACT_POWER, circle=1, cost=[CB(2)], conds=[C_LEGION], sel=S_LOCK(n=2, upto=True), eff=[E_LOCK],
              steps={"1": "D-SS04/001#1:0"}, clear=["steps[1].costs[0]", "steps[1].costs[1]"],
              sets={"steps": 2, **at("steps[1].selects[0]", chooser=256)},
              note="BT02/057#0's ACT on VC [CB2], 1006: up to two of your opponent's rear-guards locked (the two Star-vaders on VC); "
                   "step 1 = one more lock when another Star-vader is in this unit's column (kind 7 on 0x1000b, part 217)")},
    "BT17/007": {
        1: per_locked(fr(ATTACK_VG, event=123, flags="0x10000", cost=[CB(1)], conds=[C_LEGION], clear=["steps[0].effects[0]"],
                         note="BT04/018#1's VC frame on event 123 (end of the battle this attacked a vanguard) [CB1] (may pay), 1006; "
                              "steps 1-4: exactly 1 / 2 / 3 / four or more of your opponent's cards are locked (kind 7 on 0x10065) -> up "
                              "to that many of your rear-guards STAND"),
                      1, "BT01/008#1:steps[0].selects[0]", STAND_CHOSEN, "0x30001"),
        2: merge({"_note": "BT12/005#1 (ACT VC [CB2]: lock a back row rear-guard) with [CB1 of Star-vader cards] and kind 7 on 0x1000b "
                           "(another unit in this unit's column)",
                  "entries": {"steps[0].conditions[0]": COUNT},
                  "set": {**at("steps[0].costs[0]", cost=CB1, **PART(STAR_VADER)), **at("steps[0].conditions[0]", **cond(*[7], **col_other()[1]))}},
                 other("BT12/005", 1),
                 {"set": at("steps[0].costs[0]", cost=CB1, **PART(STAR_VADER))})},   # 2026-12-05: BT12/005's own CB2 must not win (0.1.16 diff)
    "BT17/008": {
        1: fr(VC_RETIRE, event=483, flags="0x10000", cost=[CB(1)], eff=[E_OMEGA], clear=["steps[0].selects[0]"],
              note="BT01/033#1's VC frame on event 483 [CB1] (may pay): action 900 (nounlock.c, BT15/000): all of your opponent's "
                   "locked cards stay locked in their next end phase"),
        2: keep_cost(two_locks(fr(ACT_POWER, circle=1, flags=1, cost=[DISC(**NAMES2(cid(8), cid(44)))], note="BT02/057#0's ACT on VC, once per turn, [discard a card named Dark Zodiac "
                        "or Astro-reaper]; steps = D-SS04/001#1's lock step twice: a front row (0x3000f) and a back row (0x30010) "
                        "rear-guard (TD11/001's form)",
                        close="APPROX: 'same card name as a unit on your VC' = this card or its mate by name")))},
    "BT17/009": {
        1: fr(ACT_POWER, circle=1, cost=[CB(2), SB(2), (LOCK_COST, PART(STAR_VADER))], conds=[C_LEGION],
              sel=(OPP_RG, {"zone": "0x2000e", "filters": 1, "filter": 901, "filter_value": 0, "number": "0x10001", "chooser": 0}),
              eff=[(LOCK, {"target": "0x3000e"}), (RETIRE, {"target": "0x1b0000", "action": 908}),
                   (RETIRE, {"target": "0x1b0000", "action": 264, "amount": 0})],
              note="BT02/057#0's ACT on VC [CB2 & SB2 & lock one of your Star-vader rear-guards (cost 0x22)], 1006: lock (242) all "
                   "of your opponent's rear-guards (0x3000e); choose their Legion mate (select 0x2000e + engine filter 901 = a "
                   "Legion mate, 10.6.138), action 908 notes it (bt17.c: it goes to the DROP zone, not the soul) and the game's own "
                   "action 264 (FightActUnattach) unattaches it NOW",
              close="exact since engine 10.6.138: the mate leaves at once through the game's unattach act (its destination is the "
                    "drop zone, the unattach hooks of bt17.c); no retire event fires for it (untested in game)"),
        2: fr(ATTACK_VG, flags="0x10000", cost=[(SOUL_OWN_COST, {"zone": "0x40001", "cost": "0x10004", **NAMES2(cid(9), td(5))})],
              eff=[E_CRIT_EOB],
              note="BT04/018#1 with [a card named Blaster Joker or Photon from your hand into your soul (cost type 4 on 0x40001)] "
                   "(may pay): +1 critical until end of that battle",
              close="APPROX: 'same card name as a unit on your VC' = this card or its mate by name")},
    "BT17/021": {
        0: fr(ACT_POWER, circle=2, cost=[REST_THIS], conds=[C_VGL],
              sel=("D-SS04/001#1:steps[1].selects[0]", {"filters": 1, "filter": 1, "filter_value": 12709}), eff=[E_CHOSEN(10000)],
              note="BT02/057#0's ACT on RC [REST this unit (BT02/080#0)], 1013: your vanguard named Star-vader, Blaster Joker +10000 EOT")},
    "BT17/043": {
        1: per_locked(fr(ATTACK_VG, conds=[C_LEGION], clear=["steps[0].effects[0]"],
                         note="BT04/018#1 with 1006; steps 1-4: exactly 1 / 2 / 3 / four or more of your opponent's cards are locked -> "
                              "up to that many of your units +5000 EOT"),
                      1, "BT01/008#1:steps[0].selects[0]", CHOSEN_POWER, "0x10001", {"target": "0x1b0000", "amount": 5000, "duration": 1})},
    "BT17/044": {
        0: fr(LOOK_HAND, event=14, circle=2, flags="0x10000", cost=[SB(1)], steps={"2": "EB03/014#1:2"},
              sets={"steps[0].effects[0].target_number": 5, **at("steps[1].selects[0]", zone="0x1a00e0", **NOF, filter2=0, filter2_value=0)},
              note="EB02/015#0 (look at N, up to one card revealed into the hand; step 2 = EB03/014#1's 'the rest to the deck bottom') on RC, event 14 (attack hits a vanguard) "
                   "[SB1] (may pay): the top five, a card with the same name as a unit on your VC (engine 10.6.137 zone low 0xE0: "
                   "the vanguard or its Legion mate)",
              close="exact: zone low 0xE0 (approxfix.c) matches the vanguard's and the Legion mate's names")},
    "BT17/045": {
        0: merge({"_note": "BT12/065#0 (RC: attack hits a vanguard, your opponent has a locked card: lock one) with 1013 (your "
                           "vanguard is Legion) instead of the clan vanguard",
                  "entries": {"steps[0].conditions[0]": COUNT}, "set": at("steps[0].conditions[0]", **cond(C_VG_LEGION))},
                 other("BT12/065", 0))},
    "BT17/046": {
        0: fr("BT08/061#0", sel=S_LOCKED(), eff=[E_STAY_LOCKED],
              note="BT08/061#0 (RC: attack hits a vanguard): one of your opponent's locked cards (0x10065, DZ-BT06/FFR18#1's select) "
                   "stays locked in their next end phase (action 906, engine bt17.c)")},
    "BT17/047": {
        0: fr("BT01/034#0", event=2, flags=0, conds=[C_VGL, locked(2)], clear=["steps[0].costs[0]"],
              sets={"steps[0].selects[0].filter_value": 12709},
              note="BT01/034#0 (search your deck for a named card, reveal, hand, shuffle) on event 2 (placed on RC), 1013 and kind 7 "
                   "on 0x10065 >= 2 (your opponent's locked cards): Star-vader, Blaster Joker")},
    "BT17/048": {
        0: fr(RC_EVENT_POWER, event=30, sel=S_LOCKED(), eff=[E_STAY_LOCKED],
              note="D-LBT01/053#0's RC frame on event 30: one of your opponent's locked cards stays locked (action 906)")},
    "BT17/049": {
        1: fr(RC_EVENT_POWER, event=30, flags="0x10000", cost=[SOUL_THIS], conds=[C_VGL], sel=S_LOCKED(2), eff=[E_STAY_LOCKED],
              note="D-LBT01/053#0's RC frame on event 30 [put this unit into your soul] (may pay), 1013: up to two of your "
                   "opponent's locked cards stay locked (action 906)")},
    "BT17/050": {
        1: merge({"_note": "BT12/033#1 (ACT RC [CB1 & soul]: your opponent has a locked card: lock one) with 1013 instead of the clan "
                           "vanguard, a front row rear-guard (0x3000f), and step 2 = D-SS04/001#1's lock step on the back row (0x30010)",
                  "steps": {"2": "D-SS04/001#1:0"}, "clear": ["steps[2].costs[0]", "steps[2].costs[1]"],
                  "entries": {"steps[1].conditions[0]": COUNT},
                  "set": {"steps": 3, **at("steps[1].conditions[0]", **cond(C_VG_LEGION)), "steps[1].selects[0].zone": "0x3000f",
                          "steps[2].selects[0].zone": "0x30010"}},
                 other("BT12/033", 1))},
    "BT17/118": {
        0: fr("BT06/089#0", circle=2, conds=[locked(2)], note="BT06/089#0 (attacks, kind 7 count, +3000 EOB) on RC: two or more of "
              "your opponent's cards are locked (0x10065)")},
    "BT17/120": {0: "COPY 118#0"},
    "BT17/122": {
        0: fr("BT02/015#0", event=590, flags="0x10001", cost=[DISC()], conds=[vg_part(STAR_VADER)], eff=[E_DRAW],
              note="BT02/015#0's RC frame on event 590 (your opponent's rear-guard locked by your effect, as BT12/063) [discard a "
                   "card] (may pay, once per turn), a Star-vader vanguard: draw")},
    "BT17/124": {
        0: fr(INTERCEPT_SHIELD, event=6, conds=[locked(2)], sets={"steps[0].effects[0].amount": 10000},
              note="BT02/056#0 (shield +N until end of that battle) on event 6 (placed on GC), kind 7 on 0x10065 >= 2: +10000")},
    "BT17/126": {
        1: fr(BOOST_VG, flags="0x10000", cost=[SB(1)], clear=["steps[0].conditions[0]"],
              sets={**at("triggers[0]", **NOF), "steps[0].effects[0].amount": 3000},
              note="BT05/056#0 (RC: boosts a vanguard, event 41) without the clan, [SB1] (may pay): the boosted unit +3000 EOB")},
    "BT17/129": {
        0: merge({"_note": "BT13/081#0 ([CB1 & soul] an opponent's locked card is unlocked in their end phase: lock it again) without "
                           "the clan-vanguard condition",
                  "entries": {"steps[0].conditions[0]": COUNT}, "set": at("steps[0].conditions[0]", **cond(1062))},
                 other("BT13/081", 0))},
    "TD17/001": {
        1: two_locks(fr(VC_RETIRE, event=483, note="BT01/033#1's VC frame on event 483 (this unit Legion); steps = D-SS04/001#1's lock "
                        "step twice: a front row (0x3000f) and a back row (0x30010) rear-guard (TD11/001's form)"))},
    "TD17/005": {
        0: fr(PLACED_OTHER, flags=0, conds=[vg_part(STAR_VADER), C_ANYLOCK], sel=S_LOCK(), eff=[E_LOCK], clear=["steps[0].costs[0]"],
              note="BT04/013#0 frame (placed on RC), a Star-vader vanguard and kind 162 (your opponent has a locked card): one of "
                   "your opponent's rear-guards locked")},
    "TD17/009": {
        0: fr(PLACED_OTHER, flags="0x10000", cost=[DISC()], conds=[locked(2)], eff=[E_DRAW], clear=["steps[0].selects[0]"],
              note="BT04/013#0 frame (placed on RC) [discard a card] (may pay), kind 7 on 0x10065 >= 2: draw")},
    "TD17/013": {
        1: fr(BOOST_VG, event=7, conds=[locked(2)], sets={"steps[0].effects[0].amount": 3000},
              note="BT05/056#0 on event 7 (this unit boosts), kind 7 on 0x10065 >= 2: the boosted unit +3000 EOB")},

    # ---- Neo Nectar ----
    "BT17/010": {
        1: fr("D-BT08/088#0", circle=1, conds=[C_TURN],
              eff=[("D-BT08/088#0:steps[0].effects[0]", {"target": "0x10001", "target_filters": 1, "target_filter": 2,
                                                          "target_filter_value": MUSKETEER, "amount": 3000})],
              note="D-BT08/088#0 (CONT: during your turn, condition, +N) on VC with 1066 (your vanguard performed Legion this turn): "
                   "all of your Musketeer units (0x10001, part 167) +3000"),
        2: musk_look(fr(ACT_POWER, circle=1, flags=1, cost=[RET_OWN(**PART(MUSKETEER))], clear=["steps[0].effects[0]"],
                        note="FC02/027#1's form without the soul blast, once per turn: [retire a Musketeer rear-guard] look at five, up "
                             "to one Musketeer to RC, shuffle"), 1, 5, "0x10002")},
    "BT17/025": {
        1: musk_look(fr(ACT_POWER, circle=1, flags=1, cost=[CB(1), BOTTOM_DROP(5, MUSKETEER)], conds=[C_LEGION], clear=["steps[0].effects[0]"],
                        note="FC02/027#1's form, once per turn: [CB1 & five Musketeer normal units from your drop zone to the deck "
                             "bottom (cost 0xb on 0x60001, BT13/042)], 1006: look at four, up to two Musketeers to RC, shuffle"),
                     1, 4, "0x20002")},
    "BT17/054": {
        0: musk_look(fr(PLACED_OTHER, flags="0x10000", cost=[RET_OWN(zone="0x30006", **PART(MUSKETEER))], conds=[C_VGL],
                        clear=["steps[0].selects[0]", "steps[0].effects[0]"],
                        note="BT04/013#0 frame (placed on RC) [retire another Musketeer rear-guard (0x30006)] (may pay), 1013; then "
                             "FC02/027#1's steps: look at four, up to one Musketeer to RC, shuffle"), 1, 4, "0x10002")},
    "BT17/055": {
        0: fr(ATTACK_VG, circle=2, flags="0x10000", cost=[BOTTOM_DROP(3, MUSKETEER)], conds=[C_TURN], eff=[E_DRAW],
              note="BT04/018#1 on RC [three Musketeer normal units from your drop zone to the deck bottom] (may pay), 1066 (your "
                   "vanguard performed Legion this turn): draw")},
    "BT17/056": {
        0: musk_look(fr(PLACED_OTHER, flags="0x10000", cost=[CB(1, **PART(MUSKETEER))], sel=S_OWN(), clear=["steps[0].effects[0]"],
                        note="BT04/013#0 frame (placed on RC) [CB1 of Musketeer cards] (may pay): one of your rear-guards chosen; then "
                             "look at four, up to one card with the same name as that unit (zone low 0x1f) to RC, shuffle",
                        close="exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 0x1f (0x1400b60fe) takes the LIVE card of the last record chosen in select 0 and adds a same-name criterion to the query, whatever the zone high; the choice is in an earlier step, as the exe needs"),
                     1, 4, "0x10002", zone="0x1a001f", part=None)},
    "BT17/139": {
        0: fr("BT06/089#0", conds=[(7, {"zone": "0x10055", "count": 1, "count_compare": 1})],
              note="BT06/089#0 (VC/RC: attacks, kind 7 count, +3000 EOB): another of your units has this card's name (zone low 0x55, exe: not this card)")},
    "BT17/142": {
        0: fr(PLACED_OTHER, flags="0x10000", cost=[SB(2)], sel=(TWO_FACE_UP, {}), eff=[E_FACE],
              note="BT04/013#0 frame (placed on RC) [SB2] (may pay): up to two damage cards face up (BT09/011#0's select)")},
    "BT17/143": {
        1: musk_look(fr("BT01/034#0", flags="0x10000", conds=[C_VGL], clear=["steps[0].selects[0]", "steps[0].effects[0]", "steps[0].effects[1]"],
                        note="BT01/034#0 ([CB1] when this is put into the drop zone from RC, event 144) (may pay), 1013; then look at "
                             "four, up to one Musketeer to RC, shuffle"), 1, 4, "0x10002")},

    # ---- Nova Grappler ----
    "BT17/004": {
        1: fr(ATTACK_VG, conds=[C_LEGION, (7, {"zone": "0x10004", "count": 4, "count_compare": 1})], eff=[E_CRIT_EOB],
              note="BT04/018#1 with 1006 and kind 7 on 0x10004 (your REST units, zone low 4 as DZ-BT01/041#0) >= 4: +1 critical EOB",
              close="exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 4 sets query flag +0x5ff, which query_flag_checks tests with card_is_rest (0x14011d253), as low 5 does with card_is_stand"),
        2: fr(VC_RETIRE, event=14, conds=[col_other(RAIZER)], sel=S_OWN(), eff=[E_STAND],
              note="BT01/033#1's VC frame on event 14 (attack hits a vanguard), another Raizer in this unit's column (kind 7 on "
                   "0x1000b, part 415): one of your rear-guards STAND")},
    "BT17/017": {
        1: fr(ATTACK_VG, flags="0x10000", cost=[CB(2)], conds=[C_LEGION],
              sel=S_OWN(2, zone="0x30007", filters=1, filter=900, filter_value=1), eff=[E_STAND],
              note="BT04/018#1 [CB2] (may pay), 1006: up to two of your front row rear-guards (0x30007) with a unit behind "
                   "them (filter 900, engine 10.6.135 bt17.c; until 0.1.6 any front-row rear-guard) STAND")},
    "BT17/036": {
        0: fr(RC_EVENT_POWER, event=25, flags=1, conds=[C_TURN], eff=[(STAND_SELF, {}), E_SELF(5000)],
              note="D-LBT01/053#0's RC frame on event 25 (your vanguard attacks, D-BT01/026#0), 1066, once per turn: STAND this "
                   "unit, +5000 EOT")},
    "BT17/038": {
        1: fr(RC_EVENT_POWER, event=30, flags="0x10000", cost=[CB(1), SOUL_THIS], conds=[C_VGL], sel=S_OWN(2, **PART(RAIZER)), eff=[E_STAND],
              note="D-LBT01/053#0's RC frame on event 30 [CB1 & put this unit into your soul] (may pay), 1013: up to two of your "
                   "Raizer rear-guards STAND")},
    "BT17/090": {
        0: fr("D-BT08/088#0", circle="both", conds=[(5, {"zone": "0x1000b", **PART(RAIZER)})], sets={"steps[0].effects[0].amount": 2000},
              note="D-BT08/088#0 (CONT: during your turn, another unit in this unit's column, +N) on VC/RC with a Raizer (part 415) "
                   "instead of the grade, +2000")},
    "BT17/093": {
        0: fr("D-BT04/052#0", conds=[(5, {"zone": "0x1000b", **PART(RAIZER)})], sets=at("steps[0].effects[0]", action=298, amount=0),
              clear=["steps[0].conditions[1]"],
              note="D-BT04/052#0's CONT RC frame with kind 5 on 0x1000b (another Raizer in this unit's column): action 298 (cannot be "
                   "retired by card effects, DZ-BT01/051#0). The frame's second condition (no unit of your opponent in this "
                   "column) is cleared: until 0.1.5 it stayed in the row, so the protection was on only then (check_leftovers.py)")},
    "BT17/094": {
        0: fr("D-BT08/088#0", clear=["steps[0].conditions[0]"],
              sets=at("steps[0].effects[0]", target="0x1000b", target_filters=1, target_filter=2, target_filter_value=RAIZER, amount=2000),
              note="D-BT08/088#0 (CONT RC, during your turn) without the condition: your other Raizer units in this unit's column "
                   "(0x1000b, part 415) +2000")},
    "BT17/101": {
        0: fr(ACT_POWER, circle=2, cost=[SB(1), (THIS_BOTTOM, {})], eff=[E_DRAW, E_SHUFFLE],
              note="BT02/057#0's ACT on RC [SB1 & this unit to the deck bottom]: draw, shuffle")},

    # ---- Tachikaze ----
    "BT17/015": {
        1: fr(RC_EVENT_POWER, circle=1, flags=1, conds=[C_LEGION, C_BATTLE], eff=[E_SELF(5000), (CRIT_EOT, {})],
              sets=NAMES2_TRIGGERS(298, 12715, 12734, scope=1),   # card-fixer 2026-12-04: was event=298 + NAMES2 on triggers[0];
              # with_header(event=) zeroed pair 1 after the sets -> filters 0 + a lone pair 2 = any rear-guard into the drop fired it
              note="D-LBT01/053#0's frame on VC, event 298 (your rear-guard put into the drop zone during your turn, PR/0140) with "
                   "the card named Tyrannoquake or Tyrannobite (two trigger records, one name each), 1006 and 1067 (your battle "
                   "phase, engine bt17.c), once per turn: +5000 / +1 critical EOT")},
    "BT17/033": {
        1: fr("BT07/001#0", event=298, cost=[CB(1), SB(1)], conds=[C_LEGION, C_BATTLE], sets={**NO_LB, "steps[0].effects[0].target": "0x1b0000"},
              note="BT07/001#0 ([CB1] your rear-guard put into the drop zone: call that card to an open RC) without LB / clan (the call on the chosen card, 0x1b0000, as D-BT08/027#1), on "
                   "event 298 (during your turn) with [CB1 & SB1], 1006 and 1067 (your battle phase)")},
    "BT17/035": {
        0: fr(ATTACK_VG, circle=2, flags="0x10000", cost=[RET_OWN(zone="0x30006", **PART(ANCIENT_DRAGON))], conds=[C_VGL],
              eff=[E_SELF(5000, eot=False), E_GRANT_EOB(1)],
              note="BT04/018#1 on RC [retire another Ancient Dragon rear-guard (part 219)] (may pay), 1013: +5000 and hidden row #1 "
                   "until end of that battle")},
    "BT17/084": {
        1: fr("BT01/034#0", flags="0x10000", conds=[C_VGL], eff=[E_CALL],
              sets=at("steps[0].selects[0]", zone="0x500e0", **NOF, number="0x10002"),
              note="BT01/034#0 ([CB1] when this is put into the drop zone from RC: deck search, shuffle) (may pay), 1013: up to one "
                   "card with the same name as a unit on your VC (engine 10.6.137 zone low 0xE0: vanguard or Legion mate) called to RC",
              close="exact: zone low 0xE0 (approxfix.c) matches the vanguard's and the Legion mate's names")},
    "BT17/086": {0: other("BT11/037", 0)},
}

HIDDEN = {
    "BT17/005": [{"from": "BT08/087#0", "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"], "set": {"kind": 0, "flags": 0},
                  "_note": "hidden row #3 (granted by #2 until end of that battle): when this unit's attack hits, draw (BT13/070's form)"}],
    "BT17/039": [grant_hit(14)],
    "BT17/041": [{"from": "TD07/005#0", "steps": {"1": "BT02/048#0:1"}, "entries": {"steps[1].conditions[0]": COUNT},
                  "clear": ["steps[0].conditions[0]", "steps[0].conditions[1]"],
                  "set": {"kind": 0, "steps": 2, "circle_count": 1, "circle": 1, **at("steps[1].conditions[0]", **cond(C_VG_LEGION))},
                  "_note": "hidden row #1 (granted by #0): TD07/005#0 (attack hits a vanguard: draw) without its conditions; step 1 = "
                           "BT02/048#0's 'a damage card face up' with 1013 (your vanguard is Legion)"}],
    "BT17/053": [merge({"set": {"circle_count": 1, "circle": 2}}, grant_hit(14))],
    "BT17/011": [fr(VC_RETIRE, event=EV_COL_TURN, circle=2, flags="0x10000", cost=[CB(1)], sel=S_OPP("0x30012"), eff=[E_RETIRE],
                    sets={"kind": 0, "triggers[0].scope": 0},
                    note="hidden row #1 (granted by #0): BT01/033#1's frame on RC, event 71 + marker 0x110 (your opponent's rear-guard "
                         "in this unit's column put into the drop zone) [CB1] (may pay): one of your opponent's rear-guards in this "
                         "unit's column retired")],
    "BT17/032": [grant_hit(24)],
    "BT17/035": [fr(VC_RETIRE, circle=2, sel=S_FACE, eff=[E_FACE], sets={"kind": 0},
                    note="hidden row #1 (granted by #0 until end of that battle): when this unit's attack hits, a damage card face up")],
}
STATS = {}


def _fill():
    """Legion ACTs (the mate by name), the shared texts earlier sets already encode, and "COPY NNN#i"."""
    import re
    names, legion = {}, []
    for f in sorted((_Path(__file__).resolve().parent.parent / "cards").glob("*/*.json")):
        s = _json.loads(f.read_text(encoding="utf-8"))
        if "_printing_of" in s:
            continue
        names[s["name"]] = s["id"]
        for i, a in enumerate(s["abilities"]):
            m = re.match(r'\{ACT\}\{\{VC\}\}:\{i:55\} "([^"]+)"', a.get("text", ""))
            if m:
                legion.append((s["code"], i, m.group(1)))
    for code, i, mate in legion:
        HAND.setdefault(code, {})[i] = legion_act([names[mate]], [mate])
    same = {
        ("BT16/010", 2): "019#2 051#2 027#2 025#2 017#2 033#2", ("BT16/021", 1): "020#1 024#1 013#1 022#1 026#1 018#1 016#1",
        ("BT16/073", 0): "102#0 059#0 116#0 123#0 087#0", ("TD16/003", 1): "103#1 057#1 TD17/003#1 137#1 088#1",
        ("TD16/003", 2): "103#2 057#2 TD17/003#2 137#2 088#2", ("TD16/008", 0): "106#0 065#0 TD17/007#0 140#0 091#0 081#0",
        ("BT16/143", 0): "109#0 132#0 071#0 TD17/012#0 141#0 095#0 083#0", ("BT16/102", 0): "110#0 125#0 096#0",
        ("BT16/083", 1): "111#1 073#1 127#1 097#1", ("FC02/011", 1): "023#2 015#2", ("BT16/005", 2): "002#2",
        ("FC02/014", 1): "003#2", ("BT16/026", 1): "014#1", ("BT16/072", 0): "058#0 117#0", ("BT16/076", 0): "064#0 119#0",
        ("BT12/005", 1): "043#2", ("TD16/007", 0): "TD17/008#0", ("BT11/037", 0): "034#0",
    }
    for (src, k), targets in same.items():
        for t in targets.split():
            code, _, i = t.partition("#")
            HAND.setdefault(code if "/" in code else f"BT17/{code}", {})[int(i)] = other(src, k)
    for code, rows in HAND.items():
        for i, e in list(rows.items()):
            if isinstance(e, str) and e.startswith("COPY "):
                c, _, k = e[5:].partition("#")
                rows[i] = HAND[f"BT17/{c}"][int(k)]


_fill()
