"""Engine numbers as the SHIPPED engine reads them (2026-12-07, after the 1013 bug).

The author's v10.6.185 took condition 1013 (Bombs on the opponent's GC); ours moved to 1093, but 7 G rows kept 1013 and
vgsim kept reading 1013 as Legion ("old number"), so no fight could show it. This reads the assembled add-on engine source
(output/addon/engine_vtNN/src = his source + our hunks + G pieces, the DLL the pack ships) and gives:
  claims()        {(space, n): {piece .c}} for condition / action / event / filter numbers: code (`kind == N`, ranges), #defines
                  (*COND* / *ACT* / *EV* / *FILTER*) and the pieces' header docs ("condition 1013  the Bomb markers ...")
  alias_splits()  vgsim branches (interp / engine `kind in (...)`, `a in (...)`) that read several numbers alike while the
                  engine sends them to different pieces (the 1093 / 1013 shape); branches gated by engine_at_least / g_test or
                  that test the number again inside are fine
  mod_number()    the numbers only an engine piece can give a meaning (the exe stops below these)
"""
from __future__ import annotations

import os
import re
from collections import defaultdict
from pathlib import Path

from . import carddb as cdb

SPACE = {"cond": "condition", "condition": "condition", "conditions": "condition", "action": "action", "actions": "action",
         "event": "event", "events": "event", "filter": "filter", "filters": "filter"}
DOC = re.compile(r"\b(conditions?|cond|actions?|events?|filters?)\s+(\d{3,4})((?:\s*(?:/|,|and|-)\s*\d{3,4})*)")
CODE = {"condition": (r"\bkind\s*==\s*(\d{4})\b",), "action": (r"\b(?:action|a)\s*==\s*(\d{3,4})\b",),
        "event": (r"\bev\s*==\s*(\d{3,4})\b", r"\bevent\s*==\s*(\d{3,4})\b"), "filter": (r"\b(?:type|crit\[0\])\s*==\s*(\d{3,4})\b",)}
RANGE = {"condition": r"\bkind\s*>=\s*(\d{4})\s*&&\s*kind\s*<=\s*(\d{4})",
         "event": r"\bev\s*>=\s*(\d{3,4})\s*&&\s*ev\s*<=\s*(\d{3,4})",
         "action": r"\b(?:action|a)\s*>=\s*(\d{3,4})\s*&&\s*(?:action|a)\s*<=\s*(\d{3,4})"}
DEFINE = re.compile(r"#define\s+(\w+)\s+(\d{3,4})\b")
DEFINE_SPACE = (("condition", re.compile(r"COND")), ("action", re.compile(r"(?<![A-Z])ACT|ACTION")),
                ("event", re.compile(r"(?<![A-Z])EV(?![A-Z])|EVENT")), ("filter", re.compile(r"FILTER|FLT")))
TAG = re.compile(r"\b([a-z0-9_]+\.c)\b")
VGSIM_BRANCH = (("kind", "condition"), ("a", "action"), ("tev", "event"), ("t", "filter"))


def mod_number(space, n):
    """shortcut: the exe's own numbers end below these (conditions < 1000; actions / events / filters < 900 are mostly the
    exe's, the author's few mod numbers there are not judged); upgrade with an exe number table when one exists"""
    return n >= (1000 if space == "condition" else 900)


def shipped_src():
    """VGSIM_ENGINE_SRC, else the Tristen add-on engine make_addon_engine.py builds now (engine_<ADDON_VERSION>/src)"""
    if os.environ.get("VGSIM_ENGINE_SRC"):
        return Path(os.environ["VGSIM_ENGINE_SRC"])
    m = re.search(r'^ADDON_VERSION = "(vt\d+)"', (cdb.WORK / "tools" / "addon" / "make_addon_engine.py")
                  .read_text(encoding="utf-8"), re.M)
    src = cdb.WORK / "output" / "addon" / f"engine_{m[1]}" / "src" if m else None
    return src if src is not None and src.is_dir() else None


def claims(src):
    """{(space, n): {piece}}; a vgdd2_engine.c line counts for the piece its comment names (it is the dispatcher)"""
    out = defaultdict(set)
    for p in sorted(Path(src).glob("*.c")):
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.lstrip().startswith(("*", "/*", "//")):     # a comment line (block comment continuation: the header docs)
                code, comment = "", line
            else:
                code, _, comment = line.partition("/*")
                code = code.split("//")[0]
            piece = p.name
            if p.name == "vgdd2_engine.c":
                named = [t for t in TAG.findall(line) if t != p.name]
                piece = named[0] if named else p.name
            for space, rxs in CODE.items():
                for rx in rxs:
                    for n in re.findall(rx, code):
                        out[(space, int(n))].add(piece)
            for space, rx in RANGE.items():
                for lo, hi in re.findall(rx, code):
                    for n in range(int(lo), int(hi) + 1):
                        out[(space, n)].add(piece)
            for name, n in DEFINE.findall(code):
                space = next((s for s, rx in DEFINE_SPACE if rx.search(name)), None)
                if space:
                    out[(space, int(n))].add(piece)
            if piece != "vgdd2_engine.c":                # the dispatcher's own long comments are history, not claims
                for word, n, more in DOC.findall(comment if code.strip() else line):
                    for x in [n, *re.findall(r"\d{3,4}", more)]:
                        out[(SPACE[word], int(x))].add(piece)
    return out


