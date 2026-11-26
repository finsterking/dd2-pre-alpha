"""2026-11-18 E20 (gc1.c, G test engine): dynamic select count 950 = face up magia cards (filter 8 / 28) in your G zone, halved
and rounded down (G-BT06/016 Curtain Call Announcer, Mephisto "up to one card from your soul for every two ...").

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_magia_count_20261118
"""

import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti_mod


class MagiaCount(unittest.TestCase):
    def _count(self, magia, other, test=True):
        cards = list(range(magia + other))
        f = SimpleNamespace(owner=0, holder=None, ab=None)
        with mock.patch.object(ip, "g_test", return_value=test), \
                mock.patch.object(ip, "zone_cards", return_value=cards) as zc, \
                mock.patch.object(ip, "filter_ok", side_effect=lambda g, u, t, v: t == 8 and v == 28 and u < magia):
            n = ip.dyn_count(None, f, 950)
        if test:
            self.assertEqual(zc.call_args[0][2], 0x470002)        # G zone, face up
        return n

    def test_halved(self):
        for magia, want in ((0, 0), (1, 0), (2, 1), (3, 1), (4, 2), (5, 2)):
            self.assertEqual(self._count(magia, 3), want)

    def test_off_without_test_engine(self):
        self.assertEqual(self._count(4, 0, test=False), 950)


class PlacesAndLows(unittest.TestCase):
    """E19 place 37 (an RC this unit is not on), places 20-29 (the RC of the card action 174 put in slot N: G-FC02/028
    Dehtail), E17 zone low 0xE5 (the opponent's, same grade as the triggering card)."""

    @classmethod
    def setUpClass(cls):
        from vgsim.tests import test_interp as ti
        ti.setUpModule()
        cls.ti = ti

    def _unit(self, g, i):
        return next(c for c in sorted(self.ti.DB["cards"].values(), key=lambda c: c.id)
                    if c.is_unit and c.grade == 1 and c.reg == self.ti.V[0])

    def test_place_37(self):
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        c = self._unit(g, 0)
        u = ti.put(g, 0, c.id, "FL")
        f = ip.Frame(None, 0, u, c.id, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            out = ip.free_circles(g, 0, {"place": 37}, f)
        self.assertNotIn("FL", out)
        self.assertIn("FR", out)
        self.assertIn("FL", ip.free_circles(g, 0, {"place": 0}, f))
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(sorted(ip.free_circles(g, 0, {"place": 38}, f)), ["FL", "FR"])   # occupied FL too

    def test_place_20(self):
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        c = self._unit(g, 1)
        u = ti.put(g, 1, c.id, "BR")
        f = ip.Frame(None, 0, None, c.id, 2)
        self.assertEqual(sorted(ip.free_circles(g, 1, {"place": 20}, f)),     # empty slot -> place 1 (open RC)
                         sorted(ip.free_circles(g, 1, {"place": 1}, f)))
        f.ctx["slots"] = {0: [u]}
        self.assertEqual(ip.free_circles(g, 1, {"place": 20}, f), ["BR"])    # the opponent's unit's own RC
        self.assertEqual(ip.free_circles(g, 0, {"place": 20}, f), [])        # not on the other side

    def test_low_e5(self):
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        g1 = self._unit(g, 1)
        g2 = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                  if c.is_unit and c.grade == 2 and c.reg == ti.V[0])
        a = ti.put(g, 1, g1.id, "FL")
        b = ti.put(g, 1, g2.id, "FR")
        trig = ti.put(g, 0, g1.id, "BL")
        g.move(trig, "drop")                                                  # the triggering card left: its grade stays
        f = ip.Frame(None, 0, None, g1.id, 2, ctx={"subject": trig})
        with mock.patch.object(ip, "g_test", return_value=True):
            out = ip.zone_cards(g, 0, 0x300E5, f, None, {"grade_compare": 5})
        self.assertIn(a, out)
        self.assertNotIn(b, out)

    def test_low_e7(self):
        """2026-11-19 (G-TD09/014 Chrono Dran G): 0xE7 = 0xE5 on YOUR side"""
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        g1 = self._unit(g, 1)
        g2 = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                  if c.is_unit and c.grade == 2 and c.reg == ti.V[0])
        mine1 = ti.put(g, 0, g1.id, "FL")
        mine2 = ti.put(g, 0, g2.id, "FR")
        theirs = ti.put(g, 1, g1.id, "FL")
        f = ip.Frame(None, 0, None, g1.id, 2, ctx={"subject": mine1})
        with mock.patch.object(ip, "g_test", return_value=True):
            out = ip.zone_cards(g, 0, 0x300E7, f, None, {"grade_compare": 5})
        self.assertIn(mine1, out)
        self.assertNotIn(mine2, out)
        self.assertNotIn(theirs, out)


class EventAndCondition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from vgsim.tests import test_interp as ti
        ti.setUpModule()
        cls.ti = ti

    def _unit(self):
        return next(c for c in sorted(self.ti.DB["cards"].values(), key=lambda c: c.id)
                    if c.is_unit and c.grade == 1 and c.reg == self.ti.V[0])

    @ti_mod.covers(("event", 916))
    def test_916_fired(self):
        """otherev.c E16: a rear-guard put into the soul (any cause, from RC) fires 916 to its owner's cards."""
        from vgsim.engine import Game
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, self._unit().id, "FL")
        fired = []
        real = Game.fire
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(Game, "fire", lambda s, ev, subj, *a, **k: (fired.append((ev, subj, k.get("player"))),
                                                                                real(s, ev, subj, *a, **k))[1]):
            g.move(u, "soul")
        self.assertIn((916, u, 0), fired)

    @ti_mod.covers(("condition", 1079))
    def test_1079(self):
        """gc1.c 1079: this unit is NOT hollowed."""
        ti = self.ti
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, self._unit().id, "FL")
        f = ip.Frame(None, 0, u, g.card(u).id, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1079}, 0, u))
            g.add_status(u, "hollow", -1)
            self.assertFalse(ip.condition(g, f, {"kind": 1079}, 0, u))


class PutDropAndYouMay(unittest.TestCase):
    @ti_mod.covers(("condition", 1080))
    def test_1080(self):
        """gc1.c 1080: the cards this ability put into the drop zone (result type 4, written by action 20 off the field)."""
        f = ip.Frame(None, 0, None, 0, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.condition(SimpleNamespace(p=[None, None]), f, {"kind": 1080, "count": 1, "count_compare": 1}, 0, None))
            f.results.append((4, 7))
            self.assertTrue(ip.condition(SimpleNamespace(p=[None, None]), f, {"kind": 1080, "count": 1, "count_compare": 1}, 0, None))


class PlusOrigPower(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti_mod.setUpModule()

    @ti_mod.covers(("action", 944))
    def test_944(self):
        """gc1.c 944: the targets get + the original power of the first card chosen in select 0 (G-BT06/079 #1)."""
        ti = ti_mod
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        c = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                 if c.is_unit and c.grade == 2 and c.reg == ti.V[0])
        soul = ti.put(g, 0, c.id, "BL")
        g.move(soul, "soul")
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.card(vg).id, 2)
        f.sel[0] = [soul]
        before = g.power(vg)
        with mock.patch.object(ip, "g_test", return_value=True):
            ip.effect(g, f, {"action": 944, "target": 0x210000, "amount": 0, "duration": 1})
        self.assertEqual(g.power(vg) - before, c.power)


if __name__ == "__main__":
    unittest.main()
