import sys, collections, inspect
sys.path.insert(0, r"I:\Dear Days 2 Modded\Modding Stuff\tools")
from vgsim import train, lua_ai
from vgsim.engine import Game
C = collections.Counter(); EX = {}
orig = lua_ai.LuaPlayer.count if hasattr(lua_ai, "LuaPlayer") else None
cls = next(c for c in vars(lua_ai).values() if isinstance(c, type) and "pick_one" in vars(c))
orig = cls.count
def count(self, what, key, sample=None):
    if what == "took_nothing":
        fr = inspect.currentframe().f_back
        ctx = fr.f_locals.get("ctx")
        n = len(ctx.cards) if ctx is not None and getattr(ctx, "cards", None) is not None else -1
        f = getattr(ctx, "ability", None)
        g = self.g
        ab = f"{g.db[f.cid].code}#{f.ab.index} {g.db[f.cid].name}" if f is not None and f.cid in g.db else "?"
        if n > 1:
            C[(self.__dict__.get("_deck","?"), key, ab)] += 1
            EX.setdefault((key, ab), str(sample)[:200])
        else:
            C[("single", key)] += 1
    return orig(self, what, key, sample)
cls.count = count
for deckid in sys.argv[1].split(","):
  for k in range(int(sys.argv[2])):
    a = train.deck(deckid); b = train.deck(deckid)
    s = 1 * 100003 + k
    ag = [train.make_player("lua", s*2+1, a), train.make_player("greedy", s*2+2, b)]
    g = Game(train.db(), a, b, seed=s, first=k % 2, log=False)
    while not g.over:
        mv = g.legal_moves(); i, kind, ctx = g.pending
        g.apply(ag[i].choose(g, mv))
    print(deckid, k, "winner", g.winner, "turns", g.turn)
for k, v in C.most_common(25): print(v, k)
for k, v in EX.items(): print("EX", k, "|", v)
