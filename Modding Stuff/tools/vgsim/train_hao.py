"""Training for Hao's standard CPU deck (recipe 295 Shojodoji; own AI 6295 = AI 0099 standard block). Same method as
train_tristen: candidate rules played on his deck (mirror, CPU vs greedy), same seeds as the base, paired sign test.

    python -E -X utf8 -m vgsim.train_hao [n] [seed]     -> runs/train/hao_<seed>/results.md
"""
from __future__ import annotations
import json, sys
from .train import OUT, run_jobs
from .train_rules import EXP, candidates_from, paired, rules_lua

DECK = "s295"


def spec_for(name, rules, seed, base="lua"):
    if not rules:
        return base
    (EXP / f"h295_s{seed}_{name}_rules.lua").write_text(rules_lua(rules), encoding="utf-8")
    return f"{base}@_exp/h295_s{seed}_{name}_rules+ability_rules"


def run(n=300, seed=3, jobs=12, specs=None, mine_from=("hao_base_3",), tag="", base="lua"):
    EXP.mkdir(parents=True, exist_ok=True)
    if specs is None:
        c = candidates_from(list(mine_from), p1=lambda a: "lua", min_offers=30)
        specs = {f"{k}_{code.replace('/', '_')}_{i}": [(k, code, i)] for d, k, code, i in c if d == DECK}
        print(len(specs), "candidates:", list(specs))
    out = OUT / f"hao{tag}_{seed}"
    cands = {nm: spec_for(nm, r, seed, base) for nm, r in specs.items()}
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False,
           "coach_side": [False, False]} for sp in [base] + list(cands.values()) for k in range(n)]
    run_jobs(jl, out, jobs, label="hao")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    res = []
    for nm, sp in cands.items():
        nn, wa, wb, up, dn, z = paired(rows, DECK, base, sp)
        res.append((nm, nn, wa, wb, up, dn, round(z, 2)))
    lines = [f"# Hao (s295) candidates, seed {seed}, {n} fights each, CPU vs greedy (mirror)", "",
             "| change | n | base wins | with | lost->won | won->lost | z |", "|---|---|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: -r[-1]):
        lines.append("| " + " | ".join(map(str, r)) + " |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return res


if __name__ == "__main__":
    run(n=int(sys.argv[1]) if len(sys.argv) > 1 else 300, seed=int(sys.argv[2]) if len(sys.argv) > 2 else 3)
