"""Hand encodings for BT15 "Infinite Rebirth" (Aqua Force, Gold Paladin, Kagero, Link Joker, Megacolony, Pale Moon, Shadow
Paladin), same format as sets/eb06/_data/hand_encodings.py (read the BT13 / BT14 docstrings for the event / action facts).
Every printed text was read in full first (dump_cards.py); apply_hand.py writes these into the specs, the printed texts
stay; they win over every automatic encoding.

Facts found for this set (show_rows.py / find_field.py, 2026-11-05): event 11 end of the battle this unit attacked, 123 ...
attacked a vanguard, 49 ... attacked a rear-guard (D-BT03/023#0), 40 your vanguard's attack hits (D-LBT01/053#0), 58 beginning
of your main phase, 9 beginning of your ride phase, 70 end of your turn, 64 your (other) unit placed on RC (+ trigger filters,
BT03/041#0), 395 your unit placed on RC from soul (BT07/004#1), 391 a card put into your damage zone, 6 placed on GC, 283 placed
on GC from hand, 1 placed on VC, 2 placed on RC, 176 your rear-guard attacks, 337 drive check reveals (+ filters), 30 attack
hits a vanguard in the battle this boosted, 24 this unit's attack hits; condition 250 = that attack did not hit (DZ-BT07/123#2),
281 zone 0x63000e = all of the opponent's units are REST (BT01/039#0), 43 compare 3 on 0x30001 = more rear-guards than the
opponent (BT06/079#0), 53 = battle number (compare 1 or more, 2 or less), 45 = the previous step did something
(D-LBT04/007#1), 7 on zone 0x10066 = locked cards (any player's); action 382 amount = clan: "is also a <<clan>>" (BT09/019#2),
94 = REST (BT04/034#0), 146 duration 4 = cannot stand next stand phase (BT04/016#1), 26 amount 1 = deal one damage
(DZ-BT04/002#1), 319 = top card face down into the damage zone (BT06/001#1), 39 = top of the deck, 41 = bottom, 8 = reveal,
132 = ride, 242 = lock, 22 = into soul, 2 = shield; costs: 0x1000a = put on top of the deck (BT05/022#0), 0x10005 = reveal
(D-BT13/008#0), 0xN0007 = retire N of your units (BT04/001#1), 0xN0004 = put N of your units into soul (BT03/002#1), 0x10022 =
lock a rear-guard (D-SS04/001#1), 0x1000b = to the deck bottom; select number mode 0xc = ride, 2 = call, 0x22 = call with a
sum-of-grades cap (D-BT13/011#1, zone low 0x77); duration 0x80000 = during your turn (CONT).
"""
AQUA_FORCE, GOLD_PALADIN, KAGERO, LINK_JOKER, MEGACOLONY, PALE_MOON, SHADOW_PALADIN = 22, 6, 8, 15, 23, 18, 5
# name parts: retail 2 Overlord, 60 Maelstrom, 116 Machining; loader 193 Liberator; other mods 217 Star-vader, 218 Revenger,
# 252 Silver Thorn, 263 Blaster Blade Liberator, 273 Я (BT13), 278 Solitary Liberator, Gancelot (BT14); 281 Blue Storm comes
# from apply_same_shape.py (new_name_parts.json); 282 / 283 are new here. Other mods' parts are declared here too (their
# mod may be off; a key the loader does not know crashes the game).
OVERLORD, MAELSTROM, MACHINING, LIBERATOR = 2, 60, 116, 193
STAR_VADER, REVENGER, SILVER_THORN, BBL, REVERSE_MARK, SOLITARY_GANCELOT, BLUE_STORM = 217, 218, 252, 263, 273, 278, 401
MORDRED, PHANTOM = 402, 403   # were 281-283 until DZ-LBT02 took 280-283 (2026-11-07)
EXTRA_PARTS = {"Star-vader": STAR_VADER, "Revenger": REVENGER, "Silver Thorn": SILVER_THORN, "Blaster Blade Liberator": BBL,
               "Я": REVERSE_MARK, "Solitary Liberator, Gancelot": SOLITARY_GANCELOT,
               "Illusionary Revenger, Mordred Phantom": MORDRED, "Phantom": PHANTOM}
PART_JP = {"Star-vader": "星輝兵", "Revenger": "撃退者", "Silver Thorn": "銀の茨", "Blaster Blade Liberator": "ブラスター・ブレード・解放者",
           "Я": "Я", "Solitary Liberator, Gancelot": "孤高の解放者 ガンスロッド", "Blue Storm": "蒼嵐",
           "Illusionary Revenger, Mordred Phantom": "幽幻の撃退者 モルドレッド・ファントム", "Phantom": "ファントム"}
DRAGONIC_OVERLORD = 15003                              # BT01/004 (filter 1 matches by name: BT15/004 too)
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


def cid(n):
    """Id of BT15/NNN."""
    return 17600 + n


def at(prefix, **values):
    return {f"{prefix}.{k}": v for k, v in values.items()}


def quintet(clan):
    """[CB1] placed on GC from hand, <clan> vanguard: reveal five, call all <clan> to GC, the rest into the drop zone (BT14's)."""
    return {"from": "BT02/025#0",
            "steps": {"1": "DZ-BT08/054#0:2"},
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].effects[0]": "DZ-BT02/079#0:steps[0].effects[0]"},
            "set": {**MAY, "steps": 2, "triggers[0].event": 283, "steps[0].conditions[0].filter_value": clan,
                    "steps[0].costs[0].cost": CB1, "steps[0].effects[0].target_number": 5,
                    **at("steps[1].effects[0]", target="0x1e0000", target_compare=0, target_filters=1, target_filter=16,
                         target_filter_value=clan, action=136)},
            "_note": f"BT02/025#0 frame (placed, clan {clan} vanguard, may pay) on event 283 with [CB1]: reveal the top five "
                     "(DZ-BT02/079#0), then DZ-BT08/054#0's last step: revealed cards of the clan -> GC (action 136), the "
                     "other revealed cards -> drop (action 27); BT14's Quintet Wall",
            "_close": EXE_OK + "0x1e (revealed cards) is a history list that goes through the target query's filters "
                               "(0x1400bf0f0 -> 0x14011b360); action 136 builds FightActCallGuardian"}


def reveal_g3_attack(clan):
    """VC/RC [reveal a grade 3 <clan> from hand] when this unit attacks, <clan> vanguard, may pay: +3000 EOB (052, 059, 086)."""
    return {"from": "BT08/087#0",
            "entries": {"steps[0].costs[0]": DISCARD_G3, "steps[0].effects[0]": POWER_EOB},
            "set": {"triggers[0].event": 3, "steps[0].conditions[0].filter_value": clan,
                    **at("steps[0].costs[0]", filter_value=clan, cost="0x10005"), "steps[0].effects[0].amount": 3000},
            "_note": "BT08/087#0 (VC/RC, attack hits, <<clan>> vanguard, may pay [discard]) on event 3 (attacks) with the cost "
                     "'reveal a grade 3 <<clan>> from your hand' (BT04/075#1's grade-3 hand cost with type 5 = reveal, as "
                     "D-BT13/008#0), +3000 until end of that battle"}


def aermo(clan, name_filter, value, who):
    """[discard a grade 3 <clan>] placed on RC, <clan> vanguard, may pay: search the deck for 'who', reveal, hand, shuffle."""
    return {"from": "BT04/075#1",
            "entries": {"steps[0].conditions[0]": VG_CLAN},
            "set": {**MAY, "steps[0].conditions[0].filter_value": clan, "steps[0].costs[0].filter_value": clan,
                    **at("steps[0].selects[0]", filter=name_filter, filter_value=value)},
            "_note": f"BT04/075#1 (same shape: [discard a grade 3 <<clan>>] placed on RC, search the deck for a named card, reveal, "
                     f"hand, shuffle) with <<clan>> {clan}, a vanguard condition (may pay) and {who}"}


def vg_hit_power(clan, amount):
    """RC: when your <clan> vanguard's attack hits an opponent's unit, this unit +N until end of turn (058, 062)."""
    return {"from": "D-LBT01/053#0",
            "entries": {"steps[0].conditions[0]": VG_CLAN},
            "set": {"steps[0].conditions[0].filter_value": clan, "steps[0].effects[0].amount": amount},
            "_note": f"D-LBT01/053#0 (RC: when your vanguard's attack hits, event 40, +5000 EOT) with a <<clan>> {clan} vanguard, +{amount}"}


def face_up_two(clan):
    """[SB2] placed on RC, <clan> vanguard, may pay: choose up to two damage cards, turn them face up (063, 089)."""
    return {"from": "BT04/013#0",
            "entries": {"steps[0].costs[0]": SB_COST, "steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": TWO_FACE_UP,
                        "steps[0].effects[0]": FACE_UP},
            "set": {**MAY, "steps[0].costs[0].cost": SB2, "steps[0].conditions[0].filter_value": clan},
            "_note": "BT04/013#0 (placed on RC, [cost], may pay) with [SB2], a <<clan>> vanguard, BT09/011#0's 'up to two face "
                     "down damage cards' and action 128 (turn face up)"}


def stand_once():
    """RC [CB1-Blue Storm] end of the battle this attacked a vanguard, grade 3+ AF vanguard, first or second battle: STAND, 1/turn."""
    return {"from": "TD07/002#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": BATTLE_NO,
                        "steps[0].effects[0]": STAND_SELF},
            "set": {**MAY_ONCE, "circle": 2, "triggers[0].event": 123,
                    **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=BLUE_STORM),
                    **at("steps[0].conditions[0]", zone="0x20009", filter_value=AQUA_FORCE, grade=3, grade_compare=1,
                         count_compare="0x10000"),
                    **at("steps[0].conditions[1]", count=2, count_compare=2)},
            "_note": "TD07/002#0 frame on RC, event 123 (end of the battle this unit attacked a vanguard): [CB1 of a Blue Storm "
                     "card] (may), grade 3 or greater Aqua Force vanguard (zone 0x20009) and battle number 2 or less (kind 53 "
                     "compare 2): STAND this unit; flag 1 = once per turn"}


