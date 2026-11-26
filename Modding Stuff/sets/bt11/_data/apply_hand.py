"""Write hand_encodings.HAND into the BT11 / TD10 / TD11 specs (texts kept; replaces placeholders and automatic
encodings of those abilities). Run after apply_preview.py / apply_same_shape.py.

python -E apply_hand.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hand_encodings import AFTER_DONOR, HAND, HIDDEN, STATS  # noqa: E402

# the original author's rows from package DZ-BT10.1.13 (adopt_donor_1_13.py): they tested and fixed these, so they win over HAND
DONOR = {code: {int(i): row for i, row in rows.items()}
         for code, rows in json.loads((HERE / "donor_1_13_rows.json").read_text(encoding="utf-8")).items()}

# the original author's edits from package DZ-BT11.1.2 (tools/mod_pipeline/adopt_donor_11_1_2.py): their rows win over HAND,
# extra rows are hidden rows, "fields" (choices, Chinese names) go on the spec
DONOR_11_1_2 = json.loads((HERE / "donor_11_1_2.json").read_text(encoding="utf-8"))

done = 0
for path in sorted((HERE.parent / "cards").glob("*/*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    enc = {**HAND.get(spec["code"], {}), **DONOR.get(spec["code"], {}),
           **AFTER_DONOR.get(spec["code"], {})}     # our exe-check fixes on their rows win over both
    hidden = HIDDEN.get(spec["code"])
    stats = STATS.get(spec["code"])
    donor = DONOR_11_1_2.get(spec["code"], {})
    if not enc and not hidden and not stats and not donor:
        continue
    if stats:                                    # extra card stats (e.g. deck_limit 16)
        spec["stats"].update(stats)
    if hidden:          # granted rows go after the printed abilities (drop an earlier run's hidden rows first)
        spec["abilities"] = [a for a in spec["abilities"] if not a.get("_hidden")]
        spec["abilities"] += [{**h, "text": "", "text_jp": "", "_hidden": True, "_hand": True} for h in hidden]
    for i, e in enc.items():
        a = spec["abilities"][i]
        spec["abilities"][i] = {**e, "text": a["text"], "text_jp": a.get("text_jp", ""), "_hand": True}
        done += 1
    for i, row in donor.get("rows", {}).items():
        if int(i) == len(spec["abilities"]):
            spec["abilities"].append(row)
        else:
            spec["abilities"][int(i)] = row
        done += 1
    spec.update(donor.get("fields", {}))
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{done} hand encodings applied")
