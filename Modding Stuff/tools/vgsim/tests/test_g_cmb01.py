"""G-CMB01 checks on hand-built boards (2026-11-14). Needs vintage_g_cmb01 in the cache (VGSIM_EXTRA_MODS=...,vintage_g_cmb01,
VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_cmb01
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if not any(c.code == "G-CMB01/022" for c in ti.DB["cards"].values()):
        raise unittest.SkipTest("vintage_g_cmb01 not in the card cache")


class GCMB01(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_alba_needs_the_right_column_and_elro_on_the_left(self):
        """022 #1: Alba in the right column, Elro in a left column RC (gc1.c filter 907 masks 0x50 / 0x28) -> +3000"""
        alba = next(c.id for c in ti.DB["cards"].values() if c.code == "G-CMB01/022")
        elro = next(c.id for c in ti.DB["cards"].values() if c.code == "G-CMB01/039")
        ab = next(a for a in ti.DB["cards"][alba].abilities if a.index == 1)
        for alba_pos, elro_pos, fires in (("FR", "BL", True), ("FR", "BR", False), ("FL", "BL", False)):
            with self.subTest(alba=alba_pos, elro=elro_pos):
                g = ti.game(ti.V)
                ti.main_of(g, 0)
                a = ti.put(g, 0, alba, alba_pos)
                ti.put(g, 0, elro, elro_pos)
                f = ip.Frame(ab, 0, a, alba, "auto")
                self.assertEqual(ip.conditions_ok(g, f, ab.st[0]["conditions"], 0, a), fires)


if __name__ == "__main__":
    unittest.main()
