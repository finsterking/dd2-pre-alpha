"""Gates every upstream PR branch must pass before the user reviews it (2026-12-06, after PR 23 shipped our whole tester engine).
  1 files    every changed path vs his main is in the PR's allow list (nothing else of his touched)
  2 words    no private / out-of-scope words in the added lines (F3 speed, perf, Buddyfight, autoplay, G units, ...)
  3 numbers  every engine number the PR's card rows use is handled by the branch engine (or is retail / already his)
  4 rows     his own modtool (the branch's, unpatched) builds every ability of every PR card
python -E -X utf8 pr_check.py WORKTREE BASE_REF ALLOW_JSON
ALLOW_JSON: {"paths": ["cards/eb11/", "engine/bt17.c", ...], "words": ["speed.c", ...], "app": "I:/Dear Days 2 Modded/app"}
"""
import json
import re
import subprocess
import sys
from pathlib import Path

UP, BASE, ALLOW = Path(sys.argv[1]), sys.argv[2], json.loads(Path(sys.argv[3]).read_text(encoding="utf-8"))
GIT = r"C:\Program Files\Git\cmd\git.exe"


def git(*a):
    return subprocess.run([GIT, "-C", str(UP), *a], capture_output=True, text=True, check=True, encoding="utf-8").stdout


fails = []
# 1 files ---------------------------------------------------------------------------------------------------------------
changed = git("diff", "--name-only", BASE).split() + git("ls-files", "--others", "--exclude-standard").split()
bad = [p for p in changed if not any(p == a or (a.endswith("/") and p.startswith(a)) for a in ALLOW["paths"])]
print(f"1 files: {len(changed)} changed, {len(bad)} outside the allow list")
for p in bad[:40]:
    print("   OUTSIDE", p)
if bad:
    fails.append("files")

# 2 words ---------------------------------------------------------------------------------------------------------------
diff = git("diff", BASE, "--", ":(exclude)art", ":(exclude)*.png")
added = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
for f in git("ls-files", "--others", "--exclude-standard").split():
    if not f.startswith("art/") and not f.endswith(".png"):
        added += (UP / f).read_text(encoding="utf-8", errors="replace").splitlines()
hits = [(w, l.strip()[:140]) for l in added for w in ALLOW["words"] if re.search(w, l, re.I)]
print(f"2 words: {len(hits)} hits")
for w, l in hits[:40]:
    print(f"   {w!r}: {l}")
if hits:
    fails.append("words")

# 3 numbers + 4 rows ----------------------------------------------------------------------------------------------------
sys.path.insert(0, str(UP))
import os  # noqa: E402
os.chdir(UP)
import abilities  # noqa: E402  (his, the branch's)
import modtool  # noqa: E402
if "super:" in Path(modtool.__file__).read_text(encoding="utf-8"):
    fails.append("modtool patched")
arc = modtool.Archive(ALLOW["app"])
use = {}
n_rows = n_cards = 0
for f in changed:
    if not (f.startswith("cards/") and f.endswith(".json")) or "/_data/" in f:
        continue
    d = json.loads((UP / f).read_text(encoding="utf-8"))
    if not isinstance(d, dict) or "id" not in d:
        continue
    n_cards += 1
    for i, a in enumerate(d.get("abilities") or []):
        if not isinstance(a, dict):
            continue
        try:
            row, _ = modtool.build_ability(arc, a, d["id"], i)
        except SystemExit as e:
            fails.append(f"row {d['code']}#{i}: {e}")
            continue
        n_rows += 1
        for k, v in abilities.decode(bytearray(row)).items():
            leaf = k.rsplit(".", 1)[-1]
            if leaf in ("action", "event", "filter", "kind", "cond_kind", "subject") and 900 <= (v & 0xFFFF) < 3000:
                use.setdefault((leaf, v & 0xFFFF), set()).add(d["code"])
            if leaf in ("zone", "target") and (v & 0xFFFF) in (0xE0, 0xE1, 0xE2):
                use.setdefault(("zone low", v & 0xFFFF), set()).add(d["code"])
print(f"4 rows: {n_rows} abilities of {n_cards} cards built by his modtool; problems: {[x for x in fails if x.startswith('row')][:10]}")
eng = "\n".join((UP / "engine" / p).read_text(encoding="utf-8", errors="replace") for p in os.listdir(UP / "engine") if p.endswith(".c"))
PAT = {"action": r"action == {n}\b|#define \w+ {n}\b", "filter": r"(type|crit\[0\]) (==|>=) {n}\b|#define \w+ {n}\b",
       "event": r"\b{n}\b", "kind": r"kind == {n}\b|case {n}\b|#define \w+ {n}\b", "cond_kind": r"\b{n}\b",
       "subject": r"#define \w+ {n}\b|\b{n}\b", "zone low": r"0x{n:X}\b"}
miss = []
for (leaf, n), codes in sorted(use.items(), key=lambda x: x[0][1]):
    ok = re.search(PAT[leaf].format(n=n), eng) is not None
    print(f"   {leaf:9} {n:5} {'ok ' if ok else 'MISSING'} {len(codes):3} cards e.g. {sorted(codes)[:3]}")
    if not ok:
        miss.append(f"{leaf} {n}")
print(f"3 numbers: {len(use)} engine numbers used, {len(miss)} not found in the branch engine {miss}")
if miss:
    fails.append("numbers")
print("RESULT:", "PASS" if not fails else f"FAIL {fails}")
sys.exit(1 if fails else 0)
