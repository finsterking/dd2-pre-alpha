"""2026-12-07 G-wide scan: `vgsim oracle selects` reported 12 rows, 11 of them false (1 real: G-CB03/026, "grade 1 or greater"
written as grade 18 / compare 1, which a deck search never reads).
- power filters 26-31 add their criterion through 0x14011af00 (criterion 3, same shape as the grade one 0x14011aeb0), not
  in QUERY_ADDS: every power filter read as dead (G-CMB01/016 Benon, G-FC01/050 Peaker, G-CHB02/015, G-BT14/029 ...).
- zone low 0xE3 is our engine's (dzbt11_e5.c: the select's grade is the fixed total): the exe-only emulator cannot see it.
- a grade field that a grade filter pair repeats exactly (G-CHB01/010: grade 2 <= and filter 19 = 2) says nothing more.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_oracle_selects_20261207
"""
import unittest

from vgsim import oracle as o


class OracleSelects(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.exe = o.Exe()
        except Exception as e:   # noqa: BLE001 (no exe copy / unicorn)
            raise unittest.SkipTest(f"emulator unavailable: {e}")

    def use(self, **sel):
        self.exe.heap_top = o.HEAP
        return o.selector_use(self.exe, sel)

    def test_power_filters_add_a_criterion(self):
        for f in (26, 27):
            _g, adds, pairs = self.use(zone=0x50001, filters=1, filter=f, filter_value=6000)
            self.assertEqual((adds, pairs), (1, 1), f"power filter {f}")

    def test_grade_filter_still_counts(self):
        _g, adds, pairs = self.use(zone=0x50001, filters=1, filter=18, filter_value=1)
        self.assertEqual((adds, pairs), (1, 1))

    def test_fourth_pair_in_the_grade_slot(self):
        """G-CB03/026: filters 4, the grade slot (18 / 1) is read as the 4th pair = grade >= 1 (criterion 0x14011aeb0)"""
        _g, adds, pairs = self.use(zone=0x50001, filters=4, filter=0x20002, filter_value=135, filter2=0x20002, filter2_value=479,
                                   filter3=2, filter3_value=480, grade=18, grade_compare=1)
        self.assertEqual((adds, pairs), (4, 4))

    def test_redundant_grade_field_table(self):
        self.assertEqual(o.GRADE_FILTER_CMP[19], 2, "filter 19 = grade <=, compare 2")


if __name__ == "__main__":
    unittest.main()
