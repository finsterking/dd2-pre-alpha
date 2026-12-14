"""EB11 Witch overcall fix PR (card-fixer 2026-12-06, user bug via commander). Builds branch eb11-witch-overcall in
authors_repo/wt-eb11-witch off his origin/main: in his EB11/001, EB11/S01 (ability 1) and EB11/004 (ability 2) the CB2 ACT
becomes ours (sets/eb11 hand_encodings.opp_reveal_overcall): the opponent reveals 10 / 5, must choose grade 0s and calls them
over the chosen RCs (his G-FC02/028 shape: action 8, action 174 slot N, select place 20 + N, chooser 1). His texts and every
other field stay; no engine file (place 20-29 = his place_hook, 174 / 8 retail). Nothing is committed or pushed here.
python -E -X utf8 make_upstream_eb11_witch.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
REPO = WORK / "authors_repo" / "VGDD2-Fan-Mod"
UP = WORK / "authors_repo" / "wt-eb11-witch"
BRANCH, BASE = "eb11-witch-overcall", "origin/main"
GIT = r"C:\Program Files\Git\cmd\git.exe"
FILES = {"EB11/001": ("cards/eb11/EB11_001_mesmerizing_witch_fianna.json", 1),
         "EB11/S01": ("cards/eb11_sp/EB11_S01_mesmerizing_witch_fianna.json", 1),
         "EB11/004": ("cards/eb11/EB11_004_cultus_witch_rias.json", 2),
         "EB11/006": ("cards/eb11/EB11_006_inspection_witch_deirdre.json", 0),
         "EB11/014": ("cards/eb11/EB11_014_witch_of_precious_stones_dana.json", 0)}
PRIVATE = ("card-fixer", "vgsim", "add-on", "1.8.4")   # words our notes may carry that do not belong in his repo


def git(*a, cwd=REPO):
    return subprocess.run([GIT, "-C", str(cwd), *a], capture_output=True, text=True, check=True, encoding="utf-8").stdout


if not UP.exists():
    git("worktree", "add", "-b", BRANCH, str(UP), BASE)
ours = {}
for p in (WORK / "sets" / "eb11" / "cards").glob("**/*.json"):
    s = json.loads(p.read_text(encoding="utf-8"))
    if isinstance(s, dict) and s.get("code") in FILES:
        ours[s["code"]] = s
for code, (rel, idx) in FILES.items():
    f = UP / rel
    raw = f.read_text(encoding="utf-8")
    his = json.loads(raw)
    mine = json.loads(json.dumps({k: v for k, v in ours[code]["abilities"][idx].items()
                                  if k not in ("text", "text_jp", "_hand", "_hidden", "_close")}))
    old = his["abilities"][idx]
    hs, ms = old.get("set") or {}, mine.get("set") or {}
    for k in [k for k in ms if k.endswith("filter_value") and k in hs]:   # his name-part numbers (our Witch 410 = his 488)
        ms[k] = hs[k]
    new = {**mine, "text": old.get("text", ""), "text_jp": old.get("text_jp", "")}
    for k in ("_source",):
        if k in old:
            new[k] = old[k]
    assert not any(w in json.dumps(new) for w in PRIVATE), code
    his["abilities"][idx] = new
    ind = len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip(" ")) or 1
    out = json.dumps(his, ensure_ascii=False, indent=ind) + ("\n" if raw.endswith("\n") else "")
    f.write_text(out.replace("\n", "\r\n") if "\r\n" in raw else out, encoding="utf-8", newline="")
    print("patched", rel, "ability", idx)
print(git("status", "--short", cwd=UP))
