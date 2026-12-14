"""card-fixer 2026-12-05 (user bug in game: Touken GB abilities do not count the G unit on VC).

Super's GB condition 699 was imported as "kind 7, face-up cards in your G zone (0x470002)" whenever the row's header keyword slot
was taken (Homare 149, Shinken Hissatsu 148, Rescue 56 ...): 124 rows in 18 sets. That count misses the G unit on VC, which
Generation Break counts (exe 0x140169670). Condition 1095 (ours, gc1.c) = the game's own GB count >= count.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gb_cond_1095_20261205
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def _g_unit():
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G)


class GbCondition1095(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("condition", 1095))
    def test_g_unit_on_vc_counts(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ti.set_vg(g, 0, _g_unit().id)                       # a G unit on VC, no face-up card in the G zone
        self.assertEqual(g.generation_break(0), 1)
        gz_only = {"kind": 7, "zone": 0x470002, "count": 1, "count_compare": 1}
        self.assertFalse(ip.condition(g, None, gz_only, owner=0))   # the old import: G zone only (the bug)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, None, {"kind": 1095, "count": 1}, owner=0))
            self.assertFalse(ip.condition(g, None, {"kind": 1095, "count": 2}, owner=0))
            self.assertFalse(ip.condition(g, None, {"kind": 1095, "count": 1}, owner=1))   # the opponent has none


if __name__ == "__main__":
    unittest.main()
