"""Check-mode fights for G-TD06 (mods/vintage_g_td06, not installed): vgsim's hunt probe over the three printed trial decks
(sets/g_td06_rallying_call_of_the_interspectral_dragon/decks) and the generated decks that hold every G-TD06 card (hunt.generate, gen_vintage_g_td06_*), mirror
fights, greedy players, the whole state validated after every move. Results: Modding Stuff/output/vgsim/g_td06_rallying_call_of_the_interspectral_dragon_vgsim/hunt/<deck>.json
(resumable). Needs VGSIM_EXTRA_MODS=vintage_g_td06.

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_g_td06 python -E -X utf8 ../sets/g_td06_rallying_call_of_the_interspectral_dragon/_data/vgsim_fights.py [-n 200] [-j 6] [--only REGEX]
    [--legion]          players = greedy that always performs Legion when the ACT is offered (vgsim's greedy player
                        never uses an ACT, so no Legion happened in the plain pass) -> output/vgsim/g_td06_rallying_call_of_the_interspectral_dragon_vgsim/hunt_legion/
    [--eager KEY ...]   one more pass per ability 'cid#idx': the Legion player that also always uses / pays for that
                        ability -> output/vgsim/g_td06_rallying_call_of_the_interspectral_dragon_vgsim/eager.json
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import carddb as cdb, decklists, hunt  # noqa: E402

OUT = WORK / "output" / "vgsim" / "g_td06_rallying_call_of_the_interspectral_dragon_vgsim" / "hunt"
DECKS = WORK / "sets" / "g_td06_rallying_call_of_the_interspectral_dragon" / "decks"


def legion_player(target=None):
    from vgsim.players import CuriousPlayer as GreedyPlayer    # greedy + every other ACT once per fight (2026-11-09)

    class LegionPlayer(GreedyPlayer):
        """Greedy + always Legion (an ACT whose row has action 441) + (eager) always the target ability."""
        name = "legion"

        def choose(self, g, moves):
            _i, kind, ctx = g.pending
            f = ctx.get("frame") if isinstance(ctx, dict) else None
            if target and f is not None and (f.cid, f.ab.index) == target and kind == "ab_use" and ("yes",) in moves:
                return ("yes",)
            for m in moves:
                if m[0] == "act" and len(m) >= 4:
                    if target and (m[2], m[3]) == target:
                        return m
                    a = g.ability_of(m[2], m[3])
                    if a is not None and any(e.get("action") == 441 for st in a.st for e in st.get("effects", [])):
                        return m
            return super().choose(g, moves)

    return LegionPlayer


def run_job(job):
    """Worker: hunt.run_deck's loop with LegionPlayer agents."""
    did, deck, n, seed, target = job
    import collections
    import traceback
    from vgsim.engine import Game
    db = cdb.load_db()
    P = legion_player(target)
    probe = hunt.Probe(db)
    crashes, wins, legions = [], collections.Counter(), 0
    t0 = time.time()
    for k in range(n):
        s = seed * 100003 + k
        probe.game = (k, s, k % 2)
        g = Game(db, deck, deck, seed=s, first=k % 2, log=False)
        g.probe = probe
        agents = [P(s * 2 + 1), P(s * 2 + 2)]
        try:
            while not g.over:
                g.apply(agents[g.decider].choose(g, g.legal_moves()))
                g.validate()
            wins[g.winner] += 1
            legions += sum(1 for pl in g.p if pl.legion)
        except Exception as ex:                           # noqa: BLE001
            crashes.append({"game": k, "seed": s, "first": k % 2, "turn": g.turn, "error": f"{type(ex).__name__}: {ex}",
                            "where": traceback.format_exc().strip().splitlines()[-3:],
                            "last_ability": f"{probe.last[0][0]}#{probe.last[0][1]}" if probe.last else None})
    return {"deck": did, "name": deck.name, "n": n, "seed": seed, "secs": round(time.time() - t0, 1), "target": target,
            "wins": {str(k): v for k, v in wins.items()}, "crashes": crashes, "legions_at_end": legions,
            "unknown": {}, "probe": probe.dump(), "cards": sorted(set(deck.main) | {deck.starter} | set(deck.ride))}


