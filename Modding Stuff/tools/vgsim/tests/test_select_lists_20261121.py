"""vgsim.select_lists (gfix-checker-2 2026-11-21): a 913 reading a list an earlier step fills passes; Good End Dragger's
shape (call in list 0, ride with 913 value 1) and a same-step list are found."""
import unittest
from types import SimpleNamespace as NS

from vgsim import select_lists as sl

SEARCH = {"zone": 0x50009}
CALL = {"zone": 0x3F0000}


def ride(v):
    return {"zone": 0x3F0000, "filters": 1, "filter": 913, "filter_value": v}


def card(*steps):
    return NS(code="X", abilities=[NS(index=1, st=[{"selects": list(s)} for s in steps])])


class SelectLists(unittest.TestCase):
    def test_good_end_dragger_shape(self):
        self.assertEqual(sl.empty_list_rows(card([SEARCH], [CALL], [ride(1)])), [(1, 2, "select 0", 1)])

    def test_earlier_list_ok(self):
        self.assertEqual(sl.empty_list_rows(card([SEARCH], [CALL], [ride(0)])), [])
        self.assertEqual(sl.empty_list_rows(card([SEARCH, CALL], [ride(1)])), [])

    def test_same_step_is_not_enough(self):
        self.assertEqual(sl.empty_list_rows(card([CALL, ride(0)])), [(1, 0, "select 1", 0)])

    def test_effect_target_filter(self):
        c = NS(code="X", abilities=[NS(index=1, st=[{"selects": [CALL]},
                                                    {"effects": [{"target_filters": 1, "target_filter": 913,
                                                                  "target_filter_value": 2}]}])])
        self.assertEqual(sl.empty_list_rows(c), [(1, 1, "effect 0", 2)])


if __name__ == "__main__":
    unittest.main()
