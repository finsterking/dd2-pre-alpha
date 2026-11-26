"""Bug hunt with the real Lua AIs over the Super mod's deck lists (2026-11-15).

super_check plays the Super pool greedy vs greedy; this plays each list of vgsim's Super deck pool (super_decks.py: 3,752
lists in our card ids, AI 0099 + deck_fix) once with the Lua AI on P1 against greedy, and groups what went wrong:
  - vgsim crashes (a Python traceback: an engine bug on some card),
  - AI hook errors (the Lua raised; in game that decision falls back the same way),
  - fallbacks (the AI answered something vgsim had no legal move for) and forced "took nothing" picks.
Each group lists how many fights hit it and a few decks + messages, so one card's bug shows up once, not per fight.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.ai_hunt [--reg vintage|standard|all] [--limit N] [-j 6] [--seed 41]
        -> runs/train/ai_hunt_<seed>/report.md
"""
from __future__ import annotations

import argparse
import collections
import json
import re

from . import carddb as cdb
from .train import OUT, load, run_jobs


def norm(msg):
    """A message without the numbers that differ per fight (ids, uids, powers), so equal bugs group."""
    return re.sub(r"(?<![/\w])\d{3,}\b", "N", str(msg))[:220]      # card codes (BT01/001) stay


def report(rows, out):
    crash, groups = collections.defaultdict(list), {k: collections.defaultdict(list) for k in
                                                     ("errors", "fallback", "took_nothing")}
    for r in rows:
        if "error" in r:
            last = [x for x in r["error"].strip().splitlines() if x.strip()][-1]
            where = [x.strip() for x in r["error"].splitlines() if x.strip().startswith("File ")][-1:]
            crash[norm(last + " @ " + (where[0] if where else ""))].append(r["a"])
            continue
        lua = r["lua"][0] or {}
        for kind in groups:
            samples = (lua.get("samples") or {}).get(kind, {})
            for key in lua.get(kind, {}):
                for s in samples.get(key, [""])[:1]:
                    if kind == "took_nothing":                 # "CODE#idx: candidates": one group per ability
                        s = s.split(":", 1)[0]
                    groups[kind][norm(f"{key}: {s}")].append(r["a"])
    n = len(rows)
    lines = [f"# AI bug hunt over the Super deck pool ({n} fights, Lua AI on P1 vs greedy)", ""]

    def table(title, d):
        lines.extend([f"## {title}: {len(d)} kinds, {sum(len(v) for v in d.values())} fights", "",
                      "| fights | what | decks (first 3) |", "|---|---|---|"])
        for k, v in sorted(d.items(), key=lambda kv: -len(kv[1]))[:60]:
            lines.append(f"| {len(v)} | {k.replace('|', '/')} | {', '.join(v[:3])} |")
        lines.append("")
    table("vgsim crashes", crash)
    table("AI hook errors", groups["errors"])
    table("fallbacks", groups["fallback"])
    table("forced picks that took nothing", groups["took_nothing"])
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"fights": n, "crash": {k: len(v) for k, v in crash.items()},
                                                  **{k: {kk: len(vv) for kk, vv in d.items()} for k, d in groups.items()}},
                                                 indent=1), encoding="utf-8")
    print("\n".join(lines[:80]))


def main(argv=None):
    from . import super_decks
    ap = argparse.ArgumentParser()
    ap.add_argument("--reg", choices=("vintage", "standard", "all"), default="all")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("-j", "--jobs", type=int, default=6)
    ap.add_argument("--seed", type=int, default=41)
    a = ap.parse_args(argv)
    reg = {"vintage": cdb.VINTAGE, "standard": cdb.STANDARD, "all": None}[a.reg]
    decks = super_decks.ids(reg)
    if a.limit:
        decks = decks[:a.limit]
    out = OUT / f"ai_hunt_{a.seed}"
    jobs = [{"a": d, "b": d, "p1": "lua", "p2": "greedy", "seed": a.seed, "k": 0, "coach": False,
             "coach_side": [False, False]} for d in decks]
    run_jobs(jobs, out, a.jobs, label="ai hunt")
    report(load(out), out)


if __name__ == "__main__":
    main()
