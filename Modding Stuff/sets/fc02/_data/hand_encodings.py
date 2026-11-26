"""Hand encodings for FC02 "Fighters Collection 2014" (vintage; 28 new cards of 22 clans + 7 SP prints of retail cards), mod
vintage_fc02, built 2026-11-07 for vgsim checks only (not installed). Same format as sets/bt16/_data/hand_encodings.py, whose
helpers are copied below; BT16's facts list applies. FC02/028 uses condition 1066 of engine 10.6.95 (BT16, not installed).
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
EV_HAND_GC = 910                                       # engine 10.6.100 otherev.c: your unit placed on GC from your hand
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
    """Id of FC02/NNN."""
    return 30000 + n   # 18000 + n until 2026-11-13 (donor DZ-LBT02.3.0 took 18001-18141)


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
    if grade:
        sel.update(filters=0, filter=0, filter_value=0, grade=grade[0], grade_compare=grade[1])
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


DUO, BEAST_TAMER, DAIKAISER_NAME = 407, 408, 409
DIMENSIONAL_ROBO, DUDLEY, MUSKETEER, JEWEL_KNIGHT, ERADICATOR, BLAU, ANCIENT_DRAGON, REVENGER, REVERSE_MARK = \
    127, 163, 167, 192, 194, 260, 219, 218, 273
EXTRA_PARTS = {"Seeker": SEEKER, "Blau": BLAU, "Ancient Dragon": ANCIENT_DRAGON, "Revenger": REVENGER, "Я": REVERSE_MARK}
PART_JP = {"Seeker": "探索者", "Blau": "ブラウ", "Ancient Dragon": "古代竜", "Revenger": "撃退者", "Я": "Я", "Duo": "Duo",
           "Beast Tamer": "ビーストテイマー", "Super Dimensional Robo, Daikaiser": "超次元ロボ ダイカイザー"}
NAME_PARTS_NEW = {"Duo": DUO, "Beast Tamer": BEAST_TAMER, "Super Dimensional Robo, Daikaiser": DAIKAISER_NAME}
LOCRINUS, LISEI, GREAT_DAIKAISER, HELLM = cid(28), cid(29), cid(3), cid(8)
OTT, AQUA, KAGERO = 3, 22, 8
RIDE_FROM_RC = "DZ-LBT01/056#1"                        # ACT RC [soul this]: search a named card, ride it as STAND, shuffle
SAME_NAME_SEL = "D-BT01/046#0:steps[1].selects[0]"     # (looked cards) select; zone / number set per use


def cond_only(step, kind):
    return at(f"steps[{step}]", conditions_count=1) | at(f"steps[{step}].conditions[0]", kind=kind, zone=0, filters=0, filter=0,
                                                          filter_value=0, count=0, count_compare=0)


def ride_search(cost, filt, what, power=0, lb=False, vg_cond=None):
    """ACT [cost] search the deck for a card (filt), ride it as STAND, shuffle (DZ-LBT01/056#1's step 0)."""
    sets = {"steps": 1, **at("steps[0].selects[0]", **filt), **(LB4 if lb else {})}
    entries = {}
    clear = ["steps[1].conditions[0]", "steps[1].conditions[1]", "steps[1].effects[0]"]
    if vg_cond is None:
        clear.append("steps[0].conditions[0]")
    else:
        sets.update(at("steps[0].conditions[0]", **vg_cond))
    for k, (ref, vals) in enumerate(cost):
        entries[f"steps[0].costs[{k}]"] = ref
        sets.update(at(f"steps[0].costs[{k}]", **vals))
    if power:
        entries["steps[0].effects[2]"] = POWER_EOT
        sets.update(at("steps[0].effects[2]", target="0x3b0000", amount=power, duration=1))
    return {"from": RIDE_FROM_RC, "entries": entries, "clear": clear, "set": sets,
            "_note": f"DZ-LBT01/056#1 (ACT [cost]: search a card, ride it as STAND = action 132, shuffle): {what}"}


HAND = {
    # ---- Royal Paladin ----
    "FC02/001": {
        0: legion_act([LOCRINUS], ["Combined Strength Seeker, Locrinus"]),
        1: {"from": ATTACK_VG,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": COUNT,
                        "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]", "steps[0].effects[0]": CHOSEN_POWER},
            "set": {**MAY, **at("steps[0].costs[0]", cost=CB1, **PART(SEEKER)), **at("steps[0].conditions[0]", **cond(C_THIS_LEGION)),
                    **at("steps[0].selects[0]", zone="0x10007", **PART(SEEKER), number="0x40001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", amount=3000, duration=1)},
            "_note": "BT04/018#1 (VC: attacks a vanguard) with [CB1 of Seeker cards] (may pay), condition 1006: up to four front row "
                     "units with Seeker (zone 0x10007) +3000 EOT"},
        2: deck_call_on(1, [CB(1, **PART(SEEKER))], {"filters": 1, "filter": 1, "filter_value": LOCRINUS},
                        "[CB1 of Seeker cards] (may pay), up to one Combined Strength Seeker, Locrinus called", circle=None)},
    "FC02/004": {0: merge({"set": LB4}, deck_call_on(58, [CB(1)], PART(JEWEL_KNIGHT), "LB4 beginning of your main phase, [CB1] "
                                                     "(may pay), three or less rear-guards: up to one Jewel Knight (part 192) called",
                                                     circle=1, conds=[(7, {"zone": "0x30001", "count": 3, "count_compare": 2})]))},
    "FC02/028": {0: merge(rc_attack_vg(4000), {"entries": {"steps[0].conditions[0]": COUNT},
                                              "set": at("steps[0].conditions[0]", **cond(C_LEGION_TURN)),
                                              "_close": "needs engine 10.6.95 (condition 1066, BT16's legion.c; not installed)"})},
    # ---- Narukami ----
    "FC02/002": {
        0: legion_act([LISEI], ["Military Brawler, Lisei"]),
        1: {"from": VC_RETIRE, "steps": {"1": "BT01/059#0:0"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": OPP_CHOOSES_RG, "steps[1].conditions[0]": MORE_RG,
                        "steps[1].effects[0]": CRIT_EOT},
            "clear": ["steps[1].selects[0]"],
            "set": {**MAY, "steps": 2, "triggers[0].event": 483, "steps[0].costs[0].cost": CB2,
                    "steps[0].selects[0].number": "0x20001", "steps[1].conditions[0].zone": "0x10001",
                    "steps[1].effects[0].target": "0x210000"},
            "_note": "BT01/033#1 on event 483 (this unit Legions) with [CB2] (may pay): your opponent chooses two of their rear-guards "
                     "(BT03/002#1's select), retired; then more units than your opponent (kind 43 on 0x10001): +1 critical EOT"}},
    "FC02/014": {
        0: merge({"from": ACT_POWER, "steps": {"1": "BT01/059#0:0", "2": "BT01/059#0:0"},
                  "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD,
                              "steps[1].conditions[0]": COUNT, "steps[1].effects[0]": CRIT_EOT,
                              "steps[2].effects[0]": RETIRE, "steps[2].effects[1]": RETIRE},
                  "clear": ["steps[0].effects[0]", "steps[1].selects[0]", "steps[2].selects[0]", "steps[2].conditions[0]"],
                  "set": {**LB4, "steps": 3, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
                          **at("steps[0].costs[1]", cost="0x30003", **PART(ERADICATOR)), "steps[0].effects_count": 0,
                          **at("steps[1].conditions[0]", **cond(7, zone="0x30015", count=3, count_compare=1)),
                          **at("steps[1].effects[0]", target="0x210000", amount=2),
                          "steps[2].effects_count": 2,
                          **at("steps[2].effects[0]", target="0x30001", action=15, amount=0, duration=0),
                          **at("steps[2].effects[1]", target="0x3000e", action=15, amount=0, duration=0)},
                  "_note": "BT02/057#0's ACT frame on VC, LB4, [CB2 & discard three Eradicator cards]; step 1: three or more "
                           "rear-guards on the field (kind 7 on 0x30015 = both players' RCs, zone low 0x15 player word 2) = "
                           "three or more will be retired: +2 critical EOT; step 2: retire all of your (0x30001) and your "
                           "opponent's (0x3000e) rear-guards",
                  # 2026-11-11 audit: counted before the retire (kind 59 has no count); a unit that cannot be retired still counts
                  "_close": "counted before the retire: a rear-guard that cannot be retired (resist / 'cannot be retired') "
                            "still counts toward three"})},
    "FC02/014_1": None,
    "FC02/029": {0: {"from": "DZ-BT06/002#1", "entries": {"steps[0].conditions[0]": COUNT, "steps[0].effects[0]": POWER_EOT},
                     "clear": ["steps[0].selects[0]"],
                     "set": {"flags": 0, "circle": 2, **at("steps[0].conditions[0]", **cond(C_VG_LEGION)),
                             "steps[0].effects[0].amount": 3000},
                     "_note": "BT16/044's row: event 71 on RC, condition 1093: +3000 EOT",
                     "_close": "exact by CR 7.18.2 (a unit put into the drop zone from the field is retired, user ruling 2026-11-07, "
                               "engine 10.6.65): the game's retired event (71)"}},
    # ---- Dimension Police ----
    "FC02/003": {
        0: {"from": CB_ATTACK, "entries": {"steps[0].costs[0]": CB_COST},
            "set": {**LB4, "flags": "0x10001", "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[0]", cost=CB2, **PART(DIMENSIONAL_ROBO)),
                    **at("steps[0].effects[0]", action=23, amount=1, duration=2)},
            "_note": "EB02/008#0 ([CB] attacks, may pay) on VC with LB4, [CB2 of Dimensional Robo cards (part 127)]: drive +1 "
                     "(action 23) until end of that battle; once per turn (flag 1)"},
        1: {"from": "BT04/001#0", "set": {**at("steps[0].conditions[0]", filter=2, filter_value=DAIKAISER_NAME),
                                          "steps[0].effects[0].amount": 2000},
            "_note": "BT04/001#0 (CONT VC: a named card in your soul, +N) with the name part 'Super Dimensional Robo, Daikaiser' "
                     "(409, so TD12/001 and DZ-BT09/008 both count, whichever mod is on), +2000"}},
    "FC02/016": {1: ride_search([CB(1), SOUL_THIS], {"filter_value": GREAT_DAIKAISER},
                                "[CB1 & put this unit into your soul], your vanguard named Super Dimensional Robo, Daikaiser (part 409): "
                                "Ultimate Dimensional Robo, Great Daikaiser ridden as STAND",
                                vg_cond={"zone": "0x20001", "filters": 1, "filter": 2, "filter_value": DAIKAISER_NAME, "grade": 0,
                                         "grade_compare": 0})},
    "FC02/017": {0: merge(ride_search([(SOUL_OWN_COST, {**PART(DIMENSIONAL_ROBO)})],
                                      {"zone": "0x50009", "filters": 1, "filter": 2, "filter_value": DIMENSIONAL_ROBO, "grade": 3,
                                       "grade_compare": 5},
                                      "LB4, [put one of your Dimensional Robo rear-guards into your soul]: a grade 3 Dimensional Robo "
                                      "ridden as STAND, it gets +4000 EOT (0x3B)", power=4000, lb=True),
                          {"set": {"circle": 1}})},
    # ---- Oracle Think Tank ----
    "FC02/005": {0: {"from": ACT_POWER,
                     "steps": {"1": "BT04/039#0:0", "2": "BT06/004#0:1", "3": "BT06/004#0:3"},
                     "entries": {"steps[3].effects[1]": POWER_EOT},
                     "clear": ["steps[0].effects[0]"],
                     "set": {**LB4, "steps": 4, "circle_count": 1, "circle": 1, "steps[0].effects_count": 0,
                             **cond_only(1, 1050), **cond_only(2, 1051),
                             **at("steps[1].selects[0]", filters=1, filter=16, filter_value=OTT, number="0x10001", chooser=0),
                             "steps[1].effects_count": 1, "steps[1].effects[0].action": 520, "steps[1].effects[0].target": "0x1b0000",
                             "steps[1].effects[0].amount": 0, **cond_only(3, 1052),
                             "steps[3].selects[0].place": 0, "steps[3].selects[0].number": "0x10001",
                             "steps[3].effects[0].action": 10,
                             **at("steps[3].effects[1]", target="0x210000", amount=5000, duration=1)},
                     "_note": "BT02/057#0's ACT frame (LB4, [CB1]) with EB07/004's declaration steps (engine declare.c: 1050 / 520, "
                              "1051 reveal, 1052 right): the revealed card into your hand and this unit +5000 EOT",
                     "_close": "APPROX: the declaration picks an Oracle Think Tank card of your deck (EB07's declare.c form)"}},
    # ---- Shadow Paladin ----
    "FC02/006": {
        0: {"from": CB_ATTACK, "entries": {"steps[0].costs[1]": RETIRE_OWN_COST, "steps[0].effects[1]": CRIT_EOB},
            "set": {**LB4, "flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    **at("steps[0].costs[1]", cost="0x20007", **PART(REVENGER)), "steps[0].effects[0].amount": 10000,
                    **at("steps[0].effects[1]", target="0x210000", duration=2)},
            "_note": "EB02/008#0 ([CB1] attacks) on VC, event 12, LB4, + retire two Revenger rear-guards (cost 0x20007 part 218): "
                     "+10000 / +1 critical EOB"},
        1: deck_call_on(1, [CB(1, **PART(REVENGER))], None, "placed on VC, [CB1 of Revenger cards] (may pay): up to one grade 1 "
                        "or less card called to RC in the same column as this unit (place 3)", circle=None, place=3, grade=(1, 2))},
    # ---- Gold Paladin ----
    "FC02/007": {0: merge({"from": ACT_POWER, "steps": {"0": "EB03/014#1:0", "1": "EB03/014#1:1", "2": "EB03/014#1:2"},
                           "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": THIS_BOTTOM, "steps[1].effects[1]": POWER_EOT},
                           "clear": ["steps[0].conditions[0]"],
                           "set": {**LB4, "steps": 3, "circle_count": 1, "circle": 1,
                                   **at("steps[0].costs[0]", cost=CB2, **PART(LIBERATOR)),
                                   **at("steps[0].costs[1]", zone="0x30001", **PART(LIBERATOR)),
                                   "steps[0].effects[0].target_number": 2,
                                   **at("steps[1].selects[0]", filters=0, filter=0, filter_value=0, number="0x20002"),
                                   **at("steps[1].effects[1]", target="0x210000", amount=5000, duration=1)},
                           "_note": "BT02/057#0's ACT frame (LB4) with EB03/014#1's steps: [CB2 of Liberator cards & put one of your "
                                    "Liberator rear-guards on the bottom of your deck (cost 0xB on 0x30001)], look at two, up to two "
                                    "called to separate open RCs, this unit +5000 EOT, the rest to the bottom"})},
    # ---- Angel Feather ----
    "FC02/008": {
        0: {"from": ACT_POWER, "steps": {"1": "BT01/059#0:0"},
            "entries": {"steps[0].costs[1]": "BT06/002#0:steps[0].costs[0]", "steps[0].selects[0]": TURN_FACE_UP,
                        "steps[0].effects[0]": TO_HAND, "steps[0].effects[1]": POWER_EOT,
                        "steps[1].conditions[0]": COUNT, "steps[1].effects[0]": CRIT_EOT},
            "clear": ["steps[1].selects[0]"],
            "set": {**LB4, **ONCE, "steps": 2, "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[1]", filters=0, filter=0, filter_value=0),
                    **at("steps[0].selects[0]", zone="0x70002", number="0x10001", chooser=0),
                    "steps[0].effects[0].target": "0x1b0000", **at("steps[0].effects[1]", amount=5000),
                    **at("steps[1].conditions[0]", **cond(5, zone="0x70002", filters=1, filter=1, filter_value=HELLM)),
                    "steps[1].effects[0].target": "0x210000"},
            "_note": "BT02/057#0's ACT frame (LB4, once per turn) with [CB1 & put a card from your hand into your damage zone] "
                     "(BT06/002#0's cost, no clan): a face up damage card (0x70002) into your hand, +5000 EOT; then a face up "
                     "Spiral Celestial, Hellm in your damage zone: +1 critical EOT"},
        1: act_vc_power(CB(1), 2000, what="[CB1]")},
    # ---- Genesis ----
    "FC02/009": {
        0: merge({"from": ACT_POWER, "steps": {"0": "D-BT01/046#0:0", "1": "D-BT01/046#0:1"},
                  "entries": {"steps[0].costs[0]": SB_COST, "steps[1].effects[1]": DRAW, "steps[1].effects[2]": SC},
                  "set": {**LB4, "steps": 2, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": "0x60002",
                          "steps[1].effects[1].amount": 1, "steps[1].effects[2].amount": 1},
                  "_note": "BT02/057#0's ACT frame (LB4, [SB6]) with D-BT01/046#0's steps: look at the top three, put them back in any "
                           "order (mode 5 + action 39), draw, SC1"}),
        1: {"from": "BT01/033#1", "steps": {"1": "BT04/002#0:0"},
            "entries": {"steps[1].effects[0]": TO_SOUL_ALL},
            "clear": ["steps[1].conditions[0]", "steps[1].costs[0]"],
            "set": {"kind": 2, "steps": 2, "circle_count": 0, "circle": 0, **at("triggers[0]", event=1, scope=0),
                    "steps[0].selects[0].chooser": 0, **at("steps[0].effects[0]", action=174),
                    **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         place=0, number="0x30001", chooser=256),
                    **at("steps[1].effects[0]", target="0x1b0000", action=22, target_filters=0, target_filter=0,
                         target_filter_value=0)},
            "_note": "placed on VC (event 1): step 0 chooses one of your rear-guards (action 174 = remember it), step 1 up to three "
                     "deck cards with its name (zone low 0x1F reads select 0 of the step before: a step's selects are all queried "
                     "before any is chosen, vgsim chosen_name / exe) into your soul (action 22), shuffle"}},
    # ---- Kagero / Aqua Force: "when a <<clan>> rides this unit" ----
    "FC02/010": {0: {"from": PLACED_OTHER, "steps": {"1": "D-BT02/045#0:1", "2": "D-BT02/045#0:2"},
                     "entries": {"steps[0].effects[0]": CHOSEN_POWER, "steps[0].selects[1]": OPP_RG, "steps[0].effects[1]": RETIRE,
                                 "steps[3].effects[0]": "D-BT02/045#0:steps[2].effects[1]"},
                     "clear": ["steps[0].costs[0]", "steps[1].costs[0]", "steps[1].costs[1]", "steps[2].conditions[0]",
                               "steps[2].effects[1]"],
                     "set": {**LB4, "steps": 4,
                             **at("steps[1].effects[0]", target="0x19000e", target_number=4),
                             **at("steps[2].selects[0]", grade=2, grade_compare=5, number="0x20002", chooser=257),
                             "steps[3].effects[0].target": 14,
                             **at("triggers[0]", event=5, filters=1, filter=16, filter_value=KAGERO),
                             **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, chooser=0),
                             **at("steps[0].effects[0]", target="0x1b0000", amount=10000, duration=1),
                             **at("steps[0].selects[1]", number="0x20001", chooser=256),
                             "steps[0].effects[1].target": "0x1c0000"},
                     "_note": "BT04/013#0 frame on event 5 (rode upon) + Kagero filter, LB4: your vanguard +10000 EOT (select 0), up to "
                              "two of your opponent's rear-guards retired (select 1); then BT11/060's steps 1-3 (D-BT02/045#0): your "
                              "opponent looks at four cards from the top of their deck (action 9 on 0x19000e, opplook.c), chooses up to "
                              "two grade 2 units from them (chooser 257), calls them, the deck is shuffled (action 12 on target 14)",
                     "_close": "'separate RC' is the game's call: each unit goes where the opponent puts it"}},
    "FC02/024": {0: {"from": PLACED_OTHER, "entries": {"steps[0].effects[0]": CHOSEN_POWER, "steps[0].effects[1]": GRANT},
                     "set": {**LB4, **MAY, **at("triggers[0]", event=5, filters=1, filter=16, filter_value=AQUA),
                             "steps[0].costs[0].cost": CB1,
                             **at("steps[0].selects[0]", zone="0x20001", filters=0, filter=0, filter_value=0, chooser=0),
                             **at("steps[0].effects[0]", target="0x1b0000", amount=10000, duration=1),
                             "steps[0].effects[1].amount": 2},
                     "_note": "BT04/013#0 frame on event 5 (rode upon) + Aqua Force filter, LB4, [CB1] (may pay): your vanguard +10000 "
                              "EOT and hidden row #2 until end of turn (fourth battle or more: draw two, retire an opponent's "
                              "rear-guard)"}},
    # ---- Tachikaze ----
    "FC02/011": {
        0: {"from": ACT_POWER,
            "entries": {"steps[0].costs[1]": RETIRE_OWN_COST, "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                        "steps[0].effects[0]": CHOSEN_POWER},
            "set": {**LB4, **ONCE, "circle_count": 1, "circle": 1, **at("steps[0].costs[1]", cost="0x10007", **PART(ANCIENT_DRAGON)),
                    **at("steps[0].selects[0]", zone="0x30001", **PART(ANCIENT_DRAGON), number="0x20001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", amount=5000, duration=1)},
            "_note": "BT02/057#0's ACT frame (LB4, once per turn) with [CB1 & retire one of your Ancient Dragon rear-guards (part "
                     "219)]: up to two of your Ancient Dragon rear-guards +5000 EOT"},
        1: {"from": CB_ATTACK, "entries": {"steps[0].costs[0]": RETIRE_OWN_COST},
            "set": {"flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    **at("steps[0].costs[0]", cost="0x10007", filters=0, filter=0, filter_value=0), "steps[0].effects[0].amount": 5000},
            "_note": "EB02/008#0 on VC, event 12, [retire one of your rear-guards] (may pay): +5000 EOB"}},
    # ---- Nubatama ----
    "FC02/012": {
        0: {"from": ACT_POWER, "steps": {"1": "BT05/019#0:0"},
            "entries": {"steps[0].costs[1]": DISCARD},
            "set": {**LB4, **ONCE, "steps": 2, "circle_count": 1, "circle": 1, "steps[0].costs[1].cost": "0x20003",
                    "steps[0].effects[0].amount": 10000,
                    **at("steps[1].conditions[0]", kind=7, zone="0x4000e", filters=0, filter=0, filter_value=0, count=4,
                         count_compare=1),
                    "steps[1].selects[0].number": "0x20029", "steps[1].effects[1].amount": 2},
            "_note": "BT02/057#0's ACT frame (LB4, once per turn) with [CB1 & discard two]: +10000 EOT; then BT05/019#0's step: your "
                     "opponent has four or more cards in hand: two at random (mode 0x29) bound face down (243), hidden row #2 (its "
                     "BT05/019#1) gives them back at the end of the turn"},
        1: {"from": "BT06/079#0", "set": {"circle_count": 1, "circle": 1, **at("steps[0].conditions[0]", zone="0x40001"),
                                          "steps[0].effects[0].amount": 2000},
            "_note": "BT06/079#0 (attacks, kind 43: more than your opponent) on VC with the hand (0x40001), +2000 EOB"}},
    # ---- Murakumo ----
    "FC02/013": {0: {"from": "BT02/025#0", "steps": {"1": "BT04/002#0:0"},
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]"},
                     "clear": ["steps[0].conditions[0]", "steps[1].conditions[0]", "steps[1].costs[0]"],
                     "set": {**LB4, **MAY, "steps": 2, "circle_count": 1, "circle": 1, "triggers[0].event": EV_HAND_GC,
                             "steps[0].costs[0].cost": CB1,
                             **at("steps[0].selects[0]", zone="0x2e0000", filters=0, filter=0, filter_value=0, grade=0,
                                  grade_compare=0, number="0x10001", chooser=0),
                             **at("steps[0].effects[0]", target="0x1b0000", action=174, amount=0, duration=0),
                             **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0,
                                  grade_compare=0, place=0, number="0x10001", chooser=256),
                             **at("steps[1].effects[0]", target="0x1b0000", action=136, amount=0, duration=0)},
                     "_note": "BT02/025#0's frame on engine event 910 (your unit placed on GC from your hand, otherev.c 10.6.100) on VC, "
                              "LB4, [CB1] (may pay): step 0 chooses the triggering unit (zone 0x2e0000) and remembers it (action 174), "
                              "step 1 searches the deck for up to one card with its name (zone low 0x1F) and calls it to GC (action 136, "
                              "as BT14/013's quintet), shuffle (BT04/002#0's effect 1)",
                     "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): a select on the event card (0x2e0000) is retail BT07/001#0's shape; action 136's handler (0x1402f56a6 -> 0x1402fa940) takes the effect's target list, so the chosen deck card is called to GC as the quintet walls' revealed cards are"},
                 1: {"from": ACT_POWER, "steps": {"1": "BT04/002#0:0"},
                     "entries": {"steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]", "steps[1].effects[2]": SCHEDULE},
                     "clear": ["steps[1].conditions[0]", "steps[1].costs[0]"],
                     "set": {"steps": 2, "circle_count": 1, "circle": 1,
                             **at("steps[0].selects[0]", zone="0x30009", filters=0, filter=0, filter_value=0, grade=2,
                                  grade_compare=1, number="0x10001", chooser=0),
                             **at("steps[0].effects[0]", target="0x1b0000", action=174, amount=0, duration=0),
                             **at("steps[1].selects[0]", zone="0x5001f", filters=0, filter=0, filter_value=0, grade=0,
                                  grade_compare=0, place=0, number="0x10002", chooser=256),
                             **at("steps[1].effects[2]", target="0x210000", amount=2)},
                     "_note": "BT02/057#0's ACT frame on VC, [CB1]: step 0 one of your grade 2 or greater rear-guards (action 174 = "
                              "remember), step 1 up to one deck card with its name (zone low 0x1F) called, shuffle (BT04/002#0's "
                              "step); hidden row #2 (BT09/022#1's form) puts the called unit on the deck bottom at the end of the turn"}},
    # ---- Nova Grappler ----
    "FC02/015": {
        0: {"from": CB_ATTACK,
            "set": {**LB4, "flags": "0x10000", "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                    **at("steps[0].costs[0]", cost=CB2, filters=1, filter=2, filter_value=BLAU),
                    **at("steps[0].effects[0]", target="0x30007", target_filters=1, target_filter=2, target_filter_value=BLAU,
                         action=17, amount=0, duration=0)},
            "_note": "EB02/008#0 on VC, event 12, LB4, [CB2 of Blau cards (part 260)]: STAND (action 17) your front row rear-guards "
                     "(0x30007) with Blau"},
        1: {"from": RC_EVENT_POWER, "clear": ["steps[0].conditions[0]"],
            "set": {"circle": 1, "triggers[0].event": 369, "triggers[0].scope": 1, "steps[0].conditions_count": 0,
                    "steps[0].effects[0].amount": 2000},
            "_note": "D-LBT01/053#0 on VC with event 369 (your unit becomes STAND during your battle phase: exe case 0x1402d5f6b "
                     "checks your turn + phase 5, then 0x1402d7aa0 your card, this unit too; EB08/013 and D-PR/891#1 use it): "
                     "+2000 EOT",
            "_close": EXE_OK + "event 369 = any of your units (vanguard too) stands in your battle phase"}},
    # ---- Link Joker ----
    # FC02/018 Halcion: both abilities text only (see the notes)
    # ---- Dark Irregulars ----
    "FC02/019": {
        0: {"from": "BT09/002#0", "entries": {"steps[0].conditions[0]": COUNT},
            "clear": ["steps[0].costs[0]"],
            "set": {**LB4, "triggers[0].event": 3, **at("steps[0].conditions[0]", **cond(7, zone="0x80001", count=10, count_compare=1)),
                    "steps[0].effects[0].amount": 10000},
            "_note": "BT09/002#0 (attacks: +N EOB and your opponent cannot call grade 1+ from hand to GC, action 74) with LB4, event 3, "
                     "ten or more cards in your soul, no cost, +10000"},
        1: {"from": ACT_POWER, "entries": {"steps[0].costs[0]": SB_COST, "steps[0].effects[0]": SC},
            "set": {**ONCE, "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[0]", zone="0x80009", cost=SB1, grade=0, grade_compare=5), "steps[0].effects[0].amount": 2},
            "_note": "BT02/057#0's ACT frame on VC, once per turn, [SB1 of a grade 0 card (soul 0x80009, grade = 0)]: SC2"}},
    # ---- Spike Brothers ----
    "FC02/020": {
        0: {"from": "BT09/024#0",
            "entries": {"steps[0].costs[0]": SOUL_OWN_COST, "steps[0].selects[0]": HAND_CALL_SELECT, "steps[0].effects[0]": CALL,
                        "steps[0].effects[1]": POWER_EOT},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, "flags": "0x10000", "circle": 1, **at("steps[0].costs[0]", filters=0, filter=0, filter_value=0),
                    **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0, number="0x10002"),
                    **at("steps[0].effects[1]", target="0x1f0000", target_filters=1, target_filter=2, target_filter_value=DUDLEY,
                         amount=10000, duration=1)},
            "_note": "BT09/024#0's frame (event 123: end of the battle this attacked a vanguard) on VC, LB4, [put one of your "
                     "rear-guards into your soul] (may pay): up to one card from your hand called; the called unit (0x1F) with "
                     "Dudley (part 163, effect filter) +10000 EOT"},
        1: act_vc_power(CB(1), 2000, what="[CB1]")},
    # ---- Pale Moon ----
    "FC02/021": {
        0: None,
        1: {"from": DECK_CALL, "clear": ["steps[0].conditions[0]", "steps[0].costs[0]"],
            "entries": {"steps[0].effects[0]": TO_SOUL_ALL},
            "set": {**at("triggers[0]", join=1, event=1), **at("triggers[1]", join=0, event=0),
                    **at("steps[0].selects[0]", zone="0x50001", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         place=0, number="0x10001", chooser=256),
                    **at("steps[0].effects[0]", target="0x1b0000", action=22, target_filters=0, target_filter=0, target_filter_value=0)},
            "_note": "BT04/002#0 (deck search, shuffle) on event 1 (placed on VC): a card of your deck into your soul (action 22)"}},
    # ---- Granblue ----
    "FC02/022": {
        0: {"from": ACT_POWER,
            "entries": {"steps[0].costs[1]": RETIRE_OWN_COST, "steps[0].selects[0]": DROP_SELECT, "steps[0].effects[0]": CALL,
                        "steps[0].effects[1]": CHOSEN_POWER},
            "set": {**LB4, **ONCE, "circle_count": 1, "circle": 1,
                    **at("steps[0].costs[1]", cost="0x10007", filters=0, filter=0, filter_value=0),
                    **at("steps[0].selects[0]", filters=0, filter=0, filter_value=0, place=0, number="0x10002", chooser=0),
                    **at("steps[0].effects[1]", target="0x1f0000", amount=5000, duration=1)},
            "_note": "BT02/057#0's ACT frame (LB4, once per turn) with [CB1 & retire one of your rear-guards]: a card from your drop "
                     "zone called (BT06/028#0's select in call mode), it gets +5000 EOT (0x1F)"},
        1: {"from": "D-BT13/008#0", "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": SB_COST},
            "clear": ["steps[0].effects[1]"],
            "set": {"circle": 9, "steps[0].costs[0].cost": CB2, "steps[0].costs[1].cost": SB2,
                    **at("steps[0].conditions[0]", zone="0x20009", grade=3, grade_compare=5)},
            "_note": "D-BT13/008#0 (ACT from a zone: ride this card as STAND, select 0x230000 mode 0xC + action 132) in the drop zone "
                     "(header circle 9) with [CB2 & SB2] and a grade 3 vanguard of yours (zone 0x20009 grade = 3)"}},
    # ---- Megacolony ----
    "FC02/025": {
        0: {"from": "BT09/024#0", "entries": {"steps[0].conditions[0]": NOT_HIT, "steps[0].selects[0]": OPP_RG,
                                              "steps[0].effects[0]": CANNOT_STAND},
            "set": {**LB4, "flags": "0x10000", "circle": 1, "steps[0].costs[0].cost": CB2, "steps[0].selects[0].zone": "0x2000e"},
            "_note": "BT09/024#0's frame (event 123) on VC, LB4, [CB2] (may pay), that attack did not hit (kind 250): your opponent's "
                     "vanguard cannot stand in their next stand phase (action 146 duration 4)"},
        1: {"from": PLACED_OTHER, "entries": {"steps[0].selects[0]": SOUL_SELECT, "steps[0].effects[0]": CALL_REST},
            "set": {"flags": "0x10000", "triggers[0].event": 1, **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=116),
                    **at("steps[0].selects[0]", filters=1, filter=2, filter_value=116, number="0x10002", chooser=0)},
            "_note": "BT04/013#0 frame on event 1 (placed on VC), [CB1 of Machining cards] (may pay): a Machining card (part 116) "
                     "from your soul called as REST (action 29)"}},
    # ---- Great Nature ----
    "FC02/026": {
        0: {"from": ACT_POWER, "entries": {"steps[0].selects[0]": "BT04/013#0:steps[0].selects[0]",
                                           "steps[0].effects[0]": CHOSEN_POWER, "steps[0].effects[1]": SCHEDULE},
            "set": {**LB4, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
                    **at("steps[0].selects[0]", zone="0x30001", filters=0, filter=0, filter_value=0, chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", amount=4000, duration=1),
                    **at("steps[0].effects[1]", target="0x210000", amount=2)},
            "_note": "BT02/057#0's ACT frame (LB4, [CB2]): one of your rear-guards +4000 EOT and hidden row #2 scheduled on it "
                     "(action 65): at the end of the turn draw, retire that unit",
            "_close": "retail BT02/039#0's shape: action 65 on this unit, the delayed row reaches the chosen one by target 0x86"},
        1: {"from": RC_EVENT_POWER, "entries": {"steps[0].conditions[0]": COUNT, "steps[0].selects[0]": TURN_FACE_UP,
                                                "steps[0].effects[0]": FACE_UP},
            "set": {"circle": 1, "triggers[0].event": 298, **at("steps[0].conditions[0]", **cond(1002), subject=6, subject_value=1)},
            "_note": "on VC, event 298 (during your turn, your rear-guard to the drop zone), condition 1002 phase 6 (your end phase): "
                     "a face down damage card face up"}},
    # ---- Neo Nectar ----
    "FC02/027": {
        0: {"from": "BT03/041#0", "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": CRIT_EOT},
            "set": {**LB4, **MAY, **at("triggers[0]", event=261, filters=1, filter=2, filter_value=MUSKETEER),
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].target": "0x210000"},
            "_note": "BT03/041#0 (VC: your unit placed on RC + trigger filter) on event 261 (your unit placed on RC by your card's "
                     "ability), Musketeer (part 167), LB4, [CB1] (may pay): +1 critical EOT"},
        1: merge({"from": ACT_POWER, "steps": {"1": "EB03/014#1:0", "2": "EB03/014#1:1"},
                  "entries": {"steps[0].costs[0]": SB_COST, "steps[0].costs[1]": RETIRE_OWN_COST, "steps[3].effects[0]": SHUFFLE},
                  "clear": ["steps[0].effects[0]", "steps[1].conditions[0]", "steps[1].costs[0]"],
                  "set": {"steps": 4, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": SB1,
                          **at("steps[0].costs[1]", cost="0x10007", **PART(MUSKETEER)), "steps[1].effects[0].target_number": 5,
                          **at("steps[2].selects[0]", filter=2, filter_value=MUSKETEER, number="0x10002", place=0),
                          "steps[3].effects[0].target": 1},
                  "_note": "BT02/057#0's ACT frame on VC with [SB1 & retire one of your Musketeer rear-guards] and EB03/014#1's look "
                           "/ call steps: look at five, up to one Musketeer called, shuffle"})},
    # ---- Bermuda Triangle ----
    "FC02/023": {
        0: {"from": DECK_CALL,
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": "D-LBT01/016#0:steps[0].effects[0]",
                        "steps[0].effects[1]": "D-LBT01/016#0:steps[0].effects[0]",
                        "steps[0].selects[1]": "BT07/017#1:steps[1].selects[0]"},
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, **MAY, "steps": 1, "circle_count": 1, "circle": 1, **at("triggers[0]", join=1, event=58),
                    **at("triggers[1]", join=0, event=0), "steps[0].costs[0].cost": CB1,
                    "steps[0].selects_count": 2, "steps[0].effects_count": 2,
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=2, filter_value=DUO, grade=0, grade_compare=0,
                         place=0, number="0x10001", chooser=0),
                    **at("steps[0].selects[1]", zone="0x3001f", filters=0, filter=0, filter_value=0, grade=0, grade_compare=0,
                         place=0, number="0x10001", chooser=0),
                    **at("steps[0].effects[0]", target="0x1b0000", action=28),
                    **at("steps[0].effects[1]", target="0x1c0000", action=28)},
            "_note": "event 58 (beginning of your main phase) on VC, LB4, [CB1] (may pay); ONE step like D-LBT01/045 (gfix-engine-5 "
                     "2026-11-22: chosen lists purge moved cards before every select, the old 2-step row found nothing in game): "
                     "select 0 = one of your rear-guards with Duo (part 407), select 1 = one of your rear-guards with its name "
                     "(zone low 0x1F, picked before anything moves); list 0 and list 1 back to your hand (28)",
            "_close": "INEXACT: select 1 may offer the unit select 0 chose (no 'other than the chosen' low); zone low 0x1f reads the "
                      "name from the LIVE card of the last chosen record (exe-checked 2026-11-09)"},
        1: {"from": RC_EVENT_POWER, "set": {"circle": 1, "triggers[0].event": 162, "steps[0].effects[0].amount": 3000},
            "_note": "D-LBT01/053#0 on VC, event 162 (your other unit returned to your hand from RC): +3000 EOT"}},
}
HAND.pop("FC02/014_1")
HAND["FC02/014"][1] = {"from": "BT02/005#0", "set": {"circle_count": 1, "circle": 1},
                       "_note": "BT02/005#0 (during your main phase, an opponent's rear-guard put into the drop zone: +3000 EOT) on VC"}