def rg_placed_power(clan, grade_filter, grade_value, what):
    """RC: when a grade-N <clan> is placed on RC (event 64 + filters), Revenger vanguard: +3000 EOT (044, 047)."""
    return {"from": "BT03/041#0",
            "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].effects[0]": POWER_EOT},
            "set": {"circle": 2, "flags": 0,
                    **at("triggers[0]", filters=2, filter=CLAN_AND, filter_value=clan, filter2=grade_filter, filter2_value=grade_value),
                    "steps[0].conditions[0].filter_value": REVENGER, "steps[0].effects[0].amount": 3000},
            "_note": f"BT03/041#0 (event 64: your unit placed on RC, + trigger filters) with a {what} <<clan>> {clan} unit, a vanguard "
                     "with Revenger (part 218), +3000 until end of turn"}


def per_reverse(clan, select_ref, select_set, effect_ref, effect_set, what, cost=None):
    """Placed on RC, <clan> vanguard: for each rear-guard with Я you have (steps 0-4: 1 or more .. 5 or more), do one X (033, 072)."""
    entries = {"steps[0].conditions[0]": VG_CLAN}
    sets = {"steps": 5, "steps[0].conditions[0].filter_value": clan}
    if cost:
        entries["steps[0].costs[0]"] = CB_COST
        sets.update({**MAY, "steps[0].costs[0].cost": cost})
    for k in range(0, 5):                         # step 0 does the first (its count is a second step-0 condition)
        c = f"steps[{k}].conditions[{1 if k == 0 else 0}]"
        entries[c] = COUNT
        entries[f"steps[{k}].selects[0]"] = select_ref
        entries[f"steps[{k}].effects[0]"] = effect_ref
        sets.update(at(c, kind=1064, zone="0x30001", filters=1, filter=2, filter_value=REVERSE_MARK, count=k + 1,
                       count_compare=1))
        sets.update(at(f"steps[{k}].selects[0]", **select_set))
        sets.update(at(f"steps[{k}].effects[0]", **effect_set))
    return {"from": "BT04/013#0", "entries": entries, "set": sets,
            "clear": [] if cost else ["steps[0].costs[0]"],
            "_note": f"BT04/013#0 frame (placed on RC): <<clan>> {clan} vanguard; steps 0-4 each 'if you have k or more DIFFERENT "
                     f"names among your rear-guards with Я' (engine 10.6.93 condition 1064 on zone 0x30001 part 273, "
                     f"diffnames.c; kind 7 counted every such rear-guard until 0.1.18): {what}. Step 0 takes the first "
                     "count (retail abilities have five steps at most), so five count (four until 0.1.17)"}


def steps_set(k, **blocks):
    """Field sets for one step k: steps_set(k, conditions0={...}, effects0={...})."""
    out = {}
    for block, values in blocks.items():
        name, idx = block[:-1], block[-1]
        out.update(at(f"steps[{k}].{name}[{idx}]", **values))
    return out


