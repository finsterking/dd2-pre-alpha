"""B12 (2026-11-19, G-BT07/010 #1 Chronofang Tiger, G-CB04/035 #0 Emen Bara; G test engine gc1.c): zone lows 0xEE / 0xEF =
the OPPONENT's cards with grade <cmp> (the grade of the last card this ability chose) - 1 / - 2 (the game's 0x89 with -N).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_b12_opp_leap_20261119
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


class OppLeapLows(unittest.TestCase):
    def test_deck_minus_n(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        deck1 = g.p[1].deck
        g3 = next(u for u in deck1 if g.card(u).is_unit and g.card(u).grade == 3)
        g.move(g3, "drop")                                   # the chosen unit (its grade is what counts)
        f = ip.Frame(None, 0, None, g.inst[g3].cid, 2)
        f.sel[0] = [g3]
        with mock.patch.object(ip, "g_test", return_value=True):
            m2 = ip.zone_cards(g, 0, 0x500EF, f, None, {"grade_compare": 5})
            m1 = ip.zone_cards(g, 0, 0x500EE, f, None, {"grade_compare": 5})
        self.assertTrue(m2 and all(g.zone_of(u) == "deck" and g.inst[u].owner == 1 and g.grade(u) == 1 for u in m2))
        self.assertTrue(m1 and all(g.inst[u].owner == 1 and g.grade(u) == 2 for u in m1))
        self.assertFalse(any(g.inst[u].owner == 0 for u in m1 + m2))   # never your own deck
        f.k = 1
        with mock.patch.object(ip, "g_test", return_value=True):     # chooser 1 (the opponent chooses): no double flip
            c1 = ip.select_cands(g, f, {"zone": 0x500EF, "grade_compare": 5, "chooser": 257, "number": 0x10001})
        units = [x if isinstance(x, int) else x[0] for x in (c1 or [])]
        self.assertTrue(units and all(g.inst[u].owner == 1 and g.grade(u) == 1 for u in units))

    def test_below_zero_and_gate(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        g1 = next(u for u in g.p[1].deck if g.card(u).is_unit and g.card(u).grade == 1)
        f = ip.Frame(None, 0, None, g.inst[g1].cid, 2)
        f.sel[0] = [g1]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.zone_cards(g, 0, 0x500EF, f, None, {"grade_compare": 5}), [])   # grade -1: nothing
        with mock.patch.object(ip, "g_test", return_value=False):
            out = ip.zone_cards(g, 0, 0x500EE, f, None, {"grade_compare": 5})
        self.assertFalse(out and all(g.grade(u) == 0 and g.inst[u].owner == 1 for u in out))   # live engines: no 0xEE


if __name__ == "__main__":
    unittest.main()
