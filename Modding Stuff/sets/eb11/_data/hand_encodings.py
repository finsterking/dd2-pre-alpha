"""Hand encodings for EB11 "Legion of Dragons & Blades ver.E" (English set: JP EB11 + BT17 + TD15 + MBT01 cards; Royal Paladin,
Gold Paladin, Narukami, Link Joker, Spike Brothers, Aqua Force) and EB11 "Divine Judgment of the Bluish Flames" (Gold Paladin),
both in mod vintage_eb11. Same format as sets/bt15/_data/hand_encodings.py; the Legion ACT is TD14's legion_act()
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
EXTRA_PARTS = {'Revenger': 218}
PART_JP = {'Witch': '魔女', 'Demon World Castle': '魔界城', 'Revenger': '撃退者'}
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
    """Id of EB11/NNN."""
    return 9500 + n


def td(n):
    """Id of EB11/NNN."""
    return 9500 + n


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



# ---- EB11 / EB12 shared helpers (2026-11-09) ----------------------------------------------------------------------
G0_OPP = dict(zone="0x3000e", grade=0, grade_compare=2)            # your opponent's grade 0 rear-guards (kind 7 count)


def opp_g0(n):
    """Condition: the number of grade 0 rear-guards your opponent has is n or more."""
    return cond(7, count=n, count_compare=1, **G0_OPP)


def opp_reveal_overcall(rcs, reveal, cost, conds=(), frame=None):
    """ACT VC [cost]: choose up to `rcs` of your opponent's RCs with a rear-guard, your opponent reveals the top `reveal`,
    MUST choose grade 0 cards up to that number and calls them OVER those RCs (the call retires the old rear-guard), shuffle.
    card-fixer 2026-12-06 (user bug, was: retire first, look, 'may' call to any RC): the author's G-FC02/028 / PR/0209 shape
    (action 8 reveal, action 174 stores the chosen in slot `amount` (exe case 174 0x1402f59f3 clears that slot first), select
    place 20 + N = 'the RC of the unit in slot N' (his place_hook), chooser 1 = the opponent, mandatory); the 2nd circle: a
    2nd 174 (slot 1) on zone 0x3F = slot 0 minus the moved card (store_card_mode_check mode 2), then place 21. Each call step
    needs a stored unit still there (kind 7 on 0x3F >= 1), so no call lands on an open RC."""
    store, chosen, call = "D-BT08/023#1:steps[0].effects[0]", "D-BT08/023#1:steps[1].conditions[0]", "D-BT02/045#0:2"
    calls = [1] if rcs == 1 else [1, 3]
    entries = {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": store, "steps[0].effects[1]": "D-BT02/045#0:steps[1].effects[0]"}
    # "choose one" is not optional (chooser 0, as G-FC02/028); "up to two" is (0x100)
    s = {"circle_count": 1, "circle": 1, **at("steps[0].selects[0]", number=f"0x{rcs}0001", chooser=256 if rcs > 1 else 0),
         **at("steps[0].effects[0]", target="0x1b0000", amount=0),
         **at("steps[0].effects[1]", action=8, target="0x19000e", target_number=reveal)}
    clear = []
    for n, k in enumerate(calls):
        entries[f"steps[{k}].conditions[0]"] = chosen
        s.update(at(f"steps[{k}].conditions[0]", count=1))
        s.update(at(f"steps[{k}].selects[0]", zone="0x1e0000", filters=1, filter=22, filter_value=0, grade=0, grade_compare=0,
                    place=20 + n, number="0x10002", chooser=1))
        clear.append(f"steps[{k}].effects[1]")          # D-BT02/045's shuffle: once, in the last step
    if rcs > 1:
        entries.update({"steps[2].conditions[0]": chosen, "steps[2].effects[0]": store})
        s.update({**at("steps[2].conditions[0]", count=1), **at("steps[2].effects[0]", target="0x3f0000", amount=1)})
    last = calls[-1] + 1
    entries[f"steps[{last}].effects[0]"] = "D-BT02/045#0:steps[2].effects[1]"
    s.update({"steps": last + 1, f"steps[{last}].effects[0].target": 14})
    enc = {"from": frame or ACT_POWER, "steps": {str(k): call for k in calls}, "entries": entries, "clear": clear, "set": s,
           "_note": f"BT02/057#0's ACT VC frame: choose up to {rcs} of your opponent's rear-guards (action 174 slot 0), your "
                    f"opponent reveals the top {reveal} (action 8), must choose a grade 0 (chooser 1) and calls it over the "
                    f"chosen RC (place 20" + (", then 174 slot 1 on 0x3F + place 21" if rcs > 1 else "") + "), shuffle",
           "_close": "exact (the author's G-FC02/028 shape)"}
    return with_header(enc, cost=cost, conds=conds)


def opp_drop_calls(cost, conds):
    """Placed on RC [cost] (conditions), may pay: choose one of your opponent's rear-guards (retired), your opponent chooses a
    grade 0 card from their drop zone (chooser 1 on 0x6000e) and calls it (D-SS09/001#0's step 1: 'your opponent calls')."""
    enc = {"from": PLACED_OTHER, "steps": {"1": "D-SS09/001#0:1"},
           # card-fixer 2026-12-06 (text check test_text_call_shape): "calls it to that RC" = over the chosen rear-guard: action
           # 174 stores it (slot 0), the call lands on place 20 (his place_hook: that unit's RC) while it is still there
           "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": "D-BT08/023#1:steps[0].effects[0]",
                       "steps[1].conditions[0]": "D-BT08/023#1:steps[1].conditions[0]"},
           "clear": ["steps[1].effects[1]"],
           "set": {"steps": 2, **MAY, **at("steps[0].selects[0]", number="0x10001", chooser=0),   # "choose one": not optional
                   **at("steps[0].effects[0]", target="0x1b0000", amount=0), "steps[1].conditions[0].count": 1,
                   "steps[1].selects[0].place": 20,
                   **at("steps[1].selects[0]", zone="0x60009", grade=0, grade_compare=2,   # chooser 1 flips the query to the chooser: low 9 (grade compare) = THEIR own drop zone, as retail D-BT08/034 (0x60001 chooser 1); 0x11 was MY drop zone
                        number="0x10002", chooser=1,   # mode 2 = call
                        filters=0, filter=0, filter_value=0)},
           "_note": "BT04/013#0 frame (placed on RC) [cost] (may pay): one of your opponent's rear-guards chosen (action 174); step 1 = "
                    "D-SS09/001#0's 'your opponent calls that card' step on your opponent's drop zone, grade 0, chooser 1 "
                    "(the opponent chooses the card; it is called over the chosen rear-guard, place 20). Zone 0x60009: a "
                    "chooser-1 select reads its zone from the chooser's side (retail D-BT08/034 0x60001 chooser 1), so low 9 "
                    "(grade compare) is the opponent's own drop zone",
           "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): a chooser-1 select reads its zone from the chooser's side (retail D-BT08/034 'your opponent chooses three cards from their drop' = 0x60001 chooser 1; D-BT06/045 0x11000e = your Prison), so their grade 0 cards are zone 0x60009; the call by the chooser is D-SS09/001#0's step; over the chosen rear-guard (174 + place 20, the shape of G-FC02/028)"}
    return with_header(enc, cost=cost, conds=conds)


