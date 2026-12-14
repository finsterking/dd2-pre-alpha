"""g-engine 2026-11-26 Ultimate Stride (gunits.c GU_ULTIMATE): a Stride row whose step-0 condition is "3+ face-up G zone cards"
(kind 7 on 0x470002 >= 3) is offered only with that many face-up G zone cards (G-BT13/001 / 002 Zeroth Dragons)."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, setUpModule  # noqa: F401 (loads ti.DB)


class UltimateGate(unittest.TestCase):
    def test_three_face_up_needed(self):
        g = _game()
        row = mock.Mock(kind=8, st=[{"conditions": [{"kind": 7, "zone": 0x470002, "count": 3, "count_compare": 1}]}])
        card = mock.Mock(abilities=[row])
        g.p[0].gzone = ["a", "b", "c", "d"]
        ups = {"a": True, "b": True, "c": False, "d": False}
        insts = {k: mock.Mock(face_down=not v) for k, v in ups.items()}
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(type(g), "card", lambda self, u: card), mock.patch.dict(g.inst, insts):
            self.assertTrue(g._ult_withheld(0, "c"))                   # 2 face up < 3
            insts["c"].face_down = False
            self.assertFalse(g._ult_withheld(0, "d"))                  # 3 face up
        normal = mock.Mock(kind=8, st=[{"conditions": []}])
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(type(g), "card", lambda self, u: mock.Mock(abilities=[normal])):
            self.assertFalse(g._ult_withheld(0, "a"))                  # a normal G unit: untouched


if __name__ == "__main__":
    unittest.main()
