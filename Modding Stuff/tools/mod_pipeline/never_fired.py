"""WARNING list (never a stop): built (unparked) AUTO / ACT rows of a G set that never fired in its vgsim hunts
(g-gaps-5 2026-11-30, commander: rows Tristen found dead in game - Chrono Dran Z, the Great Nature end-of-turn retires - were
in the hunt data all along). Reads output/vgsim/<set>_vgsim/hunt_summary.json (+ hunt_legion_summary.json) that the hunt_report
steps write. A row listed here may just be rare in the test decks: check it with a forced vgsim test before calling it a bug.

python -E -X utf8 never_fired.py --set g_bt14_divine_dragon_apocrypha
"""
import argparse
import json
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
PARK = WORK / "notes" / "sets" / "g_parked_abilities.json"


def never_fired(set_name):
    park = json.loads(PARK.read_text(encoding="utf-8"))
    seen, rows = {}, {}
    for name in ("hunt_summary.json", "hunt_legion_summary.json"):
        p = WORK / "output" / "vgsim" / f"{set_name}_vgsim" / name
        if not p.exists():
            continue
        for v in json.loads(p.read_text(encoding="utf-8")).get("abilities", {}).values():
            if v.get("kind") not in (2, 3):                       # AUTO / ACT (hidden kind-0 rows are run by others)
                continue
            key = f"{v['code']} #{v['ability']}"
            rows[key] = v
            seen[key] = seen.get(key, 0) + (v.get("triggered") or 0) + (v.get("offered") or 0) + (v.get("started") or 0)
    return [(k, rows[k]) for k in sorted(rows) if not seen[k] and k.replace(" ", "") not in park]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    a = ap.parse_args()
    dead = never_fired(a.set)
    print(f"never fired: {len(dead)} built (unparked) AUTO / ACT row(s) never triggered in the hunts (warning, not a stop)")
    for k, v in dead:
        why = ", ".join(f"{w} {n}" for w, n in (v.get("why_not") or {}).items()) or "no reason recorded"
        print(f"  {k} {v.get('name', '')}: {why}")


if __name__ == "__main__":
    main()