HAND = {
    # ---- Aqua Force ----
    "BT15/008": {
        0: {"from": "BT08/005#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": LOCK_COST, "steps[0].effects[2]": CRIT_EOB},
            "set": {**MAY, "steps[0].costs[0].cost": CB1, "steps[0].effects[1].amount": 3,
                    **at("steps[0].effects[2]", target="0x210000", duration=2)},
            "_note": "BT08/005#0 (Maelstrom: LB4 attacks a vanguard, fourth battle or more: +5000 EOB and grants a row) with "
                     "[CB1 & lock one of your rear-guards] (may pay), +1 critical EOB, granting hidden row #3 (REST + lock = lock)"}},
    "BT15/017": {1: quintet(AQUA_FORCE)},
    "BT15/037": {
        0: {"from": "BT09/011#0",
            "entries": {"steps[0].effects[0]": DRAW},
            "clear": ["steps[0].selects[0]"],
            "set": {"steps[0].conditions[0].count": 5, "steps[0].effects[0].amount": 2},
            "_note": "BT09/011#0 (LB4 attacks a vanguard, third battle or more; kind 11) with the fifth battle or more and draw two"},
        1: {"from": "TD07/002#0",
            "entries": {"steps[0].effects[0]": POWER_EOT},
            "set": {**at("triggers[0]", event=176, filters=1, filter=16, filter_value=AQUA_FORCE), "steps[0].effects[0].amount": 2000},
            "_note": "TD07/002#0 (VC: this unit attacks, third battle or more -> +3000 EOB) on event 176 (your rear-guard attacks, "
                     "this unit included) with an Aqua Force attacker (trigger filter), +2000 until end of turn"}},
    "BT15/039": {0: {"from": "EB03/026#1",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": HAND_CALL_SELECT, "steps[0].effects[0]": CALL},
                     "clear": ["steps[0].costs[1]"],
                     "set": {**at("triggers[0]", filters=0, filter=0, filter_value=0),
                             **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=BLUE_STORM),
                             "steps[0].conditions[0].filter_value": AQUA_FORCE,
                             **at("steps[0].selects[0]", filter=CLAN_AND, filter_value=AQUA_FORCE, number="0x10002")},
                     "_note": "EB03/026#1 (RC, event 30: attack hits a vanguard in the battle this boosted, may pay) with [CB1 of a "
                              "Blue Storm card], an Aqua Force vanguard, up to one Aqua Force from the hand to RC (D-LBT04/007#1's "
                              "hand select: clan + unit kind, place 1, chooser 256)"}},
    "BT15/040": {1: {"from": "EB02/015#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": BATTLE_NO},
                     "set": {"circle_count": 1, "circle": 2, **at("triggers[0]", event=30, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", filter_value=AQUA_FORCE, count_compare="0x10000"),
                             **at("steps[0].conditions[1]", count=3, count_compare=1), "steps[0].effects[0].target_number": 5,
                             **at("steps[1].selects[0]", filters=1, filter=2, filter_value=MAELSTROM, filter2=0, filter2_value=0)},
                     "_note": "EB02/015#0 (look at seven, a named card to the hand, shuffle) on RC, event 30, Aqua Force vanguard and "
                              "third battle or more: look at five, up to one card with Maelstrom (retail part 60) revealed to the hand"}},
    "BT15/082": {0: {"from": "BT04/009#0", "set": {"triggers[0].filter_value": AQUA_FORCE},
                     "_note": "BT04/009#0: same text with Aqua Force ('an' broke the shape match)"}},
    "BT15/083": {0: stand_once()},
    "BT15/085": {0: stand_once()},
    "BT15/086": {0: reveal_g3_attack(AQUA_FORCE)},
    "BT15/088": {0: {"from": "BT04/013#0",
                     "clear": ["steps[0].costs[0]"],
                     "set": {**at("steps[0].selects[0]", filter=2, filter_value=BLUE_STORM), "steps[0].effects[0].amount": 3000},
                     "_note": "BT04/013#0 (placed on RC: another of your units +N EOT) without cost, another unit with Blue Storm, +3000"}},
    "BT15/089": {0: face_up_two(AQUA_FORCE)},

    # ---- Gold Paladin ----
    "BT15/003": {
        0: {"from": "BT03/041#0",
            "entries": {"steps[0].effects[0]": POWER_EOT, "steps[0].effects[1]": CRIT_EOT},
            "set": {**LB5, "flags": 0, **at("triggers[0]", event=256, filter=2, filter_value=BBL),
                    "steps[0].effects[0].amount": 10000},
            "_note": "BT03/041#0 (VC: your unit placed on RC + trigger filter) with LB5 on event 256 (your other unit placed on "
                     "RC from your deck, real D-BT12/082#0, as BT12/052; it shares event 64's trigger case, so the name filter "
                     "works), 'Blaster Blade Liberator' (part 263), +10000 / +1 critical until end of turn. Was event 64 until "
                     "0.1.14: it fired on hand calls too (user, 2026-11-06)"},
        1: {"from": "BT07/004#0",
            "steps": {"1": "BT07/041#0:1", "2": "BT07/041#0:2", "3": "BT07/041#0:3"},
            "entries": {"steps[0].costs[1]": SB_COST, "steps[0].effects[0]": TO_SOUL_ALL,
                        "steps[0].effects[1]": TO_SOUL_ALL,
                        "steps[0].selects[0]": "D-BT01/046#0:steps[1].selects[0]",
                        "steps[0].selects[1]": "D-BT01/046#0:steps[1].selects[0]"},
            "set": {**ONCE, "steps": 4, "steps[0].costs[0].cost": CB3, "steps[0].costs[1].cost": SB2,
                    **at("steps[0].selects[0]", zone="0x30001", number="0x5"),
                    **at("steps[0].selects[1]", zone="0x10064", number="0x5"),
                    **at("steps[0].effects[0]", target="0x1b0000", target_filters=0, target_filter=0, target_filter_value=0, action=39),
                    **at("steps[0].effects[1]", target="0x1c0000", target_filters=0, target_filter=0, target_filter_value=0, action=39),
                    "steps[1].effects[0].target_number": 5,
                    **at("steps[2].selects[0]", filter=2, filter_value=LIBERATOR, place=1, number="0x50002")},
            "_note": "BT07/004#0 frame (ACT VC LB4) with [CB3 & SB2], once per turn: all of your rear-guards to the top of the deck "
                     "(action 39 on 0x30001), then BT07/041#0's steps: look at five, up to five Liberators (part 193) called to "
                     "separate RCs, the rest to the bottom. 'In any order' as retail D-BT01/046#0: mode-5 selects (all of "
                     "them) of your rear-guards (0x30001) and of your locked cards (0x10064, 0x1400b7d49), then action 39 on "
                     "each list (0x1b0000 / 0x1c0000)"}},
    "BT15/012": {
        0: {"from": "DZ-BT08/011#1",
            "steps": {"1": "BT06/028#0:1"},
            "entries": {"steps[1].selects[0]": DECK_NAMED, "steps[1].effects[0]": TO_HAND},
            "set": {**LB4, **MAY, "steps": 2,
                    **at("steps[0].selects[0]", filters=2, filter=CLAN_AND, filter_value=GOLD_PALADIN, filter2=22, filter2_value=3,
                         chooser=256),
                    "steps[0].effects[0].action": 132,
                    **at("steps[1].selects[0]", zone="0x80001", filter_value=cid(12), number="0x10001", chooser=0),
                    "steps[1].effects[0].target": "0x1b0000"},
            "_note": "DZ-BT08/011#1 (end of your turn, event 70: ride a card from the soul) with LB4, up to one grade 3 Gold Paladin "
                     "(filters clan + grade =), ridden with action 132 (not as REST); step 1 = BT06/028#0's 'if you rode' (kind "
                     "102): a card named Liberator, Holy Shine Dragon from the soul to the hand"},
        1: {"from": "EB03/028#0",
            "clear": ["steps[0].conditions[0]"],
            "set": {"triggers[0].event": 1, **at("steps[0].costs[0]", filters=1, filter=2, filter_value=LIBERATOR)},
            "_note": "EB03/028#0 ([CB1] placed on RC from deck, look at the top card, up to one GP to an open RC, rest bottom) on "
                     "event 1 (placed on VC), [CB1 of a Liberator card], no vanguard condition"},
        2: LORD},
    "BT15/013": {0: {"from": "EB03/028#0",
                     "entries": {"steps[0].costs[0]": THIS_TOP, "steps[0].effects[0]": SHUFFLE,
                                 "steps[0].effects[1]": "EB03/028#0:steps[0].effects[0]"},
                     "set": {"triggers[0].event": 2,
                             **at("steps[0].costs[0]", zone="0x300001", filters=1, filter=2, filter_value=BBL)},
                     "_note": "EB03/028#0 (look at the top card, up to one GP to an open RC, rest bottom; GP vanguard, may pay) on "
                              "event 2 with the cost 'a Blaster Blade Liberator from your drop zone or soul (zone 0x30) on top of "
                              "your deck' (type 0xA, BT05/022#0) and the printed shuffle first"}},
    "BT15/025": {0: {"from": "BT03/041#0",
                     "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].effects[0]": POWER_EOT},
                     "set": {"circle": 2, "flags": 0, **at("triggers[0]", filter=2, filter_value=BBL),
                             "steps[0].conditions[0].filter_value": LIBERATOR, "steps[0].effects[0].amount": 5000},
                     "_note": "BT03/041#0 (event 64: your unit placed on RC) on RC with Blaster Blade Liberator (part 263), a Liberator "
                              "vanguard, +5000 until end of turn"}},
    "BT15/026": {0: {"from": "BT03/041#0",
                     "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].selects[0]": TURN_FACE_UP, "steps[0].effects[0]": FACE_UP},
                     "set": {"circle": 2, "flags": 0, **at("triggers[0]", filter=2, filter_value=BBL),
                             "steps[0].conditions[0].filter_value": LIBERATOR, "steps[0].selects[0].chooser": 0},
                     "_note": "as BT15/025, turning a damage card face up instead"}},
    "BT15/027": {0: {"from": "BT04/034#0",
                     "entries": {"steps[0].conditions[0]": VG_PART, "steps[0].costs[0]": CB_COST,
                                 "steps[0].conditions[1]": COUNT,
                                 **{f"steps[{k}].conditions[0]": COUNT for k in range(1, 5)},
                                 **{f"steps[{k}].effects[0]": POWER_EOB for k in range(0, 5)}},
                     "clear": ["steps[0].selects[0]"],
                     "set": {**MAY, "steps": 5, "steps[0].conditions[0].filter_value": LIBERATOR, "steps[0].costs[0].cost": CB1,
                             **steps_set(0, conditions1=dict(zone="0x30001", filters=1, filter=16, filter_value=GOLD_PALADIN,
                                                             count=1, count_compare=1),
                                         effects0=dict(action=2, amount=5000)),
                             **{k2: v for k in range(1, 5) for k2, v in steps_set(
                                 k, conditions0=dict(zone="0x30001", filters=1, filter=16, filter_value=GOLD_PALADIN, count=k + 1,
                                                     count_compare=1),
                                 effects0=dict(action=2, amount=5000)).items()}},
                     "_note": "BT04/034#0 (placed on GC, event 6) with a Liberator vanguard and [CB1] (may pay); steps 0-4: for k or "
                              "more Gold Paladin rear-guards +5000 shield (action 2) until end of that battle each, so 5000 per "
                              "rear-guard. Step 0 takes the first count (retail abilities have five steps at most): five "
                              "rear-guards give +25000 (four counted until 0.1.17); with none it does not trigger, nothing to gain"}},
    "BT15/028": {1: {"from": "BT09/047#0",
                     "steps": {"1": "D-LBT04/007#1:1"},
                     "entries": {"steps[0].costs[0]": SOUL_COST, "steps[0].effects[0]": "BT01/010#1:steps[0].effects[0]",
                                 "steps[0].effects[1]": SHUFFLE,
                                 "steps[1].selects[0]": DECK_NAMED, "steps[1].effects[0]": TO_TOP,
                                 "steps[1].conditions[0]": "D-SS11/054#1:steps[1].conditions[0]"},
                     "clear": ["steps[0].costs[1]"],
                     "set": {"steps": 2, **at("steps[0].conditions[0]", zone="0x20009", grade=3, grade_compare=1, filter_value=GOLD_PALADIN),
                             **at("steps[1].conditions[0]", kind=5, zone="0x1b0000", filters=0, filter=0, filter_value=0,
                                  count=0, count_compare=0),
                             **at("steps[0].selects[0]", filter=2, filter_value=BBL, number="0x10001"),
                             **at("steps[1].selects[0]", zone="0x40001", filter=2, filter_value=BBL, number="0x10001", chooser=256)},
                     "_note": "BT09/047#0 (ACT RC: cost, deck search up to one named card, shuffle) with [put this unit into soul], a "
                              "grade 3 or greater Gold Paladin vanguard: up to one Blaster Blade Liberator (part 263) revealed and put "
                              "into the hand (BT01/010#1's action 11 = reveal + to hand), shuffle; step 1: a Blaster Blade Liberator "
                              "from the hand on top of the deck (action 39). History: 0.1.6 did 8, 12, 39 in one step and the card "
                              "stayed in the deck (no game row puts a searched deck card on top after the shuffle); 0.1.7 gated step 1 "
                              "with kind 45 ('if you did') after [8, 11, 12] and step 1 never ran, the card stayed in the hand "
                              "(user 2026-11-06), so step 1 is ungated now",
                     "_close": "APPROX: the found card passes through the hand (step 1, gated on a card chosen in step 0 by kind 5 "
                               "on 0x1b0000 since 0.1.18, puts a Blaster Blade Liberator from the hand on top)"}},
    "BT15/050": {0: {"from": "BT08/087#0",
                     "entries": {"steps[0].costs[0]": THIS_BOTTOM, "steps[0].effects[0]": POWER_EOB},
                     "set": {"triggers[0].event": 3, "steps[0].conditions[0].filter_value": GOLD_PALADIN,
                             **at("steps[0].costs[0]", zone="0x30006", filters=1, filter=16, filter_value=GOLD_PALADIN),
                             "steps[0].effects[0].amount": 5000},
                     "_note": "BT08/087#0 (VC/RC, may pay, GP vanguard) on event 3 (attacks) with the cost 'another of your Gold Paladin "
                              "rear-guards to the deck bottom' (type 0xB on zone 0x30006), +5000 until end of that battle",
                     "_close": EXE_OK + "the cost selector's zone (0x30006) gives the candidates for every type (0x1402dcd80)"}},
    "BT15/051": {0: {"from": "EB02/015#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN},
                     "set": {**at("triggers[0]", event=2, filters=0, filter=0, filter_value=0),
                             "steps[0].conditions[0].filter_value": GOLD_PALADIN, "steps[0].effects[0].target_number": 5,
                             **at("steps[1].selects[0]", filters=2, filter=CLAN_AND, filter_value=GOLD_PALADIN, filter2=18, filter2_value=3)},
                     "_note": "EB02/015#0 (look, a card revealed to the hand, shuffle) on event 2 with a GP vanguard: look at five, up "
                              "to one grade 3 or greater Gold Paladin (filters clan AND grade >=)"}},
    "BT15/052": {0: reveal_g3_attack(GOLD_PALADIN)},
    "BT15/053": {0: aermo(GOLD_PALADIN, 2, SOLITARY_GANCELOT, "Solitary Liberator, Gancelot (part 278, BT14's card)")},
    "BT15/054": {0: {"from": "BT07/041#0",
                     "entries": {"steps[0].costs[0]": SOUL_COST},
                     "set": {**MAY, **at("steps[2].selects[0]", filter=2, filter_value=LIBERATOR)},
                     "_note": "BT07/041#0 (placed on RC from the deck, event 210, GP vanguard, [discard]: look at three, up to one GP "
                              "called, rest bottom) with [put this unit into soul] and a Liberator (part 193)"}},
    "BT15/055": {0: {"from": "BT06/079#0", "_note": "BT06/079#0: same text (an extra space broke the match)"}},
    "BT15/056": {1: {"from": "BT02/048#0",
                     "entries": {"steps[0].costs[1]": DISCARD, "steps[0].conditions[0]": VG_CLAN, "steps[0].effects[0]": DRAW},
                     "set": {"steps": 1, "steps[0].conditions[0].filter_value": GOLD_PALADIN, "steps[0].effects[0].amount": 1},
                     "_note": "BT02/048#0 (ACT RC [soul]) with [soul & discard a card], GP vanguard: draw a card"}},

    # ---- Kagero ----
    "BT15/004": {
        0: {"from": "EB01/034#2",
            "entries": {"steps[0].effects[1]": GRANT},
            "set": {**LB4, "triggers[0].filter_value": KAGERO, "steps[0].effects[0].amount": 10000, "steps[0].effects[1].amount": 3},
            "_note": "EB01/034#2 (break ride: a <<clan>> rides this unit, your vanguard +N) with LB4 (as BT12-BT14's break rides), "
                     "Kagero, +10000 and hidden row #3 granted until end of turn (action 88)"},
        1: {"from": "BT08/096#0", "set": {"steps[0].effects[0].amount": 2000},
            "_note": "BT08/096#0 (VC attacks, more rear-guards than the opponent -> +3000 EOB) with +2000"},
        2: LORD},
    "BT15/005": {
        0: {"from": "BT09/007#0",
            "entries": {"steps[0].costs[1]": LOCK_COST, "steps[0].selects[0]": LOCK_SELECT, "steps[0].effects[0]": LOCK,
                        "steps[1].conditions[0]": COUNT, "steps[1].effects[0]": POWER_EOT, "steps[1].effects[1]": GRANT_SELF},
            "clear": ["steps[0].effects[1]"],
            "set": {"steps": 2, "steps[0].costs[0].cost": CB1,
                    **at("steps[0].costs[1]", filters=1, filter=16, filter_value=KAGERO),
                    **at("steps[0].selects[0]", zone="0x30001", filters=1, filter=16, filter_value=KAGERO, number="0x40001", chooser=256),
                    **at("steps[1].conditions[0]", zone="0x10066", filters=0, filter=0, filter_value=0, count=5, count_compare=1),
                    "steps[1].effects[0].amount": 10000, "steps[1].effects[1].amount": 3},
            "_note": "BT09/007#0 frame (ACT VC LB4 [CB & retire]) with [CB1 & lock one of your Kagero rear-guards] and, in the same "
                     "step, up to four more Kagero rear-guards locked (action 242) = 'one or more'; step 1: five or more locked "
                     "cards (kind 7 on zone 0x10066) -> +10000 until end of turn and hidden row #3 granted (action 88)",
            "_close": "APPROX: zone 0x10066 counts any player's locked cards; 'lock one or more' = lock one as the cost plus up to four"},
        2: {"from": "BT05/005#1", "_note": "BT05/005#1: same text (Dragonic Overlord in soul -> +2000)"}},
    "BT15/014": {0: {"from": "BT04/013#0",
                     "steps": {"1": "BT01/002#0:0"},
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": DROP_SELECT, "steps[0].effects[0]": TO_BOTTOM,
                                 "steps[1].conditions[0]": PREV_DID, "steps[1].costs[0]": SB_COST},
                     "clear": ["steps[0].costs[0]"],
                     "set": {"steps": 2, "steps[0].conditions[0].filter_value": KAGERO,
                             **at("steps[0].selects[0]", filter=2, filter_value=OVERLORD, number="0x10001", chooser=256),
                             "steps[0].effects[0].target": "0x1b0000", "steps[1].costs[0].cost": SB1},
                     "_note": "BT04/013#0 frame (placed on RC, Kagero vanguard): up to one card with Overlord (part 2) from the drop "
                              "zone to the deck bottom (action 41); step 1 'if you did' (kind 45, D-LBT04/007#1): [SB1], BT01/002#0's "
                              "retire of an opponent's rear-guard"}},
    "BT15/015": {1: quintet(KAGERO)},
    "BT15/029": {1: {"from": "BT08/039#1",
                     "entries": {"steps[0].effects[0]": GRANT},
                     "clear": ["steps[0].effects[1]"],
                     "set": {**at("steps[0].selects[0]", zone="0x20001", filter=2, filter_value=OVERLORD, chooser=0),
                             "steps[0].effects[0].amount": 2},
                     "_note": "BT08/039#1 (ACT RC [soul]: a unit gets a row until end of turn, action 88) choosing your vanguard with "
                              "Overlord (part 2), granting hidden row #2"}},
    "BT15/058": {0: vg_hit_power(KAGERO, 3000)},
    "BT15/059": {0: reveal_g3_attack(KAGERO)},
    "BT15/060": {0: aermo(KAGERO, 1, DRAGONIC_OVERLORD, "Dragonic Overlord (id 15003, by name)")},
    "BT15/062": {0: vg_hit_power(KAGERO, 3000)},
    "BT15/063": {0: face_up_two(KAGERO)},

    # ---- Link Joker ----
    "BT15/000": {
        1: {"from": "BT07/004#0",
            "entries": {"steps[0].costs[1]": DISCARD},
            "clear": ["steps[0].selects[0]"],
            "set": {"steps[0].costs[0].cost": CB1, **at("steps[0].costs[1]", filters=1, filter=2, filter_value=REVERSE_MARK),
                    **at("steps[0].effects[0]", target=1, action=900)},
            "_note": "BT07/004#0's ACT VC LB4 frame with [CB1 & discard a card with Я (part 273)]: action 900 (was 560; engine 10.6.78, "
                     "nounlock.c): your opponent's locked cards stay locked in their next end phase (the end-phase unlock act skips "
                     "them). Text only until 2026-11-06"},
        2: {"from": "BT03/041#0",
            "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": LOCK},
            "set": {**ONCE, **at("triggers[0]", filter=2, filter_value=REVERSE_MARK)},
            "_note": "BT03/041#0 (VC: your unit placed on RC, event 64 + filter) with a unit with Я (part 273): lock an opponent's "
                     "rear-guard (D-SS04/001#1), once per turn (flag 1)"},
        3: {"from": "BT09/019#2",
            "entries": {"steps[0].effects[1]": POWER_EOT},
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].effects[0]", target="0x30001", target_filters=1, target_filter=2, target_filter_value=REVERSE_MARK,
                         amount=LINK_JOKER),
                    **at("steps[0].effects[1]", target="0x30001", target_filters=1, target_filter=2, target_filter_value=REVERSE_MARK,
                         amount=4000, duration="0x80000")},
            "_note": "BT09/019#2 ('this card is also a <<Gold Paladin>>', action 382 amount = clan) on VC for your rear-guards with "
                     "Я (target 0x30001 part 273) with clan 15, plus +4000 during your turn (duration 0x80000)",
            "_close": "handled: the game gave this row's 382 to one unit only (engine log 2026-11-06), so every Я unit "
                      "also carries BT09/019#2's own-card row (HIDDEN also_link_joker)"}},
    "BT15/006": {
        0: {"from": "BT03/041#0",
            "entries": {"steps[0].selects[0]": OPP_RG, "steps[0].effects[0]": LOCK, "steps[0].effects[1]": POWER_EOT},
            "set": {**LB4, **ONCE, **at("triggers[0]", filter=2, filter_value=REVERSE_MARK), "steps[0].effects[1].amount": 5000},
            "_note": "as BT15/000 #2 with LB4 and this unit +5000 until end of turn"},
        1: {"from": "BT09/019#2",
            "set": {"circle_count": 1, "circle": 1,
                    **at("steps[0].effects[0]", target="0x30001", target_filters=1, target_filter=2, target_filter_value=REVERSE_MARK,
                         amount=LINK_JOKER)},
            "_note": "BT09/019#2 (action 382) on VC: your rear-guards with Я are also Link Joker",
            "_close": "handled: the game gave this row's 382 to one unit only (engine log 2026-11-06), so every Я unit "
                      "also carries BT09/019#2's own-card row (HIDDEN also_link_joker)"},
        2: LORD},
    "BT15/016": {
        0: {"from": "BT02/015#0",
            "clear": ["steps[0].conditions[0]"],
            "set": {**LB4, "circle_count": 1, "circle": 1, "triggers[0].event": 590, "steps[0].effects[0].amount": 3000},
            "_note": "BT02/015#0 (AUTO, this unit +N until end of turn; the original author's BT12/063 frame) on VC with LB4 and no "
                     "vanguard condition, on engine event 590 (bt12_e1.c: your opponent's rear-guard is locked due to an effect "
                     "from one of your cards, one trigger per locked rear-guard): +3000 per lock. Until 0.1.15 a CONT "
                     "approximation (+3000 while any card is locked)"},
        1: {"from": "BT01/033#1",
            "entries": {"steps[0].effects[0]": LOCK},
            "set": {"triggers[0].event": 391, **at("steps[0].selects[0]", zone="0x3000e", chooser=256)},
            "_note": "BT01/033#1 (VC AUTO: choose a rear-guard) on event 391 (a card put into your damage zone, BT13/009): up to one "
                     "opponent's rear-guard locked (action 242)"}},
    "BT15/030": {0: {"from": "BT04/075#1",
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_PART},
                     "set": {**MAY, "circle_count": 2, "circle": "0x20001", "triggers[0].event": 14, "steps[0].costs[0].cost": CB1,
                             "steps[0].conditions[0].filter_value": STAR_VADER,
                             **at("steps[0].selects[0]", filter=2, filter_value=REVERSE_MARK)},
                     "_note": "BT04/075#1 (deck search: a card revealed to the hand, shuffle) on VC/RC event 14 (attack hits a vanguard) "
                              "with [CB1], a Star-vader vanguard (part 217), a card with Я (part 273)"}},
    "BT15/033": {0: per_reverse(LINK_JOKER, DROP_SELECT, dict(filter=2, filter_value=REVERSE_MARK, number="0x10001", chooser=0),
                                TO_HAND, dict(target="0x1b0000"), "a card with Я from the drop zone to the hand", cost=CB1)},
    "BT15/034": {0: {"from": "EB02/015#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": VG_CLAN, "steps[0].costs[0]": DISCARD},
                     "set": {**MAY, "circle_count": 2, "circle": "0x70001", **at("triggers[0]", event=9, filters=0, filter=0, filter_value=0),
                             **at("steps[0].conditions[0]", filter_value=LINK_JOKER, count_compare="0x10000"),
                             **at("steps[0].conditions[1]", zone="0x20009", filter_value=LINK_JOKER, grade=2, grade_compare=2),
                             **at("steps[0].costs[0]", filters=1, filter=2, filter_value=REVERSE_MARK),
                             "steps[0].effects[0].target_number": 5,
                             **at("steps[1].selects[0]", filters=1, filter=16, filter_value=LINK_JOKER, filter2=0, filter2_value=0)},
                     "_note": "EB02/015#0 (look, a card revealed to the hand, shuffle) on VC and soul (circle 0x70001), event 9 "
                              "(beginning of your ride phase): Link Joker vanguard of grade 2 or less (zone 0x20009 grade <= 2), "
                              "[discard a card with Я] (may pay): look at five, up to one Link Joker to the hand"}},
    "BT15/070": {0: {"from": "BT07/083#0",
                     "entries": {**{f"steps[{k}].conditions[0]": VG_CLAN for k in range(4)},
                                 **{f"steps[{k}].conditions[1]": COUNT for k in range(4)},
                                 **{f"steps[{k}].effects[0]": "BT07/083#0:steps[0].effects[0]" for k in range(1, 4)}},
                     "set": {"circle_count": 1, "circle": 2, "steps": 4,
                             **{k2: v for k in range(4) for k2, v in steps_set(
                                 k, conditions0=dict(filter_value=LINK_JOKER, count_compare="0x10000"),
                                 conditions1=dict(kind=1064, zone="0x30001", filters=1, filter=2, filter_value=REVERSE_MARK,
                                                  count=k + 1, count_compare=1),
                                 effects0=dict(action=1, amount=1000, amount2=0, duration="0x80000")).items()}},
                     "_note": "BT07/083#0 (CONT during your turn) on RC, four independent steps: Link Joker vanguard and k or more "
                              "DIFFERENT names among your rear-guards with Я (engine 10.6.93 condition 1064, part 273; kind 7 "
                              "counted every such rear-guard until 0.1.18) -> +1000 each; hidden CONT row #1 adds the fifth"}},
    "BT15/072": {0: per_reverse(LINK_JOKER, TURN_FACE_UP, dict(chooser=0), FACE_UP, {}, "a damage card turned face up")},

    # ---- Megacolony ----
    "BT15/018": {
        0: {"from": "EB03/004#0",
            "entries": {"steps[0].conditions[0]": ALL_RESTED, "steps[0].effects[1]": POWER_EOB, "steps[0].effects[2]": CRIT_EOB},
            "set": {**at("steps[0].costs[0]", cost=CB2, filters=1, filter=2, filter_value=MACHINING),
                    **at("steps[0].selects[0]", number="0x10001", chooser=0), "steps[0].effects[1].amount": 10000,
                    **at("steps[0].effects[2]", target="0x210000", duration=2)},
            "_note": "EB03/004#0 (LB4 attacks a vanguard, [CB3], may pay: opponent's rear-guards cannot stand) with [CB2 of Machining "
                     "cards], all of the opponent's units REST (kind 281, BT01/039#0), one rear-guard, +10000 / +1 critical EOB"},
        1: {"from": "BT02/057#0",
            "entries": {"steps[0].costs[0]": SB_COST, "steps[0].effects[0]": REST_UNIT, "steps[0].effects[1]": POWER_EOT},
            "set": {"circle_count": 1, "circle": 1, **at("steps[0].costs[0]", cost=SB1, filters=1, filter=2, filter_value=MACHINING),
                    "steps[0].effects[0].target": "0xe000e", "steps[0].effects[1].amount": 2000},
            "_note": "BT02/057#0 (ACT [cost] +N EOT) on VC with [SB1 of a Machining card]: REST all of the opponent's rear-guards "
                     "(action 94 on 0xe000e, BT04/031#1's target) and +2000 until end of turn"},
        2: LORD},
    "BT15/019": {
        0: {"from": "EB01/034#2",
            "entries": {"steps[0].effects[1]": REST_UNIT, "steps[0].effects[2]": CANNOT_STAND},
            "set": {**LB4, "triggers[0].filter_value": MEGACOLONY, "steps[0].effects[0].amount": 10000,
                    "steps[0].effects[1].target": "0x29000e", "steps[0].effects[2].target": "0x29000e"},
            "_note": "EB01/034#2 (break ride: your vanguard +N) with Megacolony, +10000, REST all of the opponent's units (action 94 on "
                     "0x29000e = their VC + RC) and they cannot stand next stand phase (action 146)",
            "_close": EXE_OK + "zone high 0x29 (VC + RC) is a zone_high_resolve zone; low 0xe = the opponent's"},
        1: {"from": "BT01/039#0", "set": {"steps[0].effects[0].amount": 2000},
            "_note": "BT01/039#0 (CONT VC during your turn, all of the opponent's units REST -> +3000) with +2000"},
        2: LORD},
    "BT15/020": {1: quintet(MEGACOLONY)},
    "BT15/042": {0: {"from": "BT08/087#0",
                     "entries": {"steps[0].conditions[1]": ALL_RESTED},
                     "set": {"circle_count": 0, "circle": 0, "triggers[0].event": 2,
                             **at("steps[0].conditions[0]", filter_value=MEGACOLONY, count_compare="0x10000")},
                     "_note": "BT08/087#0 ([discard] attack hits, <<clan>> vanguard, may pay: draw) on event 2 (placed on RC) with a "
                              "Megacolony vanguard and all of the opponent's units REST (kind 281)"}},
    "BT15/095": {0: {"from": "BT04/016#1",
                     "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": VG_CLAN},
                     "set": {**MAY, "circle_count": 2, "circle": "0x20001",
                             **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=MACHINING),
                             "steps[0].conditions[0].filter_value": MEGACOLONY},
                     "_note": "BT04/016#1 (VC: attack hits a vanguard, an opponent's rear-guard cannot stand) on VC/RC with [CB1 of a "
                              "Machining card] (may pay) and a Megacolony vanguard"}},
    "BT15/096": {0: {"from": "BT02/076#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN},
                     "clear": ["steps[0].costs[0]"],
                     "set": {**at("triggers[0]", join=1, event=2), **at("triggers[1]", join=0, event=0),
                             "steps[0].conditions[0].filter_value": MEGACOLONY},
                     "_note": "BT02/076#0 ([CB2] placed on VC or RC: an opponent's rear-guard cannot stand) on event 2 only, no cost, "
                              "Megacolony vanguard"}},
    "BT15/098": {0: {"from": "PR/0048#0",
                     "clear": ["steps[0].costs[0]"],
                     "set": {**at("triggers[0]", filter=2, filter_value=MACHINING)},
                     "_note": "PR/0048#0 (RC [CB1] attack hits a vanguard in the battle this boosted a Megacolony: cannot stand) with "
                              "no cost, boosting a unit with Machining (part 116)"}},
    "BT15/099": {1: {"from": "BT02/048#0",
                     "entries": {"steps[0].selects[0]": "BT09/092#0:steps[0].selects[0]", "steps[0].effects[0]": STAND_CHOSEN,
                                 "steps[0].effects[1]": CHOSEN_POWER},
                     "set": {"steps": 1, **at("steps[0].selects[0]", zone="0x30006", filter=2, filter_value=MACHINING),
                             "steps[0].effects[1].amount": 3000},
                     "_note": "BT02/048#0 (ACT RC [soul]) with BT09/092#0's 'up to one' select on your other rear-guards with Machining: "
                              "STAND it (action 17) and +3000 until end of turn"}},
    "BT15/102": {
        0: {"from": "D-BT03/094#1", "_note": "D-BT03/094#1 (the 16-copies text row, kind 1, no effect); the limit itself is the card "
                                             "stat deck_limit 16 (master +0x64), as BT11/102"},
        1: {"from": "BT09/046#0",
            "entries": {"steps[0].effects[0]": POWER_EOT},
            "clear": ["steps[0].costs[0]", "steps[0].effects[1]"],
            "set": {**at("steps[0].conditions[0]", zone="0x80001", filter=2, filter_value=MACHINING), "steps[0].effects[0].amount": 3000},
            "_note": "BT09/046#0 (placed on VC or RC, condition) with 'a card with Machining in your soul' (kind 5 zone 0x80001 part "
                     "116): +3000 until end of turn"}},

    # ---- Pale Moon ----
    "BT15/007": {
        0: {"from": "BT07/004#0",
            "steps": {"1": "BT07/004#0:0"},
            "entries": {"steps[0].effects[0]": SC},
            "clear": ["steps[0].selects[0]", "steps[1].costs[0]"],
            "set": {**ONCE, "steps": 2, **at("steps[0].costs[0]", cost=CB2, filters=1, filter=2, filter_value=SILVER_THORN),
                    "steps[0].effects[0].amount": 2,
                    **at("steps[1].selects[0]", zone="0x80077", filters=2, filter=CLAN_AND, filter_value=PALE_MOON, filter2=10,
                         filter2_value=1, filter3=0, filter3_value=0, grade=6, grade_compare=2, place=4, number="0x50022", chooser=256)},
            "_note": "BT07/004#0 (Luquier: ACT VC LB4 [CB3], Pale Moon cards from the soul to separate RCs) with [CB2 of Silver Thorn "
                     "cards], once per turn. Two steps (review 2026-11-05: a step chooses before its effects run, so in one step "
                     "the two charged cards could not be chosen): step 0 Soul-Charge 2, step 1 (BT07/004#0's step without its cost) "
                     "up to five Pale Moon units with the sum of their grades 6 or less (D-BT13/011#1's select: zone low 0x77, grade 6 "
                     "compare 2, number mode 0x22, place 4), called to separate RCs",
            "_close": "superseded: this row is replaced further down by the engine form (zone low 0xFD, engine 10.6.86 dzbt11_e5.c: the total-grade select with a fixed X; engine self test + vgsim mirror)"},
        2: LORD},
    "BT15/035": {0: {"from": "BT07/004#0",
                     "entries": {"steps[0].costs[1]": SOUL_OWN_COST},
                     "set": {**ONCE, "steps[0].costs[0].cost": CB1, **at("steps[0].costs[1]", filter_value=PALE_MOON, cost="0x20004"),
                             **at("steps[0].selects[0]", filters=1, filter=16, filter_value=PALE_MOON, filter2=0, filter2_value=0,
                                  filter3=0, filter3_value=0, number="0x20002", chooser=0)},
                     "_note": "BT07/004#0 (ACT VC LB4: Pale Moon cards from the soul to separate RCs) with [CB1 & two of your Pale Moon "
                              "rear-guards into soul] (cost 0x20004, BT03/002#1's type), two Pale Moon from the soul called, once per turn"}},
    "BT15/036": {0: {"from": "BT04/013#0",
                     "entries": {"steps[0].costs[0]": SOUL_OWN_COST, "steps[0].conditions[0]": VG_CLAN, "steps[0].selects[0]": SOUL_SELECT,
                                 "steps[0].effects[0]": CALL},
                     "set": {**MAY, **at("steps[0].costs[0]", zone="0x30006", filter=2, filter_value=SILVER_THORN),
                             "steps[0].conditions[0].filter_value": PALE_MOON,
                             **at("steps[0].selects[0]", filters=2, filter=PART_AND, filter_value=SILVER_THORN, filter2=3,
                                  filter2_value=cid(36), filter3=0, filter3_value=0, number="0x10002", chooser=0)},
                     "_note": "BT04/013#0 frame (placed on RC, may pay) with [another of your rear-guards with Silver Thorn into soul], "
                              "Pale Moon vanguard: a Silver Thorn card not named Silver Thorn Assistant, Zelma (filter 3 = different "
                              "name from id 17636) from the soul called to RC"}},
    "BT15/078": {0: {"from": "BT07/004#1",
                     "entries": {"steps[0].conditions[0]": VG_CLAN},
                     "set": {"circle": 2, **at("triggers[0]", event=906, filter=2, filter_value=SILVER_THORN), "steps[0].conditions[0].filter_value": PALE_MOON},
                     "_note": "BT07/004#1 (VC: your Pale Moon placed on RC from soul, event 395 -> +3000 EOT) on RC with a Silver Thorn "
                              "unit (part 252) and a Pale Moon vanguard, on engine event 906 (10.6.92 otherev.c: the game's 395 for "
                              "your OTHER units only; until 0.1.16 on 395, which also took this unit itself)"}},
    "BT15/079": {0: {"from": "BT07/039#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].effects[1]": SCHEDULE},
                     "set": {**at("triggers[0]", event=395, grade=0, filter_value=PALE_MOON), "steps[0].conditions[0].filter_value": PALE_MOON,
                             "steps[0].effects[1].amount": 1},
                     "_note": "BT07/039#0 (soul AUTO: when another of your <<clan>> is placed on VC, you may call this card) on event 395 "
                              "(placed on RC from soul), Pale Moon vanguard; action 65 schedules hidden row #1 (this unit into soul at "
                              "the end of the turn)"}},
    "BT15/081": {1: {"from": "BT02/048#0",
                     "entries": {"steps[0].effects[0]": LOOK, **{f"steps[1].selects[{i}]": LOOKED_CALL_SELECT for i in range(3)},
                                 **{f"steps[1].effects[{i}]": TO_SOUL_ALL for i in range(3)}, "steps[2].effects[0]": SHUFFLE},
                     "clear": ["steps[1].conditions[0]"],
                     "set": {"steps": 3, "steps[0].effects[0].target_number": 5,
                             **{k2: v for i, g in enumerate((3, 2, 1)) for k2, v in {
                                 **at(f"steps[1].selects[{i}]", filters=2, filter=PART_AND, filter_value=SILVER_THORN, filter2=22,
                                      filter2_value=g, place=0, number="0x10001", chooser=256),
                                 **at(f"steps[1].effects[{i}]", target=0x1b0000 + i * 0x10000, target_filters=0, target_filter=0,
                                      target_filter_value=0)}.items()}},
                     "_note": "BT02/048#0 (ACT RC [soul]): look at five (action 9); step 1: three selects on the looked cards (Silver Thorn "
                              "AND grade = 3 / 2 / 1, up to one each) into the soul (action 22 on 0x1b/0x1c/0x1d0000); step 2 shuffle"}},

    # ---- Shadow Paladin ----
    "BT15/001": {
        0: {"from": "BT06/001#0",
            "entries": {"steps[0].costs[0]": CB_COST, "steps[0].conditions[0]": MORE_RG, "steps[0].effects[1]": CRIT_EOB},
            "set": {**MAY, **at("steps[0].costs[0]", cost=CB1, filters=1, filter=2, filter_value=REVENGER),
                    **at("steps[0].effects[1]", target="0x210000", duration=2)},
            "_note": "BT06/001#0 (LB4 attacks a vanguard: +5000 EOB) with [CB1 of a Revenger card] (may pay), more rear-guards than "
                     "the opponent (kind 43, BT06/079#0), +1 critical EOB"},
        1: {"from": "BT01/009#0",
            "entries": {"steps[0].costs[0]": RETIRE_OWN_COST, "steps[0].selects[0]": OPP_CHOOSES_RG, "steps[0].effects[0]": RETIRE},
            "clear": ["steps[0].effects[1]"],
            "set": {**MAY, **at("steps[0].costs[0]", filter_value=SHADOW_PALADIN, cost="0x10007")},
            "_note": "BT01/009#0 (VC: beginning of your main phase, event 58) with [retire one of your Shadow Paladin rear-guards] (may "
                     "pay): your opponent chooses one of their rear-guards (BT03/002#1's select) and it is retired"}},
    "BT15/002": {
        0: {"from": "BT04/001#1",
            "steps": {"1": DEAL_DAMAGE_STEP},
            "clear": ["steps[0].effects[1]", "steps[1].effects[1]"],
            "set": {**LB4, "steps": 2, "steps[0].costs[0].cost": CB1, **at("steps[0].costs[1]", filter=2, filter_value=REVENGER, cost="0x20007")},
            "_note": "BT04/001#1 (Phantom Blaster Dragon's ACT: [CB2 & retire three SP rear-guards] +10000/+1 crit EOT) with LB4, [CB1 "
                     "& retire two Revengers (part 218)], +10000 only; step 1 = DZ-BT04/002#1's 'opponent's damage zone four or less: "
                     "choose their vanguard, deal one damage' (action 26)"},
        1: {"from": "BT04/001#0",
            "set": {**at("steps[0].conditions[0]", filter=2, filter_value=MORDRED), "steps[0].effects[0].amount": 2000},
            "_note": "BT04/001#0 (named card in soul -> +N) with the part 'Illusionary Revenger, Mordred Phantom' (282, BT12's card is "
                     "in another mod) and +2000"}},
    "BT15/009": {0: {"from": "BT04/013#0",
                     "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].effects[0]": TOP_TO_DAMAGE_FD, "steps[0].effects[1]": DRAW},
                     "clear": ["steps[0].selects[0]"],
                     "set": {**MAY, "steps[0].costs[0].cost": CB1, "steps[0].conditions[0].filter_value": SHADOW_PALADIN,
                             "steps[0].effects[1].amount": 2},
                     "_note": "BT04/013#0 frame (placed on RC [CB], may pay) with [CB1], Shadow Paladin vanguard: the top card face down "
                              "into the damage zone (action 319, BT06/001#1) and draw two"}},
    "BT15/010": {1: quintet(SHADOW_PALADIN)},
    "BT15/021": {0: {"from": "BT04/002#0",
                     "set": {**MAY, "steps[0].costs[0].cost": CB1, "steps[0].conditions[0].filter_value": SHADOW_PALADIN,
                             **at("steps[0].selects[0]", filter_value=SHADOW_PALADIN, grade=0, grade_compare=5, place=1, number="0x20002")},
                     "_note": "BT04/002#0 ([CB2] placed on VC or RC, <<clan>> vanguard: deck search, call, shuffle) with [CB1], up to two "
                              "grade 0 Shadow Paladins (grade compare 5 = equal) to separate open RCs (place 1)"}},
    "BT15/023": {0: {"from": "BT04/002#0",
                     "entries": {"steps[0].effects[2]": SCHEDULE},
                     "clear": ["steps[0].costs[0]"],
                     "set": {"steps[0].conditions[0].filter_value": SHADOW_PALADIN,
                             **at("steps[0].selects[0]", filter=2, filter_value=REVENGER, grade=1, grade_compare=2, place=3, number="0x10002"),
                             "steps[0].effects[2].amount": 1},
                     "_note": "BT04/002#0 (placed on VC or RC, deck search to the same column, place 3, shuffle) without cost: up to one "
                              "grade 1 or less Revenger (part 218); action 65 schedules hidden row #1 (BT09/022#1: the called unit to "
                              "the deck bottom at the end of the turn, target 0x6b0000 as BT14's Grenjin)"}},
    "BT15/024": {1: {"from": "EB03/026#1",
                     "entries": {"steps[0].selects[0]": DECK_SEARCH, "steps[0].effects[0]": CALL_REST, "steps[0].effects[1]": SHUFFLE},
                     "set": {**at("triggers[0]", filter=2, filter_value=PHANTOM),
                             **at("steps[0].selects[0]", filter_value=SHADOW_PALADIN, grade=1, grade_compare=2, place=1, number="0x20002")},
                     "_note": "EB03/026#1 (RC [CB1 & soul], event 30: attack hits a vanguard in the battle this boosted a unit, may pay) "
                              "boosting a unit with Phantom (part 283): up to two grade 1 or less Shadow Paladins from the deck called "
                              "at REST (action 29) to separate RCs, shuffle"}},
    "BT15/044": {0: rg_placed_power(SHADOW_PALADIN, 19, 1, "grade 1 or less (filter 19)")},   # 2026-11-14 tester: card says 1 or less
    "BT15/046": {0: aermo(SHADOW_PALADIN, 2, MORDRED, "Illusionary Revenger, Mordred Phantom (part 282)")},
    "BT15/047": {0: rg_placed_power(SHADOW_PALADIN, 19, 0, "grade 0 or less (filter 19)")},
    "BT15/048": {0: {"from": "TD06/012#0",
                     "set": {**at("triggers[0]", filter=2, filter_value=PHANTOM), "steps[0].effects[0].amount": 6000},
                     "_note": "TD06/012#0 ([SB1] boosts a named unit -> boosted +N EOB) boosting a unit with Phantom (part 283), +6000"}},
}
HAND["BT15/080"] = HAND["BT15/079"]
# Fixes made directly in the specs on 2026-11-06 (Venus Luquier 0.1.10, The Яe-birth 0.1.11, Dragonic Burnout 0.1.13;
# the engine cards "Omega" Glendios #0 / Cold Death Dragon 0.1.11 (actions 561 / 562, now 901 / 902) and Rubidium 0.1.12 (563, now 903; engine 10.6.89)),
# copied here exactly so apply_hand.py (quick_fix.py) does not undo them. Edit these, not the entries above.
_SPEC_FIXES = {
    'BT15/007': {'from': 'BT07/004#0',
                 'steps': {'1': 'BT07/004#0:0'},
                 'entries': {'steps[0].effects[0]': 'BT03/055#0:steps[0].effects[0]'},
                 'clear': ['steps[0].selects[0]', 'steps[1].costs[0]'],
                 'set': {'flags': 1,
                         'steps': 2,
                         'steps[0].costs[0].cost': '0x20001',
                         'steps[0].costs[0].filters': 1,
                         'steps[0].costs[0].filter': 2,
                         'steps[0].costs[0].filter_value': 252,
                         'steps[0].effects[0].amount': 2,
                         'steps[1].selects[0].zone': '0x800E3',   # 0xFD until engine 10.6.145 (0xFD is the author's collab_mk.c now)
                         'steps[1].selects[0].filters': 2,
                         'steps[1].selects[0].filter': '0x10010',
                         'steps[1].selects[0].filter_value': 18,
                         'steps[1].selects[0].filter2': 10,
                         'steps[1].selects[0].filter2_value': 1,
                         'steps[1].selects[0].filter3': 0,
                         'steps[1].selects[0].filter3_value': 0,
                         'steps[1].selects[0].grade': 6,
                         'steps[1].selects[0].grade_compare': 2,
                         'steps[1].selects[0].place': 0,
                         'steps[1].selects[0].number': '0x50022',
                         'steps[1].selects[0].chooser': 256},
                 '_note': 'BT07/004#0 (Luquier: ACT VC LB4 [CB3], Pale Moon cards from the soul to separate RCs) with [CB2 of '
                          'Silver Thorn cards], once per turn. Two steps (review 2026-11-05: a step chooses before its effects '
                          'run, so in one step the two charged cards could not be chosen): step 0 Soul-Charge 2, step 1 '
                          "(BT07/004#0's step without its cost) up to five Pale Moon units with the sum of their grades 6 or less "
                          '(zone low 0xFD = engine 10.6.86 total-grade select with the fixed X = grade 6, compare 2, number mode '
                          '0x22; place 0 = separate RCs as BT07/004), called to separate RCs',
                 '_close': "2026-11-06: was zone low 0x77 + place 4. In game nothing could be called (user report): the game's "
                           "0x77 takes X from the last history-0x11 card (none here -> matches nothing) and place 4 is Alden's "
                           "'same column'. Now 0xFD (engine 10.6.86). Check in game: the sum stays <= 6 while picking."},
    'BT15/005': {'from': 'BT09/007#0',
                 'entries': {'steps[0].costs[1]': 'D-SS04/001#1:steps[0].costs[1]',
                             'steps[0].selects[0]': 'D-SS04/001#1:steps[0].selects[0]',
                             'steps[0].effects[0]': 'D-SS04/001#1:steps[0].effects[0]',
                             'steps[1].conditions[0]': 'BT06/089#0:steps[0].conditions[0]',
                             'steps[1].effects[0]': 'BT09/007#0:steps[0].effects[0]',
                             'steps[1].effects[1]': 'BT01/004#1:steps[0].effects[1]'},
                 'clear': ['steps[0].effects[1]'],
                 'set': {'steps': 2,
                         'steps[0].costs[0].cost': '0x10001',
                         'steps[0].costs[1].filters': 1,
                         'steps[0].costs[1].filter': 16,
                         'steps[0].costs[1].filter_value': 8,
                         'steps[0].selects[0].zone': '0x30001',
                         'steps[0].selects[0].filters': 1,
                         'steps[0].selects[0].filter': 16,
                         'steps[0].selects[0].filter_value': 8,
                         'steps[0].selects[0].number': '0x40001',
                         'steps[0].selects[0].chooser': 256,
                         'steps[1].conditions[0].zone': '0x10064',
                         'steps[1].conditions[0].filters': 0,
                         'steps[1].conditions[0].filter': 0,
                         'steps[1].conditions[0].filter_value': 0,
                         'steps[1].conditions[0].count': 5,
                         'steps[1].conditions[0].count_compare': 1,
                         'steps[1].effects[0].amount': 10000,
                         'steps[1].effects[1].amount': 3},
                 '_note': 'BT09/007#0 frame (ACT VC LB4 [CB & retire]) with [CB1 & lock one of your Kagero rear-guards] and, in '
                          "the same step, up to four more Kagero rear-guards locked (action 242) = 'one or more'; step 1: five or "
                          'more locked cards you have (kind 7 on zone 0x10064) -> +10000 until end of turn and hidden row #3 '
                          'granted (action 88). INTENDED (user 2026-11-07): lock one, then choose up to four more is how the 3DS '
                          'games play it; do not turn it into one "lock one or more" cost (that was 0.1.19 only)'},
    'BT15/014': {'from': 'BT04/013#0',
                 'steps': {'1': 'BT01/002#0:0'},
                 'entries': {'steps[0].conditions[0]': 'BT04/010#0:steps[0].conditions[0]',
                             'steps[0].selects[0]': 'BT06/028#0:steps[0].selects[0]',
                             'steps[0].effects[0]': 'EB03/028#0:steps[1].effects[1]',
                             'steps[1].conditions[0]': 'DZ-LBT01/023#0:steps[1].conditions[0]',
                             'steps[1].costs[0]': 'PR/0005#0:steps[0].costs[0]'},
                 'clear': ['steps[0].costs[0]'],
                 'set': {'steps': 2,
                         'steps[0].conditions[0].filter_value': 8,
                         'steps[0].selects[0].filter': 2,
                         'steps[0].selects[0].filter_value': 2,
                         'steps[0].selects[0].number': '0x10001',
                         'steps[0].selects[0].chooser': 256,
                         'steps[0].effects[0].target': '0x1b0000',
                         'steps[1].costs[0].cost': '0x10002',
                         'flags': '0x10000'},
                 '_note': 'BT04/013#0 frame (placed on RC, Kagero vanguard): up to one card with Overlord (part 2) from the drop '
                          "zone to the deck bottom (action 41); step 1 'if you put a card this way' (kind 28 + flags 0x10000, as "
                          "DZ-LBT01/023#0): [SB1], BT01/002#0's retire of an opponent's rear-guard",
                 '_close': "2026-11-06 (user: 'puts the overlord back but does not then ask to pay a cost of Soul Blast 1'): step "
                           "1 used kind 45, which is the game's 'if you CALLED a card' (DZ-BT03/037 #1 checks its call two steps "
                           "earlier), so it never held after a deck-bottom move; now kind 28 as DZ-LBT01/023 'you may put it on "
                           "the bottom of the deck. If you put a card, [EB3]'."},
    'BT15/000': {'from': 'DZ-BT07/004#0',
                 'clear': ['steps[1]', 'steps[0].costs[0]', 'steps[0].selects[0]'],
                 'set': {'keyword': 26,
                         'active_kind': 1,
                         'active_value': 5,
                         'steps[0].conditions[0].kind': 7,
                         'steps[0].conditions[0].zone': '0x10065',
                         'steps[0].conditions[0].count': 5,
                         'steps[0].conditions[0].count_compare': 1,
                         'steps[0].effects[0].target': '0x210000',
                         'steps[0].effects[0].action': 901},
                 '_note': "DZ-BT07/004#0's AUTO VC 'at the beginning of your main phase' (event 58) frame, LB5 (keyword 26, active "
                          "1/5); condition kind 7 on zone 0x10065 (zone low 0x65 = your opponent's locked cards, qualifier "
                          "0x1400b7d59) >= 5; action 901 (was 561; engine 10.6.87 winaction.c): you win the game (the opponent's fighter gets "
                          'the lost flag). Placeholder until 2026-11-06.'},
    'BT15/031': {'from': 'BT04/013#0',
                 'entries': {'steps[0].conditions[0]': 'BT04/010#0:steps[0].conditions[0]',
                             'steps[0].costs[0]': 'BT02/057#0:steps[0].costs[0]',
                             'steps[1].selects[0]': 'D-SS09/001#0:steps[1].selects[0]',
                             'steps[1].effects[1]': 'D-SS09/001#0:steps[1].effects[0]'},
                 'clear': ['steps[0].selects[0]'],
                 'set': {'flags': '0x10000',
                         'steps': 3,
                         'steps[0].conditions_count': 2,
                         'steps[0].conditions[0].filter_value': 15,
                         'steps[0].conditions[1].kind': 7,
                         'steps[0].conditions[1].zone': '0x10065',
                         'steps[0].conditions[1].count': 1,
                         'steps[0].conditions[1].count_compare': 1,
                         'steps[0].costs[0].cost': '0x10001',
                         'steps[0].effects[0].target': '0x19000e',
                         'steps[0].effects[0].target_number': 1,
                         'steps[0].effects[0].action': 174,
                         'steps[0].effects[0].amount': 0,
                         'steps[0].effects[0].duration': 0,
                         'steps[1].effects_count': 2,
                         'steps[1].effects[0].target': '0x1b0000',
                         'steps[1].effects[0].action': 902,
                         'steps[2].effects_count': 1,
                         'steps[2].effects[0].target': '0x1f0000',
                         'steps[2].effects[0].action': 242},
                 '_note': "BT04/013#0 AUTO 'placed on RC' frame with Ruin Magician's [CB1] + 'Link Joker vanguard' (BT04/010#0 cond, "
                          "clan 15) and 'your opponent has a locked card' (kind 7 on zone 0x10065 >= 1); step 0: action 174 "
                          "remembers the opponent's top card (target 0x19000E, 1, as D-PR/096); step 1: D-SS09/001's select on the "
                          'remembered list with chooser 1 (the OPPONENT picks), action 902 (was 562; engine 10.6.87 facedown.c: its RC '
                          'placement fires no placement events = put, not called), action 4 puts it on the RC the opponent picks; '
                          'step 2: action 242 locks the unit this ability called (0x1F0000). Placeholder until 2026-11-06.',
                 '_close': 'Check in game: the opponent picks the RC (an occupied RC loses its unit to the drop as with any '
                           "placement), the card arrives locked (face down), and none of the opponent's 'placed on RC' abilities "
                           'trigger for it.'},
    'BT15/032': {'from': 'BT01/011#1',
                 'entries': {'steps[0].costs[0]': 'D-BT01/051#0:steps[0].costs[0]'},
                 'set': {'steps[0].conditions_count': 1,
                         'steps[0].conditions[0].kind': 5,
                         'steps[0].conditions[0].zone': '0x20001',
                         'steps[0].conditions[0].filters': 1,
                         'steps[0].conditions[0].filter': 1,
                         'steps[0].conditions[0].filter_value': 17600,
                         'steps[0].selects[0].zone': '0x30001',
                         'steps[0].selects[0].filters': 1,
                         'steps[0].selects[0].filter': 2,
                         'steps[0].selects[0].filter_value': 273,
                         'steps[0].selects[0].number': '0x10001',
                         'steps[0].effects[0].target': '0x1b0000',
                         'steps[0].effects[0].action': 903,
                         'steps[0].effects[0].duration': 0},
                 '_note': "Perfect Guard BT01/011#1's AUTO 'placed on GC' (event 6) frame with D-BT01/051's [Retire this unit] cost "
                          '(zone 0x210000, cost 7); \'a card named Star-vader, "Omega" Glendios on your VC\' = kind 5 on 0x20001 '
                          'with filter 1 = card 17600; choose one of your rear-guards with Я (filter 2 = name part 273); action 903 (was 563) '
                          "(engine 10.6.88 redirect.c): the defender's attacked record becomes that unit and the Guard additionals "
                          "(guardians' shields, kind 4) on the old one move to it. Placeholder until 2026-11-06 (user: 'Rubudium "
                          "just does not proc at all').",
                 '_close': 'Check in game: the attack now battles the chosen Я rear-guard (a hit retires it, no damage check), the '
                           "guardians' shield counts for it, the vanguard is not hit. The attack arrow is not redrawn (cosmetic)."},
}
for _code, _enc in _SPEC_FIXES.items():
    HAND.setdefault(_code, {})[0] = _enc

