"""Item 8 (2026-11-20, G-BT07/050 "... put it into your damage zone face up ... If you put a card, heal"; G test engine gc1.c):
condition 1084 = the cards this ability put into the damage zone <cmp> count (engine: a store record of kind 950 per card
FightActPutDamageZone puts; vgsim: result type RES_PUT_DAMAGE from actions 137 / 319).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_item8_put_damage_20261120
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


class PutDamage(unittest.TestCase):
    @ti.covers(("condition", 1084))
    def test_1084(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 2)
        cond = {"kind": 1084, "count": 1, "count_compare": 1}
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.condition(g, f, cond, owner=0))          # nothing put yet
            top = g.p[0].deck[-1]
            ip.effect(g, f, {"action": 319, "target_number": 1})         # the top card face down into the damage zone
            self.assertEqual(g.zone_of(top), "damage")
            self.assertTrue(ip.condition(g, f, cond, owner=0))
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertFalse(ip.condition(g, f, cond, owner=0))          # live engines: no 1084


if __name__ == "__main__":
    unittest.main()
