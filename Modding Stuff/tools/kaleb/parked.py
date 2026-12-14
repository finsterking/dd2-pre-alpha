"""Kaleb's Customs: every paragraph that is still a text-only row, with the engine piece it waits for (plan pieces A-G in
notes/sets/kaleb_customs_plan_20261210.md; N = needs a new name part, H = hand-encode later from existing rows, no new piece).
Writes notes/sets/kaleb_parked_abilities.json and checks it against the specs: every text-only paragraph listed, nothing extra.
Kaleb's own list: never add these to notes/sets/g_parked_abilities.json (that file gates the tester add-on's installs).

python -X utf8 parked.py
"""
import json
import sys
from pathlib import Path

MS = Path(__file__).resolve().parents[2]
TEXT_ONLY = "D-BT05/039#1"          # apply_preview's text-only placeholder row
PARKED = {   # 2026-12-10 user report: every N / H / B / D row encoded (kaleb_clan.c Forerunner, 2794, 2793, 932); only G is left
}
NOT_BUILT = {}    # 2026-12-11: the G Orders GS-TD01/020 / GS-TD02/020 are built (piece G, kaleb_clan.c)


def main():
    text_only = {}
    for spec in sorted(MS.glob("sets/kaleb_gstd0*/cards/*/*.json")):
        s = json.loads(spec.read_text(encoding="utf-8"))
        for i, a in enumerate(s["abilities"]):
            if a.get("from") == TEXT_ONLY and not a.get("_hand") and a.get("text"):
                text_only.setdefault(s["code"], set()).add(i)
    listed = {c: set(v) for c, v in PARKED.items()}
    problems = [f"{c}#{i} is text-only but not listed" for c, v in text_only.items() for i in v - listed.get(c, set())]
    problems += [f"{c}#{i} is listed but has a row" for c, v in listed.items() for i in v - text_only.get(c, set())]
    out = {"_about": "Kaleb's Customs paragraphs still text-only, by engine piece (A-G: notes/sets/kaleb_customs_plan_20261210.md; "
                     "N new name part; H hand-encode from existing rows). Written by tools/kaleb/parked.py.",
           "not_built": NOT_BUILT,
           "parked": {c: {str(i): {"piece": p, "why": w} for i, (p, w) in sorted(v.items())} for c, v in PARKED.items()}}
    (MS / "notes" / "sets" / "kaleb_parked_abilities.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    by = {}
    for v in PARKED.values():
        for p, _ in v.values():
            by[p] = by.get(p, 0) + 1
    print("parked by piece:", dict(sorted(by.items())), "| not built:", sorted(NOT_BUILT))
    if problems:
        sys.exit("MISMATCH:\n  " + "\n  ".join(problems))
    print("OK: the list matches every text-only paragraph in the specs")


if __name__ == "__main__":
    main()
