"""Hao round 2: conditional Cloudwater AUTO (hao_auto.lua with bind >= 1 / 2 / 3) vs plain `no` and the base.
python -E -X utf8 -m vgsim.train_hao2 [n] [seed]"""
import sys
from .train_hao import run, EXP

def main(n=300, seed=3):
    specs = {}
    for k in (1, 2, 3):
        (EXP / f"h295_bind{k}.lua").write_text(f"VGFIX_HAO_BIND = {k}\n", encoding="utf-8")
    from .train_rules import rules_lua
    import vgsim.train_hao as th
    cands = {f"bind{k}": f"lua@_exp/h295_bind{k}+hao_auto" for k in (1, 2, 3)}
    cands["never"] = th.spec_for("never", [("no", "DZ-BT03/001", 2)], seed)
    from .train import OUT, run_jobs
    from .train_rules import paired
    import json
    out = OUT / f"hao_r2_{seed}"
    jl = [{"a": "s295", "b": "s295", "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for sp in ["lua"] + list(cands.values()) for k in range(n)]
    run_jobs(jl, out, 12, label="hao r2")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    for nm, sp in cands.items():
        print(nm, paired(rows, "s295", "lua", sp))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
