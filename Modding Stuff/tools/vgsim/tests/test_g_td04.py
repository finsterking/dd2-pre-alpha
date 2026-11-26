"""G-TD04 Blue Cavalry of the Divine Marine Spirits checks on hand-built boards (2026-11-13): the battle-count abilities the
forced audit's single battle cannot reach, and the sentinel in a real guard. Needs vintage_g_td04 in the cache
(VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01,vintage_g_td04, VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_td04
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_g_sentinels import guard

TIDAL_BORE, THAVAS, PHAIDRA = 31061, 31062, 31072


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in ti.DB["cards"] for c in (TIDAL_BORE, THAVAS, PHAIDRA)):
        raise unittest.SkipTest("vintage_g_td04 not in the card cache")


class GTD04(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def _board(self, battles):
        g = ti.game(ti.V)
        ti.main_of(g, 0)

        g.p[0].battles = battles
        gu = g._new(TIDAL_BORE, 0)                 # two face-up G units for Generation Break 2
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
        return g

    def _run(self, g, holder, index):
        ab = g.card(holder).abilities[index]
        g.frames.append(ip.Frame(ab, 0, holder, g.inst[holder].cid, "auto"))
        g._run()
        ti.settle(g)

    def test_tidal_bore_hit_third_battle(self):
        """001 #2 (scan #4 text): VC hit, the third battle of the turn or later: draw 1, call up to one card from hand"""
        for battles, fires in ((2, False), (3, True)):
            with self.subTest(battles=battles):
                g = self._board(battles)
                v = ti.set_vg(g, 0, TIDAL_BORE)
                hand, rgs = len(g.p[0].hand), sum(1 for p, u in g.p[0].circles.items() if u is not None and p != "VC")
                self._run(g, v, 2)
                rgs_after = sum(1 for p, u in g.p[0].circles.items() if u is not None and p != "VC")
                drew_and_called = (len(g.p[0].hand) - hand + (rgs_after - rgs), rgs_after - rgs)   # +1 card, then one hand card called
                self.assertEqual(drew_and_called, (1, 1) if fires else (0, 0))

    def test_thavas_fourth_battle(self):
        """002 #0: VC GB2 attacks a vanguard, the fourth battle or later: critical +1 until end of that battle"""
        for battles, fires in ((3, False), (4, True)):
            with self.subTest(battles=battles):
                g = self._board(battles)
                v = ti.set_vg(g, 0, THAVAS)
                gu = g._new(TIDAL_BORE, 0)
                g.p[0].gzone.append(gu)
                g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
                crit = g.crit(v)
                self._run(g, v, 0)
                self.assertEqual(g.crit(v) - crit, 1 if fires else 0)

    def test_phaidra_sentinel(self):
        """012 #1: [discard] placed on GC: one of your units being attacked cannot be hit"""
        g, _ = guard(PHAIDRA, False)
        self.assertTrue(any("cannot be hit" in x for x in g.log_lines))


if __name__ == "__main__":
    unittest.main()
