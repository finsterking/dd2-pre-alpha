"""Self-check: a vintage deck from Decklog gets its FIRST VANGUARD (+0x1AC) and a grade 3 deck picture; a standard one
does not. Reads the game's cards, writes nothing.   python -I selfcheck_vintage_first.py"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import decklog_import as dl  # noqa: E402
import vintage_decks as vd  # noqa: E402

db = dl.CardDB(dl.GAME_DEFAULT)
items = {}
for _n, count, text in vd.read_list(vd.DECKS / "top_bt16_gold_paladin.txt")["lines"]:
    c = vd.find(db, text)
    items.setdefault(c.code, {"card_number": c.code + "EN", "name": c.name, "num": 0})["num"] += count
d = dl.build_deck(db, {"deck_id": "TEST", "game_title_id": 1, "list": list(items.values())}, None)
assert d["regulation"] == dl.VINTAGE and not d["problems"], d["problems"]
assert d["first"] is d["main"][0] and d["first"].grade == 0 and d["first"].type != dl.TRIGGER
r = dl.deck_record(d)
assert struct.unpack_from("<I", r, dl.FIRST_VANGUARD)[0] == d["first"].id
assert db.cards[struct.unpack_from("<I", r, 0x1E8)[0]].grade == 3

std = next(c for c in db.cards.values() if c.regulation & 0xFFFF == 1 and c.code.startswith("DZ-BT12/"))
s = dl.build_deck(db, {"deck_id": "S", "list": [{"card_number": std.code, "name": std.name, "num": 4}]}, None)
assert s["first"] is None and struct.unpack_from("<I", dl.deck_record(s), dl.FIRST_VANGUARD)[0] == 0
print("ok: first vanguard", d["first"].code)

# deck name = the ride line: vintage -> its key grade 3; standard -> the ride deck's grade 3; --name still wins
def short(n): return (n.rsplit(", ", 1)[1] if len(n) > dl.NAME_MAX and ", " in n else n)[:dl.NAME_MAX]
assert d["title"] == short(d["key"].name), d["title"]
g3 = next(c for c in db.cards.values() if c.regulation & 0xFFFF == 1 and c.grade == 3 and c.name)
rd = {"deck_id": "R", "title": "Old Decklog Title", "list": [{"card_number": std.code, "name": std.name, "num": 4}],
      "p_list": [{"card_number": g3.code, "name": g3.name, "num": 1, "slot": "grade_3"}]}
assert dl.build_deck(db, rd, None)["title"] == short(g3.name)
assert dl.build_deck(db, rd, "Mine")["title"] == "Mine"
old = dl.build_deck(db, rd, None)
lib = type("Lib", (), {"decks": [(7, dl.deck_record({**old, "title": "Old Decklog Title"}))]})()
assert dl.named_deck(lib, old) == 7                  # Replace finds a deck imported under its Decklog title
print("ok: ride line names:", d["key"].name, "->", d["title"], "|", g3.name, "->", short(g3.name))

# a heal trigger the game lacks (DingDongDB answer given here, no network) -> plain heal triggers of the deck's nation
dl._ddb = {"TEST/H01": {"type": "Trigger Unit", "g": 0, "trig": "Heal"}}
reiyu = db.by_code["D-BT06/059"]
t = dl.build_deck(db, {"deck_id": "T", "list": [{"card_number": reiyu.code, "name": reiyu.name, "num": 4},
                                                {"card_number": "TEST/H01", "name": "x", "num": 4}]}, None)
heals = [c for c in t["main"] if c.type == dl.TRIGGER]
assert len(heals) == 4 and all(c.trigger == 4 and c.nation == reiyu.nation and c.plain for c in heals), t["problems"]
print("ok: stand-in", heals[0].code, heals[0].name)
