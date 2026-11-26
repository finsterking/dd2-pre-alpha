"""findtext.py REGEX [REGEX ...] : retail (non-mod) abilities whose printed text matches every regex (case-insensitive),
with their row summary (events, conditions, costs, selects, effects)."""
import re, sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, codebook as cb

pats = [re.compile(p, re.I) for p in sys.argv[1:]]
db = cdb.load_db()["cards"]
seen = set()
for c in sorted(db.values(), key=lambda c: c.code):
    if c.mod:
        continue
    tx = cb.ability_texts(c)
    for ab in c.abilities:
        t = str(tx.get(ab.index, ""))
        if not t or not all(p.search(t) for p in pats) or (t, ab.kind) in seen:
            continue
        seen.add((t, ab.kind))
        parts = []
        for k, st in enumerate(ab.st):
            for part in ("conditions", "costs", "selects", "effects"):
                for r in st[part]:
                    keep = {x: (hex(v) if x in ("zone", "target", "cost", "number") else v) for x, v in r.items()
                            if v and x not in ("card", "ability", "index", "step")}
                    parts.append(f"s{k}{part[0]}{keep}")
        ev = [t_["event"] & 0xFFFF for t_ in ab.trig]
        print(f"{c.code}#{ab.index} kind {ab.kind} ev {ev} circles {ab.circles} | {t[:150]}")
        print("    " + " ".join(parts)[:600])
        if len(seen) >= 6:
            sys.exit()
