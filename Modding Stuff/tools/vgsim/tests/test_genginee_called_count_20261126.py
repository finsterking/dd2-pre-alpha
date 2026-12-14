"""g-engine 2026-11-26 piece 2 ("units called by this effect"): no engine part, the existing pieces count it.
- action 918 (AUTO / ACT) with cond_zone 0x1F0000 = per unit this ability called (G-BT11/003 "+2000 for each unit called");
- numbers 958-962 on a step condition 0 with zone 0x1F0000 = the called units as a select count (G-CHB01/001 "for each unit
  called, discard a card", G-FC04/004 "up to the number of units called");
- number 952 = your cards this resolution retired (G-FC04/004 "up to the number of units retired")."""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class CalledCount(unittest.TestCase):
    def setUp(self):
        self.g = _game()
        self.f = ip.Frame(None, 0, self.g.vg(0), self.g.inst[self.g.vg(0)].cid, 1)
        self.p = mock.patch.object(ip, "g_test", return_value=True)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    def test_918_counts_the_called_units(self):
        a, b = _unit(self.g, 0, 1), _unit(self.g, 0, 2)
        self.f.called = [a, b]
        self.assertEqual(ip.per_zone_count(self.g, self.f, {"cond_zone": 0x1F0000}), 2)
        self.f.called = []
        self.assertEqual(ip.per_zone_count(self.g, self.f, {"cond_zone": 0x1F0000}), 0)

    def test_step_condition_count_reads_the_called_units(self):
        a, b, c = (_unit(self.g, 0, k) for k in (1, 2, 3))
        self.f.called = [a, b, c]
        cond = {"kind": 5, "zone": 0x1F0000}
        self.f.ab = SimpleNamespace(st=[{"conditions": []}, {"conditions": [cond]}, {"conditions": [cond]}])
        self.assertEqual(ip.dyn_count(self.g, self.f, 959), 3)        # step 1's condition 0
        self.assertEqual(ip.dyn_count(self.g, self.f, 960), 3)        # step 2's
        self.assertEqual(ip.dyn_count(self.g, self.f, 958), 0)        # step 0 has no condition

    def test_always_true_count_condition(self):      # the template's filtered G zone count: kind 7, count 0, compare >=
        cond = {"kind": 7, "zone": 0x470002, "filters": 1, "filter": 8, "filter_value": 57, "count": 0, "count_compare": 1}
        self.assertTrue(ip.conditions_ok(self.g, self.f, [cond], 0, self.g.vg(0)))   # no brave G card: the step still runs
        self.f.ab = SimpleNamespace(st=[{"conditions": [cond]}])
        self.assertEqual(ip.dyn_count(self.g, self.f, 958), 0)                       # and its count is 0

    def test_952_your_retired_cards(self):
        mine, theirs = _unit(self.g, 0, 1), _unit(self.g, 1, 1)
        self.f.results = [(ip.RES_RETIRE, mine), (ip.RES_RETIRE, theirs), (ip.RES_CALL, mine)]
        self.assertEqual(ip.dyn_count(self.g, self.f, 952), 1)


if __name__ == "__main__":
    unittest.main()
