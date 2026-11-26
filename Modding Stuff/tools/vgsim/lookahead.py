"""Look-ahead player for vgsim (M3 step 3): at each decision it tries the legal moves on copies of the fight and keeps
the move whose short play-out ends best.

    sim = g.clone(); determinize(sim, me, rng)     # the hidden cards dealt again (opponent's hand + deck, own deck)
    sim.apply(move)
    play on with the rollout policy (greedy for both players) until the horizon (the end of this turn)
    score = evaluate(sim, me)                      # damage race, hand, board, resources; a finished fight = +-WIN

Each candidate gets the same R deals (common random numbers), so two moves are compared on the same draws. The
greedy player's own move is always a candidate and is kept unless another move beats it by `margin`.

Hidden information: the player never reads the opponent's hand or either deck order. Every rollout deals the
opponent's hand + deck again (same hand size) and shuffles its own deck. Cards a pending move or a resolving
ability names stay where they are.

Coach: `coach(g, move)` scores the move another player chose next to the look-ahead's best on the same deals. The
measurement (train.py) uses it on every decision of the game's CPU AI to find its misplays.
"""
from __future__ import annotations

import random
import time

from . import carddb as cdb
from .engine import BACK, RCS
from .players import GreedyPlayer

WIN = 100.0
DAMAGE_COST = (0.0, 1.0, 2.0, 3.2, 4.6, 6.4)       # what n damage costs (the sixth loses: WIN)
SEARCHED = ("ride", "main", "attack", "guard", "trigger", "ab_use", "ab_cost", "ab_select", "ab_circle",
            "ab_option", "g_assist")
HORIZON = {}                    # extra turns played after this one; tuning 2026-11-07 (240 mirror fights vs greedy, 8 decks):
                                # every decision to the end of its turn won 79 %, main / ride one turn further 75 %, all
                                # one turn further 71 %


class Weights:
    """The evaluation's weights (all per card / per 10000 power / per grade)."""

    def __init__(self, **kw):
        self.hand = 0.45            # a card in hand
        self.shield = 0.35          # per 10000 shield in hand
        self.sentinel = 0.6         # a perfect guard in hand
        self.unit = 0.35            # a rear-guard
        self.power = 0.25           # per 10000 power of the rear-guards (printed)
        self.grade = 0.6            # vanguard grade (up to 3)
        self.cb = 0.12              # a face-up damage (Counter-Blast)
        self.soul = 0.05            # a card in soul
        self.deck_low = 0.5         # each card under 8 left in the deck
        for k, v in kw.items():
            if not hasattr(self, k):
                raise TypeError(f"unknown weight {k}")
            setattr(self, k, v)


def side_value(g, i, w):
    pl = g.p[i]
    dmg = len(pl.damage)
    if dmg >= 6:
        return -WIN
    v = -DAMAGE_COST[dmg]
    for u in pl.hand:
        c = g.card(u)
        v += w.hand + w.shield * c.shield / 10000 + (w.sentinel if c.sentinel else 0)
    for pos in RCS:
        u = pl.circles[pos]
        if u is not None and not g.inst[u].locked:
            v += w.unit + w.power * g.card(u).power / 10000
    v += w.grade * min(g.vg_grade(i), 3)
    v += w.cb * sum(1 for u in pl.damage if not g.inst[u].face_down)
    v += w.soul * len(pl.soul)
    if len(pl.deck) < 8:
        v -= w.deck_low * (8 - len(pl.deck))
    return v


def evaluate(g, i, w):
    """Player i's view of the position: positive = i is ahead."""
    if g.over:
        return 0.0 if g.winner == -1 else (WIN if g.winner == i else -WIN)
    return side_value(g, i, w) - side_value(g, 1 - i, w)


# ------------------------------------------------------------------ hidden information
def _ints(x, out):
    if isinstance(x, bool):
        return
    if isinstance(x, int):
        out.add(x)
    elif isinstance(x, (tuple, list, set, frozenset)):
        for y in x:
            _ints(y, out)
    elif isinstance(x, dict):
        for y in x.values():
            _ints(y, out)


