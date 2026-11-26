"""The author's DZ-BT12.1.4 engine rules (their 10.6.142-146; ours 10.6.189, 2026-11-17), on hand-made boards.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_dzbt12_1_4
"""
import types
import unittest

from vgsim import interp as ip
from vgsim.tests import test_dzbt12_author as ta
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, game, main_of


def setUpModule():
    ti.setUpModule()


class DZBT12_1_4(unittest.TestCase):
    def test_zone_low_ed(self):
        """lockpick.c: zone 0x100ED = your units AND your locked cards (0x10001 leaves locked cards out)"""
        g = game(V)
        main_of(g, 0)
        a, b = ta.units(g, 0, 2)
        g.move(a, "circle", "FL")
        g.move(b, "circle", "BL")
        g.inst[b].locked = True
        f = ta.frame(g, a)
        self.assertIn(b, ip.zone_cards(g, 0, 0x100ED, f, a))
        self.assertIn(a, ip.zone_cards(g, 0, 0x100ED, f, a))
        self.assertNotIn(b, ip.zone_cards(g, 0, 0x10001, f, a))

    @covers(("condition", 1126))
    def test_krysrain_choice(self):
        """dzbt11_e3.c 10.6.145: 5+ chosen units with all different names -> 1126 false (no choice asked), 160 gives 2"""
        g = game(V)
        main_of(g, 0)
        f = ta.frame(g, g.vg(0))
        us = []
        for u in g.p[0].deck + g.p[0].hand:
            if len(us) == 5:
                break
            if g.card(u).type == ip.cdb.T_UNIT and g.card(u).name not in {g.card(x).name for x in us}:
                us.append(u)
        for u, c in zip(us, ("FL", "FR", "BL", "BC", "BR")):
            g.move(u, "circle", c)
        f.sel[0] = us
        self.assertFalse(ip.condition(g, f, {"kind": 1126}))
        self.assertEqual(ip.options_to_pick(g, f, 160), 2)
        f.sel[0] = us[:4]
        self.assertTrue(ip.condition(g, f, {"kind": 1126}))
        self.assertEqual(ip.options_to_pick(g, f, 160), 2)

    @covers(("condition", 1350))
    def test_look_back(self):
        """lookback.c: 1350 alone is true; a step 0 led by it skips its conditions when it resolves"""
        g = game(V)
        main_of(g, 0)
        self.assertTrue(ip.condition(g, ta.frame(g, g.vg(0)), {"kind": 1350}))
        self.assertTrue(ip.look_back({"conditions": [{"kind": 1350}, {"kind": 1000}]}))
        self.assertFalse(ip.look_back({"conditions": [{"kind": 1000}, {"kind": 1350}]}))

    def test_imprison_dress_to_drop(self):
        """dzbt11_e4.c 10.6.146: an imprisoned unit with status 514 bit 1: its originalDress go to the owner's drop"""
        g = game(V)
        main_of(g, 0)
        a, b = ta.units(g, 0, 2)
        g.move(a, "circle", "FL")
        g.make_dress(b, a)
        self.assertEqual(g.zone_of(b), "dress")
        g.inst[a].status.append([("dress_drop", 1), -1])
        prison = ta.units(g, 1, 1)[0]
        g.p[1].deck.remove(prison)
        g.p[1].order_zone.append(prison)
        card = g.card
        g.card = lambda u: types.SimpleNamespace(category=1) if u == prison else card(u)
        try:
            self.assertTrue(g.imprison(a, 1))
        finally:
            g.card = card
        self.assertIn(a, g.p[1].prison)
        self.assertIn(b, g.p[0].drop)


if __name__ == "__main__":
    unittest.main()
