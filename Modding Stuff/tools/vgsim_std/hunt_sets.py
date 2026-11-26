"""hunt_sets.py N PREFIX ... : fresh hunt of every deck holding a card of the given set prefixes (e.g. DZ-LBT02/ DZ-BT12/),
N mirror fights each, into vgsim_std/hunt_sets_out; then crashes, unknown codes and per-set ability counts."""
import collections, contextlib, io, json, pathlib, re, shutil, sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, hunt


if __name__ == "__main__":                                # (multiprocessing on Windows re-imports this file)
    n, prefixes = int(sys.argv[1]), sys.argv[2:]
    db = cdb.load_db()
    cards = db["cards"]
    want = {c.id: p for c in cards.values() for p in prefixes if c.code.startswith(p)}
    with contextlib.redirect_stdout(io.StringIO()):
        decks = hunt.all_decks(db)
    ids = [d[0] for d in decks if want.keys() & (set(d[1].main) | {d[1].starter} | set(d[1].ride))]
    import tempfile                                            # a new folder each run (deleting + recreating one on
    out = pathlib.Path(tempfile.mkdtemp(prefix="hunt_sets_"))   # Windows can be refused)
    print("out:", out)
    with contextlib.redirect_stdout(io.StringIO()):
        hunt.run_all(n=n, jobs=10, only="^(" + "|".join(map(re.escape, ids)) + ")$", out=out)
    crashes, unk, games = [], collections.Counter(), 0
    for p in out.glob("*.json"):
        r = json.load(open(p, encoding="utf-8"))
        if "unknown" not in r:
            continue
        games += r["n"]
        unk.update(r["unknown"])
        crashes += [(r["deck"], c["error"][:120], c.get("last_ability")) for c in r.get("crashes", [])]
    print(f"{len(ids)} decks, {games} fights; {len(crashes)} crashes; unknown: {dict(unk) or 'none'}")
    for c in crashes[:10]:
        print("  CRASH", c)
