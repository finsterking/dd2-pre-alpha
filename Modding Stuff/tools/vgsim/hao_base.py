"""Hao (s295, Shojodoji, AI 6295 = AI 0099 standard block + plan) baseline: CPU AI / greedy / look-ahead on his deck.
python -E -X utf8 -m vgsim.hao_base [n] [seed]  -> runs/train/hao_base_<seed>/results.md"""
import json, sys
from .train import OUT, run_jobs
D = "s295"
OPPS = ["s34", "s248", "s249", "s294", "s43", "s75", "s123", "s85"]

def main(n=200, seed=3, jobs=12):
    out = OUT / f"hao_base_{seed}"
    jl = [{"a": D, "b": D, "p1": p, "p2": "greedy", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
          for p in ("lua", "greedy", "look") for k in range(n if p != "look" else n // 3)]
    m = max(20, n // 5)
    jl += [{"a": D, "b": o, "p1": p, "p2": "lua", "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}
           for o in OPPS for p in ("lua", "look") for k in range(m if p == "lua" else m // 2)]
    run_jobs(jl, out, jobs, label="hao base")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = ["| opponent | p1 | wins |", "|---|---|---|"]
    for o in ["greedy"] + OPPS:
        for p in ("lua", "greedy", "look"):
            r = [x for x in rows if x["p1"] == p and ((o == "greedy" and x["p2"] == "greedy") or (x["b"] == o and x["p2"] == "lua"))]
            if r:
                lines.append(f"| {o} | {p} | {sum(x['winner']==0 for x in r)} / {len(r)} ({100*sum(x['winner']==0 for x in r)/len(r):.0f} %) |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
