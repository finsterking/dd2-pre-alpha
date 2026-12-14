"""The game's own CPU AI as a vgsim player: runs `lua/fight_ai/fight_ai_NNNN.bla` (+ `fight_ai_var_NNNN.bla` and the
22 common files of `table/fight/fight_ai_comfiles.tbb`) in real Lua 5.3 (lupa) and answers each vgsim decision by
calling the hook the game calls (`FightLuaUpdate_<X>`) over a host API backed by the vgsim state.

How the game talks to the AI (vgdd2_ai_debug.log, the retail scripts, tools/re/*):
  - the game fills a candidate list (LuaCardList: cards; PosList: circles; AbilityList: abilities; IndexList: options),
    plus a pseudo entry after the last card (id 0xFFFFFFFF); calls the hook; the script sets weights; the game takes
    the highest weight. Guard and ChangeCard take every card above 0; a hook that leaves every weight at 0 takes
    nothing (attack: end the battle phase; guard: no more guardians; ride: no ride);
  - some lists come pre-weighted from the AI's own tables (log: Ride = ComPrioList Ride column, SelectMainPhase =
    NCall column, Cost = CBCost / SBCost / HandCost by zone); AbilityList weights start at 0 (exe: the AUTO list builder
    0x14013e910 zeroes each entry; GetWeightAbility = entry +0x10, which only the script reads back, SetWeight = the
    array the pick uses);
  - FightLuaUpdate_AutoAbility orders the waiting AUTOs, it never declines one (exe_ability_pick); "pay this cost?"
    is SelectWindow (notes/ai/auto_ability_exe_20261115.md);
  - LuaCard.X(eLuaCard_Y) reads one named card of the moment (Attacker, Target, AbilityPlayer, TmpCallCard ...);
    PosCardList / RPosCardList read the own / rival zones by ePosition and index; Fight / RFight the own / rival
    counters; Command carries a few answers back (SelectMainPhaseType, SetIndex 0 = yes / 1 = no, SetCancelFlag);
  - the game runs the AI file again before every call ("=== AI loaded" before each call in the log): var + logic
    chunks run again each call, the common files once, other globals persist (INFERRED);
  - enum values are the index of the name in its group in VGDD2.exe (the names are stored in declaration order).
Things the code does not show are marked INFERRED where they are decided (notes/vgsim/vgsim_m3_20261106.md lists them).

A hook that raises, is missing, or loops (instruction limit) never stops the fight: the error is recorded and the
decision falls back to the first candidate, as an all-zero list would.
"""
from __future__ import annotations

import collections
import json
import random
import re
import sys
import tempfile

from . import carddb as cdb
from . import interp as ip

CACHE_DIR = cdb.HERE / "cache" / "lua_ai"
OVERRIDES = cdb.LOADER_CACHE / ("overrides_off" if __import__("os").environ.get("VGSIM_MOD_SOURCE") else "overrides")   # VGSIM_MOD_SOURCE=1: read built-not-installed mod sources
NONE_ID = 0xFFFFFFFF           # the pseudo entry after the last card of a list
COMFILES = "table/fight/fight_ai_comfiles.tbb"
ENERGY_GENERATOR = 511         # DZ-SD01/005, the crest; its ACT is vgsim's ("crest_draw",)
INSTRUCTION_LIMIT = 20_000_000
SAMPLES = 5                    # error / took-nothing examples kept per hook


def strict():
    """VGSIM_STRICT=1: fail where the game fails. An AI hook error = the exe gets no answer and asks again forever
    (1.8.43-T Kouen crash 2026-12-04: retail Common_StandTrigger threw, decision kind 14 open 78 s, then the hang).
    shortcut: opt-in while the 1.8.44-T AI round runs (its numbers must stay comparable); make it the default after"""
    return __import__("os").environ.get("VGSIM_STRICT") == "1"


class AIHang(RuntimeError):
    """strict(): an AI hook failed where the game would freeze"""

CIRC_POS = {"VC": 1, "BC": 2, "FL": 3, "FR": 4, "BL": 5, "BR": 6}
POS_CIRC = {v: k for k, v in CIRC_POS.items()}
ZONE_POS = {"gc": 7, "deck": 8, "hand": 9, "soul": 10, "drop": 11, "damage": 12, "trigger": 13, "bind": 14,
            "removed": 15, "ride_deck": 16, "order_zone": 17, "gzone": 18, "looked": 21, "order_area": 24}   # gzone: ePosition_GenerationZone (2026-11-23)
POS_ZONE = {v: k for k, v in ZONE_POS.items()}
FRONT_POS, BACK_POS = (1, 3, 4), (2, 5, 6)
BEHIND_POS = {1: 2, 3: 5, 4: 6}
FRONT_OF = {v: k for k, v in BEHIND_POS.items()}
PHASES = {"setup": 0, "mulligan": 0, "turn_start": 1, "g_assist": 2, "ride": 3, "stride_step": 3, "main_start": 4, "main": 4,
          "battle_start": 5, "battle": 5, "end": 6}

_ARC = None


def _archive():
    global _ARC
    if _ARC is None:
        sys.path[:0] = [str(cdb.WORK / "tools" / "donor_modtool")]
        import modtool
        modtool.set_home(tempfile.mkdtemp(prefix="vgsim_lua_"), str(cdb.AUTHOR_GAME if cdb.POOL == "author" else cdb.GAME))
        _ARC = modtool.Archive(modtool.APP_DIR)
    return _ARC


def read_game_file(path):
    """A game file as the game loads it: the mod loader's override first, else the archive (cached on disk)."""
    author = cdb.POOL == "author"     # his install: his installer writes the AI files into his archive, read it only (no
    ov = OVERRIDES / path             # disk cache: it would go stale on his next install)
    if not author and ov.exists():
        return ov.read_bytes(), "override"
    for mod in () if author else ("own_cpu_ai", "shared"):                      # built, not installed yet (own AI files 6NNN: own_ai.py)
        src = cdb.mod_dir(mod) / "resources" / path
        if src.exists():
            return src.read_bytes(), "mod source"
    cached = CACHE_DIR / "archive" / path
    if not author and cached.exists():
        return cached.read_bytes(), "archive"
    arc = _archive()
    e = arc.by_path(path)
    if e is None:
        return None, None
    data = arc.read(e)
    if author:
        return data, "author archive"
    cached.parent.mkdir(parents=True, exist_ok=True)
    cached.write_bytes(data)
    return data, "archive"


def comfile_paths():
    raw, _ = read_game_file(COMFILES)
    if raw is None:
        raise FileNotFoundError(COMFILES)
    # a TBL of 256-byte rows, each a null-terminated name ("lua/common/xxx" without .bla)
    _archive()                                    # puts donor_modtool (tbb) on the path
    import tbb
    out = []
    for s in tbb.Tbb(raw).sections:
        rows = [x for x in s.strings if x] if isinstance(s, tbb.Mtbl) else \
            [bytes(r).split(bytes(1))[0].decode() for r in s.rows]
        for n in rows:
            p = n if n.endswith(".bla") else f"{n}.bla"
            out.append(p if p.startswith("lua/") else f"lua/common/{p}")
    return out


_FILES = {}


def ai_versions(ai_no):
    """[(path, source, sha1[:10])] of the files an AI runs: which version a run used (mods get reinstalled)."""
    import hashlib
    return [(p, src, hashlib.sha1(data).hexdigest()[:10]) for p, data, src in ai_files(ai_no)
            if p.startswith("lua/fight_ai/")]


def ai_files(ai_no):
    """[(path, bytes, source)] in load order: the common files, then fight_ai_var_NNNN, then fight_ai_NNNN."""
    if ai_no not in _FILES:
        files = []
        for p in comfile_paths() + [f"lua/fight_ai/fight_ai_var_{ai_no:04d}.bla",
                                    f"lua/fight_ai/fight_ai_{ai_no:04d}.bla"]:
            data, src = read_game_file(p)
            if data is None:
                raise FileNotFoundError(f"AI {ai_no:04d}: {p} is neither an override nor in the archive")
            files.append((p, data, src))
        _FILES[ai_no] = files
    return _FILES[ai_no]


# ---------------------------------------------------------------------- enums
_ENUMS = None


def enums():
    """{name: value} for every e<Group>_<Name> string in VGDD2.exe: value = index within its group (file order)."""
    global _ENUMS
    if _ENUMS is not None:
        return _ENUMS
    cache = CACHE_DIR / "enums.json"
    exe = cdb.GAME / "VGDD2.exe"
    stamp = f"{exe.stat().st_size}:{int(exe.stat().st_mtime)}"
    if cache.exists():
        d = json.loads(cache.read_text(encoding="utf-8"))
        if d.get("stamp") == stamp:
            _ENUMS = d["enums"]
            return _ENUMS
    data = exe.read_bytes()
    groups = collections.OrderedDict()
    for m in re.finditer(rb"(?<=\x00)e[A-Z][A-Za-z0-9]*_[A-Za-z0-9_]+(?=\x00)", data):
        n = m.group().decode()
        g = groups.setdefault(n.split("_")[0], [])
        if n not in g:
            g.append(n)
    _ENUMS = {n: i for g in groups.values() for i, n in enumerate(g)}
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache.write_text(json.dumps({"stamp": stamp, "enums": _ENUMS}), encoding="utf-8")
    return _ENUMS


E = None
TURN_KINDS = {}


def _e():
    global E
    if E is None:
        E = type("E", (), enums())
        TURN_KINDS.update({v: k[len("eFightTurnDataKind_"):] for k, v in enums().items()
                           if k.startswith("eFightTurnDataKind_")})
    return E


# ---------------------------------------------------------------------- one hook call
class Ctx:
    """The lists and named cards the game hands one hook call; the script's answers come back here."""

    def __init__(self, cards=(), pos=(), abilities=(), index=(), selected=(), slots=None, ability=None, state=0):
        self.cards = list(cards)               # [(uid or None, cid, owner, ePosition)]
        self.w = [0] * len(self.cards) + [-1]  # the pseudo entry after the last card starts at -1 (log)
        self.pos = list(pos)                   # [ePosition]
        self.pos_w = [0] * len(self.pos) + [-1]
        self.abil = list(abilities)            # [(uid, cid, ability index, ePosition)]
        self.abil_wa = [0] * len(self.abil)
        self.abil_w = [0] * len(self.abil)
        self.index = list(index)
        self.index_w = [0] * len(self.index)
        self.selected = list(selected)         # SelectCardList: cards picked so far in this decision
        self.slots = dict(slots or {})         # eLuaCard -> [uid]
        self.ability = ability                 # the frame of the ability asking, or None
        self.state = state                     # Command.GetStateCnt: picks made so far in this decision
        self.cmd_index = None
        self.cancel = False
        self.select_num = None
        self.main_type = None
        self.main_lists = {}                   # eMainPhaseSelect_* -> [card ids] (Command.GetMainPhaseCardListSize ...)
        self.up_to = None                      # Command.IsUpTo: fewer / none may be picked (pick_one: not forced)
        self.return_pos = []                   # ReturnPosList: circles already chosen in this command (multi-card call)
        self.ride_step = None                  # Command.GetRidePhaseStep override for this ask (None: from the phase)
        self.stride_cost = False               # the game's Stride cost ask (no PhaseInit before it, see _phase_init)


def argmax(ws, n=None):
    """Index of the highest weight (first of equals) among the first n entries, and that weight."""
    n = len(ws) if n is None else n
    best, bw = 0, None
    for k in range(n):
        if bw is None or ws[k] > bw:
            best, bw = k, ws[k]
    return best, (bw if bw is not None else 0)


