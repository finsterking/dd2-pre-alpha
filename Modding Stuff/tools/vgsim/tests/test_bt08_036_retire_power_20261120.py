"""G-BT08/036 Barking Dragon Tamer (2026-11-20, G test engine gc1.c): action 1950 = [Power] + amount x every card this resolution
retired (yours and the opponent's: RES_RETIRE results, as condition 1082); number 952 = the opponent's "same number".

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_bt08_036_retire_power_20261120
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


class PowerPerRetire(unittest.TestCase):
    @ti.covers(("action", 1950))
    def test_950(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, 2)
        f.results += [(ip.RES_RETIRE, 101), (ip.RES_RETIRE, 102), (ip.RES_RETIRE, 201), (4, 300)]   # 3 retires + a PutDrop
        before = g.power(vg)
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(ip, "targets", return_value=[vg]):
            ip.effect(g, f, {"action": 1950, "amount": 1000, "target": 0x210000, "duration": 1})
        self.assertEqual(g.power(vg) - before, 3000)


if __name__ == "__main__":
    unittest.main()