def installed_src():
    """the assembled source of the engine vgsim models (the modelled DLL's "+vtNNN" -> output/addon/engine_vtNNN/src), or None"""
    from . import game_features as gf
    dll = gf.modelled_dll()
    try:
        m = re.search(rb"\+vt(\d+)", Path(dll).read_bytes()) if dll else None
    except OSError:
        return None
    src = cdb.WORK / "output" / "addon" / f"engine_vt{int(m[1])}" / "src" if m else None
    return src if src is not None and src.is_dir() else None


def modelled_src():
    """the engine source vgsim models: the modelled DLL's (author pool / VGSIM_ENGINE_DLL), else the G test engine source (whose
    pieces game_features.engine_piece assumes are all there)"""
    if os.environ.get("VGSIM_ENGINE_DLL") or cdb.POOL == "author":
        return installed_src()
    g = cdb.WORK / "output" / "engines" / "engine_g_test"
    return g if g.is_dir() else None


def exe_status_actions():
    """actions the exe's dispatcher turns into a status (action -> status table 0x140802920; data/exe_actions.json): the only
    ones a CONT row can apply"""
    import json
    d = json.loads((cdb.HERE / "data" / "exe_actions.json").read_text(encoding="utf-8"))
    return {int(k) for k, v in d.items() if re.search(r"\bstatus \d+", v)}


def cont_capable(src):
    """mod actions the engine applies in a CONT: its status_of_effect hook (`if (a == N) return M;`) and the pieces whose own
    docs say so ("action 917 a CONT marker", "action 918 in a CONT")"""
    out = set()
    for p in sorted(Path(src).glob("*.c")):
        for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
            out |= {int(a) for a, _s in re.findall(r"if \(a == (\d{2,4})\) return (\d{2,4});", line.split("/*")[0])}
            out |= {int(a or b) for a, b in re.findall(r"\baction (\d{3,4})\b[^\n]{0,40}\bCONT\b|\bCONT\b[^\n]{0,40}\baction (\d{3,4})\b",
                                                       line)}
    return out


# Parameter guards: an engine piece that runs only for some values of a row field (2026-12-07, G-BT13/003 The Purge: action 918
# in a CONT counts for stats 1-3 only, so drive (23) gave nothing and the row's drive -3 stood alone). Each entry names the
# guard in the C source; its allowed values are read from the source every run, so a widened guard is seen at once.
#   (name, space, number, path ("cont" = CONT rows and hidden rows without events; "effect" = the others), row field,
#    file, regex of the guard line (group 1 = the C condition), the guard's variable)
DOMAINS = (
    ("918 CONT stat", "action", 918, "cont", lambda e: e.get("amount", 0) & 0xFF, "gc1.c",
     r"if \((.*\bstat\b.*)\)\s*(?:/\*.*)?$", "stat", r"static int32_t gc1_per_zone_perx\("),
    ("918 effect stat", "action", 918, "effect", lambda e: e.get("amount", 0) & 0xFF, "gc1.c",
     r"#define GC1_918_STAT_OK\(s\)\s*(.*)$", "s", None),
)


def guard_values(src, entry, values=range(256)):
    """the values of the guard's variable the C condition accepts (other names' comparisons count as true), or None when the
    guard is not in the source"""
    _n, _sp, _num, _path, _field, fname, rx, var, after = entry
    p = Path(src) / fname
    if not p.exists():
        return None
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    start = next((i for i, l in enumerate(lines) if re.search(after, l)), None) if after else 0
    if start is None:
        return None
    m = next((re.search(rx, l) for l in lines[start:start + 40 if after else None] if re.search(rx, l)), None)
    if not m:
        return None
    expr = re.sub(rf"\(\s*{var}\s*\)", var, m[1])
    expr = re.sub(rf"\b(?!{var}\b)[A-Za-z_]\w*\s*(<=|>=|==|!=|<|>)\s*\w+", "True", expr)   # other operands: no constraint
    expr = expr.replace("&&", " and ").replace("||", " or ")
    expr = re.sub(r"!(?!=)", " not ", expr)
    if re.search(rf"[^\w\s()<>=!]|\b(?!{var}\b|and\b|or\b|not\b|True\b)[A-Za-z_]\w*", expr):
        return None                                      # something we do not read: no verdict
    return {v for v in values if eval(expr, {"__builtins__": {}}, {var: v})}   # noqa: S307 (digits, var, and/or/not only)


def alias_splits(found, files=None):
    """[(file, line no, space, {n: pieces})]: an ungated vgsim branch reading numbers alike that the engine splits"""
    out = []
    for f in files or (cdb.HERE / "interp.py", cdb.HERE / "engine.py"):
        lines = Path(f).read_text(encoding="utf-8").splitlines()
        for i, line in enumerate(lines):
            code = line.split("#")[0]
            if re.search(r"engine_at_least|g_test|our_action", code):
                continue
            for var, space in VGSIM_BRANCH:
                for m in re.finditer(rf"\b{var} in \(([\d,\s]+)\)", code):
                    nums = [int(x) for x in m[1].replace(" ", "").split(",") if x]
                    ind = len(line) - len(line.lstrip())
                    body = []
                    for x in lines[i + 1:i + 40]:
                        if x.strip() and len(x) - len(x.lstrip()) <= ind:
                            break
                        body.append(x.split("#")[0])
                    if len(nums) < 2 or re.search(rf"\b{var}\b", "\n".join(body)):
                        continue                         # the body tells them apart (a == 454 / _dz12_filter(.., t, ..))
                    pieces = {n: frozenset(found.get((space, n), ())) for n in nums}
                    known = [p for p in pieces.values() if p]
                    if len(set(known)) > 1 and not set.intersection(*map(set, known)):
                        out.append((Path(f).name, i + 1, space, {n: sorted(p) for n, p in pieces.items()}))
    return out
