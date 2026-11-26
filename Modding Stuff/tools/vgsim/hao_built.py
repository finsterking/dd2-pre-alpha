"""Hao: the BUILT own AI 6295 (plain `lua` for s295) mirror vs greedy, seed 5 -- must equal the kept-rule run (252 / 300)."""
import json
from .train import OUT, run_jobs

def main():
    out = OUT / "hao_built_5"
    run_jobs([{"a": "s295", "b": "s295", "p1": "lua:6295", "p2": "greedy", "seed": 5, "k": k, "coach": False,
               "coach_side": [False, False]} for k in range(300)], out, 12, label="built")
    rows = [json.loads(x) for x in open(out / "fights.jsonl", encoding="utf-8")]
    print("built AI 6295 wins", sum(r["winner"] == 0 for r in rows), "/", len(rows))

if __name__ == "__main__":
    main()
