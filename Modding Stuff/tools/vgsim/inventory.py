"""Inventory of every code that any loaded ability row uses (retail, the author's donor sets, all our mods), and whether
vgsim mirrors it. The progress tracker for "vgsim plays every ability" (top session, 2026-11-07).

    python -E -X utf8 -m vgsim inventory [--out notes/vgsim_inventory_<date>.md]

Per dimension (the ones coverage.py reads) and code: ability rows that use it, cards, standard / vintage CPU decks
(train.cpu_recipes) that contain such a card, vgsim's status and the exe meaning where tools/vgsim/data has one:
  mirrored   in interp's tables as "known" / "exe" (events: in interp.EVENTS, not INFERRED_EVENTS)
  inferred   implemented from card text only
  missing    vgsim does not do it (a condition / cost / action logs NOT IMPLEMENTED, an event never fires)
A row is COVERED when every code it uses is mirrored or inferred; the summary gives the share of rows covered, overall and
for the cards of the standard / vintage CPU decks. Cards with more text paragraphs than ability rows are hard-coded
FightAbility classes: covered only with a hand-written version in hardcoded.py.
"""
from __future__ import annotations

import collections
import json
import time
from pathlib import Path

from . import carddb as cdb
from . import coverage as cv

DATA = Path(__file__).resolve().parent / "data"
DIMS = list(cv.TABLES)


def _exe_tables():
    out = {}
    for dim, name in (("event", "exe_events.json"), ("action", "exe_actions.json"), ("condition", "exe_conditions.json")):
        p = DATA / name
        out[dim] = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    return out


def _status(dim, code):
    meaning, st = cv._status(cv.TABLES[dim], code)
    return meaning, {"yes": "mirrored", "yes (inferred)": "inferred"}.get(st, "missing")


def _codes_of(c):
    """(dim, code) pairs of one card, per ability row: {row ref: set}."""
    uses, _hard, _d = cv.collect({"cards": {c.id: c}, "recipes": {}}, [], (c.id,))
    rows = collections.defaultdict(set)
    for dim, table in uses.items():
        for code, refs in table.items():
            for r in refs:
                rows[r].add((dim, code))
    return rows


def build(db=None):
    from . import hardcoded, train
    db = db or cdb.load_db()
    cards = db["cards"]
    deck_cards = {}
    for reg, label in ((cdb.STANDARD, "std"), (cdb.VINTAGE, "vin")):
        per = collections.defaultdict(set)
        for spec in train.cpu_recipes(reg):
            d = train.deck(spec)
            for cid in set(d.main + [d.starter] + d.ride):
                per[cid].add(spec)
        deck_cards[label] = per
    codes = collections.defaultdict(lambda: {"rows": set(), "cards": set(), "std": set(), "vin": set()})
    rows = {}
    for cid, c in cards.items():
        if not c.abilities:
            continue
        for ref, used in _codes_of(c).items():
            rows[ref] = (cid, used)
            for k in used:
                e = codes[k]
                e["rows"].add(ref)
                e["cards"].add(c.code)
                e["std"] |= deck_cards["std"].get(cid, set())
                e["vin"] |= deck_cards["vin"].get(cid, set())
    status = {k: _status(*k) for k in codes}
    _u, hard, _d = cv.collect(db, [], tuple(cards))
    hard_missing = {c.id for c, _p, _r in hard if not hardcoded.for_card(c)}
    return {"codes": codes, "status": status, "rows": rows, "deck_cards": deck_cards, "hard": hard,
            "hard_missing": hard_missing}


def summary(inv):
    status, rows = inv["status"], inv["rows"]
    out = {}
    for dim in DIMS:
        c = collections.Counter(status[k][1] for k in status if k[0] == dim)
        out[dim] = dict(c)

    def covered(pred):
        n = ok = 0
        for ref, (cid, used) in rows.items():
            if not pred(cid):
                continue
            n += 1
            ok += all(status[k][1] != "missing" for k in used) and cid not in inv["hard_missing"]
        return ok, n
    out["rows all"] = covered(lambda cid: True)
    out["rows std CPU"] = covered(lambda cid: cid in inv["deck_cards"]["std"])
    out["rows vin CPU"] = covered(lambda cid: cid in inv["deck_cards"]["vin"])
    return out


def report(inv=None):
    inv = inv or build()
    exe = _exe_tables()
    s = summary(inv)
    lines = [f"# vgsim inventory ({time.strftime('%Y-%m-%d %H:%M')})", "",
             "Every code used by any loaded ability row (retail, the author's sets, our mods) and whether vgsim mirrors it.",
             "Built by `python -E -X utf8 -m vgsim inventory`. Order: most standard CPU decks first, then most rows.", "",
             "## Summary", "", "| | mirrored | inferred | missing |", "|---|---|---|---|"]
    for dim in DIMS:
        c = s[dim]
        lines.append(f"| {cv.TITLES[dim]} | {c.get('mirrored', 0)} | {c.get('inferred', 0)} | {c.get('missing', 0)} |")
    lines += [""]
    for key in ("rows all", "rows std CPU", "rows vin CPU"):
        ok, n = s[key]
        lines.append(f"- {key}: {ok} / {n} ability rows fully covered ({100 * ok / max(n, 1):.1f}%)")
    hm = [c for c, _p, _r in inv["hard"] if c.id in inv["hard_missing"]]
    lines += [f"- hard-coded cards without a hand-written version: {len(hm)} of {len(inv['hard'])}", ""]
    for dim in DIMS:
        ks = [k for k in inv["codes"] if k[0] == dim]
        ks.sort(key=lambda k: (inv["status"][k][1] == "mirrored", -len(inv["codes"][k]["std"]),
                               -len(inv["codes"][k]["rows"]), k[1]))
        lines += [f"## {cv.TITLES[dim]}", "", "| code | vgsim | meaning | exe | rows | std decks | vin decks | cards |",
                  "|---|---|---|---|---|---|---|---|"]
        for k in ks:
            e, (meaning, st) = inv["codes"][k], inv["status"][k]
            code = k[1]
            label = hex(code) if dim in ("zone high", "zone low") or code > 0xFFFF else str(code)
            ex = exe.get(dim, {}).get(str(code), "")
            cards = sorted(e["cards"])
            shown = ", ".join(cards[:3]) + (f" +{len(cards) - 3}" if len(cards) > 3 else "")
            lines.append(f"| {label} | {st} | {meaning if st != 'missing' else ''} | {ex[:90]} | {len(e['rows'])} | "
                         f"{len(e['std'])} | {len(e['vin'])} | {shown} |")
        lines.append("")
    lines += ["## Hard-coded cards (text paragraphs > ability rows)", "", "| card | name | vgsim |", "|---|---|---|"]
    for c, _p, _r in sorted(inv["hard"], key=lambda t: t[0].code):
        lines.append(f"| {c.code} | {c.name} | {'missing' if c.id in inv['hard_missing'] else 'hand-written'} |")
    return "\n".join(lines) + "\n", s


def write(out=None):
    text, s = report()
    out = Path(out) if out else cdb.WORK / "notes" / f"vgsim_inventory_{time.strftime('%Y%m%d')}.md"
    out.write_text(text, encoding="utf-8")
    return out, s
