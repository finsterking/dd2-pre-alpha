"""G-TD06 Time Leap (2026-11-14, engine 10.6.158 tleap.c action 914 / filter 905 + retail D-PR/676's grade +1 deck call;
rows from tools/mod_pipeline/time_leap.py). Needs vintage_g_td06 in the cache (VGSIM_EXTRA_MODS=...,vintage_g_td06,
VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_td06
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

METALLICA, ZIMUDAR, UL_GIR, TIMEBREAK = 21161, 21165, 21169, 21171


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in ti.DB["cards"] for c in (METALLICA, ZIMUDAR, UL_GIR, TIMEBREAK)):
        raise unittest.SkipTest("vintage_g_td06 not in the card cache")


class GTD06(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_timebreak_time_leap(self):
        """011 #0: GB1, placed on RC from hand: time leap another rear-guard - bound, a grade +1 card called from the deck;
        at the end of the turn the called unit goes to the deck bottom and the bound card comes back to RC"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        gu = g._new(METALLICA, 0)                  # one face-up G unit: Generation Break 1
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
        leaper = ti.put(g, 0, UL_GIR, "FL")        # grade 1 -> a grade 2 from the deck
        tb = ti.put(g, 0, TIMEBREAK, "FR")
        ti.to(g, 0, ZIMUDAR, "deck")
        ab = g.card(tb).abilities[0]
        g.frames.append(ip.Frame(ab, 0, tb, g.inst[tb].cid, "auto"))
        g._run()
        ti.settle(g)
        self.assertEqual(g.zone_of(leaper), "bind")
        self.assertIn(leaper, g.time_leaped[0])
        called = [u for p, u in g.p[0].circles.items() if u not in (None, tb) and p != "VC"]
        self.assertTrue(called and all(g.card(u).grade == 2 for u in called), [g.name(u) for u in called])
        self.assertEqual(len(g.delayed), 1)
        g._phase_end()
        ti.settle(g)
        self.assertEqual(g.zone_of(leaper), "circle")              # called back from the bind zone (filter 905)
        self.assertEqual(g.p[0].deck[0] if g.p[0].deck else None, called[0])    # the called unit at the deck bottom (deck[0])
        g.validate()


if __name__ == "__main__":
    unittest.main()