def soul_to_drop_vg_power(part, amount=5000):
    """When this card is put into the drop zone from your soul (event 193, this card): choose one of your vanguards with <part>,
    +N until end of turn (D-BT08/027#1's event, BT04/013#0's frame)."""
    return {"from": PLACED_OTHER, "entries": {"steps[0].effects[0]": CHOSEN_POWER}, "clear": ["steps[0].costs[0]"],
            "set": {"flags": 0, **at("triggers[0]", event=193, scope=1, filters=0, filter=0, filter_value=0),
                    **at("steps[0].selects[0]", zone="0x20001", filters=1, filter=2, filter_value=part, number="0x10001",
                         chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", amount=amount, duration=1)},
            "_note": f"BT04/013#0 frame on event 193 (this card put into the drop zone from your soul, D-BT08/027#1's trigger): "
                     f"one of your vanguards with part {part} +{amount} EOT"}


def drop_to_soul(part, n=3):
    """Placed on RC: choose up to N cards with <part> from your drop zone, put them into your soul."""
    return {"from": PLACED_OTHER, "entries": {"steps[0].selects[0]": DROP_SELECT, "steps[0].effects[0]": TO_SOUL_ALL},
            "clear": ["steps[0].costs[0]"],
            "set": {"flags": 0, **at("steps[0].selects[0]", filters=1, filter=2, filter_value=part, number=f"0x{n}0001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=22, target_filters=0, target_filter=0, target_filter_value=0)},
            "_note": f"BT04/013#0 frame (placed on RC, no cost): up to {n} cards with part {part} from your drop zone (BT06/028#0's "
                     f"select) into your soul (action 22 on the chosen cards)"}


def steps_set(k, prefix, **vals):
    return at(f"steps[{k}].{prefix}", **vals)

SHADOW_PALADIN, WITCH, REVENGER, DEMON_WORLD_CASTLE = 5, 410, 218, 411   # 410 / 411 new (new_name_parts.json), 218 = Revenger
HAND = {
    # ---- Shadow Paladin: Witches (the opponent's grade 0 rear-guards) and Revengers ----
    "EB11/001": {
        0: legion_act([cid(11)], ["Witch of Reality, Femme"]),
        1: opp_reveal_overcall(2, 10, [CB(2)], conds=[(C_THIS_LEGION, {})]),
        2: {"from": ACT_POWER, "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, "steps[0].conditions[0]": COUNT,
                                           "steps[0].effects[0]": DRAW},
            "set": {**ONCE, "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[0]", zone="0x3002e", filters=0, filter=0, filter_value=0, cost="0x10007"),
                    **at("steps[0].conditions[0]", **opp_g0(2)), "steps[0].effects[0].amount": 2},
            "_note": "BT02/057#0's ACT VC frame: [retire one of your rear-guards with the same name as your vanguard (zone low 0x2E, "
                     "exe 'the same name as your vanguard')], your opponent has two or more grade 0 rear-guards: draw two; once per turn",
            "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): zone low 0x2E (same name as your vanguard) is a selector qualifier and every cost type takes its candidates from the cost selector (cost_req_candidates 0x1402dcd80); the exe selector check reads the row as written"}},
    "EB11/002": {
        0: legion_act([cid(3)], ['Blaster Dark Revenger "Abyss"']),
        1: {"from": "EB03/002#0", "entries": {"steps[0].conditions[0]": COUNT}, "clear": ["steps[0].effects[1]"],
            "set": {**NO_LB, **MAY_ONCE, **at("steps[0].costs[1]", filter=2, filter_value=REVENGER),
                    **at("steps[0].conditions[0]", **cond(C_LEGION_TURN)), "steps[0].effects[0].target": "0x20001"},
            "_note": "EB03/002#0 (VC: end of the battle this attacked a vanguard, event 123, [CB2 & retire three], may pay) without LB, "
                     "the retire cost on Revenger cards (part 218), condition 1066 (this vanguard performed Legion this turn): STAND "
                     "all of your vanguards (action 17 on 0x20001); once per turn whether or not paid (flags 0x10001)"},
        2: {"from": ATTACK_VG, "_note": "BT04/018#1 as printed (VC: attacks a vanguard, +2000 EOB)"}},
    "EB11/003": {0: {"from": "PR/0047#0", "entries": {"steps[0].conditions[0]": VG_PART},
                     "set": {**MAY, **at("triggers[0]", event=2), **at("triggers[1]", join=0, event=0), "steps[0].costs[0].cost": CB1,
                             "steps[0].conditions[0].filter_value": REVENGER},
                     "_note": "PR/0047#0 (placed: [CB2] clan vanguard, retire an opponent's grade 1 or less rear-guard) on RC only "
                              "(event 2) with [CB1] (may pay) and a vanguard with Revenger (part 218)"}},
    "EB11/004": {
        0: legion_act([cid(6)], ["Inspection Witch, Deirdre"]),
        1: {"from": ATTACK_VG, "steps": {str(k): "BT04/018#1:0" for k in range(1, 5)},
            "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, **{f"steps[{k}].conditions[0]": COUNT for k in range(5)}},
            "set": {"steps": 5, **MAY, **at("triggers[0]", event=483, filters=0, filter=0, filter_value=0),
                    **at("steps[0].costs[0]", zone="0x30001", cost="0x10007", **PART(WITCH)),
                    **{kk: vv for k in range(5) for kk, vv in steps_set(k, "conditions[0]", **opp_g0(k + 1)).items()},
                    **{kk: vv for k in range(5) for kk, vv in steps_set(k, "effects[0]", target="0x2000e", amount=-5000, duration=1).items()}},
            "_note": "BT04/018#1's VC frame on event 483 (this unit performed Legion) with [retire one of your Witch rear-guards (part 410)] "
                     "(may pay): five steps, step k needs k+1 opponent's grade 0 rear-guards and gives their vanguards (0x2000e) -5000 EOT, "
                     "so -5000 per grade 0 rear-guard (at most five)",
            "_close": "APPROX: every opponent's vanguard (the Legion mate too) instead of one chosen; the game's per-count action 380 "
                      "(BT08/002#0) counts your own rear-guards, so steps are used"},
        2: opp_reveal_overcall(1, 5, [CB(2)])},
    "EB11/005": {
        0: legion_act([cid(7)], ["Fighting Spirit Revenger, Macart"]),
        1: {"from": "PR/0043#0", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": CRIT_EOB},
            "set": {**MAY, "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    **at("steps[0].costs[0]", zone="0x30001", filters=0, filter=0, filter_value=0),
                    **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].effects[0]", target="0x210000", amount=1, duration=2)},
            "_note": "PR/0043#0 (VC/RC [retire another of your rear-guards] attacks: +N EOB) on VC, event 12 (attacks a vanguard), any of your "
                     "rear-guards as the cost, condition 1006 (this unit is Legion), may pay: +1 critical until end of that battle"},
        2: middle_column_attack()},
    "EB11/006": {0: opp_drop_calls([SB(1)], [(VG_PART, {"filter_value": WITCH})])},
    "EB11/007": {0: deck_call_on(EV_VG_LEGION, None, PART(REVENGER), "up to one grade 1 or less Revenger (part 218) called at REST "
                                 "(action 29)", grade=(1, 2), extra={"steps[0].effects[0].action": 29})},
    "EB11/008": {1: quintet_any()},
    "EB11/009": {0: {"from": "BT09/009#0", "entries": {"steps[0].costs[1]": RETIRE_OWN_COST, "steps[0].effects[0]": RETIRE},
                     "set": {**MAY, "steps[0].costs[0].cost": CB2,
                             **at("steps[0].costs[1]", zone="0x30001", filters=1, filter=16, filter_value=SHADOW_PALADIN, cost="0x20007"),
                             **at("steps[0].selects[0]", zone="0x300e1", number="0x10001", chooser=256),
                             **at("steps[0].effects[0]", target="0x1b0000")},
                     "_note": "BT09/009#0 (VC LB4: beginning of the guard step of the battle this unit was attacked, event 345, may pay) with "
                              "[CB2 & retire two of your Shadow Paladin rear-guards]: one of your opponent's rear-guards retired that is not "
                              "attacking or boosting (zone 0x300e1, approxfix.c)",
                     "_close": "exact for 'not attacking or boosting' (engine 10.6.137 zone low 0xE1: not the attacker, a booster or an "
                               "attacked unit); the printed "
                               "{ACT} is the card's misprint, the row is the AUTO the real card has"}},
    "EB11/010": {0: {"from": ACT_POWER, "steps": {"0": "BT04/002#0:0"}, "entries": {"steps[0].costs[1]": RETIRE_OWN_COST},
                     "clear": ["steps[0].conditions[0]"],
                     "set": {**LB4, **ONCE, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
                             **at("steps[0].costs[1]", zone="0x30001", cost="0x20007", **PART(DEMON_WORLD_CASTLE)),
                             **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0, grade=2, grade_compare=2, number="0x30002", place=0)},
                     "_note": "BT02/057#0's ACT VC frame (LB4) with BT04/002#0's step: [CB2 & retire two Demon World Castle rear-guards "
                              "(part 411)], up to three grade 2 or less cards from the deck called to separate RCs (place 0 as retail EB02/001: a "
                              "card may go over a rear-guard; 2026-11-15, was place 1 = open RCs only), shuffle; once per turn"}},
    "EB11/014": {0: opp_drop_calls([SB(1)], [(VG_PART, {"filter_value": WITCH})])},
    "EB11/015": {0: {"from": "BT07/006#0", "clear": ["steps[0].conditions[1]"],
                     "set": at("steps[0].conditions[0]", **opp_g0(2)),
                     "_note": "BT07/006#0 (placed on RC [discard a card], conditions, may pay: draw) with the condition 'your opponent "
                              "has two or more grade 0 rear-guards' (kind 7 on 0x3000e, grade 0 or less)"}},
    "EB11/016": {1: {"from": "BT05/016#1", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": CALL_REST},
                     "set": {**at("triggers[0]", event=30, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             **at("steps[0].selects[0]", zone="0x50009", filters=0, filter=0, filter_value=0, grade=0, grade_compare=2,
                                  number="0x20002", place=0),
                             **at("steps[0].effects[0]", target="0x1b0000", action=29)},
                     "_note": "BT05/016#1 (Wingal Brave: [put this unit into your soul] when an attack hits during the battle this boosted, "
                              "may pay: deck search) on event 30 (hits a vanguard in the battle this boosted, no boosted-unit filter), "
                              "condition 1093 (your vanguard is Legion): up to two grade 0 cards called to separate RCs at REST (29; place 0 as retail BT05/022#0, 2026-11-15: was "
                              "place 1 = open RCs only), shuffle"}},
    "EB11/017": {0: legion_act([cid(19)], ["Comet Witch, Serva"]), 1: vc_legion_attack(5000), 2: rc_attack_vg(2000)},
    "EB11/020": {0: {"from": "BT03/019#0", "set": at("steps[0].conditions[0]", grade=0, grade_compare=2, count=2, count_compare=1),
                     "_note": "BT03/019#0 (VC/RC: attacks, the opponent's rear-guards counted (kind 7 on 0x3000e), +3000 EOB) counting "
                              "their grade 0 rear-guards, two or more"}},
    "EB11/024": {0: {"from": "BT06/063#0", "set": {"triggers[0].event": 12, "steps[0].conditions[0].zone": "0x10001"},
                     "_note": "BT06/063#0 (VC/RC: attacks, kind 43 compare 4 = fewer cards in hand than your opponent, +3000 EOB) on "
                              "event 12 (attacks a vanguard) with zone 0x10001: fewer units than your opponent",
                     "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): kind 43 compares your count with your opponent's over the same query (exe condition case), any zone; the exe condition check reads the row as written"}},
    "EB11/026": {0: {"from": PLACED_OTHER,
                     "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, "steps[0].conditions[0]": VG_PART, "steps[0].conditions[1]": COUNT,
                                 "steps[0].conditions[2]": COUNT},
                     "set": {**MAY, **at("steps[0].costs[0]", zone="0x30006", cost="0x10007", **PART(WITCH)),
                             "steps[0].conditions[0].filter_value": WITCH, **at("steps[0].conditions[1]", **cond(C_VG_LEGION)),
                             **at("steps[0].conditions[2]", **opp_g0(2)),
                             **at("steps[0].selects[0]", zone="0x2000e", filters=0, filter=0, filter_value=0, number="0x10001", chooser=256),
                             "steps[0].effects[0].amount": -5000},
                     "_note": "BT04/013#0 frame (placed on RC) with [retire another of your Witch rear-guards (0x30006, part 410)] (may pay), "
                              "a vanguard with Witch, condition 1093 (it is Legion), two or more opponent's grade 0 rear-guards: one of "
                              "your opponent's vanguards -5000 EOT"}},
    "EB11/027": {0: {"from": "BT04/045#0", "set": {"triggers[0].filter_value": cid(3)},
                     "_note": "BT04/045#0 (boosts a unit named Blaster Dark: +4000 EOB) naming Blaster Dark Revenger \"Abyss\" (filter 1 "
                              "matches by name, so the LR / SP prints count); 'the same column' is what boosting means"}},
    "EB11/035": {0: {"from": "BT01/059#0",
                     "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].conditions[1]": COUNT, "steps[0].effects[1]": SC},
                     "set": {"steps[0].conditions[0].filter_value": WITCH, **at("steps[0].conditions[1]", **opp_g0(2)),
                             "steps[0].effects_count": 2, "steps[0].effects[1].amount": 1, "steps[0].selects[0].chooser": 256},
                     "_note": "BT01/059#0 (placed on RC, clan vanguard: a face down damage card face up, action 128) with a Witch vanguard "
                              "and two or more opponent's grade 0 rear-guards, plus SC1"}},
}

