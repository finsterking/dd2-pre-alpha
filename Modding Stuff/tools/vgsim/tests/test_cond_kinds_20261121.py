"""vgsim.cond_kinds (gfix-checker-2 2026-11-21): unknown step / entry condition kinds are found, known ones are not."""
import unittest
from types import SimpleNamespace as NS

from vgsim import cond_kinds as ck


class CondKinds(unittest.TestCase):
    def test_unknown(self):
        card = NS(abilities=[NS(index=1, st=[{"conditions": [{"kind": 5}, {"kind": 733}],
                                              "effects": [{"cond_kind": 65543}, {"cond_kind": 802}], "selects": []}])])
        self.assertEqual(ck.unknown_kinds(card, known={5, 7}), [(1, 0, "condition", 733), (1, 0, "entry condition", 802)])


if __name__ == "__main__":
    unittest.main()
