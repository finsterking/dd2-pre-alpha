"""g-engine P7 (2026-11-26, gc1.c GC1_P7): select place 39 = the game's place 1 (an open RC) limited to the circle a select
chose earlier in this ability (the ability store's circle list; vgsim f.ctx["circles_chosen"]). G-BT05/007 Chaos Universe:
you choose your opponent's open RC, your opponent chooses the hand card that goes there."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class ChosenCircle39(unittest.TestCase):
    def _f(self, g):
        return ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)

    def test_only_the_chosen_open_circle(self):
        g = _game()
        f = self._f(g)
        f.ctx["circles_chosen"] = [("rc", 1, "FR")]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.free_circles(g, 1, {"place": 39}, f), ["FR"])
            self.assertEqual(ip.free_circles(g, 0, {"place": 39}, f), [])          # the other side: none
            g.move(_unit(g, 1, 1), "circle", "FR")
            self.assertEqual(ip.free_circles(g, 1, {"place": 39}, f), [])          # not open any more: none
            f.ctx["circles_chosen"] = []
            self.assertEqual(ip.free_circles(g, 1, {"place": 39}, f), [])          # nothing chosen: none


if __name__ == "__main__":
    unittest.main()
