"""Our CPU AI with and without the Super mod's AI layer (super_ai.py), paired on the same seeds (2026-11-15).

Every vintage CPU deck plays as P1 twice per seed: `lua` (its own AI file, what vgsim reads now) and `lua+superall`
(the same file + the Super chunk with its gate open, AiFixGate=0; as shipped the gate keeps it off on a CPU's own deck).
  greedy: vs greedy on the same deck;  cpu: vs --per other vintage CPU decks playing their own `lua`.
Paired sign test as train_rules.paired: z = (lost->won - won->lost) / sqrt(both). Nothing is installed.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.super_compare [-n 40] [--per 4] [-j 6] [--seed 21]   -> runs/train/super_compare_<seed>/report.md
    ... --base lua+superall --new lua+superall~atk,lua+superall~plan   leave-one-out of their switch areas (same folder:
        fights already played on these seeds are reused) -> report_<base>.md
"""
from __future__ import annotations

import argparse
import collections
import json
import random

from . import carddb as cdb
from .train import OUT, cpu_recipes, load, run_jobs
from .train_rules import paired

BASE, NEW = "lua", "lua+superall"
BLUNDERS = ("attack below the target's power", "lethal hit taken (no shield)", "over-guard >= 10000",
            "main ended with empty circles + callable units")


