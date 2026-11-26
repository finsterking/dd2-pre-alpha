"""Filter 913 rows that read a chosen list no EARLIER step fills (gfix-checker-2 2026-11-21).

Filter 913 (gc1.c) = "NOT one of the cards chosen in select list `value` (0-2) of this resolution". A step's k-th select
writes list k, and the game builds a step's select queries before that step's choices are written, so list k is only
filled by the k-th select of an EARLIER step. A 913 whose list no earlier step fills excludes nothing ("no list -> every
card passes"). Caught in vgsim: G-FC02/017 Good End Dragger #1 (FC02 0.1.3) rode the card it had just called (value 1;
the call's select is list 0).

    cd "Modding Stuff/tools" && python -E -X utf8 -m vgsim.select_lists [mod id ...]   (VGSIM_EXTRA_MODS for the overlay)
shortcut: only 913; a step skipped by its conditions can still leave a list empty at run time.
"""
from __future__ import annotations

import sys

from . import interp as ip

LIST_FILTERS = (913,)


def _uses(st):
    """(where, value) for each 913 filter on this step's selects and effect targets"""
    for j, s in enumerate(st.get("selects", [])):
        for f, v in ip._pairs(s):
            if f & 0xFFFF in LIST_FILTERS:
                yield f"select {j}", v
    for j, e in enumerate(st.get("effects", [])):
        for f, v in ip._target_pairs(e):
            if f & 0xFFFF in LIST_FILTERS:
                yield f"effect {j}", v


def empty_list_rows(card):
    """[(ability, step, where, value)] whose list `value` no earlier step's selects fill"""
    out = []
    for ab in card.abilities:
        for k, st in enumerate(ab.st):
            for where, v in _uses(st):
                if not 0 <= v <= 2 or not any(len(ab.st[t].get("selects", [])) > v for t in range(k)):
                    out.append((ab.index, k, where, v))
    return out


def main(argv):
    from . import carddb as cdb
    from .hunt import mod_cards
    db = cdb.load_db()
    want = None
    if argv:
        mc = mod_cards()
        want = {cid for m in argv for cid in mc.get(m, ())}
    n = 0
    for cid, card in sorted(db["cards"].items()):
        if want is not None and cid not in want:
            continue
        for i, k, where, v in empty_list_rows(card):
            n += 1
            print(f"{card.code}#{i} step {k} {where}: filter 913 list {v} is filled by no earlier step (excludes nothing)")
    print(f"{n} finding(s)")
    return n


if __name__ == "__main__":
    sys.exit(1 if main(sys.argv[1:]) else 0)
