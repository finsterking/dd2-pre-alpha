"""AI training measurements (M3 step 3): many fights between two players in parallel, a decision recorder for both
sides, and the coach that scores the game CPU AI's moves with the look-ahead player.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim train --pairs mirror --decks cpu --p1 lua --p2 look -n 40 --coach 10 --out runs/train/x
    python -E -X utf8 -m vgsim train --pairs cross --decks cpu --vs mine --p1 lua --p2 look -n 2

Players: greedy, random, look, look:W/R (width / rollouts) or look:w=6,r=3,h=1,<weight>=x, lua (the deck recipe's
own AI), lua:NNNN, lua@name (the AI with ai_patches/name.lua run after its files: a proposed change); lua+old (Super
pool decks: the grade-only table values instead of card_tags.py's), lua+mix=g3call,ride (those old values with only
the named parts from card_tags.py: super_decks.MIX).
Decks: a vintage recipe id, s<id> (a standard recipe), `cpu` (every vintage recipe with a CPU AI file, 691 left out =
291), `cpu-std` (every standard one), `mine` (the vintage decks of the DD2 deck library, read only), or a
`mine_<library id>` prefix.

Each fight's record (fights.jsonl): winner, turns, damage, and per player the recorder's counters (rec.Recorder), the
look-ahead's search counters, the Lua AI's hook errors, and the coach's findings (a CPU move that scored at least
--gap below the look-ahead's best on the same deals). `summarize` turns a run folder into tables (report.md).
"""
from __future__ import annotations

import collections
import json
import random
import time
import traceback
from pathlib import Path

from . import carddb as cdb
from .engine import BACK, BEHIND, FRONT, MAIN_ACTION_CAP, RCS
from .lookahead import LookaheadPlayer
from .players import PLAYERS

OUT = cdb.RUNS / "train"
PATCHES = cdb.HERE / "ai_patches"          # proposed CPU AI changes as Lua source: --p1 lua@name[+name2]
_DB = None
_DECKS = {}


def db():
    global _DB
    if _DB is None:
        _DB = cdb.load_db()
    return _DB


def cpu_recipes(reg=cdb.VINTAGE):
    """Recipes of a regulation that have a CPU AI file (vintage 691 is the same deck and header as 291); standard
    ones are named s<id>."""
    d = db()
    out = []
    for rid in sorted(d["recipes"][reg]):
        dk = cdb.load_deck(rid, reg, d)
        if dk.ai_file and rid != 691 and not dk.problems:
            out.append(str(rid) if reg == cdb.VINTAGE else f"s{rid}")
    return out


def mine_ids():
    from . import decklists
    return [did for did, dk in decklists.library_decks(db()) if not dk.problems]


def deck(spec):
    if spec not in _DECKS:
        if spec.startswith("sd:"):                       # a Super mod deck list (super_decks.py pool)
            from . import super_decks
            _DECKS[spec] = super_decks.deck(spec)
        elif spec.startswith("file:"):                   # a deck list file (decklists.load format), e.g. vintage NPC decks
            from . import decklists
            _DECKS[spec] = decklists.load(Path(spec[5:]), db())
        elif spec.startswith("mine"):
            from . import decklists
            hits = [dk for did, dk in decklists.library_decks(db()) if did == spec or did.startswith(spec + "_")]
            if not hits:
                raise SystemExit(f"no library deck {spec}")
            _DECKS[spec] = hits[0]
        elif spec.startswith("s"):
            _DECKS[spec] = cdb.load_deck(int(spec[1:]), cdb.STANDARD, db())
        else:
            _DECKS[spec] = cdb.load_deck(int(spec), cdb.VINTAGE, db())
    return _DECKS[spec]


