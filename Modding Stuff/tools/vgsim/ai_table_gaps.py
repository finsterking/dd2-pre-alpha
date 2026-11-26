"""CPU decks whose AI file does not know some of the deck's own cards (2026-11-15).

The game's AI scripts look a card up in DeckCardTbl by id (GetEnum); a card without a row gets the table's last row,
the default. So each missing card plays on default values: a real weakness in game, and the Super mod's AF_DeckFix adds
rows for exactly these (deck 130 / AI 0110 broke on them in super_compare_21). Loads each AI file as vgsim does (the
installed overrides, then built mod sources, then the archive) and lists the deck cards with no DeckCardTbl row.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.ai_table_gaps            -> runs/ai_table_gaps.md (+ .json)
"""
from __future__ import annotations

import json
import sys

from . import carddb as cdb
from .engine import Game
from .lua_ai import LuaAIPlayer
from .train import cpu_recipes, db, deck

OUT = cdb.RUNS / "ai_table_gaps"


def gaps(spec):
    dk = deck(spec)
    p = LuaAIPlayer(dk.ai_file, 0)
    g = Game(db(), dk, dk, seed=0, first=0, log=False)
    p._start(g, 0)
    ids = list(dict.fromkeys(dk.main + dk.ride + [dk.starter]))
    known = set(p.prio)
    return dk, [i for i in ids if i not in known], len(ids), p.load_errors


def enum_names_used(data, table="eCardName"):
    """The `table.X` field names an AI file's code reads (every Lua chunk in the file: some AI files carry their code
    as an embedded chunk), from `R = _ENV[table]; R' = R[X]` instruction pairs."""
    import re as _re
    sys.path.insert(0, str(cdb.WORK / "tools" / "re"))
    import luadis
    import luadump
    used = set()

    def walk(f):
        lines = [luadis.fmt(f, ins) for ins in f["code"]]
        for a, b in zip(lines, lines[1:]):
            m = _re.match(r"R(\d+) = _ENV\['" + table + r"'\]$", a)
            if m:
                m2 = _re.match(r"R\d+ = R" + m.group(1) + r"\['([^']+)'\]$", b)
                if m2:
                    used.add(m2.group(1))
        for p in f["protos"]:
            walk(p)

    at = 0
    while (at := data.find(b"\x1bLuaS", at)) >= 0:
        try:
            walk(luadump.load_bytes(data[at:]))
        except Exception:                                # noqa: BLE001 - not a chunk start (bytes inside a string)
            pass
        at += 1
    return used


def name_gaps(spec):
    """eCardName fields the deck's AI code reads that its own eCardName table lacks (each one indexes nil)."""
    from .lua_ai import ai_files
    dk = deck(spec)
    p = LuaAIPlayer(dk.ai_file, 0)
    g = Game(db(), dk, dk, seed=0, first=0, log=False)
    p._start(g, 0)
    have = set(dict(p.L.globals()["eCardName"].items())) if p.L.globals()["eCardName"] else set()
    used = set()
    for path, data, _src in ai_files(dk.ai_file):
        if path.startswith("lua/fight_ai/"):
            used |= enum_names_used(data)
    return dk, sorted(used - have)


def main(argv=None):
    cards = db()["cards"]
    rows, lines = [], ["# CPU deck cards the deck's own AI file has no row for", "",
                       "A missing card plays on the table's default row (GetEnum). From `vgsim.ai_table_gaps`.", "",
                       "| deck | AI | distinct cards | missing | cards |", "|---|---|---|---|---|"]
    total = 0
    for reg in (cdb.VINTAGE, cdb.STANDARD):
        for spec in cpu_recipes(reg):
            try:
                dk, miss, n, errs = gaps(spec)
            except Exception as e:                       # noqa: BLE001 - one bad deck never stops the sweep
                lines.append(f"| {spec} | ? | ? | error | {type(e).__name__}: {e} |")
                continue
            if errs:
                lines.append(f"| {spec} | {dk.ai_file:04d} | {n} | load error | {errs[0][:80]} |")
                continue
            if not miss:
                continue
            total += len(miss)
            desc = ", ".join(f"{cards[i].code} {cards[i].name} (G{cards[i].grade})" for i in miss)
            rows.append({"deck": spec, "ai": dk.ai_file, "n": n, "missing": [[i, cards[i].code, cards[i].name] for i in miss]})
            lines.append(f"| {spec} | {dk.ai_file:04d} | {n} | {len(miss)} | {desc} |")
    lines += ["", f"{len(rows)} decks, {total} missing cards.", "",
              "## eCardName names the AI code reads but its own table lacks", "",
              "`DeckCardTbl[eCardName.X]` with X missing indexes nil: that decision errors whenever the code gets there.",
              "", "| deck | AI | names |", "|---|---|---|"]
    named, done = [], set()
    for reg in (cdb.VINTAGE, cdb.STANDARD):
        for spec in cpu_recipes(reg):
            try:
                dk, miss = name_gaps(spec)
            except Exception:                            # noqa: BLE001 - reported in the table above
                continue
            if miss and dk.ai_file not in done:
                done.add(dk.ai_file)
                named.append({"deck": spec, "ai": dk.ai_file, "names": miss})
                lines.append(f"| {spec} | {dk.ai_file:04d} | {', '.join(miss)} |")
    rows.append({"name_gaps": named})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "gaps.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
