"""Replay oracle (goal 1, 2026-12-01): play a fight the game recorded (.vgr, engine replay.c) in vgsim with the SAME decks, the
SAME random numbers (exe_fightrand: the exe's xorshift128 + deck shuffle, proven bit-exact) and the recorded decisions, and
compare vgsim with the game's own per-decision log (.vgx, fightlog.c: who is asked what, turn, turn player, damage, hand) and its
resolved abilities. Stops at the FIRST difference and prints it with vgsim's last log lines.

    cd "Modding Stuff/tools"
    $env:VGSIM_POOL="author"; $env:VGSIM_G_TEST="1"
    python -E -X utf8 -m vgsim.oracle_replay "C:/Users/<you>/Saved Games/VGDD2/Replays/20261201-102152_CPU.vgr" [--all DIR]

Only fights recorded with the current data match (2026-12-01 on). vgsim must read the same cards (VGSIM_POOL=author = I: as
installed). shortcut: request kinds without a vgsim mapping (janken, go first, the both-players acknowledgement 18) are skipped;
any other unmapped answer is reported as the difference (honest stop, not a pass). Abilities are compared by the cards that began
to resolve between two decisions (.vgx "A" lines vs vgsim's started frames).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import carddb as cdb
from . import exe_fightrand as fr
from .engine import COLUMNS, RCS as ENGINE_RCS, Game
from .exe_zones import POSITIONS

SKIP_REQ = {1, 2, 18}                       # janken, go first / second, the empty acknowledgement both players answer
REQ_KIND = {3: "mulligan", 5: "ride", 7: "main", 8: "attack", 9: "guard", 10: "trigger", 12: "trigger", 13: "trigger",
            14: "trigger", 41: "stride"}             # 22 at vgsim's "stride" = the G unit (translate)   # 15 / 16 / 17: ability prompts (ab_* / auto_order)
POS_OF = POSITIONS                          # exe circle number -> vgsim position name


def read_vgx(path):
    d, a = [], []
    p = Path(path)
    if not p.exists():
        return d, a
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        f = line.split()
        if f and f[0] == "D" and len(f) >= 11:
            d.append(tuple(int(x) for x in f[1:11]))     # n slot req turn phase tp dmg0 dmg1 hand0 hand1
        elif f and f[0] == "A" and len(f) >= 6:
            a.append(tuple(int(x) for x in f[1:6]))      # n owner card index turn
    return d, a


class _ExeRng:
    """stands in for Game.rng: shuffle() is the exe's (stream A of the shuffling player); any other draw is vgsim's own random
    and is noted (a divergence risk the report names)"""
    def __init__(self, game_ref, py):
        self.g, self.py, self.other = game_ref, py, []

    def shuffle(self, lst):
        g = self.g()
        i = g._shuf_player
        # vgsim's deck top is the END of the list, the exe's is index 0; but vgsim's _setup appends the deck in record order, while
        # the exe's start deck has the first record on TOP: the setup shuffle reads the list as it is
        exe = lst[:] if i not in g._set_up else lst[::-1]
        g._set_up.add(i)
        lst[:] = fr.shuffle(g._fr[i], 0, exe)[::-1]

    def __getattr__(self, name):
        self.other.append(name)
        return getattr(self.py, name)


class OracleGame(Game):
    def __init__(self, db, d0, d1, flats, first):
        import random
        import weakref
        self._fr = [fr.FightRand(fr.flat_deck(f)[0]) for f in flats]
        self._created = {0: [], 1: []}
        self._pool_free = {0: {}, 1: {}}                 # Standard token pool records vgsim has no card for yet
        self.rig = {}                                    # request 30 answers waiting for that player's next trigger check
        self._uid = None                                 # the record -> uid maps once set up (tokens join them)
        self._shuf_player = 0
        self._set_up = set()
        self._pre_rng = _ExeRng(weakref.ref(self), random.Random(0))
        super().__init__(db, d0, d1, seed=0, first=first)

    def __setattr__(self, k, v):
        if k == "rng" and "_pre_rng" in self.__dict__:   # Game.__init__ sets its own random.Random: keep ours
            v = self.__dict__["_pre_rng"]
        object.__setattr__(self, k, v)

    def _new(self, cid, owner):
        u = super()._new(cid, owner)
        self._created[owner].append(u)
        free = [r for r in self._pool_free[owner].get(cid, ()) if self._pool_open(owner, r)] if self._uid is not None else []
        if free:                                         # a token made during the fight = the first free pool record of
            self._uid[owner][free[0]] = u                # its id; a record whose token left the field is free again (the
        return u                                         # game reuses it: 171055 #20 and #54 both name record 140)

    def _pool_open(self, owner, rec):
        x = self._uid[owner].get(rec)
        return x is None or (isinstance(x, int) and x not in self.inst)

    def _dskill_take(self, i):
        """the D Skill card the player took: the first of their later recorded cards that vgsim still has in the deck
        (233502 #123 Meer, 001113 #82 Daicrane). shortcut: read ahead from the recording, the pick itself is no request"""
        for e in self._ahead:
            for c in (lambda q: q["cards"] + q["cards2"])(fr.gv_decode(e["gv"])):
                u = self._uid[i].get(c[2]) if c and c[1] == i else None
                if isinstance(u, int) and u in self.p[i].deck:
                    return u
        return super()._dskill_take(i)            # none named later (232202 T11): any card, the deck top

    def shuffle(self, i):
        self._shuf_player = i
        super().shuffle(i)


_TOKEN_ROWS = None


def token_rows():
    """{nation: [(card id, count), ...]} of the INSTALLED fight_token_card.tbb (I:'s archive, read-only; once per process)"""
    global _TOKEN_ROWS
    if _TOKEN_ROWS is None:
        import struct
        import tempfile
        w = Path(cdb.__file__).resolve().parents[2]
        sys.path[:0] = [str(w / "tools" / "re"), str(w / "tools"), str(w / "tools" / "donor_modtool")]
        import modtool
        import tbb
        modtool.set_home(tempfile.mkdtemp(prefix="vgsim_tok_"), str(cdb.AUTHOR_GAME))
        arc = modtool.Archive(modtool.APP_DIR)
        t = tbb.Tbb(arc.read(arc.by_path("table/fight/fight_token_card.tbb")))
        _TOKEN_ROWS = {}
        for r in t.sections[0].rows:
            r = bytes(r)
            ents = [struct.unpack_from("<4I", r, 4 + 16 * i) for i in range(10)]
            _TOKEN_ROWS[struct.unpack_from("<I", r, 0)[0]] = [(e[0], e[1]) for e in ents if e[0]]
    return _TOKEN_ROWS


def token_pool(nation):
    """the card ids of a Standard deck's token records in record order: fight_token_rows 0x140137900 makes row 0, then the
    deck nation's row (deck +0x150 = flat +0x160), every entry `count` times (2026-12-02: 171055 slot 0 Brandt Gate =
    54 + 56 + 36 records -> 140 = a Regrain token unit, 145 = the row's last token; 172947 slot 1: G deck from 141, its
    Stride record 143 = a G unit)"""
    rows = token_rows()
    return [cid for row in ([0] + ([nation] if nation else [])) for cid, cnt in rows.get(row, []) for _ in range(cnt)]


def build(v, db, moves=None):
    """vgsim decks from the two flat records, in record order; returns (game, rec->uid maps). moves: {old id: id now} (OLD_IDS)"""
    import struct
    decks, recmaps = [], []
    moves = moves or {}
    for k in (0, 1):
        seed, ids, reg, fv = fr.flat_deck(v["flats"][k])
        bare = lambda c: moves.get(c & 0x7FFFFFFF, c & 0x7FFFFFFF)   # noqa: E731  bit 31 = a flag on the id (card_clan_of 0x140276a80: btr 0x1f)
        nz = [bare(c) for c in ids if c]
        fv = bare(fv)
        s_rec = nz.index(fv) if fv in nz else 0
        main = [c for r, c in enumerate(nz) if r != s_rec]
        gdeck = [bare(c) for c in fr.flat_gdeck(v["flats"][k])]
        if reg == 1:                                     # Standard: fighter_zone_setup 0x140136da0 creates the 50 deck records,
            ride = [bare(c) for c in fr.flat_ride(v["flats"][k]) if c]   # then the ride deck (non-zero slots, zone 0x10);
            j = next((x for x, c in enumerate(ride) if c in db["cards"] and db["cards"][c].grade == 0), 0)   # 0x1401387d0:
            decks.append(cdb.Deck(recipe=0, reg=reg, name=f"replay slot {k}", starter=ride[j],   # its grade 0 card -> VC
                                  main=nz + gdeck, ride=[c for x, c in enumerate(ride) if x != j], ai_file=0, problems=[]))
            pool = token_pool(struct.unpack_from("<I", v["flats"][k], 0x10 + 0x150)[0])   # then the token pool, then
            recmaps.append(dict(n=len(nz), ride=len(ride), j=j, ng=len(gdeck), pool=pool))  # the G deck
            continue
        decks.append(cdb.Deck(recipe=0, reg=reg or cdb.VINTAGE, name=f"replay slot {k}", starter=nz[s_rec], main=main + gdeck,
                              ride=[], ai_file=0, problems=[]))
        recmaps.append(dict(s_rec=s_rec, n=len(nz), ng=len(gdeck)))
    return decks, recmaps


def _uid_map(g, recmaps):
    out = []
    for k in (0, 1):
        m = recmaps[k]
        n, ng = m["n"], m["ng"]
        made = g._created[k]                             # starter, (ride deck,) then main in record order (minus the starter),
        if "ride" in m:                                  # then G deck. Standard: records 0..n-1 deck, n.. ride deck in slot
            rr = list(range(n, n + m["ride"]))           # order (the starter = its grade 0, made first), the token pool,
            tb = n + m["ride"]                           # then the G deck
            gb = tb + len(m["pool"])
            recs = [rr[m["j"]]] + [r for x, r in enumerate(rr) if x != m["j"]] + list(range(n)) + list(range(gb, gb + ng))
            mp = dict(zip(recs, made))
            free = {}                                    # pool records vgsim has no card for yet: a token vgsim makes takes
            for x, cid in enumerate(m["pool"]):          # the first free record of its id (energy_charge_make 0x1402fb6e0
                if cid == ENERGY_GENERATOR:              # picks pool cards that way); the Energy Generator (row 0, zone
                    mp[tb + x] = ("EG", k)               # 0x10) is vgsim's crest flag, its ACT = ("crest_draw",)
                elif cid == ENERGY_TOKEN:                # an energy (DZ-BT01/T01) = vgsim's energy counter: an Energy
                    mp[tb + x] = ("EN", k)               # Blast names them (152204 #13: records 54-56 for EB3)
                else:
                    free.setdefault(cid, []).append(tb + x)
            g._pool_free[k] = free
            out.append(mp)
            continue
        s_rec = m["s_rec"]
        gbase = n + 2   # shortcut: two unexplained records after the deck, both sides: 102152 record 61 = index 9 for both
        #                 (Ebraucus strode, .vgx A line 72 = Abd Salam G guard); RE the creation order (fighter +0x460) to settle
        recs = [s_rec] + [r for r in range(n) if r != s_rec] + list(range(gbase, gbase + ng))
        out.append(dict(zip(recs, made)))
    return out


def _state(g):
    pl = g.p
    hand = [len(pl[0].hand), len(pl[1].hand)]
    t = g.trig
    if t is not None and g.pending and g.pending[1] == "trigger" and g.card(t.uid).trigger_kind == cdb.TR_DRAW             and pl[t.player].deck:
        hand[t.player] += 1     # the game draws for a draw trigger BEFORE it asks the power target (request 12: hand +1
        #                         already, .vgx 062504 #19 / 090037 #52; a critical's request 10 shows no change, 102152 #26);
        #                         (an over trigger: vgsim draws first too, engine._trigger_effects)
        #                         vgsim draws after the choice. shortcut: shim in the compare, not in vgsim (same outcome)
    return (g.turn, g.tp, len(pl[0].damage), len(pl[1].damage), hand[0], hand[1])


# Rows the game did NOT have when a recording was made: {install time (recording name prefix): {(card name, ability): why}}.
# vgsim reads I: as installed NOW; for an older recording the oracle declines these AUTOs ("you may") as the old game never
# offered them. Only rows proven empty / dead in the older pack belong here.
OLD_PACK_DEAD = {"20261202-0227": {("Pulsar, Spearhead Unicorn", 1): "1.8.38-T granted AUTO row empty (user bug 4, fixed in 1.8.39-T)"},
                 # 1.8.41-T (installed 2026-12-03 03:19): the AUTO rows our cards gave with action 18 (a CONT grant: never
                 # triggers in game, test_grant_shape_20261202) now go with 88; older recordings: dead (090037 #179)
                 "20261203-0319": {(code, ix): "given with action 18 (dead) until 1.8.41-T" for code, ix in (
                     ("G-BT11/024", 1), ("G-CB03/001", 3), ("G-CB03/S01", 3), ("G-CB05/S44", 3), ("G-CB06/013", 1),
                     ("G-CB06/017", 2), ("G-EB02/058", 2))}}


# Rows an older pack had DIFFERENT (live, other values): {install time: {(card id, ability, step, "conditions" / "effects" / ..,
# entry): {field: the old value}}}, patched into a copy of the pool for recordings made before that install.
OLD_PACK_ROWS = {
    # 1.8.42-T (installed 2026-12-03 15:50-16:27): G-CB06/023 Globuladia #0 "grade 3 or greater vanguard" kept the Super row's
    # zone 0x20001 (low 1 reads no grade: test_grade_low_guard_20261203) until then; the game resolved it under a grade 2
    # vanguard (094710 #36-#39); 1.8.42-T low 9
    "20261203-1550": {(24915, 0, 0, "conditions", 0): {"zone": 0x20001}}}


# Whole add-on rounds: {install time: (the add-on folder before, the one installed then)}. Every card spec "set" value that
# differs is patched back to its old value (the old "set", else the shipped Super row's own value) for older recordings.
# 1.8.46-T (installed 2026-12-06 01:58): 133 GB rows kind 7 -> 1095 + 45 end-of-turn targets (g_grants EOT) + a few selects
OLD_ADDONS = {"20261206-0158": (cdb.WORK / "output" / "addon" / "cab_1_8_45-T", cdb.WORK / "output" / "addon" / "cab_1_8_46-T")}
_ADDON_PATCH = {}


def _addon_patch(db, old, new):
    """{(card id, ability, step, part, entry): {field: old value}}; step -1 / part "trig" = the trigger list"""
    import json
    import re
    key = (str(old), str(new))
    if key in _ADDON_PATCH:
        return _ADDON_PATCH[key]
    sys.path.insert(0, str(cdb.WORK / "tools" / "donor_modtool"))
    import abilities as ab

    def specs(d):
        out = {}
        for p in (d / "data" / "addon" / "cards").glob("*.json"):
            x = json.loads(p.read_text(encoding="utf-8"))
            out[x.get("code")] = x
        return out
    a, b = specs(old), specs(new)
    base = json.loads((old / "data" / "addon" / "super_rows.json").read_text(encoding="utf-8"))
    by_code = {}
    for c in db["cards"].values():
        by_code.setdefault(c.code, c.id)
    patch, skipped = {}, []
    for code, y in b.items():
        x, cid = a.get(code), by_code.get(code)
        if x is None or cid is None:
            continue
        for i, (ax, bx) in enumerate(zip(x.get("abilities") or [], y.get("abilities") or [])):
            if not (isinstance(ax, dict) and isinstance(bx, dict)):
                continue
            sa, sb = ax.get("set") or {}, bx.get("set") or {}
            for k in set(sa) | set(sb):
                if sa.get(k) == sb.get(k):
                    continue
                v = sa.get(k)
                if v is None:
                    src = str(ax.get("from", ""))
                    row = base.get(src[6:]) if src.startswith("super:") else None
                    if row is None:
                        skipped.append(f"{code} #{i} {k}")
                        continue
                    v = ab.get(bytes.fromhex(row), k)
                v = int(v, 0) if isinstance(v, str) else int(v)
                m = re.fullmatch(r"steps\[(\d+)\]\.(\w+)\[(\d+)\]\.(\w+)", k) or re.fullmatch(r"(triggers)\[(\d+)\]\.(\w+)", k)
                if m is None:
                    skipped.append(f"{code} #{i} {k}")
                elif m.lastindex == 4:
                    patch.setdefault((cid, i, int(m[1]), m[2], int(m[3])), {})[m[4]] = v
                else:
                    patch.setdefault((cid, i, -1, "trig", int(m[2])), {})[m[3]] = v
    if skipped:
        print(f"oracle: {len(skipped)} add-on changes not patched back for older recordings: {skipped[:5]}", file=sys.stderr)
    _ADDON_PATCH[key] = patch
    return patch


def _old_rows(db, path):
    import copy
    stem = Path(path).stem[:13]
    patch = {}
    for t, (old, new) in sorted(OLD_ADDONS.items(), reverse=True):   # the oldest round last: its old values win
        if stem < t and old.exists() and new.exists():
            patch.update(_addon_patch(db, old, new))
    patch.update({k: v for t, rows in OLD_PACK_ROWS.items() if stem < t for k, v in rows.items()})
    if not patch:
        return db
    cards = dict(db["cards"])
    for (cid, ix, k, kind, n), fields in patch.items():
        c = cards[cid] = copy.copy(cards[cid])          # copies: the cached pool serves the newer recordings too
        c.abilities = [copy.copy(a) for a in c.abilities]
        a = next((a for a in c.abilities if a.index == ix), None)
        if a is None:
            continue
        if kind == "trig":
            a.trig = [dict(e, **fields) if j == n else e for j, e in enumerate(a.trig)]
            continue
        if k >= len(a.st) or kind not in a.st[k]:
            continue
        a.st = [dict(s) for s in a.st]
        a.st[k][kind] = [dict(e, **fields) if j == n else e for j, e in enumerate(a.st[k][kind])]
    return dict(db, cards=cards)


# Card ids an install moved: {install time: id_map.json (old -> new)}. A recording made before it holds the old ids.
# 1.8.42-T (DZ-BT13.3.1, installed 2026-12-03 15:50-16:27): our Touken Ranbu 28001-28265 -> 29001-29265 (his DZ-SS13 / 14 own 28xxx)
OLD_IDS = {"20261203-1550": cdb.WORK / "output" / "backups" / "renumber_author_1331" / "id_map.json"}


def _old_ids(path):
    """shortcut: an id moved by two installs is not chained; chain them when a 2nd entry moves ids again"""
    import json
    stem = Path(path).stem[:13]
    return {int(a): int(b) for t, f in OLD_IDS.items() if stem < t and f.exists()
            for a, b in json.loads(f.read_text(encoding="utf-8")).items()}


def _old_dead(path):
    stem = Path(path).stem[:13]
    return {k: v for t, rows in OLD_PACK_DEAD.items() if stem < t for k, v in rows.items()}


# The engine that ran an older recording: {install time of the NEXT engine: that older engine's DLL} (engine log of 2026-12-01
# = "v10.6.275+vt99"; 1.8.39-T = vt101 installed 2026-12-02 02:27 and kept vt99 as this backup). Used unless VGSIM_ENGINE_DLL is set.
OLD_ENGINE = {"20261202-0227": cdb.AUTHOR_GAME / "dinput8.vt99_draw_only.bak.dll",
              # 1.8.40-T = vt102 (sha1 C79F92A1..., installed 2026-12-02 14:19) ran until 1.8.41-T (2026-12-03 03:19)
              "20261203-0319": cdb.WORK / "output" / "addon" / "engine_vt102" / "dinput8.dll",
              # v10.6.293+vt107 (engine log of 2026-12-05 11:33) ran until vt109 (v10.6.307, card-fixer's 918 fix) was
              # installed 2026-12-05 15:33; the install kept it as this backup
              "20261205-1533": cdb.AUTHOR_GAME / "dinput8.vt107.bak.dll",
              # vt109/vt110 (sha1 23ee063e, Success read one raise late) ran until 1.8.45-T (vt111, 2026-12-05 22:18,
              # Success fixed); the install kept it as author_state_before_1_8_45_T
              "20261205-2218": cdb.WORK / "output" / "addon" / "author_state_before_1_8_45_T" / "dinput8.dll",
              # vt111 (1.8.45-T) ran until 1.8.46-T (vt113, 2026-12-06 01:58); the install kept it as author_state_before_1_8_46_T
              "20261206-0158": cdb.WORK / "output" / "addon" / "author_state_before_1_8_46_T" / "dinput8.dll"}


def replay(path, db=None, out=sys.stdout, max_log=30, upto=None):
    """upto=N: return the game right before decision N (debugging), else True / False"""
    import os
    old = next((d for t, d in sorted(OLD_ENGINE.items()) if Path(path).stem[:13] < t and d.exists()), None)
    if old is None or os.environ.get("VGSIM_ENGINE_DLL"):
        return _replay(path, db, out, max_log, upto)
    os.environ["VGSIM_ENGINE_DLL"] = str(old)
    try:
        print(f"{Path(path).name}: engine of that day = {old.name}", file=out)
        return _replay(path, db, out, max_log, upto)
    finally:
        del os.environ["VGSIM_ENGINE_DLL"]


def _replay(path, db=None, out=sys.stdout, max_log=30, upto=None):
    db = _old_rows(db or cdb.load_db(), path)
    v = fr.read_vgr(path)
    vgx_d, vgx_a = read_vgx(Path(path).with_suffix(".vgx"))
    if not vgx_d:                                        # 2026-12-05 strict: no game log = nothing to compare, never a pass
        raise RuntimeError("no .vgx decisions (missing or empty game log): cannot compare with the game")
    first = next((d[5] for d in vgx_d if d[2] == 5 and d[3] == 1), 0)   # the turn player of the first ride = who goes first
    decks, recmaps = build(v, db, _old_ids(path))
    for k in (0, 1):                                     # the header's streams after the setup shuffle (proof of the decks)
        rng, _deck = fr.opening(v["flats"][k])
        if rng.words() != v["rng"][k][1:9]:
            print(f"{path}: slot {k} setup shuffle does not give the header's RNG (decks differ)", file=out)
            return False
    g = OracleGame(db, decks[0], decks[1], v["flats"], first)
    dead = _old_dead(path)
    g.gguard_pick = {0} if "_CPU" in Path(path).stem else {0, 1}   # the human fighter(s); the CPU gets the 311 offer
    g.ask_single = True                                  # the game asks a select even with one candidate (102152 #55)
    g.vintage_new = v["vintage_new"]                     # the recording's NEW Vintage rules mark (231205 #21: G2 guard, G1 VC)
    g.dskill = {k: s for k, s in enumerate(v["dskill"]) if s}   # the fighter D Skill in effect per slot (Story)
    uid = _uid_map(g, recmaps)
    g._uid = uid
    flow = next((e for e in v["events"] if e["t"] == 1), None)
    if flow:
        for k in (0, 1):
            g._fr[k] = fr.FightRand(state=flow["rng"][k])
    dec = [e for e in v["events"] if e["t"] == 2]

    def card(c):
        if c is None:
            return None
        _grp, side, rec = c
        if any(rec in rs for rs in g._pool_free[side].values()) and g._pool_open(side, rec):
            return ("POOL", side, rec)                   # a token not made yet: the call / put that answer names makes it
        return uid[side].get(rec, ("?", side, rec))

    def fail(n, why):
        print(f"{Path(path).name}: FIRST DIFFERENCE at decision {n}: {why}", file=out)
        for ln in (g.log_lines or [])[-max_log:]:
            print("   " + ln, file=out)
        for k in (0, 1):
            print(f"   P{k + 1} damage {[(u, g.name(u), g.inst[u].face_down) for u in g.p[k].damage]}", file=out)
        if g.pending:
            print(f"   vgsim waits: player {g.pending[0]} {g.pending[1]} {g.legal_moves()[:10]}", file=out)
        if g.rng.other:
            print(f"   (vgsim drew its own random numbers {len(g.rng.other)} time(s): {sorted(set(g.rng.other))})", file=out)
        return False

    done_ahead = set()                                   # decisions already answered with an earlier one (ride deck cost)
    mull = {}                                            # the two mulligans run at the same time in the game (any order)
    for n, e in enumerate(dec):
        if upto is not None and n >= upto:
            return g
        d = vgx_d[n] if n < len(vgx_d) else None
        req, slot = e["req"], e["slot"]
        gv = fr.gv_decode(e["gv"])
        if req in SKIP_REQ or n in done_ahead:
            continue
        if req == 3:
            mull[slot] = (e, gv)
            while g.pending and g.pending[1] == "mulligan" and g.pending[0] in mull:
                e_, gv_ = mull.pop(g.pending[0])
                g._fr[e_["slot"]] = fr.FightRand(state=e_["rng"])
                g.apply(translate(g, 3, gv_, card)[0])
            continue
        if gv["answer"] == 0x1F and n >= len(dec) - 2:   # leaving the fight (any request: 20261203-080053 #7 = request 0
            print(f"{Path(path).name}: the player left the fight at decision {n} (answer 0x1f, the recording's end): replayed "
                  f"{n} decisions with no difference", file=out)   # during the CPU's turn)
            return True
        g._fr[slot] = fr.FightRand(state=e["rng"])     # the deciding fighter's streams at delivery (as the game's replay)
        g._ahead = dec[n:]                               # (OracleGame._dskill_take reads ahead)
        if req == 9 and gv["answer"] == 0x1E and n and dec[n - 1]["req"] == 9 and dec[n - 1]["slot"] == slot \
                and not g.p[slot].hand and not (g.pending and g.pending[:2] == (slot, "guard")):
            continue                                     # the game asks the guard again with an empty hand; vgsim ended
            #                                              the guard step and checked its drive already (233502 #139)
        if g.over or not g.pending:
            return fail(n, f"the game asks slot {slot} request {req}, vgsim asks nothing (over={g.over})")
        if d is not None and req != 17:                  # (a cost answer: vgsim may have paid a lone-candidate part
            st = _state(g)                               # already, the game asks it; 172947 #21 / 152204 #17)
            want = (d[3], d[5], d[6], d[7], d[8], d[9])
            names = ("turn", "turn player", "damage 0", "damage 1", "hand 0", "hand 1")
            bad = [f"{nm} game {w} vgsim {s}" for nm, w, s in zip(names, want, st) if w != s and not (nm == "turn" and s == 0)]
            if bad:
                return fail(n, "state before the decision differs: " + "; ".join(bad))
        why_a = _began_differs(g, vgx_a, n)              # softness item 7: the abilities that began to resolve so far
        if why_a:
            return fail(n, why_a)
        while dead and g.pending and _dead_prompt(g, dead):
            m_ = _dead_prompt(g, dead)
            g.no_relist = m_[0] == "auto"                # started to be declined: no list pick (engine _do_auto_order)
            try:
                g.apply(m_)
            finally:
                g.no_relist = False                      # the older pack had no such ability (OLD_PACK_DEAD): start it
            #                                              from the waiting list (090037 #112, the lone entry) and decline
        if any(g.rig.values()):                          # a queued request 30 vgsim never used: its check was no trigger
            return fail(n, f"the game's trigger handicap (request 30) swapped a trigger away, vgsim checked no trigger "
                           f"there: {g.rig}")
        k = n + 1                                        # request 30 right after this decision = the EASY deck's trigger
        while k < len(dec) and dec[k]["req"] == 30:      # handicap at the check this decision leads to (142903 #25: the
            c30 = [card(c) for c in fr.gv_decode(dec[k]["gv"])["cards"] if c is not None]   # CPU's damage check)
            g.rig.setdefault(dec[k]["slot"], []).append(c30[0] if c30 else None)
            done_ahead.add(k)
            k += 1
        if req == 5 and gv["answer"] == 0x16 and not [c for c in gv["cards"] if c is not None]:
            continue                                     # answer 0x16, no card: no move, the game asks the ride again
            #                                              (231205 #106 -> #107 rides; 000105 #96 -> #97)
        if req == 5 and not [c for c in gv["cards"] if c is not None] and g.pending[1] != "ride" and g.pending[0] == slot:
            continue                                     # the game asks the ride step even with nothing to ride (the CPU
            #                                              answers it empty, 090037 #81); vgsim skips that step
        if req == 16 and g.pending[0] != slot:
            a = next((x for x in vgx_a if x[0] == n + 1 and x[1] == slot), None)   # the AUTO the game started for it
            if a and a[2] == ENERGY_GENERATOR:
                continue                                 # vgsim charges the Energy Generator without a list entry
            if gv["ints"] == [0] and a and a[2] in g.db and any(f"{g.db[a[2]].name} #{a[3]} (AUTO)" in ln for ln in g.log_lines[-40:]):
                continue                                 # the only waiting AUTO: the game asks, vgsim started it unasked
                #                                          and resolved it already (090037 #166 Stacia #1)
        while g.pending and g.pending[1] == "ab_select" and g.legal_moves() == [("stop",)] and req not in (15, 16, 17):
            g.apply(("stop",))                           # an empty select vgsim asks (ask_single) that the game did not:
            #                                              the game already asks a non-ability request
        if not g.pending:
            return fail(n, f"the game asks slot {slot} request {req}, vgsim asks nothing")
        if req == 15 and not (gv["cards"] or gv["cards2"] or gv["circles"] or gv["ints"]) \
                and not (g.pending[0] == slot and g.pending[1].startswith("ab_")):
            continue                                     # an effect select asked with nothing chosen (the opponent as the
            #                                              chooser of their own drop: SPARKING #1 165019 #43, Hardrod
            #                                              Dracokid #1 170840 #37); vgsim skips a select with no candidate
        if req == 17 and g.pending[0] != slot:          # a cost vgsim already paid with exactly these cards (read ahead
            paid_ = [card(c) for c in gv["cards"] + gv["cards2"] if c is not None]   # from the move before) while the
            if paid_ and all(u in getattr(g, "forced_used", set()) or (isinstance(u, tuple) and u[0] in ("EG", "EN"))
                             for u in paid_):            # game asks it first (165617 #46-#47: Hardrod Dracokid's
                continue                                 # {REST}, then the opponent's choice)
        who, kind = g.pending[0], g.pending[1]
        if who != slot:
            return fail(n, f"the game asks slot {slot} (request {req}), vgsim asks player {who} ({kind})")
        want_kind = REQ_KIND.get(req)
        if want_kind and kind != want_kind:
            return fail(n, f"the game asks request {req} ({fr.REQ.get(req, '?')}), vgsim asks {kind}")
        if req == 7 and gv["answer"] == 0x1F and n >= len(dec) - 2:
            print(f"{Path(path).name}: the player left the fight at decision {n} (answer 0x1f, the recording's end): replayed "
                  f"{n} decisions with no difference", file=out)
            return True
        if req in (15, 16, 17):
            a_ = next((x for x in vgx_a if x[0] == n + 1 and x[1] == slot), None)
            if a_ is None and req == 16 and n + 1 < len(dec) and dec[n + 1]["req"] == 17 and dec[n + 1]["slot"] == slot:
                a_ = next((x for x in vgx_a if x[0] == n + 2 and x[1] == slot), None)   # its cost is asked first: the A
                #                                                  line follows that answer (002627 #43-#45)
            nx_ = dec[n + 1] if n + 1 < len(dec) else None   # the cost answer that follows (request 17): a cost vgsim pays
            ahead = [card(c) for c in (lambda q: q["cards"] + q["cards2"])(fr.gv_decode(nx_["gv"])) if c is not None] \
                if req != 17 and nx_ and nx_["req"] == 17 and nx_["slot"] == slot else None   # by itself takes these cards
            why = respond(g, req, gv, card, slot, started=(a_[2], a_[3]) if a_ else None, ahead=ahead)   # (164137 #8-#9)
            if why:
                return fail(n, why)
            continue
        nxt = dec[n + 1] if n + 1 < len(dec) else None
        if req == 9 and gv["answer"] == 0x1E and nxt and nxt["req"] == 9 and nxt["slot"] == slot and slot in g.gguard_pick:
            continue                                     # "no guard" then the select again = the G zone opened (G key / zone
            #                                              button, DD2_GGUARD_PICK): no game move (102152 #68)
        if req == 5 and nxt and nxt["req"] == 6 and nxt["slot"] == slot:   # request 6 = the ride deck cost (card + int)
            c6 = [c for c in fr.gv_decode(nxt["gv"])["cards"] if c is not None]
            gv = dict(gv, cards=gv["cards"] + c6[:1])
            done_ahead.add(n + 1)
        try:
            moves = translate(g, req, gv, card)
        except KeyError as x:
            return fail(n, f"request {req} answer {gv} names a card vgsim does not have: {x}")
        if moves is None:
            return fail(n, f"no vgsim mapping for request {req} ({fr.REQ.get(req, '?')}) answer {gv} at vgsim prompt {kind}")
        nx = fr.gv_decode(nxt["gv"]) if nxt and nxt["req"] == 17 and nxt["slot"] == slot else None
        g.forced_pay = list(dict.fromkeys(card(c) for c in nx["cards"] + nx["cards2"] if c is not None)) if nx else None
        #   (an ordered list: the answer's order is the order the cards are paid, 163818 #80) the cost of
        g.forced_used = set()                            # this move comes next (090037 #45 ACT -> #46 CB card)
        for m in moves:
            legal = g.legal_moves()
            if m not in legal:
                return fail(n, f"the game's answer {m} (request {req}) is not a legal vgsim move; vgsim offers {legal[:12]}")
            g.apply(m)
    print(f"{Path(path).name}: replayed {len(dec)} decisions to the end with no difference"
          + (f" (vgsim drew its own random numbers {len(g.rng.other)} time(s))" if g.rng.other else ""), file=out)
    return True


def _dead_key(g, holder, cid, index, dead):
    """an OLD_PACK_DEAD row: keyed by the holder's name or by the code of the card the row belongs to (a given row)"""
    return (g.card(holder).name, index) in dead or (cid in g.db and (g.db[cid].code, index) in dead)


def _dead_prompt(g, dead):
    """the move that gets an OLD_PACK_DEAD ability out of the way, or None: "no" at its yes / no, or start it when the
    waiting list holds only dead ones"""
    kind, ctx = g.pending[1], g.pending[2]
    if kind == "ab_use" and isinstance(ctx, dict) and ctx.get("frame") is not None:
        f = ctx["frame"]
        return ("no",) if _dead_key(g, f.holder, f.cid, f.ab.index, dead) else None
    if kind == "auto_order":
        moves = g.legal_moves()
        ok = [_dead_key(g, g.standby[m[1]]["holder"], g.standby[m[1]]["cid"], getattr(g.standby[m[1]]["ab"], "index", None),
                        dead) for m in moves]
        return moves[0] if moves and all(ok) else None
    return None


def _decline_all(g, slot, moves):
    """request 16 answered "none" (0x1e): start each waiting AUTO of that player and take its first decline path (no /
    stop: an optional select, 165530 #12 Hardrod Dracokid's call / decline); None, or the difference"""
    for _k in range(len(moves) + 1):
        if not (g.pending and g.pending[0] == slot and g.pending[1] == "auto_order"):
            return None
        g.apply(g.legal_moves()[0])
        if not (g.pending and g.pending[0] == slot and g.pending[1].startswith("ab_")):
            return f"request 16 answered none (0x1e), vgsim's waiting AUTO asks nothing (mandatory?): it moved on to "                    f"{g.pending[1] if g.pending else None}"
        out = next((m for m in (("no",), ("stop",), ("decline",)) if m in g.legal_moves()), None)
        if out is None:
            return f"request 16 answered none (0x1e), vgsim's waiting AUTO cannot be declined: {g.pending[1]} "                    f"{g.legal_moves()[:8]}"
        g.apply(out)
    return None


def _option_of(g, u, moves):
    """the cost option (cost type 18 entries, entry condition 18 = option) whose candidates hold card u"""
    from . import interp as ip
    f = g.pending[2].get("frame") if isinstance(g.pending[2], dict) else None
    if f is None:
        return None
    saved = f.option
    try:
        for m in moves:
            f.option = m[1]
            for e in f.ab.st[f.k]["costs"]:
                if e.get("cond_kind", 0) & 0xFFFF == 18 and ip.entry_cond_ok(g, f, e) and u in (ip.cost_cands(g, f, e)[0] or ()):
                    return m[1]
    finally:
        f.option = saved
    return None


def _option_energy(g, moves, n):
    """the cost option whose Energy Blast (cost type 36) pays n energy"""
    from . import interp as ip
    f = g.pending[2].get("frame") if isinstance(g.pending[2], dict) else None
    if f is None:
        return None
    saved = f.option
    try:
        for m in moves:
            f.option = m[1]
            for e in f.ab.st[f.k]["costs"]:
                if e.get("cond_kind", 0) & 0xFFFF == 18 and ip.entry_cond_ok(g, f, e) and ip.cost_parts(e)[0] == 36                         and ip.cost_cands(g, f, e)[1] == n:
                    return m[1]
    finally:
        f.option = saved
    return None


def _has(o, u):
    return u == o or (isinstance(o, (tuple, list)) and u in o)


ENERGY_GENERATOR = 511                    # DZ-SD01/005: vgsim charges it without an AUTO in the waiting list (engine ENERGY_*)
ENERGY_TOKEN = 6351                       # DZ-BT01/T01 Energy: token pool row 0 x10 (energy_charge_make 0x1402fb6e0)


def _began_differs(g, vgx_a, n):
    """The .vgx "A" lines up to decision n (an ability step began to resolve, fightlog.c) against vgsim's interp.note_began
    list, as multisets of (owner, card id): the game's ids with bit 31 stripped (the Energy Generator counts as card 511 on
    both sides, interp.note_began)."""
    from collections import Counter
    eg = {511, 13787, 13788, 13789, 13790, 13807, 13890}   # Energy Generator printings (same text). shortcut: the
    #   player's printing (141740: P1 D-PR/1211) is not read from the recording yet; vgsim always uses 511
    key = lambda x: (x[1], 511 if (x[2] & 0x7FFFFFFF) in eg else x[2] & 0x7FFFFFFF)   # noqa: E731
    game = Counter(key(x) for x in vgx_a if x[0] <= n)
    mine = Counter(getattr(g, "began", []))
    # vgsim may be up to two decisions AHEAD: it pays a lone-candidate cost without the request the game asks first
    # (111835 #66-#68: Stationery Hero #2's cost asked at #67, its A line at #68)
    soon = Counter(key(x) for x in vgx_a if n < x[0] <= n + 2)
    if not (game - mine) and not ((mine - game) - soon):
        return None
    name = lambda c: g.db[c].code if c in g.db else str(c)   # noqa: E731
    miss = [f"P{o + 1} {name(c)}" for (o, c), k in (game - mine).items() for _ in range(k)]
    extra = [f"P{o + 1} {name(c)}" for (o, c), k in (mine - game).items() for _ in range(k)]
    return (f"abilities begun so far differ (.vgx A lines): only in the game {miss or '-'}; only in vgsim {extra or '-'}")


def _live_index_move(g, moves, started):
    """fightlog.c writes an A line's index as the position in the holder card's live ability list (card_ability_at): its
    own rows without the kind-0 templates first, then the rows appended as statuses (delayed / given) in the order they
    came. 163818 #212: Ocelot's "#2 / #3 / #4" = Bigbelly's row, then Ocelot's ACT row, then its AUTO row; Balaurl's
    end-of-turn row is its "#2" (own: the Stride row and the ACT). None when the index names nothing in vgsim's list."""
    cid, idx = started
    if cid not in g.db:
        return None
    own = [a for a in g.db[cid].abilities if a.kind != 0]
    if idx < len(own):
        lab = f"{g.db[cid].code}#{own[idx].index}"
        return next((m for m in moves if m[2] == lab and g.standby[m[1]]["cid"] == cid), None)
    held = [m for m in moves if 0 <= m[1] < len(g.standby) and g.standby[m[1]]["holder"] in g.inst
            and g.inst[g.standby[m[1]]["holder"]].cid == cid
            and not (g.standby[m[1]]["cid"] == cid and g.standby[m[1]]["ab"].kind != 0)]
    # rows already resolved stay in the live list (163818 #214: after Bigbelly's row, Ocelot's ACT row is still "#3"):
    # index over every row seen held on that card this turn, in the order first seen
    seen = g.__dict__.setdefault("_held_seen", {})
    key = (cid, g.turn)
    lst = seen.setdefault(key, [])
    for m_ in held:
        s_ = g.standby[m_[1]]
        k_ = (s_["cid"], s_["ab"].index, s_["holder"])
        if k_ not in lst:
            lst.append(k_)
    k = idx - len(own)
    if not 0 <= k < len(lst):
        return None
    want = lst[k]
    return next((m_ for m_ in held if (g.standby[m_[1]]["cid"], g.standby[m_[1]]["ab"].index,
                                         g.standby[m_[1]]["holder"]) == want), None)


def respond(g, req, gv, card, slot, started=None, ahead=None):
    """requests 15 (effect select), 16 (which waiting AUTO), 17 (cost / "you may"): answer vgsim's ability prompts of that player
    from one recorded answer (vgsim splits some of them: yes + cost, select + circle). Returns None, or the difference.
    ahead: the cards of the next recorded answer when it is this player's request 17 (the cost of what this answer starts)."""
    cards = [card(c) for c in gv["cards"] + gv["cards2"] if c is not None]
    n_energy = sum(1 for u in cards if isinstance(u, tuple) and u[0] == "EN")
    pool = [("token", next((c for c, rs in g._pool_free[u[1]].items() if u[2] in rs), None))
            for u in cards if isinstance(u, tuple) and u[0] == "POOL"]   # pool records = vgsim's token picks (a ticket)
    cards = [u for u in cards if not (isinstance(u, tuple) and u[0] in ("EG", "EN", "POOL"))]   # an Energy Blast names the
    ahead = [u for u in ahead or [] if not (isinstance(u, tuple) and u[0] in ("EG", "EN"))]   # energies / the Energy
    #                                                      Generator; vgsim pays energy
    circles = [POS_OF.get(c[1]) for c in gv["circles"]]                     # without a card
    ints = list(gv["ints"])
    decline = gv["answer"] == 0x1E
    consumed = False
    picked_at = None
    used_before = getattr(g, "forced_used", set())       # paid by vgsim during the previous answer (main ACT, read-ahead)
    paid_prev = [u for u in cards if u in used_before]   # ... unless the select can pick it (a CB card turned face up)
    cards = [u for u in cards if u not in used_before]   # (already paid: never a pick of this answer, 160452 #15)
    g.forced_pay = list(dict.fromkeys(cards)) if req == 17 else (list(dict.fromkeys(ahead)) if ahead else None)   # costs
    #                                                      vgsim pays without a prompt, in the answer's order
    #                                                      take the recorded cards (this answer's, or the next cost's)
    g.forced_used = set()
    for _ in range(12):
        if g.over or not g.pending or g.pending[0] != slot:
            return None
        cards = [u for u in cards if u not in g.forced_used]   # paid by vgsim itself during this answer (a lone cost
        #                                                      candidate after the yes, 160452 #15): no pick of it
        kind, moves = g.pending[1], g.legal_moves()
        if kind == "auto_order" and req == 16:
            if decline:                                  # "none" (0x1e): the player uses none of the waiting AUTOs (the
                g.no_relist = True                       # CPU, 142441 #18 Dragon Monk, Gojo's "you may" retire): each is
                try:                                     # started and declined, and NOT listed again
                    return _decline_all(g, slot, moves)
                finally:
                    g.no_relist = False
            if started and not decline:                  # the ability the game started next (.vgx A line): the game's list
                m = _live_index_move(g, moves, started)  # the A index is the LIVE-list index of the holder card
                lab = f"{g.db[started[0]].code}#{started[1]}" if started[0] in g.db else None   # holds more entries (the
                if m is None:                            # Energy Generator), so its index is not vgsim's
                    m = next((m for m in moves if m[2] == lab), None)
                if m is None:                            # the A line names the HOLDER card (and its live-list index): a
                    hold = [m_ for m_ in moves if 0 <= m_[1] < len(g.standby)   # delayed / given row is labelled by
                            and g.standby[m_[1]]["holder"] in g.inst            # its giver in vgsim (163818 #212:
                            and g.inst[g.standby[m_[1]]["holder"]].cid == started[0]]   # rows held on Artistic Ocelot)
                    m = hold[0] if len(hold) == 1 or (hold and ints and moves[min(ints[0], len(moves) - 1)] not in hold) \
                        else (moves[ints[0]] if hold and ints and ints[0] < len(moves) and moves[ints[0]] in hold else
                              (hold[0] if hold else None))
                if m is not None:
                    g.apply(m)
                    return None
                if started[0] == ENERGY_GENERATOR:
                    return None                          # vgsim did that charge by itself
            if not ints or ints[0] >= len(moves):
                return f"request 16 answer {gv}: vgsim offers {moves}"
            g.apply(moves[ints.pop(0)])
            return None
        if not kind.startswith("ab_"):
            cards = [u for u in cards if u not in g.forced_used | used_before]   # paid by vgsim without a prompt
            return None if (req == 16 or not (cards or circles or ints)) else                 f"request {req} answer {gv} left unused: vgsim moved on to {kind}"
        if kind == "ab_use":
            if req == 15 and ints and g.pending[2].get("why") == "may":   # a select of mode 0x20 ("you may", no labels):
                holder = g.pending[2]["frame"].holder                    # the game answers it in this request, option 0
                if holder in cards:                                       # = yes, with the source card once (164137 #56:
                    cards.remove(holder)                                  # a 2nd copy = the next select's pick, 171055 #76)
                g.apply(("yes",) if ints.pop(0) == 0 else ("no",))       # Distorted Bane's SC 1)
                consumed = True
                continue
            if req == 15:
                return None                              # a yes / no (cost, "you may") is the next answer's (request 17)
            if req == 16 and not decline:
                return None                              # the exe asked which AUTO; vgsim started the only one by itself
            g.apply(("no",) if decline else ("yes",))
            if decline:
                return None
            continue
        if req == 16:
            return None
        if kind == "ab_cost":                            # one recorded answer holds every part's cards (group per part);
            if decline and ("no",) in moves:             # cancelled at the cost request (085259 #115)
                g.apply(("no",))
                return None
            if not cards and consumed:                   # vgsim asks part by part: take the option made of recorded cards
                return None
            moves = [m for m in moves if m[0] == "cost"]
            opt = lambda m: list(m[1]) if isinstance(m[1], (tuple, list)) else [m[1]]   # noqa: E731
            fit = [m for m in moves if opt(m) and all(u in cards for u in opt(m))]   # the biggest option made of
            m = max(fit, key=lambda m: len(opt(m))) if fit else None                 # recorded cards (165019 #56)
            if m is None:
                return f"request {req} cost cards {cards}: vgsim offers {moves[:12]}"
            g.apply(m)
            cards = [u for u in cards if u not in opt(m)]
            consumed = True
            continue
        if req == 17:                                   # what is left of a cost answer: parts vgsim paid by itself (one
            fr_ = g.pending[2].get("frame") if isinstance(g.pending[2], dict) else None   # candidate) -> not asked again
            cards = [u for u in cards if u not in (getattr(fr_, "paid", None) or [])]
            if not cards and not (n_energy and kind == "ab_option"):   # (energies answer the cost option: 161532 #24)
                return None
        if kind == "ab_select":
            f_ = g.pending[2].get("frame") if isinstance(g.pending[2], dict) else None
            here = (id(f_), getattr(f_, "k", None))      # one request = one player's selects of one step (165617 #89:
            #                                              the opponent's rear-guard + their empty drop in one answer)
            if pool and ("pick", pool[0]) in moves:    # a token picked from the pool, no circle (164137 #53: Persona
                m = ("pick", pool.pop(0))               # Shield ticket into the hand)
                picked_at = here
            elif cards:
                m = ("pick", cards.pop(0))
                picked_at = here
            elif paid_prev and ("pick", paid_prev[0]) in moves:   # paid, then picked by the same ability (Peace: CB 1,
                m = ("pick", paid_prev.pop(0))                   # then that damage card face up, 225644 #178-#179)
                picked_at = here
            elif picked_at is not None and here != picked_at:
                return None                              # a later step's select: the next recorded answer (090037 #63/#64)
            elif ("stop",) in moves:
                m = ("stop",)                            # (an empty answer ends ONE select: the next one is the next
                picked_at = here                         # recorded answer's, 170840 #38 -> #39)
            else:
                return None                              # the next recorded answer holds this pick
            if m not in moves:
                return (f"request {req}: the game picked {m[1]} ({g.name(m[1]) if m[1] in g.inst else '?'} in vgsim's "
                        f"{g.zone_of(m[1]) if m[1] in g.inst else '?'}), vgsim offers {moves[:12]}")
            g.apply(m)
            continue
        if kind == "ab_circle":
            if not circles:
                return None
            m = ("circle", circles.pop(0))
            if m not in moves:
                return f"request {req}: the game chose circle {m[1]}, vgsim offers {moves}"
            g.apply(m)
            continue
        if kind == "ab_option":
            if not ints and cards:                       # a cost option answered with the cost's cards (090037 #137: the
                k = _option_of(g, cards[0], moves)       # discard's hand card, no option prompt of its own)
                if k is not None:
                    ints = [k]
            if not ints and n_energy:                    # answered with energies: the option that Energy Blasts that many
                k = _option_energy(g, moves, n_energy)   # (161532 #24: EB3)
                if k is not None:
                    ints = [k]
            if not ints:
                if not cards and picked_at is not None:  # this answer was the pick before it: the game asks the option
                    return None                          # as its own request after the reveal (171055 #47 -> #50)
                return f"request {req}: vgsim asks an option {moves}, the game answered {gv}"
            m = ("option", ints.pop(0))
            if m not in moves:
                return f"request {req}: the game chose {m}, vgsim offers {moves}"
            g.apply(m)
            continue
        return f"request {req}: no mapping for vgsim prompt {kind}"
    return f"request {req}: still answering after 12 prompts"


def translate(g, req, gv, card):
    """the recorded answer as vgsim moves, or None (no mapping yet)"""
    kind = g.pending[1]
    cards = [card(c) for c in gv["cards"]]
    pass_ = gv["answer"] == 0x1E
    if req == 3:
        return [("mulligan", tuple(c for c in cards if c is not None))]
    if req == 5:
        if pass_ or not cards or cards[0] is None:
            return [("pass",)]
        u = cards[0]
        if g.zone_of(u) == "ride_deck":                  # Standard: the ride deck card; its cost (the hand card) is the next
            if len(cards) > 1 and isinstance(cards[1], tuple) and cards[1][0] == "EN":   # answer, request 6 (merged by
                alt = [m for m in g.legal_moves() if m[:3] == ("ride_alt", u, "EB")]     # the caller); paid with
                return alt[:1] or None                   # energies = statuses 74 / 184's EB N instead of the discard
            if len(cards) > 1 and cards[1] in g.inst and g.zone_of(cards[1]) == "soul":   # a soul card = SB N instead
                alt = [m for m in g.legal_moves() if m[:3] == ("ride_alt", u, "SB")]      # (142441 #22-#23: Vyrgilla
                return alt[:1] or None                   # in the soul paid it)
            return [("ride_deck", u, cards[1])] if len(cards) > 1 else None
        return [("ride", u)]
    if req == 7:
        if pass_:
            return [("end",)]
        if gv["answer"] == 7 and cards and gv["circles"]:
            return [("call", cards[0], POS_OF.get(gv["circles"][0][1]))]
        if gv["answer"] == 8 and cards:                  # move a rear-guard in its column (circle (side, 0) = the other circle
            pos = g.pos_of(cards[0])                     # of the column; INFERRED from 102152 #63 / 093458 #37)
            side = next((k for k, (a, b) in COLUMNS.items() if pos in (a, b)), None)
            return [("swap", side)] if side else None
        if gv["answer"] == 0x14 and cards and ("order", cards[0]) in g.legal_moves():
            return [("order", cards[0])]                 # play an order from hand (INFERRED: 171055 #45 names an order card)
        if gv["answer"] == 0x10 and cards and gv["ints"]:
            u = cards[0]
            if isinstance(u, tuple) and u[0] == "EG":    # the Energy Generator's ACT ([EB7] draw: vgsim's crest move)
                return [("crest_draw",)]
            m = ("act", u, g.inst[u].cid, gv["ints"][0])
            legal = g.legal_moves()
            if m not in legal:                           # the int = the card's ability OBJECT number: a blank kind-0 row
                made = [a.index for a in g.card(u).abilities if a.kind != 0]   # makes none (171055 #18: token DZ-BT13/T03
                k = gv["ints"][0]                        # row 0 blank, its ACT row 2 = object 1); else its only ACT
                alt = [("act", u, g.inst[u].cid, made[k])] if k < len(made) else []
                alt = [x for x in alt if x in legal] or [x for x in legal if x[:2] == ("act", u)]
                if len(alt) == 1:
                    return alt
            return [m]
        return None
    if req == 8:
        if pass_:
            return [("end",)] if ("end",) in g.legal_moves() else [("pass",)]
        grp0 = [card(c) for c in gv["cards"] if c is None or c[0] == 0]
        grp1 = [card(c) for c in gv["cards"] if c is not None and c[0] == 1]
        atk, bst = (grp0 + [None, None])[:2]
        if atk is None or not grp1:
            return None
        poss = [g.pos_of(u) for u in grp1 if u in g.inst]
        if len(poss) > 1 and "VC" in poss:               # status 128 (action 254): VC + the RCs the attacker chose
            rcs = tuple(c for c in ENGINE_RCS if c in poss)   # (163818 #133: BL + VC; the engine's RCS order)
            return [("attack", g.pos_of(atk), "VC", bst is not None, rcs)]
        return [("attack", g.pos_of(atk), g.pos_of(grp1[0]), bst is not None)]
    if req == 9:
        if pass_:
            return [("done",)]
        guards = [card(c) for c in gv["cards"] if c is not None and c[0] == 1]
        out = []
        for u in guards:
            z = g.zone_of(u)
            if z == "gzone":                             # G guard pick (102152 #69): no guard now, its row next
                return [("gguard", u)]
            out.append(("intercept", g.pos_of(u)) if z == "circle" else ("guard", u))
        return out                                       # the game asks again until "no guard" (0x1e), as vgsim
    if req in (22, 41) and kind == "stride":            # the G unit to Stride (its cost comes as request 17)
        if pass_ or not cards or cards[0] is None:
            return [("pass",)]
        if ("stride", cards[0]) not in g.legal_moves() and ("stride", cards[0], 1) in g.legal_moves():
            return [("stride", cards[0], 1)]             # E22 Sebreeze board: the card's 2nd kind-8 row (the answer names
        return [("stride", cards[0])]                    # only the card; 165019 #39)
    if req == 27 and kind == "g_assist":                # G assist step: "use G assist?" = numbered choice; 0 = yes (INFERRED:
        return [] if gv["ints"][:1] == [0] else [("pass",)]   # every 0 is followed by request 28, 104543 #31 / 165019 #27 /
        #                                                   170840 #29); the card comes with request 28
    if req == 28 and kind == "g_assist":                # the unit taken from the top 5; answer 0 without a card = none
        return [("g_assist", next((c for c in cards if c is not None), None))]   # (165019 #29); vgsim shuffles after it
    if req == 29 and kind == "g_remove":                # the 2 hand cards removed from the game (104543 #36)
        return [("remove",) + tuple(sorted(c for c in cards if c is not None))]
    if req in (10, 12, 13, 14):
        a = cards[0] if cards else None
        b = cards[1] if len(cards) > 1 else (cards[0] if req == 12 else None)
        return [("trigger", None, a)] if req == 12 else [("trigger", a, b)]
    return None


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vgsim.oracle_replay")
    ap.add_argument("vgr", nargs="*")
    ap.add_argument("--all", help="every .vgr in this folder recorded on or after --since")
    ap.add_argument("--since", default="20261201")
    a = ap.parse_args(argv)
    __import__("os").environ.setdefault("VGSIM_STRICT", "1")   # compare with the game = fail where the game fails
    paths = [Path(p) for p in a.vgr]
    if a.all:
        paths += sorted(p for p in Path(a.all).glob("*.vgr") if p.name[:8] >= a.since)
    db = cdb.load_db()
    ok = 0
    for p in paths:
        try:
            ok += bool(replay(p, db))
        except Exception as x:                           # one broken recording must not hide the others
            print(f"{p.name}: CRASH {type(x).__name__}: {x}")
    print(f"{ok} of {len(paths)} replayed to the end")


if __name__ == "__main__":
    main()
