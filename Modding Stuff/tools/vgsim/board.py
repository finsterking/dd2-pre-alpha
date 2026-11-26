"""Board files: the author's scenario format (tools/scenario/scenario.py, engine scenario.c, donor DZ-BT12.1.1) in vgsim.

One scenarios/*.txt file sets up the same board here and in the game (F6 on CPU FIGHT after `scenario.py set FILE`), so a
card interaction can be played in vgsim first and the game's fight compared with it.

    python -E -X utf8 -m vgsim board FILE [--games N] [--seed S] [--p1 greedy] [--p2 greedy] [--turns T] [--log N]

Set-up as scenario.c does it: each side's deck = the library recipe of that regulation with the most named cards (named
cards it lacks are added for this fight), every card not named goes to the deck, the named ones to their zones, "+N" =
N random cards from the deck, `deck` = the top of the deck (top first), the rest shuffled. The scenario's player goes
first; turn 1 = stand phase, NO draw (the card vgsim's turn start draws goes back on top), ride phase, main phase.
Not covered (as in the game): overDress / Arms links, D-Legion pairs, markers, "this turn" records, statuses.
"""
from __future__ import annotations

import collections
import importlib.util
import random

from . import carddb as cdb
from .engine import Game
from .force import _set_vg

SCENARIO_PY = cdb.HERE.parent / "scenario" / "scenario.py"
CIRCLE = {1: "VC", 2: "BC", 3: "FL", 4: "FR", 5: "BL", 6: "BR"}
ZONE = {9: "hand", 10: "soul", 11: "drop", 12: "damage", 14: "bind", 16: "ride_deck", 17: "order_zone", 18: "gzone"}


def _sc():
    """tools/scenario/scenario.py (parse, Cards, flags): one parser for the game and vgsim"""
    spec = importlib.util.spec_from_file_location("dd2_scenario", SCENARIO_PY)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def read(path, db=None):
    """-> (cfg, entries, scenario module); stops on the file's errors like `scenario.py check`"""
    db = db or cdb.load_db()
    sc = _sc()
    cfg, entries, errors, warns = sc.parse(str(path), sc.Cards(db))
    for w in warns:
        print("warning:", w)
    if errors:
        raise SystemExit("board file errors:\n  " + "\n  ".join(errors))
    return cfg, entries, sc


def pick_deck(db, entries, seat):
    """the recipe sharing the most named cards with this side (regulation of its VC, else of its first named card)"""
    cards = db["cards"]
    named = [e["ids"][0] for e in entries if e["seat"] == seat and e["ids"][0] in cards]
    vc = next((e["ids"][0] for e in entries if e["seat"] == seat and e["zone"] == 1), None)
    ref = vc if vc in cards else (named[0] if named else None)
    reg = cards[ref].reg if ref is not None else cdb.STANDARD
    want = collections.Counter(named)
    best, best_n = None, -1
    for rid, r in sorted(db["recipes"][reg].items()):
        have = dict(r["cards"])
        n = sum(min(have.get(c, 0), k) for c, k in want.items())
        if n > best_n:
            best, best_n = rid, n
    return cdb.load_deck(best, reg, db)


