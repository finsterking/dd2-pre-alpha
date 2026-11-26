"""Tristen: the kept training with and without one or more ai_patches (paired).
python -E -X utf8 -m vgsim.tristen_patch PATCH[+PATCH] [n mirror] [seed] [n per CPU] [seed]"""
import json, math, sys
from .train import OUT, run_jobs
from .train_rules import paired
from .train_tristen import DECK, KEPT, kept_picks, spec_for

def main(patch, n=300, seed=3, nc=150, seedc=7, jobs=12):
    base = spec_for("kept", KEPT[0], kept_picks(), seed)
    new = base + "+" + patch
    out = OUT / f"tristen_patch_{patch.replace('+', '_')}_{seed}"
    opps = ["s34", "s248", "s249", "s295", "s43", "s75", "s104", "s123"]
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for sp in (base, new) for k in range(n)]
    jl += [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seedc, "k": k, "coach": False, "coach_side": [False, False]}
           for o in opps for sp in (base, new) for k in range(nc)]
    run_jobs(jl, out, jobs, label=f"tristen {patch}")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = [f"# Tristen kept training +/- {patch}", "", "| opponent | kept wins | + patch | lost->won | won->lost | z |", "|---|---|---|---|---|---|"]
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
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main(sys.argv[1], *(int(x) for x in sys.argv[2:]))
