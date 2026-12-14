"""g-gaps-9 2026-11-30: the two shared build rules in modtool.build_ability (_gb_single_gate, _cc_on_selected).
python -E -X utf8 test_g_rules_20261130.py"""
import os
import sys
import unittest

sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')]
import abilities  # noqa: E402
import modtool  # noqa: E402

C = 'steps[0].conditions[0]'
E = 'steps[0].effects[0]'


def gb_row(keyword=15, count=1, join=0):
    r = bytes(abilities.ROW_SIZE)
    for f, v in (('keyword', keyword), ('steps', 1), ('steps[0].conditions_count', 1), (C + '.kind', 7),
                 (C + '.zone', 0x470002), (C + '.count', count), (C + '.count_compare', join << 16 | 4)):
        r = abilities.put(r, f, v)
    return r


class GbSingleGate(unittest.TestCase):
    def test_gb1_condition_becomes_true(self):
        n = []
        r = modtool._gb_single_gate(gb_row(), n)
        self.assertEqual((abilities.get(r, C + '.kind'), abilities.get(r, C + '.count')), (0, 0))
        self.assertEqual(len(n), 1)

    def test_and_join_kept(self):
        r = modtool._gb_single_gate(gb_row(join=1), [])
        self.assertEqual(abilities.get(r, C + '.count_compare'), 1 << 16)

    def test_or_join_untouched(self):
        self.assertEqual(modtool._gb_single_gate(gb_row(join=2), []), gb_row(join=2))

    def test_other_keyword_or_count_untouched(self):
        self.assertEqual(modtool._gb_single_gate(gb_row(keyword=26), []), gb_row(keyword=26))
        self.assertEqual(modtool._gb_single_gate(gb_row(keyword=16, count=1), []), gb_row(keyword=16, count=1))


class CounterChargeOnSelected(unittest.TestCase):
    def row(self, selects=0):
        r = bytes(abilities.ROW_SIZE)
        for f, v in (('steps', 1), ('steps[0].effects_count', 1), (E + '.action', 6), (E + '.target', 1), (E + '.amount', 2),
                     ('steps[0].selects_count', selects)):
            r = abilities.put(r, f, v)
        return r

    def test_retail_shape(self):
        r = modtool._cc_on_selected(self.row(), [])
        self.assertEqual(abilities.get(r, 'steps[0].selects_count'), 1)
        self.assertEqual(abilities.get(r, 'steps[0].selects[0].zone'), 0x70003)
        self.assertEqual(abilities.get(r, 'steps[0].selects[0].number'), 0x20001)   # count 2, mode 1
        self.assertEqual((abilities.get(r, E + '.target'), abilities.get(r, E + '.amount')), (0x1B0000, 0))

    def test_after_existing_select(self):
        r = modtool._cc_on_selected(self.row(selects=1), [])
        self.assertEqual(abilities.get(r, 'steps[0].selects[1].zone'), 0x70003)
        self.assertEqual(abilities.get(r, E + '.target'), 0x1C0000)

    def test_option_branch_gates_the_select(self):   # Tara G-BT13/018 = retail D-BT03/105: CC1 or SC1
        r = abilities.put(abilities.put(self.row(selects=1), E + '.cond_kind', 18), E + '.cond_count', 1)
        r = modtool._cc_on_selected(r, [])
        self.assertEqual((abilities.get(r, 'steps[0].selects[1].cond_kind'), abilities.get(r, 'steps[0].selects[1].cond_count')), (18, 1))
        self.assertEqual(abilities.get(modtool._cc_on_selected(self.row(), []), 'steps[0].selects[0].cond_kind'), 0)   # no option: ungated


if __name__ == '__main__':
    unittest.main()
