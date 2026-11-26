"""GoldenKnight (Tristen 297): fit small act-or-stop rules on the look-ahead data from gk_learn.py (2026-11-23).

guard / main: logistic weighted sum over features the game's Lua reads cheaply; y = gap > 0 (acting beats stopping),
sample weight = |gap| (big mistakes count more). ab_use: per (card id, ability index) mean gap, only when seen often.
Fit on the --fit seeds, check on --test: how often the rule agrees with the look-ahead, and how often our AI did.

    python -E -X utf8 -m vgsim.gk_fit [--fit 51,52] [--test 53] [--min-ab 8]
"""
import argparse
import json
import math
import os
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(HERE, "runs", "gk_learn")
# only what gk_score.lua can read in the same hook (LUA_API.md: Fight / RFight / PosCardList / LuaCard)
FEATS = {
    "guard": ["atk", "tgt", "crit", "atk_vg", "tgt_vg", "dmg", "odmg", "hand", "hshield", "hsent", "oleft", "gc"],
    "main": ["efront", "eback", "hand", "dmg", "odmg", "vgrade", "hg3", "hshield", "hsent", "cb", "soul"],
}
SCALE = {"atk": 1000.0, "tgt": 1000.0, "hshield": 1000.0}     # powers / shields in thousands, like the Lua side
TINY = 0.01                                                  # |gap| below this = a tie, not counted


def load(seeds):
    out = []
    for s in seeds:
        p = os.path.join(RUNS, f"d_{s}.jsonl")
        with open(p, encoding="utf-8") as fh:
            out += [json.loads(x) for x in fh if x.strip()]
    return [r for r in out if r.get("kind") != "error"]


def vec(r, kind):
    f = r["f"]
    return [float(f.get(k) or 0) / SCALE.get(k, 1.0) for k in FEATS[kind]]


def fit_logit(X, y, w, steps=3000, lr=0.5, l2=1e-3):
    n, d = len(X), len(X[0])
    mu = [sum(x[j] for x in X) / n for j in range(d)]
    sd = [max(1e-6, math.sqrt(sum((x[j] - mu[j]) ** 2 for x in X) / n)) for j in range(d)]
    Z = [[(x[j] - mu[j]) / sd[j] for j in range(d)] for x in X]
    W, b, tw = [0.0] * d, 0.0, sum(w)
    for _ in range(steps):
        gW, gb = [l2 * v for v in W], 0.0
        for z, t, s in zip(Z, y, w):
            e = sum(a * c for a, c in zip(W, z)) + b
            p = 1 / (1 + math.exp(-max(-30, min(30, e))))
            g = (p - t) * s / tw
            gb += g
            for j in range(d):
                gW[j] += g * z[j]
        W = [a - lr * g for a, g in zip(W, gW)]
        b -= lr * gb
    # back to raw units so the Lua is a plain sum: e = b' + sum(W'_j x_j)
    Wr = [W[j] / sd[j] for j in range(d)]
    br = b - sum(W[j] * mu[j] / sd[j] for j in range(d))
    return Wr, br


def score(Wr, br, x):
    return br + sum(a * c for a, c in zip(Wr, x))


def report(name, rows, rule):
    """rule(r) -> True (act) / False (stop) / None (keep the AI's own answer)"""
    n = agree_ai = agree_rule = 0
    gain = 0.0
    flips = defaultdict(int)
    for r in rows:
        if abs(r["gap"]) < TINY:
            continue
        n += 1
        best_act = r["gap"] > 0
        ai_act = not r["chose_stop"]
        d = rule(r)
        mine = ai_act if d is None else d
        agree_ai += ai_act == best_act
        agree_rule += mine == best_act
        if mine != ai_act:
            flips["to act" if mine else "to stop"] += 1
            gain += r["gap"] if mine else -r["gap"]          # look-ahead score won (+) or lost (-) by the change
    if n:
        print(f"  {name:7s} {n:5d} decisions: look-ahead agrees with our AI {100 * agree_ai / n:5.1f} %, with the rule "
              f"{100 * agree_rule / n:5.1f} %; rule changes {dict(flips)}, score gain {gain:+.1f} ({gain / n:+.3f} per decision)")
    return n, agree_ai, agree_rule, gain


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fit", default="51,52")
    ap.add_argument("--test", default="53")
    ap.add_argument("--min-ab", type=int, default=8)
    a = ap.parse_args()
    tr, te = load(a.fit.split(",")), load(a.test.split(","))
    print(f"fit {len(tr)} rows (seeds {a.fit}), test {len(te)} rows (seed {a.test})")
    model = {}
    for kind in ("guard", "main"):
        rows = [r for r in tr if r["kind"] == kind and abs(r["gap"]) >= TINY]
        if len(rows) < 30:
            print(f"  {kind}: only {len(rows)} rows, skipped")
            continue
        W, b = fit_logit([vec(r, kind) for r in rows], [1.0 if r["gap"] > 0 else 0.0 for r in rows],
                         [min(abs(r["gap"]), 5.0) for r in rows])
        model[kind] = (W, b)
        print(f"  {kind} weights: b={b:+.3f} " + " ".join(f"{k}={v:+.3f}" for k, v in zip(FEATS[kind], W)))
    ab = defaultdict(list)
    for r in tr:
        if r["kind"] == "ab_use":
            ab[(r["f"]["cid"], r["f"]["idx"])].append(r["gap"])
    abt = {k: sum(v) / len(v) for k, v in ab.items() if len(v) >= a.min_ab}
    codes = {(r["f"]["cid"], r["f"]["idx"]): r["f"].get("code") for r in tr if r["kind"] == "ab_use"}
    for k, m in sorted(abt.items(), key=lambda kv: kv[1]):
        print(f"  ab {codes.get(k)} {k}: n={len(ab[k])} mean gap {m:+.2f} -> {'use' if m > 0 else 'skip'}")

    def rule(r):
        k = r["kind"]
        if k in model:
            return score(*model[k], vec(r, k)) > 0
        if k == "ab_use":
            m = abt.get((r["f"]["cid"], r["f"]["idx"]))
            return None if m is None else m > 0
        return None

    for name, rows in (("FIT", tr), ("TEST", te)):
        print(name)
        for kind in ("guard", "main", "ab_use"):
            report(kind, [r for r in rows if r["kind"] == kind], rule)
            # one-way variants: the Lua may only push one direction (stop only / act only)
            report(kind + "-s", [r for r in rows if r["kind"] == kind], lambda r: False if rule(r) is False else None)
            report(kind + "-a", [r for r in rows if r["kind"] == kind], lambda r: True if rule(r) is True else None)
    with open(os.path.join(RUNS, "gk_fit.json"), "w", encoding="utf-8") as fh:
        json.dump({"feats": FEATS, "scale": SCALE, "model": model,
                   "ab": [[k[0], k[1], m, len(ab[k])] for k, m in abt.items()]}, fh, indent=1)


if __name__ == "__main__":
    main()
