"""2026-11-19 G-BT07 Rescue (builder c2-sets-b), gc1.c G test pieces mirrored: events 944 (your card, damage -> drop) and
945 (this card), filter 914 (put into the drop by a keyword-56 Rescue row this turn), number 953 (cards in your bind zone).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_bt07_rescue_20261119
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class Rescue(unittest.TestCase):
    @ti.covers(("event", 944), ("event", 945), ("filter", 914))
    def test_damage_to_drop(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a, b = g.p[0].hand[0], g.p[0].hand[1]
        g.move(a, "damage")
        g.move(b, "damage")
        fired = []
        real = g.fire
        g.fire = lambda ev, *x, **k: (fired.append((ev, x[0] if x else None, k.get("player"))), real(ev, *x, **k))[1]
        self.assertIn(945, E.SELF_EVENTS)
        with mock.patch.object(ip, "g_test", return_value=True):
            g.move(a, "drop")                                   # a heal: no ability resolving
            self.assertIn((944, a, 0), fired)
            self.assertIn((945, a, None), fired)
            self.assertFalse(ip.filter_ok(g, a, 914, 0))
            g._res_frame = SimpleNamespace(ab=SimpleNamespace(keyword=56), owner=0, results=[])
            try:
                g.move(b, "drop")                               # by a Rescue row
            finally:
                g._res_frame = None
            self.assertTrue(ip.filter_ok(g, b, 914, 0))
            g.move(b, "circle", "FL")   # called to RC (048 / 051 step 0)
            self.assertTrue(ip.filter_ok(g, b, 914, 0))         # still "put into the drop by a rescue ability this turn"
            g.turn += 1
            self.assertFalse(ip.filter_ok(g, b, 914, 0))
        g.fire = real

    @ti.covers(("event", 1950))
    def test_deck_to_drop(self):
        g = ti.game(ti.V)
        top = g.p[0].deck[-1]
        fired = []
        real = g.fire
        g.fire = lambda ev, *x, **k: (fired.append((ev, x[0] if x else None)), real(ev, *x, **k))[1]
        with mock.patch.object(ip, "g_test", return_value=True):
            g.move(top, "drop")
        g.fire = real
        self.assertIn((1950, top), fired)
        self.assertNotIn(944, [e for e, _ in fired])          # a mill is no damage -> drop

    @ti.covers(("number", 953))
    def test_953_bind(self):
        g = ti.game(ti.V)
        f = SimpleNamespace(owner=0, holder=None, ab=None)
        for u in g.p[0].hand[:3]:
            g.move(u, "bind")
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.dyn_count(g, f, 953), len(g.p[0].bind))


if __name__ == "__main__":
    unittest.main()
