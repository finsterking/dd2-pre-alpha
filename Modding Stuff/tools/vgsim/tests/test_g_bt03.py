"""G-BT03 checks on hand-built boards (2026-11-14). Needs vintage_g_bt03 in the cache (VGSIM_EXTRA_MODS=...,vintage_g_bt03,
VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_bt03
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
    if not any(c.code == "G-BT03/009" for c in ti.DB["cards"].values()):
        raise unittest.SkipTest("vintage_g_bt03 not in the card cache")


class GBT03(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_big_crunch_locks_a_column_that_stays_locked(self):
        """009 #1 step 1: the opponent's rear-guards in the chosen unit's column are locked (242 on 0xE0026) and noted to stay
        locked in their next end phase (bt17.c 906, put BEFORE the lock); the other column is untouched"""
        bc = next(c.id for c in ti.DB["cards"].values() if c.code == "G-BT03/009")
        units = [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and not c.code.startswith("G-")][:3]
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        fl, bl, fr = (ti.put(g, 1, cid, pos) for cid, pos in zip(units, ("FL", "BL", "FR")))
        ab = next(a for a in ti.DB["cards"][bc].abilities if a.index == 1)
        f = ip.Frame(ab, 0, g.vg(0), bc, "auto")
        f.k, f.sel[0] = 1, [fl]
        for e in ab.st[1]["effects"]:
            ip.effect(g, f, e)
        self.assertEqual((g.inst[fl].locked, g.inst[bl].locked, g.inst[fr].locked), (True, True, False))
        self.assertEqual(set(g.keep_locked_cards), {fl, bl})


if __name__ == "__main__":
    unittest.main()
