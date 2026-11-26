"""Search per-card ability rules for the game's CPU AI (ai_patches/ability_rules.lua), one candidate at a time.

Each candidate (deck, kind, card code, ability index) is played on its own deck against greedy, on the same seeds as
that deck's base (the AI with the patches already kept), and kept when the paired sign test says it wins
(z = (lost->won - won->lost) / sqrt(both) >= 2). The candidates come from the "same deck, two players" table of a
look-ahead mirror run (train_report.mirror_diff).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.train_rules            # the CANDIDATES below -> runs/train/rules_<seed>/ + results.md
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

from . import carddb as cdb
from .train import OUT, PATCHES, db, run_jobs

EXP = PATCHES / "_exp"

# from runs/train/vintage_mirror_lua_vs_look (2026-11-07): the CPU uses / declines these far more than the look-ahead
CANDIDATES = [
    ("142", "yes", "TD02/005", 0), ("145", "yes", "TD02/005", 0),
    ("146", "yes", "BT04/024", 1), ("146", "yes", "BT04/003", 0), ("146", "yes", "BT04/046", 1),
    ("141", "yes", "BT05/001", 1), ("137", "yes", "BT04/054", 1), ("170", "yes", "BT12/001", 1),
    ("131", "yes", "TD03/002", 0), ("134", "yes", "BT04/062", 1), ("135", "yes", "BT02/001", 1),
    ("136", "yes", "BT03/015", 0), ("136", "yes", "BT03/003", 0),
    ("130", "no", "BT05/003", 0), ("134", "no", "BT01/039", 1), ("135", "no", "BT01/020", 1),
    ("137", "no", "BT04/013", 0), ("144", "no", "TD01/011", 0),
    ("132", "act_no", "BT01/078", 1), ("133", "act_no", "BT05/077", 0), ("133", "act_no", "BT03/002", 1),
    ("137", "act_no", "BT04/029", 0), ("137", "act_no", "BT05/075", 0), ("140", "act_no", "BT02/069", 0),
    ("146", "act_no", "BT04/001", 1), ("131", "act_no", "BT01/029", 1), ("135", "act_no", "BT02/024", 1),
    ("136", "act_no", "EB01/004", 1), ("143", "act_no", "BT02/030", 0), ("143", "act_no", "BT01/001", 2),
    ("290", "act_no", "BT13/007", 1), ("291", "act_no", "BT06/094", 1),
]
BOOST_DECKS = {"132", "137", "141"}          # boost_vanguard is kept for these (two seed sets, notes/ai/ai_training_20261107.md)


def base_patches(deck):
    """Patches every candidate is tested on top of (round 1, seed 3, used guard_budget; from round 2 guard_budget4)."""
    return ["guard_budget4"] + (["boost_vanguard"] if deck in BOOST_DECKS else [])


ROUND1 = {"140": [("act_no", "BT02/069", 0)], "146": [("act_no", "BT04/001", 1)], "137": [("act_no", "BT04/029", 0)],
          "143": [("act_no", "BT02/030", 0)], "133": [("act_no", "BT05/077", 0)], "291": [("act_no", "BT06/094", 1)]}
# kept in round 1 (seed 3, runs/train/rules_3): z >= 2


def ids_of(code):
    return sorted(c.id for c in db()["cards"].values() if c.code == code and c.reg == cdb.VINTAGE) or \
        sorted(c.id for c in db()["cards"].values() if c.code == code)


def rules_lua(rules):
    """VGFIX_RULES source for [(kind, code, idx)] (every printing of the code)."""
    parts = collections.defaultdict(lambda: collections.defaultdict(set))
    for kind, code, idx in rules:
        for cid in ids_of(code):
            parts[kind][cid].add(idx)
    out = ["VGFIX_RULES = {"]
    for kind in ("yes", "no", "act_no", "act_yes"):
        body = ", ".join(f"[{cid}] = {{{', '.join(f'[{i}] = true' for i in sorted(ix))}}}"
                         for cid, ix in sorted(parts[kind].items()))
        out.append(f"  {kind} = {{{body}}},")
    out.append("}")
    return "\n".join(out) + "\n"


def spec(deck, rules_name=None):
    names = ([f"_exp/{rules_name}", "ability_rules"] if rules_name else []) + base_patches(deck)
    return "lua@" + "+".join(names)


def paired(rows, deck, p_base, p_new):
    a = {r["k"]: r for r in rows if r["a"] == deck and r["p1"] == p_base}
    b = {r["k"]: r for r in rows if r["a"] == deck and r["p1"] == p_new}
    ks = [k for k in a if k in b]
    up = sum(a[k].get("winner") != 0 and b[k].get("winner") == 0 for k in ks)
    dn = sum(a[k].get("winner") == 0 and b[k].get("winner") != 0 for k in ks)
    wa = sum(a[k].get("winner") == 0 for k in ks)
    wb = sum(b[k].get("winner") == 0 for k in ks)
    z = (up - dn) / math.sqrt(up + dn) if up + dn else 0.0
    return len(ks), wa, wb, up, dn, z


def run(candidates, n=200, seed=3, jobs=8, out=None, kept=None, base=None):
    """kept: {deck: [(kind, code, idx)]} rules already kept (part of the deck's base); base: patch names after the
    rules (default base_patches(deck))."""
    EXP.mkdir(parents=True, exist_ok=True)
    out = Path(out or OUT / f"rules_{seed}")
    kept = kept or {}
    tail = (lambda d: base) if base is not None else base_patches

    def make_spec(deck, rules, name):
        names = []
        if rules:
            (EXP / f"{name}.lua").write_text(rules_lua(rules), encoding="utf-8")
            names = [f"_exp/{name}", "ability_rules"]
        return "lua@" + "+".join(names + tail(deck))

    bases = {}
    todo, named = [], []
    for deck in sorted({c[0] for c in candidates}):
        bases[deck] = make_spec(deck, kept.get(deck, []), f"s{seed}_kept_{deck}")
        todo.append((deck, bases[deck]))
    for deck, kind, code, idx in candidates:
        name = f"s{seed}_d{deck}_{kind}_{code.replace('/', '_')}_{idx}"
        sp = make_spec(deck, list(kept.get(deck, [])) + [(kind, code, idx)], name)
        todo.append((deck, sp))
        named.append((deck, kind, code, idx, sp))
    jobs_list = [{"a": d, "b": d, "p1": p, "p2": "greedy", "seed": seed, "k": k, "coach": False,
                  "coach_side": [False, False]} for d, p in todo for k in range(n)]
    run_jobs(jobs_list, out, jobs, label="rule search")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    res = []
    for deck, kind, code, idx, sp in named:
        nn, wa, wb, up, dn, z = paired(rows, deck, bases[deck], sp)
        res.append({"deck": deck, "kind": kind, "code": code, "idx": idx, "n": nn, "base": wa, "rule": wb,
                    "up": up, "down": dn, "z": round(z, 2), "keep": z >= 2})
    lines = [f"# Rule search (seed {seed}, {n} fights per deck and rule, vs greedy)", "",
             "| deck | rule | base wins | with rule | lost->won | won->lost | z | keep |", "|---|---|---|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: -r["z"]):
        lines.append(f"| {r['deck']} | {r['kind']} {r['code']} #{r['idx']} | {r['base']} | {r['rule']} | {r['up']} | "
                     f"{r['down']} | {r['z']} | {'yes' if r['keep'] else ''} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("\n".join(lines))
    return res


def candidates_from(folders, p1=None, min_offers=15, tested=()):
    """Rules worth a test, from what the CPU did in earlier runs (Recorder counts): ACTs it uses at least 30 % of
    the time -> act_no, at most 70 % -> act_yes; AUTO costs / optional answers it says yes to at least 30 % -> no,
    at most 70 % -> yes. ("you may" answers go through SelectWindow, not these hooks: left out.)"""
    import re
    off, used = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    ab = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))
    for folder in folders:
        for line in (OUT / folder / "fights.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            if p1 is not None and r["p1"] != p1(r["a"]):
                continue
            rec = r["rec"][0]
            off[r["a"]].update(rec["acts_offered"])
            used[r["a"]].update(rec["acts_used"])
            for k, (y, no) in rec["ab_use"].items():
                ab[r["a"]][k][0] += y
                ab[r["a"]][k][1] += no
    key = re.compile(r"^(\S+) #(\d+) ")
    out = []
    for deck in sorted(off.keys() | ab.keys()):
        for k, o in off[deck].items():
            if o < min_offers:
                continue
            m = key.match(k)
            rate = min(1.0, used[deck][k] / o)
            if rate >= 0.3:
                out.append((deck, "act_no", m.group(1), int(m.group(2))))
            if rate <= 0.7:
                out.append((deck, "act_yes", m.group(1), int(m.group(2))))
        for k, (y, no) in ab[deck].items():
            if y + no < min_offers or not (k.endswith("(cost)") or k.endswith("(optional)")):
                continue
            m = key.match(k)
            rate = y / (y + no)
            if rate >= 0.3:
                out.append((deck, "no", m.group(1), int(m.group(2))))
            if rate <= 0.7:
                out.append((deck, "yes", m.group(1), int(m.group(2))))
    tested = set(tested)
    cards = db()["cards"]

    def pg_cost(c):                   # "never pay a perfect guard's cost" only switches the perfect guard off
        return c[1] == "no" and any(cards[i].sentinel for i in ids_of(c[2]) if i in cards)
    return [c for c in out if c not in tested and not pg_cost(c)]


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "round2":
        tested = [tuple(c) for c in CANDIDATES]
        cands = candidates_from(["base_lua_vs_greedy"], tested=tested)
        cands = [c for c in cands if (c[1], c[2], c[3]) not in set(ROUND1.get(c[0], []))]
        print(len(cands), "candidates")
        run(cands, n=int(sys.argv[2]) if len(sys.argv) > 2 else 200, seed=5, kept=ROUND1, jobs=14,
            base=None)
    else:
        run(CANDIDATES, n=int(sys.argv[1]) if len(sys.argv) > 1 else 200,
            seed=int(sys.argv[2]) if len(sys.argv) > 2 else 3)
