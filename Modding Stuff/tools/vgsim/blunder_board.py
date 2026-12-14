"""Questionable-move scoreboard (user 2026-12-05: "we need a way to improve the ai more quickly, it still does
questionable moves"). Reads a `vgsim train` run folder (fights.jsonl, P1 = the CPU AI under test, recorder on) and ranks
the moves no human would make, per deck and per kind, with examples. Win rate needs 844 fights to move; a blunder count
drops in 10-20 fights per deck, so a patch is screened here first and the lists test is only the final no-loss check.

    python -E -X utf8 -m vgsim.blunder_board runs/train/board_base                 the board
    python -E -X utf8 -m vgsim.blunder_board runs/train/board_base runs/train/x    before -> after per kind (z)
Run: output/addon/ai_board_run.ps1 [N] [out] [patches].
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

# the Recorder counters (train.Recorder.see) that are a plain mistake; scored per fight
BLUNDERS = [
    "fight broke (AI hang / freeze / error)",
    "ride up skipped",
    "non-booster behind, booster in hand",
    "booster to the front, attacker in hand",
    "main ended with empty circles + callable units",
    "battle ended with a hitting attacker left",
    "attack not boosted (boost possible)",
    "RG attack below the target's power (after attack effects)",
    "lethal hit taken with enough shield",
    "guard that did not stop the hit",
    "over-guard (a smaller guard would do)",
    "sentinel at 0-2 damage",
    "trigger power to a unit that already attacked",
    "stand trigger to a standing unit",
    "Fenrir stand skill skipped a better rested target",
    "guardian with 0 shield",
    "cost used a front rear-guard that had not attacked",
    "cost paid with the only next-grade card",
]


def load(out):
    rows = []
    for line in (Path(out) / "fights.jsonl").read_text(encoding="utf-8").splitlines():
        rows.append(json.loads(line))
    return rows


def tally(rows):
    """deck -> (fights, Counter of blunders, samples)"""
    by = collections.defaultdict(lambda: [0, collections.Counter(), collections.defaultdict(list)])
    for r in rows:
        d = by[str(r["a"])]
        d[0] += 1
        if "error" in r:                            # strict: AIHang / FREEZE / Lua error (LuaMemoryError = lane cap)
            d[1]["fight broke (AI hang / freeze / error)"] += 1
            d[2]["fight broke (AI hang / freeze / error)"].append(r.get("error", "").strip().splitlines()[-1][:200])
            continue
        rec = r["rec"][0]
        for k in BLUNDERS:
            d[1][k] += rec["c"].get(k, 0)
            for s in rec.get("samples", {}).get(k, []):
                if len(d[2][k]) < 3:
                    d[2][k].append(s)
    return by


def board(out):
    rows = load(out)
    by = tally(rows)
    n = sum(v[0] for v in by.values())
    tot = collections.Counter()
    for v in by.values():
        tot.update(v[1])
    lines = [f"# Questionable moves: {Path(out).name} ({n} fights, P1 {rows[0]['p1'] if rows else '?'})", "",
             "## By kind (all decks)", "", "| kind | total | per fight |", "|---|---|---|"]
    for k, v in tot.most_common():
        if v:
            lines.append(f"| {k} | {v} | {v / max(n, 1):.2f} |")
    lines += ["", "## By deck (worst first)", "", "| deck | fights | blunders / fight | top kinds |", "|---|---|---|---|"]
    for deck, (f, c, _) in sorted(by.items(), key=lambda kv: -sum(kv[1][1].values()) / max(kv[1][0], 1)):
        top = ", ".join(f"{k} {v}" for k, v in c.most_common(3) if v)
        lines.append(f"| {deck} | {f} | {sum(c.values()) / max(f, 1):.2f} | {top} |")
    lines += ["", "## Examples (worst deck per kind)", ""]
    for k, v in tot.most_common(8):
        if not v:
            continue
        deck = max(by, key=lambda d: by[d][1][k])
        lines.append(f"- **{k}** (deck {deck}): " + " / ".join(by[deck][2][k]))
    return "\n".join(lines)


def compare(a, b):
    ta, tb = tally(load(a)), tally(load(b))
    na, nb = sum(v[0] for v in ta.values()), sum(v[0] for v in tb.values())
    ca, cb = collections.Counter(), collections.Counter()
    for v in ta.values():
        ca.update(v[1])
    for v in tb.values():
        cb.update(v[1])
    lines = [f"# {Path(a).name} ({na} fights) -> {Path(b).name} ({nb} fights)", "",
             "| kind | before / fight | after / fight | z (negative = fewer) |", "|---|---|---|---|"]
    for k in BLUNDERS:
        x, y = ca[k] / max(na, 1), cb[k] / max(nb, 1)
        if ca[k] or cb[k]:
            z = (cb[k] * na / max(nb, 1) - ca[k]) / math.sqrt(ca[k] + cb[k] * (na / max(nb, 1)) ** 2 or 1)
            lines.append(f"| {k} | {x:.2f} | {y:.2f} | {z:+.1f} |")
    sa, sb = sum(ca.values()) / max(na, 1), sum(cb.values()) / max(nb, 1)
    lines += ["", f"**All blunders per fight: {sa:.2f} -> {sb:.2f}**", ""]
    pa, pb = per_fight(load(a)), per_fight(load(b))
    diffs = [pb[x] - pa[x] for x in pa.keys() & pb.keys()]
    if len(diffs) > 1:
        m = sum(diffs) / len(diffs)
        sd = math.sqrt(sum((d - m) ** 2 for d in diffs) / (len(diffs) - 1)) or 1
        lines.append(f"Paired over {len(diffs)} same-seed fights: mean change {m:+.2f} per fight, z {m / (sd / math.sqrt(len(diffs))):+.1f}"
                     " (under -2 = a real drop)")
    return "\n".join(lines)


def per_fight(rows):
    """(deck, k) -> blunders in that fight (same seeds in two runs = paired)"""
    out = {}
    for r in rows:
        c = r["rec"][0]["c"] if "error" not in r else {}
        out[(str(r["a"]), r["k"])] = sum(c.get(k, 0) for k in BLUNDERS) + ("error" in r)
    return out


if __name__ == "__main__":
    text = compare(sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else board(sys.argv[1])
    print(text)
    (Path(sys.argv[-1]) / ("blunders_vs.md" if len(sys.argv) > 2 else "blunders.md")).write_text(text, encoding="utf-8")