HIDDEN = {
    "BT15/008": [{"from": "BT08/005#2",
                  "entries": {"steps[0].conditions[0]": NOT_HIT},
                  "clear": ["steps[0].costs[0]"],
                  "set": {"flags": 0, "triggers[0].event": 11},
                  "_note": "hidden row #3 (granted by #0): BT08/005#2 (Maelstrom's granted row: draw, retire an opponent's rear-guard) on "
                           "event 11 (end of the battle this unit attacked) if that attack did not hit (kind 250, DZ-BT07/123#2), no cost"}],
    "BT15/004": [{"from": "BT08/005#2",
                  "entries": {"steps[0].costs[0]": CB_COST, "steps[0].costs[1]": DISCARD, "steps[0].effects[0]": STAND_SELF},
                  "clear": ["steps[1].selects[0]", "steps[1].effects[0]"],
                  "set": {**MAY_ONCE, "steps": 1, "triggers[0].event": 49, "steps[0].costs[0].cost": CB1,
                          **at("steps[0].costs[1]", filters=1, filter=16, filter_value=KAGERO)},
                  "_note": "hidden row #3 (granted by #0): VC, event 49 (end of the battle this unit attacked a rear-guard, D-BT03/023#0), "
                           "[CB1 & discard a Kagero] (may pay): STAND this unit, once per turn"}],
    "BT15/005": [{"from": "BT08/005#2",
                  "entries": {"steps[0].costs[0]": DISCARD, "steps[0].effects[0]": STAND_SELF},
                  "clear": ["steps[1].selects[0]", "steps[1].effects[0]"],
                  "set": {**MAY_ONCE, "steps": 1, "triggers[0].event": 123,
                          **at("steps[0].costs[0]", filters=1, filter=16, filter_value=KAGERO, cost="0x20003")},
                  "_note": "hidden row #3 (granted by #0): VC, event 123 (end of the battle this unit attacked a vanguard), [discard two "
                           "Kagero] (may pay): STAND this unit, once per turn"}],
    "BT15/029": [{"from": "BT01/033#1",
                  "set": {"kind": 0, "steps[0].selects[0].zone": "0x3000e"},
                  "_note": "hidden row #2 (granted by #1): BT01/033#1 (VC: when this unit's attack hits, event 24, choose a rear-guard "
                           "and retire it) on an opponent's rear-guard"}],
    "BT15/070": [{"from": "BT07/083#0",
                  "entries": {"steps[0].conditions[0]": VG_CLAN, "steps[0].conditions[1]": COUNT},
                  "set": {"circle_count": 1, "circle": 2,
                          **at("steps[0].conditions[0]", filter_value=LINK_JOKER, count_compare="0x10000"),
                          **at("steps[0].conditions[1]", kind=1064, zone="0x30001", filters=1, filter=2, filter_value=REVERSE_MARK, count=5, count_compare=1),
                          **at("steps[0].effects[0]", action=1, amount=1000, amount2=0, duration="0x80000")},
                  "_note": "hidden CONT row #1 (always on, no text): the fifth +1000 of Erbium's #0 (five or more rear-guards with Я)"}],
    "BT15/079": [{"from": EOT_BOTTOM,
                  "set": {**at("steps[0].effects[0]", target="0x210000", action=22)},
                  "_note": "hidden row #1 (scheduled by #0): at the end of the turn this unit into the soul (action 22 on this unit)",
                  "_close": "exe-checked 2026-11-09 (notes/vgsim/guess_audit_20261109.md): action 65 on this card is retail BT09/022#0's; a scheduled row resolves on its own card (exe, notes/bt16)"}],
    "BT15/023": [{"from": EOT_BOTTOM, "set": {"steps[0].effects[0].target": "0x6b0000"},
                  "_note": "hidden row #1 (scheduled by #0): the unit this ability called to the deck bottom at the end of the turn"}],
    "BT15/045": [{"from": DAMAGE_RETURN, "_note": "hidden row #1 (scheduled by #0, BT09/046#0's shape): a damage card back to the deck, shuffle"}],
    "BT15/069": [{"from": DAMAGE_RETURN, "_note": "hidden row #1 (scheduled by #0, BT09/046#0's shape): a damage card back to the deck, shuffle"}],
    "BT15/071": [{"from": DAMAGE_RETURN, "_note": "hidden row #1 (scheduled by #0, BT09/046#0's shape): a damage card back to the deck, shuffle"}],
}
HIDDEN["BT15/080"] = HIDDEN["BT15/079"]

