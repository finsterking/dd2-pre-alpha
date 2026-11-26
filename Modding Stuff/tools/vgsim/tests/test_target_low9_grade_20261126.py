"""2026-11-26 (C3 builder A, G-RC01/013 Sanctuary Guard Arc): an effect target with zone low 9 takes the grade criterion from
target_number / target_compare. VGDD2.exe builds the target query from the entry's target block (build_card_query, r9 = entry +
0x40, see test_genginee_p1_20261125), the select layout, so target + 0x20 / + 0x24 are the query's grade / grade_compare
(abilities.py: target_number 0x60 / target_compare 0x64 = a select's grade / grade_compare). Retail rows of this shape:
D-BT02/DSR02#0 "all of your grade 3 units" (3, compare 5), DZ-BT08/103#0 and D-LBT03/003#0 "grade N or greater" (compare 1)."""
import unittest

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class TargetLow9Grade(unittest.TestCase):
    def _board(self):
        g = _game()
        g1, g3 = _unit(g, 0, 1), _unit(g, 0, 3)
        g.move(g1, "circle", "FL")
        g.move(g3, "circle", "FR")
        return g, ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1), g1, g3

    def test_grade_equal(self):                     # D-BT02/DSR02#0: grade 3 units only
        g, f, g1, g3 = self._board()
        got = ip.targets(g, f, {"target": 0x10009, "target_number": 3, "target_compare": 5})
        self.assertIn(g3, got)
        self.assertNotIn(g1, got)

    def test_grade_or_less(self):                   # G-RC01/013 #0: grade 1 or less units (compare 2)
        g, f, g1, g3 = self._board()
        got = ip.targets(g, f, {"target": 0x10009, "target_number": 1, "target_compare": 2})
        self.assertIn(g1, got)
        self.assertNotIn(g3, got)

    def test_no_compare_takes_all(self):            # no criterion: every unit of the zone, as before
        g, f, g1, g3 = self._board()
        got = ip.targets(g, f, {"target": 0x10009})
        self.assertIn(g1, got)
        self.assertIn(g3, got)


if __name__ == "__main__":
    unittest.main()
