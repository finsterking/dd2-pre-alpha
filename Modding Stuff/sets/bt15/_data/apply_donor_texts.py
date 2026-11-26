"""The author's rechecked BT15 texts (donor DZ-BT12.1.1, 2026-11-15) over ours: official EN flavor on every card, EN text of
011 / 051 "placed on (RC) from your deck" (printed cards), 016 #1 lock reminder, the Lord paragraph of 005 / 008 + SPs (here
on the hidden Lord row #3, theirs is printed #3: the same index) and the JP texts re-aligned under it. Run after make_sp.py
(quick_fix.py does). donor_texts_20261115.json is a snapshot of upstream cards/bt15 + bt15_sp at 2bbb3e9 (`--snapshot`
writes it again from Modding Stuff/authors_repo/VGDD2-Fan-Mod origin/main).

python -E -X utf8 apply_donor_texts.py [--snapshot]
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CARDS = HERE.parent / "cards"
SNAP = HERE / "donor_texts_20261115.json"
UP = HERE.parents[2] / "authors_repo" / "VGDD2-Fan-Mod"


def snapshot():
    names = subprocess.run(["git", "ls-tree", "--name-only", "origin/main", "cards/bt15/", "cards/bt15_sp/"], cwd=UP,
                           capture_output=True, text=True, check=True).stdout.split()
    out = {}
    for n in names:
        if not n.endswith(".json"):
            continue
        s = json.loads(subprocess.run(["git", "show", f"origin/main:{n}"], cwd=UP, capture_output=True, check=True).stdout)
        out[s["code"]] = {"flavor": s.get("flavor", ""),
                          "abilities": {str(i): [a.get("text", ""), a.get("text_jp", "")]
                                        for i, a in enumerate(s["abilities"]) if a.get("text")}}
    SNAP.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(out)} cards -> {SNAP.name}")


def main():
    if "--snapshot" in sys.argv:
        snapshot()
    theirs = json.loads(SNAP.read_text(encoding="utf-8"))
    changed = 0
    for path in sorted(CARDS.glob("*/*.json")):
        spec = json.loads(path.read_text(encoding="utf-8"))
        t = theirs.get(spec["code"])
        if not t:
            continue
        before = json.dumps(spec, ensure_ascii=False)
        if t["flavor"]:
            spec["flavor"] = t["flavor"]
        for i, (en, jp) in t["abilities"].items():
            i = int(i)
            if i < len(spec["abilities"]):
                spec["abilities"][i]["text"] = en
                spec["abilities"][i]["text_jp"] = jp
        if json.dumps(spec, ensure_ascii=False) != before:
            changed += 1
            path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"donor texts: {changed} specs changed")


if __name__ == "__main__":
    main()
