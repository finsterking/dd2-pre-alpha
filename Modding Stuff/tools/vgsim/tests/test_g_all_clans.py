"""G Cray Elementals "This card is from all clans and nations" (2026-11-14, tools/mod_pipeline/all_clans.py): two CONT rows of
action 382 (status 209 TreatAlsoSpecifyClan), 12 clans each (the exe applies 4 CONT steps). Needs vintage_g_bt01 in the cache
(VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01, VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_all_clans
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

ATMOS = 31143          # G-BT01/043 Miracle Element, Atmos (Cray Elemental, own clan 1)


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if ATMOS not in ti.DB["cards"] or ti.DB["cards"][ATMOS].code != "G-BT01/043":
        raise unittest.SkipTest("vintage_g_bt01 not in the card cache")


class AllClans(unittest.TestCase):
    def test_atmos_every_clan_on_rc(self):
        """on RC the card passes the clan filter (16) of every vintage clan 2-25"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, ATMOS, "FL")
        g._cc = None
        self.assertEqual([c for c in range(2, 26) if not ip.filter_ok(g, u, 16, c)], [])


if __name__ == "__main__":
    unittest.main()
