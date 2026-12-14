"""vgsim milestone 2: an interpreter for the game's own ability rows (7144-byte FightTableAbility rows).

One Frame runs one ability the way the exe does (vgdd2-ability-patterns memory):
  - steps in order; inside a step: conditions -> costs -> selects -> effects;
  - a false step-0 condition cancels the whole ability, a false condition in a later step skips only that step;
  - costs are paid all at once; AUTO costs are optional ("you may pay"), ACT / order step-0 costs are mandatory and
    paid when the ability is played; an AUTO's step-0 cost not paid ends the whole ability (exe: ResolveAbility state
    3 -> 6), a later step's cost not paid skips the rest of its step (Activate state 4 -> 2);
  - a select that needs a player choice pauses the frame: the engine sets game.pending and the answer comes back in
    frame.answer; selections stay in slots 0-2 (targets 0x1b/0x1c/0x1d) until a later select replaces them;
  - entries with cond_kind 18 run only for the chosen option (select number mode 4).
CONT rows are not run by frames: Game._cont() evaluates their steps (at most 4) whenever numbers or restrictions are
read.

Code tables at the bottom (CONDITIONS, COSTS, ACTIONS, EVENTS, ZONES) say what each implemented value means and
whether that meaning is read off the exe/memories ("known") or off card text only ("inferred": check in game).
"""
from __future__ import annotations

import itertools
import collections
import json
from pathlib import Path

from . import carddb as cdb
from .game_features import has as _gf_has   # private vgsim numbers run only when the installed engine has them
from .game_features import engine_piece as _gf_piece, AZ918_CTX_MARK   # card-fixer 2026-12-05: 918 dead before the fix

FRONT = ("FL", "VC", "FR")
BACK = ("BL", "BC", "BR")
RCS = ("FL", "FR", "BL", "BC", "BR")
COLUMN = {"FL": "L", "BL": "L", "VC": "C", "BC": "C", "FR": "R", "BR": "R"}
UPTO = 256          # select chooser: "up to N"
ONE_OR_MORE = 0xFFFF
DUR_TURN, DUR_BATTLE, DUR_OPP_NEXT, DUR_YOUR_TURN = 1, 2, 4, 0x80000
# select number modes whose request kind is 0x10 in select_kind_setup 0x140311a50 (data/exe_select_mode_cases.txt):
# the card is called to a circle the player picks. 0x11 / 0x14 / 0x27 / 0x22 / 0x26 / 0x2E also set request flags
# (+0x291, +0x28f, +0x288 = total grade, +0x284 ...) that are not mirrored beyond mode 0x22's total grade.
CALL_MODES = {2, 9, 13, 17, 20, 28, 31, 34, 37, 38, 39, 45, 46,
              25}                                         # 25: request kind 0x1b = a card, then its circle (action 241)
DUR_FIGHT = 3
HIST_0x11 = 0x11                                          # history kind 0x11: a card returned to hand (dzbt11_e5.c notes)
HIST_VG_HIT = 0xA           # SelfVanguardHit: one record per unit hit by your vanguard's attack (0x1400d1724, rear-guards too)
HIST_RIDE_EFFECT = 0x10     # Ride with flag 0x10 "by a card's effect" (condition 102's query; normal rides are not kept)
# This ability's result list (game+0x6b0+0x2540, written by 0x1400c7480 from the acts, read by 0x1402df470 for condition
# kinds 45/33, 28/134, 59, 159, 210): one record per thing an act did while the ability resolves, costs included (no
# player filter). Types vgsim records:
RES_DISCARD = 2             # FightActDiscard (discard_act 0x14033175a): a card was discarded (also cost cards that are not
#                             units on a circle, pay function 0x140321950)
RES_CALL = 3                # FightActCall / FightActCallGuardian: a card was called (to RC or to GC)
RES_EB = 0x31               # FightActEnergyBlast: energy was paid (condition 308)
RES_CB = 7                  # FightActCounterBlast: a damage card was turned face down (CB costs 1/14)
RES_RETIRE = 8             # FightActRetreat (0x1403389e0): a unit was retired (actions 15/20, retire costs 7/19/29, a
#                             unit on a circle paid for cost 3/12)
RES_CHOSEN = 0x1A           # a select chose cards (select_chosen_events 0x14031b15c) or a cost part paid cards
#                             (execute_cost_part 0x1403228b7)
RES_DECK_SEARCH = 0xB       # select_chosen_events 0x14031b4ca: a select over the deck chose cards (condition 76: shuffle)
RES_APPEND = 0x33           # FightActAppendAdditional: a status was given (condition 323's inline query)
RES_PUT_DAMAGE = 950        # ours gc1.c (test build, 2026-11-20): FightActPutDamageZone per card (condition 1084)
RES_LOCK = 951              # ours gc1.c (test build, g-gaps 2026-11-29): FightActLock per card (condition 1094 type 951)
RES_TO_DECK = 0x24          # FightActReturnDeck: a card was put into the deck (top or bottom; costs 10/11/20 too)
_ENGINE = None


def unlock_noted(g, cid):
    """unlocktarget.c: the units noted this turn for card `cid`'s unlock ability that can still be reached (on their circle,
    not locked again), each once, oldest note first."""
    out = []
    for c, u, t in g.unlock_notes:
        if c == cid and t == g.turn and u in g.inst and g.pos_of(u) is not None and not g.inst[u].locked and u not in out:
            out.append(u)
    return out


def engine_at_least(n):
    """Is the installed engine (mods/shared/native/dinput8_test.dll, highest "10.6.N" string) 10.6.n or newer? vgsim
    applies our engine hooks only from the version that has them."""
    global _ENGINE
    if _ENGINE is None:
        import os
        import re
        if os.environ.get("VGSIM_ENGINE"):               # test an engine that is built but not installed yet
            _ENGINE = int(os.environ["VGSIM_ENGINE"])
            return _ENGINE >= n
        if cdb.POOL == "super":                           # the Super mod runs its own engine: none of our hooks
            _ENGINE = 0
            return False
        from . import game_features as _gfm             # 2026-12-02 cut-over: the modelled DLL (VGSIM_ENGINE_DLL, else the play
        dll = _gfm.modelled_dll() or _gfm.DLLS[0]       # install I:\Dear Days 2 Author), no ModLoader dinput8_test.dll any more
        try:
            _ENGINE = max(int(x) for x in re.findall(rb"10\.6\.(\d+)", dll.read_bytes()))
        except (OSError, ValueError):
            _ENGINE = 0
    return _ENGINE >= n


_G_TEST = None


def g_test():
    """The G-era test engine pieces (compiled only with DD2_G_TEST: tleap.c, gpower.c, gc1.c, gbt01.c event 913, clanfmt.c
    "all clans") - NOT in any installed engine, whatever its version (the user's rule, 2026-11-14). On with VGSIM_G_TEST=1,
    as the G test sets' runs and tests set it. Unset, with a modelled DLL (VGSIM_POOL=author / VGSIM_ENGINE_DLL): on when that
    DLL is a G test build (its gc1.c self-test lines; the I: play install is one since 1.8.4x-T, 2026-12-05 vgsim-lead)."""
    global _G_TEST
    if _G_TEST is None:
        import os
        env = os.environ.get("VGSIM_G_TEST")
        if env is None and (os.environ.get("VGSIM_ENGINE_DLL") or os.environ.get("VGSIM_POOL", "").strip().lower() == "author"):
            gf = _gf_mod()
            _G_TEST = gf._dll_has(str(gf.modelled_dll()), b"Success (before)")   # only under #ifdef DD2_G_TEST
        else:
            _G_TEST = env == "1"
    return _G_TEST


def our_action(a, now):
    """Our BT15 engine actions are 900-903 since engine 10.6.89 (donor DZ-LBT02.0.0 took 560/561 for its next [CB] /
    discard reductions); before that they were 560-563. `now` = the number today."""
    return a == (now if engine_at_least(89) else now - 340)


OPP_LOWS ={0xE, 0xF, 0x10, 0x11, 0x13, 0x14, 0x18, 0x65, 0x12, 0x6D, 0x3F}
CHOOSE_OPP = 1      # select chooser low byte 1: the opponent chooses (257 = the opponent chooses up to N)


def cmp(a, op, b):
    """eCompare (ecompare 0x1402c8220): 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=; 0 = no comparison; any other op = false."""
    op &= 0xFFFF
    return {0: True, 1: a >= b, 2: a <= b, 3: a > b, 4: a < b, 5: a == b, 6: a != b}.get(op, False)


class Frame:
    """One ability being resolved."""

    def __init__(self, ab, owner, holder, cid, kind, ctx=None):
        self.ab, self.owner, self.holder, self.cid, self.kind = ab, owner, holder, cid, kind
        self.ctx = dict(ctx or {})
        self.k, self.part, self.i = 0, "cond", 0
        self.sel = {0: [], 1: [], 2: []}
        self.option = None
        self.answer = None
        self.asked = None
        self.step_done = {}
        self.picks = []
        self.paid = []              # cards paid for costs (all entries), in order
        self.paid_by_entry = {}
        self.cost_choice = {}
        self.cost_ok = None
        self.called = []            # units called by this ability (target 0x1f0000)
        self.results = []           # this ability's result list: (RES_* type, card), in order
        self.moved_last = []        # cards moved by the last effect (target 0x7c0000, inferred)
        self.soul_put = False
        self.prepaid = False        # ACT / order: step-0 costs were paid when it was played
        self.column = None          # the column a select mode 3 chose ("L" / "C" / "R"; zone lows 0x22 / 0x3f)
        self.options = []           # the options picked in a choice of several (the game's choice result list)
        self.picked = None          # the options action 502 remembered (dzbt11_e3.c; condition 1124)
        self.done = False

    def key(self):
        return (self.cid, self.ab.index)


# ---------------------------------------------------------------- filters and zones
def _pairs(sel, prefix=""):
    if not prefix and sel.get("zone", 0) >> 16 in UNFILTERED_HIS:   # the attacker / boosted list: never filtered (below)
        return []
    n = sel.get(prefix + "filters", 0)
    # VGDD2.exe build_card_query 0x1400b9740 loops [sel+4] pairs from sel+8 with NO cap: a 4th pair is the row's grade /
    # grade_compare slot (sel+0x20 = type word + join word, sel+0x24 = value), e.g. G-CB03/026 Sunshine Clear grade 18 / 1
    names = [("filter", "filter_value"), ("filter2", "filter2_value"), ("filter3", "filter3_value"), ("grade", "grade_compare")]
    out = []
    for f, v in names[:max(0, min(4, n))]:
        out.append((sel.get(prefix + f, 0), sel.get(prefix + v, 0)))
    return out


def _target_pairs(e):
    out = []
    n = e.get("target_filters", 0)
    if n >= 1:
        out.append((e["target_filter"], e["target_filter_value"]))
    if n >= 2:
        out.append((e["target_filter2"], e["target_filter2_value"]))
    return out


def delayed_retire_lost(f, e):
    """A delayed row's retire that retired nobody in game (INFERRED from 3 recordings, 2026-12-05): target 0x86 (165938
    Sleepy Tapir #2, 111835 Stationery Hero #3; retail never uses it), or "this unit" 0x21 in a row held by ANOTHER card
    than the one that scheduled it (111835 Bigbelly #3 held by the called Koala). Retail shapes keep working: 0x21 held by
    the scheduling card itself (D-BT08/016 Maple and 14 more), 0x7b / 0x6b / 0x6f (card-fixer, 2026-12-05)."""
    if not f.ctx.get("delayed_row"):
        return False
    hi = (e.get("target", 0) >> 16) & 0xFFFF
    if hi == 0x86:
        return True
    # 0x21 held by another card: lost on v10.6.293 (vt107, 111835 Koala) but RETIRED on v10.6.307 (vt109, 163818 end of
    # turn 5: engine log "retire batch 26: card 31319", Bigbelly's row on the called Crayon Tiger). INFERRED version gate
    # (the change between the two builds is not traced); a modelled DLL without a version string counts as new
    v = _gf_mod().modelled_version()
    return hi == 0x21 and f.holder != f.ctx.get("scheduler") and 0 < v < 307


def filter_ok(g, uid, ftype, value, record=False):
    """record=False: a card query (selects / costs / conditions; exe query_filter_pair 0x1400b9060, default = no
    criterion). record=True: a trigger's filter pair (record_filter_pairs 0x1400b1e20, default = false)."""
    c = g.card(uid)
    t = ftype & 0xFFFF
    if record and t in (9, 14):              # record_filter_pairs default cases (0x1400b1f9c: false)
        return False
    if not record and t in (0, 14, 24, 25):  # query_filter_pair default cases (0x1400b94d6: no criterion added; its switch
        return True                          # index is type - 1: vgre's labels 13 / 23 / 24 = types 14 / 24 / 25)
    if t in (1, 9):                          # same name as card `value` (names a status 119 adds count)
        return g.db[value].name in g.names(uid) if value in g.db else c.id == value
    if t == 2:                               # query_add_name (contains) -> card_names(card, 0, 0) 0x140117100 = base names + extra
        if cdb.has_name_part(c, value, g.parts):   # names 0x140115a40: a G unit (card_kind_value 4) adds its heart's name
            return True                      # (sub_1401165f0 reads card +0xE4; 2026-12-01 bugs 4 / 9, exe read, not seen in game)
        h = g.heart_of(uid) if c.type == cdb.T_G and g.inst[uid].zone == "circle" else None
        return h is not None and cdb.has_name_part(g.card(h), value, g.parts)
    if t == 15:                              # WITHOUT the name part (D-BT09/005 "all have Diabolos" = none without)
        return not cdb.has_name_part(c, value, g.parts)
    if t == 3:
        return value not in g.db or g.db[value].name not in g.names(uid)
    if t == 4:                               # 1 normal unit, 2 trigger unit, 3 token
        if value == 3:
            return g.inst[uid].token
        return (c.type == cdb.T_TRIGGER) if value == 2 else (c.type == cdb.T_UNIT)
    if t == 5:                               # order kind: 1 normal, 2 blitz, 3 set (criterion 11, carddb.TYPE_TABLE)
        return c.order_kind == value
    if t == 8:                               # has an ability with header keyword V: the unit's current rows (printed, not the
        if uid in g.inst:                    # hidden ones, + granted: G-CB01 "in harmony" = the keyword 47 row the Harmony AUTO
            return any(a.keyword == value for a, _giver in g.abilities_of(uid))   # grants until end of turn, 2026-11-14)
        return any(a.keyword == value for a in c.abilities if a.kind != 0)
    if t == 10:                              # card kind: 1 unit, 2 order
        return c.is_unit if value == 1 else c.is_order
    if t == 13:
        return c.nation == value
    if t == 6:                               # order category (criterion 0xC, 0x1401193b0: an order whose category is V)
        return c.is_order and c.category == value
    if t == 7:                               # race (criterion 7 -> 0x140049270: master +0x30..+0x38 holds V)
        return value in c.races
    if t == 16:                              # clan (only that clan; clanless fails, Supplement B note)
        return g.clan_of(uid) == value or value in g.extra_clans(uid)
    if t == 931 and _gf_piece(_gf_mod().KALEB_931_MARK):   # kaleb_clan.c: the PRINTED clan is not V (card_clan_of; Tetsugai /
        return c.clan != value                               # "is also" clans never count; clanless passes any V != 0)
    if t == 932 and _gf_piece(_gf_mod().KALEB_LOWEST_MARK):   # kaleb_clan.c: the lowest power among its owner's rear-guards
        own = g.inst[uid].owner                                   # (circles other than VC; ties pass)
        return all(g.power(u) >= g.power(uid) for k, u in g.p[own].circles.items() if u is not None and k != "VC" and u != uid)
    if t == 901 and engine_at_least(138):    # mod engine (approxfix.c, 10.6.138): the card is a Legion mate (attached)
        return any(uid in p_.legion for p_ in g.p)
    if t == 902 and engine_at_least(138):    # approxfix.c: on the column (same / behind circle) of the front-row RC the opponent's
        n = g.col_note.get(1 - g.inst[uid].owner)                    # card left, noted by trigger marker 0x104 this turn
        q = n[1] if n and n[0] == g.turn else None
        pos = g.pos_of(uid)
        return q in ("FL", "FR") and pos is not None and pos != "VC" and COLUMN.get(pos) == COLUMN.get(q)
    if t == 904 and g_test():    # gc1.c (10.6.158 test build): grade == the grade of select 0's first card + value
        f = g.frames[-1] if g.frames else None
        if f is None:
            return False
        frozen = f.ctx.get("sel_frozen")
        chosen = [x for x in _units(frozen[1][0] if frozen and frozen[0] == f.k else f.sel[0]) if x in g.inst]
        v = value - (1 << 32) if value >= 1 << 31 else value
        return bool(chosen) and g.grade(uid) == g.grade(chosen[0]) + v
    if t == 911 and g_test():    # gc1.c (10.6.158 test build): face down (G-CMB01/001 Egorg's bind zone count)
        return g.inst[uid].face_down
    if t == 912 and g_test():    # gc1.c (test build): value 1 = {REST}, 0 = {STAND} (the Super's filter 9 0x28000001 / 0)
        return g.inst[uid].rested == (value == 1)
    if t == 910 and g_test():    # gc1.c (10.6.158 test build): shares a name with a unit on its owner's VC (the vanguard
        o = g.inst[uid].owner                # or its Legion mate; G-BT04/102 Hollyhock Knight's per-x count)
        v = g.vg(o)
        names = set()
        for u in ([v] + [m for m in g.p[o].legion if m in g.inst]) if v is not None else []:
            names |= g.names(u)
        return bool(g.names(uid) & names)
    if t == 909 and (g_test() or engine_at_least(198)):    # gc1_live.c (installed 10.6.198; test build since 10.6.158): the card has a Legion ACT (gen_legion_ids.py's pattern)
        from .legion_text import has_legion_act
        return has_legion_act(c)
    if t == 908 and g_test():    # gc1.c (10.6.158 test build): the card's PREVIOUS position is in the mask (bit n =
        ins = g.inst[uid]                    # ePosition n: exe_zones.POSITIONS; a circle by its name)
        from .exe_zones import POSITIONS
        inv = {v: k for k, v in POSITIONS.items()}
        prev = inv.get(ins.prev_pos) if ins.prev_zone == "circle" else inv.get(ins.prev_zone)
        return prev is not None and bool(value & (1 << prev))
    if t == 907 and g_test():    # gc1.c (10.6.158 test build): the card's current position is in the mask (bit n =
        from .exe_zones import POSITIONS     # ePosition n; gc1_pos_filter reads ANY position (CARD_ZONE < 31): deck 8 too
        inv = {v: k for k, v in POSITIONS.items()}   # (g-gaps-8 2026-11-30: G-TCB01 / G-BT13 / G-CB07 "put into your deck from RC")
        pos = inv.get(g.pos_of(uid)) if g.zone_of(uid) == "circle" else inv.get(g.zone_of(uid))
        return pos is not None and bool(value & (1 << pos))
    if t == 906 and (g_test() or engine_at_least(198)):    # gc1_live.c (installed 10.6.198; test build since 10.6.158): the card's previous position was a front (1) / back (2)
        ins = g.inst[uid]                    # row RC (record +0x12: ePosition 3 / 4, 2 / 5 / 6)
        rows = {1: ("FL", "FR"), 2: ("BC", "BL", "BR")}.get(value, ())
        return ins.prev_zone == "circle" and ins.prev_pos in rows
    if t == 905 and (g_test() or engine_at_least(199)):    # tleap.c (installed from 10.6.199) (ours, 10.6.158): a card its owner's Time Leap remembered (action 914)
        return uid in g.time_leaped[g.inst[uid].owner]
    if t == 919 and _gf_piece(_gf_mod().GC1_GGUARD_MARK):   # gc1.c G guardian package (in the DLL): a G guardian = no Stride row
        return not any(a.kind == 8 for a in g.card(uid).abilities)
    if t == 916 and g_test():                # gc1.c gfix (2026-11-21): NO row with header keyword V (filter 8 negated;
        return not filter_ok(g, uid, 8, value)   # G-CB03/001 #2 "all of your units are in harmony" = none without kw 47)
    if t == 917 and g_test():                # gc1.c gfix: same column as the event card (last trigger record), either side
        f = g.frames[-1] if g.frames else None
        ctx = f.ctx if f is not None else {}
        s = ctx.get("subject")                 # the trigger record's circle at event time (+0x10), as gc1.c: the
        pos = ctx.get("subject_pos", g.pos_of(s) if s in g.inst else None)   # attacker may have left since
        own = ctx.get("subject_owner", g.inst[s].owner if s in g.inst else None)
        if pos not in COLUMN or own is None or g.zone_of(uid) != "circle":
            return False
        flip = {"L": "R", "R": "L", "C": "C"}
        col = COLUMN[pos]
        return COLUMN.get(g.pos_of(uid)) == (col if g.inst[uid].owner == own else flip[col])
    if t == 915 and g_test():                # tleap.c B15 (test build, 2026-11-19): placed by the resolving Time Leap ability
        src = g.__dict__.get("tleap_src")      # (the card whose ability ran 914 this turn); value 0 = and from the deck
        f = g.frames[-1] if g.frames else None
        return (src is not None and f is not None and src == (f.holder, g.turn)
                and (value == 1 or g.inst[uid].prev_zone == "deck"))
    if t == 918 and g_test():                # gc1.c g-engine P4 (test build): the resolving ability is your table row with
        f = g.frames[-1] if g.frames else None   # header keyword `value` (0 = any): "placed due to your magia ability" (28)
        ab = f.ab if f is not None else None
        return (ab is not None and f.owner == g.inst[uid].owner and (value == 0 or (ab.keyword & 0xFFFF) == value))
    if t == 914 and g_test():                # gc1.c (test build, G-BT07 Rescue): put into the drop zone by a keyword-56 row
        return (uid, g.turn) in g.__dict__.get("rescued", ())   # this turn, the card (it may have moved on: called to RC)
    if t == 913 and g_test():                # gc1.c (test build, G-FC03 014 / 019): NOT one of the cards chosen in select
        f = g.frames[-1] if g.frames else None   # `value` (0-2) of the ability resolving now (as 903 reads select 0)
        is_, k = bool(value & 0x100), value & ~0x100   # GC1_913_IS: value | 0x100 = IS one of them (fails closed)
        if f is None or not 0 <= k <= 2:
            return not is_
        frozen = f.ctx.get("sel_frozen")
        chosen = _units(frozen[1][0] if k == 0 and frozen and frozen[0] == f.k else f.sel[k])
        return (uid in chosen) == is_            # a step's selects read list 0 as it was when the step began (sel_frozen)
    if t == 903 and engine_at_least(152):    # gbt01.c (ours, 10.6.152): power <= the FIRST card chosen in select 0 of the
        f = g.frames[-1] if g.frames else None   # ability resolving now (the step's selects read the lists as frozen)
        if f is None:
            return False
        frozen = f.ctx.get("sel_frozen")
        chosen = [x for x in _units(frozen[1][0] if frozen and frozen[0] == f.k else f.sel[0]) if x in g.inst]
        return bool(chosen) and g.power(uid) <= g.power(chosen[0])
    if t in (190, 198, 199, 200, 206):       # the author's DZ-BT12 filters (engine 10.6.114, dzbt12_e1/e3/e5.c)
        return _dz12_filter(g, uid, t, value)
    if t == 900:                             # mod engine (bt17.c, ours): 1 = a card is on the circle behind this unit
        back = _engine().BEHIND.get(g.pos_of(uid))   # (front RC / VC -> the back row of its column; a locked card
        has = back is not None and g.p[g.inst[uid].owner].circles.get(back) is not None   # counts), 0 = none
        return has if value else not has
    if t == 130:                             # mod engine (bt12_e1.c): 1 = not the attacker or its booster, 0 = is
        b = g.battle
        busy = b is not None and uid in (b.attacker, b.booster)
        return not busy if value else busy
    if t == 17:
        return c.trigger_kind == value
    if t == 33:                              # the card's ORIGINAL (printed) name contains name part `value` (no "regarded as")
        return cdb.has_name_part(c, value, g.parts)
    if t == 32:                              # the card's ORIGINAL name is card `value`'s (filter case 0x1400b9467:
        return value in g.db and c.name == g.db[value].name   # the name criterion 2 with the "printed" flag)
    if t == 114:                             # mod engine (dzbt11_e2.c): one of the battle's first guardians (1) / not (0)
        first = g.battle is not None and uid in getattr(g.battle, "first_guards", ())
        return first == bool(value)
    if t == 140:                             # mod engine (retirebatch.c): retired from RC in the triggering card's batch
        return (uid in g.retire_batch and g.zone_of(uid) == "drop") == bool(value)
    if t == 170:                             # mod engine (lbt02_e5.c): has (1) / has no (0) printed clan icon
        return bool(c.clan) == bool(value)
    if t == 122:                             # mod engine (dzbt11_e4.c): has (1) / has not (0) Boost
        return g.has_skill(uid, cdb.SK_BOOST) == bool(value)
    if t == 105:                             # mod engine: same card name as a card in your order zone
        return any(g.card(o).name in g.names(uid) for o in g.p[g.inst[uid].owner].order_zone)
    if t == 100:                             # mod engine: 1 in [Mental Pollution], 0 not, 2 in it or on VC
        mp = g.has_status(uid, "mp")
        return mp or g.pos_of(uid) == "VC" if value == 2 else mp == bool(value)
    if 18 <= t <= 23:
        return cmp(g.grade(uid), t - 17, value)
    if 26 <= t <= 31:
        return cmp(g.power(uid), t - 25, value)
    return not record                        # unknown: no criterion in a query, false in a trigger's pair (see above)


def _query_frame(g):
    """The ability a query belongs to: the CONT being applied (Game._fctx), else the resolving frame."""
    return getattr(g, "_fctx", None) or (g.frames[-1] if g.frames else None)


def _dz12_filter(g, uid, t, value):
    f = _query_frame(g)
    h = f.holder if f is not None else None
    ins = g.inst.get(uid)
    if ins is None:
        return False
    if t == 190:                             # e1: linked as a gauge with THIS card (the unit it is on / its gauge)
        linked = h is not None and h in g.inst and (
            (ins.zone == "gauge" and ins.gauge_on == h) or (g.inst[h].zone == "gauge" and g.inst[h].gauge_on == uid))
        return linked == bool(value)
    if t == 198:                             # e3: name differs from every OTHER card of its owner in zones bits V
        if not value:
            return True
        pl = g.p[ins.owner]
        zones = [z for bit, z in ((1, "soul"), (2, "bind"), (4, "drop"), (8, "order_zone"), (0x10, "damage"), (0x20, "hand"))
                 if value & bit]
        mine = g.names(uid)
        return not any(o != uid and not g.inst[o].face_down and g.card(o).name in mine
                       for z in zones for o in getattr(pl, z))
    if t == 199:                             # e3: the card's owner is the query's player (1) / the other (0)
        return f is not None and (ins.owner == f.owner) == bool(value)
    if t == 200:                             # e3: name differs from every card put into a soul from an order zone this turn
        put = {r[1] for j in (0, 1) for r in g.p[j].turn_hist if r[0] == 24 and r[1] is not None}   # (history 24, both)
        shares = any(g.db[c].name in g.names(uid) for c in put if c in g.db)
        return not shares if value else shares
    if t == 206:                             # e5: placed onto the field this turn from your drop by your card with this
        lp = g.last_place.get(uid)           # card's name (or name part V)
        if lp is None or lp[0] != g.turn or not lp[1] or lp[2] is None or g.pos_of(uid) is None:
            return False
        src = g.db.get(lp[2])
        if src is None:
            return False
        same = h is not None and h in g.inst and g.card(h).name == src.name
        return same or (value > 0 and cdb.has_name_part(src, value, g.parts))
    return True


def _no_bind(g, player, u):
    """Action 672 (dzbt12_e4.c): `player` cannot bind cards with these names from a drop this turn."""
    return g.zone_of(u) == "drop" and any(p_ == player and t_ == g.turn and n_ in g.names(u)
                                          for p_, n_, t_ in g.dz12_notes.get("no_bind", ()))


def filters_ok(g, uid, pairs):
    """Criteria chain left to right: a pair is ORed with the next when its type's high half is 2, else ANDed."""
    if not pairs:
        return True
    res = filter_ok(g, uid, *pairs[0])
    for k in range(1, len(pairs)):
        join = pairs[k - 1][0] >> 16
        v = filter_ok(g, uid, *pairs[k])
        res = (res or v) if join == 2 else (res and v)
    return res


def fixed_total_low():
    """Our fixed-X total-grade select (dzbt11_e5.c, BT15/007 Venus Luquier): zone low 0xFD until engine 10.6.145, then 0xE3
    (donor DZ-LBT02.3.0 took 0xFD for collab_mk.c's Attack select, which vgsim does not mirror)."""
    return 0xE3 if engine_at_least(145) else 0xFD


# zone_low_qualifiers 0x1400b5f50 (2026-12-03, every case 2..0xA4 walked from its jump-table entry): only these lows read the
# selector's grade (+0x20) / compare (+0x24); low 0 / 1 (no case) and every other exe low IGNORE them (vgdd2-engine-selectors:
# "ignored with low 1"). Replay 20261201-094710 #36-#39: G-CB06/023 Globuladia's "grade 3 or greater Star-vader vanguard" (kind 5
# on 0x20001, grade 3 >=) passed under a grade 2 vanguard in game. The engine's own lows (> 0xA4) keep their handling.
GRADE_LOWS = frozenset({0x9, 0x11, 0x1B, 0x23, 0x2A, 0x2B, 0x2D, 0x2F, 0x31, 0x33, 0x34, 0x38, 0x3C, 0x3E, 0x42, 0x45, 0x4A,
                        0x4C, 0x50, 0x51, 0x52, 0x58, 0x5C, 0x5F, 0x61, 0x62, 0x6A, 0x6E, 0x72, 0x73, 0x74, 0x75, 0x77, 0x7E,
                        0x81, 0x83, 0x89, 0x8E, 0x8F, 0x94, 0x96, 0x98, 0x99, 0x9A, 0x9D, 0xA3})


def grade_read(sel):
    """the game reads this selector block's grade / compare (its zone low reads them, or an engine low)"""
    lo = sel.get("zone", 0) & 0xFFFF
    return lo > 0xA4 or lo in GRADE_LOWS


def _grade_ok(g, uid, sel):
    if sel.get("filters", 0) >= 4:                       # the grade slot is the 4th filter pair (_pairs), not a grade
        return True
    gc = sel.get("grade_compare", 0)
    if gc and not grade_read(sel):                       # the exe never reads it with this low (GRADE_LOWS)
        return True
    if gc and sel.get("zone", 0) & 0xFFFF in (0x77, 0x1B, 0x2A):   # VGDD2.exe 0x1400b709a: zone low 0x77 never reads the grade
        return True                                       # field; select mode 34 compares with the history-0x11 card.
        # 0x1B (0x1400b5fe5) / 0x2A: the ONE grade criterion is the row's compare against your vanguard's grade (zone_cards
        # applies it); the grade field is not read (2026-11-13, G-EB01/026 Davain "the same grade as your vanguard")
    if sel.get("zone", 0) & 0xFFFF == fixed_total_low():   # ours (10.6.86, dzbt11_e5.c): per-card criterion grade <= X
        return g.grade(uid) <= sel.get("grade", 0)  # whatever the compare (X = the select's grade)
    return not gc or cmp(g.grade(uid), gc, sel.get("grade", 0))


def zone_cards(g, owner, zone, f=None, holder=None, sel=None):
    """Cards (uids) a selector zone covers, before filters: the zone high's cards, then the zone low's qualifiers that
    zone_low (0x1400b5f50) applies to every query (post_low; idempotent with the ones _zone_cards applies itself)."""
    hi, lo = zone >> 16, zone & 0xFFFF
    if lo == 0xE8:                                        # dzbt12_e1.c: this card's gauge (any gauge name), whatever the high
        h = holder if holder is not None else (f.holder if f is not None else None)
        return [u for j in (0, 1) for u in g.p[j].gauge if g.inst[u].gauge_on == h] if h is not None else []
    if lo == 0xE1 and hi and engine_at_least(137):        # approxfix.c (10.6.137): the opponent's (q+0 as 0xE), not in the
        b = g.battle                                      # current battle (q+0x60B = 2: not the attacker +8, a booster
        busy = set()                                      # +0xBA0 or an attacked unit +0xBC8)
        if b is not None:
            busy = {b.attacker, b.booster, *b.extra_boosters, *b.target_uids()}
        return [u for u in _zone_cards(g, 1 - owner, hi << 16, f, holder, sel) if u not in busy]
    if lo in (0x15, 0x78) and hi:                         # zone_low kinds 21 / 120: player word 2 = both players (120:
        out = []                                          # + the front row, q+0x604)
        for who in (owner, 1 - owner):
            out += [u for u in _zone_cards(g, who, hi << 16, f, holder, sel) if u not in out]
        return [u for u in out if g.pos_of(u) in FRONT] if lo == 0x78 else out
    if lo == 0x8C and hi:                                 # case 140 (0x1400b7721): the opponent + flag 0x63c (0x14011e6a5:
        b = g.battle                                      # the card is in this battle's record list kind 6, sub_14014dd20)
        if b is None:                                     # = the units that intercepted (status 196's reader tests the
            return []                                     # same intercept bit; the record append itself is not read)
        return [u for u in b.guard_of if u in g.inst and g.inst[u].owner != owner and g.has_status(u, "intercepted")]
    if lo in (0x1D, 0x26) and hi:                         # cases 29 / 38 (0x1400b77db / 0x1400b7846): the last card of
        ref = _units(f.sel[0])[-1:] if f is not None else []   # select 0 (sub_14014cb40(store, 0)) becomes the query's
        if not ref or ref[0] not in g.inst:               # reference card + flag 0x61f (its column); none: q+0x5fc.
            return []                                     # 38 also switches to the opponent (sub_140126e60)
        return [u for u in _zone_cards(g, 1 - owner if lo == 0x26 else owner, hi << 16, f, holder, sel)
                if _same_column(g, u, ref[0])]
    if lo in (0xF2, 0xF3, 0xF9) and hi:                   # mod engine: the same column as the unit action 174 stored
        if lo == 0xF9:                                    # (0xF2 any row, 0xF3 back row) / as the RC this card was on
            ref_side = g.inst[holder].owner if holder is not None and holder in g.inst else None   # before its last
            col = COLUMN.get(g.inst[holder].last_rc) if ref_side is not None else None            # move (0xF9)
        else:
            rem = [u for u in (f.ctx.get("remembered", []) if f is not None else []) if u in g.inst]
            ref_side = g.inst[rem[0]].owner if rem else None
            col = COLUMN.get(g.pos_of(rem[0])) if rem and g.pos_of(rem[0]) in RCS else None
        if col is None:
            return []
        flip = {"L": "R", "R": "L", "C": "C"}
        out = _zone_cards(g, owner, hi << 16, f, holder, sel)
        return [u for u in out if COLUMN.get(g.pos_of(u)) == (col if g.inst[u].owner == ref_side else flip[col])
                and (lo != 0xF3 or g.pos_of(u) in BACK)]
    if lo == 0x81 and hi:                                 # case 129: flag 0x62f (a different name from this card:
        vg = g.vg(owner)                                  # cards_share_name mode 3 = not equal) + the grade criterion
        if vg is None:                                    # against your vanguard's grade with the row's compare
            return []                                     # (0x1400b600f)
        how = (sel or {}).get("grade_compare", 0) or 5
        return [u for u in _zone_cards(g, owner, hi << 16, f, holder, sel)
                if FLAG_TESTS[0x62F][1](g, u, holder) and cmp(g.grade(u), how, g.grade(vg))]
    if lo == 0xA4 and hi:                                 # case 164: a name not equal to your vanguard's
        vg = g.vg(owner)                                  # (query_add_same_name mode 3) + flag 0x62d (no keyword 0x11)
        names = g.names(vg) if vg is not None else set()
        return [u for u in _zone_cards(g, owner, hi << 16, f, holder, sel)
                if not (g.names(u) & names) and FLAG_TESTS[0x62D][1](g, u, holder)]
    if lo == 0x57 and hi:                                 # case 87 (0x1400b6ac3): the same name as your vanguard
        vg = g.vg(owner)                                  # (query_add_same_name) OR a Product (criterion 0xC = 0xE)
        names = g.names(vg) if vg is not None else set()
        return [u for u in _zone_cards(g, owner, hi << 16, f, holder, sel)
                if (g.names(u) & names) or (g.card(u).is_order and g.card(u).category == 0xE)]
    if lo == 0x1A3 and hi and g_test():                    # gc1.c gfix round 2 (G-FC03/006 Warp Drive): the opponent's cards,
        src, turn, n = g.__dict__.get("tleap_last", (None, None, -1))   # grade <cmp> the number of cards THIS card's last
        if f is None or src != f.holder or turn != g.turn or n < 0:     # 914 this turn remembered
            return []
        how = (sel or {}).get("grade_compare", 0) or 5
        return [u for u in _zone_cards(g, 1 - f.owner, hi << 16, f, holder, sel) if cmp(g.grade(u), how, n)]
    ref = REF_LOWS.get(lo) or (G_REF_LOWS.get(lo) if g_test() else None)
    if ref and hi:                                        # a zone low that compares with a card this ability handled
        what, rel, opp = ref
        refs = [u for u in _ref_cards(g, f, what) if u in g.inst]
        if not refs:
            return []                                     # q+0x5fc: matches nothing
        side_of = f.owner if lo in (0xEE, 0xEF, 0x1A0, 0x1A1, 0x1A2) and f is not None else owner   # B12: the ability owner (chooser 1 flips owner)
        base = _zone_cards(g, 1 - side_of if opp else side_of, hi << 16, f, holder, sel)
        if rel == "name":                                 # query_add_same_name_live: the last card (0x92: every card)
            names = set().union(*(g.names(r) for r in (refs if lo == 0x92 else refs[-1:])))
            return [u for u in base if g.names(u) & names]
        want = g.grade(refs[-1]) + {"grade+1": 1, "grade-1": -1, "grade-2": -2}.get(rel, 0)   # sub_1400b1de0: a grade criterion
        if want < 0:                                      # gc1.c B12: below grade 0 matches nothing
            return []
        how = (sel or {}).get("grade_compare", 0) or 5              # and the row's compare
        return [u for u in base if cmp(g.grade(u), how, want)]
    if lo == 0xE4 and hi and g_test():                    # gc1.c (test build): Dark Device = the game's 0x12 (the opponent's,
        h = holder if holder is not None else (f.holder if f is not None else None)   # this unit's column) + {STAND} q+0x5fe
        return [u for u in _zone_cards(g, 1 - owner, hi << 16, f, holder, sel)
                if h is not None and h in g.inst and _same_column(g, u, h) and not g.inst[u].rested]
    auto = LOW_AUTO.get(lo)
    if auto is not None and hi:                           # a zone low that is only a player switch + query flags
        out = []
        for who in {"me": (owner,), "opp": (1 - owner,), "both": (owner, 1 - owner)}[auto[0]]:
            out += [u for u in _zone_cards(g, who, hi << 16, f, holder, sel) if u not in out]
        return [u for u in out if all(FLAG_TESTS[fl][1](g, u, holder) for fl in auto[1])]
    if lo in (0x64, 0x65) and hi in (3, 0xC, 0xE):        # your (0x64) / the opponent's (0x65) locked cards (q+0x633;
        side = g.p[owner if lo == 0x64 else 1 - owner]    # 0x1400b7d49 / 0x1400b7d59) on the field
        return [u for c, u in side.circles.items() if u is not None and g.inst[u].locked and (hi == 0xC or c != "VC")]
    out = _zone_cards(g, owner, zone, f, holder, sel)
    return post_low(g, owner, lo, out, f, holder, sel)


def post_low(g, owner, lo, out, f, holder, sel):
    """Zone lows read from the exe (RE note vgdd2-engine-selectors, zone low qualifiers 0x1400b5f50)."""
    if lo not in POST_LOWS:
        return out
    if lo == 0x1B or lo == 0x2A:                          # grade <cmp> your vanguard's grade (criterion 1 with the row's
        v = g.vg(owner)                                   # grade_compare, value = the vanguard's grade); 0x2A: <= VG + 1
        vg = g.grade(v) if v is not None else 0
        if lo == 0x2A:
            return [u for u in out if g.grade(u) <= vg + 1]
        how = (sel or {}).get("grade_compare", 0)
        return [u for u in out if cmp(g.grade(u), how, vg)]
    if lo in (0xF, 0x7B, 0x7C, 0x10, 0x37, 0x9D):        # opponent's front / back row, FL, FR, back centre; 0x9D (case 157
        # 0x1400b7421) = back centre (q+0x60c, as 0x37) + a grade criterion from the row (resolve_number(grade), compare): _grade_ok
        want = {0xF: FRONT, 0x10: BACK, 0x7B: ("FL",), 0x7C: ("FR",), 0x37: ("BC",), 0x9D: ("BC",)}[lo]
        return [u for u in out if g.pos_of(u) in want]
    if lo in (0x3D, 0x4A):                                # no Sentinel (0x4A: + the grade compare, applied by _grade_ok)
        return [u for u in out if not g.card(u).sentinel]
    if lo in (4, 5):                                      # rest (q+0x5ff) / stand (q+0x5fe)
        return [u for u in out if g.inst[u].rested == (lo == 4)]
    if lo == 0x12 and holder is not None:                 # the opponent's, in this unit's column (q+0x61f)
        return [u for u in out if holder in g.inst and _same_column(g, u, holder)]   # the exe's column test: your left = their right
    if lo == 0x38:                                        # back row (q+0x605) + the row's grade compare (_grade_ok)
        return [u for u in out if g.pos_of(u) in BACK]
    if lo == 0x6D:                                        # the opponent's, face up (q+0x602)
        return [u for u in out if not g.inst[u].face_down]
    if lo in (0x6C, 0x58):                                # without keyword 17 (q+0x62d; 0x58: + the grade compare)
        return [u for u in out if not any(a.keyword == 17 for a in g.card(u).abilities)]
    if lo in (0x2E, 0x46):                                # the same (0x2E) / a different (0x46) name as your vanguard
        v = g.vg(owner)
        names = g.names(v) if v is not None else set()
        if v is not None and engine_at_least(173):        # legionname.c (donor v10.6.120): a D-Legion vanguard has both
            for m in g.p[owner].legion:                   # names, the mate's added with the game's own mode / join
                names |= g.names(m)
        return [u for u in out if bool(g.names(u) & names) == (lo == 0x2E)]
    if lo in (0x80, 0x82, 0xA1) and holder is not None:   # oracle zonelows 2026-11-12: other than this card (q+0x61d) with
        names = g.names(holder)                           # the same name (q+0x62c); 0x80 + front row (q+0x604), 0xA1 + back
        want = FRONT if lo == 0x80 else BACK if lo == 0xA1 else None   # row (q+0x605) (DZ-BT02/061, DZ-BT01/051, G-TD03/002)
        return [u for u in out if u != holder and g.names(u) & names and (want is None or g.pos_of(u) in want)]
    if lo == 0xE2:                                        # approxfix.c (10.6.143): the same name as one of your units (VC,
        names = set()                                     # Legion mate, RC); none = nothing. G-TD03/004 Full Bloom Dragon
        if engine_at_least(143):
            for u in [x for x in g.p[owner].circles.values() if x is not None] + [m for m in g.p[owner].legion if m in g.inst]:
                names |= g.names(u)
        return [u for u in out if g.names(u) & names]
    if lo == 0xE0:                                        # approxfix.c (10.6.137): the same name as a unit on your VC
        v = g.vg(owner) if engine_at_least(137) else None   # (your vanguard OR its Legion mate); no vanguard = nothing
        names = set()
        for u in ([v] + [m for m in g.p[owner].legion if m in g.inst]) if v is not None else []:
            names |= g.names(u)
        return [u for u in out if g.names(u) & names]
    if lo == 0x5C and holder is not None and holder in g.inst:   # zone_low kind 92: grade criterion + q+0x62f (a different
        names = g.names(holder)                           # name from this card: cards_share_name)
        return [u for u in out if not (g.names(u) & names)]
    if lo == 0x36:                                        # zone_low kind 54: front row (q+0x604) + other (q+0x61d)
        return [u for u in out if g.pos_of(u) in FRONT and u != holder]
    if lo in (0x55, 0x5D) and holder is not None and holder in g.inst:   # same / different name as this card
        names = g.names(holder)
        return [u for u in out if bool(g.names(u) & names) == (lo == 0x55)]   # 0x55: flag 0x62c only
        # (0x14011dfe7: cards_share_name(card, this card) is true for this card too: "a total of two cards with the
        # same card name as this card" counts it, DZ-BT12/058)
    if lo == 0x39:                                        # zone_low kind 57: back row (q+0x605) + {STAND} (q+0x5fe)
        return [u for u in out if g.pos_of(u) in BACK and not g.inst[u].rested]
    if lo == 0x42:                                        # zone_low kind 66: query_add_same_name(your vanguard, mode 3)
        v = g.vg(owner)                                   # = a different card name from your vanguard (+ the row's
        names = g.names(v) if v is not None else set()    # grade criterion, _grade_ok)
        return [u for u in out if not (g.names(u) & names)]
    if lo == 0x9B:                                        # zone_low kind 155: the persona ride icon (q+0x62a,
        return [u for u in out if g.card(u).persona]      # card_has_persona_icon) + face down (q+0x603: the ride deck)
    if lo == 0xF1:                                        # mod engine (vgdd2_engine.c zonehigh_hook): the zones only if
        v = g.vg(owner)                                   # your vanguard has a clan icon, else none
        return out if v is not None and g.clan_of(v) else []
    if lo == 0x5B:                                        # a card that was in the ride deck (q+0x62e)
        return [u for u in out if u in g.ride_deck_cards]
    if lo in (0x1E, 0x40):                                # in the {i:23} (0x1e) / {i:29} (0x40) state
        return [u for u in out if g.has_status(u, "state23" if lo == 0x1E else "state29")]
    if lo == 0x96:                                        # face down (q+0x603; ride deck cards are face down) + the
        return [u for u in out if g.inst[u].face_down or g.zone_of(u) == "ride_deck"]   # row's grade (_grade_ok)
    if lo == 0x53:                                        # only one clan (q+0x62b)
        return [u for u in out if g.clan_of(u) and not g.extra_clans(u)]
    if lo == 0x90 and holder is not None and holder in g.inst:   # face up (q+0x602) with the same name as this card
        names = g.names(holder)                           # (q+0x62c)
        return [u for u in out if not g.inst[u].face_down and g.names(u) & names]
    if lo == 0x32:                                        # other (q+0x61d) "Friends" (q+0x614: status 0x3e GetFriend)
        return [u for u in out if u != holder and g.flag(u, "friend")]
    if lo in (0x22, 0x3F) and f is not None:              # q+0x61f: in the chosen column (select mode 3), else the column
        if f.column is not None:                          # of the card chosen in select 0; 0x3f (zone_low kind 63) also
            cols = {f.column}                             # turns the query to the other player (sub_140126e60)
        else:
            chosen = _units(f.sel[0]) if f.sel else []
            cols = {COLUMN.get(g.pos_of(u)) for u in chosen if u in g.inst}
        return [u for u in out if COLUMN.get(g.pos_of(u)) in cols]
    return out


POST_LOWS = {0x80, 0x82, 0xA1, 0xE2, 0xE0, 0x1B, 0x2A, 0xF, 0x10, 0x7B, 0x7C, 0x37, 0x3D, 0x4A, 0x6C, 0x2E, 0x46, 0x55, 0x5D, 0x22, 0x96, 0x53, 0x90,
             0x32, 4, 5, 0x12, 0x38, 0x6D, 0x58, 0x1E, 0x40, 0x5B, 0x3F, 0xF1, 0x9B, 0x42, 0x39, 0x5C, 0x36, 0x9D}


# zone highs target_collect resolves as this ability's result-list cards of one type (case: mov eax, T; jmp 0x1400b33fd)
RESULT_HIGHS = {0x37: 0x24, 0x58: 0xE,                  # target_collect cases 55 / 88
                0x8B: 0x19, 0x31: 3, 0x35: 0x23, 0x3E: 0x26, 0x44: 0x10, 0x57: 0x13, 0x5C: 0x1E}


def _zone_cards(g, owner, zone, f=None, holder=None, sel=None):
    hi, lo = zone >> 16, zone & 0xFFFF
    me = g.p[owner]
    side = g.p[1 - owner] if lo in OPP_LOWS else me
    if hi == 1:                                           # units (VC + RC)
        if lo == 0x65:                                    # opponent's locked cards (VGDD2.exe 0x1400b7d59)
            return [u for u in g.p[1 - owner].circles.values() if u is not None and g.inst[u].locked]
        if lo == 0x1A4 and g_test():                      # gc1.c gfix round 2 (G-BT08/068 Gemingar): the game's 0x12 (the
            return [u for u in g.p[1 - owner].circles.values()   # opponent's, this unit's column) + q+0x633 (locked only)
                    if u is not None and g.inst[u].locked and holder is not None and holder in g.inst
                    and _same_column(g, u, holder)]
        if lo == 0x64:                                    # your locked cards (VGDD2.exe 0x1400b7d49)
            return [u for u in me.circles.values() if u is not None and g.inst[u].locked]
        if lo == 0xED and engine_at_least(189):           # lockpick.c (their 10.6.143): your units AND locked cards (q+0x633
            return [u for u in me.circles.values() if u is not None]   # = 2: allowed, not required; DZ-BT11/EX29)
        if lo == 0x66:                                    # ANY player's locked cards: VGDD2.exe 0x1400b7d71 sets the
            return [u for p in g.p for u in p.circles.values()   # player word to 2 (both) + q+0x633 (card +0x5C bit 10,
                    if u is not None and g.inst[u].locked]        # 0x1401189e0); retail D-SS04/017 "any player's"
        if lo in (0x2C, 0x93):                            # your (0x2c) / the opponent's (0x93) units in the current
            return battle_units(g, owner if lo == 0x2C else 1 - owner)   # battle (VGDD2.exe: global battle list)
        out = [u for c, u in side.circles.items() if u is not None and not g.inst[u].locked]
        if side.circles["VC"] is not None:                # query_zone_match 0x14011bee0 case 1 = index 0 or attached: the
            out += [m for m in side.legion if m in g.inst]   # Legion mate is one of your units, on the VC circle (column
        pos = lambda u: "VC" if any(u in p_.legion for p_ in g.p) else g.pos_of(u)   # test 0x140126260 reads +0x20)
        if lo == 7:
            out = [u for u in out if pos(u) in FRONT]
        elif lo == 8:
            out = [u for u in out if pos(u) in BACK]
        elif lo == 0xA and holder is not None:            # same column as this unit
            col = COLUMN.get(pos(holder))
            out = [u for u in out if COLUMN.get(pos(u)) == col and u != holder]
        elif lo == 0x95 and holder is not None:           # units without the same clan as this card (Lord): query_flag_checks
            mine = (g.extra_clans(holder) or (g.clan_of(holder),))[-1]   # 0x14011e779: this card's clan = LAST entry of its list,
            out = [u for u in out if mine not in g._clans(u)]  # a unit is same-clan if its list (card_clan_list 0x140126490,
                                                          # + status 0xD1 "also a <<clan>>") holds it (102152 #65 Spirit)
        elif lo == 6 and holder is not None:
            out = [u for u in out if u != holder]
        elif lo == 4:                                     # {REST} units
            out = [u for u in out if g.inst[u].rested]
        elif lo == 0xB and holder is not None:            # your other units in this unit's column
            col = COLUMN.get(pos(holder))
            out = [u for u in out if COLUMN.get(pos(u)) == col and u != holder]
        elif lo == 0x5D and holder is not None:           # not the same name as this card (12 retail rows)
            out = [u for u in out if not g.names(u) & g.names(holder)]
        elif lo in (0x1F, 0xF6, 0xF7) and f is not None:        # the same name as the last (0x1f) / first (0xF6) chosen card
            names = chosen_name(g, f, lo)                 # of select 0 (BT14/089 counts it on your units)
            out = [u for u in out if g.card(u).name in names]
        return out
    if hi == 0x5F:                                       # guardians on GC (BT14/004 #1, TD12/001 #3, TD13/012)
        return [u for u in side.gc if u in g.inst]
    if hi == 2:                                           # vanguard
        v = side.circles["VC"]
        out = [v] if v is not None else []
        if v is not None:                                 # an attached Legion mate counts as a vanguard in ability
            out += [m for m in side.legion if m in g.inst]   # queries (engine dl_mark_vc_zones, "D-Legion v9"): BT16/001
            #                                               Alfred Exiv's hidden row never saw Blaster Blade Seeker (2026-11-10)
        if lo == 0x50:                                    # with the persona ride icon (inferred: Gratias Gradale)
            out = [u for u in out if g.card(u).persona]
        if lo in (0x2C, 0x93):                            # your / the opponent's vanguard is in the current battle
            return [u for u in battle_units(g, owner if lo == 0x2C else 1 - owner) if g.pos_of(u) == "VC"]
        return out
    if hi in (3, 0xE):                                    # rear-guards
        out = [u for c, u in side.circles.items() if c != "VC" and u is not None and not g.inst[u].locked]
        if lo in (0xF, 7):
            out = [u for u in out if g.pos_of(u) in FRONT]
        elif lo in (0x10, 8):
            out = [u for u in out if g.pos_of(u) in BACK]
        elif lo == 0x37:
            out = [u for u in out if g.pos_of(u) == "BC"]
        elif lo == 6 and holder is not None:
            out = [u for u in out if u != holder]
        elif lo == 4:                                     # {REST} rear-guards
            out = [u for u in out if g.inst[u].rested]
        elif lo == 0xA and holder is not None:            # your rear-guards in this unit's column, this unit too (flag 0x61f;
            col = COLUMN.get(g.pos_of(holder))            # touken-builder 2026-11-29: was missing, every rear-guard passed)
            out = [u for u in out if COLUMN.get(g.pos_of(u)) == col]
        elif lo == 0xB and holder is not None:            # your other rear-guards in this unit's column
            col = COLUMN.get(g.pos_of(holder))
            out = [u for u in out if COLUMN.get(g.pos_of(u)) == col and u != holder]
        elif lo in (0x1F, 0xF6, 0xF7) and f is not None:        # same name as select 0's last / first chosen card: the exe's
            names = chosen_name(g, f, lo)                 # zone_low_qualifiers 0x1400b5f50 does not look at the zone high
            out = [u for u in out if g.card(u).name in names]   # (EB10/027 Darling, 2026-11-09)
        return out
    if hi == 0xC:                                         # all your units (effect targets); zone_high_resolve maps 0xC to zone 1,
        # so the zone low picks the player as for zone 1: 0xF = the opponent's front row (2026-11-13, G-EB01/004 Omega's
        # Super row targets 0xC000F; vgsim used your own units)
        out = [u for c, u in side.circles.items() if u is not None and not g.inst[u].locked]
        if lo == 7:
            out = [u for u in out if g.pos_of(u) in FRONT]
        elif lo == 8:
            out = [u for u in out if g.pos_of(u) in BACK]
        elif lo in (0xA, 0xB) and holder is not None:     # same column (0xB: other than this unit), as zones 1 / 3 read
            col = COLUMN.get(g.pos_of(holder))            # them (2026-11-13, G-BT01/087 Katanaraizer's CONT grant)
            out = [u for u in out if COLUMN.get(g.pos_of(u)) == col and (lo == 0xA or u != holder)]
        return out
    if hi == 0xD:
        v = me.circles["VC"]
        return [v] if v is not None else []
    if hi == 4:
        out = list(side.hand)
        if lo == 0x55 and holder is not None:             # a card with the same name as this card
            out = [u for u in out if g.names(u) & g.names(holder)]   # flag 0x62c: this card counts too
        elif lo in (0x1F, 0xF6, 0xF7) and f is not None:        # same name as select 0's chosen card: build_card_query
            names = chosen_name(g, f, lo)                 # 0x1400b9740 runs zone_low_qualifiers for every zone high
            out = [u for u in out if g.card(u).name in names]   # (g-gaps-7 2026-11-30, G-CB05/013B Priani on the hand)
        return out
    if hi == 5:
        out = list(side.deck)
        if lo == 0x6C:                                    # no Regalis Piece (keyword 17)
            out = [u for u in out if not any(a.keyword == 17 for a in g.card(u).abilities)]
        if lo in (0x1F, 0xF6, 0xF7) and f is not None:          # the same name as the last (0x1f) / first (0xF6) card chosen
            names = chosen_name(g, f, lo)                 # in select 0
            out = [u for u in out if g.card(u).name in names]
        return out
    if hi == 6:                                           # low 6 = other than this card (q+0x61d, every query): a Heal's
        return [u for u in side.drop if u != holder] if lo == 6 and holder is not None else list(side.drop)   # "bind this
        #   & another Heal from the drop" bound itself twice (g-gaps-6 2026-11-30, G-BT13/015 recipe)
    if hi == 7:
        out = list(side.damage)
        if lo == 2:                                       # face up
            out = [u for u in out if not g.inst[u].face_down]
        elif lo == 3:                                     # face down
            out = [u for u in out if g.inst[u].face_down]
        return out
    if hi == 9:                                           # bind zone
        return list(side.bind)
    if hi in (0xA, 0x49):                                 # your order zone (0x49: counted; zone high resolver, RE note
        return list(side.order_zone)                      # vgdd2-engine-selectors)
    if hi == 8:
        out = list(side.soul)
        if lo == 0x5D and holder is not None:             # not the same name as this card ("other than a card named X")
            out = [u for u in out if not g.names(u) & g.names(holder)]
        if lo == 0x34 and f is not None:                  # same grade as the sum of grades paid (inferred: Maple)
            total = sum(g.grade(u) for u in f.paid)
            out = [u for u in out if g.grade(u) == total]
        return out
    if hi == 0x1A:
        return list(me.looked)                            # (select_cands flips `owner` for chooser 1: the opponent's own looked cards)
    if hi == 0x10 and holder is not None:                 # this unit's originalDress (query zone 34)
        return g.dress_of(holder)
    if hi in (0x42, 0x68) and holder is not None:         # this card's outerDress (query zone 40)
        o = g.outer_of(holder)
        return [o] if o is not None else []
    if hi == 0x3B and f is not None:                      # the unit this ability rode (rows: every 0x3B target follows
        u = f.ctx.get("rode_unit")                        # action 132 / 167 "ride it ... it gets"; resolver default)
        return [u] if u is not None and u in g.inst else []
    if hi == 0x61 and f is not None:                      # the cards soul blasted for this ability's cost ("{i:9} for
        return [u for t, cards in f.ctx.get("paid_by_type", []) if t in (2, 22) for u in cards if u in g.inst]   # this cost")
    if hi == 0x7F and f is not None:                      # the cards this ability chose ("if you chose N cards")
        return [u for k in (0, 1, 2) for u in _units(f.sel.get(k, [])) if u in g.inst]
    if hi == 0x1E and f is not None:                      # the cards this ability revealed (action 8) that are still where
        at = f.ctx.get("revealed_at", {})                 # they were revealed: retail DZ-SS03/002 / D-BT02/104 put one
        return [u for u in f.ctx.get("revealed", []) if u in g.inst      # into hand / call it, then 27 "the rest of the
                and not (g.zone_of(u) != at.get(u, g.zone_of(u))        # revealed cards" (not the moved one); a card
                         and g.zone_of(u) in ("hand", "circle", "gc"))]   # soul-charged stays in it (PR/0142 Ohirume)
    if hi == 0x30:                                        # drop zone or soul
        return list(side.drop) + list(side.soul)
    if hi in (0x4B, 0x89) and f is not None:              # cards bound by this ability / by this card's effects
        bound = list(f.ctx.get("bound", []))
        if hi == 0x89:
            bound += g.bound_by.get(f.holder, [])
        return [u for u in dict.fromkeys(bound) if u in g.inst and g.zone_of(u) == "bind"]
    if hi == 0x63:                                        # all of a player's vanguards and rear-guards
        return [u for u in side.circles.values() if u is not None and not g.inst[u].locked]
    if hi in (0x7B, 0x81):                                # target_collect cases 123 / 129: this turn's Select records
        if hi == 0x7B and f is not None and f.sel[0]:     # (history 0x4b) whose source is this card; 0x81 keeps the ones
            return list(f.sel[0])                         # still on the field (sub_1401190b0). 0x7B inside the selecting
        got = [u for s_, u in g.p[owner].select_targets if s_ == holder and u in g.inst]   # ability: its selection
        return [u for u in got if hi == 0x7B or g.zone_of(u) == "circle"]
    if hi == 0x6F:                                        # target_collect case 111 (0x1400b3d20): the StandTarget
        return [u for s_, u in g.p[owner].stand_targets    # records (history 0x30) of this turn whose source is this card
                if s_ == holder and u in g.inst and g.zone_of(u) == "circle"]
    if hi in (0x70, 0x8F):                                # cases 112 / 143: this turn's EntryRearguardFromDrop (0x33) /
        t = 51 if hi == 0x70 else 50                      # EntryRearguard (0x32) records: rear-guards placed (from the
        return list(dict.fromkeys(r[4] for r in g.p[owner].turn_hist   # drop) this turn
                                  if r[0] == t and r[4] in g.inst and g.pos_of(r[4]) in RCS))
    if hi in (0x6B, 0x87) and f is not None:              # the unit(s) this ability (or the one that made it) called; 0x87 =
        # the delayed rows' form (retail BT09/022, G-BT03 Murakumo "put the units called with this effect on the bottom of your
        # deck" at end of turn; exe case 0x1400b8ea7 not read: inferred = 0x6B, 2026-11-13)
        # exe case 107 (0x1400b2e39): the call's history records (snapshots), each kept only while the live card's version
        # (+0x60, bumped by the card reset 0x1401178c0) still equals the snapshot's (0x14011a090): a unit that left the
        # field, was locked or unlocked since is another card (Q632, Q588, Q489 ...)
        return [u for u in list(f.called) + list(f.ctx.get("called", [])) if u in g.inst
                and g.inst[u].called_ver == g.inst[u].version]
    if hi == 0x86 and f is not None:                      # "that unit": chosen by the ability that made this one
        return [u for u in f.ctx.get("that", []) if u in g.inst]
    if hi == 0x79 and f is not None:                      # the boosted unit, only on RC (target_collect case 0x79: battle
        u = f.ctx.get("boosted")                          # records type 5 that pass sub_14011a2a0 = record_in_zone 2 RC)
        return [u] if u is not None and u in g.inst and g.pos_of(u) in RCS else []
    if hi in (0x1B, 0x1C, 0x1D) and f is not None:
        return [x for x in f.sel[hi - 0x1B] if isinstance(x, int)]
    if hi == 0x1F and f is not None:
        return list(f.called)
    if hi == 0x3F and f is not None:                      # the cards action 174 remembered (D-SS09/001, BT15/031)
        ver = f.ctx.get("remembered_ver") or {}           # target_collect case 63 -> sub_1400bfa90(mode 2, slot 0):
        return [u for u in f.ctx.get("remembered", []) if u in g.inst   # store_card_mode_check 2 = not moved (record +0xc
                and (u not in ver or g.inst[u].version == ver[u])]   # == live +0x60 version); gfix-engine-6 2026-11-22
    if hi == 0x62:                                        # the units attached to this unit (target_collect case 0x62)
        return g.attached_to(holder) if holder is not None and holder in g.inst else []
    if hi == 0x78:                                        # the units attached to your vanguard (case 0x78: vanguard_of)
        v = me.circles.get("VC")
        return g.attached_to(v) if v is not None else []
    if hi == 0x4A and f is not None:                      # the cards on the RCs a select mode 0x15 chose (sub_14014cc40)
        return [g.p[s].circles[p] for slot in (0, 1, 2) for x in f.sel[slot]
                if isinstance(x, tuple) and x[0] == "rc" for s, p in [x[1:]] if g.p[s].circles.get(p) is not None]
    if hi == 0x2C:                                        # target_collect case 0x2c: the attacking unit (battle_attacker)
        b = g.battle
        a = b.attacker if b is not None else (f.ctx.get("attacker") if f else None)
        return [a] if a is not None and a in g.inst and g.inst[a].owner == side.idx else []
    if hi == 0x69:                                        # query zone 4: (GC) + the front row RCs (Siana: "opponent's GC
        return [u for u in side.gc if u in g.inst] + [side.circles[p] for p in FRONT   # and front row RC")
                                                       if p != "VC" and side.circles.get(p) is not None]
    if hi == 0x52 and f is not None:                      # the chosen cards and this card (query zone 33; target_collect
        out = [x for x in f.sel[0] if isinstance(x, int)]  # case = 0x1b's)
        return out + ([holder] if holder is not None and holder in g.inst and holder not in out else [])
    if hi == 0x72 and f is not None:                      # the event card and this unit (target_collect case = 0x2e's +
        s = f.ctx.get("subject")                          # query zone 32)
        out = [s] if s is not None and s in g.inst else []
        return out + ([holder] if holder is not None and holder in g.inst and holder not in out
                      and g.zone_of(holder) in ("circle", "gc") else [])
    if hi == 0x76:                                        # target_collect case 0x76: your vanguard and its heart
        v = me.circles.get("VC")                          # (vanguard_of + sub_140116ea0)
        if v is None:
            return []
        h = g.heart_of(v)
        return [v] + ([h] if h is not None else [])
    if hi == 0x32:                                        # target_collect case 50: the battle's booster list (sub_14014e190),
        b = g.battle                                      # the ones still on an RC (sub_1401190b0)
        return [u for u in ([b.booster] + list(b.extra_boosters) if b is not None else [])
                if u is not None and u in g.inst and g.pos_of(u) in RCS]
    if hi == 0x6C:                                        # the units you dominate (the delayed "retire that dominated unit" rows)
        return [u for p_ in g.p for u in p_.circles.values()
                if u is not None and any(s_[0] == ("dominated", owner) for s_ in g.inst[u].status)]
    if hi == 0x56:                                        # target_collect case 86: result type 0x1c = the revealed cards
        return [u for u in (f.ctx.get("revealed", []) if f is not None else []) if u in g.inst]
    if hi in RESULT_HIGHS:                                # target_collect 0x1400b2790: this ability's result-list cards of
        if f is None:                                     # one act type (record {player, type}, list 2, 0x1400bf0f0)
            return []
        out = []
        for t, u in f.results:
            if t == RESULT_HIGHS[hi] and u in g.inst and u not in out:
                out.append(u)
        return out
    if hi == 0x8C:                                        # the battle's attacker only if it is on an RC (retail DZ-BT06/086
        a_ = g.battle.attacker if g.battle else None      # "your opponent's attacking rear-guard"; memory g-user-bugs-20261201:
        return [a_] if a_ is not None and g.zone_of(a_) == "circle" and g.pos_of(a_) != "VC" else []   # G-BT07/016 #1 moved here
    if hi == 0x20:                                        # the attacker, low ignored: game 2026-11-18 (user) G-BT02/008 #3
        # condition kind 5 on 0x20000b ("your other units in this unit's column") drew for a rear-guard on the LEFT RC when
        # the vanguard's attack hit, so the game does not apply that low to the attacker zone
        return [g.battle.attacker] if g.battle else ([f.ctx["attacker"]] if f and f.ctx.get("attacker") else [])
    if hi == 0x21:                                        # this unit (on a circle or on GC)
        return [holder] if holder is not None and g.zone_of(holder) in ("circle", "gc", "legion") else []   # legion:
    #                                                     the mate is in the VC zone list (engine record_in_zone)
    if hi == 0x23:
        return [holder] if holder is not None else []
    if hi == 0x4F:                                        # cost_req_candidates 0x1402dd337: your RC units named as card
        nm = g.db[4400].name if 4400 in g.db else None   # 0x1130 (Noblesserose; query zone 3 +
        return ([u for c, u in me.circles.items() if c != "VC" and u is not None and nm in g.names(u)]   # query_add_name)
                + [u for u in g.gauges(owner, 1) if g.inst[u].gauge_on is not None])   # + your gauges of kind 1 on a unit
    if hi == 0x25:                                        # your units being attacked: query zone 30 = the attacked units'
        side_ = 1 - owner if lo in OPP_LOWS else owner    # positions, the query's player picks whose; low 0xE = other_player
        return [u for u in (g.battle.target_uids() if g.battle else []) if g.inst[u].owner == side_]   # (0x25000e: the opponent's)
    if hi == 0x29:
        return [u for u in me.circles.values() if u is not None and not g.inst[u].locked]
    if hi == 0x2B:
        return [f.ctx["boosted"]] if f and f.ctx.get("boosted") is not None else []
    if hi == 0x2E:                                        # the event card; the game runs it through the query's
        s = f.ctx.get("subject") if f else None           # qualifiers too (0x1400bf430 -> 0x14011b360): low 6 = other
        if s is not None and lo == 6 and s == holder:     # than this card (BT13/009 Danielle's step-0 condition)
            return []
        return [s] if s is not None else []
    if hi == 0x55 and f is not None:                      # the chosen unit and this unit (inferred: Viridescent)
        out = [x for x in f.sel[0] if isinstance(x, int)]
        return out + ([holder] if holder is not None and holder not in out else [])
    if hi == 0x5D and f is not None:                      # bound for this cost (Viridescent's delayed ride): the exe reads
        mine = list(f.ctx.get("bound", [])) + g.__dict__.get("bound_by", {}).get((owner, f.cid, g.turn), [])   # the Bind
        #   history by the SOURCE: a row this card gave itself (D-PR/859 #1 binds for its cost, grants #3 = "ride the card
        #   bound for this cost") finds that bind too (20261201-152204 #93: the CPU rode Majesty Lord Blaster back)
        return [u for u in dict.fromkeys(mine) if u in g.p[owner].bind]
    if hi == 0x7C and f is not None:                      # the card the previous effect moved (inferred: Coutir)
        return list(f.moved_last)
    if hi == 0x12:                                        # query zone 36 (0x14011c2dd): the arms orders whose unit list
        return low_flags(g, lo, g.arms_of(holder), holder)   # holds this unit = the Arms this unit is armed with
    if hi == 0x27:                                        # query zone 38: the unit armed with this card
        armed = holder is not None and holder in g.inst and g.inst[holder].zone == "arms"
        v = g.vg(g.inst[holder].owner) if armed else None
        return [v] if v is not None else []
    if hi in GAUGE_HI:                                    # the gauge zone, by kind (query zones 24 / 21 / 23)
        side_i = 1 - owner if lo in OPP_LOWS else owner
        return low_flags(g, lo, g.gauges(side_i, GAUGE_HI[hi]), holder)
    zones = EXE_HI_ZONES.get(hi)
    if zones is not None:                                 # zone_high_resolve 0x1400b8980 -> query zones -> positions
        out = []
        for z in zones:
            if z == "RC":
                out += [u for c, u in side.circles.items() if c != "VC" and u is not None]
            elif z == "VC":
                out += [u for u in (side.circles.get("VC"),) if u is not None]
            elif z == "GC":
                out += list(side.gc)
            else:
                v = getattr(side, z, ())                  # (Player.crest is the Energy Generator flag, not cards)
                out += list(v) if isinstance(v, list) else []
        if hi == 0x36:                                    # your vanguard circle: the arms orders on it too (17.7.3); query zone
            out += list(side.arms)                        # 14 (0x14011c114) = any card on the VC circle, the vanguard only at
            vc = side.circles.get("VC")                   # index 0: the heart under a G unit too (2026-11-13: "if you have a
            out += [h for h in side.heart if vc is not None and g.inst[h].pos == vc]   # heart card with X" = 0x360006 + pair)
        if hi == 0x67:                                    # + query flag 0x602: face-up only
            out = [u for u in out if not g.inst[u].face_down]
        return low_flags(g, lo, out, holder)
    return []


# zone highs whose cases only add query zones (data/exe_zone_high.json; query zone Z -> query_zone_physical case Z - 1)
GAUGE_HI = {0x91: 1, 0x7E: 3, 0x83: 4, 0xF0: 2}       # 0xF0: mod engine, the undercover gauge (kind 2)                  # zone_high_resolve cases 0x1400b8a31 / 8a07 / 8a27
EXE_HI_ZONES = {0x18: ("VC", "RC"), 0x3A: ("drop",),   # zone_high_resolve: query zones 1 (units) / 7 (drop)
                0x88: ("RC",),                           # query zone 22 = record_in_zone 2
                0xB: ("ride_deck",), 0xF: ("bind",), 0x11: ("prison",), 0x13: ("RC", "GC"), 0x14: ("RC", "soul"),
                0x15: ("deck", "hand"), 0x16: ("drop", "bind"), 0x2A: ("drop", "order_zone"), 0x2F: ("hand", "soul"),
                0x33: ("hand", "drop"), 0x34: ("hand", "RC", "soul"), 0x38: ("deck", "drop"), 0x39: ("soul", "damage"),
                0x3D: ("scout",), 0x45: ("soul",), 0x47: ("gzone",), 0x48: ("crests",), 0x53: ("ride_deck",),
                0x54: ("hand", "soul", "drop"), 0x59: ("deck", "soul", "drop"), 0x5A: ("deck", "hand", "drop"),
                0x5E: ("RC", "drop"), 0x60: ("VC", "soul"), 0x67: ("drop", "damage"), 0x71: ("deck", "soul"),
                0x74: ("drop", "order_zone"), 0x75: ("drop", "damage"), 0x77: ("RC", "bind"), 0x7D: ("RC", "hand"),
                0x7E: ("gauge",), 0x83: ("gauge",), 0x91: ("gauge",), 0x90: ("soul", "bind"), 0x73: ("drop",),
                0x93: ("drop", "order_zone", "scout", "prison"), 0x94: ("drop", "bind"),
                0x36: ("VC",)}
# zone lows that are only query flags with a read predicate (zone low qualifiers 0x1400b5f50 -> query_flag_checks
# 0x14011ce50): 2 face-up (0x602), 3 face-down (0x603), 4 rest (0x5ff), 5 stand (0x5fe), 6 other than this card (0x61d),
# 7 front row (0x604: positions 1 3 4), 8 back row (0x605: 2 5 6), 0xA same column (0x61f), 0xB other in column; the
# opponent's lows (sub_140126e60) pick the side before
LOW_FLAG_LOWS = {0, 2, 3, 4, 5, 6, 7, 8, 0xA, 0xB, 0xE, 0x13, 0x14}


def low_flags(g, lo, out, holder):
    if lo in (2,):                                        # face up / face down: the game's ride deck cards are face down
        return [u for u in out if not g.inst[u].face_down and g.zone_of(u) != "ride_deck"]   # (q+0x603, as low 0x96;
    if lo in (3,):                                        # vgsim keeps no flag on them): 0xB0003 = 17 reveal costs "from
        return [u for u in out if g.inst[u].face_down or g.zone_of(u) == "ride_deck"]   # the ride deck" (DZ-BT03/112)
    if lo == 4:
        return [u for u in out if g.inst[u].rested]
    if lo == 5:
        return [u for u in out if not g.inst[u].rested]
    if lo == 6 and holder is not None:
        return [u for u in out if u != holder]
    if lo == 7:
        return [u for u in out if g.pos_of(u) in FRONT]
    if lo == 8:
        return [u for u in out if g.pos_of(u) in BACK]
    if lo in (0xA, 0xB) and holder is not None:
        col = COLUMN.get(g.pos_of(holder))
        return [u for u in out if COLUMN.get(g.pos_of(u)) == col and (lo == 0xA or u != holder)]
    return out


# zone lows whose case takes this ability's result cards of one type (sub_14014c770 on the store), then adds a same-name
# query (query_add_same_name_live) or a grade criterion from the LAST card (record +0x2c, some + 1): low -> (what, relation,
# the opponent's side). zone_low cases 41 / 51 / 76 / 103 / 137 / 146.
REF_LOWS = {0x7E: ("opp_vg", "grade", False),            # case 126: vanguard_of(the opponent) + the grade criterion
            0x29: ("revealed", "name", False), 0x33: ("soul_blast", "grade", True), 0x4C: ("to_deck", "grade+1", False),
            0x67: ("called", "name", False), 0x89: ("chosen", "grade+1", False), 0x92: ("put_soul", "name", False),
            # cases 40 / 127 walk the store's own card lists instead of a result type: +0x17f0 (0x1400b62a5: the cards
            # paid for the cost) and, through sub_1400b26c0, the next list at +0x1810 (the cards a select chose)
            0x28: ("paid", "name", False), 0x7F: ("selected", "name", False),
            0x86: ("to_deck", "name", False),
            # cases 77 / 98 (0x1400b67e4 / 0x1400b7caf): sub_1400b2610 = the store's list +0x1830, the ability's
            # triggering (event) card: its name / its grade + 1 with the row's compare
            0x4D: ("subject", "name", False), 0x62: ("subject", "grade+1", False)}             # case 134 (0x1400b7eb1): result type 0x24, last card, same name
# gc1.c E17 / E18 (test build, 2026-11-18): 0xE5 = case 98 without the + 1 (the triggering card's grade: G-BT06/079
# Artilleryman), 0xE6 = case 41's revealed card (result type 0x1c) by grade, not name (G-BT06/081 Signal Snake Tamer)
G_REF_LOWS = {0xE5: ("subject", "grade", True), 0xE6: ("revealed", "grade", False), 0xE7: ("subject", "grade", False),
              0xEE: ("chosen", "grade-1", True), 0xEF: ("chosen", "grade-2", True),
              # gfix round 2 (2026-11-21; above 0xFF: 0xE8-0xEC / 0xF1 are the author's): 0x1A0 your side chosen grade - 1
              # (Split Pegasus), 0x1A1 the opponent's same grade as the last chosen (Slow Divider #1), 0x1A2 your side same grade as the last card put into the drop (Raistutor)
              0x1A0: ("chosen", "grade-1", False), 0x1A1: ("chosen", "grade", True), 0x1A2: ("put_drop", "grade", False)}   # B12 (2026-11-19): chosen grade - N, opponent side   # 0xE5 on the opponent's side (as 0x3C)


def _ref_cards(g, f, what):
    """The cards of this ability's result list a REF_LOWS case reads (result types 0x1c / 0x25 / 0x24 / 3 / 0x1a / 0xe)."""
    if f is None:
        return []
    if what == "opp_vg":
        return [u for u in [g.vg(1 - f.owner)] if u is not None]
    if what == "subject":
        return [u for u in [f.ctx.get("subject")] if u is not None]
    if what == "revealed":
        return list(f.ctx.get("revealed", []))
    if what == "soul_blast":
        return [u for t, pd in f.ctx.get("paid_by_type", []) if t in (2, 22, 24) for u in pd]
    if what == "paid":
        return [u for u in f.paid if isinstance(u, int)]
    if what == "selected":
        return [u for k in (0, 1, 2) for u in _units(f.sel[k])]
    if what == "chosen":                                  # type 0x1a: the cards a select chose or a cost part paid
        s0 = f.sel[0]                                     # store mode 0: a chosen card that moved still counts here
        p0 = f.ctx.get("purged0")                         # (Time Leap's bind 49 = PutBindZone, AppendCard flags 0x17:
        if p0 and p0[0] is s0:                            # bit 0 bumps the version), unlike zone low 0x1F's raw list 0
            s0 = p0[1]
        return [u for u in f.paid if isinstance(u, int)] + _units(s0)
    t = {"to_deck": RES_TO_DECK, "called": RES_CALL, "put_soul": 0xE, "put_drop": 4}[what]
    return [u for rt, u in f.results if rt == t and u is not None]


def _same_column(g, u, holder):
    """The exe's column test 0x140126260: your left column is the opponent's right."""
    a, b = COLUMN.get(g.pos_of(u)), COLUMN.get(g.pos_of(holder)) if holder is not None and holder in g.inst else None
    if a is None or b is None:
        return False
    return a == (b if g.inst[u].owner == g.inst[holder].owner else {"L": "R", "R": "L", "C": "C"}[b])


def resist_lost(g, u):
    """gc1.c action 1952 (G test, G-BT08/104 Pichan): a unit in a noted column (owner, circle, turn) loses Resist this turn
    (the exe skips its status 8 test in sub_140117d60; shortcut there too: every status 8 of the unit)."""
    if not g_test() or u not in g.inst:
        return False
    a = COLUMN.get(g.pos_of(u))
    for turn, owner, pos in g.__dict__.get("pichan", []):
        b = COLUMN.get(pos)
        if turn == g.turn and a is not None and b is not None and                 a == (b if g.inst[u].owner == owner else {"L": "R", "R": "L", "C": "C"}[b]):
            return True
    return False


def hyakko_free(g, f):
    """gc1.c action 1953 (G test, G-BT07/104 Hyakko): the armed player's vanguard ability whose costs hold a CB (1 / 14) of 4+ and
    an SB (2 / 22) of 6+ pays nothing (the exe empties its cost requests; used up when it resolves, here when it pays)."""
    if not g_test() or f is None or f.ab is None or f.holder is None or f.holder not in g.inst:
        return False
    if g.__dict__.get("hyakko", {}).get(f.owner) != g.turn or g.vg(f.owner) != f.holder:
        return False
    cs = [cost_parts(e) for st in f.ab.st for e in st["costs"]]
    return any(t in (1, 14) and n >= 4 for t, n in cs) and any(t in (2, 22) and n >= 6 for t, n in cs)


def _in_front(g, u, holder):
    """q+0x61e (sub_140126060): the card is in front of the reference card. The exe walks one chain per column, in
    position codes (table 0x14074e3f0 + two stack words): your back, your front, the opponent's front, the opponent's
    back (2 1 1 2 / 5 3 4 6 / 6 4 3 5: your left column faces their right); every card later in the chain counts."""
    if holder is None or holder not in g.inst or g.pos_of(holder) is None or g.pos_of(u) is None:
        return False
    col = COLUMN.get(g.pos_of(holder))
    if g.inst[u].owner == g.inst[holder].owner:
        return g.pos_of(holder) in BACK and g.pos_of(u) in FRONT and COLUMN.get(g.pos_of(u)) == col
    return COLUMN.get(g.pos_of(u)) == {"L": "R", "R": "L", "C": "C"}[col]


def _shares_unit_name(g, u):
    """The card shares a name with one of its owner's units (query zone 1 / zones 2, 14, 3 + cards_share_name)."""
    return any(g.names(u) & g.names(x) for x in g.units(g.inst[u].owner))


def _revealed_grade(g, u):
    """q+0x624: the card's grade is the grade of a card the running ability revealed (result type 0x1c)."""
    fr = g.frames[-1] if getattr(g, "frames", None) else getattr(g, "_res_frame", None)
    shown = [x for x in (fr.ctx.get("revealed", []) if fr is not None else []) if x in g.inst]
    return g.grade(u) in {g.grade(x) for x in shown}


# query flags the zone lows set and query_flag_checks 0x14011ce50 tests per card: offset -> (meaning, test(g, card, ref))
FLAG_TESTS = {
    0x62D: ("without keyword 0x11 (0x14011e017: card_has_keyword)",
            lambda g, u, h: not any(a.keyword == 0x11 for a in g.card(u).abilities)),
    0x62F: ("a different name from this card (0x14011e052: cards_share_name mode 3 = not equal)",
            lambda g, u, h: h is None or h not in g.inst or not (g.names(u) & g.names(h))),
    0x624: ("the grade of a card this ability revealed (0x14011d99b: result type 0x1c + card_grade)",
            lambda g, u, h: _revealed_grade(g, u)),
    0x628: ("the same name as one of your units (0x14011dc4c: query zone 1 + cards_share_name)",
            lambda g, u, h: _shares_unit_name(g, u)),
    0x639: ("a different name from all of your units (0x14011e533: zones 2 / 14 / 3, no shared name)",
            lambda g, u, h: not _shares_unit_name(g, u)),
    0x5FE: ("stand", lambda g, u, h: not g.inst[u].rested), 0x5FF: ("rest", lambda g, u, h: g.inst[u].rested),
    0x602: ("face up", lambda g, u, h: not g.inst[u].face_down), 0x603: ("face down", lambda g, u, h: g.inst[u].face_down),
    0x604: ("front row", lambda g, u, h: g.pos_of(u) in FRONT), 0x605: ("back row", lambda g, u, h: g.pos_of(u) in BACK),
    0x609: ("not being attacked", lambda g, u, h: g.battle is None or u not in g.battle.target_uids()),
    0x60B: ("being attacked", lambda g, u, h: g.battle is not None and u in g.battle.target_uids()),
    0x610: ("a critical or front trigger (trigger type 1 / 3)", lambda g, u, h: g.card(u).trigger_kind in (1, 3)),
    0x611: ("not a trigger unit (trigger type 0)", lambda g, u, h: g.card(u).trigger_kind == 0),
    0x612: ("not an over trigger (trigger type != 5)", lambda g, u, h: g.card(u).trigger_kind != 5),
    0x613: ("not a heal trigger (trigger type != 4)", lambda g, u, h: g.card(u).trigger_kind != 4),
    0x616: ("called to RC this turn (live card +0x64 == the turn number, q+0x644)",
            lambda g, u, h: getattr(g.inst[u], "placed", 0) == g.turn),
    0x618: ("without the Sentinel keyword", lambda g, u, h: not any(a.keyword == 1 for a in g.card(u).abilities)),
    0x61D: ("other than this card", lambda g, u, h: u != h),
    0x61E: ("in front of this card", _in_front),
    0x61F: ("in this card's column", _same_column),
    0x62C: ("the same name as this card", lambda g, u, h: h is not None and h in g.inst and bool(g.names(u) & g.names(h))),
    0x632: ("no name shared with a card in its owner's order zone (0x14011e1ac: query zone 0x2a + cards_share_name)",
            lambda g, u, h: not any(g.names(u) & g.names(x) for x in g.p[g.inst[u].owner].order_zone)),
    0x641: ("has this card as a plant gauge (0x14011e97f: sub_140116da0(card, 1) + the list of sub_140116d10)",
            lambda g, u, h: h is not None and h in g.inst and g.inst[h].zone == "gauge"
            and g.inst[h].gauge_kind == 1 and g.inst[h].gauge_on == u),
    0x62E: ("a card that was in the ride deck (0x14011e036: sub_1401174a0 == 0x10)",
            lambda g, u, h: u in g.ride_deck_cards),
    0x621: ("not in this card's column (0x14011d7b7: sub_140126260 says yes -> no match)",
            lambda g, u, h: h is None or h not in g.inst or not _same_column(g, u, h)),
    0x617: ("has an originalDress (0x14011d742: sub_140116a90 = the originalDress count >= 1)",
            lambda g, u, h: len(g.dress_of(u)) >= 1),
    0x625: ("has two or more originalDress (0x14011dae7: sub_140116a90 >= 2)", lambda g, u, h: len(g.dress_of(u)) >= 2),
    0x636: ("grade 3 or 2", lambda g, u, h: g.grade(u) in (2, 3)),
    0x638: ("grade 3 or 4", lambda g, u, h: g.grade(u) in (3, 4)),
}


def _low_auto():
    """Zone lows that only switch the player and set query flags (vgsim.oracle zone_low runs -> data/exe_zone_lows.json:
    writes = [[offset, value]], offset 0 = the player word: 0 with the other-player call = the opponent, 2 = both)."""
    data = json.loads((Path(__file__).resolve().parent / "data" / "exe_zone_lows.json").read_text(encoding="utf-8"))
    out = {}
    for k, v in data.items():
        lo = int(k, 0)
        calls = set(v.get("calls", ()))
        if v.get("stopped") or not calls <= {"0x140126e60", "0x1403175e0", "0x14011bd30", "0x1400b1de0"} \
                or not v["writes"]:                       # (0x1400b1de0: the same grade criterion, case 148 = low 0x94)
            continue                                      # (0x1403175e0 + 0x14011bd30: the select's grade criterion)
        who, flags, ok = "me", [], True
        for off, val in v["writes"]:
            if off == 0:
                who = "both" if val == 2 else "opp" if "0x140126e60" in calls else None
                ok = ok and who is not None
            elif off in FLAG_TESTS and val == 1:
                flags.append(off)
            elif val == 257 and off in FLAG_TESTS and off + 1 in FLAG_TESTS:   # a word write: two flag bytes
                flags += [off, off + 1]
            else:
                ok = False
        if ok:
            out[lo] = (who, flags)
    return out


def _purge_moved_chosen(g, f):
    """chosen_lists_purge_moved 0x14014cd80 (called by ability_select_state 0x14031a780 before every select, 0x14031a8ac):
    lists 0..2 drop every record whose card moved since it was chosen (chosen_record_unmoved: record +0xC version vs live
    +0x60). So "return it (step N), then search its name with low 0x1F (step N+1)" finds NOTHING in game. Entries with no
    recorded version (written by an effect such as 174) are kept."""
    sv = f.ctx.get("sel_ver") or {}
    for k in range(min(3, len(f.sel))):
        lst = f.sel[k]
        if isinstance(lst, (list, tuple)) and lst:
            keep = [u for u in lst if not (isinstance(u, int) and u in sv and (u not in g.inst or g.inst[u].version != sv[u]))]
            if len(keep) != len(lst):
                f.sel[k] = keep
                if k == 0:                                # the ability store's result 0x1a records are NOT purged:
                    f.ctx["purged0"] = (keep, list(lst))  # zone lows 0x89 & co read them with store mode 0 (case 137
                                                          # 0x1400b8009 xor r8d -> ability_store_query, no version test)


def chosen_name(g, f, lo):
    """{name} for zone low 0x1f = the LAST card chosen in select 0 (VGDD2.exe 0x1400b60fe takes the last record) or
    0xF6 (ours, engine 10.6.93 namesel.c) = the FIRST one when two or more were chosen; empty = matches nothing. The
    list is the LIVE one: ability_select_state 0x14031a780 builds each select's query just before that select, after the
    earlier selects' select_chosen_events, so a later select of the SAME step sees select 0's pick (retail D-LBT01/045 #0,
    the author's 2.2.3 EB10 Duo rows). gfix-engine-4 2026-11-21: was frozen at the step's start (sel_frozen), wrong."""
    chosen = [x for x in _units(f.sel[0]) if x in g.inst]
    if lo == 0xF7:                                        # engine 10.6.95 namesel.c: ANY chosen card's name (OR); B13 G-BT07/039,
        return {g.card(u).name for u in chosen} if engine_at_least(95) else set()   # G-TCB02/005 (shortcut: no per-name cap)
    if lo == 0xF6:
        pick = chosen[0] if engine_at_least(93) and len(chosen) >= 2 else None
    else:
        pick = chosen[-1] if chosen else None
    return {g.card(pick).name} if pick is not None else set()


def battle_units(g, player):
    """Zone lows 0x2c (your side) and 0x93 (the opponent's: the exe swaps the player, then runs 0x2c's code): that
    side's units in the current battle, from the game's global battle list, never relative to the ability's holder
    (VGDD2.exe 0x1400b7739 / matcher 0x14011d3e5; retail Psychic Grey BT08/050 reads it from the booster)."""
    b = g.battle
    if b is None:
        return []
    return [u for u in list(b.target_uids()) + [b.attacker] if u in g.inst and g.inst[u].owner == player]


def redirect(g, to):
    """redirect.c (action 563): the defender's attacked record (its vanguard's, else the first of `to`'s owner) becomes
    `to`, and the guardians of that player's other attacked units guard `to` now (their Guard additionals move to it,
    the originals add nothing). Nothing without a battle, or when none of that player's units is attacked."""
    b = g.battle
    if b is None or to is None or to not in g.inst:
        return False
    side = g.inst[to].owner
    idx = already = None
    for k, (_p, u) in enumerate(b.targets):
        if u not in g.inst or g.inst[u].owner != side:
            continue
        if u == to:
            already = k
        if idx is None or g.pos_of(u) == "VC":
            idx = k
    if idx is None:
        return False
    others = {u for _p, u in b.targets if u in g.inst and u != to and g.inst[u].owner == side}
    for gd, t in list(b.guard_of.items()):
        if t in others:
            b.guard_of[gd] = to
    if already is None:
        b.targets[idx] = (g.pos_of(to), to)
    return True


def cur_power(g, u):
    """Power as conditions read it: the attacker's includes its boost, guardians' shields never count."""
    return g.power(u, battle_bonus=g.battle is not None and u == g.battle.attacker)


def select_cands(g, f, sel):
    zone = sel.get("zone", 0)
    owner = f.owner
    if sel.get("chooser", 0) & 0xFF == CHOOSE_OPP:       # chooser 1: the opponent chooses from THEIR side of the query
        owner = 1 - owner                                 # (Corner Citrus 0x60001 "from their drop"; 0x11000e = your
        if zone & 0xFFFF == 0x18:                         # Prison, D-BT06/045); low 0x18 then changes nothing
            zone &= ~0xFFFF
    cands = zone_cards(g, owner, zone, f, f.holder, sel)
    if f.ctx.get("declare_hide"):                         # declare.c 1050: the deck list shows one card per name, by id
        seen, keep = set(), []
        for u in sorted(cands, key=lambda u: g.inst[u].cid if g.zone_of(u) == "deck" else -1):
            if g.zone_of(u) == "deck":
                if g.card(u).name in seen:
                    continue
                seen.add(g.card(u).name)
            keep.append(u)
        cands = keep
    pairs = _pairs(sel)
    if zone >> 16 in UNFILTERED_HIS:                      # target_collect case 32 (0x1400b3491) appends the attacker AFTER the
        pairs, sel = [], {k: v for k, v in sel.items() if k not in ("grade", "grade_compare")}   # query: no filter / grade
    dynamic = (zone & 0xFFFF) in (0x34, 0x81) or ((zone & 0xFFFF) in REF_LOWS and REF_LOWS[zone & 0xFFFF][1] != "name") \
        or ((zone & 0xFFFF) in G_REF_LOWS and g_test())   # the low's own grade test replaces the select's grade field
    return [u for u in cands if filters_ok(g, u, pairs) and (dynamic or _grade_ok(g, u, sel)) and not g.soul_stuck(u)
            and not (g.inst[u].owner != f.owner and "unchoosable" in g.cont_flags(u) and not resist_lost(g, u))]   # action 14
    # (Resist); gc1.c 952: lost in a Pichan column


# zone high 0x20 = the attacker: target_collect 0x1400b2790 case 32 (0x1400b3491) appends battle_attacker 0x14014df00 after the
# (empty) query, so its filter pairs, grade and low are never tested (2026-12-01 bug 1, Denial Griffin G-BT07/016 #1 "attacking
# rear-guards" 907/124 picked the attacking vanguard in game; selects take the list as is: req_set_candidates 0x140120660)
ATTACKER_HI = 0x20
# zone high 0x2B = the boosted unit: case 43 (0x1400b34de) appends sub_14014e0a0 (a booster exists -> the attacker) the same
# way, unfiltered (2026-12-06 Touken B1 / B4: "boosts a <race> unit" as a 0x2B condition passed on ANY boost in game)
UNFILTERED_HIS = frozenset({ATTACKER_HI, 0x2B})


# ---------------------------------------------------------------- conditions
def condition(g, f, c, owner=None, holder=None):
    owner = f.owner if f else owner
    holder = f.holder if f else holder
    kind = c.get("kind", c.get("cond_kind", 0))
    me, op = g.p[owner], g.p[1 - owner]
    if kind in (5, 6, 7, 24, 43, 222):
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)
        if c.get("zone", 0) >> 16 not in UNFILTERED_HIS:  # the attacker / boosted list is not filtered (see select_cands)
            cands = [u for u in cands if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]
        if kind == 5:
            return len(cands) >= max(1, c.get("count", 0))
        if kind == 6:
            return not cands
        if kind == 7:
            return cmp(len(cands), c.get("count_compare", 0), c.get("count", 0))
        if kind == 24:                                    # your damage >= opponent's (over trigger heal)
            return len(me.damage) >= len(op.damage) and len(me.damage) > 0
        if kind == 43:                                    # (yours - count) <cmp> your opponent's, the SAME query for the
            theirs = [u for u in zone_cards(g, 1 - owner, c.get("zone", 0), f, holder, c)   # other player (0x1402e37dd)
                      if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]
            return cmp(len(cands) - c.get("count", 0), c.get("count_compare", 0), len(theirs))
        if kind == 222:                                   # you have a non-<<clan count>> vanguard or rear-guard
            return any(g.card(u).clan != c.get("count", 0) for u in cands)
    if kind in (39, 41):                                  # a card in the zone whose grade does (39) / does NOT (41) pass
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if filters_ok(g, u, _pairs(c))]
        how, n = c.get("count_compare", 0), c.get("count", 0)   # <cmp> count (0x1402eeaf0, flag 1 negates per card)
        return any(cmp(g.grade(u), how, n) != (kind == 41) for u in cands)
    if kind == 10:                                        # the HIGHEST power in the zone (0 when empty) <cmp> count
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if filters_ok(g, u, _pairs(c))]
        top = max([cur_power(g, u) for u in cands] + [0])  # (0x1402ef7a0)
        return cmp(top, c.get("count_compare", 0), c.get("count", 0))
    if kind == 281:                                       # no card of the list stands (a locked card does not); an
        units = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if filters_ok(g, u, _pairs(c))]
        standing = [u for u in (units or [holder]) if u is not None and not g.inst[u].rested and not g.inst[u].locked]
        if not units:                                     # empty list asks whether THIS card stands (0x1402efbf0)
            return bool(standing)
        return not standing
    if kind == 1:
        return not me.went_first
    if kind == 9:
        return me.persona_turn == g.turn
    if kind == 18:
        return f is not None and f.option == c.get("count", c.get("cond_count", 0))
    if kind == 22:
        return me.orders_played > 0
    if kind == 217:
        return me.orders_played == 0
    if kind in (45, 33):                                  # this ability called (45) / did not call (33) a card, to RC
        did = f is not None and any(t == RES_CALL for t, _u in f.results)   # or GC, at any earlier step (result type 3;
        return did if kind == 45 else not did             # VGDD2.exe 0x1402e4387 / 0x1402e435f)
    if kind in (28, 134):                                 # this ability put (28) / did not put (134) a card into the deck
        did = f is not None and any(t == RES_TO_DECK for t, _u in f.results)   # (result type 0x24; 0x1402e4331 /
        return did if kind == 28 else not did            # 0x1402e4703)
    if kind == 80:
        return f is not None and f.soul_put
    if kind == 83:
        return holder is not None and g.pos_of(holder) == "BC"
    if kind == 11:                                        # the battle number (game+0x6b0+0xd78) <cmp> count
        return cmp(g.p[g.tp].battles, c.get("count_compare", 0), c.get("count", 0))
    if kind == 140:                                       # case 0x1402e4718 -> 0x14014d860: in the current battle record
        b = g.battle                                      # (hist+0x60) an attacked unit with its hit flag (+0xC08[i]) set
        return b is not None and any(h and g.pos_of(u) == "VC" for u, h in b.hits.items())   # is a vanguard (0x1401194b0)
    if kind == 53:                                        # your AttackNum records this turn (history 27) <cmp> count
        return cmp(me.battles if g.tp == owner else 0, c.get("count_compare", 0), c.get("count", 0))
    if kind in (46, 250, 251):                            # your vanguard's attack hit (history 10, 0x1402e72d3 /
        hits = sum(1 for k, _cid in me.history if k == HIST_VG_HIT)   # 0x1402e7351 / 0x1402e73d1): 46 >= 1,
        if kind == 251:                                   # 250 none this turn, 251 <cmp> count
            return cmp(hits, c.get("count_compare", 0), c.get("count", 0))
        return hits >= 1 if kind == 46 else hits == 0
    if kind in (59, 159, 58, 210, 308):                   # this ability's result list (any earlier step, costs too):
        res = {t for t, _u in f.results} if f is not None else set()   # 59 has Retreat, 159 has "chosen", 58 has
        if kind == 59:                                    # no CounterBlast, 210 has no Discard
            return RES_RETIRE in res
        if kind == 159:
            return RES_CHOSEN in res
        if kind == 308:                                   # no Energy Blast (author's DZ-BT12.1.7 Adiest; Calliopeia DZ-BT10/013)
            return RES_EB not in res
        return (RES_CB if kind == 58 else RES_DISCARD) not in res
    if kind in (47, 300, 44):                               # the subject (last card of the list, else this card) is the
        b = g.battle                                      # boosted attacker: 47 not, 300 and its booster is <<count>>
        ba = b.attacker if b is not None and b.booster is not None and g.zone_of(b.booster) is not None else None
        lst = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else []
        subj = lst[-1] if lst else holder                 # (0x1402ebf40 / 0x1402dfa70)
        if kind == 47:
            return ba is None or subj != ba
        if kind == 44:                                    # 0x1402e38b1: the same test, not negated
            return ba is not None and subj == ba
        return ba is not None and subj == ba and filter_ok(g, b.booster, 16, c.get("count", 0))
    if kind in (13, 15, 99, 298):                         # a card of the query (99 / 298: none = this card) ...
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else             ([holder] if kind in (99, 298) else [])
        units = [u for u in units if u is not None and u in g.inst and filters_ok(g, u, _pairs(c))]
        if kind == 13:                                    # ... is a unit: NOT (sub_1402f1c50 + xor al, 1)
            return not any(g.card(u).is_unit for u in units)
        if kind == 15:                                    # ... is a unit with grade <cmp> count (sub_1402f1e60)
            return any(g.card(u).is_unit and cmp(g.grade(u), c.get("count_compare", 0), c.get("count", 0)) for u in units)
        if kind == 99:                                    # ... has master byte +0x6C set (sub_1402ee8e0 -> 0x1402777d0)
            return any(g.card(u).m6c for u in units)
        return any(g.has_status(u, "malwyrm") for u in units)   # 298: card_is_malwyrm (sub_1402f0720; status 199)
    if kind == 29:                                        # a card this ability called has grade <cmp> count
        return f is not None and any(t == RES_CALL and u in g.inst and cmp(g.grade(u), c.get("count_compare", 0),
                                                                       c.get("count", 0)) for t, u in f.results)
    if kind == 20:                                        # this order is being played with Alchemagic (result type 1)
        return f is not None and bool(f.ctx.get("alch"))
    if kind in (54, 73):                                  # the order just played was (54) / was not (73) Alchemagic (the
        return me.last_order_alch == (kind == 54)         # event list's record type 1, 0x1402e5720 / 0x1402e57a0)
    if kind in (151, 184):                                # it is (151) / is not (184) your main phase (turn player, phase 4)
        return (g.tp == owner and g.phase in ("main", "main_start")) == (kind == 151)
    if kind == 220:                                       # not your battle phase (152 negated, 0x1402e3e58)
        return not (g.tp == owner and g.phase in ("battle", "battle_start"))
    if kind in (245, 246):                                # it is (245) / is not (246) your OPPONENT's battle phase
        return (g.tp != owner and g.phase in ("battle", "battle_start")) == (kind == 245)
    if kind == 2790 and _gf_piece(_gf_mod().KALEB_POINTS_MARK):   # kaleb_points.c: your Point Counters <cmp> count
        return cmp(g.kaleb_points(owner), c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 2794 and _gf_piece(_gf_mod().KALEB_CLANS_MARK):   # kaleb_clan.c: `count`+ of your units whose clans all
        return g.kaleb_unit_clans(owner) >= c.get("count", 0)          # differ (printed + Tetsugai, GS-TD01/020)
    if kind == 2795 and _gf_piece(_gf_mod().KALEB_GORDER_MARK):   # kaleb_clan.c: a G Order is released (both vanguards
        return g.kaleb_gorder_released(owner)                          # grade 3+, you played none this turn)
    if kind == 2793 and _gf_piece(_gf_mod().KALEB_SOUL_MARK):   # kaleb_clan.c: `count`+ cards put into your soul since
        log = g.kaleb_soul(owner)                                     # action 2793, their clans not all the same
        return len(log) >= c.get("count", 0) and len(set(log)) > 1
    if kind == 1008:                                      # mod engine (markers.c mk_condition): Bomb markers on your
        return cmp(bombs_on(g, 1 - owner), c.get("count_compare", 0) or 1, c.get("count", 0))   # opponent's RCs <cmp> count
    if kind == 92:                                        # a Singing record (history 17) this turn of a card with the
        return hist_count(g, owner, 17, 0, [("card", 1, c.get("count", 0))]) >= 1   # name of card `count` (0x1402e7939)
    if kind in (292, 293, 295):                           # your Infinity Eyes markers (zone high 0x50 = the marker
        mine = [(side, pos) for (side, pos), owners in g.eyes.items() for o in owners if o == owner]   # circles; the
        if kind == 292:                                   # records' owner +0xc / +4 is compared with the player)
            return any(side != owner for side, _p in mine)   # 292: one on your opponent's RC (zone low 0xE)
        if kind == 295:                                   # 295: their number <cmp> count
            return cmp(len(mine), c.get("count_compare", 0) & 0xFFFF, c.get("count", 0))
        col = COLUMN.get(g.pos_of(holder)) if holder is not None and holder in g.inst else None   # 293: one in this
        flip = {"L": "R", "R": "L", "C": "C"}                                                    # unit's column
        return col is not None and any(COLUMN[pos] == (col if side == owner else flip[col]) for side, pos in mine)
    if kind in (17, 294):                                 # your vanguard is Armed (17) / armed with <cmp> count cards
        v = g.vg(owner)                                   # (294): sub_140134e30(fighter, card) = its Arms
        n = len(g.arms_of(v)) if v is not None else 0
        return n > 0 if kind == 17 else cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind in (55, 125, 201, 1026):                      # this AUTO's trigger records (history_record_match over the
        src = f.ctx.get("src") if f is not None else None  # event list): 125 type 5 flags 9 = by your card's ability, 201
        mine = src is not None and src in g.inst and g.inst[src].owner == owner   # = not; 55 flags 0xd = by your
        if kind in (125, 201):                            # vanguard's ability; 1026 (dzbt10_e4.c) = 55's test + the
            return mine == (kind == 125)                  # row's filter pairs on the source
        on_vc = mine and bool(f.ctx.get("src_vc"))
        return on_vc and (kind == 55 or filters_ok(g, src, _pairs(c)))
    if kind == 270:                                       # every card of the query has grade <cmp> count (sub_1402eba50,
        units = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if filters_ok(g, u, _pairs(c))]   # flag 0)
        return all(cmp(g.grade(u), c.get("count_compare", 0), c.get("count", 0)) for u in units)
    if kind == 94:                                        # your open RCs <cmp> count (0x1402e3b10: the circle walk)
        return cmp(sum(1 for p_ in RCS if me.circles[p_] is None), c.get("count_compare", 0), c.get("count", 0))
    if kind == 1012:                                      # mod engine: this unit intercepted (live card +0x5C bit 0x100)
        return holder is not None and holder in g.inst and g.has_status(holder, "intercepted")
    if kind == 1110:                                      # mod engine (dzbt11_e2.c): number 148 = the cards still in this
        n = len([u for u in _units(f.sel[0]) if u in g.inst]) if f is not None else 0   # resolution's chosen list 0
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 0:                                         # no condition (case 0x1402e346d returns true)
        return True
    if kind in (129, 130):                                # a card this ability put into soul has name part 13 (129) / 12
        part = 13 if kind == 129 else 12                  # (130): sub_1402df550 (store type 0xe, record_has_name)
        return f is not None and any(t_ == 0xE and u in g.inst and cdb.has_name_part(g.card(u), part, g.parts)
                                     for t_, u in f.results)
    if kind == 142:                                       # a card of the query (none: this card) is in the centre column
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # (sub_1402ed5f0:
        return any(u is not None and u in g.inst and g.pos_of(u) in ("VC", "BC") for u in units)   # circle 1 or 2)
    if kind == 170:                                       # the trigger types among the query's cards <cmp> count
        units = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if filters_ok(g, u, _pairs(c))]
        kinds = {g.card(u).trigger_kind for u in units if g.card(u).trigger_kind}   # (0x1402e404d: sub_140318150)
        return cmp(len(kinds), c.get("count_compare", 0), c.get("count", 0))
    if kind == 344:                                       # NOT: a SelfCardPutDeckBottom record (history 20) this turn of
        names = g.names(holder) if holder is not None and holder in g.inst else set()   # your card with this card's
        return not any(t_ == 20 and cd in g.db and g.db[cd].name in names   # name (sub_1402e2550, as 325)
                       for t_, cd, _fl, _src, _u in me.turn_hist)
    if kind == 177:                                       # your OPPONENT's AttackNum records this turn (history 0x1b on
        return cmp(hist_count(g, 1 - owner, 27, 0), c.get("count_compare", 0), c.get("count", 0))   # sub_140126e60's
        #                                                   player) <cmp> count (0x1402e7fd9)
    if kind == 203:                                       # this ability retired a card for its cost (0x1402e5eb4: store
        return f is not None and any(t_ in (7, 19, 29, 48) and pd   # type 0x2c, flag 0x20)
                                     for t_, pd in f.ctx.get("paid_by_type", []))
    if kind == 117:                                       # the cards this ability soul charged all have different grades
        got = [u for t_, u in (f.results if f is not None else []) if t_ == 0x23 and u in g.inst]   # (sub_1402e1740)
        return len({g.grade(u) for u in got}) == len(got)
    if kind == 51:                                        # the cards this ability returned to the deck <cmp> count (type 6,
        n = sum(1 for t_, _u in (f.results if f is not None else []) if t_ == RES_TO_DECK)   # written by FightActReturnDeck
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))                          # 0x1400f2d1f beside 0x24)
    if kind == 57:                                        # the cards this ability put into the drop for its cost <cmp>
        n = sum(len(pd) for t_, pd in (f.ctx.get("paid_by_type", []) if f is not None else [])   # count (0x1402e5e1b:
                if t_ in (12, 17, 32, 37, 38))                                                  # result type 4, flag 0x20)
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind == 256:                                       # as 257, not negated: this card WAS put into the order zone
        return hist_count(g, owner, 43, 0, [("card", 1, c.get("card", 0) or g.inst[holder].cid)]) > 0
    if kind == 1320 and f is not None:                    # dzbt12_e3.c: the highest grade of YOUR cards revealed by this
        rev = [u for u in f.ctx.get("revealed_all", []) if u in g.inst]   # resolution <cmp> your opponent's highest
        mine = [g.grade(u) for u in rev if g.inst[u].owner == owner]
        theirs = [g.grade(u) for u in rev if g.inst[u].owner != owner]
        return bool(mine and theirs) and cmp(max(mine), c.get("count_compare", 0) or 1, max(theirs))
    if kind == 1330 and f is not None:                    # dzbt12_e4.c: 1019 with each card counted by the cost weight
        costs = f.ab.st[0]["costs"] if f.ab and f.ab.st else []
        part = c.get("subject", 0)
        ents = [costs[part - 1]] if part and part <= len(costs) else ([] if part else costs)
        n = sum(cost_weight(g, f, cost_parts(e_)[0], u) for e_ in ents for u in f.paid_by_entry.get(id(e_), []))
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 1340:                                      # dzbt12_e5.c: it is your opponent's turn
        return g.tp != owner
    if kind == 257:                                       # as 223 with history 0x2b PutOrderZone (case 0x1402e6517)
        return hist_count(g, owner, 43, 0, [("card", 1, c.get("card", 0) or g.inst[holder].cid)]) == 0
    if kind == 335:                                       # case 0x1402e4295: game +0x6a8 (who went first) == you
        return bool(me.went_first)                        # (condition 1 is the same compare with setne)
    if kind == 146:                                       # sub_1402ed3e0: the query's last card (none: this ability's
        lst = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else []   # circle) is on a
        return g.pos_of(lst[-1] if lst else holder) in BACK   # back row circle (sub_140125fc0: positions 2 / 5 / 6)
    if kind == 241:                                       # sub_1402e2760 + xor al, 1: your SelfRearguardRetreat records
        for r in g.p[owner].turn_hist:                    # (history 6) in order: one of your cards that does not share
            u = r[4]                                      # a name with this card ends the walk (not found); another card
            if r[0] != 6 or u is None or u not in g.inst or g.inst[u].owner != owner:   # that shares it = found
                continue
            if not (g.names(u) & g.names(holder)):
                break
            if u != holder:
                return False
        return True
    if kind == 223:                                       # sub_1402f1580 + xor al, 1: NO PutSelfOrderZone record (history
        return hist_count(g, owner, 25, 0, [("card", 1, c.get("card", 0) or g.inst[holder].cid)]) == 0   # 0x19) of the
        #                                                   row's card this turn
    if kind == 280:                                       # sub_1402ebc90: the attacker passes the row's subject pair
        b = g.battle                                      # (record_filter_pairs) and the query's last card (none: this
        lst = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else []   # card) is boosting
        subj = lst[-1] if lst else holder                 # (sub_14014d640)
        return b is not None and b.attacker in g.inst and (subj == b.booster or subj in b.extra_boosters) \
            and filter_ok(g, b.attacker, c.get("subject", 0), c.get("subject_value", 0))
    if kind in (87, 88):                                  # sub_1402f1580: a RidedEntryVanguard record (history 0x28) this
        cid_ = 0xAFA if kind == 87 else 0xAF9             # turn whose card is card 0xafa (87) / 0xaf9 (88)
        return hist_count(g, owner, 40, 0, [("card", 1, cid_)]) >= 1
    if kind == 301:                                       # a card of the query (none: this card) is a regress gauge
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # (sub_1402ef9d0:
        return any(u is not None and u in g.inst and g.zone_of(u) == "gauge"       # is a gauge, +0x58 == 4)
                   and getattr(g.inst[u], "gauge_kind", 0) == 4 for u in units)
    if kind == 302:                                       # this ability's results include type 0x2f (a gauge was put)
        return f is not None and any(t == 0x2F for t, _u in f.results)
    if kind == 325:                                       # NOT: a Bind record (history 38) this turn of your card that
        names = g.names(holder) if holder is not None and holder in g.inst else set()   # shares this card's name
        return not any(t == 38 and cd in g.db and g.db[cd].name in names   # (sub_1402e2550: card_owner, cards_share_name)
                       for t, cd, _fl, _src, _u in me.turn_hist)
    if kind == 1350:                                      # lookback.c (their 10.6.142): a marker; the step-0 conditions behind
        return True                                       # it are checked when the AUTO triggers (engine._trigger_check)
    if kind == 1126:                                      # dzbt11_e3.c (their 10.6.145): the Krysrain option choice is needed
        return not five_different(g, f)                   # = NOT 5+ chosen units with all different names
    if kind == 1125:                                      # mod engine (dzbt11_e3.c): the battle number of THIS battle phase
        return g.phase in ("battle", "battle_start") and cmp(g.p[g.tp].battles, c.get("count_compare", 0), c.get("count", 0))
    if kind in (1120, 1121):                              # mod engine: you cannot (1120) / can (1121) heal by your
        return (g.pstatus(owner, "no_vg_heal") is not None) == (kind == 1120)   # vanguard's abilities (status 512)
    if kind in (1122, 1123):                              # mod engine: this unit's critical was (1122) / was not (1123)
        up = holder is not None and holder in g.inst and (      # increased by non-trigger abilities this turn
            any(m[0] == "crit" and m[1] > 0 for m in g.inst[holder].mods) or g.cont(holder).get("crit", 0) > 0)
        return up == (kind == 1122)                       # shortcut: an ended increase (history 240) is not kept
    if kind in (1101, 1200):                              # mod engine: this ability put a card into your hand from your
        key = "hand_from_soul" if kind == 1101 else "oz_from_damage"   # soul (1101) / your damage card into your order
        cards = f.ctx.get(key, []) if f is not None else []            # zone (1200); filter pairs on that card
        return any(u in g.inst and filters_ok(g, u, _pairs(c)) for u in cards)
    if kind in (1020, 1021):                              # mod engine: this unit is (1020) / is not (1021) in [Mental
        return (holder is not None and holder in g.inst and g.has_status(holder, "mp")) == (kind == 1020)   # Pollution]
    if kind == 1022:                                      # mod engine: it is your end phase
        return g.tp == owner and g.phase in ("end", "end2")
    if kind == 1067:                                      # mod engine (bt17.c): it is your battle phase
        return g.tp == owner and g.phase in ("battle", "battle_start")
    if kind in (16, 30, 286, 287):
        if kind == 30:                                    # you are NOT in Final Rush / Final Burst (4 negated, 0x1402e34b0)
            return not any(e[0] in ("final_rush", "final_burst") for e in me.effects)
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else             ([holder] if kind != 16 else [])
        units = [u for u in units if u is not None and u in g.inst and filters_ok(g, u, _pairs(c))]
        if kind == 16:                                    # 15 negated (0x1402e369d)
            return not any(g.card(u).is_unit and cmp(g.grade(u), c.get("count_compare", 0), c.get("count", 0))
                           for u in units)
        return any(g.inst[u].face_down == (kind == 286) for u in units)   # a card of the query (none: this card) is
        #                                                   face down (286, sub_1402ee280) / face up (287, sub_1402ee4a0)
    if kind == 321:                                       # a card of the query (none: this card) is hollowed
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # (0x1402f0510:
        return any(u is not None and u in g.inst and g.has_status(u, "hollow") for u in units)   # card_is_hollow)
    if kind == 322:                                       # a card this ability called has keyword 30 Hollow
        return f is not None and any(t == RES_CALL and u in g.inst and any(a.keyword == 30 for a in g.card(u).abilities)
                                     for t, u in f.results)   # (0x1402dfe70: results of type 3, card_has_keyword 0x1e)
    if kind == 323:                                       # this ability's results include AppendAdditional (type 0x33)
        return f is not None and any(t == RES_APPEND for t, _u in f.results)
    if kind == 338:                                       # this unit has not become {STAND} during that turn
        return holder is not None and g.inst[holder].stood_turn != g.turn
    if kind == 102:                                       # you rode by a card's effect this turn (history Ride with flag
        return any(k == HIST_RIDE_EFFECT for k, _cid in me.history)   # 0x10, any ability; 0x1402e7a6d)
    if kind == 1006:                                      # mod engine (legion.c): this unit is in Legion
        return holder is not None and g.legion_of(owner) is not None and g.vg(owner) == holder
    if kind == 1007:                                      # mod engine: this unit has not done Legion yet (this stay on VC)
        return holder is not None and me.legion_vg != holder
    if kind in (1000, 1001, 1025, 1100):                      # mod engine (vgdd2_engine.c history_condition): this turn's
        block = "source" if kind == 1025 else "card"      # records of type `subject` with flags subject_value & 0x1FF
        pairs = [(block, ft, fv) for ft, fv in _pairs(c)]  # (+0x10000000: the card also has your vanguard's name), the
        sv = c.get("subject_value", 0)                    # row's filters on the affected card (1025, dzbt10_e4.c: on the
        if sv & 0x10000000:                               # SOURCE card); count (0 = 1) <cmp> (0 = >=); 1001 negates
            v = g.vg(owner)
            if v is None:
                return kind == 1001
            pairs.append(("card", 1, g.inst[v].cid))
        n = hist_count(g, 1 - owner if kind == 1100 else owner, c.get("subject", 0), sv & 0x1FF, pairs)   # 1100
        r = cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0) or 1)   # (dzbt11_e1.c): your OPPONENT's turn list
        return not r if kind == 1001 else r
    if kind in (1009, 1010):                              # mod engine (dzbt10 section): your World is (1009) / is not
        fl = g.cont_player(owner) if not g._in_cont else g._cont_pre_player(owner)   # Stray Garden (status 495 from
        return bool(fl.get("stray_garden")) == (kind == 1009)                       # action 445 on your player card)
    if kind == 1011:                                      # mod engine: it is your turn
        return g.tp == owner
    if kind in (1002, 1003):                              # mod engine (cond_hook): it is phase `subject` (1 stand .. 6
        ph = _engine().PHASE_NO.get(g.phase, 0)           # end); subject_value 1 your turn, 2 your opponent's; 1003 =
        sv = c.get("subject_value", 0)                    # not
        r = ph == c.get("subject", 0) and (sv == 0 or (sv == 1) == (g.tp == owner))
        return not r if kind == 1003 else r
    if kind == 1096:                                      # gunits.c Gyze gate (G-BT14/001 #3 Stride row): the engine reads it
        return bool(g.gyze_ready(owner)) if _gf_piece(_gf_mod().GYZE_MARK) and _gf_piece(_gf_mod().GYZE_COND_MARK) else False   # in the Stride offer too; here for
        #                                                   any other reader (force / scenario reported "NOT IMPLEMENTED")
    if kind in (1555, 1556):                              # the author's vgr_flip.c: the ability's card shows a back face (1555) /
        from .engine import FLIP_BACK                     # not (1556)
        back = holder is not None and holder in g.inst and g.inst[holder].cid in FLIP_BACK
        return back if kind == 1555 else not back
    if kind in (1004, 1005):                              # mod engine: THIS card has a record of history type `subject`
        n = hist_count(g, owner, c.get("subject", 0), c.get("subject_value", 0) & 0x1FF, (), holder)   # this turn
        return (n == 0) if kind == 1005 else n > 0
    if kind in (1102, 1103):                              # mod engine (dzbt11_e1.c): THIS card's LATEST record of type
        recs = [r for r in g.p[owner].turn_hist if r[0] == c.get("subject", 0) and holder in g.inst  # `subject` (any
                and r[1] == g.inst[holder].cid]           # instance) matches the flags subject_value; 1103 = not
        ok = bool(recs) and _hist_rec_ok(g, owner, recs[-1], c.get("subject_value", 0) & 0x1FF)
        return not ok if kind == 1103 else ok
    if kind == 1019 and f is not None:                    # mod engine (dzbt10_e3.c): the cards paid for this activation's
        part = c.get("subject", 0)                        # cost (subject = part + 1, 0 = all) <cmp> count (0 = >=)
        if part:
            costs = f.ab.st[0]["costs"] if f.ab and f.ab.st else []
            n = len(f.paid_by_entry.get(id(costs[part - 1]), [])) if part <= len(costs) else 0
        else:
            n = len(f.paid)
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 1022:                                      # mod engine: it is your end phase
        return g.tp == owner and g.phase in ("end", "end2")
    if kind == 1067:                                      # mod engine (bt17.c): it is your battle phase
        return g.tp == owner and g.phase in ("battle", "battle_start")
    if kind == 339:                                       # case 0x1402e3c30: your circles (sub_140120050 your side,
        n = sum(1 for c_ in RCS if me.markers.get(c_))    # position group 0x10 + 2) with a marker, counted
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))   # (sub_14011f9c0) <cmp> count
    if kind == 348:                                       # case 0x1402e4621: the same call as 124, negated (xor al, 1)
        vals = f.ctx.get("status_values", []) if f is not None else []
        return not (bool(vals) and cmp(vals[0], c.get("count_compare", 0), c.get("count", 0)))
    if kind == 269:                                       # case 0x1402e4165: this card is your vanguard (vanguard_of's
        return holder is not None and holder == g.vg(owner)   # card is this card)
    if kind == 124:                                       # case 0x1402e4605 -> sub_1402df980: the value of the first
        vals = f.ctx.get("status_values", []) if f is not None else []   # store record 0x27 (a status this ability gave,
        return bool(vals) and cmp(vals[0], c.get("count_compare", 0), c.get("count", 0))   # 0x14032bc3f) <cmp> count
    if kind == 291:                                       # case 0x1402e5f3e: fighter +0x9a2c == 0 = no keyword-20 ability
        return me.once_per_fight.get(20, 0) == 0          # used this fight (the counter the keyword gate reads)
    if kind in (56, 254):                                 # 0x1402f02e0 / 0x1402ee070: build_card_query + target_collect;
        us = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if u in g.inst] if c.get("zone", 0) else []
        us = us or ([holder] if holder is not None and holder in g.inst else [])   # none: this card
        if kind == 56:                                    # any of them is {STAND} (card_is_stand)
            return any(not g.inst[u].rested for u in us)
        return g.pos_of(us[-1]) == "VC"                   # 254: the LAST one is a vanguard (is_vanguard)
    if kind == 231:                                       # case 0x1402e8b23: history 0x43 Reveal this turn, flags 0xd (your
        return hist_count(g, owner, 0x43, 0xD,            # card on VC, by an ability), source name part 0x4b (Solrairon,
                          [("source", 2, 0x4B), ("card", c.get("subject", 0), c.get("subject_value", 0))]) > 0   # fixed
    if kind == 1124 and f is not None:                    # mod engine (dzbt11_e3.c): option `count` is among the options
        picked = f.picked if f.picked is not None else (f.options or [f.option])   # action 502 remembered (else the
        return c.get("count", 0) in picked                # game's list: every option picked in this resolution)
    if kind == 1093 or kind == 1013 and not engine_at_least(185):   # mod engine (legion.c): your vanguard is in Legion (1013 until
        return g.legion_of(owner) is not None             # 2026-11-23)
    if kind == 1013:                                      # the author's markers.c (v10.6.185) mk_condition_kind: a Bomb on your
        # opponent's GC (0 / 1) <cmp> count, mk_compare's default (cmp 0) = >=: a row {kind 1013} alone is always TRUE in game
        # (2026-12-07: 7 G rows still use it for Legion; text_row_gate legion-1013). shortcut: vgsim places no Bomb on GC
        n = 1 if BOMB_ID in g.p[1 - owner].markers.get("GC", ()) else 0
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind in (1050, 1051):                          # mod engine (declare.c): start / end a declaration; 1050 leaves
        if f is not None:                                 # one deck card per name until 520 / 1051 (select_cands)
            f.ctx["declare_hide"] = kind == 1050
        return True
    if kind in (1052, 1053):                              # the revealed card has (1052) / has not (1053) the declared name
        rev = [u for u in (f.ctx.get("revealed", []) if f else []) if u in g.inst]
        name = f.ctx.get("declared") if f else None
        same = bool(rev) and name is not None and g.card(rev[-1]).name == name
        return same if kind == 1052 else not same
    if kind == 77:                                        # sub_1402edc50: the query's last card (none: this card) is a
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # unit on RC (sub_1401190b0: record_in_zone 2)
        u = cands[-1] if cands else holder
        return u is not None and u in g.inst and g.card(u).is_unit and g.pos_of(u) in RCS
    if kind in (196, 197):                                # history_query on the OPPONENT (sub_140126e60): type 0x27
        n = hist_count(g, 1 - owner, 0x27, 8)             # EntryVanguard, flag 8 = by an ability; 197 = none
        return (n >= 1) == (kind == 196)
    if kind == 221:                                       # a {player, type 2} record in the battle history (+0xd28)
        b = g.battle
        return b is not None and any(p == owner for p, _u in b.blitz)
    if kind == 143:                                       # sub_1402e0a20: your fighter has status 111 FinalBurst
        return any(e[0] == "final_burst" for e in me.effects)
    if kind == 183:                                       # sub_1402eda40: the query's last card (none: this card) is on
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # GC (sub_140116890 == 7)
        u = cands[-1] if cands else holder
        return u is not None and u in g.inst and g.zone_of(u) == "gc"
    if kind == 12:                                        # sub_1402f1c50: a card of the query is a unit (card_unit_kind_is
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # 1)
        return any(g.card(u).is_unit for u in cands)
    if kind == 327:                                       # cond_has_persona_vanguard 0x1402eb650: the query's LAST card
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # (none: this card) has the persona ride icon
        u = cands[-1] if cands else holder
        return u is not None and u in g.inst and bool(g.card(u).persona)
    if kind in (89, 91):                                  # sub_1402ec570: a card of the query whose critical (89) / base
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # critical (91, flag 1: sub_140116020; printed
        how, n = c.get("count_compare", 0), c.get("count", 0)           # criticals are all 1) <cmp> count
        return any(cmp(g.crit(u) if kind == 89 else 1, how, n) for u in cands if filters_ok(g, u, _pairs(c)))
    if kind == 90:                                        # sub_1402eed30: a card of the query has a Critical status (kind
        cands = zone_cards(g, owner, c.get("zone", 0), f, holder, c)     # 2) whose source is not 3 (a trigger)
        return any(any(m[0] == "crit" for m in g.inst[u].mods) or g.cont(u).get("crit", 0) for u in cands)
    if kind == 1060:                                      # mod engine (eb09.c): this unit's critical compared with count
        return holder is not None and cmp(g.crit(holder), c.get("count_compare", 0), c.get("count", 0))
    if kind == 1082 and g_test():            # gc1.c G-FC03: ALL cards this resolution retired <cmp> count (Distress Dragon)
        return f is not None and cmp(sum(1 for t_, _u in f.results if t_ == RES_RETIRE), c.get("count_compare", 0), c.get("count", 0))
    if kind == 1083 and g_test():            # gc1.c G-FC03: action 1947's power sum for this card (instance) this turn <cmp> count
        h = holder if holder in g.inst else None
        n_ = g.__dict__.get("psum947", {}).get((h, g.inst[h].version, g.turn), 0) if h is not None else 0
        return cmp(n_, c.get("count_compare", 0), c.get("count", 0))
    if kind == 1078 and g_test():            # gc1.c (test build): the units this unit's Engorge retired this turn <cmp> count
        h = holder if holder in g.inst else None
        n_ = g.__dict__.get("engorge_n", {}).get((h, g.inst[h].version, g.turn), 0) if h is not None else 0
        return cmp(n_, c.get("count_compare", 0), c.get("count", 0))
    if kind == 1077 and g_test():            # gc1.c (test build): the current battle's attack did not hit (attacked units,
        b = g.battle                         # none with the hit flag: battle_attacked_list + battle_hit_flag)
        return b is not None and bool(b.targets) and not any(b.hits.get(u, False) for _, u in b.targets)
    if kind == 1076 and (g_test() or engine_at_least(199)):   # gc1_live.c from 10.6.199; (10.6.158 test build): a face up damage card shares a name
        pl_ = g.p[owner]                                  # with one of your heart cards (G-FC01/009 Mikhael)
        vc = pl_.circles.get("VC")
        hearts = [h for h in pl_.heart if vc is not None and g.inst[h].pos == vc]
        return any(g.names(d) & g.names(h) for d in pl_.damage if not g.inst[d].face_down for h in hearts)
    if kind == 1075 and g_test():            # gc1.c (10.6.158 test build): your card went soul -> drop this turn
        return g.soul_drop_turn.get(owner) == g.turn
    if kind == 1074 and g_test():            # gc1.c (10.6.158 test build): this card's previous position was an
        return holder is not None and holder in g.inst and g.inst[holder].prev_zone == "circle"             and g.inst[holder].prev_pos in RCS                # RC (record +0x12 in 2-6): "put into your bind zone from RC"
    if kind == 1080 and g_test():            # gc1.c (test build, 2026-11-18): the cards this ability put into the drop
        n = sum(1 for t_, _u in (f.results if f is not None else []) if t_ == 4)   # zone (store type 4) <cmp> count
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 1092 and g_test():                 # gc1.c gfix round 2 (G-BT09/104 Honoly): the TURN player's attacks this
        return cmp(g.p[g.tp].battles, c.get("count_compare", 0), c.get("count", 0))   # turn (events 176 + 25), either row
    if kind == 1091 and g_test():                 # gc1.c gfix round 2 (G-FC02/041 Brenda): turn slot `count` NOT marked by
        t, who = g.turn_slot_cards.get((owner, c.get("count", 0)), (None, ()))   # THIS card this turn (1069 negated)
        return not (t == g.turn and holder in who)
    if kind == 1095 and g_test():                 # gc1.c (card-fixer 2026-12-05): Generation Break >= count, the game's own
        return g.generation_break(owner) >= c.get("count", 0) >= 1   # count 0x140169670 (VC G unit + face-up G zone); cmp ignored
    if kind == 1094 and g_test():                 # gc1.c g-gaps piece R (2026-11-29): this ability's results of ONE type,
        packed = c.get("count", 0)                # count = N | result type << 8 | side << 20 (0 yours, 1 the opponent's, 2 both)
        t, side = (packed >> 8) & 0xFFF, (packed >> 20) & 3
        n = 0
        for t_, u in (f.results if f is not None else []):
            if t_ != t:
                continue
            mine = u is None or u not in g.inst or g.inst[u].owner == owner   # a record is keyed on the moved card's owner
            n += side == 2 or (side == 0 and mine) or (side == 1 and not mine)
        return cmp(n, c.get("count_compare", 0), packed & 0xFF)
    if kind == 1090 and g_test():                 # gc1.c gfix round 2 (G-FC03/007 Maread): this ability's Call results
        n = sum(1 for t_, _u in (f.results if f is not None else []) if t_ == RES_CALL)   # (store type 3) <cmp> count
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind in (1088, 1089) and g_test():         # gc1.c gfix round 2: cards into YOUR damage zone / YOUR rear-guard attacks
        t_, n_ = g.__dict__.get("dmg_turn" if kind == 1088 else "rga_turn", {}).get(owner, (None, 0))   # this turn
        return cmp(n_ if t_ == g.turn else 0, c.get("count_compare", 0), c.get("count", 0))
    if kind in (1085, 1086, 1087) and g_test():   # gc1.c gfix round 2 (2026-11-21): this ability's results counted
        res = f.results if f is not None else []
        if kind == 1087:                          # two or more cards put into the drop (store type 4), all of one grade
            gr = [g.grade(u) for t_, u in res if t_ == 4 and u in g.inst]   # (G-CB04/016 Slow Divider #2)
            return len(gr) >= 2 and len(set(gr)) == 1
        t = 0x1E if kind == 1085 else RES_DISCARD # 1085 Unlock (type 0x1E, Flageolet); 1086 Discard, both players (MiMi)
        n = sum(1 for t_, _u in res if t_ == t)   # b3_compare: compare 0 = always true, as the exe
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind == 1084 and g_test():            # gc1.c (test build, 2026-11-20 item 8, G-BT07/050): the cards this ability put into
        n = sum(1 for t_, _u in (f.results if f is not None else []) if t_ == RES_PUT_DAMAGE)   # the damage zone <cmp> count
        return cmp(n, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 1097 and g_test():            # gc1.c g-text-only 2026-12-07 (G-BT14/005 Heritage #2): this card is the one action
        h = g.heritage.get(owner) if _gf_piece(_gf_mod().HERITAGE_MARK) else None   # 1977 noted for its player, on the turn
        return h is not None and h[0] == holder and h[1] == g.turn and g.tp == owner   # it queued
    if kind == 1081 and g_test():            # gc1.c (test build, 2026-11-19): no unit was placed on your opponent's VC in
        return g.ride_vc_turn.get(1 - owner, -100) != g.turn - 1   # the ride phase of their preceding turn (G-BT06/104)
    if kind == 1079 and g_test():            # gc1.c (test build, 2026-11-18): this unit is NOT hollowed (321 negated;
        return holder is not None and holder in g.inst and not g.has_status(holder, "hollow")   # G-BT06/090)
    if kind in (1071, 1072, 1073) and g_test():   # gc1.c (10.6.158 test build): rested units counted with the
        side = g.p[1 - owner if kind == 1071 else owner]  # game's query (1071 the opponent's rear-guards, 1072 your front
        rows = {1071: ("FL", "FR", "BL", "BC", "BR"), 1072: ("VC", "FL", "FR"), 1073: ("BL", "BC", "BR")}[kind]   # row, 1073 back row)
        n = sum(1 for p_ in rows if side.circles.get(p_) is not None and g.inst[side.circles[p_]].rested
                and not g.inst[side.circles[p_]].locked)
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind == 1061:                                      # mod engine: your vanguard is {REST}
        v = g.vg(owner)
        return v is not None and g.inst[v].rested
    if kind == 97:
        return not me.rode_this_turn
    if kind == 162:                                       # YOU have a locked rear-guard: the query's player is the owner
        return any(u is not None and g.inst[u].locked for p, u in me.circles.items() if p != "VC")   # ([ctx+4], not 2
        #                                                   = both), zone 3 RC, lock flag q+0x633 (0x1402e3f94). Retail
        #                                                   texts say "any player" (D-SS04/006): the game reads only yours
    if kind == 164:                                       # your center column attacked N or more times this turn
        return cmp(me.center_attacks, c.get("count_compare", 0) or 1, c.get("count", 0))
    if kind == 215:
        return me.ride_phase_vg_turn == g.turn
    if kind in (193, 194):                                # a card the selector finds is (193) / is not (194) in the
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # {i:35} state
        on = any(u is not None and u in g.inst and (g.has_status(u, "unison_dress") or "unison_dress" in g.cont_flags_during(u)) for u in units)   # (0x1402f0b40 ->
        return on if kind == 193 else not on              # card_state_35: status 145 UnisonDress)
    if kind == 8:                                         # the number of the selector's cards <cmp> count, where your
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # units with status 177 count as
                 if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]           # `amount` for a "Mythiarq" card's
        n = len(cands)                                    # ability (0x1402f23a0 + sub_1402f2280)
        if f is not None and f.cid in g.db and "Mythiarq" in g.db[f.cid].name:
            for u in cands:
                for fl in g.cont_flags_during(u):
                    if isinstance(fl, tuple) and fl[0] == "count_as" and g.inst[u].owner == owner:
                        n += fl[1] - 1
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind in RESULT_COUNT and f is not None:            # this ability's results of one type, counted
        n = sum(1 for t, _u in f.results if t == RESULT_COUNT[kind])
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind == 204:                                       # orders you played this turn <cmp> count (fighter +0x9a10)
        return cmp(me.orders_played, c.get("count_compare", 0), c.get("count", 0))
    if kind == 115:                                       # the selector's cards all have different card names
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if u in g.inst]   # (0x1402ecba0)
        return bool(cands) and different_names(g, cands) == len(cands)
    if kind == 112:                                       # ... is in the {i:29} state (0x1402f0d50 -> card_state_29)
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]
        u = units[-1] if units else holder
        return u is not None and u in g.inst and g.has_status(u, "state29")
    if kind in (2, 3):                                    # the selector's last card (none: this card) is in the {i:23}
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # state
        u = units[-1] if units else holder                # (0x1402f0930 -> card_state_23; kinds 2 / 3 share the case)
        return u is not None and u in g.inst and g.has_status(u, "state23")
    if kind == 49:                                        # the selector's card's grade <cmp> the same selector's card
        mine = zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # for the opponent (0x1402e10a0: the query
        theirs = zone_cards(g, 1 - owner, c.get("zone", 0), f, holder, c)   # again with the other player)
        if not mine or not theirs:
            return False
        return cmp(g.grade(mine[0]), c.get("count_compare", 0), g.grade(theirs[0]))
    if kind == 85:                                        # a card the selector finds has only clan `count`
        return any(g.clan_of(u) == c.get("count", 0) and not g.extra_clans(u)   # (0x1402ef150)
                   for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c) if u in g.inst)
    if kind == 86:                                        # the selector's unit attacked <cmp> count times this turn
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # (history
        n = max([sum(1 for r in g.p[g.inst[u].owner].turn_hist if r[0] == 27 and r[4] == u)   # 0x1b AttackNum per
                 for u in units if u is not None and u in g.inst] or [0])                  # card)
        return cmp(n, c.get("count_compare", 0), c.get("count", 0))
    if kind == 100:                                       # the number of different grades among the selector's cards
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # <cmp> count (0x1402ec7c0)
                 if filters_ok(g, u, _pairs(c))]
        return cmp(len({g.grade(u) for u in cands}), c.get("count_compare", 0), c.get("count", 0))
    if kind == 152:                                       # it is your battle phase (turn player, phase 5)
        return g.tp == owner and g.phase in ("battle", "battle_start")
    if kind == 161:                                       # this unit is on a circle with a marker (subject 1: card id)
        pos = g.pos_of(holder) if holder is not None else None   # (0x1402eef60)
        marks = g.p[owner].markers.get(pos, []) if pos else []
        if c.get("subject") == 1:
            return c.get("subject_value", 0) in marks
        return bool(marks)
    if kind == 282:                                       # a card this ability revealed passes the subject pair
        cards = f.ctx.get("revealed", []) if f is not None else []   # (sub_14014c250: result 0x1C Reveal)
        return any(filter_ok(g, u, c.get("subject", 0), c.get("subject_value", 0)) for u in cards if u in g.inst)
    if kind == 72:                                        # the number of different card names among the selector's
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # cards <cmp> count (0x1402ec370:
                 if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]           # build_card_query, target_collect,
        return cmp(different_names(g, cands), c.get("count_compare", 0), c.get("count", 0))   # 0x140316920 counts)
    if kind == 98:                                        # the sum of the grades of the selector's cards <cmp> count
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # (0x1402f1810: build_card_query,
                 if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]           # target_collect, card_grade sum,
        return cmp(sum(g.grade(u) for u in cands), c.get("count_compare", 0), c.get("count", 0))   # ecompare)
    if kind == 25:                                        # every card in your order zone is a World (0x1402e0ea0:
        return all(g.card(u).is_order and g.card(u).category == 2 for u in me.order_zone)   # zone 0xC, criterion 0xC 2)
    if kind in (26, 27):                                  # fighter_has_world 0x1401363a0: 1 = Dark Night (status 0x12),
        fl = g.cont_player(owner) if not g._in_cont else g._cont_pre_player(owner)   # 2 = Abyssal Dark Night (0x13)
        return bool(fl.get("dark_night" if kind == 26 else "abyssal"))
    if kind == 4:                                         # your fighter has status 10 FinalRush or 111 FinalBurst
        return any(e[0] in ("final_rush", "final_burst") for e in me.effects)   # (0x140127580, status test 0x140112a30)
    if kind == 84:                                        # a card the selector finds (zone 0 = this unit) has status 62
        units = zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder]   # GetFriend
        return any(u is not None and u in g.inst and "friend" in g.cont_flags_during(u) for u in units)   # (0x1402ee6c0:
        #                                                   build_card_query + target_collect, status 0x3e test 0x140112a30)
    if kind == 1064 and engine_at_least(93):              # mod engine (diffnames.c, 10.6.93): different card NAMES among
        cands = [u for u in zone_cards(g, owner, c.get("zone", 0), f, holder, c)   # the selector's cards <cmp> count
                 if filters_ok(g, u, _pairs(c)) and _grade_ok(g, u, c)]
        return cmp(len({g.card(u).name for u in cands}), c.get("count_compare", 0), c.get("count", 0))
    if kind == 1070 and engine_at_least(138):             # approxfix.c (10.6.138): battle slot `count` marked in THIS battle
        return g.once_battle.get((owner, c.get("count", 0))) == (g.turn, g.p[g.tp].battles)
    if kind in (1068, 1069) and engine_at_least(137):     # approxfix.c (10.6.137): turn slot `count` of this player free
        t, who = g.turn_slot.get((owner, c.get("count", 0)), (None, None))   # (1068) / used this turn by THIS card (1069)
        if kind == 1069 and engine_at_least(142):         # 10.6.142: any copy that marked it this turn (two Gadriels)
            t, who = g.turn_slot_cards.get((owner, c.get("count", 0)), (None, ()))
            return t == g.turn and holder in who
        if kind == 1068 and c.get("count", 0) >= 26 and engine_at_least(178):   # 10.6.178: slots 26+ = for that fight
            return t is None
        if not 0 <= c.get("count", 0) < (32 if engine_at_least(178) else 8):
            return False
        return t != g.turn if kind == 1068 else (t == g.turn and who is not None and who == holder)
    if kind == 1063 and engine_at_least(91):              # mod engine (oncebattle.c, 10.6.91): slot `count` of this player
        return g.once_battle.get((owner, c.get("count", 0))) != (g.turn, g.p[g.tp].battles)   # unused in this battle
    if kind == 1062:                                      # mod engine (unlocktarget.c): a unit noted for this card's
        if f is not None and any(c == f.cid and t == g.turn for c, _u, t in g.unlock_notes):   # unlock is still reachable
            return bool(unlock_noted(g, f.cid))
        s = f.ctx.get("subject") if f else None
        return s is not None and g.pos_of(s) is not None and not g.inst[s].locked
    h = PER_CARD_HISTORY.get(kind)
    if h is not None and h["type"] is not None:           # per_card_history 0x1402f1190 -> sub_1402e2970: records
        units = (zone_cards(g, owner, c.get("zone", 0), f, holder, c) if c.get("zone", 0) else [holder])   # about the
        units = [u for u in units if u is not None and filters_ok(g, u, _pairs(c))]   # LAST card of the selector's list
        if not units:
            return h["neg"]
        pairs = [(b, c.get("subject", 0), c.get("subject_value", 0)) if ft == "subject" else (b, ft, fv)
                 for b, ft, fv in h["pairs"]]
        n = hist_count(g, owner, h["type"], h["flags"] or 0, [p for p in pairs if p[1]], card=units[-1])
        ok = n > 0 if not h["count"] else cmp(n, h["compare"], h["count"])
        return ok != h["neg"]
    h = SAME_TIME.get(kind)
    if h is not None:                                     # history 35 / 36 with query flag 0x40: the cards of ONE cost
        best = max([n for t, n, vc in me.same_time if t == h["type"] and (vc or not h["flags"] & 4)] + [0])   # payment
        return cmp(best, c.get("count_compare", 0), c.get("count", 0)) != h["neg"]   # (flag 4: of your vanguard)
    h = SUBJECT_HISTORY.get(kind)
    if h is not None:                                     # sub_1402e1e70: history with the row's subject as a pair
        who = owner if h["player"] == "owner" else 1 - owner
        pairs = [(b, c.get("subject", 0), c.get("subject_value", 0)) if ft == "subject" else (b, ft, fv)
                 for b, ft, fv in h["pairs"]]
        pairs = [p for p in pairs if p[1]]                 # an empty subject block adds no restriction
        n = hist_count(g, who, h["type"], h["flags"] or 0, pairs)
        want = c.get("count", 0) if h["count"] == "row" else h["count"]
        how = c.get("count_compare", 0) if h["compare"] == "row" else h["compare"]
        ok = n >= 1 if not want else cmp(n, how, want)   # count 0: any matching record (sub_14014f760)
        return ok != h["neg"]
    h = RESULT_CONDS.get(kind)
    if h is not None and h["type"] is not None:           # this ability's result list has (or not) an act type
        pairs = h.get("pairs")                            # (sub_1402df470 -> 0x14014c250)
        has = f is not None and any(t == h["type"] and (not pairs or (u in g.inst and filters_ok(g, u, pairs)))
                                    for t, u in f.results)
        return has != h["neg"]
    h = FILTERED_HISTORY.get(kind)
    if h is not None and h["type"] is not None:           # one history query with filter pairs, ">= 1" (0x1402e1ed0)
        who = owner if h["player"] == "owner" else 1 - owner
        return (hist_count(g, who, h["type"], h["flags"] or 0, h["pairs"]) >= 1) != h["neg"]
    h = HISTORY_CONDS.get(kind)
    if h is not None and h["type"] is not None:
        n = hist_count(g, owner, h["type"], h["flags"] or 0)
        how = c.get("count_compare", 0) if h["compare"] == "row" else h["compare"]
        want = c.get("count", 0) if h["count"] == "row" else h["count"]
        return cmp(n, how, want) != h["neg"]
    g.unknown("condition", kind, f)
    return False


BOMB_ID = 11010     # markers.c: the Bomb marker card (D-IB01/T01)


def bombs_on(g, player):
    """markers.c bombs_on: `player`'s rear-guard circles with a Bomb marker."""
    return sum(1 for c in RCS if BOMB_ID in g.p[player].markers.get(c, []))


# per-X actions that count this ability's own results: action -> result type (None: select 0's chosen cards)
PER_RESULT = {104: None, 129: 0x13, 249: 0x1E, 224: 4, 347: 0xE, 51: 4}   # 51: per_x 0x1402f7797, type 4 PutDrop


GRANT_BIND = {14229}    # grantbind.c g_gb_granters: BT12/029 Exorcist Mage, Dan Dan
if cdb.POOL == "super":  # the Super mod's pool: 11010 is another card there, and its engine has no markers.c / grantbind.c
    BOMB_ID, GRANT_BIND = -1, set()


def bind_owner(g, f):
    """Whose effect a bind is (zone high 0x89 "bound with this card's effect"): the resolving ability's card, or - engine
    10.6.130, grantbind.c - the triggering card when the ability is one a granter gives it (Dan Dan's AUTO for the
    placed "Dungaree" unit: another card of the same player)."""
    t = f.ctx.get("subject")
    if engine_at_least(130) and f.cid in GRANT_BIND and t is not None and t in g.inst and t != f.holder \
            and g.inst[t].owner == f.owner:
        return t
    return f.holder


def different_names(g, units):
    """How many different card names a list has (sub_140316920 over card_names: a card whose names were all seen adds
    nothing; names a status 119 adds count)."""
    seen, n = set(), 0
    for u in units:
        ns = g.names(u)
        if g.inst[u].zone == "soul" and any(filter_ok(g, u, t, v)      # status 108 (0x140316a89): your soul card the
                                            for t, v in g.cont_player(g.inst[u].owner).get("soul_kind", ())):
            n += 1                                        # status covers adds its names without the "seen" test (caller
            seen |= ns                                    # flag r8b: condition 72 passes 1; sub_140316e70 its own)
            continue
        if not ns & seen:
            n += 1
        seen |= ns
    return n


def _revealed_by_vanguard(g, cards):
    """FightActReveal 0x14033a519: 229 per revealed normal unit (card +0x324 == 1, +0x328 == 1) with the effect source."""
    fr = g._res_frame
    src = fr.holder if fr is not None and fr.holder in g.inst else None
    for u in cards:
        if u in g.inst and g.card(u).type == cdb.T_UNIT:
            g.fire(229, u, player=g.inst[u].owner, fsub=src)


def reveal_results(g, cards):
    """FightActReveal 0x14033a480: result 0x1D per card revealed from the hand (position 9), then 0x1C once; a turn
    history record 0x43 Reveal per card (0x14033a5b2, condition 231)."""
    for u in cards:
        if u in g.inst:
            g.hist(g._res_frame.owner if g._res_frame is not None else g.inst[u].owner, 0x43, u)
    for u in cards:
        if g.zone_of(u) == "hand":
            g.result(0x1D, u)
    g.result(0x1C)
    if g._res_frame is not None:                          # (condition 282 reads the revealed cards)
        g._res_frame.ctx["revealed"] = list(cards)
        g._res_frame.ctx.setdefault("revealed_at", {}).update({u: g.zone_of(u) for u in cards if u in g.inst})
        g._res_frame.ctx.setdefault("revealed_all", []).extend(cards)   # condition 1320: both players' reveals
    _revealed_by_vanguard(g, cards)


def hist_count(g, owner, t, qflags, pairs=(), card=None):
    """history_query 0x14014f5b0 / history_record_match 0x140150910: records of type t in the owner's turn history whose
    record flags and source pass every set query flag bit (1 your card, 2 opponent's, 4 source on VC, 8 by an ability,
    0x10 by an effect, 0x20 for a cost, 0x80 source is a Set order, 0x100 source is a unit), then the query's filter pairs
    [(block, filter, value)]: block "source" = query+0x20 on the source card, "card" = +0x3C on the record's card."""
    n = 0
    for rec in g.p[owner].turn_hist:
        rt, cid, fl, src = rec[:4]
        if card is not None and (len(rec) < 5 or rec[4] != card):
            continue
        if rt != t:
            continue
        if qflags & (1 | 2 | 4 | 0x80 | 0x100) and src is None:
            continue
        if qflags & 1 and src[0] != owner or qflags & 2 and src[0] == owner or qflags & 4 and not src[1]:
            continue
        if qflags & 8 and not fl & 1 or qflags & 0x10 and not fl & 2 or qflags & 0x20 and not fl & 4:
            continue
        if qflags & 0x80 and src[2] != "set" or qflags & 0x100 and src[2] != "unit":
            continue
        if pairs:
            ok = True
            for block, ft, fv in pairs:
                who = (src[3] if src is not None and len(src) > 3 else None) if block == "source" else cid
                if who not in g.db or not card_filter_ok(g, g.db[who], ft, fv):
                    ok = False
                    break
            if not ok:
                continue
        n += 1
    return n


def _hist_rec_ok(g, owner, rec, qflags):
    """One record through hist_count's flag tests (history_record_match 0x140150910)."""
    saved = g.p[owner].turn_hist
    g.p[owner].turn_hist = [rec]
    try:
        return hist_count(g, owner, rec[0], qflags, ()) == 1
    finally:
        g.p[owner].turn_hist = saved


TAROUTACHI_GUNITS = {27508, 26819}   # gc1.c g_gc1_taroutachi_gunits (touken 1971); 26819 G-THD01/019 (alpha B5, vt117)
# g-gaps-5 2026-11-30: gc1.c g_gc1_as_531 / 217 / 406 (action 1973 / status 624): G units by id per name part
STRIDE_AS_GUNITS = {531: {26801, 26802, 26803, 26804, 26819, 26881, 26882, 26883, 26884, 26899},
                    217: {22007, 22125, 22166, 22579, 24894, 24896, 24897, 24942, 24943, 24961, 26220, 26311, 31476},
                    406: {24898, 24911, 24944, 26219, 31901}}


def stride_grade(g, u, f):
    """A card's grade for the Stride Step's total: action 206 (status StrideCostDiscardGrade, a {Hand} CONT of the card)
    = 'may be discarded as grade N while paying the cost for Stride'."""
    if f is not None and f.kind == "stride" and u in g.inst and g_test() and g.cont_player(g.inst[u].owner).get("cf_stride"):
        return g.grade(u) + 3                         # gc1.c action 1951 / status 591 (Chronofang G-BT07/010): grade +3
    if f is not None and f.kind == "stride" and u in g.inst and g_test():   # gc1.c gfix E2 955 / 956 (592 / 593), not bound:
        cp = g.cont_player(g.inst[u].owner)                 # 956 +3 only while the striding G unit (f.holder) is a Blaster
        if cp.get("stride_p3_blaster") and f.holder in g.inst and "Blaster" in g.card(f.holder).name:
            return g.grade(u) + 3
        if cp.get("stride_p2"):
            return g.grade(u) + 2
        # touken-builder 2026-11-29: gc1.c action 1971 / status 622 (G-TB01/015 Jiroutachi): +2 only while the striding G unit is
        # a Taroutachi G unit, by id as the engine (g_gc1_taroutachi_gunits: G-TB01/008 = 27508)
        if cp.get("stride_p2_taroutachi") and f.holder in g.inst and g.inst[f.holder].cid in TAROUTACHI_GUNITS:
            return g.grade(u) + 2
    if f is not None and f.kind == "stride" and u in g.inst:
        for ab in g.card(u).abilities:
            # the header keyword's gate counts too (2026-11-27 bug-desk, PR/0448 Gororo: GB1 keyword 15; INFERRED: the exe's
            # vf 0xa0 gate 0x140319200 runs for this hand CONT as for any CONT)
            if ab.kind == 1 and g._zone_ok(ab, u) and g._gates_ok(ab, g.inst[u].owner, u):
                for st in ab.st[:1]:              # the CONT's step conditions count (G-BT06/100: "a vanguard with Maiden of")
                    if not conditions_ok(g, None, st["conditions"], g.inst[u].owner, u):
                        continue
                    for e in st["effects"]:
                        if e.get("action") == 206 and (e.get("target", 0) >> 16) == 0x23:
                            return max(g.grade(u), e.get("amount", 0))
                        # g-gaps-5: gc1.c 1973 / 624 (G test): as 206, only while the striding G unit (f.holder) has the
                        # part (pair 2 / replace_value; no pair = any G unit); amount 1..4 as the engine
                        if (e.get("action") == 1973 and g_test() and (e.get("target", 0) >> 16) == 0x23
                                and 1 <= e.get("amount", 0) <= 4
                                and (not e.get("replace") or (e.get("replace") == 2 and f.holder in g.inst and
                                     g.inst[f.holder].cid in STRIDE_AS_GUNITS.get(e.get("replace_value", 0), ())))):
                            return max(g.grade(u), e.get("amount", 0))
    return g.grade(u)


def card_filter_ok(g, c, ftype, value):
    """A filter pair on a card record (no live unit: history records, record_filter_pairs 0x1400b1e20): the card-level
    filter types of filter_ok."""
    t = ftype & 0xFFFF
    if t in (1, 9):
        return value in g.db and c.name == g.db[value].name
    if t == 2:
        return cdb.has_name_part(c, value, g.parts)
    if t == 15:
        return not cdb.has_name_part(c, value, g.parts)
    if t == 3:
        return value not in g.db or c.name != g.db[value].name
    if t == 4:
        return (c.type == cdb.T_TRIGGER) if value == 2 else (c.type == cdb.T_UNIT)
    if t == 5:
        return c.order_kind == value
    if t == 8:
        return any(a.keyword == value for a in c.abilities if a.kind != 0)   # not a hidden (only granted) row
    if t == 10:
        return c.is_unit if value == 1 else c.is_order
    if t == 13:
        return c.nation == value
    if t == 6:
        return c.is_order and c.category == value
    if t == 7:
        return value in c.races
    if t == 16:
        return g.clan_of(uid) == value if uid in g.inst else c.clan == value
    if t == 17:
        return c.trigger_kind == value
    if 18 <= t <= 23:
        return cmp(c.grade, t - 17, value)
    return True


def hist_source(g, f):
    """(owner, on VC, kind) of an ability's card for its history records."""
    u = f.holder
    c = g.db.get(f.cid)
    kind = "unit" if c is not None and c.type in (cdb.T_UNIT, cdb.T_TRIGGER, cdb.T_G) else (
        "set" if c is not None and c.order_kind == 3 else "order")
    return (f.owner, u is not None and g.pos_of(u) == "VC", kind, f.cid)


def look_back(st):
    """lookback.c (their 10.6.142, ours 10.6.189): step 0 starting with condition 1350 = its other conditions were checked
    when the AUTO triggered and are not checked again (FightTableAbility slot 29 answers true for that step)."""
    conds = st["conditions"]
    return bool(conds) and conds[0].get("kind") == 1350 and engine_at_least(189)


def conditions_ok(g, f, conds, owner=None, holder=None):
    """AND until the first entry whose count_compare high half is 2, then OR of the rest (condition_list_eval)."""
    if not conds:
        return True
    split = next((k for k, c in enumerate(conds) if (c.get("count_compare", 0) >> 16) == 2), len(conds))
    head = all(condition(g, f, c, owner, holder) for c in conds[:split])
    if split == len(conds):
        return head
    return head and any(condition(g, f, c, owner, holder) for c in conds[split:])


def entry_cond_ok(g, f, e):
    """Entry-level cond_* (on costs, selects, effects)."""
    ck = e.get("cond_kind", 0)
    if not ck:
        return True
    kind, how = ck & 0xFFFF, (ck >> 16) & 0xFFFF   # the entry wrapper 0x1402df430 reads entry+0x28 as two words: the kind
    if kind == 18:                                  # and the compare (+0x2A), count = dword +0x2C, no subject block
        return f.option == e.get("cond_count", 0)
    c = {"kind": kind, "count_compare": how, "zone": e.get("cond_zone", 0), "count": e.get("cond_count", 0),
         "grade": e.get("cond_grade", 0), "grade_compare": e.get("cond_grade_compare", 0),
         "filters": e.get("cond_filters", 0), "filter": e.get("cond_filter", 0),
         "filter_value": e.get("cond_filter_value", 0), "filter2": e.get("cond_filter2", 0),
         "filter2_value": e.get("cond_filter2_value", 0)}
    return condition(g, f, c)


# ---------------------------------------------------------------- costs
def orig_act_cost_cb(g, f):
    """status 91 OriginStartupAbilityCostCB (action 184) on the ability's card: cost_request_build 0x1402dbad0 asks it
    (0x140112a30(card +0x68, 0x5b, NULL, 1)) for an ACT (vf28 == 3) that is one of the card's own rows (0x140118e30), then
    builds cost part 0 as CB (status amount 0x140112720) and empties the other parts. None when it does not apply.
    shortcut: the first such status's amount (the exe's 0x140112720 read order was not traced)"""
    h = f.holder
    if f.kind != "act" or h is None or h not in g.inst or f.cid != g.inst[h].cid or f.ab not in g.card(h).abilities:
        return None
    return next((s[0][1] for s in g.inst[h].status if isinstance(s[0], tuple) and s[0][0] == "orig_act_cost_cb"), None)


def cost_parts(e):
    v = e.get("cost", 0) & 0xFFFFFFFF
    return v & 0xFFFF, v >> 16


def cost_cands(g, f, e):
    """(candidates, how many) for a cost entry that moves cards; ([], n) for counters."""
    t, n = cost_parts(e)
    if n >= 99 and n != ONE_OR_MORE:                      # cost_req_amount 0x1402dd960: the amount word goes through the number
        n = dyn_count(g, f, n)                            # resolver 0x1403175e0 (+ the engine's numbers), every check and payment
    me = g.p[f.owner]
    zone = e.get("zone", 0)
    pairs = _pairs(e)
    pick = lambda us: [u for u in us if filters_ok(g, u, pairs) and _grade_ok(g, u, e)]
    if t in (7, 19, 29) and (zone or 0x30001) >> 16 == 3 and not f.ctx.get("_no_gauge") \
            and g.cont_player(f.owner).get("gauge_for_retire"):
        f.ctx["_no_gauge"] = True                         # status 114 (cost_req_extra 0x1402deca0: types 7 / 19 / 29 on
        try:                                              # zone high 3): your gauges that pass the cost's query join the
            cands, n = cost_cands(g, f, e)                # candidates
        finally:
            del f.ctx["_no_gauge"]
        return cands + [u for u in pick(me.gauge) if u not in cands], n
    if t == 1:                                            # Counter-Blast: face-up damage (less by statuses 77 / 97)
        # zone low 6 = "other than this card": a Counter Blast of "another card" cannot turn the ability's own card face down
        # (the exe's cost query applies the qualifier like any select; Danielle BT13/009 paid with herself in vgsim until 2026-11-12)
        own = f.holder if (zone & 0xFFFF) == 6 else None
        return pick([u for u in me.damage if not g.inst[u].face_down and u != own]), max(0, n - cb_minus(g, f))
    if t in (2, 22, 24):                                  # Soul-Blast (22 = "one or more"; 24 = with different grades,
        soul = zone_cards(g, f.owner, ((zone >> 16 or 8) << 16) | (zone & 0xFFFF), f, f.holder)             if zone & 0xFFFF > 1 else list(me.soul)       # cost act 2 like SB); a zone low = the cost query's qualifier
        return pick(soul), n                              # (0x55 named as this card: DZ-BT08/SEC01; cost_check 2026-11-17)
    if t == 3:                                            # discard from hand (less by lbt02_e3.c action 561 on this unit)
        h_ = f.holder
        if h_ is not None and h_ in g.inst and zone in (0, 0x40001):
            n = max(0, n - sum(s_[0][1] for s_ in g.inst[h_].status if isinstance(s_[0], tuple) and s_[0][0] == "discard_minus"))
        if zone >> 16 in (0x21, 0x23):                    # "discard this card" (32 rows, {ACT}{Hand}: D-SS09/009
            return ([h_] if h_ is not None and h_ in g.inst and g.zone_of(h_) == "hand" else []), n   # Katarigitsune,
            #   the DZ-BT05 Summit Flare family): vgsim discarded ANOTHER hand card until 2026-12-02 (replay 172947 #21)
        if zone >> 16 == 0x19:                            # the top N of your deck into the drop (7 rows: D-BT12/095
            return (list(reversed(me.deck[-n:])) if len(me.deck) >= n else []), n   # Pulsating Hood; as cost 9 / 12)
        if zone >> 16 not in (0, 4):                      # any other zone: the cost query reads it (0x910001 = a gauge)
            return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
        hand = zone_cards(g, f.owner, zone, f, f.holder) if zone >> 16 == 4 and zone & 0xFFFF > 1 else me.hand
        return pick([u for u in hand if u != f.holder]), n   # zone 0x40055: a card named as this card (BT05/005 The End)
    if t == 28:                                           # turn N face-down cards of the zone face up (the G zone)
        return pick([u for u in zone_cards(g, f.owner, zone, f, f.holder) if g.inst[u].face_down]), n
    if t == 31:                                           # put N chosen cards (that were in the ride deck) into the ride
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n   # deck face up
    if t == 27:                                           # discard cards with a total grade >= N (the Stride Step cost)
        return pick(zone_cards(g, f.owner, zone, f, f.holder) if zone else list(me.hand)), n
    if t == 33:                                           # FightActRemoval: chosen cards of the zone (0x23 = this card)
        h_ = f.holder                                     # (less by dzbt12_e4.c action 670 on this unit)
        if h_ is not None and h_ in g.inst:
            n = max(0, n - sum(s_[0][1] for s_ in g.inst[h_].status if isinstance(s_[0], tuple) and s_[0][0] == "remove_minus"))
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t == 4 and zone and zone >> 16 not in (0x21, 0x23):  # put the chosen matching card(s) into the soul
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t == 6 and zone and zone >> 16 not in (0x21, 0x23):  # rest the chosen matching stand unit(s) (BT03/008 rear-guard,
        return pick([u for u in zone_cards(g, f.owner, zone, f, f.holder)   # EB09/002 your vanguard, a Base)
                     if not g.inst[u].rested]), n
    if t in (4, 6):                                       # this unit/card into soul, rest this unit
        h = f.holder
        if h is None:
            return [], n
        if zone >> 16 == 0x21 and g.pos_of(h) is None:
            return [], n
        if t == 6 and g.inst[h].rested:
            return [], n
        return [h], n
    if t in (9, 35) and g.dz12_notes.get("no_bind") and not f.ctx.get("_dz12_nb"):   # action 672: these names
        f.ctx["_dz12_nb"] = True                          # cannot be bound from your drop
        try:
            cands, n = cost_cands(g, f, e)
        finally:
            del f.ctx["_dz12_nb"]
        return ([u for u in cands if not _no_bind(g, f.owner, u)] if cands is not None else cands), n
    if t == 35:                                           # bind face down (cost act 0x17): this unit / card or the zone's
        if zone >> 16 in (0x21, 0x23):
            return ([f.holder] if f.holder is not None and f.holder in g.inst else []), n
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t == 48:                                           # retire one or more, up to N (cost act 7, as cost 7)
        return pick(zone_cards(g, f.owner, zone or 0x30001, f, f.holder)), n
    if t == 7:                                            # retire: this unit (0x210000) or one of your rear-guards
        if zone >> 16 == 0x21:                            # (a guardian too: BT15/032 Rubidium retires itself from GC)
            return ([f.holder] if f.holder is not None and g.zone_of(f.holder) in ("circle", "gc") else []), n
        return pick(zone_cards(g, f.owner, zone or 0x30001, f, f.holder)), n
    if t == 9:                                            # bind (from soul with a filter, or this card)
        if zone >> 16 in (0x21, 0x23) or not zone:
            return ([f.holder] if f.holder is not None else []), n
        if zone >> 16 == 0x19:                            # the top N of your deck (mod-only BT12/004). VGDD2.exe: the
            return (list(reversed(me.deck[-n:])) if len(me.deck) >= n else []), n   # candidates come from the cost's
            # own zone (cost_req_candidates 0x1402dcd80 adds zones only for damage / soul / energy types; cost_req_flags
            # treats 9 like 12), and pay kind 9 (0x1402ddfb0) pays with FightActBind (0x14031f9a0), the act 13 retail
            # deck-top bind effects use (BT08/008 #2)
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t == 25:                                           # scout cards of the cost's zone (pay kind 0x12)
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t == 19:                                           # retire one or more token units
        return pick(zone_cards(g, f.owner, zone or 0x30001, f, f.holder)), n
    if t == 29:                                           # retire a named rear-guard and a token (Radylina)
        return pick(zone_cards(g, f.owner, zone or 0x30001, f, f.holder)), n
    if t == 36:                                           # Energy-Blast (less by mod engine status 500, action 454, for the
        h_ = f.holder                                     # unit's own printed AUTO abilities: the EB twin of status 97)
        if f.kind == "auto" and h_ is not None and h_ in g.inst and f.cid == g.inst[h_].cid:
            n = max(0, n - sum(s_[0][1] for s_ in g.inst[h_].status if isinstance(s_[0], tuple) and s_[0][0] == "auto_eb_minus"))
        return [], n
    if t == 5:                                            # reveal this card / a matching card from your hand
        if zone >> 16 in (0x21, 0x23):
            return ([f.holder] if f.holder is not None else []), n
        if zone >> 16 not in (0, 4):                      # another zone: the cost query reads it like any zone (51 rows,
            return pick([u for u in zone_cards(g, f.owner, zone, f, f.holder) if u != f.holder]), n   # 0xB0096 / 0xB0003 =
            #                                               the ride deck: DZ-BT05/082 Tiglatt reveals a grade 3 "Liael"
            #                                               from it, replay 20261201-164137 #9; vgsim read the hand until 2026-12-02)
        hand = zone_cards(g, f.owner, zone, f, f.holder) if zone >> 16 == 4 and zone & 0xFFFF > 1 else me.hand
        return pick([u for u in hand if u != f.holder]), n   # zone low: as discard (D-BT03/048 0x4001c)
    if t in (10, 11, 20, 12, 39) and (zone >> 16 in (0x21, 0x23) or not zone):
        h = f.holder                                      # this card / unit (to the deck top / bottom, into the drop)
        if h is None or (zone >> 16 == 0x21 and g.pos_of(h) is None):
            return [], n
        return [h], n
    if t == 12 and zone >> 16 == 0x19:                    # the top N cards of your deck into the drop zone
        return (list(reversed(me.deck[-n:])) if len(me.deck) >= n else []), n
    if t == 12:                                           # chosen cards of the zone into the drop zone (retail: soul
        if zone >> 16 in (0x21, 0x23):                    # BT07/039#1, bind DZ-BT07/136#1, this card BT08/048#0)
            return ([f.holder] if f.holder is not None else []), n
        return pick(zone_cards(g, f.owner, zone, f, f.holder)), n
    if t in (10, 11, 20):                                 # chosen cards to the top (10, 20) / bottom (11) of the deck
        cands = pick(zone_cards(g, f.owner, zone, f, f.holder))
        if t == 11 and n == 4 and _dogetts_out(g):       # gc1.c gfix round 2: a Dogetts on any RC: a four-card deck-bottom
            cands = [u for u in cands if g.grade(u) >= 2]  # (Legion) cost takes grade 2+ only (to the TOP: pay_entry, vt61)
        return cands, n
    if t == 15:                                           # the selector's cards into the damage zone: the zone decides
        if zone >> 16 in (0x21, 0x23):                    # (retail D-BT02/101 zone 0x21 = this unit; BT09/005, G-FC02/010
            return ([f.holder] if f.holder is not None and f.holder in g.inst else []), n   # 0x30001 = your rear-guards;
        return pick([u for u in (zone_cards(g, f.owner, zone, f, f.holder) if zone else me.hand) if u != f.holder]), n
        #   hand rows 0x40001; INFERRED from the retail rows, the exe pay kind was not read). 2026-12-07 G scan (force): vgsim always took hand cards, so Nociel's "two rear-guards" cost
        #   dumped two hand cards into the damage zone (6 damage, lost)
    if t == 34:                                           # lock N of your rear-guards
        return pick(zone_cards(g, f.owner, zone or 0x30001, f, f.holder)), n
    if t == 18:                                           # "pay one of these" (pay kind 0x1a, no act): no cards of its own
        return [], n
    if t in (17, 32, 37, 38, 21, 26, 42, 43, 44, 47):     # the selector's cards, moved by the type's pay act (cost type ->
        if zone >> 16 in (0x21, 0x23):                    # pay kind 0x1402ddfb0, pay table 0x14080b540; see COSTS)
            return ([f.holder] if f.holder is not None and f.holder in g.inst else []), n
        src = zone_cards(g, f.owner, zone, f, f.holder) if zone else [u for u in me.hand if u != f.holder]
        return pick(src), n
    if t == 39:                                           # put the named units from your RC into the soul (one per name)
        cands = zone_cards(g, f.owner, zone or 0x30001, f, f.holder)
        return [u for u in cands if any(filter_ok(g, u, ft, v) for ft, v in pairs)], n
    if t == 40:                                           # reveal N cards with different grades from hand
        return list(me.hand), n
    g.unknown("cost", t, f)
    return None, n


def cb_minus(g, f):
    """How much less a Counter-Blast costs: player status 77 NextDecreasePayCB (action 157, the next one) + unit status 97
    OriginAutoAbilityCostReducedByCB (action 195) on the holder for its own printed AUTO abilities."""
    n = 0
    st = g.pstatus(f.owner, "next_cb_minus")
    if st is not None:
        n += st[0] or 1
    if f.ctx.get("alch") and g.pstatus(f.owner, "alch_cb_minus") is not None:   # status 25 NextAlchemagicDecreaseCB
        n += g.pstatus(f.owner, "alch_cb_minus")[0] or 1                         # shortcut: not used up
    h = f.holder
    if f.kind == "auto" and h is not None and h in g.inst and f.cid == g.inst[h].cid and f.ab in g.card(h).abilities:
        n += sum(1 for s in g.inst[h].status if s[0] == "auto_cb_minus")
    if h is not None and h in g.inst:
        n += sum(1 for s in g.inst[h].status if s[0] == "next_cb_minus")
        if f.kind == "act" and f.cid == g.inst[h].cid and f.ab in g.card(h).abilities:   # dzbt12_e4.c action 671
            n += sum(s[0][1] for s in g.inst[h].status if isinstance(s[0], tuple) and s[0][0] == "orig_act_cb_minus")
    pl_ = g.pstatus(f.owner, "next_play_cb_minus")        # action 402 (status: the next play of card `value` pays a
    if pl_ is not None and f.kind in _play_cut_kinds() and pl_[1] == 1 and pl_[2] == f.cid:   # CB of `amount` less)
        n += pl_[0] or 1
    return n


def _play_cut_kinds():
    """Plays action 402's status cuts: the game took it off SET orders only (0x1402dda80 / 0x140322cda); engine 10.6.179
    ordercut.c (donor 10.6.138, Aiden DZ-BT12/013 -> Soul Rinsing Spring of Dragons) every order."""
    return ("order", "set") if engine_at_least(179) else ("set",)


def cost_weight(g, f, t, u):
    """How many cards `u` counts as for a cost of type t: retire (7) / put into soul (4) with a "cost_as" CONT flag
    (actions 211 / 252: only for the cost of your vanguard's ability, the vanguard passing the pair; 68: any of your
    cards' costs), reveal from hand (5) with the card rule 260 (status 131)."""
    if not isinstance(u, int) or u not in g.inst:
        return 1
    if t == 5:
        return g.card_rule(g.inst[u].cid, 260) or 1
    w = 1
    if t in (4, 7) and g.pos_of(u) is not None:
        for fl in g.cont_flags(u):
            if isinstance(fl, tuple) and fl[0] == "cost_as" and fl[1] == t:
                if fl[3] and not (f.holder == g.vg(f.owner) and (not fl[4] or filter_ok(g, f.holder, fl[4], fl[5]))):
                    continue
                w = max(w, fl[2])
    return w


def _alch_free_sb(g, f, t):
    """Status 17 NextAlchemagicNotPaySB (action 33): an Alchemagic play pays no Soul-Blast. shortcut: not used up."""
    return t in (2, 22, 24) and bool(f.ctx.get("alch")) and g.pstatus(f.owner, "alch_no_sb") is not None


def cost_payable(g, f, e):
    t, n = cost_parts(e)
    if _alch_free_sb(g, f, t):
        return True
    me = g.p[f.owner]
    cands, n = cost_cands(g, f, e)
    if cands is None:
        return False
    if t == 36:
        return me.energy >= n
    if t in (40, 24):
        return len({g.grade(u) for u in cands}) >= n
    if t == 29:
        return bool(_t29_pairs(g, f, e, cands))
    if t == 27:
        return sum(stride_grade(g, u, f) for u in cands) >= n
    need = 1 if n == ONE_OR_MORE or t in (48, 32, 42) else n
    if t in (4, 5, 7):
        return sum(cost_weight(g, f, t, u) for u in cands) >= need
    return len(cands) >= need


def _t29_pairs(g, f, e, cands):
    pairs = _pairs(e)
    a = [u for u in cands if filter_ok(g, u, *pairs[0])] if pairs else []
    b = [u for u in cands if len(pairs) > 1 and filter_ok(g, u, *pairs[1])]
    return [(x, y) for x in a for y in b if x != y]


def cost_options(g, f, e):
    """Possible card choices for a cost entry, or None when it needs no choice."""
    t, n = cost_parts(e)
    cands, n = cost_cands(g, f, e)
    # Counter Blast (1) is asked like the others: the exe's request 17 / the CPU's CBCost column (softness item 2)
    if t in (36, 40) or cands is None or (t in (4, 6) and cands == [f.holder]) or _alch_free_sb(g, f, t):
        return None
    if t == 29:
        return [tuple(sorted(p)) for p in _t29_pairs(g, f, e, cands)]
    if t == 27:                                           # the minimal sets reaching the total (up to four cards)
        out = []
        for r in range(1, min(4, len(cands)) + 1):
            for c in itertools.combinations(sorted(cands), r):
                if sum(stride_grade(g, u, f) for u in c) >= n and not any(set(o) < set(c) for o in out):
                    out.append(c)
            if len(out) >= 30:
                break
        rec = sorted(u for u in (getattr(g, "forced_pay", None) or ()) if u in cands)   # oracle: the game takes ANY set
        if rec and tuple(rec) not in out and sum(stride_grade(g, u, f) for u in rec) >= n:   # whose total reaches N (the
            out.append(tuple(rec))                        # CPU discarded 2+0+0+0+1 for a Stride, 165019 #56)
        return out or None
    if t == 24:                                           # N cards with different grades
        out = [c for c in itertools.combinations(sorted(cands), n) if len({g.grade(u) for u in c}) == n]
        return out[:60] or None
    if t in (48, 32, 42):                                 # one or more, up to N
        return [c for r in range(1, min(len(cands), n) + 1) for c in itertools.combinations(sorted(cands), r)][:60]
    if n == ONE_OR_MORE:                                  # up to five: all five rear-guards (BT15/005 locks them all)
        return [c for r in range(1, min(len(cands), 5) + 1) for c in itertools.combinations(sorted(cands), r)]
    if t in (4, 5, 7) and any(cost_weight(g, f, t, u) > 1 for u in cands):   # a card that counts as several: the
        out = []                                          # minimal sets that reach N
        for r in range(1, min(n, len(cands)) + 1):
            for c in itertools.combinations(sorted(cands), r):
                if sum(cost_weight(g, f, t, u) for u in c) >= n and not any(set(o) < set(c) for o in out):
                    out.append(c)
        return out[:60] or None
    if len(cands) <= n:
        return None
    return [c for c in itertools.combinations(sorted(cands), n)]


def _dogetts_out(g):
    """gc1.c gfix round 2 (G test): a G-BT05/044 Dogetts (id 22044) is on either player's RC."""
    return g_test() and any(u is not None and u in g.inst and g.inst[u].cid == 22044
                            for p_ in g.p for c_, u in p_.circles.items() if c_ != "VC")


def pay_entry(g, f, e, chosen):
    t, n = cost_parts(e)
    me = g.p[f.owner]
    cands, n = cost_cands(g, f, e)
    forced = getattr(g, "forced_pay", None)              # oracle_replay: the cards the game's player chose for a cost vgsim
    if chosen is None and forced and cands:              # pays without asking (Counter Blast, Soul Blast)
        cands = [u for u in forced if u in cands] + [u for u in cands if u not in forced]   # (the answer's order)
    chosen = list(chosen) if chosen is not None else list((cands or [])[:n])
    if forced and chosen:                                # oracle: a prompt's option is sorted; pay in the answer's order
        order = {u: k for k, u in enumerate(forced)}
        chosen.sort(key=lambda u: order.get(u, len(order)))
    if forced:                                           # oracle: the recorded cards this payment used (answered)
        g.forced_used = getattr(g, "forced_used", set()) | {u for u in chosen if isinstance(u, int) and u in forced}
    on_circle = {u for u in chosen if isinstance(u, int) and u in g.inst and g.pos_of(u) is not None}
    paid = []
    if t == 1:
        paid = [u for u in chosen if u in cands][:n]     # the cards the player chose (cost_options), else the first N
        for u in paid:
            g.inst[u].face_down = True
        nxt = next((x for x in me.effects if x[0] == "next_cb_minus"), None)
        if nxt is not None and cost_parts(e)[1] > n:      # status 77 is used up by the CB it reduced
            me.effects.remove(nxt)
        h = f.holder
        if h is not None and h in g.inst and cost_parts(e)[1] > n:
            g.inst[h].status = [s for s in g.inst[h].status if s[0] != "next_cb_minus" and not (
                f.kind == "act" and isinstance(s[0], tuple) and s[0][0] == "orig_act_cb_minus")]
        nxp = next((x for x in me.effects if x[0] == "next_play_cb_minus"), None)
        if nxp is not None and cost_parts(e)[1] > n and f.kind in _play_cut_kinds() and nxp[1][2] == f.cid:
            me.effects.remove(nxp)                        # action 402 is used up by the play it reduced
    elif t in (2, 22, 24):
        if _alch_free_sb(g, f, t):
            chosen = []
        for u in chosen:
            g.move(u, "drop")
        paid = chosen
        g.soul_blast_events(f, paid)
    elif t == 3:
        for u in chosen:
            g.move(u, "drop")
        paid = chosen
        if f.holder is not None and f.holder in g.inst:   # action 561's reduction is used up by the cost it reduced
            g.inst[f.holder].status = [s_ for s_ in g.inst[f.holder].status
                                       if not (isinstance(s_[0], tuple) and s_[0][0] == "discard_minus")]
    elif t == 28:
        for u in chosen:
            g.inst[u].face_down = False
        paid = chosen
    elif t == 31:
        for u in chosen:
            g.move(u, "ride_deck")
            if u in g.inst:
                g.inst[u].face_down = False
        paid = chosen
    elif t == 27:                                         # discard: the chosen set (the first minimal one by default)
        if not chosen or sum(stride_grade(g, u, f) for u in chosen) < n:
            chosen = list((cost_options(g, f, e) or [()])[0])
        cf = f.kind == "stride" and g_test() and g.cont_player(f.owner).get("cf_stride")   # gc1.c 951: pay kind 0x1A
        for u in chosen:                                  # pays with the face-up bind (FightActBind kind 9) instead
            g.move(u, "bind" if cf else "drop")
            if f.kind == "stride" and u in g.inst and not cf:
                g.fire(187, u)                            # this card is discarded for the cost of Stride
        paid = chosen
    elif t == 4:
        rg_ = any(g.pos_of(u) in RCS for u in chosen)
        for u in chosen:
            g.move(u, "soul")
        g.soul_batch(chosen, rg_)
        paid = chosen
    elif t == 6:
        for u in chosen:
            g.inst[u].rested = True
            g.rest_events(u)
        paid = chosen
    elif t == 35:
        for u in chosen:
            g.move(u, "bind")
            if u in g.inst:
                g.inst[u].face_down = True
        paid = chosen
    elif t in (7, 19, 29, 48):
        for u in chosen:
            f.ctx.setdefault("paid_power", {})[u] = g.power(u, battle_bonus=False)
            f.ctx.setdefault("paid_cid", {})[u] = g.inst[u].cid
            if g.inst[u].zone == "gauge":                 # status 114: a gauge paid for a retire cost goes to the drop
                g.move(u, "drop")
            else:
                g.retire(u)
        paid = chosen
    elif t == 9:
        for u in chosen:
            g.move(u, "bind")
        f.ctx["bound"] = list(f.ctx.get("bound", [])) + chosen
        g.__dict__.setdefault("bound_by", {}).setdefault((f.owner, f.cid, g.turn), []).extend(chosen)   # (zone hi 0x5D)
        paid = chosen
    elif t == 33:                                         # FightActRemoval: out of the game
        if f.holder is not None and f.holder in g.inst:   # action 670's reduction is used up by the cost it reduced
            g.inst[f.holder].status = [s_ for s_ in g.inst[f.holder].status
                                       if not (isinstance(s_[0], tuple) and s_[0][0] == "remove_minus")]
        for u in chosen:
            if isinstance(u, int) and u in g.inst:
                g.move(u, "removed")
                paid.append(u)
                f.results.append((0x19, u))               # result type 0x19 (zone high 0x8B reads it)
    elif t == 36:
        me.energy -= n
        g.hist(f.owner, 74)                               # EnergyBlast
        if f.kind == "act":                               # StartUpAbilityEnergyBlast (history 88; per-X action 387 counts
            for _ in range(n):                            # them). shortcut: one record per energy, the writer is unread
                g.hist(f.owner, 88, f.holder)
        g.p[f.owner].same_time.append((36, n, f.holder is not None and g.pos_of(f.holder) == "VC"))   # history 36
        g.result(0x31)                                    # FightActEnergyBlast
    elif t == 5:
        f.ctx["revealed_cost"] = list(chosen)             # revealed, stays where it is
        reveal_results(g, [u for u in chosen if isinstance(u, int) and u in g.inst])
    elif t in (10, 20, 11):
        top = t != 11 or (n == 4 and _dogetts_out(g))     # gc1.c vt61 Dogetts: the pay pair 0xc -> 0xb (top flag 0x800);
        # on top in the order they were chosen; to the BOTTOM the first chosen ends lowest (163818 #80: the Legion cost's
        # four cards in the answer's order, the deck shuffled right after; only that order replays on, to #125)
        for u in (chosen if top else list(reversed(chosen))):
            g.move(u, "deck_top" if top else "deck_bottom")
        paid = chosen
    elif t in (12, 17, 32, 37, 38, 42):                   # pay kinds 0xd / 3 (0x140321950): a unit on a circle is retired,
        for u in chosen:                                  # any other card goes to the drop zone
            if t != 12 and g.pos_of(u) is not None:
                g.retire(u)
            else:
                g.move(u, "drop")
        paid = chosen
    elif t == 21:                                         # pay kind 0x11: FightActReturnDeck with reveal (as 20)
        reveal_results(g, [u for u in chosen if isinstance(u, int) and u in g.inst])
        for u in chosen:
            g.move(u, "deck_bottom")
        paid = chosen
    elif t == 25:                                         # pay kind 0x12 (pay table 0x14080b650 -> 0x140320c40):
        for u in chosen:                                  # FightActScout
            g.scout(f.owner, u)
        paid = chosen
    elif t == 26:                                         # pay kind 0x13: FightActReturnHand
        for u in chosen:
            g.move(u, "hand")
        paid = chosen
    elif t == 43:                                         # pay kind 4: FightActPutSoul (as 4)
        rg_ = any(g.pos_of(u) in RCS for u in chosen)
        for u in chosen:
            g.move(u, "soul")
        g.soul_batch(chosen, rg_)
        paid = chosen
    elif t in (44, 47):                                   # pay kinds 0x59 / 0x5b: FightActPutGauge, kind 4 regress / 1 plant
        for u in chosen:
            g.put_gauge(u, 4 if t == 44 else 1)
        paid = chosen
    elif t == 15:
        for u in chosen:
            g.move(u, "damage")
        paid = chosen
    elif t == 34:
        for u in chosen:
            g.lock(u, by=f.owner)
        paid = chosen
    elif t == 39:
        rg_ = any(g.pos_of(u) in RCS for u in chosen)
        for u in chosen:
            g.move(u, "soul")
        g.soul_batch(chosen, rg_)
        paid = chosen
    elif t == 40:
        pass                                              # revealed, stays in hand
    f.paid += paid
    f.paid_by_entry[id(e)] = paid
    f.ctx.setdefault("paid_by_type", []).append((t, list(paid)))   # (zone high 0x61: the cards soul blasted)
    _cost_results(f, t, paid, on_circle)
    return paid


def _cost_results(f, t, paid, on_circle):
    """The result-list records a paid cost part writes: its pay act's own type (pay kind from 0x1402ddfb0, act from the
    table 0x14080b540), then 0x1a when the part paid any card (execute_cost_part 0x1403228b7)."""
    for u in paid:
        if t in (1, 14):
            f.results.append((RES_CB, u))
        elif t in (7, 19, 29, 48):
            f.results.append((RES_RETIRE, u))
        elif t in (3, 12, 17, 32):                        # 0x140321950: a unit leaving a circle is retired, others discarded
            f.results.append((RES_RETIRE if u in on_circle else RES_DISCARD, u))
        elif t in (10, 11, 20):
            f.results.append((RES_TO_DECK, u))
    if paid:
        f.results.append((RES_CHOSEN, None))


# ---------------------------------------------------------------- selects
def select_mode(sel):
    num = sel.get("number", 0) & 0xFFFFFFFF
    return num & 0xFFFF, num >> 16


def is_token_zone(sel, g):
    return (sel.get("zone", 0) >> 16) == 0x28 and sel.get("filter") == 1 and sel.get("filter_value") in g.db


_TOKEN_PRINTS = {}


def token_print(g, cid, src_cid):
    """The token printing a token call makes: filter 1 names it by card (same name), and the same name has one token per
    set (Shadow Army D-BT01/T01 = 1120, DZ-BT07/T02 = 8326): the one of the calling card's set, else the named one.
    INFERRED (2026-11-18): AI 4500 (Artisaria) lists 8326 and indexed nil on a 1120 from DZ-BT07/095 Shout in Shadow."""
    c, src = g.db.get(cid), g.db.get(src_cid)
    if c is None or src is None or "/" not in src.code:
        return cid
    key = (c.name, src.code.split("/")[0])
    names = {n for n in (c.name, getattr(c, "jp_name", None)) if n}   # DZ-BT07/T02 is stored as 夜影兵 (JP name only)
    if key not in _TOKEN_PRINTS:
        _TOKEN_PRINTS[key] = next((x.id for x in sorted(g.db.values(), key=lambda x: x.id)
                                   if "/T" in x.code and x.code.split("/")[0] == key[1]
                                   and ({x.name, getattr(x, "jp_name", None)} & names)), cid)
    return _TOKEN_PRINTS[key]


def option_count(st):
    n = 0
    for part in ("selects", "effects", "costs"):
        for e in st[part]:
            if e.get("cond_kind", 0) & 0xFFFF == 18:
                n = max(n, e.get("cond_count", 0) + 1)
    for c in st["conditions"]:
        if c.get("kind") == 18:
            n = max(n, c.get("count", 0) + 1)
    return max(n, 2)


def free_circles(g, owner, sel, f, taken=()):
    """RCs a select may call/place to (place codes: memory vgdd2-engine-selectors; 6 and 12 inferred)."""
    pl = g.p[owner]
    place = sel.get("place", 0)
    out = []
    if place == 30:                                       # mod engine (markers.c): your OPPONENT's RCs without this
        marks = g.p[1 - owner].markers                    # marker (the select's card id)
        return [c for c in RCS if sel.get("filter_value") not in marks.get(c, [])]
    if 20 <= place <= 29:                                 # mod engine (place_hook, v2): the RC the first card action 174 put in
        slot = [u for u in (f.ctx.get("slots", {}).get(place - 20, []) if f is not None else []) if u in g.inst]
        if slot:                                          # slot place-20 is on = the game's place 8 for that unit (its own
            u = slot[0]                                   # side's circle); slot empty -> place 1 (open RC)
            c = g.pos_of(u) if g.zone_of(u) == "circle" else None
            return [c] if c in RCS and g.inst[u].owner == owner and c not in taken else []
        place = 1
    if place == 37 and g_test():                          # gc1.c E19 (test build): an RC this unit is not on (place 0 minus
        hc = g.pos_of(f.holder) if f is not None and f.holder in g.inst and g.zone_of(f.holder) == "circle" else None
        hc = hc if hc in RCS and g.inst[f.holder].owner == owner else None   # the holder's circle, its own side only)
        sel = {**sel, "place": 0}
        return [c for c in free_circles(g, owner, sel, f, taken) if c != hc]
    if place == 39 and g_test():                          # gc1.c P7 (GC1_P7 test build): the game's place 1 (an OPEN RC)
        cc = (f.ctx.get("circles_chosen") or [])[-1:] if f is not None else []   # limited to the circle chosen earlier in
        return [c[2] for c in cc if c[1] == owner and c[2] in free_circles(g, owner, {**sel, "place": 1}, f, taken)]   # this ability
    if place == 38 and g_test():                          # gc1.c (test build): any front row RC, open or not (place 0 +
        return [c for c in free_circles(g, owner, {**sel, "place": 0}, f, taken) if c in FRONT]   # positions 3 / 4)
    for c in RCS:
        u = pl.circles[c]
        if c in taken or (u is not None and g.inst[u].locked):
            continue
        if place == 1 and u is not None:
            continue
        if place == 2 and (u is not None or c not in FRONT):
            continue
        if place == 6 and c != "BC":                     # back row center (inferred: D-BT05/088)
            continue
        if place == 5 and any((t in FRONT) == (c in FRONT) for t in taken):   # each to an RC in a different row (inferred:
            continue                                     # D-LBT01/LSP01 #1, G-BT06/008 #1 Nightrose)
        if place in (7, 9) and c not in BACK:
            continue
        if place == 9 and u is not None:
            continue
        if place == 12 and pl.markers.get(c):            # without a marker (inferred: D-BT09/012)
            continue
        if place == 3 and f.holder is not None and COLUMN.get(c) != COLUMN.get(g.pos_of(f.holder)):
            continue
        if place == 8 and (f.holder is None or c != g.pos_of(f.holder)):   # the RC this unit is on (DZ-BT09/033)
            continue
        out.append(c)
    return out


# ---------------------------------------------------------------- running a frame
def ask(g, f, kind, options, player=None, **extra):
    f.asked = kind
    g.pending = (f.owner if player is None else player, kind, {"frame": f, "options": options, **extra})
    return False


def take_answer(f):
    a = f.answer
    f.answer = None
    f.asked = None
    return a


def note_began(g, f):
    """An ability step began to resolve (its cost paid, its conditions held): the exe's FightActAbilityActivate entering
    state 7, which fightlog.c writes as a .vgx "A" line with the card the ability is on. oracle_replay compares them."""
    if f.kind == "stride":                                # the Stride skill is no FightActAbilityActivate: no A line
        return                                            # (164553 / 165938 / 085416 / 111835: never logged)
    st = f.ab.st[f.k] if getattr(f.ab, "st", None) and f.k < len(f.ab.st) else None
    if st and st.get("effects") and all(e.get("action") == 207 for e in st["effects"]):
        return                                            # the G guardian's textless return row: never an A line (_standby_silent)
    h = f.holder if f.holder in g.inst and f.cid != 511 else None   # 511 Energy Generator: vgsim holds it on the vanguard,
    #                                                                the game's A line names card 511 (141740 #8)
    g.__dict__.setdefault("began", []).append((g.inst[h].owner if h is not None else f.owner,
                                               g.inst[h].cid if h is not None else f.cid))


def run(g, f):
    """Advance the frame; False = waiting for a decision (game.pending set), True = finished."""
    if getattr(f.ab, "hard", None) is not None:       # hardcoded.py: a hand-written ability
        if not f.ctx.get("_began"):                       # shortcut: counted as begun at its first run (no cost /
            f.ctx["_began"] = True                        # condition stages to wait for); upgrade per card if the A
            note_began(g, f)                              # lines disagree
        return f.ab.hard(g, f)
    steps = f.ab.st
    while True:
        if f.done:
            return True
        if f.k >= len(steps):
            f.done = True
            return True
        st = steps[f.k]
        if f.part == "cond":
            if not (f.k == 0 and look_back(st)) and not conditions_ok(g, f, st["conditions"]):
                if f.k == 0:
                    f.done = True
                    f.ctx["cancelled"] = True
                    return True
                f.ctx.setdefault("skipped", []).append(f.k)
                _next(f)
                continue
            f.part, f.i = "cost", 0
            f.cost_ok = None
        if f.part == "cost":
            if any(cost_parts(e)[0] == 18 for e in st["costs"]) and f.ctx.get("cost_option_step") != f.k:
                # cost type 18 (pay kind 0x1a, no act of its own): "pay one of these"; the entries after it carry entry
                # condition 18 = option index (DZ-BT01/003 "{CB:1} or {EB:3}"). Only payable options are offered.
                opts = sorted({e.get("cond_count", 0) for e in st["costs"] if e.get("cond_kind", 0) & 0xFFFF == 18})
                saved = f.option
                ok = []
                for k in opts:
                    f.option = k
                    if all(cost_payable(g, f, e) for e in st["costs"]
                           if e.get("cond_kind", 0) & 0xFFFF == 18 and entry_cond_ok(g, f, e)):
                        ok.append(k)
                f.option = saved
                if len(ok) > 1:
                    if f.asked != "ab_option":
                        return ask(g, f, "ab_option", [("option", k) for k in ok])
                    f.option = take_answer(f)[1]
                else:
                    f.option = ok[0] if ok else (opts[0] if opts else None)
                f.ctx["cost_option_step"] = f.k
                # owner key (2026-12-01, user bug Chronojet Dragon Z on 1.8.38-T): an entry is (card +0, ability +4, step +8);
                # one whose key names another row (gc1.c P2 before the g-gaps-9 fix kept the offering card's hidden row's)
                # belongs to no row of this ability, so the chosen option is never paid. shortcut: read as "the cost is not
                # paid" (whole ability ends, no Stride); the exact exe path for a foreign key is not traced
                key0 = (st["costs"][0].get("ability", 0), st["costs"][0].get("step", 0))
                if any((e.get("ability", 0), e.get("step", 0)) != key0 for e in st["costs"]
                       if e.get("cond_kind", 0) & 0xFFFF == 18 and entry_cond_ok(g, f, e)):
                    g.log(f"    {g.card_name(f)}#{f.ab.index}: option {f.option}'s cost entry names another row: not paid", frame=f)
                    f.ctx.setdefault("unpayable", []).append(f.k)
                    if f.k == 0 and f.kind not in ("act", "order"):
                        f.done = True
                        f.ctx["cancelled"] = True
                        return True
                    _next(f)
                    continue
            costs = [e for e in st["costs"] if entry_cond_ok(g, f, e) and cost_parts(e)[0] != 18]
            ocb = orig_act_cost_cb(g, f) if f.k == 0 and st["costs"] else None
            if ocb is not None:                           # status 91: part 0 becomes CB `amount`, the other parts are emptied
                costs = [{"card": f.cid, "ability": f.ab.index, "step": 0, "index": 0, "cost": (ocb << 16) | 1}]
            if costs and hyakko_free(g, f):               # gc1.c 953: [0], used up by this payment
                costs = []
                g.hyakko[f.owner] = None
                g.log(f"    {g.card_name(f)}#{f.ab.index}: cost is [0] (Hyakko)", frame=f)
            if costs and not (f.k == 0 and f.prepaid):
                if f.cost_ok is None:
                    # exe: an AUTO's step-0 cost is paid by FightActAbilityResolveAbility state 3 (0x1403261b0) before
                    # FightActAbilityActivate starts; not paid (declined or unpayable) -> state 6, the whole ability
                    # ends. A later step's cost is paid in FightActAbilityActivate state 4 (0x14031bd30); not paid ->
                    # state 2 -> 3, only that step is skipped.
                    whole = f.k == 0 and f.kind not in ("act", "order")
                    if not all(cost_payable(g, f, e) for e in costs):
                        f.ctx.setdefault("unpayable", []).append(f.k)
                        if whole:
                            f.done = True
                            f.ctx["cancelled"] = True
                            return True
                        _next(f)
                        continue
                    if f.kind == "auto" or f.k > 0:
                        if f.asked != "ab_use":
                            return ask(g, f, "ab_use", [("yes",), ("no",)], why="cost")
                        if take_answer(f) != ("yes",):
                            f.ctx["declined"] = True
                            g.log(f"    {g.card_name(f)}#{f.ab.index}: cost not paid", frame=f)
                            if whole:
                                f.done = True
                                src = getattr(f, "standby_src", None)   # oracle (the game's list UI): a declined AUTO
                                if src and getattr(g, "ask_single", False) and not getattr(g, "no_relist", False) \
                                        and f.ctx.get("_relisted", 0) < 5:   # goes back into the waiting list at its
                                    k_, s_ = src                 # place; only "none" (request 16 = 0x1e) drops it (exe
                                    s_ = dict(s_, ctx=dict(s_["ctx"], _relisted=f.ctx.get("_relisted", 0) + 1))
                                    g.standby.insert(min(k_, len(g.standby)), s_)   # 20261201-102152 #72-#76: Tara #0
                                    #   declined at #73, listed again at #74 (Abd Salam #1 = index 1), "none" at #76)
                                return True
                            _next(f)
                            continue
                    f.cost_ok = True
                    f.cost_choice = {}
                while f.i < len(costs):
                    e = costs[f.i]
                    opts = cost_options(g, f, e)
                    if opts:
                        if f.asked != "ab_cost":          # oracle: the player may cancel at a cost request (0x1e;
                            back = [("no",)] if getattr(g, "ask_single", False) else []   # 085259 #114-#115, an ACT)
                            return ask(g, f, "ab_cost", [("cost", o) for o in opts] + back, entry=e)
                        a_ = take_answer(f)
                        if a_ == ("no",):                 # nothing is paid yet: the ability ends
                            f.done = True
                            f.ctx["cancelled"] = True
                            g.log(f"    {g.card_name(f)}#{f.ab.index}: cost cancelled", frame=f)
                            return True
                        f.cost_choice[f.i] = a_[1]
                    f.i += 1
                for k, e in enumerate(costs):
                    g._hist_ctx = (1 | 4, hist_source(g, f))       # record flags: by an ability, for a cost
                    g._res_frame = f                               # result list: costs write their act types too
                    try:
                        pay_entry(g, f, e, f.cost_choice.get(k))
                    finally:
                        g._hist_ctx = g._res_frame = None
                    f.ctx.setdefault("costs_paid", []).append((cost_parts(e)[0], len(f.paid_by_entry.get(id(e), []))
                                                               if cost_parts(e)[0] not in (1, 36) else cost_parts(e)[1]))
                g.log(f"    {g.card_name(f)}#{f.ab.index} pays {', '.join(_cost_text(e) for e in costs)}", frame=f)
            elif not costs and f.k == 0 and f.kind == "auto" and f.ab.flags & 0x10000 and not _has_upto(st) \
                    and not getattr(f, "from_list", False):
                # exe: flag 0x10000 asks no yes / no of its own. FightTableAbility vf17 0x1400afed0 reads it (byte obj+0x82
                # = row +0x3a, row at obj+0x48) and only makes the AUTO not "mandatory" = it may be left at request 16
                # (the waiting-AUTO list, answer 0x1e). 20261204-165938 #63-#65: Sleepy Tapir #0 (G-BT02/083, flags
                # 0x10000, no cost) = request 16 pick, request 15 select, then the opponent's guard. So the yes / no here
                # only stands in for request 16 when vgsim started the AUTO without its list (a lone one).
                # shortcut: vgsim's list has no "none" move, so an optional AUTO picked from a list of several cannot be
                # declined (the exe's 0x1e drops every waiting AUTO of that player); add "none" to auto_order to upgrade
                if f.asked != "ab_use":
                    return ask(g, f, "ab_use", [("yes",), ("no",)], why="optional")
                if take_answer(f) != ("yes",):
                    f.done = True
                    return True
            f.part, f.i = "sel", 0
            f.picks = []
        if f.part == "sel":
            sels = st["selects"]
            if f.ctx.get("sel_frozen", (None,))[0] != f.k:   # the chosen lists as this step's selects start
                s0 = f.sel[0] if f.sel else []
                f.ctx["sel_frozen"] = (f.k, [list(s0) if isinstance(s0, (list, tuple)) else [s0]])
            while f.i < len(sels):
                s = sels[f.i]
                _purge_moved_chosen(g, f)                 # ability_select_state 0x14031a780 before EVERY select (0x14031a8ac)
                if not entry_cond_ok(g, f, s):            # a skipped select chooses nothing: its slot is empty (else
                    f.sel[min(f.i, 2)] = []               # an older pick stays: Fire Regalis #3 step 4 "called" the
                    f.i += 1                              # revealed card with no circle)
                    continue
                r = _do_select(g, f, st, s)
                if r is False:
                    return False
                sv = f.ctx.setdefault("sel_ver", {})      # the chosen record keeps the card's version (+0xC vs live +0x60)
                for u in _units(f.sel[min(f.i, 2)]):
                    if u in g.inst:
                        sv[u] = g.inst[u].version
                if _units(f.sel[min(f.i, 2)]):            # select_chosen_events: chosen cards -> result 0x1a
                    f.results.append((RES_CHOSEN, None))
                    for u in _units(f.sel[min(f.i, 2)]):  # history 75 Select per chosen card, by this ability
                        if u in g.inst:
                            g.hist(f.owner, 75, u, 1, hist_source(g, f))
                            g.fire(31, u, fsub=f.holder)  # chosen by your vanguard's ability (AbilityActivate,
                            g.fire(152, u, fsub=f.holder)  # fire_event_source)
                            if f.holder in g.inst and g.zone_of(f.holder) == "order_zone" and g.tp == g.inst[u].owner:
                                g.fire(359, u, fsub=f.holder)   # FightActAbilityActivate 0x14031aa3d: chosen by the ability of
                                #                                 a card in your order zone during your turn (the gate
                                #                                 sub_1403195b0 is not read: from the rows that use it)
                            if g_test() and g.inst[u].owner != f.owner:   # gc1.c gfix round 2 event 1962 (Marjukka): the
                                g.fire(1962, u, player=g.inst[u].owner)        # game's 359 (every chosen card) re-fired when the
                                #                                               source is the other player's card
                            if g.pos_of(u) == "VC" and f.holder in g.inst and g.zone_of(f.holder) == "order_zone" \
                                    and g.inst[u].owner == f.owner:   # dzbt10_e1.c: your vanguard chosen by the ability
                                g.fire(481, u, player=f.owner, fsub=f.holder)   # of your card in your order zone
                            if f.ab.kind == 3 and g.inst.get(f.holder) is not None and g.inst[f.holder].cid == f.cid:
                                g.fire(399, u, fsub=f.holder)   # ... by an original ACT (select_chosen_events)
                    hi_ = s.get("zone", 0) >> 16          # ... and 0xB when the select searched the deck (request
                    if hi_ == 5 or "deck" in EXE_HI_ZONES.get(hi_, ()):   # flag +0x14 & 8, 0x14031b4ca): also a zone
                        f.results.append((RES_DECK_SEARCH, None))   # that INCLUDES the deck (0x38 deck + drop: D-SS09/009
                        #   Katarigitsune, D-SS10/008 Abyssal Owl; the game shuffled after them, replays 20261201-172947
                        #   #20-#24 / 152204 #16-#21; vgsim skipped the shuffle until 2026-12-03)
                f.i += 1
                f.picks = []
            f.ctx.pop("sel_frozen", None)
            note_began(g, f)
            f.part, f.i = "eff", 0
        if f.part == "eff":
            effs = st["effects"]
            while f.i < len(effs):
                e = effs[f.i]
                if entry_cond_ok(g, f, e):
                    g._hist_ctx = (1 | 2, hist_source(g, f))       # record flags: by an ability, by its effect
                    g._res_frame = f
                    try:
                        r = effect(g, f, e)
                    finally:
                        g._hist_ctx = g._res_frame = None
                    if r is False:
                        return False
                f.i += 1
            sides = f.ctx.pop("pending_damage", [])
            for side in sides:
                g.queue_effect_damage(side)
            if sides and g.effect_checks and not (g.trig is not None and not getattr(g.trig, "effect", False)):
                return False                              # the damage checks run first (Game._effect_check_step)
            f.step_done[f.k] = True
            goto = f.ctx.pop("goto", None)
            if goto is not None:                          # action 530: continue at an earlier step
                f.k = goto
                f.part, f.i = "cond", 0
                f.cost_ok = None
                continue
            _next(f)


def _has_upto(st):
    return any(s.get("chooser", 0) & UPTO for s in st["selects"])


def _cost_text(e):
    t, n = cost_parts(e)
    return f"{COSTS.get(t, (str(t),))[0]} {'1+' if n == ONE_OR_MORE else n}"


def _next(f):
    f.k += 1
    f.part, f.i = "cond", 0
    f.cost_ok = None


def column_order(g, f):
    """The three columns, the one whose zone-low 0x22 / 0x3f queries in this step and the next cover the most cards
    first (the default answer)."""
    saved = f.column
    steps = f.ab.st[f.k:f.k + 2]
    score = {}
    try:
        for col in ("L", "C", "R"):
            f.column = col
            n = 0
            for st in steps:
                for part, key in (("selects", "zone"), ("effects", "target")):
                    for x in st[part]:
                        z = x.get(key, 0)
                        if z >> 16 and (z & 0xFFFF) in (0x22, 0x3F):
                            owner = 1 - f.owner if part == "selects" and x.get("chooser", 0) & 0xFF == CHOOSE_OPP \
                                else f.owner
                            n += len(zone_cards(g, owner, z, f, f.holder, x))
            score[col] = n
    finally:
        f.column = saved
    return sorted(("L", "C", "R"), key=lambda c: -score[c])


def options_to_pick(g, f, count):
    """How many options a choice picks: the select number's high half, or dynamic 160 (dzbt11_e3.c b3_option_count):
    the cards select 0 of this step chose, still where they were, are 4 with all different names -> 2, 5+ -> 4, else
    1."""
    if count == 160:
        us = [u for u in _units(f.sel[0]) if u in g.inst and g.zone_of(u) == "circle"]
        names = [g.card(u).name for u in us]
        if len(us) < 4 or len(set(names)) < len(names):
            return 1
        return 2 if len(us) == 4 or engine_at_least(189) else 4   # 10.6.189 (their 145): at most 2, 1126 skips the choice
    return count if 1 < count < 16 else 1


def five_different(g, f):
    """The cards select 0 of this step chose, still on circles, are five or more with all different names."""
    us = [u for u in _units(f.sel[0]) if u in g.inst and g.zone_of(u) == "circle"] if f is not None and f.sel else []
    names = [g.card(u).name for u in us]
    return len(us) >= 5 and len(set(names)) == len(names)


def per_zone_count(g, f, e):
    """gc1.c action 918 (AUTO and CONT): the cards the effect's own condition selector (cond_* fields) finds."""
    sel = {k: e.get("cond_" + k, 0) for k in ("zone", "filters", "filter", "filter_value", "filter2", "filter2_value",
                                              "grade", "grade_compare")}
    if not sel["zone"]:                                   # g-engine P1 (2026-11-25): no cond zone -> the number in cond_count
        return dyn_count(g, f, e["cond_count"]) if e.get("cond_count") and g_test() else 0   # (gc1_918_count -> resolve_hook)
    return _sel_count(g, f, sel)


def _sel_count(g, f, sel):
    """the cards a selector (zone, filter pairs, grade) finds for the frame's owner: the game's build_card_query + collect"""
    return len([u for u in zone_cards(g, f.owner, sel["zone"], f, f.holder, sel)
                if filters_ok(g, u, _pairs(sel)) and _grade_ok(g, u, sel)])


def _gf_mod():
    from . import game_features
    return game_features


def _gf_piece(mark):
    return _gf_mod().engine_piece(mark)


def dyn_count(g, f, count):
    """Dynamic select counts: the exe passes the count word (+0x6e) through the number resolver 0x1403175e0
    (select decoder 0x140311530); 119 = this unit's critical (FC02 promo PR/0086EN Julia, 2026-11-08)."""
    if count == 971 and _gf_piece(_gf_mod().NUM971_MARK):   # gc1.c number 971 (card-fixer 2026-12-01, bug 10): your opponent's
        return sum(1 for p_ in RCS if g.p[1 - f.owner].circles.get(p_) is not None   # rear-guards (a locked card is none)
                   and not g.inst[g.p[1 - f.owner].circles[p_]].locked)
    if count == 119 and f.holder is not None and f.holder in g.inst:
        return max(0, g.crit(f.holder))
    if count == 227:                                      # dzbt12_e4.c: costs[0] of this ability's payment, cost-weighted
        costs = f.ab.st[0]["costs"] if f.ab and f.ab.st else []   # (Fuamnach = two)
        return sum(cost_weight(g, f, cost_parts(costs[0])[0], u) for u in f.paid_by_entry.get(id(costs[0]), [])) if costs else 0
    if count == 951 and g_test():                         # gc1.c G-FC03 (test build): face up cards in your G zone with the
        h = f.holder if f.holder in g.inst else None      # same name as this ability's card (count_named zone 0x10, id = source)
        return sum(1 for u in zone_cards(g, f.owner, 0x470002, f, f.holder) if h is not None and g.names(u) & g.names(h))
    if count == 954 and g_test():                         # gc1.c (G-BT08 / G-BT09): every face-up card in your G zone
        return len(zone_cards(g, f.owner, 0x470002, f, f.holder))
    if count in (963, 964) and g_test():                  # gc1.c GC1_GZ_COUNTS (2026-11-26): two for each face-up G zone card /
        n_ = len(zone_cards(g, f.owner, 0x470002, f, f.holder))   # that number + 1 (the Super's 905 x2 / +1)
        return 2 * n_ if count == 963 else n_ + 1
    if count == 953 and g_test():                         # gc1.c G-BT07/009: the cards in your bind zone (query zone 0xA)
        return len(g.p[f.owner].bind)
    if count == 952 and g_test():                         # gc1.c G-FC03: YOUR cards this resolution retired (store kind 8)
        return sum(1 for t_, u in f.results if t_ == RES_RETIRE and u in g.inst and g.inst[u].owner == f.owner)
    if count == 955 and g_test():                         # gc1.c gfix B7 (G-FC02/003): the OPPONENT's cards this resolution retired
        return sum(1 for t_, u in f.results if t_ == RES_RETIRE and u in g.inst and g.inst[u].owner != f.owner)
    if count == 957 and g_test():                         # gc1.c gfix round 2 (G-BT09/002 Thavas): your rear-guard attacks this turn
        t_, n_ = g.__dict__.get("rga_turn", {}).get(f.owner, (None, 0))
        return n_ if t_ == g.turn else 0
    if (1900 < count < 1964 or 1800 < count < 1864) and g_test():   # gc1.c g-gaps piece R (2026-11-29): this ability's results of
        t_r = count % 100                                 # type count % 100 (decimal) as a number: 19xx your records, 18xx the
        return sum(1 for t_, u in f.results if t_ == t_r  # opponent's (a record is keyed on the moved card's owner)
                   and ((u is None or u not in g.inst or g.inst[u].owner == f.owner) == (count > 1900)))
    if count == 972 and _gf_piece(_gf_mod().RITUAL_X_MARK):                         # gc1.c number 972 (g-text-only 2026-12-07, G-BT14/008 Luard Ritual X):
        return max(0, 4 - sum(1 for u in g.p[f.owner].drop if u in g.inst and g.grade(u) == 1))   # CB 4 - your drop's grade 1 cards
    if 965 <= count <= 970 and g_test():                  # gc1.c g-gaps piece P6 (2026-11-29): a player's OPEN rear-guard circles (no
        k_ = count - 965                                  # unit and no locked card on it): 965 yours / 966 the opponent's, 967 / 968
        side_ = g.p[1 - f.owner if k_ & 1 else f.owner]   # back row, 969 / 970 front row
        rows_ = ("FL", "FR") if k_ >= 4 else ("BL", "BC", "BR") if k_ >= 2 else ("FL", "FR", "BL", "BC", "BR")
        return sum(1 for p_ in rows_ if side_.circles.get(p_) is None)
    if count == 956 and g_test():                         # gc1.c gfix round 2 (G-BT08/009 Goauche): the cards this ability put
        return sum(1 for t_, _u in f.results if t_ == 4)  # into the drop (store type 4)
    if 958 <= count <= 962 and g_test():                 # gc1.c g-engine P1 (2026-11-25): the cards condition 0 of step
        st_ = f.ab.st if f.ab is not None else []        # count - 958 of the RESOLVING row finds (gc1_step_cond_count)
        k_ = count - 958
        c_ = st_[k_]["conditions"][0] if k_ < len(st_) and st_[k_]["conditions"] else None
        if not c_ or not c_.get("zone"):
            return 0
        return _sel_count(g, f, {k: c_.get(k, 0) for k in ("zone", "filters", "filter", "filter_value", "filter2",
                                                            "filter2_value", "grade", "grade_compare")})
    if count == 950 and g_test():                         # gc1.c E20 (test build): face up magia (filter 8 / 28) in your G zone / 2
        return sum(filter_ok(g, u, 8, 28) for u in zone_cards(g, f.owner, 0x470002, f, f.holder)) // 2   # (G-BT06/016 Mephisto)
    return count


def top_n(g, f, e, default=1):
    """How many deck-top cards a 0x19 target takes. VGDD2.exe: table_effect_targets 0x1400b1163 -> build_card_query ->
    zone_high_resolve case 0x19 (0x1400b8de9) = query_add_zone(q, 6, resolve_number(ctx, [target + 0x20])): target_number
    goes through the number resolver, so dynamic numbers (gc1.c 950-957 ...) work there (g-engine P1, 2026-11-25).
    0 = the row's default (1); a dynamic number that comes to 0 takes nothing (exe meaning of a 0 count: INFERRED)."""
    tn = e.get("target_number", 0)
    return dyn_count(g, f, tn) if tn else default


def _do_select(g, f, st, s):
    mode, count = select_mode(s)
    raw_count = count
    count = dyn_count(g, f, count)
    slot = min(f.i, 2)
    if mode in (8, 30, 36):                               # select decoder 0x140311530 (case = mode - 1): the count is
        per = s.get("per", 0) or 1                        # multiplied by cards in your soul (8, query zone 9) / damage
        if mode == 36:                                    # zone (30, zone 8) / the grade of select 0's last card (36)
            prev = [u for u in _units(f.sel[0]) if u in g.inst]   # divided by `per`; the select itself is a plain one
            base = g.grade(prev[-1]) if prev else 0
        else:
            base = len(g.p[f.owner].soul if mode == 8 else g.p[f.owner].damage)
        count *= base // per
        mode = 1
        if count <= 0:
            f.sel[slot] = []
            return True
    if mode == 44:                                        # select_kind_setup case 43 (request kind 0x22): choose one of
        cards = [u for u in select_cands(g, f, s) if u in g.inst]   # the ACT abilities of the query's card (action 391
        rows = [a_.index for a_ in g.card(cards[-1]).abilities if a_.kind == 3] if cards else []   # activates it)
        if not rows:
            f.sel[slot] = []
            return True
        if len(rows) > 1 and f.asked != "ab_option":
            return ask(g, f, "ab_option", [("option", k) for k in rows])
        pick = take_answer(f)[1] if len(rows) > 1 else rows[0]
        f.ctx["chosen_ability"] = (cards[-1], pick)
        f.sel[slot] = [cards[-1]]
        return True
    upto = bool(s.get("chooser", 0) & UPTO)
    decider = 1 - f.owner if (s.get("chooser", 0) & 0xFF) == CHOOSE_OPP else None
    if mode == 4:                                         # choice between options (labels)
        n = option_count(st)
        opts = [k for k in range(n) if _option_possible(g, f, st, k)]
        rows = getattr(g, "choice_rows", None)            # table_choice_options vf37 0x1400b0820: no fight_ability_select row
        if rows is not None and (f.cid, f.ab.index, f.k) not in rows and (f.ab.hdr.get("card_id"), f.ab.index, f.k) not in rows:
            opts = []                                     # for (card, ability, step) -> no option: neither kind-18 branch runs
            #                                               (2026-12-01 bug 7: G-EB03/022, G-BT13/018 CC1 / SC1 never came)
        want = options_to_pick(g, f, count)
        if want > 1:                                      # several different options (select number high half; dynamic
            while len(f.options) < min(want, len(opts)):  # 160: dzbt11_e3.c); condition 18 reads the first one
                left = [k for k in opts if k not in f.options]
                if f.asked != "ab_option":
                    return ask(g, f, "ab_option", [("option", k) for k in left])
                f.options.append(take_answer(f)[1])
            f.option = f.options[0] if f.options else None
            return True
        if not opts:
            f.option = None
            return True
        if len(opts) == 1:
            f.option = opts[0]
            return True
        if f.asked != "ab_option":
            return ask(g, f, "ab_option", [("option", k) for k in opts])
        f.option = take_answer(f)[1]
        return True
    if mode == 0x20:                                      # "you may" (no labels)
        if f.asked != "ab_use":
            return ask(g, f, "ab_use", [("yes",), ("no",)], why="may")
        if take_answer(f) != ("yes",):
            f.done = True
        else:                                             # yes = option 0: retail Hollow rows (DZ-SS03/002-008: mode 0x20,
            f.option = 0                                  # then action 379 with entry condition 18 == 0) need it, 2026-11-18
        return True
    if mode == 0x16 or (s.get("zone", 0) >> 16 == 0x28 and g.db.get(s.get("filter_value"))
                        and g.db[s.get("filter_value")].type == 28):
        circles = free_circles(g, f.owner, s, f)          # put a marker on a circle
        if not circles:
            f.sel[slot] = []
            return True
        if f.asked != "ab_circle":
            return ask(g, f, "ab_circle", [("circle", c) for c in circles], card=s.get("filter_value") or None)   # the
            #   marker card's id (as a token call does): the Lua AI's call-position hook reads the card it places
        f.sel[slot] = [("circle", take_answer(f)[1])]
        if s.get("place", 0) == 30:                       # markers.c: the select's marker card, on the opponent's side
            f.ctx["marker"] = (1 - f.owner, s.get("filter_value"))
        return True
    if is_token_zone(s, g) and any(e.get("action") in (10, 11) for e in st.get("effects", ())):
        # a token put INTO THE HAND (DZ-BT07 Persona Shield ticket 8328, 21 rows: action 10, place 0): the game picks the pool
        # card itself, no circle (replay 20261201-164137 #53: request 15 = the pool record, then the hand +1)
        opts = [("pick", ("token", s["filter_value"]))]
        if getattr(g, "ask_single", False) and f.asked != "ab_select":
            return ask(g, f, "ab_select", opts, select=s, step=st)
        if f.asked == "ab_select":
            take_answer(f)
        f.sel[slot] = [("token", s["filter_value"])] * (count or 1)
        return True
    if is_token_zone(s, g):                               # call token(s)
        need = count
        while len(f.picks) < need:
            taken = [p[1] for p in f.picks]
            circles = free_circles(g, f.owner, s, f, taken)
            if not circles:
                break
            opts = [("circle", c) for c in circles] + ([("stop",)] if upto else [])
            if f.asked != "ab_circle":
                return ask(g, f, "ab_circle", opts, card=s["filter_value"])
            a = take_answer(f)
            if a[0] == "stop":
                break
            f.picks.append((("token", s["filter_value"]), a[1]))
        f.sel[slot] = list(f.picks)
        return True
    cands = select_cands(g, f, s)
    # mode 0xC (the card to ride) is a plain choose like mode 1: select_kind_setup 0x140311a50 gives both kind 0xf, and
    # select_number 0x140311530 has no case for it, so it goes through the normal pick below ("up to" included)
    if mode == 5:                                        # all of them ("put the rest ...")
        if getattr(g, "ask_single", False) and cands:    # oracle_replay: the game asks them one by one = the ORDER (102152 #55)
            f.picks = [p for p in f.picks if p in cands]
            while len(f.picks) < len(cands):
                left = [u for u in cands if u not in f.picks]
                if f.asked != "ab_select":               # an EMPTY answer is accepted and chooses nothing (165938 #85 and
                    return ask(g, f, "ab_select", [("pick", u) for u in left] + [("stop",)], select=s, step=st)
                a_ = take_answer(f)                      # 163818 #106, Balaurl's front row: no hit-draw, no power after)
                if a_[0] == "stop":
                    break
                f.picks.append(a_[1])
            f.sel[slot], f.picks = list(f.picks), []
            return True
        f.sel[slot] = list(cands)
        return True
    if mode == 41:                                        # N cards at random
        f.sel[slot] = g.rng.sample(cands, min(count or 1, len(cands)))
        return True
    if mode == 0x15:                                      # choose N RCs (select_kind_setup case 20: request kind 0x1e +
        lo = s.get("zone", 0) & 0xFFFF                    # flag 0x281); zone low 0xe = the opponent's (hi 0x4a reads them)
        side = 1 - f.owner if lo in OPP_LOWS else f.owner
        while len(f.picks) < (count or 1):
            taken = [p for p in f.picks]
            left = [p for p in RCS if ("rc", side, p) not in taken
                    and (s.get("place", 0) != 1 or g.p[side].circles[p] is None)]   # place 1 = open RCs only (g-engine P7:
            #   INFERRED that the exe's circle request honours the place; no retail mode-0x15 row sets one)
            if not left:
                break
            left.sort(key=lambda p: -(g.power(g.p[side].circles[p], battle_bonus=False)
                                      if g.p[side].circles[p] is not None else -1))
            opts = [("rc", side, p) for p in left] + ([("stop",)] if upto else [])
            if f.asked != "ab_rc":
                return ask(g, f, "ab_rc", opts, card=f.holder)
            a = take_answer(f)
            if a[0] == "stop":
                break
            f.picks.append(a)
        f.sel[slot] = list(f.picks)
        f.ctx.setdefault("circles_chosen", []).extend(f.picks)   # the ability store's circle list +0xBC0 (whole resolution)
        return True
    if mode == 3:                                         # choose a column (select_kind_setup case 2: request kind 0x13 +
        if f.asked != "ab_column":                        # flag 0x281); the options come best first (most cards the
            return ask(g, f, "ab_column", [("column", c) for c in column_order(g, f)], card=f.holder)  # column hits)
        f.column = take_answer(f)[1]
        f.sel[slot] = [("column", f.column)]
        return True
    if mode == 7 and s.get("zone", 0) >> 16:              # a card of the zone, then one of your open RCs (request kind
        cands = select_cands(g, f, s)                     # 0x15 over a zone: the Unattach selects 0x62 / 0x78)
        circles = [c for c in RCS if g.p[f.owner].circles[c] is None]
        if not cands or not circles:
            f.sel[slot] = []
            return True
        if not f.picks:
            opts = [("pick", u) for u in cands] + ([("stop",)] if upto else [])
            if len(opts) == 1 and not getattr(g, "ask_single", False):
                a = opts[0]
            else:
                if f.asked != "ab_select":
                    return ask(g, f, "ab_select", opts, select=s, step=st)
                a = take_answer(f)
            if a[0] == "stop":
                f.sel[slot] = []
                return True
            f.picks = [a[1]]
        if len(circles) == 1:
            c = circles[0]
        else:
            if f.asked != "ab_circle":
                return ask(g, f, "ab_circle", [("circle", c) for c in circles], card=f.picks[0])
            c = take_answer(f)[1]
        f.sel[slot] = [(f.picks[0], c)]
        f.picks = []
        return True
    if mode == 7:                                         # choose one of your open RCs (to move this unit there)
        circles = [c for c in RCS if g.p[f.owner].circles[c] is None]
        if not circles:
            f.sel[slot] = []
            return True
        if f.asked != "ab_circle":
            return ask(g, f, "ab_circle", [("circle", c) for c in circles], card=f.holder)
        f.sel[slot] = [("circle", take_answer(f)[1])]
        return True
    if mode == 34:                                        # call up to N with the sum of their grades <cmp> grade
        limit, how = s.get("grade", 0), s.get("grade_compare", 0) or 2
        if s.get("zone", 0) & 0xFFFF == 0x77:             # VGDD2.exe 0x1400b709a: the select's grade field is never
            hist = [cid for k, cid in g.p[f.owner].history if k == HIST_0x11]   # read; the limit is the grade of the
            if not hist:                                  # LAST history-0x11 card (compare = grade_compare); no record
                cands = []                                # = q+0x5fc, matches nothing (Venus Luquier BT15/007 #0)
            else:
                limit = g.db[hist[-1]].grade
            cands = [u for u in cands if cmp(g.grade(u), how, limit)]   # per card: grade <compare> X
        elif s.get("zone", 0) & 0xFFFF == 0xFA:           # ours (dzbt10 E2): X = the grades of the cards paid for this
            limit = sum(g.grade(u) for u in f.paid if isinstance(u, int) and u in g.inst and g.zone_of(u) == "bind")
        elif s.get("zone", 0) & 0xFFFF == fixed_total_low():   # ours, engine 10.6.86 (dzbt11_e5.c): X = the select's grade
            if not (engine_at_least(86) and limit > 0):   # field (per card grade <= X in _grade_ok); X <= 0 or an older
                cands = []                                # engine: matches nothing
        else:                                             # any other zone: select_kind_setup 0x140311a50 case 33 (0x140311ca4)
            hist = [cid for k, cid in g.p[f.owner].history if k == HIST_0x11]   # queries the ability store for a type-0x11
            limit = g.db[hist[-1]].grade if hist else 10 ** 6   # record WHATEVER the zone: found -> total mode, X = its original
            #   grade; none -> no total mode, no sum limit. The select's grade field is never read (gfix-engine-3 2026-11-21, exe read;
            #   G-FC03/007 Maread: use our 0xE3). shortcut: the player's history list stands in for the ability store (as 0x77 above)
        total = sum(g.grade(p[0] if isinstance(p, tuple) else p) for p in f.picks)
        # the game's total mode (cost_card_choosable_in 0x140166180): a card is choosable while sum + its grade <= X
        # (compare 5 on 0xFA/0xFD = the sum must end EQUAL to X: only the <= part is mirrored here)
        cands = [u for u in cands if total + g.grade(u) <= limit]
        mode = 2
    orig_mode = mode
    if mode in CALL_MODES:                                # select_kind_setup 0x140311a50 (case = mode - 1): request kind
        mode = 2                                          # 0x10 = choose a card, then the circle to call it to
    need = count if count or raw_count else len(cands)   # select_number 0x140311530: "0 = all" tests the RAW count field
    #   (cmp word [sel+0x6e], 0 at 0x1403115ae); a number that RESOLVES to 0 writes request max 0 = nothing chosen (gfix-engine-3)
    if orig_mode == 10:
        need = count * len({g.zone_of(u) for u in cands})
    chosen = [p if isinstance(p, int) else p[0] for p in f.picks]
    while len(f.picks) < need:
        left = [u for u in cands if u not in chosen]
        if mode == 27:                                    # select_kind_setup kind 26 (request 0xf + flag +0x289): the
            names = set()                                 # chosen cards must have different card names
            for u in chosen:
                if u in g.inst:
                    names |= g.names(u)
            left = [u for u in left if not (g.names(u) & names)]
        if orig_mode == 15:                               # kind 14 (request 0xf + flag 0x28c): all with the same name
            if chosen:
                left = [u for u in left if all(g.names(u) & g.names(c) for c in chosen if c in g.inst)]
            elif need > 1:                                # a first pick needs a partner
                left = [u for u in left if any(v != u and g.names(u) & g.names(v) for v in cands)]
        if orig_mode == 29:                               # case 28 (request 0xf + flag 0x291): one card per filter pair
            pairs_, used = _pairs(s), set()
            for c_ in chosen:
                k_ = next((k for k, pr in enumerate(pairs_) if k not in used and c_ in g.inst and filter_ok(g, c_, *pr)), None)
                used.add(k_)
            left = [u for u in left if any(k not in used and filter_ok(g, u, *pr) for k, pr in enumerate(pairs_))]
        if orig_mode == 10:                               # case 9 (request 0xf + flag 0x28b): N from EACH zone of the query
            per_zone = collections.Counter(g.zone_of(c_) for c_ in chosen if c_ in g.inst)
            left = [u for u in left if per_zone[g.zone_of(u)] < count]
        if orig_mode in (20, 23):                         # kind 19 / 22 (flag 0x28f): different grades
            grades = {g.grade(c) for c in chosen if c in g.inst}
            left = [u for u in left if g.grade(u) not in grades]
        if not left:
            if getattr(g, "ask_single", False) and not f.picks and mode != 2:   # oracle_replay: the game asks a select with
                if f.asked != "ab_select":                # NO candidate too, answered empty (20261202-170840 #37 the
                    return ask(g, f, "ab_select", [("stop",)], select=s, step=st, player=decider)   # opponent's empty
                take_answer(f)                            # drop, #38 a Counter Charge with no face-down damage)
            break
        if mode == 2 and f.picks and isinstance(f.picks[-1], tuple) and f.picks[-1][1] is None:
            # choose the circle for the card just picked
            taken = [p[1] for p in f.picks if isinstance(p, tuple) and p[1]]
            card = f.picks[-1][0]                         # a card goes to its OWNER's RC (Cold Death: the opponent's
            side = g.inst[card].owner if isinstance(card, int) and card in g.inst else f.owner   # deck top)
            circles = free_circles(g, side, s, f, taken)
            if not circles:
                f.picks.pop()
                break
            if f.asked != "ab_circle":
                return ask(g, f, "ab_circle", [("circle", c) for c in circles], card=card, player=decider)
            f.picks[-1] = (f.picks[-1][0], take_answer(f)[1])
            continue
        opts = [("pick", u) for u in left] + ([("stop",)] if upto else [])
        if len(opts) == 1 and not upto and mode != 2 and not getattr(g, "ask_single", False):   # oracle_replay: the game asks
            a = opts[0]
        else:
            if f.asked != "ab_select":
                return ask(g, f, "ab_select", opts, select=s, step=st, player=decider)
            a = take_answer(f)
        if a[0] == "stop":
            break
        if mode == 2:
            f.picks.append((a[1], None))
        else:
            f.picks.append(a[1])
        chosen = [p if isinstance(p, int) else p[0] for p in f.picks]
    if mode == 2 and f.picks and isinstance(f.picks[-1], tuple) and f.picks[-1][1] is None:
        taken = [p[1] for p in f.picks if isinstance(p, tuple) and p[1]]
        card_ = f.picks[-1][0]                            # a card goes to its OWNER's RC (Cold Death: the opponent's deck top), as in the loop above
        circles = free_circles(g, g.inst[card_].owner if isinstance(card_, int) and card_ in g.inst else f.owner, s, f, taken)
        if circles:
            if f.asked != "ab_circle":                    # the chooser picks the circle too (094710 #39: the opponent,
                return ask(g, f, "ab_circle", [("circle", c) for c in circles], card=f.picks[-1][0], player=decider)   # G-CB06/023)
            f.picks[-1] = (f.picks[-1][0], take_answer(f)[1])
        else:
            f.picks.pop()
    f.sel[slot] = list(f.picks) if mode == 2 else list(f.picks)
    return True


def _option_possible(g, f, st, k):
    """An option is offered when every select gated to it in this step has a candidate (the game greys options
    whose same-step effect cannot be done)."""
    saved = f.option
    f.option = k
    try:
        for s in st["selects"]:
            if s.get("cond_kind", 0) & 0xFFFF == 18 and s.get("cond_count") == k:
                if not is_token_zone(s, g) and not select_cands(g, f, s):
                    return False
        return True
    finally:
        f.option = saved


# ---------------------------------------------------------------- effects
def targets(g, f, e):
    t = e.get("target", 0)
    if t == 1:
        return ["player"]
    hi = t >> 16
    if hi in (0x1B, 0x1C, 0x1D):
        return _affectable(g, f, [x for x in f.sel[hi - 0x1B] if not isinstance(x, int) or x in g.inst])
    if hi == 0x19:                                        # top N of the deck (low 0xE: the opponent's, BT15/031)
        n = top_n(g, f, e)
        side = g.p[1 - f.owner] if (t & 0xFFFF) in OPP_LOWS else g.p[f.owner]
        return list(reversed(side.deck[-n:])) if n > 0 else []
    if hi == 0x26:
        return ["player"]
    out = zone_cards(g, f.owner, t, f, f.holder, None)
    pairs = _target_pairs(e)
    if any(ty & 0xFFFF in (9, 14) for ty, _v in pairs):  # INFERRED (user game 2026-12-07, G-BT14/001 #0 1957 on 0x470002 + filter 9 did
        return []                                         # nothing): an effect's target filter 9 / 14 matches nothing (the record-pair
        #                                                   default of 0x1400b1e20); retail never uses 9 there (filter 1 76 times)
    # target +0x60 / +0x64 = the select block's grade / grade_compare (abilities.py offsets): low 9 reads them as the grade
    # criterion (retail D-BT02/DSR02 grade == 3, DZ-BT08/103 and D-LBT03/003 grade >= N; c3 builder A 2026-11-26, G-RC01/013)
    gsel = {"zone": t, "grade": e.get("target_number", 0), "grade_compare": e.get("target_compare", 0)} if t & 0xFFFF == 9 else None
    return _affectable(g, f, [u for u in out if u in g.inst and filters_ok(g, u, pairs) and (gsel is None or _grade_ok(g, u, gsel))])


def _affectable(g, f, xs):
    """Status 229 NotAffectedOpponentCard (action 410): status_apply 0x1402f9cb5 skips a card of the other player that
    has it, the move gates 0x140114e30 / f80 / 5030 / 5110 refuse it like status 219, and the effect executor
    sub_14030e470 (0x14030e4fa) drops it from the target list through 0x140117d60 (status 8 / 229, other owner). The
    query flag 0x606 that would also keep it out of a select is read (0x14011d26e) but written nowhere in the exe, so
    the opponent can choose it and the effect does nothing to it: as the game."""
    if getattr(g, "_in_cont", False):
        return xs
    return [x for x in xs if not (isinstance(x, int) and x in g.inst and g.inst[x].zone == "circle" and (
        (g.inst[x].owner != f.owner and g.flag(x, "not_affected"))
        or (g.inst[x].owner == f.owner and g_test() and g.flag(x, "owner_resist"))))]   # gc1.c P3 status 620 (GC1_P3): the
    # owner's effects do nothing to it (the executor purge 0x14030e4fa -> 0x140117d60, same controller); it can be chosen


def _units(xs):
    return [x if isinstance(x, int) else x[0] for x in xs if isinstance(x, int) or
            (isinstance(x, tuple) and isinstance(x[0], int))]


def _deck_ok(g, f, u):
    """gc1.c gfix-engine-3 action 1961 / status 594 (effect_put_deck 0x1402ffb40 detour, G test): a card whose CONT holds
    ("deck_immune", type, value) is not put into the deck by an effect of its OWNER's card matching the pair (15 = name part;
    no pair = any of your cards). The source = the resolving row's holder (granted rows count their holder: shortcut)."""
    src = f.holder if f is not None else None
    if u not in g.inst or src is None or src not in g.inst or u == src or g.inst[u].owner != g.inst[src].owner:
        return True
    for fl in g.cont_flags(u):
        if isinstance(fl, tuple) and fl and fl[0] == "deck_immune":
            ty, val = fl[1], fl[2]
            if not ty or (ty == 15 and cdb.has_name_part(g.card(src), val, g.parts)):
                g.log(f"    {g.name(u)} is not put into the deck (status 594)", frame=f)
                return False
            if ty != 15:
                g.unknown("deck_immune pair", ty, f)
    return True


def _engine():
    from . import engine
    return engine


def until_of(g, dur):
    if dur == 6:                                          # "during that ride phase" (BT03/036, BT03/007: rows of the ride
        return g.turn                                     # phase only, so the end of the turn is the same)
    if dur == DUR_BATTLE:
        return -1
    if dur == 7:                                          # end kind 0xb (0x1402f6710: 7 -> 0xb), removed by the
        g._check_dur = True                               # FightActUpdateAdditional the trigger check makes in its
        return -2                                         # state 18 (0x1400ccb5b): until the end of a trigger check
    if dur == DUR_FIGHT:                                  # 3: until end of this fight (D-BT13/014 Lianorn #0)
        return 10 ** 9
    if dur == DUR_OPP_NEXT:
        return g.turn + 1
    return g.turn                                         # 1 (and 0 for one-shot effects): end of this turn


class _CallBatch:
    """The placed events of all cards one call effect places fire after the last of them is placed (engine.Game.call_batch)."""

    def __init__(self, g):
        self.g = g

    def __enter__(self):
        self.g.call_batch(True)

    def __exit__(self, *exc):
        self.g.call_batch(False)


def effect(g, f, e):
    a = e.get("action", 0)
    amount, dur = e.get("amount", 0), e.get("duration", 0)
    me = g.p[f.owner]
    ts = targets(g, f, e)
    if e.get("target", 0) >> 16 == 0x1B:                  # history 0x4b Select, kept with its source (zone highs 0x7B /
        # shortcut: written when an effect uses the chosen cards, not at the select; upgrade if a card reads a select
        # no effect used                                    0x81)
        st = g.p[f.owner].select_targets
        st += [(f.holder, u) for u in _units(ts) if (f.holder, u) not in st]
    name = g.card_name(f)
    moved = []
    if amount in (2795, 2796, 2797) and _gf_piece(_gf_mod().KALEB_POINTS_MARK):   # kaleb_points.c numbers: 1000 / 2000 /
        amount = (amount - 2794) * 1000 * g.kaleb_points(f.owner)                 # 3000 x your Point Counters
    if amount == 2794 and _gf_piece(_gf_mod().KALEB_SOUL_MARK):   # kaleb_clan.c number 2794: 2000 x the different printed
        amount = 2000 * g.kaleb_tetsugai_clans(f.owner)              # clans among your <<Tetsugai>> units
    if a == 2795 and _gf_piece(_gf_mod().KALEB_GORDER_MARK):   # kaleb_clan.c: you played a G Order this turn
        g.kaleb_gorder_mark(f.owner)
        return
    if a == 2796 and _gf_piece(_gf_mod().KALEB_GORDER_DROP_MARK):   # kaleb_clan.c (2026-12-12): the played G Order into the
        for u in _units(ts):                                          # drop zone (its G zone home cleared, then the game's
            if g.zone_of(u) != "drop":                                # action 20; without the clear the exe sends it home)
                g.move(u, "drop")
                moved.append(u)
        g.log(f"    {name}: {', '.join(g.name(u) for u in moved) or 'nothing'} -> drop", frame=f)
        return
    if a == 2793 and _gf_piece(_gf_mod().KALEB_SOUL_MARK):   # kaleb_clan.c: clear the soul log (017 #1's first step)
        g.kaleb_soul(f.owner).clear()
        return
    if a in (2790, 2791) and _gf_piece(_gf_mod().KALEB_POINTS_MARK):   # kaleb_points.c: put a Point Counter on one of your
        g.kaleb_add_points(f.owner, 1 if a == 2790 else -1)              # point keepers (2790) / remove one (2791)
        return
    if a == 1 and amount == 134:                          # mod engine (markers.c mk_number): number 134 = 5000 x the Bomb
        amount = 5000 * bombs_on(g, 1 - f.owner)          # markers on your opponent's RCs
    if a == 913 and engine_at_least(158):                 # geb01.c (ours, 10.6.158): -(original power of the FIRST card chosen in
        chosen = [x for x in _units(f.sel[0]) if x in g.inst]   # select 0), dispatched as the game's action 1 (G-EB01/004 Omega)
        a, amount = 1, -g.card(chosen[0]).power if chosen else 0
        ts = ts if chosen else []
    if a == 1944 and g_test():                             # gc1.c (test engine): 913 with the sign turned, + the original power
        chosen = [x for x in _units(f.sel[0]) if x in g.inst]   # of the first card chosen in select 0 (G-BT06/079 #1)
        a, amount = 1, g.card(chosen[0]).power if chosen else 0
        ts = ts if chosen else []
    if a == 1947 and g_test():                             # gc1.c G-FC03/020 Frederick: power + amount x your soul, the
        a, amount = 1, amount * len(g.p[f.owner].soul)    # amount added to the source card's sum this turn (condition 1083)
        h = f.holder if f.holder in g.inst else None
        if h is not None:
            ps = g.__dict__.setdefault("psum947", {})
            key = (h, g.inst[h].version, g.turn)
            ps[key] = ps.get(key, 0) + amount
    if a == 1950 and g_test():                             # gc1.c 2026-11-20 G-BT08/036: power + amount x every card this
        a, amount = 1, amount * sum(1 for t_, _u in f.results if t_ == RES_RETIRE)   # resolution retired (both sides, as 1082)
    if a == 1949 and g_test():                             # gc1.c G-TCB02: becomes successful -> event 947, once per turn per
        done = g.__dict__.setdefault("successful", set())  # instance (the state itself = the importer's marker row, kw 203);
        for u in [x for x in _units(ts) if x in g.inst]:  # amount 2 = becomes charging: 948 this unit, 949 your other
            key = (u, g.inst[u].version, g.turn, amount)  # rear-guards (G-BT09 P3)
            if key not in done:
                done.add(key)
                if amount == 2:
                    g.fire(948, u)
                    g.fire(949, u, player=g.inst[u].owner, fsub=u)
                else:
                    g.fire(947, u)
        a, ts = 0, []
    if a == 919 and g_test():                             # gc1.c (test engine): Engorge - this resolution's retires are added
        add = sum(1 for t_, _u in f.results if t_ == RES_RETIRE)   # to the target's count this turn (condition 1078), then
        cnt = g.__dict__.setdefault("engorge_n", {})      # event 915 "this unit becomes engorged" for it
        for u in [x for x in _units(ts) if x in g.inst]:
            key = (u, g.inst[u].version, g.turn)
            cnt[key] = cnt.get(key, 0) + add
            g.fire(915, u)
        a, ts = 0, []                                     # nothing else to do (the dispatcher has no case 0)
    if a == 918 and g_test() and not _gf_piece(AZ918_CTX_MARK):   # card-fixer 2026-12-05: an engine without the fix read the
        a, ts = 0, []                                     # player from the executor (32758) -> the AUTO / ACT 918 did nothing
    if a == 918 and g_test():                             # gc1.c (test engine): stat action `amount` (1 power / 2 shield / 3
        n_ = per_zone_count(g, f, e) // max((amount >> 8) & 0xFF, 1)   # critical) x amount2 per `per` (amount bits 8-15) cards
        stat_ = amount & 0xFF                             # the effect's own condition selector finds (Super 912)
        a, amount = 1, n_ * e.get("amount2", 0)
        if not n_ or stat_ not in (1, 2, 3, 5, 6, 7, 23, 26):   # 5 = draw (g-engine P1, G-BT08/095 Compost); g-gaps P7 (2026-11-29):
            #                                               6 Counter Charge, 7 Soul Charge, 23 drive, 26 damage x count
            ts = []
        else:
            a = stat_
    if a in (1, 2, 3, 23):                                # power / shield / critical / drive
        stat = {1: "power", 2: "shield", 3: "crit", 23: "drive"}[a]
        for u in _units(ts):
            if g.pos_of(u) is not None or g.inst[u].owner is not None:
                g.add_mod(u, stat, amount, until_of(g, dur))
        g.log(f"    {name}: {stat} {amount:+} -> {', '.join(g.name(u) for u in _units(ts)) or 'nothing'}", frame=f)
    elif a == 4:                                          # call to RC: selections are (card or token, circle)
        with _CallBatch(g):                                  # one FightActCall: its placed events fire after every card is placed
            for x in ts:
                if isinstance(x, int):                        # a plain card target (0x230000 "this card", BT06/031 Deadly
                    x = next((y for k in (0, 1, 2) for y in f.sel[k]   # Nightmare): the circle the step's call select
                              if isinstance(y, tuple) and y[0] == x), x)   # (mode 2) chose for that card
                if not isinstance(x, tuple) or len(x) != 2 or x[1] not in RCS:
                    g.unknown("call without circle", f.ab.index, f)
                    continue
                what, pos = x
                if isinstance(what, tuple):
                    uid = g.make_token(token_print(g, what[1], f.cid), f.owner)   # the calling set's printing
                else:
                    uid = what
                    if uid not in g.inst or g.zone_of(uid) == "circle":
                        continue
                g.call(uid, pos, by=f)
                if g.inst[uid].as_unit:                       # an order called as a unit (actions 192 / 193): from now on
                    g.inst[uid].as_unit[2] = True             # only while it is on the field
                f.called.append(uid)
                f.results.append((RES_CALL, uid))
    elif a == 174:                                        # remember the targets (a later select on zone 0x3F reads them:
        f.ctx["remembered"] = [u for u in _units(ts) if u in g.inst]   # D-SS09/001, BT15/031 Cold Death)
        f.ctx["remembered_ver"] = {u: g.inst[u].version for u in f.ctx["remembered"]}   # store records keep the version
        if (e.get("target", 0) >> 16) == 0x2E and engine_at_least(94):   # unlocktarget.c (10.6.94): every unit noted
            noted = unlock_noted(g, f.cid)                # for this card's unlock that can still be reached
            if noted:
                f.ctx["remembered"] = noted
        f.ctx.setdefault("slots", {})[e.get("amount", 0)] = f.ctx["remembered"]   # slot = amount (places 20-29 read it)
    elif our_action(a, 901) and engine_at_least(87):      # winaction.c (ours, 10.6.87; 561 until 10.6.89): this effect's player wins
        g.log(f"    {name}: {g.pname(f.owner)} wins the game", frame=f)
        g._lose(1 - f.owner, f"the opponent's ability won the game (action {a})")
    elif a == 915 and g_test():              # gc1.c (10.6.158 test build): the targets are also regarded as the
        frozen = f.ctx.get("sel_frozen")                  # first card chosen in select 0 (as action 236 with its card id)
        chosen = [x for x in _units(frozen[1][0] if frozen and frozen[0] == f.k else f.sel[0]) if x in g.inst]
        for u in _units(ts) if chosen else ():
            if u in g.inst:
                g.add_status(u, ("regard", g.inst[chosen[0]].cid), until_of(g, dur))
    elif a == 975:                                        # the author's vgr_flip.c: flip the targets on a circle to the back face
        for u in _units(ts):
            g.flip(u, f.holder)
    elif a == 1975 and g_test():                           # gc1.c g-text-only 2026-12-07 (Ultima): this turn, the owner's trigger
        me.trig_all_turn = g.turn                         # power / critical go to all of their units (status-list append copy)
        g.log(f"    {name}: {g.pname(f.owner)}'s trigger effects go to all of their units this turn", frame=f)
    elif a == 1952 and g_test():                           # gc1.c 2026-11-20 G-BT08/104 Pichan: this unit's column loses Resist
        if f.holder in g.inst and g.pos_of(f.holder) in COLUMN:   # this turn (resist_lost)
            g.__dict__.setdefault("pichan", []).append((g.turn, f.owner, g.pos_of(f.holder)))
    elif a == 1953 and g_test():                           # gc1.c 2026-11-20 G-BT07/104 Hyakko: arm the [0] cost (hyakko_free)
        g.__dict__.setdefault("hyakko", {})[f.owner] = g.turn
    elif a == 916 and g_test():              # gc1.c (10.6.158 test build): LB5 as LB4 while these units are on
        for u in _units(ts):                              # an RC (Game._gates_ok)
            if u in g.inst and u not in g.lb5_as_4[g.inst[u].owner]:
                g.lb5_as_4[g.inst[u].owner].append(u)
    elif a == 914 and (g_test() or engine_at_least(199)):   # installed from 10.6.199; tleap.c (ours, 10.6.158): remember select 0's cards as their
        frozen = f.ctx.get("sel_frozen")                  # owners' time-leaped cards (filter 905 calls them back)
        for u in _units(frozen[1][0] if frozen and frozen[0] == f.k else f.sel[0]):
            if u in g.inst and u not in g.time_leaped[g.inst[u].owner]:
                g.time_leaped[g.inst[u].owner] = (g.time_leaped[g.inst[u].owner] + [u])[-16:]
        g.__dict__["tleap_src"] = (f.holder, g.turn)      # tleap.c filter 915 (B15)
        g.__dict__["tleap_last"] = (f.holder, g.turn, len([u for u in _units(frozen[1][0] if frozen and frozen[0] == f.k else f.sel[0])
                                                          if u in g.inst][:16]))   # gfix round 2: zone low 0x1A3
        g.log(f"    {name}: time leap remembers {', '.join(g.name(u) for u in _units(f.sel[0]) if u in g.inst) or 'nothing'}", frame=f)
    elif a == 910 and engine_at_least(149):              # extraturn.c (ours, 10.6.149): this effect's player gets an additional
        g.extra_turns.append(f.owner)                     # turn (retail Liael=Odium's push 0x140090f50 onto the turn queue)
        g.log(f"    {name}: {g.pname(f.owner)} gets an additional turn", frame=f)
    elif a == 1977 and g_test() and _gf_piece(_gf_mod().HERITAGE_MARK):   # gc1.c g-text-only 2026-12-07 (G-BT14/005 Heritage):
        turn_ = g.turn + len(g.extra_turns) + 1           # 910's push, the queued node's +0x29 = 1 -> that turn's +0x33F1
        g.extra_turns.append(f.owner)                     # SkipRidePhase (after the draw: main, not ride); notes this card +
        g.skip_ride_turns.add(turn_)                      # that turn for condition 1097 (FIFO: one pop per turn)
        g.heritage[f.owner] = (f.holder, turn_)
        g.log(f"    {name}: {g.pname(f.owner)} gets an additional turn (turn {turn_}) without its ride phase", frame=f)
    elif our_action(a, 902) and engine_at_least(87):      # facedown.c (ours, 10.6.87; 562 until 10.6.89): the targets' next RC placement
        for u in _units(ts):                              # this turn fires no placement events (put, not called)
            g.facedown[u] = g.turn
    elif a == 909 and engine_at_least(137):              # approxfix.c (ours, 10.6.137): this player used turn slot `amount`
        if 0 <= amount < (32 if engine_at_least(178) else 8):   # this turn, noted with the first target (the card); 10.6.178: 32 slots
            noted = (_units(ts) or [None])[0]
            g.turn_slot[(f.owner, amount)] = (g.turn, noted)
            t, cards = g.turn_slot_cards.get((f.owner, amount), (None, ()))
            cards = cards if t == g.turn else ()
            g.turn_slot_cards[(f.owner, amount)] = (g.turn, cards + ((noted,) if noted is not None and noted not in cards else ()))
            g.log(f"    {name}: turn slot {amount} used", frame=f)
    elif a == 904 and engine_at_least(91):               # oncebattle.c (ours, 10.6.91): this player used slot `amount`
        g.once_battle[(f.owner, amount)] = (g.turn, g.p[g.tp].battles)   # in this battle (turn, battle number)
        g.log(f"    {name}: slot {amount} used in this battle", frame=f)
    elif our_action(a, 903) and engine_at_least(88):      # redirect.c (ours, 10.6.88; 563 until 10.6.89): the chosen unit becomes the unit
        to = (_units(ts) or [None])[0]                    # being attacked
        if redirect(g, to):
            g.log(f"    {name}: {g.name(to)} is now the unit being attacked", frame=f)
        else:
            g.log(f"    {name}: no attack to redirect", frame=f)
    elif a == 5:
        n = g.draw(f.owner, amount or 1)
        g.log(f"    {name}: draws {n}", frame=f)
    elif a == 7:
        n = g.soul_charge(f.owner, amount)
        g.log(f"    {name}: Soul Charge {n}", frame=f)
    elif a == 9:                                          # look at the top N
        n = top_n(g, f, e)
        opp_look = e.get("target", 0) >> 16 == 0x19 and (e.get("target", 0) & 0xFFFF) in OPP_LOWS    # opplook.c (10.6.28): the
        side = g.p[1 - f.owner] if opp_look else me          # OPPONENT looks at the top of their own deck (BT11/060, FC02/010)
        for _ in range(min(n, len(side.deck))):
            uid = side.deck.pop()
            side.looked.append(uid)
            g.inst[uid].zone = "looked"
        f.ctx["opp_look"] = bool(opp_look)
        g.log(f"    {name}: " + ("your opponent " if opp_look else "") + f"looks at the top {n}", frame=f)
    elif a in (10, 11):                                   # (reveal and) put into hand
        for x in ts:                                      # a token picked from the pool (Persona Shield ticket): made now
            if isinstance(x, tuple) and x[0] == "token":
                u = g.make_token(token_print(g, x[1], f.cid), f.owner)
                me.removed.append(u)
                g.inst[u].zone = "removed"                # a zone to leave (as the gauge tokens)
                ts = [y for y in ts if y is not x] + [u]
        shown = [u for u in _units(ts) if u in g.inst and g.zone_of(u) != "hand"]
        if a == 11 and shown:                             # the reveal is a FightActReveal: result 0x1C (+ history 0x43 per
            reveal_results(g, shown)                      # card); condition 168 "this ability revealed nothing" reads it
            #                                               (replay 20261201-142441 #29-#32: DZ-BT08/SR03 Nirmihn revealed
            #                                               Fanvare, the game made no "if you did not reveal" Counter Charge)
        for u in _units(ts):
            if g.zone_of(u) == "hand":
                continue
            if g.zone_of(u) == "soul":
                f.ctx.setdefault("hand_from_soul", []).append(u)   # condition 1101 (dzbt11_e1.c store record 221)
            from_deck = g.zone_of(u) in ("deck", "looked")
            if g.zone_of(u) == "damage":
                g.result(0x2B, u)                         # FightActAppendHand 0x14032de4b: previous position 12 (damage)
            g.move(u, "hand")
            moved.append(u)
            if a == 11 and from_deck and u in g.inst:
                g.fire(480, u, fsub=f.holder)             # dzbt10_e1.c: revealed from your deck and put into your hand by
                #                                           your card's ability (the trigger filters test that card)
        g.log(f"    {name}: {', '.join(g.name(u) for u in moved) or 'nothing'} -> hand", frame=f)
    elif a == 12:                                         # shuffle (the looked-at cards go back first)
        who = 1 - f.owner if e.get("target", 0) == 14 else f.owner     # target 14 = the opponent (opplook.c's shuffle)
        g.return_looked(who)
        g.shuffle(who)
    elif a == 13:
        for u in _units(ts):
            g.add_status(u, "cant_be_hit", -1)
            g.log(f"    {name}: {g.name(u)} cannot be hit this battle", frame=f)
    elif a == 15 and delayed_retire_lost(f, e):
        g.log(f"    {name}: retire skipped (delayed row: the game retires nothing)", frame=f)
        g.unknown("delayed row's retire: nothing retired, as the game", name, f)
    elif a == 15:
        for u in _units(ts):
            if g.pos_of(u) is not None or g.zone_of(u) == "gc":
                g.log(f"    {name}: retires {g.name(u)}", frame=f)
                g.retire(u, by=f.owner)
                f.results.append((RES_RETIRE, u))
    elif a == 1963 and g_test():                           # gunits.c gfix-engine-5 (G-BT09/020 Artiom #2, G-BT04/035 Balih): the game's
        g.__dict__["art_place"] = None                    # attach (263) puts the chosen card under the G unit: FightActMove (no
        for u in [x for x in _units(ts) if x in g.inst][:1]:   # version bump); 141 / 142 dropped (no power, no abilities).
            pl_ = g.p[g.inst[u].owner]                    # shortcut: vgsim files it under the G unit's hearts at once; the
            vg_ = pl_.circles.get("VC")                   # exe makes it a heart (flag 0x8000 + heart pointer) at 964
            if vg_ is None or g.card(vg_).type != cdb.T_G:
                continue
            g._remove_from_zones(u)
            pl_.heart.append(u)
            g.inst[u].zone, g.inst[u].pos, g.inst[u].face_down, g.inst[u].rested = "heart", vg_, False, False
            g.__dict__["art_place"] = (u, vg_, g.turn)
            g._cc = None
            g.log(f"    {name}: {g.name(u)} is placed under {g.name(vg_)} as a heart", frame=f)
    elif a in (1964, 1965) and g_test():                    # gunits.c: if 963 placed a card, it is THE heart (setter 0x140119680) and
        note = g.__dict__.get("art_place")                # the other hearts are unlinked, then go into the drop by action 20
        g.__dict__["art_place"] = None                    # (effect_put_drop: not a rear-guard -> FightActPutDrop, no retire).
        want = g.db[amount].name if a == 1965 and amount in g.db else None   # 965 (gfix-engine-6, G-BT04/035 Balih): only hearts
        if a == 1965 and want is None:                     # with the printed name of card `amount` (card_name_of, not "regarded
            note = None                                   # as"), to the deck bottom by action 41; amount 0 = nothing
        if note and note[2] == g.turn and note[0] in g.inst and g.inst[note[0]].zone == "heart" and g.inst[note[0]].pos == note[1]:
            u, vg_ = note[0], note[1]
            pl_ = g.p[g.inst[u].owner]
            if pl_.circles.get("VC") == vg_:
                pl_.heart_pick = u
                pl_.legion_hearted = None
                old = [h for h in pl_.heart if h != u and g.inst[h].pos == vg_ and (want is None or g.card(h).name == want)]
                for h in old:
                    g.move(h, "drop" if a == 1964 else "deck_bottom")
                    if a == 1965:
                        moved.append(h)
                        f.results.append((RES_TO_DECK, h))
                g._cc = None
                g.log(f"    {name}: {g.name(u)} is the heart; {len(old)} other heart(s) into the "
                      f"{'drop' if a == 1964 else 'deck bottom'}", frame=f)
    elif a == 1960 and g_test():                           # gc1.c gfix Gear Groovy (G-CB04/003 #1): note each chosen card's
        rows = []                                         # FIRST AUTO row; the next action-88 grants of this resolving card
        for u in [x for x in (ts or []) if x in g.inst][:4]:   # this turn give those rows instead of their own (status +0x58)
            ix = next((ab_.index for ab_ in g.card(u).abilities if ab_.kind == 2), None)
            if ix is not None and len(rows) < 2:
                rows.append((g.inst[u].cid, ix))
        g.__dict__["gg_notes"] = {"key": (f.holder, g.turn), "rows": rows}
        g.log(f"    {name}: notes {len(rows)} AUTO abilities for the next grants", frame=f)
    elif a in (18, 88, 363):                              # give a CONT / an AUTO-ACT / an ACT (363, Engine._act_row)
        gcid, gamount = f.cid, amount
        gn = g.__dict__.get("gg_notes")
        if a == 88 and g_test() and gn and gn["rows"] and gn["key"] == (f.holder, g.turn):
            gcid, gamount = gn["rows"].pop(0)             # gc1.c 960: this grant registers the noted card's AUTO
        ab = g.ability_of(gcid, gamount)
        if ab is None:
            g.unknown("grant missing row", amount, f)
        elif a == 18 and ab.events:                       # action_status_table 0x140802920: 18 -> status 11 AppendContAbility
            g.log(f"    {name}: gives #{amount} as a CONT (action 18): an AUTO row given so never triggers", frame=f)
            #   (88 -> 47 AppendAutoAbility; retail gives every AUTO with 88; replay 090037 #179 Cruising Dragon, user bug 4)
        else:
            for x in ts:
                if x == "player":
                    me.granted.append([gcid, gamount, until_of(g, dur), f.holder])
                else:
                    for u in _units([x]):
                        g.inst[u].granted.append([gcid, gamount, until_of(g, dur)])
                        if a == 88 and f.holder in g.inst:   # the giver's place (Engine.grant_alive)
                            gi_ = g.inst[f.holder]
                            g.__dict__.setdefault("grant_from", {})[(u, gcid, gamount)] = (f.holder, gi_.zone, gi_.pos)
                        if a == 18 and ab.keyword == 54 and g_test() and g.vg(g.inst[u].owner) == u:   # gc1.c event 1951:
                            bt = g.__dict__.setdefault("blaze_turn", {})   # your vanguard becomes blazing (first time this turn)
                            if bt.get(g.inst[u].owner) != g.turn:      # (GC1_EV_BLAZING 1951; its log line still says "951")
                                bt[g.inst[u].owner] = g.turn
                                g.fire(1951, None, player=g.inst[u].owner)
            g.log(f"    {name}: gives #{amount} to {', '.join('you' if x == 'player' else g.name(x) for x in _units(ts) or ts)}", frame=f)
    elif a == 22:
        rg_ = any(g.pos_of(u) in RCS for u in _units(ts))
        for u in _units(ts):
            if g.zone_of(u) != "soul":
                g.move(u, "soul")
                f.soul_put = True
                moved.append(u)
        g.soul_batch(moved, rg_)
        g.log(f"    {name}: {', '.join(g.name(u) for u in moved) or 'nothing'} -> soul", frame=f)
    elif a in (25, 65):                                   # delayed: end of that battle / end of that turn
        ab = g.ability_of(f.cid, amount)
        if ab is not None:
            # target 0x86 reads the scheduler's own selection record (exe case 0x1400b44a4, key [inst+0x40] / [inst+8]);
            # scheduled from a GIVEN row it finds nothing (game 2026-11-10: BT13/020 drew, did not retire)
            given = f.holder in g.inst and any(c == f.cid and i == f.ab.index for c, i, *_ in
                                              g.inst[f.holder].granted + g.p[f.owner].granted)
            # the game holds the row as a status (15 / 35) on the target card; 2026-11-12 BT13/048 Gadriel: held by a card
            # its own cost had moved, the row never ran in game. Noted here so _fire_delayed reports a holder that moved.
            held = [(u, g.zone_of(u), g.pos_of(u)) for u in _units(ts) if u in g.inst]
            # 2026-11-15 (donor DZ-BT12.1.1 recheck of BT15/079 / 080 "If you called, at the end of that turn, put this unit
            # into your soul" never fired in game; BT13/048 Gadriel 2026-11-12 the same): the status goes on the card through
            # the ability's record of it, which is stale once this resolution (its cost or an effect) moved the card: lost
            # moved = called by this resolution, or (an AUTO, which pays while it resolves: Gadriel's [put this unit into
            # soul]) paid by a moving cost / retired / discarded / returned to the deck; an ACT pays when played, before its
            # record is made, so its costs do not count (retail Magician BT07/016 / Ferret BT05/034 work in game). A REST
            # cost or a stand / chosen result moves nothing (retail Charon D-BT02/105).
            from .shapes import MOVING_COSTS
            moving_cost = any((c.get("zone", 0) >> 16) in (0x21, 0x23) and (c.get("cost", 0) & 0xFFFF) in MOVING_COSTS
                              for st in f.ab.st for c in st.get("costs", []))
            moved_now = f.holder in f.called or (f.kind != "act" and not f.prepaid and (
                (moving_cost and f.holder in f.paid)
                or any(r[1] == f.holder and r[0] in (RES_DISCARD, RES_RETIRE, RES_TO_DECK) for r in f.results)))
            stale = f.holder in [u for u, *_ in held] and moved_now
            if stale:
                g.log(f"    {name}: the delayed row is lost (its card moved during this resolution; the game does not "
                      f"run it: use action 909 + an always-on row with condition 1069)", frame=f)
                g.unknown("delayed row on a card this resolution moved: lost in game", g.name(f.holder), f)
                ab = None
            # 2026-11-18 user in game: G-BT02/033 Phoeniciax (Super mod row) held its end-of-turn retire on "this card"
            # (0x23) as a G unit and never retired; G units holding on "this unit" (0x21: DZ-BT12/001, D-SS09/018) are not
            # reported broken. shortcut: modelled on that one case, check the exe's G return order if another G row disagrees
            elif (e.get("target", 0) >> 16) == 0x23 and f.holder in g.inst and g.card(f.holder).type == cdb.T_G:
                g.log(f"    {name}: the delayed row held by this G unit as 'this card' is lost (game 2026-11-18, G-BT02/033)",
                      frame=f)
                g.unknown("delayed row held by a G unit on 'this card' (0x23): lost in game", g.name(f.holder), f)
                ab = None
        if ab is not None:
            g.delayed.append({"owner": f.owner, "cid": f.cid, "index": amount, "holder": f.holder, "held": held,
                              "cards": (e.get("target", 0) >> 16) != 0,   # a card target: no card held = no status = never runs
                              "when": "battle" if a == 25 else "turn", "turn": g.turn,
                              "ctx": {"bound": list(f.ctx.get("bound", [])), "attacker": f.ctx.get("attacker"),
                                      "called": list(f.called), "that": [] if given else _units(f.sel[0]),
                                      "boosted": f.ctx.get("boosted")}})
    elif a == 27:
        for u in _units(ts):
            g.move(u, "drop")
            moved.append(u)
            f.results.append((RES_DISCARD, u))
        g.log(f"    {name}: discards {', '.join(g.name(u) for u in moved) or 'nothing'}", frame=f)
    elif a == 31:                                         # heal
        if g.pstatus(f.owner, "no_vg_heal") is not None and g.pos_of(f.holder) == "VC":
            ts = []                                       # dzbt11_e3.c status 512: heals by your vanguard's abilities are skipped
        for u in _units(ts):
            if u in me.damage:
                g.move(u, "drop")
                g.log(f"    {name}: heals {g.name(u)}", frame=f)
    elif a in (39, 41):
        for u in [x for x in _units(ts) if _deck_ok(g, f, x)]:   # 961 / 594 (gc1.c effect_put_deck detour)
            g.move(u, "deck_top" if a == 39 else "deck_bottom")
            moved.append(u)
            f.results.append((RES_TO_DECK, u))
    elif a in _engine().PER_X_EXE:                        # status Power per counted card (per_x_amount 0x1402f6780)
        n = g._cont_count(a, e, f.owner, f.holder)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", (e.get("amount2", 0) or 1000) * n, until_of(g, dur))
        g.log(f"    {name}: power {(e.get('amount2', 0) or 1000) * n:+} ({n} counted)", frame=f)
    elif a == 190:                                        # FightActOperation: operate the chosen cards (their Operate
        for u in _units(ts):                              # AUTO triggers on event 183)
            if u in g.inst:
                g.log(f"    {name}: operates {g.name(u)}", frame=f)
                g.operate(u, f.holder)
    elif a == 510:                                        # mod engine status 514 (an AUTO's effect): originalDress
        for u in _units(ts):                              # to the drop instead, bits = amount
            if u in g.inst:
                g.add_status(u, ("dress_drop", amount), until_of(g, dur))
    elif a in (640, 641):                                 # dzbt12_e1.c: 640 = THIS card face up into the gauge zone as the
        if a == 640:                                      # first target unit's gauge (gauge name `amount`, 5 = Arma), then
            on = next((u for u in _units(ts) if g.pos_of(u) is not None), None)   # event 700; 641 = the targets face
            h = f.holder                                  # down as THIS card's gauge (name `amount`)
            if on is not None and h is not None and h in g.inst and g.zone_of(h) != "gauge":
                g.put_gauge(h, amount, on)
                f.results.append((0x2F, h))
                g.log(f"    {name}: {g.name(h)} becomes {g.name(on)}'s gauge", frame=f)
                g.fire(700, h, player=g.inst[h].owner)
        else:
            us = list(reversed(me.deck[max(0, len(me.deck) - top_n(g, f, e)):])) if e.get("target", 0) >> 16 == 0x19 \
                else [u for u in _units(ts) if u in g.inst]
            for u in us:
                if g.zone_of(u) != "gauge":
                    g.put_gauge(u, amount, f.holder)
                    g.inst[u].face_down = True
                    f.results.append((0x2F, u))
            g.log(f"    {name}: {len(us)} card(s) become its gauge", frame=f)
    elif a == 1966 and _gf_has("p4_front_orig"):          # pr04.c (ours 2026-11-24): + the ORIGINAL (printed) power of your
        clan_ = e.get("replace_value", 0) & 0xFFFF         # front-row units (FL / FR, not locked) of clan replace_value (0 =
        n_ = sum(g.card(u).power for u in g.units(f.owner)   # any), then the game's action 1 (VZ/001 Blaster Blade Burst)
                 if g.pos_of(u) in ("FL", "FR") and (not clan_ or g.card(u).clan == clan_))
        for u in _units(ts):
            if u in g.inst and n_ > 0:
                g.add_mod(u, "power", n_, until_of(g, dur or 2))
        g.log(f"    {name}: power +{n_} (original power of the front-row units)", frame=f)
    elif a in (650, 651):                                 # dzbt12_e2.c: 650 = a unit this resolution's call replaces may go
        g.dz12_notes["call_soul" if a == 650 else "ride_carry"] = f   # to the soul (Game.call); 651 = its ride keeps
        #                                                  this unit's trigger increases (Game.ride_effect)
    elif a == 184:                                        # status 91 OriginStartupAbilityCostCB (D-LBT03/022, G-BT02/012): the
        for u in _units(ts):                              # target's ORIGINAL ACT costs CB `amount` until end of turn (read by
            if u in g.inst:                               # cost_request_build 0x1402dbb63; see orig_act_cost_cb)
                g.add_status(u, ("orig_act_cost_cb", amount or 1), g.turn)
    elif a in (670, 671):                                 # dzbt12_e4.c: the target unit's next remove cost (670) / its
        for u in _units(ts):                              # ORIGINAL ACT's next CB (671) is `amount` less, until end of turn
            if u in g.inst:
                g.add_status(u, ("remove_minus" if a == 670 else "orig_act_cb_minus", amount or 1), g.turn)
    elif a == 672:                                        # dzbt12_e4.c: until end of turn you cannot bind cards with this
        g.dz12_notes.setdefault("no_bind", []).append((f.owner, g.card(f.holder).name if f.holder in g.inst   # card's
                                                       else g.db[f.cid].name, g.turn))                           # name from a drop
    elif a == 680:                                        # dzbt12_e5.c: the targets' CONT power increases + amount (end of turn)
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, ("cont_power_plus", amount), g.turn)
                g._cc = None
    elif a == 200:                                        # FightActGetCrest (0x1402fbe20): the crest card named by the
        if e.get("target_filter") == 1:                   # target's card-id filter goes to your crest zone
            g.get_crest(f.owner, e.get("target_filter_value", 0))
        else:                                             # a card target (0x230000 this card: the Gauge Zone's row #1)
            for u in _units(ts):
                if u in g.inst:
                    g.put_crest(u)
    elif a in (222, 223, 314, 348, 366, 409):              # FightActPutGauge builders: the
        kind = {222: 1, 223: 1, 409: 1, 314: 2, 348: 3, 366: 4}[a]   # gauge kind each passes to the ctor (0x1402fc5e2 /
        #                                                   ff2fb / fe32e / fde82 / fe76b / fea2c)
        if a == 223:                                      # your plant gauges go onto the target unit
            on = (_units(ts) or [None])[-1]
            for u in g.gauges(f.owner, 1):
                g.inst[u].gauge_on = on
        else:
            on = None
            if a == 409:                                  # onto your Blast token (card 789 on RC: query 0x1402fe199)
                on = next((u for c2, u in me.circles.items() if c2 != "VC" and u is not None
                           and g.inst[u].cid == 789), None)
            elif a == 314:                                # dispatcher 0x1402f6087 -> sub_1402fdd40 owner r8 = [ctx+0xD0] = THIS
                on = f.holder                             # card: the gauge lives while it is on the field / order zone
                #                                           (the exe's check-timing rule, engine._gauge_rule)
            for x in ts:
                if isinstance(x, tuple) and len(x) == 2 and isinstance(x[0], tuple):
                    x = x[0]                              # (a token select with a circle)
                u = g.make_token(token_print(g, x[1], f.cid), f.owner) if isinstance(x, tuple) and x[0] == "token" else x
                if isinstance(u, int) and u in g.inst and g.zone_of(u) != "gauge":
                    if g.inst[u].zone is None:            # a new token: give it a zone to leave
                        me.removed.append(u)
                        g.inst[u].zone = "removed"
                    g.put_gauge(u, kind, on)
                    f.results.append((0x2F, u))
    elif a == 290:                                        # FightActDominate (0x1402fb3c0, r9b = 1): the chosen unit stands
        for u in _units(ts):                              # and is dominated by you until the effect ends
            if u in g.inst and g.pos_of(u) is not None:
                g.inst[u].rested = False
                g.add_status(u, ("dominated", f.owner), g.turn)
                g.log(f"    {name}: dominates {g.name(u)}", frame=f)
    elif a == 291:                                        # the attack request: the dominated unit attacks (Game.
        for u in _units(ts):                              # dominated_attack); your own unit attacks as a real battle
            if u not in g.inst or g.pos_of(u) is None:
                continue
            if g.inst[u].owner == f.owner:
                g.effect_attack(u, "VC")
            else:
                g.dominated_attack(u, f.owner)
    elif a == 500:                                        # mod engine (dzbt11_e3.c): the targets attack your opponent's
        for u in _units(ts):                              # VANGUARD (the game's 291 with the target query cut to VC)
            if u in g.inst:
                g.effect_attack(u, "VC")
    elif a == 56 and f.kind != "cont":                    # power per matching rear-guard as an AUTO / ACT / order effect
        n = g._cont_count(a, e, f.owner, f.holder)        # (retail DZ-BT04/093 AUTO, D-BT04/047 order; G-BT01/002 Saint
        for u in _units(ts):                              # Blow ACT): counted once at resolution (status per_x amount NOW)
            if u in g.inst:
                g.add_mod(u, "power", (e.get("amount2", 0) or 1000) * n, until_of(g, dur))
        g.log(f"    {name}: power {(e.get('amount2', 0) or 1000) * n:+} ({n} counted)", frame=f)
    elif a in (82, 253, 117, 126, 228, 364, 384, 283, 317):   # per-X statuses used as an effect (Game._cont_count)
        n = g._cont_count(a, e, f.owner, f.holder)
        stat = "shield" if a == 126 else "crit" if a == 364 else "power"   # 364: status 2 Critical
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, stat, (e.get("amount2", 0) or 1000) * n, until_of(g, dur))
        g.log(f"    {name}: {stat} {(e.get('amount2', 0) or 1000) * n:+} ({n} counted)", frame=f)
    elif a == 32:                                         # status 1 Power, amount = this card's power (per_x second switch
        add = g.power(f.holder, battle_bonus=False) if f.holder in g.inst else 0   # 0x1402f776a: sub_1401173e0)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", add, until_of(g, dur))
        g.log(f"    {name}: power {add:+} (this unit's)", frame=f)
    elif a == 150:                                        # status 71 NotGotAttackedRearguard from an effect
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, ("no_atk_rg_le", 99), until_of(g, dur))
    elif a == 236:                                        # status 119 TreatSpecifyCard from an effect
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, ("regard", amount), until_of(g, dur))
    elif a == 391:                                        # FightActAbilityActivate (0x1402f9a20): the ability select mode
        chosen_ab = f.ctx.get("chosen_ability")           # 44 chose (target 0x8A = sub_14014cb30) is activated without
        if chosen_ab is not None and chosen_ab[0] in g.inst:   # paying its cost
            card_, idx = chosen_ab
            ab2 = g.ability_of(g.inst[card_].cid, idx)
            if ab2 is not None:
                f2 = Frame(ab2, f.owner, card_, g.inst[card_].cid, "act")
                f2.prepaid = True
                g.frames.insert(max(0, len(g.frames) - 1), f2)   # resolves right after this ability
                g.log(f"    {name}: activates {g.name(card_)} #{idx} without paying its cost", frame=f)
    elif a == 241:                                        # FightActPutLock: the chosen card goes to the chosen RC as a
        for x in ts:                                      # locked card (no placement events)
            if isinstance(x, tuple) and len(x) == 2 and x[1] in RCS and isinstance(x[0], int) and x[0] in g.inst:
                old = g.p[g.inst[x[0]].owner].circles[x[1]]
                if old is not None:
                    g.retire(old)
                g.move(x[0], "circle", x[1])
                g.inst[x[0]].locked = True
                g.inst[x[0]].face_down = True
                g._cc = None
    elif a in (454, 561):                                 # mod engine statuses on the targets: 454 = EB cost of its own AUTO
        for u in _units(ts):                              # abilities - amount (dzbt10_e3.c), 561 = the next discard cost
            if u in g.inst:                               # of its ability - amount (lbt02_e3.c)
                g.add_status(u, ("auto_eb_minus" if a == 454 else "discard_minus", amount or 1), until_of(g, dur))
    elif a == 570:                                        # mod engine status 538 (lbt02): trigger power + amount for race
        me.effects.append(["trigger_power_race", (amount, e.get("amount2", 0)), until_of(g, dur)])   # amount2
    elif a == 443:                                        # markers.c: remove up to `amount` Bomb markers from your
        circles = [c for c in RCS if BOMB_ID in g.p[1 - f.owner].markers.get(c, ())][:amount or 1]   # opponent's circles
        g.remove_bombs(1 - f.owner, circles)
    elif a == 444:                                        # markers.c: remove this Bomb. The Bomb is not a card in vgsim:
        pass                                              # Game.call / the end phase remove it where its AUTO would
    elif a in (62, 376):                                  # status 32 CannotMoveOtherRearguard / 207 CannotMoveOtherCircle on the
        for u in _units(ts):                              # targets (376 as a timed effect: Super DZ-TB01/008 #0, 2026-11-14)
            if u in g.inst:
                g.add_status(u, "unmovable", until_of(g, dur))
    elif a == 341:                                        # status 187 EnableGBreak: the targets' Generation Break rows are
        for u in _units(ts):                              # active whatever the number of face-up G units (Game._gates_ok)
            if u in g.inst:
                g.add_status(u, "gbreak_on", until_of(g, dur))
    elif a == 99:                                         # status 12 Grade: grade +`amount` for the duration (card_grade
        for u in _units(ts):                              # 0x140116e30 adds status_sum(12); retail D-BT04/100 #0, D-LBT01/032)
            if u in g.inst:
                g.add_status(u, f"grade+{amount}", until_of(g, dur))
    elif a == 205:                                        # status 12 Grade: its grade becomes `amount` for the duration
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, f"grade={amount}", until_of(g, dur))
    elif a == 42:                                         # dispatcher case 42 (0x1402f559b): effect_put_deck flags 0, 1, 0, 1 =
        cards = [u for u in _units(ts) if u in g.inst and _deck_ok(g, f, u)]   # 41's deck bottom + 40's reveal flag (+0x28)
        reveal_results(g, cards)                          # (inferred from the flags, gfix-engine-3 2026-11-21)
        for u in cards:
            g.move(u, "deck_bottom")
            moved.append(u)
            f.results.append((RES_TO_DECK, u))
    elif a == 40:                                         # FightActReturnDeck (0x1402ffb40 flags 1, 1, 0, 1): revealed, then
        cards = [u for u in _units(ts) if u in g.inst and _deck_ok(g, f, u)]   # to the top of the deck (the flags are not
        #                                                 read one by one); 961 / 594 (gc1.c effect_put_deck detour)
        reveal_results(g, cards)
        for u in cards:
            g.move(u, "deck_top")
            moved.append(u)
            f.results.append((RES_TO_DECK, u))
    elif a == 97:                                         # FightActSoulCharge, amount2 per `amount` cards in your Prison
        n = (len(me.prison) // max(1, amount)) * (e.get("amount2", 0) or 1)   # (per_x 0x1402f695b: query zone 0x23)
        g.log(f"    {name}: Soul Charge {g.soul_charge(f.owner, n)}", frame=f)
    elif a in PER_RESULT:                                 # status Power per `amount` of this ability's results of one act
        t_ = PER_RESULT[a]                                # type (per_x second switch 0x1402f7758: a record {player, type}
        n = len(_units(f.sel[0])) if t_ is None else sum(1 for rt, _u in f.results if rt == t_)   # over the ability
        n //= max(1, amount)                              # store); 104 = the cards select 0 chose (sub_14014cb40)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", e.get("amount2", 0) * n, until_of(g, dur))
        g.log(f"    {name}: power {e.get('amount2', 0) * n:+} ({n} counted)", frame=f)
    elif a == 169:                                        # FightActScout: the targets go to your scout zone (position 25,
        for u in _units(ts):                              # zone high 0x3D); history 92 Scout; event 141 per card
            if u in g.inst:
                g.scout(f.owner, u)
                moved.append(u)
        g.log(f"    {name}: scouts {', '.join(g.name(u) for u in moved) or 'nothing'}", frame=f)
    elif a == 115:                                        # FightActAbilityEquipment: arm the chosen arms orders
        for u in _units(ts):
            if u in g.inst:
                g.arm(u, f.owner)
    elif a == 458:                                        # mod engine status 504 (an AUTO / ACT gives it)
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, "vg_triggers", until_of(g, dur))
    elif a == 143:                                        # FightActSing (0x1400f4d88): each chosen Song gets a Singing
        for u in _units(ts):                              # record (history 17) and event 115 "this Song is sung"; the
            if u in g.inst:                               # Song's own row turns it face down (action 142)
                g.hist(g.inst[u].owner, 17, u)
                g.log(f"    {name}: sings {g.name(u)}", frame=f)
                g.fire(115, u)
    elif a == 492:                                        # mod engine (dzbt11_e2.c): the game's event 163 for each target in
        for u in _units(ts):                              # its owner's order zone (its "put into your order zone" AUTOs)
            if u in g.inst and g.zone_of(u) == "order_zone":
                g.fire(163, u)
    elif a in (360, 430):                                 # statuses 199 Malwyrm (condition 298) / mod engine 494 [Mental
        for u in _units(ts):                              # Pollution] (conditions 1020 / 1021, filter 100)
            if u in g.inst:
                g.add_status(u, "malwyrm" if a == 360 else "mp", until_of(g, dur))
                if a == 430 and g.tp == g.inst[u].owner:
                    g.fire(470, u)                        # mod engine: this unit became [Mental Pollution] during your turn
    elif a == 379:                                        # status 208 Hollow (FightActAppendAdditional 0x14032b0c1:
        for u in _units(ts):                              # kind 0xd0 fires 410, + 411 outside the battle phase)
            if u in g.inst:
                g.add_status(u, "hollow", until_of(g, dur))
                f.results.append((RES_APPEND, u))
                g.fire(410, u, fsub=f.holder)
                if g.phase not in ("battle", "battle_start"):
                    g.fire(411, u, fsub=f.holder)
        g.log(f"    {name}: hollowed", frame=f)
    elif a == 254:                                        # status 128 AllBattleVCAndSelectRCUnit (retail D-BT11/002): when
        for u in _units(ts):                              # it attacks the vanguard it also battles `amount` opponent RCs
            if u in g.inst:                               # (Engine._do_attack; 2026-11-18 G-FC01/005)
                g.add_status(u, ("vc_and_rcs", amount or 1), until_of(g, dur))
    elif a == 119:                                        # status 59 CannotNormalCall: the exe reads it on the called card's
        if (e.get("target", 0) >> 16) == 0x26:            # own status list only (0x14011cf65), so a player card target does
            g.log(f"    {name}: status 59 on a player card (no effect: the exe reads it on the called card)", frame=f)
        else:                                             # nothing (gfix-engine-3 2026-11-21, G-TCB02/002 0.1.11)
            for u in _units(ts):
                if u in g.inst:
                    g.add_status(u, "no_normal_call", until_of(g, dur))
    elif a in _engine().UNIT_STATUS_ACTIONS:              # unit statuses 26 / 52 / 58 for the duration
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, _engine().UNIT_STATUS_ACTIONS[a], until_of(g, dur))
    elif a == 157 and (e.get("target", 0) >> 16) != 0x26:   # status 77 NextDecreasePayCB on a card: the next CB paid for
        for u in _units(ts):                              # that card's abilities costs `amount` less (cb_minus)
            if u in g.inst:
                for _ in range(amount or 1):
                    g.add_status(u, "next_cb_minus", until_of(g, dur))
    elif a == 281 and f.kind != "cont":                   # "cannot call grade `amount` from hand to GC" as an AUTO / ACT effect
        side = g.p[1 - f.owner] if (e.get("target", 0) & 0xFFFF) in OPP_LOWS else me   # (Super-mod-made G-BT01 rows: 009 /
        side.effects.append(["no_gc_grades", (amount,), until_of(g, dur)])            # 019 / 040, until end of that battle;
        g.log(f"    {name}: no grade {amount} to GC for {g.pname(g.p.index(side))}", frame=f)   # retail only has the CONT)
    elif a == 101:                                        # "cannot call cards with the same grade as the chosen units from
        side = g.p[1 - f.owner] if (e.get("target", 0) & 0xFFFF) in OPP_LOWS else me   # hand to GC" (D-BT03/024, G-BT05/040)
        grades = tuple(sorted({g.grade(u) for u in _units(f.sel[0]) if u in g.inst}))   # shortcut: select 0's grades read at the
        side.effects.append(["no_gc_grades", grades, until_of(g, dur)])               # effect (exe read point not RE'd)
        g.log(f"    {name}: no grade {list(grades)} to GC for {g.pname(g.p.index(side))}", frame=f)
    elif a in _engine().PLAYER_STATUS_ACTIONS:            # player statuses (engine.PLAYER_STATUS_ACTIONS)
        side = g.p[1 - f.owner] if (e.get("target", 0) & 0xFFFF) in OPP_LOWS else me
        side.effects.append([_engine().PLAYER_STATUS_ACTIONS[a],
                             (amount, e.get("replace", 0), e.get("replace_value", 0)), until_of(g, dur)])
    elif a == 123:                                        # status 9 PlayOrder: you can play `amount` more orders this turn
        me.effects.append(["play_order", (amount or 1, 0, 0), until_of(g, dur)])   # (each activation adds; _order_ok)
    elif a == 0:                                          # the dispatcher has no case 0: an empty effect row
        pass
    elif a == 308:                                        # status 166 LostThisAbility: this ability cannot be used for
        me.effects.append(["lost_ability", (f.cid, f.ab.index), until_of(g, dur)])   # the duration (0x1400abf8f)
        g.log(f"    {name}: loses this ability", frame=f)
    elif a == 297:                                        # status 161 (guard confirm 0x14016bfc1): calls from hand to GC
        side = g.p[1 - f.owner] if (e.get("target", 0) & 0xFFFF) in OPP_LOWS else me   # without a Sentinel: N or more
        side.effects.append(["guard_diff", amount, until_of(g, dur)])                 # cards of N or more grades
    elif a == 490:                                        # ours, status 510 (README): read by Game.call
        me.effects.append(["prison_call_silent", 0, until_of(g, dur)])
    elif a == 46:                                         # player status 22 GuardianCallLowerLimit (low 0xE: opponent)
        side = g.p[1 - f.owner] if (e.get("target", 0) & 0xFFFF) in OPP_LOWS else me
        side.effects.append(["guard_min", amount, until_of(g, dur)])
    elif a == 168:                                        # status 1 Power: "its power increases or decreases to N"
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", amount - g.power(u, battle_bonus=False), until_of(g, dur))
        g.log(f"    {name}: power becomes {amount}", frame=f)
    elif a == 282:                                        # status_amount_adjust 0x140302752 (per target, the case of
        to = g.power(f.holder, battle_bonus=False) if f.holder in g.inst else 0   # 168): the status value (per_x case
        for u in _units(ts):                              # of 32 = this card's power) - the target's power
            if u in g.inst:
                g.add_mod(u, "power", to - g.power(u, battle_bonus=False), until_of(g, dur))
        g.log(f"    {name}: power becomes {to} (this unit's)", frame=f)
    elif a == 381:                                        # per_x second switch case 381 (0x1402f8a0c): + the ORIGINAL power
        n = sum(g.card(u).power for rt, u in f.results    # of every card of this ability's results of type 8 (retired;
                if rt == RES_RETIRE and u is not None and u in g.inst)   # flag 0x20 = by its cost, not filtered here)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", n, until_of(g, dur))
        g.log(f"    {name}: power +{n} (original power of the retired cards)", frame=f)
    elif a == 302:                                        # per_x case 0x1402f6849 like 381: + the ORIGINAL power of every card
        n = sum(g.card(u).power for rt, u in f.results    # this ability CALLED (G-BT04/038 Machining Scorpion mk II, inferred
                if rt == RES_CALL and u is not None and u in g.inst)   # from its text, 2026-11-14)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", n, until_of(g, dur))
        g.log(f"    {name}: power +{n} (original power of the called cards)", frame=f)
    elif a == 321:                                        # status_amount_adjust 0x140302645 (per target): card_grade(the
        for u in _units(ts):                              # target) / amount * amount2
            if u in g.inst:
                g.add_mod(u, "power", g.grade(u) // max(1, amount) * e.get("amount2", 0), until_of(g, dur))
        g.log(f"    {name}: power +{e.get('amount2', 0)} per {max(1, amount)} grade(s) of the unit", frame=f)
    elif a == 203:                                        # status 103 ChangeBasePower: the original power becomes N
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "base_power", amount, until_of(g, dur))
        g.log(f"    {name}: original power becomes {amount}", frame=f)
    elif a == 1992 and _gf_piece(_gf_mod().VALEOS_LOCK_MARK):
        for u in _units(ts):
            if u in g.inst:
                g.add_status(u, "power_lock", until_of(g, dur))
        g.log(f"    {name}: power locked -> {', '.join(g.name(u) for u in _units(ts)) or 'nothing'}", frame=f)
    elif a in (187, 188):                                 # statuses 2 Critical / 6 Drive: "increase or decrease its
        stat = "crit" if a == 187 else "drive"            # critical / drive to N"
        for u in _units(ts):
            if u in g.inst:
                cur = g.crit(u) if a == 187 else g.drive(u)
                g.add_mod(u, stat, amount - cur, until_of(g, dur))
        g.log(f"    {name}: {stat} becomes {amount}", frame=f)
    elif a == 240:                                        # status 1 Power: + amount2 per `amount` grades of the last card
        sel = [u for u in _units(f.sel[0]) if u in g.inst]   # of select 0 (per_x 0x1402f7a5a: the list's last record
        n = g.grade(sel[-1]) // max(1, amount) if sel else 0   # +0x2c)
        for u in _units(ts):
            if u in g.inst:
                g.add_mod(u, "power", e.get("amount2", 0) * n, until_of(g, dur))
        g.log(f"    {name}: power {e.get('amount2', 0) * n:+} ({n})", frame=f)
    elif a == 24:                                         # FightActImprison: the targets into your Prison
        for u in _units(ts):
            if u in g.inst and g.imprison(u, f.owner):
                moved.append(u)
    elif a == 81:                                         # FightActAppendDressOwner: the targets become this unit's
        if g.pos_of(f.holder) in RCS:                     # originalDress (event 154 each)
            for u in _units(ts):
                if u in g.inst and g.make_dress(u, f.holder):
                    moved.append(u)
    elif a == 66:                                         # FightActAbilityOverDress by an effect: the target card
        for u in _units(ts):                              # overDresses / XoverDresses (its keyword 2 / 12 row decides
            if u in g.inst and g.card(u).is_unit:         # on what; the strongest choice); Arms targets: not mirrored
                opts = g.dress_moves(f.owner, u)
                if opts:
                    m = max(opts, key=lambda m: sum(g.power(t) for t in ([m[2]] if m[0] == "overdress" else m[2])))
                    g.overdress(f.owner, u, [m[2]] if m[0] == "overdress" else list(m[2]),
                                xover=m[0] == "xoverdress")
    elif a in (84, 149):                                  # FightActPutOrderZone (149: sub_1402feee0 with r9b = 1): the targets into your order zone
        if e.get("target", 0) >> 16 == 0x28 and e.get("target_filter") == 1 and e.get("target_filter_value") in g.db:
            ts = [g.make_token(e["target_filter_value"], f.owner)]   # target 0x280001 + a card id = a token of the
            #   fight's token pool (zone 21, fight_token_rows) into the order zone: 9 rows (DZ-BT05/082 Tiglatt's Destined
            #   Timepiece, DZ-BT04/088 X-ceed, DZ-BT13/125 Rancor Chain); vgsim made none until 2026-12-02 (replays
            #   20261201-164137 #13 / 171055 #18: the game used the token's ACT). shortcut: the pool's count is not kept
        for u in _units(ts):                              # (the act fires the order-zone events, Game.move)
            if u in g.inst and g.zone_of(u) != "order_zone":
                if g.zone_of(u) == "damage":
                    f.ctx.setdefault("oz_from_damage", []).append(u)   # condition 1200 (lbt02_e5.c)
                g.move(u, "order_zone")
                moved.append(u)
        g.log(f"    {name}: into the order zone {', '.join(g.name(u) for u in moved) or 'nothing'}", frame=f)
    elif a == 6:                                          # FightActCounterCharge: the chosen damage cards face up
        for u in _units(ts):
            if u in g.inst and g.inst[u].zone == "damage" and g.inst[u].face_down:
                g.inst[u].face_down = False
                g.result(0x2E, u)
                g.hist(g.inst[u].owner, 37, u)            # CounterCharge
        g.log(f"    {name}: Counter Charge {len(_units(ts))}", frame=f)
    elif a == 275:                                        # status 145 UnisonDress = the {i:35} state (card_state_35
        for u in _units(ts):                              # 0x1401193f0), read by conditions 193 / 194
            if u in g.inst:
                g.add_status(u, "unison_dress", until_of(g, dur))
    elif a == 77:                                         # player status 44 CannotRide: you cannot ride cards that pass
        if "player" in ts:                                # the effect's (replace, replace_value) pair for the duration
            me.effects.append(["cannot_ride", (e.get("replace", 0), e.get("replace_value", 0)), until_of(g, dur)])
    elif a in (16, 218):                                  # player statuses 10 FinalRush / 111 FinalBurst ("you are in
        if "player" in ts:                                # Final Rush"; target 0x260001 = you), read by condition 4
            me.effects.append(["final_rush" if a == 16 else "final_burst", 0, until_of(g, dur)])
            if a == 218:                                  # status_append 0x14032ae90: status 111 fires 217 then 253,
                g.fire(217, f.holder, player=f.owner)     # status 10 fires 253 (to the status owner, the event card
            g.fire(253, f.holder, player=f.owner)         # is the effect's source)
            g.log(f"    {name}: {'Final Rush' if a == 16 else 'Final Burst'}", frame=f)
    elif a in (19, 70):                                   # statuses 13 GetBoost / 38 GetIntercept (the action -> status
        for u in _units(ts):                              # table 0x140802920): the unit gets the skill for the duration
            if u in g.inst:
                g.add_status(u, "get_boost" if a == 19 else "get_intercept", until_of(g, dur))
    elif a == 450:                                        # ours, status 498: amount = a circle position (dynamic 137 =
        for x in f.sel[0]:                                # the circle select 0 chose)
            if isinstance(x, tuple) and x[0] == "circle":
                for u in _units(ts):
                    g.add_status(u, ("also_rc", x[1]), until_of(g, dur))
    elif a == 501:                                        # ours, status 513 on the targets (Game._also_battled)
        for u in _units(ts):
            g.add_status(u, "also_battled", until_of(g, dur))
    elif a == 71:
        for u in _units(ts):
            g.add_status(u, "cant_intercept", until_of(g, dur))
            g.log(f"    {name}: {g.name(u)} cannot intercept", frame=f)
    elif a == 105:                                        # return to the deck (shuffled by the next effect)
        for u in [x for x in _units(ts) if _deck_ok(g, f, x)]:   # 961 / 594 (gc1.c effect_put_deck detour)
            g.move(u, "deck_top")
            moved.append(u)
            f.results.append((RES_TO_DECK, u))
    elif a == 114:                                        # +amount2 power for each card paid for the cost
        n = len(f.paid)
        for u in _units(ts):
            g.add_mod(u, "power", (e.get("amount2", 0) or 5000) * n * max(1, amount), until_of(g, dur))
        g.log(f"    {name}: +{(e.get('amount2', 0) or 5000) * n} power ({n} paid)", frame=f)
    elif a == 128:                                        # turn a damage card face up
        for u in _units(ts):
            g.inst[u].face_down = False
    elif a in (192, 193):                                 # an order card as a unit (Game.card)
        for u in _units(ts):
            if u in g.inst:
                over = dict(g.inst[u].as_unit[0]) if g.inst[u].as_unit else {}
                over.update({"power": e.get("amount", 0)} if a == 192 else {"type": cdb.T_UNIT})
                g.inst[u].as_unit = [over, until_of(g, dur), False]
    elif a == 361:                                        # status 1 Power + the original power (sub_1401163a0) of every
        add = sum(g.card(u).power for t, u in f.results if t == RES_CALL and u in g.inst)   # card this ability called
        for u in _units(ts):                              # (per_x second switch 0x1402f8878: result type 3)
            if u in g.inst:
                g.add_mod(u, "power", add, until_of(g, dur))
    elif a == 132 or a == 167 or a == 286:                # ride (132 as stand, 167 as rest; 286: on the opponent's VC)
        for u in _units(ts)[-1:]:
            g.ride_effect(u, 1 - f.owner if a == 286 else g.inst[u].owner, rest=(a == 167))   # the card's owner rides
            #                                                                         (BT03/001: the opponent's soul)
            f.ctx["rode"] = True
            f.ctx["rode_unit"] = u                        # (target high 0x3B)
            f.results.append((0x18, u))                   # result type 0x18 Ride (condition 148 "this ability rode")
    elif a == 135:                                        # this unit gets the power of the chosen unit
        src = [u for u in _units(f.sel[0])]
        if src:
            amt = g.power(src[0], battle_bonus=False)
            for u in _units(ts):
                g.add_mod(u, "power", amt, until_of(g, dur))
    elif a == 137:                                        # top card(s) of the deck into the damage zone
        for u in _units(ts):
            g.move(u, "damage")
            f.results.append((RES_PUT_DAMAGE, u))         # gc1.c 1084 (test build): store kind 950 per card
            g.log(f"    {name}: {g.name(u)} into the damage zone (damage {len(me.damage)})", frame=f)
    elif a == 208:                                        # activate persona ride
        if g.pstatus(f.owner, "no_persona_by_ability") is None or g.pos_of(f.holder) == "VC":   # status 123 (action 245):
            g.persona_ride(f.owner, by_effect=True)       # not by other cards' abilities
    elif a == 209:                                        # power increases by the retired token's power
        pw = [p for u, p in f.ctx.get("paid_power", {}).items()
              if f.ctx.get("paid_cid", {}).get(u) == e.get("replace_value")]
        for u in _units(ts):
            g.add_mod(u, "power", sum(pw), until_of(g, dur))
    elif a == 221:                                        # put a Dragontree marker
        for x in ts:
            if isinstance(x, tuple) and x[0] == "circle":
                side, mcid = f.ctx.get("marker", (f.owner, 4401))
                g.p[side].markers.setdefault(x[1], []).append(mcid)
                g._cc = None
                g.log(f"    {name}: {g.db[mcid].name if mcid in g.db else 'Dragontree'} marker on {g.pname(side)}'s {x[1]}", frame=f)
    elif a == 242:                                        # lock
        for u in _units(ts):
            if g.pos_of(u) is not None and not g.inst[u].locked:
                g.lock(u, by=f.owner)
    elif a == 287:
        me.no_persona_turn = g.turn
    elif a == 289:                                        # Energy Charge
        g.energy_charge(f.owner, amount)
    elif a == 8:                                          # reveal (the top N of the deck, or this card)
        rev = [u for u in _units(ts) if u in g.inst]
        f.ctx["revealed"] = list(f.ctx.get("revealed", [])) + rev
        f.ctx.setdefault("revealed_at", {}).update({u: g.zone_of(u) for u in rev})
        reveal_results(g, rev)
        g.log(f"    {name}: reveals {', '.join(g.name(u) for u in rev) or 'nothing'}", frame=f)
    elif a == 17:                                         # {STAND}
        for u in _units(ts):
            if g.zone_of(u) == "legion":                  # the mate stands = both stand (engine card_stand, CR 6.4.4)
                u = g.vg(g.inst[u].owner)
            if u is not None and g.pos_of(u) is not None and g.inst[u].rested:
                g.stand(u, by=f.owner)
                g.log(f"    {name}: stands {g.name(u)}", frame=f)
    elif a == 20:                                         # put into the drop zone (a unit on the field: retired)
        for u in _units(ts):
            if g.zone_of(u) in ("circle", "gc"):
                g.retire(u, by=f.owner)
                f.results.append((RES_RETIRE, u))         # FightActRetreat (FightActPutDrop for the other cards)
            elif g.zone_of(u) != "drop":
                g.move(u, "drop")
                f.results.append((4, u))                  # FightActPutDrop: store type 4 (per_x 224 / 51, condition 1080)
            moved.append(u)
        g.log(f"    {name}: {', '.join(g.name(u) for u in moved) or 'nothing'} -> drop", frame=f)
    elif a == 1968 and g_test():                           # gunits.c GU_STRIDE_EFFECT (2026-11-27): the chosen G zone card
        for u in [x for x in _units(ts) if x in g.inst and g.zone_of(x) == "gzone"][:1]:   # strides (FightActStride built as the
            g.stride(f.owner, u)                          # Stride step builds it; no cost, no Stride step)
    elif a == 1948 and (g_test() or engine_at_least(200)):             # gunits.c (10.6.200 / add-on vt49): the chosen card is the G unit's heart
        for u in [x for x in _units(ts) if x in g.inst][:1]:   # (Stride onto Legion, the hidden row g_grants.legion_heart_row);
            pl_ = g.p[g.inst[u].owner]                    # a CPU player (g.cpu_players) keeps the rule pick
            vg_ = pl_.circles.get("VC")
            if g.inst[u].owner in getattr(g, "cpu_players", ()) or vg_ is None or u not in pl_.heart or g.inst[u].pos != vg_:
                continue
            pl_.heart_pick = u
            g._cc = None
            g.log(f"    {name}: {g.name(u)} is the heart of {g.name(vg_)}", frame=f)
    elif a == 26:                                         # deal N damage to the chosen vanguard (a damage check each)
        for u in _units(ts):
            if g.pos_of(u) == "VC":
                n_ = amount or 1
                g.p[g.inst[u].owner].vanguard_damage += n_
                g.log(f"    {name}: deals {n_} damage to {g.name(u)}", frame=f)
                # the exe only adds to the pending damage here (card+0x28, case 0x1402f5463); the checks come after the
                # step's other effects, so DZ-BT04/002 Aelquilibra's "-10000 for this damage check" (the NEXT effect) is on
                f.ctx.setdefault("pending_damage", []).append(g.inst[u].owner)
    elif a == 28:                                         # return to hand
        for u in _units(ts):
            if g.zone_of(u) != "hand":
                if g.pos_of(u) is not None:               # history 0x11: the card zone low 0x77 reads (writer INFERRED
                    g.p[g.inst[u].owner].history.append((HIST_0x11, g.inst[u].cid))   # from Alden D-BT13/011 #1)
                if g.zone_of(u) == "soul":
                    g.result(0xD, u)                      # FightActReturnHand 0x1400f3c15: previous position 10 (soul)
                g.result(0x11, u)                         # 0x1400f3dc8: every card it returns
                g.move(u, "hand")
                moved.append(u)
        g.log(f"    {name}: {', '.join(g.name(u) for u in moved) or 'nothing'} -> hand", frame=f)
    elif a == 29:                                         # call as {REST} to separate RCs (circles: open ones first)
        with _CallBatch(g):                                  # one FightActCall: its placed events fire after every card is placed
            for x in ts:
                if isinstance(x, int):                        # 2026-12-10 (Kaleb TD02/010, DZ-BT05/022#0): the circle the step's
                    x = next((y for k in (0, 1, 2) for y in f.sel[k]   # call select (mode 2, its place rule: 7 = back row)
                              if isinstance(y, tuple) and y[0] == x), x)   # chose, as action 4; else open ones first
                chosen = x[1] if isinstance(x, tuple) and len(x) == 2 and x[1] in RCS else None
                u = x[0] if isinstance(x, tuple) else x
                if isinstance(u, tuple) or u not in g.inst or g.zone_of(u) == "circle":
                    continue
                pl = g.p[g.inst[u].owner]
                free = [c for c in RCS if pl.circles[c] is None] or \
                    [c for c in RCS if not g.inst[pl.circles[c]].locked and pl.circles[c] not in f.called]
                if chosen is not None and (pl.circles[chosen] is None or not g.inst[pl.circles[chosen]].locked):
                    free = [chosen]
                if not free:
                    break
                g.call(u, free[0], by=f)
                g.inst[u].rested = True
                f.called.append(u)
                f.results.append((RES_CALL, u))
    elif a == 49:                                         # bind: the top N of the deck (face up), or the target cards
        if e.get("target", 0) >> 16 == 0x19:             # (0x1b chosen, 0x210000 this unit, 0xe000e all the
            us = list(reversed(me.deck[max(0, len(me.deck) - top_n(g, f, e, amount or 1)):]))   # opponent's rear-guards: EB03/007)
        else:
            us = [u for u in _units(ts) if g.zone_of(u) != "bind"]
        us = [u for u in us if not _no_bind(g, f.owner, u)]   # action 672: they stay in the drop
        g_home = not _gf_piece(_gf_mod().GZONE_BIND_MARK)   # gc1.c 2026-12-08: card_valid_in_zone lets a G-home card into the bind zone
        for u in us:
            if g_home and u in g.inst and g.inst[u].zone == "gzone" and g.card(u).type == cdb.T_G:
                g.inst[u].face_down = False               # exe (user game 2026-12-08, vt129): "bound" logged, the card went home face up
                continue                                  # shortcut: only G units in the G zone, as for 164 above
            g.move(u, "bind")
            f.ctx.setdefault("bound", []).append(u)
            g.bound_by.setdefault(bind_owner(g, f), []).append(u)
            f.results.append((0x14, u))                   # FightActBind result (type 0x14, condition 133 counts it)
            moved.append(u)
        g.log(f"    {name}: binds {', '.join(g.name(u) for u in moved) or 'nothing'}", frame=f)
    elif a == 73:                                         # your opponent cannot call cards from hand to GC
        if g.battle is not None:
            g.battle.no_gc_call = True
        g.log(f"    {name}: the opponent cannot call to (GC) this battle", frame=f)
    elif a == 75:                                         # move this unit to the chosen open RC
        dest = [x[1] for x in f.sel[0] if isinstance(x, tuple) and x[0] in ("circle", f.holder)]   # mode 7 over zone
        #   0x210000 (this card) goes through the zone branch, which stores (card, circle) (BT14/037, 2026-11-09)
        if dest and g.pos_of(f.holder) in RCS and g.p[f.owner].circles[dest[0]] is None:
            g.relocate(f.holder, dest[0])
            g.log(f"    {name}: moves to {dest[0]}", frame=f)
    elif a == 94:                                         # {REST}
        for u in _units(ts):
            if g.pos_of(u) is not None:
                g.inst[u].rested = True
                g.rest_events(u)
                g.log(f"    {name}: rests {g.name(u)}", frame=f)
    elif a == 136:                                        # call the matching revealed cards to (GC) at {REST}
        b = g.battle
        tgt = b.targets[0][1] if b and b.targets else None
        for u in _units(ts):
            if g.zone_of(u) in ("deck", "looked") and g.card(u).is_unit and b is not None:
                g.move(u, "gc")
                b.guard_of[u] = tgt
                moved.append(u)
                f.results.append((RES_CALL, u))
                f.called.append(u)                        # target 0x1F0000 (call result type 3, as FightActCall)
        g.log(f"    {name}: calls {', '.join(g.name(u) for u in moved) or 'nothing'} to (GC)", frame=f)
    elif a == 299:                                        # FightActCallGuardian (dispatcher case 0x1402f606c): the targets
        b = g.battle                                      # are called to (GC) at rest and guard the attacked unit
        for u in _units(ts):
            if b is None or not b.targets or u not in g.inst or g.inst[u].zone == "gc":
                continue
            g.move(u, "gc")
            b.guard_of[u] = b.targets[0][1]
            moved.append(u)
            f.results.append((RES_CALL, u))
            f.called.append(u)                            # target 0x1F0000 (call result type 3, as FightActCall)
            g.fire(6, u)
            if g.inst[u].owner == f.owner:
                g.fire(428, u)                            # 0x1403160fd: the act's player owns the card
        g.log(f"    {name}: calls {', '.join(g.name(u) for u in moved) or 'nothing'} to (GC)", frame=f)
    elif a == 1946 and g_test():                           # gc1.c (test build, 2026-11-19): the FIRST target into its owner's
        for u in _units(ts)[:1]:                          # G zone face up (the game's 207 act, redirected; G-BT06/104)
            if u in g.inst and g.inst[u].zone in ("circle", "soul"):   # soul: G-BT14/001 Neon Gyze (INFERRED: RemoveCard from the soul)
                g.move(u, "gzone")
                g.inst[u].face_down = False
                g.gz_gunits.add(u)                        # 'regarded as a G unit' for Generation Break
                g.log(f"    {name}: {g.name(u)} is put into the G zone face up", frame=f)
                g.fire(1967, u)                           # gc1.c g-gaps-9: this card is put into the G zone face up
    elif a == 1957 and g_test():                           # gc1.c gfix E3 (2026-11-21): the targets are turned face down
        for u in [x for x in (ts or []) if x in g.inst]:  # (card_set_face_down 0x1401196d0; a face-up G zone card stops
            g.inst[u].face_down = True                    # counting for Generation Break; a damage card: G-BT09/104)
            g.log(f"    {name}: {g.name(u)} is turned face down", frame=f)
    elif a == 207:                                        # FightActUnstride (case 0x1402f5b48). Only the G guardian use is
        for u in _units(ts):                              # modelled: a G unit off the VC goes to the G zone face up (engine
            if u in g.inst and g.card(u).type == 22 and g.pos_of(u) == "VC":   # exe state 0 0x1400f5e95: ePosition 1 (VC)
                g._stride_end(g.inst[u].owner)            # + kind 4 -> the real Unstride (G zone face up, heart = vanguard)
                g.log(f"    {name}: {g.name(u)} unstrides (G zone face up, the heart is the vanguard)", frame=f)
            elif u in g.inst and g.card(u).type == 22:   # part B2 must make the game do this; an RC G unit too: gc1_g207_off_vc
                #                                          = any ePosition but VC (Yasuie G units' end-of-turn row, 2026-12-11)
                g.move(u, "gzone")
                g.log(f"    {name}: {g.name(u)} returns to the G zone face up", frame=f)
                if g_test() and not g.inst[u].face_down:
                    g.fire(1967, u)                       # gc1.c g-gaps-9 (unstride hook): into the G zone face up
    elif a == 176:                                        # FightActMoveGuardian: the rear-guards move to (GC) and guard
        for u in _units(ts):                              # the attacked unit (a move: they keep their effects)
            if g.pos_of(u) in RCS:
                g.move_guardian(u)
                moved.append(u)
        g.log(f"    {name}: moves {', '.join(g.name(u) for u in moved) or 'nothing'} to (GC)", frame=f)
    elif a == 502:                                        # mod engine (dzbt11_e3.c): remember the options picked in this
        f.picked = list(f.options or ([f.option] if f.option is not None else []))   # ability's choice (queues nothing)
    elif a == 195:                                        # status 97 OriginAutoAbilityCostReducedByCB: the target's own
        for u in _units(ts):                              # AUTO abilities cost CB `amount` less (cb_minus)
            if u in g.inst:
                for _ in range(amount or 1):
                    g.add_status(u, "auto_cb_minus", until_of(g, dur))
        g.log(f"    {name}: AUTO costs CB {amount or 1} less", frame=f)
    elif a == 165:                                        # FightActBoost: the targets with "Boost" boost the attacker
        for u in _units(ts):
            if u in g.inst and g.boost_with(u):
                moved.append(u)
        g.log(f"    {name}: boosts with {len(moved)} unit(s)", frame=f)
    elif a == 142:                                        # FightActFaceChange: the targets turn over (face up <-> down)
        for u in _units(ts):
            if u in g.inst:
                g.inst[u].face_down = not g.inst[u].face_down
                moved.append(u)
        g.log(f"    {name}: turns over {len(moved)} card(s)", frame=f)
    elif a == 263:                                        # FightActAttach (attach_effect): the targets attach to this unit
        for u in _units(ts):
            if u in g.inst and g.attach(u, f.holder):
                moved.append(u)
    elif a == 264:                                        # FightActUnattach: the attached units to the chosen / an open RC
        for x in ts:                                      # as {STAND} (unattach_update 0x1400e2ff0)
            u, pos = (x if isinstance(x, tuple) else (x, None))
            if isinstance(u, int) and engine_at_least(138) and g.break_mate(u):   # bt17.c: a mate noted by action 908 goes to the
                moved.append(u)                           # DROP zone through the same act (unattach_dest_cb), at once
                continue
            if isinstance(u, int) and u in g.inst and g.detach(u, pos if pos in RCS else None, rest=False):
                moved.append(u)
    elif a in (37, 38):                                   # statuses 1 Power / 2 Critical: multiplied by `amount` ("double
        stat = "power" if a == 37 else "crit"             # the power and critical")
        for u in _units(ts):
            if u in g.inst:
                cur = g.power(u, battle_bonus=False) if a == 37 else g.crit(u)
                g.add_mod(u, stat, cur * ((amount or 2) - 1), until_of(g, dur))
        g.log(f"    {name}: {stat} x{amount or 2}", frame=f)
    elif a == 164:                                        # FightActRemoval: the targets are removed from the game
        g_home = not _gf_piece(_gf_mod().ZEROTH_OUT_MARK)   # gc1.c 2026-12-07: G units really go out (card_valid_in_zone detour)
        for u in _units(ts):
            if g_home and u in g.inst and g.inst[u].zone == "gzone" and g.card(u).type == cdb.T_G:
                g.inst[u].face_down = False               # exe (user game 2026-12-07 + RE): AppendCard to ePosition 15 asks
                continue                                  # card_valid_in_zone, false for a G-deck card off a circle -> its home
                #                                           (G zone), flags 0x17 = face up. shortcut: only G units in the G zone
            if u in g.inst:
                g.move(u, "removed")
                moved.append(u)
        g.log(f"    {name}: removes {len(moved)} card(s) from the game", frame=f)
    elif a == 182:                                        # FightActExchange: this unit and the target exchange circles
        us = [u for u in _units(ts) if g.pos_of(u) in RCS]
        pair = us[:2] if len(us) >= 2 else ([f.holder] + us[:1] if g.pos_of(f.holder) in RCS else [])
        if len(pair) == 2 and pair[0] != pair[1]:
            g.swap_units(pair[0], pair[1])
            g.log(f"    {name}: exchanges {g.name(pair[0])} and {g.name(pair[1])}", frame=f)
    elif a == 138:                                        # exchange the positions of the two chosen rear-guards
        us = [u for u in _units(f.sel[0]) if g.pos_of(u) in RCS]
        if len(us) == 2:
            g.swap_units(us[0], us[1])
            g.log(f"    {name}: exchanges {g.name(us[0])} and {g.name(us[1])}", frame=f)
    elif a == 146:                                        # cannot {STAND} during its owner's next stand phase
        for u in _units(ts):
            g.add_status(u, "no_stand", g.turn + 1)
            g.log(f"    {name}: {g.name(u)} cannot stand next stand phase", frame=f)
    elif a == 243:                                        # bind face down (the chosen card)
        for u in [u for u in _units(ts) if not _no_bind(g, f.owner, u)]:
            g.move(u, "bind")
            g.inst[u].face_down = True
            f.ctx.setdefault("bound", []).append(u)
            g.bound_by.setdefault(bind_owner(g, f), []).append(u)
            moved.append(u)
        g.log(f"    {name}: binds {len(moved)} card(s) face down", frame=f)
    elif a == 247:                                        # unlock (the chosen locked cards)
        for u in _units(ts):
            if g.pos_of(u) is not None and g.inst[u].locked:
                g.unlock(u)                               # g.unlock stores type 0x1E Unlock itself (per_x 249, gc1.c 1085);
                # c3-builder-b 2026-11-26: a 2nd append here counted every unlock twice (G-BT03/002 +6000 per unlocked card)
    elif a == 257:                                        # +amount2 power per matching card in your bind zone
        n = sum(1 for u in me.bind if filter_ok(g, u, e.get("replace", 0), e.get("replace_value", 0)))
        for u in _units(ts):
            g.add_mod(u, "power", (e.get("amount2", 0) or 1000) * n, until_of(g, dur))
        g.log(f"    {name}: +{(e.get('amount2', 0) or 1000) * n} power ({n} in the bind zone)", frame=f)
    elif a == 271:                                        # loses "Restraint" until end of turn
        for u in _units(ts):
            g.add_status(u, "no_restraint", until_of(g, dur))
    elif a == 313:                                        # loses "Twin Drive!!" (drive 1) until end of turn
        for u in _units(ts):
            g.add_status(u, "single_drive", until_of(g, dur))
    elif a == 319:                                        # the top card of the deck face down into the damage zone
        # exe: 319 = 137's FightActPutDamageZone with the face-down flag (0x1402fd2f0 r9=1, move mode 0x25) on the resolved
        # targets (g-gaps-7 2026-11-30); retail only targets the deck top (0x19), other targets go to their OWNER's damage
        tops = list(reversed(me.deck[max(0, len(me.deck) - top_n(g, f, e)):]))
        for u in (tops if (e.get("target", 0) >> 16) in (0, 0x19) else _units(ts)):
            g.move(u, "damage")
            f.results.append((RES_PUT_DAMAGE, u))         # gc1.c 1084 (test build): store kind 950 per card
            g.inst[u].face_down = True
            g.log(f"    {name}: {g.name(u)} face down into the damage zone", frame=f)
    elif a == 440:                                        # mod engine: the targets' "cannot be hit" effects are nullified
        for u in _units(ts):
            g.inst[u].status = [x for x in g.inst[u].status if x[0] != "cant_be_hit"]
    elif a == 441:                                        # mod engine (legion.c): the chosen deck card becomes the mate
        mates = [u for u in _units(f.sel[0]) if u in g.inst and g.zone_of(u) == "deck"]
        if mates and g.vg(f.owner) == f.holder:
            g.legion(f.owner, mates[0])
    elif a == 442:                                        # mod engine: record the Legion for this stay on VC
        me.legion_vg = f.holder
    elif a == 520:                                        # mod engine (declare.c): the chosen card's name is declared
        f.ctx["declare_hide"] = False
        ch = [u for u in _units(f.sel[0]) if u in g.inst]
        if ch:
            f.ctx["declared"] = g.card(ch[0]).name
            g.log(f"    {name}: declares \"{g.card(ch[0]).name}\"", frame=f)
    elif a == 530:                                        # mod engine (bt12_e1.c): repeat from step `amount`
        picked = [u for u in _units(f.sel[0]) if g.pos_of(u) in RCS]
        reps = f.ctx.get("repeats", 0)
        if picked and amount and amount <= f.k and reps < 8:
            f.ctx["repeats"] = reps + 1
            f.ctx["goto"] = amount
    elif our_action(a, 900):                              # mod engine (nounlock.c; 560 until 10.6.89): no unlock in the opponent's next end phase
        op = g.p[1 - f.owner]
        op.keep_locked_turn = g.turn if g.tp != f.owner else g.turn + 1
        g.log(f"    {name}: the opponent's locked cards stay locked in their next end phase", frame=f)
    elif a == 906:                                        # mod engine (bt17.c): the chosen locked cards stay locked in their
        for u in _units(ts):                              # owner's next end phase
            if u in g.inst:
                g.keep_locked_cards[u] = g.turn if g.tp == g.inst[u].owner else g.turn + 1
                g.log(f"    {name}: {g.name(u)} stays locked in its owner's next end phase", frame=f)
    elif a == 908:                                        # mod engine (bt17.c): the opponent's Legion mate leaves to the drop
        if g.p[1 - f.owner].legion:                       # zone in this turn's end phase
            g.break_legion = (1 - f.owner, g.turn)
            g.log(f"    {name}: the opponent's Legion mate leaves in this turn's end phase", frame=f)
    elif a == 907:                                        # mod engine (bt17.c): the opponent's next trigger check this turn
        g.null_check = (1 - f.owner, g.turn)              # has no trigger effect
        g.log(f"    {name}: the opponent's next trigger check has no effect", frame=f)
    elif a == 288 and f.kind != "cont":                   # +N per card of this card's clan in your soul, once (retail ACT
        n = sum(1 for u in me.soul if g.card(u).clan == g.card(f.holder).clan) if f.holder in g.inst else 0   # BT07/005#0)
        for u in _units(ts):
            g.add_mod(u, "power", (e.get("amount2", 0) or 1000) * n, until_of(g, dur))
        g.log(f"    {name}: power +{(e.get('amount2', 0) or 1000) * n} ({n} of its clan in the soul)", frame=f)
    elif a in (14, 21, 52, 58, 160, 178, 179, 280, 56, 80, 268, 269, 270, 281, 288, 315, 334, 359, 382,
               57, 215, 227, 229, 267, 350, 212):
        pass                                              # CONT-only actions: read by Game._cont()
    else:
        g.unknown("action", a, f)
    f.moved_last = moved if moved else f.moved_last
    f.ctx.setdefault("fx", []).append((a, amount, len(ts), len(moved)))
    return True


# ---------------------------------------------------------------- code tables (for the notes and coverage)
# value: (meaning, "known" = from the exe / memories / several rows, "inferred" = from one card's text only)
CONDITIONS = {
    339: ("the number of your RCs with a (Dragontree) marker <cmp> count (0x1402e3c30; the position group 0x10 read as "
          "'with your markers' from the card, not from sub_140120040)", "inferred"),
    348: ("NOT condition 124: the first status this ability gave has a value <cmp> count (0x1402e4621)", "exe"),
    269: ("this card is your vanguard (vanguard_of, 0x1402e4165)", "exe"),
    124: ("the first status this ability gave has a value <cmp> count (sub_1402df980: store record 0x27)", "exe"),
    291: ("no keyword-20 ability was used this fight (fighter +0x9a2c == 0)", "exe"),
    56: ("a card of the selector (none: this card) is {STAND} (0x1402f02e0)", "exe"),
    254: ("the selector's last card (none: this card) is a vanguard (0x1402ee070)", "exe"),
    231: ("this turn your vanguard's ability (source name part 0x4b, fixed in the exe) revealed a card passing the "
          "subject pair (history 0x43, flags 0xd; case 0x1402e8b23)", "exe"),
    257: ("the row's card has NO PutOrderZone record (history 0x2b) this turn (sub_1402f1580 + xor al, 1)", "exe"),
    335: ("you went first (game +0x6a8 == you; condition 1 is the opposite)", "exe"),
    146: ("the query's last card (none: this card) is on a back row circle (sub_1402ed3e0 -> sub_140125fc0)", "exe"),
    241: ("NOT: another card of yours with this card's name was retired from RC this turn (sub_1402e2760, history 6)",
          "exe"),
    223: ("the row's card was NOT put into your order zone this turn (sub_1402f1580: history 0x19 PutSelfOrderZone)", "exe"),
    280: ("the query's last card (none: this card) is boosting an attacker that passes the subject pair (sub_1402ebc90)",
          "exe"),
    0: ("no condition (case 0x1402e346d: true)", "exe"),
    129: ("a card this ability put into soul has name part 13 (sub_1402df550: type 0xe, record_has_name)", "exe"),
    130: ("a card this ability put into soul has name part 12 (sub_1402df550)", "exe"),
    142: ("a card of the query (none: this card) is in the centre column (sub_1402ed5f0: circle 1 or 2)", "exe"),
    170: ("the number of trigger types among the query's cards <cmp> count (0x1402e404d)", "exe"),
    344: ("no card of yours with this card's name was put on the bottom of the deck this turn (sub_1402e2550, "
          "history 20, negated)", "exe"),
    177: ("your opponent's AttackNum records this turn <cmp> count (history 0x1b on the other player, 0x1402e7fd9)", "exe"),
    203: ("this ability retired a card for its cost (0x1402e5eb4: store type 0x2c, flag 0x20)", "exe"),
    117: ("the cards this ability soul charged all have different grades (sub_1402e1740: type 0x23)", "exe"),
    51: ("the cards this ability returned to the deck <cmp> count (result type 6, FightActReturnDeck)", "exe"),
    1012: ("mod engine: this unit intercepted (status set by the intercept, cleared when it changes zone)", "known"),
    1110: ("mod engine (dzbt11_e2.c): the cards still in this resolution's chosen list 0 <cmp> count (0 = >=)", "known"),
    57: ("the cards this ability put into the drop zone for its cost <cmp> count (0x1402e5e1b: store type 4, flag 0x20)", "exe"),
    87: ("you rode from card 0xafa this turn (sub_1402f1580: history 0x28 RidedEntryVanguard + card-id pair)", "exe"),
    88: ("you rode from card 0xaf9 this turn (the same, 0x1402e6278)", "exe"),
    55: ("the event was caused by your vanguard's ability (the event list's records, flags 0xd; 0x1402e582b)", "exe"),
    125: ("the event was caused by your card's ability (record type 5, flags 9; 0x1402e592a)", "exe"),
    201: ("the event was NOT caused by your card's ability (0x1402e59bb)", "exe"),
    1026: ("mod engine (dzbt10_e4.c): this AUTO's trigger records: by your vanguard's ability + the pairs on the source", "known"),
    270: ("every card of the query has grade <cmp> count (sub_1402eba50)", "exe"),
    94: ("your open RCs <cmp> count (0x1402e3b10)", "exe"),
    292: ("your Infinity Eyes marker is on your opponent's RC (sub_1402ede60: zone 0x50 records owned by you)", "exe"),
    293: ("your Infinity Eyes marker is in this unit's column (sub_1402f1390 -> sub_1402e2c30)", "exe"),
    295: ("the number of your Infinity Eyes markers <cmp> count (sub_1402efe20)", "exe"),
    17: ("a card of the query is Armed (sub_1402ecf60: sub_140134e30 > 0)", "exe"),
    294: ("the vanguard's Arms <cmp> count (sub_1402ed190: sub_140134e30)", "exe"),
    301: ("a card of the query (none: this card) is a regress gauge (sub_1402ef9d0: gauge kind 4)", "exe"),
    302: ("this ability's results include type 0x2f (sub_1402df470; vgsim writes it for every gauge put)", "exe"),
    92: ("the Song with card `count`'s name was sung this turn (history 17 Singing + card pair, 0x1402e7939)", "exe"),
    1100: ("mod engine (dzbt11_e1.c): this turn's history like 1000, read from your OPPONENT's turn list", "known"),
    1101: ("mod engine: this ability put a card into your hand from your soul (filter pairs on it)", "known"),
    1200: ("mod engine (lbt02_e5.c): this ability put your damage card into your order zone", "known"),
    1120: ("mod engine: you cannot heal by your vanguard's abilities (status 512, action 503)", "known"),
    1121: ("mod engine: you can heal by your vanguard's abilities", "known"),
    1122: ("mod engine: this unit's critical was increased by non-trigger abilities this turn", "known"),
    1123: ("mod engine: not 1122", "known"),
    1125: ("mod engine: the battle number of this battle phase <cmp> count; false outside the battle phase", "known"),
    1126: ("mod engine 10.6.189 (dzbt11_e3.c, their 145): NOT 5+ units chosen by select 0 with all different names (Krysrain choice needed)", "known"),
    1350: ("mod engine 10.6.189 (lookback.c, their 142): marker; step 0's other conditions are checked when the AUTO triggers", "known"),
    325: ("no card of yours with this card's name was bound this turn (sub_1402e2550, history 38, negated)", "exe"),
    16: ("no card of the query is a unit with grade <cmp> count (15 negated, 0x1402e369d)", "exe"),
    30: ("you are not in Final Rush / Final Burst (4 negated, 0x1402e34b0)", "exe"),
    286: ("a card of the query (none: this card) is face down (sub_1402ee280: card_is_face_down)", "exe"),
    287: ("a card of the query (none: this card) is face up (sub_1402ee4a0: card_is_face_up)", "exe"),
    1008: ("mod engine (markers.c): Bomb markers on your opponent's RCs <cmp> count (0 = >=)", "known"),
    13: ("no card of the query is a unit (sub_1402f1c50 negated: card_unit_kind_is 1)", "exe"),
    15: ("a card of the query is a unit with grade <cmp> count (sub_1402f1e60)", "exe"),
    29: ("a card this ability called has grade <cmp> count (sub_1402dfc70: results type 3, record +0x2c)", "exe"),
    44: ("the query's last card (none: this card) is the boosted attacker (sub_1402ebf40; 47 = not)", "exe"),
    20: ("this order is played with Alchemagic (result type 1 CostPayment; Frame.ctx alch)", "exe"),
    54: ("the order played was Alchemagic (the event list's record type 1, 0x1402e5720)", "exe"),
    73: ("the order played was NOT Alchemagic (0x1402e57a0)", "exe"),
    99: ("a card of the query (none: this card) has master byte +0x6C set (sub_1402ee8e0 -> 0x1402777d0)", "exe"),
    151: ("it is your main phase (turn player, phase 4; 0x1402e3ded)", "exe"),
    184: ("it is not your main phase (0x1402e3e14)", "exe"),
    220: ("it is not your battle phase (0x1402e3e58)", "exe"),
    245: ("it is your opponent's battle phase (0x1402e3e7c)", "exe"),
    246: ("it is not your opponent's battle phase (0x1402e3eb4)", "exe"),
    298: ("a card of the query (none: this card) is a Malwyrm (sub_1402f0720: card_is_malwyrm, status 199)", "exe"),
    1020: ("mod engine: this unit is in [Mental Pollution] (status 494 from action 430)", "known"),
    1021: ("mod engine: this unit is not in [Mental Pollution]", "known"),
    1022: ("mod engine: it is your end phase", "known"),
    1067: ("mod engine (bt17.c): it is your battle phase", "known"),
    321: ("a card of the query (none: this card) is hollowed (sub_1402f0510: card_is_hollow)", "exe"),
    322: ("a card this ability called has keyword 30 Hollow (sub_1402dfe70: results type 3, card_has_keyword 0x1e)", "exe"),
    323: ("this ability's results include AppendAdditional (inline 0x14014c250, type 0x33)", "exe"),
    196: ("your opponent's vanguard was placed by an ability this turn (history 0x27, flag 8, opponent)", "exe"),
    197: ("your opponent's vanguard was NOT placed by an ability this turn (196 negated)", "exe"),
    221: ("you played a blitz order this battle (record type 2 in the battle history game+0x6b0+0xd28)", "exe"),
    143: ("you are in Final Burst (fighter status 111, sub_1402e0a20)", "exe"),
    183: ("the query's last card (none: this card) is on GC (sub_1402eda40: position 7)", "exe"),
    12: ("a card of the query is a unit (sub_1402f1c50: card_unit_kind_is 1)", "exe"),
    327: ("the query's last card (none: this card) has the persona ride icon (cond_has_persona_vanguard)", "exe"),
    77: ("the query's last card (none: this card) is a unit on RC (sub_1401190b0)", "exe"),
    89: ("a card of the query has critical <cmp> count (sub_1402ec570)", "exe"),
    90: ("a card of the query has a critical status not from a trigger (sub_1402eed30: status 2, source != 3)", "exe"),
    91: ("a card of the query has BASE critical <cmp> count (sub_1402ec570 flag 1)", "exe"),
    1025: ("mod engine (dzbt10_e4.c): this turn's history like 1000, the filters on the SOURCE card", "known"),
    1002: ("mod engine: it is phase `subject` (subject_value 1 your turn / 2 opponent's)", "known"),
    1003: ("mod engine: not condition 1002", "known"),
    1004: ("mod engine: this card has a record of history type `subject` this turn", "known"),
    256: ("the row's card has a PutOrderZone record (history 0x2b) this turn (sub_1402f1580, 257 without the xor)", "exe"),
    1320: ("mod engine (author's dzbt12_e3.c): highest grade of your cards revealed by this resolution <cmp> the opponent's", "known"),
    1330: ("mod engine (author's dzbt12_e4.c): 1019 with the game's cost weight per paid card", "known"),
    1340: ("mod engine (author's dzbt12_e5.c): it is your opponent's turn", "known"),
    1005: ("mod engine: not condition 1004", "known"),
    1102: ("mod engine (dzbt11_e1.c): this card's latest record of type `subject` matches the flags", "known"),
    1103: ("mod engine: not condition 1102", "known"),
    1019: ("mod engine (dzbt10_e3.c): cards paid for this activation's cost (subject = part + 1) <cmp> count", "known"),
    1022: ("mod engine: it is your end phase", "known"),
    1067: ("mod engine (bt17.c): it is your battle phase", "known"),
    1124: ("mod engine (dzbt11_e3.c): option `count` was picked in this resolution", "known"),
    112: ("the selector's card (none: this card) is in the {i:29} state (0x1402f0d50, card_state_29)", "exe"),
    2: ("the selector's card (none: this card) is in the {i:23} state (0x1402f0930, card_state_23)", "exe"),
    3: ("the selector's card (none: this card) is in the {i:23} state (same case as 2)", "exe"),
    204: ("the number of orders you played this turn <cmp> count (sub_140135b70: fighter +0x9a10)", "exe"),
    115: ("the selector's cards all have different card names (0x1402ecba0)", "inferred"),
    1000: ("mod engine: this turn's history records (subject = type, subject_value = flags) <cmp> count", "known"),
    1001: ("mod engine: not condition 1000", "known"),
    1009: ("mod engine: your World is Stray Garden (status 495, action 445)", "known"),
    1010: ("mod engine: your World is not Stray Garden", "known"), 1011: ("mod engine: it is your turn", "known"),
    49: ("the selector's card's grade <cmp> the opponent's same selector card (0x1402e10a0)", "exe"),
    85: ("a card the selector finds has only clan `count` (0x1402ef150)", "exe"),
    86: ("the selector's unit attacked <cmp> count times this turn (history 0x1B AttackNum)", "exe"),
    100: ("the number of different grades among the selector's cards <cmp> count (0x1402ec7c0)", "exe"),
    152: ("it is your battle phase (game+0x33d8 == you, +0x33e0 == 5)", "exe"),
    161: ("this unit is on a circle with a marker (subject 1: that marker card)", "exe"),
    282: ("a card this ability revealed passes the subject pair (result 0x1C)", "exe"),
    98: ("the sum of the grades of the selector's cards <cmp> count (0x1402f1810)", "exe"),
    25: ("every card in your order zone is a World (0x1402e0ea0)", "exe"),
    26: ("your World is Dark Night (fighter_has_world 1: player status 0x12)", "exe"),
    27: ("your World is Abyssal Dark Night (fighter_has_world 2: player status 0x13)", "exe"),
    193: ("a card the selector finds is in the {i:35} state (status 145, 0x1402f0b40)", "exe"),
    194: ("no card the selector finds is in the {i:35} state", "exe"),
    8: ("the number of the selector's cards (+ status 177 for a Mythiarq ability) <cmp> count (0x1402f23a0)", "exe"),
    72: ("the number of different card names among the selector's cards <cmp> count (0x1402ec370 / 0x140316920)", "exe"),
    4: ("you are in Final Rush or Final Burst (fighter status 10 / 111, 0x140127580)", "exe"),
    84: ("a card the selector finds (this unit) is \"Friends\" (status 62, 0x1402ee6c0)", "exe"),
    10: ("the highest power in the zone (0 if none) <cmp> count", "exe"),
    11: ("the battle number <cmp> count", "exe"), 53: ("your attacks this turn (history 27) <cmp> count", "exe"),
    39: ("a card in the zone has grade <cmp> count", "exe"), 41: ("a card in the zone has NOT grade <cmp> count", "exe"),
    45: ("this ability called a card (to RC or GC), any earlier step (result type 3)", "known"),
    28: ("this ability put a card into the deck (result type 0x24)", "known"),
    134: ("this ability did not put a card into the deck (no result type 0x24)", "known"),
    47: ("the subject is not a boosted attacker (no battle: true)", "exe"),
    59: ("this ability retired a unit (result type 8, costs too)", "exe"),
    102: ("you rode by a card's effect this turn (any ability)", "exe"),
    159: ("this ability chose a card or paid a cost (result type 0x1a)", "exe"),
    210: ("this ability discarded nothing (no result type 2)", "exe"),
    250: ("your vanguard's attack has not hit this turn", "exe"),
    46: ("your vanguard's attack hit this turn", "exe"), 251: ("your vanguard's hits this turn <cmp> count", "exe"),
    281: ("no unit of the list stands (empty list: this card stands)", "exe"),
    300: ("this unit is the boosted attacker and its booster is <<clan count>>", "exe"),
    338: ("this unit has not become {STAND} this turn", "inferred"),
    1006: ("mod engine: this unit is in Legion (legion.c)", "known"),
    1007: ("mod engine: this unit has not done Legion yet", "known"),
    1093: ("mod engine: your vanguard is in Legion", "known"),
    1013: ("the author's markers.c (v10.6.185): a Bomb on your opponent's GC (0 / 1) <cmp> count, cmp 0 = >= (our Legion until "
           "2026-11-23, now 1093)", "known"),
    1050: ("mod engine: a declaration starts (declare.c)", "known"), 1051: ("mod engine: the deck is back in order", "known"),
    1052: ("mod engine: the revealed card has the declared name", "known"),
    1053: ("mod engine: the revealed card has not the declared name", "known"),
    1060: ("mod engine: this unit's critical <cmp> count (eb09.c)", "known"),
    1061: ("mod engine: your vanguard is {REST}", "known"),
    1071: ("mod engine (gc1.c, 10.6.158 test build): your opponent's rear-guards at {REST} <cmp> count", "known"),
    1072: ("mod engine (gc1.c): your units at {REST} in your front row <cmp> count", "known"),
    1073: ("mod engine (gc1.c): your units at {REST} in your back row <cmp> count", "known"),
    1074: ("mod engine (gc1.c): this card's previous position was a rear-guard circle (record +0x12 in 2-6)", "known"),
    1079: ("mod engine (gc1.c, test build): this unit is NOT hollowed (card_is_hollow 0x1401185f0 negated)", "known"),
    1081: ("mod engine (gc1.c, test build): no unit was placed on your opponent's VC during the ride phase of their preceding "
           "turn (426 stamped in the ride phase / stride step)", "known"),
    1080: ("mod engine (gc1.c, test build): the cards this ability put into the drop zone (store type 4, any flag) <cmp> count", "known"),
    1084: ("mod engine (gc1.c, test build): the cards this ability put into the damage zone (store kind 950) <cmp> count", "known"),
    1085: ("mod engine (gc1.c gfix round 2, test build): this ability's Unlock results (store type 0x1E) <cmp> count", "known"),
    1086: ("mod engine (gc1.c gfix round 2, test build): this ability's Discard results, both players (store type 2) <cmp> count", "known"),
    1087: ("mod engine (gc1.c gfix round 2, test build): two or more cards this ability put into the drop, all the same grade", "known"),
    1088: ("mod engine (gc1.c gfix round 2, test build): cards put into YOUR damage zone this turn <cmp> count", "known"),
    1089: ("mod engine (gc1.c gfix round 2, test build): YOUR rear-guards' attacks (event 176) this turn <cmp> count", "known"),
    1090: ("mod engine (gc1.c gfix round 2, test build): this ability's Call results (store type 3) <cmp> count", "known"),
    1095: ("mod engine (gc1.c, test build): Generation Break >= count (the game's count: VC G unit + face-up G zone)", "known"),
    1097: ("mod engine (gc1.c g-text-only, test build): this card's additional turn from action 1977 (G-BT14/005 Heritage)", "known"),
    1094: ("mod engine (gc1.c g-gaps piece R, test build): this ability's results of one type <cmp> N; count = N | result "
           "type << 8 | side << 20 (0 yours, 1 the opponent's, 2 both)", "known"),
    1091: ("mod engine (gc1.c gfix round 2, test build): turn slot `count` NOT marked by this card this turn (1069 negated)", "known"),
    1092: ("mod engine (gc1.c gfix round 2, test build): the turn player's attacks this turn (RG 176 + VC 25) <cmp> count", "known"),
    1075: ("mod engine (gc1.c): your card was put into the drop zone from your soul this turn (otherev.c 907 turn)", "known"),
    1078: ("G test engine (gc1.c): the units this unit's Engorge retired this turn <cmp> count", "known"),
    1082: ("G test engine (gc1.c): all cards this resolution retired <cmp> count (G-FC03/010)", "known"),
    1083: ("G test engine (gc1.c): action 1947's power sum for this card this turn <cmp> count (G-FC03/020)", "known"),
    1077: ("G test engine (gc1.c): the attack in the current battle did not hit", "known"),
    1076: ("mod engine (gc1.c): a face up card in your damage zone shares a name with your heart card", "known"),
    1: ("you went second", "known"), 5: ("a matching card is in the zone", "known"),
    6: ("no matching card in the zone", "known"), 7: ("number of matching cards compared with count", "known"),
    9: ("you persona rode this turn", "known"), 18: ("option k was chosen", "known"),
    22: ("you played an order this turn", "known"), 24: ("your damage >= your opponent's (heal)", "inferred"),
    33: ("this ability did not call a card (no result type 3)", "known"), 43: ("(yours - count) <cmp> your opponent's, same query", "exe"),
    58: ("this ability did no Counter Blast (no result type 7, costs too)", "exe"),
    308: ("this ability did no Energy Blast (no result type 0x31; the author's reading, DZ-BT12.1.7 Adiest / Calliopeia)", "known"), 80: ("this ability put a card into soul", "inferred"),
    83: ("this unit is on the back row center", "known"), 97: ("you did not ride this turn", "known"),
    162: ("you have a locked rear-guard (the owner's only)", "exe"), 164: ("your center column attacked N+ times this turn", "inferred"),
    215: ("your vanguard was placed in the ride phase this turn", "known"),
    217: ("you did not play an order this turn", "known"),
    222: ("you have a vanguard/rear-guard not of clan <count>", "inferred"),
    1062: ("mod engine: the unlocked unit can still be reached (unlocktarget.c)", "known"),
    1063: ("mod engine: slot `count` of this player not used in this battle (oncebattle.c, 10.6.91)", "known"),
    1068: ("mod engine: turn slot `count` of this player not used this turn (approxfix.c, 10.6.137)", "known"),
    1070: ("mod engine: battle slot `count` of this player marked in THIS battle (approxfix.c, 10.6.138)", "known"),
    1069: ("mod engine: turn slot `count` of this player used this turn by this card (approxfix.c, 10.6.137)", "known"),
    1064: ("mod engine: different card names among the zone's cards <cmp> count (diffnames.c, 10.6.93)", "known"),
}
COSTS = {
    25: ("pay kind 0x12: FightActScout (the chosen cards go to your scout zone)", "exe"),
    17: ("pay kind 0xd (0x140321950): the chosen cards into the drop zone, a unit on a circle is retired", "exe"),
    32: ("pay kind 0xd: one or more, up to N, of the chosen cards into the drop zone", "exe"),
    37: ("pay kind 0xd: the chosen cards into the drop zone", "exe"),
    38: ("pay kind 0xd: the chosen cards into the drop zone", "exe"),
    21: ("pay kind 0x11: FightActReturnDeck with reveal (the chosen cards revealed, then to the deck)", "exe"),
    26: ("pay kind 0x13: FightActReturnHand (the chosen cards to your hand)", "exe"),
    42: ("pay kind 3 (0x140321950): discard one or more, up to N (shortcut: zero is not offered)", "exe"),
    43: ("pay kind 4: FightActPutSoul (the chosen cards into your soul)", "exe"),
    44: ("pay kind 0x59: FightActPutGauge kind 4 (the chosen cards become regress gauges)", "exe"),
    47: ("pay kind 0x5b: FightActPutGauge kind 1 (the chosen cards become plant gauges)", "exe"),
    24: ("Soul-Blast N cards with different grades (cost act 2)", "exe"),
    35: ("bind face down (cost act 0x17): this card or the zone's cards", "exe"),
    48: ("retire one or more, up to N (cost act 7)", "exe"),
    28: ("turn N face-down cards of the zone face up (G zone: 'turn a card from G zone face up')", "exe"),
    31: ("put N chosen cards into the ride deck face up", "exe"),
    27: ("discard cards with a total grade >= N (the Stride Step cost; action 206 cards count as grade N)", "exe"),
    18: ("pay one of the following options (entries with entry condition 18 = option index; pay kind 0x1a, no act)", "exe"),
    33: ("FightActRemoval: remove the chosen cards from the game (pay kind 0x16)", "exe"),
    5: ("reveal (this card / a matching card from hand)", "known"), 6: ("{REST} this unit", "known"),
    10: ("put on the top of the deck", "known"), 11: ("put on the bottom of the deck", "known"),
    12: ("put into the drop zone (top N of the deck / this card)", "known"),
    15: ("the selector's cards into the damage zone (hand 0x40001, rear-guards 0x30001, this unit 0x21)", "known"), 20: ("this card / unit on top of the deck", "known"),
    34: ("lock N of your rear-guards", "known"), 39: ("put the named units into the soul", "inferred"),
    1: ("CB", "known"), 2: ("SB", "known"), 3: ("discard", "known"), 4: ("this into soul", "known"),
    7: ("retire", "known"), 9: ("bind", "known"),
    19: ("retire 1+ token units", "inferred"), 22: ("SB 1+", "inferred"), 29: ("retire a named RG and a token", "inferred"),
    36: ("EB", "known"), 40: ("reveal N cards of different grades", "inferred"),
}
ACTIONS = {
    316: ("player status 173 CannotPlayOrderNotCodexOrder: only Codex orders (category 0x15) can be played", "exe"),
    317: ("status Power: + amount2 per `amount` Codex orders you played this turn (per_x 0x1402f83cf: history 2, card "
          "filter 6 = 0x15)", "exe"),
    324: ("unit status 176 CannotMoveGuardianCircleFromRearguardCircle: the unit cannot intercept", "exe"),
    277: ("status 146 (this card's CONT): it can be normal called only to RCs with a Dragontree marker", "exe"),
    212: ("status 106 CanPlayFromSoul (the order's own CONT row): it can be played from the soul (Game._main_moves)",
          "exe"),
    283: ("status Power: + amount2 per `amount` of your opponent's open front row RCs (per_x 0x1402f8127)", "exe"),
    123: ("player status 9 PlayOrder: `amount` more orders this turn, added up per activation", "inferred"),
    354: ("player status 196 InterceptNotActivateAutoAbility: AUTO abilities of units that intercepted do not trigger "
          "(table_ability_can_trigger 0x1400b02b1: live card +0x5C bit 0x100)", "exe"),
    383: ("unit status 210 NoDamage: the unit's attack deals no damage (damage step 0x1400d256e reads the attacker)", "exe"),
    385: ("unit status 211 AllBattle: the unit's attack battles all of the opponent's units (0x14014dfba)", "exe"),
    254: ("unit status 128 AllBattleVCAndSelectRCUnit: attacking the vanguard also battles `amount` chosen opponent RCs", "exe"),
    51: ("status Power: + amount2 per `amount` cards this ability put into the drop zone (per_x 0x1402f7797: type 4)", "exe"),
    364: ("status Critical: + amount2 per `amount` of your rear-guards with this card's name (per_x 0x1402f74b8)", "exe"),
    384: ("status Power: + amount2 per `amount` of your rear-guards with this card's name (per_x 0x1402f74b8)", "exe"),
    381: ("status Power: + the original power of the cards this ability retired (per_x 0x1402f8a0c, type 8)", "exe"),
    95: ("player status 53 ActivateTrigger: each trigger check resolves its trigger effects `amount` times (read by "
         "trigger_check_update state 7 through 0x140133770, default 1)", "exe"),
    282: ("status 1 Power: the target's power increases or decreases to this card's power (per_x case of 32, then "
          "status_amount_adjust 0x140302752 subtracts the target's power, as 168)", "exe"),
    321: ("status 1 Power: + amount2 per `amount` grades of the TARGET (status_amount_adjust 0x140302645)", "exe"),
    0: ("nothing: the effect dispatcher has no case 0 (an empty effect row)", "exe"),
    57: ("status 27 MoveHorizontal (CONT on the player): rear-guards may also move / swap within the back row, to and "
         "from the back centre (move list 0x140135980, destination test 0x140136110)", "exe"),
    215: ("status 108 (CONT on the player, pair replace / replace_value): your soul card passing the pair always "
          "counts as another name in the different-names count (0x140316a89)", "exe"),
    227: ("status 113 CallPlantThisUnitPutPlantGauge (CONT on the player): a Plant token (card 2890) that would be "
          "called becomes a plant gauge of the status giver (FightActCall 0x14032ea51 -> FightActPutGauge kind 1)", "exe"),
    228: ("status Power: + amount2 per `amount` gauges on this card (per_x 0x1402f7ed4: sub_140116da0(card, 0))", "exe"),
    229: ("status 114 CostRetreatDiscardPlantGauge (CONT on the player): your gauges that pass a retire cost's query "
          "can be paid for it (cost_req_extra 0x1402deca0, cost types 7 / 19 / 29 on zone high 3)", "exe"),
    267: ("status 136 (CONT on this card): it also has the names of your soul cards with name part 36 "
          "(card_extra_names -> 0x1403128b0)", "exe"),
    297: ("player status 161: calls from hand to GC without a Sentinel must be `amount` or more cards of `amount` or "
          "more different grades (guard confirm 0x14016bfc1)", "exe"),
    308: ("status 166 LostThisAbility: the ability that applied it cannot be used for the duration (usable check "
          "0x1400abf8f)", "exe"),
    350: ("status 194 (CONT on the player): the unit a call of this card's ability replaces returns to hand instead "
          "of the drop (0x1403381e0)", "exe"),
    410: ("status 229 NotAffectedOpponentCard: the other player's effects do nothing to the unit (status_apply "
          "0x1402f9cb5, move gates 0x140114e30, effect target list 0x14030e4fa); it can still be chosen (query flag "
          "0x606 has no writer)", "exe"),
    490: ("ours, status 510 (README): the AUTOs of a unit your opponent calls with your Prison's ability do not "
          "activate from that call. vgsim has no Prison call ability: card 99999 (made at 0x140137668) has no ability "
          "rows and no hard-coded class was found, so the reader in Game.call never fires", "exe"),
    36: ("status 20 AllBattleVerticalUnit: CONT, its attack battles every unit of the target's column (shortcut: the "
         "column of the chosen target; the status reader is not read: from the enum name)", "exe"),
    450: ("ours, status 498: when this unit attacks a vanguard it also battles the unit on the chosen opponent's RC "
          "(README; amount 137 = the circle select 0 chose)", "exe"),
    501: ("ours, status 513 on the targets: every attack of your \"Superbia\" (part 230) vanguard also battles them "
          "(README)", "exe"),
    330: ("status 180 AttackFromCenterBackCircle: CONT, the unit on the back centre can attack a vanguard (INFERRED from "
          "the status name + G-CB04/025 text)", "inferred"),
    158: ("status 78 AttackVanguardFromBCGradeGE: CONT, can attack a vanguard of grade >= `amount` from the back row "
          "(the status reader is not read: from the enum name)", "exe"),
    491: ("ours, status 511: CONT on the player, no set orders without race `amount` (0 = 77) can be played, the "
          "granting card excepted (README). Not mirrored: set orders an effect puts into the order zone", "exe"),
    192: ("status 94 TreatHaveSpecifyValueUnit: the card's original power is `amount` (0x1401163a0). amount2 (the text: "
          "critical) has its own reader, not mirrored: vgsim's critical is 1 for every unit", "exe"),
    193: ("status 95 TreatNormalUnit: the card counts as a unit (card_unit_kind_is 0x140117ef8). The CONT form in the "
          "deck (DZ-BT06/029, durations 0x16 / 0x17) is not mirrored", "exe"),
    286: ("FightActRide on the opponent's VC with the target (0x1403001a0 for sub_140126e60)", "exe"),
    361: ("status 1 Power: + the original power of the cards this ability called (per_x 0x1402f8878)", "exe"),
    454: ("mod engine (dzbt10_e3.c) status 500: the EB cost of this unit's own AUTO abilities is reduced by amount", "known"),
    561: ("mod engine (lbt02_e3.c): the next discard cost of the target unit's ability is reduced by amount", "known"),
    570: ("mod engine (lbt02) status 538: trigger power + amount for trigger units of race amount2 (0 = any)", "known"),
    640: ("mod engine (author's dzbt12_e1.c): THIS card face up as the target unit's gauge (name amount), event 700", "known"),
    641: ("mod engine (author's dzbt12_e1.c): the targets face down as THIS card's gauge (name amount)", "known"),
    650: ("mod engine (author's dzbt12_e2.c): a unit this resolution's call replaces may go to the soul", "known"),
    651: ("mod engine (author's dzbt12_e2.c): this resolution's ride keeps this unit's trigger power / critical", "known"),
    670: ("mod engine (author's dzbt12_e4.c): the target's next remove cost - amount (end of turn)", "known"),
    671: ("mod engine (author's dzbt12_e4.c): the target's ORIGINAL ACT's next CB - amount (end of turn)", "known"),
    672: ("mod engine (author's dzbt12_e4.c): you cannot bind cards named like this card from a drop this turn", "known"),
    680: ("mod engine (author's dzbt12_e5.c): the targets' CONT power increases + amount (end of turn)", "known"),
    402: ("player status: the next play of card replace_value pays amount less CB (until end of turn)", "inferred"),
    153: ("status 73 PutSoulEvenUnitRetreatRorG: your even-grade unit retired from RC / GC goes to the soul instead", "exe"),
    154: ("status 74 ChangeRDCostSB: you may ride from the ride deck with SB `amount` instead of the discard", "exe"),
    337: ("status 184 ChangeRDCostEB: you may ride from the ride deck with EB `amount` instead of the discard", "exe"),
    399: ("status 225 CannotPutOrderZoneWithAbilityAltisaria: card rule, this card cannot be played (the 'only by "
          "an Artisaria unit' half is not enforced)", "exe"),
    102: ("status 55 LoseDamageNum: you lose at `amount` damage (Game._check_loss)", "exe"),
    147: ("status 70 CannotGCallTriggerUnit: the player cannot call trigger units from hand to GC", "exe"),
    161: ("status 81 ChangePersonaRideDrawCard: persona ride draws `amount`", "exe"),
    162: ("status 82 ChangePersonaRidePower: persona ride gives + `amount`", "exe"),
    234: ("status 118 NextPlayOrderNotPayCost: the next order pays no cost", "exe"),
    417: ("status 233 CanPlayOrderNotPayCost: card rule, this order pays no cost", "exe"),
    394: ("status 66 CannotPlayBlitz: the player cannot play blitz orders", "exe"),
    279: ("status 148: only \"Trick & Treat!\" or Regalis Pieces can be played", "exe"),
    134: ("status 64 NotDecDriveAbility: its drive cannot be decreased by card effects", "exe"),
    62: ("status 32 CannotMoveOtherRearguard: the targets cannot move to another RC", "exe"),
    43: ("status 21 AttackRearguardDriveCheck: you also drive check in the battles your rear-guards attack", "exe"),
    250: ("status 126: the opponent's trigger effects of an icon a card in your bind zone has give no power", "exe"),
    82: ("status Power: + amount2 per `amount` Arms of your vanguard that passes the pair (per_x 0x1402f7806)", "exe"),
    253: ("status Power: + amount2 per opponent's open RC in this unit's column (per_x 0x1402f7f4d)", "exe"),
    117: ("status Power: + amount2 per `amount` of your token units (per_x 0x1402f6d10: criterion 10 = 3)", "exe"),
    32: ("status Power: + this card's power (per_x 0x1402f776a: sub_1401173e0)", "exe"),
    391: ("FightActAbilityActivate: the ACT ability select mode 44 chose is activated without paying its cost", "exe"),
    241: ("FightActPutLock: the chosen card to the chosen RC as a locked card", "exe"),
    237: ("status 120 TriggerPower: the power increase of your trigger effects gets + amount", "exe"),
    245: ("status 123 NotActivatePersonaRideOtherCardAbility: action 208 of a card off the VC does nothing", "exe"),
    386: ("status 212 CannotActivateStartupAbilitySpecifyCard: the ACTs of card `amount` cannot be activated", "exe"),
    145: ("status 68 EnableWhiteWingAndBlackWing: the keyword 5 / 6 gates are both open", "exe"),
    150: ("status 71 NotGotAttackedRearguard: your opponent's rear-guards cannot attack it", "exe"),
    271: ("status 139 LostRestraint: Restraint (action 270) does not stop it for the duration", "exe"),
    290: ("FightActDominate: the chosen unit stands and is dominated by you (rules 7.39)", "exe"),
    291: ("attack request: the dominated unit attacks its side's other unit (Game.dominated_attack: no guard step)", "exe"),
    500: ("mod engine (dzbt11_e3.c): the targets attack your opponent's vanguard (Game.effect_attack: a real battle)", "known"),
    443: ("mod engine (markers.c): remove up to `amount` Bomb markers from your opponent's circles (event 471)", "known"),
    444: ("mod engine (markers.c): remove this Bomb; done by Game.call / the end phase, the Bomb is not a card here", "known"),
    311: ("status 167 CannotStride: the player cannot stride for the duration (Game.can_stride)", "exe"),
    312: ("status 168 CanNextStrideWithoutPayingCost: the next stride pays no cost (Game._do_stride; history 72)", "exe"),
    341: ("status 187 EnableGBreak: the targets' Generation Break rows are active regardless of face-up G units", "exe"),
    205: ("status 12 Grade: the targets' grade becomes `amount` for the duration", "exe"),
    40: ("FightActReturnDeck (0x1402ffb40): the targets revealed, then to the top of the deck", "exe"),
    42: ("FightActReturnDeck (0x1402ffb40 flags 0, 1, 0, 1, dispatcher 0x1402f559b): revealed, then to the deck bottom", "inferred"),
    97: ("FightActSoulCharge: amount2 per `amount` cards in your Prison (per_x 0x1402f695b)", "exe"),
    328: ("status Power: + amount2 per `amount` cards with name part 0x86 in your soul (per_x 0x1402f7314)", "exe"),
    104: ("status Power: + amount2 per `amount` cards select 0 chose (per_x 0x1402f7a1b, sub_14014cb40)", "exe"),
    129: ("status Power: + amount2 per `amount` units this ability stood (per_x 0x1402f7c66: result type 0x13)", "exe"),
    249: ("status Power: + amount2 per `amount` cards this ability unlocked (per_x 0x1402f7ef9: result type 0x1e)", "exe"),
    224: ("status Power: + amount2 per `amount` PutDrop results of this ability (per_x 0x1402f7e9a: type 4)", "exe"),
    347: ("status Power: + amount2 per `amount` PutSoul results of this ability (per_x 0x1402f8559: type 0xe)", "exe"),
    309: ("status Power: + amount2 per `amount` normal units on your RC and in your drop (per_x 0x1402f723d)", "exe"),
    404: ("status 12 Grade: + amount2 per different order of category 0x19 in your soul and drop (per_x 0x1402f7630)", "exe"),
    405: ("status Power: + amount2 per different order of category 0x19 in your soul and drop (per_x 0x1402f7630)", "exe"),
    126: ("status 5 Shield: + amount2 per `amount` cards in your order zone (per_x 0x1402f6d6c; CONT only)", "exe"),
    169: ("FightActScout: the targets into your scout zone (zone high 0x3D; history 92)", "exe"),
    30: ("status 16 AlchemagicAnotherName: you may Alchemagic a normal order with a different name from your drop "
         "(Game._alch_partners)", "exe"),
    303: ("status 164 AlchemagicAnotherNameFromBindZone: the same from your bind zone", "exe"),
    33: ("status 17 NextAlchemagicNotPaySB: an Alchemagic play pays no Soul-Blast", "exe"),
    53: ("status 25 NextAlchemagicDecreaseCB: an Alchemagic play pays `amount` less Counter-Blast", "exe"),
    115: ("FightActAbilityEquipment: your vanguard arms the chosen arms orders (Game.arm; events 99 / 18 / 383)", "exe"),
    113: ("status 57 PlayEquipmentOrderNum: you may play additional Arms cards this turn (Game._order_ok)", "exe"),
    387: ("status Power: + amount2 per `amount` StartUpAbilityEnergyBlast records (per_x 0x1402f8b0c: history 88, flags "
          "0xd, source name part 0xab + grade >= 3)", "exe"),
    458: ("mod engine (dzbt10_e4.c) status 504: the targets get the trigger power / critical their vanguard gets", "known"),
    511: ("mod engine (dzbt11_e4.c) status 515: this soul card cannot leave the soul by a card's ability (selects skip "
          "it; shortcut: costs do not)", "known"),
    349: ("status Power: + amount2 per `amount` of your AutoMOD gauges (per_x 0x1402f73dd, query zone 21)", "exe"),
    222: ("FightActPutGauge kind 1: the targets become plant gauges (no owning unit)", "exe"),
    223: ("FightActPutGauge kind 1: your plant gauges go onto the target unit", "exe"),
    409: ("FightActPutGauge kind 1: the token becomes your Blast token's (card 789) plant gauge", "exe"),
    314: ("FightActPutGauge kind 2 (flags 0x288; no reader of kind 2 found yet)", "exe"),
    348: ("FightActPutGauge kind 3: the targets become AutoMOD gauges (effect_put_automod_gauge)", "exe"),
    366: ("FightActPutGauge kind 4: the targets become regress gauges", "exe"),
    143: ("FightActSing: the chosen Songs are sung (history 17, event 115 for each)", "exe"),
    149: ("FightActPutOrderZone like 84 (sub_1402feee0 with r9b = 1; the flag is not read)", "exe"),
    414: ("status 231 RevolFormG3RidedUnitPutSoulInsteadBind: card rule, the rode-upon grade 3 RevolForm vanguard is "
          "bound instead of put into soul (status name; Game._place_vg)", "exe"),
    211: ("status 105 SelfVanguardAbilityCostRetreatNum: retired for your vanguard's (pair) cost it counts as `amount` "
          "(cost_weight)", "exe"),
    68: ("CONT: retired for your card's cost it counts as `amount` rear-guards (cost_weight)", "exe"),
    252: ("status 127 SelfVanguardAbilityCostPutSoulNum: put into soul for your vanguard's cost it counts as `amount`", "exe"),
    260: ("status 131 SelfCardAbilityCostRevealG3FromSelfHandNum: card rule, revealed from hand for a cost it counts as "
          "`amount` cards (cost_weight)", "exe"),
    492: ("mod engine (dzbt11_e2.c): fires the game's event 163 for each target in its owner's order zone", "known"),
    503: ("mod engine (dzbt11_e3.c): player status 512, heals by your vanguard's abilities are skipped", "known"),
    560: ("mod engine (lbt02_e3.c): the next CB cost you pay is reduced by amount (shortcut: the filter pair on the "
          "paying card is not tested)", "known"),
    293: ("status Power: + amount2 per `amount` SelfDominateUnitAttackNum records this turn (per_x 0x1402f81a0, history "
          "64; vgsim has no Dominate, so 0)", "exe"),
    295: ("status Power: + amount2 per `amount` SelfDominateUnitAttackHitNum records (per_x 0x1402f81fe, history 65)", "exe"),
    360: ("status 199 Malwyrm for the duration (read by condition 298)", "exe"),
    430: ("mod engine: status 494 [Mental Pollution] for the duration (conditions 1020 / 1021, filter 100)", "known"),
    121: ("status 61 CanAtkSameVerticalOpponentBC: it can attack the opponent's back row unit in its column (the exe's "
          "column table 0x140126260: your left = their right)", "exe"),
    67: ("status 36 CanAttackOpponentBackCircle: it can attack the opponent's back row rear-guards", "exe"),
    159: ("status 79 CannotAttacked: it cannot be attacked (status name; reader not disassembled)", "exe"),
    155: ("status 75 CannotAttacked_R_GradeLE: rear-guards of grade <= amount cannot attack it (status name)", "exe"),
    189: ("status 92 CannotNormalCallFromHand: card rule, no normal call (Game.can_call)", "exe"),
    119: ("status 59 CannotNormalCall: the targets cannot be normal called to RC or GC (Game.can_call; exe "
          "query_can_be_called_site 0x14011cf65 reads it on the CALLED card's own list, so on a player card it does nothing)", "exe"),
    1975: ("mod engine (gc1.c g-text-only 2026-12-07, G test): this turn the owner's trigger [Power] / [Critical] go to every "
          "unit of theirs (status-list append 0x1401121b0 copies cause-3 kind 1 / 2 statuses; Engine._resolve_trigger)", "known"),
    1974: ("mod engine (gc1.c g-text-only 2026-12-07, G test): CONT status 625 on the targets, kind = amount: 4 cannot be "
          "locked, 5 cannot be put into the soul (FightActLock / FightActPutSoul records cut in state 0; Game.no_move)", "known"),
    1961: ("mod engine (gc1.c gfix-engine-3, G test): CONT status 594 on the targets: not put into your deck by your cards "
          "matching the replace pair (effect_put_deck 0x1402ffb40 detour; interp._deck_ok)", "known"),
    701: ("author's status 596 (bang_e1.c, DZ-BT08/EX48): that player cannot call cards to RC (normal, ability, superior); "
          "GC calls stay (Game.rc_call_banned; pair type 0 = every card)", "exe"),
    302: ("status 1 Power: + the original power of the cards this ability called (per_x case 0x1402f6849 like 381; G-BT04/038)", "inferred"),
    389: ("status 215 CannotCallNotThisCardAbility: card rule, no normal call (Game.can_call; calls by other cards' "
          "effects are not stopped)", "exe"),
    200: ("FightActGetCrest: you get the crest card of the target's card-id filter (crest zone = zone high 0x48)", "exe"),
    379: ("status 208 Hollow for the duration (FightActAppendAdditional fires 410, 411 outside the battle phase)", "exe"),
    263: ("FightActAttach (attach_effect 0x1402f9ff0): the target rear-guards attach to this vanguard (rules 6.9)", "exe"),
    264: ("FightActUnattach: the attached unit moves to the chosen open RC as {STAND} (unattach_update 0x1400e2ff0)", "exe"),
    37: ("status 1 Power: multiplied by `amount` (double)", "exe"),
    38: ("status 2 Critical: multiplied by `amount` (double)", "exe"),
    296: ("status Power: + amount2 per `amount` cards with name part 0x72 in your soul (per_x 0x1402f71ca)", "exe"),
    142: ("FightActFaceChange: the target cards turn over (face up <-> face down)", "exe"),
    233: ("player status 117 TotalCanOrderPlay: you can play up to `amount` orders this turn", "exe"),
    141: ("player status 220 CannotPlayBlitzFromHand: no blitz orders from hand (guard step)", "exe"),
    47: ("status Power: + amount2 per `amount` originalDress of this card (per_x 0x1402f777d, sub_140116a90)", "exe"),
    225: ("status Power: + amount2 per `amount` of your markers on RC (per_x 0x1402f7ebc, sub_1401269e0)", "exe"),
    168: ("status 1 Power: the power increases or decreases to N", "exe"),
    203: ("status 103 ChangeBasePower: the original power becomes N", "exe"),
    165: ("FightActBoost: the target units with Boost boost the attacking unit (rested, boost events, result 0x26)", "exe"),
    156: ("player status 76 NotPayRideDeckCost: the card (filter replace / replace_value) rides from the ride deck "
          "without the discard", "exe"),
    157: ("player status 77 NextDecreasePayCB: the next Counter-Blast costs `amount` less", "exe"),
    195: ("unit status 97 OriginAutoAbilityCostReducedByCB: its printed AUTO abilities cost CB `amount` less", "exe"),
    502: ("mod engine (dzbt11_e3.c): remember the options picked in this ability's choice (condition 1124)", "known"),
    176: ("FightActMoveGuardian: the target rear-guards move to (GC) and guard the attacked unit", "exe"),
    299: ("FightActCallGuardian: the targets are called to (GC) at rest and guard the attacked unit", "exe"),
    207: ("FightActUnstride: a G unit off the VC returns to the G zone face up (G guardian use only)", "inferred"),
    201: ("player status CanStride: you can perform Stride (rule 18.6.2)", "exe"),
    206: ("status StrideCostDiscardGrade: this card may be discarded as grade N for the Stride cost (stride_grade)", "exe"),
    510: ("mod engine status 514 (dzbt11_e4.c): the originalDress go to the drop instead (bits: 1 not to the drop, 2 "
          "deck / bind)", "known"),
    512: ("mod engine (dzbt11_e4.c): the targets' AUTO abilities do not activate this turn", "known"),
    81: ("FightActAppendDressOwner: the targets become this unit's originalDress (event 154)", "exe"),
    66: ("FightActAbilityOverDress by an effect: the target card overDresses / XoverDresses (Arms: not mirrored)", "exe"),
    63: ("status CannotBoost: this unit cannot boost", "exe"), 79: ("status CannotAttackVanguard", "exe"),
    298: ("status CannotRetreat: cannot be retired by card effects", "exe"),
    300: ("status LostAutoAbility: the unit's AUTO abilities do not trigger", "exe"),
    197: ("status LostContAbility: the unit's CONT abilities do not apply (from an effect)", "exe"),
    292: ("player status CannotNormalRide: no ride in the ride phase", "exe"),
    74: ("player status CannotCallGuardianGradeGE: no guardians of grade >= amount from hand", "exe"),
    144: ("player status CannotGCallSentinel: no Sentinels to GC", "exe"),
    140: ("player status CannotGCallNormalUnit: no normal units to GC from hand", "exe"),
    344: ("player status CannotPlayOrder", "exe"),
    202: ("player status CannotRideGradeGE: no ride of grade >= amount cards passing the (replace) pair", "exe"),
    191: ("status CannotPlay: this card cannot be played (card rule)", "exe"),
    72: ("status 40 GetTripleDrive: the unit gets \"Triple Drive!!!\" (base drive 3)", "exe"),
    164: ("FightActRemoval: remove the targets from the game", "exe"),
    182: ("FightActExchange: the target and this unit (or the two targets) exchange circles", "exe"),
    45: ("status Power: + amount2 per `amount` cards in your soul (per_x query zone 9)", "exe"),
    367: ("status Power: + amount2 per card in your soul (per_x query zone 9)", "exe"),
    445: ("mod engine: player status 495 Stray Garden (the World, CONT on your player card)", "known"),
    24: ("FightActImprison: the opponent's targets into your Prison (only with a Prison in your order zone; result 5)",
         "exe"),
    318: ("status 174 TreatOnlySpecifyClan: this card is only from clan `amount` while the CONT holds (Game.only_clan)",
          "exe"),
    54: ("status 26 CanInterceptFromBackCircle: this unit can intercept from the back row", "exe"),
    93: ("status 52 DriveCheck: this rear-guard performs drive checks when it attacks", "exe"),
    118: ("status 58 CannotOpponentRetreat: cannot be retired by the opponent's card effects", "exe"),
    46: ("player status 22 GuardianCallLowerLimit: calls from hand to GC only N or more at the same time", "exe"),
    187: ("status 2 Critical: the critical becomes N (increase or decrease to N)", "exe"),
    188: ("status 6 Drive: the drive becomes N", "exe"),
    240: ("status 1 Power: + amount2 per `amount` grades of select 0's last card (per_x case 0x1402f7a5a)", "exe"),
    246: ("status 124 TreatOnlySpecifyCard: this card's name is only card `amount`'s (card rule, Game.names)", "exe"),
    190: ("FightActOperation: operate the targets (events 182 / 183 / 312; a Product also 274 + history 21)", "exe"),
    84: ("FightActPutOrderZone: the targets into your order zone (events 13/20/151/380/163/170/275/143/262/461)", "exe"),
    34: ("player status 18 DarkNight (the 1-World half of the World CONT; the count split is from the text)", "inferred"),
    35: ("player status 19 AbyssalDarkNight (2+ Worlds; the count split is from the text)", "inferred"),
    108: ("status Power: + amount2 per World (category 2) in your order zone (per_x zone 0x2A, criterion 0xC)", "exe"),
    400: ("status Power: + amount2 per Sound System (category 0x17) in your order zone", "exe"),
    419: ("status Power: + amount2 per category-0xF order in your order zone", "exe"),
    86: ("status Power: + amount2 per face-up order card in your bind zone (per_x zone 0xA, criterion 9)", "exe"),
    304: ("status Power: + amount2 per face-up order card in your bind zone (jumps into 86's code)", "exe"),
    418: ("status Power: + amount2 per Set order in your order zone (per_x zone 0xC, criterion 11 = 3)", "exe"),
    110: ("status Power: + amount2 per Set order in your order zone (zone 0x2A, criterion 11 = 3)", "exe"),
    274: ("status Power: + amount2 per Set order in your order zone (as 110)", "exe"),
    413: ("status Power: + amount2 per Set order in your order zone (as 110)", "exe"),
    275: ("status 145 UnisonDress: the {i:35} state for the duration (3 = until end of this fight)", "exe"),
    77: ("player status 44 CannotRide: you cannot ride cards passing the (replace, replace_value) pair", "exe"),
    325: ("status 177 SelfUnitNumSelfMythiarqAbility: counted as `amount` units for a Mythiarq card's count", "exe"),
    231: ("status 116 CanRideOnlySpecifyNameGrade3: only ridden from a grade 3 card with name part `amount`", "exe"),
    343: ("status 189 CannotCallSelfVanguardNameNoSub: cannot be ridden; called to RC / GC only with a vanguard that has "
          "name part `amount`", "exe"),
    376: ("status 207 CannotMoveOtherCircle: the unit cannot be moved to another circle", "exe"),
    363: ("status 154 AppendStartupAbility: the unit gets hidden row `amount` (an ACT) while the CONT holds", "exe"),
    6: ("FightActCounterCharge: the targets (chosen face-down damage cards) turn face up", "exe"),
    16: ("player status 10 FinalRush: you are in Final Rush for the duration", "exe"),
    218: ("player status 111 FinalBurst: you are in Final Burst for the duration", "exe"),
    99: ("status 12 Grade: this card gets grade +`amount` (added: card_grade 0x140116e30; CONT in its zones, or until the duration)", "exe"),
    236: ("status 119 TreatSpecifyCard: also regarded as card `amount` (names, filters 1 / 3, persona ride)", "exe"),
    166: ("status 84 RidedTreatSpecifyCard: regarded as card `amount` when rode upon (persona ride)", "exe"),
    92: ("status 51 PersonaRideFromHand_NR_AN: a normal ride from hand onto it by another name (replace filter) is a "
         "persona ride", "exe"),
    19: ("status 13 GetBoost: the targets get Boost (CONT or until the duration ends)", "exe"),
    70: ("status 38 GetIntercept: the targets get Intercept", "exe"),
    130: ("CONT status 62 GetFriend: the targets are \"Friends\" (read by condition 84)", "exe"),
    174: ("remember the targets for a later select on zone 0x3F (engine 10.6.94: every unit an unlock noted)", "exe"),
    7: ("Soul Charge", "known"), 8: ("reveal", "known"), 17: ("{STAND}", "known"),
    20: ("put into the drop zone", "known"), 26: ("deal N damage to the chosen vanguard", "inferred"),
    28: ("return to hand", "known"), 29: ("call as {REST} to separate RCs", "inferred"),
    49: ("bind the top N of the deck", "known"), 56: ("CONT: power per matching rear-guard", "inferred"),
    73: ("your opponent cannot call to GC from hand this battle", "inferred"), 75: ("move to the chosen open RC", "known"),
    80: ("CONT: power per opponent's open RC", "inferred"), 94: ("{REST}", "known"),
    136: ("call the matching revealed cards to GC at {REST}", "inferred"),
    138: ("exchange the positions of two rear-guards", "inferred"),
    146: ("cannot {STAND} during the next stand phase", "known"), 243: ("bind face down", "known"),
    247: ("unlock", "inferred"), 257: ("power per matching card in your bind zone", "inferred"),
    268: ("CONT: your units cannot boost this unit", "known"), 269: ("CONT: power per same-clan rear-guard", "inferred"),
    270: ("CONT: Restraint (cannot attack)", "known"), 271: ("loses Restraint", "known"),
    1966: ("ours (pr04.c, add-on vt77, 2026-11-24): + the ORIGINAL (printed) power of your front-row units (PR04 VZ/001)", "known"),
    1969: ("mod engine (gc1.c P3, GC1_P3 test build; was 966): CONT status 620 = its OWNER's card effects do nothing to it (it can be chosen)", "known"),
    1970: ("mod engine (gc1.c P3, GC1_P3 test build; was 967): CONT status 621 = trigger effects of its owner do nothing to it", "known"),
    281: ("status 0x96 CannotNormalCallGuardianGradeEqual: no guardian of grade == amount from hand (0x140132c08)", "exe"),
    1945: ("G test gc1.c: status 590 on a player card: all of that player's trigger effects nullified (eb09.c check)", "known"),
    288: ("CONT: power per same-clan card in soul", "inferred"), 313: ("loses Twin Drive!!", "known"),
    319: ("the top card face down into the damage zone", "known"), 334: ("CONT: power per your open RC", "inferred"),
    359: ("CONT: cannot attack a rear-guard", "known"), 382: ("CONT: this card is also a <<clan amount>>", "known"),
    440: ("mod engine: nullify 'cannot be hit'", "known"), 441: ("mod engine: Legion mate (legion.c)", "known"),
    442: ("mod engine: record the Legion", "known"), 520: ("mod engine: declare the chosen card's name", "known"),
    530: ("mod engine: repeat from step `amount` (bt12_e1.c)", "known"),
    900: ("mod engine: opponent's locked cards stay locked (nounlock.c, 560 until 10.6.89)", "known"),
    906: ("mod engine: the chosen locked cards stay locked (bt17.c)", "known"),
    908: ("mod engine: the opponent's Legion mate leaves to the drop zone at this end phase (bt17.c)", "known"),
    907: ("mod engine: the opponent's next trigger check has no effect (bt17.c)", "known"),
    910: ("mod engine: you get an additional turn (extraturn.c, retail turn queue)", "known"),
    101: ("your opponent cannot call cards with the same grade as select 0's cards from hand to GC (D-BT03/024)", "known"),
    913: ("mod engine: power - the original power of the first card chosen in select 0 (geb01.c, 10.6.158)", "known"),
    1944: ("mod engine (gc1.c, test build): power + the original power of the first card chosen in select 0 (913 turned)", "known"),
    1947: ("mod engine (gc1.c, test build): power + amount x your soul, summed per card per turn (condition 1083)", "known"),
    1950: ("mod engine (gc1.c, test build): power + amount x every card this resolution retired (both sides; G-BT08/036)", "known"),
    1960: ("mod engine (gc1.c, test build, gfix): Gear Groovy: note each target's first AUTO; the next action-88 grants of this "
          "resolving card this turn give those AUTOs instead (G-CB04/003 #1)", "known"),
    1963: ("mod engine (gunits.c, test build, gfix-engine-5): place the chosen card on your (VC) as a heart of your G unit "
          "(the game's attach 263, no 141 / 142; G-BT09/020 Artiom #2)", "known"),
    1964: ("mod engine (gunits.c, test build, gfix-engine-5): if 963 placed a card this resolution, it is the G unit's heart and "
          "your other heart cards go into the drop zone (the game's action 20)", "known"),
    1965: ("mod engine (gunits.c, test build, gfix-engine-6): as 964, but only your heart cards named like card <amount> go, to "
          "the bottom of your deck (the game's action 41; G-BT04/035 Balih's granted ACT)", "known"),
    1957: ("mod engine (gc1.c, test build, gfix E3): the targets are turned face down (G zone / damage zone cards)", "known"),
    1955: ("mod engine (gc1.c, test build, gfix E2): status 592 on that player card (CONT): Stride-cost discards count grade +2 "
          "(not bound; G-BT09/024 Bahariya)", "known"),
    1956: ("mod engine (gc1.c, test build, gfix E2): status 593 on that player card (CONT): Stride-cost discards count grade +3 "
          "(not bound; G-LD01/003 Diablo; the G unit's name is not checked)", "known"),
    1951: ("mod engine (gc1.c, test build): status 591 on that player card (CONT): Stride-cost discards count grade +3 and are bound "
          "face up (G-BT07/010 Chronofang)", "known"),
    1952: ("mod engine (gc1.c, test build): until end of turn the units in this unit's column lose Resist and cannot gain it "
          "(G-BT08/104 Pichan)", "known"),
    1953: ("mod engine (gc1.c, test build): your vanguard's next ability with CB4+ and SB6+ costs [0] this turn (G-BT07/104 Hyakko)",
          "known"),
    1968: ("mod engine (gunits.c GU_STRIDE_EFFECT, test build): the first chosen G zone card strides on your VC (no cost)", "known"),
    1977: ("mod engine (gc1.c g-text-only, test build): you get an additional turn without its ride phase; this card is noted for condition 1097 (G-BT14/005 Heritage)", "known"),
    1992: ("gx_cardmods.c: opponent's vanguard ignores power, boost and attachment changes; guardian shield still adds", "known"),
    1948: ("mod engine 10.6.200 (gunits.c): the chosen card is the G unit's heart (Stride onto Legion; a CPU keeps the rule pick)", "known"),
    1949: ("mod engine (gc1.c, test build): this unit becomes successful (event 947, once per turn)", "known"),
    1946: ("mod engine (gc1.c, test build): the first target into its owner's G zone face up (the game's 207 Unstride act "
          "redirected to RemoveCard / AppendCard); it counts as a G unit for Generation Break (G-BT06/104)", "known"),
    919: ("G test engine (gc1.c): Engorge - count this resolution's retires for the target, event 915", "known"),
    1971: ("G test engine (gc1.c touken 1971): status 622 on your player card: Stride-cost discards grade +2 while a Taroutachi G unit strides", "known"),
    1973: ("G test engine (gc1.c g-gaps-5): status 624 on this hand card: it may be discarded as grade `amount` for the Stride "
           "cost of a G unit with name part replace_value (stride_grade, STRIDE_AS_GUNITS)", "known"),
    1972: ("G test engine (gc1.c g-gaps P2): status 623 on your player card: your Stride of a G unit matching the pair may pay the "
           "offering card's hidden row `amount` step 0 cost 0 instead of the discard (engine._alt_stride_row)", "known"),
    918: ("G test engine (gc1.c): stat action amount (1/2/3) x amount2 per card the effect's condition selector finds (Super 912)", "known"),
    901: ("mod engine: you win the game (winaction.c)", "known"), 902: ("mod engine: put on RC, not called (facedown.c)", "known"),
    903: ("mod engine: the unit being attacked changes (redirect.c)", "known"),
    914: ("mod engine (tleap.c, 10.6.158): remember the cards chosen in select 0 as time-leaped (filter 905)", "known"),
    915: ("mod engine (gc1.c, 10.6.158 test build): also regarded as select 0's first card (action 236 with its id)", "known"),
    916: ("mod engine (gc1.c, 10.6.158 test build): your LB5 abilities count as LB4 while this unit is on an RC", "known"),
    917: ("mod engine (gc1.c, 10.6.158 test build): CONT, this unit cannot be retired by your card effects (retire_allowed)", "known"),
    315: ("CONT: power per your other unit with this card's name on VC / RC (exe status Power; retail BT04/079)", "known"),
    904: ("mod engine: this player used slot `amount` in this battle (oncebattle.c, 10.6.91)", "known"),
    909: ("mod engine: this player used turn slot `amount` this turn, noted with the first target (approxfix.c, 10.6.137)", "known"),
    1: ("power", "known"), 2: ("shield", "known"), 3: ("critical", "known"), 4: ("call to RC", "known"),
    5: ("draw", "known"), 9: ("look at the top N", "known"),
    10: ("put into hand", "known"), 11: ("reveal and put into hand", "known"), 12: ("shuffle", "known"),
    13: ("cannot be hit until end of battle", "known"), 14: ("rear-guards cannot be chosen by the opponent", "inferred"),
    15: ("retire", "known"), 18: ("give a CONT (hidden row)", "known"), 21: ("can attack from the back row", "inferred"),
    22: ("put into soul", "known"), 23: ("drive +N", "inferred"), 25: ("delayed: end of that battle", "known"),
    27: ("discard", "known"), 31: ("heal", "inferred"), 39: ("top of deck", "known"), 41: ("bottom of deck", "known"),
    52: ("cannot attack (Lord)", "inferred"), 58: ("battles every front row unit", "inferred"),
    65: ("delayed: end of that turn", "known"), 71: ("cannot intercept", "inferred"),
    88: ("give an AUTO/ACT (hidden row)", "known"), 105: ("return to the deck", "inferred"),
    114: ("+N power for each card paid", "inferred"), 128: ("turn a damage card face up", "inferred"),
    132: ("ride (stand)", "known"), 135: ("gets the power of the chosen unit", "inferred"),
    137: ("top of deck into damage", "inferred"), 160: ("persona ride also powers the back row", "inferred"),
    167: ("ride as rest", "known"), 178: ("can be played from drop", "inferred"),
    179: ("to the deck bottom instead of the drop", "inferred"), 208: ("activate persona ride", "inferred"),
    209: ("power + the retired token's power", "inferred"), 221: ("put a Dragontree marker", "inferred"),
    242: ("lock", "inferred"), 280: ("rear-guards cannot be moved by the opponent", "inferred"),
    287: ("you cannot persona ride this turn", "inferred"), 289: ("Energy Charge", "known"),
}
EVENTS = {
    700: "this card is put in the gauge zone by an [Arma Arms] ability (author's dzbt12_e1.c, fired by action 640)",
    209: "this unit's attack hits a vanguard (damage step 0x1400d150c; grade compare on the vanguard hit)",
    105: "this unit is placed on RC other than from hand (RC placed events 0x1403153d4)",
    229: "a normal unit is revealed by the ability of your vanguard (FightActReveal 0x14033a519, source on VC)",
    141: "this card is Scouted (FightActScout 0x1400f4607)",
    311: "at the beginning of your guard step (FightBtlGuardStep 0x1400d435d, no subject check)",
    314: "another of your units' attack hits a vanguard (damage step 0x1400d1610)",
    343: "an attack hits a vanguard in the battle this unit boosted a vanguard (damage step 0x1400d1955, source = attacker)",
    346: "your rear-guard becomes {REST} (FightActRest 0x140337739)",
    389: "your other rear-guard is put into the drop zone during your end phase (FightActPutDrop 0x140333df4)",
    394: "this unit is put into the drop zone from RC during your opponent's turn (FightActPutDrop 0x140333e3c)",
    416: "this unit is put into the drop zone from RC during your battle phase (FightActPutDrop 0x140333e22)",
    418: "this unit boosts a unit attacking a vanguard (FightActBoost 0x1400e4eea, source = attacker)",
    419: "the drive check of the vanguard this unit boosted reveals a card (trigger check 0x1400cb39d; grade compare)",
    630: "ours (README, lbt02_e4.c): never fired; the drive check resolves the first such {Drop} row of the checking "
         "player as an extra trigger effect before the trigger's own effects (Game._extra_trigger_effect)",
    39: "the attack of a vanguard this unit boosted hits (damage step 0x1400d1909, to each booster)",
    92: "at the end of the battle this unit attacked a grade 3 or greater vanguard (close_step_events 0x1400d04cd)",
    204: "cards were put into your soul by one act, one of them a rear-guard, during your turn; the trigger's grade "
         "field compares how many (FightActPutSoul 0x140335e77, dispatcher case 0x1402d5d0a)",
    217: "you Final Burst (status_append 0x14032aea7: status 111 appended)",
    249: "this unit is placed on RC by the overDress ability (FightActAbilityOverDress state 6, 0x140323008; the "
         "XoverDress act 0x1400c57b0 fires 153 instead)",
    253: "you Final Rush or Final Burst (status_append 0x14032aebd / 0x14032aed9: status 10 or 111 appended)",
    319: "any player's unit is retired from a front row RC in this unit's column during your turn (FightActRetreat "
         "0x140338c60 / c70, dispatcher case 0x1402d5dba)",
    915: "mod engine (gc1.c, test build): this unit becomes engorged (action 919)",
    944: "mod engine (gc1.c, test build): your card is put into your drop zone from your damage zone (any cause)",
    946: "mod engine (gc1.c, test build): your rear-guard's power becomes N or greater (Success; N = trigger filter 26 / grade)",
    947: "mod engine (gc1.c, test build): this unit becomes successful (action 1949)",
    948: "mod engine (gc1.c, test build): this unit becomes charging (action 1949 amount 2)",
    949: "mod engine (gc1.c, test build): your OTHER rear-guard becomes charging (action 1949 amount 2)",
    945: "mod engine (gc1.c, test build): this card is put into the drop zone from your damage zone",
    1950: "mod engine (gc1.c, test build): this card is put into the drop zone from your deck",
    1954: "mod engine (gc1.c, test build): this card is put into the damage zone (any cause; gfix E1)",
    1955: "mod engine (gc1.c, test build): this card is put into the G zone from VC (end-of-turn return; gfix E3)",
    1963: "mod engine (gc1.c, G guardian package): this card is discarded from hand for the cost of calling a G guardian (source = it)",
    1958: "mod engine (gc1.c, test build): your card is put into your soul (any cause; gfix E4)",
    1962: "mod engine (gc1.c gfix round 2, test build): your card is chosen by your opponent's card effect (359 re-fired)",
    1960: "mod engine (gc1.c, test build): your opponent puts a card on GC during the battle THIS unit attacked (428 re-fired)",
    1961: "mod engine (gc1.c, test build): this unit {REST}s while an ability of its owner resolves (346 re-fired; gfix E5)",
    1959: "mod engine (gc1.c, test build): your card is put into your soul by a Revelation (keyword 69) row (gfix E4)",
    1951: "mod engine (gc1.c, test build): your vanguard becomes blazing (action 18 gives it a keyword-54 row; first time this turn)",
    1952: "mod engine (gc1.c, test build): any fighter's card is put into the bind zone (fired to both players)",
    1953: "mod engine (gc1.c, test build): your opponent's rear-guard is put into the drop zone by a card's effect (177 re-fired)",
    914: "mod engine (gc1.c, test build): a card is put into your opponent's hand from their bind zone (Afterimage)",
    918: "mod engine (gc1.c, test build): a rear-guard (either player's) is locked; with 0x103 = another rear-guard",
    919: "mod engine (gc1.c, test build): at the beginning of your opponent's main phase (58 re-fired to the other player)",
    913: "mod engine (gbt01.c, 10.6.158 test build): your rear-guard is put into your deck (bottom) by an effect of your card "
         "(G-BT03/016 Yasuie)",
    916: "mod engine (otherev.c E16, test build): your rear-guard is put into your soul, any cause (201 re-fired to the "
         "owner's cards; G-BT06/079 Artilleryman)",
    917: "mod engine (otherev.c, test build): your OTHER rear-guard is retired (put into the drop zone) for the cost of your "
         "card's ability (34 re-fired to the owner's cards; G-BT06/058 Abyss Summoner)",
    941: "mod engine (gc1.c, test build): a grade 3 or greater unit is placed on your opponent's VC (82 re-fired to the other "
         "player; G-zone rows hear it with circle 23: G-BT06/104 Twitterun)",
    912: "mod engine (gpower.c, 10.6.158 test build): this unit's power is increased by an effect of your card (status-append "
         "hook; G-EB01/012, 024, 028)",
    425: "your opponent's unit is placed on RC by a card's effect during your turn (dispatcher case 0x1402d5d47, gate base "
         "opponent / turn you; vgsim fires it with the effect placings, 2026-11-13: G-CMB01/039 Elro, DZ-BT06/054)",
    428: "your card is put on GC by you (guardian placed events 0x1403160fd: the card's owner is the act's player)",
    326: "your opponent's front row unit becomes {STAND} (FightActStand 0x14033dea6, dispatcher case 0x1402d539a)",
    327: "your opponent's unit is placed on a front row RC (placed events 0x140315ae7)",
    292: "this unit boosts (FightActBoost 0x1400e4eba, once per boosted unit; the grade is the boosted unit's)",
    168: "your rear-guard is placed by a vanguard's ability (placed events 0x14031575b)",
    405: "your unit is placed on RC in this unit's column by a vanguard's ability (0x14031576e, case 0x1402d5b5d)",
    325: "your other unit in this unit's column becomes {STAND} by your card's ability (FightActStand 0x14033dd28)",
    435: "any player's unit is retired by your vanguard's ability (FightActRetreat 0x140338e94)",
    436: "any player's unit becomes {STAND} by your vanguard's ability (FightActStand 0x14033dd61)",
    207: "this card is put into the drop zone from hand during your turn (FightActPutDrop 0x140333dc2)",
    241: "this card is put into the drop zone from RC or hand during your battle phase (0x140334239)",
    276: "this card is placed on RC from the deck during your turn (placed events 0x1403155cf)",
    459: "your unit is placed on RC during the battle phase (0x140315b0c, dispatcher case 0x1402d60f2)",
    441: "your unit in this unit's column becomes {STAND} by an ability (FightActStand 0x14033dd87)",
    378: "your other unit is placed on the RC this unit is on by your vanguard's ability (FightActCall 0x1403307e6)",
    408: "your other unit is placed on the RC this unit is on (FightActCall 0x1403307f6)",
    359: "this unit is chosen by the ability of a card in your order zone during your turn (0x14031aa3d)",
    481: "mod engine (dzbt10_e1.c): your vanguard was chosen by the ability of your card in your order zone",
    10: "at the end of the battle your drive check revealed a grade 3 (close step 0x1400d01d5: sub_14014e2d0)",
    66: "at the end of the battle your drive check revealed a grade 3 or greater card (0x1400d022d)",
    67: "at the end of the battle your drive check revealed a trigger unit (0x1400d0275: sub_14014e3f0)",
    142: "at the end of the battle your grade 3 unit attacked (0x1400d0346)",
    90: "this unit boosts a grade 3 or greater unit (FightActBoost 0x1400e4ca1)",
    250: "this unit boosts in the overDress state (0x1400e4dd7: card_state_23)",
    308: "the attack of a unit dominated by you hits (damage step 0x1400d17a4)",
    180: "this unit is placed on RC from the deck or hand (RC placed events 0x1403155ff)",
    44: "your opponent's card is placed on RC from the Prison (0x14031561c)",
    291: "a unit is placed on RC by the ability of your grade 3 or greater vanguard, not in the battle phase (0x1403157fa)",
    392: "this card is put as a regress gauge (FightActPutGauge 0x1400ed086: kind 4)",
    447: "your card is put as a plant gauge (0x1400ed366: kind 1)",
    216: "this card is put into soul from the order zone / Prison / Scout (FightActPutSoul 0x140335b9c)",
    97: "your rear-guard is put into soul by a vanguard's ability (0x14033666d; case 0x1402d62fa)",
    430: "this unit is returned to hand from an RC during your turn (FightActReturnHand 0x1400f3c75)",
    387: "this Malwyrm unit is placed on VC (vanguard_placed_events 0x140315c75: card_is_malwyrm)",
    388: "this Malwyrm unit attacks (attack step 0x1400ce2c9)",
    612: "mod engine (lbt02_e2.c): your card is put into soul from hand by the ability of your vanguard",
    476: "mod engine: at the beginning of your drive step",
    480: "mod engine (dzbt10_e1.c): this card was revealed from your deck and put into your hand by your card's ability",
    613: "mod engine (lbt02_e2.c): your card is put into soul from hand by your vanguard's ability, in your main phase",
    478: "mod engine (markers.c): a unit was put on a circle with your Bomb marker",
    479: "mod engine: at the end of your opponent's turn, a unit is on a circle with your Bomb marker",
    471: "mod engine: a Bomb marker was removed from one of your opponent's circles",
    53: "your card is soul charged (FightActSoulCharge 0x14033da76)",
    56: "a card is soul charged by your card's effect (0x14033da87)",
    231: "this card is unlocked during your turn (FightActUnlock 0x1400eb2bc)",
    233: "your other card is unlocked (0x1400eafd1)",
    285: "your other unit is returned to hand from an RC by an effect (FightActReturnHand 0x1400f4415)",
    448: "this gauge is discarded during your turn (discard_act 0x140331688: previous position 35)",
    449: "this gauge is discarded (0x140331698)",
    446: "your unit is attacked, at the beginning of the guard step (FightBtlGuardStep 0x1400d4420)",
    466: "your opponent's unit moves to GC (FightActMoveGuardian 0x140316119)",
    99: "this card is Armed (FightActAbilityEquipment 0x1400c2319)",
    18: "this unit is Armed (0x1400c2335)",
    383: "your card is Armed (0x1400c234d)",
    17: "the unit armed with this card is attacked (attack step 0x1400ce49d; fired to that vanguard's Arms)",
    115: "this Song is sung (FightActSing 0x1400f4db1)",
    470: "mod engine: this unit became [Mental Pollution] during your turn",
    475: "mod engine: your opponent discarded from hand by your card's ability during your ride phase",
    477: "mod engine: this card was Soul Blasted for the cost of your card's ability",
    482: "mod engine (dzbt10_e1.c): this unit was retired from GC by an ability (matched like 301)",
    540: "mod engine (dzbt11_e1.c): this card is bound by the ability of your vanguard",
    541: "mod engine: your card is bound (any source)",
    542: "mod engine: your card is bound during your main phase",
    552: "mod engine (dzbt11_e2.c): this card was placed on RC from an order zone (shortcut: GC not fired)",
    560: "mod engine (dzbt11_e3.c): your damage check revealed a card",
    322: "your damage check revealed a trigger unit other than heal (FightActPhaseTriggerCheck 0x1400cb451)",
    580: "mod engine (dzbt11_e5.c): this unit is retired from a front-row RC by the ability of your vanguard",
    581: "mod engine: your other unit is returned to hand from an RC in this unit's column",
    582: "mod engine: this unit was put on GC from an RC (intercept or an ability's move)",
    610: "mod engine (lbt02_e2.c): this unit is put on GC from hand (shortcut: from the deck not fired)",
    611: "mod engine: your unit intercepts from another RC in this unit's column",
    614: "mod engine: your unit is placed on RC from soul by the ability of your vanguard",
    410: "this unit becomes hollowed (FightActAppendAdditional 0x14032b0ef: status 208 given)",
    411: "this unit becomes hollowed other than during the battle phase (0x14032b127)",
    412: "this hollowed unit is retired from RC (FightActRetreat 0x140338cfb: card_is_hollow)",
    413: "at the end of the battle this unit boosted, and it was placed from the drop this turn (close step 0x1400d069c; "
         "sub_1402d8300: history 51 of this card)",
    126: "your opponent's rear-guard is retired during the battle this unit attacked (FightActRetreat 0x140338f48)",
    127: "your opponent's unit is retired from GC during the battle this unit attacked (0x140339034)",
    177: "this unit is retired from RC by a card's effect (0x140338dd2; either player's source)",
    355: "this unit is retired from RC by your opponent's card's effect (0x140338dc2; sub_1402d8590)",
    323: "your rear-guard is retired by your opponent's card's effect (0x140338df5)",
    367: "this unit is retired from RC by a card's effect during your turn (0x140338e3b)",
    310: "at the beginning of your opponent's ride phase (FightRidePhase 0x1400dd4c4, after 9)",
    135: "this unit is placed on VC by a {i:28} (keyword 11) ability (vanguard_placed_events 0x140315f1a)",
    136: "this unit is placed on VC by a {i:28} ability, as the vanguard (0x140315f45)",
    179: "placed on VC by a {i:28} ability (0x140315f64)",
    272: "this card is discarded for the ride deck's cost, riding a grade 3 (FightActPhaseUseRideDeck)",
    284: "this card is discarded for the ride deck's cost (FightActPhaseUseRideDeck)",
    186: "your G unit strides (FightActStride)", 300: "your G unit strides (FightActStride)",
    187: "this card is discarded for the cost of Stride",
    154: "this card becomes an originalDress (FightActAppendDressOwner)", 153: "this unit is placed on RC by {i:29}",
    8: "this unit in the {i:23} state attacks a vanguard", 185: "this unit in the {i:29} state attacks a vanguard",
    224: "this unit in the {i:29} state attacks", 271: "this unit in the {i:29} state {STAND}s by an ability",
    148: "you soul blast N or more at the same time for your card's cost (soul_blast_act; trigger grade = count)",
    206: "you soul blast N or more at the same time for your vanguard's cost", 462: "you soul blast N or more at the "
    "same time for your vanguard's cost (filter on it)", 211: "a trigger unit is soul blasted for this card's cost",
    208: "this card is put into the drop zone from the order zone during your turn (FightActPutDrop)", 75: "this card "
    "is put into the drop zone from the order zone", 313: "your card is put into the drop zone from the order zone",
    23: "your drive check reveals a trigger unit (0x1400cb040; drive checks only)", 225: "a trigger unit is revealed "
    "by the drive check of the battle this unit attacked", 104: "your drive check reveals a card (filter)",
    32: "this card is revealed for your drive check",
    200: "this unit is placed on an RC with a unit (FightActCall; filter on that unit)", 324: "this unit is placed on "
    "an RC with a unit (filter on it)", 444: "this unit is placed on an RC with a token unit",
    407: "your other card is bound by your vanguard's ability (FightActBind)", 431: "this unit is bound from RC by "
    "your vanguard's ability", 440: "this card is bound from the order zone by your vanguard's ability", 240: "your "
    "rear-guard is bound by this card's effect", 320: "this unit is bound from RC during your turn", 464: "this unit "
    "is bound from RC during your turn", 128: "this card is bound", 334: "this card is bound other than by a card "
    "with its name", 382: "your opponent's rear-guard is bound during your turn", 450: "your other rear-guard is "
    "bound during your turn",
    280: "this card is discarded by an ability during your turn (discard_act)", 384: "this card is discarded by your "
    "vanguard's ability during your turn", 348: "this card is discarded by your card's ability during your turn",
    353: "this card is discarded by your own card during your turn", 362: "your card is discarded by a card's "
    "ability during your turn", 106: "this card is discarded during your turn", 386: "this card is discarded outside "
    "the battle phase",
    33: "your other unit {STAND}s by an ability (FightActStand)", 95: "a unit in this unit's column {STAND}s by an "
    "ability", 125: "this unit {STAND}s by an ability", 181: "your unit {STAND}s by your card's effect", 235: "your "
    "unit {STAND}s by your card's effect", 293: "your other rear-guard in this unit's column {STAND}s by an ability",
    194: "a unit in this unit's column {STAND}s (your card)", 78: "your rear-guard {STAND}s", 460: "your opponent's "
    "rear-guard {STAND}s during their battle phase", 297: "this unit {STAND}s",
    71: "your opponent's rear-guard is retired during your turn (FightActRetreat)", 88: "your rear-guard is retired "
    "during your turn", 89: "this unit is retired during your opponent's turn", 108: "your other rear-guard is retired "
    "during your opponent's turn", 329: "this unit is retired during your turn", 415: "your rear-guard is retired",
    199: "this unit is retired by your card's effect (filter on the source)", 188: "your rear-guard is retired by an "
    "effect", 396: "your rear-guard is retired by an effect", 96: "this unit is retired by your vanguard's ability "
    "during your turn", 34: "this unit is retired for the cost of your card's ability", 332: "your opponent's "
    "rear-guard is retired",
    397: "this unit is retired from RC during your battle phase", 134: "this unit boosts (grade on the boosted unit)",
    93: "this unit attacks a grade 3 or greater unit", 375: "your vanguard attacks (grade on the attacked unit)",
    65: "this unit attacks a vanguard (grade on it)", 84: "your other rear-guard attacks a vanguard", 248: "your "
    "rear-guard attacks a vanguard from the back row", 370: "this unit attacks a vanguard while not boosted",
    267: "your unit attacks a vanguard", 59: "your vanguard is attacked", 244: "your vanguard is attacked (grade)",
    339: "your vanguard is attacked by your opponent's rear-guard", 398: "your other unit is attacked", 111: "your "
    "unit is attacked", 68: "this unit is placed on RC during your main phase", 76: "this unit {STAND}s by your card's "
    "ability (filter on the source)",
    445: "this unit leaves the RC (bind, gauge, order zone, ride deck, deck, hand, GC, damage, soul, retire)",
    191: "this card is put into soul by your card's ability during your turn", 403: "this card is put into soul by "
    "your card's ability during your turn", 138: "this unit is put into soul by your card's ability (filters on the "
    "source)", 222: "your card is put into soul by your card's ability", 281: "a card is put into your soul during "
    "your main phase", 427: "your card is put into soul by your card's ability", 331: "this unit is put from RC into "
    "soul during your battle phase", 201: "this unit is put into soul from RC", 259: "this unit is put from RC into "
    "soul during your turn", 264: "this card is put into soul from RC or hand", 203: "this card is put into soul from "
    "the deck or RC during your turn", 212: "this card is put into soul from the deck", 368: "this card is put into "
    "soul from the deck during your turn",
    72: "you play an order (FightActAbilityPlayOrder; your card)", 349: "you play an order during your turn",
    98: "you play a normal order", 236: "you play a normal order (grade compare)",
    # close_step_events 0x1400cffd0 (Game._close_events)
    130: "end of the battle your back row center rear-guard attacked", 221: "end of the battle your other rear-guard "
    "in this unit's column attacked", 318: "end of the battle your rear-guard attacked", 129: "end of the battle your "
    "vanguard attacked", 158: "end of the battle your vanguard attacked (grade compare)", 37: "end of the battle your "
    "unit attacked a vanguard", 167: "end of the battle this unit's attack hit a vanguard", 290: "end of the battle "
    "this unit was attacked by a rear-guard", 304: "end of the battle your unit was attacked and not hit",
    417: "end of the battle this unit was attacked", 299: "end of the battle this unit attacked (grade on the attacked "
    "unit)", 121: "end of the battle this unit boosted a vanguard", 160: "end of the battle this unit boosted a "
    "rear-guard", 107: "end of the battle this unit attacked while boosted", 347: "end of the battle this unit "
    "attacked while boosted (grade / filter on the booster)", 305: "end of the battle your vanguard attacked and did "
    "not hit", 49: "end of the battle this unit attacked a rear-guard", 357: "end of the battle your back row "
    "rear-guard attacked", 21: "end of the battle this unit boosted",
    145: "your vanguard is placed by riding (the old vanguard: grade compare)", 184: "your grade 3 or greater "
    "vanguard is placed by riding (the old vanguard: grade compare)", 282: "this unit is placed by riding (filter / "
    "grade on the old vanguard)", 277: "this unit is placed by riding from a unit in the {i:35} state", 42: "your "
    "vanguard is placed", 321: "your vanguard is placed during your battle phase", 379: "your vanguard is placed "
    "from the deck", 404: "your vanguard is placed during your turn", 371: "your vanguard is placed during the battle "
    "phase", 82: "your grade 3 or greater vanguard is placed", 426: "your unit is placed on VC", 341: "your vanguard "
    "is placed during your ride phase",
    # RC-placed events (sub_140315350, Game._rc_placed_events)
    133: "this unit is placed on a front row RC from hand", 438: "this unit is placed on RC from hand during your turn",
    74: "your opponent's unit is placed on RC", 51: "this unit is placed on the back row center RC from the drop zone",
    258: "this unit is placed on RC from the drop zone during your turn", 465: "your unit is placed on RC from the drop "
    "zone by your card's effect", 137: "your unit is placed on RC from the drop zone", 338: "this unit is placed on RC "
    "from the soul by your card's effect", 443: "your other unit is placed on RC from the soul during your turn",
    198: "this unit is placed on a back row RC from the soul", 195: "this unit is placed on RC from the bind zone",
    243: "your other unit is placed on RC from the bind zone", 260: "your other unit is placed on RC from the bind "
    "zone", 234: "your other unit is placed on RC from the deck", 273: "this unit is placed on RC from the deck during "
    "your turn", 439: "this unit is placed on a front row RC", 442: "this unit is placed on a front row RC during the "
    "battle phase", 77: "this unit is placed on a back row RC", 238: "your card is placed on RC from the order zone "
    "during the main phase (grade)", 251: "this unit is placed on RC not by a unit's ability", 429: "this unit is "
    "placed on RC from hand not by a unit's ability", 87: "this unit is placed on RC by your vanguard's ability",
    161: "this unit is placed on RC by your vanguard's ability (grade on the source)", 157: "this unit is placed on RC "
    "from the drop zone by your vanguard's ability", 190: "this unit is placed on RC from the soul by your vanguard's "
    "ability", 196: "this unit is placed on RC from the deck by your vanguard's ability", 102: "this unit is placed on "
    "RC by a card's ability", 220: "your other unit is placed on RC by a card's ability", 223: "this unit is placed on "
    "RC by your card's ability (filters on the source)", 261: "your unit is placed on RC by your card's ability",
    103: "this unit is placed on RC not by an ability", 61: "this unit is placed on RC during your turn", 175: "this "
    "unit is placed on RC from hand during your main phase", 109: "your other unit is placed on RC during your battle "
    "phase", 456: "a unit is placed in this unit's column during your battle phase", 197: "a unit is placed in this "
    "unit's column during your battle phase", 214: "your unit is placed on RC by your vanguard's ability during the "
    "ride phase", 252: "this unit is placed on RC other than during the battle phase", 52: "your unit is placed on "
    "RC", 335: "your unit is placed on RC", 116: "a unit is placed in this unit's column (your card)", 159: "your "
    "other unit is placed in this unit's column", 114: "your other unit is placed in this unit's column",
    432: "this unit is placed on RC", 365: "your unit is placed on RC by your vanguard's ability (source on VC)",
    15: "a unit attacks (attack_declared_events; both players, filters)", 302: "your unit attacks (grade, filters)",
    374: "a unit attacks (both players, no subject check)", 25: "your vanguard attacks", 150: "your vanguard attacks "
    "(grade compare)", 178: "your vanguard attacks", 50: "your grade 3 or greater vanguard attacks", 452: "your vanguard "
    "with {i:34} attacks", 62: "your other rear-guard attacks from the back row", 83: "your other rear-guard attacks",
    36: "your grade 0 unit attacks", 55: "your grade 0 rear-guard attacks", 86: "your other unit attacks from the back "
    "row", 358: "this unit attacks from the back row center", 286: "your other unit attacks from the back row center",
    381: "your unit attacks from the back row center (grade)", 455: "your unit attacks from the back row center",
    118: "this unit attacks while boosted (the filter reads the booster)", 149: "this unit attacks without a boost",
    278: "this unit attacks without a boost in the {i:35} state", 63: "your other unit attacks", 46: "your unit "
    "attacks", 434: "a unit in this unit's column attacks (filters)",
    182: "you operate a card (FightActOperation; your card)", 183: "this card is operated",
    312: "this card is operated during your battle phase by your vanguard's ability (source filter / grade)",
    274: "your Product is operated by another card's ability (the event card is the source)",
    31: "this card is chosen by your vanguard's ability", 152: "this card is chosen by your vanguard's ability",
    399: "this card is chosen by the original ACT of your vanguard", 48: "this unit is put into soul from RC by your "
    "vanguard's ability", 373: "this unit is put into soul from RC by your vanguard's ability", 356: "this card is put "
    "into soul by your vanguard's ability", 69: "this unit {STAND}s by your vanguard's ability", 245: "this unit "
    "{STAND}s by your vanguard's ability", 122: "this unit is retired from RC for the cost of your vanguard's ability",
    202: "this unit is retired from RC by your vanguard's ability", 301: "this unit is retired from RC by your "
    "vanguard's ability", 131: "this card is discarded for the cost of your vanguard's ability", 385: "this card is "
    "soul blasted for the cost of your vanguard's ability",
    13: "this card is put into the order zone (FightActPutOrderZone sub_1400ef020, all its events)",
    20: "an order of category 2 (World) is put into your order zone", 151: "your card is put into your order zone "
    "other than from the drop zone", 380: "your card is put into your order zone", 163: "this card is put into the "
    "order zone", 170: "your card is put into your order zone", 275: "your card is put into your order zone (grade "
    "compare)", 143: "the Set order you played from hand is put into your order zone", 262: "this card is put into "
    "the order zone during your turn", 461: "your card is put into your order zone outside the battle phase",
    85: "this unit is rode upon by a grade 2 unit (ride act 0x14033aee0)",
    101: "this unit is rode upon by a grade 3 unit", 173: "this unit is rode upon (grade compare on the rider)",
    453: "this unit is rode upon during your battle phase",
    38: "at the beginning of your battle phase (FightBtlStartStep, battle number 1, no card)",
    23: "a trigger unit is revealed by your trigger check (FightActPhaseTriggerCheck; your card, this one too)",
    147: "your unit boosts a vanguard (FightActBoost; your card, this one too)",
    164: "this unit boosts a vanguard (grade compare on the boosted unit)",
    361: "this unit boosts your own vanguard",
    372: "this card is discarded from hand (discard_act, prev position hand)",
    22: "this card is discarded during your turn", 363: "your other card is discarded during your turn",
    132: "this card is discarded during your ride phase", 377: "this card is discarded during your main phase",
    79: "this card is discarded during your battle phase",
    9: "beginning of your ride phase", 24: "this unit's attack hits", 26: "this unit intercepts",
    27: "during your main phase, an opponent's rear-guard is put into the drop zone",
    28: "an attack hits in the battle this unit boosted", 40: "your vanguard's attack hits",
    43: "this unit boosts a rear-guard", 47: "put into the drop zone from GC",
    49: "end of the battle this unit attacked a rear-guard", 54: "this unit is boosted by",
    60: "stands by a card's ability", 64: "another of your units is placed on RC", 70: "beginning of your end phase",
    80: "a unit in this unit's column attacks", 81: "placed on RC from the drop zone",
    110: "placed on RC during your battle phase", 119: "your other unit is placed on VC (exe: dispatcher sub_1402d7b10)",
    120: "another of your units is placed on RC", 123: "end of the battle this unit attacked a vanguard",
    140: "placed on RC from the soul", 162: "your other unit is returned to hand from RC, only by an effect whose source is on your VC (0x1400f43cb)",
    165: "this unit attacks a grade N unit", 171: "your other unit is placed on RC from the drop zone",
    176: "your rear-guard attacks", 192: "this card is put into the drop zone from the soul",
    193: "during your turn, THIS card is put into the drop zone from the soul (exe case 0x1402d5cad; retail D-BT08/012)", 210: "placed on RC from the deck",
    230: "your grade N unit is placed on VC", 256: "your other unit is placed on RC from the deck",
    266: "beginning of your attack step", 268: "this unit's attack hits a rear-guard",
    269: "this unit's drive check reveals", 283: "placed on GC from hand",
    288: "returned to hand from RC", 294: "your vanguard's attack hits a vanguard",
    295: "your unit is placed on RC in this unit's column", 298: "during your turn, your rear-guard to the drop zone",
    303: "your vanguard's drive check reveals", 305: "close step of the battle your unit attacked",
    307: "your unit's attack hits a vanguard, this unit too (exe: sub_1402d7aa0; retail D-SS09/010)", 333: "your opponent's unit is retired from GC (exe: sub_1402d7a30)", 316: "your rear-guard's attack hits a vanguard",
    317: "you draw a card", 328: "your opponent's rear-guard is put into the drop zone by your card's effect",
    337: "this unit's drive check reveals", 342: "during your battle phase, this unit becomes {STAND}",
    345: "beginning of the guard step: this unit is attacked", 369: "during your battle phase, your unit stands",
    390: "during your end phase, this unit from RC to the drop zone", 391: "a card is put into your damage zone",
    395: "your unit is placed on RC from the soul, this unit too (exe: sub_1402d7aa0)", 401: "your unit in this unit's column becomes {STAND}, this unit too (exe case 0x1402d5418)",
    483: "mod engine: this unit performed Legion", 591: "mod engine: your unit is placed on VC in this unit's column",
    1: "placed on VC", 2: "placed on RC", 3: "this unit attacks", 4: "placed by riding on a named card",
    5: "rode upon", 6: "placed on GC", 7: "this unit boosts", 11: "end of the battle this unit attacked",
    12: "this unit attacks a vanguard", 13: "put into the order zone", 14: "this unit's attack hits a vanguard",
    16: "delayed: end of that battle", 19: "placed on RC from hand", 21: "end of the battle this unit boosted",
    30: "an attack this unit boosted hits a vanguard", 35: "delayed / given: end of that turn",
    45: "at the end of each turn (FightEndPhase 0x1400d9f20: 35 then 45 per player, 0x1400d9f7a)",
    139: "your rear-guard is placed by a card's ability (rc_placed_events 0x14031580f; gate inferred)",
    41: "this unit boosts a vanguard", 58: "beginning of your main phase", 94: "end of the battle your named unit "
    "attacked (from hand)", 100: "this vanguard is attacked", 117: "your vanguard is placed in the ride phase",
    144: "retired from RC", 213: "your rear-guard is placed in front of this unit",
    239: "your unit in the center column attacks", 242: "a locked card is unlocked (mod 0x101: opponent's, their "
    "end phase)", 309: "placed on RC from hand outside the battle phase", 330: "forerunner (same clan rides this)",
    357: "end of the battle your back row rear-guard attacked", 900: "mod engine: during your turn, your opponent's card is put into the bind zone (oppbind.c)", 911: "mod engine: your opponent's rear-guard is put on the bottom of the deck by your OTHER card's effect (gbt01.c)", 174: "your opponent's rear-guard in this unit's column is retired by your card's effect (retreat_events 0x140338e0d)", 437: "during your turn, your opponent's rear-guard is retired by your card's effect (retreat_events 0x140338eac)",
    124: "your other rear-guard is returned to hand (any effect; FightActReturnHand 0x1400f43ae)",
    905: "mod engine: another of your units' attack hits a vanguard (otherev.c, 10.6.92)",
    906: "mod engine: another of your units is placed on RC from the soul (otherev.c)",
    907: "mod engine: your card is put into the drop zone from your soul (otherev.c)",
    910: "mod engine: your unit is placed on GC from your hand (otherev.c, 10.6.100)",
    590: "mod engine: your opponent's rear-guard is "
    "locked by your card (bt12_e1.c)",
}
INFERRED_EVENTS = {41, 94, 117, 144, 213, 239, 309, 60, 171, 298, 359}
ZONE_HI = {
    0x7B: ("the cards this card's abilities selected this turn (target_collect case 123: history 0x4b Select)", "exe"),
    0x81: ("the units this card's abilities selected this turn that are still on the field (case 129)", "exe"),
    0x6F: ("the units this card's abilities stood this turn (target_collect case 111: history 0x30 StandTarget)", "exe"),
    0x70: ("your rear-guards placed from the drop this turn (case 112: history 0x33 EntryRearguardFromDrop)", "exe"),
    0x8F: ("your rear-guards placed this turn (case 143: history 0x32 EntryRearguard)", "exe"),
    0x32: ("the units boosting in this battle (target_collect case 50: sub_14014e190, on an RC)", "exe"),
    0x6C: ("the units you dominate (from the rows that use it; target_collect case 108 is not read)", "inferred"),
    0xF0: ("mod engine: your undercover gauge (gauge zone, kind 2; action 314 puts it)", "known"),
    0x18: ("your units (zone_high_resolve case 0x1400b8ad5: query zone 1, as zone high 1)", "exe"),
    0x3A: ("your drop zone (zone_high_resolve case 0x1400b8b51: query zone 7)", "exe"),
    0x37: ("the cards this ability put into the deck (target_collect case 55: result type 0x24)", "exe"),
    0x56: ("the cards this ability revealed (target_collect case 86: result type 0x1c)", "exe"),
    0x58: ("the cards this ability put into soul (target_collect case 88: result type 0xe)", "exe"),
    0x8B: ("the cards this ability removed from the game (target_collect case 139: result type 0x19)", "exe"),
    0x8A: ("the ability select mode 44 chose (target_collect case 138: sub_14014cb30); action 391's target", "exe"),
    0x12: ("the arms orders this unit is armed with (query zone 36, 0x14011c2dd)", "exe"),
    0x27: ("the unit armed with this card (query zone 38)", "exe"),
    0x50: ("the marker circles (query zone 44: positions 28-32); read by conditions 292 / 293 / 295 (Game.eyes)", "exe"),
    0x91: ("your plant gauges (query zone 24: gauge zone, kind 1)", "exe"),
    0x7E: ("your AutoMOD gauges (query zone 21: gauge zone, kind 3)", "exe"),
    0x83: ("your regress gauges (query zone 23: gauge zone, kind 4)", "exe"),
    0x88: ("your rear-guards (query zone 22: record_in_zone 2)", "exe"),
    0x62: ("the units attached to this unit (rules 6.9)", "exe"),
    0x78: ("the units attached to your vanguard (target_collect case 0x78: vanguard_of)", "exe"),
    0x4A: ('the cards on the RCs a select mode 0x15 chose (target_collect: sub_14014cc40)', "exe"),
    0x2C: ('the attacking unit (target_collect: battle_attacker)', "exe"),
    0x69: ('(GC) and the front row RCs (query zone 4)', "exe"),
    0x52: ('the chosen cards and this card (query zone 33 + the chosen cards)', "exe"),
    0x72: ('the event card and this unit (query zone 32 + the event card)', "exe"),
    0x73: ('drop (query zone 7)', "exe"),
    0x76: ("your vanguard and its heart (target_collect: vanguard_of + sub_140116ea0)", "exe"),
    0x31: ("this ability's result-list cards of type 0x3 (target_collect 0x1400b2790)", "exe"),
    0x35: ("this ability's result-list cards of type 0x23 (target_collect 0x1400b2790)", "exe"),
    0x3E: ("this ability's result-list cards of type 0x26 (target_collect 0x1400b2790)", "exe"),
    0x44: ("this ability's result-list cards of type 0x10 (target_collect 0x1400b2790)", "exe"),
    0x57: ("this ability's result-list cards of type 0x13 (target_collect 0x1400b2790)", "exe"),
    0x5C: ("this ability's result-list cards of type 0x1e (target_collect 0x1400b2790)", "exe"),
    0x10: ("this unit's originalDress (query zone 34)", "exe"),
    0x42: ("this card's outerDress (query zone 40)", "exe"), 0x68: ("this card's outerDress (query zone 40)", "exe"),
    0x3B: ("the unit this ability rode (action 132 / 167)", "inferred"),
    0x61: ("the cards soul blasted for this ability's cost", "inferred"),
    0x7F: ("the cards this ability chose (its selects)", "inferred"),
    **{_h: (f"exe zone union {'+'.join(_z)} (zone_high_resolve)", "exe") for _h, _z in {
        0xB: ("ride_deck",), 0xF: ("bind",), 0x11: ("prison",), 0x13: ("RC", "GC"), 0x14: ("RC", "soul"), 0x36: ("VC",),
        0x15: ("deck", "hand"), 0x16: ("drop", "bind"), 0x2A: ("drop", "order_zone"), 0x2F: ("hand", "soul"),
        0x33: ("hand", "drop"), 0x34: ("hand", "RC", "soul"), 0x38: ("deck", "drop"), 0x39: ("soul", "damage"),
        0x3D: ("scout",), 0x45: ("soul",), 0x47: ("gzone",), 0x48: ("crests",), 0x53: ("ride_deck",),
        0x54: ("hand", "soul", "drop"), 0x59: ("deck", "soul", "drop"), 0x5A: ("deck", "hand", "drop"),
        0x5E: ("RC", "drop"), 0x60: ("VC", "soul"), 0x67: ("drop", "damage"), 0x71: ("deck", "soul"),
        0x74: ("drop", "order_zone"), 0x75: ("drop", "damage"), 0x77: ("RC", "bind"), 0x7D: ("RC", "hand"),
        0x7E: ("gauge",), 0x83: ("gauge",), 0x91: ("gauge",), 0x90: ("soul", "bind"),
        0x93: ("drop", "order_zone", "scout", "prison"), 0x94: ("drop", "bind")}.items()},
    0xA: ("order zone", "exe"), 0x49: ("order zone (counted)", "exe"),
    0x4F: ("a cost's cards: your Noblesserose (card 4400) rear-guards and your plant gauges (0x1402dd337)", "exe"),
    0x3F: ("the cards action 174 remembered (D-SS09/001)", "exe"),
    0x9: ("bind zone", "known"), 0x1E: ("the cards this ability revealed", "known"),
    0x30: ("drop zone or soul", "known"), 0x4B: ("cards this ability bound", "known"),
    0x5F: ("guardians (GC)", "known"), 0x63: ("all of a player's vanguards and rear-guards", "known"),
    0x6B: ("the unit(s) this ability called, while still the same card (exe case 107: history snapshot version == live card +0x60)", "exe"),
    0x87: ("the unit(s) the scheduling ability called (delayed rows; inferred as 0x6B)", "inferred"), 0x79: ("that (boosted) unit, delayed", "inferred"),
    0x86: ("that unit, chosen by the ability that made this one", "inferred"),
    0x89: ("cards bound by this card's effects", "known"),
    0x0: ("no cards (a choice select)", "known"), 0x1: ("units (VC + RC)", "known"), 0x2: ("vanguard", "known"),
    0x3: ("rear-guards", "known"), 0x4: ("hand", "known"), 0x5: ("deck", "known"), 0x6: ("drop", "known"),
    0x7: ("damage zone", "known"), 0x8: ("soul", "known"), 0xC: ("all your units (effect target)", "inferred"),
    0xD: ("all your vanguards (effect target)", "inferred"), 0xE: ("all your rear-guards (effect target)", "inferred"),
    0x19: ("top N of the deck", "known"), 0x1A: ("looked-at cards", "known"), 0x1B: ("select 0 of the step", "known"),
    0x1C: ("select 1", "known"), 0x1D: ("select 2", "known"), 0x1F: ("units this ability called", "known"),
    0x20: ("the attacking unit", "known"), 0x21: ("this unit", "known"), 0x23: ("this card", "known"),
    0x25: ("your units being attacked", "known"), 0x26: ("you (player-level grant)", "inferred"),
    0x28: ("a token / marker to create", "known"), 0x29: ("VC + RC", "known"), 0x2B: ("the boosted unit (target_collect case 43, appended unfiltered)", "exe"),
    0x2E: ("the event card", "known"), 0x4D: ("units on this circle (marker)", "inferred"),
    0x55: ("the chosen unit and this unit", "inferred"), 0x5D: ("bound for this cost", "known"),
    0x7C: ("the card the previous effect moved", "inferred"),
}
ZONE_LO = {
    0xE8: ("mod engine (author's dzbt12_e1.c): this card's gauge", "known"),
    0x4D: ("the same name as the card that triggered this ability (zone_low case 77: store list +0x1830)", "exe"),
    0x62: ("grade <cmp> 1 + the grade of the card that triggered this ability (case 98)", "exe"),
    0x8C: ("the opponent's units that intercepted in this battle (case 140, flag 0x63c: battle record kind 6; kind 6 = "
           "intercept read from status 196's reader, not from the record's writer)", "inferred"),
    0x86: ("the same name as the last card this ability put into the deck (zone_low case 134: type 0x24)", "exe"),
    0x81: ("a different name from this card and grade <cmp> your vanguard's grade (zone_low case 129)", "exe"),
    0xA4: ("a name not equal to your vanguard's, without keyword 0x11 (case 164)", "exe"),
    0x57: ("the same name as your vanguard, or a Product order (zone_low case 87: same-name query OR criterion 0xC = 0xE)",
           "exe"),
    0x7E: ("grade <cmp> the grade of the opponent's vanguard (case 126: vanguard_of + sub_1400b1de0)", "exe"),
    0x1D: ("in the column of the last card select 0 chose (zone_low case 29: sub_14014cb40 + q+0x61f)", "exe"),
    0x26: ("the opponent's, in the column of the last card select 0 chose (case 38)", "exe"),
    0x28: ("the same name as the last card paid for this ability's cost (zone_low case 40: store list +0x17f0)", "exe"),
    0x7F: ("the same name as the last card a select of this ability chose (case 127: sub_1400b26c0)", "exe"),
    0xF2: ("mod engine (dzbt10 E2): in the column of the unit action 174 stored", "known"),
    0xF3: ("mod engine: the same, back row only", "known"),
    0xF9: ("mod engine (dzbt11_e5.c): in the column of the RC this card was on before its last move", "known"),
    0xFA: ("mod engine: with select mode 0x22, total grade <= the grades of the cost cards now in the bind zone "
           "(the 'equal' end is not enforced)", "known"),
    0xFD: ("mod engine: before 10.6.145 ours (dzbt11_e5.c fixed-X total grade); since 10.6.145 the author's collab_mk.c Attack select (not mirrored)", "known"),
    0xE3: ("mod engine 10.6.145+ (dzbt11_e5.c): with select mode 0x22, per card grade <= the select's grade (was 0xFD)", "known"),
    0xE4: ("G test engine (gc1.c): the opponent's {STAND} units in this unit's column (0x12 + q+0x5fe), Dark Device", "known"),
    0xE5: ("G test engine (gc1.c E17): the opponent's, grade <cmp> the grade of the card that triggered this ability (case 98 without + 1, side as 0x3C)", "known"),
    0xE6: ("G test engine (gc1.c E18): grade <cmp> the grade of the last card this ability revealed (case 41 by grade)", "known"),
    0xE7: ("G test engine (gc1.c, 2026-11-19): YOUR cards, grade <cmp> the grade of the card that triggered this ability (0xE5 own side)", "known"),
    0xEE: ("G test engine (gc1.c B12, 2026-11-19): the opponent's, grade <cmp> the grade of the last card this ability chose - 1 (0x89 with -1)", "known"),
    0x1A0: ("G test engine (gc1.c gfix round 2): YOUR cards, grade <cmp> the grade of the last card this ability chose - 1", "known"),
    0x1A1: ("G test engine (gc1.c gfix round 2): the opponent's, grade <cmp> the grade of the last card this ability chose", "known"),
    0x1A2: ("G test engine (gc1.c gfix round 2): YOUR cards, grade <cmp> the grade of the last card this ability put into the drop", "known"),
    0x1A4: ("G test engine (gc1.c gfix round 2): the opponent's LOCKED cards in this unit's column (0x12 + q+0x633)", "known"),
    0x1A3: ("G test engine (gc1.c gfix round 2): the opponent's, grade <cmp> the number of cards this card's last time leap (914) remembered", "known"),
    0xEF: ("G test engine (gc1.c B12, 2026-11-19): the opponent's, grade <cmp> the grade of the last card this ability chose - 2 (0x89 with -2)", "known"),
    0xED: ("mod engine 10.6.189 (lockpick.c, their 143): your units and your locked cards (locked allowed, not required)", "known"),
    0x29: ("the same name as the last card this ability revealed (zone_low case 41: result type 0x1c)", "exe"),
    0x33: ("the opponent's, grade <cmp> the grade of the last card soul blasted for the cost (case 51: type 0x25)", "exe"),
    0x4C: ("grade <cmp> 1 + the grade of the last card this ability put into the deck (case 76: type 0x24)", "exe"),
    0x67: ("the same name as the last card this ability called (case 103: type 3)", "exe"),
    0x89: ("grade <cmp> 1 + the grade of the last card this ability chose / paid (case 137: type 0x1a)", "exe"),
    0x92: ("the same name as a card this ability put into soul (case 146: type 0xe)", "exe"),
    0x64: ("your locked cards on the field (q+0x633, 0x1400b7d49)", "exe"),
    0x65: ("the opponent's locked cards on the field (q+0x633 + sub_140126e60, 0x1400b7d59)", "exe"),
    0x15: ("both players' (zone_low kind 21: player word 2)", "exe"),
    0x78: ("both players' front row (zone_low kind 120)", "exe"),
    0x5C: ("a different name from this card (q+0x62f) + the grade criterion", "exe"),
    0x36: ("front row, other than this card (q+0x604 + q+0x61d)", "exe"),
    0x39: ("back row {STAND} (q+0x605 + q+0x5fe)", "exe"),
    0x42: ("a different card name from your vanguard (query_add_same_name mode 3) + the grade criterion", "exe"),
    0x9B: ("with the persona ride icon (q+0x62a) and face down (q+0x603: the ride deck)", "exe"),
    0xF1: ("mod engine: the zones only if your vanguard has a clan icon (vgdd2_engine.c zonehigh_hook)", "known"),
    0x3F: ("in the chosen column, the other player's (zone_low kind 63: q+0x61f + sub_140126e60)", "exe"),
    0x5B: ("a card that was in the ride deck (q+0x62e)", "exe"),
    0x40: ("in the {i:29} state (card_state_29)", "exe"),
    0x1E: ("in the {i:23} state (card_state_23)", "exe"),
    4: ("{REST} (q+0x5ff)", "exe"), 5: ("{STAND} (q+0x5fe)", "exe"),
    0x12: ("the opponent's, in this unit's column (q+0x61f)", "exe"), 0x38: ("back row + grade compare", "exe"),
    0x6D: ("the opponent's, face up", "exe"), 0x58: ("without keyword 17 + grade compare (q+0x62d)", "exe"),
    0x96: ("face down (q+0x603; the ride deck) + the row's grade compare", "exe"),
    0x53: ("only one clan (q+0x62b)", "exe"), 0x90: ("face up with the same name as this card (q+0x602 + q+0x62c)", "exe"),
    0x32: ("other \"Friends\" (q+0x61d + q+0x614 status 0x3e GetFriend)", "exe"),
    0x1B: ("grade <row compare> your vanguard's grade (criterion 1)", "exe"), 0x2A: ("grade <= your vanguard's + 1", "exe"),
    0x7B: ("front-left", "exe"), 0x7C: ("front-right", "exe"), 0x37: ("back centre", "exe"),
    0x3D: ("no Sentinel", "exe"), 0x4A: ("no Sentinel + grade compare", "exe"), 0x6C: ("without keyword 17", "exe"),
    0x2E: ("the same name as your vanguard", "exe"), 0x46: ("a different name from your vanguard", "exe"),
    0x55: ("the same name as this card (not this card)", "exe"), 0x22: ("in the column of the card chosen in select 0", "exe"),
    0xF: ("opponent's front row", "exe"), 0x10: ("opponent's back row", "exe"),
    0x2: ("face up", "known"), 0x3: ("face down", "known"), 0x4: ("{REST}", "known"),
    0xB: ("your other units in this unit's column", "known"), 0x18: ("opponent's (the opponent chooses)", "known"),
    0x1F: ("the same name as the LAST card chosen in select 0", "exe"), 0x55: ("the same name as this card", "known"),
    0xF6: ("mod engine: the same name as the FIRST card chosen in select 0, two or more chosen (namesel.c)", "known"),
    0xF7: ("mod engine: the same name as ANY card chosen in select 0 (namesel.c 10.6.95)", "known"),
    0xE0: ("mod engine: the same name as a unit on your VC, vanguard or Legion mate (approxfix.c)", "known"),
    0xE2: ("mod engine: the same name as one of your units, VC (+ Legion mate) or RC (approxfix.c, 10.6.143)", "known"),
    0x80: ("front row, other than this card, the same name as this card (q+0x604 + q+0x61d + q+0x62c)", "exe"),
    0x82: ("other than this card, the same name as this card (q+0x61d + q+0x62c)", "exe"),
    0xA1: ("back row, other than this card, the same name as this card (q+0x605 + q+0x61d + q+0x62c)", "exe"),
    0xE1: ("mod engine: the opponent's, not attacking, boosting or attacked (approxfix.c)", "known"),
    0x5D: ("not the same name as this card", "known"), 0x66: ("any player's locked cards (exe 0x1400b7d71)", "known"),
    0x77: ("sum of grades (select mode 34)", "inferred"), 0x93: ("the opponent's unit(s) in the current battle (global battle list)", "known"),
    0x0: ("no qualifier", "known"), 0x1: ("yours", "known"), 0x6: ("other than this card", "known"),
    0x7: ("front row", "known"), 0x8: ("back row", "known"), 0x9: ("grade compare", "known"),
    0xA: ("same column", "known"), 0xE: ("opponent's", "known"), 0xF: ("opponent's front row", "known"),
    0x10: ("opponent's back row", "known"), 0x11: ("opponent's + grade compare", "known"),
    0x2C: ("your unit(s) in the current battle (global battle list)", "known"), 0x34: ("same grade as the sum paid for the cost", "inferred"),
    0x37: ("back row center", "known"), 0x50: ("with the persona ride icon", "inferred"),
    0x65: ("opponent's locked cards (exe 0x1400b7d59)", "known"), 0x6C: ("no Regalis Piece (keyword 17)", "known"),
    0x95: ("not the same clan as this card (Lord)", "known"),
}
LOW_AUTO = {lo: v for lo, v in _low_auto().items() if lo not in ZONE_LO}
for _lo, (_who, _fl) in LOW_AUTO.items():
    ZONE_LO[_lo] = (({"me": "your", "opp": "the opponent's", "both": "both players'"}[_who] + " cards: "
                     + ", ".join(FLAG_TESTS[x][0] + f" (q+{x:#x})" for x in _fl)).rstrip(": ")
                    + " (query flags, exe_zone_lows.json)", "exe")
FILTERS = {
    190: ("mod engine (author's dzbt12_e1.c): linked as a gauge with this card", "known"),
    198: ("mod engine (author's dzbt12_e3.c): name differs from the owner's other cards in zones (bits)", "known"),
    199: ("mod engine (author's dzbt12_e3.c): owned by the query's player (1) / the other (0)", "known"),
    200: ("mod engine (author's dzbt12_e3.c): name differs from cards put into soul from an order zone this turn", "known"),
    206: ("mod engine (author's dzbt12_e5.c): placed from your drop this turn by a same-name / part-V card", "known"),
    12: ("as a trigger filter: the event card is a Friend (record_filter_pairs case 12, 0x1400b204c: status 0x3e); no "
         "select uses type 12", "exe"),
    114: ("mod engine (dzbt11_e2.c): one of the first guardians put during this battle (1) / not (0)", "known"),
    140: ("mod engine (retirebatch.c): retired from RC in the same batch as the triggering card (1) / not (0)", "known"),
    32: ("original (printed) card name = card `value`'s name (filter case 0x1400b9467)", "exe"),
    170: ("mod engine (lbt02_e5.c): has (1) / has no (0) printed clan icon", "known"),
    122: ("mod engine (dzbt11_e4.c): has (1) / has not (0) Boost", "known"),
    105: ("mod engine: same card name as a card in your order zone", "known"),
    100: ("mod engine: [Mental Pollution] (1 in it, 0 not, 2 in it or on VC)", "known"),
    6: ("order category V (criterion 0xC: an order whose live card +8 is V; type -> category table from the cards)", "inferred"),
    7: ("race V (criterion 7: master +0x30 / +0x34 / +0x38)", "exe"),
    15: ("without the name part", "known"), 130: ("mod engine: not the attacker or its booster", "known"),
    1: ("same name as card id", "known"), 2: ("name part", "known"), 3: ("different name", "known"),
    4: ("normal / trigger / token unit", "known"), 5: ("order type", "known"), 8: ("has keyword", "known"),
    9: ("same name as card id", "known"), 10: ("unit / order card", "known"), 13: ("nation", "known"),
    16: ("clan (only)", "known"), 17: ("trigger type", "known"), 18: ("grade >=", "known"), 19: ("grade <=", "known"),
    20: ("grade >", "known"), 21: ("grade <", "known"), 22: ("grade ==", "known"), 23: ("grade !=", "known"),
    26: ("power >=", "known"), 27: ("power <=", "known"),
    903: ("mod engine (gbt01.c, 10.6.152): power <= the first card chosen in select 0", "known"),
    913: ("mod engine (gc1.c, test build): NOT one of the cards chosen in select `value` of this ability; value | 0x100 = IS one of them (GC1_913_IS)", "known"),
    918: ("mod engine (gc1.c g-engine P4, test build): the resolving ability is your row with header keyword `value` (0 = any)", "known"),
    914: ("mod engine (gc1.c, test build): put into the drop zone by a Rescue (keyword 56) row this turn", "known"),
    915: ("mod engine (tleap.c B15, test build): placed by the resolving Time Leap ability (914); value 0 = from the deck", "known"),
    916: ("mod engine (gc1.c gfix, test build): the card has NO row with header keyword V (filter 8 negated)", "known"),
    917: ("mod engine (gc1.c gfix, test build): in the same column as the event card (last trigger record)", "known"),
    905: ("mod engine (tleap.c, 10.6.158): a card its owner's Time Leap remembered (action 914)", "known"),
    904: ("mod engine (gc1.c, 10.6.158 test build): grade == the grade of select 0's first card + value (signed)", "known"),
    909: ("mod engine (gc1.c, 10.6.158 test build): the card has a Legion ACT (gc1_legion_ids.h)", "known"),
    910: ("mod engine (gc1.c, 10.6.158 test build): same name as a unit on its owner's VC (vanguard or Legion mate)", "known"),
    911: ("mod engine (gc1.c, 10.6.158 test build): the card is face down", "known"),
    912: ("G test engine (gc1.c): value 1 = {REST}, 0 = {STAND}", "known"),
    906: ("mod engine (gc1.c, 10.6.158 test build): previous position was a front (1) / back (2) row RC", "known"),
    907: ("mod engine (gc1.c, 10.6.158 test build): current position in the mask (bit n = ePosition n: VC 1 BC 2 FL 3 FR 4 BL 5 BR 6)", "known"),
    908: ("mod engine (gc1.c, 10.6.158 test build): previous position in the mask (bit n = ePosition n; 12 damage zone)", "known"),
}
MODES = {
    8: ("choose N per `per` cards in your soul (select decoder case 7: query zone 9)", "exe"),
    30: ("choose N per `per` cards in your damage zone (case 29: query zone 8)", "exe"),
    36: ("choose N per `per` grades of select 0's last card (case 35)", "exe"),
    10: ("choose N from EACH zone of the query (request 0xf + flag 0x28b)", "exe"),
    23: ("choose N with different grades (request 0xf + flag 0x28f)", "exe"),
    25: ("choose a card, then the RC it goes to (request kind 0x1b; action 241)", "exe"),
    29: ("choose one card per filter pair (request 0xf + flag 0x291)", "exe"),
    44: ("choose one of the ACT abilities of the query's card (request kind 0x22; action 391)", "exe"),
    15: ("choose N with the same card name (request 0xf + flag 0x28c)", "exe"),
    20: ("choose and call N with different grades (request 0x10 + flag 0x28f)", "exe"),
    0x15: ("choose N RCs (request kind 0x1e + flag 0x281; zone low 0xe: the opponent's)", "exe"),
    3: ("choose a column (request kind 0x13 + flag 0x281)", "exe"),
    33: ("N or more with different card names (XoverDress rows; `per` = the minimum)", "exe"),
    0: ("an overDress / XoverDress target definition (keyword 2 / 12 rows; no prompt, Game.dress_moves)", "exe"),
    27: ("choose N with different card names (request kind 0xf, flag +0x289)", "exe"),
    9: ("call (request kind 0x10)", "exe"), 13: ("call (kind 0x10)", "exe"), 17: ("call (kind 0x10, flag +0x291)", "exe"),
    28: ("call (kind 0x10)", "exe"), 31: ("call (kind 0x10)", "exe"), 37: ("call (kind 0x10)", "exe"),
    38: ("call (kind 0x10)", "exe"), 39: ("call (kind 0x10, flags +0x288 total grade, +0x28f, +0x284)", "exe"),
    45: ("call (kind 0x10)", "exe"), 46: ("call (kind 0x10, flags +0x288 +0x289 +0x284 +0x285)", "exe"),
    5: ("all of them", "known"), 7: ("choose one of your open RCs", "known"),
    34: ("call up to N with a grade sum limit", "inferred"), 41: ("N at random", "known"),
    1: ("choose N (chooser 256: up to N)", "known"), 2: ("choose and call to a circle", "known"),
    4: ("choice between options", "known"), 0xC: ("ride from a zone", "known"),
    0x16: ("put a marker on a circle", "inferred"), 0x20: ("you may (yes/no)", "known"),
}
DURATIONS = {
    7: ("until the end of the trigger check (drive / damage check) that ends next: end kind 0xb (0x1402f6710), removed "
        "by FightActUpdateAdditional from trigger_check_update state 18 (0x1400ccb5b)", "exe"),
    0x30000: ("during the battle this unit attacked or boosted (CONT; duration_active case 3)", "exe"),
    0xD0000: ("during the battle this unit attacked a grade 3 or greater unit (CONT; case 13)", "exe"),
    0xB0000: ("during the battle this unit attacked a rear-guard (CONT; case 11, retail D-BT02/001#0 text)", "inferred"),
    0xC0000: ("during the battle this unit attacked a vanguard (CONT; case 12, retail D-BT03/110#1 text)", "inferred"),
    0x130000: ("during the battle your vanguard attacked (CONT; case 19: is_vanguard on the attacker)", "exe"),
    6: ("during that ride phase (only ride-phase rows: ends with the turn here)", "inferred"),
    0x20000: ("during the battle this unit attacked (CONT; duration_active case 2 -> 0x140319fe0)", "exe"),
    0xA0000: ("during your opponent's turn, not in the end phase (CONT; duration_active case 10)", "exe"),
    0x70000: ("during the battle this unit is boosted (CONT; duration_active case 7 -> sub_14031a160)", "exe"),
    3: ("until end of this fight (D-BT13/014: the {i:35} state 'until end of this fight')", "exe"),
    65536: ("during the battle this unit attacks (CONT)", "known"),
    0: ("permanent (CONT) / one-shot", "known"), 1: ("until end of turn", "known"),
    2: ("until end of that battle", "known"), 4: ("until end of the opponent's next turn", "known"),
    0x80000: ("during your turn (CONT)", "inferred"),
    0x60000: ("during the battle this unit boosted (CONT; duration_active case 6 -> sub_14031a0a0)", "exe"),
    0x50000: ("during the battle this unit boosted a vanguard (CONT; case 5)", "exe"),
}


# condition kinds that are one history_query in the exe (vgsim.exe_cases.history_conditions over the condition dispatcher
# 0x1402e3410's cases): kind -> {type, flags, compare, count ("row" = the condition row's), neg}
HISTORY_CONDS = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_history_conditions.json").read_text(encoding="utf-8")).items()}
for _k, _h in HISTORY_CONDS.items():
    if _k not in CONDITIONS and _h["type"] is not None:
        CONDITIONS[_k] = (f"{'no ' if _h['neg'] else ''}history {_h['type_name']}"
                          + (f" (query flags {_h['flags']:#x})" if _h["flags"] else "")
                          + (" <cmp> count" if _h["compare"] == "row" else " this turn"), "exe")
# condition kinds that fill a history query and call sub_1402e1ed0 (">= 1"): vgsim.exe_cases.filtered_history_conditions
FILTERED_HISTORY = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_filtered_history_conditions.json").read_text(encoding="utf-8")).items()}
for _k, _h in FILTERED_HISTORY.items():
    if _k not in CONDITIONS and _h["type"] is not None:
        CONDITIONS[_k] = (f"{'no ' if _h['neg'] else ''}history {_h['type_name']} this turn"
                          + (" (opponent's)" if _h["player"] == "opponent" else "")
                          + (f" (query flags {_h['flags']:#x})" if _h["flags"] else "")
                          + "".join(f", {b} filter {ft}={fv}" for b, ft, fv in _h["pairs"]), "exe")
# condition kinds that ask this ability's result list for one act type (sub_1402df470(player, type), negated by
# "xor al, 1"): data/exe_result_conditions.json. Types with a known writer (the result-list writers 0x1400c7480 +
# wrappers): 0 AppendHand, 2 Discard, 3 Call, 4 PutDrop, 7 CounterBlast, 8 Retreat, 0xB deck searched, 0xE PutSoul,
# 0x13 Stand, 0x18 Ride, 0x1A chosen, 0x1E Unlock, 0x23 SoulCharge, 0x24 ReturnDeck, 0x25 SoulBlast, 0x2E CounterCharge,
# 0x31 EnergyBlast, 0x36 EnergyCharge.
RESULT_NAMES = {0: "AppendHand", 2: "Discard", 3: "Call", 4: "PutDrop", 7: "CounterBlast", 8: "Retreat",
                0xB: "a deck search", 0xE: "PutSoul", 0x13: "Stand", 0x18: "Ride", 0x1A: "chosen", 0x1E: "Unlock",
                0x23: "SoulCharge", 0x24: "ReturnDeck", 0x25: "SoulBlast", 0x2E: "CounterCharge", 0x31: "EnergyBlast",
                0x36: "EnergyCharge", 0x2B: "AppendHand from the damage zone", 0xC: "Call in the battle phase",
                0xD: "ReturnHand from the soul", 0x11: "ReturnHand", 0x35: "GetCrest", 0x14: "Bind", 0x1F: "PutSoul (0x1f)",
                0x1C: "Reveal", 0x1D: "a card revealed from the hand", 5: "Imprison",
                0xA: "PutOrderZone", 0xF: "PutOrderZone from the hand"}
# kinds that COUNT one result type (sub_1402df4e0(player, type, count, compare)): vgsim.exe_cases dump, the types whose
# writers vgsim mirrors per card
RESULT_COUNT = {k: t for k, t in {51: 6, 61: 0x24, 110: 0x1A, 116: 0x11, 133: 0x14, 163: 8, 178: 0xA, 227: 0x1F,
                                  235: 0xE}.items() if t in (8, 0x24, 0xA, 0xE, 0x14, 0x1F)}
for _k, _t in RESULT_COUNT.items():
    CONDITIONS.setdefault(_k, (f"the number of this ability's {RESULT_NAMES[_t]} results <cmp> count (sub_1402df4e0, "
                               f"type {_t:#x})", "exe"))
RESULT_CONDS = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_result_conditions.json").read_text(encoding="utf-8")).items()
    if v["type"] in RESULT_NAMES}
# the same query written inline in condition_dispatcher (record {player, type} + 0x14014c250 on game+0x6b0+0xd80; read
# from data/exe_condition_cases.txt); 202 / 264 also put the filter pair (4, 2) "a trigger unit" in the record
RESULT_CONDS.update({340: {"type": 0x35, "neg": False},   # (0x1402e5270: inline, GetCrest)
                     208: {"type": 7, "neg": False}, 242: {"type": 0x1A, "neg": True}, 261: {"type": 0x2E, "neg": False},
                     284: {"type": 0x25, "neg": False}, 328: {"type": 0x31, "neg": False},
                     336: {"type": 0x25, "neg": True}, 202: {"type": 0x23, "neg": False, "pairs": [(4, 2)]},
                     264: {"type": 2, "neg": False, "pairs": [(4, 2)]}})
CONDITIONS.setdefault(202, ("a trigger unit is among this ability's SoulCharge results (inline 0x14014c250, pair (4, 2))", "exe"))
CONDITIONS.setdefault(264, ("a trigger unit is among this ability's Discard results (inline 0x14014c250, pair (4, 2))", "exe"))
CONDITIONS.setdefault(140, ("the current battle's attack hit a vanguard (0x14014d860: battle record hit flag + is vanguard; D-BT09/007, G-BT02/008 granted row)", "exe"))
ZONE_LO.setdefault(0x9D, ("back centre RC + the row's grade criterion (case 157 0x1400b7421, q+0x60c as 0x37)", "exe"))
EVENTS.setdefault(254, "a card is bound by an effect of your card (gate 0x1402d6155: effect source owner; fire site inferred: every bind by an effect)")
for _k, _h in RESULT_CONDS.items():
    if _k not in CONDITIONS:
        CONDITIONS[_k] = (f"this ability's results {'do not ' if _h['neg'] else ''}include {RESULT_NAMES[_h['type']]} "
                          f"(result type {_h['type']:#x})", "exe")
# condition kinds that call sub_1402e1e70 (history query, the row's subject as a filter pair): vgsim.exe_cases.
# subject_history_conditions. The "same time" types (35 SoulBlastSameTime, 36 EnergyBlastSameTime: query flag 0x40,
# records counted per payment) are left out until their writer is read.
SUBJECT_HISTORY = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_subject_history_conditions.json").read_text(encoding="utf-8")).items()
    if v["type"] is not None and v["type"] not in (35, 36)}
for _k, _h in SUBJECT_HISTORY.items():
    if _k not in CONDITIONS:
        CONDITIONS[_k] = (f"{'no ' if _h['neg'] else ''}history {_h['type_name']} this turn"
                          + (f" (query flags {_h['flags']:#x})" if _h["flags"] else "")
                          + "".join(f", {b} filter {'= the row subject' if ft == 'subject' else f'{ft}={fv}'}"
                                    for b, ft, fv in _h["pairs"]) + " <cmp> count (count 0: any)", "exe")
# the "same time" kinds (sub_1402e1e70 with history 35 SoulBlastSameTime / 36 EnergyBlastSameTime, flags 0x69 = your
# card + ability + cost + 0x40; 0x6d = + the source on VC). The record writer is not disassembled: vgsim keeps one
# entry per cost payment (Player.same_time) and compares the largest.
SAME_TIME = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_subject_history_conditions.json").read_text(encoding="utf-8")).items()
    if v["type"] in (35, 36)}
for _k, _h in SAME_TIME.items():
    CONDITIONS.setdefault(_k, (f"{'not: ' if _h['neg'] else ''}you {'soul' if _h['type'] == 35 else 'energy'} blasted "
                               f"<cmp> count cards at the same time for a cost this turn"
                               + (" of your vanguard" if _h["flags"] & 4 else "") + " (history "
                               f"{_h['type']}, flags {_h['flags']:#x})", "exe"))
# condition kinds that call per_card_history 0x1402f1190: vgsim.exe_cases.per_card_history_conditions
PER_CARD_HISTORY = {int(k): v for k, v in json.loads(
    (Path(__file__).resolve().parent / "data" / "exe_per_card_history_conditions.json").read_text(encoding="utf-8")).items()}
for _k, _h in PER_CARD_HISTORY.items():
    if _k not in CONDITIONS and _h["type"] is not None:
        CONDITIONS[_k] = (f"the last card the selector finds has {'no ' if _h['neg'] else ''}history {_h['type_name']} "
                          f"this turn" + (f" (query flags {_h['flags']:#x})" if _h["flags"] else "")
                          + "".join(f", {b} filter {'= the row subject' if ft == 'subject' else f'{ft}={fv}'}"
                                    for b, ft, fv in _h["pairs"]), "exe")



# 2026-12-07 registry catch-up: vgsim.inventory counted these as "missing" although vgsim plays them (G engine pieces and
# the author's flip numbers were mirrored in code without a table entry), which hid the real gaps (zone high 0x8C,
# action 184) among the noise
for _tab, _code, _entry in (
        (CONDITIONS, 1555, ("the author's vgr_flip.c: the ability's card shows its back face (Engine FLIP_BACK)", "known")),
        (CONDITIONS, 1556, ("the author's vgr_flip.c: the ability's card does not show its back face", "known")),
        (CONDITIONS, 1096, ("gunits.c Gyze gate on the Stride row: vanguard grade 3 + five different face-up Zeroth Dragons "
                            "(Engine.gyze_ready)", "known")),
        (ACTIONS, 975, ("the author's vgr_flip.c: the targets on a circle show their back face (Engine.flip), then 1005", "known")),
        (ACTIONS, 948, ("gunits.c heart pick when a G unit strides onto a Legion: Game.stride's rule pick (shortcut: no prompt)",
                        "inferred")),
        (ACTIONS, 184, ("status 91 OriginStartupAbilityCostCB: the target's original ACT costs CB `amount` (orig_act_cost_cb)",
                        "exe")),
        (EVENTS, 1976, "gc1.c: Neon Gyze in your G zone replaced your trigger [Power] (event card = the Neon Gyze)"),
        (EVENTS, 1967, "gc1.c g-gaps-9: this card is put into the G zone face up"),
        (EVENTS, 1005, "the author's vgr_flip.c: this unit rebirths (shows its back face)"),
        (EVENTS, 226, "a unit is placed in this unit's column during your turn (dispatcher case 0x1402d5d74, g-gaps-9)"),
        (ZONE_HI, 0x8C, ("the battle's attacker if it is on an RC (retail DZ-BT06/086: your opponent's attacking rear-guard)",
                         "exe")),
        (FILTERS, 919, ("gc1.c G guardian package: a G guardian (a G unit without a Stride row)", "known")),
        (FILTERS, 930, ("gc1.c record pair (2026-12-08): NOT race V (type 7 answered the other way); 701 pair of G-BT14/001 "
                        "Gyze's call ban (engine.rc_call_banned)", "known")),
        (FILTERS, 0, ("no criterion (query_filter_pair default 0x1400b94d6 adds nothing)", "exe"))):
    _tab.setdefault(_code, _entry)