def exe_ability_pick(ws, active, rng):
    """The game's pick from an AbilityList after FightLuaUpdate_AutoAbility / _StartupAbility (one pick). ws = the
    SetWeight values, active = the entries' activatable flags. Returns the index, or None when nothing is activatable
    (the caller then takes its first activatable entry: 0x140141ce0).
    0x14013c8c0: with no weight > 0 among the first n-1, the non-activatable entries are dropped; 0x140139bc0: sum > 0 ->
    r = rand[0, sum), the first entry with r <= w wins (else r -= w: an off-by-one, the first entry gets w + 1 rolls);
    sum <= 0 -> a random entry of those left, or None when nothing is activatable (+0x8f98)."""
    idx = list(range(len(ws)))
    if any(active) and not any(w > 0 for w in ws[:-1]):
        idx = [k for k in idx if active[k]]
    w = [ws[k] for k in idx]
    total = sum(w)
    if total > 0:
        r = rng.randrange(total)
        for j, x in enumerate(w):
            if r <= x:
                return idx[j]
            r -= x
        return idx[-1]          # shortcut: the exe reads one past its weights here (only with negative weights)
    if not any(active):
        return None
    return rng.choice(idx)


def exe_card_pick(ws, up_to, rng):
    """The game's pick from a LuaCardList (0x14013d100 -> 0x1401395d0, one pick; checked 2026-11-18 with vgre): weights
    sum > 0 -> r = rand[0, sum) (0x1401397b8), the first entry with r <= w wins (else r -= w; the same off-by-one as
    exe_ability_pick); sum <= 0 -> nothing when the decision is "up to" (+0x8f98), else a random card (the 15 x n
    fight_rand_b shuffle at 0x1401399d4). Returns the index or None. (CPU-AI session report: forced all-zero costs paid
    with RANDOM cards in game, the first card in vgsim.)"""
    total = sum(ws)
    if total > 0:
        r = rng.randrange(total)
        for j, x in enumerate(ws):
            if r <= x:
                return j
            r -= x
        return len(ws) - 1      # shortcut: only reachable with negative weights (the exe reads one past them)
    if up_to or not ws:
        return None
    return rng.randrange(len(ws))


def mandatory_auto(ab):
    """The AUTO list's "activatable" byte = ability vf+0x88 (0x1400afed0 -> 0x1400abe70): an AUTO with no N/Turn limit
    (flags 1-3), keyword not 20 / 32 and no cost in step 0. Only the others can be left by the AutoAbility answer: with
    none of these waiting and no weight > 0, request 16 answers 0x1e and the game drops every waiting AUTO of that
    player (0x14031d000 state 3 -> 0x1401368e0). shortcut: hardcoded abilities have no step rows, so they count as
    mandatory here unless they ask a cost question; read their cost from the class when that matters."""
    return ab.kind == 2 and (ab.flags & 0xFFFF) not in (1, 2, 3) and ab.keyword not in (20, 32) \
        and not (ab.steps and ab.steps[0]["costs"])


