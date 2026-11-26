"""Write hand_encodings.HAND into the BT17 specs (texts kept; replaces placeholders and automatic
encodings of those abilities). Run after apply_preview.py / apply_same_shape.py.

python -E apply_hand.py
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from hand_encodings import HAND, HIDDEN, STATS  # noqa: E402
sys.path.insert(0, str(HERE.parents[2] / "tools" / "mod_pipeline"))
from all_clans import all_clans_rows, is_all_clans  # noqa: E402

def _write(path, text):   # 2026-11-24: a spec written seconds before is often being scanned (OSError 22): retry
    import time
    for n in range(40):
        try:
            return path.write_text(text, encoding="utf-8")
        except OSError as e:
            if e.errno != 22 or n == 39:
                raise
            time.sleep(0.25)


done = 0
for path in sorted((HERE.parent / "cards").glob("*/*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    enc = HAND.get(spec["code"])
    hidden = HIDDEN.get(spec["code"])
    stats = STATS.get(spec["code"])
    for i, a in enumerate(spec["abilities"]):   # "This card is from all clans and nations" (tools/mod_pipeline/all_clans.py)
        if not a.get("_hidden") and is_all_clans(a.get("text")) and (enc or {}).get(i, {}).get("from", "D-BT05/039#1") == "D-BT05/039#1":
            _p, _h = all_clans_rows()
            enc, hidden = {**(enc or {}), i: _p}, list(hidden or []) + [_h]
    if not hidden and any(a.get("_hidden") for a in spec["abilities"]):   # a hidden row the import no longer gives (G-TD06/002:
        spec["abilities"] = [a for a in spec["abilities"] if not a.get("_hidden")]   # now flagged) must not stay behind
        _write(path, json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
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
    _write(path, json.dumps(spec, ensure_ascii=False, indent=2) + "\n")
print(f"{done} hand encodings applied")
