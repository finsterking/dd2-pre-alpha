"""g-gaps 2026-11-29: parked keys of a G set whose row is really built now -> un-park them, with the forced scenario result.

A park key (notes/sets/g_parked_abilities.json) allows a text-only row. After a set is rebuilt with new encodings, this lists
every parked key of the set whose spec row is no longer text-only / TODO (text_only_gate.gap_kinds) and what the set's last
vgsim scenario run (the forced board per ability) says about it:
    proven    resolved / CONT applied, no gap code                         -> removed with --apply
    unproven  built, but the scenario board cancelled / did not start it   -> kept parked unless --apply-all (a hand-made
              forced test is owed; the key's reason is rewritten to say so)
    still text only                                                        -> untouched
--apply first copies the park file to output/backups/g_parked_abilities_<time>.json.

    cd "Modding Stuff/tools" && python -E -X utf8 mod_pipeline/unpark_built.py <set folder> [--apply | --apply-all]
"""
import glob
import json
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import text_only_gate as gate   # noqa: E402

name = next(a for a in sys.argv[1:] if not a.startswith("-"))
apply_, apply_all = "--apply" in sys.argv or "--apply-all" in sys.argv, "--apply-all" in sys.argv
raw = json.load(open(gate.PARKED, encoding="utf8"))
lb4 = gate.lb4_ids()
scen_p = os.path.join(WORK, "output", "vgsim", name + "_vgsim", "scenario.json")
scen = json.load(open(scen_p, encoding="utf8")) if os.path.exists(scen_p) else {}
by_key = {f"{v.get('code')}#{v.get('ability')}": v for v in scen.values() if isinstance(v, dict)}
proven, unproven, still = [], [], []
for f in sorted(glob.glob(os.path.join(WORK, "sets", name, "cards", "*", "*.json"))):
    spec = json.load(open(f, encoding="utf8"))
    gaps = {i for i, kind in gate.gap_kinds(spec, lb4) if not kind.startswith("rough")}
    for i, _a in enumerate(spec.get("abilities", [])):
        key = f"{spec.get('code')}#{i}"
        if key not in raw or key.startswith("_"):
            continue
        if i in gaps:
            still.append(key)
            continue
        r = by_key.get(key, {})
        res = str(r.get("result", "no scenario result"))
        if res == "no row":                                # a text placeholder with no _close mark (hand "PARKED" rows)
            still.append(key)
            continue
        ok = res in ("resolved", "CONT") and not r.get("gaps")
        (proven if ok else unproven).append((key, res, "; ".join(map(str, (r.get("notes") or [])[:2]))[:120]))
print(f"{name}: parked keys built + proven {len(proven)}, built + unproven {len(unproven)}, still text only {len(still)}")
print("proven:", " ".join(k for k, _, _ in proven))
for k, res, note in unproven:
    print(f"  UNPROVEN {k}: {res} {note}")
if apply_ and (proven or unproven):
    bak = os.path.join(WORK, "output", "backups", f"g_parked_abilities_{time.strftime('%Y%m%d_%H%M%S')}.json")
    shutil.copy2(gate.PARKED, bak)
    for k, _, _ in proven + (unproven if apply_all else []):
        raw.pop(k, None)
    if not apply_all:
        for k, res, _ in unproven:
            raw[k] = f"BUILT {time.strftime('%Y-%m-%d')} (g-gaps), forced test owed (scenario: {res}); was: {raw[k]}"
    json.dump(raw, open(gate.PARKED, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"park file: {len(proven) + (len(unproven) if apply_all else 0)} keys removed, backup {bak}")
