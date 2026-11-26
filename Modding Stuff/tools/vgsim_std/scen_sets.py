"""scen_sets.py HUNTDIR PREFIX ... : vgsim scenario (a board that meets the ability's conditions, outcome vs text) for every
ability of the given sets' base prints that never completed / applied in the hunt in HUNTDIR. Writes scen_sets.json next
to this file and prints a summary."""
import collections, contextlib, io, json, pathlib, re, sys
sys.path.insert(0, r"I:/Dear Days 2 Modded/Modding Stuff/tools")
from vgsim import carddb as cdb, hunt, scenario as sc

if __name__ == "__main__":
    huntdir, prefixes = pathlib.Path(sys.argv[1]), sys.argv[2:]
    db = cdb.load_db()
    cards = db["cards"]
    c = collections.defaultdict(collections.Counter)
    for p in huntdir.glob("*.json"):
        for k, v in json.load(open(p, encoding="utf-8"))["probe"]["c"].items():
            c[k].update(v)
    with contextlib.redirect_stdout(io.StringIO()):
        decks = hunt.all_decks(db)
    alt = re.compile(r"/(FR|SR|SEC|DSR|FFR|EX|SP)")
    res = {}
    for cid, card in cards.items():
        if not any(card.code.startswith(p) for p in prefixes) or alt.search(card.code):
            continue
        deck = next((d for did, d, _c in decks if cid in set(d.main) | {d.starter} | set(d.ride)), None)
        for ab in card.abilities:
            k = f"{cid}#{ab.index}"
            if ab.kind not in (1, 2, 3) or c[k].get("completed") or c[k].get("cont applied") or deck is None:
                continue
            best = None
            for s in range(4):                                   # other boards when the top card decides
                try:
                    r, _g = sc.run_one(db, deck, card, ab, seed=cid + 7919 * s)
                except Exception as ex:                          # noqa: BLE001 - a crash is a finding
                    r = {"result": "crash", "error": f"{type(ex).__name__}: {ex}"[:200]}
                if best is None or r.get("result") in ("resolved", "applied"):
                    best = r
                if r.get("result") in ("resolved", "applied") and not r.get("missing"):
                    break
            best.update({"code": card.code, "ability": ab.index, "text": sc.card_text(card, ab)[:200]})
            res[k] = best
    (pathlib.Path(__file__).parent / "scen_sets.json").write_text(json.dumps(res, ensure_ascii=False, default=str),
                                                                  encoding="utf-8")
    print(len(res), "abilities;", dict(collections.Counter(r.get("result") for r in res.values())))
    print("with 'missing' (text says more than happened):", sum(1 for r in res.values() if r.get("missing")))
