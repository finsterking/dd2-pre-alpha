"""The author's per-deck fan AI tables (DZ-BT12.1.7 cpus.script_bytes) for one of OUR AI scripts, by HIS deckread / rankmeta /
deckbook on OUR card pool (make_updated_fighters passes the deck's cards: the loader has no archive with our mod cards in it).

    <py313> -E -X utf8 author_deck_tables.py AUTHOR_SOURCE_DIR REQUEST.json   -> prints JSON
REQUEST = {"cards": {cid: [code, name, grade, row_hex, [paragraphs]]}, "deck": {cid: copies}, "ride": [cid G0..G3],
           "book": deckbook.json path}
-> {"DROP_USE", "DROP_CALL", "DROP_COUNTED", "DROP_NAMED", "SOUL_USE", "MY_DECK", "GC_SHIELD" (2.2.1)}: Lua tables / the deck book number, the
same strings his cpus.drop_use_tables / soul_use_table / my_deck_number make ('{}' / 0 = his own fallbacks).
"""
import json
import sys

sys.path.insert(0, sys.argv[1])
import deckbook  # noqa: E402
import deckread  # noqa: E402
import rankmeta  # noqa: E402

req = json.load(open(sys.argv[2], encoding="utf-8"))
info = {int(k): v for k, v in req["cards"].items()}


class Cards:                                   # what deckread / rankmeta read of his cpus.Cards
    rows = {cid: bytes.fromhex(v[3]) for cid, v in info.items()}

    def code(self, cid):
        return info[cid][0] if cid in info else f"#{cid}"

    def name(self, cid):
        return info[cid][1] if cid in info else "?"

    def grade(self, cid):
        return info[cid][2] if cid in info else None


class Texts:                                   # deckread.Texts without an archive
    cards = Cards()
    ids = {v[0]: cid for cid, v in info.items()}

    def name(self, cid):
        return self.cards.name(cid)

    def grade(self, cid):
        return self.cards.grade(cid) or 0

    def paragraphs(self, cid):
        return list(info[cid][4]) if cid in info else []


texts = Texts()
deck = {int(k): n for k, n in req["deck"].items()}
ride = [int(c) for c in req["ride"] if c]
out = {}
use, call, counted, named, _ = deckread.drop_scores(deck, texts)
out["DROP_USE"], out["DROP_CALL"] = deckread.lua_table(use), deckread.lua_set(call)
out["DROP_COUNTED"], out["DROP_NAMED"] = deckread.lua_set(counted), deckread.lua_set(named)
soul, _ = deckread.soul_scores(deck, texts)
out["SOUL_USE"] = deckread.lua_table(soul)
try:                                           # DZ-BT12.2.1 {{GC_SHIELD}}: his cpus.gc_shield_table on this deck
    out["GC_SHIELD"] = deckread.lua_gc_table(deckread.gc_shield(deck, texts)[0])
except Exception as e:                         # noqa: BLE001  (his own fallback: printed shields)
    print(f"guardian-circle shield reading skipped ({e})", file=sys.stderr)
    out["GC_SHIELD"] = "{}"
try:                                           # his my_deck_number: 0 when not in the book
    main = [c for c, k in deck.items() if c not in ride for _ in range(k)][:50]
    flat = main + [0] * (60 - len(main)) + (ride + [0] * 4)[:4] + [0] * 6
    out["MY_DECK"] = deckbook.number_of(rankmeta.deck_of(flat, texts.cards)[0], req["book"])
except Exception as e:                         # noqa: BLE001  (his own: "never stop a build over it")
    print(f"own deck not looked up in the deck book ({e})", file=sys.stderr)
    out["MY_DECK"] = 0
print(json.dumps(out))
