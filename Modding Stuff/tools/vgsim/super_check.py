"""How much of the DD2 Super mod's card pool vgsim can play (2026-11-13). Runs in the Super pool (VGSIM_POOL=super, set here):
every CPU deck recipe of its archive plays mirror fights greedy vs greedy; each "NOT IMPLEMENTED" is booked on the card
whose ability hit it, crashes on the deck. Cards that use numbers only OUR engine defines (clash list, see
notes/tools_ports/super_mod_comparison_20261113.md) are counted apart: vgsim would play them with our meaning.

    python -E -X utf8 -m vgsim.super_check [-n FIGHTS] [-j JOBS] [--tsv]  -> runs/super_check[_tsv]/report.md + result.json
--tsv: the decks of its VGDD2Mod_decks.tsv (11,560 lists, every era) instead of the 230 CPU recipes.
"""
import os

os.environ["VGSIM_POOL"] = "super"

import argparse                     # noqa: E402
import collections                  # noqa: E402
import json                         # noqa: E402
import traceback                    # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path            # noqa: E402

from . import carddb as cdb         # noqa: E402

OUT = Path(__file__).resolve().parent / "runs" / "super_check"


def values(a):
    out = {("event", e) for e in a.events}
    for st in a.steps:
        out |= {("cond", c[0]) for c in st["conditions"]} | {("cost", c[0]) for c in st["costs"]}
        out |= {("action", e[0]) for e in st["effects"]}
    return out


def clash_values():
    """Numbers only our mod cards use (none of the retail / donor rows): our engine's own extensions."""
    import pickle
    ours = pickle.load(open(cdb.HERE / "cache" / "carddb.pkl", "rb"))["cards"]
    retail, mod = set(), set()
    for c in ours.values():
        for a in c.abilities:
            (retail if a.source in ("retail", "donor-add", "donor-replace") else mod).update(values(a))
    return mod - retail


class Probe:
    def __init__(self):
        self.hits = collections.Counter()

    def __getattr__(self, name):                          # the engine's other probe hooks (cont, ...): not needed here
        return lambda *a, **k: None

    def unknown(self, g, kind, code, frame):
        self.hits[(frame.cid if frame is not None else 0, kind, str(code))] += 1


def tsv_decks():
    """[(deck id, cdb.Deck)] from the Super mod's VGDD2Mod_decks.tsv (ride G0..G3[,extra] / vintage FV; main id*count)."""
    out = []
    for ln in (cdb.SUPER_GAME / "VGDD2Mod_decks.tsv").read_text(encoding="utf-8").splitlines():
        f = ln.split("\t")
        if ln.startswith("#") or len(f) < 9:
            continue
        reg = int(f[1])
        ride = [int(x) for x in f[7].split(",") if x]
        main = []
        for part in f[8].split(","):
            if "*" in part:
                cid, n = part.split("*")
                main += [int(cid)] * int(n)
        if reg == cdb.STANDARD:
            dk = cdb.Deck(0, reg, f[0], ride[0], main, ride[1:4], 0, [])
        else:
            dk = cdb.Deck(0, reg, f[0], ride[0], main, [], 0, [])
        out.append((f[0], dk))
    return out


_TSV = None


def fight(job):
    from .engine import Game
    from .players import PLAYERS
    global _TSV
    reg, rid, k = job
    out = {"deck": f"{reg}:{rid}", "k": k}
    try:
        if reg == "tsv":
            _TSV = _TSV or dict(tsv_decks())
            dk = _TSV[rid]
        else:
            dk = cdb.load_deck(rid, reg)
        if dk.problems:
            out["problems"] = dk.problems[:3]
        g = Game(cdb.load_db(), dk, dk, seed=1000 + k, first=k % 2, log=False)
        g.probe = probe = Probe()
        agents = [PLAYERS["greedy"](2 * k + 1), PLAYERS["greedy"](2 * k + 2)]
        steps = 0
        while not g.over and steps < 5000:
            i = g.pending[0]
            g.apply(agents[i].choose(g, g.legal_moves()))
            steps += 1
        out.update(over=g.over, turns=g.turn, hits=[[c, kd, cd, n] for (c, kd, cd), n in probe.hits.items()],
                   cards=sorted(set(dk.main + dk.ride + [dk.starter])))
    except Exception:                                    # noqa: BLE001
        out["error"] = traceback.format_exc()[-600:]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-n", type=int, default=4)
    ap.add_argument("-j", type=int, default=4)       # the Super pool is ~740 MB per worker
    ap.add_argument("--tsv", action="store_true")
    args = ap.parse_args()
    global OUT
    db = cdb.load_db()
    if args.tsv:
        OUT = OUT.with_name("super_check_tsv")
        jobs = [("tsv", did, k) for did, _dk in tsv_decks() for k in range(args.n)]
    else:
        jobs = [(reg, rid, k) for reg in (cdb.STANDARD, cdb.VINTAGE) for rid in sorted(db["recipes"][reg]) for k in range(args.n)]
    with ProcessPoolExecutor(args.j) as ex:
        res = list(ex.map(fight, jobs, chunksize=16))
    cards = db["cards"]
    clash = clash_values()
    clash_cards = {c.id for c in cards.values() if any(values(a) & clash for a in c.abilities)}
    played, stub_cards, errors, unfinished = set(), collections.defaultdict(collections.Counter), [], 0
    stub_kinds = collections.Counter()
    for r in res:
        if "error" in r:
            errors.append(r)
            continue
        played |= set(r["cards"])
        unfinished += not r["over"]
        for cid, kind, code, n in r["hits"]:
            stub_cards[cid][f"{kind} {code}"] += n
            stub_kinds[f"{kind} {code}"] += n
    with_ab = {c for c in played if c in cards and cards[c].abilities}
    bad = set(stub_cards) | (clash_cards & with_ab)
    clean = with_ab - bad
    OUT.mkdir(parents=True, exist_ok=True)
    lines = [f"# vgsim on the Super mod's pool ({len(jobs)} fights, greedy vs greedy, {len(set(j[:2] for j in jobs))} CPU decks)", "",
             f"- fights: {len(res)}, crashed {len(errors)}, not finished in 5000 steps {unfinished}",
             f"- cards in those decks with abilities: {len(with_ab)}; no 'not implemented' and no clash number: "
             f"{len(clean)} ({100 * len(clean) // max(1, len(with_ab))} %)",
             f"- hit 'not implemented': {len(set(stub_cards) & with_ab)}; use a number only our engine defines: "
             f"{len(clash_cards & with_ab)} (whole pool: {len(clash_cards)})", "",
             "## Most frequent 'not implemented'", ""]
    lines += [f"- {k}: {n}" for k, n in stub_kinds.most_common(30)]
    lines += ["", "## Crashes (first 10)", ""]
    for r in errors[:10]:
        lines += [f"### {r['deck']} fight {r['k']}", "```", r["error"].strip()[-400:], "```"]
    (OUT / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "result.json").write_text(json.dumps({"fights": res, "clash_cards": sorted(clash_cards)}, ensure_ascii=False),
                                     encoding="utf-8")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
