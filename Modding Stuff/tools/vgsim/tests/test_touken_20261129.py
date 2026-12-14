"""touken-builder 2026-11-29: gc1.c action 1971 = status 622 on your player card (G-TB01/015 Jiroutachi #1): Stride-cost
discards count grade +2, not bound, only while the striding G unit is a Taroutachi G unit (G-TB01/008 = 27508, by id as the
engine's g_gc1_taroutachi_gunits). Also zone low 0xA on your rear-guards (0x3000a): only this unit's column.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_touken_20261129
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


class StrideTaroutachi1971(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("action", 1971))
    def test_plus_two_only_for_taroutachi(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        ab = SimpleNamespace(st=[{"conditions": [], "effects": [{"action": 1971, "target": 0x260001, "duration": 0}]}], index=0)
        pflags = {0: {}, 1: {}}
        with mock.patch.object(ip, "g_test", return_value=True):
            g._apply_cont_body(ip.Frame(ab, 0, vg, g.inst[vg].cid, "cont"), ab, vg, 0, vg, {}, {}, pflags, None)
        self.assertEqual(pflags, {0: {"stride_p2_taroutachi": True}, 1: {}})
        taro, other = g.p[0].deck[-1], g.p[0].deck[-2]          # stand-ins for the striding G units (only the card id is read)
        g.inst[taro].cid, g.inst[other].cid = 27508, 22010
        u = g.p[0].hand[0]
        cp = {"stride_p2_taroutachi": True}
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "cont_player", return_value=cp):
            self.assertEqual(ip.stride_grade(g, u, ip.Frame(None, 0, taro, 27508, "stride")), g.grade(u) + 2)
            self.assertEqual(ip.stride_grade(g, u, ip.Frame(None, 0, other, 22010, "stride")), g.grade(u))
            self.assertEqual(ip.stride_grade(g, u, ip.Frame(None, 0, taro, 27508, "auto")), g.grade(u))   # not a Stride cost
            ip.pay_entry(g, ip.Frame(None, 0, taro, 27508, "stride"), {"cost": (3 << 16) | 27}, [u])
            self.assertEqual(g.zone_of(u), "drop")              # discarded, not bound
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "cont_player", return_value={}):
            w = g.p[0].hand[0]
            self.assertEqual(ip.stride_grade(g, w, ip.Frame(None, 0, taro, 27508, "stride")), g.grade(w))
        with mock.patch.object(ip, "g_test", return_value=False):   # shipped engine without the piece: nothing
            pflags = {0: {}, 1: {}}
            g._apply_cont_body(ip.Frame(ab, 0, vg, g.inst[vg].cid, "cont"), ab, vg, 0, vg, {}, {}, pflags, None)
            self.assertEqual(pflags, {0: {}, 1: {}})


class SameColumn0xA(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def test_your_rear_guards_in_this_units_column(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        units, used = {}, set()
        pool = [u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).grade in (1, 2)]
        for pos in ("FL", "BL", "FR", "BR"):                # distinct card ids (ti.put reuses an instance of the same id)
            u = next(x for x in pool if g.inst[x].cid not in used)
            used.add(g.inst[u].cid)
            g.move(u, "circle", pos)
            units[pos] = u
        f = ip.Frame(None, 0, units["FR"], g.inst[units["FR"]].cid, "auto")
        got = set(ip.select_cands(g, f, {"zone": 0x3000A, "number": 0x10001}))
        self.assertEqual(got, {units["FR"], units["BR"]})
        got_b = set(ip.select_cands(g, f, {"zone": 0x3000B, "number": 0x10001}))
        self.assertEqual(got_b, {units["BR"]})


if __name__ == "__main__":
    unittest.main()