def make_player(spec, seed, dk):
    if spec in ("lua", "lua+old", "lua+super", "lua+superall", "lua+srows") or spec.startswith(
            ("lua:", "lua@", "lua+old@", "lua+mix=", "lua+super@", "lua+super~", "lua+superall", "lua+srows@")):
        from .lua_ai import LuaAIPlayer
        base, _, patches = spec.partition("@")
        base, *sw_off = base.split("~")                  # lua+superall~atk~plan: those Super switches off (AG_Sw.x = 0)
        sup = "+superall" if "+superall" in base else "+super" if "+super" in base else None   # + the Super mod's AI
        base = base.replace(sup or "+super", "")         # chunk (super_ai.py); +superall = its gate open (AiFixGate=0)
        old = base.endswith("+old")                      # Super pool decks: grade-only table values (deck_fix)
        base = base.removesuffix("+old")
        if base.endswith("+srows"):                      # ... with the Super DLL's own row numbers (super_ai.table_rows)
            old, base = "srows", base.removesuffix("+srows")
        if "+mix=" in base:                              # ... with only these parts from card_tags (super_decks.MIX)
            base, _, old = base.partition("+mix=")
        ai = int(base[4:]) if base.startswith("lua:") else dk.ai_file
        if not ai:
            raise SystemExit(f"{dk.name} has no CPU AI: use lua:NNNN")
        patch = "\n".join((PATCHES / f"{name}.lua").read_text(encoding="utf-8") for name in patches.split("+")
                          if name) or None
        if dk.name.startswith("sd:") and not sup:        # a Super pool deck: rows for the cards the AI does not know
            # (with the Super chunk its own AF_DeckFix writes them, as in the Super mod)
            from . import super_decks
            patch = super_decks.deck_fix(dk, old) + ("\n" + patch if patch else "")
        if sup:
            from . import super_ai
            own = patch
            gate = sup == "+super"
            off = "".join(f"\nAG_Sw.{k} = 0" for k in sw_off)
            patch = lambda me: (own + "\n" if own else "") + super_ai.deck_chunk(dk, me, ai, gate) + off  # noqa: E731
        return LuaAIPlayer(ai, seed, patch=patch)
    if spec == "look" or spec.startswith("look:"):
        return LookaheadPlayer(seed=seed, **look_options(spec))
    return PLAYERS[spec](seed)


def look_options(spec):
    """look / look:W/R / look:w=6,r=3,h=1,m=0.15,<weight>=x (h = extra turns for every decision kind; the
    default plays main / ride decisions one turn further)."""
    from .lookahead import SEARCHED, Weights
    if ":" not in spec:
        return {}
    arg = spec.split(":", 1)[1]
    if "=" not in arg:
        w, r = arg.split("/")
        return {"width": int(w), "rollouts": int(r)}
    kw, weights = {}, {}
    for part in arg.split(","):
        k, v = part.split("=")
        if k == "w":
            kw["width"] = int(v)
        elif k == "r":
            kw["rollouts"] = int(v)
        elif k == "h":
            kw["horizon"] = {kind: int(v) for kind in SEARCHED}
        elif k == "m":
            kw["margin"] = float(v)
        else:
            weights[k] = float(v)
    if weights:
        kw["weights"] = Weights(**weights)
    return kw


# ------------------------------------------------------------------ describing moves
def nm(g, u):
    return g.name(u) if isinstance(u, int) and not isinstance(u, bool) and u in g.inst else str(u)


def ability_key(g, ctx):
    f = ctx.get("frame") if isinstance(ctx, dict) else None
    if f is None or f.cid not in g.db:
        return None
    return f"{g.db[f.cid].code} #{f.ab.index} {g.db[f.cid].name}"


def act_key(g, m):
    return f"{g.db[m[2]].code} #{m[3]} {g.db[m[2]].name}" if m[0] == "act" else None


def describe(g, m):
    i = g.pending[0]
    k = m[0]
    if k == "call":
        return f"call {nm(g, m[1])} to {m[2]}"
    if k == "attack":
        u = g.p[i].circles.get(m[1])
        return f"attack {m[2]} with {m[1]} {nm(g, u)}" + (" boosted" if m[3] else "")
    if k == "guard":
        return f"guard with {nm(g, m[1])} ({g.shield(m[1])})" + (f" for {m[2]}" if len(m) > 2 else "")
    if k == "intercept":
        return f"intercept with {m[1]} {nm(g, g.p[i].circles.get(m[1]))}"
    if k == "trigger":
        return f"trigger effect to {g.pos_of(m[1]) or nm(g, m[1])}, power to {g.pos_of(m[2]) or nm(g, m[2])}"
    if k == "act":
        return f"ACT {g.db[m[2]].name} #{m[3]}"
    if k in ("order", "ride", "pick", "g_assist"):
        where = g.pos_of(m[1]) or g.zone_of(m[1]) if len(m) > 1 and isinstance(m[1], int) else ""
        return f"{k} {nm(g, m[1])}" + (f" ({where})" if k == "pick" and where else "")
    if k == "ride_deck":
        return f"ride {nm(g, m[1])} from the ride deck, " + (f"discard {nm(g, m[2])}" if m[2] is not None else "no cost")
    if k == "cost":
        return "pay " + (", ".join(nm(g, u) for u in m[1]) or "nothing")
    if k == "mulligan":
        return f"mulligan {len(m[1])}"
    return " ".join(str(x) for x in m)


