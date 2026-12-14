"""g-gaps 2026-11-29 (helper h-misc): forced tests of the parked G-TD12 row (bench_ggaps/rows/g_td12_flower_princess_of_abundant_blooming.py),
built with rowlab and put on the REAL cards (and their SP / W twins) of the vintage_g_td12 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-misc --targets rows_h-misc -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_td12_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_td12_flower_princess_of_abundant_blooming", "vintage_g_td12"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_td12", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-TD12/013" not in BY:
        raise unittest.SkipTest("vintage_g_td12 not in the card cache (VGSIM_EXTRA_MODS)")


def cid(code):
    return BY[code.upper()].id


def log(g, n=40):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


def twins(base):
    return [base] + sorted(t for t, b in R.TWINS.items() if b == base)


class lab:
    """the rows of `base` on card `code` (the base or a twin) for a with block"""

    def __init__(self, code, base=None):
        base = base or R.TWINS.get(code, code)
        self.c = BY[code.upper()]
        self.items = dict(R.ROWS.get(base, {}))

    def __enter__(self):
        self.old = self.c.abilities
        ab = list(self.old)
        for i, s in sorted(self.items.items()):
            while len(ab) <= i:
                ab.append(rowlab.build(TEXT, self.c.id, len(ab))[1])
            ab[i] = rowlab.build(s, self.c.id, i)[1]
        self.c.abilities = ab
        E._EVMAP.pop(self.c.id, None)
        return self

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def new(g, i, c, zone, pos=None):
    u = g._new(c, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone != "deck":
        g.move(u, zone, pos) if pos else g.move(u, zone)
    return u


def gz(g, i, c, face_down):
    u = g._new(c, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", face_down
    return u


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def plain(c, grade=None):
    return c.is_unit and c.type == cdb.T_UNIT and not c.trigger_kind and (grade is None or c.grade == grade)


def board(cb=3, soul=3, vg=None):
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    if vg is not None:
        ti.set_vg(g, 0, vg)
    for _ in range(cb):
        u = g.p[0].deck[-1]
        g.move(u, "damage")
        g.inst[u].face_down = False
    while len(g.p[0].soul) < soul:
        g.move(g.p[0].deck[-1], "soul")
    g._cc = None
    return g


def units(g, i, n, pred=lambda c: True):
    out, names = [], set()
    for u in list(g.p[i].deck):
        if len(out) == n:
            break
        c = g.card(u)
        if plain(c) and c.name not in names and pred(c):
            out.append(u)
            names.add(c.name)
    assert len(out) == n, "too few units"
    return out


def fill(g, i, poss, pred=lambda c: True):
    us = units(g, i, len(poss), pred)
    for u, p in zip(us, poss):
        g.move(u, "circle", p)
    g._cc = None
    return us


def stride(g, code):
    z = gz(g, 0, cid(code), True)
    g.stride(0, z)
    ti.settle(g)
    return z


def act(g, u):
    g.pending = None
    g._run()
    m = next((m for m in g.legal_moves() if m[0] == "act" and m[1] == u), None)
    if m is None:
        return False
    g.apply(m)
    return True


def to_battle(g):
    g.pending, g.battle, g.trig = None, None, None
    g.phase = "battle_start"
    g._run()


def picks(*uids, stop=True):
    want = list(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            m = next((m for m in moves if m[0] == "pick" and m[1] in want), None)
            if m is not None:
                return m
            return next((m for m in moves if m[0] != "pick"), None) if stop else None
        return None
    return p


def seq(*uids):
    """pick these cards in this order, one each; a select offering none of the next ones stops"""
    want = list(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            for u in list(want):
                if ("pick", u) in [m[:2] for m in moves]:
                    want.remove(u)
                    return next(m for m in moves if m[:2] == ("pick", u))
            return next((m for m in moves if m[0] != "pick"), None)
        return None
    return p


def fd(g):
    return sum(g.inst[x].face_down for x in g.p[0].damage)




class Ida(unittest.TestCase):
    """G-TD12/013 #2: TEXT ONLY since 2026-12-11 (its two gc1.c 915 effects crash the game: status 119 with no name, user crash
    on G-BT06/021 Thuria); the name-swap test comes back with the engine piece that names that status"""

    def test_text_only(self):
        g = board()
        ida = new(g, 0, cid("G-TD12/013"), "circle", "BL")
        fill(g, 0, ["FL", "FR"])
        with lab("G-TD12/013"):
            self.assertFalse(act(g, ida), "no usable ACT: the row is the house text row" + log(g))


if __name__ == "__main__":
    unittest.main()
