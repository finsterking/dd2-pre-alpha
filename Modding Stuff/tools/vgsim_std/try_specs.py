"""try_specs.py [--log=CODE] SPEC.json ... : build the specs in a scratch folder (make_mod, no art; nothing in mods/
changes), put the built ability rows into vgsim's card db in memory and run vgsim's scenario check on each ability (a
board that meets its conditions, outcome vs text, up to 4 boards). Prints one line per ability.
As a module: built_db(specs) -> (db, {card id: [abilities]}) for hand-made boards."""
import argparse, contextlib, io, pathlib, struct, sys, tempfile
TOOLS = pathlib.Path(r"I:/Dear Days 2 Modded/Modding Stuff/tools")
sys.path[:0] = [str(TOOLS), str(TOOLS / "mod_pipeline"), str(TOOLS / "donor_modtool")]


def built_db(specs):
    import make_mod
    from vgsim import carddb as cdb
    scratch = pathlib.Path(tempfile.mkdtemp(prefix="try_specs_"))
    args = argparse.Namespace(specs=specs, id="trial", name="trial", set="TRIAL", version="0.0.0", priority=99,
                              out=scratch / "out", scratch=scratch / "work", extra_assets=None, no_art=True, quiet=True)
    with contextlib.redirect_stdout(io.StringIO()):
        make_mod.make_mod(args)
    sys.path[:0] = [str(TOOLS / "re"), str(TOOLS / "donor_modtool")]
    import abilities as ab_mod
    data = (scratch / "out" / "compiled" / "ability_rows.bin").read_bytes()
    built = {}
    for k in range(0, len(data) - cdb.ROW + 1, cdb.ROW):
        r = data[k:k + cdb.ROW]
        cid, _idx = struct.unpack_from("<II", r, 0)
        built.setdefault(cid, []).append(cdb._decode_ability(r, "mod", ab_mod))
    db = cdb.load_db()
    for cid, abl in built.items():
        if cid in db["cards"]:
            db["cards"][cid].abilities = sorted(abl, key=lambda a: a.index)
    return db, built


if __name__ == "__main__":
    from vgsim import scenario as sc, hunt
    LOG = [x[6:] for x in sys.argv[1:] if x.startswith("--log=")]
    db, built = built_db([x for x in sys.argv[1:] if not x.startswith("--log=")])
    with contextlib.redirect_stdout(io.StringIO()):
        decks = hunt.all_decks(db)
    for cid in built:
        card = db["cards"].get(cid)
        if card is None:
            print(cid, "not in the card db")
            continue
        deck = next((d for _i, d, _c in decks if cid in set(d.main) | {d.starter} | set(d.ride)), None)
        for ab in card.abilities:
            if ab.kind not in (1, 2, 3) or deck is None:
                continue
            best, g_ = None, None
            for s in range(4):
                try:
                    r, _g = sc.run_one(db, deck, card, ab, seed=cid + 7919 * s)
                except Exception as ex:                          # noqa: BLE001
                    r, _g = {"result": "crash", "notes": [f"{type(ex).__name__}: {ex}"[:160]]}, None
                if best is None or r.get("result") in ("resolved", "applied", "CONT"):
                    best, g_ = r, _g
                if r.get("result") in ("resolved", "applied", "CONT") and not r.get("missing"):
                    break
            if card.code in LOG and g_ is not None and g_.log_lines is not None:
                for line in g_.log_lines[-30:]:
                    print(line)
            print(f"{card.code} #{ab.index}: {best.get('result')} | missing {best.get('missing')} | observed "
                  f"{best.get('observed')} | {str(best.get('notes'))[:160]}")
