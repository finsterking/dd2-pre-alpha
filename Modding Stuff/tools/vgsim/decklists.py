"""Deck lists as text files (Modding Stuff/decks/*.txt, decks/from_games/<clan>/*.txt) -> fight-ready Decks.

Format: '# comment' lines, 'name: X', 'first: <code or card name>', then '<copies> <code>   # name' lines. The lists are
vintage unless they say otherwise (from_games/INDEX.csv has a Regulation column). A list resolves when every code is a
card of the card database; the first vanguard comes out of the 50 as in a vintage recipe.
"""
from __future__ import annotations

import csv
from pathlib import Path

from . import carddb as cdb

DECKS = cdb.WORK / "decks"


def parse(path):
    name, first, lines = Path(path).stem, None, []
    for raw in Path(path).read_text(encoding="utf-8-sig").splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line:
            continue
        low = line.lower()
        if low.startswith("name:"):
            name = line.split(":", 1)[1].strip()
        elif low.startswith("first:"):
            first = line.split(":", 1)[1].strip()
        else:
            parts = line.split()
            if parts[0].isdigit() and len(parts) > 1:
                lines.append((int(parts[0]), parts[1]))
    return name, first, lines


def regulations():
    """{relative path under decks/from_games: regulation} from INDEX.csv."""
    idx = DECKS / "from_games" / "INDEX.csv"
    out = {}
    if idx.exists():
        with open(idx, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                out[r.get("File", "").replace("\\", "/")] = r.get("Regulation", "vintage")
    return out


def load(path, db=None, reg=None):
    db = db or cdb.load_db()
    cards = db["cards"]
    by_code = {}
    for c in cards.values():
        by_code.setdefault(c.code, c.id)
    by_name = {}
    for c in cards.values():
        by_name.setdefault(c.name, c.id)
    name, first, lines = parse(path)
    main, problems = [], []
    for n, code in lines:
        cid = by_code.get(code)
        if cid is None:
            problems.append(f"unknown card {code}")
            continue
        main += [cid] * n
    if reg is None:
        reg = cdb.VINTAGE
        if main and all(cards[c].reg == cdb.STANDARD for c in main):
            reg = cdb.STANDARD
    starter = by_code.get(first) if first else None
    if starter is None and first:
        starter = by_name.get(first)
    if starter is None:                                  # the deck's grade 0 that is not a trigger
        g0 = [c for c in main if cards[c].grade == 0 and cards[c].type == cdb.T_UNIT]
        starter = g0[0] if g0 else None
        if first:
            problems.append(f"first vanguard '{first}' not found")
    ride = []
    if starter is None:
        problems.append("no first vanguard")
    elif reg == cdb.VINTAGE:
        if starter in main:
            main.remove(starter)
        else:
            problems.append("first vanguard not in the list")
    n50 = sum(1 for c in main if cards[c].type != cdb.T_G) + (1 if reg == cdb.VINTAGE else 0)   # G units = G deck
    if n50 != 50:
        problems.append(f"{n50} cards, not 50")
    return cdb.Deck(recipe=0, reg=reg, name=name, starter=starter, main=main, ride=ride, ai_file=0,
                    problems=problems)


def all_lists(include_games=True):
    """[(path, regulation)] of every deck list: decks/*.txt, then decks/from_games (with the INDEX regulation)."""
    out = [(p, None) for p in sorted(DECKS.glob("*.txt"))]
    if include_games:
        regs = regulations()
        for p in sorted((DECKS / "from_games").rglob("*.txt")):
            rel = p.relative_to(DECKS / "from_games").as_posix()
            r = regs.get(rel, "vintage")
            out.append((p, cdb.STANDARD if str(r).lower().startswith("standard") else cdb.VINTAGE))
    return out


# ---------------------------------------------------------------------- the player's own decks (DD2 deck library)
LIBRARY = Path.home() / "Saved Games" / "VGDD2" / "DeckLibrary" / "library.bin"


def library_decks(db=None, path=LIBRARY, reg=cdb.VINTAGE):
    """[(deck id 'mine_<library id>_<name>', Deck)] for the decks of one regulation in the engine's deck library
    (read only, donor_modtool/decklib.py). Record: 60 u32 card ids at +0 (0 = empty, flag 0x80000000), first vanguard
    u32 at +0x1AC (also one of the 50), regulation u32 at +0x1D4 (1 standard, 2 vintage)."""
    import re
    import struct
    import sys
    sys.path.insert(0, str(cdb.WORK / "tools" / "donor_modtool"))
    import decklib
    db = db or cdb.load_db()
    cards = db["cards"]
    lib = decklib.read_library(str(path))
    out = []
    for lid, r in lib["ents"]:
        if struct.unpack_from("<I", r, 0x1D4)[0] != reg:
            continue
        main = [v & ~decklib.CARD_FLAG for v in struct.unpack_from("<60I", r, 0) if v]
        first = struct.unpack_from("<I", r, 0x1AC)[0] & ~decklib.CARD_FLAG
        name = decklib.name(r) or f"(no name, library id {lid})"
        problems = [f"card {c} is not in the card database" for c in sorted(set(main) | {first}) if c not in cards]
        if reg == cdb.VINTAGE:
            if first in main:
                main.remove(first)
            else:
                problems.append("first vanguard not among the 50")
        slug = re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_")[:40] or "noname"
        out.append((f"mine_{lid}_{slug}", cdb.Deck(recipe=0, reg=reg, name=name, starter=first, main=main, ride=[],
                                                   ai_file=0, problems=problems)))
    return out
