"""Event 186 "when your G unit strides" reaches the heart's VC rows (FightActStride fires it after the G unit is on VC; retail
Chronojet's row sits on that grade 3): G-TD01/002 Chronojet Dragon #1 triggers when a G unit strides on it.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_stride_events
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti

CHRONOJET = 31002                               # G-TD01/002 (vintage_g_td01_td03): #1 [AUTO](VC) when your G unit strides


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if CHRONOJET not in ti.DB["cards"]:
        raise unittest.SkipTest("vintage_g_td01_td03 not in the card cache")


class StrideEvent(unittest.TestCase):
    def test_heart_hears_186(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        ti.set_vg(g, 0, CHRONOJET)
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        g.standby.clear()
        g.stride(0, gunit)
        self.assertEqual(g.inst[g.heart_of(gunit)].cid, CHRONOJET)
        queued = [(x["cid"], x["ab"].index) for x in g.standby]
        self.assertIn((CHRONOJET, 1), queued)

    def test_not_on_rear_guard(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        ti.put(g, 0, CHRONOJET, "FL")                # a VC row on a rear-guard Chronojet does not trigger
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        g.standby.clear()
        g.stride(0, gunit)
        self.assertNotIn(CHRONOJET, [x["cid"] for x in g.standby if g.inst[x["holder"]].zone == "circle"])


HEARTBLAZE = 8818                               # DZ-BT09/018: its CONT pays any unnamed Stride discard cost by removing it


class HeartblazeStride(unittest.TestCase):
    def test_heartblaze_pays_the_stride_cost(self):
        """The author's G rows (and the tester pack's, copied from DZ-BT06/005#0) carry option 2 = remove a Primordial
        Heartblaze from hand or drop. With no hand to discard, the stride still resolves by removing it."""
        g = ti.game((cdb.VINTAGE, 225, 225))
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        row = next(a for a in g.card(gunit).abilities if a.kind == 8)
        if not any(e.get("filter_value") == HEARTBLAZE for s in row.st for e in s["costs"]):
            self.skipTest("this pool's stride row has no Heartblaze option (the loader build predates it)")
        ti.main_of(g, 0)
        ti.set_vg(g, 0, CHRONOJET)
        ti.set_vg(g, 1, CHRONOJET)
        for u in list(g.p[0].hand):
            g.move(u, "drop")
        hb = ti.to(g, 0, HEARTBLAZE, "drop")
        g.phase, g.pending = "stride_step", (0, "stride", None)
        self.assertIn(("stride", gunit), g.legal_moves())
        g.apply(("stride", gunit))
        ti.settle(g)
        self.assertEqual(g.vg(0), gunit)
        self.assertEqual(g.inst[hb].zone, "removed")


if __name__ == "__main__":
    unittest.main()