HAND["FC02/021"].pop(0)
HAND["FC02/021"][0] = {
    "from": "BT02/057#0",
    "entries": {**{f"steps[{k}].conditions[0]": COUNT for k in range(5)}, **{f"steps[{k}].selects[0]": SOUL_SELECT for k in range(5)},
                **{f"steps[{k}].effects[0]": CALL for k in range(5)}},
    "set": {**LB4, **ONCE, "steps": 5, "circle_count": 1, "circle": 1, "steps[0].costs[0].cost": CB2,
            **{kk: v for k in range(5) for kk, v in {
                **at(f"steps[{k}].conditions[0]", **cond(7, zone="0x10001", count=k + 1, count_compare=1, **PART(BEAST_TAMER))),
                **at(f"steps[{k}].selects[0]", filters=0, filter=0, filter_value=0, place=0, number="0x10002", chooser=0),
                **at(f"steps[{k}].effects[0]", target="0x1b0000", amount=0, duration=0)}.items()}},
    "_note": "BT02/057#0's ACT frame (LB4, once per turn, [CB2]); steps 0-4: if you have k or more units with Beast Tamer (part "
             "408), up to one card from your soul called (BT07/004#0's soul select): 'for each ... up to one card' as five steps",
    "_close": "APPROX: 'separate RC' is not enforced (each step calls to any RC)"}

