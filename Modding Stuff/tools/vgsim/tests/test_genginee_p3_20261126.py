"""g-engine P3 (2026-11-26, gc1.c GC1_P3): actions 1969 / 970 (were 966 / 967 until 2026-11-27: pr04.c owns 966) -> status 620 / 621. The exe's choose test 0x140117d60 runs only in
the effect executor's target purge (query flag 0x606 has no writer): the unit can be chosen and the effect does nothing to it."""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti  # noqa: F401
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


class OwnerResist620(unittest.TestCase):
    @ti.covers(("action", 1969))
    def test_owner_effects_purged_opponent_not(self):
        g = _game()
        u = _unit(g, 0, 1)
        g.move(u, "circle", "FL")
        mine = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)
        theirs = ip.Frame(None, 1, g.vg(1), g.inst[g.vg(1)].cid, 1)
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(type(g), "cont_flags", lambda self, x: {"owner_resist"} if x == u else set()):
            self.assertEqual(ip._affectable(g, mine, [u]), [])            # its owner's effect: purged
            self.assertEqual(ip._affectable(g, theirs, [u]), [u])         # the opponent's effect: unchanged


class TriggerResist621(unittest.TestCase):
    """status 621: a trigger effect of the unit's owner gives it nothing (critical and power); another unit still gets them."""

    @ti.covers(("action", 1970))
    def test_critical_trigger_gives_nothing(self):
        from vgsim import carddb as cdb
        from vgsim.engine import Trig
        g = _game()
        vg = g.vg(0)
        crit = next((u for u in g.p[0].deck if g.card(u).trigger_kind == cdb.TR_CRIT), None)
        if crit is None:
            self.skipTest("no critical trigger in the test deck")
        g.move(crit, "trigger")
        g.trig = Trig(crit, 0, "drive")
        p0, c0 = g.power(vg), g.crit(vg)
        with mock.patch.object(ip, "g_test", return_value=True),                 mock.patch.object(type(g), "cont_flags", lambda self, x: {"trigger_resist"} if x == vg else set()),                 mock.patch.object(type(g), "_trigger_done", lambda self: None):
            g._resolve_trigger(0, ("trigger", vg, vg))
            self.assertEqual((g.power(vg), g.crit(vg)), (p0, c0))        # 621: nothing
        with mock.patch.object(ip, "g_test", return_value=True),                 mock.patch.object(type(g), "_trigger_done", lambda self: None):
            g._resolve_trigger(0, ("trigger", vg, vg))
            self.assertGreater(g.power(vg), p0)                           # without 621: the trigger works
            self.assertEqual(g.crit(vg), c0 + 1)


if __name__ == "__main__":
    unittest.main()
