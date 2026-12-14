"""g-engine 2026-11-26 (gc1.c GC1_913_IS): filter 913 value | 0x100 = the card IS one of the cards chosen in select list
`value & 0xFF` of the ability resolving now (the Super's filter 9 0x290000NN "a card chosen in step N"; the importer maps it only
where list 0 still holds step N's pick). Fails closed. The test is the card itself, so a chosen card that moved still matches
until the next select's purge."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class ChosenIs913(unittest.TestCase):
    def setUp(self):
        self.g = _game()
        self.a, self.b = _unit(self.g, 1, 1), _unit(self.g, 1, 2)
        self.f = ip.Frame(None, 0, self.g.vg(0), self.g.inst[self.g.vg(0)].cid, 1)
        self.g.frames.append(self.f)
        self.p = mock.patch.object(ip, "g_test", return_value=True)
        self.p.start()

    def tearDown(self):
        self.p.stop()
        self.g.frames.remove(self.f)

    @ti.covers(("filter", 913))
    def test_same_step_moved_card(self):            # G-BT12/008: they choose a rear-guard, retire it, then bind "that card"
        self.f.sel[0] = [self.a]
        self.g.move(self.a, "drop")
        self.assertTrue(ip.filter_ok(self.g, self.a, 913, 0x100))
        self.assertFalse(ip.filter_ok(self.g, self.b, 913, 0x100))
        self.assertFalse(ip.filter_ok(self.g, self.a, 913, 0))          # NOT: the old meaning is unchanged
        self.assertTrue(ip.filter_ok(self.g, self.b, 913, 0))

    def test_later_step_condition(self):             # G-BT11/096: step 0 picks + binds; step 1's condition reads list 0
        self.f.sel[0] = [self.a]
        self.f.k = 1
        self.f.ctx.pop("sel_frozen", None)
        self.assertTrue(ip.filter_ok(self.g, self.a, 913, 0x100))

    def test_later_step_select_reads_frozen(self):   # a step's selects read list 0 as it was when the step began
        self.f.k = 1
        self.f.ctx["sel_frozen"] = (1, [[self.a]])
        self.f.sel[0] = [self.b]
        self.assertTrue(ip.filter_ok(self.g, self.a, 913, 0x100))
        self.assertFalse(ip.filter_ok(self.g, self.b, 913, 0x100))

    def test_fails_closed(self):
        self.assertFalse(ip.filter_ok(self.g, self.a, 913, 0x100))      # nothing chosen
        self.f.sel[0] = [self.a]
        self.assertFalse(ip.filter_ok(self.g, self.a, 913, 0x101))      # list 1 empty
        self.assertFalse(ip.filter_ok(self.g, self.a, 913, 0x107))      # a bad list
        self.assertTrue(ip.filter_ok(self.g, self.a, 913, 7))           # NOT with a bad list: passes (the engine's "no list")
        self.g.frames.remove(self.f)
        try:
            self.assertFalse(ip.filter_ok(self.g, self.a, 913, 0x100))  # no ability resolving
            self.assertTrue(ip.filter_ok(self.g, self.a, 913, 0))
        finally:
            self.g.frames.append(self.f)


if __name__ == "__main__":
    unittest.main()
