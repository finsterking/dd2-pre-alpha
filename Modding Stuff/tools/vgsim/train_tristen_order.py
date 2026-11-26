"""Tristen: the kept training with and without play_set_order (paired). python -E -X utf8 -m vgsim.train_tristen_order"""
import json, math, sys
from .train import OUT, run_jobs
from .train_rules import paired
from .train_tristen import DECK, KEPT, kept_picks, spec_for

def main(n=300, seed=3, jobs=12, nc=150, seedc=7):
    base = spec_for("kept", KEPT[0], kept_picks(), seed)
    new = base + "+play_set_order"
    out = OUT / f"tristen_order_{seed}"
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False,
           "coach_side": [False, False]} for sp in (base, new) for k in range(n)]
    opps = ["s34", "s248", "s249", "s295"]
    jl += [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seedc, "k": k, "coach": False,
            "coach_side": [False, False]} for o in opps for sp in (base, new) for k in range(nc)]
    run_jobs(jl, out, jobs, label="tristen order")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = ["# Tristen kept training +/- play_set_order", "", "| opponent | kept wins | + set order | lost->won | won->lost | z |", "|---|---|---|---|---|---|"]
    nn, wa, wb, up, dn, z = paired([r for r in rows if r["b"] == DECK], DECK, base, new)
    lines.append(f"| mirror vs greedy ({nn}) | {wa} | {wb} | {up} | {dn} | {z:.2f} |")
    tot = [0, 0, 0, 0]
    for o in opps:
        a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == base}
        b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == new}
        ks = [k for k in a if k in b]
        w = [sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks),
             sum(a[k]["winner"] != 0 and b[k]["winner"] == 0 for k in ks), sum(a[k]["winner"] == 0 and b[k]["winner"] != 0 for k in ks)]
        tot = [x + y for x, y in zip(tot, w)]
        lines.append(f"| {o} ({len(ks)}) | {w[0]} | {w[1]} | {w[2]} | {w[3]} | |")
    z2 = (tot[2] - tot[3]) / math.sqrt(max(1, tot[2] + tot[3]))
    lines.append(f"| all CPUs | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} | {z2:.2f} |")
    # did the order get played?
    import collections
    c = collections.Counter()
    for r in rows:
        if r["p1"] == new:
            c["fights"] += 1; c["orders"] += r["rec"][0]["c"].get("orders", 0); c["order not played"] += r["rec"][0]["c"].get("order not played", 0)
            for k, v in r["rec"][0].get("acts_used", {}).items():
                if "Machineries" in k: c[k] += v
    lines += ["", f"with the patch: {c}"]
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
