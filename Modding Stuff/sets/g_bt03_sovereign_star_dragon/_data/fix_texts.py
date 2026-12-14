"""Repair the G-BT03 printed texts (BT17 list kept) in the specs (run before apply_hand.py; quick_fix.py does).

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
    ("{{RC}}：When this unit attackｓ,", "{{RC}}:When this unit attacks,"), ("[Power] ?3000", "{POWER}3000"),
    ("search you deck", "search your deck"), ("Choose you vanguard", "Choose your vanguard"),
    # Legion seal: text icon {i:55} = the "LEGION 20000" seal (tools/mod_pipeline/build_text_icons.py: 55-59 = 20000, 21000,
    # 22000, 23000, 26000; the user's VCC seals, 2026-11-06). DingDongDB writes "[Legion 20000]" / "[Legion]"; until 0.1.5 the
    # texts used the D-Legion badge {i:50} and the word, so those forms are rewritten too. In the body the word stays plain.
    ('[Legion 20000]"', '{i:55} "'), ('{i:50}Legion 20000 "', '{i:55} "'), ('"(If your opponent', '" (If your opponent'),
    ('[Legion 22000]"', '{i:57} "'),                                  # G-BT03/006 The X: the 22000 seal (icon 56)
    ("):{REST} this unit, and put this unit on the top of your deck]", "):[{REST} this unit, and put this unit on the top of your deck]"),   # G-BT03/054
    ("[{CB:1} & Rest] this unit]", "[{CB:1} & {REST} this unit]"),   # G-BT03/097 (DingDongDB slip)
    ("[Legion]", "Legion"), ("{i:50}Legion", "Legion"),
    ("{{RC}};When", "{{RC}}:When"),
    # BT17 DingDongDB slips (2026-11-09)
    ("[Power] *2000", "{POWER}2000"), ("[Power] *5000", "{POWER}5000"), ("gets [Power]  +3000", "gets {POWER}3000"),
    ("this unit's [Power]  is", "this unit's {i:11} is"),
    # BT17 / TD17 DingDongDB slips (2026-11-07)
    ("{REST} this unit ＆ Choose a card from your hand, and discard it] Draw a card.",
     "[{REST} this unit & Choose a card from your hand, and discard it] Draw a card."),
    ("This unit gets [Power]  +1000 until end of turn.", "This unit gets {POWER}1000 until end of turn."),
    ("this unit gets [Power] *3000 until end of that battle.", "this unit gets {POWER}3000 until end of that battle."),
    ("{AUTO}RC:[Put this unit into your soul] If your vanguard is Legion", "{ACT}{{RC}}:[Put this unit into your soul] If your vanguard is Legion"),
    ("{ACT}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000", "{AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000"),
    ("if the battle opponent's [Power]  is 12000", "if the battle opponent's {i:11} is 12000"),
    # 2026-11-11 vgsim textcheck: Pinot Blanc's cost lost its brackets and its zone
    ("{AUTO}Drop zone:{CB:1} When your vanguard Legion,", "{AUTO}{Drop Zone}:[{CB:1}] When your vanguard Legion,"),
    # 2026-11-25 bug report: the EN print of G-BT03/029 Barbtruc drops JP 山札から; the row (Super 5466) is "from your deck"
    ("[Put this unit on the bottom of your deck] When this unit is placed on {RC}, you may",
     "[Put this unit on the bottom of your deck] When this unit is placed on {RC} from your deck, you may"),
]
JP_FIXES = [("【双闘20000】", "{i:55} "), ("【双闘22000】", "{i:57} "), ("{i:50}双闘20000 ", "{i:55} "), ("【双闘】", "双闘"), ("{i:50}双闘", "双闘")]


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
        if rec and "Updated" in (rec.get("txt") or ""):      # errata: the spec holds the printed text (make_specs.OLD_TEXT)
            rec = None
        printed = [a for a in spec["abilities"] if not a.get("_hidden")]
        jp = jp_paragraphs(rec.get("txtJa")) if rec else []
        if printed and jp and len(jp) != len(printed):
            bad.append(f"{spec['code']}: {len(printed)} English, {len(jp)} Japanese")
        before = json.dumps(printed, ensure_ascii=False)
        if spec["code"] == "G-BT03/018" and len(printed) == 2 and printed[1]["text"].startswith("(The deleted"):
            # the reminder line is #0's; DingDongDB's 3rd line (the printed 2nd ability) was dropped (g-gaps-7 2026-11-30)
            printed[0]["text"] += " " + printed[1]["text"]
            printed[1]["text"] = "{AUTO}{{VC}}:When this unit attacks a vanguard, this unit gets {POWER}2000 until end of that battle."
        for k, a in enumerate(printed):
            for wrong, right in EN_FIXES:
                a["text"] = a["text"].replace(wrong, right)
            if k < len(jp) and len(jp) == len(printed):
                a["text_jp"] = jp[k]
            for wrong, right in JP_FIXES:
                a["text_jp"] = a.get("text_jp", "").replace(wrong, right)
            # G era markup as the game's own G cards (D-SS03/001, DZ-BT06/005): {GB:n} badge, {i:30} Stride icon
            a["text"] = re.sub(r"\[Generation Break (\d)\]", r"{GB:\1}", a["text"]).replace("[Stride]", "{i:30}").replace("zone)::", "zone):")
            a["text_jp"] = re.sub(r"【Gブレイク】\((\d)\)", r"{GB:\1}", a["text_jp"]).replace("【超越】", "{i:30}")
            # Legion seals (build_text_icons.py: icons 55-59 = 20000, 21000, 22000, 23000, 26000); DingDongDB writes "[Legion 21000]" (G-EB01/010, G-BT03/015)
            a["text"] = re.sub(r'\[Legion (2[01236])000\] ?"', lambda m: "{i:%d} \"" % {"20": 55, "21": 56, "22": 57, "23": 58, "26": 59}[m.group(1)], a["text"])
            a["text_jp"] = re.sub(r"【双闘(2[01236])000】", lambda m: "{i:%d} " % {"20": 55, "21": 56, "22": 57, "23": 58, "26": 59}[m.group(1)], a["text_jp"])
            # "[Power] +5000" = the {POWER} badge; any other "[Power]" (a comparison) = the power icon {i:11}, as BT17 (2026-11-13, G-EB01)
            a["text"] = re.sub(r"\[Power\] *\+?(\d)", r"{POWER}\1", a["text"]).replace("[Power]", "{i:11}")
            # "]:{CB:1}-card with X]" lost its "[" and "X"in lost a space (DingDongDB slips, G-EB01/018, G-FC01/022)
            a["text"] = re.sub(r":\{(CB|SB):(\d)\}-card with", r":[{\1:\2}-card with", a["text"]).replace('"in its', '" in its')
        if json.dumps(printed, ensure_ascii=False) != before:
            changed += 1
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{changed} specs changed")
    for line in bad:
        print("  text counts differ,", line)


if __name__ == "__main__":
    main()
