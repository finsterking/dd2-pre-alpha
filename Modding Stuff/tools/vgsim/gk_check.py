"""Tristen 59's vintage G CPU deck "GoldenKnight" (sets/fighters/tristen/deck_goldenknight.txt, 2026-11-23): its AI
(0099 + card rows + deck_goldenknight + stride + gguard + unite) against greedy on the same list, seats swapped each fight.
Counts what the user asked for: Strides, G guards (G guardians face up in its G zone at the end), and AI errors.

    VGSIM_POOL=author python -E -X utf8 -m vgsim.gk_check [FIGHTS] [patch+patch...]
"""
import sys
from collections import Counter

from . import carddb as cdb, decklists, runner, super_decks, train
from .lua_ai import LuaAIPlayer, merge_reports
import time

THINK = [0.0, 0]              # seconds inside the AI's Lua hooks, number of hook calls (the in-game cost of a rule set)
_call = LuaAIPlayer.call


def _timed(self, *a, **k):
    t = time.perf_counter()
    try:
        return _call(self, *a, **k)
    finally:
        THINK[0] += time.perf_counter() - t
        THINK[1] += 1


LuaAIPlayer.call = _timed

import os
from pathlib import Path
# GK_DECK = another list file to play instead (deck variants, runs/gk_decks/*.txt); the AI and its patches stay the same
_DECK0 = cdb.WORK / "sets" / "fighters" / "tristen" / "deck_goldenknight.txt"
DECK = Path(os.environ["GK_DECK"]) if os.environ.get("GK_DECK") else _DECK0
AI = "lua:99@deck_goldenknight+stride+gguard+unite+guard_enough5+gk_ride+gk_guard_pg+boost_vanguard+gk_pick2"   # the shipped set

# Any installed CPU recipe instead of GoldenKnight (2026-11-24, "train the custom NPCs the same way"): env GK_RECIPE=293
# (+ GK_REG=standard). Its AI = the installed script of that recipe ("lua"); a patch list is added ON TOP of it ("lua@a+b").
RECIPE = int(os.environ.get("GK_RECIPE") or 0)
REG = cdb.STANDARD if (os.environ.get("GK_REG") or "").lower().startswith("s") else cdb.VINTAGE
TAG = f"r{RECIPE}" if RECIPE else ("" if DECK == _DECK0 else DECK.stem)


def _deck(db):
    return cdb.load_deck(RECIPE, REG, db) if RECIPE else decklists.load(DECK, db)


def _rows(dk):
    return "" if RECIPE else super_decks.deck_fix(dk)


def _spec(patches):
    if RECIPE:
        return "lua" if patches in (None, "", "none") else "lua@" + patches
    return AI if patches is None else "lua:99@" + ("" if patches == "none" else patches)



def main(n=40, patches=None):
    db = cdb.load_db()
    dk = _deck(db)
    assert not dk.problems, dk.problems
    rows = _rows(dk)
    spec = _spec(patches)
    print("==", spec)
    wins, strides, gguards, reports = 0, Counter(), Counter(), []
    for k in range(n):
        seed = runner.game_seed(23, k)
        me = k % 2
        cpu = train.make_player(spec, seed * 2 + 1, dk)
        cpu.patch = rows + "\n" + (cpu.patch or "")
        agents = [None, None]
        agents[me], agents[1 - me] = cpu, train.make_player("greedy", seed * 2 + 2, dk)
        g = runner.play(db, dk, dk, agents, seed=seed, first=k % 2, log=False)
        wins += g.winner == me
        strides[k] = sum(1 for u in g.p[me].gzone if not g.inst[u].face_down and any(a.kind == 8 for a in g.card(u).abilities))
        gguards[k] = sum(1 for u in g.p[me].gzone if not g.inst[u].face_down and not any(a.kind == 8 for a in g.card(u).abilities))
        reports.append(cpu.report())
    tot, samples = merge_reports(reports)
    print(f"{n} fights: our AI won {wins} ({100 * wins / n:.0f} %)")
    print(f"think time: {1000 * THINK[0] / max(1, THINK[1]):.2f} ms per decision ({THINK[1]} decisions; vgsim's Lua, both hooks and patches)")
    print(f"Strides (face-up G units at the end): {sum(strides.values())} in {sum(1 for v in strides.values() if v)} fights")
    print(f"G guards (face-up G guardians at the end): {sum(gguards.values())} in {sum(1 for v in gguards.values() if v)} fights")
    for key in ("errors", "fallback", "took_nothing", "missing"):
        if tot[key]:
            print(key, dict(tot[key].most_common(8)))
    print("calls:", {h: c for h, c in tot["calls"].most_common() if h in ("Stride", "AutoAbility", "Cost", "StartupAbility", "Guard")})
    return wins, n


