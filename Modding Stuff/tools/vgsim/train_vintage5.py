"""Training for five vintage CPU fighters (2026-11-10): Ren 146 (AI 1810), Misaki 173 (6173), Reverse Kai 290 (6290),
Harvey 293 (6293), Kai 691 (6691). Same method as train_hao: candidate rules mined from the base run (CPU mirror vs greedy),
paired sign test on the same seeds; kept rules confirmed on a second seed and against the vintage CPU decks.

The candidate patch MERGES into a VGFIX_RULES table the installed file already has (1810 / 6691): ability_rules.lua's gates
keep the first table they saw, so a fresh `VGFIX_RULES = {...}` after them would be ignored.

    python -E -X utf8 -m vgsim.train_vintage5 search [n] [seed]      -> runs/train/v5_<seed>/results.md
    python -E -X utf8 -m vgsim.train_vintage5 confirm [n] [seed] [m] -> runs/train/v5_confirm_<seed>/results.md
"""
from __future__ import annotations
import json, math, os, sys
from .train import OUT, run_jobs, cpu_recipes
from .train_rules import EXP, candidates_from, paired, rules_lua

DECKS = {"146": "Ren", "173": "Misaki", "290": "Reverse Kai", "293": "Harvey", "691": "Kai"}
KEPT_FILE = OUT / "v5_kept.json"            # {deck: [[kind, code, idx], ...]} written by hand after the search
TAG = "v5"
if os.environ.get("VGSIM_V5") == "misaki":   # Misaki's three decks (2026-11-10 later): Tsukuyomi 173, Minerva 292, Yggdrasil 296
    DECKS = {"173": "Misaki Tsukuyomi", "292": "Misaki Minerva", "296": "Misaki Yggdrasil"}
    KEPT_FILE, TAG = OUT / "m3_kept.json", "m3"
if os.environ.get("VGSIM_V5") == "anime":    # anime / EX fighters (2026-11-18, mod_pipeline/add_cpu_anime.py): Leon 69 first
    DECKS = {"720": "Leon Maelstrom", "721": "Leon Tetra-drive"}
    KEPT_FILE, TAG = OUT / "an_kept.json", "an"


def merge_lua(rules):
    src = rules_lua(rules).replace("VGFIX_RULES = {", "local __new = {", 1)
    return src + ("if VGFIX_RULES then for k, t in pairs(__new) do VGFIX_RULES[k] = VGFIX_RULES[k] or {}\n"
                  "  for id, ix in pairs(t) do VGFIX_RULES[k][id] = VGFIX_RULES[k][id] or {}\n"
                  "    for i, b in pairs(ix) do VGFIX_RULES[k][id][i] = b end end end\n"
                  "else VGFIX_RULES = __new end\n")


def spec_for(name, rules, extra=()):
    names = []
    if rules:
        (EXP / f"{TAG}_{name}.lua").write_text(merge_lua(rules), encoding="utf-8")
        names = [f"_exp/{TAG}_{name}", "ability_rules"]
    names += list(extra)
    return "lua@" + "+".join(names) if names else "lua"


def job(a, b, p1, p2, seed, k):
    return {"a": a, "b": b, "p1": p1, "p2": p2, "seed": seed, "k": k, "coach": False, "coach_side": [False, False]}


def rows_of(out):
    return [json.loads(x) for x in (out / "fights.jsonl").read_text(encoding="utf-8").splitlines()]


