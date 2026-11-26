"""Write hand_encodings.HAND into the EB06 / EB09 specs (texts kept; replaces placeholders and automatic
encodings of those abilities). Run after apply_preview.py / apply_same_shape.py.

python -E apply_hand.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hand_encodings import HAND, HIDDEN, STATS  # noqa: E402

done = 0
for path in sorted((HERE.parent / "cards").glob("*/*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    enc = HAND.get(spec["code"])
    hidden = HIDDEN.get(spec["code"])
    stats = STATS.get(spec["code"])
    if not enc and not hidden and not stats:
        continue
    if stats:                                    # extra card stats (e.g. deck_limit 16)
        spec["stats"].update(stats)
    enc = enc or {}
    if hidden:          # granted rows go after the printed abilities (drop an earlier run's hidden rows first)
        spec["abilities"] = [a for a in spec["abilities"] if not a.get("_hidden")]
        spec["abilities"] += [{**h, "text": "", "text_jp": "", "_hidden": True, "_hand": True} for h in hidden]
    for i, e in enc.items():
        a = spec["abilities"][i]
        spec["abilities"][i] = {**e, "text": a["text"], "text_jp": a.get("text_jp", ""), "_hand": True}
        done += 1
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"{done} hand encodings applied")
