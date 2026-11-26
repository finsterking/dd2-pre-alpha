"""Super mod deck lists that test our G cards (user 2026-11-16: "look through all the super decks for decks buildable to help us
test the g stuff"). Reads the Super mod's VGDD2Mod_decks.tsv (G zone included, which super_decks.json drops), matches each card
to ours as super_decks.matcher does, and keeps lists with G cards (a G- code or a G unit) that we can build, or nearly.

    python -E -X utf8 -m vgsim.super_g_decks [--max-missing N] [--out DIR]
      -> a summary, and with --out one deck text per buildable list (decks/*.txt format: name / first / N CODE / # G zone)
"""
import argparse
import pickle
import re
from collections import Counter
from pathlib import Path

from . import carddb as cdb
from .super_decks import SUPER_CACHE, counts, matcher


def is_g(card):
    return (card.code or "").upper().startswith("G-") or getattr(card, "type", None) == cdb.T_G


def scan(max_missing):
    ours = cdb.load_db()["cards"]
    sup = pickle.load(open(SUPER_CACHE, "rb"))["cards"]
    match = matcher(ours, sup)
    out = []
    for ln in (cdb.SUPER_GAME / "VGDD2Mod_decks.tsv").read_text(encoding="utf-8").splitlines():
        f = ln.split("\t")
        if ln.startswith("#") or len(f) < 9:
            continue
        reg, ride = int(f[1]), [int(x) for x in f[7].split(",") if x]
        main, g = counts(f[8]), counts(f[9]) if len(f) > 9 and f[9] else []
        if reg != cdb.VINTAGE:                        # Standard lists stride the game's own D-era G units, not our G sets
            continue
        if "-ef-" in f[0] or "extreme" in f[0].lower():   # Extreme Fight event lists (clans mixed): user 2026-11-16 "remove them"
            continue
        if not any(is_g(sup[c]) for c in ride + [c for c, _ in main + g] if c in sup):
            continue
        missing = Counter()
        for c, n in [(c, 1) for c in ride] + main + g:
            if match(c) is None:
                missing[sup[c].code if c in sup else str(c)] += n
        if reg == cdb.VINTAGE and not missing and any(match(c).reg == cdb.STANDARD for c, _ in main + g):
            continue                                  # its "Premium" mix: not a vintage list we can play
        if len(missing) <= max_missing:
            out.append({"id": f[0], "reg": reg, "name": f[6], "ride": ride, "main": main, "g": g, "missing": missing,
                        "match": match})
    return out, sup


def line(n, card):
    """'4 BT10/049  # name'; an EN-only printing code (PR/0166EN) is not one vintage_decks.py knows: by name then."""
    return f"{n}x {card.name}" if re.search(r"\d[A-Z]+$", card.code) and card.code.startswith("PR/") else f"{n} {card.code}  # {card.name}"


def deck_text(d, sup):
    m = d["match"]
    lines = [f"# Super mod deck {d['id']} (VGDD2Mod_decks.tsv), {cdb.REG_NAME.get(d['reg'], d['reg'])}",
             f"name: {d['name']}", f"first: {m(d['ride'][0]).code}"]
    lines += [line(n, m(c)) for c, n in d["main"]]
    if d["g"]:
        lines += ["# G zone"] + [line(n, m(c)) for c, n in d["g"]]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max-missing", type=int, default=3, help="list decks missing up to this many different cards")
    ap.add_argument("--out", type=Path, help="write each fully buildable deck as a deck text here")
    a = ap.parse_args()
    decks, sup = scan(a.max_missing)
    ok = [d for d in decks if not d["missing"]]
    print(f"{len(ok)} buildable Super decks with G cards; {len(decks) - len(ok)} more miss 1-{a.max_missing} different cards")
    for d in sorted(decks, key=lambda d: (len(d["missing"]), d["name"])):
        g_codes = sorted({d["match"](c).code for c, _ in d["main"] + d["g"] if d["match"](c) and is_g(d["match"](c))})
        miss = ", ".join(f"{n}x {c}" for c, n in d["missing"].items()) or "-"
        print(f"{d['id']}\t{cdb.REG_NAME.get(d['reg'], d['reg'])}\t{d['name']}\tG zone {sum(n for _, n in d['g'])}\t"
              f"G cards {len(g_codes)}\tmissing: {miss}")
    if a.out:
        a.out.mkdir(parents=True, exist_ok=True)
        for d in ok:
            safe = re.sub(r"[^\w.-]+", "_", d["name"]).strip("_")[:60]
            (a.out / f"super_g_{d['id']}_{safe}.txt").write_text(deck_text(d, sup), encoding="utf-8")
        print(f"{len(ok)} deck texts -> {a.out}")


if __name__ == "__main__":
    main()
