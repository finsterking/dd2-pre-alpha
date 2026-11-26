"""Repair the TD13 printed texts in the specs (run before apply_hand.py; quick_fix.py does). DingDongDB's TD13 records have ?Genesis? for the clan brackets,
spaces inside the circle marks, and a plain [Shield] mark.

python -E -X utf8 fix_texts.py
"""
import json
import re
from pathlib import Path

CARDS = Path(__file__).resolve().parent.parent / "cards"


def fix(t):
    t = t.replace("?Genesis?", "<<Genesis>>").replace("{AUTO}( VC) ", "{AUTO}{{VC}}")
    t = re.sub(r"\( ?(VC/RC|VC|RC)\) ?: ?", lambda m: "{" + "/".join("{" + x + "}" for x in m.group(1).split("/")) + "}:", t)
    t = t.replace("[Shield]  +5000", "{SHIELD}5000").replace("({i:38} )", "({i:38})")
    t = re.sub(r"(\{SC:\d\}) ([.,])", r"\1\2", t)
    t = re.sub(r"^(\{AUTO\}(?:\{\{[A-Z/{}]+\}\})?:)(\{[CS]B:\d\}) ", r"\1[\2] ", t)
    return t


n = 0
for path in sorted(CARDS.glob("*/*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    for a in spec["abilities"]:
        new = fix(a["text"])
        if new != a["text"]:
            a["text"] = new
            n += 1
    path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(n, "texts fixed")
