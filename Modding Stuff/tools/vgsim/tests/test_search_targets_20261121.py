"""vgsim.search_targets (gfix-checker 2026-11-21): a filtered deck search is found; a search of another zone is not."""
import unittest
from types import SimpleNamespace

from vgsim import search_targets as stg


class SearchSelects(unittest.TestCase):
    def test_finds_deck_search_only(self):
        deck = {"zone": 0x50001, "filters": 2, "filter": 0x10007, "filter_value": 2, "filter2": 8, "filter2_value": 26}
        drop = {"zone": 0x60001, "filters": 1, "filter": 7, "filter_value": 2}
        plain = {"zone": 0x50001}                             # no filter: any card is a target
        ab = SimpleNamespace(index=1, st=[{"selects": [deck, drop, plain]}])
        got = list(stg.deck_search_selects(SimpleNamespace(abilities=[ab])))
        self.assertEqual([(i, k, s["zone"]) for i, k, s in got], [(1, 0, 0x50001)])


if __name__ == "__main__":
    unittest.main()