def decks(db):
    out = [(f"set_{p.stem}", decklists.load(p, db, cdb.VINTAGE)) for p in sorted(DECKS.glob("*.txt"))]
    gen, _unc = hunt.generate(db)
    out += [(did, d) for did, d, _cov in gen if did.startswith("gen_vintage_g_td06_")]
    return [(did, d) for did, d in out if not d.problems]


def main():
    assert "vintage_g_td06" in os.environ.get("VGSIM_EXTRA_MODS", "")
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=200)
    ap.add_argument("-j", type=int, default=6)
    ap.add_argument("--seed", type=int, default=16)
    ap.add_argument("--only")
    ap.add_argument("--legion", action="store_true")
    ap.add_argument("--eager", nargs="+")
    a = ap.parse_args()
    db = cdb.load_db()
    if a.eager:
        return eager(db, a)
    out = OUT.parent / "hunt_legion" if a.legion else OUT
    todo = [(did, d) for did, d in decks(db) if not a.only or re.search(a.only, did)]
    out.mkdir(parents=True, exist_ok=True)
    todo = [(did, d) for did, d in todo if not (out / f"{did}.json").exists()
            or json.loads((out / f"{did}.json").read_text(encoding="utf-8")).get("n") != a.n]
    print(f"{len(todo)} decks to play, {a.n} fights each", flush=True)
    t0 = time.time()
    with ProcessPoolExecutor(a.j) as ex:
        futs = {(ex.submit(run_job, (did, d, a.n, a.seed, None)) if a.legion else
                 ex.submit(hunt.run_deck, (did, d, a.n, a.seed, True))): did for did, d in todo}
        for k, fut in enumerate(as_completed(futs), 1):
            did = futs[fut]
            try:
                res = fut.result()
            except Exception as e:                       # noqa: BLE001
                res = {"deck": did, "n": a.n, "fatal": f"{type(e).__name__}: {e}"}
            (out / f"{did}.json").write_text(json.dumps(res), encoding="utf-8")
            print(f"  {k}/{len(todo)} {did}: {len(res.get('crashes', []))} crashes, wins {res.get('wins')}, "
                  f"{res.get('secs')} s", flush=True)
    print(f"done in {time.time() - t0:.0f} s")


def eager(db, a):
    """Each key in a deck that holds the card (set decks first), LegionPlayer with that target -> eager.json."""
    all_d = decks(db)
    path = OUT.parent / "eager.json"
    res = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    jobs = []
    for key in a.eager:
        cid, idx = (int(x) for x in key.split("#"))
        holder = next(((did, d) for did, d in all_d if cid in set(d.main) | {d.starter}), None)
        if holder:
            jobs.append((holder[0], holder[1], a.n, a.seed, (cid, idx)))
    print(f"eager: {len(jobs)} abilities, {a.n} fights each", flush=True)
    with ProcessPoolExecutor(a.j) as ex:
        for fut in as_completed([ex.submit(run_job, j) for j in jobs]):
            r = fut.result()
            key = f"{r['target'][0]}#{r['target'][1]}"
            res[key] = {"deck": r["deck"], "n": r["n"], "c": r["probe"]["c"].get(key, {}), "why": r["probe"]["why"].get(key, {}),
                        "crashes": r["crashes"], "legions_at_end": r["legions_at_end"]}
    path.write_text(json.dumps(res, indent=1), encoding="utf-8")
    for key, r in sorted(res.items()):
        print(f"  {key} {db['cards'][int(key.split('#')[0])].code}: {r['c']} | why {dict(list(r['why'].items())[:3])} | crashes {len(r['crashes'])}")


if __name__ == "__main__":
    main()