class Host:
    """The game side of the AI API, over a vgsim Game, for player `me`. One instance per player per fight."""

    def __init__(self, player, g):
        self.pl = player
        self.g = g
        self.me = player.me
        self.ctx = Ctx()

    # ---------------------------------------------------------- helpers
    def rel(self, owner):
        return 0 if owner == self.me else 1

    def card(self, cid):
        return self.g.db.get(cid)

    def uid_pos(self, uid):
        g = self.g
        ins = g.inst.get(uid)
        if ins is None:
            return 0
        if ins.zone == "circle":
            return CIRC_POS.get(ins.pos, 0)
        ab = getattr(self.ctx, "ability", None)
        if ab is not None and getattr(ab, "holder", None) == uid and getattr(ins, "last_rc", None):
            return CIRC_POS.get(ins.last_rc, 0)           # the ability's own card that just left its RC (cost to soul,
        #   "when returned / retired"): the circle it was on, as the AI's per-circle tables expect (2026-11-18 AI 4500
        #   AbilityTarget_Special on DZ-BT07/053 / 143, AI 4300 GetReversePos: "attempt to index a nil value")
        return ZONE_POS.get(ins.zone, 0)

    def auto_pos(self, uid):
        """A waiting AUTO's holder position for the ability list: the RC it left, if it left one (see uid_pos)."""
        ins = self.g.inst.get(uid)
        if ins is not None and ins.zone != "circle" and getattr(ins, "last_rc", None):
            return CIRC_POS.get(ins.last_rc, 0)
        return self.uid_pos(uid)

    def zone(self, side, pos):
        """uids of an own (side 0) / rival (1) zone by ePosition; deck index 0 = top."""
        p = self.g.p[self.me if side == 0 else 1 - self.me]
        pos = int(pos)
        if pos in POS_CIRC:
            u = p.circles[POS_CIRC[pos]]
            return [u] if u is not None else []
        z = POS_ZONE.get(pos)
        if z == "deck":
            return p.deck[::-1]
        if z:
            return list(getattr(p, z))
        return []

    def fan_can_use(self, side, zone, index, ability, costs=True, step=0):
        """Fan.CanUse (aibridge.c ai_can_use): True / False, None when it cannot be told. costs: vf19 can_activate (zone,
        1/Turn, step-0 conditions, costs payable); costs=False: vf2 + vf29 (zone, conditions of `step`). INFERRED
        mapping onto vgsim's own checks; ability = position in abilities_of (printed rows of kind != 0, then given)."""
        args = (side, zone, index, ability)
        if any(not isinstance(v, (int, float)) or isinstance(v, bool) or v != int(v) for v in args):
            return None
        side, zone, index, ability = (int(v) for v in args)
        with_costs = not (costs is False)
        step = int(step) if isinstance(step, (int, float)) and not isinstance(step, bool) else 0
        if side not in (0, 1) or (side == 1 and not 1 <= zone <= 6) or not 0 <= step <= 8 or zone <= 0 or index < 0 \
                or ability < 0:
            return None
        u = self.at(side, zone, index)
        if u is None:
            return None
        g = self.g
        abl = g.abilities_of(u)
        if ability >= len(abl):
            return None
        ab, giver = abl[ability]
        owner = g.inst[u].owner
        if not g._zone_ok(ab, u):
            return False
        if not with_costs:
            st = ab.st[step] if step < len(ab.st) else None
            return st is None or ip.conditions_ok(g, ip.Frame(ab, owner, u, g.inst[u].cid, "check"), st["conditions"])
        if g.lost_ability(owner, giver, ab.index) or not g._gates_ok(ab, owner, u):
            return False
        if ab.kind == 3 and ab.flags & 1 and (giver, ab.index) in g.inst[u].once:
            return False
        return bool(g._playable(ab, owner, u))

    def same_name(self, u, cid):
        b = self.card(int(cid or 0))
        return bool(u is not None and b is not None and b.name in self.g.names(u))

    def at(self, side, pos, idx=0):
        z = self.zone(side, pos)
        idx = int(idx or 0)
        return z[idx] if 0 <= idx < len(z) else None

    def entry(self, i):
        i = int(i)
        c = self.ctx.cards
        return c[i] if 0 <= i < len(c) else None

    def slot(self, s):
        """uids of a named card (eLuaCard). Set by the decision, else read from the fight."""
        s = int(s)
        ctx, g = self.ctx, self.g
        if s in ctx.slots:
            return [u for u in ctx.slots[s] if u is not None]
        e = _e()
        b = g.battle
        if s == e.eLuaCard_Vanguard:
            v = g.vg(self.me)
            return [v] if v is not None else []
        if b is not None:
            if s in (e.eLuaCard_Attacker, e.eLuaCard_TmpAttacker):
                return [b.attacker] if b.attacker in g.inst else []
            if s in (e.eLuaCard_Booster, e.eLuaCard_TmpBooster):
                return [b.booster] if b.booster is not None and b.booster in g.inst else []
            if s == e.eLuaCard_Target:
                return [u for u in b.target_uids() if u in g.inst]
        if s == e.eLuaCard_AbilityPlayer and ctx.ability is not None:
            return [ctx.ability.holder] if ctx.ability.holder in g.inst else []
        return []

    def slot_cid(self, s, idx=0):
        s, idx = int(s), int(idx or 0)
        ctx = self.ctx
        if s == _e().eLuaCard_AbilityPlayer and ctx.ability is not None and not self.slot(s):
            return ctx.ability.cid                 # the card left its zone: the ability still knows it
        us = self.slot(s)
        return self.g.inst[us[idx]].cid if 0 <= idx < len(us) else 0

    # card properties by uid (None = no card)
    def c_id(self, u):
        return self.g.inst[u].cid if u is not None and u in self.g.inst else 0

    def c_card(self, u):
        return self.card(self.c_id(u)) if u is not None else None

    def c_power(self, u):
        """Current power, as the exe's card power 0x1401173e0: power statuses + the live kinds 3 / 141 (the
        booster's power) and 4 (the shield of a guardian on GC, position 7, status_value 0x140112140). So the
        attacker's includes its boost and a defender's includes the guardians already placed."""
        g = self.g
        if u is None or u not in g.inst:
            return 0
        if g.inst[u].zone != "circle":
            return g.card(u).power
        return g.power(u, battle_bonus=True)

    def c_crit(self, u):
        g = self.g
        return g.crit(u) if u is not None and u in g.inst and g.inst[u].zone == "circle" else 1

    def c_shield(self, u):
        return self.g.shield(u) if u is not None and u in self.g.inst else 0

    def c_drive(self, u):
        g = self.g
        if u is None or u not in g.inst or g.inst[u].zone != "circle":
            return 0
        return g.drive(u) if g.inst[u].pos == "VC" else 0

    @staticmethod
    def kind(c):
        if c is None:
            return 0
        if c.id == ENERGY_GENERATOR:
            return 6                                       # eCardKind_RideDeckCrest
        return 2 if c.is_order else 1

    @staticmethod
    def unit_kind(c):
        if c is None or c.is_order:
            return 0
        return {cdb.T_UNIT: 1, cdb.T_TRIGGER: 2, cdb.T_G: 4}.get(c.type, 1)

    @staticmethod
    def order_kind(c):
        if c is None or not c.is_order:
            return 0
        return c.order_kind                       # carddb.TYPE_TABLE (the exe's type table)

    def stand(self, u):
        return u is not None and u in self.g.inst and not self.g.inst[u].rested

    def attackable(self, u):
        g = self.g
        if u is None or u not in g.inst or g.inst[u].zone != "circle":
            return False
        ins = g.inst[u]
        if ins.rested or ins.locked or "cant_attack" in g.cont_flags(u):
            return False
        return ins.pos not in ("BL", "BC", "BR") or "back_attack" in g.cont_flags(u)

    def can_guard(self, u):
        c = self.c_card(u)
        return c is not None and c.is_unit

    def intercept(self, u):
        g = self.g
        c = self.c_card(u)
        return (c is not None and u in g.inst and g.inst[u].zone == "circle" and g.inst[u].pos in ("FL", "FR")
                and g.has_skill(u, cdb.SK_INTERCEPT) and not g.has_status(u, "cant_intercept"))

    def skill(self, u, k):
        c = self.c_card(u)
        if c is None:
            return False
        k = int(k)
        e = _e()
        if k == e.eSkillKind_TwinDrive:
            return c.drive == 2
        if k == e.eSkillKind_TripleDrive:
            return c.drive == 3
        if k in (cdb.SK_BOOST, cdb.SK_INTERCEPT) and u in self.g.inst:
            return self.g.has_skill(u, k)
        return c.skill == k

    def gap(self, name):
        """A host call vgsim does not model: answered 0 / false and counted (stats 'host gaps')."""
        self.pl.count("host_gaps", name)

    # ---------------------------------------------------------- the API tables
    def tables(self):
        g = self.g
        e = _e()
        H = self

        def ent(f, default=0):
            def call(i, *a):
                x = H.entry(i)
                if x is None:
                    return NONE_ID if f is _cid else default
                return f(x, *a)
            return call

        def _cid(x, *a):
            return x[1]

        def ecard(x):
            return H.card(x[1])

        def eu(x):
            return x[0]

        def lw_get(i, *a):
            i = int(i)
            return H.ctx.w[i] if 0 <= i < len(H.ctx.w) else 0

        def lw_set(i, w=0, *a):
            i = int(i)
            if 0 <= i < len(H.ctx.w):
                H.ctx.w[i] = int(w) if w is not None else 0

        lua_card_list = {
            "GetSize": lambda *a: len(H.ctx.cards),
            "GetCardId": ent(_cid),
            "GetCardKind": ent(lambda x, *a: H.kind(ecard(x))),
            "GetCardNo": ent(lambda x, *a: ecard(x).code if ecard(x) else "", ""),
            "GetCardType": ent(lambda x, *a: ecard(x).type if ecard(x) else 0),
            "GetGrade": ent(lambda x, *a: ecard(x).grade if ecard(x) else 0),
            "GetGradeKind": ent(lambda x, *a: ecard(x).grade if ecard(x) else 0),
            "GetOrderKind": ent(lambda x, *a: H.order_kind(ecard(x))),
            "GetPower": ent(lambda x, *a: H.c_power(eu(x)) if eu(x) else (ecard(x).power if ecard(x) else 0)),
            "GetCritical": ent(lambda x, *a: H.c_crit(eu(x))),
            "GetShield": ent(lambda x, *a: H.c_shield(eu(x)) if eu(x) else (ecard(x).shield if ecard(x) else 0)),
            "GetBaseShield": ent(lambda x, *a: ecard(x).shield if ecard(x) else 0),
            "GetSide": ent(lambda x, *a: H.rel(x[2])),
            "GetTriggerKind": ent(lambda x, *a: ecard(x).trigger_kind if ecard(x) else 0),
            "GetUnitId": ent(lambda x, *a: eu(x) or 0),
            # card +0x1C, the card instance (LUA_API.md: compare lists for the same physical card)
            "GetAccessIndex": ent(lambda x, *a: eu(x) if eu(x) is not None else -1, -1),
            "HasPersonaIcon": ent(lambda x, *a: bool(ecard(x) and ecard(x).persona), False),
            "GetUnitKind": ent(lambda x, *a: H.unit_kind(ecard(x))),
            "GetCurrentPosition": ent(lambda x, *a: x[3]),
            "GetDriveNum": ent(lambda x, *a: H.c_drive(eu(x))),
            "GetWeight": lw_get,
            "SetWeight": lw_set,
            "IsAdditional": ent(lambda x, *a: False, False),
            "IsAttackable": ent(lambda x, *a: H.attackable(eu(x)), False),
            "IsCannotHit": ent(lambda x, *a: False, False),
            "IsDominate": ent(lambda x, *a: False, False),
            "IsDriveable": ent(lambda x, *a: H.c_drive(eu(x)) > 0 and not g.inst[eu(x)].no_drive, False),
            "IsFaceDown": ent(lambda x, *a: bool(eu(x) and g.inst[eu(x)].face_down), False),
            "IsRest": ent(lambda x, *a: bool(eu(x) and g.inst[eu(x)].rested), False),
            "IsStand": ent(lambda x, *a: H.stand(eu(x)), False),
            "IsReveal": ent(lambda x, *a: False, False),
            "IsSentinel": ent(lambda x, *a: bool(ecard(x) and ecard(x).sentinel), False),
            "IsSkill": ent(lambda x, k=0, *a: H.skill(eu(x), k) if eu(x) else False, False),
            "IsVanguard": ent(lambda x, *a: x[3] == 1, False),
            "PrintCardInfo": lambda *a: None,
        }

        def pc(side):
            def u_of(pos, idx=0, *a):
                return H.at(side, pos, idx)

            def f(fn, default=0):
                def call(pos=0, idx=0, *a):
                    u = u_of(pos, idx)
                    return default if u is None else fn(u, *a)
                return call

            return {
                "GetSize": lambda pos=0, *a: len(H.zone(side, pos)),
                # LUA_API.md: "cards of eCardKind_* in the zone" (also hidden zones on the rival side); fan brain 9100 uses it
                "GetKindCardNum": lambda pos=0, kind=0, *a: sum(1 for u in H.zone(side, pos) if H.kind(H.c_card(u)) == int(kind)),
                # distinct card names in the zone; LUA_API.md: RPosCardList's is the same C function = the AI's OWN zone
                "GetCardNameTypeNum": lambda pos=0, *a: len({H.c_card(u).name for u in H.zone(0, pos)}),
                "GetCardId": f(lambda u, *a: H.c_id(u)),
                "GetAccessIndex": f(lambda u, *a: u, -1),             # card +0x1C, the card instance
                "HasPersonaIcon": f(lambda u, *a: bool(H.c_card(u).persona), False),
                "GetAdditionalValue": f(lambda u, *a: 0),
                "GetBaseShield": f(lambda u, *a: H.c_card(u).shield),
                "GetBasePower": f(lambda u, *a: H.c_card(u).power),
                "GetCardKind": f(lambda u, *a: H.kind(H.c_card(u))),
                "GetCardType": f(lambda u, *a: H.c_card(u).type),
                "GetClan": f(lambda u, *a: H.c_card(u).clan),
                "GetNation": f(lambda u, *a: H.c_card(u).nation),
                "GetAddPower": f(lambda u, *a: H.c_power(u) - H.c_card(u).power),   # LUA_API.md: base / added power split
                "GetCritical": f(lambda u, *a: H.c_crit(u)),
                "GetCurrentPosition": f(lambda u, *a: H.uid_pos(u)),
                "GetDriveNum": f(lambda u, *a: H.c_drive(u)),
                "GetGrade": f(lambda u, *a: H.c_card(u).grade),
                "GetGradeKind": f(lambda u, *a: H.c_card(u).grade),
                "GetOrderKind": f(lambda u, *a: H.order_kind(H.c_card(u))),
                "GetPower": f(lambda u, *a: H.c_power(u)),
                "GetShield": f(lambda u, *a: H.c_shield(u)),
                "GetTriggerKind": f(lambda u, *a: H.c_card(u).trigger_kind),
                "CanGuard": f(lambda u, *a: H.can_guard(u), False),
                "IsAdditional": f(lambda u, *a: False, False),
                "IsAttackable": f(lambda u, *a: H.attackable(u), False),
                "IsCannotHit": f(lambda u, *a: False, False),
                "IsDriveable": f(lambda u, *a: H.c_drive(u) > 0 and not g.inst[u].no_drive, False),
                "IsFaceUp": f(lambda u, *a: not g.inst[u].face_down, False),
                "IsFaceDown": f(lambda u, *a: g.inst[u].face_down, False),
                "IsIntercept": f(lambda u, *a: H.intercept(u), False),
                "IsKnown": f(lambda u, *a: side == 0 and g.inst[u].zone != "deck", False),
                "IsLock": f(lambda u, *a: g.inst[u].locked, False),
                "IsOverDress": f(lambda u, *a: False, False),
                "IsRest": f(lambda u, *a: g.inst[u].rested, False),
                "IsReveal": f(lambda u, *a: False, False),
                "IsSentinel": f(lambda u, *a: H.c_card(u).sentinel, False),
                "IsSkill": f(lambda u, k=0, *a: H.skill(u, k), False),
                "IsStand": f(lambda u, *a: not g.inst[u].rested, False),
                "IsUnisonDress": f(lambda u, *a: False, False),
                "IsUseTurnOnce": f(lambda u, k=0, *a: any(i == int(k) for _, i in g.inst[u].once), False),
                "IsVanguard": f(lambda u, *a: g.inst[u].zone == "circle" and g.inst[u].pos == "VC", False),
                "IsXOverDress": f(lambda u, *a: False, False),
                "SetWeight": lambda *a: H.gap("PosCardList.SetWeight"),
            }

        def lc(fn, default=0):
            def call(s=0, *a):
                us = H.slot(s)
                return default if not us else fn(us, *a)
            return call

        lua_card = {
            "GetCardId": lambda s=0, idx=0, *a: H.slot_cid(s, idx),
            "GetSize": lambda s=0, *a: len(H.slot(s)),
            "GetSide": lambda s=0, *a: (H.rel(H.ctx.ability.owner) if int(s) == e.eLuaCard_AbilityPlayer
                                        and H.ctx.ability is not None else
                                        (H.rel(g.inst[H.slot(s)[0]].owner) if H.slot(s) else 0)),
            "GetAccessIndex": lc(lambda us, *a: us[0], -1),            # card +0x1C, the card instance
            "GetAdditionalMaxValue": lambda *a: 0,
            "GetCardType": lambda s=0, *a: (H.card(H.slot_cid(s)).type if H.card(H.slot_cid(s)) else 0),
            "GetCritical": lc(lambda us, *a: H.c_crit(us[0])),
            "GetCurrentPosition": lambda s=0, idx=0, *a: (H.uid_pos(H.slot(s)[int(idx or 0)])
                                                          if 0 <= int(idx or 0) < len(H.slot(s)) else 0),
            "GetDriveNum": lc(lambda us, *a: H.c_drive(us[0])),
            "GetGrade": lambda s=0, *a: (H.card(H.slot_cid(s)).grade if H.card(H.slot_cid(s)) else -1),  # exe 0x1401794c0
            "GetGradeKind": lambda s=0, *a: (H.card(H.slot_cid(s)).grade if H.card(H.slot_cid(s)) else 0),
            "GetPower": lc(lambda us, *a: H.c_power(us[0])),
            "GetTriggerKind": lambda s=0, *a: (H.card(H.slot_cid(s)).trigger_kind if H.card(H.slot_cid(s)) else 0),
            "IsAdditional": lambda *a: False,
            "IsCannotHit": lambda *a: False,
            "IsDriveable": lc(lambda us, *a: H.c_drive(us[0]) > 0 and not g.inst[us[0]].no_drive, False),
            "IsExist": lambda s=0, *a: bool(H.slot(s)) or (int(s) == e.eLuaCard_AbilityPlayer
                                                           and H.ctx.ability is not None),
            "IsOverDress": lambda *a: False,
            "IsSentinel": lambda s=0, *a: bool(H.card(H.slot_cid(s)) and H.card(H.slot_cid(s)).sentinel),
            "IsSkill": lc(lambda us, k=0, *a: H.skill(us[0], k), False),
            "IsVanguard": lc(lambda us, *a: H.uid_pos(us[0]) == 1, False),
            "CheckThisTurnFlag": lambda s=0, kind=0, *a: H.gap(
                f"LuaCard.CheckThisTurnFlag({TURN_KINDS.get(int(kind), kind)})") or False,
            "PrintCardInfo": lambda *a: None,
        }

        def fight(side):
            def p():
                return g.p[H.me if side == 0 else 1 - H.me]

            def cmp(a, b, how):
                how = int(how)
                return {e.eCompare_GreaterEqual: a >= b, e.eCompare_LessEqual: a <= b, e.eCompare_Greater: a > b,
                        e.eCompare_Less: a < b, e.eCompare_Equal: a == b, e.eCompare_NotEqual: a != b}.get(how, False)

            def this_turn(kind, n=0, how=0, *a):
                kind = int(kind)
                if kind == e.eFightTurnDataKind_CenterUnitAttackNum:
                    return cmp(p().center_attacks, int(n), how)
                if kind == e.eFightTurnDataKind_EntryRearguard:
                    return cmp(p().entered_rc, int(n), how)
                if kind == getattr(e, "eFightTurnDataKind_PlayOrder", 2):   # the author's 1.7 brain (drop_order_needed)
                    return cmp(p().orders_played, int(n), how)
                H.gap(f"Fight.CheckThisTurnFlag({TURN_KINDS.get(kind, kind)})")
                return False

            def first_side():
                return H.rel(g.first)

            return {
                "GetBattleNum": lambda *a: g.p[g.tp].battles if g.tp == (H.me if side == 0 else 1 - H.me) else 0,
                "GetCounterNum": lambda *a: sum(1 for u in p().damage if not g.inst[u].face_down),
                # exe 0x140176440 -> 0x1401341a0: damage zone (fighter +0x470 + 12 * 0x28) cards that are not face up
                # (card_is_face_up 0x1401184f0, card +0x5C bit 1)
                "GetCounterChargeNum": lambda *a: sum(1 for u in p().damage if g.inst[u].face_down),
                "GetDamageNum": lambda *a: len(p().damage),
                "GetSoulNum": lambda *a: len(p().soul),
                "GetEnergyNum": lambda *a: p().energy,
                "GetGbreakNum": lambda *a: g.generation_break(H.me if side == 0 else 1 - H.me),   # exe 0x140169670 (was 0 until 2026-11-23)
                # status 55 LoseDamageNum (action 102): the same number the engine's loss check uses (softness 8)
                "GetLoseDamageNum": lambda *a: (g.pstatus(H.me if side == 0 else 1 - H.me, "lose_damage") or (6,))[0] or 6,
                "GetDriveCheckNum": lambda *a: drive_checks_done(),    # exe 0x140174f20 -> drive_checks_done
                "GetGaugeNum": lambda *a: len(p().gauge),             # the gauge zone (was always 0, softness 8)
                "GetFirstSide": lambda *a: first_side(),
                "IsFirstSide": lambda *a: g.first == (H.me if side == 0 else 1 - H.me),
                "GetTurn": lambda *a: g.turn,
                "GetTurnSide": lambda *a: H.rel(g.tp),
                "GetSide": lambda *a: side,
                "GetPhase": lambda *a: PHASES.get(g.phase, 4),
                "GetRuleKind": lambda *a: e.eRuleKind_Standard if p().deck_info.reg == cdb.STANDARD   # exfmt.c: the CPU deck's
                else e.eRuleKind_Vintage,                                                   # own regulation
                "GetRearguardNum": lambda *a: sum(1 for c in ("FL", "FR", "BL", "BC", "BR")
                                                  if p().circles[c] is not None),
                "GetEmptyRearguardCircleNum": lambda *a: sum(1 for c in ("FL", "FR", "BL", "BC", "BR")
                                                             if p().circles[c] is None),
                "GetDressOwnerNum": lambda *a: 0,                      # cards under a dressed unit: vgsim has no dress
                # LUA_API.md: RFight.CanStride is the AI's OWN CanStride (same C function)
                "CanStride": lambda *a: g.p[H.me].strode_turn != g.turn and g.can_stride(H.me),
                "IsBookingAddTurn": lambda *a: (H.me if side == 0 else 1 - H.me) in g.extra_turns,
                "GetTrrigerCheckCardID": lambda *a: g.inst[g.trig.uid].cid if g.trig and g.trig.uid in g.inst else 0,
                "GetTrrigerCheckTriggerKind": lambda *a: (g.card(g.trig.uid).trigger_kind
                                                          if g.trig and g.trig.uid in g.inst else 0),
                "GetPositionStandTrigger": lambda *a: 0,
                # status 22 GuardianCallLowerLimit (Engine.guard_min): function_guard.lua asks IsAdditional + the max
                # value before it plans guardians; a stub 0 let it plan one card under "two or more at once" and answer
                # "done" (2026-11-18 fallback guard x89, AI 6248 / 4500). Status 161 NotGuardianGCallEachDiffGradeLowerLimit
                # (Engine.guard_diff) similarly asks IsAdditional + GetAdditionalMaxValue for different-grade GC limits.
                "GetAdditionalMaxValue": lambda kind=0, *a: (
                    g.guard_min(H.me if side == 0 else 1 - H.me)
                    if int(kind or 0) == e.eAdditionalKind_GuardianCallLowerLimit
                    else g.guard_diff(H.me if side == 0 else 1 - H.me)
                    if int(kind or 0) == getattr(e, "eAdditionalKind_NotGuardianGCallEachDiffGradeLowerLimit", 161)
                    else 0),
                "GetAdditionalMinValue": lambda kind=0, *a: (
                    g.guard_min(H.me if side == 0 else 1 - H.me)
                    if int(kind or 0) == e.eAdditionalKind_GuardianCallLowerLimit
                    else g.guard_diff(H.me if side == 0 else 1 - H.me)
                    if int(kind or 0) == getattr(e, "eAdditionalKind_NotGuardianGCallEachDiffGradeLowerLimit", 161)
                    else 0),
                # exe 0x140187740: the grade of a card some effect looks for, 7 when there is none. AddShield
                # (function_guard.lua) takes 5000 off every guardian of that grade, so 0 cost all grade 0s 5000 shield
                "GetGradeThisUnitOriginalAutoAbilityPutSoul": lambda *a: 7,
                "IsAdditional": lambda kind=0, *a: (
                    (int(kind or 0) == e.eAdditionalKind_GuardianCallLowerLimit
                     and g.guard_min(H.me if side == 0 else 1 - H.me) > 1)
                    or (int(kind or 0) == getattr(e, "eAdditionalKind_NotGuardianGCallEachDiffGradeLowerLimit", 161)
                        and g.guard_diff(H.me if side == 0 else 1 - H.me) > 1)),
                "IsFirstAction": lambda *a: g.turn == 1,
                # true = "this target cannot be attacked by that attacker" (IsHitRivalUnitFromPos: true -> no hit)
                "IsNotAttacked": lambda *a: False,
                "IsPersonaRideInTurn": lambda *a: p().persona_turn == g.turn and g.turn > 0,
                "IsPlayOrder": lambda *a: p().orders_played > 0,
                "CanActRegalisPieceAbility": lambda *a: not p().regalis_used,
                "CanActDivineSkillAbility": lambda *a: True,          # exe 0x140132610: uses (+0x9a2c) < 1; vgsim never uses one
                # decisions asked in this phase (Fighter +0x8F80); RFight reads the opponent's, garbage in game (LUA_API.md)
                "GetPhaseCnt": lambda *a: H.pl.phase_cnt if side == 0 else 0,
                # exe 0x140175d40: own card at (pos, idx) passes the game's name test 0x1401257e0 for cardId's name
                "CheckName": lambda pos=0, idx=0, cid=0, *a: H.same_name(H.at(side, pos, idx), cid),
                "CheckThisTurnFlag": this_turn,
            }

        def drive_checks_done():
            b = g.battle
            if b is None or b.drives_left is None or b.attacker not in g.inst:
                return 0
            return max(0, g.drive(b.attacker) - b.drives_left)

        def rand(a=0, b=1, *x):
            a, b = int(a), int(b)
            return H.pl.rng.randrange(a, b) if b > a else a

        util = {
            "GetPositionToBackCircle": lambda pos=0, *a: BEHIND_POS.get(int(pos), 0),
            "GetPositionToFrontCircle": lambda pos=0, *a: FRONT_OF.get(int(pos), 0),
            "GetRand": rand,
            # exe 0x140177e90 -> 0x1401270d0: the trigger being checked: its printed trigger power (+ statuses 0x22 /
            # 0x78, not modelled); 0 when no trigger card is being checked (was 10000 here until 2026-11-15)
            "GetTriggerPowerupVal": lambda *a: (g.card(g.trig.uid).trigger_power
                                                if g.trig and g.trig.uid in g.inst else 0),
            "IsAccelCircle": lambda *a: False,
            # exe 0x140177ba0 -> 0x140084390: always 5; 0x140177bd0 -> 0x140125f00: table 0x14074df9a (2..6),
            # index 5 or more answers 1
            "GetRearguardCircleNum": lambda *a: 5,
            "GetRearguardCirclePosition": lambda i=0, *a: (2, 3, 4, 5, 6)[int(i or 0)] if 0 <= int(i or 0) < 5 else 1,
            "IsBackCircle": lambda pos=0, *a: int(pos or 0) in BACK_POS,
            "IsFrontCircle": lambda pos=0, *a: int(pos or 0) in FRONT_POS,
            "IsBattleCircle": lambda pos=0, *a: 1 <= int(pos or 0) <= 6,
            "IsRearguardCircle": lambda pos=0, *a: 2 <= int(pos or 0) <= 6,
            "IsVanguardCircle": lambda pos=0, *a: int(pos or 0) == 1,
        }

        def setter(attr):
            def call(v=None, *a):
                setattr(H.ctx, attr, v)
            return call

        command = {
            "GetCancelFlag": lambda *a: H.ctx.cancel,
            "SetCancelFlag": lambda v=True, *a: setattr(H.ctx, "cancel", bool(v)),
            "SetCancel": lambda *a: setattr(H.ctx, "cancel", True),
            "GetSelectNum": lambda *a: H.ctx.select_num or 0,
            "SetSelectNum": lambda v=0, *a: setattr(H.ctx, "select_num", int(v or 0)),
            "GetStateCnt": lambda *a: H.ctx.state,
            # g_game +0x33e8 (eRidePhaseStep: 1 ride, 2 stride); vgsim: 2 while a Stride frame pays its cost (2026-11-23)
            # 2026-11-25 (user's fight log): NOT 2 while the Stride cost is asked in the game (stride.lua's test on it never
            # passed there); the cost hook tells a Stride by Ability.GetAbilityKind, as retail 0098 does
            "GetRidePhaseStep": lambda *a: (H.ctx.ride_step if H.ctx.ride_step is not None
                                            else 2 if g.phase == "stride_step" else (1 if g.phase == "ride" else 0)),
            "SetIndex": lambda v=0, *a: setattr(H.ctx, "cmd_index", int(v or 0)),
            "SelectMainPhaseType": setter("main_type"),
            "GetMainPhaseCardListSize": lambda k=0, *a: len(H.ctx.main_lists.get(int(k or 0), ())),
            "IsExistCatdInMainPhaseCardList": lambda k=0, cid=0, *a: int(cid or 0) in H.ctx.main_lists.get(int(k or 0), ()),
            "IsXOverDressOwner": lambda *a: False,
            "IsUpTo": lambda *a: bool(H.ctx.up_to),
            # exe 0x140173f40: fighter +0x14, which SelectMainPhaseType (0x14012ebc0) sets to its eMainPhaseSelect
            # argument; it stays for the Call / Move hooks of the same main-phase action
            "GetSelectMainPhase": lambda *a: H.ctx.main_type if H.ctx.main_type is not None else H.pl.main_sel,
        }

        def lst(items, weights, getter):
            def get(i=0, *a):
                i = int(i)
                return getter(items[i]) if 0 <= i < len(items) else 0

            def gw(i=0, *a):
                i = int(i)
                return weights[i] if 0 <= i < len(weights) else 0

            def sw(i=0, w=0, *a):
                i = int(i)
                if 0 <= i < len(weights):
                    weights[i] = int(w or 0)
            return get, gw, sw

        def pos_list():
            get, gw, sw = lst(H.ctx.pos, H.ctx.pos_w, lambda x: x)
            return get, gw, sw

        pos_tab = {
            "Get": lambda i=0, *a: pos_list()[0](i),
            "GetSize": lambda *a: len(H.ctx.pos),
            # eSide of the circle: every position list vgsim builds holds the deciding player's own circles
            "GetSide": lambda i=0, *a: e.eSide_Self,
            "GetWeight": lambda i=0, *a: pos_list()[1](i),
            "SetWeight": lambda i=0, w=0, *a: pos_list()[2](i, w),
        }

        def ab(i):
            i = int(i)
            return H.ctx.abil[i] if 0 <= i < len(H.ctx.abil) else None

        def ab_set(arr, i, w):
            i = int(i)
            if 0 <= i < len(arr):
                arr[i] = int(w or 0)

        ability_list = {
            "GetSize": lambda *a: len(H.ctx.abil),
            "GetCardId": lambda i=0, *a: ab(i)[1] if ab(i) else 0,
            "GetAbilityIdx": lambda i=0, *a: ab(i)[2] if ab(i) else 0,
            "GetCurrentPosition": lambda i=0, *a: ab(i)[3] if ab(i) else 0,
            "GetAccessIndex": lambda i=0, *a: (ab(i)[0] if ab(i)[0] is not None else -1) if ab(i) else -1,
            "IsAdditionalAbility": lambda i=0, *a: bool(ab(i) and ab(i)[0] is not None and ab(i)[1] != g.inst[ab(i)[0]].cid),
            "IsSentinel": lambda i=0, *a: bool(ab(i) and ab(i)[0] is not None and H.c_card(ab(i)[0]).sentinel),
            "GetWeightAbility": lambda i=0, *a: H.ctx.abil_wa[int(i)] if ab(i) else 0,
            "SetWeightAbility": lambda i=0, w=0, *a: ab_set(H.ctx.abil_wa, i, w),
            "GetWeight": lambda i=0, *a: H.ctx.abil_w[int(i)] if ab(i) else 0,
            "SetWeight": lambda i=0, w=0, *a: ab_set(H.ctx.abil_w, i, w),
        }

        def fr():
            return H.ctx.ability

        ability = {
            "GetAbilityIndex": lambda *a: fr().ab.index if fr() else 0,
            "GetAbilityKind": lambda *a: ({"auto": e.eAbilityKind_Auto, "act": e.eAbilityKind_Startup,
                                           "order": e.eAbilityKind_Order,
                                           "stride": e.eAbilityKind_Stride}.get(fr().kind, e.eAbilityKind_Auto)
                                          if fr() else 0),
            "GetAdditionalAbilityCardSide": lambda *a: 0,
            "GetAdditionalParentCardId": lambda *a: 0,
            "GetPlayingAbilityStep": lambda *a: fr().k if fr() else 0,
            "IsAdditionalAbility": lambda *a: bool(fr() and fr().cid != H.c_id(fr().holder)),
            "IsEnableCardAbility": lambda *a: True,
        }

        index_list = {
            "Get": lambda i=0, *a: H.ctx.index[int(i)] if 0 <= int(i) < len(H.ctx.index) else 0,
            "GetSize": lambda *a: len(H.ctx.index),
            "GetWeight": lambda i=0, *a: H.ctx.index_w[int(i)] if 0 <= int(i) < len(H.ctx.index) else 0,
            "SetWeight": lambda i=0, w=0, *a: ab_set(H.ctx.index_w, i, w),
        }

        def sel(i):
            i = int(i)
            return H.ctx.selected[i] if 0 <= i < len(H.ctx.selected) else None

        # LUA_API.md 5.2: the circles already chosen in this command; GetIndex(pos) = its index there or -1 (pos > 19:
        # -1). vgsim answered pos itself until 2026-11-15, so every circle looked taken to a script that skips those.
        return_pos = {
            "GetSize": lambda *a: len(H.ctx.return_pos),
            "GetPosition": lambda i=0, *a: (H.ctx.return_pos[int(i)] if 0 <= int(i or 0) < len(H.ctx.return_pos) else 0),
            "GetIndex": lambda pos=0, *a: (H.ctx.return_pos.index(int(pos)) if int(pos or 0) <= 19
                                           and int(pos or 0) in H.ctx.return_pos else -1),
        }

        select_card_list = {
            "GetSize": lambda *a: len(H.ctx.selected),
            "GetCardId": lambda i=0, *a: sel(i)[1] if sel(i) else 0,
            "GetCurrentPosition": lambda i=0, *a: sel(i)[3] if sel(i) else 0,
            "GetGrade": lambda i=0, *a: (H.card(sel(i)[1]).grade if sel(i) and H.card(sel(i)[1]) else 0),
        }
        return {"LuaCardList": lua_card_list, "PosCardList": pc(0), "RPosCardList": pc(1), "LuaCard": lua_card,
                "Fight": fight(0), "RFight": fight(1), "Util": util, "Command": command, "PosList": pos_tab,
                "AbilityList": ability_list, "Ability": ability, "IndexList": index_list,
                "SelectCardList": select_card_list, "ReturnPosList": return_pos}


