"""vgsim coverage of the G-TD01..03 rows (mods/vintage_g_td01_td02 + vintage_g_td03, not installed): every code of every row, mirrored / inferred /
missing (vgsim.inventory's statuses). Needs VGSIM_EXTRA_MODS=vintage_g_td01_td02,vintage_g_td03 (the overlay cache).

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_g_td01_td02,vintage_g_td03 python -E -X utf8 ../sets/g_td01_td03/_data/vgsim_coverage.py [--out FILE]
"""
import collections
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from vgsim import carddb as cdb, inventory as inv  # noqa: E402

assert "vintage_g_td01_td02" in os.environ.get("VGSIM_EXTRA_MODS", ""), "set VGSIM_EXTRA_MODS=vintage_g_td01_td02,vintage_g_td03 (G-TD03 is its own mod)"
db = cdb.load_db()
cards = [c for cid, c in sorted(db["cards"].items()) if c.code.split("/")[0] in ("G-TD01", "G-TD02", "G-TD03")]
rows = covered = 0
missing = collections.Counter()
lines = []
for c in cards:
    for ref, codes in sorted(inv._codes_of(c).items(), key=str):
        rows += 1
        bad = []
        for dim, code in sorted(codes, key=str):
            st = inv._status(dim, code)[1]
            if st == "missing":
                bad.append(f"{dim} {code}")
                missing[(dim, code)] += 1
        covered += not bad
        if bad:
            lines.append(f"- {c.code} {ref} {c.name}: {', '.join(bad)}")
out = [f"G-TD01..03 rows covered: {covered} / {rows} ({100 * covered / max(rows, 1):.1f} %), cards {len(cards)}", "",
       "missing codes (rows):"] + [f"- {d} {k}: {n}" for (d, k), n in missing.most_common()] + ["", "rows:"] + lines
text = "\n".join(out)
if "--out" in sys.argv:
    Path(sys.argv[sys.argv.index("--out") + 1]).write_text(text + "\n", encoding="utf-8")
print(text)
