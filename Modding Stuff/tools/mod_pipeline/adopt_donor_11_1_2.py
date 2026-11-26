"""Donor package DZ-BT11.1.2 (their engine 10.6.43-48, tag dd2fan.42). The package is read only, install.exe is never run.
It ships our BT12 / TD12 / EB07 / EB08 (contribution zip 0.1.8-0.1.5) with the author's edits (mostly Lock), and BT11 text fixes.

Cards: three-way compare (ours, the zip we sent, theirs) found no ability we changed after the zip, so every ability row of theirs
that differs from ours is their edit and wins. They go into sets/<set>/_data/donor_11_1_2.json ({code: {"rows": {index: row},
"fields": {...}}}) and each set's apply_hand.py applies them after HAND, so a rebuild keeps them. Fields: "choices" (EB07/034),
"names" (their Chinese names). Their extra rows (BT12/005, S05: a hidden 5th step) become hidden rows.
The engine merge (git merge-file against references/donor_dzbt11_0_9) and navpic.c's switch to our plate numbering were done by
hand on 2026-11-03: see notes/donors/donor_11_1_2_adopted_20261103.md.

Safe to re-run: rows already in the file are kept (a spec that apply_hand already gave their row compares equal), new
differences are added, and "fields" always hold their choices and names.

python -E -X utf8 adopt_donor_11_1_2.py
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
PACKAGE = Path.home() / "Downloads" / "VGDD2-Fan-Mod-DZ-BT11.1.2" / "VGDD2-Fan-Mod-DZ-BT11.1.2" / "data"
SETS = ("bt11", "bt12", "eb07")
FIELDS = ("choices", "names")
# Their installer builds all their sets in one batch, so a row may copy a fan card's row; our mods build against the game
# alone. Such entries point at the game row the fan row was made from, with the same settings.
LOCAL_FIXES = {
    ("BT12/004", "0"): {"entries": {"steps[0].costs[1]": "D-BT12/095#0:steps[0].costs[0]"},      # was DZ-BT09/016#1's cost,
                        "set": {"steps[0].costs[1].grade": 1}},                                 # = that row + grade 1
}


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items() if not k.startswith("_")}
    if isinstance(x, list):
        return [clean(v) for v in x]
    return x


def main():
    package = json.loads((PACKAGE / "package.json").read_text(encoding="utf-8"))
    theirs = {c["code"]: json.loads((PACKAGE / c["spec"]).read_text(encoding="utf-8")) for c in package["cards"]}
    for key in SETS:
        target = WORK / "sets" / key / "_data" / "donor_11_1_2.json"
        out = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
        for path in sorted((WORK / "sets" / key / "cards").glob("*/*.json")):
            ours = json.loads(path.read_text(encoding="utf-8"))
            t = theirs.get(ours.get("code"))
            if not t or "abilities" not in ours:
                continue
            entry = out.get(ours["code"], {})
            printed = sum(1 for a in ours["abilities"] if not a.get("_hidden"))
            rows = entry.get("rows", {})
            for i, row in enumerate(t["abilities"]):
                mine = ours["abilities"][i] if i < len(ours["abilities"]) else None
                if mine is None or clean(mine) != clean(row):
                    rows[str(i)] = {**row, "_hidden": True} if i >= printed else row
            for (code, i), fix in LOCAL_FIXES.items():
                if code == ours["code"] and i in rows:
                    row = rows[i]
                    rows[i] = {**row, "entries": {**row.get("entries", {}), **fix.get("entries", {})},
                               "set": {**row.get("set", {}), **fix.get("set", {})}}
            if rows:
                entry["rows"] = rows
            fields = {f: t[f] for f in FIELDS if t.get(f)}
            if fields:
                entry["fields"] = fields
            if entry:
                out[ours["code"]] = entry
        target.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(key, len(out), "cards,", sum(len(e.get("rows", {})) for e in out.values()), "rows,",
              sum(len(e.get("fields", {})) for e in out.values()), "fields ->", target.name)


if __name__ == "__main__":
    main()
