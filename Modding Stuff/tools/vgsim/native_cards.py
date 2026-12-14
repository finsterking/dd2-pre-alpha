"""Native (C++) cards: the exe builds fight::FightAbility_<SET>_<NUM>_<n> for cards with no ability rows
(hardcoded_ability_create 0x1402f4560 -> per-set factories). vgsim runs only the few in hardcoded.py; the rest do nothing.
This lists every native class name in the exe against the pool: card, abilities, covered by hardcoded.py, decks using it.

    cd "Modding Stuff/tools"
    $env:VGSIM_POOL="author"; python -E -X utf8 -m vgsim.native_cards [--md OUT.md]
"""
from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict

from . import carddb as cdb
from . import hardcoded as hc

EXE = cdb.AUTHOR_GAME.parent / "Dear Days 2 Modded" / "VGDD2.exe"


def class_names(exe=None):
    data = open(exe or r"I:\Dear Days 2 Modded\VGDD2.exe", "rb").read()
    return sorted({m.decode() for m in re.findall(rb"\.\?AVFightAbility_([A-Z0-9_]+)@fight@@", data)})


def vtable_of(cls, exe=r"I:\Dear Days 2 Modded\VGDD2.exe"):
    """'DZ_SS01_004_03' -> its vtable address (MSVC RTTI: type descriptor -> complete object locator -> vtable[-1]);
    then `re/vgre.py vtable ADDR`: the class's own slots are FightTableAbility vf29 conditions, 33 cost_setup, 36 select
    setup, 38 effect targets, 39 status_build, 42 effect dispatch (base vtable 0x140802630)."""
    import struct
    import pefile
    pe = pefile.PE(exe, fast_load=True)
    data, base = open(exe, "rb").read(), pe.OPTIONAL_HEADER.ImageBase

    def rva(o):
        s = next(s for s in pe.sections if s.PointerToRawData <= o < s.PointerToRawData + s.SizeOfRawData)
        return o - s.PointerToRawData + s.VirtualAddress
    o = data.find(f".?AVFightAbility_{cls}@fight@@".encode())
    if o < 0:
        return None
    td = struct.pack("<I", rva(o) - 0x10)
    i = data.find(td)
    while i >= 0:
        col = i - 12
        if struct.unpack_from("<II", data, col) == (1, 0):
            v = data.find(struct.pack("<Q", base + rva(col)))
            if v >= 0:
                return base + rva(v) + 8
        i = data.find(td, i + 1)
    return None


VGRE = cdb.HERE.parents[1] / "authors_repo" / "VGDD2-Fan-Mod" / "re" / "vgre.py"
CREATE = 0x1402F4560                              # hardcoded_ability_create: switch(set - 6) -> per-set factory


def factory_ids(exe=r"I:\Dear Days 2 Modded\VGDD2.exe"):
    """card ids the per-set native factories switch on (some classes have no RTTI name of their own: DZ-BT01/053 Kudenmusubi,
    D-BT13/002 Bliorvis ...). Reads the exe with re/vgre.py: the calls in hardcoded_ability_create, then each factory's
    switch cases. shortcut: case RANGES ("a-b") are skipped (none seen for card ids)."""
    import subprocess
    import sys

    def run(*a):
        return subprocess.run([sys.executable, "-E", "-X", "utf8", str(VGRE), "--exe", exe, *a], capture_output=True,
                              text=True, encoding="utf-8", errors="replace").stdout
    calls = sorted(set(re.findall(r"call (0x[0-9a-f]+)", run("dis", hex(CREATE + 0x6C), "-n", "120"))))
    ids = set()
    for a in calls:
        for line in re.findall(r"case ([-0-9, ]+)", run("func", a)):
            for tok in line.replace(" ", "").split(","):
                if tok and "-" not in tok[1:]:
                    v = int(tok)
                    ids.add(v + (1 << 32) if v < 0 else v)
    return ids


def code_of(cls):
    """DZ_BT05_005_01 -> ('DZ-BT05/005', 1); D_PR_903_01 -> ('D-PR/903', 1); None for base classes"""
    m = re.match(r"(.+)_([0-9A-Z]+)_(\d+)$", cls)
    if not m:
        return None
    set_, num, n = m.groups()
    return f"{set_.replace('_', '-')}/{num}", int(n)


def inventory(db):
    cards = db["cards"]
    by_code = {c.code: c for c in cards.values()}
    used = Counter()                                     # decks (recipes of both regulations) holding the card's name
    for reg, recs in db.get("recipes", {}).items():
        for rid in recs:
            try:
                d = cdb.load_deck(rid, reg, db)
            except Exception:                            # noqa: BLE001 - a broken recipe counts as no deck
                continue
            for name in {cards[c].name for c in list(d.main) + list(getattr(d, "ride", []) or []) if c in cards}:
                used[name] += 1
    rows = defaultdict(list)
    for cls in class_names():
        k = code_of(cls)
        if k:
            rows[k[0]].append(k[1])
    seen = {cards[c.id].name for code in rows for c in [by_code.get(code)] if c}
    for cid in factory_ids():                            # factory cases without an RTTI class name of their own
        c = cards.get(cid)
        if c is not None and c.name not in seen:
            seen.add(c.name)
            rows[c.code].append(0)                       # 0 = ability count unknown (no class name)
    out = []
    for code, abs_ in sorted(rows.items()):
        c = by_code.get(code)
        out.append({"code": code, "name": c.name if c else "?", "native_abilities": len(abs_),
                    "rows": len(c.abilities) if c else 0, "hardcoded": bool(c and hc.for_card(c)),
                    "decks": used.get(c.name, 0) if c else 0})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="vgsim.native_cards")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    rows = inventory(cdb.load_db())
    rows.sort(key=lambda r: (r["hardcoded"], -r["decks"], r["code"]))
    lines = ["| code | name | native abilities | vgsim rows | hardcoded.py | decks |", "|---|---|---|---|---|---|"]
    lines += [f"| {r['code']} | {r['name']} | {r['native_abilities']} | {r['rows']} | {'yes' if r['hardcoded'] else 'no'} | "
              f"{r['decks']} |" for r in rows]
    gap = sum(1 for r in rows if not r["hardcoded"] and not r["rows"])
    head = f"{len(rows)} native cards in the exe; {gap} do nothing in vgsim (no rows, not in hardcoded.py)"
    text = head + "\n\n" + "\n".join(lines) + "\n"
    if a.md:
        open(a.md, "w", encoding="utf-8").write(text)
    print(head)


if __name__ == "__main__":
    main()
