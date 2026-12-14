"""Forced check of never_fired.py's list (g-gaps-6 2026-11-30): each built AUTO / ACT row that never fired in a G set's hunts is
put on vgsim force's set-up board (its card where the row works, the trigger event fired / the ACT used) with the set's built
mod overlay, so "rare in the test decks" and "dead" can be told apart. Result per row: force's result + the trigger check's
refusal reason (a refusal on a board made for the row = the strongest bug signal). Writes nothing in runs/.

python -E -X utf8 tools/mod_pipeline/force_never_fired.py --set g_bt14_divine_dragon_apocrypha [--only G-BT14/098]
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(WORK / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--only", help="regex on 'CODE #n'")
    ap.add_argument("--all", action="store_true", help="every AUTO / ACT row of the set's mod, not just the never-fired ones")
    a = ap.parse_args()
    data = WORK / "sets" / a.set / "_data"
    cfg = json.loads((data / "run_set.json").read_text(encoding="utf-8"))
    import run_set                                          # mod id the same way run_set finds it
    mod = run_set.mod_id(data)
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(cfg.get("with", []) + [mod]))
    os.environ["VGSIM_G_TEST"] = "1"
    import never_fired
    from vgsim import carddb as cdb
    from vgsim import force
    from vgsim.hunt import generate
    db = cdb.load_db()
    if a.all:
        codes = {json.loads(p.read_text(encoding="utf-8"))["code"] for p in (data.parent / "cards").glob("*/*.json")}
        keys = [f"{c.code} #{ab.index}" for c in db["cards"].values() if c.code in codes for ab in c.abilities if ab.kind in (2, 3)]
    else:
        keys = [k for k, _v in never_fired.never_fired(a.set)]
    keys = [k for k in keys if not a.only or re.search(a.only, k)]
    by_code = {c.code: c for c in db["cards"].values()}
    decks, _ = generate(db)
    deck_of = {}
    for did, deck, cov in decks:
        for c in cov:
            deck_of.setdefault(c, (did, deck))
    out = {}
    for k in keys:
        code, n = k.split(" #")
        card = by_code.get(code)
        if card is None or card.id not in deck_of:
            print(f"{k}: no card / no generated deck")
            continue
        ab = next(x for x in card.abilities if x.index == int(n))
        r = force.run_one(db, deck_of[card.id][1], card, ab, seed=card.id)
        out[k] = r
        print(f"{k} {card.name} [kind {ab.kind} ev {[e & 0xFFFF for e in ab.events]}]: {r['result']}"
              + (f" | {'; '.join(r.get('notes', []))}" if r.get("notes") else "") + (f" | {r['error']}" if r.get("error") else ""))
    dest = WORK / "output" / "vgsim" / f"{a.set}_vgsim" / "force_never_fired.json"
    dest.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"-> {dest}")


if __name__ == "__main__":
    main()
