"""hunt_std.py [n] : fresh standard hunt into the scratchpad (runs/hunt is resumable and would skip), then the summary."""
import sys, shutil, pathlib, json, collections
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
if __name__ == "__main__":
    from vgsim import hunt, carddb as cdb
    out = pathlib.Path(__file__).parent / "hunt_out"
    shutil.rmtree(out, ignore_errors=True); out.mkdir()
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        hunt.run_all(n=int(sys.argv[1]) if len(sys.argv) > 1 else 2, jobs=10, reg=cdb.STANDARD if len(sys.argv) < 3 else None, out=out)
    unk = collections.Counter(); crashes = []; n = 0
    for p in out.glob("*.json"):
        r = json.load(open(p, encoding="utf-8"))
        if "unknown" not in r: continue
        n += 1; unk.update(r["unknown"]); crashes += [(p.name, c["error"][:100]) for c in r.get("crashes", [])]
    print(n, "decks;", len(crashes), "crashes;", len(unk), "unknown codes,", sum(unk.values()), "hits")
    for c in crashes[:8]: print("  CRASH", c)
    print(" | ".join(f"{k}:{v}" for k, v in unk.most_common(150)))
