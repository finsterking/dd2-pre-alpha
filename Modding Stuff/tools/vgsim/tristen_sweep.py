"""Tristen (s294, kept training +/- play_set_order) against every standard CPU deck, both sides the CPU AI.
python -E -X utf8 -m vgsim.tristen_sweep [n] [seed]  -> runs/train/tristen_sweep_<seed>/results.md"""
import json, sys
from . import carddb as cdb
from .train import OUT, run_jobs, deck
from .train_tristen import DECK, KEPT, kept_picks, spec_for

def main(n=40, seed=13, jobs=12):
    db = cdb.load_db()
    opps = [f"s{rid}" for rid in sorted(db["recipes"][cdb.STANDARD]) if rid != 294 and deck(f"s{rid}").ai_file]
    base = spec_for("kept", KEPT[0], kept_picks(), seed)
    out = OUT / f"tristen_sweep_{seed}"
    jl = [{"a": DECK, "b": o, "p1": sp, "p2": "lua", "seed": seed, "k": k, "coach": False,
           "coach_side": [False, False]} for o in opps for sp in (base,) for k in range(n)]
    run_jobs(jl, out, jobs, label="tristen sweep")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    res = []
    for o in opps:
        r = [x for x in rows if x["b"] == o]
        if r:
            res.append((sum(x["winner"] == 0 for x in r) / len(r), o, len(r), deck(o).name if False else ""))
    lines = ["| opponent | Tristen wins |", "|---|---|"]
    for w, o, k, _ in sorted(res):
        lines.append(f"| {o} {deck(o).name} | {w*100:.0f} % of {k} |")
    tot = sum(x["winner"] == 0 for x in rows) / len(rows)
    lines.append(f"| **all {len(opps)} decks** | **{tot*100:.1f} %** |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))

if __name__ == "__main__":
    main(*(int(x) for x in sys.argv[1:]))
