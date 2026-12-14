"""g-engine 2026-11-26 (gc1.c GC1_GZ_COUNTS): numbers 963 = two for each face-up card in your G zone, 964 = that number + 1
(the Super's 905 G zone count x2 / +1: G-BT11/011, G-CB05/004, 005, G-BT12/017 / G-BT12/010, S08)."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class GZoneCounts(unittest.TestCase):
    def setUp(self):
        self.g = _game()
        self.f = ip.Frame(None, 0, self.g.vg(0), self.g.inst[self.g.vg(0)].cid, 1)
        self.p = mock.patch.object(ip, "g_test", return_value=True)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def test_963_964_gzone_x2_plus1(self):           # gc1.c GC1_GZ_COUNTS: G-BT11/011 "two for each", G-BT12/010 "+1"
        for k in range(3):
            u = _unit(self.g, 0, k + 1)
            self.g.move(u, "gzone")
            self.g.inst[u].face_down = False
        n = ip.dyn_count(self.g, self.f, 954)
        self.assertEqual(ip.dyn_count(self.g, self.f, 963), 2 * n)
        self.assertEqual(ip.dyn_count(self.g, self.f, 964), n + 1)
        self.assertGreaterEqual(n, 3)


if __name__ == "__main__":
    unittest.main()