def pattern(g, kind, m):
    """The shape of a move without the card (for counting coach findings)."""
    k = m[0]
    if kind == "attack":
        if k == "end":
            return "end battle"
        who = "VG" if m[1] == "VC" else "RG"
        return f"{who} attacks {'VG' if m[2] in ('VC', 'ALL') else 'RG'}" + (" boosted" if m[3] else " unboosted")
    if kind == "guard":
        return {"guard": "guard", "intercept": "intercept", "done": "no (more) guard"}.get(k, k)
    if kind == "main":
        if k == "call":
            return "call to " + ("front" if m[2] in FRONT else "back")
        return {"end": "end main phase"}.get(k, k)
    if kind == "trigger":
        b = g.battle
        p = m[2]
        if b is not None and p == b.attacker:
            return "power to the attacker"
        if p in g.inst and g.inst[p].rested:
            return "power to a rested unit"
        return "power to a standing unit"
    if kind == "ride":
        return "no ride" if k == "pass" else "ride"
    if kind == "ab_use":
        return k
    return k


# ------------------------------------------------------------------ the recorder
class Recorder:
    """Counts what a player did at the decisions that show misplays (rule-of-thumb checks, no search)."""

    def __init__(self):
        self.c = collections.Counter()
        self.acts_offered = collections.Counter()      # ACT key -> main phases it could be played in
        self.acts_used = collections.Counter()
        self.ab_use = collections.defaultdict(lambda: [0, 0])   # ability key -> [yes, no]
        self.empty_picks = collections.Counter()       # ability key -> "up to N" picks that stopped with nothing taken
        self.samples = collections.defaultdict(list)
        self._turn_offered = (None, set())
        self.other = None                              # the opponent's Recorder (play_one): the guard step reports attacks
        self._battle = None                            # the battle of the last guard decision
        self._rerode = None                            # turn of the last G3 re-ride (Break Ride)

    def sample(self, what, g, text):
        s = self.samples[what]
        if len(s) < 6:
            s.append(f"T{g.turn} {text}")

    def see(self, g, moves, m):
        i, kind, ctx = g.pending
        pl = g.p[i]
        self.c[f"decisions {kind}"] += 1
        if kind == "mulligan":
            self.c["mulligan cards"] += len(m[1])
            self.c["mulligans"] += 1
        elif kind == "ride":
            up = [x for x in moves if x[0] == "ride" and g.card(x[1]).grade == g.vg_grade(i) + 1]
            if m[0] == "pass" and up and g.vg_grade(i) < 3:
                self.c["ride up skipped"] += 1
                self.sample("ride up skipped", g, f"kept {nm(g, up[0][1])} in hand at grade {g.vg_grade(i)}")
            elif m[0] == "ride" and g.vg_grade(i) == 3:   # Break Ride decks (vintage NPC 2026-12-13): wanted at damage 4+
                self.c["G3 re-ride at damage 4+" if len(pl.damage) >= 4 else "G3 re-ride at damage 0-3"] += 1
                self._rerode = g.turn
            elif m[0] == "ride" and g.vg_grade(i) == 2 and g.card(m[1]).grade == 3:
                self.c[f"first G3 ride: {g.card(m[1]).name}"] += 1
            elif m[0] == "ride" and g.vg_grade(i) == 1 and g.card(m[1]).grade == 2:
                other = any(u != m[1] and g.card(u).grade == 2 and g.card(u).name != g.card(m[1]).name for u in pl.hand)
                self.c[f"G2 ride: {g.card(m[1]).name}" + (" (another G2 in hand)" if other else "")] += 1
        elif kind == "main":
            key = (g.turn,)
            if self._turn_offered[0] != key:
                self._turn_offered = (key, set())
            for x in moves:
                if x[0] == "act":
                    ak = f"{g.db[x[2]].code} #{x[3]} {g.db[x[2]].name}"
                    if ak not in self._turn_offered[1]:
                        self._turn_offered[1].add(ak)
                        self.acts_offered[ak] += 1
            if m[0] == "act":
                self.acts_used[f"{g.db[m[2]].code} #{m[3]} {g.db[m[2]].name}"] += 1
            elif m[0] == "call":
                self.c["calls"] += 1
                if pl.circles[m[2]] is not None:
                    self.c["calls over a unit"] += 1
                if m[2] in BACK and g.card(m[1]).skill != cdb.SK_BOOST:
                    self.c["non-booster called behind"] += 1
                    self.sample("non-booster called behind", g, f"{nm(g, m[1])} to {m[2]}")
                if m[2] in FRONT and g.card(m[1]).skill == cdb.SK_BOOST and g.card(m[1]).grade <= 1:
                    self.c["booster called to the front"] += 1
                # blunder_board: the same two, only when the right kind of card was callable to that circle instead
                calls = [x[1] for x in moves if x[0] == "call" and x[2] == m[2] and x[1] != m[1]]
                if m[2] in BACK and g.card(m[1]).skill != cdb.SK_BOOST and \
                        any(g.card(u).skill == cdb.SK_BOOST for u in calls):
                    self.c["non-booster behind, booster in hand"] += 1
                    self.sample("non-booster behind, booster in hand", g, f"{nm(g, m[1])} to {m[2]}")
                if m[2] in FRONT and m[2] != "VC" and g.card(m[1]).skill == cdb.SK_BOOST and g.card(m[1]).grade <= 1 \
                        and any(g.card(u).skill != cdb.SK_BOOST and g.card(u).grade >= 2 for u in calls):
                    self.c["booster to the front, attacker in hand"] += 1
                    self.sample("booster to the front, attacker in hand", g, f"{nm(g, m[1])} to {m[2]}")
            elif m[0] == "order":
                self.c["orders"] += 1
            elif m[0] == "swap":
                self.c["swaps"] += 1
            if moves == [("end",)] and g.main_actions >= MAIN_ACTION_CAP:
                self.c["main phase cut at the action cap (a loop)"] += 1
                self.sample("main phase cut at the action cap (a loop)", g, "60 main-phase actions")
            elif m[0] == "end":
                empty = [p for p in RCS if pl.circles[p] is None]
                callable_ = [u for u in pl.hand if g.card(u).is_unit and g.card(u).grade <= g.vg_grade(i)
                             and not g.card(u).sentinel and not g.card(u).is_trigger]
                if empty and callable_ and g.vg_grade(i) >= 2:
                    self.c["main ended with empty circles + callable units"] += 1
                if any(x[0] == "order" for x in moves):
                    self.c["order not played"] += 1
        elif kind == "attack":
            if m[0] == "end":
                left = [x for x in moves if x[0] == "attack"]
                if left:
                    self.c["battle ended with attackers left"] += 1
                    self.sample("battle ended with attackers left", g, ", ".join(sorted({x[1] for x in left})))
                    # the costly kind: an attacker left that would hit the vanguard on its own power (+ its boost)
                    ovg = g.p[1 - i].circles["VC"]
                    vp = g.power(ovg, battle_bonus=False) if ovg is not None else 0
                    hit = [x for x in left if x[2] in ("VC", "ALL") and g.power(pl.circles[x[1]], battle_bonus=False) + (
                        g.power(pl.circles[BEHIND[x[1]]], battle_bonus=False) if x[3] else 0) >= vp]
                    if ovg is not None and hit:
                        self.c["battle ended with a hitting attacker left"] += 1
                        self.sample("battle ended with a hitting attacker left", g,
                                    ", ".join(sorted({f"{x[1]} {nm(g, pl.circles[x[1]])}" for x in hit})) + f" vs {vp}")
                return
            self.c["attacks"] += 1
            _, a, t, boost = m[:4]   # action 254 (status 128) attacks carry the chosen RCs as a 5th field (hunt crash 2026-12-07)
            if not boost and any(x[:3] == m[:3] and x[3] for x in moves):
                self.c["attack not boosted (boost possible)"] += 1
                self.sample("attack not boosted (boost possible)", g, describe(g, m))
            u = pl.circles[a]
            power = g.power(u, battle_bonus=False) + (g.power(pl.circles[BEHIND[a]], battle_bonus=False)
                                                      if boost and a in BEHIND else 0)
            op = g.p[1 - i]
            tu = op.circles.get(t) if t != "ALL" else op.circles["VC"]
            if tu is not None and power < g.power(tu, battle_bonus=False):
                self.c["attack below the target's power"] += 1
                self.sample("attack below the target's power", g, f"{describe(g, m)}: {power} vs {g.power(tu, False)}")
            self.c["attacks on VG" if t in ("VC", "ALL") else "attacks on RG"] += 1
            if a == "VC" and all(pl.circles[p] is not None for p in RCS):   # Alfred Exiv's +1 crit with 5 rear-guards
                self.c["VC attack with 5 rear-guards"] += 1
            if a == "VC":                                  # Negrobolt / Drion +3000 with a unit in the back centre
                self.c["VC attack, back centre " + ("filled" if pl.circles["BC"] is not None else "empty")] += 1
            if a == "VC" and power >= 30000:            # vintage NPC 2026-12-13: Legion 30k lock (Sin Buster / Drion)
                self.c["VC attack at 30000+"] += 1
        elif kind == "guard":
            b = g.battle
            vg = g.vg(i)
            first = self._battle is not b                  # (guard_started is already set when the game asks)
            self._battle = b
            if first:
                self.c["guard decisions (battles)"] += 1
                if self.other is not None and b.attacker in g.inst:
                    # power after the boost and the "when this unit attacks" effects, before any guardian: a vanguard
                    # below its target still drive-checks (normal play); a rear-guard below it only hits with triggers
                    tgt = [u for u in b.target_uids() if u in g.inst]
                    if tgt and g.power(b.attacker) < min(g.power(u) for u in tgt):
                        row = "VC" if g.pos_of(b.attacker) == "VC" else "RG"
                        self.other.c[f"{row} attack below the target's power (after attack effects)"] += 1
                        if row == "RG":
                            self.other.sample("RG attack below the target's power (after attack effects)", g,
                                              f"{g.name(b.attacker)} {g.power(b.attacker)} vs "
                                              f"{', '.join(g.name(u) for u in tgt)} {min(g.power(u) for u in tgt)}")
            on_vg = vg in b.target_uids()
            if m[0] in ("guard", "intercept"):
                self.c["guardians placed"] += 1
                if not on_vg:
                    self.c["guardians on a rear-guard"] += 1
                # user 2026-12-03 "grade 3 to GC": a guardian that adds no shield and has no guard skill
                if m[0] == "guard" and g.card(m[1]).is_unit and g.card(m[1]).shield == 0 and not g.card(m[1]).sentinel:
                    self.c["guardian with 0 shield"] += 1
                    self.sample("guardian with 0 shield", g, describe(g, m))
                if g.card(m[1]).sentinel if m[0] == "guard" else False:
                    self.c["sentinels"] += 1
                    if len(pl.damage) <= 2:
                        self.c["sentinel at 0-2 damage"] += 1
                        self.sample("sentinel at 0-2 damage", g, describe(g, m))
                return
            if not on_vg or g.flag(vg, "cant_be_hit"):   # status or CONT (action 13)
                return
            atk, dfn = g.power(b.attacker), g.power(vg)
            lethal = len(pl.damage) + g.crit(b.attacker) >= 6
            shields = sum(g.shield(u) for u in pl.hand if g.card(u).is_unit) + \
                sum(g.shield(pl.circles[p]) for p in FRONT if pl.circles[p] is not None and
                    g.card(pl.circles[p]).skill == cdb.SK_INTERCEPT and pl.circles[p] not in b.target_uids())
            if atk >= dfn and lethal:
                if shields >= atk - dfn + 1 or (len(pl.hand) >= 2 and any(g.card(u).sentinel for u in pl.hand)):
                    self.c["lethal hit taken with enough shield"] += 1
                    self.sample("lethal hit taken with enough shield", g,
                                f"{atk} vs {dfn}, damage {len(pl.damage)}, shield in hand {shields}")
                else:
                    self.c["lethal hit taken (no shield)"] += 1
            elif atk < dfn and pl.gc:
                over = dfn - atk
                self.c["guards made"] += 1
                if over >= 10000:
                    self.c["over-guard >= 10000"] += 1
                    self.sample("over-guard >= 10000", g, f"{atk} vs {dfn} with {len(pl.gc)} guardians, "
                                f"damage {len(pl.damage)}")
                if len(pl.damage) <= 1:
                    self.c["guard at 0-1 damage"] += 1
                # blunder_board: over-guard only when a smaller guard would have stopped it too
                # a vanguard attacker keeps one drive trigger to spare (5000 vintage / 10000 standard), as players and
                # guard_enough5 do: only the shield beyond that counts
                spare = (10000 if g.reg == cdb.STANDARD else 5000) if b.attacker in g.inst and g.pos_of(b.attacker) == "VC" else 0
                over -= spare
                gsh = [g.shield(u) for u in pl.gc if u in g.inst]
                hsh = [g.shield(u) for u in pl.hand if g.card(u).is_unit]
                if over > 0 and gsh and not any(g.card(u).sentinel for u in pl.gc) and (
                        (len(gsh) >= 2 and over > min(gsh)) or any(over - s + h > 0 for s in gsh for h in hsh if h < s)):
                    self.c["over-guard (a smaller guard would do)"] += 1
                    self.sample("over-guard (a smaller guard would do)", g,
                                f"{atk} vs {dfn}, guardians {gsh}, hand shields {sorted(hsh)}")
            elif atk >= dfn and pl.gc:
                self.c["guard that did not stop the hit"] += 1
                self.sample("guard that did not stop the hit", g, f"{atk} vs {dfn} with {len(pl.gc)} guardians")
        elif kind == "trigger":
            b = g.battle
            p = m[2]
            if b is not None and i == g.tp and p is not None and p != b.attacker and g.inst[p].rested \
                    and g.card(g.trig.uid).trigger_kind != cdb.TR_STAND:
                self.c["trigger power to a unit that already attacked"] += 1
                self.sample("trigger power to a unit that already attacked", g, describe(g, m))
            # user 2026-12-03: a stand trigger stood a unit that was already standing while a rested front RG waited
            if g.card(g.trig.uid).trigger_kind == cdb.TR_STAND and m[1] is not None and m[1] in g.inst \
                    and not g.inst[m[1]].rested and any(
                        x[1] in g.inst and g.inst[x[1]].rested and g.inst[x[1]].pos in FRONT and g.inst[x[1]].pos != "VC"
                        for x in moves):
                self.c["stand trigger to a standing unit"] += 1
                self.sample("stand trigger to a standing unit", g, describe(g, m))
        elif kind == "ab_select":
            f = ctx["frame"]
            if (f.cid in (22729, 22735) and f.ab.index == 1 and m[0] == "pick"):
                def stand_rank(u):
                    unit = g.inst[u]
                    return (1 + (unit.pos in ("FL", "FR"))) if unit.rested else 0

                rank = stand_rank(m[1])
                if any(x[0] == "pick" and stand_rank(x[1]) > rank for x in moves):
                    key = "Fenrir stand skill skipped a better rested target"
                    self.c[key] += 1
                    self.sample(key, g, f"{ability_key(g, ctx)}: {describe(g, m)}")
            k = ability_key(g, ctx)
            if k and m == ("stop",) and not ctx["frame"].picks and any(x[0] == "pick" for x in moves):
                self.empty_picks[k] += 1
        elif kind == "ab_use":
            k = ability_key(g, ctx)
            if k:
                self.ab_use[f"{k} ({ctx.get('why', '')})"][0 if m[0] == "yes" else 1] += 1
                if len(g.p[1 - i].damage) <= 2:
                    self.ab_use[f"{k} ({ctx.get('why', '')}) at opponent damage 0-2"][0 if m[0] == "yes" else 1] += 1
                if self._rerode == g.turn:
                    self.ab_use[f"{k} ({ctx.get('why', '')}) on a Break Ride turn"][0 if m[0] == "yes" else 1] += 1
        if kind == "ab_cost" and g.vg_grade(i) < 3:
            # user 2026-12-03 "boss discarded": a cost took the only card of the next grade from the hand
            nxt = [u for u in pl.hand if g.card(u).is_unit and g.card(u).grade == g.vg_grade(i) + 1]
            if len(nxt) == 1 and len(m) > 1 and isinstance(m[1], (list, tuple)) and nxt[0] in m[1]:
                self.c["cost paid with the only next-grade card"] += 1
                self.sample("cost paid with the only next-grade card", g, f"{ability_key(g, ctx)}: {nm(g, nxt[0])}")
        if kind == "ab_cost" and i == g.tp and g.phase in ("battle_start", "battle"):
            # testers 2026-11-15 (Ren, Raging Form): a cost that retires a front rear-guard before it attacked
            unswung = [u for u in m[1] if u in g.inst and g.inst[u].zone == "circle" and g.inst[u].pos in FRONT
                       and not g.inst[u].rested and not g.inst[u].locked and "cant_attack" not in g.cont_flags(u)]
            if unswung:
                self.c["cost used a front rear-guard that had not attacked"] += 1
                self.sample("cost used a front rear-guard that had not attacked", g,
                            f"{ability_key(g, ctx)}: {', '.join(nm(g, u) for u in unswung)}")

    def dump(self):
        return {"c": dict(self.c), "acts_offered": dict(self.acts_offered), "acts_used": dict(self.acts_used),
                "ab_use": {k: v for k, v in self.ab_use.items()}, "empty_picks": dict(self.empty_picks), "samples": dict(self.samples)}


