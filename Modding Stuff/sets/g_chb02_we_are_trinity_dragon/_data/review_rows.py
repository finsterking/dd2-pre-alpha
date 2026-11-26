"""Every built BT17 row beside its printed text, to compare them by eye: python -E -X utf8 review_rows.py [clan ...] > review.txt

Reads the compiled rows of mods/vintage_g_chb02 (run build_mods.py first).
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
from find_rows import compact  # noqa: E402

ROW = 7144
data = (GAME / "Modding Stuff/output/test_mods/vintage_g_chb02/compiled/ability_rows.bin").read_bytes()
rows = defaultdict(dict)
for k in range(0, len(data), ROW):
    f = abilities.decode(data[k:k + ROW])
    rows[f["card_id"]][f.get("index", 0)] = f
for folder in sorted(p for p in (HERE.parent / "cards").iterdir() if p.is_dir()):
    if sys.argv[1:] and folder.name not in sys.argv[1:]:
        continue
    print(f"\n######## {folder.name}")
    specs = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")]
    for s in sorted(specs, key=lambda s: s["code"]):
        if s.get("_printing_of"):
            continue
        print(f"\n{s['code']} id {s['id']} {s['name']}")
        for i, a in enumerate(s["abilities"]):
            f = rows.get(s["id"], {}).get(i)
            print(f"  #{i} {a['text'][:400] if a['text'] else '(hidden) ' + a.get('_note', '')}")
            print(f"     {compact(f) if f else 'NO ROW'}")
