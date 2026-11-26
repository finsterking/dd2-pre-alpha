"""2026-11-23 (user: "Yes, move ours"): the author's v10.6.185 (DZ-BT12.2.6) took condition 1013 = "Bomb markers on your opponent's
GC" (D-IB01/007 Chiya). Our legion.c had 1013 = "your vanguard is in Legion" since v10.6.73, and in the add-on engine ours was
checked first, so his Chiya never saw his own condition. Author first: OUR condition moves to 1093 (free in his 2.2.9 engine,
ours and vgsim, checked 2026-11-23).

Rewrites (backups in output/backups/renumber_cond_1013_<time>):
  specs    every sets/*/cards spec: an int 1013 under a condition "kind" (dict key "kind" inside a "conditions" list, or a flat
           "...conditions[N].kind" key)
  sources  sets/*/_data/*.py lines that set it (kind=1013, C_VG_LEGION = 1013, import_super's "else 1013")
  engine   legion.c (mainline + engine_g_test): LEGION_COND_VC_LEGION and its texts; both vgdd2_engine.c dispatch lines;
           tools/addon/make_addon_engine.py's hunk
  vgsim    interp / scenario / audit: 1093 = ours; 1013 stays readable as the old number until every mod is rebuilt
Built mods are not touched: rebuild them after (the tester add-on ships specs, so its next build is right without a rebuild).

python -E -X utf8 renumber_cond_1013.py [--dry-run]
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
OLD, NEW = 1013, 1093
DRY = "--dry-run" in sys.argv
BACKUP = WORK / "output" / "backups" / f"renumber_cond_1013_{time.strftime('%Y%m%d_%H%M%S')}"
SKIP_SETS = {"collabs", "author_vintage"}
counts = {}


def bump(k, n=1):
    counts[k] = counts.get(k, 0) + n


def keep(p):
    dst = BACKUP / p.relative_to(GAME)
    if not DRY and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, dst)


def write(p, text):
    keep(p)
    if not DRY:
        for attempt in range(10):          # a reader (sync / scanner) can hold a file for a moment
            try:
                p.write_bytes(text.encode("utf-8"))
                return
            except OSError:
                time.sleep(0.5)
        p.write_bytes(text.encode("utf-8"))


def walk(obj, in_cond=False):
    n = 0
    if isinstance(obj, dict):
        for k, v in obj.items():
            if v == OLD and not isinstance(v, bool) and ((k == "kind" and in_cond) or re.search(r"conditions\[\d+\]\.kind$", k)):
                obj[k] = NEW
                n += 1
            else:
                n += walk(v, in_cond or k == "conditions")
    elif isinstance(obj, list):
        for v in obj:
            n += walk(v, in_cond)
    return n


def specs():
    for p in sorted((WORK / "sets").glob("*/cards/**/*.json")):
        if p.relative_to(WORK / "sets").parts[0] in SKIP_SETS:
            continue
        raw = p.read_text(encoding="utf-8")
        if str(OLD) not in raw:
            continue
        d = json.loads(raw)
        n = walk(d)
        if n:
            bump("spec values", n)
            bump("spec files")
            write(p, json.dumps(d, ensure_ascii=False, indent=2) + "\n")


def sources():
    pats = [(re.compile(r"kind=1013\b"), "kind=1093"),
            (re.compile(r"(C_THIS_LEGION, C_VG_LEGION, C_OPP_DELETED, C_LEGION_TURN = 1006, )1013\b"), r"\g<1>1093"),
            (re.compile(r"(sets\[key\] = 1006 if f\.get\(\"circle\"\) == 1 else )1013\b"), r"\g<1>1093"),
            (re.compile(r"condition 1013\b"), "condition 1093"), (re.compile(r"/ 1013 \(your vanguard"), "/ 1093 (your vanguard")]
    for p in sorted((WORK / "sets").glob("*/_data/*.py")):
        s = p.read_text(encoding="utf-8")
        t = s
        for rx, rep in pats:
            t = rx.sub(rep, t)
        if t != s:
            bump("set sources")
            write(p, t)


def engine():
    for d in (GAME / "mods" / "shared" / "native" / "donor_bt10_111", WORK / "output" / "engines" / "engine_g_test"):
        p = d / "legion.c"
        raw = p.read_bytes().decode("utf-8")
        t = raw.replace("#define LEGION_COND_VC_LEGION 1013", "#define LEGION_COND_VC_LEGION 1093   /* 1013 until 2026-11-23: the author's v10.6.185 Bomb GC took it */")
        t = re.sub(r"\b1013\b(?=[: ]| \(your)", "1093", t)
        t = t.replace("cond 1013  \"if your vanguard", "cond 1093  \"if your vanguard")
        if t != raw:
            bump("legion.c")
            write(p, t)
        p = d / "vgdd2_engine.c"
        raw = p.read_bytes().decode("utf-8")
        t = raw.replace("    if (kind == 1013)                          /* v10.6.73: your vanguard is in Legion (legion.c) */",
                        "    if (kind == 1093)                          /* v10.6.73 (1013 until 2026-11-23): your vanguard is in Legion (legion.c) */")
        t = t.replace("legion.c: condition 1013 */", "legion.c: condition 1093 */")
        t = t.replace("event 483 + condition 1013 (TD14)", "event 483 + condition 1093 (TD14)")
        if t != raw:
            bump("vgdd2_engine.c")
            write(p, t)
    p = WORK / "tools" / "addon" / "make_addon_engine.py"
    s = p.read_text(encoding="utf-8")
    t = s.replace('"    if (kind == 1013) return legion_vc_condition(ctx);           /* +" + V + ": your vanguard is in Legion (legion.c) */\\n"',
                  '"    if (kind == 1093) return legion_vc_condition(ctx);           /* +" + V + ": your vanguard is in Legion (legion.c; 1013 is his Bomb GC) */\\n"')
    t = t.replace("legion.c: condition 1013 */", "legion.c: condition 1093 */").replace('condition 1013 "your vanguard is in Legion"', 'condition 1093 "your vanguard is in Legion" (1013 until 2026-11-23)')
    if t != s:
        bump("make_addon_engine.py")
        write(p, t)


def vgsim():
    v = WORK / "tools" / "vgsim"
    for name, old, new in (("interp.py", "    if kind == 1013:                                      # mod engine: your vanguard is in Legion",
                            "    if kind in (1093, 1013):                              # mod engine: your vanguard is in Legion (1013 = old number, until every mod is rebuilt)"),
                           ("interp.py", '    1013: ("mod engine: your vanguard is in Legion", "known"),',
                            '    1093: ("mod engine: your vanguard is in Legion", "known"),\n    1013: ("mod engine: your vanguard is in Legion (old number; the author\'s Bomb GC since v10.6.185)", "known"),'),
                           ("scenario.py", "if kind in (1006, 1013):", "if kind in (1006, 1093, 1013):"),
                           ("audit.py", '(1013, "legion.c")', '(1093, "legion.c"), (1013, "legion.c")')):
        p = v / name
        s = p.read_text(encoding="utf-8")
        if old not in s:
            sys.exit(f"vgsim {name}: anchor not found: {old[:60]!r}")
        write(p, s.replace(old, new, 1))
        bump(f"vgsim {name}")


def main():
    specs()
    sources()
    engine()
    vgsim()
    print(("DRY RUN " if DRY else f"backup {BACKUP}\n") + json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
