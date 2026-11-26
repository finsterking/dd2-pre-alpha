"""card.py CODE ... : every ability row of a card, compact, with its text."""
import sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, codebook as cb
db = cdb.load_db()
by = {}
for c in db["cards"].values(): by.setdefault(c.code, c)
def comp(d): return " ".join(f"{k}={hex(v) if isinstance(v, int) and v > 0xFFFF else v}" for k, v in d.items() if v not in (0, None, [], ""))
for code in sys.argv[1:]:
    c = by[code]; tx = cb.ability_texts(c)
    print(f"## {c.code} {c.name} id {c.id} g{c.grade} type {c.type}")
    for a in c.abilities:
        print(f" #{a.index} kind {a.kind} kw {a.keyword} flags {a.flags} trig {[comp(t) for t in a.trig]} :: {tx.get(a.index, '')[:300]}")
        for k, st in enumerate(a.st):
            for part in ("conditions", "costs", "selects", "effects"):
                for x in st[part]: print(f"    s{k} {part[:4]}: {comp(x)}")