def pinned(g, moves):
    """uids a pending move or a resolving ability names: a deal must leave them where they are."""
    out = set()
    _ints(moves, out)
    for f in g.frames:
        for attr in ("picks", "sel", "paid", "called", "moved_last", "ctx", "cost_choice"):
            _ints(getattr(f, attr, None), out)
    for s in g.standby:
        _ints(s.get("ctx"), out)
    return out


def determinize(g, me, rng, keep=()):
    """Deal the cards player `me` cannot see again: the opponent's hand + deck (same hand size), and shuffle me's
    own deck. Cards in `keep` stay where they are."""
    keep = set(keep)
    op = g.p[1 - me]
    hand_free = [u for u in op.hand if u not in keep]
    deck_free = [u for u in op.deck if u not in keep]
    pool = hand_free + deck_free
    rng.shuffle(pool)
    new_hand, new_deck = iter(pool[:len(hand_free)]), iter(pool[len(hand_free):])
    op.hand[:] = [u if u in keep else next(new_hand) for u in op.hand]
    op.deck[:] = [u if u in keep else next(new_deck) for u in op.deck]
    for u in op.hand:
        g.inst[u].zone = "hand"
    for u in op.deck:
        g.inst[u].zone = "deck"
    mine = g.p[me].deck
    free = [k for k, u in enumerate(mine) if u not in keep]
    vals = [mine[k] for k in free]
    rng.shuffle(vals)
    for k, u in zip(free, vals):
        mine[k] = u
    g.rng = random.Random(rng.random())
    g._cc = None


# ------------------------------------------------------------------ candidate moves
def _usig(g, u):
    """What tells two cards apart for a decision: circle units by circle, other cards by card id + zone."""
    ins = g.inst.get(u) if isinstance(u, int) and not isinstance(u, bool) else None
    if ins is None:
        return u
    if ins.zone == "circle":
        return ("c", ins.owner, ins.pos)
    return ("z", ins.owner, ins.zone, ins.cid, ins.face_down)


def move_sig(g, m):
    """Moves with the same signature do the same thing (another copy of the same card)."""
    k = m[0]
    if k in ("call", "order", "ride", "guard", "pick", "g_assist"):
        return (k, _usig(g, m[1])) + tuple(m[2:])
    if k == "act":
        return (k, _usig(g, m[1])) + tuple(m[2:])
    if k == "ride_deck":
        return (k, _usig(g, m[1]), _usig(g, m[2]) if m[2] is not None else None)
    if k == "trigger":
        return (k, _usig(g, m[1]), _usig(g, m[2]))
    if k == "cost":
        return (k, tuple(sorted(map(repr, (_usig(g, u) for u in m[1])))))
    if k in ("mulligan",):
        return (k, tuple(sorted(map(repr, (_usig(g, u) for u in m[1])))))
    if k == "remove":
        return (k, tuple(sorted(map(repr, (_usig(g, u) for u in m[1:])))))
    return m


def _prior(g, i, kind, m):
    """Order for cutting a long candidate list (lower = kept first)."""
    k = m[0]
    if kind == "main":
        if k in ("end", "act", "order", "crest_draw"):
            return 0
        if k == "call":
            c, pos = g.card(m[1]), m[2]
            empty = g.p[i].circles[pos] is None
            fits = (pos in BACK) == (c.skill == cdb.SK_BOOST)   # boosters behind, the rest in front
            return (1 if empty else 3) + (0 if fits else 1) - c.grade * 0.1
        return 5                                          # swaps
    if kind == "trigger":
        _, a, b = m
        return 0 if a == b else 1
    return 0


