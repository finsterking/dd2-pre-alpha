"""vgsim card checks for PR (mods/vintage_pr05, not installed), written to Modding Stuff/output/vgsim/pr05_vintage_promos_vgsim/:
scenario.json (every ability forced on a board that meets its conditions), negatives.json (must-NOT-fire checks),
row_checks.json (bugreport.row_checks: the row's own shape against its text). Needs VGSIM_EXTRA_MODS=vintage_pr05.

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_pr05 python -E -X utf8 ../sets/pr05_vintage_promos/_data/vgsim_checks.py [scenario|negatives|rows ...]
"""
import collections
import json
import re
import os
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(WORK / "tools"))
from vgsim import bugreport, carddb as cdb, scenario as sc  # noqa: E402

assert "vintage_pr05" in os.environ.get("VGSIM_EXTRA_MODS", ""), "set VGSIM_EXTRA_MODS=vintage_pr05"
OUT = WORK / "output" / "vgsim" / "pr05_vintage_promos_vgsim"
OUT.mkdir(parents=True, exist_ok=True)
ONLY = r"^(PR/0(191|192|194|195B|195W|199|200|201|202|204|207|208|210|211|212|214|215|248|250|251|252|253|255|256|257|261)|MBD3/00[16]|MB/022)$"   # this mod's 29 codes only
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
    rows = [r for r in bugreport.row_checks(db) if re.match(ONLY, r[0])]
    (OUT / "row_checks.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"row checks: {len(rows)} findings")
    for r in rows:
        print("  ", r[0], "#", r[1], "|", r[3][:220])