# ------------------------------------------------------------------ one fight
def play_one(job):
    """Worker: one fight. job = dict(a, b, p1, p2, seed, k, coach, gap, coach_rollouts)."""
    from .engine import Game
    t0 = time.time()
    a, b = deck(job["a"]), deck(job["b"])
    s = job["seed"] * 100003 + job["k"]
    agents = [make_player(job["p1"], s * 2 + 1, a), make_player(job["p2"], s * 2 + 2, b)]
    recs = [Recorder(), Recorder()]
    recs[0].other, recs[1].other = recs[1], recs[0]
    coach = None
    if job.get("coach"):
        coach = LookaheadPlayer(seed=s + 7, width=job.get("coach_width", 6), rollouts=job.get("coach_rollouts", 4))
        verify = LookaheadPlayer(seed=s + 11, rollouts=job.get("verify_rollouts", 12))   # fresh deals, more of them
    coached = [collections.Counter(), collections.Counter()]
    findings = [[], []]
    unconfirmed = [0, 0]
    res = {"a": job["a"], "b": job["b"], "p1": job["p1"], "p2": job["p2"], "k": job["k"], "seed": s}
    try:
        g = Game(db(), a, b, seed=s, first=job["k"] % 2, log=False)
        while not g.over:
            moves = g.legal_moves()
            i, kind, ctx = g.pending
            m = agents[i].choose(g, moves)
            recs[i].see(g, moves, m)
            if coach is not None and job["coach_side"][i] and len(moves) > 1:
                r = coach.coach(g, moves, m)
                if r is not None:
                    sc, best, bsc, _all = r
                    coached[i][kind] += 1
                    gap = job.get("gap", 1.0)
                    if bsc - sc >= gap:
                        v = verify.scores(g, moves, [m, best])          # a finding must hold on fresh deals too
                        if v[best] - v[m] >= gap:
                            findings[i].append({"t": g.turn, "kind": kind, "ab": ability_key(g, ctx),
                                                "chose": describe(g, m), "best": describe(g, best),
                                                "pc": pattern(g, kind, m), "pb": pattern(g, kind, best),
                                                "gap": round(v[best] - v[m], 2),
                                                "act": [act_key(g, x) for x in (m, best)],
                                                "dmg": [len(g.p[i].damage), len(g.p[1 - i].damage)],
                                                "hand": len(g.p[i].hand)})
                        else:
                            unconfirmed[i] += 1
            g.apply(m)
        res.update(winner=g.winner, turns=g.turn, reason=g.end_reason, first=g.first,
                   damage=[len(p.damage) for p in g.p])
    except Exception:                                    # noqa: BLE001
        res["error"] = traceback.format_exc()[-1500:]
    res["rec"] = [r.dump() for r in recs]
    res["look"] = [ag.look_report() if hasattr(ag, "look_report") else None for ag in agents]
    res["lua"] = [{k: (dict(v) if hasattr(v, "items") else v) for k, v in ag.report().items()
                   if k in ("errors", "took_nothing", "fallback", "no_row", "host_gaps", "patch_counts", "ai", "samples")}
                  if hasattr(ag, "report") else None
                  for ag in agents]
    res["coached"] = [dict(c) for c in coached]
    res["findings"] = findings
    res["unconfirmed"] = unconfirmed
    res["secs"] = round(time.time() - t0, 2)
    return res


