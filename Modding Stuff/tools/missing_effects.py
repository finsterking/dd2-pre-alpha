"""List G-set cards whose abilities are text only / inexact / todo, and DDB cards with no card file."""
import json, glob, os, re, sys
root = r"I:\Dear Days 2 Modded\Modding Stuff\sets"
out = []
# the text-only / TODO / rough rules + LB4-by-id exception are shared with the ship gate (mod_pipeline/text_only_gate.py)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mod_pipeline"))
from text_only_gate import gap_kinds, lb4_ids  # noqa: E402
LB4_IDS = lb4_ids()
for setdir in sorted(glob.glob(os.path.join(root, "g_*"))):
    sname = os.path.basename(setdir)
    have = set()
    rows = []
    for f in sorted(glob.glob(os.path.join(setdir, "cards", "**", "*.json"), recursive=True)):
        try:
            d = json.load(open(f, encoding="utf8"))
        except Exception as e:
            rows.append(f"  BROKEN FILE {os.path.basename(f)}: {e}")
            continue
        code = d.get("code", "?")
        have.add(code)
        bad = [f"#{i} {kind}" for i, kind in gap_kinds(d, LB4_IDS)]
        if bad:
            rows.append(f"  {code} {d.get('name','')}: " + "; ".join(bad))
    ddb = os.path.join(setdir, "_data", "dingdongdb.json")
    missing = []
    if os.path.exists(ddb):
        try:
            data = json.load(open(ddb, encoding="utf8"))
            for key, v in data.items():
                code = re.sub(r"(EN|JP)-([BW])$", r"\2", re.sub(r"(EN|JP)$", "", key))   # DDB "003EN-B" = our "003B" (Duo prints)
                c = v[0] if isinstance(v, list) and v else {}
                if code not in have:
                    missing.append(f"{code} {c.get('n','')}")
        except Exception as e:
            missing.append(f"(could not read dingdongdb.json: {e})")
    if rows or missing:
        out.append(f"## {sname}  ({len(have)} card files)")
        out += rows
        if missing:
            out.append(f"  NOT BUILT ({len(missing)}): " + ", ".join(missing))
        out.append("")
print("\n".join(out))
