"""2026-11-19 G-FC03 requests (builder c2-sets-a), gc1.c G test engine pieces mirrored:
number 951 (face up G zone cards with this card's name), number 952 (your cards this resolution retired), condition 1082
(all cards this resolution retired <cmp> count), action 947 (power + amount x your soul, summed per card per turn) and
condition 1083 (that sum <cmp> count).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_fc03_requests_20261119
"""

import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti


class Numbers(unittest.TestCase):
    @ti.covers(("number", 951))
    def test_951_same_name_face_up_g_zone(self):
        names = {1: {"Bluish Flame"}, 2: {"Bluish Flame"}, 3: {"Other"}, 9: {"Bluish Flame"}}
        g = SimpleNamespace(inst={k: None for k in names}, names=lambda u: names[u])
        f = SimpleNamespace(owner=0, holder=9, ab=None)
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(ip, "zone_cards", return_value=[1, 2, 3]) as zc:
            self.assertEqual(ip.dyn_count(g, f, 951), 2)
            self.assertEqual(zc.call_args[0][2], 0x470002)        # G zone, face up
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertEqual(ip.dyn_count(g, f, 951), 951)
        with mock.patch.object(ip, "g_test", return_value=True),                 mock.patch.object(ip, "zone_cards", return_value=[1, 2, 3]):
            self.assertEqual(ip.dyn_count(g, f, 954), 3)              # any face-up G zone card

    @ti.covers(("number", 952), ("condition", 1082))
    def test_952_and_1082_retired_this_resolution(self):
        g = SimpleNamespace(inst={1: SimpleNamespace(owner=0), 2: SimpleNamespace(owner=0), 3: SimpleNamespace(owner=1)},
                            p=[None, None])
        f = SimpleNamespace(owner=0, holder=None, ab=None,
                            results=[(ip.RES_RETIRE, 1), (ip.RES_RETIRE, 2), (ip.RES_RETIRE, 3), (4, 1)])
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.dyn_count(g, f, 952), 2)
            self.assertTrue(ip.condition(g, f, {"kind": 1082, "count": 3, "count_compare": 1}))
            self.assertFalse(ip.condition(g, f, {"kind": 1082, "count": 6, "count_compare": 1}))


class PowerPerSoul(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("action", 947), ("condition", 1083))
    def test_947_sum_per_turn(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, "auto")
        for _ in range(4 - len(g.p[0].soul)):
            g.move(g.p[0].hand[0], "soul")
        self.assertEqual(len(g.p[0].soul), 4)
        cond = {"kind": 1083, "count": 10000, "count_compare": 1}
        with mock.patch.object(ip, "g_test", return_value=True):
            p0 = g.power(vg)
            ip.effect(g, f, {"action": 947, "target": 0x210000, "amount": 1000, "duration": 1})
            self.assertEqual(g.power(vg), p0 + 4000)
            self.assertFalse(ip.condition(g, f, cond))
            ip.effect(g, f, {"action": 947, "target": 0x210000, "amount": 1000, "duration": 1})
            ip.effect(g, f, {"action": 947, "target": 0x210000, "amount": 1000, "duration": 1})
            self.assertTrue(ip.condition(g, f, cond))       # 12000 this turn
            g.turn += 1
            self.assertFalse(ip.condition(g, f, cond))      # another turn starts over


class NotChosen(unittest.TestCase):
    @ti.covers(("filter", 913))
    def test_913(self):
        f = SimpleNamespace(k=1, sel=[[5], [], []], ctx={"sel_frozen": (1, [[7]])})
        g = SimpleNamespace(frames=[f], card=lambda u: None)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.filter_ok(g, 7, 913, 0))      # list 0 as the step began (frozen)
            self.assertTrue(ip.filter_ok(g, 5, 913, 0))
            f.ctx = {}
            self.assertFalse(ip.filter_ok(g, 5, 913, 0))
            self.assertTrue(ip.filter_ok(g, 5, 913, 1))
            g.frames = []
            self.assertTrue(ip.filter_ok(g, 5, 913, 0))       # nothing resolving -> passes


if __name__ == "__main__":
    unittest.main()