LUA_SUPPORT = r"""
local _hook_limit = ...
function __vgsim_gapfn(tname, gap)
  return function(t, k)
    local is = type(k) == "string" and (k:find("^Is") or k:find("^Can") or k:find("^Check"))
    return function(...) gap(tname .. "." .. tostring(k)) if is then return false end return 0 end
  end
end
function __vgsim_tb(e)
  -- 2026-11-18: the failing function's locals too (read back as __vgsim_last_locals), for errors whose message alone
  -- ("attempt to index a nil value (field '?')") does not say what was nil
  local out, i = {}, 1
  while i <= 40 do
    local n, v = debug.getlocal(2, i)
    if not n then break end
    out[#out + 1] = n .. "=" .. tostring(v)
    i = i + 1
  end
  local info = debug.getinfo(2, "Sl")
  __vgsim_last_locals = (info and (info.short_src .. ":" .. tostring(info.currentline)) or "?") .. " " .. table.concat(out, " ")
  return debug.traceback(e, 2)
end
function __vgsim_call(name)
  local f = rawget(_G, name)
  if type(f) ~= "function" then return "missing" end
  debug.sethook(function() error("instruction limit reached", 2) end, "", _hook_limit)
  local ok, e = xpcall(f, __vgsim_tb)
  debug.sethook()
  if ok then return "ok" end
  return "error", tostring(e)
end
function __vgsim_run(chunk)
  debug.sethook(function() error("instruction limit reached", 2) end, "", _hook_limit)
  local ok, e = xpcall(chunk, debug.traceback)
  debug.sethook()
  if ok then return nil end
  return tostring(e)
end
"""