HIDDEN = {
    "FC02/024": [{"from": "TD07/005#0", "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[1]": RETIRE},
                  "set": {"kind": 0, "circle_count": 1, "circle": 1, "triggers[0].event": 12,
                          **at("steps[0].conditions[0]", **cond(53, count=4, count_compare=1)),
                          "steps[0].effects[0].amount": 2},
                  "_note": "hidden row #2 (granted by #0): VC attacks a vanguard (event 12), fourth battle or more: draw two, one of "
                           "your opponent's rear-guards retired"}],
    "FC02/012": [{"from": "BT05/019#1", "_note": "hidden row #2 (scheduled by #0, BT05/019#0's own schedule): the bound cards back "
                  "to your opponent's hand at the end of the turn"}],
    "FC02/013": [{"from": EOT_BOTTOM, "set": {"steps[0].effects[0].target": "0x6b0000"},
                  "_note": "hidden row #2 (scheduled by #1): the unit this ability called to the deck bottom at the end of the turn"}],
    "FC02/026": [{"from": "BT07/003#1", "entries": {"steps[0].effects[0]": DRAW, "steps[0].effects[1]": RETIRE},
                  "set": {"steps[0].effects[0].amount": 1, **at("steps[0].effects[0]", target=1, action=5),
                          **at("steps[0].effects[1]", target="0x860000", action=15)},
                  "_note": "hidden row #2 (scheduled by #0, retail BT07/003#1's delayed row, event 35): draw, retire that unit "
                           "(0x86 = the unit chosen by the scheduling ability)"}],
}
# FC02/012's #0 effects[1] (action 65 amount 1 from BT05/019#0) must point at the hidden row #2
HAND["FC02/012"][0]["set"]["steps[1].effects[1].amount"] = 2
STATS = {}

import lc_encodings  # noqa: E402,F401  (Legion Campaign promos: merges its HAND / HIDDEN into this module)

import np_encodings  # noqa: E402,F401  (second promo batch: Lock Break Campaign, Legion pairs, LB4 vanguards)

import lc2_encodings  # noqa: E402,F401  (the Legion Campaign abilities that were text-only until 2026-11-08)