HIDDEN = {
}


STATS = {}      # per-card stat overrides (none)

# card-fixer 2026-12-03 (vgsim lead 2 grade-low guard): the exe reads a selector's grade / grade_compare only through some
# zone lows (zone_low_qualifiers 0x1400b5f50: 9, 0x11, 0x1B ...); with low 0 / 1 / 6 / 0xE the grade test is dropped.
# "grade 0 rear-guards your opponent has" counted every rear-guard: low 0x11 = opponent's + grade (retail BT02/064#0: 0x30011, grade 0, compare 5)
for _c, _i, _conds in (("EB11/001", 2, ["steps[0].conditions[0]"]), ("EB11/004", 1, [f"steps[{_s}].conditions[0]" for _s in range(5)]),
                       ("EB11/015", 0, ["steps[0].conditions[0]"]), ("EB11/020", 0, ["steps[0].conditions[0]"]),
                       ("EB11/026", 0, ["steps[0].conditions[2]"]), ("EB11/035", 0, ["steps[0].conditions[1]"])):
    _e = HAND[_c][_i]
    HAND[_c][_i] = {**_e, "set": {**_e.get("set", {}), **{_p + _k: _v for _p in _conds for _k, _v in ((".zone", "0x30011"), (".grade", 0), (".grade_compare", 5))}}}