def search(n=300, seed=3, jobs=14):
    EXP.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{TAG}_{seed}"
    run_jobs([job(d, d, "lua", "greedy", seed, k) for d in DECKS for k in range(n)], out, jobs, label="v5 base")
    cands = {}
    for d, kind, code, idx in candidates_from([out.name], p1=lambda a: "lua", min_offers=30):
        if d in DECKS:
            cands[(d, f"{d}_{kind}_{code.replace('/', '_')}_{idx}")] = [(kind, code, idx)]
    for d in DECKS:                        # the one board habit that helped other decks
        cands[(d, f"{d}_boost_vanguard")] = None
    specs = {key: (spec_for(key[1], r) if r else "lua@boost_vanguard") for key, r in cands.items()}
    print(len(specs), "candidates:", [k[1] for k in specs])
    run_jobs([job(d, d, sp, "greedy", seed, k) for (d, _), sp in specs.items() for k in range(n)], out, jobs, label="v5 search")
    rows = rows_of(out)
    lines = [f"# Five vintage fighters: candidates, seed {seed}, {n} fights each, CPU vs greedy (mirror)", "",
             "| deck | change | n | base wins | with | lost->won | won->lost | z |", "|---|---|---|---|---|---|---|---|"]
    res = []
    for (d, nm), sp in specs.items():
        res.append((d, nm, *paired(rows, d, "lua", sp)))
    for d in DECKS:
        nn, wa, *_ = paired(rows, d, "lua", "lua")
        lines.append(f"| {d} {DECKS[d]} | (base) | {nn} | {wa} | | | | |")
    for r in sorted(res, key=lambda r: (r[0], -r[-1])):
        lines.append("| " + " | ".join(map(str, r[:-1])) + f" | {r[-1]:.2f} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


ROUND2 = {f"{d}_{p}": (d, [], [p]) for d in DECKS for p in ("boost_g1", "trigger_no_double_shield")}
ROUND2.update({
    "173_no_BT01_019_1": ("173", [("no", "BT01/019", 1)], []),
    "691_no_BT08_099_BT06_019": ("691", [("no", "BT08/099", 0), ("no", "BT06/019", 0)], []),
    "146_boost_yes_BT04_002_024": ("146", [("yes", "BT04/002", 0), ("yes", "BT04/024", 1)], ["boost_vanguard"]),
})
ROUND2.update({f"{d}_{g}": (d, [], [g]) for d in DECKS for g in ("guard_enough", "guard_enough5")})   # round 3: over-guarding
ROUND2.update({                             # Misaki's decks, round 2 (her decks are in DECKS only with VGSIM_V5=misaki)
    "292_no_BT14_068_BT10_068": ("292", [("no", "BT14/068", 0), ("no", "BT10/068", 0)], []),
    "292_no_BT14_068_guard5": ("292", [("no", "BT14/068", 0)], ["guard_enough5"]),
    "296_act_no_EB12_016_guard5": ("296", [("act_no", "EB12/016", 1)], ["guard_enough5"]),
})


def search2(n=300, seed=3, jobs=14):
    """Round 2 in the same folder as the base run (the base fights are reused)."""
    out = OUT / f"{TAG}_{seed}"
    specs = {nm: (d, spec_for(nm, r, ex)) for nm, (d, r, ex) in ROUND2.items() if d in DECKS}
    run_jobs([job(d, d, sp, "greedy", seed, k) for d, sp in specs.values() for k in range(n)], out, jobs, label="v5 round 2")
    rows = rows_of(out)
    lines = [f"# Round 2, seed {seed}, {n} fights each, CPU vs greedy (mirror)", "",
             "| deck | change | n | base wins | with | lost->won | won->lost | z |", "|---|---|---|---|---|---|---|---|"]
    for nm, (d, sp) in sorted(specs.items()):
        r = paired(rows, d, "lua", sp)
        lines.append(f"| {d} | {nm} | " + " | ".join(map(str, r[:-1])) + f" | {r[-1]:.2f} |")
    (out / "results2.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def confirm(n=300, seed=5, m=10, jobs=14):
    kept = json.loads(KEPT_FILE.read_text(encoding="utf-8"))
    out = OUT / f"{TAG}_confirm_{seed}"
    opps = cpu_recipes()
    # ["base", spec] = the "before" AI when the deck's installed file already has the change (Misaki's Tsukuyomi: lua:99)
    base = {d: next((r[1] for r in rules if r[0] == "base"), "lua") for d, rules in kept.items()}
    new = {d: spec_for(f"kept_{d}", [tuple(r) for r in rules if r[0] not in ("patch", "base")],
                       [r[1] for r in rules if r[0] == "patch"]) for d, rules in kept.items()}
    jl = []
    for d, sp in new.items():
        jl += [job(d, d, p, "greedy", seed, k) for p in (base[d], sp) for k in range(n)]
        jl += [job(d, o, p, "lua", seed, k) for o in opps for p in (base[d], sp) for k in range(m)]
    run_jobs(jl, out, jobs, label="v5 confirm")
    rows = rows_of(out)
    lines = [f"# Five vintage fighters: kept rules, seed {seed}", "",
             f"Mirror vs greedy: {n} fights. Vs the {len(opps)} vintage CPU decks (both sides the CPU AI): {m} each.", "",
             "| deck | rules | mirror base | mirror new | z | vs CPUs base | vs CPUs new | z |", "|---|---|---|---|---|---|---|---|"]
    for d, sp in new.items():
        mir = [r for r in rows if r["a"] == d and r["b"] == d and r["p2"] == "greedy"]
        nn, wa, wb, up, dn, z = paired(mir, d, base[d], sp)
        a = {(r["b"], r["k"]): r["winner"] == 0 for r in rows if r["a"] == d and r["b"] != d and r["p1"] == base[d]}
        b = {(r["b"], r["k"]): r["winner"] == 0 for r in rows if r["a"] == d and r["b"] != d and r["p1"] == sp}
        ks = [k for k in a if k in b]
        u2 = sum(b[k] and not a[k] for k in ks)
        d2 = sum(a[k] and not b[k] for k in ks)
        z2 = (u2 - d2) / math.sqrt(u2 + d2) if u2 + d2 else 0.0
        lines.append(f"| {d} {DECKS[d]} | {kept[d]} | {wa}/{nn} | {wb}/{nn} | {z:.2f} | {sum(a[k] for k in ks)}/{len(ks)} | "
                     f"{sum(b[k] for k in ks)}/{len(ks)} | {z2:.2f} |")
    (out / "results.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    mode, args = sys.argv[1], [int(x) for x in sys.argv[2:]]
    {"search": search, "search2": search2, "confirm": confirm}[mode](*args)
