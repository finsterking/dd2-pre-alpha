"""G-CB01 Harmony (2026-11-14): the Harmony AUTO (event 159, your other unit placed in this unit's column) grants both units the
keyword 47 marker row until end of turn; "in harmony" = filter 8 value 47 on the unit's CURRENT rows (Game.abilities_of).
Needs vintage_g_cb01 in the cache (VGSIM_EXTRA_MODS=...,vintage_g_cb01, VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_cb01
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

AKARI, MANYA = 31702, 31713


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in ti.DB["cards"] for c in (AKARI, MANYA)):
        raise unittest.SkipTest("vintage_g_cb01 not in the card cache")


class GCB01(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_harmony(self):
        """022 #1 Akari's Harmony: a unit called behind her -> both in harmony (filter 8 / 47); a unit elsewhere is not"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        akari = ti.put(g, 0, AKARI, "FL")
        self.assertFalse(ip.filter_ok(g, akari, 8, 47))          # its own hidden marker row does not count
        manya = ti.take(g, 0, MANYA)
        g.call(manya, "BL")
        ti.settle(g)
        self.assertTrue(ip.filter_ok(g, akari, 8, 47))
        self.assertTrue(ip.filter_ok(g, manya, 8, 47))
        g.validate()


if __name__ == "__main__":
    unittest.main()