def field(n=60, patches=None, opp="lua"):
    """Play test against the other vintage CPU decks of the install (their own AI, or opp = greedy / look): n fights spread
    over them, seats swapped. The mirror vs greedy tunes rules; this says how it does as an opponent."""
    db = cdb.load_db()
    dk = _deck(db)
    rows = _rows(dk)
    spec = _spec(patches)
    recipes = []
    for r in sorted(db["recipes"][dk.reg]):
        try:
            d = cdb.load_deck(r, dk.reg, db)
        except Exception:
            continue
        if not d.problems and (opp != "lua" or d.ai_file):
            recipes.append(d)
    print("==", spec, "vs", len(recipes), "CPU decks of its regulation, opponent", opp)
    wins, played, per, errors = 0, 0, Counter(), Counter()
    for k in range(n):
        od = recipes[k % len(recipes)]
        seed = runner.game_seed(29, k)
        me = (k // len(recipes)) % 2
        try:
            cpu = train.make_player(spec, seed * 2 + 1, dk)
            cpu.patch = rows + chr(10) + (cpu.patch or "")
            agents, decks = [None, None], [None, None]
            agents[me], agents[1 - me] = cpu, train.make_player(opp, seed * 2 + 2, od)
            decks[me], decks[1 - me] = dk, od
            g = runner.play(db, decks[0], decks[1], agents, seed=seed, first=k % 2, log=False)
        except Exception as ex:
            errors[f"{od.name}: {type(ex).__name__}"] += 1
            continue
        played += 1
        wins += g.winner == me
        per[od.name] += g.winner == me
    print(f"{played} fights: our AI won {wins} ({100 * wins / max(1, played):.0f} %)")
    print(f"think time: {1000 * THINK[0] / max(1, THINK[1]):.2f} ms per decision ({THINK[1]} decisions, opponents' AI included)")
    if errors:
        print("fights that broke:", dict(errors.most_common(6)))
    return wins, played


def lists(per=2, patches=None, opp="greedy", only=None):
    """Play test against every vintage deck list we have (decks/*.txt, decks/from_games, the player's deck library):
    `per` fights per list (seats swapped), opponent played by `opp`. Per-source and worst-list table +
    runs/gk_lists.csv. only = a substring filter on the list path (quick checks)."""
    import csv
    db = cdb.load_db()
    dk = _deck(db)
    rows = _rows(dk)
    spec = _spec(patches)
    pool, skipped = [], Counter()
    for p, reg in decklists.all_lists():
        if (reg is not None and reg != dk.reg) or (only and only not in str(p)):
            continue
        d = decklists.load(p, db, reg)
        src = "decks" if p.parent == decklists.DECKS else "games/" + p.parent.name
        if d.reg != dk.reg or d.problems:
            skipped[src] += 1
        else:
            pool.append((src, p.stem, d))
    if decklists.LIBRARY.exists() and not only:
        for key, d in decklists.library_decks(db, reg=dk.reg):
            (skipped.__setitem__("library", skipped["library"] + 1) if d.problems else pool.append(("library", key, d)))
    print("==", spec, "vs", len(pool), "deck lists of its regulation x", per, "fights, opponent", opp,
          "| skipped (problems / standard):", dict(skipped))
    res, errors = [], Counter()
    for j, (src, name, od) in enumerate(pool):
        for s in range(per):
            k = j * per + s
            seed = runner.game_seed(31, k)
            me = s % 2
            try:
                cpu = train.make_player(spec, seed * 2 + 1, dk)
                cpu.patch = rows + chr(10) + (cpu.patch or "")
                agents, decks = [None, None], [None, None]
                agents[me], agents[1 - me] = cpu, train.make_player(opp, seed * 2 + 2, od)
                decks[me], decks[1 - me] = dk, od
                g = runner.play(db, decks[0], decks[1], agents, seed=seed, first=k % 2, log=False)
            except Exception as ex:
                errors[f"{name}: {type(ex).__name__}"] += 1
                continue
            res.append((src, name, int(g.winner == me)))
        if (j + 1) % 50 == 0:
            w = sum(r[2] for r in res)
            print(f"  {j + 1}/{len(pool)} lists: {w}/{len(res)} won ({100 * w / max(1, len(res)):.0f} %)", flush=True)
    w = sum(r[2] for r in res)
    print(f"{len(res)} fights: our AI won {w} ({100 * w / max(1, len(res)):.0f} %)")
    by = {}
    for src, name, x in res:
        by.setdefault(src, [0, 0])
        by[src][0] += x
        by[src][1] += 1
    for src, (a, b) in sorted(by.items(), key=lambda kv: kv[1][0] / kv[1][1]):
        print(f"  {src:28s} {a:4d}/{b:<4d} {100 * a / b:3.0f} %")
    per_list = {}
    for src, name, x in res:
        per_list.setdefault((src, name), [0, 0])
        per_list[(src, name)][0] += x
        per_list[(src, name)][1] += 1
    lost = [k for k, (a, b) in per_list.items() if a == 0]
    print(f"lists it never beat: {len(lost)} of {len(per_list)}; e.g.", ", ".join(f"{s}/{n}" for s, n in lost[:12]))
    print(f"think time: {1000 * THINK[0] / max(1, THINK[1]):.2f} ms per decision ({THINK[1]} decisions, opponents' AI included)")
    if errors:
        print("fights that broke:", sum(errors.values()), dict(errors.most_common(6)))
    out = cdb.WORK / "tools" / "vgsim" / "runs" / ("gk_lists.csv" if not TAG else f"gk_lists_{TAG}.csv")
    with open(out, "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["source", "list", "won", "played"])
        for (s, n), (a, b) in sorted(per_list.items()):
            wr.writerow([s, n, a, b])
    print("wrote", out)
    return w, len(res)


ROOM = {"ride": ("ride",), "main": ("main",), "attack": ("attack",), "guard": ("guard",), "trigger": ("trigger",),
        "skills": ("ab_use", "ab_cost", "ab_select", "ab_circle", "ab_option")}


def room(n=100, group="attack", horizon=0, out=None):
    """Where the rule AI has room: our shipped AI plays the mirror vs greedy (seeds of main()), but at the decisions of
    one group the look-ahead may overrule it (its move beats ours by > 0.15 on the same deals). The gain over the
    plain AI = what a perfect rule for that group could win. horizon = extra turns the play-outs run. With out=
    a jsonl path it also records each overruled decision (for a later fit)."""
    import json
    from .lookahead import LookaheadPlayer
    db = cdb.load_db()
    dk = _deck(db)
    rows = _rows(dk)
    kinds = ROOM[group]
    wins = changed = asked = 0
    fh = open(out, "a", encoding="utf-8") if out else None
    for k in range(n):
        seed = runner.game_seed(23, k)
        me = k % 2
        cpu = train.make_player(_spec(None), seed * 2 + 1, dk)
        cpu.patch = rows + chr(10) + (cpu.patch or "")
        opp = train.make_player("greedy", seed * 2 + 2, dk)
        look = LookaheadPlayer(seed=seed + 7, width=6, rollouts=6, horizon={x: horizon for x in kinds})
        g = runner.Game(db, dk, dk, seed=seed, first=k % 2, log=False)
        while not g.over:
            moves = g.legal_moves()
            i, kind, _ = g.pending
            m = (cpu if i == me else opp).choose(g, moves)
            if i == me and kind in kinds and len(moves) > 1:
                try:
                    r = look.coach(g, moves, m)
                except Exception:                           # noqa: BLE001
                    r = None
                if r is not None:
                    asked += 1
                    sc, best, bsc, _all = r
                    if bsc - sc > 0.15 and best != m:
                        changed += 1
                        if fh:
                            fh.write(json.dumps({"k": k, "kind": kind, "turn": g.turn, "gap": round(bsc - sc, 2),
                                                 "ours": train.describe(g, m), "best": train.describe(g, best),
                                                 "po": train.pattern(g, kind, m), "pb": train.pattern(g, kind, best),
                                                 "dmg": len(g.p[i].damage), "odmg": len(g.p[1 - i].damage),
                                                 "hand": len(g.p[i].hand)}) + chr(10))
                        m = best
            g.apply(m)
        wins += g.winner == me
    if fh:
        fh.close()
    print(f"room {group:8s} horizon {horizon}: {n} fights, won {wins} ({100 * wins / n:.0f} %), overruled {changed} of {asked} decisions",
          flush=True)
    return wins


def _room_job(a):
    return room(*a)


def ceiling(n=40, who="look"):
    """How well a searching player does with this deck in the same mirror vs greedy: the room the rule AI has left."""
    db = cdb.load_db()
    dk = _deck(db)
    wins = 0
    for k in range(n):
        seed = runner.game_seed(23, k)
        me = k % 2
        agents = [None, None]
        agents[me], agents[1 - me] = train.make_player(who, seed * 2 + 1, dk), train.make_player("greedy", seed * 2 + 2, dk)
        g = runner.play(db, dk, dk, agents, seed=seed, first=k % 2, log=False)
        wins += g.winner == me
        print(f"  {k + 1}: {wins} won", flush=True)
    print(f"== {who} with GoldenKnight vs greedy (mirror)")
    print(f"{n} fights: our AI won {wins} ({100 * wins / n:.0f} %)")


def coach(n=16, patches=None):
    """The look-ahead player watches our AI play (mirror vs greedy) and names the decisions it would make differently
    (gap >= 1, confirmed on fresh deals, as train.play_one): counted by kind and shape, with examples."""
    from .lookahead import LookaheadPlayer
    db = cdb.load_db()
    dk = _deck(db)
    rows = _rows(dk)
    spec = _spec(patches)
    shapes, examples, seen = Counter(), {}, Counter()
    for k in range(n):
        seed = runner.game_seed(41, k)
        me = k % 2
        cpu = train.make_player(spec, seed * 2 + 1, dk)
        cpu.patch = rows + chr(10) + (cpu.patch or "")
        agents = [None, None]
        agents[me], agents[1 - me] = cpu, train.make_player("greedy", seed * 2 + 2, dk)
        look, verify = LookaheadPlayer(seed=seed + 7, width=6, rollouts=4), LookaheadPlayer(seed=seed + 11, rollouts=12)
        g = runner.Game(db, dk, dk, seed=seed, first=k % 2, log=False)
        while not g.over:
            moves = g.legal_moves()
            i, kind, ctx = g.pending
            m = agents[i].choose(g, moves)
            if i == me and len(moves) > 1:
                r = look.coach(g, moves, m)
                if r is not None:
                    seen[kind] += 1
                    sc, best, bsc, _all = r
                    if bsc - sc >= 1.0:
                        v = verify.scores(g, moves, [m, best])
                        if v[best] - v[m] >= 1.0:
                            key = (kind, train.pattern(g, kind, m), train.pattern(g, kind, best))
                            shapes[key] += 1
                            ex = examples.setdefault(key, [])
                            if len(ex) < 4:
                                ex.append(f"T{g.turn} dmg {len(g.p[i].damage)}-{len(g.p[1 - i].damage)} hand {len(g.p[i].hand)}: "
                                          f"{train.describe(g, m)}  ->  {train.describe(g, best)}  (gap {v[best] - v[m]:.1f})")
            g.apply(m)
        print(f"  fight {k + 1}: {sum(shapes.values())} findings so far", flush=True)
    print(f"== coach on {spec}: {n} fights, decisions looked at {dict(seen)}")
    for key, c in shapes.most_common(25):
        print(f"{c:4d}  {key[0]}: chose [{key[1]}], better [{key[2]}]")
        for e in examples[key]:
            print("        " + e)


def write_rows():
    """ai_patches/deck_goldenknight_rows.lua: the card table rows (card_tags values) the shipped AI 6297 runs (plan.json)."""
    dk = decklists.load(DECK, cdb.load_db())
    assert not dk.problems, dk.problems
    path = train.PATCHES / "deck_goldenknight_rows.lua"
    path.write_text("-- Card table rows for Tristen's GoldenKnight deck (vgsim.gk_check --rows: super_decks.deck_fix, card_tags values)\n"
                    + super_decks.deck_fix(dk) + "\n", encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    if "--rows" in sys.argv:
        write_rows()
    elif "--ceiling" in sys.argv:
        a = [x for x in sys.argv[1:] if x != "--ceiling"]
        ceiling(int(a[0]), a[1] if len(a) > 1 else "look")
    elif "--coach" in sys.argv:
        a = [x for x in sys.argv[1:] if x != "--coach"]
        coach(int(a[0]), a[1] if len(a) > 1 else None)
    elif "--lists" in sys.argv:          # --lists [PER] [patches|none|-] [opponent] [path filter]
        a = [x for x in sys.argv[1:] if x != "--lists"]
        lists(int(a[0]) if a else 2, a[1] if len(a) > 1 and a[1] != "-" else None, a[2] if len(a) > 2 else "greedy",
              a[3] if len(a) > 3 else None)
    elif "--room" in sys.argv:           # --room FIGHTS WORKERS group[:horizon],group... (one process per group)
        import multiprocessing as mp
        a = [x for x in sys.argv[1:] if x != "--room"]
        out = cdb.WORK / "tools" / "vgsim" / "runs" / ("gk_room" + ("_" + TAG if TAG else ""))
        out.mkdir(parents=True, exist_ok=True)
        jobs = [(int(a[0]), x.split(":")[0], int((x.split(":") + ["0"])[1]), str(out / (x.replace(":", "_h") + ".jsonl")))
                for x in a[2].split(",")]
        with mp.Pool(int(a[1])) as pool:
            pool.map(_room_job, jobs)
    elif "--baseline" in sys.argv:       # the whole first look at one CPU: mirror 200, field 120, lists x2, coach 16
        main(200)
        field(120)
        lists(2)
        coach(16)
    elif "--field" in sys.argv:
        a = [x for x in sys.argv[1:] if x != "--field"]
        field(int(a[0]), a[1] if len(a) > 1 else None, a[2] if len(a) > 2 else "lua")
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 40, sys.argv[2] if len(sys.argv) > 2 else None)
