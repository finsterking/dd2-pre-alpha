"""B15 (2026-11-19, G-CB04/006 #0, 011 #0, 012 #2, 023 #0 "placed on RC (from your deck) due to time leap"; G test engine
tleap.c): trigger filter 915 = the card is placed by the ability that ran action 914 (its card, this turn); value 0 = and from
the deck, 1 = from anywhere.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_b15_tleap_placed_20261119
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class TleapPlaced(unittest.TestCase):
    def test_filter_915(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        src = g.vg(0)
        other = next(u for u in g.p[0].hand)
        called = next(u for u in g.p[0].deck if g.card(u).is_unit)
        f = ip.Frame(None, 0, src, g.inst[src].cid, 2)
        f.sel[0] = []
        g.frames.append(f)
        with mock.patch.object(ip, "g_test", return_value=True):
            g.__dict__["tleap_src"] = (src, g.turn)          # what action 914 notes
            g.move(called, "drop")                           # prev zone = deck
            self.assertTrue(ip.filter_ok(g, called, 915, 0))
            self.assertTrue(ip.filter_ok(g, called, 915, 1))
            g.move(other, "drop")                            # prev zone = hand
            self.assertFalse(ip.filter_ok(g, other, 915, 0))
            self.assertTrue(ip.filter_ok(g, other, 915, 1))
            f.holder = other                                 # another card's ability resolving
            self.assertFalse(ip.filter_ok(g, called, 915, 1))
            f.holder = src
            g.turn += 1                                      # a later turn
            self.assertFalse(ip.filter_ok(g, called, 915, 1))
        g.frames.remove(f)


if __name__ == "__main__":
    unittest.main()
