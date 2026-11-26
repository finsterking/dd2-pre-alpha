"""Machineries Factory picks (#1 search, #2 call from drop) on top of kept + play_set_order. paired."""
import json, math, sys
from .train import OUT, run_jobs
from .train_rules import paired, ids_of
from .train_tristen import DECK, KEPT, kept_picks, spec_for

def main(n=300, seed=3, nc=100, seedc=7, jobs=12):
    mf = ids_of("D-BT11/047")[0]
    base = spec_for("kept", KEPT[0], kept_picks(), seed).replace("lua@", "lua:99@") + "+play_set_order"
    pk = dict(kept_picks()); pk[mf] = {1: "best", 2: "best"}
    new = spec_for("kept_mf", KEPT[0], pk, seed).replace("lua@", "lua:99@") + "+play_set_order"
    out = OUT / f"tristen_mf_{seed}"
    opps = ["s34", "s248", "s249", "s295", "s43", "s75", "s104", "s123"]
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for sp in (base, new) for k in range(n)]
    jl += [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seedc, "k": k, "coach": False, "coach_side": [False, False]}
           for o in opps for sp in (base, new) for k in range(nc)]
    run_jobs(jl, out, jobs, label="tristen mf")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    nn, wa, wb, up, dn, z = paired([r for r in rows if r["b"] == DECK], DECK, base, new)
    print(f"mirror vs greedy ({nn}): {wa} -> {wb}  up {up} down {dn}  z {z:.2f}")
    tot = [0, 0, 0, 0]
    for o in opps:
        a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == base}
        b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == new}
        ks = [k for k in a if k in b]
        w = [sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks),
             sum(a[k]["winner"] != 0 and b[k]["winner"] == 0 for k in ks), sum(a[k]["winner"] == 0 and b[k]["winner"] != 0 for k in ks)]
        tot = [x + y for x, y in zip(tot, w)]
        print(o, w)
    print("all CPUs", tot, "z %.2f" % ((tot[2] - tot[3]) / math.sqrt(max(1, tot[2] + tot[3]))))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
