"""g-engine P1 (2026-11-25): a deck-top target's target_number goes through the number resolver.
VGDD2.exe: table_effect_targets 0x1400b1163 -> build_card_query(r9 = entry + 0x40) -> zone_high_resolve case 0x19
(0x1400b8de9) = query_add_zone(q, 6, resolve_number(ctx, [target + 0x20])); target_number sits at target + 0x20.
G-BT08/030 Elsie #2: reveal deck top 956 (the cards this ability put into the drop) and call them."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class TopNDynamic(unittest.TestCase):
    def _frame(self, g):
        return ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)

    def test_literal_and_default(self):
        g = _game()
        f = self._frame(g)
        self.assertEqual(ip.top_n(g, f, {"target": 0x190001, "target_number": 3}), 3)
        self.assertEqual(ip.top_n(g, f, {"target": 0x190001}), 1)              # 0 = one card (the row default)
        self.assertEqual(len(ip.targets(g, f, {"target": 0x190001, "target_number": 2})), 2)

    def test_956_counts_this_abilitys_drops(self):
        g = _game()
        f = self._frame(g)
        f.results += [(4, _unit(g, 0, 1)), (4, _unit(g, 0, 2))]               # two PutDrop results (store type 4)
        with mock.patch.object(ip, "g_test", return_value=True):
            tops = ip.targets(g, f, {"target": 0x190001, "target_number": 956})
        self.assertEqual(tops, list(reversed(g.p[0].deck[-2:])))

    def test_dynamic_zero_takes_nothing(self):
        g = _game()
        f = self._frame(g)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.targets(g, f, {"target": 0x190001, "target_number": 956}), [])
            n = len(g.p[0].deck)
            ip.effect(g, f, {"action": 319, "target": 0x190001, "target_number": 956})   # a slice of 0 is not the whole deck
        self.assertEqual(len(g.p[0].deck), n)


class StepCondCount958(unittest.TestCase):
    """gc1.c numbers 958-962: the cards condition 0 of step n - 958 of the resolving row finds."""

    def test_counts_the_steps_condition_selector(self):
        g = _game()
        for c, pos in zip((1, 2, 3), ip.RCS):
            g.move(_unit(g, 0, c), "circle", pos)
        ab = mock.Mock(st=[{"conditions": []}, {"conditions": [{"kind": 7, "zone": 0x30001, "count": 1}]}])
        f = ip.Frame(ab, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.dyn_count(g, f, 959), 3)                # step 1: your rear-guards
            self.assertEqual(ip.dyn_count(g, f, 958), 0)                # step 0 has no condition
            self.assertEqual(ip.dyn_count(g, f, 962), 0)                # no step 4


class PerZone918P1(unittest.TestCase):
    def _f(self, g):
        return ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)

    @ti.covers(("action", 918))
    def test_draw_per_card(self):
        g = _game()
        for c, pos in zip((1, 2), ip.RCS):
            g.move(_unit(g, 0, c), "circle", pos)
        f, hand = self._f(g), len(g.p[0].hand)
        with mock.patch.object(ip, "g_test", return_value=True):
            ip.effect(g, f, {"action": 918, "target": 1, "amount": 5, "amount2": 1, "cond_zone": 0x30001})
        self.assertEqual(len(g.p[0].hand), hand + 2)

    def test_number_mode(self):
        g = _game()
        f = self._f(g)
        f.results += [(4, _unit(g, 0, 1)), (4, _unit(g, 0, 2))]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.per_zone_count(g, f, {"cond_zone": 0, "cond_count": 956}), 2)
            self.assertEqual(ip.per_zone_count(g, f, {"cond_zone": 0, "cond_count": 0}), 0)


class ByKeyword918(unittest.TestCase):
    """gc1.c filter 918 (P4): the resolving ability is your row with header keyword `value` (28 = magia; 0 = any)."""

    @ti.covers(("filter", 918))
    def test_magia_row_resolving(self):
        g = _game()
        mine, theirs = _unit(g, 0, 1), _unit(g, 1, 1)
        ab = mock.Mock(keyword=28)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.filter_ok(g, mine, 918, 28))            # nothing resolving
            g.frames.append(ip.Frame(ab, 0, g.vg(0), g.inst[g.vg(0)].cid, 1))
            try:
                self.assertTrue(ip.filter_ok(g, mine, 918, 28))
                self.assertTrue(ip.filter_ok(g, mine, 918, 0))
                self.assertFalse(ip.filter_ok(g, mine, 918, 15))        # another keyword
                self.assertFalse(ip.filter_ok(g, theirs, 918, 28))      # the event card is the opponent's
            finally:
                g.frames.pop()


if __name__ == "__main__":
    unittest.main()
