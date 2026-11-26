"""Share what one deck learned with the others (user 2026-11-18: "all of you should be working together and building on each
other"). Each general patch a learn run kept on some deck is tried on every other own-AI deck that does not have it yet:
paired seeds, mirror vs greedy (n) + vs every vintage CPU deck (m each, both sides the CPU AI; vintage decks only).
Keep = mirror z >= 0 and vs-CPU z >= 0 and their sum >= 2 (the guard_more lesson: greedy-only gains can lose vs CPUs).

    python -E -X utf8 -m vgsim.cross_patches [n] [m]   -> runs/train/cross_<seed>/results.md
"""
from __future__ import annotations
import json, math, sys
from .train import OUT, run_jobs, cpu_recipes
from .train_rules import paired

PLAN = OUT.parents[1] / "ai_patches" / "plan.json"
DECKS = ["720", "721", "173", "292", "296", "691", "290", "291", "170", "293", "s294", "s295", "s248", "s249", "s247"]
PATCHES = ["guard_enough5", "no_reride3", "call_front"]     # the general ones learn kept on some deck
BASE = ""      # a patch under both sides of the test (both the base and the patched side)


def has(plan, d, p):
    reg = "standard" if d.startswith("s") else "vintage"
    return p in plan[reg].get("files", {}).get(str(6000 + int(d.lstrip("s"))), [])


def job(a, b, p1, p2, seed, k):
    return {"a": a, "b": b, "p1": p1, "p2": p2, "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}


def z(u, d):
    return (u - d) / math.sqrt(u + d) if u + d else 0.0


def main(n=100, m=4, seed=91, jobs=4):
    plan = json.loads(PLAN.read_text(encoding="utf-8"))
    pairs = [(d, p) for p in PATCHES for d in DECKS if not has(plan, d, p)]
    vin = [str(r) for r in cpu_recipes()]
    jl = []
    base, with_ = (f"lua@{BASE}", lambda p: f"lua@{p}+{BASE}") if BASE else ("lua", lambda p: f"lua@{p}")
    for d, spec in [(d, base) for d in dict.fromkeys(d for d, _ in pairs)] + [(d, with_(p)) for d, p in pairs]:
        opps = [] if d.startswith("s") else [o for o in vin if o != d]
        jl += [job(d, d, spec, "greedy", seed, k) for k in range(n)]
        jl += [job(d, o, spec, "lua", seed, k) for o in opps for k in range(m)]
    out = OUT / f"cross_{seed}" if not BASE else OUT / f"cross_{BASE}_{seed}"
    run_jobs(jl, out, jobs, label="cross patches")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = [f"# General patches shared across our decks, seed {seed}: mirror vs greedy {n}, vs vintage CPUs {m} each", "",
             "| deck | patch | mirror base | with | z | vs CPUs base | with | z | keep |", "|---|---|---|---|---|---|---|---|---|"]
    keep = []
    for d, p in pairs:
        sp = with_(p)
        nn, wa, wb, up, dn, z1 = paired([r for r in rows if r["a"] == d and r["b"] == d], d, base, sp)
        a = {(r["b"], r["k"]): r["winner"] == 0 for r in rows if r["a"] == d and r["b"] != d and r["p1"] == base}
        b = {(r["b"], r["k"]): r["winner"] == 0 for r in rows if r["a"] == d and r["b"] != d and r["p1"] == sp}
        ks = [k for k in a if k in b]
        z2 = z(sum(b[k] and not a[k] for k in ks), sum(a[k] and not b[k] for k in ks))
        ok = z1 >= 0 and z2 >= 0 and z1 + z2 >= 2
        keep += [(d, p)] if ok else []
        lines.append(f"| {d} | {p} | {wa}/{nn} | {wb} | {z1:.2f} | {sum(a[k] for k in ks)}/{len(ks)} | "
                     f"{sum(b[k] for k in ks)} | {z2:.2f} | {'yes' if ok else ''} |")
    lines += ["", "Kept: " + (", ".join(f"{d} {p}" for d, p in keep) or "none")]
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "keep.json").write_text(json.dumps(keep) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(*[int(x) for x in sys.argv[1:]])