def jobs_for(decks, n, per, seed, specs=(BASE, NEW)):
    rng = random.Random(seed)
    pool = cpu_recipes(cdb.VINTAGE)                  # opponents: every vintage CPU deck
    out = []
    for d in decks:
        opps = rng.sample([x for x in pool if x != d], per)
        for p1 in specs:
            out += [{"a": d, "b": d, "p1": p1, "p2": "greedy", "seed": seed, "k": k, "coach": False,
                     "coach_side": [False, False], "set": "greedy"} for k in range(n)]
            out += [{"a": d, "b": o, "p1": p1, "p2": BASE, "seed": seed, "k": 1000 + j * n + k, "coach": False,
                     "coach_side": [False, False], "set": "cpu"} for j, o in enumerate(opps) for k in range(n // per)]
    return out


def ablation(rows, decks, out, base, news):
    """One line per variant: paired totals vs base, vs greedy and vs CPU decks (positive z = the variant wins more)."""
    lines = [f"# Variants vs `{base}` (paired, same seeds; wins are P1's)", "",
             "| variant | set | fights | base wins | variant wins | lost->won | won->lost | z |", "|---|---|---|---|---|---|---|---|"]
    res = {}
    for new in news:
        for label, pick in (("greedy", lambda r: r["p2"] == "greedy"), ("cpu", lambda r: r["p2"] != "greedy")):
            t = [0] * 5
            for d in decks:
                rs = [dict(r, k=(r["b"], r["k"])) for r in rows if pick(r) and r["a"] == d and "error" not in r]
                n, wa, wb, up, dn, _z = paired(rs, d, base, new)
                t = [x + y for x, y in zip(t, (n, wa, wb, up, dn))]
            z = (t[3] - t[4]) / (t[3] + t[4]) ** 0.5 if t[3] + t[4] else 0.0
            res[(new, label)] = (*t, z)
            lines.append(f"| {new} | {label} | {t[0]} | {t[1]} | {t[2]} | {t[3]} | {t[4]} | {z:+.2f} |")
    name = base.replace("+", "_").replace("~", "-").replace(":", "_").replace("@", "_")
    if news != [base]:
        name += "_vs_" + "_".join(n.replace("+", "_").replace("~", "-").replace(":", "_").replace("@", "_") for n in news)[:80]
    (out / f"report_{name}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return res


def report(rows, decks, out):
    lines = ["# Our CPU AI vs + the Super mod's AI layer (paired, same seeds)", "",
             f"`{BASE}` = the deck's own AI file; `{NEW}` = + the Super chunk (gate open). Wins are P1's.", ""]
    total = {}
    for label, pick in (("vs greedy (same deck)", lambda r: r["p2"] == "greedy"), ("vs CPU decks", lambda r: r["p2"] != "greedy")):
        sub = [r for r in rows if pick(r)]
        lines += [f"## {label}", "", "| deck | fights | ours wins | + Super wins | lost->won | won->lost | z |",
                  "|---|---|---|---|---|---|---|"]
        tu = td = tn = twa = twb = 0
        for d in decks:
            # key fights by (opponent, k) so cross pairs line up
            rs = [dict(r, k=(r["b"], r["k"])) for r in sub if r["a"] == d and "error" not in r]
            n, wa, wb, up, dn, z = paired(rs, d, BASE, NEW)
            tu, td, tn, twa, twb = tu + up, td + dn, tn + n, twa + wa, twb + wb
            lines.append(f"| {d} | {n} | {wa} | {wb} | {up} | {dn} | {z:+.2f} |")
        z = (tu - td) / (tu + td) ** 0.5 if tu + td else 0.0
        total[label] = (tn, twa, twb, tu, td, z)
        lines += [f"| **all** | {tn} | {twa} | {twb} | {tu} | {td} | **{z:+.2f}** |", ""]
    lines += ["## Blunder rates per fight (P1)", "", "| counter | " + " | ".join(f"{p} {s}" for s in ("greedy", "cpu")
                                                                              for p in (BASE, NEW)) + " |",
              "|---|" + "---|" * 4]
    rate = {}
    for s in ("greedy", "cpu"):
        for p in (BASE, NEW):
            rs = [r for r in rows if r["p1"] == p and (r["p2"] == "greedy") == (s == "greedy") and "error" not in r]
            c = collections.Counter()
            for r in rs:
                c.update(r["rec"][0]["c"])
            rate[(p, s)] = {k: c[k] / max(1, len(rs)) for k in BLUNDERS}
    for k in BLUNDERS:
        lines.append(f"| {k} | " + " | ".join(f"{rate[(p, s)][k]:.2f}" for s in ("greedy", "cpu") for p in (BASE, NEW)) + " |")
    pc, err, gaps = collections.Counter(), collections.Counter(), collections.Counter()
    crashes = 0
    for r in rows:
        if "error" in r:
            crashes += 1
            continue
        if r["p1"] == NEW and r["lua"][0]:
            pc.update(r["lua"][0].get("patch_counts", {}))
            err.update(r["lua"][0]["errors"])
            gaps.update(r["lua"][0]["host_gaps"])
    lines += ["", "## Health of the Super side", "", f"- crashed fights: {crashes}", f"- hook errors: {dict(err) or 'none'}",
              f"- host gaps: {dict(gaps) or 'none'}",
              f"- swallowed Lua errors (their agTry): {pc.get('lerr', 0)}",
              f"- their rule counters: {', '.join(f'{k} {v}' for k, v in pc.most_common(40))}"]
    (out / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"total": total, "rates": {f"{p}|{s}": v for (p, s), v in rate.items()},
                                                  "counters": dict(pc), "crashes": crashes}, indent=1), encoding="utf-8")
    print("\n".join(lines))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=40)
    ap.add_argument("--per", type=int, default=4)
    ap.add_argument("-j", "--jobs", type=int, default=6)
    ap.add_argument("--seed", type=int, default=21)
    ap.add_argument("--decks", default="")
    ap.add_argument("--base", default=BASE)
    ap.add_argument("--new", default=NEW, help="comma list of variants")
    a = ap.parse_args(argv)
    decks = a.decks.split(",") if a.decks else cpu_recipes(cdb.VINTAGE)
    news = a.new.split(",")
    out = OUT / f"super_compare_{a.seed}"
    run_jobs(jobs_for(decks, a.n, a.per, a.seed, [a.base] + news), out, a.jobs, label="super compare")
    if a.base == BASE and news == [NEW]:
        report(load(out), decks, out)
    else:
        ablation(load(out), decks, out, a.base, news)


if __name__ == "__main__":
    main()
