"""The author's DZ-BT12.1.7 Barrier Analysis fix (2026-11-20), on hand-made frames.

Frieren DZ-BT11/EX07 #1 and Adiest DZ-BT12/010 #1 step 4 = "if you did not {CB:1} / {EB:3}, put a card from hand into soul":
condition 58 / 308 (no Counter Blast / Energy Blast result) AND (1124 option 0 OR 1124 option 1, count_compare 0x20000).
Condition 308 is also retail (Berdeis DZ-BT05/102, Calliopeia DZ-BT07/013: the "instead" fallback after an EB cost).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_dzbt12_1_7
"""
import unittest

from vgsim import interp as ip
from vgsim.tests import test_dzbt12_author as ta
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, game, main_of


def setUpModule():
    ti.setUpModule()


def step4(no_blast):
    return [{"kind": no_blast, "count_compare": 0x10000}, {"kind": 1124, "count": 0, "count_compare": 0x20000},
            {"kind": 1124, "count": 1}]


class BarrierAnalysis(unittest.TestCase):
    def frame(self):
        g = game(V)
        main_of(g, 0)
        return g, ta.frame(g, g.vg(0))

    @covers(("condition", 308))
    def test_308_no_energy_blast(self):
        g, f = self.frame()
        self.assertTrue(ip.condition(g, f, {"kind": 308, "count": 1}))
        f.results.append((ip.RES_EB, None))
        self.assertFalse(ip.condition(g, f, {"kind": 308, "count": 1}))
        self.assertTrue(ip.condition(g, f, {"kind": 58}))           # an EB is not a CB

    def test_step4_soul_when_blast_not_paid(self):
        for kind, res in ((58, ip.RES_CB), (308, ip.RES_EB)):
            g, f = self.frame()
            f.picked = [0]                                           # chose the blast, could not pay it -> soul
            self.assertTrue(ip.conditions_ok(g, f, step4(kind)), kind)
            f.picked = [1]                                           # chose "put into soul"
            self.assertTrue(ip.conditions_ok(g, f, step4(kind)), kind)
            f.picked = [0]
            f.results.append((res, None))                            # paid the blast -> no soul
            self.assertFalse(ip.conditions_ok(g, f, step4(kind)), kind)
            g, f = self.frame()
            f.picked = []                                            # nothing revealed: no choice made -> no soul
            self.assertFalse(ip.conditions_ok(g, f, step4(kind)), kind)


if __name__ == "__main__":
    unittest.main()