# Donor DZ-BT12.1.1 recheck of our PR #7 (upstream cards/bt15/_data/recheck_2026-11-15/SUMMARY.md, adopted 2026-11-15): their
# encodings win. donor_recheck_20261115.json = their ability dicts: "hand" printed abilities by index, "hidden" replaces the
# card's own hidden rows (069 / 071 three damage-return rows, 079 / 080 Gadriel pattern), "lord" = the missing Lord row
# (005 / 008, BT09/002#2; theirs is printed, here a hidden row), "hidden0" = 008's granted AUTO (event 305).
import json as _json
from pathlib import Path as _P
for _code, _r in _json.loads((_P(__file__).resolve().parent / "donor_recheck_20261115.json").read_text(encoding="utf-8")).items():
    if _code == "BT15/080":
        continue                                   # HAND / HIDDEN 080 are 079's objects
    for _i, _e in _r["hand"].items():
        HAND.setdefault(_code, {})[int(_i)] = _e
    if "hidden" in _r:
        HIDDEN[_code][:] = _r["hidden"]
    if "hidden0" in _r:
        HIDDEN[_code][0] = _r["hidden0"]
    if "lord" in _r:
        HIDDEN[_code].insert(0, _r["lord"])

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


for _code in ['BT15/008', 'BT15/005']:
    HIDDEN.setdefault(_code, []).extend(also_link_joker(v) for v in REVERSE_VG)

# Edict Star-vader, Halcion (FC02/018): the same units get Boost / Intercept / a 5000 Shield auto and are also Link Joker
# while Halcion is your vanguard (tools/mod_pipeline/halcion_rows.py; the three hidden rows come after the Omega / Cradle ones)
import sys as _sys
from pathlib import Path as _Path
_sys.path.insert(0, str(_Path(__file__).resolve().parents[3] / "tools" / "mod_pipeline"))
from halcion_rows import HALCION_ROWS  # noqa: E402
for _code in ['BT15/008', 'BT15/005', 'BT15/006']:
    HIDDEN.setdefault(_code, []).extend(HALCION_ROWS)


STATS = {"BT15/102": {"deck_limit": 16}}      # Machining Cicada: up to sixteen in a deck (master +0x64), as BT11/102
