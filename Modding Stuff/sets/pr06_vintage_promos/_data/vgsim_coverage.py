"""vgsim coverage of the PR rows (mods/vintage_pr06, not installed): every code of every row, mirrored / inferred /
missing (vgsim.inventory's statuses). Needs VGSIM_EXTRA_MODS=vintage_pr06 (the overlay cache).

cd "Modding Stuff/tools" && VGSIM_EXTRA_MODS=vintage_pr06 python -E -X utf8 ../sets/pr06_vintage_promos/_data/vgsim_coverage.py [--out FILE]
"""
import collections
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools"))
from vgsim import carddb as cdb, inventory as inv  # noqa: E402

assert "vintage_pr06" in os.environ.get("VGSIM_EXTRA_MODS", ""), "set VGSIM_EXTRA_MODS=vintage_pr06"
db = cdb.load_db()
OURS = set(json.loads((Path(__file__).resolve().parent / "ids.json").read_text(encoding="utf-8")))   # this mod's codes only
cards = [c for cid, c in sorted(db["cards"].items()) if c.code in OURS]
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
out = [f"PR rows covered: {covered} / {rows} ({100 * covered / max(rows, 1):.1f} %), cards {len(cards)}", "",
       "missing codes (rows):"] + [f"- {d} {k}: {n}" for (d, k), n in missing.most_common()] + ["", "rows:"] + lines
text = "\n".join(out)
if "--out" in sys.argv:
    Path(sys.argv[sys.argv.index("--out") + 1]).write_text(text + "\n", encoding="utf-8")
print(text)
