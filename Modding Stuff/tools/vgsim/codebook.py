"""Where each ability code is used, with the printed text of the ability that uses it: the evidence for what an
unknown code means. Codes are the dimensions of coverage.py (event, condition, cost, action, zone high / low, filter,
select mode, duration, keyword, kind).

    python -E -X utf8 -m vgsim codes action 133          examples of action 133 (text + the entry)
    python -E -X utf8 -m vgsim codes --todo vintage      unknown codes by use count (vintage recipes, deck lists, mods)
"""
from __future__ import annotations

import collections
import re

from . import carddb as cdb
from . import coverage as cov
from . import interp as ip

GRANT_ACTIONS = (18, 25, 65, 88)       # give a hidden row / delayed hidden row: its text is the giver's paragraph


def paragraphs(card):
    """The card's printed abilities, one string per paragraph ({AUTO} / {ACT} / {CONT} not inside quotes)."""
    t = card.text or ""
    out, start, depth = [], 0, False
    k = 0
    while k < len(t):
        ch = t[k]
        if ch == '"':
            depth = not depth
        elif not depth and k > start and re.match(r" ?\{(AUTO|ACT|CONT)\}", t[k:]) and t[k] == " ":
            out.append(t[start:k].strip())
            start = k + 1
        k += 1
    if t[start:].strip():
        out.append(t[start:].strip())
    return out


def ability_texts(card):
    """{ability index: printed text}. Visible rows take the paragraphs in order; a hidden row takes the text of the
    row that gives it (actions 18 / 88 / 25 / 65 name hidden rows by index)."""
    paras = paragraphs(card)
    out = {}
    vis = [a for a in sorted(card.abilities, key=lambda a: a.index) if a.kind != 0]
    for a, p in zip(vis, paras):
        out[a.index] = p
    for a in card.abilities:
        for st in a.st:
            for e in st["effects"]:
                if e.get("action") in GRANT_ACTIONS and e.get("amount") not in out and a.index in out:
                    out[e.get("amount")] = out[a.index] + "  [hidden row given by #%d]" % a.index
    return out


def _codes(a):
    """(dimension, code, location, entry) for every code of an ability row (same reading as coverage.collect)."""
    yield "kind", a.kind, "header", {}
    if a.keyword:
        yield "keyword", a.keyword, "header", {"active_kind": a.active_kind, "active_value": a.active_value}
    for t in a.trig:
        yield "event", t.get("event", 0) & 0xFFFF, "trigger", t
        n = t.get("filters", 0)
        for f in ([t.get("filter", 0)] if n >= 1 else []) + ([t.get("filter2", 0)] if n >= 2 else []):
            yield "filter", f & 0xFFFF, "trigger", t
    for k, st in enumerate(a.st):
        for i, x in enumerate(st["conditions"]):
            yield "condition", x["kind"], f"steps[{k}].conditions[{i}]", x
        for i, x in enumerate(st["costs"]):
            yield "cost", x["cost"] & 0xFFFF, f"steps[{k}].costs[{i}]", x
        for i, x in enumerate(st["selects"]):
            yield "select mode", x["number"] & 0xFFFF, f"steps[{k}].selects[{i}]", x
        for i, x in enumerate(st["effects"]):
            yield "action", x["action"], f"steps[{k}].effects[{i}]", x
            yield "duration", x["duration"], f"steps[{k}].effects[{i}]", x
        for part, key in (("conditions", "zone"), ("costs", "zone"), ("selects", "zone"), ("effects", "target")):
            for i, x in enumerate(st[part]):
                z = x.get(key, 0)
                loc = f"steps[{k}].{part}[{i}]"
                if z and not (key == "target" and z == 1):
                    yield "zone high", z >> 16, loc, x
                    yield "zone low", z & 0xFFFF, loc, x
                pairs = ip._target_pairs(x) if key == "target" else ip._pairs(x)
                for f, _v in pairs:
                    yield "filter", f & 0xFFFF, loc, x
            for i, x in enumerate(st[part]):
                ck = x.get("cond_kind", 0)
                if ck and part != "conditions":
                    yield "condition", ck, f"steps[{k}].{part}[{i}] (entry cond)", x


def compact(entry):
    skip = {"card", "ability", "step", "index", "join", "scope"}
    out = []
    for k, v in entry.items():
        if k in skip or not v:
            continue
        out.append(f"{k}={hex(v) if k in ('zone', 'target', 'cond_zone', 'cost', 'number', 'count_compare') and isinstance(v, int) and v > 255 else v}")
    return " ".join(out)


def examples(db, dim, code, limit=12, cards=None):
    """[(card, ability, location, entry, text)] using `code` in dimension `dim`, retail rows first."""
    out = []
    pool = cards if cards is not None else db["cards"].values()
    for c in sorted(pool, key=lambda c: (c.mod, c.id)):
        texts = None
        for a in c.abilities:
            for d, v, loc, e in _codes(a):
                if d == dim and v == code:
                    if texts is None:
                        texts = ability_texts(c)
                    out.append((c, a, loc, e, texts.get(a.index, "")))
                    break
    return out[:limit] if limit else out


def todo(db, which="vintage"):
    """Unknown codes by use count over the decks / cards a bug hunt needs first."""
    decks = []
    if which in ("vintage", "all"):
        decks += [cdb.load_deck(r, cdb.VINTAGE, db) for r in sorted(db["recipes"][cdb.VINTAGE])]
    if which in ("standard", "all"):
        decks += [cdb.load_deck(r, cdb.STANDARD, db) for r in sorted(db["recipes"][cdb.STANDARD])]
    extra = []
    if which in ("vintage", "all", "mods"):
        extra = [c.id for c in db["cards"].values() if c.mod and (which != "vintage" or c.reg == cdb.VINTAGE)]
    uses, _hard, _ = cov.collect(db, decks, extra)
    rows = []
    for dim, table in cov.TABLES.items():
        for code, refs in uses[dim].items():
            meaning, st = cov._status(table, code)
            if st == "no":
                rows.append((len(refs), dim, code, sorted(set(refs))))
    return sorted(rows, key=lambda r: (-r[0], r[1], r[2]))


def main(args):
    db = cdb.load_db()
    if args.todo:
        rows = todo(db, args.todo)
        print(f"{len(rows)} unknown codes, {sum(r[0] for r in rows)} uses ({args.todo})")
        for n, dim, code, refs in rows[:args.limit or 400]:
            print(f"{n:5}  {dim:12} {hex(code) if dim.startswith('zone') else code:>8}  {', '.join(refs[:5])}")
        return
    code = int(args.code, 0)
    pool = None
    if args.reg:
        reg = cdb.VINTAGE if args.reg.startswith("v") else cdb.STANDARD
        pool = [c for c in db["cards"].values() if c.reg == reg]
    for c, a, loc, e, text in examples(db, args.dim, code, args.limit or 12, pool):
        src = "mod" if c.mod else "retail"
        print(f"{c.code} #{a.index} {c.name} [{src}, kind {a.kind}, events {list(a.events)}] {loc}")
        print(f"    {compact(e)}")
        print(f"    \"{text[:args.width]}\"")
