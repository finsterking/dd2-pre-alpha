"""findunk.py DECKFILE KIND [n] : play a deck list (decks/*.txt) n mirror fights like the hunt and print the card, row and
selections each time the unknown code KIND (e.g. "call without circle") is met."""
import sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, hunt
from vgsim.engine import Game
from vgsim.players import CuriousPlayer

path, kind = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 2
db = cdb.load_db()
deck = next(d for did, d, _c in hunt.all_decks(db) if did == path)
seen = 0
for k in range(n):
    s = 7 * 100003 + k
    g = Game(db, deck, deck, seed=s, first=k % 2, log=False)
    orig = g.unknown

    def unk(kd, code, frame=None, g=g, orig=orig):
        global seen
        if kd == kind and seen < 6:
            seen += 1
            f = frame
            c = g.db[f.cid] if f is not None else None
            print(f"game {k} turn {g.turn}: {c.code if c else '?'} #{f.ab.index if f else '?'} step {f.k if f else '?'} "
                  f"sel={dict(f.sel) if f else None} ctx_keys={sorted(f.ctx)[:12] if f else None}")
        orig(kd, code, frame)
    g.unknown = unk
    ag = [CuriousPlayer(s * 2 + 1), CuriousPlayer(s * 2 + 2)]
    while not g.over:
        g.apply(ag[g.decider].choose(g, g.legal_moves()))
print("met", seen)
