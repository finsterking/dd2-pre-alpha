"""Deck-search rows whose hunt deck holds no card they could find (gfix-checker 2026-11-21).

A search row ("search your deck for <filtered> card") that finds nothing in every fight looks the same whether its filter
is broken or the generated deck simply has no target (G-BT09/028 Detonate Heat: 108/108 "found nothing", the row was fine:
no LB4 Abyss Dragon in the deck). This lists, per hunt deck, each row of a covered card with a filtered select on your deck
(zone high 5) and how many of the deck's 50 + G zone cards pass its filters. 0 = the fights cannot tell: probe the row
with a matching card in the deck (output/gfix_checker/scripts/detonate_probe.py shows how) or add one to the hunt deck.

    cd "Modding Stuff/tools" && python -E -X utf8 -m vgsim.search_targets [mod id ...]
shortcut: filters only (no grade field / zone-low extras); a 0 is a lead, not a verdict.
"""
from __future__ import annotations

import sys

from . import carddb as cdb
from . import interp as ip
from .engine import Game
from .hunt import generate, mod_cards


def deck_search_selects(card):
    for ab in card.abilities:
        for k, st in enumerate(ab.st):
            for s in st.get("selects", []):
                if s.get("zone", 0) >> 16 == 5 and ip._pairs(s):
                    yield ab.index, k, s


def zero_target_rows(db, mods=None):
    """[(deck id, card code, ability, step, matches)] with matches == 0"""
    cards, out = db["cards"], []
    want = None
    if mods:
        mc = mod_cards()
        want = {cid for m in mods for cid in mc.get(m, ())}
    for did, deck, ids in generate(db)[0]:
        rows = [(cards[c], i, k, s) for c in sorted(set(ids)) if c in cards and (want is None or c in want)
                for i, k, s in deck_search_selects(cards[c])]
        if not rows:
            continue
        g = Game(db, deck, deck, seed=1)
        pool = list(g.p[0].deck) + list(g.p[0].hand) + list(g.p[0].gzone)
        for card, i, k, s in rows:
            n = sum(1 for u in pool if g.card(u).id != card.id and ip.filters_ok(g, u, ip._pairs(s)))
            if n == 0:
                out.append((did, card.code, i, k, n))
    return out


def main(argv):
    db = cdb.load_db()
    with ip_g_test():
        res = zero_target_rows(db, argv or None)
    seen = set()
    for did, code, i, k, n in res:
        if (code, i, k) in seen:
            continue
        seen.add((code, i, k))
        print(f"{code} #{i} step {k}: no card in its hunt deck ({did}) passes the search filters")
    print(f"{len(seen)} deck-search row(s) with no target in their hunt deck")
    return 0


def ip_g_test():
    from unittest import mock
    return mock.patch.object(ip, "g_test", return_value=True) if cdb.os.environ.get("VGSIM_G_TEST") else _Null()


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
