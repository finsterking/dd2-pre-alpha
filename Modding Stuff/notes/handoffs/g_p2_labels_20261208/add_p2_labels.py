"""2026-12-08 user bug (screenshot, 1.8.51-T): Dragfall, Luard's Stride shows "Select the cost to pay" with no options. Engine log:
"P2 alt Stride cost: labels of card 26407 from card 26408's row #2: NONE (the choice has no options)". The 1972 offer's choice reads
its two option labels from the OFFERED row's "choices" (gc1.c gc1_p2_label_cb); every working 1972 card has them, these 5 do not.
Adds them (option 0 = the normal discard, option 1 = the card's own cost, as G-BT14/014 / G-BT13/006). text_row_gate clause
p2-no-labels finds a missing one.   python -E -X utf8 add_p2_labels.py [--check]"""
import glob
import json
import sys
from pathlib import Path

SETS = Path(__file__).resolve().parents[3] / "sets"
DISCARD = {"en": "Discard cards from hand with a total\ngrade of 3 or greater.", "jp": "手札からグレードの合計が3以上に\nなるようにカードを捨てる"}
LUARD = {"en": "Counter Blast 4 (reduced) & a normal\nunit from your drop to the deck bottom.",
         "jp": "{CB:4}(減少あり)，ドロップゾーンの\nノーマルユニットを山札の下に置く"}
ROZEETA = {"en": "Counter Blast 1 & two \"Musketeer\"\nnormal units from drop to deck bottom.",
           "jp": "{CB:1}，ドロップゾーンの「銃士」を含む\nノーマルユニット２枚を山札の下に置く"}
ESPADA = {"en": "Counter Blast 1 & retire a\n\"Blue Espada Dragon\" from your RC.", "jp": "{CB:1}，{RC}の「ブルーエスパーダ・\nドラゴン」を退却させる"}
WANT = {"G-BT14/008": (2, LUARD), "G-BT14/S03": (2, LUARD), "G-BT12/066": (1, ESPADA), "G-EB02/020": (2, ROZEETA),
        "G-EB02/S11": (2, ROZEETA)}

done = {}
for p in glob.glob(str(SETS / "*" / "cards" / "**" / "*.json"), recursive=True):
    raw = Path(p).read_text(encoding="utf-8")
    s = json.loads(raw)
    if not isinstance(s, dict) or s.get("code") not in WANT:
        continue
    row, alt = WANT[s["code"]]
    a = s["abilities"]
    assert (a[0 if s["code"].startswith(("G-BT14", "G-BT12")) else 1].get("set") or {}).get("steps[0].effects[0].amount") == row, s["code"]
    want = [{"ability": row, "step": 0, "options": [DISCARD, alt]}]
    done[s["code"]] = s.get("choices") == want
    if "--check" not in sys.argv and s.get("choices") != want:
        s["choices"] = want
        Path(p).write_text(json.dumps(s, ensure_ascii=False, indent=2) + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")
        print("labels added:", s["code"], Path(p).name)
assert sorted(done) == sorted(WANT), sorted(set(WANT) - set(done))
print("check:", {k: ("has labels" if v else "MISSING") for k, v in sorted(done.items())} if "--check" in sys.argv else "done")
