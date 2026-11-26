import json, sys, collections
from .train import OUT, run_jobs
from .train_tristen import DECK, KEPT, kept_picks, spec_for
def main(n=40, seed=13, jobs=12):
    opps = ["s101","s100","s43","s75","s104","s123","s85","s34"]
    base = spec_for("kept", KEPT[0], kept_picks(), seed)
    out = OUT / f"tristen_look_{seed}"
    jl = [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for o in opps for sp in ("look", base) for k in range(n)]
    run_jobs(jl, out, jobs, label="tristen look")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    tot = collections.Counter()
    for o in opps:
        a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == base}
        b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == "look"}
        ks = [k for k in a if k in b]
        w = (sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks))
        tot.update({"lua": w[0], "look": w[1], "n": len(ks)})
        print(o, "lua", w[0], "look", w[1], "of", len(ks))
    print("ALL", dict(tot))
if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
