import sys, collections, inspect, json
sys.path.insert(0, r"I:\Dear Days 2 Modded\Modding Stuff\tools")
from vgsim import train, lua_ai
from vgsim.engine import Game
cls = next(c for c in vars(lua_ai).values() if isinstance(c, type) and "pick_one" in vars(c))
orig = cls.count
cur = {"deck": None}
C = collections.Counter(); EX = {}
def count(self, what, key, sample=None):
    if what == "took_nothing":
        ctx = inspect.currentframe().f_back.f_locals.get("ctx")
        cards = getattr(ctx, "cards", None) or []
        f = getattr(ctx, "ability", None)
        if len(cards) > 1 and f is not None:
            g = self.g
            c = g.db[f.cid]
            k = (cur["deck"], key, f.cid, f.ab.index, c.code, c.name)
            C[k] += 1
            EX.setdefault(k, str(sample)[:220])
    return orig(self, what, key, sample)
cls.count = count
for deckid in sys.argv[1].split(","):
  cur["deck"] = deckid
  for k in range(int(sys.argv[2])):
    a = train.deck(deckid); b = train.deck(deckid)
    s = 7 * 100003 + k
    ag = [train.make_player("lua", s*2+1, a), train.make_player("greedy", s*2+2, b)]
    g = Game(train.db(), a, b, seed=s, first=k % 2, log=False)
    try:
        while not g.over:
            mv = g.legal_moves(); i, kind, ctx = g.pending
            g.apply(ag[i].choose(g, mv))
    except Exception as e:
        print("ERR", deckid, k, e)
out = [dict(deck=k[0], hook=k[1], cid=k[2], ab=k[3], code=k[4], name=k[5], n=v, ex=EX[k]) for k, v in C.most_common()]
json.dump(out, open(r"I:\Dear Days 2 Modded\Modding Stuff\tools\vgsim\runs\train\board_coach_1211\survey.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
for r in out: print(r["n"], r["deck"], r["hook"], r["code"], "#%d" % r["ab"], r["name"], "|", r["ex"][:120])
