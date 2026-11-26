"""Each CPU deck's own AI file (mod_pipeline/own_ai.py, AI 6000 + recipe) must play as the shared file it replaces played for
that deck (plus only the deck's own trained changes): the same seeds, fight by fight (winner, turns, damage).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.check_own_ai [fights per deck]
"""
from __future__ import annotations

import json
import sys

from .train import OUT, run_jobs

sys.path.insert(0, str(OUT.parents[2] / "mod_pipeline"))


def old_spec(recipe):
    """What the deck played before: its shared file, and for Tristen (294) that file + his kept training (not installed)."""
    if recipe == 294:
        from .train_tristen import KEPT, kept_picks, spec_for
        return spec_for("kept", KEPT[0], kept_picks(), 1)
    return "lua"


def main(n=40, seed=11, jobs=12):
    import own_ai
    jl, pairs = [], []
    for recipe, (reg, _base) in sorted(own_ai.DECKS.items()):
        d = ("s" if reg == "standard" else "") + str(recipe)
        old, new = old_spec(recipe), f"lua:{own_ai.number(recipe)}"
        pairs.append((d, old, new))
        for p1 in (old, new):
            jl += [{"a": d, "b": d, "p1": p1, "p2": "greedy", "seed": seed, "k": k, "coach": False,
                    "coach_side": [False, False]} for k in range(n)]
    out = OUT / f"own_ai_check_{seed}"
    run_jobs(jl, out, jobs, label="own AI check")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = [f"# Own AI files vs the shared ones (seed {seed}, {n} fights per deck, CPU vs greedy, mirror)", "",
             "| deck | old | own file | same fights | old wins | own wins |", "|---|---|---|---|---|---|"]
    bad = 0
    for d, old, new in pairs:
        a = {r["k"]: r for r in rows if r["a"] == d and r["p1"] == old}
        b = {r["k"]: r for r in rows if r["a"] == d and r["p1"] == new}
        ks = [k for k in a if k in b]
        same = sum((a[k]["winner"], a[k]["turns"], a[k].get("damage")) == (b[k]["winner"], b[k]["turns"], b[k].get("damage"))
                   for k in ks)
        bad += same != len(ks) or not ks
        lines.append(f"| {d} | {old if old == 'lua' else 'lua + kept'} | {new} | {same} / {len(ks)} | "
                     f"{sum(a[k]['winner'] == 0 for k in ks)} | {sum(b[k]['winner'] == 0 for k in ks)} |")
    lines.append("")
    lines.append("All decks play the same." if not bad else f"{bad} deck(s) differ.")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 40)
