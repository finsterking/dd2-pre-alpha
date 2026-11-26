"""Armed Arms front-row patches (paired). python -E -X utf8 -m vgsim.tristen_armed [n seed nc seedc jobs]"""
import json, math, sys
from .train import OUT, run_jobs
from .train_rules import paired, ids_of
from .train_tristen import DECK, KEPT, kept_picks, spec_for

def main(n=300, seed=3, nc=100, seedc=7, jobs=12):
    mf = ids_of("D-BT11/047")[0]
    pk = dict(kept_picks()); pk[mf] = {1: "best", 2: "best"}
    base = spec_for("kept_mf", KEPT[0], pk, seed).replace("lua@", "lua:99@") + "+play_set_order"
    variants = {"back_only": base + "+unequip_front+attach_back", "back_first": base + "+unequip_front+attach_back_f100"}
    out = OUT / f"tristen_armed_{seed}"
    opps = ["s34", "s248", "s249", "s295", "s43", "s75", "s104", "s123"]
    specs = [base] + list(variants.values())
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for sp in specs for k in range(n)]
    jl += [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seedc, "k": k, "coach": False, "coach_side": [False, False]}
           for o in opps for sp in specs for k in range(nc)]
    run_jobs(jl, out, jobs, label="tristen armed")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    for name, new in variants.items():
        nn, wa, wb, up, dn, z = paired([r for r in rows if r["b"] == DECK], DECK, base, new)
        tot = [0, 0, 0, 0]
        for o in opps:
            a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == base}
            b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == new}
            ks = [k for k in a if k in b]
            w = [sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks),
                 sum(a[k]["winner"] != 0 and b[k]["winner"] == 0 for k in ks), sum(a[k]["winner"] == 0 and b[k]["winner"] != 0 for k in ks)]
            tot = [x + y for x, y in zip(tot, w)]
        print(f"{name}: mirror {nn}: {wa} -> {wb} (up {up} down {dn} z {z:.2f}) | 8 CPUs: {tot[0]} -> {tot[1]} up {tot[2]} down {tot[3]} z {(tot[2]-tot[3])/math.sqrt(max(1,tot[2]+tot[3])):.2f}")

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
