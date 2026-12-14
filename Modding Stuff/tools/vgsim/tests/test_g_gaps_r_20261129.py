"""g-gaps piece R (2026-11-29; G test engine gc1.c, DD2_G_TEST), mirrored in vgsim: condition 1094 "this ability's results of
one type <cmp> N" (count = N | result type << 8 | side << 20) and the same counts as numbers 1900 + type (yours) / 1800 + type
(the opponent's), type written in decimal.

    cd "Modding Stuff/bench_ggaps" && python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_r_20261129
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


def _c(packed, cmp_):
    return {"kind": 1094, "count": packed, "count_compare": cmp_}


class Results(unittest.TestCase):
    @ti.covers(("condition", 1094))
    def test_condition_and_numbers(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        mine = [u for u in g.p[0].deck if g.card(u).is_unit][:3]
        theirs = [u for u in g.p[1].deck if g.card(u).is_unit][:2]
        f = ip.Frame(None, 0, None, g.inst[mine[0]].cid, 2)
        # three Soul Blasts and one Soul Charge of mine, two Stands of the opponent's units
        f.results = [(0x25, mine[0]), (0x25, mine[1]), (0x25, mine[2]), (0x23, mine[0]), (0x13, theirs[0]), (0x13, theirs[1])]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, _c(0x2503, 1), 0), "three Soul Blast results >= 3")
            self.assertFalse(ip.condition(g, f, _c(0x2504, 1), 0), "three Soul Blast results >= 4")
            self.assertTrue(ip.condition(g, f, _c(0x2301, 1), 0), "one Soul Charge result >= 1")
            self.assertFalse(ip.condition(g, f, _c(0x1301, 1), 0), "no Stand result of MINE")
            self.assertTrue(ip.condition(g, f, _c(0x100000 | 0x1302, 5), 0), "side 1: the opponent's two Stand results == 2")
            self.assertFalse(ip.condition(g, f, _c(0x100000 | 0x1303, 1), 0), "side 1: not three")
            self.assertTrue(ip.condition(g, f, _c(0x200000 | 0x1302, 1), 0), "side 2: both players' records")
            self.assertTrue(ip.condition(g, f, _c(0x100000 | 0x2400, 5), 0), "none of the opponent's cards put into the deck: == 0")
            self.assertTrue(ip.condition(g, f, _c(0x100000 | 0x2502, 4), 0), "the opponent's Soul Blasts fewer than two")
            self.assertEqual(ip.dyn_count(g, f, 1937), 3, "number 1937 = my Soul Blast results (type 37 = 0x25)")
            self.assertEqual(ip.dyn_count(g, f, 1935), 1, "number 1935 = my Soul Charge results")
            self.assertEqual(ip.dyn_count(g, f, 1819), 2, "number 1819 = the opponent's Stand results")
            self.assertEqual(ip.dyn_count(g, f, 1919), 0)
            self.assertEqual(ip.dyn_count(g, f, 1900), 1900, "1900 stays a plain amount")
            self.assertEqual(ip.dyn_count(g, f, 1800), 1800)
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertEqual(ip.dyn_count(g, f, 1937), 1937, "installed game without the piece: a plain value")


class LockRecords(unittest.TestCase):
    """g-gaps 2026-11-29: FightActLock writes store kind 951 per locked card (gc1.c gc1_lock_note); 1094 type 951 counts it
    (G-EB03/020 "if he or she could not lock two" = side 2, 0x3B702 cmp 4 (< 2))"""

    def test_lock_counts(self):
        from vgsim.engine import RCS
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        theirs = [u for u in g.p[1].hand if g.card(u).is_unit][:2]
        for u, pos in zip(theirs, RCS):
            g.move(u, "circle", pos=pos)
        f = ip.Frame(None, 0, None, g.inst[g.vg(0)].cid, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            g._res_frame = f
            g.lock(theirs[0], by=0)
            g._res_frame = None
            self.assertTrue(ip.condition(g, f, _c(0x200000 | 0x3B702, 4), 0), "one lock: fewer than two -> true")
            self.assertTrue(ip.condition(g, f, _c(0x200000 | 0x3B701, 1), 0), "one lock: 'if he or she does' -> true")
            self.assertTrue(ip.condition(g, f, _c(0x100000 | 0x3B701, 5), 0), "side 1: the opponent's card was locked")
            g._res_frame = f
            g.lock(theirs[1], by=0)
            g._res_frame = None
            self.assertFalse(ip.condition(g, f, _c(0x200000 | 0x3B702, 4), 0), "two locks: not fewer than two")


class OpenCircles(unittest.TestCase):
    """g-gaps piece P6: numbers 965-970 = a player's open rear-guard circles (all / back row / front row)"""

    def test_numbers(self):
        from vgsim.engine import RCS
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        for side in (0, 1):
            for pos in RCS:
                u = g.p[side].circles[pos]
                if u is not None:
                    g.move(u, "drop")
        f = ip.Frame(None, 0, None, g.inst[g.vg(0)].cid, 2)
        mine = [u for u in g.p[0].hand if g.card(u).is_unit][:2]
        theirs = [u for u in g.p[1].hand if g.card(u).is_unit][:1]
        g.move(mine[0], "circle", pos="FL")
        g.move(mine[1], "circle", pos="BC")
        g.move(theirs[0], "circle", pos="BR")
        g.inst[mine[1]].locked = True                      # a locked card still fills its circle
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual([ip.dyn_count(g, f, n) for n in range(965, 971)], [3, 4, 2, 2, 1, 2])
            e = {"cond_zone": 0, "cond_count": 966}
            self.assertEqual(ip.per_zone_count(g, f, e), 4, "918 counts the number when it has no cond zone")
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertEqual(ip.dyn_count(g, f, 966), 966)


if __name__ == "__main__":
    unittest.main()
