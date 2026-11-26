"""Hao: kept change vs base on a second seed (mirror vs greedy) and vs 8 standard CPU decks (both sides CPU AI), paired.
python -E -X utf8 -m vgsim.hao_confirm [n] [seed] [vs_n]"""
import json, math, sys
from .train import OUT, run_jobs
from .train_hao import spec_for, DECK
from .hao_base import OPPS
from .train_rules import paired

def main(n=300, seed=5, m=100, jobs=12):
    new = spec_for("never", [("no", "DZ-BT03/001", 2)], seed)
    out = OUT / f"hao_confirm_{seed}"
    jl = [{"a": DECK, "b": DECK, "p1": p, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for p in ("lua", new) for k in range(n)]
    jl += [{"a": DECK, "b": o, "p1": p, "p2": "lua", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
           for o in OPPS for p in ("lua", new) for k in range(m)]
    run_jobs(jl, out, jobs, label="hao confirm")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    mir = [r for r in rows if r["b"] == DECK]
    print("mirror vs greedy", paired(mir, DECK, "lua", new))
    tot = [0, 0, 0, 0]
    for o in OPPS:
        a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == "lua"}
        b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == new}
        ks = [k for k in a if k in b]
        w = [sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks)]
        print(o, w, len(ks))
        tot = [tot[0] + w[0], tot[1] + w[1], tot[2] + sum(a[k]["winner"] != 0 and b[k]["winner"] == 0 for k in ks),
               tot[3] + sum(a[k]["winner"] == 0 and b[k]["winner"] != 0 for k in ks)]
    print("vs CPUs base, new, up, down:", tot, "z", (tot[2] - tot[3]) / math.sqrt(max(1, tot[2] + tot[3])))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