def candidates(g, moves, base, width):
    i, kind, _ = g.pending
    seen = {}
    for m in moves:
        seen.setdefault(move_sig(g, m), m)
    seen[move_sig(g, base)] = base
    uniq = list(seen.values())
    if len(uniq) <= width:
        return uniq
    rest = sorted((m for m in uniq if m != base), key=lambda m: _prior(g, i, kind, m))
    return [base] + rest[:width - 1]


# ------------------------------------------------------------------ the player
class LookaheadPlayer:
    """Greedy, except at the decisions in `kinds`: each candidate is played out `rollouts` times and scored."""

    name = "look"

    def __init__(self, seed=0, width=6, rollouts=3, horizon=None, kinds=SEARCHED, margin=0.15, weights=None,
                 policy=GreedyPlayer):
        self.rng = random.Random(seed)
        self.seed = seed
        self.width, self.rollouts, self.margin = width, rollouts, margin
        self.horizon = dict(HORIZON if horizon is None else horizon)
        self.kinds = set(kinds)
        self.w = weights or Weights()
        self.policy = policy
        self.base = policy(seed)
        self.stats = {"decisions": 0, "searched": 0, "changed": 0, "rollouts": 0, "rollout_errors": 0,
                      "seconds": 0.0, "by_kind": {}}

    # ---------------------------------------------------------- search
    def _rollout(self, g, me, move, deal_seed, stop_turn, keep):
        sim = g.clone()
        determinize(sim, me, random.Random(deal_seed), keep)
        agents = [self.policy(deal_seed + 1), self.policy(deal_seed + 2)]
        self.stats["rollouts"] += 1
        try:
            sim.apply(move)
            steps = 0
            while not sim.over and sim.turn <= stop_turn and steps < 2000:
                sim.apply(agents[sim.decider].choose(sim, sim.legal_moves()))
                steps += 1
        except Exception:                                 # noqa: BLE001  (a rare engine gap: score what was reached)
            self.stats["rollout_errors"] += 1
        return evaluate(sim, me, self.w)

    def scores(self, g, moves, cands):
        """{move: mean play-out score} for the candidate moves of g's pending decision."""
        me, kind, _ = g.pending
        stop = g.turn + self.horizon.get(kind, 0)
        keep = pinned(g, moves)
        deals = [self.rng.randrange(1 << 30) for _ in range(self.rollouts)]
        return {m: sum(self._rollout(g, me, m, d, stop, keep) for d in deals) / len(deals) for m in cands}

    def choose(self, g, moves):
        self.stats["decisions"] += 1
        base = self.base.choose(g, moves)
        if len(moves) == 1:
            return moves[0]
        _, kind, _ = g.pending
        if kind not in self.kinds:
            return base
        cands = candidates(g, moves, base, self.width)
        if len(cands) == 1:
            return cands[0]
        t0 = time.perf_counter()
        sc = self.scores(g, moves, cands)
        self.stats["seconds"] += time.perf_counter() - t0
        self.stats["searched"] += 1
        bk = self.stats["by_kind"].setdefault(kind, [0, 0])
        bk[0] += 1
        best = max(cands, key=lambda m: sc[m])
        if sc[best] - sc[base] <= self.margin:
            best = base
        else:
            self.stats["changed"] += 1
            bk[1] += 1
        g.ai_note = {"look": [[repr(m), round(sc[m], 2)] for m in cands], "pick": repr(best)}
        return best

    def coach(self, g, moves, chosen):
        """(score of `chosen`, best move, its score, candidates scored) on the same deals; None when not searched."""
        _, kind, _ = g.pending
        if len(moves) < 2 or kind not in self.kinds:
            return None
        base = self.base.choose(g, moves)
        cands = candidates(g, moves, base, self.width)
        sig = move_sig(g, chosen)
        cands = [m for m in cands if move_sig(g, m) != sig] + [chosen]
        if len(cands) < 2:
            return None
        sc = self.scores(g, moves, cands)
        best = max(cands, key=lambda m: sc[m])
        return sc[chosen], best, sc[best], sc

    def look_report(self):
        return dict(self.stats)
