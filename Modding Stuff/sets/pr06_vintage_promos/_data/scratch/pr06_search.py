"""pr06: search retail/mod card texts in the vgsim carddb for wording -> rows to copy (read-only)."""
import pickle, re, sys
sys.path[:0] = [r"I:/Dear Days 2 Modded/Modding Stuff/tools"]
db = pickle.load(open(r"I:/Dear Days 2 Modded/Modding Stuff/tools/vgsim/cache/carddb.pkl", "rb"))
pats = [l.strip() for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
out = open(sys.argv[2], "w", encoding="utf-8")
for p in pats:
    out.write(f"### {p}\n"); n = 0
    for c in db["cards"].values():
        for i, para in enumerate(re.split(r" (?=\{(?:AUTO|ACT|CONT)\})", c.text or "")):
            if re.search(p, para, re.I) and n < 8:
                out.write(f"{c.code}#{i} [{c.id}] {para[:200]}\n"); n += 1
out.close(); print("done")
