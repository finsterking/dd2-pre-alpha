"""g-engine 2026-11-27 piece C (gunits.c GU_STRIDE_EFFECT): action 1968 = the first chosen G zone card strides on your VC by an
effect (no cost, no Stride step): the exe's own FightActStride, as the Stride step builds it. G-CHB02/019 "choose up to one face
down Cath Palug from your G zone, and Stride it", G-CB05/007, G-CHB02/061."""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, setUpModule  # noqa: F401 (loads ti.DB)


class StrideByEffect(unittest.TestCase):
    def setUp(self):
        self.p = mock.patch.object(ip, "g_test", return_value=True)
        self.p.start()
        self.g = _game()
        gid = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
        self.gu = ti.to(self.g, 0, gid, "gzone")
        self.g.inst[self.gu].face_down = True
        self.vg = self.g.vg(0)
        self.f = ip.Frame(None, 0, self.vg, self.g.inst[self.vg].cid, "auto")

    def tearDown(self):
        self.p.stop()

    @ti.covers(("action", 1968))
    def test_the_chosen_g_card_strides(self):
        self.f.sel[0] = [self.gu]
        ip.effect(self.g, self.f, {"action": 1968, "target": 0x1B0000})
        self.assertEqual(self.g.p[0].circles["VC"], self.gu)
        self.assertEqual(self.g.inst[self.vg].zone, "heart")              # the old vanguard is its heart
        self.assertFalse(self.g.inst[self.gu].face_down)

    def test_a_card_outside_the_g_zone_does_nothing(self):
        self.g.move(self.gu, "drop")
        self.f.sel[0] = [self.gu]
        ip.effect(self.g, self.f, {"action": 1968, "target": 0x1B0000})
        self.assertEqual(self.g.p[0].circles["VC"], self.vg)


if __name__ == "__main__":
    unittest.main()