class LuaAIPlayer:
    """vgsim player driven by the game's CPU AI file `ai_no` (fight_ai_NNNN). One instance per fight."""

    name = "lua"

    def __init__(self, ai_no, seed=0, reload_each_call=True, patch=None, fresh_state=True):
        self.ai_no = ai_no
        # tools/mod_pipeline/ai_debug.py wrapped(): every FightLuaUpdate_* hook xpcall-wrapped when the game can open the
        # log (it always can: I: vgdd2_ai_debug.log). An error is logged and the list stays as it was, no freeze
        # (0099, our 62xx / 67xx AIs; not retail ai_training overrides like 1101 / 3000, not 6247). Read from the files.
        try:
            self.wrapped = any(b"^FightLuaUpdate_" in d and b"  ERROR" in d for _p, d, _s in ai_files(ai_no))
        except Exception:                               # noqa: BLE001 - no files: _start reports it
            self.wrapped = False
        # exe: FighterThinkAI vf51 (0x14013fb50) destroys the FightLua and builds a new one (0x140173450 -> 0x140173950:
        # new heap, every AI file loaded again) after each finished think, so no Lua global outlives a decision. One
        # think can make several calls (the real log: Call_Card answers right after SelectMainPhase, and "AI loaded"
        # before each call = the fight_ai files run again per call). fresh_state mirrors that: a fresh state (globals
        # the files made dropped, every file run again) at the start of each decision; False = the older model
        # (common files once per fight).
        self.fresh_state = fresh_state
        self.patch = patch          # Lua source run after the AI files (and after each reload): a proposed AI change;
        # a callable gets the player's side first (the Super mod's chunk depends on it: super_ai.deck_chunk)
        self.rng = random.Random(seed)
        self.reload_each_call = reload_each_call
        self.L = None
        self.g = None
        self.me = None
        self.host = None
        self.stats = {k: collections.Counter() for k in
                      ("calls", "errors", "missing", "took_nothing", "passed", "host_gaps", "no_row", "fallback",
                       "patch_counts")}
        self.samples = {"errors": {}, "took_nothing": {}, "fallback": {}}
        self.last = None            # the records of the decision just made (for the viewer)
        self._phase_seen = None
        self._guard_plan = None     # (battle key, [uids]) cards the Guard hook chose, placed one by one
        self.load_errors = []
        self.fan_mem, self.fan_log, self.fan_decisions = {}, [], 0   # Fan.Get / Set, Fan.Log, Fan.Self().decisions
        self.phase_cnt, self._cnt_key = 0, None   # decisions asked in this phase (Fighter +0x8F80: Fight.GetPhaseCnt)
        self.main_sel = 0                         # Command.GetSelectMainPhase between SelectMainPhase and its Call / Move
        self._patch_fn = self._patch_L = None

    # ---------------------------------------------------------- bookkeeping
    def count(self, what, key, sample=None):
        self.stats[what][key] += 1
        if sample is not None and what in self.samples:
            s = self.samples[what].setdefault(key, [])
            if len(s) < SAMPLES:
                s.append(sample)

    # ---------------------------------------------------------- Lua state
    def _start(self, g, me):
        import lupa.lua53 as L53
        self.g, self.me = g, me
        g.ask_single = True          # the exe asks one-option prompts too (0x14031ce00): the CPU's hook runs on them
        self.host = Host(self, g)
        self._drop, self._ordered = set(), None          # AUTO answers carried from _auto_order to _ab_use
        L = L53.LuaRuntime(unpack_returned_tuples=True, register_eval=False, register_builtins=False)
        self.L = L
        G = L.globals()
        G["io"] = None                                  # the AI 99 wrapper writes a log when io exists
        G["os"] = None
        for k, v in enums().items():
            G[k] = v
        L.execute(LUA_SUPPORT, INSTRUCTION_LIMIT)
        gapfn = L.globals()["__vgsim_gapfn"]
        setmt = L.eval("setmetatable")
        for name, funcs in self.host.tables().items():
            t = L.table_from(funcs)
            setmt(t, L.table_from({"__index": gapfn(name, self._gap)}))
            G[name] = t
        L.execute("common = {Print = function() end, BoardPrint = function() end} "
                  "CommonInfo = {Head = '', Indent = '', Rank = '', Tail = ''} FIGHT_SYSTEM_CARD_ID = -2")
        load = L.eval("load")
        from .fan_bridge import fan_table              # the engine's Fan table: every AI state gets it (aibridge.c)
        G["Fan"] = L.table_from(fan_table(self))
        L.execute("__vgsim_base = {} for k in pairs(_G) do __vgsim_base[k] = true end")
        self._chunks = []
        self._files = []
        files = ai_files(self.ai_no)
        run = G["__vgsim_run"]
        for path, data, _ in files:
            fn = load(data, "=" + path.rsplit("/", 1)[-1], "bt")   # FAN AI files 97NN are Lua source
            if isinstance(fn, tuple):
                fn = fn[0]
            if fn is None:
                self.load_errors.append(f"{path}: does not load")
                continue
            if path.startswith("lua/fight_ai/"):
                self._chunks.append(fn)
            self._files.append((path, fn))
            err = run(fn)
            if err:
                self.load_errors.append(f"{path}: {err.splitlines()[0]}")
            if "fight_ai_var_" in path:
                err = run(G["TableSetInit"]) if G["TableSetInit"] else "no TableSetInit"
                if err:
                    self.load_errors.append(f"TableSetInit: {err.splitlines()[0]}")
        self._apply_patch()
        for e in self.load_errors:
            self.count("errors", "load", e)
        self._tables()

    def _patch_counts(self):
        """A patch's own counters before the next think drops them: the Super chunk swallows its errors with pcall
        (agTry -> AG_Err) and counts its rule hits in AG_N (`lerr` = swallowed errors)."""
        G = self.L.globals()
        if G["AG_Err"]:
            self.stats["patch_counts"]["AG_Err"] += int(G["AG_Err"])
            G["AG_Err"] = 0
        for tab in ("AG_N", "AG_N2"):                  # agCount / agCount2
            n = G[tab]
            if n:
                for k, v in n.items():
                    self.stats["patch_counts"][str(k)] += int(v)
                G[tab] = self.L.table()                # agCount2 indexes AG_N2 without a nil check

    def _gap(self, name):
        self.count("host_gaps", name)

    def _apply_patch(self):
        if not self.patch:
            return
        if callable(self.patch):
            self.patch = self.patch(self.me)
        fn = self._patch_fn if self._patch_L is self.L else None   # compiled once per Lua state (the Super chunk is 480 KB)
        if fn is None:
            fn = self.L.eval("load")(self.patch, "=patch", "t")
            if isinstance(fn, tuple):
                fn, msg = fn[0], fn[1] if len(fn) > 1 else "?"
                if fn is None:
                    self.load_errors.append(f"patch: {msg}")
                    return
            self._patch_fn, self._patch_L = fn, self.L
        err = self.L.globals()["__vgsim_run"](fn)
        if err:
            self.load_errors.append(f"patch: {err.splitlines()[0]}")

    def _tables(self):
        """cid -> ComPrioList row (by eComPrioName) of this AI: the game pre-weights some lists from it."""
        L = self.L
        rows = L.execute("""
local out = {}
if not DeckCardTbl or not ComPrioList or not eComPrioName then return out end
for i = 1, #DeckCardTbl do
  local d, c = DeckCardTbl[i], ComPrioList[i]
  if d and d.id and c then
    local r = {}
    for k, v in pairs(eComPrioName) do r[k] = c[v] end
    out[d.id] = r
  end
end
return out""")
        self.prio = {}
        if rows:
            for cid, r in rows.items():
                self.prio[int(cid)] = {k: v for k, v in r.items()}

    def pre(self, cid, col):
        r = self.prio.get(cid)
        if r is None:
            self.stats["no_row"][cid] += 1
            return 0
        v = r.get(col)
        return int(v) if isinstance(v, (int, float)) else 0

    def _reload(self):
        if not self.reload_each_call:
            return
        run = self.L.globals()["__vgsim_run"]
        for fn in self._chunks:
            err = run(fn)
            if err:
                self.count("errors", "reload", err.splitlines()[0])
        self._apply_patch()

    def _fresh(self):
        """A new think: drop every global the AI files made, run all files again (common, var + TableSetInit, logic)."""
        if not (self.fresh_state and self.reload_each_call):
            return
        self.L.execute("local drop = {} for k in pairs(_G) do if not __vgsim_base[k] then drop[#drop + 1] = k end end "
                       "for _, k in ipairs(drop) do _G[k] = nil end")
        G = self.L.globals()
        run = G["__vgsim_run"]
        for path, fn in self._files:
            err = run(fn)
            if err:
                self.count("errors", "reload", err.splitlines()[0])
            if "fight_ai_var_" in path and G["TableSetInit"]:
                err = run(G["TableSetInit"])
                if err:
                    self.count("errors", "reload", err.splitlines()[0])
        self._apply_patch()

    def call(self, hook, ctx, rec=None):
        """Run FightLuaUpdate_<hook> with ctx; returns 'ok' / 'missing' / 'error'. Raises AIHang on an error only in strict()."""
        self.host.ctx = ctx
        self._phase_init()
        self.host.ctx = ctx
        self._reload()
        name = "FightLuaUpdate_" + hook
        self.stats["calls"][hook] += 1
        try:
            r = self.L.globals()["__vgsim_call"](name)
        except Exception as ex:                       # a Python error inside a host call
            r = ("error", f"{type(ex).__name__}: {ex}")
        status = r[0] if isinstance(r, tuple) else r
        if status == "missing":
            self.count("missing", hook)
        elif status == "error":
            msg = r[1] if isinstance(r, tuple) else "?"
            self.count("errors", hook, self._short_err(msg))
            if strict() and (not getattr(self, "wrapped", False) or "instruction limit" in str(msg)):
                # instruction limit too: an endless Lua loop freezes the game (xpcall in ai_debug does not stop it)
                raise AIHang(f"AI HANG (the game asks again forever): FightLuaUpdate_{hook}: {self._short_err(msg)}")
        if rec is not None:
            rec["status"] = status
        return status

    @staticmethod
    def _short_err(msg):
        """First line of a Lua traceback + the AI functions it went through (file:line in function)."""
        lines = [x.strip() for x in str(msg).splitlines() if x.strip()]
        if not lines:
            return "?"
        head = re.sub(r"^.*[\\/]lua[\\/]", "", lines[0])
        frames = []
        for x in lines[1:]:
            m = re.search(r"([\w]+\.lua):(\d+): in (?:function|upvalue|local|field|method) '?([\w.]+)'?", x)
            if m:
                frames.append(f"{m.group(3)} ({m.group(1)}:{m.group(2)})")
        return (head + (" <- " + " <- ".join(frames[:4]) if frames else ""))[:400]

    def _phase_init(self):
        g = self.g
        if self.host.ctx.stride_cost:
            # the game asks the Stride cost inside the ride phase (I: ai_debug 2026-11-26: Stride, Cost x8, THEN PhaseInit);
            # vgsim's phase is already main_start here, so its PhaseInit waits for the next hook (stride.lua's mark)
            return
        key = (g.turn, PHASES.get(g.phase, 4))
        if key != self._phase_seen:
            self._phase_seen = key
            self.host.ctx = Ctx()
            self._reload()
            self.stats["calls"]["PhaseInit"] += 1
            r = self.L.globals()["__vgsim_call"]("FightLuaUpdate_PhaseInit")
            if isinstance(r, tuple) and r[0] == "error":
                self.count("errors", "PhaseInit", self._short_err(r[1]))

    # ---------------------------------------------------------- the player interface
    def choose(self, g, moves):
        i, kind, ctx = g.pending
        if self.L is None or self.g is not g:
            self._start(g, i)
        else:
            self._fresh()
        key = (g.turn, PHASES.get(g.phase, 4))
        if key != self._cnt_key:
            self._cnt_key, self.phase_cnt = key, 0
        self.phase_cnt += 1
        self.fan_decisions = self.phase_cnt                       # aibridge.c ai_decisions reads the same +0x8F80
        self.last = []
        handler = getattr(self, "_" + kind, None)
        try:
            m = handler(g, i, moves, ctx) if handler else None
        except AIHang:
            raise
        except Exception as ex:                        # a bug on the vgsim side of the API: recorded (fatal in strict())
            import traceback
            tb = traceback.extract_tb(ex.__traceback__)[-1]
            self.count("errors", f"player:{kind}", f"{type(ex).__name__}: {ex} (lua_ai.py:{tb.lineno})")
            if strict():
                raise
            m = None
        # a Stride cost the game let the script overpay (_stride_cost) holds a legal payment: pay_entry takes any set >= N
        overpaid = m is not None and m[0] == "cost" and any(set(o[1]) <= set(m[1]) for o in moves if o[0] == "cost")
        if m not in moves and not overpaid:
            if m is not None:
                self.count("fallback", kind, f"answer {m!r} not legal")
            m = moves[0]
        self._patch_counts()
        g.ai_note = {"player": f"lua {self.ai_no:04d}", "records": self.last}
        return m

    # ---------------------------------------------------------- lists
    def entries(self, uids, owner=None):
        g = self.g
        out = []
        for u in uids:
            ins = g.inst[u]
            out.append((u, ins.cid, ins.owner if owner is None else owner, self.host.uid_pos(u)))
        return out

    def label(self, x):
        u, cid = x[0], x[1]
        c = self.g.db.get(cid)
        name = c.name if c else str(cid)
        where = POS_CIRC.get(x[3]) or POS_ZONE.get(x[3]) or str(x[3])
        return f"{where} {name}" + ("" if x[2] == self.me else " (rival)")

    def record(self, hook, ctx, status, pick=None, note="", what="cards", sel=None):
        if what == "cards":
            cands = [[self.label(x), ctx.w[k]] for k, x in enumerate(ctx.cards)]
        elif what == "pos":
            cands = [[POS_CIRC.get(p, str(p)), ctx.pos_w[k]] for k, p in enumerate(ctx.pos)]
        elif what == "abil":
            cands = [[f"{self.g.db[a[1]].name if a[1] in self.g.db else a[1]} #{a[2]}", ctx.abil_w[k]]
                     for k, a in enumerate(ctx.abil)]
        else:
            cands = [[f"option {o}", ctx.index_w[k]] for k, o in enumerate(ctx.index)]
        if sel is None and what == "cards" and hook in ("ChangeCard", "Guard"):
            sel = [k for k in range(len(ctx.cards)) if ctx.w[k] > 0]
        r = {"hook": hook, "status": status, "cands": cands, "pick": pick, "note": note, "sel": sel or []}
        self.last.append(r)
        return r

    def pick_one(self, hook, ctx, forced, what="cards"):
        """Call the hook and take the highest weight. Returns the index, or None when it took nothing and the
        decision may be left (forced=False). A forced decision with all weights <= 0 takes the first candidate."""
        n = {"cards": len(ctx.cards), "pos": len(ctx.pos), "abil": len(ctx.abil), "index": len(ctx.index)}[what]
        if ctx.up_to is None:
            ctx.up_to = not forced
        status = self.call(hook, ctx)
        ws = {"cards": ctx.w, "pos": ctx.pos_w, "abil": ctx.abil_w, "index": ctx.index_w}[what]
        k, w = argmax(ws, n)
        note = ""
        if n == 0:
            self.record(hook, ctx, status, None, "empty list", what)
            return None
        if what == "cards":                              # the exe's weighted draw / random pick, not the argmax
            kc = exe_card_pick([int(x or 0) for x in ws[:n]], bool(ctx.up_to), self.rng)
            if kc is None:
                self.stats["passed"][hook] += 1
                self.record(hook, ctx, status, None, "took nothing (sum <= 0, up to)", what)
                return None
            if sum(int(x or 0) for x in ws[:n]) <= 0:
                self.count("took_nothing", hook, self._cand_text(ctx, what))
                note = "all weights <= 0: a random card (exe shuffle)"
            r = self.record(hook, ctx, status, kc, note or "exe weighted draw", what, sel=[kc])
            r["pick"] = r["cands"][kc][0]
            return kc
        if w <= 0:
            cands = self._cand_text(ctx, what)
            if ctx.ability is not None:
                f = ctx.ability
                cands = f"{self.g.db[f.cid].code if f.cid in self.g.db else f.cid}#{f.ab.index}: {cands}"
            if forced:
                self.count("took_nothing", hook, cands)
                note = "took nothing: first candidate (forced)"
            else:
                self.stats["passed"][hook] += 1
                self.record(hook, ctx, status, None, "took nothing (pass)", what)
                return None
        r = self.record(hook, ctx, status, k, note, what, sel=[k])
        r["pick"] = r["cands"][k][0]
        return k

    def _cand_text(self, ctx, what):
        if what == "cards":
            return ", ".join(self.label(x) for x in ctx.cards)[:300]
        if what == "pos":
            return ", ".join(POS_CIRC.get(p, str(p)) for p in ctx.pos)
        if what == "abil":
            return ", ".join(f"{a[1]}#{a[2]}" for a in ctx.abil)
        return ", ".join(str(o) for o in ctx.index)

    # ---------------------------------------------------------- decisions
    def _mulligan(self, g, i, moves, ctx):
        pl = g.p[i]
        c = Ctx(cards=self.entries(sorted(pl.hand)))
        c.up_to = True                                   # every card above 0 goes back, none at all allowed
        status = self.call("ChangeCard", c)
        back = tuple(sorted(x[0] for k, x in enumerate(c.cards) if c.w[k] > 0))
        self.record("ChangeCard", c, status, f"{len(back)} back", "every card above 0 goes back")
        return ("mulligan", back)

    def _ride(self, g, i, moves, ctx):
        pl = g.p[i]
        hand_rides = [m[1] for m in moves if m[0] == "ride"]
        deck_rides = sorted({m[1] for m in moves if m[0] == "ride_deck"})
        cards = self.entries(hand_rides) + self.entries(deck_rides)
        c = Ctx(cards=cards, slots={_e().eLuaCard_TmpRide: []})
        for k, x in enumerate(c.cards):
            c.w[k] = self.pre(x[1], "Ride")
        k = self.pick_one("Ride", c, forced=("pass",) not in moves)
        if k is None or c.cancel:
            if c.cancel and k is not None:
                self.last[-1]["note"] = "cancel flag: no ride"
            return ("pass",)
        u = c.cards[k][0]
        if u in hand_rides:
            return ("ride", u)
        if ("ride_deck", u, None) in moves:                # status 76: no discard needed
            return ("ride_deck", u, None)
        hand = sorted(d for (_, r, d) in [m for m in moves if m[0] == "ride_deck"] if r == u and d is not None)
        c2 = Ctx(cards=self.entries(hand), slots={_e().eLuaCard_TmpRide: [u]})
        k2 = self.pick_one("RideRemove", c2, forced=True)
        return ("ride_deck", u, c2.cards[k2 or 0][0])

    def _stride(self, g, i, moves, ctx):
        """Stride step (request 41 -> FightLuaUpdate_Stride, LuaCardList = the G units; LUA_API.md 2). The game's choice is
        "up to": a script without the hook leaves every weight 0 and the CPU never strides (2026-11-23: vgsim took the first
        G unit here, so CPUs strode in vgsim only)."""
        units = [m[1] for m in moves if m[0] == "stride"]
        c = Ctx(cards=self.entries(units))
        k = self.pick_one("Stride", c, forced=False)
        if k is None or c.cancel:
            return ("pass",)
        u = c.cards[k][0]
        return next(m for m in moves if m[0] == "stride" and m[1] == u)

    def _g_assist(self, g, i, moves, ctx):
        c = Ctx()
        status = self.call("GAssistPlaying", c)
        yes = (c.cmd_index or 0) == 0
        self.record("GAssistPlaying", c, status, "yes" if yes else "no", "Command index 0 = yes")
        if not yes:
            return ("pass",)
        cands = [m[1] for m in moves if m[0] == "g_assist" and m[1] is not None]
        if not cands:
            return ("g_assist", None)
        c2 = Ctx(cards=self.entries(cands))
        k = self.pick_one("GAssistAppend", c2, forced=False)
        return ("g_assist", c2.cards[k][0]) if k is not None else ("g_assist", None)

    def _g_remove(self, g, i, moves, ctx):
        pl = g.p[i]
        n = len(moves[0]) - 1
        c = Ctx(cards=self.entries(sorted(pl.hand)))
        status = self.call("GAssistRemove", c)
        order = sorted(range(len(c.cards)), key=lambda k: (-c.w[k], k))
        pick = tuple(sorted(c.cards[k][0] for k in order[:n]))
        self.record("GAssistRemove", c, status, ", ".join(self.label(x) for x in c.cards if x[0] in pick),
                    "the two highest weights", sel=[k for k, x in enumerate(c.cards) if x[0] in pick])
        return ("remove",) + pick

    def _main(self, g, i, moves, ctx):
        e = _e()
        calls = [m for m in moves if m[0] == "call"]
        orders = [m for m in moves if m[0] == "order"]
        acts = [m for m in moves if m[0] in ("act", "crest_draw")]
        if not (calls or orders or acts or any(m[0] == "swap" for m in moves)):
            return ("end",)
        pl = g.p[i]
        playable = sorted({m[1] for m in calls + orders if m[1] in pl.hand})
        abil = self._act_entries(acts)
        c = Ctx(cards=self.entries(playable), abilities=abil)
        for k, x in enumerate(c.cards):
            c.w[k] = self.pre(x[1], "NCall")
        cols = {m[1] for m in moves if m[0] == "swap"}
        movers = [pl.circles[p] for p in ("FL", "BL", "FR", "BR") if p[1] in cols and pl.circles[p] is not None]
        c.main_lists = {e.eMainPhaseSelect_Call: [g.inst[m[1]].cid for m in calls],
                        e.eMainPhaseSelect_PlayOrder: [g.inst[m[1]].cid for m in orders],
                        e.eMainPhaseSelect_Startup: [x[1] for x in abil],
                        e.eMainPhaseSelect_Move: [g.inst[u].cid for u in movers]}
        self.main_sel = 0
        status = self.call("SelectMainPhase", c)
        t = c.main_type
        self.main_sel = t if t is not None else 0
        names = {e.eMainPhaseSelect_Call: "Call", e.eMainPhaseSelect_PlayOrder: "PlayOrder",
                 e.eMainPhaseSelect_Startup: "Startup", e.eMainPhaseSelect_Move: "Move",
                 e.eMainPhaseSelect_OverDress: "OverDress", e.eMainPhaseSelect_XOverDress: "XOverDress"}
        tname = names.get(t, "none" if t is None else str(t))
        self.record("SelectMainPhase", c, status, tname, "Command.SelectMainPhaseType")
        if tname == "Call" and calls:
            m = self._main_call(calls)
            if m is not None:
                return m
        elif tname == "PlayOrder" and orders:
            cc = Ctx(cards=self.entries(sorted({m[1] for m in orders})))
            k = self.pick_one("PlayOrder", cc, forced=False)
            if k is not None:
                return ("order", cc.cards[k][0])
        elif tname == "Startup" and acts:
            ca = Ctx(abilities=abil)
            if self.L.globals()["__vgsim_act_argmax"]:       # ai_patches/act_argmax.lua: the pre-2026-11-15 model
                k = self.pick_one("StartupAbility", ca, forced=False, what="abil")
            else:
                # the exe's draw (hook 10 shares it with AutoAbility); its ACT list sets +0x8f98 (0x14013f771), so
                # every weight <= 0 = no ACT
                ca.up_to = True
                status = self.call("StartupAbility", ca)
                k = exe_ability_pick(ca.abil_w, [False] * len(abil), self.rng)
                r = self.record("StartupAbility", ca, status, k, "exe weighted draw" if k is not None
                                else "every weight <= 0: no ACT", "abil", sel=[] if k is None else [k])
                if k is not None:
                    r["pick"] = r["cands"][k][0]
            if k is not None:
                return acts[k]
        elif tname not in ("Move", "none"):
            self.count("fallback", f"SelectMainPhase {tname}", "a main phase type vgsim has no move for")
        return self._main_move(g, i, moves)

    def _act_entries(self, acts):
        out = []
        for m in acts:
            if m[0] == "crest_draw":
                out.append((None, ENERGY_GENERATOR, 1, 19))
            else:
                _, u, giver, idx = m
                out.append((u, giver, idx, self.host.uid_pos(u)))
        return out

    def _main_call(self, calls):
        g = self.g
        e = _e()
        cands = sorted({m[1] for m in calls})
        c = Ctx(cards=self.entries(cands))
        k = self.pick_one("Call_Card", c, forced=True)
        u = c.cards[k][0]
        circles = [m[2] for m in calls if m[1] == u]
        cp = Ctx(cards=self.entries([u]), pos=[CIRC_POS[p] for p in circles],
                 slots={e.eLuaCard_TmpCallCard: [u]})
        kp = self.pick_one("Call_Position", cp, forced=True, what="pos")
        return ("call", u, circles[kp])

    def _main_move(self, g, i, moves):
        swaps = [m for m in moves if m[0] == "swap"]
        pl = g.p[i]
        sides = {m[1] for m in swaps}                    # only units in a column that can swap now (2026-11-18: BC or a
        units = [pl.circles[p] for p in ("FL", "FR", "BL", "BR") if pl.circles[p] is not None   # blocked column was
                 and ("L" if p in ("FL", "BL") else "R") in sides]                                  # offered: fallback Move)
        if not units:
            return ("end",)
        c = Ctx(cards=self.entries(units))
        k = self.pick_one("Move", c, forced=False)
        if k is None:
            return ("end",)
        pos = g.inst[c.cards[k][0]].pos
        side = "L" if pos in ("FL", "BL") else "R" if pos in ("FR", "BR") else None
        if ("swap", side) in swaps:
            return ("swap", side)
        self.count("fallback", "Move", f"{pos} cannot move in vgsim")
        return ("end",)

    def _attack(self, g, i, moves, ctx):
        e = _e()
        atks = [m for m in moves if m[0] == "attack"]
        if not atks:
            return ("end",)
        pl = g.p[i]
        apos = []
        for m in atks:
            if m[1] not in apos:
                apos.append(m[1])
        c = Ctx(cards=self.entries([pl.circles[p] for p in apos]))
        k = self.pick_one("Attacker", c, forced=False)
        if k is None:
            return ("end",)
        a = apos[k]
        au = pl.circles[a]
        mine = [m for m in atks if m[1] == a]
        boost = False
        if any(m[3] for m in mine):
            from .engine import BEHIND
            bu = pl.circles[BEHIND[a]]
            cb = Ctx(cards=self.entries([bu]), slots={e.eLuaCard_TmpAttacker: [au], e.eLuaCard_Attacker: [au]})
            boost = self.pick_one("Booster", cb, forced=False) is not None
            bslot = [bu] if boost else []
        else:
            bslot = []
        targets = []
        for m in mine:
            if m[2] not in targets:
                targets.append(m[2])
        if targets == ["ALL"]:
            self.last.append({"hook": "Target", "status": "skipped", "cands": [], "pick": "ALL",
                              "note": "attacks every front unit"})
            t = "ALL"
        else:
            op = g.p[1 - i]
            ct = Ctx(cards=self.entries([op.circles[p] for p in targets]),
                     slots={e.eLuaCard_Attacker: [au], e.eLuaCard_TmpAttacker: [au], e.eLuaCard_Booster: bslot,
                            e.eLuaCard_TmpBooster: bslot})
            kt = self.pick_one("Target", ct, forced=True)
            t = targets[kt]
        m = ("attack", a, t, boost)
        return m if m in moves else ("attack", a, t, not boost)

    def _guard(self, g, i, moves, ctx):
        b = g.battle
        key = (g.turn, g.stats["attacks"])
        if self._guard_plan is None or self._guard_plan[0] != key:
            self._guard_plan = (key, [], 0)
        _, plan, calls = self._guard_plan
        multi = any(m[0] == "guard" and len(m) > 2 for m in moves)
        while plan:
            u = plan.pop(0)
            for m in moves:
                if (m[0] == "guard" and m[1] == u and (not multi or m[2] == getattr(self, "_mg_circle", None))) or \
                        (m[0] == "intercept" and g.p[i].circles.get(m[1]) == u):
                    if b is not None:                    # more of the same plan to place: hold their AUTOs
                        b.hold_guard_autos = bool(plan)  # (Engine._run), as the game calls them at once
                    return m
        if b is not None:
            b.hold_guard_autos = False
        if calls >= 6:                                  # the game calls again after each placement; cap the loop
            return ("done",)
        if multi:
            return self._multi_guard(g, i, moves, ctx, key, calls)
        hand = [m[1] for m in moves if m[0] == "guard"]
        inter = [g.p[i].circles[m[1]] for m in moves if m[0] == "intercept"]
        uniq = []
        for u in hand + inter:
            if u not in uniq:
                uniq.append(u)
        if not uniq:
            return ("done",)
        c = Ctx(cards=self.entries(uniq), state=calls)
        c.up_to = True                                   # any number of guardians, none allowed
        status = self.call("Guard", c)
        chosen = [x[0] for k, x in enumerate(c.cards) if c.w[k] > 0]
        lim = g.guard_min(i)                             # status 22: hand guardians only N or more at once. A plan with
        hand_ch = [u for u in chosen if u in hand]       # fewer, nothing placed yet = no hand guard (vgsim placed the
        if lim > 1 and 0 < len(hand_ch) < lim and not getattr(b, "hand_guards", {}).get(i, 0):   # first, then had no
            chosen = [u for u in chosen if u not in hand_ch]   # "done" for the AI: fallback guard x89, 2026-11-18)
            self.count("host_gaps", "Guard plan under the guardian lower limit (status 22): hand cards dropped")
        self._guard_plan = (key, chosen, calls + 1)
        self.record("Guard", c, status, ", ".join(self.label(x) for x in c.cards if x[0] in chosen) or None,
                    "every card above 0 guards" + ("" if chosen else "; took nothing (no more guardians)"))
        if not chosen:
            self.stats["passed"]["Guard"] += 1
            return ("done",)
        return self._guard(g, i, moves, ctx)

    def _multi_guard(self, g, i, moves, ctx, key, calls):
        """An attack on several units ("battles all front units"): the game asks FightLuaUpdate_MultiGuard_Target which
        attacked unit to guard (AI 0097 / 0099: MultiGuardTargetSelect weights each by prio, the vanguard +10000 when a
        hit loses, 0 when the attack can't hit it), then FightLuaUpdate_MultiGuard_Guardian (Common_GuardStep, as Guard)
        for that unit's guardians. INFERRED from the Lua: highest weight wins, and both are asked again after each
        placement like Guard (a unit already safe gets weight 0). Before 2026-11-15 vgsim used Guard on the first target."""
        b = g.battle
        tg = [(p, u) for p, u in b.targets if g.inst.get(u) is not None and g.pos_of(u) == p]
        ct = Ctx(cards=self.entries([u for _, u in tg]))
        k = self.pick_one("MultiGuard_Target", ct, forced=False)
        if k is None:
            self._guard_plan = (key, [], calls + 1)
            return ("done",)
        tu = ct.cards[k][0]
        self._mg_circle = next(p for p, u in tg if u == tu)
        hand = sorted({m[1] for m in moves if m[0] == "guard" and m[2] == self._mg_circle})
        inter = [g.p[i].circles[m[1]] for m in moves if m[0] == "intercept"]
        uniq = [u for u in dict.fromkeys(hand + inter)]
        if not uniq:
            return ("done",)
        e = _e()
        c = Ctx(cards=self.entries(uniq), state=calls, slots={e.eLuaCard_Target: [tu]})
        c.up_to = True
        status = self.call("MultiGuard_Guardian", c)
        chosen = [x[0] for k2, x in enumerate(c.cards) if c.w[k2] > 0]
        self._guard_plan = (key, chosen, calls + 1)
        self.record("MultiGuard_Guardian", c, status, ", ".join(self.label(x) for x in c.cards if x[0] in chosen) or None,
                    f"for {self._mg_circle}" + ("" if chosen else "; took nothing"))
        if not chosen:
            self.stats["passed"]["Guard"] += 1
            return ("done",)
        return self._guard(g, i, moves, ctx)

    def _trigger(self, g, i, moves, ctx):
        t = g.trig
        kind = g.card(t.uid).trigger_kind
        units = [g.p[i].circles[p] for p in ("VC", "BC", "FL", "FR", "BL", "BR")
                 if g.p[i].circles[p] is not None and not g.inst[g.p[i].circles[p]].locked]
        firsts = []
        for m in moves:
            if m[1] not in firsts:
                firsts.append(m[1])
        a = None
        if kind in (cdb.TR_CRIT, cdb.TR_STAND):
            hook = "Critical" if kind == cdb.TR_CRIT else "StandTrigger"
            ca = Ctx(cards=self.entries([u for u in units if u in firsts]))
            k = self.pick_one(hook, ca, forced=True)
            a = ca.cards[k][0] if k is not None else firsts[0]
        elif kind == cdb.TR_HEAL and firsts != [None]:
            ch = Ctx(cards=self.entries([u for u in firsts if u is not None]))
            k = self.pick_one("Heal", ch, forced=True)
            a = ch.cards[k][0] if k is not None else firsts[0]
        elif kind == cdb.TR_OVER:
            self.call("OverTrigger", Ctx())
        seconds = [m[2] for m in moves if m[1] == a]
        cp = Ctx(cards=self.entries([u for u in units if u in seconds]))
        k = self.pick_one("Power", cp, forced=True)
        b = cp.cards[k][0] if k is not None and cp.cards else (seconds[0] if seconds else None)
        return ("trigger", a, b)

    def _auto_order(self, g, i, moves, ctx):
        # request 16 -> FightLuaUpdate_AutoAbility over the waiting AUTOs, then the game's weighted draw
        abil, mand, keys = [], [], []
        for m in moves:
            s = g.standby[m[1]]
            u = s["holder"] if s["holder"] in g.inst else None
            abil.append((u, s["cid"], s["ab"].index, self.host.auto_pos(u) if u is not None else 0))
            mand.append(mandatory_auto(s["ab"]))
            keys.append((s["holder"], s["cid"], s["ab"].index))
        c = Ctx(abilities=abil)
        status = self.call("AutoAbility", c)
        k = exe_ability_pick(c.abil_w, mand, self.rng)
        if k is None:
            # shortcut: vgsim drops them by answering "no" at each one's cost / optional question; an N/Turn or keyword
            # 20 / 32 AUTO without a cost or "may" asks nothing and still resolves (the exe drops it too)
            self._drop = set(keys)
            self.record("AutoAbility", c, status, None, "no pick, none mandatory: every waiting AUTO dropped", "abil")
            return moves[0]
        self._ordered = keys[k]
        r = self.record("AutoAbility", c, status, k, "exe weighted draw", "abil", sel=[k])
        r["pick"] = r["cands"][k][0]
        return moves[k]

    # ---------------------------------------------------------- ability questions
    def _abil_ctx(self, ctx, **kw):
        f = ctx["frame"]
        return Ctx(ability=f, slots={_e().eLuaCard_AbilityPlayer: [f.holder] if f.holder in self.g.inst else []},
                   **kw)

    def _ab_use(self, g, i, moves, ctx):
        # The exe asks request 16 (AutoAbility) before any waiting AUTO starts, a lone one too (vgsim starts a lone one
        # without _auto_order): weight <= 0 on a non-mandatory AUTO drops it. Then "pay this cost?" is SelectWindow
        # (request 17 sub-state 7, 0x140145e20). INFERRED: the optional ("may", no cost) question also reaches
        # SelectWindow, and the cost question is always asked (the exe skips it when request +0x1876 is off; what
        # sets that flag is not traced)
        f = ctx["frame"]
        why = ctx.get("why")
        if f.kind == "auto" and f.k == 0 and why in ("cost", "optional"):
            key = (f.holder, f.cid, f.ab.index)
            if key in self._drop:
                self._drop.discard(key)
                self.last.append({"hook": "AutoAbility", "status": "earlier", "cands": [], "pick": None,
                                  "note": "dropped with the other waiting AUTOs", "sel": []})
                return ("no",)
            if key != self._ordered and (why == "cost" or not mandatory_auto(f.ab)):     # (hardcoded: no step rows)
                ab = (f.holder if f.holder in g.inst else None, f.cid, f.ab.index,
                      self.host.auto_pos(f.holder) if f.holder in g.inst else 0)
                ca = self._abil_ctx(ctx, abilities=[ab])
                st = self.call("AutoAbility", ca)
                if exe_ability_pick(ca.abil_w, [False], self.rng) is None:
                    self.record("AutoAbility", ca, st, None, "lone waiting AUTO, weight <= 0: dropped", "abil")
                    return ("no",)
                self.record("AutoAbility", ca, st, 0, "lone waiting AUTO: picked", "abil", sel=[0])
            self._ordered = None
        c = self._abil_ctx(ctx)
        status = self.call("SelectWindow", c)
        yes = (c.cmd_index or 0) == 0
        self.record("SelectWindow", c, status, "yes" if yes else "no", f"{why}: Command index 0 = yes")
        return ("yes",) if yes else ("no",)

    def _stride_cost(self, g, f, ctx):
        """The game's Stride cost ask (cost 27). User's fight log 2026-11-25: five Cost calls with a list of 5, 4, 3, 2, 1
        cards = Leon's whole hand for one Stride: every card left is offered again after each pick, also past the total,
        until the script leaves no weight above 0. vgsim offered only cards of a minimal payment, which hid it.
        INFERRED: the ask is forced until the total is reached and "up to" after it."""
        cands, n = ip.cost_cands(g, f, ctx["entry"])
        chosen = []
        while len(chosen) < len(cands):
            done = sum(ip.stride_grade(g, u, f) for u in chosen) >= n
            # as the game asks it (I: ai_debug 2026-11-26, stride.lua's gates all failed there): no ability (a Stride is
            # none: GetAbilityKind 0, no AbilityPlayer), ride step not 2. INFERRED worst case: SelectCardList empty
            c = Ctx(cards=self.entries(sorted(u for u in cands if u not in chosen)), state=len(chosen))
            c.ride_step, c.stride_cost = 0, True
            for k, x in enumerate(c.cards):
                c.w[k] = self.pre(x[1], "HandCost")
            k = self.pick_one("Cost", c, forced=not done)
            if k is None:
                break
            chosen.append(c.cards[k][0])
        return ("cost", tuple(sorted(chosen)))

    def _ab_cost(self, g, i, moves, ctx):
        f = ctx["frame"]
        if f.kind == "stride" and ctx.get("entry") is not None and ip.cost_parts(ctx["entry"])[0] == 27:
            return self._stride_cost(g, f, ctx)
        opts = [m[1] for m in moves if m[0] == "cost"]   # ask_single adds ("no",) (back out): the CPU still pays
        cands = sorted({u for o in opts for u in o})
        need = max(len(o) for o in opts)
        exact = len({len(o) for o in opts}) == 1
        col = {"damage": "CBCost", "soul": "SBCost", "hand": "HandCost"}
        chosen = []
        while len(chosen) < need:
            # only cards that still complete some legal payment (the game offers the legal ones each step); before
            # 2026-11-15 every candidate was offered and 33 of 3,761 hunt fights picked a set that was no option
            left = [u for u in cands if u not in chosen and any(set(chosen) | {u} <= set(o) for o in opts)]
            if not left:
                break
            c = self._abil_ctx(ctx, cards=self.entries(left), selected=self.entries(chosen), state=len(chosen))
            for k, x in enumerate(c.cards):
                c.w[k] = self.pre(x[1], col.get(g.inst[x[0]].zone, ""))
            k = self.pick_one("Cost", c, forced=exact or not chosen)
            if k is None:
                break
            chosen.append(c.cards[k][0])
        want = tuple(sorted(chosen))
        if ("cost", want) in moves:
            return ("cost", want)
        best = max((m for m in moves if m[0] == "cost"),
                   key=lambda m: (len(set(m[1]) & set(chosen)), -abs(len(m[1]) - len(chosen))))
        self.count("fallback", "Cost", f"picked {want} not an option")
        return best

    def _ab_select(self, g, i, moves, ctx):
        f = ctx["frame"]
        mode, _ = ip.select_mode(ctx["select"])
        picks = [m[1] for m in moves if m[0] == "pick"]
        can_stop = ("stop",) in moves
        hook = "AbilityCall_Card" if mode == 2 else "AbilityTarget"
        sel = [p if isinstance(p, int) else p[0] for p in f.picks]
        c = self._abil_ctx(ctx, cards=self.entries(picks), selected=self.entries([u for u in sel if u in g.inst]),
                           state=len(sel))
        k = self.pick_one(hook, c, forced=not can_stop)
        if k is None:
            return ("stop",)
        return ("pick", c.cards[k][0])

    def _ab_circle(self, g, i, moves, ctx):
        e = _e()
        f = ctx["frame"]
        circles = [m[1] for m in moves if m[0] == "circle"]
        # a circle on the OTHER side (D-SS09/001 "your opponent calls that card") goes to the hook too, as the exe asks any
        # circle select (softness item 3, 2026-12-05; was a quiet FL / FR). If the hook errors there (2026-11-18 AI 1800
        # indexed nil), that is the game's re-ask freeze: AIHang in strict mode, the usual fallback otherwise
        card = ctx.get("card")
        u = card if isinstance(card, int) and card in g.inst else None
        tmp = None
        if u is None and isinstance(card, int) and card in g.db:   # a token / marker card id: no live card yet, but
            u = tmp = g._new(card, i)                     # Common_CallPositionSelect indexes the call card (2026-11-18:
        #                                                  "attempt to index a nil value" on marker / token calls)
        cards = self.entries([u]) if u is not None else []
        c = self._abil_ctx(ctx, cards=cards, pos=[CIRC_POS.get(p, 0) for p in circles], state=len(f.picks) - 1)
        c.return_pos = [CIRC_POS.get(x[1], 0) for x in f.picks if isinstance(x, tuple) and x[1] is not None]
        if u is not None:
            c.slots[e.eLuaCard_TmpCallCard] = [u]
        try:
            k = self.pick_one("AbilityCall_Position", c, forced=("stop",) not in moves, what="pos")
        finally:
            if tmp is not None:
                g.inst.pop(tmp, None)
        if k is None:
            return ("stop",)
        return ("circle", circles[k])

    def _ab_option(self, g, i, moves, ctx):
        opts = [m[1] for m in moves]
        c = self._abil_ctx(ctx, index=opts)
        k = self.pick_one("AbilitySelect", c, forced=True, what="index")
        return ("option", opts[k if k is not None else 0])

    # ---------------------------------------------------------- reports
    def report(self):
        s = {k: dict(v) for k, v in self.stats.items()}
        s["ai"] = self.ai_no
        s["samples"] = self.samples
        s["load_errors"] = self.load_errors
        return s


def merge_reports(reports):
    """Add up LuaAIPlayer.report() dicts (one per fight)."""
    out = {k: collections.Counter() for k in
           ("calls", "errors", "missing", "took_nothing", "passed", "host_gaps", "no_row", "fallback", "patch_counts")}
    samples = {"errors": {}, "took_nothing": {}, "fallback": {}}
    for r in reports:
        for k in out:
            out[k].update(r.get(k, {}))
        for what, d in r.get("samples", {}).items():
            for key, lst in d.items():
                s = samples[what].setdefault(key, [])
                for x in lst:
                    if x not in s and len(s) < SAMPLES:
                        s.append(x)
    return out, samples
