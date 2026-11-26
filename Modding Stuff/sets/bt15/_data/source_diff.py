"""Every BT15 ability beside the printed text of the game abilities its row was copied from ("from" and "entries"),
to catch rows whose source says something slightly different (Tidal Assault: "attacked" vs "attacked a vanguard").

python -E -X utf8 source_diff.py [clan ...] > source_diff.txt
"""
import difflib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[3]
TOOLS = HERE.parents[2] / "tools"
sys.path[:0] = [str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

modtool.set_home(tempfile.mkdtemp(prefix="bt15_diff_"), str(GAME))
arc = modtool.Archive(modtool.APP_DIR)
en = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
ids = modtool.code_ids(arc)


def real_text(ref):
    code, _, k = ref.partition("#")
    cid = ids.get(code)
    if cid is None:
        return None
    s = en.sections[4 + int(k or 0)]
    return abilities.plain(s.get(cid)).replace("\u0001", "") if isinstance(s, tbb.Mtbl) and s.get(cid) else ""


def words(t):
    return re.findall(r"\{[^}]*\}|[\w'<>-]+|[^\s\w]", t or "")


def diff(a, b):
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            out.append(f"[{' '.join(a[i1:i2])} -> {' '.join(b[j1:j2])}]")
    return " ".join(out)


for folder in sorted(p for p in (HERE.parent / "cards").iterdir() if p.is_dir()):
    if sys.argv[1:] and folder.name not in sys.argv[1:]:
        continue
    print(f"\n######## {folder.name}")
    specs = [json.loads(p.read_text(encoding="utf-8")) for p in folder.glob("*.json")]
    for s in sorted(specs, key=lambda s: s["code"]):
        if s.get("_printing_of"):
            continue
        for i, a in enumerate(s["abilities"]):
            refs = [a["from"]] if a.get("from") else []
            refs += sorted({v.split(":")[0] for v in a.get("entries", {}).values() if isinstance(v, str)} - set(refs))
            if a.get("_hidden"):
                print(f"\n{s['code']} #{i} (hidden) {a.get('_note', '')}  <- {', '.join(refs)}")
                continue
            print(f"\n{s['code']} #{i} {s['name']}\n  OURS  {a.get('text', '')}")
            if a.get("_note") or a.get("_close"):
                print(f"  NOTE  {a.get('_note', '')} {a.get('_close', '')}")
            for r in refs:
                t = real_text(r)
                print(f"  {r}: {t}")
                if t:
                    print(f"    DIFF {diff(words(t), words(a.get('text', '')))}")
            if a.get("set"):
                print(f"  SET   {a['set']}")
