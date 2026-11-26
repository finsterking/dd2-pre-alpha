"""Training for Tristen's standard CPU deck (recipe 294 Grand Arms, Silhouette; AI 0099, standard block only).

Each candidate change is played on Tristen's deck (mirror, CPU vs greedy) on the same seeds as the base (the installed
AI, plain `lua`) and kept when the paired sign test wins on two seed sets (z >= 2 on each), as train_rules does.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.train_tristen 300 3        # n fights per candidate, seed -> runs/train/tristen_<seed>/
"""
from __future__ import annotations

import json
import sys

from .train import OUT, PATCHES, run_jobs
from .train_rules import EXP, candidates_from, paired, rules_lua

DECK = "s294"
GRAND_ARMS = 18208          # DZ-BT12/008 Grand Arms, Silhouette
WINSTON = None              # D-PR/775 Resourceful Mechanic, Winston (looked up)


def winston():
    from .train_rules import ids_of
    return ids_of("D-PR/775")[0]


def pick_lua(picks):
    """VGFIX_PICK source for {card id: {ability index: "self" | "best"}}."""
    body = ", ".join(f"[{cid}] = {{{', '.join(f'[{i}] = {h!r}'.replace(chr(39), chr(34)) for i, h in ix.items())}}}"
                     for cid, ix in sorted(picks.items()))
    return f"VGFIX_PICK = {{{body}}}\n"


def candidate_specs(extra_rules=()):
    """name -> (rules, picks): the changes worth a test for this deck."""
    c = {
        "pick_attach": ([], {GRAND_ARMS: {1: "best"}}),
        "no_wolfuld_act": ([("act_no", "DZ-BT06/032", 1)], {}),
        "both": ([("act_no", "DZ-BT06/032", 1)], {GRAND_ARMS: {1: "best"}}),
    }
    for kind, code, idx in extra_rules:
        c[f"{kind}_{code.replace('/', '_')}_{idx}"] = ([(kind, code, idx)], {})
    return c


def spec_for(name, rules, picks, seed):
    names = []
    if rules:
        (EXP / f"t294_s{seed}_{name}_rules.lua").write_text(rules_lua(rules), encoding="utf-8")
        names += [f"_exp/t294_s{seed}_{name}_rules", "ability_rules"]
    if picks:
        (EXP / f"t294_s{seed}_{name}_picks.lua").write_text(pick_lua(picks), encoding="utf-8")
        names += [f"_exp/t294_s{seed}_{name}_picks", "pick_rules"]
    return "lua@" + "+".join(names)


def round2_specs():
    """Round 2: attach only pays off with the follow-up picks (#2 / Winston bring an attached unit back to attack)."""
    w = winston()
    picks = {GRAND_ARMS: {1: "best", 2: "best"}, w: {1: "best"}}
    return {
        "no_wolfuld_act": ([("act_no", "DZ-BT06/032", 1)], {}),
        "attach_and_back": ([], picks),
        "back_only": ([], {GRAND_ARMS: {2: "best"}, w: {1: "best"}}),
        "wolfuld_attach_back": ([("act_no", "DZ-BT06/032", 1)], picks),
        "wolfuld_back_only": ([("act_no", "DZ-BT06/032", 1)], {GRAND_ARMS: {2: "best"}, w: {1: "best"}}),
    }


def run(n=300, seed=3, jobs=12, extra_rules=(), specs=None, tag=""):
    EXP.mkdir(parents=True, exist_ok=True)
    out = OUT / f"tristen{tag}_{seed}"
    cands = {name: spec_for(name, r, p, seed) for name, (r, p) in (specs or candidate_specs(extra_rules)).items()}
    todo = [("base", "lua")] + list(cands.items())
    jl = [{"a": DECK, "b": DECK, "p1": sp, "p2": "greedy", "seed": seed, "k": k, "coach": False,
           "coach_side": [False, False]} for _name, sp in todo for k in range(n)]
    run_jobs(jl, out, jobs, label="tristen")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    res = []
    for name, sp in cands.items():
        nn, wa, wb, up, dn, z = paired(rows, DECK, "lua", sp)
        res.append({"name": name, "spec": sp, "n": nn, "base": wa, "new": wb, "up": up, "down": dn, "z": round(z, 2)})
    lines = [f"# Tristen (s294) candidates, seed {seed}, {n} fights each, CPU vs greedy (mirror)", "",
             "| change | base wins | with change | lost->won | won->lost | z |", "|---|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: -r["z"]):
        lines.append(f"| {r['name']} | {r['base']} | {r['new']} | {r['up']} | {r['down']} | {r['z']} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print("\n".join(lines))
    return res


KEPT = ([("act_no", "DZ-BT06/032", 1)], None)     # the kept change: rules + picks (picks filled by kept_picks())


def kept_picks():
    return {GRAND_ARMS: {1: "best", 2: "best"}, winston(): {1: "best"}}


def vs_cpus(n=150, seed=7, jobs=12):
    """The kept change against the other standard CPU decks (both sides the CPU AI), paired with the base."""
    import math
    sp = spec_for("kept", KEPT[0], kept_picks(), seed)
    out = OUT / f"tristen_vs_cpu_{seed}"
    opps = ["s34", "s248", "s249", "s295"]
    jl = [{"a": DECK, "b": o, "p1": p1, "p2": "lua", "seed": seed, "k": k, "coach": False,
           "coach_side": [False, False]} for o in opps for p1 in ("lua", sp) for k in range(n)]
    run_jobs(jl, out, jobs, label="tristen vs CPUs")
    rows = [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]
    lines = [f"# Tristen kept change vs the standard CPU decks (seed {seed}, {n} each, both sides the CPU AI)", "",
             "| opponent | base wins | with change | lost->won | won->lost |", "|---|---|---|---|---|"]
    tot = [0, 0, 0, 0]
    for o in opps:
        a = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == "lua"}
        b = {r["k"]: r for r in rows if r["b"] == o and r["p1"] == sp}
        ks = [k for k in a if k in b]
        w = [sum(a[k]["winner"] == 0 for k in ks), sum(b[k]["winner"] == 0 for k in ks),
             sum(a[k]["winner"] != 0 and b[k]["winner"] == 0 for k in ks),
             sum(a[k]["winner"] == 0 and b[k]["winner"] != 0 for k in ks)]
        tot = [x + y for x, y in zip(tot, w)]
        lines.append(f"| {o} | {w[0]} / {len(ks)} | {w[1]} | {w[2]} | {w[3]} |")
    z = (tot[2] - tot[3]) / math.sqrt(max(1, tot[2] + tot[3]))
    lines.append(f"| all | {tot[0]} | {tot[1]} | {tot[2]} | {tot[3]} (z {z:.2f}) |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "vs_cpus":
    vs_cpus()
elif __name__ == "__main__" and len(sys.argv) > 3 and sys.argv[3] == "round2":
    run(n=int(sys.argv[1]), seed=int(sys.argv[2]), specs=round2_specs(), tag="_r2")
elif __name__ == "__main__":
    extra = candidates_from(["tristen_base"], p1=lambda a: "lua", min_offers=30)
    extra = [(k, c, i) for d, k, c, i in extra if (k, c, i) != ("act_no", "DZ-BT06/032", 1)]
    print(len(extra), "rule candidates from the base run:", extra)
    run(n=int(sys.argv[1]) if len(sys.argv) > 1 else 300, seed=int(sys.argv[2]) if len(sys.argv) > 2 else 3,
        extra_rules=extra)
