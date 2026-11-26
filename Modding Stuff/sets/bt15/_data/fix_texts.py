"""Repair the BT15 printed texts in the specs (run before apply_hand.py; quick_fix.py does).

English: typing slips of the DingDongDB records (the wording is otherwise the card's).
Japanese: tools/vintage_text.jp splits a line that is only a reminder "（...）" into its own paragraph, while the English keeps it
inside the ability, so the Japanese text of every card after it sat under the wrong ability (BT13's Lock cards). The reminder goes back on the ability before it.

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
    # 2026-11-11 vgsim textcheck: Desperate Dragon's second ability had its circle written [{VC}]
    ("{AUTO}[{VC}]:[Choose one of your <<Shadow Paladin>> rear-guards and retire it]", "{AUTO}{{VC}}:[Choose one of your <<Shadow Paladin>> rear-guards and retire it]"),
    ("{{RC}}：When this unit attackｓ,", "{{RC}}:When this unit attacks,"), ("[Power] ?3000", "{POWER}3000"),
    ("search you deck", "search your deck"), ("Choose you vanguard", "Choose your vanguard"),
    # slips seen while building the BT15 decks (2026-11-06): DingDongDB's "[Counter-Blast N-card with ...]" costs lost their
    # closing bracket, two headers lost their braces / cost box, "seperate" (the game's own vintage texts write
    # "[{CB:2}-card with "X" in its card name]")
    ('[Counter-Blast 2-card with "Machining" in its card name When', '[{CB:2}-card with "Machining" in its card name] When'),
    ('[Counter-Blast 1-card with "Liberator" in its card name When', '[{CB:1}-card with "Liberator" in its card name] When'),
    ('[Counter-Blast 2-card with "Silver Thorn" in its card name] [Soul-Charge 2,', '[{CB:2}-card with "Silver Thorn" in its card name] Soul-Charge 2,'),
    ("{AUTO}[Counter-Blast 1:When this unit is placed on {GC}", "{AUTO}:[{CB:1}] When this unit is placed on {GC}"),
    ("{AUTO}RC:{SB:1} When this unit boosts", "{AUTO}{{RC}}:[{SB:1}] When this unit boosts"),
    ("seperate", "separate"),
    # 2026-11-14 tester report: DingDongDB dropped "or less" from Rukea BT15/044 (the printed card and the JP say 1 or less)
    ("When a grade 1 <<Shadow Paladin>> is placed on {RC}, and if", "When a grade 1 or less <<Shadow Paladin>> is placed on {RC}, and if"),
    # 2026-11-14 BT15 review: DingDongDB wrote the power icon as words on 006 / S06 / 018 / S11
    ("this unit gets Power+", "this unit gets {POWER}"),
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
