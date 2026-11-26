"""G-BT01 rows whose work is done outside the row (2026-11-14): 059 Lollipop / 088 Frog Master "Your vanguard's LB4 is active even
when you have three or less damage" = engine bt17.c g_bt17_lb_ids (10.6.150) + vgsim lb4_enablers(); the row itself is text.
Needs vintage_g_bt01 in the cache (VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01, VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_bt01
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

LOLLIPOP, FROG_MASTER = 31159, 31188


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(ti.DB["cards"].get(c) is None or not ti.DB["cards"][c].code.startswith("G-BT01/") for c in (LOLLIPOP, FROG_MASTER)):
        raise unittest.SkipTest("vintage_g_bt01 not in the card cache")


class GBT01(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_lb4_enablers(self):
        """an LB4 row of the vanguard: closed at 3 damage, open with Lollipop / Frog Master on RC (not when locked)"""
        lb4 = next(a for c in ti.DB["cards"].values() if c.code[:2] != "G-" for a in c.abilities
                   if a.keyword == 26 and a.active_kind == 1 and a.active_value == 4)
        for enabler in (LOLLIPOP, FROG_MASTER):
            with self.subTest(enabler=enabler):
                g = ti.game(ti.V)
                ti.main_of(g, 0)
                for _ in range(3):
                    g.move(g.p[0].deck[-1], "damage")
                self.assertFalse(g._gates_ok(lb4, 0, g.vg(0)))
                u = ti.put(g, 0, enabler, "FL")
                self.assertTrue(g._gates_ok(lb4, 0, g.vg(0)))
                g.inst[u].locked = True
                self.assertFalse(g._gates_ok(lb4, 0, g.vg(0)))


if __name__ == "__main__":
    unittest.main()