def setup(db, cfg, entries, sc, seed=1):
    """the board laid out, turn 1 of the scenario's player in its ride phase (stand done, no draw)"""
    decks = [pick_deck(db, entries, s) for s in (0, 1)]
    g = Game(db, decks[0], decks[1], seed=seed, first=cfg["turn"], log=True)
    rng = random.Random(seed)
    for s in (0, 1):
        pl = g.p[s]
        mine = [e for e in entries if e["seat"] == s]
        for u in list(pl.hand):                                   # every card not named goes to the deck
            g.move(u, "deck")
        old_vc = g.vg(s)
        if any(e["zone"] == 16 for e in mine):                    # `ride_deck` given: exactly those stay there
            for u in list(pl.ride_deck):
                g.move(u, "deck")

        taken = set()

        def take(ids, token):
            if not token:
                for zone in (pl.deck, pl.ride_deck, pl.gzone):
                    u = next((x for x in reversed(zone) if g.inst[x].cid in ids and x not in taken), None)
                    if u is not None:
                        taken.add(u)
                        return u
            u = g._new(ids[0], s)                                 # missing: put into the deck for this fight only
            pl.deck.append(u)
            g.inst[u].zone = "deck"
            return u

        placed = []
        top = []
        for e in [e for e in mine if e["ids"][0]]:
            u = take(e["ids"], e["flags"] & sc.F_TOKEN)
            placed.append((e, u))
        rng.shuffle(pl.deck)
        for e, u in placed:
            z = e["zone"]
            if z in CIRCLE:
                if z == 1:
                    _set_vg(g, s, u)
                    if old_vc is not None and old_vc != u and g.inst[old_vc].zone == "soul":
                        g.move(old_vc, "deck")                    # scenario.c: the set-up vanguard is not soul
                else:
                    g.move(u, "circle", CIRCLE[z])
            elif z == 8:
                top.append(u)
            else:
                g.move(u, ZONE[z])
            ins = g.inst[u]
            ins.rested = bool(e["flags"] & sc.F_REST)
            ins.locked = bool(e["flags"] & sc.F_LOCK)
            if z in (12, 14):
                ins.face_down = bool(e["flags"] & sc.F_DOWN)
            if z == 18:
                ins.face_down = not e["flags"] & sc.F_UP
        for e in [e for e in mine if not e["ids"][0]]:            # "+N": random cards from the deck
            u = pl.deck[0]
            g.move(u, ZONE[e["zone"]])
            if e["zone"] in (12, 14):
                g.inst[u].face_down = bool(e["flags"] & sc.F_DOWN)
        for u in reversed(top):                                   # top first: the first named is the last of the list
            pl.deck.remove(u)
            pl.deck.append(u)
        if cfg["energy"][s] >= 0:
            pl.energy = cfg["energy"][s]
    for _ in (0, 1):                                              # rock-paper-scissors / mulligan: keep everything
        g.apply(("mulligan", ()))
    tp = g.p[g.tp]
    if g.turn == 1 and tp.hand:                                   # the game does not draw on turn 1
        u = tp.hand[-1]
        g.move(u, "deck")
        tp.deck.remove(u)
        tp.deck.append(u)
    return g


def main(args):
    db = cdb.load_db()
    cfg, entries, sc = read(args.file, db)
    from .hunt import Probe
    from .runner import make_agent
    named = {(e["seat"], e["ids"][0]) for e in entries if e["ids"][0]}
    totals = collections.defaultdict(collections.Counter)
    wins = collections.Counter()
    for k in range(args.games):
        seed = args.seed + k
        g = setup(db, cfg, entries, sc, seed)
        g.probe = Probe(db)
        agents = [make_agent(args.p1, seed * 2 + 1, g.p[0].deck_info), make_agent(args.p2, seed * 2 + 2, g.p[1].deck_info)]
        while not g.over and g.turn <= args.turns:
            moves = g.legal_moves()
            if not moves:
                raise RuntimeError(f"no legal moves in {g.pending}")
            g.apply(agents[g.decider].choose(g, moves))
        wins["you" if g.winner == 0 else "cpu" if g.winner == 1 else "none"] += 1
        for (cid, idx), c in g.probe.c.items():
            if any(n[1] == cid for n in named):
                totals[(cid, idx)].update(c)
        if k == 0 and args.log:
            print(f'--- game 1 (seed {seed}): the first {args.log} log lines ---')
            print("\n".join(g.log_lines[:args.log]))
    print(f'\nboard "{cfg["name"]}": {args.games} game(s), {args.turns} turn(s) max: wins {dict(wins)}')
    print("named cards' abilities (offered / started / completed):")
    for (cid, idx), c in sorted(totals.items()):
        card = db["cards"][cid]
        print(f'  {card.code:<14} #{idx} {card.name[:40]:<40} {c["offered"]:>4} {c["started"]:>4} {c["completed"]:>4}')
