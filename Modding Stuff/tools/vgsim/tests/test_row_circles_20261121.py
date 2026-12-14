"""vgsim.row_circles (gfix-checker-2 2026-11-21): a circle-22 row on event 1955 (Thunderbolt's shape) is found; the G
guardian call row (311) and a circle-23 row are not."""
import unittest
from types import SimpleNamespace as NS

from vgsim import row_circles as rc


def card(*rows):
    return NS(abilities=[NS(index=i, circles=c, events=e) for i, (c, e) in enumerate(rows)])


class RowCircles(unittest.TestCase):
    def test_thunderbolt_shape(self):
        self.assertEqual(rc.bad_circle22(card(((22,), [0x3BB]))), [(0, [955])])

    def test_guardian_and_face_up_ok(self):
        self.assertEqual(rc.bad_circle22(card(((22,), [0x137]), ((23,), [0x3BB]), ((), []))), [])


if __name__ == "__main__":
    unittest.main()