def jobs_for(pairs, p1, p2, n, seed, coach=0, gap=1.0, coach_side=(True, False), coach_rollouts=4):
    out = []
    for a, b in pairs:
        for k in range(n):
            out.append({"a": a, "b": b, "p1": p1, "p2": p2, "seed": seed, "k": k, "coach": k < coach, "gap": gap,
                        "coach_side": list(coach_side), "coach_rollouts": coach_rollouts})
    return out


def run_jobs(jobs, out, workers=8, label=""):
    from concurrent.futures import ProcessPoolExecutor, as_completed
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = out / "fights.jsonl"
    done_keys = set()
    if path.exists():                                    # resume: fights already played are kept
        for line in path.read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            done_keys.add((r["a"], r["b"], r["p1"], r["p2"], r["k"]))
    todo = [j for j in jobs if (j["a"], j["b"], j["p1"], j["p2"], j["k"]) not in done_keys]
    print(f"{label} {len(jobs)} fights, {len(todo)} to play, {workers} workers -> {out}", flush=True)
    t0 = time.time()
    with open(path, "a", encoding="utf-8") as f, ProcessPoolExecutor(workers) as ex:
        futs = [ex.submit(play_one, j) for j in todo]
        for n, fut in enumerate(as_completed(futs), 1):
            f.write(json.dumps(fut.result()) + "\n")
            f.flush()
            if n % 50 == 0 or n == len(todo):
                print(f"  {n}/{len(todo)} {time.time() - t0:.0f}s", flush=True)
    return path


