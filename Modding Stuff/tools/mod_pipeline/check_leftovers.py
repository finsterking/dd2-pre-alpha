"""Leftover template parts in hand encodings (2026-11-10, Tankraizer BT17/093: frame D-BT04/052#0 has two conditions, the
encoding replaced the first and the second, "no unit of your opponent in this column", stayed in the row).

For every spec ability built "from" a template row: when the encoding rewrites some conditions / costs / selects / effects
of a step, every template entry of that list BEHIND the last rewritten one that the encoding neither sets nor clears is
listed. A hit is not always a bug (a kept cost may be wanted): read each one against the card text.

python -E -X utf8 check_leftovers.py [SET ...]        (sets/<SET>/cards; default: every set folder)   needs vgsim's card cache
"""
import json
import pickle
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
SLOT = re.compile(r"steps\[(\d+)\]\.(conditions|costs|selects|effects)\[(\d+)\]")
COUNTS = re.compile(r"steps\[(\d+)\]\.(conditions|costs|selects|effects)_count$")


def main():
    sys.path.insert(0, str(WORK / "tools"))   # the cache pickles vgsim's card classes
    db = pickle.loads((WORK / "tools" / "vgsim" / "cache" / "carddb.pkl").read_bytes())
    cards = db["cards"].values() if isinstance(db["cards"], dict) else db["cards"]
    by_code = {c.code: c for c in cards}
    sets = sys.argv[1:] or sorted(p.name for p in (WORK / "sets").iterdir() if (p / "cards").is_dir())
    hits = 0
    for name in sets:
        for path in sorted((WORK / "sets" / name / "cards").glob("**/*.json")):
            spec = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(spec, dict):
                continue
            for i, ab in enumerate(spec.get("abilities") or []):
                frm = ab.get("from")
                if not frm or "#" not in frm:
                    continue
                code, index = frm.rsplit("#", 1)
                base = by_code.get(code)
                if base is None or int(index) >= len(base.abilities):
                    continue
                keys = list(ab.get("entries") or {}) + list(ab.get("set") or {}) + list(ab.get("clear") or [])
                counted = {(int(m.group(1)), m.group(2)) for m in map(COUNTS.match, keys) if m}   # the count was set by hand
                touched = {}
                for key in keys:
                    m = SLOT.match(key)
                    if m:
                        touched.setdefault((int(m.group(1)), m.group(2)), set()).add(int(m.group(3)))
                for (step, kind), done in sorted(touched.items()):
                    if (step, kind) in counted or step >= len(base.abilities[int(index)].st):
                        continue
                    have = len(base.abilities[int(index)].st[step].get(kind, []))
                    left = [k for k in range(max(done) + 1, have)]
                    if left:
                        hits += 1
                        rows = [{a: b for a, b in base.abilities[int(index)].st[step][kind][k].items()
                                 if b and a not in ("card", "ability", "step", "index")} for k in left]
                        print(f"{spec['code']} #{i} {spec.get('name')}: from {frm}, step {step} {kind} {left} kept from the template: {rows}")
                        print(f"    text: {(ab.get('text') or '')[:200]}")
    print(f"{hits} leftover(s)")


if __name__ == "__main__":
    main()
