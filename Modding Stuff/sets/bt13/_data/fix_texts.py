"""Repair the BT13 printed texts in the specs (run before apply_hand.py; quick_fix.py does).

English: typing slips of the DingDongDB records (the wording is otherwise the card's).
Japanese: tools/vintage_text.jp splits a line that is only a reminder "（...）" into its own paragraph, while the English keeps it
inside the ability, so the Japanese text of every card after it sat under the wrong ability (Lock's reminder on Ramiel, Daiyusha,
Cocytus, Leo-pald, Ethics Buster, Chaos Breaker, Knight of Entropy, Palladium). The reminder goes back on the ability before it.

python -E -X utf8 fix_texts.py
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
sys.path.insert(0, str(HERE.parents[2] / "tools"))
import vintage_text as vt  # noqa: E402

EN_FIXES = [
    ("[Power]  is", "{i:11} is"), ("hand. and discard", "hand, and discard"), ("in you damage zone", "in your damage zone"),
    ("and you opponent has", "and your opponent has"), ("choose two or your", "choose two of your"), ("& Rest] this unit]", "& {REST} this unit]"),
    ("{{RC}}: When", "{{RC}}:When"), ('retire this unit.""{AUTO}', 'retire this unit." and "{AUTO}'),
    ('Ramiel "Яeverse" in your damage', 'Ramiel "Яeverse"" in your damage'),
]


def jp_paragraphs(text):
    out = []
    for p in vt.jp(text):
        if out and re.match(r"^[（(]", p) and not p.startswith(("（あなたは", "(You may")):
            out[-1] += p
        else:
            out.append(p)
    return out


def main():
    data = json.loads((HERE / "dingdongdb.json").read_text(encoding="utf-8"))
    changed = 0
    bad = []
    for path in sorted(CARDS.glob("*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        rec = next((r for r in data.get(spec["code"] + "EN", []) if r.get("lang") == "jp"), None)
        rec = rec or next((r for r in data.get(spec["code"] + "EN", []) if r.get("txtJa")), None)
        printed = [a for a in spec["abilities"] if not a.get("_hidden")]
        jp = jp_paragraphs(rec.get("txtJa")) if rec else []
        if printed and jp and len(jp) != len(printed):
            bad.append(f"{spec['code']}: {len(printed)} English, {len(jp)} Japanese")
        before = json.dumps(printed, ensure_ascii=False)
        for k, a in enumerate(printed):
            for wrong, right in EN_FIXES:
                a["text"] = a["text"].replace(wrong, right)
            if k < len(jp) and len(jp) == len(printed):
                a["text_jp"] = jp[k]
        if json.dumps(printed, ensure_ascii=False) != before:
            changed += 1
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{changed} specs changed")
    for line in bad:
        print("  text counts differ,", line)


if __name__ == "__main__":
    main()
