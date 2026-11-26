"""force_std.py [regex] : vgsim force (run_one) over every card of every standard CPU recipe, in its recipe deck."""
import sys, re, json, collections
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, force
db = cdb.load_db(); cards = db["cards"]
only = sys.argv[1] if len(sys.argv) > 1 else None
deck_of = {}
for rid in sorted(db["recipes"][cdb.STANDARD]):
    d = cdb.load_deck(rid, cdb.STANDARD, db)
    for c in dict.fromkeys(d.main + [d.starter] + d.ride):
        deck_of.setdefault(c, (rid, d))
from vgsim import engine
UNK = collections.Counter(); _orig = engine.Game.unknown
def _unk(self, kind, code, frame=None):
    UNK[(kind, code)] += 1; return _orig(self, kind, code, frame)
engine.Game.unknown = _unk
res = {}; cnt = collections.Counter(); gaps = collections.Counter(); errs = []
for cid, (rid, deck) in sorted(deck_of.items()):
    card = cards[cid]
    if only and not re.search(only, card.code): continue
    for ab in card.abilities:
        if ab.kind == 0: continue
        r = force.run_one(db, deck, card, ab, seed=cid)
        cnt[r["result"]] += 1
        for g in r.get("gaps", []): gaps[g] += 1
        if r["result"] in ("error", "board failed"): errs.append((card.code, ab.index, r.get("error"), (r.get("where") or [""])[-2:]))
        res[f"{card.code}#{ab.index}"] = r
print(sum(cnt.values()), "abilities:", dict(cnt.most_common()))
print(len(UNK), "unknown codes met:", " | ".join(f"{k[0]} {k[1]}" for k, v in UNK.most_common()))
for e in errs[:25]: print("ERR", e)
json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else __file__.replace(".py", ".json"), "w"))

