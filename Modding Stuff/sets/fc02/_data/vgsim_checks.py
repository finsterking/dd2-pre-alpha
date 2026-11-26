"""vgsim card checks for FC02 (mods/vintage_fc02, not installed), written to Modding Stuff/output/vgsim/fc02_vgsim/:
scenario.json (every ability forced on a board that meets its conditions), negatives.json (must-NOT-fire checks),
row_checks.json (bugreport.row_checks: the row's own shape against its text). Needs VGSIM_EXTRA_MODS=vintage_fc02.

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_fc02 python -E -X utf8 ../sets/fc02/_data/vgsim_checks.py [scenario|negatives|rows ...]
"""
import collections
import json
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import bugreport, carddb as cdb, scenario as sc  # noqa: E402

# vintage_fc02 is installed since 2026-11-08: vgsim reads it from mods/ (VGSIM_EXTRA_MODS only for mods that are not on)
OUT = WORK / "output" / "vgsim" / "fc02_vgsim"
OUT.mkdir(parents=True, exist_ok=True)
ONLY = r"^(FC02/|PR/01[3-6]\d$|PR/\d{4}EN$)"
what = sys.argv[1:] or ["scenario", "negatives", "rows"]
db = cdb.load_db()
if "scenario" in what:
    res = sc.run_all(ONLY, mine=False, out=OUT / "scenario.json")
    cnt = collections.Counter(r["result"] for r in res.values())
    bad = {k: r for k, r in res.items() if r.get("missing") or r.get("cost missing") or r["result"] == "error"}
    print(f"scenario: {len(res)} abilities: " + ", ".join(f"{k} {v}" for k, v in cnt.most_common()) + f"; {len(bad)} flagged")
    for k, r in sorted(bad.items(), key=lambda kv: kv[1]["code"]):
        print(f"  {r['code']} #{r['ability']} {r['result']} missing={r.get('missing')} cost={r.get('cost missing')} "
              f"{(r.get('error') or '')[:200]}")
if "negatives" in what:
    neg = sc.run_negatives(ONLY, mine=False, out=OUT / "negatives.json")
    n = sum(len(v["checks"]) for v in neg.values())
    failed = [(v["code"], v["ability"], c) for v in neg.values() for c in v["checks"] if not c.get("ok", True)]
    print(f"negatives: {n} checks over {len(neg)} abilities, {len(failed)} failed")
    for code, idx, c in failed:
        print(f"  {code} #{idx}: {json.dumps(c, ensure_ascii=False)[:300]}")
if "rows" in what:
    rows = [r for r in bugreport.row_checks(db) if (r[0].startswith(("FC02/", "PR/013", "PR/014", "PR/015", "PR/016")) or r[0].endswith("EN"))]
    (OUT / "row_checks.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"row checks: {len(rows)} findings")
    for r in rows:
        print("  ", r[0], "#", r[1], "|", r[3][:220])
