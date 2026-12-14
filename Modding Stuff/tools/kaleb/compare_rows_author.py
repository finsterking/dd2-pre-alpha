"""Kaleb's Customs install check (2026-12-10): every Kaleb row the author's installer will build on I:'s base (his modtool,
build_ability from the spec's from / entries / clear / set) against the row our test mod built (output/test_mods/<mod>/compiled).
A difference means the author's base row differs from ours (the Heartblaze lesson): the card would play differently on I:.

    cd "Modding Stuff/tools"; python -E -X utf8 kaleb/compare_rows_author.py
Exit 0 = every row the same (super: rows are listed, not built: the add-on ships them as super_rows.json).
"""
import glob
import json
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
WORK = TOOLS.parent
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402

AUTHOR = r"I:\Dear Days 2 Author"
SETS = {"kaleb_gstd01": "kaleb_gstd01_wings_that_guide_home", "kaleb_gstd02": "kaleb_gstd02_fist_of_a_mans_truth"}
ROW = 7144


def main():
    modtool.set_home(tempfile.mkdtemp(prefix="kaleb_cmp_"), AUTHOR)
    arc = modtool.Archive(modtool.APP_DIR)
    bad, same, skipped = [], 0, []
    for mod, folder in SETS.items():
        raw = (WORK / "output" / "test_mods" / mod / "compiled" / "ability_rows.bin").read_bytes()
        ours = {}
        for k in range(0, len(raw), ROW):
            f = abilities.decode(raw[k:k + ROW])
            ours.setdefault(f["card_id"] & 0x7FFFFFFF, []).append(f)
        for fn in sorted(glob.glob(str(WORK / "sets" / folder / "cards" / "**" / "*.json"), recursive=True)):
            spec = json.loads(Path(fn).read_text(encoding="utf-8"))
            cid = spec.get("id")
            for i, a in enumerate(spec.get("abilities") or []):
                if not isinstance(a, dict) or not a.get("from"):
                    continue
                if str(a["from"]).startswith("super:"):
                    skipped.append(f"{spec['code']} #{i} ({a['from']})")
                    continue
                mine = (ours.get(cid) or [None] * (i + 1))[i] if i < len(ours.get(cid) or []) else None
                row, _ = modtool.build_ability(arc, a, cid, i)
                his = abilities.decode(row)
                if mine is None:
                    bad.append(f"{spec['code']} #{i}: no row of ours at that index")
                    continue
                diff = sorted(k for k in set(his) | set(mine) if his.get(k, 0) != mine.get(k, 0))
                if diff:
                    bad.append(f"{spec['code']} #{i} (from {a['from']}): " + ", ".join(f"{k} his {his.get(k, 0)} ours {mine.get(k, 0)}"
                                                                         for k in diff[:6]) + (" ..." if len(diff) > 6 else ""))
                else:
                    same += 1
    print(f"kaleb rows on I:'s base: {same} the same, {len(bad)} different, {len(skipped)} super: rows not built here")
    for b in bad:
        print("  DIFF " + b)
    for s in skipped:
        print("  super " + s)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
