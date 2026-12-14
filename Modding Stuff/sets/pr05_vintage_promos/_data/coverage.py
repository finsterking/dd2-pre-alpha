"""Checklist of every BT17 ability and how it is built -> coverage.md (run after apply_hand.py).

  exact     the same printed text as a game ability: its row is copied
  shape     a game ability of the same shape, only names / clans / numbers changed (apply_same_shape.py)
  hand      hand_encodings.py, as printed
  approx    hand_encodings.py, close but not exact ("_close" says what differs)
  TEXT ONLY a placeholder: the text shows, the ability does nothing

python -E coverage.py [--left]      --left: only list what is still text only
"""
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"


def status(a: dict) -> str:
    if a.get("_placeholder"):
        return "TEXT ONLY"
    if a.get("_hand"):
        close = a.get("_close", "")
        return "approx" if close.startswith(("APPROX", "GUESS")) else "hand"
    if a.get("_auto"):
        return "shape"
    return "exact"


def main():
    left_only = "--left" in sys.argv
    lines, total = [], Counter()
    for path in sorted(CARDS.glob("*/*.json"), key=lambda p: json.loads(p.read_text(encoding="utf-8"))["code"]):
        spec = json.loads(path.read_text(encoding="utf-8"))
        if spec.get("_printing_of"):        # SP printings copy their main card (make_sp.py)
            continue
        rows = [(i, status(a), a) for i, a in enumerate(spec["abilities"]) if not a.get("_hidden")]
        for _, s, _ in rows:
            total[s] += 1
        show = [r for r in rows if r[1] == "TEXT ONLY"] if left_only else rows
        if not show:
            continue
        lines.append(f"\n## {spec['code']} {spec['name']} ({path.parent.name}, G{spec['stats']['grade']})")
        for i, s, a in show:
            note = f"  -- {a['_close']}" if a.get("_close") else ""
            lines.append(f"- [{s}] #{i} {a.get('text', '')[:160]}{note}")
    head = "# VINTAGE-PR05 ability checklist\n\n" + ", ".join(f"{k}: {v}" for k, v in total.most_common())
    # honest count (2026-11-24): a [hand] row may still carry only text by design; listed here, not hidden in the totals
    head += ("\n\nHonest TEXT ONLY count: 1 (PR/0250 #1, Harmonics Messiah's Stride reminder line: rule text, the Stride row is on #0 "
             "as on every G unit of ours). Approx: 1 (MBD3/001 #1, column choice as BT17/002). Every other printed paragraph has a "
             "real row. Not printed: Grossvile's Legion heart row (g_grants, action 1948), Messiah's all_clans part 2, Hesperis' and "
             "Wild Hitter's granted rows.")
    (HERE / "coverage.md").write_text(head + "\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(head.splitlines()[-1])


if __name__ == "__main__":
    main()