def load(out):
    return [json.loads(x) for x in (Path(out) / "fights.jsonl").read_text(encoding="utf-8").splitlines()]


def deck_pairs(kind, decks, vs=None, per=0, seed=1):
    if kind == "mirror":
        return [(d, d) for d in decks]
    rng = random.Random(seed)
    out = []
    for d in decks:
        others = list(vs or decks)
        if per:
            others = rng.sample(others, min(per, len(others)))
        out += [(d, o) for o in others]
    return out


def expand(spec):
    if spec == "cpu":
        return cpu_recipes()
    if spec == "cpu-std":
        return cpu_recipes(cdb.STANDARD)
    if spec == "mine":
        return mine_ids()
    if spec in ("super", "super-std", "super-vin"):          # the Super mod deck pool (super_decks.py)
        from . import super_decks
        return super_decks.ids({"super": None, "super-std": cdb.STANDARD, "super-vin": cdb.VINTAGE}[spec])
    return spec.split(",")


def main(args):
    decks = expand(args.decks)
    vs = expand(args.vs) if args.vs else None
    pairs = deck_pairs(args.pairs, decks, vs, args.per, args.seed)
    side = (args.coach_side in ("p1", "both"), args.coach_side in ("p2", "both"))
    jobs = jobs_for(pairs, args.p1, args.p2, args.games, args.seed, args.coach, args.gap, side, args.coach_rollouts)
    out = Path(args.out) if args.out else OUT / f"{args.pairs}_{args.p1}_{args.p2}".replace(":", "-").replace("/", "-")
    run_jobs(jobs, out, args.jobs)
    from .train_report import summarize
    print(summarize(out)[:3000])
