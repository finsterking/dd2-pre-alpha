"""g-engine-2 2026-11-27: the G guardian package (gc1.c, FC04/025-072), the vgsim twin of the engine pieces:
- event 1963 "this card is discarded from hand for the cost of calling a G guardian", source = that G guardian (fired from
  Game._discarded when the resolving row is a G guardian's circle-22 call row paying a cost; filters apply to the source);
- filter 919 "is a G guardian" = the card has no Stride row (kind 8).
Uses test_gguard_spec_20261121's G guardian fixture (deck 11, a Heal paid for the call).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gguard_package_20261127
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import interp as ip
from vgsim.tests import test_gguard_spec_20261121 as spec


def setUpModule():
    spec.setUpModule()


class GGuardPackage(unittest.TestCase):
    fight, gg = spec.Spec.fight, spec.Spec.gg          # the fixture only (subclassing Spec would run its tests again)

    def setUp(self):
        spec.Spec.setUp(self)
        self._gt = mock.patch.object(ip, "_G_TEST", True)
        self._gt.start()

    def tearDown(self):
        self._gt.stop()
        spec.Spec.tearDown(self)

    def test_1963_per_discarded_card_with_the_g_guardian_as_source(self):
        fired = []
        orig = E.Game.fire

        def spy(g, event, subject, fsub=None, player=None, holders=None, **ctx):
            if event == 1963:
                fired.append((subject, fsub, player))
            return orig(g, event, subject, fsub=fsub, player=player, holders=holders, **ctx)

        with mock.patch.object(E.Game, "fire", spy):
            g, _ = self.fight()
        called = [u for u in self.gg(g) if g.inst[u].zone == "gc"]
        self.assertTrue(called, g.log_lines[-30:])
        self.assertEqual(len(fired), 1, fired)
        heal, src, player = fired[0]
        self.assertEqual(g.card(heal).trigger, 4)                 # the Heal paid for the call
        self.assertEqual(src, called[0])                          # source = the G guardian
        self.assertEqual(player, 0)

    def test_no_1963_without_the_g_test_engine(self):
        self._gt.stop()
        with mock.patch.object(ip, "_G_TEST", False):
            fired = []
            orig = E.Game.fire
            with mock.patch.object(E.Game, "fire", lambda g, ev, s, **k: (fired.append(ev) if ev == 1963 else None, orig(g, ev, s, **k))[1]):
                self.fight()
        self._gt.start()
        self.assertEqual(fired, [])

    def test_919_is_a_g_guardian(self):
        g, _ = self.fight(until_called=False)
        guardian = self.gg(g)[0]
        self.assertTrue(ip.filter_ok(g, guardian, 919, 0))
        stride = next((u for u in g.inst if any(a.kind == 8 for a in g.card(u).abilities)), None)
        if stride is not None:
            self.assertFalse(ip.filter_ok(g, stride, 919, 0))


if __name__ == "__main__":
    unittest.main()
