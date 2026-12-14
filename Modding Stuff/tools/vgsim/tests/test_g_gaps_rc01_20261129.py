"""g-gaps 2026-11-29 (helper h-misc): forced tests of the parked G-RC01 rows (bench_ggaps/rows/g_rc01_revival_collection.py),
built with rowlab and put on the REAL cards (and their SP / W twins) of the vintage_g_rc01 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-misc --targets rows_h-misc -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rc01_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_rc01_revival_collection", "vintage_g_rc01"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_rc01", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py") if q.exists()))   # the set's copy once integrated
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
    if "G-RC01/002" not in BY:
        raise unittest.SkipTest("vintage_g_rc01 not in the card cache (VGSIM_EXTRA_MODS)")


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



class ArcSaver(unittest.TestCase):
    """G-RC01/002 + S02 #0"""

    def _board(self, code):
        g = board(cb=4, soul=4, vg=cid(code))
        unit = lambda zone: next(u for u in getattr(g.p[0], zone) if plain(g.card(u)))   # noqa: E731
        a, x = units(g, 0, 2)
        d = new(g, 0, g.inst[a].cid, "deck")
        s = unit("soul")
        g.move(x, "drop")
        dm = next(u for u in g.p[0].damage if plain(g.card(u)))
        return g, d, s, x, dm

    def _fire(self, g, code, pick):
        souls = set(g.p[0].soul)
        self.soul_called = lambda: [u for u in souls if g.zone_of(u) == "circle"]   # noqa: E731
        with lab(code):
            v = g.vg(0)
            g.fire(58, v, player=0)
            ti.settle(g, pick)

    def pick(self, *uids, soul=True):
        taken = []

        def p(g, kind, moves):
            if kind == "ab_circle":                       # a human picks a different RC for each card
                m = next(m for m in moves if m[0] == "circle" and m[1] not in taken and g.p[0].circles[m[1]] is None)
                taken.append(m[1])
                return m
            if kind != "ab_select":
                return None
            ps = [m for m in moves if m[0] == "pick"]
            m = next((m for m in ps if m[1] in uids), None)
            if m is None and soul and all(g.zone_of(m_[1]) == "soul" for m_ in ps) and ps and g.pending[2]["frame"].k == 1:
                m = ps[0]
            return m or next((m for m in moves if m[0] != "pick"), None)
        return p

    def test_three_zones(self):
        for code in twins("G-RC01/002"):
            with self.subTest(code=code):
                g, d, s, x, dm = self._board(code)
                s0 = len(g.p[0].soul)
                self._fire(g, code, self.pick(d, x, dm))
                called = [d, x] + self.soul_called()
                self.assertEqual(len(called), 3, "deck / soul / drop card called" + log(g))
                self.assertTrue(all(g.zone_of(u) == "circle" for u in called))
                self.assertEqual(len({g.pos_of(u) for u in called}), 3, "separate RC")
                self.assertEqual(g.zone_of(dm), "damage", "three already: no damage-zone card")
                self.assertEqual(fd(g), 3, "CB3")
                self.assertEqual(len(g.p[0].soul), s0 - 3 - 1, "SB3 + the called soul card")

    def test_deck_and_damage(self):
        g, d, s, x, dm = self._board("G-RC01/002")
        self._fire(g, "G-RC01/002", self.pick(d, dm, soul=False))
        self.assertEqual((g.zone_of(d), g.zone_of(x), g.zone_of(dm)), ("circle", "drop", "circle"), log(g))
        self.assertEqual(self.soul_called(), [])
        self.assertNotEqual(g.pos_of(d), g.pos_of(dm))


class Gelato(unittest.TestCase):
    """G-RC01/014 #1"""

    def _run(self, heart, n_bs):
        bs = lambda c: plain(c) and "Battle Sister" in c.name   # noqa: E731
        g = board(vg=find(bs).id if heart else None)
        sis = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if bs(c) and c.grade <= 2]
        for p, c in zip(RCS, sis[:n_bs]):
            new(g, 0, c.id, "circle", p)
        tops = list(g.p[0].deck[-4:])
        with lab("G-RC01/014"):
            h0, s0 = len(g.p[0].hand), len(g.p[0].soul)
            z = gz(g, 0, cid("G-RC01/014"), True)
            g.stride(0, z)
            ti.settle(g, picks(tops[-1]))
            return g, tops, h0, s0

    def test_two_sisters(self):
        g, tops, h0, s0 = self._run(True, 2)        # 2 rear-guards + Gelato itself = look at 3
        self.assertEqual(g.zone_of(tops[-1]), "hand", log(g))
        self.assertEqual({g.p[0].deck[0], g.p[0].deck[1]}, {tops[-2], tops[-3]}, "two to the bottom")
        self.assertEqual(g.p[0].deck[-1], tops[-4], "the fourth stays on top")
        self.assertEqual(len(g.p[0].soul), s0 - 1, "SB1")

    def test_no_heart(self):
        g, tops, h0, s0 = self._run(False, 2)
        self.assertEqual(g.zone_of(tops[-1]), "deck", "no Battle Sister heart: nothing" + log(g))


class Ezel(unittest.TestCase):
    """G-RC01/017 #0"""

    def _run(self, from_grade, ezel_soul=True, dmg=5, deep_ezel=False):
        g = board(cb=dmg)
        if deep_ezel:                                   # a grade 3 Ezel already deeper in the soul
            new(g, 0, find(lambda c: plain(c, 3) and "Ezel" in c.name).id, "soul")
        ti.set_vg(g, 1, next(g.inst[u].cid for u in g.p[1].deck if plain(g.card(u), 3)))
        prev = find(lambda c: plain(c, from_grade) and ("Ezel" in c.name) == (from_grade == 3 and ezel_soul))
        ti.set_vg(g, 0, prev.id)
        e = new(g, 0, cid("G-RC01/017"), "hand")
        with lab("G-RC01/017"):
            p0 = g.card(e).power
            g.ride_effect(e, 0)
            ti.settle(g)
            return g, e, p0

    def guards(self, g):
        """the grades player 1 may guard with from hand"""
        ti.main_of(g, 0)
        g.battle = None
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        if not (g.pending and g.pending[1] == "guard"):
            return ("no guard step", g.pending and g.pending[1], log(g))
        return {g.card(m[1]).grade for m in g.legal_moves() if m[0] == "guard"}

    def _hand(self, g):
        for gr in (0, 1, 2, 3):
            u = next(x for x in g.p[1].deck if g.card(x).is_unit and g.card(x).grade == gr)
            g.move(u, "hand")

    def test_from_grade3_ezel(self):
        g, e, p0 = self._run(3)
        self._hand(g)
        self.assertEqual(g.power(e), p0 + 10000, log(g))
        self.assertEqual(self.guards(g), {1}, "only grade 1 from hand to GC" + log(g))

    def test_from_grade2(self):
        g, e, p0 = self._run(2)
        self._hand(g)
        self.assertEqual(g.power(e), p0, log(g))
        gs = self.guards(g)
        self.assertTrue(isinstance(gs, set) and {0, 2} <= gs, gs)

    def test_from_grade2_with_ezel_in_soul(self):
        g, e, p0 = self._run(2, deep_ezel=True)
        self.assertEqual(g.power(e), p0, "rode from a grade 2: the trigger grade (event 0x10091, grade >= 3) holds" + log(g))

    def test_lb4(self):
        g, e, p0 = self._run(3, dmg=4)
        self.assertEqual(g.power(e), p0, "four damage: no LB5" + log(g))


if __name__ == "__main__":
    unittest.main()
