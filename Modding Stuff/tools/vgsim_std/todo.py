import sys, json, collections
sys.path.insert(0, '.')
from vgsim import carddb as cdb, codebook as cb, inventory as inv
db = cdb.load_db()
rows = {}
for w in ("standard", "mods"):
    for r in cb.todo(db, w):
        k = (r[1], r[2]); rows.setdefault(k, [0, 0, r[3] if len(r) > 3 else ""])
        rows[k][0 if w == "standard" else 1] = r[0]
json.dump([[k[0], k[1], *v] for k, v in rows.items()], open(sys.argv[1], "w"), default=str)
ex = inv._exe_tables()
by = collections.defaultdict(list)
for (d, c), v in rows.items(): by[d].append((c, v))
for d in by:
    print("##", d, len(by[d]))
    for c, v in sorted(by[d]):
        m = ex.get(d, {}).get(str(c), "")
        if isinstance(m, dict): m = json.dumps(m)[:230]
        print(f" {c if d[:4] not in ('zone',) else hex(c)} s{v[0]} m{v[1]} {str(m)[:230]}")
