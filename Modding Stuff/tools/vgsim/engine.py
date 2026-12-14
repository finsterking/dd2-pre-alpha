"""vgsim rules engine: one fight between two decks, as a state machine.

The engine runs everything automatic itself and stops whenever a player has to decide something:

    g = Game(db, deck_a, deck_b, seed=1)
    while not g.over:
        moves = g.legal_moves()             # for g.decider
        g.apply(agent[g.decider].choose(g, moves))

Moves are plain tuples (see legal_moves), so a later milestone can search: g.clone() copies the whole state
(card data is shared, not copied).

Rules follow the Comprehensive Rules 4.45 (see authors_repo/VGDD2-Fan-Mod/rules/RULES_NOTES.md); the rule numbers in
the comments are CR numbers. Card abilities run through interp.py (the game's own ability rows): AUTOs wait in a
standby queue and resolve at the next check timing (turn player's first, 11.6), ACTs and orders are main-phase
moves, CONTs are evaluated by _cont() whenever a number or a restriction is read.
"""
from __future__ import annotations

import copy
import dataclasses
import itertools
import json
import random
import re
from pathlib import Path

from . import carddb as cdb
from . import hardcoded
from . import interp as ip

FRONT = ip.FRONT
BACK = ip.BACK
RCS = ip.RCS
KALEB_TETSUGAI, KALEB_TD01 = 28, range(27901, 27921)   # Kaleb's GS-TD01 (private DLC): also <<Tetsugai>> (engine kaleb_clan.c)
KALEB_XACCESS = {27918, 27938}                    # Kaleb's GS-TD01/018 / GS-TD02/018: X-Access (engine kaleb_xaccess.c)
KALEB_GORDER = {27920, 27940}                  # Kaleb's G Orders GS-TD01/020 / GS-TD02/020 (engine kaleb_clan.c, 2026-12-11)
KX_EV_ACCESS, KX_EV_PLACED = 2798, 2799           # 2798 to the X-Access card; 2799 your G unit placed on your circles in the
#                                                    Stride step (a Stride or an X-Access; X-Access is NOT a Stride: no 186)
KALEB_KEEPER, KALEB_POINTS_MAX = 27924, 5          # Kaleb's GS-TD02/004 Tap The Hyper in your order zone = your point keeper
#                                                    (engine kaleb_points.c; shortcut: one keeper, the count is per player)
CIRCLES = ("VC",) + RCS
BEHIND = {"FL": "BL", "VC": "BC", "FR": "BR"}
COLUMNS = {"L": ("FL", "BL"), "R": ("FR", "BR")}
HROWS = {"HL": ("BL", "BC"), "HR": ("BC", "BR")}   # status 27 MoveHorizontal: position maps 0x140125e20 / 0x140125ec0
PERSONA_POWER = 10000
# Energy Generator (DZ-SD01/005, the ride deck crest every standard player has; the game adds it to every deck):
# "When you ride, put this card into the crest zone, and if you went second, EC3. You may have up to ten energy.
# At the beginning of your ride phase, EC3. ACT 1/Turn: [EB7], draw a card." Its AUTOs work only in the crest zone
# (11.4.4), so the ride-phase charge starts the turn after the first ride. Vintage fights have no crest.
ENERGY_CAP, ENERGY_CHARGE, CREST_DRAW_COST = 10, 3, 7
from . import game_features as _gf   # private rules run only when the installed engine has them (VGSIM_PRIVATE=1: all)
MAIN_ACTION_CAP = 60          # safety valve against endless swaps by a random player
TURN_CAP = 120                # a fight longer than this is a draw ("turn limit")
# Stride select reopened after a declined / unpaid Stride cost, per turn. INFERRED from 20261204-164553 #95-#195: the CPU
# picked Ishtar and declined its cost 50 times, the 51st open was answered pass with NO FightLuaUpdate_Stride call
# (I:\Dear Days 2 Author\vgdd2_ai_debug.log 2026-12-04: 50 Stride calls, depth 84 -> 182, no Lua error) -> something
# outside the Lua ends it after 50; not found in the request-22 case 0x140148d0c / think vf51 0x14013fb50 (not traced further)
STRIDE_RETURNS = 50
CIRCLE_CODES = {1: ("VC",), 2: RCS, 3: ("GC",), 4: ("FL", "FR"), 5: ("BL", "BC", "BR"), 10: ("BC",), 15: ("FL",),
                16: ("FR",)}
# circle_check 0x140312ca0: header codes 6..19 compare the card's place (card+0x10): 6 hand (9), 7 soul (0xa), 8 order
# zone (0x11), 9 drop (0xb), 11 trigger zone (0xd), 12 bind (0xe; retail BT08/017), 13 deck (8), 19 damage (0xc); 17
# gauge zone (0x23) and 18 (0x19) have no vgsim zone
ZONE_CODES = {6: "hand", 7: "soul", 8: "order_zone", 9: "drop", 11: "trigger", 12: "bind", 13: "deck", 19: "damage",
              17: "gauge", 14: "ride_deck"}   # 14: place 0x10 (circle_check 0x140312e2d; the Gauge Zone's event-246 row)
LB4_ENABLERS = {17861, 17879, 17895, 17941, 12766, 12782, 12821, 12831}   # bt17.c (10.6.127): an unlocked rear-guard of these
                                                                           # switches Limit Break 4 on (BT16 / BT17 text rows)
LB4_ENABLERS_150 = {31159, 31188}       # (ids +11000 since the DZ-BT12.2.7 move, 2026-11-23) bt17.c from engine 10.6.150: G-BT01/059 Lollipop, 088 Frog Master (vintage_g_bt01)
LB4_ENABLERS_158 = {31265, 31386, 31397, 31578, 31608, 31624,
                    31711, 31965, 31794, 31813, 31832, 22084, 22256, 22279}   # (+ G-CB01/031B/W Loretta, G-BT04/054/073/092, G-BT05/084 Euphemia) bt17.c from engine 10.6.158: G-EB01/025 Dailion, G-BT02/086 Paint Otter, 097 Pilkko


def lb4_enablers():
    from . import interp as _ip
    from . import game_features as _gfm
    s52 = {24672, 24678} if _gfm.engine_piece(_gfm.LORETTA_S52_MARK) else set()   # G-CB05/S52B / S52W Loretta (2026-12-07)
    return (LB4_ENABLERS | LB4_ENABLERS_150 | s52 | (LB4_ENABLERS_158 if _ip.engine_at_least(158) else set())
            if _ip.engine_at_least(150) else LB4_ENABLERS)


NOUVELLE_VAGUE = {17521, 17561}   # EB09/001, EB09/S01: eb09.c nullifies the other player's trigger effects (10.6.64+)
if cdb.POOL == "super":            # the Super mod's pool: other cards at these ids, and its engine has no bt17.c / eb09.c
    LB4_ENABLERS, NOUVELLE_VAGUE = set(), set()
# events whose holder is the event card itself; the others go to every card of a player (own / opponent's)
# Events the engine fires a second time with the Legion mate when the leader is the attacking unit, by first engine version:
# "your vanguard attacks" (v9 dl_attack_event; 50 grade 3+, 452 keyword 0x14 on the mate), the attack declaration's
# "this unit attacks ..." (3 v10.6.9, the rest v10.6.36; their {i:23}/{i:29}/{i:35}/{i:40} state gates not mirrored), the
# close step's attacker events (v10.6.9) and the damage step's "this unit's attack hits" (24 / 268, v10.6.196).
MATE_REFIRE = {e: 0 for e in (25, 50, 150, 178, 340, 452, 3, 10, 11, 37, 49, 66, 67, 94, 123, 129, 130, 142, 158, 167, 305,
                              318, 357, 366, 224, 93, 8, 185, 388, 12, 165, 65, 118, 149, 278, 370)}
MATE_REFIRE.update({24: 196, 268: 196})
MATE_REFIRE.update({14: 197, 209: 197, 29: 197})   # 10.6.197: "this unit's attack hits a vanguard" (29: {i:23} gate not mirrored)

SELF_EVENTS = {1, 2, 3, 4, 5, 6, 7, 11, 12, 13, 14, 19, 21, 24, 26, 28, 30, 41, 43, 49, 54, 81, 100, 110, 123,
               140, 144, 165, 192, 193, 210, 268, 269, 283, 288, 309, 330, 337, 342, 345, 390,
               372, 22, 132, 377, 79,                       # discard_act 0x140331480: this card was discarded
               164, 361,                                    # FightActBoost: this unit boosts a vanguard
               85, 101, 453, 173,                           # the ride act: this unit is rode upon
               163, 262,                                    # FightActPutOrderZone: this card
               700,                                         # author's dzbt12_e1.c: put in the gauge zone by [Arma Arms]
               hardcoded.EV_RIDE_DECK_DISCARD}
OPP_EVENTS = {242, 590}
# unit statuses an action gives (effect or CONT): 54 status 26 CanInterceptFromBackCircle, 93 status 52 DriveCheck (a
# rear-guard attacker performs drive checks), 118 status 58 CannotOpponentRetreat, 72 status 40 GetTripleDrive
UNIT_STATUS_ACTIONS = {54: "back_intercept", 93: "drive_check", 118: "no_opp_retire", 72: "triple_drive",
                       63: "cannot_boost", 79: "cant_attack_vg", 298: "cannot_retire", 300: "lost_auto",
                       197: "lost_cont", 512: "lost_auto",
                       52: "cant_attack",         # status 24 CannotAttack given by an effect for a duration (the generic status
                       #                            case 0x1402f60dc; CONT rows: cont_flags). g-gaps 2026-11-29 (Stark)
                       410: "not_affected", 324: "cant_intercept",   # status 176: no move from RC to GC
                       383: "no_damage",          # status 210 NoDamage: damage step 0x1400d256e skips the attacker's damage
                       385: "all_units",          # status 211 AllBattle: battles all the opponent's units (0x14014dfba)
                       917: "no_self_retire"}     # gc1.c (10.6.158 test build): not retired by your card effects (retire_allowed)
# status 229 NotAffectedOpponentCard (see interp.targets); 512: mod engine (dzbt11_e4.c), this turn
# player statuses (target 0x26 + low: 0xE = the opponent): name, value from the effect's amount (status kinds 44 ..)
PLAYER_STATUS_ACTIONS = {402: "next_play_cb_minus",      # SaLVaGe DZ-BT07/078, DZ-BT12/013: (amount, 1, card id)
                         701: "rc_call_ban",           # author's status 596 (bang_e1.c): no calls to RC (rc_call_banned)
                         491: "set_race_only",         # ours, status 511 (README: DZ-BT11/EX35)
                         292: "no_normal_ride", 74: "guard_grade_ge", 144: "no_g_sentinel", 140: "no_g_normal",
                         344: "no_orders", 202: "no_ride_grade_ge", 201: "can_stride",
                         141: "no_blitz",              # status 220 CannotPlayBlitzFromHand
                         233: "order_limit",           # status 117 TotalCanOrderPlay: (amount, ...) orders this turn
                         156: "no_ride_deck_cost",     # status 76 NotPayRideDeckCost: (_, filter, value) of the card
                         157: "next_cb_minus",
                         153: "retire_even_to_soul",   # status 73 PutSoulEvenUnitRetreatRorG
                         154: "ride_deck_sb",          # status 74 ChangeRDCostSB: ride deck cost = SB `amount`
                         337: "ride_deck_eb",          # status 184 ChangeRDCostEB: ride deck cost = EB `amount`
                         102: "lose_damage",           # status 55 LoseDamageNum: you lose at `amount` damage
                         147: "no_g_trigger",          # status 70 CannotGCallTriggerUnit
                         161: "persona_draw",          # status 81 ChangePersonaRideDrawCard: draw `amount`
                         162: "persona_power",         # status 82 ChangePersonaRidePower: + `amount`
                         234: "free_order",            # status 118 NextPlayOrderNotPayCost
                         394: "no_blitz",              # status 66 CannotPlayBlitz
                         279: "only_tt_regalis",       # status 148 CannotPlayOrderOtherTrickAndTreatOrRegalisPiece
                         43: "rg_drive_check",         # status 21 AttackRearguardDriveCheck: drive checks for the battles
                         250: "no_trig_power_bind",    # your rear-guards attack; status 126 (see _resolve_trigger)
                         237: "trigger_power",         # status 120 TriggerPower: your trigger effects' power + amount
                         95: "activate_trigger",       # status 53 ActivateTrigger: trigger effects resolve `amount` times
                         354: "no_intercept_auto",
                         316: "only_codex",            # status 173 CannotPlayOrderNotCodexOrder     # status 196 InterceptNotActivateAutoAbility (see _trigger_check)
                         245: "no_persona_by_ability",   # status 123 NotActivatePersonaRideOtherCardAbility
                         386: "no_act_card",           # status 212 CannotActivateStartupAbilitySpecifyCard (amount = card)
                         145: "wings_on",              # status 68 EnableWhiteWingAndBlackWing
                         311: "no_stride",             # status 167 CannotStride
                         312: "free_stride",           # status 168 CanNextStrideWithoutPayingCost
                         30: "alch_drop",              # status 16 AlchemagicAnotherName
                         303: "alch_bind",             # status 164 AlchemagicAnotherNameFromBindZone
                         33: "alch_no_sb",             # status 17 NextAlchemagicNotPaySB
                         53: "alch_cb_minus",          # status 25 NextAlchemagicDecreaseCB
                         113: "arms_limit",            # status 57 PlayEquipmentOrderNum: an additional Arms card
                         560: "next_cb_minus",         # mod engine lbt02_e3.c (the same rule + a filter pair)
                         503: "no_vg_heal"}            # mod engine dzbt11_e3.c status 512         # status 77 NextDecreasePayCB: the next CB costs `amount` less
# every event whose trigger dispatcher case is 0x1402d52d6 ("this unit": the event card is the holder), from
# data/exe_events.json; 47 (put into the drop zone from GC) keeps its own rule in _trigger_check
SELF_EVENTS |= {int(k) for k, v in json.loads((Path(__file__).resolve().parent / "data" / "exe_events.json").read_text(
    encoding="utf-8")).items() if v.startswith("dispatcher case 0x1402d52d6")} - {47}
# dispatcher case 0x1402d58ff (312: 0x1402d63c5, + your battle phase): fired by fire_event_source with the effect's
# source; the event card is this card, the source is your card on VC, and the trigger's filter / grade read the source.
# 31 / 152 chosen (AbilityActivate), 399 chosen by an original ACT, 48 / 373 put into soul from RC, 356 put into soul,
# 69 / 245 {STAND}, 122 retired for a cost, 202 / 301 retired, 131 discarded for a cost, 385 soul blasted for a cost,
# 312 operated (FightActOperation)
SRC_VC_EVENTS = {31, 48, 69, 122, 131, 152, 202, 245, 301, 356, 373, 385, 399, 312, 96, 384}   # 384: + your turn   # (96: + your turn, 0x1402d62b9)
# dispatcher case 0x1402d5404 -> sub_1402d7b10: "your OTHER card" (the event card is not the holder)
OTHER_EVENTS = {int(k) for k, v in json.loads((Path(__file__).resolve().parent / "data" / "exe_events.json").read_text(
    encoding="utf-8")).items() if v.startswith("dispatcher case 0x1402d5404")}
_EXE_EVENTS = json.loads((Path(__file__).resolve().parent / "data" / "exe_events.json").read_text(encoding="utf-8"))


def _case(*addrs):
    return {int(k) for k, v in _EXE_EVENTS.items() if any(v.startswith(f"dispatcher case {a}") for a in addrs)}


SELF_EVENTS |= _case("0x1402d5cad", "0x1402d57eb")     # this card (5cad: during your turn; 57eb: + the source is yours)
OTHER_EVENTS |= _case("0x1402d5ceb")                    # your OTHER card during your turn
OPP_CARD_EVENTS = _case("0x1402d5386")                  # your opponent's card (the event card is not the holder's)
SRC_YOUR_EVENTS = _case("0x1402d583e", "0x1402d58b6", "0x1402d57eb")   # the running effect's source is your card
COLUMN_YOUR_EVENTS = _case("0x1402d5418", "0x1402d54e5")   # a unit in this unit's column (your card, this one too)
SRC_ON_VC_EVENTS = _case("0x1402d5ae1") | {97}   # 97: case 0x1402d62fa (source on VC + filters)                 # the running effect's source is on VC
SRC_YOUR_EVENTS |= {325, 435, 436}      # 325: case 0x1402d58cb = sub_1402d86f0 (your source) + column + "your other"
COLUMN_YOUR_EVENTS |= {325}             # (sub_1402d7b10); 435 / 436: case 0x1402d5bbb = your source, on VC, then
OTHER_EVENTS |= {325}                   # the plain filter tail sub_1402d79a0 (as 238)
SRC_ON_VC_EVENTS |= {435, 436, 405}     # 405: case 0x1402d5b5d = the column test, then the source-on-VC case 0x1402d5ae1
COLUMN_YOUR_EVENTS |= {405}
EFFECT_SOURCE_EVENTS = _case("0x1402d572e")             # the holder is the running effect's source ("by this card's")
# turn / phase gates of the other dispatcher cases (vgsim.exe_dispatch -> data/exe_event_gates.json): {event: {base:
# this / yours / other / opponent, turn: you / opponent / None, phase: [N, == / !=] | None}}
EVENT_GATES = {int(k): v for k, v in json.loads((Path(__file__).resolve().parent / "data" / "exe_event_gates.json")
                                               .read_text(encoding="utf-8")).items()}
# cases 0x1402d61f1 (348) / 0x1402d61b4 (191, 367, 403): your turn, the source is your card (sub_1402d86f0 /
# sub_1402d8590), then subject_this_card; 0x1402d6408 (362): your turn, the source is yours, then your card
for _e in (348, 191, 367, 403):
    EVENT_GATES.setdefault(_e, {"base": "this", "turn": "you", "phase": None})
EVENT_GATES.setdefault(362, {"base": "yours", "turn": "you", "phase": None})
EVENT_GATES.setdefault(913, {"base": "yours", "turn": None, "phase": None})   # gbt01.c (10.6.158 test build)
EVENT_GATES.setdefault(916, {"base": "yours", "turn": None, "phase": None})   # otherev.c E16 (test build): your RG into your soul
EVENT_GATES.setdefault(917, {"base": "other", "turn": None, "phase": None})   # otherev.c (test build): your other RG retired for a cost
EVENT_GATES.setdefault(941, {"base": "opponent", "turn": None, "phase": None})   # gc1.c (test build): grade 3+ placed on your opponent's VC
SRC_YOUR_EVENTS |= {348, 403, 362}
# FightActStride 0x1400f5550 fires 186 / 300 in its state 3, after state 2's child act put the G unit on VC, so the grade 3
# is already the heart; retail DZ-BT06/FFR17 Chronojet's "[AUTO](VC) when your G unit strides" (event 186) is on that grade 3
# and works in the game: for these two events the heart's VC rows count as on VC (2026-11-13, G-BT01 Susanoo / Victor /
# Blademaster, G-TD Chronojet). shortcut: the heart is treated as on VC only here, not for any other check.
HEART_ON_VC_EVENTS = {186, 300, 2799}   # 2799 (kaleb_xaccess.c) is re-fired at 186's moment: the heart hears it as it hears 186
SRC_YOUR_EVENTS |= {174, 437}           # retreat_events 0x140338e0d / eac (2026-11-13, G-BT01): case 0x1402d5625 (174: this unit's
                                        # column + sub_1402d86f0) / 0x1402d621e (437: your turn + sub_1402d86f0)
# sub_1402d86f0 = the running effect's source is YOUR card, sub_1402d8590 = it is your OPPONENT's (player card 99999:
# the player whose ability it is). Cases 0x1402d577c (177) / 0x1402d61b4 (191, 367): either, then this card;
# 0x1402d578c (355): the opponent's, this card; 0x1402d57b1 (323): the opponent's, your card (sub_1402d7aa0)
SRC_ANY_EVENTS = {177, 191, 367}
SRC_OPP_EVENTS = {355, 323}
SELF_EVENTS |= {177, 355, 413}
SELF_EVENTS |= {2798}                               # kaleb_xaccess.c: to the X-Access card itself
EVENT_GATES.setdefault(2799, {"base": "yours", "turn": None, "phase": None})   # kaleb_xaccess.c: player-wide, yours
# mod engine events (README table): 470 / 477 / 552 / 582 / 610 this card; 482 / 580 / 540 matched like the game's 301 /
# 431 (the source is your card on VC)
SELF_EVENTS |= {1963}   # gc1.c G guardian package: this card discarded for a G guardian's call cost (filters on the source)
SELF_EVENTS |= {945, 947, 948, 1950, 1954, 1955, 1961}
SELF_EVENTS |= {1005, 1976}   # author's vgr_flip.c 1005 "this unit rebirths" (flipped); gc1.c 1976 Neon Gyze's trigger power replaced
# the author's flip pairs (vgr_flip.c g_vgrb_pairs {front, back} + ours from make_addon_engine.FLIP_PAIRS): the FRONT id carries the
# rows of both faces (conditions 1555 / 1556), action 975 shows the back on a circle, anywhere else it is the front again
FLIP_PAIRS = {11105: 11106, 26400: 26401}
FLIP_BACK = {b: f for f, b in FLIP_PAIRS.items()}
# gunits.c gu_zeroth_name[]: every Zeroth Dragon print -> its name group (Gyze's "five different types")
ZEROTH_NAME = {25801: 1, 26622: 1, 25802: 2, 26625: 2, 26701: 2, 26402: 3, 26621: 3, 26403: 4, 26624: 4, 26001: 5, 26626: 5,
               26201: 6, 26623: 6}
NEON_GYZE, GYZE = 26400, 26401   # gc1.c (G test, G-BT07): this card is put into the drop zone from the damage zone
SELF_EVENTS |= {470, 477, 552, 582, 610, 912, 915, 1967}   # 1967: gc1.c g-gaps-9, this card into the G zone face up   # 915: gc1.c (test build), this unit becomes engorged      # 912: gpower.c (10.6.158 test build), this unit's power increased
SRC_VC_EVENTS |= {482, 580, 540}
SRC_VC_HOLDER_EVENTS = {378}            # the source is your card on VC, the holder is NOT the event card
SELF_EVENTS |= {482, 580, 540}
OPP_CARD_EVENTS |= {126, 127}       # case 0x1402d56d3: this unit is the battle's attacker, then sub_1402d7a30
SELF_EVENTS |= {e for e, v in EVENT_GATES.items() if v["base"] == "this"}
G_IN_VINTAGE = True   # engine part B1 (gunits.c, in the engine since 10.6.126): Stride in vintage fights
PHASE_NO = {"turn_start": 1, "g_assist": 2, "ride": 3, "stride_step": 3, "main_start": 4, "main": 4, "battle_start": 5, "battle": 5,
            "end": 6, "end2": 6}            # game+0x33e0: 1 stand .. 6 end
# dispatcher case 0x1402d545c: a unit in this unit's column, your other card (591: ours, the same rule)
COLUMN_EVENTS = {591} | {int(k) for k, v in json.loads((Path(__file__).resolve().parent / "data" / "exe_events.json")
                                                      .read_text(encoding="utf-8")).items()
                         if v.startswith("dispatcher case 0x1402d545c")}
SELF_EVENTS |= SRC_VC_EVENTS


def is_set_order(c):
    """Order kind 3 (criterion 11 / filter 5 value 3; carddb.TYPE_TABLE, the exe's type table)."""
    return c.order_kind == 3


# per_x_amount 0x1402f6780: the zone (query zone code Z = query_zone_physical case Z - 1) and criterion of each action
# whose count vgsim mirrors; then the effect's (replace, replace_value) pair, counted for the ability's owner.
PER_X_EXE = {
    86: ("bind", lambda g, u: g.card(u).is_order and not g.inst[u].face_down),    # zone 0xA, criterion 9 = order,
    304: ("bind", lambda g, u: g.card(u).is_order and not g.inst[u].face_down),   # query +0x602 face-up
    418: ("order_zone", lambda g, u: is_set_order(g.card(u))),                   # zone 0xC, criterion 11 = kind 3
    110: ("order_zone", lambda g, u: is_set_order(g.card(u))),                   # zone 0x2A, criterion 11 = kind 3
    274: ("order_zone", lambda g, u: is_set_order(g.card(u))),
    413: ("order_zone", lambda g, u: is_set_order(g.card(u))),
    45: ("soul", lambda g, u: True),                                             # query zone 9 (soul)
    367: ("soul", lambda g, u: True),
    108: ("order_zone", lambda g, u: g.card(u).is_order and g.card(u).category == 2),     # zone 0x2A, criterion 0xC 2
    400: ("order_zone", lambda g, u: g.card(u).is_order and g.card(u).category == 0x17),  # criterion 0xC 0x17
    419: ("order_zone", lambda g, u: g.card(u).is_order and g.card(u).category == 0xF),   # criterion 0xC 0xF
    47: ("dress", None),     # second switch 0x1402f777d: sub_140116a90(this card) = its originalDress count
    225: ("markers", None),  # second switch 0x1402f7ebc: sub_1401269e0(player) = your markers on RC
    328: ("soul", lambda g, u: cdb.has_name_part(g.card(u), 0x86, g.parts)),   # case 0x1402f7314: zone 9 + name part 0x86
    296: ("soul", lambda g, u: cdb.has_name_part(g.card(u), 0x72, g.parts)),   # case 0x1402f71ca: query_add_name(name
}                                                                               # part 0x72 "Raizer") + zone 9 soul
# the plain per_x cases decoded by vgsim.exe_perx (data/exe_perx_auto.json): query zone Z (query_zone_physical case
# Z - 1) for you or the opponent, query flags (q+0x5fe stand, 0x5ff rest, 0x602 face up, 0x603 face down), the effect's
# filter pair, count / amount * amount2. Zones vgsim has no list for (gauges, generation zone) are left out.
_PERX_ZONES = {1: "units", 3: "rc", 7: "drop", 8: "damage", 9: "soul", 10: "bind", 12: "order_zone", 14: "vc",
               35: "prison", 42: "oz_prison", 16: "gzone"}
_PERX_FLAGS = {0x5FE: lambda g, u: not g.inst[u].rested, 0x5FF: lambda g, u: g.inst[u].rested,
               0x602: lambda g, u: not g.inst[u].face_down, 0x603: lambda g, u: g.inst[u].face_down,
               0x614: lambda g, u: g.flag(u, "friend"), 0x61D: lambda g, u: True}   # 0x61d: see `other` below


def _perx_crit(crit, value, how):
    """query_criterion_eval 0x14011cb70 cases: 1 grade (0x140125570: ecompare modes 1-6, 7 even, 8 odd), 6 clan,
    9 unit kind, 11 order kind, 12 order category, 13 trigger type; None = not read."""
    if crit == 1:
        def grade(g, u):
            gr = g.grade(u)
            return gr % 2 == 0 if how == 7 else gr % 2 == 1 if how == 8 else ip.cmp(gr, how or 0, value)
        return grade
    return {6: lambda g, u: g.clan_of(u) == value or value in g.extra_clans(u),
            9: lambda g, u: g.card(u).is_unit if value == 1 else g.card(u).is_order,
            11: lambda g, u: g.card(u).order_kind == value,
            12: lambda g, u: g.card(u).is_order and g.card(u).category == value,
            13: lambda g, u: g.card(u).trigger_kind == value}.get(crit)


def _perx_auto():
    out = {}
    for k, d in json.loads((Path(__file__).resolve().parent / "data" / "exe_perx_auto.json").read_text(
            encoding="utf-8")).items():
        zone = _PERX_ZONES.get(d["zone"])
        crits = [_perx_crit(*c) for c in d.get("criteria", [])]
        if zone is None or any(f not in _PERX_FLAGS for f in d["flags"]) or None in crits or int(k) in ip.ACTIONS:
            continue                                        # (codes interp already handles keep their branch)
        tests = [_PERX_FLAGS[f] for f in d["flags"]] + crits
        out[int(k)] = (zone, lambda g, u, tests=tests: all(t(g, u) for t in tests), d["opponent"],
                       0x61D in d["flags"])                 # other than this card (the query's reference)
    return out


PERX_AUTO = _perx_auto()
for _a, _v in PERX_AUTO.items():
    PER_X_EXE.setdefault(_a, _v)
    ip.ACTIONS.setdefault(_a, (f"status Power: + amount2 per `amount` cards ({'the opponent' if _v[2] else 'you'}: "
                               f"{_v[0]}; per_x plain case, vgsim.exe_perx)", "exe"))

GRADE_EVENTS = {65, 117, 134, 145, 150, 152, 157, 158, 161, 164, 165, 168, 172, 173, 184, 200, 209, 228, 230, 234,
                236, 239, 244, 245, 255, 257, 269, 275, 282, 285, 292, 299, 301, 303, 337, 347, 373, 375, 378, 381,
                399, 405, 409, 419, 421, 424, 431, 440, 302, 238}   # trigger high half = grade compare: the events the game's
                                                         # grade test 0x1402d7670 honours (vgdd2-engine-triggers)
FSUB_GRADE = {165} | SRC_VC_EVENTS   # ... on the other card (the attacked unit; the effect source)
COUNT_EVENTS = {148, 206, 462, 204}        # soul_blast_act: event value = the number of cards blasted
# events the exe fires with fire_event_source (data/exe_fire_sites.json): vgsim passes the effect source as fsub, and the
# trigger's filter / grade read it
SOURCE_FIRED = {int(k) for k, v in json.loads((Path(__file__).resolve().parent / "data" / "exe_fire_sites.json")
                                             .read_text(encoding="utf-8"))["events"].items()
                if any(s["fire"] == "fire_event_source" for s in v)}
FSUB_GRADE |= SOURCE_FIRED - {7, 41, 147, 164, 361, 54, 43}
ZONES = ("deck", "hand", "drop", "soul", "damage", "removed", "bind", "ride_deck", "order_zone", "trigger", "gc",
         "looked", "order_area", "legion", "prison",   # prison: the OPPONENT's cards this player imprisoned (ePosition 24)
         "dress", "gzone", "heart",
         "attached", "crests",
         "gauge",
         "arms",
         "scout")                                      # the scout zone (ePosition 25; zone high 0x3D)                                       # arms orders on the vanguard circle (rules 17.7)                                      # the gauge zone (ePosition 35): Inst.gauge_kind = live card +0x58                                   # attached units (6.9): pos = the vanguard uid they are attached to                  # gzone: the G zone (ePosition 18); heart: cards under a G unit                                    # dress: originalDress cards; a dress card's pos = its outerDress uid
_EVMAP = {}                   # card id -> {event: [AUTO abilities]} (printed rows)
# trace step kinds (viewer colours): (regex on the log text, kind), first match wins
LOG_KINDS = (
    (r"^--- P\d turn", "turn"), (r"^P\d:|mulligans", "setup"), (r"\(AUTO\)$", "auto"), (r"\(ACT\)$", "act"),
    (r"plays order", "order"), (r"NOT IMPLEMENTED", "stub"), (r"cost not paid|does not pay|cannot persona ride",
    "skip"), (r"\bpays\b", "cost"), (r"\battacks\b", "attack"), (r"guards with|intercepts with|perfect guard",
    "guard"), (r"drive check:|damage check:|drive: \d", "check"), (r"critical \+1 ->|power \+\d+ ->|^draws \d|"
    r"heals 1|^stands |front trigger|over trigger", "trigger"), (r"\bHIT$|no hit$", "hit"),
    (r"is retired$|^damage \d|is unlocked$|^locks ", "result"), (r"\brides\b|does not ride|persona ride", "ride"),
    (r"\bcalls\b|forerunner", "call"), (r"G assist", "gassist"), (r"loses:|draw\.$|Turn limit", "end"),
    (r"ends the turn", "end_turn"), (r"^P\d draws|^P\d swaps", "main"),
)
_LOG_RE = None


def _infer_kind(msg):
    global _LOG_RE
    import re
    if _LOG_RE is None:
        _LOG_RE = [(re.compile(p), k) for p, k in LOG_KINDS]
    text = msg.strip()
    for rx, k in _LOG_RE:
        if rx.search(text):
            return k
    return "effect" if msg.startswith("    ") else "info"


class Inst:
    """One physical card in this fight."""
    __slots__ = ("uid", "cid", "owner", "zone", "pos", "rested", "mods", "face_down", "no_drive", "locked", "token",
                 "status", "granted", "once", "stood_turn", "gauge_kind", "gauge_on", "last_rc", "as_unit", "placed", "version", "called_ver",
                 "prev_zone", "prev_pos")

    def __init__(self, uid, cid, owner):
        self.uid, self.cid, self.owner = uid, cid, owner
        self.zone, self.pos = None, None
        self.prev_zone, self.prev_pos = None, None   # where it was before its last move (record +0x12, gc1.c 1074)
        self.token = False
        self.placed = 0           # the turn it was called to an RC (live card +0x64; query flag 0x616)
        self.as_unit = None       # statuses 94 / 95 (actions 192 / 193): [card fields, until, placed]; survives the call
        self.version = 0          # live card +0x60, bumped by the exe's card reset 0x1401178c0 (a new card: zone change, lock, unlock)
        self.called_ver = None    # the version when the card was called: target 0x6B keeps only units still at it (exe 0x14011a090)
        self.reset()

    def reset(self):
        """A card that changes zone (other than circle to circle) is a new card (4.1.8)."""
        self.version += 1
        self.rested = False
        self.mods = []            # [stat, amount, until]: until = turn number (end of that turn) or -1 (end of battle)
        self.face_down = False    # damage zone: used for Counter-Blast
        self.no_drive = False     # stand trigger: cannot drive check later this turn (11.10.2.4)
        self.locked = False
        self.status = []          # [name, until]
        self.granted = []         # [card id, ability index, until]
        self.once = set()         # (card id, ability index) used this turn
        self.stood_turn = 0       # turn it last became {STAND} (condition 338)
        self.gauge_kind = 0       # in the gauge zone: live card +0x58 (1 plant, 3 AutoMOD, 4 regress)
        self.gauge_on = None      # the unit a plant gauge is on
        if not hasattr(self, "last_rc"):
            self.last_rc = None   # the RC it was on before its last move (live card +0x22; zone low 0xF9)


class Player:
    def __init__(self, idx, deck):
        self.idx = idx
        self.deck_info = deck
        for z in ZONES:
            setattr(self, z, [])
        self.circles = {c: None for c in CIRCLES}
        self.markers = {}          # circle -> [marker card ids] (Dragontree)
        self.granted = []          # abilities given to the player: [card id, index, until, holder]
        self.went_first = False
        self.persona_turn = 0      # turn of this player's persona ride (front row +10000 that turn)
        self.no_persona_turn = 0
        self.trig_all_turn = None                           # gc1.c 1975 (Ultima): the turn this player's triggers go to all units
        self.last_order_alch = False
        self.orders_played = 0
        self.vanguard_damage = 0   # pending damage (13.6)
        self.rode_this_turn = False
        self.ride_phase_vg_turn = 0
        self.center_attacks = 0
        self.battles = 0           # attacks this turn (the Lua AI's Fight.GetBattleNum)
        self.entered_rc = 0        # units placed on this player's RCs this turn (Lua AI: EntryRearguard)
        self.stand_targets = []    # (source card, unit) of the StandTarget records (history 48) this turn: zone high 0x6F
        self.select_targets = []   # (source card, card) of the Select records (history 75) this turn: zone highs 0x7B / 0x81
        self.history = []          # "this turn" records [(eFightTurnDataKind, card id)] (the exe's history at +0x6b0)
        self.turn_hist = []        # the same, every type: (type, card id, flags, source) -- see Game.hist
        self.same_time = []        # cost payments this turn: (35 soul blast / 36 energy blast, cards, source on VC)
        self.legion_vg = None      # the vanguard that did Legion during this stay on VC (condition 1007)
        self.keep_locked_turn = 0  # action 560: locked cards stay locked in this player's end phase of that turn
        self.ride_phase_fired = 0  # "at the beginning of your ride phase" fired this turn
        self.regalis_used = False
        self.energy = 0            # standard: charged by the Energy Generator crest (ENERGY_*); vintage: always 0
        self.crest = False         # the Energy Generator is in the crest zone (from the player's first ride)
        self.charged_turn = 0
        self.crest_draw_used = False
        self.placed_by_ability = set()   # units an ability placed on RC this turn (Hakusui&Remred's option)
        self.effects = []          # player-level continuous effects: [name, amount, until turn]
        self.once_per_fight = {}   # header keywords 20 / 32 used this fight (fighter +0x9a2c / +0x9a30)
        self.strode_turn = 0       # the turn of this player's last stride
        self.ride_start_grade = 0  # the vanguard's grade at the beginning of the ride phase (rule 6.6.2)
        self.ride_start_grade_turn = 0


class Battle:
    def __init__(self, atk_pos, attacker, targets):
        self.atk_pos, self.attacker = atk_pos, attacker
        self.targets = targets     # [(pos, uid)]
        self.booster = None
        self.extra_boosters = []   # units an effect boosted the attacker with (FightActBoost, action 165)
        self.blitz = []            # (player, card) blitz orders played this battle (condition 221)
        self.guard_of = {}         # guardian uid -> the attacked unit it guards
        self.drives_left = None
        self.hits = {}
        self.stage = "guard"
        self.from_back = atk_pos in BACK
        self.guard_started = False
        self.no_gc_call = False

    def target_uids(self):
        return [u for _, u in self.targets]


class Trig:
    def __init__(self, uid, player, src):
        self.uid, self.player, self.src = uid, player, src
        self.done = False


# gunits.c gu_heart_row_off (2026-11-22, tools/addon/patch_legion_heart_pick_auto_20261122.py): AUTO rows of a heart that is a
# D-Legion leader or mate do not work, so the hidden heart-pick row (g_grants.LEGION_HEART_ROW, 186 -> 948) never triggers: the
# game's select could not pick a heart and the player was stuck. The rule pick (higher original power, tie = leader) stands.
# 2026-12-04 (bench_heart, 1.8.44-T, Super FIX44-1 port): the hidden heart-pick row (action 1948 in step 0 effect 0) works again
# for a HUMAN player when the modelled DLL has the card-list hook (gunits.c gu_hp_list_cb, self-test line HEART_PICK_MARK): the
# player chooses 1 of the 2 hearts. A CPU keeps the rule pick (its row stays off); every other Legion heart AUTO row stays off.
LEGION_HEART_AUTO_OFF = True
LEGION_HEART_CHECK_SKIP = True   # gunits.c gu_lg_check_cb (2026-11-22): a heart Legion mate is skipped by the rule check


def heart_pick_row(a):
    """gunits.c gu_heart_pick_row: the hidden Legion heart-pick row = action 1948 in step 0 effect 0"""
    return bool(a.st) and bool(a.st[0]["effects"]) and a.st[0]["effects"][0].get("action") == 1948


class Game:
    def __init__(self, db, deck0, deck1, seed=0, first=None, log=True, trace=False):
        self.db = db["cards"] if "cards" in db else db      # {card id: Card}
        self._flip_backs()
        self.parts = db.get("name_parts", {}) if "cards" in db else {}
        self.choice_rows = db.get("choice_rows") if "cards" in db else None   # author pool: installed fight_ability_select rows
        # exfmt.c (engine 10.6.130): an EXTREME deck = a Vintage record that holds a Standard card. A fight with one in it
        # runs at regulation 1 (Standard rules); each deck is still set up by its own record (Player.deck_info.reg).
        extreme = ip.engine_at_least(130) and any(self.is_extreme(d) for d in (deck0, deck1))
        if deck0.reg != deck1.reg and not extreme:
            raise ValueError("both decks must be of the same regulation")
        self.reg = cdb.STANDARD if extreme else deck0.reg
        self.extreme = extreme
        # vintrules.c (engine 10.6.144): Options > Vintage Rules NEW = a Vintage fight takes the Standard guard grade and
        # trigger clan branches (the janken choice is not modelled: vgsim picks the first player itself). OLD by default.
        self.vintage_new = False
        # the fighter's D Skill per player (replay header dskill; Story fights): {player: skill id}. Only id 1 is modelled
        self.dskill = {}
        self.rng = random.Random(seed)
        self.inst = {}
        self.next_uid = 1
        self.p = [Player(0, deck0), Player(1, deck1)]
        self.turn = 0
        self.tp = 0
        self.extra_turns = []      # players with an additional turn queued (action 910: the game's TURN_DATA queue, FIFO)
        self.skip_ride_turns = set()   # turns whose ride phase is skipped (gc1.c 1977: queued node +0x29 -> game +0x33F1)
        self.heritage = {}         # gc1.c 1977 / condition 1097: player -> (card, the additional turn's number)
        self.first = self.rng.randrange(2) if first is None else first
        self.phase = "setup"
        self.pending = None        # (player, kind, ctx)
        self.battle = None
        self.trig = None
        self.standby = []          # AUTOs waiting for the check timing
        self.frames = []           # abilities resolving (top = last)
        self.delayed = []          # "at the end of that turn/battle" abilities (actions 65 / 25)
        self.winner = None         # 0 / 1 / -1 draw
        self.facedown = {}         # facedown.c (action 562): uid -> turn; its next RC placement fires no events
        self.once_battle = {}      # oncebattle.c (action 904): (player, slot) -> (turn, battle number) it was used in
        self.turn_slot = {}        # approxfix.c (action 909): (player, slot) -> (turn, the first target's uid)
        self.turn_slot_cards = {}  # approxfix.c 10.6.142: (player, slot) -> (turn, every uid that marked it this turn)
        self.col_note = {}         # approxfix.c marker 0x104: trigger player -> (turn, the front-row RC the opponent's card left)
        self.end_reason = ""
        self.over = False
        self.main_actions = 0
        self._cc = None
        self._in_cont = False
        self.gguard_pick = set()      # players whose G guardians come through the guard pick (a human on DD2_GGUARD_PICK)
        self._gguard_open = set()
        self.log_lines = [] if log else None
        # trace (viewer.py): one step per log line, each with the state after it; every decision with the step it
        # was made at; every card id a uid ever had (tokens are erased from inst)
        self.trace = [] if trace else None
        self.moves = [] if trace else None
        self.uid_cid = {}
        self.seed = seed
        self.bound_by = {}         # holder uid -> cards its effects bound (zone 0x89)
        self.dz12_notes = {}       # dzbt12_e2.c / e4.c / e5.c (author's 10.6.114): "call_soul" / "ride_carry" = the frame of
        #                            action 650 / 651, "no_bind" = [(player, card name, turn)] of action 672
        self.last_place = {}       # dzbt12_e5.c filter 206: uid -> (turn, from your drop, source card id) of its latest placement
        self.time_leaped = {0: [], 1: []}   # tleap.c (ours, 10.6.158): each player's cards action 914 remembered (filter 905)
        self.soul_drop_turn = {0: -1, 1: -1}   # gc1.c 1075: the turn a card of this player last went soul -> drop
        self.lb5_as_4 = {0: [], 1: []}   # gc1.c 916: units whose 'LB5 becomes LB4 while on the field' was used
        self.ride_vc_turn = {0: -100, 1: -100}   # gc1.c 1081 (G-BT06/104): the turn a unit was last placed on this player's VC
        #                                          in their own ride phase (ride + stride step: game+0x33E0 == 3)
        self.gz_gunits = set()     # gc1.c 946: cards action 1946 put face up into a G zone (Generation Break counts them)
        self._cont_pre = {}        # statuses of the previous CONT pass (cont_flags_during)
        self._cont_pre_p = [{}, {}]  # player flags of the previous CONT pass
        self._zone_cont_cache = {}  # card id -> has a CONT working off the field
        self._rule_cache = {}      # (card id, action) -> card_rule
        self._battle_phase_fired = 0   # turn in which event 38 (beginning of the battle phase) fired
        self._res_frame = None     # the ability frame whose cost / effect is running (its result list, Game.result)
        self.eyes = {}             # Infinity Eyes markers (card 7533): (side, circle) -> [owner, ...]
        self._hist_ctx = None      # (record flags, source) while interp pays a cost / resolves an effect (Game.hist)
        self._played_order = None  # the Set order going from the order area to the order zone (event 143)
        self._only_cache = {}
        self._desire_cache = {}
        self.ride_deck_cards = set()
        self._only_clan_cache = {}
        self._noplay_cache = {}
        self._in_only_clan = False
        self.keep_locked_cards = {}   # bt17.c action 906: card -> the turn whose end phase keeps it locked
        self.break_legion = None      # bt17.c action 908: (player, turn): that player's Legion mate leaves to the drop zone in
                                      # that turn's end phase
        self.effect_checks = []       # players with a damage check an ability's damage still owes (queue_effect_damage)
        self.null_check = None        # bt17.c action 907: (player, turn) whose next trigger check has no effect
        self.unlock_notes = []     # unlocktarget.c: (card id, unlocked unit, turn) per ability that matched event 242 + 0x101
        self.probe = None          # hunt.Probe: watches abilities (bug hunt); None = no cost
        self._attack_step = None   # (turn, battles) whose attack-step start fired
        self._battle_return = None # the phase an effect's attack (Game.effect_attack) goes back to
        self._call_batch = None    # list while one call effect places its cards (call_batch)
        self.retire_batch = []     # retirebatch.c (filter 140): the units retired from RC since the last ability started
        self._batch_closed = True
        self.stats = {"abilities": {}, "unknown": {}, "decisions": 0, "attacks": 0, "triggers": {},
                      "persona_rides": 0, "sentinels": 0, "orders": 0, "g_assists": 0, "locks": 0,
                      "multi_attacks": 0, "acts": 0}
        self._setup()
        self._run()

    # ------------------------------------------------------------------ helpers
    def is_extreme(self, deck):
        """exfmt.c ex_*_extreme: a Vintage record (no ride deck) with a Standard card in it."""
        return deck.reg == cdb.VINTAGE and any(c in self.db and self.db[c].reg == cdb.STANDARD
                                               for c in list(deck.main) + [deck.starter])

    def card(self, uid):
        ins = self.inst[uid]
        a = ins.as_unit
        if a is not None:                                   # an order card treated as a unit: status 95 TreatNormalUnit
            if self.turn > a[1] >= 0 or (a[2] and ins.zone != "circle"):   # (card_unit_kind_is 0x140117ef8 answers "unit"),
                ins.as_unit = None                          # status 94 TreatHaveSpecifyValueUnit (the original power
            else:                                           # 0x1401163a0 reads its amount); ends with the duration, or
                return dataclasses.replace(self.db[ins.cid], **a[0])   # when the called card leaves the field
        return self.db[ins.cid]

    def name(self, uid):
        return self.card(uid).name if uid in self.inst else "?"

    def hist(self, i, t, uid=None, flags=None, src=None):
        """A turn-history record (eFightTurnDataKind t, data/exe_history_types.json) in player i's list (the exe's
        hist+0x25F0 + i*0x28; i = 2 writes both). flags = record +0xBC8: 1 by an ability, 2 by an effect, 4 for a cost
        (default: the context interp sets while it pays a cost / resolves an effect); src = (owner, on VC, kind) of the
        source card, kind "unit" / "set" (history_record_match 0x140150910)."""
        ctx = self._hist_ctx
        fl = ctx[0] if flags is None and ctx else (flags or 0)
        source = src if src is not None else (ctx[1] if ctx else None)
        cid = self.inst[uid].cid if uid is not None and uid in self.inst else None
        for j in ((0, 1) if i == 2 else (i,)):
            self.p[j].turn_hist.append((t, cid, fl, source, uid))   # + the card instance (per_card_history)

    def result(self, t, uid=None):
        """An act's entry in the running ability's result list (0x1400c7480: game+0x6b0+0x2540)."""
        f = self._res_frame
        if f is not None:
            f.results.append((t, uid))

    def card_name(self, f):
        return self.db[f.cid].name if f.cid in self.db else "?"

    def log(self, msg, kind=None, frame=None, cards=()):
        """One readable log line; with tracing also one trace step: kind (see LOG_KINDS, inferred from the text
        when not given), the ability it belongs to, the cards it names, and (filled in by the next step) the state
        after it."""
        if self.log_lines is not None:
            self.log_lines.append(f"T{self.turn:<2} {msg}" if self.turn else msg)
        if self.trace is None:
            return
        self._close_step()
        step = {"t": self.turn, "tp": self.tp, "ph": self.phase, "k": kind or _infer_kind(msg), "x": msg.strip()}
        if frame is not None:
            step["ab"] = f"{self.db[frame.cid].code}#{frame.ab.index}" if frame.cid in self.db else ""
            step["pl"] = frame.owner
            if frame.holder is not None:
                step["src"] = frame.holder
        if cards:
            step["c"] = [u for u in cards if u is not None]
        if self.battle is not None:             # the battle as it is NOW (the state below is taken at the next step,
            b = self.battle                     # when a finished battle is already gone)
            step["b"] = {"a": b.attacker, "t": b.target_uids(), "bo": b.booster}
        self.trace.append(step)

    def _close_step(self):
        if self.trace and "s" not in self.trace[-1]:
            self.trace[-1]["s"] = self.snapshot()

    def snapshot(self):
        """The visible state (for the trace / viewer): never changes the game (the CONT cache is put back)."""
        saved = self._cc
        out = []
        for pl in self.p:
            circ = {}
            for pos, u in pl.circles.items():
                if u is None:
                    continue
                ins = self.inst[u]
                if ins.locked:
                    circ[pos] = [u, 0, 0, "L"]
                else:
                    circ[pos] = [u, self.power(u), self.crit(u),
                                 ("R" if ins.rested else "") + ("T" if ins.token else "")]
            out.append({"c": circ, "h": list(pl.hand), "dm": [[u, int(self.inst[u].face_down)] for u in pl.damage],
                        "dr": list(pl.drop), "so": list(pl.soul), "gc": [[u, self.shield(u)] for u in pl.gc],
                        "dk": len(pl.deck), "dl": pl.deck[::-1],            # the deck, top card first (viewer)
                        "gz": [[u, int(self.inst[u].face_down)] for u in pl.gzone],   # G zone (1 = face down)
                        "oz": list(pl.order_zone), "bi": list(pl.bind), "rm": list(pl.removed),
                        "lk": list(pl.looked), "tz": list(pl.trigger), "rd": len(pl.ride_deck),
                        "mk": sorted(p for p, m in pl.markers.items() if m),
                        "pr": int(pl.persona_turn == self.turn and self.turn > 0),
                        "en": pl.energy if self.reg == cdb.STANDARD else -1})
        b = self.battle
        snap = {"p": out}
        if b is not None:
            snap["b"] = {"a": b.attacker, "t": b.target_uids(), "bo": b.booster}
        self._cc = saved
        return snap

    def unknown(self, kind, code, frame=None):
        key = (kind, code)
        self.stats["unknown"][key] = self.stats["unknown"].get(key, 0) + 1
        if self.probe is not None:
            self.probe.unknown(self, kind, code, frame)
        self.log(f"    NOT IMPLEMENTED: {kind} {code}", kind="stub", frame=frame)

    def clone(self, log=False):
        memo = {id(self.db): self.db, id(self.parts): self.parts}
        saved = self.log_lines, self.trace, self.moves
        if not log:
            self.log_lines = None
        self.trace = self.moves = None
        g = copy.deepcopy(self, memo)
        self.log_lines, self.trace, self.moves = saved
        return g

    @property
    def decider(self):
        return self.pending[0] if self.pending else None

    def pname(self, i):
        return f"P{i + 1}"

    def vg(self, i):
        return self.p[i].circles["VC"]

    def vg_grade(self, i):
        v = self.vg(i)
        return self.grade(v) if v is not None else 0

    def grade(self, uid):
        """The card's grade + every status 12 Grade it holds (card_grade 0x140116e30 = printed grade + status_sum(12);
        actions 99 / 404 "this card gets grade +N", as a CONT in any zone its ability names, or an effect until its
        duration ends). Action 205 ("grade=N" status) is still read as a set value (its exe case not checked)."""
        g = self.card(uid).grade
        for s in self.inst[uid].status:
            if isinstance(s[0], str) and s[0].startswith("grade="):
                g = int(s[0][6:])
        for fl in self.cont_flags(uid):
            if isinstance(fl, tuple) and fl[0] == "grade":
                g += fl[1]
        for s in self.inst[uid].status:
            if isinstance(s[0], str) and s[0].startswith("grade+"):
                g += int(s[0][6:])
        return g

    def names(self, uid):
        """The card's name and the ones status 119 TreatSpecifyCard adds (action 236: "this unit is also regarded as
        <card amount>")."""
        only = self._only_name(uid)
        out = {only} if only else {self.card(uid).name}
        if self.card(uid).type == cdb.T_G and self.inst[uid].zone == "circle":
            h = self.heart_of(uid)                          # 6.5.1.3: the G unit gains the heart's card name
            if h is not None:
                out |= self.names(h)
        for fl in list(self.cont_flags(uid)) + [s_[0] for s_ in self.inst[uid].status]:
            if isinstance(fl, tuple) and fl[0] == "regard" and fl[1] in self.db:
                out.add(self.db[fl[1]].name)
        for ab in self._desire_rows(self.inst[uid].cid):    # status 136 (action 267; card_extra_names -> 0x1403128b0):
            ins = self.inst[uid]
            if self._zone_ok(ab, uid) and ip.conditions_ok(self, ip.Frame(ab, ins.owner, uid, ins.cid, "cont"),
                                                           ab.st[0]["conditions"]):
                for s_ in self.p[ins.owner].soul:           # + the names of your soul cards with name part 0x24
                    if ip.filter_ok(self, s_, 2, 0x24):     # (query zone 9, query_add_name mode 2 = contains)
                        out.add(self.card(s_).name)
        return out

    def _desire_rows(self, cid):
        rows = self._desire_cache.get(cid)
        if rows is None:
            rows = [ab for ab in (self.db[cid].abilities if cid in self.db else ()) if ab.kind == 1
                    and any(e.get("action") == 267 for st in ab.st[:1] for e in st["effects"])]
            self._desire_cache[cid] = rows
        return rows

    def _only_name(self, uid):
        """Status 124 TreatOnlySpecifyCard (action 246, target 0x23 this card, amount = card id): "this card becomes /
        is regarded as <card>" -- a card rule of the card's own unconditional CONT, in the zone its header names
        (D-PR/555 {Deck}; DZ-SS11/026 anywhere)."""
        cid = self.inst[uid].cid
        rows = self._only_cache.get(cid)
        if rows is None:
            rows = [(ab, e.get("amount", 0)) for ab in (self.db[cid].abilities if cid in self.db else ())
                    if ab.kind == 1 for st in ab.st[:1] if not st["conditions"] for e in st["effects"]
                    if e.get("action") == 246 and (e.get("target", 0) >> 16) == 0x23]
            self._only_cache[cid] = rows
        for ab, other in rows:
            if other in self.db and self._zone_ok(ab, uid):
                return self.db[other].name
        return None

    def _cannot_play(self, uid):
        """Status CannotPlay (action 191, target 0x23 this card, a CONT with no condition): this card cannot be played."""
        cid = self.inst[uid].cid
        hit = self._noplay_cache.get(cid)
        if hit is None:
            hit = any(ab.kind == 1 and not st["conditions"] and e.get("action") in (191, 399)   # 399: status 225, cannot be played
                      and (e.get("target", 0) >> 16) == 0x23
                      for ab in (self.db[cid].abilities if cid in self.db else ()) for st in ab.st[:1]
                      for e in st["effects"])
            self._noplay_cache[cid] = hit
        if hit:
            return True
        ins = self.inst[uid]                                # a CONT with conditions (2026-11-15, "only one in the
        for ab in (self.db[cid].abilities if cid in self.db else ()):   # order zone" rows: in hand, circle 6) is evaluated now
            if ab.kind != 1 or not ab.st or not ab.st[0]["conditions"] or not self._zone_ok(ab, uid):
                continue
            st = ab.st[0]
            if any(e.get("action") in (191, 399) and (e.get("target", 0) >> 16) == 0x23 for e in st["effects"])                     and ip.conditions_ok(self, ip.Frame(ab, ins.owner, uid, cid, "cont"), st["conditions"]):
                return True
        return False

    # ------------------------------------------------------------------ overDress ({i:23}) / XoverDress ({i:29})
    def dress_of(self, uid):
        """A unit's originalDress (query zone 34, zone high 0x10): Player.dress cards whose pos is that unit."""
        ins = self.inst.get(uid)
        if ins is None:
            return []
        return [d for d in self.p[ins.owner].dress if self.inst[d].pos == uid]

    def outer_of(self, uid):
        """The outerDress of an originalDress card (query zone 40, zone highs 0x42 / 0x68)."""
        ins = self.inst.get(uid)
        return ins.pos if ins is not None and ins.zone == "dress" and ins.pos in self.inst else None

    def _dress_to_drop(self, uid, zone):
        """Mod engine status 514 (action 510, dzbt11_e4.c): bit 1 = the outer leaves to a zone other than the drop,
        bit 2 = it goes to the deck or the bind zone: its originalDress go to the drop instead."""
        bits = 0
        for fl in self.cont_flags(uid):
            if isinstance(fl, tuple) and fl[0] == "dress_drop":
                bits |= fl[1]
        for s in self.inst[uid].status:
            if isinstance(s[0], tuple) and s[0][0] == "dress_drop":
                bits |= s[0][1]
        return bool((bits & 1 and zone != "drop") or (bits & 2 and zone in ("deck", "deck_top", "deck_bottom", "bind")))

    def make_dress(self, uid, outer):
        """FightActAppendDressOwner (sub_14032d200): the card becomes an originalDress of `outer` (its own
        originalDress go with it); event 154 for it."""
        ins = self.inst.get(uid)
        if ins is None or outer not in self.inst or ins.owner != self.inst[outer].owner or uid == outer:
            return False
        mine = self.dress_of(uid) if ins.zone == "circle" else []
        self.move(uid, "dress")
        if uid not in self.inst:
            return False
        self.inst[uid].pos = outer
        for d in mine:
            self.inst[d].pos = outer
        self.fire(154, uid)
        return True

    def overdress(self, i, uid, targets, xover=False, rest=False):
        """overDress (keyword 2, {i:23}) / XoverDress (keyword 12, {i:29}): the card from hand is placed on the circle of
        the (first) target, the targets become its originalDress, and it is in the {i:23} / {i:29} state (card_state_23
        0x140118fb0 / card_state_29 0x140119550) while it stays there; XoverDress also fires 153."""
        pos = self.pos_of(targets[0])
        if pos not in RCS:
            return False
        for t in targets:
            self.make_dress(t, uid)
        self.log(f"  {self.pname(i)} {'XoverDresses' if xover else 'overDresses'} {self.card(uid).short()} on "
                 f"{', '.join(self.card(t).short() for t in targets)} ({pos})")
        self.call(uid, pos)
        if uid in self.inst and self.pos_of(uid) == pos:
            self.add_status(uid, "state29" if xover else "state23", 10 ** 9)
            self.inst[uid].rested = rest
            if xover:
                self.fire(153, uid)                         # this unit is placed on RC by {i:29}
            else:                                           # FightActAbilityOverDress state 6 (0x140323008), this card;
                self.fire(249, uid)                         # FightActAbilityXOverDress (0x1400c57b0) fires only 153
        return True

    def dress_moves(self, i, u):
        """overDress / XoverDress choices for card u: its keyword 2 / 12 CONT row's selects describe the units it may
        stack on (keyword 2: one unit matching any select; keyword 12: one distinct unit per select)."""
        c = self.card(u)
        out = []
        for ab in c.abilities:
            if ab.kind != 1 or ab.keyword not in (2, 12) or not ab.st:
                continue
            f = ip.Frame(ab, i, u, c.id, "cont")
            lists = [[x for x in ip.select_cands(self, f, s) if self.pos_of(x) in RCS and self.inst[x].owner == i
                      and x != u and not self.inst[x].locked] for s in ab.st[0]["selects"]]
            for k, s in enumerate(ab.st[0]["selects"]):     # mode 33: `per` or more with different card names (one
                if (s.get("number", 0) & 0xFFFF) == 33:     # pick of the first distinct names)
                    names, pick = set(), []
                    for x in lists[k]:
                        if not (self.names(x) & names):
                            pick.append(x)
                            names |= self.names(x)
                    lists[k] = [tuple(pick[:max(1, s.get("per", 0) or 1)])] if len(pick) >= (s.get("per", 0) or 1) else []
            if ab.keyword == 2:
                for t in dict.fromkeys(x for lst in lists for x in lst):
                    out.append(("overdress", u, t))
            elif lists and all(lists):
                for combo in itertools.product(*lists):
                    flat = tuple(y for x in combo for y in (x if isinstance(x, tuple) else (x,)))
                    if len(set(flat)) == len(flat):
                        out.append(("xoverdress", u, flat))
        return out

    def flag(self, uid, name):
        """A unit status from an effect (add_status) or a CONT (cont_flags)."""
        return self.has_status(uid, name) or name in self.cont_flags(uid)

    def units(self, i):
        """uids of player i's units (VC + RCs, not locked cards)."""
        return [u for u in self.p[i].circles.values() if u is not None and not self.inst[u].locked]

    def pos_of(self, uid):
        ins = self.inst.get(uid)
        return ins.pos if ins is not None and ins.zone == "circle" else None

    def zone_of(self, uid):
        ins = self.inst.get(uid)
        return None if ins is None else ins.zone

    def front_units(self, i):
        return [u for u in self.units(i) if self.pos_of(u) in FRONT]

    def limit_break(self, i, n=4):
        """Limit Break N (14.2): N or more cards in your damage zone."""
        return len(self.p[i].damage) >= n

    def ability_of(self, cid, index):
        c = self.db.get(cid)
        if c is None:
            return None
        return next((a for a in list(c.abilities) + hardcoded.for_card(c) if a.index == index), None)

    def abilities_of(self, uid):
        """Printed abilities + abilities given until now: [(ability, giver card id)]."""
        ins = self.inst[uid]
        out = [(a, ins.cid) for a in self.card(uid).abilities if a.kind != 0]
        out += [(a, ins.cid) for a in hardcoded.for_card(self.card(uid))]
        for cid, idx, _until in ins.granted:
            a = self.ability_of(cid, idx)
            if a is not None:
                out.append((a, cid))
        for cid, idx in self._cont_granted(uid):
            a = self.ability_of(cid, idx)
            if a is not None:
                out.append((a, cid))
        if ins.zone == "circle" and ins.pos == "VC" and self.p[ins.owner].attached:   # 6.9.3.4: the vanguard gets
            for x in self.attached_to(uid):                 # every ability of its attached units
                out += [(a, self.inst[x].cid) for a in self.card(x).abilities if a.kind != 0]
        return out

    def attached_to(self, vg):
        """The units attached to this vanguard (6.9.2.3)."""
        pl = self.p[self.inst[vg].owner]
        return [u for u in pl.attached if self.inst[u].pos == vg]

    def attach(self, uid, vg):
        """6.9.2 / FightActAttach (action 263; attach_effect 0x1402f9ff0, flags 0x280: the card keeps its stand / rest
        state): a rear-guard goes to its vanguard's circle as an attached unit associated with it. It cannot attack or
        be attacked and its own abilities do not work; the vanguard gets its power and abilities."""
        ins = self.inst.get(uid)
        if ins is None or self.pos_of(uid) not in RCS or vg not in self.inst or self.pos_of(vg) != "VC" \
                or self.inst[vg].owner != ins.owner:
            return False                                    # 6.9.2.1
        pl = self.p[ins.owner]
        pl.circles[ins.pos] = None
        pl.attached.append(uid)
        ins.zone, ins.pos = "attached", vg
        self._cc = None
        self.log(f"  {self.name(uid)} is attached to {self.name(vg)}")
        return True

    def _attach_rule(self):
        """13.12 illegal attached card: an attached unit whose vanguard is gone (not on VC) moves to an RC."""
        for pl in self.p:
            for a in list(pl.attached):
                v = self.inst[a].pos
                if v not in self.inst or self.pos_of(v) != "VC":
                    self.detach(a)
        # The exe's rule check sub_1400d5290 lists every card with the attached flag 0x2000 whose link is not a same-owner
        # vanguard for unattaching. After a Stride onto a Legion the mate is a heart (0x8000) but keeps 0x2000, linked to its
        # leader (a heart now), and unattach_hook KEEPS a D-Legion mate (no unlink, no move). The board is unchanged, so the
        # check lists it again every frame: the game froze (2026-11-22, 2154 log lines). gunits.c gu_lg_check_cb (mid hook
        # 0x1400d54da, in vt61b / vt63 / engine_g_test) skips a heart mate. LEGION_HEART_CHECK_SKIP = False models an engine
        # without it.
        for pl in self.p:
            lh = getattr(pl, "legion_hearted", None)
            mates = [m for m in (lh[1] if lh else ()) if m in pl.heart]
            if mates and not LEGION_HEART_CHECK_SKIP:
                raise RuntimeError(f"FREEZE: attached-card rule check loops on the heart Legion mate {self.name(mates[0])} "
                                   "(unattach requested and kept every frame; gunits.c gu_lg_check_cb missing)")

    def break_mate(self, uid):
        """bt17.c action 908 + the game's action 264: a Legion mate noted this turn leaves to the DROP zone at once (unattach_hook /
        unattach_dest_cb send a noted mate to the drop zone instead of the soul)."""
        for j, pj in enumerate(self.p):
            if uid in pj.legion and self.break_legion is not None and self.break_legion == (j, self.turn):
                pj.legion.remove(uid)
                pj.drop.append(uid)
                self.inst[uid].zone = "drop"
                self._cc = None
                self.log(f"  {self.name(uid)} (Legion mate) is put into the drop zone (action 908 + 264)")
                if not pj.legion:
                    self.break_legion = None
                return True
        return False

    def detach(self, uid, pos=None, rest=None):
        """An attached unit stops being attached and moves to one of its master's RCs (FightActUnattach, action 264;
        the end phase, 9.11.6 / 6.9.5, at rest; the illegal attached card rule, 13.12): the chosen RC, else an open one,
        else the weakest rear-guard's (that unit is retired)."""
        ins = self.inst.get(uid)
        if ins is None or ins.zone != "attached":
            return False
        pl = self.p[ins.owner]
        if pos is None:
            opens = [c for c in RCS if pl.circles[c] is None]
            pos = opens[0] if opens else min(RCS, key=lambda c: self.power(pl.circles[c], battle_bonus=False))
        old = pl.circles[pos]
        if old is not None:
            self.retire(old, placing=True)
        pl.attached.remove(uid)
        pl.circles[pos] = uid
        ins.zone, ins.pos = "circle", pos
        if rest is not None:
            ins.rested = rest
        self._cc = None
        self.log(f"  {self.name(uid)} is no longer attached: to {pos}" + (" as {REST}" if ins.rested else ""))
        return True

    def _cont_granted(self, uid):
        """(giver card id, hidden row) a CONT gives this unit while it holds (actions 18 / 88 in a CONT)."""
        # during a CONT pass: the previous pass's grants, so a CONT a CONT gave applies too (G-TD03/002 Ahsha, 2026-11-26)
        return [(x[1], x[2]) for x in self.cont_flags_during(uid) if isinstance(x, tuple) and x[0] == "grant"]

    def _act_row(self, cid, idx):
        """A hidden row some card gives with action 363 (status 154 AppendStartupAbility) is an ACT, though its kind is 0
        (retail BT06/059#1, BT07/102#2; G-BT06/103 Lizbeth, 2026-11-18): usable in _act_moves, never applied as a CONT."""
        rows = getattr(self, "_act_rows_cache", None)
        if rows is None:
            rows = self._act_rows_cache = {(c.id, e[2]) for c in self.db.values() for a in c.abilities
                                           for s in a.steps for e in s.get("effects", []) if e[0] == 363}
        return (cid, idx) in rows

    # ------------------------------------------------------------------ numbers (11.11 layers, simplified)
    def _mods(self, uid, stat):
        return sum(m[1] for m in self.inst[uid].mods if m[0] == stat)

    def cont(self, uid):
        if self._in_cont:
            return {}
        return self._cont()[0].get(uid) or {}

    def cont_flags(self, uid):
        if self._in_cont:
            return ()
        return self._cont()[1].get(uid, ())

    def cont_player(self, i):
        if self._in_cont:
            return {}
        return self._cont()[2][i]

    def power(self, uid, battle_bonus=True):
        c = self.card(uid)
        i = self.inst[uid]
        base = c.power
        set_base = [m[1] for m in i.mods if m[0] == "base_power"] or ([self.cont(uid)["base_power"]]
                                                                      if self.cont(uid).get("base_power") else [])
        if set_base:                                        # status 103 ChangeBasePower (action 203)
            base = set_base[-1]
        elif c.type == cdb.T_G and base < 0:                  # a G unit: the heart's power + N (printed -N-1)
            h = self.heart_of(uid) if i.zone == "circle" else None
            base = (self.power(h, battle_bonus=False) if h is not None else 0) + (-base - 1)
        locked = self.has_status(uid, "power_lock")
        p = base if locked else base + self._mods(uid, "power") + self.cont(uid).get("power", 0)
        pos = self.pos_of(uid)
        if pos in RCS and self.flag(uid, "vg_triggers") and self.vg(i.owner) is not None:
            p += self._mods(self.vg(i.owner), "trig_power")   # status 504: the trigger power its vanguard got
        if pos == "VC" and self.p[i.owner].attached and not locked:      # 6.9.3.5: + the power of each attached unit
            p += sum(self.power(a, battle_bonus=False) for a in self.attached_to(uid))
        pl = self.p[i.owner]
        if not locked and pos is not None and pl.persona_turn == self.turn and self.turn:
            if pos in FRONT or self.cont_player(i.owner).get("persona_back"):
                pp = self.pstatus(i.owner, "persona_power")   # status 82 ChangePersonaRidePower (action 162)
                p += pp[0] if pp is not None and pp[0] else PERSONA_POWER   # persona ride: front row (6.3.8), 160: back too
        if not locked and pos in RCS and pl.effects and uid in pl.placed_by_ability:
            p += sum(e[1] for e in pl.effects if e[0] == "ability_rg_power")   # Hakusui&Remred's player effect
        b = self.battle
        if pos == "VC" and pl.legion and b is not None and b.attacker == uid:
            p += sum(self.power(m, battle_bonus=False) for m in pl.legion)   # Legion: leader + the mate's LIVE power
            #                                                     while it attacks (status_value_hook: card_power(mate))
        if battle_bonus and b is not None:
            if not locked and uid == b.attacker and b.booster is not None and self.pos_of(b.booster) == BEHIND.get(b.atk_pos) \
                    and self.pos_of(uid) == b.atk_pos:
                p += self.power(b.booster, battle_bonus=False)          # boost (10.4.1.12)
            if not locked and uid == b.attacker:
                p += sum(self.power(x, battle_bonus=False) for x in b.extra_boosters if self.pos_of(x) in RCS)
            if uid in b.target_uids():
                p += sum(self.shield(gd) for gd, t in b.guard_of.items() if t == uid and gd in pl.gc)  # 6.2.4
        return p

    def crit(self, uid):
        extra = 0
        if self.pos_of(uid) in RCS and self.flag(uid, "vg_triggers") and self.vg(self.inst[uid].owner) is not None:
            extra = self._mods(self.vg(self.inst[uid].owner), "crit_t")   # status 504 (action 458)
        return 1 + self._mods(uid, "crit") + self._mods(uid, "crit_t") + self.cont(uid).get("crit", 0) + extra

    def shield(self, uid):
        return self.card(uid).shield + self._mods(uid, "shield") + self.cont(uid).get("shield", 0)

    def drive(self, uid):
        if self.has_status(uid, "single_drive"):          # loses "Twin Drive!!" (action 313)
            return 1
        base = 3 if self.flag(uid, "triple_drive") else self.card(uid).drive   # status 40 GetTripleDrive (action 72)
        if self.flag(uid, "drive_no_dec"):                  # status 64 NotDecDriveAbility (action 134): no decreases
            return base + sum(m[1] for m in self.inst[uid].mods if m[0] == "drive" and m[1] > 0) \
                + max(0, self.cont(uid).get("drive", 0))
        return base + self._mods(uid, "drive") + self.cont(uid).get("drive", 0)

    def add_mod(self, uid, stat, amount, until, src=None, append_act=True):
        # append_act=False: a trigger effect's power, not a status-append act: the Success hook never sees it (INFERRED,
        # 20261205-111835 #71-#72: two drive-check +5000 took Greybelly 13000 -> 23000, the game raised no Success 946)
        # vt109 (card-fixer 2026-12-05) also sees trigger power (163818 #67: "got a [Power] increase from a trigger
        # effect" -> event 946); vt107 did not (111835 #71-#72)
        succ = stat == "power" and amount > 0 and (append_act or _gf.engine_piece(_gf.SUCCESS_TRIGGER_MARK))             and ip.g_test() and self.pos_of(uid) in RCS   # gc1.c Success: the
        before = self.power(uid) if succ else None          # power before the status-append act
        self.inst[uid].mods.append([stat, amount, until])
        self._cc = None
        if succ and self.power(uid) > before:               # event 946 "your rear-guard's power becomes N or greater":
            # vt109's hook reads one raise late (engine log of 163818: "31319 power 13000 -> 17000 (event 946)" then "no
            # raise seen (power 13000 -> 13000)" for Bigbelly's +4000 on a 9000 Tiger; a drive +5000 13000 -> 18000 logged
            # as 18000 -> 23000 and fired Success 20000): before = the true power after, the raise counted twice while
            # the event is dispatched. vt107 compared the true before / after.
            late = _gf.engine_piece(_gf.SUCCESS_TRIGGER_MARK) and not _gf.engine_piece(_gf.SUCCESS_FIXED_MARK)   # vt111 fixed
            self._succ_before = self.power(uid) if late else before   # the trigger's filter 26 (or grade) N:
            tmp = [stat, amount, until] if late else None              # before < N, after >= N
            if tmp:
                self.inst[uid].mods.append(tmp)
                self._cc = None
            try:
                self.fire(946, uid, player=self.inst[uid].owner)
            finally:
                self._succ_before = None
                if tmp:
                    self.inst[uid].mods.remove(tmp)
                    self._cc = None
        if self._res_frame is not None:                     # FightActAppendAdditional 0x14032bc3f: a store record 0x27
            self._res_frame.ctx.setdefault("status_values", []).append(amount)   # with the status value (condition 124)
        if stat == "power" and amount > 0 and (ip.g_test() or ip.engine_at_least(198)):   # gpower.c (installed 10.6.198): event 912 "this unit's power
            s = src if src is not None else self._src()                 # is increased by an effect of your card" (effects and
            if s is not None and s in self.inst and self.inst[s].owner == self.inst[uid].owner:   # trigger effects, not CONTs)
                self.fire(912, uid, player=self.inst[uid].owner, fsub=s)

    def has_skill(self, uid, sk):
        """The card's skill (header +0x3E), or Boost / Intercept a status gives it: actions 19 / 70 = statuses 13 GetBoost /
        38 GetIntercept (as a CONT or until the end of the effect's duration)."""
        if self.card(uid).skill == sk:
            return True
        name = {cdb.SK_BOOST: "get_boost", cdb.SK_INTERCEPT: "get_intercept"}.get(sk)
        return name is not None and (self.has_status(uid, name) or name in self.cont_flags(uid))

    def add_status(self, uid, name, until):
        self.inst[uid].status.append([name, until])
        if name == "cant_be_hit":
            self.stats["sentinels"] += 1
        self._cc = None

    def has_status(self, uid, name):
        return any(s[0] == name for s in self.inst[uid].status)

    # ------------------------------------------------------------------ CONT abilities
    def _gates_ok(self, ab, owner, uid=None):
        """The header keyword's gate (FightTableAbility vf 0xa0 -> 0x140319200, a switch on the keyword; the header's
        active block = kind, subject, value, value2, extra): 26 Limit Break (kind 1: damage >= value); 10 '{i:27}-X';
        15 / 16 / 31 / 29 Generation Break 1 / 2 / 3 / value (0x140169670: face-up G units in the G zone, + 1 when the
        vanguard is a G unit); 22 Ritual (kind 1: grade 1 cards in your drop >= value, 0x14016a1d0); 23 (kind 2: GB value
        and Ritual extra); 5 / 6 all face-up cards in your bind zone have odd / even grades (0x14016a2a0 / 0x140168f60);
        20 / 32 once per fight (fighter +0x9a2c / +0x9a30 < 1); 2 / 12 / 33 never (definition rows); the rest open."""
        kw, kind, val = ab.keyword, ab.active_kind, ab.active_value
        pl = self.p[owner]
        if kw in (2, 12, 33):
            return False
        if kw > 34:                                          # 0x140319200 `cmp ebx, 0x22; ja`: never active (2026-11-26, Rescue
            #                                                  keyword 56 dead in game); opened as keyword 0 by his ms3_kw_active
            #                                                  (45, 10.6.198), his dzbt13_e1.c (46 [Fantome Skill], 10.6.213) and
            #                                                  our hunk there (KW_OPEN 50-99 / 146-255: Super marks, Harmony 146,
            #                                                  its marker 147; 47-49 and 100-145 closed, 2026-11-27 g-engine-2)
            # shortcut: KW_OPEN mirrored by hand from make_addon_engine (g-engine-2); a change there must change this line
            return (kw == 45 and _gf.has("kw45_strike_shot")) or (kw == 46 and _gf.has("kw46_fantome")) or \
                (kw == 47 and _gf.has("kw47_rebirth")) or \
                ((50 <= kw <= 99 or 146 <= kw <= 255) and _gf.has("kw_gate_open"))
        if kw in (15, 16, 31, 29):
            if uid is not None and uid in self.inst and self.has_status(uid, "gbreak_on"):
                return True                                  # status 187 EnableGBreak (action 341) on this unit
            return self.generation_break(owner) >= {15: 1, 16: 2, 31: 3}.get(kw, val)
        if kw == 22:
            return kind == 1 and self.ritual_count(owner) >= val
        if kw == 23:
            extra = ab.hdr.get("active_extra", 0) if getattr(ab, "hdr", None) else 0
            return kind == 2 and self.generation_break(owner) >= val and self.ritual_count(owner) >= extra
        if kw in (5, 6):
            if self.pstatus(owner, "wings_on") is not None:    # status 68 EnableWhiteWingAndBlackWing (action 145)
                return True
            up = [u for u in pl.bind if not self.inst[u].face_down]
            return bool(up) and all(self.grade(u) % 2 == (1 if kw == 5 else 0) for u in up)
        if kw in (20, 32):
            return pl.once_per_fight.get(kw, 0) < 1
        if ab.active_kind == 1 and ab.keyword == 26:
            if ab.active_value == 4 and any(u is not None and self.inst[u].cid in lb4_enablers() and not self.inst[u].locked
                                            for pos, u in self.p[owner].circles.items() if pos in RCS):
                return True                                  # bt17.c: Limit Break 4 switched on by a rear-guard
            if ab.active_value == 5 and ip.g_test() and len(self.p[owner].damage) >= 4 and any(
                    u in self.lb5_as_4[owner] for pos, u in self.p[owner].circles.items() if pos in RCS and u is not None):
                return True                                  # gc1.c 916 (test build): LB5 as LB4 while that unit is on an RC
            return len(self.p[owner].damage) >= ab.active_value
        if ab.active_kind == 1 and ab.keyword == 10:
            v = self.vg(owner)
            if v is None:
                return False
            c = self.card(v)
            return any(a.keyword == 10 for a in c.abilities) and cdb.has_name_part(c, ab.active_value, self.parts)
        return True

    def generation_break(self, i):
        """Face-up G units in the G zone (+ 1 when the vanguard is a G unit): 0x140169670."""
        pl = self.p[i]
        n = sum(1 for u in pl.gzone if not self.inst[u].face_down and (self.card(u).type == cdb.T_G
                                                                       or (ip.g_test() and u in self.gz_gunits)))
        if _gf.engine_piece(_gf.KALEB_GORDER_GB_MARK):       # kaleb_clan.c (Kaleb 2026-12-10): a G Order is not a unit, face up
            n -= sum(1 for u in pl.gzone if not self.inst[u].face_down and self.inst[u].cid in KALEB_GORDER)   # it is no G unit
        #                                                         gc1.c 946 (test build): 'regarded as a G unit' (G-BT06/104)
        v = self.vg(i)
        if _gf.engine_piece(_gf.KALEB_XACCESS_GB_MARK):      # kaleb_xaccess.c (Kaleb 2026-12-10): X-Access units on your RC count
            n += sum(1 for c in RCS if pl.circles[c] is not None and self.inst[pl.circles[c]].cid in KALEB_XACCESS)
        return n + (1 if v is not None and self.card(v).type == cdb.T_G else 0)

    def ritual_count(self, i):
        """Grade 1 cards in the drop zone (0x14016a1d0: query zone 7, criterion 1 compare 5 value 1)."""
        return sum(1 for u in self.p[i].drop if self.grade(u) == 1)

    def _zone_cont(self, cid):
        """The card has a CONT that names a zone off the field (hand, soul, drop, trigger zone, bind, damage)."""
        hit = self._zone_cont_cache.get(cid)
        if hit is None:
            hit = cid in self.db and any(ab.kind == 1 and set(ab.circles) & {6, 7, 9, 11, 12, 13, 14, 17, 19}   # 17: gauge zone; 13 / 14 deck / ride deck
                                         for ab in self.db[cid].abilities)
            self._zone_cont_cache[cid] = hit
        return hit

    def _zone_ok(self, ab, uid):
        """Header circles (where the ability works); none = anywhere."""
        codes = ab.circles
        if not codes:
            return True
        ins = self.inst[uid]
        for code in codes:
            if code in CIRCLE_CODES:
                where = ins.pos if ins.zone == "circle" else ("GC" if ins.zone == "gc" else
                                                              "VC" if ins.zone in ("arms", "legion") else None)
                #                                             legion: the mate sits in the VC zone list (record_in_zone)
                if where in CIRCLE_CODES[code]:
                    return True
            elif ZONE_CODES.get(code) == ins.zone:
                return True
            elif code == 23 and ins.zone == "gzone" and not ins.face_down and ip.g_test():
                return True                                   # gc1.c circle 23 (test build): face up in the G zone
            elif code == 24 and ins.zone == "gzone" and ins.face_down and _gf.engine_piece(_gf.GZ_DOWN_MARK):
                return True                                   # circle_hook 24: face down in the G zone, any copy, any turn
            elif code == 22 and ins.zone == "gzone" and ins.face_down:
                if self.tp == ins.owner or not self.gguard_available(ins.owner):   # gunits.c gunit_first_face_down: circle 22
                    continue                                  # opens for the NON-turn player while gb_available only (a
                #                                               G guard), never in its owner's turn (Neon Gyze #4, 2026-12-07)
                first = next(x for x in self.p[ins.owner].gzone if self.inst[x].face_down and self.inst[x].cid == ins.cid)
                if first == uid:
                    return True
        return False

    def grant_alive(self, u, cid, idx):
        """INFERRED 2026-12-05 (vt107 recordings 085416 #111 Nadel #3, 165938 #166 Kundalini #2; Accend #4 on an unmoved VC
        did start): an AUTO row given by action 88 never starts once the GIVER left the place it gave from (moved RC to RC,
        or left the GC). The exe site was not traced."""
        gf_ = self.__dict__.get("grant_from", {}).get((u, cid, idx))
        if gf_ is None:
            return True
        giver, zone, pos = gf_
        gi = self.inst.get(giver)
        return gi is not None and gi.zone == zone and gi.pos == pos

    def _cont(self):
        b_ = self.battle                                   # (booster: Baldareid-type "during the battle this unit boosted")
        key = (self.phase, self.tp, b_.attacker if b_ is not None else None, getattr(b_, "booster", None))
        if self._cc is not None and getattr(self, "_cc_key", None) == key:   # CONT durations read phase / battle
            return self._cc
        self._cc_key = key
        self._cont_pre, self._cont_pre_p = {}, [{}, {}]
        umods, uflags, pflags = self._cont_pass()
        if any("friend" in fl for fl in uflags.values()) or any(p.get("dark_night") or p.get("abyssal") for p in pflags) \
                or any(isinstance(x, tuple) and x[0] == "grant" for fl in uflags.values() for x in fl) \
                or any(isinstance(x, str) and x.startswith("clan") for fl in uflags.values() for x in fl):   # rows a CONT
            #                                                 gives; "also a <<clan>>" (Lord's clan lists, 102152 #65)
            self._cont_pre, self._cont_pre_p = uflags, pflags  # statuses other CONTs read (84 "Friends", 26 / 27 the
            umods, uflags, pflags = self._cont_pass()          # World): one more pass with the first pass's visible
        self._cont_pre, self._cont_pre_p = {}, [{}, {}]
        self._cc = (umods, uflags, pflags)
        return self._cc

    def _cont_pre_player(self, i):
        return self._cont_pre_p[i] if self._cont_pre_p else {}

    def cont_flags_during(self, uid):
        """Statuses a condition reads while CONTs are being applied (the previous pass's)."""
        return self._cont_pre.get(uid, ()) if self._in_cont else self.cont_flags(uid)

    def _cont_pass(self):
        self._in_cont = True
        umods, uflags, pflags = {}, {}, [{}, {}]
        try:
            for i in (0, 1):
                pl = self.p[i]
                holders = [u for u in pl.circles.values() if u is not None and not self.inst[u].locked]
                holders += pl.gc + pl.order_zone + pl.dress + [u for u in pl.drop if self.inst[u].granted]
                holders += pl.arms                          # arms orders: their {VC} rows work while armed (17.7.6)
                holders += pl.legion                        # Legion mate: cont_collect 0x140326f10 takes every card of the
                #                                             fighter and the VC check passes for VC[1] (record_in_zone)
                holders += pl.crests                       # crest cards (FightActGetCrest): their rows have no zone tag
                holders += [u for z in (pl.hand, pl.soul, pl.trigger, pl.drop, pl.bind, pl.damage, pl.deck, pl.ride_deck) for u in z
                            if self._zone_cont(self.inst[u].cid) and u not in holders]
                holders += [u for u in pl.gauge if self._zone_cont(self.inst[u].cid)]   # "{CONT}{Gauge Zone}"   # "{CONT}{Soul}" etc.
                holders += [u for u in pl.gzone if any(ab.kind == 1 and set(ab.circles) & {22, 23, 24}   # G zone CONTs:
                                                       for ab in self.card(u).abilities)]   # 23 face up (G-BT09/009 Split Pegasus),
                #   22 / 24 face down (G-BT11/001 Gancelot, G-EB03/019 Gaoield); _zone_ok decides. cont_collect 0x140326f10 walks the
                #   fighter's whole card array (+0x448), so a CONT works wherever its circle opens: the deck (13, "{CONT}(Deck)"
                #   grade / name rows: G-BT11/050 Starius, G-BT06/025 Selim ...) and the ride deck (14) too
                for uid in holders:
                    if self.has_status(uid, "lost_cont"):    # status LostContAbility (action 197, from an effect)
                        continue
                    for ab, giver in self.abilities_of(uid):
                        if ab.kind == 1 or (ab.kind == 0 and not ab.events and not self._act_row(giver, ab.index)):
                            if ab.kind == 1 and not ab.circles and self.inst[uid].zone not in ("circle", "dress", "crests", "arms"):
                                continue                 # a CONT without a zone tag works on the field (and as an
                            #                              originalDress: "this card's outerDress get ...")
                            if not self._zone_ok(ab, uid) or not self._gates_ok(ab, i, uid):
                                continue
                            hc_ = getattr(ab, "hard_cont", None)   # hardcoded.py CONT (a native card): {stat: amount}
                            if hc_ is not None:
                                for k_, v_ in (hc_(self, uid) or {}).items():
                                    d_ = umods.setdefault(uid, {})
                                    d_[k_] = d_.get(k_, 0) + v_
                                continue
                            self._apply_cont(ab, giver, i, uid, umods, uflags, pflags)
                for cid, idx, _until, holder in pl.granted:
                    ab = self.ability_of(cid, idx)
                    if ab is not None and not ab.events:
                        self._apply_cont(ab, cid, i, holder, umods, uflags, pflags)
                for pos, marks in pl.markers.items():
                    u = pl.circles[pos]
                    for mcid in marks:
                        for ab in self.db[mcid].abilities if mcid in self.db else ():
                            if ab.kind == 1:
                                self._apply_cont(ab, mcid, i, u, umods, uflags, pflags, marker_unit=u)
        finally:
            self._in_cont = False
        return umods, uflags, pflags

    def _cont_duration_active(self, dh, owner, holder):
        """A CONT effect's duration high word (duration_active 0x1403186c0): 8 during your turn and 10 during your
        opponent's turn, both NOT in the end phase (game+0x33e0 == 6); 1/2 while this card is the battle's attacker
        (0x140319fe0); 0, 9 and the rest always (3 and the others are not used by our rows)."""
        if dh in (8, 10):
            return self.phase not in ("end", "end2") and (self.tp == owner) == (dh == 8)
        if dh in (1, 2):
            return self.battle is not None and holder is not None and self.battle.attacker == holder
        if dh in (3, 13, 19):                               # duration_active cases 0x14031871a / 0x1403189d8 / 0x140318d03
            b = self.battle
            if b is None or holder is None:
                return False
            if dh == 3:                                     # the battle this card attacked or boosted
                return holder in (b.attacker, b.booster)
            if dh == 13:                                    # ... this card attacked a grade 3 or greater unit (sub_14014d4a0)
                return b.attacker == holder and any(u in self.inst and self.grade(u) >= 3 for _p, u in b.targets)
            return b.atk_pos == "VC" and b.attacker in self.inst and self.inst[b.attacker].owner == owner   # 19: your
            #                                                 vanguard attacked (is_vanguard on the battle's attacker)
        if dh in (11, 12):                                  # the battle this card attacked a rear-guard (11, retail D-BT02/001#0) /
            b = self.battle                                 # a vanguard (12, D-BT03/110#1); inferred from those texts (2026-11-19)
            return (b is not None and holder is not None and b.attacker == holder
                    and any(p == "VC" for p, _u in b.targets) == (dh == 12))
        if dh == 7:                                         # sub_14031a160: the battle this card attacks while boosted
            b = self.battle
            return b is not None and holder is not None and b.attacker == holder and b.booster is not None
        if dh in (5, 6):                                    # 6: this card is the battle's booster (sub_14031a0a0); 5: the
            b = self.battle                                 # same while the attacker is a vanguard (cases 0x1403188ac /
            return (b is not None and holder is not None and b.booster == holder   # 0x1403188f0)
                    and (dh == 6 or b.atk_pos == "VC"))
        return True

    def _apply_cont(self, ab, giver, owner, holder, umods, uflags, pflags, marker_unit=None):
        f = ip.Frame(ab, owner, holder, giver, "cont")
        prev, self._fctx = getattr(self, "_fctx", None), f   # queries of this CONT read its card (filters 190 / 206)
        try:
            self._apply_cont_body(f, ab, giver, owner, holder, umods, uflags, pflags, marker_unit)
        finally:
            self._fctx = prev

    def _apply_cont_body(self, f, ab, giver, owner, holder, umods, uflags, pflags, marker_unit):
        for k, st in enumerate(ab.st[:4]):                  # only 4 CONT steps apply
            f.k = k
            if not ip.conditions_ok(self, f, st["conditions"]):
                if self.probe is not None:
                    self.probe.cont(giver, ab.index, False)
                continue
            if self.probe is not None:
                self.probe.cont(giver, ab.index, True)
            for e in st["effects"]:
                if not self._cont_duration_active(e.get("duration", 0) >> 16, owner, holder):
                    continue
                a = e.get("action", 0)
                if (e.get("target", 0) >> 16) == 0x4D:      # units on this circle (marker)
                    ts = [marker_unit] if marker_unit is not None else []
                else:
                    ts = ip.targets(self, f, e)
                if a == 14:                                # status 8 CannotChoice on each target (per unit, VC / GC too:
                    for t in ts:                           # Resist = 0x210000, D-BT01/020#0); read in select_cands
                        uflags.setdefault(t, set()).add("unchoosable")
                    continue
                if a == 280 and ts:                        # your rear-guards cannot be moved by the opponent
                    pflags[owner]["rg_unmovable"] = True
                    continue
                if a == 281:                               # status 0x96 (sub_1401329f0 0x140132c08): during the battle this unit
                    if self.battle is not None and self.battle.attacker == holder:   # attacks, no grade == amount to GC
                        pflags[1 - owner].setdefault("no_gc_grades", set()).add(e.get("amount", 0))
                    continue
                if a == 1945 and ip.g_test():               # G test gc1.c: status 590 on that player card (CONT): all of
                    side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner   # its trigger effects
                    pflags[side]["null_triggers"] = True   # are nullified (eb09_nullify_card)
                    continue
                if a == 1951 and ip.g_test():               # gc1.c 2026-11-20 status 591 on that player card (CONT, G-BT07/010
                    side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner   # Chronofang): Stride-cost
                    pflags[side]["cf_stride"] = True       # discards grade +3, bound face up (ip.stride_grade / pay_entry)
                    continue
                if a in (1955, 1956, 1971) and ip.g_test():  # gc1.c gfix E2 (2026-11-21): statuses 592 / 593 on that player card:
                    side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner   # Stride-cost discards
                    pflags[side][{1955: "stride_p2", 1956: "stride_p3_blaster", 1971: "stride_p2_taroutachi"}[a]] = True
                    continue                             # +2 / +3 (956: Blaster G unit) / +2 (1971 touken: Taroutachi G unit)
                if a == 1972 and ip.g_test():              # gc1.c g-gaps P2: status 623 on that player card: an alternative
                    side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner   # Stride cost (the offering
                    pflags[side].setdefault("alt_stride", []).append(   # card's hidden row `amount`, G-unit pair)
                        (holder, e.get("amount", 0), e.get("replace", 0), e.get("replace_value", 0)))
                    continue
                if a == 2792 and _gf.engine_piece(_gf.KALEB_POINTS_MARK):   # kaleb_points.c: CONT stat (amount & 0xFF: 1 power /
                    stat_ = e.get("amount", 0) & 0xFF                          # 2 shield / 3 crit) + amount2 per your Point Counter
                    if 1 <= stat_ <= 3:
                        for t in ts:
                            if isinstance(t, int):
                                d = umods.setdefault(t, {})
                                k_ = {1: "power", 2: "shield", 3: "crit"}[stat_]
                                d[k_] = d.get(k_, 0) + e.get("amount2", 0) * self.kaleb_points(owner)
                    continue
                if a == 918 and ip.g_test():               # gc1.c (G test, 2026-11-19): per card in a zone, in a CONT: (cards
                    stat_, per_ = e.get("amount", 0) & 0xFF, (e.get("amount", 0) >> 8) & 0xFF   # the effect's own condition
                    if 1 <= stat_ <= 3 or (stat_ == 23 and _gf.engine_piece(_gf.PZ_DRIVE_MARK)):   # selector finds / per) x
                        #   amount2, status of action 1 / 2 / 3 / 23 (23 = drive: engines up to vt125 gave nothing, so The Purge's
                        #   drive -3 stood alone = drive 0, user 2026-12-07)
                        n = ip.per_zone_count(self, ip.Frame(ab, owner, holder, self.inst[holder].cid if holder in self.inst
                                                             else 0, "cont"), e) // max(per_, 1)
                        for t in ts:
                            if isinstance(t, int):
                                d = umods.setdefault(t, {})
                                k_ = {1: "power", 2: "shield", 3: "crit", 23: "drive"}[stat_]   # 23: G-BT13/003 (g-gaps-7)
                                d[k_] = d.get(k_, 0) + e.get("amount2", 0) * n
                    continue
                if a in (56, 80, 269, 288, 315, 334, 293, 295, 349, 387, 309, 404, 405, 126, 82, 253, 117, 228, 364, 384, 283, 317) or a in PER_X_EXE:   # power per counted card ("for each ...")
                    n = self._cont_count(a, e, owner, holder)
                    for t in ts:
                        if isinstance(t, int):
                            if a == 404:                    # status 12 Grade: + amount2 per counted card
                                uflags.setdefault(t, set()).add(("grade", (e.get("amount2", 0) or 1) * n, giver, ab.index))
                                continue
                            d = umods.setdefault(t, {})
                            stat = "shield" if a == 126 else "crit" if a == 364 else "power"   # 126: status 5 Shield,
                            # 364: status 2 Critical
                            d[stat] = d.get(stat, 0) + (e.get("amount2", 0) or 1000) * n
                    continue
                for t in ts:
                    if t == "player":
                        if a == 160:
                            pflags[owner]["persona_back"] = True
                        elif a in (34, 35):                 # player statuses 18 DarkNight / 19 AbyssalDarkNight; the
                            worlds = sum(1 for x in self.p[owner].order_zone if self.card(x).category == 2)   # 1 / 2+
                            if (a == 34 and worlds == 1) or (a == 35 and worlds >= 2):   # split: the cards' text
                                pflags[owner]["dark_night" if a == 34 else "abyssal"] = True   # (D-BT01/043 #2)
                        elif a in PLAYER_STATUS_ACTIONS:    # player statuses (see PLAYER_STATUS_ACTIONS)
                            side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner
                            pflags[side][PLAYER_STATUS_ACTIONS[a]] = (e.get("amount", 0), e.get("replace", 0),
                                                                      e.get("replace_value", 0))
                        elif a == 570:                      # mod engine status 538 (lbt02): (amount, race)
                            pflags[owner]["trigger_power_race"] = (e.get("amount", 0), e.get("amount2", 0))
                        elif a == 445:                      # mod engine: status 495 Stray Garden (your World)
                            pflags[owner]["stray_garden"] = True
                        elif a == 57:                       # status 27 MoveHorizontal (move list 0x140135980)
                            pflags[owner]["move_horizontal"] = True
                        elif a == 215:                      # status 108: soul cards passing the pair count as another
                            pflags[owner].setdefault("soul_kind", []).append(   # name (name counter 0x140316a89)
                                (e.get("replace", 0), e.get("replace_value", 0)))
                        elif a == 227:                      # status 113 CallPlantThisUnitPutPlantGauge (0x14032ea51)
                            pflags[owner].setdefault("plant_to_gauge", []).append(holder)
                        elif a == 229:                      # status 114 CostRetreatDiscardPlantGauge (cost_req_extra)
                            pflags[owner]["gauge_for_retire"] = True
                        elif a == 350:                      # status 194: the unit a call of THIS card's ability replaces
                            pflags[owner].setdefault("call_over_to_hand", []).append(holder)   # returns to hand
                        elif a == 46:                       # status 22 GuardianCallLowerLimit (target low 0xE: the
                            side = 1 - owner if (e.get("target", 0) & 0xFFFF) in ip.OPP_LOWS else owner   # opponent)
                            pflags[side]["guard_min"] = max(pflags[side].get("guard_min", 0), e.get("amount", 0))
                        continue
                    if not isinstance(t, int):
                        continue
                    if a in (1, 2, 3, 23):
                        stat = {1: "power", 2: "shield", 3: "crit", 23: "drive"}[a]
                        d = umods.setdefault(t, {})
                        amt = e.get("amount", 0)
                        if a == 1 and amt > 0 and holder in self.inst:   # action 680 (dzbt12_e5.c): + N to this card's CONT
                            amt += sum(x[0][1] for x in self.inst[holder].status   # power increases until end of turn
                                       if isinstance(x[0], tuple) and x[0][0] == "cont_power_plus")
                            # shortcut: plain CONT power only, not the per-card counts above; upgrade if a CONT "for each" gets 680
                        d[stat] = d.get(stat, 0) + amt
                    elif a == 203:                          # status 103 ChangeBasePower
                        umods.setdefault(t, {})["base_power"] = e.get("amount", 0)
                    elif a == 13:                           # status 7 CannotHit in a CONT (D-BT09/037 "all of your rear-guards
                        uflags.setdefault(t, set()).add("cant_be_hit")   # cannot be hit", D-BT10/016, D-LBT02/017; the
                        #                                 2026-12-07 G hunt counted 854 skipped: vgsim applied 13 as an effect only)
                    elif a == 292:                          # CannotNormalRide on this card (PR/0092 {CONT}{Hand})
                        uflags.setdefault(t, set()).add("no_normal_ride")
                    elif a in (52, 58, 21, 178, 179, 36):
                        uflags.setdefault(t, set()).add({52: "cant_attack", 58: "multi", 21: "back_attack",
                                                         36: "column_battle",   # status 20 AllBattleVerticalUnit
                                                         178: "from_drop", 179: "bottom_instead"}[a])
                    elif a in (1969, 1970) and ip.g_test():   # gc1.c P3 (G test, GC1_P3; was 966 / 967 = pr04.c's): status 620 / 621 = its OWNER's
                        uflags.setdefault(t, set()).add("owner_resist" if a == 1969 else "trigger_resist")   # effects / trigger effects
                    elif a == 270:                          # Restraint, unless it lost it this turn (action 271)
                        if not self.has_status(t, "no_restraint") and "no_restraint" not in uflags.get(t, ()):
                            uflags.setdefault(t, set()).add("cant_attack")
                    elif a == 271:                          # status 139 LostRestraint while the CONT holds (either order)
                        uflags.setdefault(t, set()).add("no_restraint")
                        uflags[t].discard("cant_attack")
                    elif a == 150:                          # status 71 NotGotAttackedRearguard: not by any rear-guard
                        uflags.setdefault(t, set()).add(("no_atk_rg_le", 99))
                    elif a == 268:
                        uflags.setdefault(t, set()).add("no_boost_me")
                    elif a == 99:                           # status 12 Grade: this card gets grade +N (added, 0x140116e30;
                        uflags.setdefault(t, set()).add(("grade", e.get("amount", 0), giver, ab.index))   # giver / row keep two CONTs apart)
                    elif a in (236, 166):                   # statuses 119 TreatSpecifyCard / 84 RidedTreatSpecifyCard
                        uflags.setdefault(t, set()).add(("regard" if a == 236 else "rode_regard", e.get("amount", 0)))
                    elif a == 92:                           # status 51 PersonaRideFromHand_NR_AN
                        uflags.setdefault(t, set()).add(("persona_any", e.get("replace", 0), e.get("replace_value", 0)))
                    elif a in (19, 70):                     # statuses 13 GetBoost / 38 GetIntercept
                        uflags.setdefault(t, set()).add("get_boost" if a == 19 else "get_intercept")
                    elif a == 130:                          # status 62 GetFriend: "Friends" (DZ-LBT01 Friend; condition 84)
                        uflags.setdefault(t, set()).add("friend")
                    elif a in (71, 324):                    # cannot intercept (retail CONT BT02/006#0); 324 = status 176
                        #                                         CannotMoveGuardianCircleFromRearguardCircle
                        uflags.setdefault(t, set()).add("cant_intercept")
                    elif a == 510:                          # mod engine status 514: originalDress to the drop instead
                        uflags.setdefault(t, set()).add(("dress_drop", e.get("amount", 0)))
                    elif a in UNIT_STATUS_ACTIONS:          # statuses 26 / 52 / 58 (see UNIT_STATUS_ACTIONS)
                        uflags.setdefault(t, set()).add(UNIT_STATUS_ACTIONS[a])
                    elif a == 359:
                        uflags.setdefault(t, set()).add("no_attack_rg")
                    elif a == 382:                          # this card is also a <<clan amount>>
                        uflags.setdefault(t, set()).add(f"clan{e.get('amount', 0)}")
                    elif a in (231, 343, 189, 389, 414, 260, 191, 399,   # card rules, applied in any zone by card_rule
                               206, 246, 318, 1973):        # ... by stride_grade / _only_name / only_clan (1973 g-gaps-5)
                        pass
                    elif a in (211, 68, 252):               # statuses 105 SelfVanguardAbilityCostRetreatNum / (68) /
                        # 127 SelfVanguardAbilityCostPutSoulNum: counts as `amount` cards for that cost (ip.cost_weight)
                        uflags.setdefault(t, set()).add(("cost_as", 4 if a == 252 else 7, e.get("amount", 0), a != 68,
                                                         e.get("replace", 0), e.get("replace_value", 0)))
                    elif a == 458:                          # mod engine status 504 (dzbt10_e4.c): gets its vanguard's
                        uflags.setdefault(t, set()).add("vg_triggers")   # trigger effects (power / critical)
                    elif a == 511:                          # mod engine status 515: read on demand (Game.soul_stuck)
                        pass
                    elif a == 134:                          # status 64 NotDecDriveAbility
                        uflags.setdefault(t, set()).add("drive_no_dec")
                    elif a in (121, 67):                    # statuses 61 CanAtkSameVerticalOpponentBC / 36
                        uflags.setdefault(t, set()).add("atk_col_back" if a == 121 else "atk_any_back")   # CanAttackOpponentBackCircle
                    elif a == 159:                          # status 79 CannotAttacked
                        uflags.setdefault(t, set()).add("cant_be_attacked")
                    elif a == 155:                          # status 75 CannotAttacked_R_GradeLE: by rear-guards of grade <= N
                        uflags.setdefault(t, set()).add(("no_atk_rg_le", e.get("amount", 0)))
                    elif a == 146:                          # status 0x45 as a CONT: no stand while it holds (G-TCB02 016)
                        uflags.setdefault(t, set()).add("no_stand")
                    elif a == 158:                          # status 78 AttackVanguardFromBCGradeGE
                        uflags.setdefault(t, set()).add(("back_atk_vg_ge", e.get("amount", 0)))
                    elif a == 330:                          # status 180 AttackFromCenterBackCircle (dispatcher 0x1402f60dc):
                        uflags.setdefault(t, set()).add("bc_atk_vg")   # from the BACK CENTRE, a vanguard (G-CB04/025 Ishme)
                    elif a == 275:                          # status 145 UnisonDress while the CONT holds
                        uflags.setdefault(t, set()).add("unison_dress")
                    elif a == 77:                           # status 44 CannotRide while the CONT holds
                        pflags[owner]["cannot_ride"] = (e.get("replace", 0), e.get("replace_value", 0))
                    elif a == 325:                          # status 177: counted as `amount` units (Mythiarq)
                        uflags.setdefault(t, set()).add(("count_as", e.get("amount", 0) or 1))
                    elif a == 376:                          # status 207 CannotMoveOtherCircle
                        uflags.setdefault(t, set()).add("unmovable")
                    elif a == 1974 and ip.g_test():          # gc1.c g-text-only 2026-12-07: status 625 kind `amount`: 4 = cannot
                        uflags.setdefault(t, set()).add(("no_move", e.get("amount", 0)))   # be locked, 5 = cannot be put into
                        #                                     the soul (Super 935; Game.lock / Game.move drop the card, any cause)
                    elif a == 1961 and ip.g_test():          # gc1.c gfix-engine-3: status 594, not put into your deck by your
                        uflags.setdefault(t, set()).add(("deck_immune", e.get("replace", 0), e.get("replace_value", 0)))
                        #                                     cards matching the pair (G-CB04/040; interp._deck_ok)
                    elif a == 119:                          # status 59 CannotNormalCall (effect dispatcher 0x1402f6049): the
                        uflags.setdefault(t, set()).add("no_normal_call")   # targets cannot be normal called (G-CB01/020 Leyte,
                        #                                     retail D-BT04/092; can_call)
                    elif a in (18, 88, 363):                # gives a hidden row while the CONT holds (363 = status 154
                        #                                     AppendStartupAbility: an ACT row)
                        row = self.ability_of(giver, e.get("amount", 0))
                        if a == 18 and row is not None and row.events:
                            continue                        # 18 = status 11 AppendContAbility (action_status_table
                            #                                 0x140802920): an AUTO row given so never triggers (88 = 47
                            #                                 AppendAutoAbility; replay 090037 #179 Cruising Dragon, bug 4)
                        uflags.setdefault(t, set()).add(("grant", giver, e.get("amount", 0)))
                    elif a == 417:                          # status 233 CanPlayOrderNotPayCost: read as a card rule by
                        pass                                # _order_cost (card_rule), nothing to keep here
                    elif a == 193:                          # status 95 TreatNormalUnit on an order in hand / GC
                        pass                                # ("called to GC" rows): read by Game.gc_order for the guard
                    elif a == 188 and isinstance(t, int) and t in self.inst:   # status 6 Drive in a CONT: the drive becomes
                        d = umods.setdefault(t, {})         # N (as the AUTO 188; G-LD03/002's granted 'Twin Drive' row)
                        d["drive"] = d.get("drive", 0) + e.get("amount", 0) - self.card(t).drive
                    else:
                        self.unknown("cont action", a)

    def _cont_count(self, a, e, owner, holder):
        """What a "for each" CONT counts (inferred from the cards that use each action)."""
        pl, op = self.p[owner], self.p[1 - owner]
        rgs = [u for c, u in pl.circles.items() if c != "VC" and u is not None and not self.inst[u].locked]
        clan = self.card(holder).clan if holder in self.inst else None
        if a == 47:                                        # per_x 0x1402f777d: this card's originalDress / amount
            return len(self.dress_of(holder)) // max(1, e.get("amount", 0) or 1) if holder in self.inst else 0
        if a == 225:                                       # per_x 0x1402f7ebc: your markers on RC / amount
            return sum(len(m) for m in pl.markers.values()) // max(1, e.get("amount", 0) or 1)
        if a == 82:                                        # per_x 0x1402f69b2 + 0x1402f7806: query zone 2 (your VC) with
            v = pl.circles.get("VC")                       # the effect's pair; sub_140116c50 of the last card = its Arms
            ok = v is not None and (not e.get("replace") or ip.filter_ok(self, v, e.get("replace", 0), e.get("replace_value", 0)))
            return (len(self.arms_of(v)) if ok else 0) // max(1, e.get("amount", 0) or 1)
        if a == 253:                                       # per_x 0x1402f7f4d: your opponent's open RCs in this unit's
            col = ip.COLUMN.get(self.pos_of(holder)) if holder in self.inst else None   # column (sub_140126e70)
            flip = {"L": "R", "R": "L", "C": "C"}
            n = sum(1 for c in RCS if col is not None and ip.COLUMN[c] == flip[col] and op.circles[c] is None)
            return n // max(1, e.get("amount", 0) or 1)
        if a == 117:                                       # per_x 0x1402f6d10: query zone 1 (your units), criterion 10 = 3
            n = sum(1 for u in pl.circles.values() if u is not None and self.inst[u].token)   # (token units)
            return n // max(1, e.get("amount", 0) or 1)
        if a == 309:                                       # per_x 0x1402f723d: query zones 3 (RC) + 7 (drop), criterion
            cards = rgs + pl.drop                          # 10 = 1 (a normal unit)
            return sum(1 for u in cards if self.card(u).type == cdb.T_UNIT) // max(1, e.get("amount", 0) or 1)
        if a in (404, 405):                                # per_x 0x1402f7630: zones 9 (soul) + 7 (drop), criterion 12 =
            names = {self.card(u).name for u in pl.soul + pl.drop   # 0x19 (order category), query +0x6ae = different names
                     if self.card(u).is_order and self.card(u).category == 0x19}
            return len(names) // max(1, e.get("amount", 0) or 1)
        if a == 126:                                       # per_x 0x1402f6d6c: query zone 0xC = your order zone
            return len(pl.order_zone) // max(1, e.get("amount", 0) or 1)
        if a == 387:                                       # per_x 0x1402f8b0c: history 88 StartUpAbilityEnergyBlast, flags
            n = ip.hist_count(self, owner, 88, 0xD, [("source", 2, 0xAB), ("source", 18, 3)])   # 0xd, source pairs
            return n // max(1, e.get("amount", 0) or 1)    # name part 0xab + grade >= 3
        if a == 283:                                       # per_x 0x1402f8127: the opponent's (sub_140126e60) open circles
            n = sum(1 for c in ("FL", "FR") if op.circles[c] is None)   # of positions 3 / 4 (front row RCs)
            return n // max(1, e.get("amount", 0) or 1)
        if a in (364, 384):                                # per_x 0x1402f74b8: query zone 3 (your RCs) + query_add_name
            nm = self.card(holder).name if holder in self.inst else None   # mode 1 (equal) with this card's name
            n = sum(1 for u in rgs if nm in self.names(u))
            return n // max(1, e.get("amount", 0) or 1)
        if a == 228:                                       # per_x 0x1402f7ed4: sub_140116da0(this card, 0) = the gauges
            return sum(1 for u in pl.gauge if self.inst[u].gauge_on == holder) // max(1, e.get("amount", 0) or 1)   # on it
        if a == 349:                                       # per_x 0x1402f73dd: query zone 21 = your AutoMOD gauges
            return len(self.gauges(owner, 3)) // max(1, e.get("amount", 0) or 1)
        if a == 317:                                       # per_x 0x1402f83cf: turn history 2 PlayOrder whose card passes
            n = ip.hist_count(self, owner, 2, 0, [("card", 6, 0x15)])   # filter 6 = 0x15 (order category: Codex)
            return n // max(1, e.get("amount", 0) or 1)
        if a in (293, 295):                                # per_x 0x1402f81a0 / 0x1402f81fe: your turn-history records 64
            return ip.hist_count(self, owner, 64 if a == 293 else 65, 0) // max(1, e.get("amount", 0) or 1)   # / 65
        if a == 269:                                       # your rear-guards of this card's clan
            return sum(1 for u in rgs if self.card(u).clan == clan)
        if a == 288:                                       # cards of this card's clan in your soul
            return sum(1 for u in pl.soul if self.card(u).clan == clan)
        if a == 56:                                        # your rear-guards matching (replace, replace_value)
            return sum(1 for u in rgs if ip.filter_ok(self, u, e.get("replace", 0), e.get("replace_value", 0)))
        if a == 315:                                       # your other units on VC / RC with this card's name
            name = self.card(holder).name if holder in self.inst else None   # (status Power in the exe's table;
            return sum(1 for c, u in pl.circles.items()                     # retail BT04/079 Snogal, BT04/080)
                       if u is not None and u != holder and not self.inst[u].locked and self.card(u).name == name)
        if a == 334:                                       # your open RCs
            return sum(1 for c in RCS if pl.circles[c] is None)
        if a == 80:                                        # your opponent's open RCs
            return sum(1 for c in RCS if op.circles[c] is None)
        if a in PER_X_EXE:                                 # per_x_amount 0x1402f6780 (see PER_X_EXE)
            zone, test = PER_X_EXE[a][:2]
            side = op if len(PER_X_EXE[a]) > 2 and PER_X_EXE[a][2] else pl
            if zone in ("rc", "units"):
                cards = [u for c, u in side.circles.items() if (c != "VC" or zone == "units") and u is not None
                         and not self.inst[u].locked]
                if zone == "units":                        # the exe's zone 1 query also matches the attached Legion
                    cards += side.legion                   # mate (query_zone_match case 1; the front trigger powers both)
            elif zone == "vc":
                cards = [side.circles["VC"]] if side.circles.get("VC") is not None else []
            elif zone == "oz_prison":
                cards = side.order_zone + side.prison
            else:
                cards = getattr(side, zone)
            if len(PER_X_EXE[a]) > 3 and PER_X_EXE[a][3]:
                cards = [u for u in cards if u != holder]
            n = sum(1 for u in cards if test(self, u) and ip.filters_ok(self, u, ip._target_pairs(
                {"target_filters": 1 if e.get("replace") else 0, "target_filter": e.get("replace", 0),
                 "target_filter_value": e.get("replace_value", 0)})))
            return n // max(1, e.get("amount", 0) or 1)    # amount = "for every N" (Impauldio's 2)
        return 0

    # ------------------------------------------------------------------ zone moves
    def _new(self, cid, owner):
        uid = self.next_uid
        self.next_uid += 1
        self.inst[uid] = Inst(uid, cid, owner)
        self.uid_cid[uid] = cid
        return uid

    def _remove_from_zones(self, uid):
        ins = self.inst[uid]
        pl = self.p[ins.owner]
        if ins.zone == "prison":                    # in the imprisoning player's Prison
            pl = self.p[1 - ins.owner]
        ins.last_rc = ins.pos if ins.zone == "circle" and ins.pos in RCS else None
        if ins.zone == "circle":
            if pl.circles.get(ins.pos) == uid:
                pl.circles[ins.pos] = None
        elif ins.zone is not None:
            z = getattr(pl, ins.zone)
            if uid in z:
                z.remove(uid)
        ins.zone, ins.pos = None, None

    def move(self, uid, zone, pos=None):
        """Move a card to a zone of its owner. zone: hand drop soul damage removed bind deck_bottom deck_top
        order_zone trigger gc looked order_area circle(pos). Tokens that leave the field are erased (15)."""
        ins = self.inst[uid]
        if zone == "soul" and ins.zone == "circle" and self.no_move(uid, 5):   # gc1.c 1974 / 625 kind 5 (FightActPutSoul)
            self.log(f"    {self.name(uid)} is not put into the soul (status 625)")
            return
        home_up = ins.cid in KALEB_XACCESS and ins.zone == "circle" and zone not in ("circle", "gzone") \
            and _gf.engine_piece(_gf.KALEB_XACCESS_MARK)   # X-Access: "when this unit leaves the field, return it to your G zone
        if home_up:                                        # face up" (the exe's card_valid_in_zone sends a G unit off a circle home)
            zone = "gzone"
        prev, prev_pos = ins.zone, ins.pos
        ins.prev_zone, ins.prev_pos = prev, prev_pos
        dress = self.dress_of(uid) if prev == "circle" and zone not in ("circle", "dress") else []
        to_drop = self._dress_to_drop(uid, zone) if dress else False
        att = self.attached_to(uid) if prev == "circle" and prev_pos == "VC" and self.p[ins.owner].attached else []
        self._move(uid, zone, pos)
        if home_up:
            ins.face_down = False
        for a in att:                                       # 13.12: its associated unit left VC -> to an RC
            self.detach(a)
        for d in dress:                                     # a unit leaving the field: its originalDress go with it to
            if d in self.inst and self.inst[d].zone == "dress":   # the same zone (AppendCard's originalDress loop,
                self.move(d, "drop" if to_drop else zone)   # 0x14032c8fd), or to the drop with status 514 (action 510)
        if uid not in self.inst or prev == zone:
            return
        owner = self.inst[uid].owner
        from_rc = prev == "circle" and prev_pos in RCS
        if zone == "order_zone":
            self.hist(owner, 43, uid)                       # PutOrderZone
            self.hist(owner, 25, uid)                       # PutSelfOrderZone (FightActPutOrderZone 0x1400ef5d3)
            self.hist(2, 44, uid)                           # EitherCardPutSelfOrderZone
            self._order_zone_events(uid, owner, prev)
        elif prev == "order_zone" and zone == "drop":
            self.hist(owner, 58, uid)                       # PutDropFromOrderZone
        if zone == "drop" and self.card(uid).is_order:
            self.hist(owner, 59, uid)                       # OrderCardPutDrop
        if zone == "drop" and prev in ("order_zone", "prison"):   # FightActPutDrop sub_140333bb0, from the order zone /
            self.fire(208, uid)                             # Prison / Scout (0x1401276e0): 208 this (your turn), 75
            self.fire(75, uid)                              # this, 313 your card
            self.fire(313, uid, player=owner)
        if zone == "drop" and prev == "damage" and ip.g_test():   # gc1.c (G test, G-BT07 Rescue): FightActPutDrop's per-card
            rf = self._res_frame                            # loop hook: noted for filter 914 when an ability whose row has
            if rf is not None and rf.ab is not None and rf.ab.keyword == 56:   # keyword 56 (Rescue) moved it, then 944
                self.__dict__.setdefault("rescued", set()).add((uid, self.turn))   # your card / 945 this card
            self.fire(944, uid, player=owner)
            self.fire(945, uid)
        if zone == "drop" and prev == "deck" and ip.g_test():   # gc1.c (G-BT08/089): this card from your deck to the drop
            self.fire(1950, uid)
        if zone == "damage" and ip.g_test():                  # gc1.c gfix E1 (G-BT09/046): this card put into the damage zone
            self.fire(1954, uid)
        if zone == "damage":                                  # gc1.c gfix round 2 condition 1088: cards into each player's damage
            t_, n_ = self.__dict__.get("dmg_turn", {}).get(owner, (None, 0))   # zone this turn (PutDamageZone mid hook)
            self.__dict__.setdefault("dmg_turn", {})[owner] = (self.turn, (n_ if t_ == self.turn else 0) + 1)
        if zone == "soul" and _gf.engine_piece(b"event 1958"):   # only in a DLL that has the piece (the installed 1.8.41-T
            #   has not: 20261203-085259 #87-#90 G-BT08/057 Kotonoha #1 never triggered in game; no engine/src file defines it)
            #                                                   # gc1.c gfix E4 (FightActPutSoul vf38 wrapper since 2026-11-22; built only with GC1_SOUL_EVENTS_ON): your card into your
            self.fire(1958, uid, player=owner)               # soul (any cause); 959 while a keyword-69 (Revelation) row resolves
            rf = self._res_frame
            if rf is not None and rf.ab is not None and rf.ab.keyword == 69:
                self.fire(1959, uid, player=owner)
        if prev == "soul" and zone == "drop" and self._hist_ctx is not None and self._hist_ctx[0] & 4:
            self.hist(owner, 34, uid)                       # SoulBlast (a cost)
        if self._res_frame is not None:                     # result types of the act that moves the card
            if zone == "hand":
                self.result(0, uid)                         # FightActAppendHand
            elif zone == "soul":
                self.result(0xE, uid)                       # FightActPutSoul
                self.result(0x1F, uid)                      # (0x140335eae, next to it)
            elif zone == "drop" and prev == "soul":
                self.result(0x25, uid)                      # soul_blast_act
            elif zone == "drop" and prev != "circle":
                self.result(4, uid)                         # FightActPutDrop
        if zone == "soul":
            self.hist(owner, 70, uid)                       # PutSoul
            self.hist(2, 71, uid)                           # EitherCardPutSoul
            if from_rc:
                self.hist(owner, 30, uid)                   # SelfCardPutSoulFromRearguard
            elif prev == "order_zone":
                self.hist(owner, 24, uid)                   # SelfCardPutSoulFromOrderZone
            if self.phase in ("end", "end2") and self.tp == owner:
                self.hist(owner, 85, uid)                   # EndPhaseSelfCardPutSoul
        elif from_rc and zone == "hand":
            self.hist(owner, 55, uid)                       # ReturnHandRearguard
        elif from_rc and zone == "deck_bottom":
            self.hist(owner, 18, uid)                       # SelfRearguardPutDeckBottom
            self.hist(2, 19, uid)                           # EitherRearguardPutDeckBottom
        if zone == "deck_bottom":
            self.hist(owner, 20, uid)                       # SelfCardPutDeckBottom
        if zone == "bind":
            self.hist(owner, 38, uid)                       # Bind
            self.result(0x14, uid)                          # FightActBind 0x1400e39d5
            if from_rc:
                self.hist(1 - owner, 93, uid)               # OpponentRearguardBind
        if from_rc and zone != "circle":
            self.hist(1 - owner, 97, uid)                   # OpponentRearguardLeaveRC
        if prev == "hand" and zone == "drop":
            self._discarded(uid, owner)
        if zone == "soul":
            self._put_soul_events(uid, owner, prev, from_rc)
        if from_rc and zone != "circle":
            self.fire(445, uid)                             # this unit leaves the RC (every leaving act)
        if prev == "soul" and zone == "drop" and self._cost_act():
            self.fire(385, uid, fsub=self._src())           # soul blasted for the cost of your vanguard's ability
            if self._src() is not None and self.inst[self._src()].owner == owner:
                self.fire(477, uid)                         # mod engine: ... for the cost of your card's ability
        if zone == "drop" and prev == "hand" and self.tp == owner:
            self.fire(207, uid)                             # FightActPutDrop 0x140333dc2: from hand (previous zone 9),
            #                                                 during your turn (dispatcher case 0x1402d5cad)
        if zone == "drop" and (prev == "hand" or from_rc) and self.tp == owner and PHASE_NO.get(self.phase) == 5:
            self.fire(241, uid)                             # 0x140334239: from RC (sub_14011a2a0) or hand, your battle phase
        if prev == "bind" and zone == "hand" and ip.g_test():   # gc1.c (test engine): 914 Afterimage, the store records of
            self.fire(914, uid, player=1 - owner)           # AppendHand / ReturnHand: a card into your opponent's hand from bind
        if prev == "gauge" and zone == "drop":
            self.fire(448, uid)                             # discard_act 0x140331688 / 698 (previous position 0x23): this
            self.fire(449, uid)                             # gauge is discarded (448 during your turn)
        if prev == "soul" and zone == "drop":
            self.fire(192, uid)                             # this card from the soul into the drop zone
            if ip.engine_at_least(92):                      # otherev.c (ours, 10.6.92): 907 re-fires 192 to the owner's
                self.fire(907, uid, player=owner)           # cards ("your <card> ... from your soul", Myth Guards)
                self.soul_drop_turn[owner] = self.turn      # gc1.c 1075 (10.6.158 test build): otherev.c notes the turn
            if self.tp == owner:                            # ... during your turn (dispatcher case 0x1402d5cad, then
                self.fire(193, uid)                         # "this unit"; retail D-BT08/012)
        elif prev == "circle" and prev_pos in RCS and zone == "hand":
            self.fire(288, uid)                             # this unit returned to hand from RC
            self.fire(124, uid, player=owner)               # your other rear-guard returned to hand (FightActReturnHand
            src = self.frames[-1].holder if self.frames else None   # 0x1400f43ae, any effect); 162 only when the
            if src is not None and self.pos_of(src) == "VC":         # effect's source is on VC (0x1400f43cb)
                self.fire(162, uid, player=owner)           # your other unit returned to hand from RC
            if self._src() is not None:
                self.fire(285, uid, player=owner, fsub=self._src())   # FightActReturnHand 0x1400f4415 (from an RC)
            self.fire(430, uid)                             # ... during your turn (FightActReturnHand 0x1400f3c75)
            self.fire(581, uid, player=owner, left=prev_pos)   # dzbt11_e5.c: 124 + this unit's column
        if zone == "damage":
            self.fire(391, uid, player=owner)               # a card is put into your damage zone
        if zone == "bind":
            self._bind_events(uid, owner, prev, from_rc)
            if ip.g_test():                                 # gc1.c event 1952: any fighter's card bound -> both players (G-BT07/101)
                self.fire(1952, uid, player=0)
                self.fire(1952, uid, player=1)
        if zone == "bind" and self.tp != owner and ip.engine_at_least(91):   # oppbind.c (ours, 10.6.91): during your
            self.fire(900, uid, player=1 - owner)           # turn, your opponent's card is put into the bind zone
        rf = self._res_frame
        if from_rc and zone == "deck_bottom" and rf is not None and rf.owner == 1 - owner and ip.engine_at_least(152):
            pl = self.p[1 - owner]                          # gbt01.c (ours, 10.6.152) event 911: your opponent's rear-guard
            hs = [u for u in pl.circles.values() if u is not None] + pl.hand + pl.drop + pl.soul + pl.gc   # to the deck
            self.fire(911, uid, holders=[h for h in hs if h != rf.holder])   # bottom by your OTHER card's effect
        if from_rc and zone == "deck_bottom" and rf is not None and rf.owner == owner and (ip.g_test() or ip.engine_at_least(199)):   # 913 installed from 10.6.199
            self.fire(913, uid, player=owner)               # gbt01.c (test build): your rear-guard to your deck by your card
        if prev == "circle" and prev_pos == "VC" and self.p[owner].legion and zone != "circle":
            self._legion_end(owner)

    def imprison(self, uid, i):
        """FightActImprison (vf38 0x1400ea770): player i puts the opponent's card into i's Prison, only while i has a
        Prison (order category 1) in the order zone (sub_140135b90 per target); result type 5."""
        ins = self.inst.get(uid)
        if ins is None or ins.owner == i or not any(self.card(x).category == 1 for x in self.p[i].order_zone):
            return False
        dress = self.dress_of(uid) if ins.zone == "circle" else []
        to_drop = ip.engine_at_least(189) and self._dress_to_drop(uid, "prison") if dress else False
        self._remove_from_zones(uid)
        self._cc = None
        for d in dress:                                     # AppendCard's originalDress loop: into the Prison with it, or
            if d in self.inst and self.inst[d].zone == "dress":   # (dzbt11_e4.c 10.6.189, their 146) status 514 bit 1 =
                if to_drop:                                 # its owner's drop
                    self.move(d, "drop")
                else:
                    self._remove_from_zones(d)
                    self.inst[d].reset()
                    self.p[i].prison.append(d)
                    self.inst[d].zone = "prison"
        if ins.token:
            del self.inst[uid]
            return True
        ins.reset()
        self.p[i].prison.append(uid)
        ins.zone = "prison"
        self.result(5, uid)
        self.log(f"    imprisons {self.name(uid)} in {self.pname(i)}'s Prison")
        return True

    def _bind_events(self, uid, owner, prev, from_rc):
        """FightActBind sub_1400e34e0, the bound card as the event card: by your vanguard's ability (source on VC) 407
        your other card, 431 from RC, 440 from the order zone; from RC 240 (by this card's effect: the holder is the
        source, case 0x1402d572e), 320 / 464 (this, your turn); 128 this card; 334 not by a card with the same name;
        from RC 382 (the opponent's rear-guard, their turn) / 450 (your other, your turn)."""
        src = self._src()
        if src is not None and self.pos_of(src) == "VC":
            self.fire(407, uid, player=owner, fsub=src)
            if from_rc:
                self.fire(431, uid, fsub=src)
            if prev == "order_zone":
                self.fire(440, uid, fsub=src)
        if from_rc:
            if src is not None:
                self.fire(240, uid, player=owner, fsub=src)
            self.fire(320, uid, fsub=src)
            self.fire(464, uid, fsub=src)
        self.fire(128, uid)
        if src is not None:                                 # 254: a card is bound by an effect of the player's card (gate
            self.fire(254, uid, player=self.inst[src].owner)   # 0x1402d6155: effect source owner; retail D-BT11/062,
            #                                                   G-BT02/025 Harbinger Dracokid; inferred fire site: every bind by an effect)
        self.fire(541, uid, player=owner)                   # dzbt11_e1.c: your card is bound (any source)
        if self.tp == owner and self.phase in ("main", "main_start"):
            self.fire(542, uid, player=owner)               # ... during your main phase
        if src is not None:
            self.fire(540, uid, fsub=src)                   # this card, by the ability of your vanguard
        if src is None or not (self.names(src) & self.names(uid)):
            self.fire(334, uid)                             # (cards_share_name with the source: no)
        if from_rc:
            self.fire(382, uid, player=1 - owner)
            self.fire(450, uid, player=owner)

    def soul_blast_events(self, f, paid):
        """soul_blast_act 0x14033cbc0 (the cost): event_core_walk with the NUMBER blasted as the event value -- 148, and
        with a vanguard source 206 / 462 (the trigger's grade field compares the count); per trigger unit 211 (case
        0x1402d572e: the holder is the source)."""
        if not paid:
            return
        n, src, owner = len(paid), f.holder, f.owner
        on_vc = src is not None and src in self.inst and self.pos_of(src) == "VC"
        self.p[owner].same_time.append((35, n, on_vc))      # history 35 SoulBlastSameTime (conditions 103 / 137 / 158)
        self.fire(148, None, player=owner, fsub=src, count=n)
        if on_vc:
            self.fire(206, None, player=owner, fsub=src, count=n)
            self.fire(462, None, player=owner, fsub=src, count=n)
        for u in paid:
            if u in self.inst and self.card(u).trigger_kind:
                self.fire(211, u, player=owner, fsub=src)

    def soul_batch(self, moved, rg):
        """FightActPutSoul 0x140335e77: after the act put its cards into the soul, event 204 once with the act's list (to
        the last card's owner; the trigger's grade field compares the list's size, sub_1402d7670 case 204). rg: one of
        them was a rear-guard."""
        moved = [u for u in moved if u in self.inst]
        if moved:
            self.fire(204, moved[-1], count=len(moved), rg=rg)

    def _put_soul_events(self, uid, owner, prev, from_rc):
        """FightActPutSoul sub_140335670, the card put into soul as the event card: by an effect (fire_event_source,
        the source = the running effect's card) 48 / 373 from RC (source on VC), 356, 191 / 403 (your turn), 138, 222,
        281 (your main phase), 427; from RC 331 (your battle phase), 201, 259 (your turn); 264 from RC or hand; 203 from
        RC or deck (your turn); from the deck 212, 368 (your turn)."""
        src = self._src()
        mine = self.tp == owner
        from_deck = prev in ("deck", "looked")
        if src is not None:
            if from_rc:
                self.fire(48, uid, fsub=src)
                self.fire(373, uid, fsub=src)
            self.fire(356, uid, fsub=src)
            if mine:
                self.fire(191, uid, fsub=src)
                self.fire(403, uid, fsub=src)
            self.fire(138, uid, fsub=src)
            self.fire(222, uid, player=owner, fsub=src)
            if mine and self.phase in ("main", "main_start"):
                self.fire(281, uid, player=owner, fsub=src)
            self.fire(427, uid, player=owner, fsub=src)
            if _gf.engine_piece(_gf.KALEB_SOUL_MARK):          # kaleb_clan.c: fire_src_hook logs 427's card (017 #1)
                self.kaleb_soul(owner).append((self.card(uid).clan, self.inst[uid].cid in KALEB_TD01))
        if from_rc:
            if mine and self.phase in ("battle", "battle_start"):
                self.fire(331, uid)
            self.fire(201, uid)
            if ip.g_test():                                 # otherev.c E16 (test build): 201 re-fired to the owner's cards
                self.fire(916, uid, player=owner)           # = "your rear-guard is put into your soul" (any cause)
            if mine:
                self.fire(259, uid)
        if prev in ("order_zone", "prison", "scout"):
            self.fire(216, uid)                             # FightActPutSoul 0x140335b9c: from the order zone / Prison / Scout
        if from_rc:
            self.fire(97, uid, player=owner, fsub=src)      # 0x14033666d: from an RC (sub_14011a2a0)
        if from_rc or prev == "hand":
            self.fire(264, uid)
        if prev == "hand" and src is not None and self.inst[src].owner == owner and self.pos_of(src) == "VC":
            self.fire(612, uid, player=owner, fsub=src)     # lbt02_e2.c: your card from hand into soul by the ability of
            if mine and self.phase in ("main", "main_start"):   # your vanguard; 613 = during your main phase
                self.fire(613, uid, player=owner, fsub=src)
        if (from_rc or from_deck) and mine:
            self.fire(203, uid)
        if from_deck:
            self.fire(212, uid)
            if mine:
                self.fire(368, uid)

    def _order_zone_events(self, uid, owner, prev):
        """FightActPutOrderZone's events (sub_1400ef020), for the card put into the order zone: 13 / 163 this card;
        20 an order of category 2 (World); 151 not from the drop zone; 380 / 170 / 275 your card (275: grade compare);
        143 a Set order played from the hand; 262 this card during your turn (case 0x1402d5cad); 461 your card outside
        the battle phase (phase != 5)."""
        c = self.card(uid)
        self.result(0xA, uid)                               # sub_1400ef020 result list: 0xA per card, 0xF from hand
        if prev == "hand":
            self.result(0xF, uid)
        self.fire(13, uid)
        if c.is_order and c.category == 2:
            self.fire(20, uid, player=owner)
        if prev != "drop":
            self.fire(151, uid, player=owner)
        self.fire(380, uid, player=owner)
        self.fire(163, uid)
        self.fire(170, uid, player=owner)
        self.fire(275, uid, player=owner)
        if uid == self._played_order and is_set_order(c):
            self.fire(143, uid, player=owner)
        if self.tp == owner:
            self.fire(262, uid)
        if self.phase not in ("battle_start", "battle"):
            self.fire(461, uid, player=owner)

    def pstatus(self, i, name):
        """A player status (PLAYER_STATUS_ACTIONS) from a CONT or an effect: (amount, filter, value) or None."""
        v = self.cont_player(i).get(name)
        if v is not None:
            return v
        for e in self.p[i].effects:
            if e[0] == name:
                return e[1]
        return None

    def lost_ability(self, i, cid, index):
        """Status 166 LostThisAbility (action 308; the ability's usable check 0x1400abf8f: sub_140119f30(card, 0xa6,
        this ability's row)): the ability that applied it cannot be used."""
        return any(x[0] == "lost_ability" and x[1] == (cid, index) for x in self.p[i].effects)

    def guard_min(self, i):
        """Status 22 GuardianCallLowerLimit on player i: calls from hand to GC must be at least N cards at once."""
        n = self.cont_player(i).get("guard_min", 0)
        for e in self.p[i].effects:
            if e[0] == "guard_min":
                n = max(n, e[1])
        return n

    def guard_diff(self, i):
        """Status 161 NotGuardianGCallEachDiffGradeLowerLimit on player i: calls from hand need N different grades."""
        n = self.cont_player(i).get("guard_diff", 0)
        for e in self.p[i].effects:
            if e[0] == "guard_diff":
                n = max(n, e[1])
        return n

    def _src(self):
        """The effect source of the act running now (the card whose ability pays a cost / resolves an effect)."""
        f = self._res_frame
        return f.holder if f is not None and f.holder in self.inst else None

    def _cost_act(self):
        return self._hist_ctx is not None and bool(self._hist_ctx[0] & 4)

    def operate(self, uid, src):
        """FightActOperation (0x1400ec0e0), per operated card: 182 your card / 183 this card; 312 with the effect source;
        a Product (order category 14): 274 with the SOURCE as the event card (your other card) and history 21
        OperateSelfProduct."""
        owner = self.inst[uid].owner
        self.fire(182, uid, player=owner)
        self.fire(183, uid)
        self.fire(312, uid, fsub=src)
        c = self.card(uid)
        if c.is_order and c.category == 14:
            if src is not None and src in self.inst:
                self.fire(274, src, player=owner)
            self.hist(owner, 21, uid)

    def _discarded(self, uid, owner):
        """discard_act 0x140331480 (FightActDiscard, a card whose previous position is the hand) fires, for that card:
        372 this card; 22 this card during your turn; 363 your OTHER card during your turn; 132 / 377 / 79 this card
        during your ride / main / battle phase (dispatcher cases 0x1402d5cad, 0x1402d5ceb, 0x1402d5e49, 0x1402d5ea7,
        0x1402d5f3f)."""
        self.hist(owner, 63, uid)                           # Discard
        src = self._src()
        if self._cost_act():
            self.fire(131, uid, fsub=src)                   # discarded for the cost of your vanguard's ability
            rf = self._res_frame                            # gc1.c G guardian package (g-engine-2 2026-11-27): event 1963
            if (src is not None and rf is not None and rf.ab is not None and 22 in rf.ab.circles
                    and _gf.engine_piece(_gf.GC1_GGUARD_MARK)
                    and not any(a.kind == 8 for a in self.card(src).abilities)):   # a G guardian's circle-22 call row paid
                self.fire(1963, uid, player=owner, fsub=src)  # with this hand card; source = the G guardian (filter 1 on it)
        if src is not None:                                 # discard_act: by an ability 280 (this, your turn) / 384
            self.fire(280, uid)                             # (by your vanguard's ability, your turn); 348 (by your
            if self.tp == owner:                            # card's ability, your turn)
                self.fire(384, uid, fsub=src)
            self.fire(348, uid, fsub=src)
        if src is None or self.inst[src].owner == owner:
            self.fire(353, uid)                             # by your own card (or the rule), your turn
        self.fire(362, uid, player=owner, fsub=src)         # your card, by a card's ability, your turn
        if src is not None and self.inst[src].owner != owner and self.tp != owner and self.phase == "ride":
            self.fire(475, uid, player=1 - owner)           # mod engine: your opponent discarded by your card's ability,
            #                                                 your ride phase
        self.fire(106, uid)                                 # (deck or hand) this card during your turn
        self.fire(386, uid)                                 # this card, not in the battle phase
        self.fire(372, uid)
        if self.tp == owner:
            self.fire(22, uid)
            self.fire(363, uid, player=owner)
            ph = {3: 132, 4: 377, 5: 79}.get(PHASE_NO.get(self.phase))   # by the exe's phase number (game+0x33e0):
            #   the stride step is phase 3 too (20261203-082827 #9-#11: the ride deck cost discard of Sickle Blade of
            #   Inquest triggered its "discarded from hand during your ride phase" AUTO in game; vgsim rides in its
            #   "stride_step" and fired nothing)
            if ph is not None:
                self.fire(ph, uid)

    def _legion_end(self, i):
        pl = self.p[i]
        for m in pl.legion:
            pl.soul.append(m)
            self.inst[m].zone = "soul"
        pl.legion = []

    def _move(self, uid, zone, pos=None):
        ins = self.inst[uid]
        if ins.cid in FLIP_BACK and zone not in ("circle", "gc"):   # vgr_flip.c revert (zone_insert): the front face again
            ins.cid = FLIP_BACK[ins.cid]
        was_field = ins.zone in ("circle", "gc")
        self._remove_from_zones(uid)
        self._cc = None
        pl = self.p[ins.owner]
        if ins.token and zone not in ("circle", "order_zone") and not (zone == "hand" and self.card(uid).type == 7):
            # (a TICKET from the pool, type 7 = DZ-BT07/T04 Persona Shield, stays in the hand: 164137 #53-#54 hand +1)
            del self.inst[uid]                     # a token outside the field is erased (the order zone keeps the
            return                                 # tokens FightActPutOrderZone puts there: action 84 from the token
            #                                        pool, 171055 #18 the game used that token's ACT)
        if not (was_field and zone == "circle"):
            ins.reset()
        if zone == "circle":
            pl.circles[pos] = uid
            ins.zone, ins.pos = "circle", pos
            return
        if zone == "deck_bottom":
            pl.deck.insert(0, uid)
            zone = "deck"
        elif zone == "deck_top":
            pl.deck.append(uid)
            zone = "deck"
        else:
            getattr(pl, zone).append(uid)
        ins.zone = zone
        if zone == "gc":
            ins.rested = True                      # onto GC = rest (4.9.2.5)

    def draw(self, i, n=1):
        pl = self.p[i]
        drawn = 0
        for _ in range(n):
            if not pl.deck:
                break
            uid = pl.deck.pop()
            pl.hand.append(uid)
            self.inst[uid].zone = "hand"
            drawn += 1
            if self.phase not in ("setup", "mulligan"):
                self.fire(317, uid, player=i)               # when you draw a card
        self._cc = None
        return drawn

    def shuffle(self, i):
        self.rng.shuffle(self.p[i].deck)
        ctx = self._hist_ctx                         # pr04.c history 370 (ours 2026-11-24): an ability resolving, its card's owner
        if ctx and ctx[1] is not None and ctx[1][0] == i:   # = the deck's player -> "your deck shuffled by your card's effect"
            from .game_features import has as _gf
            if _gf("p4_shuffle_hist"):
                self.hist(i, 1370, flags=3)
        if len(self.p[i].deck) > 1:                  # the exe's shuffles 0x140136ff0 / 0x1401370d0 run card reset 0x1401178c0
            for u in self.p[i].deck:                 # on every deck card (count > 1): version +1, so a chosen deck card's
                if u in self.inst:                   # record is purged at the next select (gfix-engine-5, 2026-11-22)
                    self.inst[u].version += 1

    def return_looked(self, i):
        pl = self.p[i]
        while pl.looked:
            uid = pl.looked.pop()
            pl.deck.append(uid)
            self.inst[uid].zone = "deck"

    def counter_blast(self, i, n):
        """Turn n face-up damage cards face down (7.24); all or nothing."""
        up = [u for u in self.p[i].damage if not self.inst[u].face_down]
        if len(up) < n:
            return False
        for u in up[:n]:
            self.inst[u].face_down = True
        return True

    def soul_blast(self, i, n):
        pl = self.p[i]
        if len(pl.soul) < n:
            return False
        for u in pl.soul[:n]:
            self.move(u, "drop")
        return True

    def counter_charge(self, i, n):
        down = [u for u in self.p[i].damage if self.inst[u].face_down]
        for u in down[:n]:
            self.inst[u].face_down = False
            self.result(0x2E, u)                            # FightActCounterCharge
            self.hist(i, 37, u)                             # CounterCharge
        return min(n, len(down))

    def soul_charge(self, i, n):
        pl = self.p[i]
        k = 0
        while k < n and pl.deck:
            uid = pl.deck.pop()
            pl.soul.append(uid)
            self.inst[uid].zone = "soul"
            self.inst[uid].reset()
            self.hist(i, 3, uid)                            # SoulCharge
            self.result(0x23, uid)                          # FightActSoulCharge
            self.hist(i, 70, uid)                           # PutSoul
            self.fire(53, uid, player=i)                    # FightActSoulCharge 0x14033da76 / da87: per charged card,
            self.fire(56, uid, player=i)                    # 53 your card, 56 + the source is your card
            k += 1
        return k

    def make_token(self, cid, owner):
        uid = self._new(cid, owner)
        self.inst[uid].token = True
        return uid

    def effect_attack(self, uid, tpos="VC"):
        """An attack request from an effect (mod engine action 500 = the game's 291 with the target query cut to VC):
        the turn player's standing unit attacks, no boost, as a real battle; the game then goes back to the phase it
        was in. Returns False when the unit cannot attack now."""
        i = self.tp
        apos = self.pos_of(uid)
        if self.battle is not None or apos is None or self.inst[uid].owner != i or self.inst[uid].rested \
                or self.p[1 - i].circles.get(tpos) is None:
            return False
        back = self.phase
        self._do_attack(i, ("attack", apos, tpos, False), None)
        self._battle_return = back
        return True

    def dominated_attack(self, atk, by):
        """FightActDominate + the attack request 291 (rules 7.39): player `by` uses the opponent's unit `atk`, which
        attacks its own side's other unit. shortcut: resolved at once with no guard step; of the attack events only 302
        fires (to `by`), and its triggers resolve after this battle (a battle-long power boost never changes the hit); `by`
        takes the vanguard when the attack would hit it, else the strongest rear-guard it hits, else the vanguard.
        History 64 / 65 SelfDominateUnitAttackNum / HitNum (per-X actions 293 / 295)."""
        side = self.inst[atk].owner
        pl = self.p[side]
        others = [u for u in pl.circles.values() if u is not None and u != atk and not self.inst[u].locked]
        if not others or self.inst[atk].rested:
            return None
        pw = self.power(atk, battle_bonus=False)
        v = pl.circles["VC"]
        hits = sorted((u for u in others if u != v and pw >= self.power(u, battle_bonus=False)),
                      key=lambda u: -self.power(u, battle_bonus=False))
        target = v if v is not None and pw >= self.power(v, battle_bonus=False) else (hits[0] if hits else v)
        if target is None:
            return None
        self.inst[atk].rested = True
        self.hist(by, 64, atk, 0)
        self.fire(302, atk, player=by)                      # a unit dominated by you attacks (D-SS09/002#1; shortcut: its
        hit = pw >= self.power(target, battle_bonus=False)   # triggers resolve after this at-once battle)
        self.log(f"  dominated {self.name(atk)} attacks {self.name(target)}: {pw} vs "
                 f"{self.power(target, battle_bonus=False)} ({'hit' if hit else 'no hit'})")
        if hit:
            self.fire(308, atk, player=by)                  # damage step 0x1400d17a4: a unit dominated by you hits
            self.hist(by, 65, atk, 0)
            if target == v:
                pl.vanguard_damage += max(1, self.crit(atk))
                self.effect_damage(side)
            else:
                self.retire(target)
        return target

    def remove_bombs(self, side, circles):
        """markers.c actions 443 / 444: the Bomb markers leave these circles of `side`; event 471 once per removal, to
        the player who put them (the other side), with no event card."""
        hit = [c for c in circles if ip.BOMB_ID in self.p[side].markers.get(c, ())]
        for c in hit:
            self.p[side].markers[c].remove(ip.BOMB_ID)
        if hit:
            self._cc = None
            self.log(f"    Bomb marker removed from {self.pname(side)}'s {', '.join(hit)}")
            self.fire(471, None, player=1 - side)
        return len(hit)

    def arms_of(self, uid):
        """The arms orders a unit is armed with (17.7.6): the ones on its vanguard circle."""
        if uid is None or uid not in self.inst:
            return []
        i = self.inst[uid].owner
        return list(self.p[i].arms) if self.vg(i) == uid else []

    def arm(self, uid, i):
        """FightActAbilityEquipment (action 115; rules 17.7.3 - 17.7.5): the arms order goes on player i's vanguard
        circle. An Arms with the same Deity Arms keyword (header keyword 3 right / 4 left) goes to the drop. Events 99
        (0x1400c2319, this card), 18 (0x1400c2335, the armed unit), 383 (0x1400c234d). shortcut: the vanguard's name
        is not compared with the Arms ability's (17.7.4.1)."""
        v = self.vg(i)
        if v is None or uid not in self.inst:
            return False
        pl = self.p[i]
        kw = {a.keyword for a in self.card(uid).abilities if a.keyword in (3, 4)}
        for o in list(pl.arms):
            if o != uid and kw & {a.keyword for a in self.card(o).abilities}:
                self.move(o, "drop")
        self._remove_from_zones(uid)
        self.inst[uid].reset()
        self.inst[uid].zone = "arms"
        pl.arms.append(uid)
        self._cc = None
        self.log(f"    {self.name(v)} arms {self.name(uid)}")
        self.fire(99, uid)
        self.fire(18, v)
        self.fire(383, uid, player=i)
        return True

    def put_gauge(self, uid, kind, on=None):
        """FightActPutGauge (ctor 0x1400ecd60: player, the unit that owns the gauge or none, cards, kind, flags): the
        card goes to its owner's gauge zone face up. kind = live card +0x58, read by the query zones 24 / 21 / 23:
        1 plant gauge, 2 (action 314), 3 AutoMOD gauge, 4 regress gauge. A token is kept (it is not erased)."""
        ins = self.inst[uid]
        pl = self.p[ins.owner]
        from_rc = self.pos_of(uid) in RCS
        self._remove_from_zones(uid)
        ins.reset()
        ins.zone, ins.pos = "gauge", None
        ins.gauge_kind, ins.gauge_on = kind, on
        pl.gauge.append(uid)
        self._cc = None
        self.result(0x2F, uid)                              # (condition 302 reads type 0x2f after action 366; the writer is
        if kind == 3:                                       # not disassembled)
            self.hist(ins.owner, 89, uid)                   # SelfCardPutAutoMODGauge
        self.log(f"    {self.name(uid)} becomes a gauge (kind {kind})")
        if kind == 4:
            self.fire(392, uid)                             # FightActPutGauge 0x1400ed086: put as a regress gauge
        if kind == 1:
            self.fire(447, uid, player=ins.owner)           # 0x1400ed366: put as a plant gauge
        if from_rc:
            self.fire(445, uid)

    def soul_stuck(self, uid):
        """Mod engine status 515 (action 511, dzbt11_e4.c): a soul card whose own CONT with action 511 holds cannot
        leave the soul by a card's ability: it matches no card query except while counting."""
        ins = self.inst[uid]
        if ins.zone != "soul":
            return False
        for ab in self.card(uid).abilities:
            if ab.kind == 1:
                for st in ab.st[:1]:
                    if any(e.get("action") == 511 for e in st["effects"]) and ip.conditions_ok(
                            self, ip.Frame(ab, ins.owner, uid, ins.cid, "cont"), st["conditions"]):
                        return True
        return False

    def _gauge_rule(self):
        """The exe's check-timing rule sub_1400d5df0 (oracle `gaugerule`, 2026-11-14): a gauge card whose unit (link list
        +0x3C / +0x48) left the field (zones 1-7) and the order zone, or that has no unit at all, goes to the drop. Kind 2
        (action 314) is linked to the ability's own card, so a gauge put by a card outside the field / order zone (a played
        order once it is in the drop) is gone at the next check timing.
        shortcut: ownerless gauges of other kinds are kept although the exe drops them too (222's ctor passes no owner
        until 223 links it; vgsim leaves `gauge_on` None for 222 / 348 / 366): model those owners before trusting it."""
        for i, pl in enumerate(self.p):
            for u in list(pl.gauge):
                ins = self.inst[u]
                h = ins.gauge_on
                if h is None:
                    if ins.gauge_kind not in (2, 6):        # (the exe drops every kind; see shortcut)
                        continue
                elif h in self.inst and self.inst[h].zone in ("circle", "gc", "order_zone"):
                    continue
                self.log(f"  rule: {self.pname(i)}'s gauge {self.name(u)} has no unit -> drop")
                self.move(u, "drop")

    def _order_zone_rule(self):
        """rule_illegal_order 0x1400d7290 (rule check state 7, CR 13.11): a card in the order AREA (place 0x17: its list is
        sub_140133b60(fighter, 0x17), orders while they resolve) whose live kind (card +0, card_unit_kind_is 0x140117ee0) is
        not 2 = order goes to the drop. The order ZONE (0x11) is not checked: units live there (retail Meteorites, D-PR/633).
        shortcut: status 0x5f ("treat as a unit") on an order is not read."""
        for i, pl in enumerate(self.p):
            for u in list(pl.order_area):
                if self.card(u).is_order:
                    continue
                self.log(f"  rule: {self.pname(i)}'s {self.name(u)} is not an order -> drop (13.11)")
                self.move(u, "drop")

    def gc_order(self, c):
        """an order that may guard: mod 1.0.2+ rows give it status 95 TreatNormalUnit in hand / on GC during the
        opponent's battle phase (CONT action 193 on this card, circles 3 + 6, condition 245; the exe's guard test
        sub_1401329f0 then sees a unit)"""
        return any(a.kind == 1 and 6 in a.circles and any(e[0] == 193 and e[1] == 0x230000 for st in a.steps for e in st["effects"])
                   for a in c.abilities)

    def put_crest(self, uid):
        """FightActGetCrest (0x1402fbe20) on a card target: the card itself into its owner's crest zone (as the Energy
        Generator's own AUTO does)"""
        ins = self.inst[uid]
        if ins.zone == "crests":
            return
        self.move(uid, "crests")
        self._cc = None
        self.result(0x35, uid)
        self.log(f"    {self.pname(ins.owner)} puts {self.name(uid)} into the crest zone")

    def gauges(self, i, kind):
        return [u for u in self.p[i].gauge if getattr(self.inst[u], "gauge_kind", 0) == kind]

    def get_crest(self, i, cid):
        """FightActGetCrest (action 200): the crest card `cid` into player i's crest zone (zone high 0x48)."""
        pl = self.p[i]
        if cid not in self.db or any(self.inst[u].cid == cid for u in pl.crests):
            return None                                  # shortcut: one copy per crest card; a second "get" is not read
        uid = self.make_token(cid, i)
        self.inst[uid].zone = "crests"
        pl.crests.append(uid)
        self._cc = None
        self.result(0x35, uid)                              # FightActGetCrest 0x1400e9d6d
        self.log(f"    {self.pname(i)} gets the crest {self.name(uid)}")
        return uid

    def energy_charge(self, i, n):
        """Energy Charge n (7.48): up to the crest's limit of ten; a vintage player has no energy at all."""
        pl = self.p[i]
        if pl.deck_info.reg != cdb.STANDARD or n <= 0:      # (the Energy Generator comes with a Standard record's ride
            return 0                                        # deck: an Extreme deck has none)
        before = pl.energy
        pl.energy = min(ENERGY_CAP, pl.energy + n)
        self.result(0x36)                                   # FightActEnergyCharge
        self.hist(i, 90)                                    # EnergyCharge
        self.log(f"  {self.pname(i)} Energy Charge {n}: energy {pl.energy}" + (" (at the limit)" if pl.energy == ENERGY_CAP else ""))
        return pl.energy - before

    def retire(self, uid, by=None, placing=False):
        """Field -> drop (7.18). Fires "retired from RC" (144) first so the leaving unit's abilities still see it;
        `by` = the player whose card's effect did it (event 328); placing = another unit takes its circle (call over)."""
        ins = self.inst[uid]
        if by is not None and self.flag(uid, "cannot_retire"):   # status CannotRetreat (action 298): by card effects
            self.log(f"    {self.name(uid)} cannot be retired by card effects")
            return
        if (by is not None and by == ins.owner and self.pos_of(uid) in RCS and ip.g_test()
                and self.flag(uid, "no_self_retire")):        # gc1.c action 917 (test build): G-BT02/051 Schub
            self.log(f"    {self.name(uid)} cannot be retired by its owner's effects")
            return
        if by is not None and by != ins.owner and self.flag(uid, "no_opp_retire"):   # status 58 CannotOpponentRetreat
            self.log(f"    {self.name(uid)} cannot be retired by the opponent's effects")
            return
        owner, was_rc, was_gc = ins.owner, self.pos_of(uid) in RCS, ins.zone == "gc"
        if (was_rc or was_gc) and self.grade(uid) % 2 == 0 and self.pstatus(owner, "retire_even_to_soul") is not None:
            self.log(f"    {self.name(uid)} is put into soul instead of being retired")   # status 73 (action 153): an even
            self.move(uid, "soul")                          # grade unit retired from RC / GC goes to the soul instead
            return                                          # shortcut: "you may" is always taken
        hollow = self.has_status(uid, "hollow")
        pos0 = self.pos_of(uid)
        field_grants = self._cont_granted(uid) if was_gc else ()   # rows a CONT gave it on GC (the game checks a card
        if was_gc:                                                 # + rows it gave ITSELF on GC (88): retail DZ-BT06/048 #0
            gf_ = self.__dict__.get("grant_from", {})              # gives itself #1 "when retired from GC" (event 47), 7 retail
            field_grants = list(field_grants) + [(c_, i_) for c_, i_, _u in ins.granted   # cards; grant_alive had dropped it
                                                 if gf_.get((uid, c_, i_), (None,))[0] == uid]   # (the giver left the GC).
            #   INFERRED from the retail shape; a row ANOTHER guardian gave it keeps the grant_alive rule (Kundalini)
        rc_grants = [(c_, i_) for c_, i_, _u in ins.granted] if was_rc else []   # rows given to it on RC until end of turn:
        if was_rc:                                                 # that just left the field as it was there)
            self.fire(144, uid)
            self.hist(owner, 6, uid)                        # SelfRearguardRetreat
            self.hist(1 - owner, 7, uid)                    # OpponentRearguardRetreat
            self.hist(2, 8, uid)                            # EitherRearguardRetreat
        self.move(uid, "drop")
        if uid not in self.inst:
            return
        if was_rc and self.tp == owner and self.phase in ("battle", "battle_start"):
            self.fire(397, uid)                             # FightActRetreat: this unit retired during your battle phase
        if was_rc:                                          # FightActRetreat sub_1403389e0, the rest of its RC list
            src = self._src()                               # (gates: data/exe_event_gates.json)
            self.fire(71, uid, player=1 - owner, left=pos0)   # your opponent's rear-guard retired during your turn
            self.fire(226, uid, player=1 - owner, left=pos0)  # 0x140338c5b (g-gaps-9): ... in this unit's column, your turn
            for pl_ in (owner, 1 - owner):                  # 0x140338c60 / c70: 319 to both players
                self.fire(319, uid, player=pl_, left=pos0)
            if self._batch_closed:                          # retirebatch.c: a batch = every 415 between two ability
                self.retire_batch, self._batch_closed = [], False   # resolution starts
            self.retire_batch.append(uid)
            for ev in (88, 89, 108, 329, 415):              # 88 yours / 89 this (opp's turn) / 108 other (opp's turn) /
                self.fire(ev, uid, player=owner)            # 329 this (your turn) / 415 yours
            if src is not None:                             # by an effect
                self.fire(199, uid, fsub=src)               # this unit, by your card's effect (filter on the source)
                self.fire(188, uid, player=owner)
                self.fire(396, uid, player=owner)
                for pl_ in (owner, 1 - owner):              # FightActRetreat 0x140338e94 / ea7: any player's unit is
                    self.fire(435, uid, player=pl_, fsub=src)   # retired by your vanguard's ability (both players)
                self.fire(174, uid, player=1 - owner, left=pos0)   # 0x140338e0d: an opponent's rear-guard in this unit's column
                self.fire(437, uid, player=1 - owner)       # 0x140338eac: your opponent's rear-guard, by your card, your turn
                if self.tp == owner:
                    self.fire(96, uid, fsub=src)            # this unit, by your vanguard's ability, during your turn
                if self._cost_act():
                    self.fire(34, uid, fsub=src)            # this unit, for the cost of your card's ability
                    if ip.g_test():                         # otherev.c (test build): 34 re-fired to the owner's cards
                        self.fire(917, uid, player=owner)   # = "your OTHER rear-guard ... for the cost" (G-BT06/058)
            self.fire(332, uid, player=1 - owner)           # your opponent's rear-guard is retired
            self.fire(126, uid, player=1 - owner)           # ... during the battle this unit attacked (0x140338f48)
            if hollow:
                self.fire(412, uid, field_grants=rc_grants)   # this hollowed unit is retired (card_is_hollow, 0x140338cfb;
                #   fired before 144 in the exe, so a row GIVEN on RC hears it: G-BT06/019 #3, 2026-11-19)
            if src is not None:                             # 0x140338dd2 / dc2 / df5 / e3b
                self.fire(177, uid)
                if ip.g_test():                             # gc1.c event 1953: 177 re-fired to the other player (G-BT07/068 #1)
                    self.fire(1953, uid, player=1 - owner)
                self.fire(355, uid, fsub=src)
                self.fire(323, uid, fsub=src, player=owner)
                self.fire(367, uid, fsub=src)
                if pos0 in FRONT:
                    self.fire(580, uid, fsub=src)           # dzbt11_e5.c: 301 from a front-row RC
        if was_rc and self._src() is not None:             # FightActRetreat (0x1403389e0): 202 / 301 by the source,
            self.fire(202, uid, fsub=self._src())           # 122 when it is a cost
            self.fire(301, uid, fsub=self._src())
            if self._cost_act():
                self.fire(122, uid, fsub=self._src())
        if was_rc:
            if self.phase in ("main", "main_start") and self.tp != owner:
                self.fire(27, uid, player=1 - owner, left=pos0)   # during your main phase, an opponent's RG to drop
            if by is not None and by != owner:
                self.fire(328, uid, player=by)              # ... by an effect of one of your cards
            if self.tp == owner:
                self.fire(298, uid, player=owner)           # during your turn, your other RG to drop
            if self.tp == owner and self.phase in ("battle", "battle_start"):
                self.fire(416, uid)                         # 0x140333e22: your battle phase (game phase 5)
            if self.tp != owner:
                self.fire(394, uid)                         # 0x140333e3c: during your opponent's turn
            if self.phase in ("end", "end2") and self.tp == owner:
                self.fire(389, uid, player=owner)           # 0x140333df4: your end phase, to your other cards
                self.fire(390, uid, field_grants=rc_grants)   # during your end phase, this unit from RC to drop (also a
                #   row it was GIVEN: retail BT07/052 Tick Tock Flamingo, BT13/019 Leo-pald "Яeverse", never ran, 2026-11-10)
        if was_gc:
            self.fire(47, uid, player=owner, field_grants=field_grants)
            self.fire(333, uid, player=1 - owner)           # your opponent's unit is retired from GC
            self.fire(127, uid, player=1 - owner)           # ... during the battle this unit attacked (0x140339034)
            if self._src() is not None:
                self.fire(482, uid, fsub=self._src())       # dzbt10_e1.c: retired from GC by an ability (case 301)

    def kaleb_keeper(self, i):
        """kaleb_points.c: how many GS-TD02/004 player i has in the order zone (put there when rode upon by a grade 1)"""
        return sum(1 for u in self.p[i].order_zone if u in self.inst and self.inst[u].cid == KALEB_KEEPER)

    def kaleb_points_cap(self, i):
        """up to five Point Counters on each keeper (Kaleb 2026-12-12); engines before KALEB_KEEPERS_MARK: five in all"""
        k = self.kaleb_keeper(i)
        return KALEB_POINTS_MAX * (k if _gf.engine_piece(_gf.KALEB_KEEPERS_MARK) else min(k, 1))

    def kaleb_soul(self, i):
        """kaleb_clan.c soul log: (printed clan, Tetsugai) of each card put into player i's soul by an effect since action 2793"""
        return self.__dict__.setdefault("ksoul", [[], []])[i]

    def kaleb_tetsugai_clans(self, i):
        """kaleb_clan.c number 2794: the different printed clans among player i's <<Tetsugai>> units (VC + RC)"""
        return len({self.card(u).clan for u in self.units(i) if self.inst[u].cid in KALEB_TD01})

    def kaleb_unit_clans(self, i):
        """kaleb_clan.c condition 2794: the different clans among player i's units (VC + RC), key = printed clan + Tetsugai"""
        return len({(self.card(u).clan, self.inst[u].cid in KALEB_TD01) for u in self.units(i)})

    def kaleb_gorder_released(self, i):
        """kaleb_clan.c condition 2795: both vanguards grade 3+ and player i played no G Order this turn (action 2795)"""
        vgs = [self.vg(p) for p in (0, 1)]
        return all(v is not None and self.grade(v) >= 3 for v in vgs) and \
            self.__dict__.setdefault("kgorder", [None, None])[i] != self.turn

    def kaleb_gorder_mark(self, i):
        self.__dict__.setdefault("kgorder", [None, None])[i] = self.turn
        self._cc = None                                      # the CONT that gives TD01/020's ACT reads condition 2795
        self.log(f"  {self.pname(i)} played a G Order this turn")

    def kaleb_points(self, i):
        return self.__dict__.setdefault("kpoints", [0, 0])[i]

    def kaleb_add_points(self, i, n):
        """+n Point Counters (n < 0 removes), kept between 0 and 5 x keepers; none without a point keeper. Returns the change."""
        pts = self.__dict__.setdefault("kpoints", [0, 0])
        if n > 0 and not self.kaleb_keeper(i):
            return 0
        before = pts[i]
        pts[i] = max(0, pts[i] + n)
        if n > 0:
            pts[i] = min(pts[i], max(before, self.kaleb_points_cap(i)))   # kp_add: an add never lowers the count
        if pts[i] != before:
            self._cc = None                                  # CONTs per Point Counter (action 2792) read the new count
            self.log(f"  {self.pname(i)} Point Counters {before} -> {pts[i]}")
        return pts[i] - before

    def extra_clans(self, uid):
        """Clans a card also has by a CONT ("This card is also a <<X>>", action 382)."""
        if self._in_cont:                                   # other CONTs (Lord) read the first pass's statuses
            flags = self._cont_pre.get(uid, ())
        elif self.only_clan(uid) is not None:
            return ()
        else:
            flags = self.cont_flags(uid)
        out = tuple(int(x[4:]) for x in flags if isinstance(x, str) and x.startswith("clan"))
        if not out and self.inst[uid].cid in KALEB_TD01 and _gf.engine_piece(_gf.KALEB_CLAN_MARK):
            out = (KALEB_TETSUGAI,)                         # kaleb_clan.c: card_clan_list's 2nd entry, in every zone
        return out

    def only_clan(self, uid):
        """Status 174 TreatOnlySpecifyClan (action 318, target 0x23 this card): "this card is only from <<amount>>"
        while the CONT's conditions hold, in any zone (on demand, like a card rule)."""
        cid = self.inst[uid].cid
        rows = self._only_clan_cache.get(cid)
        if rows is None:
            rows = [(ab, st, e.get("amount", 0)) for ab in (self.db[cid].abilities if cid in self.db else ())
                    if ab.kind == 1 for st in ab.st[:4] for e in st["effects"]
                    if e.get("action") == 318 and (e.get("target", 0) >> 16) == 0x23]
            self._only_clan_cache[cid] = rows
        for ab, st, clan in rows:
            if not self._zone_ok(ab, uid) or self._in_only_clan:
                continue
            self._in_only_clan = True
            try:
                if ip.conditions_ok(self, ip.Frame(ab, self.inst[uid].owner, uid, cid, "cont"), st["conditions"]):
                    return clan
            finally:
                self._in_only_clan = False
        return None

    def clan_of(self, uid):
        oc = self.only_clan(uid)
        return oc if oc is not None else self.card(uid).clan

    def stand(self, uid, by=None):
        ins = self.inst[uid]
        if ins.zone == "legion" and self.vg(ins.owner) is not None:   # CR 6.4.4 stand together (engine card_stand
            uid = self.vg(ins.owner)                                   # replacement, v10.6.9): the leader stands
            ins = self.inst[uid]
        if not ins.rested:
            return
        ins.rested = False
        ins.stood_turn = self.turn
        owner = ins.owner
        self._cc = None
        if ins.pos in RCS:
            self.hist(owner, 12, uid)                       # SelfRearguardStand
        self.hist(owner, 13, uid)                           # SelfUnitStand
        self.hist(owner, 47, uid)                           # Stand
        self.result(0x13, uid)                              # stand act (0x14033db90)
        if self.phase in ("battle", "battle_start") and self.tp == owner:
            self.fire(342, uid)                             # during your battle phase, this unit becomes {STAND}
            self.fire(369, uid, player=owner)               # ... your unit becomes {STAND}
        self.fire(401, uid, player=owner)                   # a unit in this unit's column becomes {STAND}
        if self._src() is not None:
            self.hist(owner, 48, uid)                       # StandTarget, kept with its source for zone high 0x6F
            self.p[owner].stand_targets.append((self._src(), uid))
        if by is not None:
            self.fire(60, uid, player=owner)                # stands by a card's ability
        on_rc = ins.pos in RCS
        if self._src() is not None:                         # FightActStand by an ability (act flag bit 7): 69 / 245
            src = self._src()                               # (source on VC), 76 (by your card's ability), 33 your other
            self.fire(69, uid, fsub=src)                    # card, 95 in this unit's column, 125 this unit, 181 / 235
            self.fire(245, uid, fsub=src)                   # by your card's effect; a rear-guard: 293 (column)
            self.fire(76, uid, fsub=src)
            self.fire(33, uid, player=owner)
            self.fire(95, uid, player=owner)
            self.fire(125, uid)
            self.fire(181, uid, player=owner, fsub=src)
            self.fire(235, uid, player=owner, fsub=src)
            self.fire(441, uid, player=owner, fsub=src)     # 0x14033dd87: a unit in this unit's column (case 0x1402d5418)
            self.fire(325, uid, player=owner, fsub=src)     # 0x14033dd28: your other unit in this unit's column
            for pl_ in (owner, 1 - owner):                  # 0x14033dd61 / dd74: any player's unit, by your vanguard's
                self.fire(436, uid, player=pl_, fsub=src)   # ability (fired to both players)
            if on_rc:
                self.fire(293, uid, player=owner, fsub=src)
            if self.has_status(uid, "state29"):
                self.fire(271, uid, fsub=src)               # this unit in the {i:29} state {STAND}s by an ability
        self.fire(326, uid, player=1 - owner)               # 0x14033dea6, to the other player: your opponent's front
        #                                                     row unit becomes {STAND}
        self.fire(194, uid, player=owner)                   # every stand (sub_14033db90): 194 column (your card),
        if on_rc:                                           # a rear-guard 78 (your card) / 460 (the opponent, gated),
            self.fire(78, uid, player=owner)                # 297 this unit
            self.fire(460, uid, player=1 - owner)
        self.fire(297, uid)

    def unlock(self, uid):
        ins = self.inst[uid]
        owner = ins.owner
        ins.reset()
        self._cc = None
        self.result(0x1E, uid)                              # FightActUnlock
        self.log(f"  {self.name(uid)} is unlocked")
        self.fire(242, uid, player=1 - owner)
        self.fire(233, uid, player=owner)                   # FightActUnlock 0x1400eafd1: your other card is unlocked
        self.fire(231, uid)                                 # 0x1400eb2bc: this card, during your turn

    def relocate(self, uid, pos):
        """Move a unit to another circle (7.34: a move keeps its state and effects)."""
        if self.flag(uid, "unmovable"):                      # status 207 CannotMoveOtherCircle (action 376)
            return
        ins = self.inst[uid]
        pl = self.p[ins.owner]
        pl.circles[ins.pos] = None
        pl.circles[pos] = uid
        ins.pos = pos
        self._cc = None

    def swap_units(self, a, b):
        if self.flag(a, "unmovable") or self.flag(b, "unmovable"):   # (+ status 32 CannotMoveOtherRearguard, action 62)
            return
        ia, ib = self.inst[a], self.inst[b]
        pl = self.p[ia.owner]
        pa, pb = ia.pos, ib.pos
        pl.circles[pa], pl.circles[pb] = b, a
        ia.pos, ib.pos = pb, pa
        self._cc = None

    def legion_of(self, i):
        pl = self.p[i]
        return pl.legion[0] if pl.legion else None

    def legion(self, i, mate):
        """Legion (mod engine legion.c / D-Legion): the deck card becomes the vanguard's mate."""
        pl = self.p[i]
        pl.deck.remove(mate)
        pl.legion.append(mate)
        self.inst[mate].zone = "legion"
        self._cc = None
        self.log(f"  {self.pname(i)} Legion: {self.name(self.vg(i))} with {self.name(mate)}")
        self._vc_placed_events(i, mate, None, "deck")       # dl_mate_placed (engine v9.1): vanguard_placed_events
        #                                                     0x140315b80(mate, leader, ride 0) for the mate, then 483
        self.fire(483, self.vg(i))

    def scout(self, i, uid):
        """FightActScout (0x1400f4a70 -> 0x1400f45b0): the card goes to player i's scout zone (position 25), history 92,
        event 141 for it (0x1400f4607)."""
        self.move(uid, "scout")
        self.hist(i, 92, uid)
        self.fire(141, uid)

    def _card_has_action(self, c, action):
        """The card's own unconditional CONT row applies `action` (statuses on this card read before it is on a circle:
        106 CanPlayFromSoul, 146 Dragontree call)."""
        return any(ab.kind == 1 and not st["conditions"] and any(e.get("action") == action for e in st["effects"])
                   for ab in c.abilities for st in ab.st[:1])

    def rest_events(self, uid):
        """FightActRest 0x140337680 (rest_act_update), per card: 346 to its owner when it is a rear-guard
        (sub_14011a2a0). shortcut: the booster's rest is not read (not FightActRest's attack case), no 346 there."""
        if uid in self.inst and self.pos_of(uid) in RCS:
            self.fire(346, uid, player=self.inst[uid].owner)
            src = self._src()                               # gc1.c gfix event 1961: this unit rests while an ability of its
            if ip.g_test() and src is not None and src in self.inst and self.inst[src].owner == self.inst[uid].owner:
                self.fire(1961, uid)                         # owner resolves (G-BT08/061 Van)

    def queue_effect_damage(self, i):
        """An ability's damage (action 26, after its step: case 0x1402f5463 only adds to the pending damage): one damage
        check per point, each a full trigger check with its trigger effects (13.6), run by _effect_check_step before the
        ability goes on. shortcut: while a battle's own trigger check runs, they wait for it to end."""
        pl = self.p[i]
        self.effect_checks += [i] * max(0, pl.vanguard_damage)
        pl.vanguard_damage = 0

    def _effect_check_step(self):
        """Drive one step of the queued effect damage checks; False = nothing to do now."""
        t = self.trig
        if t is not None:
            if not getattr(t, "effect", False):
                return False                                # a battle check runs: it goes first
            if not t.done:
                t.done = self.pending is None               # (a decision would have set pending)
                return True
            if t.uid in self.p[t.player].trigger:
                self.move(t.uid, "damage")                  # damage card -> damage zone, face up (13.7)
                self.log(f"    damage {len(self.p[t.player].damage)}")
            self._check_end()
            return True
        if not self.effect_checks:
            return False
        i = self.effect_checks.pop(0)
        if not self.p[i].deck:
            self.effect_checks = [x for x in self.effect_checks if x != i]
            return True
        self._reveal(i, "damage")
        if self.trig is not None:
            self.trig.effect = True
        return True

    def effect_damage(self, i):
        """Damage an effect deals: damage checks right away (13.6), outside the battle's damage step."""
        pl = self.p[i]
        while pl.vanguard_damage > 0 and pl.deck:
            pl.vanguard_damage -= 1
            u = pl.deck.pop()
            pl.trigger.append(u)
            self.inst[u].zone = "trigger"
            c = self.card(u)
            self.log(f"  damage check: {c.short()} ({cdb.TRIGGER_NAMES.get(c.trigger_kind, 'no trigger')})")
            self.move(u, "damage")
        pl.vanguard_damage = 0
        # shortcut: an effect's damage check plays no trigger effect here, upgrade when a hunt needs it. It IS a trigger check
        # that ends, so "until the end of that check" effects (duration 7: DZ-BT04/002 Aelquilibra's -10000) end with it
        # instead of lasting until the next battle's check (2026-11-10)
        if self.trig is None and getattr(self, "_check_dur", False):
            self._check_end()

    def rc_call_banned(self, i, uid):
        """author's action 701 / status 596 (bang_e1.c be1_banned_rec) on player i: no calls to RC. Pair type 0 = every card;
        other pairs (DZ-BT08/EX48 name filters) are not modelled -> not refused, counted as unknown."""
        v = self.pstatus(i, "rc_call_ban")
        if v is None:
            return False
        if v[1] == 0:
            return True
        if v[1] == 930:                                     # gc1.c filter 930 = NOT race V (2026-12-08, G-BT14/001 Gyze):
            return _gf.engine_piece(_gf.RACE_NOT_MARK) and not ip.filter_ok(self, uid, 7, v[2], record=True)   # an engine
            #                                                 without it answers the game's default (false): nothing refused
        self.unknown("rc_call_ban pair", v[1])
        return False

    def call(self, uid, pos, by=None):
        try:
            if uid in self.inst and self.rc_call_banned(self.inst[uid].owner, uid):   # bang_e1.c BE1_CALL_SITE: every call
                self.log(f"  {self.name(uid)} cannot be called to RC (status 596): it stays")   # act (normal / ability /
                return None                                                            # superior); finally resets 490
            return self._call(uid, pos, by)
        finally:
            self._silent_call = None                        # action 490: only the events of that call

    def _call(self, uid, pos, by=None):
        """Call a card to an RC (6.2): the unit already there is retired; fires the placed events."""
        ins = self.inst[uid]
        i = ins.owner
        pl = self.p[i]
        from_hand = ins.zone == "hand"
        origin = "deck" if ins.zone == "looked" else ins.zone
        if ins.token and ins.zone is None and not ip.engine_at_least(173):
            origin = "deck"                                 # markers.c before 10.6.173: LOOK_ZONE_POS 21 = the token zone, so
            #                                                 every token called to RC was "placed from your deck" (210 / 256)
        gauge_on = self.cont_player(i).get("plant_to_gauge")
        if gauge_on and 2890 in self.db and self.db[2890].name in self.names(uid):
            self.put_gauge(uid, 1, gauge_on[0])             # status 113 (0x14032ea51): a called Plant token (card 0xb4a)
            return                                          # becomes a plant gauge of the status giver instead
        old = pl.circles[pos]
        old_name = self.name(old) if old is not None else None
        if old is not None and old != uid:
            self.fire(200, uid, fsub=old)                   # FightActCall sub_140330640: placed on an RC with a unit
            self.fire(324, uid, fsub=old)                   # (the replaced unit as the filter card; fired before it is
            if self.inst[old].token:                        # retired so a token is still there), 444 with a token
                self.fire(444, uid, fsub=old)
            src_ = self._src()                              # 0x1403307e6 / 7f6 (the same circle): 378 with the effect's
            if src_ is not None:                            # source, 408; for the unit that is on that RC
                self.fire(378, uid, fsub=src_, holders=[old])
            self.fire(408, uid, holders=[old])
            if self._res_frame is not None and self.dz12_notes.get("call_soul") is self._res_frame:
                self.move(old, "soul")                      # action 650 (dzbt12_e2.c): "you may put it into soul instead"
                self.log(f"    {self.name(old)} goes to the soul instead of the drop")   # (always taken)
            elif src_ is not None and src_ in self.cont_player(i).get("call_over_to_hand", ()) and not self.inst[old].token:
                self.move(old, "hand")                      # status 194 (0x1403381e0: an entry whose source is the
            else:                                           # calling ability's card): to hand instead of the drop
                self.retire(old, placing=True)
        fr_ = self._res_frame                               # ours, status 510 (action 490): a unit your opponent calls
        if origin == "prison" and fr_ is not None and fr_.cid == 99999 \
                and any(x[0] == "prison_call_silent" for x in self.p[1 - i].effects):   # with your Prison's ability
            self._silent_call = uid                         # (their system card 99999): its AUTOs do not activate from it
        self.move(uid, "circle", pos)
        ins.called_ver = ins.version                        # history record of the call (target 0x6B compares it: exe 0x14011a090)
        pl.entered_rc += 1
        ins.placed = self.turn
        if self.phase in ("battle", "battle_start"):
            self.result(0xC, uid)                           # FightActCall 0x1403305cc: a call in the battle phase
        self.hist(i, 49, uid)                               # Entry
        self.hist(i, 50, uid)                               # EntryRearguard
        self._note_place(uid, origin)
        if not from_hand:
            self.hist(i, 5, uid)                            # CallFromNotHand
        if origin == "drop":
            self.hist(i, 51, uid)                           # EntryRearguardFromDrop
        elif origin == "deck":
            self.hist(i, 52, uid)                           # EntryRearguardFromDeck
            self.hist(i, 77, uid)                           # EntryFromDeck
        elif origin == "soul":
            self.hist(i, 31, uid)                           # SelfCardEntryRearguardFromSoul
            if self.phase == "battle":
                self.hist(i, 86, uid)                       # BattlePhaseCallFromSoul
        if self.phase in ("main", "main_start"):
            self.hist(i, 53, uid)                           # MainPhaseEntryRearguard
        elif self.phase == "battle":
            self.hist(i, 54, uid)                           # BattlePhaseEntryRearguard
        if by is not None:
            pl.placed_by_ability.add(uid)
        self.log(f"  {self.pname(i)} calls {self.card(uid).short()} to {pos}"
                 + (f" (retires {old_name})" if old is not None and old != uid else "")
                 + (" [token]" if ins.token else ""))
        if self.facedown.pop(uid, None) == self.turn:   # facedown.c (10.6.87): put on RC, not called: the game's
            self.log("    put face down: no placement events (action 562)")   # RC-placed events are skipped once
            return
        item = (uid, i, pos, origin, from_hand, getattr(self, "_silent_call", None) == uid)
        if self._call_batch is not None:                    # one FightActCall with several cards: the placed events of every card
            self._call_batch.append(item)                   # fire AFTER all of them are placed (post-pass sub_1403152e0 over the
            return                                          # act's list, called once by the act's last state 0x14032faf0), so
        self._call_events(*item)                            # units called together see each other (Q608 / Q652 / Q433)

    def call_batch(self, on):
        """Wrap the card-by-card placement of ONE call effect: on=True starts collecting, on=False fires the placed events."""
        if on:
            self._call_batch = []
            return
        items, self._call_batch = self._call_batch or [], None
        for it in items:
            self._call_events(*it)

    def _call_events(self, uid, i, pos, origin, from_hand, silent):
        pl = self.p[i]
        if silent:
            self._silent_call = uid                         # action 490: only the events of that call
        try:
            self._call_events_run(uid, i, pl, pos, origin, from_hand)
        finally:
            if silent:
                self._silent_call = None

    def _call_events_run(self, uid, i, pl, pos, origin, from_hand):
        self.fire(2, uid)
        if from_hand:
            self.fire(19, uid)
            if self.phase not in ("battle",):
                self.fire(309, uid)
        else:
            self.fire(105, uid)                             # 0x1403153d4: previous position not 9 (hand)
        if pos in ("FL", "FR"):
            self.fire(213, uid, player=i)
        self.fire(64, uid, player=i)                        # another of your units is placed on RC
        self.fire(120, uid, player=i)
        self.fire(295, uid, player=i)                       # ... in the same column as this unit
        self.fire(327, uid, player=1 - i)                   # 0x140315ae7, to the other player: your opponent's unit is
        #                                                     placed on a front row RC
        if origin == "deck":
            self.fire(210, uid)
            self.fire(256, uid, player=i)
            if self.tp == i:
                self.fire(276, uid)                         # placed events 0x1403155cf: from the deck, your turn
        elif origin == "soul":
            self.fire(140, uid)
            self.fire(395, uid, player=i)
            if ip.engine_at_least(92):                      # otherev.c: 906 = 395 for another unit (Upright Lion)
                self.fire(906, uid, player=i)
        elif origin == "drop":
            self.fire(81, uid)
            self.fire(171, uid, player=i)
        if self.phase == "battle" and self.tp == i:
            self.fire(110, uid)
        if origin in ("order_zone", "prison"):
            self.fire(552, uid)                             # dzbt11_e2.c: placed on RC from an order zone
        src = self._src()
        if origin == "soul" and src is not None and self.inst[src].owner == i and self.pos_of(src) == "VC":
            self.fire(614, uid, player=i, fsub=src)         # lbt02_e2.c: from soul by the ability of your vanguard
        self._rc_placed_events(uid, i, pos, origin)
        if ip.BOMB_ID in pl.markers.get(pos, ()):           # markers.c: a unit was put on a circle with a Bomb marker
            self.fire(478, uid, player=1 - i)               # (to the player who put the Bomb), then the Bomb's own AUTO
            self.remove_bombs(i, [pos])                     # removes it (action 444)

    def _rc_placed_events(self, uid, i, pos, origin):
        """The rest of the RC-placed event list (sub_140315350; [card+0x12] = previous position, +0x10 = circle), the
        placed unit as the event card, its owner's cards unless said. vgsim fires 2 / 19 / 309 / 64 / 120 / 295 / 213 /
        210 / 256 / 140 / 395 / 81 / 171 / 110 in call(); not mirrored here: 44 (from Prison), 73 (from the order zone,
        to which player unread), 180, 168 / 405 / 205 / 232 (record_in_zone tests), 291 (grade test), 451 / 351 /
        112 / 327 (dispatcher helpers unread); 425 fires below with the effect placings (2026-11-13)."""
        o, mine = 1 - i, self.tp == i
        front, back = pos in ("FL", "FR"), pos in BACK
        battle = self.phase in ("battle", "battle_start")
        src = self._src()
        if origin in ("deck", "hand"):
            self.fire(180, uid)                             # 0x1403155ff: previous position 8 / 9 (deck or hand)
        if origin == "prison":
            self.fire(44, uid, player=o)                    # 0x14031561c: previous position 24 (Prison), to the other player
        if not battle and src is not None and self.inst[src].owner == i and self.pos_of(src) == "VC"                 and self.grade(src) >= 3:
            self.fire(291, uid, player=i)                   # 0x1403157fa: not the battle phase, the source's grade >= 3
            #                                                 (case 0x1402d5bbb: the source is your card on VC)
        if origin == "hand":
            if front:
                self.fire(133, uid, player=i)
            if mine:
                self.fire(438, uid, player=i)
        self.fire(74, uid, player=i)
        self.fire(74, uid, player=o)
        if src is not None:                                 # 0x14031580f: 139 "your rear-guard is placed by a card's ability"
            self.fire(139, uid, player=i)                   # (fire_event_source with the source; retail D-BT06/026 Soul row,
            #                                                 G-TD09/014 Chrono Dran G; INFERRED gate: placed while an ability resolves)
        if origin == "drop":
            if pos == "BC":
                self.fire(51, uid)
            if mine:
                self.fire(258, uid)
            for ev in (465, 137):
                self.fire(ev, uid, player=i)
        elif origin == "soul":
            self.fire(338, uid, player=i)
            if mine:
                self.fire(443, uid)
            if back:
                self.fire(198, uid, player=i)
        elif origin == "bind":
            for ev in (195, 243, 260):
                self.fire(ev, uid, player=i)
        elif origin == "deck":
            self.fire(234, uid, player=i)
            if mine:
                self.fire(273, uid, player=i)
        if front:
            self.fire(439, uid, player=i)
            if battle:
                self.fire(442, uid, player=i)
        if back:
            self.fire(77, uid, player=i)
        self.fire(459, uid, player=i)                       # 0x140315b0c: every placed unit; the dispatcher (0x1402d60f2)
        #                                                     wants the battle phase (EVENT_GATES)
        if origin == "order_zone" and self.phase in ("main", "main_start"):
            self.fire(238, uid, player=i)
        if src is not None:
            if not self.card(src).is_unit:
                self.fire(251, uid, player=i)
                if origin == "hand":
                    self.fire(429, uid, player=i)
            if self.pos_of(src) == "VC":
                self.fire(87, uid, fsub=src)
                self.fire(161, uid, fsub=src)
                self.fire(168, uid, player=i, fsub=src)     # placed events 0x14031575b / 76e: a rear-guard placed by a
                self.fire(405, uid, player=i, fsub=src)     # vanguard's ability (168 yours; 405 in this unit's column)
                ev = {"drop": 157, "soul": 190, "deck": 196}.get(origin)
                if ev is not None:
                    self.fire(ev, uid, fsub=src)
            for ev in (102, 220, 223, 261, 425):             # 425 (gate: an opponent's unit, your turn): G-CMB01/039 Elro
                self.fire(ev, uid, fsub=src)
        else:
            self.fire(103, uid)
            self.fire(251, uid, player=i)
            if origin == "hand":
                self.fire(429, uid, player=i)
        if mine:
            self.fire(61, uid, player=i)
            if self.phase in ("main", "main_start"):
                if origin == "hand":
                    self.fire(175, uid, player=i)
                self.fire(68, uid)                          # this unit is placed on RC during your main phase
            if battle:
                for ev in (109, 456, 197):
                    self.fire(ev, uid, player=i)
        if self.phase == "ride" and src is not None and self.pos_of(src) == "VC":
            self.fire(214, uid, player=i)
        if not battle:
            self.fire(252, uid)
        for ev in (52, 335, 116, 159, 114, 432):
            self.fire(ev, uid, player=i)
        if src is not None:
            self.fire(365, uid, fsub=src)

    def _flip_backs(self):
        """the back face of a flip pair answers name / grade / power / type from its own spec but carries the FRONT's rows
        (the exe instantiates the printed front id's rows at fight start; vgr_flip.c). Gyze's back has no built row: made here."""
        import dataclasses
        f = self.db.get(NEON_GYZE)
        if f is not None and (GYZE not in self.db or self.db[GYZE].abilities is not f.abilities):
            b = self.db.get(GYZE)
            self.db[GYZE] = dataclasses.replace(b if b is not None else f, id=GYZE, abilities=f.abilities,
                                                **({} if b is not None else dict(name="Dragon Deity of Destruction, Gyze", grade=4,
                                                                                  power=30000, shield=0, type=cdb.T_G, code="G-BT14B/001")))

    def flip(self, uid, src=None):
        """the author's action 975: a FRONT face on a circle shows its BACK id in place (statuses / rest kept), then 1005 to
        its owner (and 1007 when the source is on that owner's VC)"""
        ins = self.inst.get(uid)
        if ins is None or ins.zone not in ("circle", "gc") or ins.cid not in FLIP_PAIRS:
            return False
        ins.cid = FLIP_PAIRS[ins.cid]
        self._cc = None
        self.log(f"    {self.name(uid)}: flipped to its back face")
        self.fire(1005, uid, player=ins.owner)
        if src is not None and src in self.inst and self.pos_of(src) == "VC" and self.inst[src].owner == ins.owner:
            self.fire(1007, uid, player=ins.owner)
        return True

    def gyze_ready(self, i):
        """gunits.c Gyze gate (condition 1096 on the Stride row): your vanguard is grade 3 and five different Zeroth Dragons are
        in your bind zone (by-id name groups, ZEROTH_NAME)"""
        v = self.vg(i)
        return (v is not None and self.grade(v) == 3
                and len({ZEROTH_NAME[self.inst[u].cid] for u in self.p[i].bind if self.inst[u].cid in ZEROTH_NAME}) >= 5)

    def no_move(self, uid, kind):
        """gc1.c 1974 / status 625 (G test): the card holds a live 'cannot be locked (4) / put into the soul (5)' CONT. The
        engine cuts it out of FightActLock / FightActPutSoul's records in state 0, whatever the cause (shortcut: costs too)."""
        return uid in self.inst and ("no_move", kind) in self.cont_flags(uid) and _gf.engine_piece(_gf.NO_MOVE_MARK)

    def lock(self, uid, by):
        """Lock (7.30): the card turns face down and stands; it is a new card with no information."""
        if self.no_move(uid, 4):
            self.log(f"    {self.name(uid)} is not locked (status 625)")
            return False
        ins = self.inst[uid]
        ins.reset()
        ins.locked = True
        self._cc = None
        self.stats["locks"] += 1
        if ip.g_test() and ins.pos in RCS:                  # gc1.c g-gaps 2026-11-29: bt12_e1.c's lock detour writes store
            self.result(ip.RES_LOCK, uid)                   # kind 951 per card locked on RC (condition 1094 type 951)
        self.log(f"    locks {self.name(uid)} ({self.pname(ins.owner)} {ins.pos})")
        if ins.owner != by and ins.pos in RCS:
            self.fire(590, uid, player=by)
        if ins.pos in RCS and ip.g_test():                  # gc1.c (test engine): 918 "a rear-guard is locked", both players
            self.fire(918, uid, player=0)
            self.fire(918, uid, player=1)

    def ride_effect(self, uid, i, rest=False):
        """A ride by an effect (superior ride, 6.3): not a persona ride, no ride-deck cost."""
        old = self.vg(i)
        self.log(f"    rides {self.card(uid).short()}" + (" as rest" if rest else ""))
        self.p[i].history.append((ip.HIST_RIDE_EFFECT, self.inst[uid].cid))   # Ride "by a card's effect" (condition 102)
        self.result(0x18, uid)                              # FightActRide
        carry = []
        if old is not None and self._res_frame is not None and self.dz12_notes.get("ride_carry") is self._res_frame:
            carry = [m[:] for m in self.inst[old].mods if m[0] in ("trig_power", "crit_t") and m[2] == self.turn]
            self.dz12_notes.pop("ride_carry")           # action 651 (dzbt12_e2.c): this unit's trigger power / critical
        self._place_vg(i, uid, old)                     # increases this turn go onto the riding unit
        for m in carry:
            if m[0] == "trig_power":
                self.add_mod(uid, "power", m[1], m[2])
            self.add_mod(uid, m[0], m[1], m[2])
        if carry:
            self.log(f"    {self.name(uid)} keeps the trigger increases ({len(carry)})")
        if rest:
            self.inst[uid].rested = True

    def _note_place(self, uid, origin):
        """dzbt12_e5.c filter 206: the latest placement onto the field this turn, from the drop or not, and its source card."""
        src = self._src()
        self.last_place[uid] = (self.turn, origin == "drop", self.inst[src].cid if src is not None and src in self.inst else None)

    def _place_vg(self, i, new, old):
        origin = self.inst[new].zone
        old_unison = old is not None and old in self.inst and self.flag(old, "unison_dress")
        self.move(new, "circle", "VC")
        if old is not None and old != new:
            self.inst[old].zone = None             # (the VC slot now holds the new card)
            ins = self.inst[old]
            ins.reset()
            # status 231 RevolFormG3RidedUnitPutSoulInsteadBind (action 414, a card rule of the riding card): a grade 3
            # "RevolForm" (name part 31) vanguard that is rode upon is bound instead (status name; reader not read)
            revol = self.card_rule(self.inst[new].cid, 414) is not None and self.card(old).grade == 3 \
                and cdb.has_name_part(self.card(old), 31, self.parts)
            getattr(self.p[i], "bind" if revol else "soul").append(old)   # else to the soul (6.3.3.5)
            ins.zone = "bind" if revol else "soul"
        self._attach_rule()
        pl = self.p[i]
        pl.rode_this_turn = True
        self.hist(i, 39, new)                               # EntryVanguard
        self.hist(i, 49, new)                               # Entry
        if origin == "drop":
            self.hist(i, 314, new)                          # dzbt12_e2.c: synthetic 314 = placed on VC from the drop
        self._note_place(new, origin)
        self.hist(i, 16, new)                               # Ride
        if old is not None and old != new:
            self.hist(i, 40, old)                           # RidedEntryVanguard: the card that was rode upon (conditions
            #                                                 87 / 88 put a card-id pair on the record's card)
        if self.phase == "ride":
            pl.ride_phase_vg_turn = self.turn
            self.hist(i, 41, new)                           # RidePhaseEntryVanguard
        # EVENT ORDER = the exe's (2026-12-02, replay 20261201-164137 #7-#9: the game's waiting list held Pypis=Mulchie's
        # "rode upon" (5) before Tiglatt's "placed" (4) and the Energy Generator LAST). FightActRide vf38 0x14033be60 calls
        # ride_act_history 0x14033acc0 (-> vanguard_placed_events 0x140315b80 with ride = 1: 184 145 282 277 387, then
        # 1 42 119 230 ...) at 0x14033c17a and THEN the ride act 0x14033aee0 at 0x14033c187: 85 / 101 (by a grade 2 / 3
        # unit), 330 (same-clan ride, vgsim folds it into 5), 5, 453, 173, 4, 257 (ride phase, 0x14033b1b9), 246 (0x14033b21a)
        self._vc_placed_events(i, new, old, origin, old_unison, ride=True)
        if old is not None:                                 # subject = the old vanguard (r14), source = the new one
            g_new = self.grade(new)
            if g_new == 2:
                self.fire(85, old, fsub=new)
            elif g_new == 3:
                self.fire(101, old, fsub=new)
            self.fire(5, old, fsub=new)
            if self.phase in ("battle", "battle_start") and self.tp == i:
                self.fire(453, old, fsub=new)
            self.fire(173, old, fsub=new)
        self.fire(4, new, fsub=old)                         # 0x14033b1aa: subject = the new vanguard
        if PHASE_NO.get(self.phase) == 3:
            self.fire(257, new, fsub=old)                   # 0x14033b1ea: game+0x33e0 == 3 (ride phase), owner of the new
        if pl.deck_info.reg == cdb.STANDARD and not pl.crest:
            from . import hardcoded as _hc              # Energy Generator: "When you ride, put this card into the crest zone,
            if _hc.ENERGY_GENERATOR in self.db and not getattr(pl, "eg_waiting", False):   # and if you went second, EC3":
                pl.eg_waiting = True                    # an AUTO in the waiting list with the other ride AUTOs (the player
                self.standby.append({"player": i, "holder": new, "ab": _hc.ENERGY_GENERATOR_ENTER,   # orders them;
                                     "cid": _hc.ENERGY_GENERATOR, "ctx": {}})   # replay 20261201-171055 #7-#8); event 246 =
            elif not getattr(pl, "eg_waiting", False):  # the ride act's LAST event -> after every other ride AUTO
                pl.crest = True
                self.log(f"  {self.pname(i)}'s Energy Generator enters the crest zone")
                if not pl.went_first:
                    self.energy_charge(i, ENERGY_CHARGE)
        self.fire(246, new, player=i)                       # fire_event_source 0x14033b21a: the rider's cards, ride deck
        #                                                     too (the Energy Generator's own AUTO; the Gauge Zone's row #1)

    def _vc_placed_events(self, i, new, old, origin, old_unison=False, ride=False):
        """vanguard_placed_events 0x140315b80 (card, record, ride), in the exe's order (2026-12-02 dump): ride = 1 first
        184 (new grade >= 3) and 145 with the OLD vanguard as the event card (grade compare on it), 282 this unit (the old
        vanguard as the filter / grade card), 277 from a unit in the {i:35} state, 387 a Malwyrm (card_is_malwyrm
        0x1401189f0); then 1, 42, 119 (+ the engine's 591 right after it: markers.c firecore_hook), 230, 321 (your battle
        phase), 379 from the deck, 404 (your turn), 371 (battle phase), 82 grade >= 3, 426, 117 (game+0x33e0 == 3, the ride
        phase: ride / stride step), 341 (your ride phase), 135 / 136 / 179 (placed by the {i:28} ability), 116 / 159 column.
        Not mirrored: 422 (sub_1402d6a40), 214. Stride (0x1400f59bb) and the Legion mate (dl_mate_placed) pass ride = 0."""
        if ride and old is not None and old in self.inst:
            if self.grade(new) >= 3:
                self.fire(184, old, player=i)
            self.fire(145, old, player=i)
            self.fire(282, new, fsub=old)
            if old_unison:                                  # (read before the old vanguard left VC)
                self.fire(277, new)
        if ride and self.has_status(new, "malwyrm"):
            self.fire(387, new)                             # 0x140315c75: a Malwyrm on VC
        self.fire(1, new)
        self.fire(42, new, player=i)
        self.fire(119, new, player=i)                       # your unit is placed on VC
        if self.pos_of(new) == "VC":
            self.fire(591, new, player=i)                   # mod (bt12_e1.c): after 119 for a card on VC only
        self.fire(230, new, player=i)                       # your grade N unit is placed on VC (drop / soul AUTOs)
        if self.tp == i and self.phase in ("battle", "battle_start"):
            self.fire(321, new, player=i)
        if origin in ("deck", "looked"):
            self.fire(379, new, player=i)
        if self.tp == i:
            self.fire(404, new, player=i)
        if self.phase in ("battle", "battle_start"):
            self.fire(371, new, player=i)
        if self.grade(new) >= 3:
            self.fire(82, new, player=i)
            if ip.g_test():                                 # gc1.c (test build): 82 re-fired to the other player =
                self.fire(941, new, player=1 - i)           # "a grade 3+ unit is placed on your opponent's VC"
        if ip.g_test() and self.tp == i and PHASE_NO.get(self.phase) == 3:
            self.ride_vc_turn[i] = self.turn                # gc1.c 1081: 426 in your own ride phase (ride / stride step)
        self.fire(426, new, player=i)
        if PHASE_NO.get(self.phase) == 3:                   # 0x140315e0b: game+0x33e0 == 3 (ride phase: ride + stride step)
            self.fire(117, new, player=i)
        if self.tp == i and PHASE_NO.get(self.phase) == 3:  # dispatcher 0x1402d5e75: turn player + game+0x33e0 == 3
            self.fire(341, new, player=i)
        rf = self._res_frame                                 # 0x140315ee0: the running ability has keyword 11 ({i:28},
        if rf is not None and rf.ab is not None and rf.ab.keyword == 11:   # RevolForm): 135, 136 (on VC), 179
            self.fire(135, new, player=i)
            if self.pos_of(new) == "VC":
                self.fire(136, new, player=i)
            self.fire(179, new, player=i)
        self.fire(116, new, player=i)                       # 0x140315f76 / 0x140315f95: the list's last two
        self.fire(159, new, player=i)

    def persona_ride(self, i, by_effect=False):
        pl = self.p[i]
        if pl.no_persona_turn == self.turn:
            self.log(f"  {self.pname(i)} cannot persona ride this turn")
            return
        self.stats["persona_rides"] += 1
        pl.persona_turn = self.turn
        self.hist(i, 1, self.vg(i))                         # PersonaRide
        n = self.draw(i, (self.pstatus(i, "persona_draw") or (1,))[0] or 1)   # status 81 (action 161)
        self.log(f"  {'activates ' if by_effect else ''}persona ride: draws {n}, front row +{PERSONA_POWER} this turn")

    # ------------------------------------------------------------------ setup (8.2)
    def _setup(self):
        for i, pl in enumerate(self.p):
            d = pl.deck_info
            starter = self._new(d.starter, i)
            pl.circles["VC"] = starter
            self.inst[starter].zone, self.inst[starter].pos = "circle", "VC"
            for cid in d.ride:
                u = self._new(cid, i)
                pl.ride_deck.append(u)
                self.ride_deck_cards.add(u)                 # "a card that was in the ride deck" (q+0x62e, low 0x5b)
                self.inst[u].zone = "ride_deck"
            for cid in d.main:
                u = self._new(cid, i)
                if self.card(u).type == cdb.T_G:            # recipes list the G deck with the main deck: G units go face down to the G zone
                    pl.gzone.append(u)
                    self.inst[u].zone, self.inst[u].face_down = "gzone", True
                    continue
                pl.deck.append(u)
                self.inst[u].zone = "deck"
            self.shuffle(i)
            self.draw(i, 5)
        self.p[self.first].went_first = True
        for i in (0, 1):
            self.log(f"{self.pname(i)}: {self.p[i].deck_info.name}, first vanguard {self.name(self.vg(i))}"
                     f"{' (goes first)' if i == self.first else ''}")
        self.phase = "mulligan"
        self.pending = (self.first, "mulligan", None)

    # ------------------------------------------------------------------ events and AUTO abilities
    def _evmap(self, cid):
        m = _EVMAP.get(cid)
        if m is None:
            m = {}
            card = self.db.get(cid)
            for a in (list(card.abilities) + hardcoded.for_card(card)) if card is not None else ():
                if a.kind == 2:
                    for e in a.events:                   # once per event: two triggers on one event (DZ-BT08/038 Cephis,
                        lst = m.setdefault(e & 0xFFFF, [])   # Tear Dragon OR Mermaid) are tried in _trigger_check
                        if a not in lst:
                            lst.append(a)
            _EVMAP[cid] = m
        return m

    def fire(self, event, subject, fsub=None, player=None, holders=None, **ctx):
        """Something happened (an event code of the game's trigger table) to card `subject` (the event card, zone
        0x2e). Every AUTO that triggers goes to the standby queue. `holders`: only these cards can react."""
        if subject is not None and subject not in self.inst:
            return
        self._fire(event, subject, fsub, player, holders, ctx)
        if event in (186, 2) and PHASE_NO.get(self.phase) == 3 and subject in self.inst \
                and (event == 186 or self.inst[subject].cid in KALEB_XACCESS) and _gf.engine_piece(_gf.KALEB_XACCESS_MARK):
            self.fire(KX_EV_PLACED, subject, player=self.inst[subject].owner)   # kaleb_xaccess.c (fire_hook): Stride / X-Access
        if event in (24, 70) and _gf.engine_piece(_gf.KALEB_POINTS_MARK):   # kaleb_points.c: the keeper's "when your unit's
            if event == 24:                                  # attack hits, +1" (fire_list_hook: the exe fires 24 as a list;
                if _gf.engine_piece(_gf.KALEB_HIT_MARK):     # engines before KALEB_HIT_MARK never counted it) / "at the end
                    self.kaleb_add_points(self.inst[subject].owner, 1)   # of your turn, remove all" (70 = your end phase)
            else:
                self.kaleb_add_points(self.tp if player is None else player, -10 ** 6)
        b = self.battle
        if event == 428 and b is not None and ip.g_test() and b.attacker in self.inst and subject in self.inst                 and self.inst[b.attacker].owner != self.inst[subject].owner:   # gc1.c gfix event 1960: 428 re-fired to the
            self._fire(1960, subject, None, None, [b.attacker], ctx)          # other player, heard by the attacker only
        if b is not None and subject is not None and subject == b.attacker and event in MATE_REFIRE                 and self.pos_of(subject) == "VC" and ip.engine_at_least(MATE_REFIRE[event]):
            for m in list(self.p[self.inst[subject].owner].legion):   # engine fire_hook / fire_src_hook / fire_list_hook:
                if m in self.inst and not (event == 50 and self.grade(m) < 3) and not (   # the attacker's event again
                        event == 452 and not any(a.keyword == 0x14 for a in self.card(m).abilities)):   # with the mate
                    self._fire(event, m, fsub, player, holders, ctx)            # (dl_fire_for_mate, dl_site_mate)

    def _fire(self, event, subject, fsub, player, holders, ctx):
        if holders is not None:
            holders = [h for h in holders if h in self.inst]
        elif event in SELF_EVENTS and not (event == 915 and ip.g_test()):   # 915 + 0x103 (g-gaps-9): your OTHER units hear it
            holders = [subject] if subject is not None else []
        else:
            if player is None:
                player = self.inst[subject].owner if subject is not None else self.tp
            pl = self.p[player]
            holders = [u for u in pl.circles.values() if u is not None] + pl.hand + pl.drop + pl.soul + pl.gc \
                + pl.order_zone + pl.bind + pl.damage + pl.crests + pl.gauge + pl.arms + pl.ride_deck   # (event_core_walk
            #                                                     0x140313200 walks place 0x10 too)
            holders = holders + pl.legion                    # 0x1403135c0 walks every record of a circle, VC[1] = the
            #                                                  Legion mate too; the v10.6.9 gate lets an active mate through
            if event == 311 and player != self.tp and self.gguard_available(player):   # gunits.c: non-turn player only
                if player in self.gguard_pick:               # engine DD2_GGUARD_PICK, a human fighter: circle 22 opens only
                    holders = holders + [u for u in pl.gzone if u in self._gguard_open]   # for the G guardian picked
                else:                                        # in the guard select; a CPU gets all of them (311 re-fire
                    holders = holders + pl.gzone             # before its guard select, "G guard: CPU side ... offered")
            elif event == 58 and ip.g_test():
                holders = holders + pl.gzone                 # event_core_walk 0x140313200 walks the G zone (place 0x12): a circle-23
                #   row hears "beginning of your main phase" (G-BT14/005 Heritage #2). shortcut: 58 / 941 / 311 only, the exe
                #   walks the G zone for every event; add events here when a G-zone row needs one
            elif event == 476:
                holders = holders + pl.gzone                 # event_core_walk walks the G zone: Kaleb's GS-TD02/020 Counter Sweep
                #                                              (circle 24, face down) hears "the beginning of your drive step"
            elif event == 941:
                holders = holders + pl.gzone                 # gc1.c circle 23 (G-zone AUTO, G-BT06/104): only 941 here,
                #                                              the G guardians' circle 22 has no gu_gguard_open in vgsim
            if event in HEART_ON_VC_EVENTS:
                holders = holders + pl.heart                 # the heart under the G unit (see HEART_ON_VC_EVENTS)
        for h in holders:
            ins = self.inst.get(h)
            if ins is None or ins.locked:
                continue
            cands = [(a, ins.cid) for a in self._evmap(ins.cid).get(event, ())]
            if event == 5:
                cands += [(a, ins.cid) for a in self._evmap(ins.cid).get(330, ())]   # forerunner = same clan rides
            for cid, idx, _u in ins.granted:
                a = self.ability_of(cid, idx)
                if a is not None and any(e & 0xFFFF == event for e in a.events) and self.grant_alive(h, cid, idx):
                    cands.append((a, cid))                   # a given ability belongs to the card that gave it
            for cid, idx in self._cont_granted(h) + [x for x in ctx.get("field_grants", ()) if h == subject]:
                a = self.ability_of(cid, idx)
                if a is not None and any(e & 0xFFFF == event for e in a.events) and (a, cid) not in cands:
                    cands.append((a, cid))
            if ins.zone == "circle" and ins.pos == "VC" and self.p[ins.owner].attached:   # 6.9.3.4
                for x in self.attached_to(h):
                    xc = self.inst[x].cid
                    cands += [(a, xc) for a in self._evmap(xc).get(event, ())]
            for a, giver in cands:
                self._maybe_trigger(a, giver, h, event, subject, fsub, ctx)

    def _maybe_trigger(self, a, cid, holder, event, subject, fsub, ctx):
        why = self._trigger_check(a, cid, holder, event, subject, fsub, ctx)
        if self.probe is not None and why is not None:
            self.probe.not_triggered(self, a, cid, holder, event, why)

    def _trig_filters_ok(self, trig, other):
        """trigger_filter_apply 0x1400b2510: EVERY pair must pass, tested by its type's LOW word only (movzx word [pair+4]):
        the high half (OR with the next, which selects honour) is never read, so two names on one trigger = both at once
        (BT16/004 Prominence Core, 2026-11-12 tester report). "A or B" is two triggers (DZ-BT08/038 Cephis)."""
        if not trig.get("filters"):
            return True
        pairs = [(trig["filter"] & 0xFFFF, trig["filter_value"])]
        if trig["filters"] >= 2:
            pairs.append((trig["filter2"] & 0xFFFF, trig["filter2_value"]))
        if any(p[0] == 12 for p in pairs):                  # record_filter_pairs case 12 (0x1400b204c): the event card
            if not self.flag(other, "friend"):               # has status 0x3e GetFriend (a "Friend")
                return False
            pairs = [p for p in pairs if p[0] != 12]
        return all(ip.filter_ok(self, other, *p, record=True) for p in pairs)

    def _fenrir_veto(self, a, cid, holder, owner):
        """gc1.c gfix-engine-4 (G test, vt61): G-BT08/001 Fenrir (id 22671) as its owner's vanguard with Generation Break 2 ->
        a PRINTED keyword-69 (Revelation) row of that player's rear-guard does not trigger (table_ability_can_trigger
        0x1400b0270 detour; Fenrir's own VC AUTO row is the replacement)."""
        if not ip.g_test() or a.keyword != 69 or holder not in self.inst or self.inst[holder].cid != cid:
            return False
        if a not in self.card(holder).abilities:             # granted rows (not the card's own) keep working
            return False
        pos = self.pos_of(holder)
        if pos is None or pos == "VC":
            return False
        v = self.vg(owner)
        return v is not None and self.inst[v].cid == 22671 and self.generation_break(owner) >= 2

    def _trigger_check(self, a, cid, holder, event, subject, fsub, ctx):
        """None = it triggered (on the standby queue); else why not (the bug hunt's "never fired" reasons)."""
        ins = self.inst[holder]
        owner = ins.owner
        if self.has_status(holder, "lost_auto") or "lost_auto" in self.cont_flags(holder):
            return "lost its AUTO abilities"                 # status LostAutoAbility (action 300)
        if a.kind == 2 and self.has_status(holder, "intercepted") and self.pstatus(owner, "no_intercept_auto") is not None:
            return "intercepted (status 196)"               # table_ability_can_trigger 0x1400b02b1: an AUTO of a card with
        #                                                     live +0x5C bit 0x100 (intercepted) while its owner has 196
        if self.lost_ability(owner, cid, a.index):
            return "lost this ability"                      # status 166 LostThisAbility (action 308)
        if self._fenrir_veto(a, cid, holder, owner):         # gc1.c gfix-engine-4 (vt61): table_ability_can_trigger detour
            return "Fenrir: the printed Revelation is replaced"
        if getattr(self, "_silent_call", None) == holder:
            return "called by the Prison's ability (action 490)"
        lh = getattr(self.p[owner], "legion_hearted", None)
        if a.kind == 2 and LEGION_HEART_AUTO_OFF and ins.zone == "heart" and lh and holder in (lh[0], *lh[1]) \
                and not (heart_pick_row(a) and self.heart_pick_by_player(owner)):
            return "AUTO of a Legion pair's heart (gunits.c gu_heart_row_off stopgap)"   # the heart-pick row asks only a human
        trigs = [t for t in a.trig if t["event"] & 0xFFFF == event or (event == 5 and t["event"] & 0xFFFF == 330)]
        if not trigs:
            return None
        trig = trigs[0]
        tev = trig["event"] & 0xFFFF
        hi = (trig["event"] >> 16) & 0xFFFF
        if 630 <= tev <= 639:                                # ours (README): never matched by an event
            return "an extra trigger effect row (event 630)"
        if not self._zone_ok(a, holder) and not (tev in HEART_ON_VC_EVENTS and ins.zone == "heart" and
                                                 any("VC" in CIRCLE_CODES.get(c, ()) for c in a.circles))                 and not (tev in (5, 330) and holder == subject and
                         any("VC" in CIRCLE_CODES.get(c, ()) for c in a.circles)):
            # (rode upon: the game's VC-circle row hears it after the old vanguard went to the soul - user game 2026-12-07,
            #  G-BT14/001 Neon Gyze #0 circle 1 + event 5 ran action 946; INFERRED: its zone test reads the record's VC)
            return "not in its zone"
        if not self._gates_ok(a, owner, holder):
            return "gate (Limit Break / vanguard)"
        if (cid, a.index) in ins.once and a.flags & 1:
            return '1/Turn used'
        other = fsub if fsub is not None else subject
        if tev == 330 and (fsub is None or self.card(fsub).clan != self.card(holder).clan and not (
                self.inst[fsub].cid in KALEB_TD01 and self.inst[holder].cid in KALEB_TD01
                and _gf.engine_piece(_gf.KALEB_FORERUNNER_MARK))):   # kaleb_clan.c: two <<Tetsugai>> are the same clan
            return 'forerunner: not the same clan'
        if other is not None and other in self.inst:         # each trigger record on its own (the ability triggers off the
            trig = next((t for t in trigs if self._trig_filters_ok(t, other)), None)   # first that passes)
            if trig is None:
                return 'trigger filter'
            hi = (trig["event"] >> 16) & 0xFFFF
            if tev == 949 and other == holder:               # gc1.c: your OTHER rear-guard becomes charging
                return "not another card"
            if tev == 915 and ip.g_test() and (other == holder) == (hi == 0x103):   # disp_hook: 915 = this card; + 0x103
                return "not another card" if hi == 0x103 else "not this unit"   # = your other unit (g-gaps-9, G-BT13/079)
            if tev == 946:                                   # gc1.c Success: N = the trigger's filter 26 value, else its grade
                pairs = [(trig.get("filter", 0) & 0xFFFF, trig.get("filter_value", 0)),
                         (trig.get("filter2", 0) & 0xFFFF, trig.get("filter2_value", 0))][:trig.get("filters", 0)]
                n_ = next((v for t_, v in pairs if t_ == 26), trig.get("grade", 0))
                if getattr(self, "_succ_before", None) is None or self._succ_before >= n_:
                    return "Success: the power was already N or more"
        sc = self.card(subject) if subject is not None and subject in self.inst else None
        gsub = self.card(fsub) if tev in FSUB_GRADE and fsub is not None and fsub in self.inst else sc
        if tev in COUNT_EVENTS:                              # event_core_walk with a number: the trigger's grade field
            if not ip.cmp(ctx.get("count", 0), hi or 1, trig.get("grade", 0) or 1):   # compares it
                return "count"
        elif tev in GRADE_EVENTS and hi and gsub is not None and not ip.cmp(gsub.grade, hi, trig.get("grade", 0)):
            return 'trigger grade'
        if tev in OTHER_EVENTS and holder == subject:        # dispatcher case 0x1402d5404 -> sub_1402d7b10 "your other"
            return "'another' (not this unit)"
        if tev in (905, 906) and holder == subject:          # otherev.c: the base case (307 / 395) and the event card's
            return "'another' (not this unit)"               # live card is not this card's
        if tev in SRC_VC_HOLDER_EVENTS and (fsub is None or fsub not in self.inst or self.inst[fsub].owner != owner
                                            or self.pos_of(fsub) != "VC"):
            return "not by your vanguard's ability"
        if tev in SRC_VC_EVENTS:                             # case 0x1402d58ff: the effect source (fsub) is your card
            if fsub is None or fsub not in self.inst or self.inst[fsub].owner != owner or self.pos_of(fsub) != "VC":
                return "not by your vanguard's ability"      # on VC (trigger_source_on_vc_check)
            if tev == 312 and not (self.tp == owner and self.phase in ("battle", "battle_start")):
                return "not your battle phase"
        if tev in COLUMN_EVENTS and not (subject in self.inst and holder != subject and   # dispatcher: column + "your
                                     ip.COLUMN.get(self.pos_of(holder)) is not None and      # other" (80: case 0x1402d545c
                                     ip.COLUMN.get(self.pos_of(holder)) == ip.COLUMN.get(self.pos_of(subject))):   # -> 7b10)
            return "not in this unit's column"
        if tev in OPP_CARD_EVENTS and (subject is None or subject not in self.inst or self.inst[subject].owner == owner):
            return "not your opponent's card"
        gate = EVENT_GATES.get(tev)
        if gate is not None:                                 # the case's turn / phase test, then its base rule
            if gate["turn"] and (self.tp == owner) != (gate["turn"] == "you"):
                return "not that player's turn"
            if gate["phase"] and (PHASE_NO.get(self.phase, 0) == gate["phase"][0]) != (gate["phase"][1] == "=="):
                return "not that phase"
            sown = self.inst[subject].owner if subject is not None and subject in self.inst else None
            base = gate["base"]
            if base == "this" and holder != subject:
                return "not this card"
            if base in ("yours", "other") and sown != owner:
                return "not your card"
            if base == "other" and holder == subject:
                return "'another' (not this unit)"
            if base == "opponent" and (sown is None or sown == owner):
                return "not your opponent's card"
        if tev in SRC_ANY_EVENTS and self._src() is None:
            return "not by a card's effect"
        if tev in SRC_OPP_EVENTS and (self._src() is None or self.inst[self._src()].owner == owner):
            return "not by your opponent's card's effect"
        if tev in (126, 127) and not (self.battle and self.battle.attacker == holder):
            return "not the battle this unit attacked"
        if tev == 229 and (fsub is None or fsub not in self.inst or self.inst[fsub].owner != owner
                           or self.pos_of(fsub) != "VC"):   # case 0x1402d5971: the effect's source is your card on VC
            return "not by your vanguard's ability"
        if tev == 319:                                       # case 0x1402d5dba: your turn; the RC the unit left is in
            col, lc = ip.COLUMN.get(self.pos_of(holder)), ip.COLUMN.get(ctx.get("left"))   # this unit's column (0x140126260,
            if subject is not None and subject in self.inst and self.inst[subject].owner != owner:   # the opponent's side
                lc = {"L": "R", "R": "L", "C": "C"}.get(lc)                                         # mirrored) and in the
            if self.tp != owner or ctx.get("left") not in FRONT or col is None or col != lc:         # front row (0x140126030)
                return "not retired from a front row RC of this unit's column in your turn"
        if tev == 174:                                       # case 0x1402d5625: sub_140126260 = the retired card's RC is in
            col, lc = ip.COLUMN.get(self.pos_of(holder)), ip.COLUMN.get(ctx.get("left"))   # this unit's column (the
            if subject is not None and subject in self.inst and self.inst[subject].owner != owner:   # opponent's side
                lc = {"L": "R", "R": "L", "C": "C"}.get(lc)                                         # mirrored, as 319)
            if col is None or col != lc:
                return "not retired from this unit's column"
        if tev == 226:                                       # case 0x1402d5d74 (g-gaps-9; D-BT10/016, G-BT13/077): the holder's
            col, lc = ip.COLUMN.get(self.pos_of(holder)), ip.COLUMN.get(ctx.get("left"))   # owner is the turn player and the
            if subject is not None and subject in self.inst and self.inst[subject].owner != owner:   # record's RC (+0x10, the
                lc = {"L": "R", "R": "L", "C": "C"}.get(lc)                                         # one it left) is in this
            if self.tp != owner or col is None or col != lc:                                         # unit's column
                return "not retired from this unit's column in your turn"
        if tev == 437 and self.tp != owner:                  # case 0x1402d621e: the holder's owner is the turn player
            return "not your turn"
        if tev == 204 and (self.tp != owner or not ctx.get("rg")):   # case 0x1402d5d0a: your turn, a card of the list was
            return "no rear-guard put into soul in your turn"        # a rear-guard (sub_1402d6f00)
        if tev in (581, 611) and not (holder != subject and self.pos_of(holder) in RCS and
                                      ip.COLUMN[self.pos_of(holder)] == ip.COLUMN.get(ctx.get("left"))):
            return "not in this unit's column"               # the game's column test on the RC the unit left
        if tev == 413 and not any(t == 51 and u == holder for t, _c, _f, _s, u in self.p[owner].turn_hist):
            return "not placed from the drop this turn"   # sub_1402d8300: an EntryRearguardFromDrop record of this card
        if tev in EFFECT_SOURCE_EVENTS and self._src() != holder:
            return "not by this card's effect"
        if tev in SRC_ON_VC_EVENTS and (self._src() is None or self.pos_of(self._src()) != "VC"):
            return "not by a vanguard's ability"
        if tev in SRC_YOUR_EVENTS:                           # trigger_effect_source_check: the effect running now
            src = self._src()
            if src is None or self.inst[src].owner != owner:
                return "not by your card's effect"
        if tev in COLUMN_YOUR_EVENTS and not (subject in self.inst and             # column + "your card" (cases 0x1402d54e5 /
                                      ip.COLUMN.get(self.pos_of(holder)) is not None and   # 0x1402d5418): the game's column
                                      ip.COLUMN.get(self.pos_of(holder)) == ip.COLUMN.get(self.pos_of(subject))):   # test 0x140126260
            return "not in this unit's column"                                     # counts this unit's own circle
        if tev == 591 and self.pos_of(subject) != "VC":
            return "not on VC"
        if tev == 295 and self.pos_of(subject) not in RCS:
            return "not on RC"
        if tev in (326, 327) and self.pos_of(subject) not in FRONT:   # dispatcher case 0x1402d539a: sub_140126030
            return "not in the front row"                              # (positions 1 / 3 / 4)
        if tev == 47 and holder != subject:
            return None                                      # another card's guardian: not this ability's business
        if tev in (369, 342) and not (self.phase in ("battle", "battle_start") and self.tp == owner):
            return "not your battle phase"
        if tev == 27 and not (self.phase in ("main", "main_start") and self.tp == owner):
            return "not your main phase"
        if hi == 0x102:                                      # mod engine marker: by this unit's ability
            src = self.frames[-1].holder if self.frames else None
            if src is None or src != holder:
                return "not by this unit's ability"
        v141 = ip.engine_at_least(141)                       # engine 10.6.141 (donor 2.2.1 merged): the author's 0x103 / 0x104 are theirs,
        m_col, m_front = (0x110, 0x111) if v141 else (0x103, 0x104)     # ours moved to 0x110 / 0x111
        if v141 and hi in (0x103, 0x104):                    # the author's markers (10.6.94): the event card is another card than this
            if subject is None or subject == holder:         # card (live cards compared); 0x104 also: this card is face up
                return "not another card"
            if hi == 0x104 and holder in self.inst and self.inst[holder].face_down:
                return "this card is face down"
        if hi == m_front:                                    # mod engine marker (approxfix.c, 10.6.138): your turn, the opponent's
            left = ctx.get("left") or (self.pos_of(subject) if subject in self.inst else None)   # card left a FRONT-row RC: noted
            if (subject is None or self.inst[subject].owner == owner or self.tp != owner or left not in ("FL", "FR")
                    or not ip.engine_at_least(138)):
                return "not the opponent's front-row card on your turn"
            self.col_note[owner] = (self.turn, left)
        if hi == m_col:                                      # mod engine marker (bt17.c): the opponent's card, on / from an
            left = ctx.get("left") or (self.pos_of(subject) if subject in self.inst else None)   # RC in this unit's column
            col = {"L": "R", "R": "L", "C": "C"}.get(ip.COLUMN.get(self.pos_of(holder)))   # the game's column test
            #   0x140126260 (e5_same_column): your left column faces the opponent's RIGHT (replays: 092501 #45-#47 an
            #   opponent's FR retire did NOT trigger BT17/011 Neoflame on FR; 142903 #98-#104 FR / BR retires did, Neoflame on FL)
            if subject is None or self.inst[subject].owner == owner or col is None or left not in RCS or ip.COLUMN.get(left) != col:
                return "not the opponent's card from this unit's column"
        if hi == 0x101:                                      # mod engine marker: the event card is the opponent's
            if subject is None or self.inst[subject].owner == owner:
                return "not the opponent's card"
            if tev == 242 and (self.tp == owner or self.phase != "end"):
                return "not the opponent's end phase"
        if tev == 239 and (sc is None or self.pos_of(subject) not in ("VC", "BC")):
            return "not in the center column"
        if tev == 213 and (self.pos_of(holder) not in BACK or
                           ip.COLUMN.get(self.pos_of(holder)) != ip.COLUMN.get(self.pos_of(subject))):
            return "not in this unit's column (back row)"
        if tev == 357 and not (self.battle and self.battle.from_back and subject == self.battle.attacker):
            return "not from the back row"
        if tev == 41 and (fsub is None or fsub != self.vg(owner)):
            return "does not boost the vanguard"
        if tev in (1, 2, 4, 5, 6, 19, 309) and holder != subject:
            return None                                      # another card was placed
        if tev == 117 and (subject is None or self.inst[subject].owner != owner):
            return "not your unit"
        if a.st and ip.look_back(a.st[0]) and not ip.conditions_ok(   # lookback.c: step 0's other conditions when it
                self, ip.Frame(a, owner, holder, cid, "auto", {"subject": subject, "fsub": fsub, "event": tev, **ctx}),
                a.st[0]["conditions"][1:]):                  # triggers (tloop_hook, after the game's match)
            return "look-back conditions false (1350)"
        if a.flags & 1:
            ins.once.add((cid, a.index))
        if a.keyword in (20, 32):                           # once per fight (fighter +0x9a2c / +0x9a30)
            pl_o = self.p[owner]
            pl_o.once_per_fight[a.keyword] = pl_o.once_per_fight.get(a.keyword, 0) + 1
        self.standby.append({"player": owner, "holder": holder, "ab": a, "cid": cid,
                             "ctx": {"subject": subject, "fsub": fsub, "event": tev,
                                     # the trigger record's position (+0x10) / owner at event time: gc1.c filter 917
                                     # reads the record, not where the card is when the ability resolves
                                     "subject_pos": ctx.get("left") or (self.pos_of(subject) if subject in self.inst else None),
                                     # g-gaps-9: a retire event's record is built BEFORE the move (+0x10 = the RC it left:
                                     # the exe's own 226 column test reads it, 0x1402d5d9a) -> "left" when the fire gives it
                                     "subject_owner": self.inst[subject].owner if subject in self.inst else None,
                                     # the trigger records' source (conditions 55 / 125 / 201 / 1026): the effect
                                     # running when the event fired, and whether its card was on VC
                                     "src": self._src(), "src_vc": self._src() is not None
                                     and self.pos_of(self._src()) == "VC", **ctx}})
        if tev == 242 and hi == 0x101 and subject is not None:   # unlocktarget.c unlock_note (engine 10.6.52+)
            self.unlock_notes.append((cid, subject, self.turn))
        if self.probe is not None:
            self.probe.triggered(self, a, cid, holder, event)
        return None

    def _standby_options(self):
        """Which waiting AUTOs may start now: the turn player's while they have any (11.6.1), else the other's."""
        mine = [k for k, s in enumerate(self.standby) if s["player"] == self.tp]
        return mine or list(range(len(self.standby)))

    def _standby_live(self, k):
        s = self.standby[k]
        ab = s["ab"]
        if getattr(ab, "hard", None) is not None:           # a hand-written ability: its own check if it has one
            live = getattr(ab.hard, "live", None)
            return live(self, s) if live else True
        if not ab.st or ip.look_back(ab.st[0]):
            return True
        ctx = dict(s["ctx"])
        if self.battle is not None:                         # as _start_standby
            ctx.setdefault("attacker", self.battle.attacker)
            if self.battle.booster is not None:
                ctx.setdefault("boosted", self.battle.attacker)
        f = ip.Frame(ab, s["player"], s["holder"], s["cid"], "auto", ctx)
        try:
            return ip.conditions_ok(self, f, ab.st[0]["conditions"]) and \
                all(ip.cost_payable(self, f, e) for e in ab.st[0]["costs"] if ip.entry_cond_ok(self, f, e))
            #   an unpayable step-0 cost is not offered either (090037 #72: the CPU, no Heal in hand, got no G guard list)
        finally:
            self._cc = None                                 # (a probe must not leave a CONT cache built mid-check)

    def _standby_silent(self, k):
        """A row that only does action 207 (FightActUnstride: a G guardian's "end of that battle -> G zone face up", event
        47, the author's textless 3rd row of every G guardian). INFERRED from the recordings (2026-12-02): none of the 9 G
        guardians recorded ever began that row (no .vgx A line for any #2, while their #0 / #1 did; the only event-47 rows
        that began are text AUTOs: G-BT12/019 #2 action 5, DZ-BT06/037 #0 action 22), and the game never
        listed it (090037 #148: the CPU was not asked request 16 for Ice Barrier Dragon #2) -> vgsim starts it unasked,
        before any list, and keeps it out of the waiting-AUTO choice."""
        ab = self.standby[k]["ab"]
        st = getattr(ab, "st", None)
        if getattr(ab, "hard", None) is not None or not st or len(st) != 1:
            return False
        s0 = st[0]
        return not s0.get("costs") and not s0.get("selects") and [e.get("action") for e in s0.get("effects") or []] == [207]

    def _standby_label(self, k):
        s = self.standby[k]
        return f"{self.db[s['cid']].code}#{s['ab'].index}"

    def _start_standby(self, k):
        self._batch_closed = True                           # (filter 140: the next retire starts a new batch)
        s = self.standby.pop(k)
        b = self.battle
        ctx = dict(s["ctx"])
        if b is not None:
            ctx.setdefault("attacker", b.attacker)
            if b.booster is not None:
                ctx.setdefault("boosted", b.attacker)
        f = ip.Frame(s["ab"], s["player"], s["holder"], s["cid"], "auto", ctx)
        f.standby_src = (k, s)                              # (oracle: a declined cost puts it back in the list, interp)
        self.frames.append(f)
        if self.probe is not None:
            self.probe.started(self, f)
        key = (self.db[s["cid"]].code, s["ab"].index)
        self.stats["abilities"][key] = self.stats["abilities"].get(key, 0) + 1
        self.log(f"  [{self.pname(s['player'])}] {self.db[s['cid']].name} #{s['ab'].index} (AUTO)", kind="auto",
                 frame=f, cards=[s["holder"], ctx.get("subject")])

    def _finish_frame(self, f):
        if self.probe is not None:
            self.probe.finished(self, f)
        self.return_looked(f.owner)
        if f.kind == "stride" and not f.ctx.get("cancelled") and not f.ctx.get("unpayable") \
                and f.holder in self.inst and self.zone_of(f.holder) == "gzone":
            if self.inst[f.holder].cid in KALEB_XACCESS and _gf.engine_piece(_gf.KALEB_XACCESS_MARK):
                self.inst[f.holder].face_down = False        # kaleb_xaccess.c: state 5 (FightActStride) skipped; the card turns
                self.log(f"  {self.name(f.holder)}: X-Access (not a Stride)")   # face up and its own row (2798) calls it
                self.fire(KX_EV_ACCESS, f.holder)            # to a front row RC in the step's check timing
            else:
                self.stride(f.owner, f.holder)
        elif f.kind == "stride" and self.phase == "main_start" and self.tp == f.owner:
            back = getattr(self, "_stride_back", {})          # cost declined / not paid: the game opens the Stride select
            # no FREEZE at the cap, strict or not: in 164553 the step closed after 50 returns (#195), no hang. INFERRED a
            # game-side cap (the exe site was not traced, see STRIDE_RETURNS)
            if back.get(self.turn, 0) < STRIDE_RETURNS:       # again (090037 #82-#90: the CPU picked, declined, picked)
                back[self.turn] = back.get(self.turn, 0) + 1  # 50 returns per turn: 20261204-164553 #95-#195 = 51 opens
                self._stride_back = back                      # (50 x pick Ishtar + cost 0x1e, then pass); was 10 (#117 stop)
                self.p[f.owner].strode_turn = f.ctx.get("prev_strode")
                self.phase = "stride_step"
        if f.kind == "order":
            uid = f.holder
            if self.zone_of(uid) == "order_area":
                c = self.card(uid)
                if f.ctx.get("alch_from"):                 # the Alchemagic partner is bound
                    self.move(uid, "bind")
                elif is_set_order(c):                        # every Set order, whatever its category type
                    self._played_order = uid               # (event 143: played from the hand)
                    self.move(uid, "order_zone")
                    self._played_order = None
                elif c.category == 7 and self.arm(uid, f.owner):   # an arms order: armed instead of dropped (17.7.3)
                    pass
                elif "bottom_instead" in f.ctx.get("flags", ()):
                    self.move(uid, "deck_bottom")
                else:
                    self.move(uid, "drop")

    # ------------------------------------------------------------------ legal moves
    def legal_moves(self):
        if self.over or not self.pending:
            return []
        i, kind, ctx = self.pending
        pl = self.p[i]
        if kind.startswith("ab_") or kind == "auto_order":
            return list(ctx["options"])
        if kind == "mulligan":
            hand = sorted(pl.hand)
            return [("mulligan", tuple(c)) for r in range(len(hand) + 1) for c in itertools.combinations(hand, r)]
        if kind == "ride":
            return self._ride_moves(i)
        if kind == "main":
            return self._main_moves(i)
        if kind == "stride":
            return self._stride_moves(i) + [("pass",)]
        if kind == "attack":
            return self._attack_moves(i)
        if kind == "guard":
            return self._guard_moves(i)
        if kind == "trigger":
            return self._trigger_moves(i)
        if kind == "g_assist":
            return [("g_assist", u) for u in ctx["candidates"]] + [("g_assist", None), ("pass",)]
        if kind == "g_remove":
            return [("remove",) + c for c in itertools.combinations(sorted(pl.hand), min(2, len(pl.hand)))]
        raise RuntimeError(kind)

    def card_rule(self, cid, action):
        """The amount of an unconditional CONT of the card with this action (a card rule that works in any zone: 231
        CanRideOnlySpecifyNameGrade3, 343 CannotCallSelfVanguardNameNoSub), or None."""
        key = (cid, action)
        if key not in self._rule_cache:
            hit = None
            for ab in (self.db[cid].abilities if cid in self.db else ()):
                if ab.kind == 1:
                    for st in ab.st[:1]:
                        if not st["conditions"]:
                            hit = next((e.get("amount", 0) for e in st["effects"] if e.get("action") == action), hit)
            self._rule_cache[key] = hit
        return self._rule_cache[key]

    def can_ride(self, i, uid):
        """Card rules on riding: 343 = this card cannot be ridden; 231 = only from a grade 3 card with name part N;
        player status 44 CannotRide (action 77) = no card passing its filter pair."""
        cid = self.inst[uid].cid
        for e in self.p[i].effects:
            if e[0] == "cannot_ride" and (not e[1][0] or ip.filter_ok(self, uid, e[1][0], e[1][1])):
                return False
        cr = self.cont_player(i).get("cannot_ride")
        if cr is not None and (not cr[0] or ip.filter_ok(self, uid, cr[0], cr[1])):
            return False
        ge = self.pstatus(i, "no_ride_grade_ge")            # status CannotRideGradeGE (action 202): grade >= amount
        if ge is not None and self.grade(uid) >= ge[0] and (not ge[1] or ip.filter_ok(self, uid, ge[1], ge[2])):
            return False
        if self.card_rule(cid, 343) is not None:
            return False
        part = self.card_rule(cid, 231)
        if part is not None:
            v = self.vg(i)
            return v is not None and self.grade(v) == 3 and cdb.has_name_part(self.card(v), part, self.parts)
        return True

    def can_call(self, i, uid, normal=False):
        """343 CannotCallSelfVanguardNameNoSub: only with a vanguard that has name part N (to RC or GC)."""
        part = self.card_rule(self.inst[uid].cid, 343)
        if self.flag(uid, "no_normal_call"):               # status 59 CannotNormalCall (action 119) on this card: the exe
            return False                                   # tests it for the main-phase call list AND the guard list (q+0x601)
        if normal and self.rc_call_banned(i, uid):         # author's status 596: the main phase's call list only (bang_e1.c)
            return False
        if normal and (self.card_rule(self.inst[uid].cid, 189) is not None      # statuses 92 CannotNormalCallFromHand /
                       or self.card_rule(self.inst[uid].cid, 389) is not None):  # 215 CannotCallNotThisCardAbility
            return False
        if part is None:
            return True
        v = self.vg(i)
        return v is not None and cdb.has_name_part(self.card(v), part, self.parts)

    def _ride_moves(self, i):
        pl = self.p[i]
        g = self.vg_grade(i)
        if self.pstatus(i, "no_normal_ride") is not None:   # status CannotNormalRide (action 292)
            return [("pass",)]
        moves = [("ride", u) for u in pl.hand if self.card(u).is_unit and self.grade(u) in (g, g + 1)
                 and self.can_ride(i, u) and "no_normal_ride" not in self.cont_flags(u)]
        free = self.pstatus(i, "no_ride_deck_cost")       # status 76: that card rides from the ride deck without the
        if pl.ride_deck:                                   # discard; ride deck: exactly +1, cost discard 1 (6.3.3.2.2)
            for r in pl.ride_deck:
                if self.grade(r) == g + 1 and self.can_ride(i, r):
                    if free is not None and ip.filter_ok(self, r, free[1], free[2]):
                        moves.append(("ride_deck", r, None))
                    moves += [("ride_deck", r, d) for d in pl.hand]
                    sb, eb = self.pstatus(i, "ride_deck_sb"), self.pstatus(i, "ride_deck_eb")   # statuses 74 / 184: SB N or
                    if sb is not None and len(pl.soul) >= (sb[0] or 1):                         # EB N instead of the discard
                        moves.append(("ride_alt", r, "SB", sb[0] or 1))   # (its own move kind: the AIs read ride_deck's
                    if eb is not None and pl.energy >= (eb[0] or 1):
                        moves.append(("ride_alt", r, "EB", eb[0] or 1))   # third field as a card)
        return moves + [("pass",)]

    def _main_moves(self, i):
        if self.main_actions >= MAIN_ACTION_CAP:
            if __import__("os").environ.get("VGSIM_STRICT") == "1":   # the game has no cap: an endless main phase = a freeze
                raise RuntimeError(f"FREEZE: player {i + 1} made {MAIN_ACTION_CAP} main-phase actions on turn {self.turn}")
            return [("end",)]
        pl = self.p[i]
        g = self.vg_grade(i)
        moves = []
        for u in pl.hand:
            c = self.card(u)
            if c.is_unit and self.grade(u) <= g and self.can_call(i, u, normal=True):
                tree = self._card_has_action(c, 277)        # status 146: normal call only to RCs with a Dragontree marker
                moves += [("call", u, pos) for pos in RCS if not self._locked_at(i, pos)
                          and (not tree or pl.markers.get(pos))]
                moves += self.dress_moves(i, u)
            elif c.is_order and c.order_kind != 2 and self._order_ok(i, u):   # every order but Blitz (guard step)
                moves.append(("order", u))
                if c.order_kind == 1:                       # Alchemagic (7.44): + a normal order with a different name
                    moves += [("order", u, b) for b in self._alch_partners(i, u)]   # from the drop / bind zone
        for u in pl.drop:
            if "from_drop" in self.cont_flags(u) and self._order_ok(i, u):
                moves.append(("order", u))
        for u in pl.soul:                                   # status 106 CanPlayFromSoul (action 212, the order's own
            c = self.card(u)                                # unconditional CONT row on this card)
            if c.is_order and c.order_kind != 2 and any(ab.kind == 1 and st["effects"] and not st["conditions"]
                                                        and any(e.get("action") == 212 for e in st["effects"])
                                                        for ab in c.abilities for st in ab.st[:1]) \
                    and self._order_ok(i, u):
                moves.append(("order", u))
        for side, (a, b) in COLUMNS.items():
            if (pl.circles[a] is not None or pl.circles[b] is not None) and not self._locked_at(i, a) \
                    and not self._locked_at(i, b):
                moves.append(("swap", side))
        if self.cont_player(i).get("move_horizontal"):      # status 27 (0x140135980): also within the back row, to and
            for side, (a, b) in HROWS.items():              # from BC (0x1401361c2: position 2 is a destination only
                if (pl.circles[a] is not None or pl.circles[b] is not None) and not self._locked_at(i, a) \
                        and not self._locked_at(i, b):      # with the status; the front RCs' neighbour is the VC)
                    moves.append(("swap", side))
        moves += self._act_moves(i)
        if pl.crest and pl.energy >= CREST_DRAW_COST and not pl.crest_draw_used:
            moves.append(("crest_draw",))         # Energy Generator ACT 1/Turn: [EB7], draw a card
        return moves + [("end",)]

    def _alch_partners(self, i, a):
        """Normal orders player i may Alchemagic on order `a`: from the drop with status 16 AlchemagicAnotherName
        (action 30), from the bind zone with status 164 (action 303); a different card name, its own row playable."""
        pl = self.p[i]
        pool = (pl.drop if self.pstatus(i, "alch_drop") is not None else []) \
            + (pl.bind if self.pstatus(i, "alch_bind") is not None else [])
        out = []
        for b in pool:
            c = self.card(b)
            row = next((x for x in c.abilities if x.kind == 4), None)
            if c.is_order and c.order_kind == 1 and row is not None and c.name != self.card(a).name \
                    and c.name not in [self.card(x).name for x in out] and self._playable(row, i, b):
                out.append(b)
        return out

    def _locked_at(self, i, pos):
        u = self.p[i].circles[pos]
        return u is not None and self.inst[u].locked

    def play_order(self, i, uid, alch=None):
        """Play an order from hand (9.9.2.2.4; a blitz order in the guard step, 10.5.1.2.5): to the order area, its
        kind-4 row resolves as a frame; FightActAbilityPlayOrder sub_1403243a0 events."""
        pl = self.p[i]
        c = self.card(uid)
        ab = next(a for a in list(c.abilities) + hardcoded.for_card(c) if a.kind == 4)
        flags = set(self.cont_flags(uid))
        self.move(uid, "order_area")
        pl.orders_played += 1
        self.hist(i, 2, uid, 0)                         # PlayOrder
        if ab.keyword == 17:
            pl.regalis_used = True
        self.stats["orders"] += 1
        key = (c.code, ab.index)
        self.stats["abilities"][key] = self.stats["abilities"].get(key, 0) + 1
        f = ip.Frame(ab, i, uid, c.id, "order", {"flags": flags})
        pl.last_order_alch = alch is not None             # conditions 54 / 73 ("if it was Alchemagic")
        free = next((x for x in pl.effects if x[0] == "free_order"), None)
        if free is not None or self.card_rule(c.id, 417) is not None:   # statuses 118 NextPlayOrderNotPayCost (used up) /
            f.prepaid = True                                # 233 CanPlayOrderNotPayCost (a card rule of the order)
            if free is not None:
                pl.effects.remove(free)
        if alch is not None:                                # 7.44: order B's cost and text are added after A's: its row
            cb_ = self.card(alch)                           # resolves as a second frame, right after A's
            f.ctx["alch"] = True
            fb = ip.Frame(next(x for x in cb_.abilities if x.kind == 4), i, alch, cb_.id, "order",
                          {"flags": set(), "alch": True, "alch_from": self.zone_of(alch)})
            self.move(alch, "order_area")
            self.hist(i, 4, uid, 0)                         # Alchemagic
            self.frames.append(fb)
        self.log(f"{self.pname(i)} plays {'blitz ' if c.order_kind == 2 else ''}order {c.short()}"
                 + (f" with Alchemagic: {self.card(alch).short()}" if alch is not None else ""), kind="order",
                 frame=f, cards=[uid])
        self.frames.append(f)
        self.fire(72, uid, player=i)                    # FightActAbilityPlayOrder sub_1403243a0: you play an order,
        if self.tp == i:                                # 349 during your turn, 98 / 236 a normal order (order kind
            self.fire(349, uid, player=i)               # 1; 236 with the trigger's grade compare)
        if c.order_kind == 1:
            self.fire(98, uid, player=i)
            self.fire(236, uid, player=i)
        if c.order_kind == 2 and self.battle is not None:   # a blitz order: a type-2 record in the battle history
            self.battle.blitz.append((i, uid))              # (sub_1400c7c80 -> game+0x6b0+0xd28, condition 221)
        if self.probe is not None:
            self.probe.started(self, f)

    def _order_ok(self, i, u):
        c = self.card(u)
        pl = self.p[i]
        lim = self.pstatus(i, "order_limit")                         # order limit 1 per turn (9.9.2.3), status 117
        extra_arms = c.category == 7 and self.pstatus(i, "arms_limit") is not None   # status 57 PlayEquipmentOrderNum
        more = sum(e[1][0] for e in pl.effects if e[0] == "play_order")   # status 9 PlayOrder (action 123): + amount more
        if (pl.orders_played >= max(1, lim[0] if lim else 1) + more and not extra_arms) or c.grade > self.vg_grade(i):
            return False                                    # shortcut: any number of extra Arms, not `amount`
        sr = self.pstatus(i, "set_race_only")               # ours, action 491: no set orders without race `amount`
        if sr is not None and c.order_kind == 3 and (sr[0] or 77) not in c.races \
                and not any(e.get("action") == 491 for ab in c.abilities for st in ab.st for e in st["effects"]):
            return False                                    # (0 = 77; the granting card excepted)
        if self.pstatus(i, "only_tt_regalis") is not None and c.name != "Trick & Treat!" \
                and not any(a.keyword == 17 for a in c.abilities):   # status 148: only "Trick & Treat!" or Regalis Pieces
            return False
        if self.pstatus(i, "only_codex") is not None and c.category != 0x15:   # status 173: only Codex orders
            return False
        if self.pstatus(i, "no_orders") is not None or self._cannot_play(u):   # statuses CannotPlayOrder (344) /
            return False                                                       # CannotPlay (191, this card)
        rows = [a for a in list(c.abilities) + hardcoded.for_card(c) if a.kind == 4]
        if not rows:
            return False
        pf = getattr(getattr(rows[0], "hard", None), "playable", None)   # a hand-written order's own play check
        if pf is not None:
            return pf(self, i, u)
        if any(a.keyword == 17 for a in rows) and pl.regalis_used:   # Regalis Piece: once per fight (14.56)
            return False
        return self._playable(rows[0], i, u)

    def _playable(self, ab, i, u):
        """Step-0 conditions true and step-0 costs payable (an ACT / order can be played)."""
        if not ab.st:
            return True
        f = ip.Frame(ab, i, u, self.inst[u].cid, "check")
        st = ab.st[0]
        if not ip.conditions_ok(self, f, st["conditions"]):
            return False
        if ip.hyakko_free(self, f):                        # gc1.c 953: the cost is [0]
            return True
        return all(ip.cost_payable(self, f, e) for e in st["costs"] if ip.entry_cond_ok(self, f, e))

    def _act_moves(self, i):
        pl = self.p[i]
        out = []
        holders = [u for u in pl.circles.values() if u is not None] + pl.hand + pl.drop + pl.soul + pl.order_zone             + pl.bind                                     # {ACT}{Soul} (Dimension Creeper), {ACT}{Order Zone}, ...
        for u in holders:
            ins = self.inst[u]
            if ins.locked:
                continue
            for ab, giver in self.abilities_of(u):
                if ab.kind != 3 and not (ab.kind == 0 and self._act_row(giver, ab.index)):
                    continue
                why = None
                blocked = self.pstatus(i, "no_act_card")       # status 212: the ACTs of card `amount` cannot be activated
                if blocked is not None and blocked[0] == giver:
                    continue
                if not self._zone_ok(ab, u):
                    why = "not in its zone"
                elif self.lost_ability(i, giver, ab.index):
                    why = "lost this ability"
                elif not self._gates_ok(ab, i, u):
                    why = "gate (Limit Break / vanguard)"
                elif ab.flags & 1 and (giver, ab.index) in ins.once:
                    why = "1/Turn used"
                elif self._playable(ab, i, u):
                    out.append(("act", u, giver, ab.index))
                else:
                    why = "condition or cost not met"
                if self.probe is not None:
                    self.probe.act_seen(self, ab, giver, u, why)
        return out

    def _attack_moves(self, i):
        pl, op = self.p[i], self.p[1 - i]
        targets = [c for c in FRONT if op.circles[c] is not None and not self.inst[op.circles[c]].locked]
        moves = []
        for a in CIRCLES:
            u = pl.circles[a]
            if u is None or self.inst[u].rested or self.inst[u].locked:
                continue
            flags = self.cont_flags(u)
            if "cant_attack" in flags or self.has_status(u, "cant_attack"):
                continue
            only_vc = False
            if a in BACK and "back_attack" not in flags:
                ge = [x[1] for x in flags if isinstance(x, tuple) and x[0] == "back_atk_vg_ge"]   # status 78 (action 158):
                ov = op.circles["VC"]                         # from the back row, a vanguard of grade >= N only
                bc = a == "BC" and "bc_atk_vg" in flags       # status 180 (action 330): from BC, a vanguard (INFERRED: the name)
                if ov is None or not (bc or (ge and self.grade(ov) >= min(ge))):
                    continue
                only_vc = True
            can_boost = False
            if a in FRONT:
                bu = pl.circles[BEHIND[a]]
                can_boost = bu is not None and not self.inst[bu].rested and not self.inst[bu].locked \
                    and self.has_skill(bu, cdb.SK_BOOST) and "no_boost_me" not in flags \
                    and not self.flag(bu, "cannot_boost")         # status CannotBoost (action 63)
            back = []                                         # statuses 36 / 61: the opponent's back row rear-guards, or the
            if "atk_any_back" in flags:                       # one in this unit's column (the exe's column test 0x140126260
                back = list(BACK)                             # pairs your left column with the opponent's right)
            elif "atk_col_back" in flags:
                want = {"L": "R", "R": "L", "C": "C"}[ip.COLUMN[a]]
                back = [c for c in BACK if ip.COLUMN[c] == want]
            back = [c for c in back if op.circles[c] is not None and not self.inst[op.circles[c]].locked]
            multi = ("multi" in flags or self.flag(u, "all_units")) and (targets or back)
            tlist = ["ALL"] if multi else targets + back
            g_me = self.grade(u)
            tlist = [t for t in tlist if t == "ALL" or not (                # statuses 79 CannotAttacked / 75
                "cant_be_attacked" in (tf := set(self.cont_flags(op.circles[t]))
                                       | {s_[0] for s_ in self.inst[op.circles[t]].status}) or (a != "VC" and any(
                    isinstance(x, tuple) and x[0] == "no_atk_rg_le" and g_me <= x[1] for x in tf)))]
            if self.flag(u, "cant_attack_vg"):                 # status CannotAttackVanguard (action 79)
                tlist = [t for t in tlist if t not in ("VC", "ALL")]
            if "no_attack_rg" in flags:
                tlist = [t for t in tlist if t in ("VC", "ALL")]
            n254 = max((s_[0][1] for s_ in self.inst[u].status if isinstance(s_[0], tuple) and s_[0][0] == "vc_and_rcs"),
                       default=0)                       # status 128 (action 254): the attacker CHOOSES up to n RCs too
            rc_opts = [c for c in RCS if op.circles[c] is not None and not self.inst[op.circles[c]].locked]
            for t in tlist:
                if only_vc and t != "VC":
                    continue
                moves.append(("attack", a, t, False))
                if can_boost:
                    moves.append(("attack", a, t, True))
                if t == "VC" and n254:                  # 163818 #133: the answer named BL + VC (the chooser's pick, not
                    for k in range(1, min(n254, len(rc_opts)) + 1):   # front row first): explicit picks as a 5th field
                        for rcs in itertools.combinations(rc_opts, k):
                            moves.append(("attack", a, t, False, rcs))
                            if can_boost:
                                moves.append(("attack", a, t, True, rcs))
        return moves + [("end",)]

    def _also_battled(self, i, attacker, apos, tpos):
        """The opponent's units an attack on `tpos` also battles, put in front of the chosen target (as our engine's
        attack-result hook 0x140141060 does): status 20 AllBattleVerticalUnit (action 36), ours 498 (action 450) and 513
        (action 501). Units that cannot be attacked are skipped (0x140118ca0)."""
        op = self.p[1 - i]
        extra = []
        if "column_battle" in self.cont_flags(attacker):
            # shortcut: the column is the chosen target's; upgrade when a card must pick a column whose front is empty
            extra.append(BEHIND.get(tpos) or next((fr for fr, bk in BEHIND.items() if bk == tpos), None))
        if tpos == "VC":                                    # 450: the RC this unit also battles when it attacks a vanguard
            extra += [st[0][1] for st in self.inst[attacker].status if isinstance(st[0], tuple) and st[0][0] == "also_rc"]
        multi = ip.engine_at_least(138) and self.turn_slot.get((i, 3)) == (self.turn, attacker)   # action 909 slot 3 (Knuckle Buster)
        if apos == "VC" and (ip.filter_ok(self, attacker, 2, 230) or multi):   # 501: every attack of a "Superbia" vanguard / slot 3
            extra += [c for c in RCS if op.circles[c] is not None and self.has_status(op.circles[c], "also_battled")]
        out = []
        for c in dict.fromkeys(extra):
            u = op.circles.get(c) if c else None
            if c != tpos and u is not None and not self.inst[u].locked and not self.flag(u, "cant_be_attacked"):
                out.append((c, u))
        return out

    def _guard_moves(self, i):
        pl = self.p[i]
        b = self.battle
        tg = [(p, u) for p, u in b.targets if self.inst.get(u) is not None and self.pos_of(u) == p]
        multi = len(tg) > 1
        moves = []
        no_call = getattr(b, "no_gc_call", False)
        g_ge = self.pstatus(i, "guard_grade_ge")            # statuses 74 / 144 / 140 on the guarding player
        no_sent, no_norm = self.pstatus(i, "no_g_sentinel"), self.pstatus(i, "no_g_normal")
        no_grades = {x for e in pl.effects if e[0] == "no_gc_grades" for x in e[1]}             | self.cont_player(i).get("no_gc_grades", set())   # actions 101 / 281 (effect), 281 (CONT, status 0x96)
        for u in pl.hand:
            if no_call or self.card(u).grade in no_grades:
                continue
            c = self.card(u)
            if self.pstatus(i, "no_g_trigger") is not None and c.trigger_kind:   # status 70 (action 147)
                continue
            if (g_ge is not None and c.grade >= g_ge[0]) or (no_sent is not None and c.sentinel) \
                    or (no_norm is not None and c.type == cdb.T_UNIT):
                continue
            if self.reg == cdb.VINTAGE and not self.vintage_new and c.grade > self.vg_grade(i):
                continue            # guard_candidates_reg 0x14012b41a: Vintage fights keep the old grade <= vanguard rule
            if self.card(u).is_unit and self.can_call(i, u) or (not c.is_unit and self.gc_order(c)):
                moves += [("guard", u, p) for p, _ in tg] if multi else [("guard", u)]
        limit = self.guard_min(i)
        if limit > 1:                                       # status 22: hand guardians only two or more at the same time
            called = getattr(b, "hand_guards", {}).get(i, 0)
            if called == 0 and len({m[1] for m in moves if m[0] == "guard"}) < limit:
                moves = [m for m in moves if m[0] != "guard"]
            elif 0 < called < limit:
                return [m for m in moves if m[0] == "guard"] or [("done",)]
        diff = self.guard_diff(i)
        gs = getattr(b, "hand_guard_cards", {}).get(i, [])
        if diff > 1 and len(gs) < diff and not any(self.card(u).sentinel for u in gs):
            # status 161 (guard confirm 0x14016bfc1): without a Sentinel among them, the cards called from hand must be
            # N or more, of N or more different grades. vgsim calls one at a time: each of the first N has a new grade
            seen = {self.grade(u) for u in gs}
            ok = [m for m in moves if m[0] == "guard" and (self.card(m[1]).sentinel or self.grade(m[1]) not in seen)]
            reach = len(seen | {self.grade(m[1]) for m in ok}) >= diff or any(self.card(m[1]).sentinel for m in ok)
            moves = [m for m in moves if m[0] != "guard"] + (ok if reach else [])
            if gs and ok:
                return ok
        for pos in RCS:                                     # front row; the back row with status 26 (action 54)
            u = pl.circles[pos]
            if pos not in FRONT and (u is None or not self.flag(u, "back_intercept")):
                continue
            if u is not None and u not in b.target_uids() and not self.inst[u].locked \
                    and self.has_skill(u, cdb.SK_INTERCEPT) and not self.has_status(u, "cant_intercept")                     and "cant_intercept" not in self.cont_flags(u):
                moves += [("intercept", pos, p) for p, _ in tg] if multi else [("intercept", pos)]
        if self.pstatus(i, "no_blitz") is None:             # 10.5.1.2.5: a blitz order from hand (order limit, grade)
            moves += [("blitz", u) for u in pl.hand if self.card(u).is_order and self.card(u).order_kind == 2
                      and self._order_ok(i, u)]
        if i in self.gguard_pick and self.gguard_available(i):   # DD2_GGUARD_PICK: the first face-down copy of each G
            seen = set()                                    # guardian joins the guard pick (gunit_first_face_down)
            for u in pl.gzone:
                c = self.card(u)
                if self.inst[u].face_down and c.id not in seen and not any(a.kind == 8 for a in c.abilities):
                    seen.add(c.id)
                    moves.append(("gguard", u))
        return moves + [("done",)]

    def _trigger_moves(self, i):
        t = self.trig
        c = self.card(t.uid)
        units = self.units(i)
        k = c.trigger_kind
        if k == cdb.TR_CRIT:
            return [("trigger", a, b) for a in units for b in units]
        if k == cdb.TR_STAND:                               # the game's stand pick = a rear-guard, NULL with none
            rgs = [u for u in units if self.pos_of(u) in RCS] or [None]   # (request 14: 225644 #73, 002627 #16)
            return [("trigger", a, b) for a in rgs for b in units]
        if k == cdb.TR_HEAL:
            pl, op = self.p[i], self.p[1 - i]
            heal = pl.damage if pl.damage and len(pl.damage) >= len(op.damage) else [None]
            return [("trigger", h, b) for h in heal for b in units]
        return [("trigger", None, b) for b in units]          # draw, over

    # ------------------------------------------------------------------ apply
    def apply(self, move):
        if self.over:
            raise RuntimeError("fight is over")
        i, kind, ctx = self.pending
        self.stats["decisions"] += 1
        if self.moves is not None:
            rec = {"i": len(self.trace), "p": i, "k": kind, "m": move}
            note = getattr(self, "ai_note", None)
            if note:
                rec["ai"] = note           # the deciding player's reasons (lua_ai: hooks, candidates, weights)
            self.moves.append(rec)
        self.ai_note = None
        self.pending = None
        self._cc = None
        if kind.startswith("ab_"):
            ctx["frame"].answer = tuple(move)
        else:
            getattr(self, "_do_" + kind)(i, move, ctx)
        self._run()

    def _do_auto_order(self, i, move, ctx):
        """The player chose which of their waiting AUTO abilities resolves next (11.9.3)."""
        self._start_standby(move[1])
        # the pick is the request 16 answer = "use it" (interp: no 2nd "optional" yes/no); an oracle "none" (no_relist:
        # each started only to be declined) is no pick
        self.frames[-1].from_list = not getattr(self, "no_relist", False)

    def _do_mulligan(self, i, move, ctx):
        back = list(move[1])
        pl = self.p[i]
        for u in back:
            if u not in pl.hand:
                raise ValueError("mulligan card not in hand")
            self.move(u, "deck_bottom")
        self.draw(i, len(back))
        if back:
            self.shuffle(i)
        self.log(f"{self.pname(i)} mulligans {len(back)} card(s)")
        if i == self.first:
            self.pending = (1 - i, "mulligan", None)
        else:
            self.phase = "turn_start"

    def _do_ride(self, i, move, ctx):
        old = self.vg(i)
        self.phase = "stride_step"
        if move[0] == "pass":
            self.log(f"{self.pname(i)} does not ride")
            return
        persona = False
        if move[0] == "ride_deck" and move[2] is None:     # status 76 NotPayRideDeckCost: no discard
            new = move[1]
            self.log(f"{self.pname(i)} rides {self.card(new).short()} from the ride deck without the cost")
        elif move[0] == "ride_alt":                         # statuses 74 / 184: SB N / EB N instead of the discard
            new, how, n = move[1], move[2], move[3]
            if how == "SB":
                self.soul_blast(i, n)
            else:
                self.p[i].energy -= n
            self.log(f"{self.pname(i)} pays {how} {n} and rides {self.card(new).short()} from the ride deck")
        elif move[0] == "ride_deck":
            new, discard = move[1], move[2]
            self.move(discard, "drop")
            self.log(f"{self.pname(i)} discards {self.name(discard)} and rides {self.card(new).short()} "
                     f"from the ride deck")
            self.fire(hardcoded.EV_RIDE_DECK_DISCARD, discard)
            if self.card(new).grade == 3:                  # FightActPhaseUseRideDeck vf38 0x1400dcc10, per card of the
                self.fire(272, discard)                     # cost now in the drop: 272 (riding a grade 3), then 284
            self.fire(284, discard)
        else:
            new = move[1]
            oc, nc = self.card(old), self.card(new)
            persona = self._persona_by_ride(old, new)          # 6.3.8: normal ride from hand
            self.log(f"{self.pname(i)} rides {nc.short()}" + (" (PERSONA RIDE)" if persona else ""))
        self.phase = "ride"
        self._place_vg(i, new, old)
        self.phase = "stride_step"
        if persona:
            self.persona_ride(i)

    # ------------------------------------------------------------------ Stride Step (6.5, 6.6, 9.8)
    def can_stride(self, i):
        """Rule 6.6.2: both vanguards grade 3 or greater, or yours was at the beginning of the turn; stride is restricted
        in this format (18.6) unless an effect gives "you can perform Stride" (action 201, player status CanStride)."""
        if self.pstatus(i, "can_stride") is None and not (G_IN_VINTAGE and self.reg == cdb.VINTAGE):
            return False
        if self.pstatus(i, "no_stride") is not None:        # status 167 CannotStride (action 311)
            return False
        v, o = self.vg(i), self.vg(1 - i)
        pl = self.p[i]
        early = pl.ride_start_grade_turn == self.turn and pl.ride_start_grade >= 3
        return early or (v is not None and o is not None and self.grade(v) >= 3 and self.grade(o) >= 3)

    def sebreeze_board(self, i):
        """G test engine gunits.c E22 (G-FC03/049 Sebreeze): your vanguard grade 3, the opponent's grade 2, no face-up G zone
        card, condition 1081 (no unit placed on the opponent's VC in their preceding ride phase). shortcut: hard-coded board,
        as the engine (the row's own conditions are not read)."""
        v, o = self.vg(i), self.vg(1 - i)
        return (ip.g_test() and self.reg == cdb.VINTAGE and v is not None and o is not None and self.grade(v) == 3
                and self.grade(o) == 2 and not any(not self.inst[u].face_down for u in self.p[i].gzone)
                and self.ride_vc_turn.get(1 - i, -100) != self.turn - 1)

    def _stride_moves(self, i):
        pl = self.p[i]
        if pl.strode_turn == self.turn:
            return []
        out = []
        if not self.can_stride(i):                          # E22: a second kind-8 row Strides on the Sebreeze board (its cost)
            if self.pstatus(i, "no_stride") is None and self.sebreeze_board(i):
                out = [("stride", u, 1) for u in pl.gzone
                       if self.inst[u].face_down and sum(a.kind == 8 for a in self.card(u).abilities) >= 2]
            return out
        for u in pl.gzone:
            if self.inst[u].face_down and any(a.kind == 8 for a in self.card(u).abilities) and not self._ult_withheld(i, u) \
                    and self._stride_kind_ok(u):
                out.append(("stride", u))
        return out

    def _stride_kind_ok(self, u):
        """FightActStride state 0 (0x1400f5607): a card that is not a G unit (0x140119440(card, 4)) ends the Stride; gunits.c
        answers yes for Neon Gyze (26400) there (GYZE_MARK)"""
        c = self.card(u)
        return c.type == cdb.T_G or (self.inst[u].cid == NEON_GYZE and _gf.engine_piece(_gf.GYZE_MARK))

    def _ult_withheld(self, i, u):
        """gunits.c GU_ULTIMATE (G test, Ultimate Stride, G-BT13/001 / 002): the card's first kind-8 row whose step-0 condition 0 is
        kind 7 on 0x470002 (face-up G zone cards) >= N is not offered with fewer face-up G zone cards (the exe reads no other
        kind-8 condition)."""
        if not ip.g_test():
            return False
        ab = next((a for a in self.card(u).abilities if a.kind == 8), None)
        c = (ab.st[0].get("conditions") or [None])[0] if ab is not None and ab.st else None
        if c and c.get("kind") == 1096:                    # g-text-only 2026-12-07: Gyze (gunits.c gu_gyze_ready)
            return not (_gf.engine_piece(_gf.GYZE_MARK) and _gf.engine_piece(_gf.GYZE_COND_MARK)
                        and _gf.engine_piece(_gf.GYZE_LIST_MARK) and self.gyze_ready(i))
            #   (vt135, user game: the exe's G zone card query (matcher 0x14011ce50) never returns the normal unit Neon Gyze;
            #   gunits.c adds it after the query, GYZE_LIST_MARK)
            #   user game 2026-12-08: the exe's Stride list filter (0x1401289eb) asks the row's can-activate, which reads step-0
            #   conditions (FightTableAbility vf 0x98 -> vf 0xE8); until gc1.c answered 1096 it was false -> never offered
        if not c or c.get("kind") != 7 or c.get("zone") != 0x470002 or c.get("count_compare") != 1 or c.get("count", 0) < 1:
            return False
        return sum(1 for x in self.p[i].gzone if not self.inst[x].face_down) < c["count"]

    def _heartblaze_row(self, i, ab):
        """engine v10.2 costs_payable_hook (vgdd2_engine.c hb_layout / hb_set / hb_payable): a Stride step 0 in the Heartblaze
        layout [marker 0x10012, discard (18 / 0), remove card 8818 from 0x3300F1 (18 / 1)] becomes the plain discard while the
        player has no Heartblaze in hand / drop or a clan-less vanguard (every G unit on I: carries it, 2026-12-01). The
        engine's P2 offer (gc1_p2_stride_cost) sees that plain layout on its next call, so vgsim applies this first."""
        cs = ab.st[0]["costs"] if ab.st else []
        if not (len(cs) == 3 and cs[0].get("cost") == 0x10012 and cs[1].get("cond_kind") == 18 and not cs[1].get("cond_count")
                and cs[2].get("cost") == 0x10021 and cs[2].get("zone") == 0x3300F1 and cs[2].get("filter_value") == 8818
                and cs[2].get("cond_kind") == 18 and cs[2].get("cond_count") == 1):
            return ab
        hb = self.db.get(8818)
        v = self.vg(i)
        payable = hb is not None and v is not None and self.card(v).clan != 0 and any(
            self.card(x).name == hb.name for x in self.p[i].hand + self.p[i].drop)
        if payable:
            return ab
        ab = copy.copy(ab)
        ab.st = [dict(ab.st[0], costs=[dict(cs[1], cond_kind=0, cond_count=0)])] + list(ab.st[1:])
        ab.hb_plain = True                                 # the plain Heartblaze layout (P2 reads it, _alt_stride_row)
        return ab

    def _alt_stride_row(self, i, u, ab):
        """gc1.c g-gaps P2 (G test): while a 1972 CONT (status 623) of player i is active and its G-unit pair (0 = any) matches
        u, a Stride row whose step 0 holds ONE plain cost entry gets the game's alternative-cost layout [marker 0x10012, the
        discard (entry condition 18 count 0), the offering card's hidden row step 0 cost 0 (18 count 1)]: the cost-option path
        of interp.run then offers paying it instead of the discard. shortcut: the first matching offer only (as the engine)."""
        if not ip.g_test() or not ab.st or len(ab.st[0]["costs"]) != 1 or ab.st[0]["costs"][0].get("cond_kind", 0):
            return ab
        if getattr(ab, "hb_plain", False) and not _gf.engine_piece(_gf.P2_HB_MARK):   # card-fixer 2026-12-05: up to vt107 the
            return ab                                      # engine skipped Heartblaze-layout rows (Chronojet Z never offered)
        if not _gf.engine_piece(_gf.P2_TABLE_MARK):        # user game 2026-12-07 (vt125): the offer's ability object was never
            return ab                                      # usable in game (no cost prompt); fixed by the ability-table fallback
        for holder, idx, ty, val in self.cont_player(i).get("alt_stride", []):
            rows = self.card(holder).abilities if holder in self.inst else []
            if not 0 <= idx < len(rows) or not rows[idx].st or not rows[idx].st[0]["costs"]:
                continue
            if ty == 15:                                    # record filter 15 = HAS the name part (as 594); select filter 15 is
                if not cdb.has_name_part(self.card(u), val, self.parts):   # "without" (filter_ok). 1 / 8 are the same in both
                    continue                                # tables (record_filter_pairs 0x1400b1e20 cases 1 / 8: name / keyword)
            elif ty and not ip.filter_ok(self, u, ty, val):
                continue
            cid = self.inst[u].cid
            disc = dict(ab.st[0]["costs"][0], cond_kind=18, cond_count=0)
            alt = dict(rows[idx].st[0]["costs"][0], cond_kind=18, cond_count=1, card=cid)
            if _gf.engine_piece(_gf.P2_OWNER_KEY_MARK):    # g-gaps-9 fix: owner key (ability +4, step +8) = the Stride row's; vt99
                alt.update(ability=disc.get("ability", 0), step=disc.get("step", 0))   # keeps the hidden row's (interp.run)
            ab = copy.copy(ab)
            ab.st = [dict(ab.st[0], costs=[{"card": cid, "cost": 0x10012}, disc, alt])] + list(ab.st[1:])
            return ab
        return ab

    def _do_stride(self, i, move, ctx):
        cont = self.cont_player(i).get("free_stride") if move[0] == "stride" else None   # a CONT's 168 (Tirua G-TD14/003 #1,
        #   Gaoield G-EB03/019 #1), read in the stride step as the exe's cost check is; it sits in the same status list and every
        #   CONT pass rebuilds it, so it is never used up. shortcut: one CONT 168 per player (pflags keeps the last), fine while
        #   no two such CONTs meet
        if move[0] != "stride":
            self.phase = "main_start"
            return
        #   a Stride resolves inside the Stride step (game+0x33e0 == 3, so 117 / 341 fire on the placement: G-BT14/001 Neon Gyze
        #   #5); the next _phase_stride_step finds strode_turn == turn and moves on to main_start (2026-12-08)
        u = move[1]
        nth = move[2] if len(move) > 2 else 0               # E22: the n-th kind-8 row (0x140115710(card, 8, n))
        ab = [a for a in self.card(u).abilities if a.kind == 8][nth]
        ab = self._alt_stride_row(i, u, self._heartblaze_row(i, ab))
        prev_strode = getattr(self.p[i], "strode_turn", None)
        self.p[i].strode_turn = self.turn
        f = ip.Frame(ab, i, u, self.inst[u].cid, "stride")
        f.ctx["prev_strode"] = prev_strode
        piece = _gf.engine_piece(_gf.FS_CARD_MARK)

        def matches(st):                                    # (amount, replace, replace_value)
            return not st[1] or (piece and ip.filter_ok(self, u, st[1], st[2], record=True))
        free = any(x[0] == "free_stride" and matches(x[1]) for x in self.p[i].effects) or (cont is not None and matches(cont))
        #   the exe asks status 168 with NO card (0x140112a30(.., 0xA8, NULL, 1) at 0x1402df2ea / 0x140322d75 / 0x1401465f3 /
        #   0x14012b373): a status that kept the effect's filter (replace / replace_value) never matches, the cost is paid (user
        #   2026-12-07, G-BT13/073 High Flame "Overlord"); gc1.c FS_CARD_MARK passes the striding G unit there (record_filter_pairs)
        if free:                                            # status 168 CanNextStrideWithoutPayingCost (action 312): this
            self.p[i].effects[:] = [x for x in self.p[i].effects if x[0] != "free_stride"]   # stride pays nothing; the use-up
            #                                                 0x140112c50(list, 0xA8) deletes every 168, not only the matching one
            f.prepaid = True
            self.hist(i, 72, u, 0)                          # NotPayStrideCost
        self.log(f"{self.pname(i)} plays the stride skill of {self.card(u).short()}"
                 + (" without paying its cost" if free else ""), frame=f, cards=[u])
        self.frames.append(f)
        if self.probe is not None:                          # like AUTO / ACT / order frames (hunt reports read "started")
            self.probe.started(self, f)

    def stride(self, i, g):
        """6.5.1: the G unit goes face up on VC in the vanguard's orientation; the vanguard becomes its heart (pos = the G
        unit); the G unit gets the heart's card name and power (G power -N-1 = + N). History 69 Stride; the VC-placed
        events of vanguard_placed_events with ride = 0."""
        pl = self.p[i]
        v = pl.circles["VC"]
        if v is None or g not in self.inst:
            return
        rested = self.inst[v].rested
        self._remove_from_zones(g)
        ins = self.inst[g]
        ins.reset()
        old_hearts = [h for h in pl.heart if self.inst[h].pos == v]
        pl.circles["VC"] = None
        self.inst[v].zone, self.inst[v].pos = None, None
        self.inst[v].rested = False
        pl.heart.append(v)
        self.inst[v].zone, self.inst[v].pos = "heart", g
        for h in old_hearts:
            self.inst[h].pos = g
        pl.heart_pick = None
        pl.legion_hearted = None
        if pl.legion and (ip.g_test() or ip.engine_at_least(200)):   # ours gunits.c (2026-11-19, CR 10.27.4 / 10.27.5.1): stride onto a
            mates = list(pl.legion)                         # vanguard in Legion = leader AND mate are hearts; the G unit takes
            for m in mates:                                 # the name / power of the chosen one (by rule: the higher original
                pl.heart.append(m)                          # power, a tie = the leader; shortcut: no prompt, as the engine)
                self.inst[m].zone, self.inst[m].pos = "heart", g
            pl.legion = []
            pl.legion_hearted = (v, mates)
            pl.heart_pick = max(mates, key=lambda m: self.card(m).power) if any(self.card(m).power > self.card(v).power
                                                                                for m in mates) else v
        pl.circles["VC"] = g
        ins.zone, ins.pos, ins.rested = "circle", "VC", rested
        self._cc = None
        self.hist(i, 69, g)                                 # Stride
        self.log(f"  {self.pname(i)} strides {self.card(g).short()} (heart {self.card(v).short()})")
        self._attach_rule()                                 # the heart is no vanguard (13.12)
        self._vc_placed_events(i, g, None, "gzone")         # stride_act_update 0x1400f59bb: ride = 0 (1, 42, 119, 230 ...)
        if self.card(g).type == cdb.T_G:                    # FightActStride 0x1400f5550: a G unit strode -> 186 / 300 (gunits.c lets
            #                                                 Neon Gyze through state 0 only; state 3 still asks the real kind)
            self.fire(186, g, player=i)
            self.fire(300, g, player=i)

    def gguard_available(self, i):
        """gunits.c gb_available: both vanguards grade 3+, a face-down G zone card without a Stride row (a G guardian), and 3
        or less face-up G zone cards (0x1401184f0 face up; 0x140115710(card, 8) = has a kind-8 row)."""
        v, o = self.vg(i), self.vg(1 - i)
        if v is None or o is None or self.grade(v) < 3 or self.grade(o) < 3:
            return False
        gz = self.p[i].gzone
        guardian = lambda u: not any(a.kind == 8 for a in self.card(u).abilities)   # no Stride row = a G guardian
        up = sum(1 for u in gz if not self.inst[u].face_down and guardian(u))   # CR 4.45 10.5.1.2.3: face-up G GUARDIANS
        down = sum(1 for u in gz if self.inst[u].face_down and guardian(u))
        return down > 0 and up <= 3

    def heart_pick_by_player(self, i):
        """gunits.c (2026-12-04): player i chooses the Legion heart (the hidden 1948 row works) = a human (not in cpu_players) and
        the modelled DLL has the card-list hook; else the rule pick (gu_lg_hearts: higher original power, tie = the leader)"""
        return i not in getattr(self, "cpu_players", ()) and _gf.engine_piece(_gf.HEART_PICK_MARK)

    def heart_of(self, g):
        pl = self.p[self.inst[g].owner]
        hs = [h for h in pl.heart if self.inst[h].pos == g and self.card(h).type != cdb.T_G]
        pick = getattr(pl, "heart_pick", None)
        return pick if pick in hs else (hs[0] if hs else None)   # the chosen heart (Stride onto Legion), else the only one

    def _stride_end(self, i):
        """End of turn: the G unit returns to the G zone face up, its heart becomes the vanguard again."""
        pl = self.p[i]
        g = pl.circles["VC"]
        if g is None or self.card(g).type != cdb.T_G:
            return
        if self.inst[g].cid == GYZE and _gf.engine_piece(_gf.T1B_MARK):   # gc1.c: Gyze's Unstride act is killed in state 0
            self.log(f"  {self.pname(i)}'s {self.card(g).short()} does not return to the G zone")
            return
        hearts = [h for h in pl.heart if self.inst[h].pos == g]
        if not hearts:
            return
        rested = self.inst[g].rested
        pl.circles["VC"] = None
        self.inst[g].zone, self.inst[g].pos = None, None
        pl.gzone.append(g)
        self.inst[g].reset()
        self.inst[g].zone, self.inst[g].face_down = "gzone", False
        lh = getattr(pl, "legion_hearted", None)
        lh = lh if lh is not None and lh[0] in hearts else None
        h = lh[0] if lh is not None else next((x for x in hearts if self.card(x).type != cdb.T_G), hearts[0])
        for x in hearts:
            pl.heart.remove(x)
            self.inst[x].zone, self.inst[x].pos = None, None
            if lh is not None and x in lh[1]:               # the Legion mate: a vanguard in Legion again with the leader (CR
                pl.legion.append(x)                         # 10.27.4: not "performs Legion", so no 483 / 908)
                self.inst[x].zone = "legion"
            elif x != h:
                pl.gzone.append(x)
                self.inst[x].zone, self.inst[x].face_down = "gzone", False
        pl.circles["VC"] = h
        self.inst[h].zone, self.inst[h].pos, self.inst[h].rested = "circle", "VC", rested
        pl.heart_pick = pl.legion_hearted = None
        self._cc = None
        self.log(f"  {self.pname(i)}'s {self.card(g).short()} returns to the G zone")
        if ip.g_test():                                     # gc1.c gfix E3: event 1955 = this card put into the G zone from VC
            self.fire(1955, g)
            self.fire(1967, g)                              # g-gaps-9: + 1967 into the G zone face up (same unstride hook)

    def _persona_by_ride(self, old, new):
        """A normal ride from hand is a persona ride (6.3.8) when both have Persona Ride and share a name; the old
        vanguard's names count those status 119 / 84 RidedTreatSpecifyCard give it (actions 236 / 166: "regarded as
        <card> when rode upon"), and status 51 PersonaRideFromHand_NR_AN (action 92, optional filter in replace /
        replace_value) makes a ride by a unit with another name a persona ride too."""
        oc, nc = self.card(old), self.card(new)
        if not nc.persona:
            return False
        names = self.names(old) | {self.db[fl[1]].name for fl in self.cont_flags(old)
                                   if isinstance(fl, tuple) and fl[0] == "rode_regard" and fl[1] in self.db}
        if oc.persona and nc.name in names:
            return True
        for fl in self.cont_flags(old):
            if isinstance(fl, tuple) and fl[0] == "persona_any" and nc.name not in names:
                return not fl[1] or ip.filter_ok(self, new, fl[1], fl[2])
        return False

    def _do_g_assist(self, i, move, ctx):
        if move[0] == "pass":
            return
        uid = move[1]
        self.stats["g_assists"] += 1
        if uid is not None:
            self.move(uid, "hand")
            self.pending = (i, "g_remove", {"taken": uid})
        self.shuffle(i)
        self.log(f"{self.pname(i)} G assist: reveals the hand, looks at the top 5, "
                 + (f"takes {self.card(uid).short()}" if uid is not None else "takes nothing") + ", shuffles")

    def _do_g_remove(self, i, move, ctx):
        for u in move[1:]:
            self.move(u, "removed")
        self.log(f"  G assist: removes {', '.join(self.name(u) for u in move[1:])} from the game")

    def _do_main(self, i, move, ctx):
        pl = self.p[i]
        self.main_actions += 1
        if move[0] == "end":
            self.phase = "battle_start"
            return
        if move[0] == "call":
            self.call(move[1], move[2])
        elif move[0] in ("overdress", "xoverdress"):
            self.overdress(i, move[1], [move[2]] if move[0] == "overdress" else list(move[2]),
                           xover=move[0] == "xoverdress")
        elif move[0] == "swap":
            a, b = (COLUMNS.get(move[1]) or HROWS[move[1]])
            ua, ub = pl.circles[a], pl.circles[b]
            pl.circles[a], pl.circles[b] = ub, ua
            for u, p in ((ua, b), (ub, a)):
                if u is not None:
                    self.inst[u].pos = p   # FightActExchange 0x1400e8f20: no zone_change_status_reset, statuses stay
            self._cc = None
            self.log(f"{self.pname(i)} swaps {a}/{b}")
        elif move[0] == "order":
            self.play_order(i, move[1], alch=move[2] if len(move) > 2 else None)
        elif move[0] == "crest_draw":
            pl.energy -= CREST_DRAW_COST
            pl.crest_draw_used = True
            n = self.draw(i, 1)
            self.log(f"{self.pname(i)} uses the Energy Generator: EB {CREST_DRAW_COST}, draws {n} (energy {pl.energy})")
        elif move[0] == "act":
            _, uid, giver, idx = move
            ab = self.ability_of(giver, idx)
            self.inst[uid].once.add((giver, idx))
            if ab.keyword in (20, 32):                      # once per fight (fighter +0x9a2c / +0x9a30)
                pl.once_per_fight[ab.keyword] = pl.once_per_fight.get(ab.keyword, 0) + 1
            self.stats["acts"] += 1
            key = (self.db[giver].code, idx)
            self.stats["abilities"][key] = self.stats["abilities"].get(key, 0) + 1
            f = ip.Frame(ab, i, uid, giver, "act")
            self.log(f"{self.pname(i)} uses {self.db[giver].name} #{idx} (ACT)", kind="act", frame=f, cards=[uid])
            self.frames.append(f)
            if self.probe is not None:
                self.probe.started(self, f)
        self.pending = None
        self.phase = "main"

    def _do_attack(self, i, move, ctx):
        if move[0] == "end":
            self.phase = "end"
            return
        _, apos, tpos, boost = move[:4]
        pl, op = self.p[i], self.p[1 - i]
        attacker = pl.circles[apos]
        if tpos == "ALL":                                   # status 28 / 58 front row; 211 every unit (0x14014df60)
            cols = FRONT + (BACK if self.flag(attacker, "all_units") else ())
            targets = [(c, op.circles[c]) for c in cols if op.circles[c] is not None
                       and not self.inst[op.circles[c]].locked]
            self.stats["multi_attacks"] += 1
        else:
            targets = self._also_battled(i, attacker, apos, tpos) + [(tpos, op.circles[tpos])]
            n254 = max((s[0][1] for s in self.inst[attacker].status if isinstance(s[0], tuple) and s[0][0] == "vc_and_rcs"),
                       default=0)                           # status 128 (action 254, retail D-BT11/002): `amount` opponent
            if tpos == "VC" and n254:                       # RCs battled too: the chosen ones (move[4]), else front row first
                picked = move[4] if len(move) > 4 else None
                extra = [(c, op.circles[c]) for c in (picked if picked is not None else RCS) if op.circles[c] is not None
                         and not self.inst[op.circles[c]].locked and all(c != t for t, _u in targets)][:n254]
                targets = extra + targets
                self.stats["multi_attacks"] += 1
        self.inst[attacker].rested = True           # rest -> "when attacks" (10.4.1)
        self.rest_events(attacker)
        self.battle = b = Battle(apos, attacker, targets)
        self.stats["attacks"] += 1
        pl.battles += 1
        self.hist(i, 27, attacker, 0)                       # AttackNum
        if apos == "VC":
            self.hist(i, 32, attacker, 0)                   # VanguardAttack
        if apos in ("VC", "BC"):
            pl.center_attacks += 1
            self.hist(i, 33, attacker, 0)                   # CenterUnitAttackNum
        if apos in ("BL", "BC", "BR"):
            self.hist(i, 94, attacker, 0)                   # BackUnitAttackNum
        if boost:
            bu = pl.circles[BEHIND[apos]]
            self.inst[bu].rested = True
            b.booster = bu
            self.hist(i, 28, bu, 0)                         # BoostNum
            if apos == "VC":
                self.hist(i, 29, bu, 0)                     # SelfVanguardBoostNum
        self.log(f"{self.pname(i)} {apos} {self.name(attacker)} attacks "
                 + " + ".join(f"{p} {self.name(u)}" for p, u in targets)
                 + (f", boosted by {self.name(b.booster)}" if b.booster else "")
                 + f": {self.power(attacker)} vs {', '.join(str(self.power(u)) for _, u in targets)}")
        self.fire(3, attacker)
        self._attack_events(i, attacker, apos, b)
        if any(p == "VC" for p, _ in targets):
            self.fire(12, attacker)
        self.fire(239, attacker, player=i)
        for p, u in targets:                                 # this unit is attacked: every attacked unit
            self.fire(100, u)                                # (attack_declared_events 0x1400ce7ad)
        if b.booster:
            self._boost_events(i, b.booster, attacker, apos)
        self.fire(80, attacker, player=i)                    # a unit in this unit's column attacks
        if apos in RCS:
            t_, n_ = self.__dict__.get("rga_turn", {}).get(i, (None, 0))   # gc1.c gfix round 2 (1089 / 957): 176 counted per turn
            self.__dict__.setdefault("rga_turn", {})[i] = (self.turn, (n_ if t_ == self.turn else 0) + 1)
            self.fire(176, attacker, player=i)               # your rear-guard attacks
        for p, u in targets:
            self.fire(165, attacker, fsub=u)                 # this unit attacks a grade N unit
        self.phase = "battle"

    def _boost_events(self, i, bu, attacker, apos):
        """FightActBoost 0x1400e4820, the booster as the event card."""
        self.fire(7, bu, fsub=attacker)                      # the filter tests the boosted unit
        if self.battle is not None and any(p == "VC" for p, _u in self.battle.targets):  # 0x1400e4eea: a unit of the battle's target list
            self.fire(418, bu, fsub=attacker)                # (battle +0xbc8) is on VC; source = the attacker
        if apos == "VC":                                     # the boosted unit is a vanguard:
            self.fire(41, bu, fsub=attacker)                 # 41 this unit boosts a vanguard, 147 your card does,
            self.fire(147, bu, player=i, fsub=attacker)      # 164 the same with the grade compare,
            self.fire(164, bu, fsub=attacker)                # 361 ... your own vanguard
            self.fire(361, bu, fsub=attacker)
        self.fire(hardcoded.EV_UNIT_ACTS, bu, player=0)
        self.fire(hardcoded.EV_UNIT_ACTS, bu, player=1)
        if self.grade(attacker) >= 3:
            self.fire(90, bu, fsub=attacker)                 # 0x1400e4ca1: this unit boosts a grade 3 or greater unit
        if self.dress_of(bu):
            self.fire(250, bu, fsub=attacker)                # 0x1400e4dd7: this unit boosts in the overDress state
        self.fire(54, attacker, fsub=bu)                     # this unit is boosted by ...
        self.fire(134, bu, fsub=attacker)                    # FightActBoost: this unit boosts (grade on the boosted)
        self.fire(292, bu, fsub=attacker)                    # 0x1400e4eba: the same refs (event card r12 = the booster,
        #                                                      second card = each boosted unit), fired per boosted unit
        if apos in RCS:
            self.fire(43, bu, fsub=attacker)                 # this unit boosts a rear-guard

    def boost_with(self, uid):
        """Action 165 (FightActBoost by an effect): a unit with "Boost" boosts the attacking unit too (it is rested; its
        power goes to the attacker for the battle), with the boost events; result 0x26."""
        b = self.battle
        if b is None or uid == b.attacker or uid == b.booster or uid in b.extra_boosters or self.pos_of(uid) not in RCS:
            return False
        if not self.has_skill(uid, cdb.SK_BOOST):
            return False
        i = self.inst[uid].owner
        self.inst[uid].rested = True
        b.extra_boosters.append(uid)
        self._cc = None
        self.hist(i, 28, uid, 0)                             # BoostNum
        if b.atk_pos == "VC":
            self.hist(i, 29, uid, 0)                         # SelfVanguardBoostNum
        self.result(0x26, uid)
        self.log(f"  {self.name(uid)} boosts {self.name(b.attacker)}")
        self._boost_events(i, uid, b.attacker, b.atk_pos)
        return True

    def _attack_events(self, i, atk, apos, b):
        """attack_declared_events 0x1400cdad0 (FightBtlAttackStep), the attacker as the event card, to its owner unless
        said: 15 / 374 to both players, 420 (not mirrored: placed by this unit's ability this turn); a vanguard
        attacker 25, 150, 178, 340 (not mirrored: placed from deck this turn), 50 grade >= 3, 452 with {i:34}; a
        rear-guard 62 from the back row, 83, 176; grade 0: 36 (and 55 on RC); 86 from the back row; back center 358,
        286, 381, 455; boosted 118 (the booster list) else 149 and 278 in the {i:35} state; 63, 46, 80, 434; 239 center
        column. 302 (a unit dominated by you attacks; exe 0x1402d65f9 gates on the dominated bit) is not here: a dominated
        attack never comes through this path, dominated_attack fires it."""
        self.fire(hardcoded.EV_UNIT_ACTS, atk, player=0)    # vgsim-private: a unit attacks or boosts (Levidras)
        self.fire(hardcoded.EV_UNIT_ACTS, atk, player=1)
        if self.has_status(atk, "malwyrm"):
            self.fire(388, atk)                             # attack step 0x1400ce2c9: this Malwyrm unit attacks
        for tp_, tu in getattr(b, "targets", ()):             # 17 (0x1400ce49d): the unit armed with this card is attacked
            if tp_ == "VC" and tu in self.inst:
                self.fire(17, tu, holders=list(self.p[self.inst[tu].owner].arms))
        o = 1 - i
        for p in (i, o):
            self.fire(15, atk, player=p)
        for p in (i, o):
            self.fire(374, atk, player=p)
        gr = self.grade(atk)
        if apos == "VC":
            for ev in (25, 150, 178):
                self.fire(ev, atk, player=i)
            if gr >= 3:
                self.fire(50, atk, player=i)
            if ip.filter_ok(self, atk, 8, 20):
                self.fire(452, atk, player=i)
        elif apos in RCS:
            if apos in BACK:
                self.fire(62, atk, player=i)
            self.fire(83, atk, player=i)
        if gr == 0:
            self.fire(36, atk, player=i)
            if apos in RCS:
                self.fire(55, atk, player=i)
        if apos in BACK:
            self.fire(86, atk, player=i)
        if apos == "BC":
            self.fire(358, atk)
            for ev in (286, 381, 455):
                self.fire(ev, atk, player=i)
        if b.booster is not None:
            self.fire(118, atk, fsub=b.booster)
        else:
            self.fire(149, atk)
            if self.flag(atk, "unison_dress"):
                self.fire(278, atk)
        if self.has_status(atk, "state29"):
            self.fire(224, atk)                             # this unit in the {i:29} state attacks
        for ev in (63, 46, 434):
            self.fire(ev, atk, player=i)
        for _p, t in b.targets if hasattr(b, "targets") else ():   # per attacked unit (0x1400ce17b ...)
            if t not in self.inst:
                continue
            t_vg = self.pos_of(t) == "VC"
            if self.grade(t) >= 3:
                self.fire(93, atk)                          # this unit attacks a grade 3 or greater unit
            if apos == "VC":
                self.fire(375, atk, player=i, fsub=t)       # your vanguard attacks (grade on the attacked unit)
            if t_vg:
                if self.has_status(atk, "state23"):
                    self.fire(8, atk)                       # this unit in the {i:23} state attacks a vanguard
                if self.has_status(atk, "state29"):
                    self.fire(185, atk)                     # ... in the {i:29} state
                self.fire(65, atk, fsub=t)                  # this unit attacks a vanguard (grade on it)
                if apos in RCS:
                    self.fire(84, atk, player=i)            # your other rear-guard attacks a vanguard
                    if apos in BACK:
                        self.fire(248, atk, player=i)       # ... from the back row
                if b.booster is None:
                    self.fire(370, atk)                     # this unit attacks a vanguard while not boosted
                self.fire(267, atk, player=i)               # your unit attacks a vanguard
                self.fire(59, t, player=o)                  # your vanguard is attacked
                self.fire(244, t, player=o)
                if apos in RCS:
                    self.fire(339, t, player=o)             # ... by your opponent's rear-guard
            self.fire(398, t, player=o)                     # your other unit is attacked
            self.fire(111, t, player=o)                     # your unit is attacked

    def move_guardian(self, uid):
        """FightActMoveGuardian (action 176 / intercept): a rear-guard moves to its owner's (GC); in a battle it guards
        the attacked unit of its side."""
        ins = self.inst[uid]
        pl = self.p[ins.owner]
        pos = self.pos_of(uid)
        if pos is None:
            return
        pl.circles[pos] = None
        pl.gc.append(uid)
        ins.zone, ins.pos, ins.last_rc = "gc", None, pos
        b = self.battle
        if b is not None and b.targets and self.inst[b.targets[0][1]].owner == ins.owner:
            b.guard_of[uid] = b.targets[0][1]
        self._cc = None
        self.result(0x10, uid)                           # target_collect zone high 0x44 reads it
        self.log(f"  {self.name(uid)} moves to (GC) (shield {self.shield(uid)})")
        self.fire(582, uid)                              # dzbt11_e5.c: put on GC from an RC
        if self._src() is None or self.inst[self._src()].owner == ins.owner:
            self.fire(428, uid)                          # 0x1403160fd: only when the act's player owns the card
        self.fire(466, uid, player=1 - ins.owner)        # FightActMoveGuardian 0x140316119: your opponent's unit moves to GC
        self.fire(445, uid)                              # FightActMoveGuardian: this unit leaves the RC

    def _do_guard(self, i, move, ctx):
        b = self.battle
        pl = self.p[i]
        if move[0] == "done":
            b.stage = "drive"
            return
        tgt = b.targets[0][1] if len(move) < 3 else dict(b.targets)[move[2]]
        if move[0] == "guard":
            uid = move[1]
            self.move(uid, "gc")
            if not b.guard_of:                              # filter 114 (dzbt11_e2.c): the battle's first GC placement
                b.first_guards = {uid}                      # shortcut: vgsim puts one guardian per move
            b.guard_of[uid] = tgt
            if not hasattr(b, "hand_guards"):
                b.hand_guards = {}
            b.hand_guards[i] = b.hand_guards.get(i, 0) + 1
            if not hasattr(b, "hand_guard_cards"):
                b.hand_guard_cards = {}
            b.hand_guard_cards.setdefault(i, []).append(uid)
            self.fire(283, uid)                              # placed on GC from your hand
            self.fire(610, uid)                              # lbt02_e2.c: put on GC from hand or deck
            if ip.engine_at_least(100):                      # otherev.c (ours, 10.6.100): 910 re-fires 283 to all your cards
                self.fire(910, uid, player=i)                # ("when a unit is placed on GC from your hand", Kasumi Rogue)
            self.log(f"  {self.pname(i)} guards with {self.card(uid).short()} (shield {self.shield(uid)})"
                     + (f" for {self.name(tgt)}" if len(b.targets) > 1 else ""))
            self.fire(6, uid)
            self.fire(428, uid)                              # 0x1403160fd: the card's owner is the act's player
        elif move[0] == "gguard":                           # "a G zone card in the pick -> no guard now, that G guardian's
            self._gguard_open = {move[1]}                   # row next": 311 again with only its row open, then the select
            try:
                self.fire(311, None, player=i)
            finally:
                self._gguard_open = set()
        elif move[0] == "blitz":
            self.play_order(i, move[1])
        elif move[0] == "intercept":
            uid = pl.circles[move[1]]
            pl.circles[move[1]] = None
            pl.gc.append(uid)                       # a move (7.34): keeps its effects
            self.inst[uid].zone, self.inst[uid].pos, self.inst[uid].last_rc = "gc", None, move[1]
            self.inst[uid].rested = True
            b.guard_of[uid] = tgt
            self._cc = None
            self.add_status(uid, "intercepted", self.turn)   # live card +0x5C bit 0x100 (condition 1012)
            self.log(f"  {self.pname(i)} intercepts with {self.name(uid)} (shield {self.shield(uid)})")
            self.fire(26, uid)
            self.fire(582, uid)                              # dzbt11_e5.c: put on GC from an RC
            self.fire(611, uid, player=i, left=move[1])      # lbt02_e2.c: intercepts from this unit's column
            self.fire(428, uid)                              # 0x1403160fd: put on GC by its owner
            self.fire(466, uid, player=1 - i)                # FightActMoveGuardian 0x140316119
            self.fire(445, uid)                              # FightActMoveGuardian: this unit leaves the RC

    def _do_trigger(self, i, move, ctx):
        self._resolve_trigger(i, move)

    # ------------------------------------------------------------------ triggers (11.10)
    def _check_end(self):
        """A trigger check ends: effects of duration 7 (interp.until_of: -2) end with it."""
        self.trig = None
        if getattr(self, "_check_dur", False):
            self._check_dur = False
            for pl in self.p:
                pl.effects = [e for e in pl.effects if e[2] != -2]
            for ins in self.inst.values():
                if ins.mods:
                    ins.mods = [m for m in ins.mods if m[2] != -2]
                if ins.status:
                    ins.status = [s for s in ins.status if s[1] != -2]
            self._cc = None

    def _reveal(self, i, src):
        """Top card of the deck to the trigger zone; play its trigger icon. Returns False if the deck is empty."""
        pl = self.p[i]
        if not pl.deck:
            return False
        rig = self.__dict__.get("rig")                      # oracle only: the game's EASY-deck trigger handicap (retail,
        if rig and rig.get(i) and self.card(pl.deck[-1]).trigger_kind:   # engine replay.c v10.6.94: 0x140136050 + request 30
            swap = rig[i].pop(0)                            # before a TRIGGER is checked; the answer's card swaps it away).
            if swap is not None and swap in pl.deck:        # shortcut: the two cards change places in the deck (INFERRED)
                j = pl.deck.index(swap)
                pl.deck[-1], pl.deck[j] = pl.deck[j], pl.deck[-1]
                self.log(f"  (trigger handicap: {self.name(pl.deck[j])} swapped for {self.name(swap)})")
        uid = pl.deck.pop()
        self.inst[uid].reset()
        pl.trigger.append(uid)
        self.inst[uid].zone = "trigger"
        c = self.card(uid)
        self.trig = Trig(uid, i, src)
        what = cdb.TRIGGER_NAMES.get(c.trigger_kind, "no trigger")
        self.log(f"  {src} check: {c.short()} ({what})")
        if c.trigger_kind and src == "drive":               # FightActPhaseTriggerCheck 0x1400cb040 (drive check, act
            self.fire(23, uid, player=i)                    # +0x19a bit 0): a trigger unit revealed (your card)
        if src == "drive":
            if self.battle is not None:                     # the battle's per-player list the close step reads (10 / 66 / 67)
                self.battle.drive_cards = getattr(self.battle, "drive_cards", []) + [uid]
            self.hist(i, 14, uid, 0)                        # DriveCheck
            if self.battle is not None and self.battle.atk_pos != "VC":
                self.hist(i, 73, uid, 0)                    # RearguardAttackBattleDriveCheck
        elif src == "damage":
            self.hist(i, 15, uid, 0)                        # DamageCheck
            if c.trigger_kind and c.trigger_kind != cdb.TR_HEAL:
                self.fire(322, uid, player=i)               # FightActPhaseTriggerCheck 0x1400cb451: a trigger unit, not heal
            self.fire(560, uid, player=i)                   # dzbt11_e3.c: your damage check revealed a card (any)
        if src == "drive" and self.battle is not None and self.battle.attacker in self.inst:
            # the event card is the revealed card (trigger filters and grade test it); "this unit" = the attacker
            self.fire(269, uid, player=i, holders=[self.battle.attacker])   # this unit's drive check reveals ...
            if self.battle.atk_pos == "VC" and self.battle.booster in self.inst:   # 0x1400cb39d: the vanguard's check,
                self.fire(419, uid, player=i, holders=[self.battle.booster])      # to the battle's boosters (0x14014e190)
            self.fire(337, uid, player=i, holders=[self.battle.attacker])
            self.fire(303, uid, player=i)                     # your vanguard's drive check reveals ...
            if c.trigger_kind:                                # 225: a trigger unit, for the attacker ("the attacker")
                self.fire(225, uid, player=i, holders=[self.battle.attacker])
        if src == "drive":
            self.fire(104, uid, player=i)                     # your drive check reveals ... (your card)
            self.fire(32, uid)                                # this card is revealed for your drive check
        if not c.trigger_kind:
            if self.null_check == (i, self.turn):
                self.null_check = None                      # action 907 is used up by any check
            self.trig.done = True
            return True
        self.stats["triggers"][what] = self.stats["triggers"].get(what, 0) + 1
        if self.null_check == (i, self.turn):                 # bt17.c action 907: this check's trigger effect is nullified
            self.null_check = None
            self.log("    trigger effect nullified (action 907, bt17.c)")
            self.trig.done = True
            return True
        if ip.g_test() and self.cont_player(i).get("null_triggers"):   # G test gc1.c action 1945 / status 590
            self.log("    trigger effect nullified (status 590, gc1.c)")
            self.trig.done = True
            return True
        vg = self.vg(self.tp)
        if i != self.tp and vg is not None and self.inst[vg].cid in NOUVELLE_VAGUE and ip.engine_at_least(64):
            # our engine hook eb09.c (keyed on the card id, the row is a placeholder): while the turn player's
            # vanguard is Dragonic Nouvelle Vague, the other player's trigger effects are nullified
            self.log("    trigger effect nullified (Dragonic Nouvelle Vague, eb09.c)")
            self.trig.done = True
            return True
        if self.reg == cdb.VINTAGE and not self.vintage_new and \
                not any(self._clans(u) & self._clans(self.trig.uid) for u in self.units(i)):
            # trigger_effect_clan_gate 0x140132681: a Vintage fight needs a unit of the trigger's clan on VC / RC
            self.log("    no trigger effect (no unit of its clan, Vintage)")
            self.trig.done = True
            return True
        return self._trigger_round(i, src)

    def _clans(self, uid):
        return {self.clan_of(uid), *self.extra_clans(uid)}

    def _trigger_round(self, i, src):
        """One round of trigger effects (trigger_check_update state 7, 0x1400cbecf: rounds while the counter +0x1a8 is below
        status 53 ActivateTrigger's value, 1 without it; action 95). Each round runs the event-630 row first."""
        self.trig.rounds = getattr(self.trig, "rounds", 0) + 1
        if src == "drive" and self._extra_trigger_effect(i):
            self.trig.wait_fx = True                        # the trigger's own effects follow it (_phase_battle)
            return True
        return self._trigger_effects(i, src)

    def _trigger_done(self):
        """A round of trigger effects is over: another one while status 53 allows it, else the check's effects are done.
        shortcut: an over trigger is not repeated (it left the game in its first round); upgrade if a deck pairs them."""
        t = self.trig
        st = self.pstatus(t.player, "activate_trigger")
        if st is not None and getattr(t, "rounds", 1) < (st[0] or 1) and t.uid in self.p[t.player].trigger:
            self.log(f"    trigger effects again (status 53, round {t.rounds + 1})")
            self._trigger_round(t.player, t.src)
            return
        t.done = True

    def _extra_trigger_effect(self, i):
        """Ours, event 630 (README, lbt02_e4.c): an AUTO row with event 630 of a card in the checking player's drop is
        never triggered by an event; the drive check resolves the first one whose zone, gates and step-0 conditions
        pass as an extra trigger effect, BEFORE the trigger's own effects, in each round (_trigger_round)."""
        for u in self.p[i].drop:
            for ab, giver in self.abilities_of(u):
                if ab.kind != 2 or not any(t["event"] & 0xFFFF == 630 for t in ab.trig) or not ab.st:
                    continue
                f = ip.Frame(ab, i, u, giver, "auto")
                if self._zone_ok(ab, u) and self._gates_ok(ab, i, u) and ip.conditions_ok(self, f, ab.st[0]["conditions"]):
                    self.frames.append(f)
                    key = (self.card(u).code, ab.index)
                    self.stats["abilities"][key] = self.stats["abilities"].get(key, 0) + 1
                    self.log(f"    extra trigger effect: {self.name(u)} (event 630)")
                    return True
        return False

    def _trigger_effects(self, i, src):
        """The revealed trigger unit's own effects (the tail of _reveal)."""
        c = self.card(self.trig.uid)
        if c.trigger_kind == cdb.TR_FRONT:
            amount = c.trigger_power
            for u in self.front_units(i):
                self.add_mod(u, "power", amount, self.turn, append_act=False)
            self.log(f"    front trigger: front row +{amount}")
            self._trigger_done()
            return True
        t = self.trig
        if c.trigger_kind == cdb.TR_OVER and not getattr(t, "over_pre", False):
            # the exe removes it and draws FIRST, then (drive check) its additional effect, and asks the +100M unit LAST
            # (replays 20261201-171055 #61-#62: Valnout's select, then request 12; 164137 #36: the hand +1 before request 12)
            t.over_pre = True
            self.move(t.uid, "removed")             # remove from the game, draw (11.10.2.7)
            n = self.draw(i, 1)
            self.log(f"    over trigger: removed from the game, draws {n}")
            text = next((x for x in c.abilities if x.kind == 5), None)
            if src == "drive" and text is not None:  # its text only from a drive check
                self.frames.append(ip.Frame(text, i, t.uid, c.id, "trigger_text"))
                key = (c.code, text.index)
                self.stats["abilities"][key] = self.stats["abilities"].get(key, 0) + 1
                t.wait_fx = True                    # _phase_battle comes back here once it has resolved
                return True
        moves = self._trigger_moves(i)
        if len(moves) == 1 and not getattr(self, "ask_single", False):   # oracle: the game asks the trigger's targets
            self._resolve_trigger(i, moves[0])                         # even with one choice (20261201-152204 #25: the
            #                                                            CPU's critical, its vanguard the only unit)
        else:
            self.pending = (i, "trigger", {"src": src})
        return True

    def _trig_all(self, i, chosen):
        """gc1.c 1975 (Ultima, G test): this turn player i's trigger [Power] / [Critical] statuses are copied to every other
        unit of theirs (the exe's status-list append detour); otherwise just the chosen unit."""
        if chosen is None or getattr(self.p[i], "trig_all_turn", None) != self.turn or not _gf.engine_piece(_gf.TRIG_ALL_MARK):
            return [chosen] if chosen is not None else []
        return [chosen] + [u for u in self.units(i) if u != chosen]

    def _resolve_trigger(self, i, move):
        t = self.trig
        c = self.card(t.uid)
        k = c.trigger_kind
        _, a, b = move
        amount = c.trigger_power
        if k == cdb.TR_OVER:                        # removed + drawn + its text already (_trigger_effects)
            self.add_mod(b, "power", cdb.OVER_POWER, self.turn)
            self.log(f"    over trigger: {self.name(b)} +100M")
        else:
            if k == cdb.TR_CRIT and ip.g_test() and a in self.inst and self.inst[a].owner == i and self.flag(a, "trigger_resist"):
                self.log(f"    {self.name(a)} is not affected by the trigger effect (P3 status 621)")   # gc1.c P3 (GC1_P3)
            elif k == cdb.TR_CRIT:
                for a_ in self._trig_all(i, a):
                    self.add_mod(a_, "crit_t", 1, self.turn)  # a trigger's status (source 3: condition 90 skips it)
                    self.log(f"    critical +1 -> {self.name(a_)}")
            elif k == cdb.TR_DRAW:
                n = self.draw(i, 1)
                self.log(f"    draws {n}")
            elif k == cdb.TR_STAND:
                if self.pos_of(a) in RCS:
                    self.inst[a].rested = False
                    self.inst[a].no_drive = True
                    self.log(f"    stands {self.name(a)}")
            elif k == cdb.TR_HEAL:
                if a is not None:
                    self.move(a, "drop")
                    self.log(f"    heals 1 ({self.name(a)}), damage {len(self.p[i].damage)}")
            tp_ = self.pstatus(i, "trigger_power")           # status 120 TriggerPower (action 237)
            amount += tp_[0] if tp_ is not None else 0
            tr_ = self.pstatus(i, "trigger_power_race")      # lbt02 status 538 (action 570): + amount for a trigger
            if tr_ is not None and (not tr_[1] or tr_[1] in c.races):   # unit of race amount2 (0 = any)
                amount += tr_[0]
            if self.pstatus(i, "no_trig_power_bind") is not None and k in {     # status 126 (action 250, given by the
                    self.card(x).trigger_kind for x in self.p[1 - i].bind}:     # opponent): no trigger power for an icon
                amount = 0                                                        # that a card in THEIR bind zone has
            if ip.g_test() and b in self.inst and self.inst[b].owner == i and self.flag(b, "trigger_resist"):
                self.log(f"    {self.name(b)} is not affected by the trigger effect (P3 status 621)")   # gc1.c P3: the exe
                amount = 0                                    # purges it from the effect's targets (0x140117d60), it can be chosen
            neon = next((u for u in self.p[i].gzone if self.inst[u].cid == NEON_GYZE), None)
            if neon is not None and _gf.engine_piece(_gf.T1B_MARK):   # gc1.c 1976: Neon Gyze in your G zone replaces the [Power]
                self.log(f"    the trigger's power is replaced (Neon Gyze in {self.pname(i)}'s G zone)")
                if _gf.engine_piece(_gf.T1B_KEY_MARK):        # vt125 keyed 1976 on the status's granting card, which a trigger
                    self.fire(1976, neon, player=i)           # status does not have: power dropped, 1976 never fired (user game
                else:                                         # 2026-12-07); fixed engines key it on the trigger zone card
                    self.log("    (engine without the trigger-zone key: event 1976 never fires, nothing is bound)")
                self._trigger_done()
                return
            for b_ in self._trig_all(i, b):
                self.add_mod(b_, "power", amount, self.turn, src=t.uid, append_act=False)
                self.add_mod(b_, "trig_power", amount, self.turn)   # a note, not a stat: what action 458's units copy
                self.log(f"    power +{amount} -> {self.name(b_)}")
        self._trigger_done()

    # ------------------------------------------------------------------ automatic driver
    def _lose(self, i, why):
        self.over = True
        self.winner = 1 - i
        self.end_reason = why
        self.pending = None
        self.log(f"{self.pname(i)} loses: {why}. {self.pname(1 - i)} wins.")

    def _check_loss(self):
        """Rule action 13.2: 6+ damage or an empty deck loses; both at once = draw."""
        lim = [(self.pstatus(i, "lose_damage") or (6,))[0] or 6 for i in (0, 1)]   # status 55 LoseDamageNum (action 102)
        out = [i for i in (0, 1) if len(self.p[i].damage) >= lim[i] or not self.p[i].deck]
        if len(out) == 2:
            self.over, self.winner, self.end_reason, self.pending = True, -1, "both players lost at once", None
            self.log("Both players lose at once: draw.")
        elif out:
            i = out[0]
            self._lose(i, f"{lim[i]} damage" if len(self.p[i].damage) >= lim[i] else "no cards left in the deck")
        return self.over

    def _run(self):
        while not self.over and self.pending is None:
            self._cc = None
            if self.phase not in ("mulligan", "setup") and not self.p[0].looked and not self.p[1].looked \
                    and self._check_loss():
                break
            if (self.effect_checks or getattr(self.trig, "effect", False)) and self._effect_check_step():
                continue
            if self.frames:
                f = self.frames[-1]
                if ip.run(self, f):
                    self.frames.pop()
                    self._finish_frame(f)
                continue
            if any(pl.gauge for pl in self.p):
                self._gauge_rule()
            if any(pl.order_area for pl in self.p):
                self._order_zone_rule()
            b_ = self.battle
            if self.standby and b_ is not None and getattr(b_, "hold_guard_autos", False) and b_.stage == "guard":
                getattr(self, "_phase_" + self.phase)()     # the guardians chosen together are placed before their
                continue                                    # AUTOs resolve (the game calls them at once; 2026-11-18:
                #                                             a sentinel's discard took the 2nd planned guardian)
            if self.standby:
                quiet = next((k for k in range(len(self.standby)) if self._standby_silent(k)), None)
                if quiet is not None:                       # the G guardian's textless return row: never in the game's
                    self._start_standby(quiet)              # waiting list (see _standby_silent)
                    continue
                opts = self._standby_options()
                if len(opts) > 1:                           # the exe's waiting-AUTO list shows only AUTOs whose step-0
                    live = [k for k in opts if self._standby_live(k)]   # conditions hold NOW (oracle 2026-12-01, replay
                    if not live:                            # the exe asks request 16 once ONE entry passes (0x14031ce00
                        opts = opts[:1]                     # loop) and then lists them ALL, failing ones too (171055 #8
                    #                                         Madoi, 164137 #8 La-era + Pypis, 082827 #9-#12 Falstather);
                    #                                         none passes: no request, they start (and end) unasked
                    # 20261201-102152 #22: two Blaze rows with "more rear-guards" false were
                    #                                         never offered); the others wait (Ascend Grave's "when this BLAZING
                    #                                         unit attacks" after Blaze); none live: they start (and end) unasked
                if len(opts) == 1 and not (getattr(self, "ask_single", False) and self._standby_live(opts[0])):
                    self._start_standby(opts[0])            # oracle (ask_single): FightActAbilityAutoAbility 0x14031ce00
                    #                                         asks request 16 as soon as ONE entry passes, a lone one too
                    #                                         (20261201-142441 #12 / 161532 #12-#13: the CPU's draw AUTO
                    #                                         after the Energy Generator was asked, ints [0])
                else:                               # several at once: their player picks the order
                    player = self.standby[opts[0]]["player"]
                    self.pending = (player, "auto_order",
                                    {"options": [("auto", k, self._standby_label(k)) for k in opts]})
                continue
            getattr(self, "_phase_" + self.phase)()
        if self.trace is not None:
            self._close_step()

    def _phase_turn_start(self):
        if self.turn == 0:
            self.tp = self.first
        elif self.extra_turns:                              # turn change 0x1400d9fe0 pops the queue first
            self.tp = self.extra_turns.pop(0)
        else:
            self.tp = 1 - self.tp
        self.turn += 1
        if self.turn > TURN_CAP:
            self.over, self.winner, self.end_reason = True, -1, f"turn limit {TURN_CAP}"
            self.log(f"Turn limit {TURN_CAP}: draw.")
            return
        i = self.tp
        pl = self.p[i]
        for p_ in self.p:                                   # order limits count per turn for both players (10.5.1.2.5:
            p_.orders_played = 0                            # the defender's blitz orders)
        pl.rode_this_turn = False
        pl.center_attacks = 0
        pl.battles = 0
        for p in self.p:
            p.entered_rc = 0
            p.stand_targets = []
            p.select_targets = []
            p.history = []
            p.turn_hist = []
            p.same_time = []
        self.main_actions = 0
        for ins in self.inst.values():
            ins.once.clear()
        for p in self.p:
            p.placed_by_ability.clear()
        pl.crest_draw_used = False
        self.log(f"--- {self.pname(i)} turn (damage {len(self.p[0].damage)}-{len(self.p[1].damage)}, "
                 f"hand {len(pl.hand)}, deck {len(pl.deck)}) ---")
        for u in self.units(i):                     # stand phase (9.2)
            if self.has_status(u, "no_stand") or "no_stand" in self.cont_flags(u):   # action 146 (AUTO status / a CONT)
                self.log(f"  {self.name(u)} cannot stand")
                continue
            self.inst[u].rested = False
        for u in pl.order_zone:
            self.inst[u].rested = False
        n = self.draw(i, 1)                         # draw phase (9.3)
        self.log(f"{self.pname(i)} draws {n}")
        if self.dskill.get(i) == 1 and len(pl.damage) >= 5 and not getattr(pl, "dskill_used", False):
            pl.dskill_used = True                   # D Skill 1, INFERRED from the 8 Story replays 2026-12-13 (slot 0 hand
            u = self._dskill_take(i)                # +2 at the first own turn begun with 5 damage, +1 after: 232202 T11,
            self.shuffle(i)                         # 233502 T9, 001113 T6 / T8, 002627 T12 / T14); stream A moves there
            if u is not None:                       # = the deck is shuffled
                self.move(u, "hand")
            self.log(f"{self.pname(i)} D Skill: {self.name(u) if u is not None else 'nothing'} -> hand, shuffles")
        self.phase = "main_start" if self.turn in self.skip_ride_turns else "g_assist"   # 0x1400d8ecc: game +0x33F1 set ->
        #   phase 4 (main) after the draw, no ride phase (G assist, ride, Stride step, event 9) - gc1.c 1977 (Heritage)

    def _dskill_take(self, i):
        """the deck card D Skill 1 puts into the hand (placeholder rule, replaced below once settled)"""
        return self.p[i].deck[-1] if self.p[i].deck else None

    def _phase_g_assist(self):
        """G assist step (9.5): players without a ride deck whose vanguard is below grade 3 and who hold no unit
        one grade higher may look at the top 5, take one such unit, then remove 2 cards of their hand from the
        game; the deck is shuffled either way."""
        i = self.tp
        pl = self.p[i]
        self.phase = "ride"
        if pl.deck_info.ride or not pl.deck or self.reg != cdb.VINTAGE:   # (no G Assist under Standard rules, 0x1400D974E:
            return                                                         # an Extreme fight)
        g = self.vg_grade(i)
        if g >= 3 or any(self.card(u).is_unit and self.card(u).grade == g + 1 for u in pl.hand):
            return
        looked = pl.deck[-5:]
        cands = [u for u in reversed(looked) if self.card(u).is_unit and self.card(u).grade == g + 1]
        self.pending = (i, "g_assist", {"candidates": cands})

    def _phase_ride(self):
        i = self.tp
        pl = self.p[i]
        if pl.ride_phase_fired != self.turn:
            pl.ride_phase_fired = self.turn
            self.fire(9, None, player=i)                    # at the beginning of your ride phase (FightRidePhase
            self.fire(310, None, player=1 - i)              # 0x1400dd49a), then 310 to the opponent (0x1400dd4c4)
            if self.standby:
                return
        if pl.crest and pl.charged_turn != self.turn:   # "At the beginning of your ride phase, EC3"
            pl.charged_turn = self.turn
            self.energy_charge(i, ENERGY_CHARGE)
        if pl.ride_start_grade_turn != self.turn:
            pl.ride_start_grade_turn, pl.ride_start_grade = self.turn, self.vg_grade(i)
        moves = self._ride_moves(i)
        if moves == [("pass",)]:
            self.phase = "stride_step"
            return
        self.pending = (i, "ride", None)

    def _phase_stride_step(self):
        """Stride step (9.8, after the ride step): a face-down G unit's stride skill (ability kind 8) may be played."""
        i = self.tp
        moves = self._stride_moves(i)
        if not moves:
            self.phase = "main_start"
            return
        self.pending = (i, "stride", None)

    def _phase_main_start(self):
        self.phase = "main"
        self.fire(58, None, player=self.tp)         # "at the beginning of your main phase"
        if ip.g_test():                             # gc1.c (test engine): 919 = the same for the other player
            self.fire(919, None, player=1 - self.tp)

    def _phase_main(self):
        self.pending = (self.tp, "main", None)

    def _phase_battle_start(self):
        i = self.tp
        if self.turn == 1:                           # the first player's first turn has no attack (10.3.2)
            self.phase = "end"
            return
        if self.p[i].battles == 0 and self._battle_phase_fired != self.turn:
            self._battle_phase_fired = self.turn             # FightBtlStartStep 0x1400d4ad0: battle number 1 fires 38
            self.fire(38, None, player=i)                    # (no card) = "at the beginning of your battle phase"
            if self.standby:
                return
        moves = self._attack_moves(i)
        if moves == [("end",)]:
            self.phase = "end"
            return
        key = (self.turn, self.p[i].battles)
        if self._attack_step != key:
            self._attack_step = key
            self.fire(266, None, player=i)                  # at the beginning of your attack step
            if self.standby:
                return
        self.pending = (i, "attack", None)

    def _phase_battle(self):
        b = self.battle
        i, d = self.tp, 1 - self.tp
        if b.stage == "guard":
            if not b.guard_started:
                b.guard_started = True
                for _p, u in b.targets:
                    if u in self.inst:
                        self.fire(345, u)                       # beginning of the guard step: this unit is attacked
                        self.fire(446, u, player=self.inst[u].owner)   # FightBtlGuardStep 0x1400d4420: your unit is
                self.fire(311, None, player=d)                  # FightBtlGuardStep 0x1400d42b0 state 1: 311, no subject check
                return
            if not self._still_in_battle() or self._guard_moves(d) == [("done",)]:
                b.stage = "drive"
                return
            self.pending = (d, "guard", None)
            return
        if b.stage == "drive":
            if b.drives_left is None:
                vg = self.vg(i)
                drives = self.drive(b.attacker) if (b.attacker == vg and not self.inst[vg].no_drive) or (
                    b.attacker != vg and (self.flag(b.attacker, "drive_check")           # status 52 (action 93)
                                          or self.pstatus(i, "rg_drive_check") is not None)) else 0   # status 21 (43)
                b.drives_left = max(0, drives)
                self.fire(476, None, player=i)              # mod engine: at the beginning of your drive step
                if drives:
                    self.log(f"  drive: {drives} check(s)")
                if self.standby:                             # drive_hook: state 1's check timing resolves 476's AUTOs
                    return                                   # before the first drive check (Kaleb's GS-TD02/020, 2026-12-11)
            if self.trig is not None:
                if not self.trig.done:
                    if getattr(self.trig, "wait_fx", False):   # the event-630 effect has resolved
                        self.trig.wait_fx = False
                        self._trigger_effects(i, "drive")
                    return
                if self.trig.uid in self.p[i].trigger:
                    self.move(self.trig.uid, "hand")   # drive card -> hand after its trigger (4.13.1.1)
                self._check_end()
                b.drives_left -= 1
                return
            if b.drives_left > 0:
                if not self._reveal(i, "drive"):
                    b.drives_left = 0
                return
            b.stage = "damage"
            return
        if b.stage == "damage":
            atk_ok = self.pos_of(b.attacker) == b.atk_pos
            atk_p = self.power(b.attacker) if atk_ok else 0
            for p, u in b.targets:
                if not atk_ok or u not in self.inst or self.pos_of(u) != p:
                    b.hits[u] = False
                    continue
                b.hits[u] = atk_p >= self.power(u) and not self.flag(u, "cant_be_hit")   # 10.7.1.2
                self.log(f"  {atk_p} vs {self.power(u)} ({self.name(u)}): " + ("HIT" if b.hits[u] else "no hit"))
                if b.hits[u] and p == "VC" and not self.flag(b.attacker, "no_damage"):   # status 210 (0x1400d256e)
                    self.p[d].vanguard_damage += self.crit(b.attacker)
            b.stage = "damage_checks"
            return
        if b.stage == "damage_checks":
            pd = self.p[d]
            if self.trig is not None:
                if not self.trig.done:
                    return
                if self.trig.uid in pd.trigger:
                    self.move(self.trig.uid, "damage")  # damage card -> damage zone, face up (13.7)
                    self.log(f"    damage {len(pd.damage)}")
                self._check_end()
                return
            if pd.vanguard_damage > 0:
                pd.vanguard_damage -= 1
                if not self._reveal(d, "damage"):
                    pd.vanguard_damage = 0
                return
            vg_hit = any(h and self.vg(d) == u for u, h in b.hits.items())
            if any(b.hits.values()) and self.pos_of(b.attacker) is not None:
                self.fire(24, b.attacker)
                if b.booster is not None and self.pos_of(b.booster) is not None:
                    self.fire(28, b.booster, fsub=b.attacker)          # an attack hits in the battle it boosted
                    if b.atk_pos == "VC":
                        self.fire(39, b.booster)                       # 0x1400d1909: the attacker is a vanguard
                        if vg_hit:                                     # 0x1400d1955: and the unit hit is a vanguard;
                            self.fire(343, b.booster, fsub=b.attacker) # source = the attacker (its filter)
                if any(h and self.vg(d) != u for u, h in b.hits.items()):
                    self.fire(268, b.attacker)                         # this unit's attack hits a rear-guard
                if b.atk_pos == "VC":
                    for u, h in b.hits.items():                        # history 10 SelfVanguardHit, one per unit hit
                        if h:                                          # (rear-guards too; 0x1400d1724)
                            self.p[i].history.append((ip.HIST_VG_HIT, self.inst[u].cid))
                            self.fire(40, b.attacker, player=i)        # your vanguard's attack hits: once PER unit hit
                            #   (163818 #140-#143: VC hit Duckbill + Bigbelly, Slash Buster #1 / Kokon #0 began twice)
                if vg_hit:
                    self.fire(14, b.attacker)
                    for u_, h_ in b.hits.items():                      # 0x1400d150c: per vanguard hit, with that unit as
                        if h_ and self.vg(d) == u_:                    # the second card (grade compare on it)
                            self.fire(209, b.attacker, fsub=u_)
                    if b.booster is not None and self.pos_of(b.booster) is not None:
                        self.fire(30, b.booster, fsub=b.attacker)
                    self.fire(294 if b.atk_pos == "VC" else 316, b.attacker, player=i)
                    self.fire(307, b.attacker, player=i)               # your unit (this one too) hits a vanguard
                    self.fire(314, b.attacker, player=i)               # 0x1400d1610: your OTHER unit's attack hits a vanguard
                    if ip.engine_at_least(92):                         # otherev.c: 905 = 307 for another unit (Dolgal)
                        self.fire(905, b.attacker, player=i)
            b.stage = "retire"
            return
        if b.stage == "retire":
            pd = self.p[d]
            for u in list(pd.gc) + list(self.p[1 - d].gc):
                self.retire(u)                      # guardians retire (10.7.1.10): event 47 (both GCs: action 176)
            for p, u in b.targets:
                if b.hits.get(u) and p != "VC" and pd.circles.get(p) == u:
                    self.log(f"  {self.name(u)} is retired")
                    self.retire(u)
            b.stage = "close"
            return
        if b.stage == "close":                      # "end of that battle" abilities (10.8)
            self._close_events(i, b)
            for dl in [x for x in self.delayed if x["when"] == "battle"]:
                self.delayed.remove(dl)
                self._fire_delayed(dl)
            b.stage = "closed"
            return
        if b.stage == "closed":
            for ins in self.inst.values():
                if ins.mods:
                    ins.mods = [m for m in ins.mods if m[2] != -1]
                if ins.status:
                    ins.status = [s for s in ins.status if s[1] != -1]
                if ins.granted:                                 # abilities given until end of that battle
                    ins.granted = [x for x in ins.granted if x[2] != -1]
            for pl in self.p:
                pl.granted = [x for x in pl.granted if x[2] != -1]
                pl.effects = [e for e in pl.effects if e[2] != -1]   # player statuses until end of that battle
            self.battle = None
            self.phase = self._battle_return or "battle_start"   # (an effect's attack returns to its phase)
            self._battle_return = None

    def _close_events(self, i, b):
        """close_step_events 0x1400cffd0, on the attacker's record (its circle when it attacked), then 16 to both players: a rear-guard
        attacker 130 (back center), 357 (back row), 221 / 318; 11, 94; a vanguard attacker 129 / 158. Per attacked unit:
        a vanguard 37 / 123 (+ 167 if hit), a rear-guard 49; 290 (attacker on RC; to the opponent, the attacked unit as
        the event card, the attacker as source); not hit: 304 (to the opponent) and 305 (attacker on VC); 417 (to the
        opponent, attacker as source), 299 (the attacked unit as source). Per booster: 121 (attacker on VC) / 160
        (on RC), 21; boosted: 107 / 347 (the booster as filter card). Not mirrored: 270
        (helpers unread)."""
        atk = b.attacker
        alive = atk in self.inst
        on_vc, on_rc = b.atk_pos == "VC", b.atk_pos in RCS
        if alive:
            if on_rc and b.atk_pos == "BC":
                self.fire(130, atk, player=i)
            if on_rc and b.atk_pos in BACK:
                self.fire(357, atk, player=i)
            if self.pos_of(atk) is not None:
                self.fire(11, atk)
            self.fire(94, atk, fsub=atk, player=i)
            dc = [u for u in getattr(b, "drive_cards", []) if u in self.inst]   # close step 0x1400d01d5 / 022d / 0275:
            if any(self.card(u).grade == 3 for u in dc):    # your drive check of this battle revealed a grade 3 (10), a
                self.fire(10, atk, player=i)                # grade 3 or greater card (66), a trigger unit (67)
            if any(self.card(u).grade >= 3 for u in dc):
                self.fire(66, atk, player=i)
            if any(self.card(u).trigger_kind for u in dc):
                self.fire(67, atk, player=i)
            if self.grade(atk) == 3:
                self.fire(142, atk, player=i)               # 0x1400d0346: the attacker's grade == 3
            if on_vc:
                self.fire(129, atk, player=i)
                self.fire(158, atk, player=i)
            if on_rc:
                self.fire(221, atk, player=i)
                self.fire(318, atk, player=i)
        if alive and b.targets and not any(b.hits.get(u, False) for _, u in b.targets) and _gf.has("qq_nohit_667"):
            self.fire(667, atk, player=i)                   # collab_qq.c event 667: the attack of your unit did not hit
        for p, u in b.targets:
            hit = b.hits.get(u, False)
            if alive:
                if p == "VC":
                    self.fire(37, atk, player=i)
                    self.fire(123, atk)
                    if u in self.inst and self.grade(u) >= 3:
                        self.fire(92, atk)                  # close_step_events 0x1400d04cd: the target's grade >= 3
                    if hit:
                        self.fire(167, atk)
                else:
                    self.fire(49, atk)
            if u in self.inst:
                if on_rc and alive:
                    self.fire(290, u, fsub=atk)
                if not hit:
                    self.fire(304, u, player=1 - i)
                self.fire(417, u, fsub=atk if alive else None)
            if alive:
                if not hit and on_vc:
                    self.fire(305, atk, player=i)
                self.fire(299, atk, fsub=u if u in self.inst else None)
        bst = b.booster
        if bst is not None and bst in self.inst and alive:
            if on_vc:
                self.fire(121, bst, fsub=atk)
            if on_rc:
                self.fire(160, bst, fsub=atk)
            if self.pos_of(bst) is not None:
                self.fire(21, bst, fsub=atk)
                self.fire(413, bst, fsub=atk)               # 0x1400d069c, with 21
            self.fire(107, atk, fsub=bst)
            self.fire(347, atk, fsub=bst)
        for p in (0, 1):                                    # close_step_events 0x1400d089f / 0x1400d08df: event 16 with an
            self.fire(16, None, player=p)                   # empty card ref to fighter g+0x690 then g+0x698 (2026-12-01:
            #                                                 Ziegenburg G-BT11/006 #3 resolved in game; vgsim never fired 16)

    def _fire_delayed(self, dl):
        ab = self.ability_of(dl["cid"], dl["index"])
        if ab is None:
            return
        held = dl.get("held", ())
        # a move keeps statuses 15 / 35 (zone_change_status_reset 0x140168ad0): a holder still runs the row wherever the
        # event walk reaches it (111835 #78: Stationery Hero's end-of-turn row ran from the soul); the removed zone /
        # trigger zone are not walked. Soul and deck are proven (231205 #24: Evil Ferret BT05/034 #2, its ACT cost put it on
        # the deck bottom, still ran); the other zones are INFERRED from fire()'s holder walk. A card moved by the SAME resolution is the stale case, dropped when it was scheduled.
        walked = ("circle", "hand", "drop", "soul", "gc", "order_zone", "bind", "damage", "crests", "gauge", "arms",
                  "ride_deck", "legion", "deck")
        moved = [u for u, z, pos in held if u not in self.inst or self.zone_of(u) not in walked]
        if moved and len(moved) == len(held):                                   # 2026-11-15: the game drops it (BT13/048 Gadriel in game 2026-11-12; donor
            frame = ip.Frame(ab, dl["owner"], dl["holder"], dl["cid"], "delayed", {})   # recheck of BT15/069 / 071, retail
            self.log(f"  {self.name(dl['holder'])}: delayed row not run, its card moved ({', '.join(self.name(u) for u in moved)})")
            self.unknown("delayed row held by a card that moved since: not run (as the game)",
                         ", ".join(self.name(u) for u in moved), frame)   # BT09/046 has the same limit): reported, not fired
            return
        # 2026-11-19: statuses 15 / 35 (AppendThatBattle/TurnEndAutoAbility) append the row to the card HOLDING the status
        # (ability_is_original 0x140118e30: "a delayed ability held by a status 0xF/0x23 of its card"), so the event walk runs
        # it as that card's ability: "this unit" (0x210000) = the target, as a given row; a player / no-card target keeps
        # the scheduler (Super-shape rows G-TCB02/019 / 022 / 044, G-BT09/018 / 035)
        holders = [u for u, _z, _p in held if u in self.inst and u not in moved]   # a moved target lost its status (its copy
        #                                                 is dropped); the others still run
        if not holders:
            if dl.get("cards", False):                  # 2026-11-29: a card target that held no card (nothing called) put
                self.log(f"  {self.name(dl['holder'])}: delayed row not run, its target held no card")   # no status
                return                                  # anywhere; it fell back to the scheduler (G-BT13 Genma on VC
            holders = [dl["holder"]]                    # returned itself to hand, 311 crashes)
        for h in holders:
            self.standby.append({"player": dl["owner"], "holder": h, "ab": ab, "cid": dl["cid"],
                                 "ctx": dict(dl["ctx"], delayed_row=True, scheduler=dl["holder"])})

    def _still_in_battle(self):
        b = self.battle
        return self.p[self.tp].circles.get(b.atk_pos) == b.attacker and \
            any(self.pos_of(u) == p for p, u in b.targets if u in self.inst)

    def _phase_end(self):
        """End phase (9.11): unlock the turn player's locked cards, then "at the end of turn" abilities."""
        i = self.tp
        pl = self.p[i]
        for p_ in self.p:                                   # 9.11.6 / 6.9.5: attached units to RCs at rest
            for a in list(p_.attached):
                self.detach(a, rest=True)
        if self.break_legion is not None and self.break_legion[1] == self.turn:   # bt17.c action 908: the noted Legion mate is
            pj = self.p[self.break_legion[0]]                                   # collected by the end phase's unattach: to drop
            for m in pj.legion:
                pj.drop.append(m)
                self.inst[m].zone = "drop"
                self.log(f"  {self.name(m)} (Legion mate) is put into the drop zone (action 908)")
            pj.legion = []
            self._cc = None
        self.break_legion = None
        self.fire(70, None, player=i)                       # at the beginning of your end phase
        bombed = [c for c in RCS if ip.BOMB_ID in pl.markers.get(c, ()) and pl.circles[c] is not None]
        for c in bombed:                                    # markers.c 479: at the end of the turn of the player whose
            self.fire(479, pl.circles[c], player=1 - i)     # circle holds the Bomb, a unit is on it; then the Bomb's own
        self.remove_bombs(i, bombed)                        # AUTO removes it
        for pos, u in pl.circles.items():
            if pl.keep_locked_turn == self.turn:
                break                                       # action 560: they stay locked this end phase
            if u is not None and self.inst[u].locked:
                if self.keep_locked_cards.get(u) == self.turn:
                    continue                                # bt17.c action 906: this chosen card stays locked
                # unlock (7.31): the exe's end_phase_unlock (0x1400daacc) builds the same FightActUnlock as an effect
                # (vf38 0x1400eae30: 242 to both, 233 to the owner, 231), g-engine RE 2026-11-27: was 242 only here
                self.unlock(u)
        for dl in [x for x in self.delayed if x["when"] == "turn" and x["turn"] <= self.turn]:
            self.delayed.remove(dl)
            self._fire_delayed(dl)
        for j in (i, 1 - i):                                # FightEndPhase sub_1400d9f20: fire_event(player, 35) for both
            self.fire(35, None, player=j)                   # players, to every card (innate / given rows; 2026-11-12 BT13/048)
            self.fire(45, None, player=j)                   # 0x1400d9f7a: then 45 "at the end of each turn" (D-BT02/086), same loop
        for j in (0, 1):
            for cid, idx, until, holder in list(self.p[j].granted):
                a = self.ability_of(cid, idx)
                if a is not None and any(e & 0xFFFF == 35 for e in a.events) and j == i:
                    self.standby.append({"player": j, "holder": holder, "ab": a, "cid": cid, "ctx": {}})
        self.phase = "end2"

    def _phase_end2(self):
        i = self.tp
        t = self.turn
        self._stride_end(i)
        for ins in self.inst.values():
            if ins.mods:
                ins.mods = [m for m in ins.mods if not (m[2] == -1 or 0 < m[2] <= t)]
            if ins.status:
                ins.status = [s for s in ins.status if not (s[1] == -1 or 0 < s[1] <= t)]
            if ins.granted:
                ins.granted = [x for x in ins.granted if not (x[2] == -1 or 0 < x[2] <= t)]
            ins.no_drive = False
        for pl in self.p:
            pl.granted = [x for x in pl.granted if not (x[2] == -1 or 0 < x[2] <= t)]
            pl.effects = [e for e in pl.effects if not (0 < e[2] <= t)]
        self.log(f"{self.pname(i)} ends the turn")
        self.phase = "turn_start"

    # ------------------------------------------------------------------ checks
    def validate(self):
        """Every card in exactly one place and its zone field right; a vanguard on each VC. Raises AssertionError."""
        seen = {}
        for pl in self.p:
            zones = {z: getattr(pl, z) for z in ZONES}
            zones.update({c: [u] for c, u in pl.circles.items() if u is not None})
            for zname, z in zones.items():
                for u in z:
                    assert u not in seen, f"card {u} in {seen.get(u)} and {zname}"
                    assert self.inst[u].owner == (pl.idx if zname != "prison" else 1 - pl.idx),                         f"card {u} in the wrong player's {zname}"
                    want = "circle" if zname in CIRCLES else zname
                    assert self.inst[u].zone == want, f"card {u} in {zname} says {self.inst[u].zone}"
                    seen[u] = zname
        assert len(seen) == len(self.inst), f"{len(self.inst) - len(seen)} cards in no zone"
        for pl in self.p:
            assert pl.circles["VC"] is not None, "no vanguard"
        return True

    def summary(self):
        return {"winner": self.winner, "reason": self.end_reason, "turns": self.turn,
                "damage": [len(p.damage) for p in self.p], "first": self.first,
                **{k: v for k, v in self.stats.items() if k not in ("abilities", "unknown")}}
