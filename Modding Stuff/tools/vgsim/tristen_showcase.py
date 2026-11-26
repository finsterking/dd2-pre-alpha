"""Tristen's best fights with the trained standard AI, as fight viewer pages (for the phone page in output/).

From runs/train/tristen_vs_cpu_7 (the kept change vs the other standard CPU decks, both sides the CPU AI): per opponent,
the fights the trained AI won and the installed AI lost on the same seed, replayed with the trace; the one that shows
the trained play best (an attach and an attached unit brought back) and ends closest is kept.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.tristen_showcase [out folder]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import carddb as cdb
from .engine import Game
from .train import OUT, deck, make_player
from .viewer import write_viewer

RUN = OUT / "tristen_vs_cpu_7"
NAMES = {"s34": "Rorowa", "s248": "Greedon Masques", "s249": "Alestiel", "s295": "Shojodoji"}


def replay(job, trace=True):
    a, b = deck(job["a"]), deck(job["b"])
    s = job["seed"] * 100003 + job["k"]
    agents = [make_player(job["p1"], s * 2 + 1, a), make_player(job["p2"], s * 2 + 2, b)]
    g = Game(cdb.load_db(), a, b, seed=s, first=job["k"] % 2, log=True, trace=trace)
    while not g.over:
        moves = g.legal_moves()
        i = g.pending[0]
        g.apply(agents[i].choose(g, moves))
    return g, a, b


def pick(rows, opp, tries=8):
    base = {r["k"]: r for r in rows if r["b"] == opp and r["p1"] == "lua"}
    new = {r["k"]: r for r in rows if r["b"] == opp and r["p1"] != "lua"}
    flips = [k for k in sorted(new) if k in base and new[k]["winner"] == 0 and base[k]["winner"] != 0]
    best = None
    for k in flips[:tries]:
        r = new[k]
        job = {"a": r["a"], "b": r["b"], "p1": r["p1"], "p2": r["p2"], "seed": 7, "k": k}
        g, _a, _b = replay(job, trace=False)
        if g.winner != 0:                                   # the replay must be the same fight
            continue
        log = "\n".join(g.log_lines)
        att, back = log.count(" is attached to "), log.count("is no longer attached: to") - log.count("as {REST}")
        score = (att > 0) * 4 + (back > 0) * 4 + len(g.p[0].damage) + g.turn / 10
        if best is None or score > best[0]:
            best = (score, job, att, back, len(g.p[0].damage), g.turn)
    return best


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = [json.loads(x) for x in (RUN / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    from .art import Art
    art = Art(cdb.load_db())
    games = []
    for n, opp in enumerate(NAMES, 1):
        best = pick(rows, opp)
        if best is None:
            continue
        _s, job, att, back, dmg, turns = best
        g, a, b = replay(job, trace=True)
        write_viewer(g, a, b, out, n, art=art)
        games.append({"n": n, "file": f"view_{n:04d}.html", "opponent": NAMES[opp], "opp_deck": b.name,
                      "turns": g.turn, "damage": [len(g.p[0].damage), len(g.p[1].damage)], "attached": att,
                      "brought_back": back, "first": "Tristen" if g.first == 0 else NAMES[opp], "seed": job["seed"],
                      "k": job["k"], "reason": g.end_reason})
        print(games[-1])
    (out / "games.json").write_text(json.dumps(games, indent=1), encoding="utf-8")
    return games


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "work" / "tristen_showcase")
