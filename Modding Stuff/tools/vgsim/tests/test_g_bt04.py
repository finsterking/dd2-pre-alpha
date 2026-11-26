"""G-BT04 checks on hand-built boards (2026-11-14). Needs vintage_g_bt04 in the cache (VGSIM_EXTRA_MODS=...,vintage_g_bt04,
VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_bt04
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if not any(c.code == "G-BT04/048" for c in ti.DB["cards"].values()):
        raise unittest.SkipTest("vintage_g_bt04 not in the card cache")


class GBT04(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_darkface_rests_an_opponent_unit_placed_on_rc(self):
        """009 #0 (VC GB2, [SB2]): their event 482 = our 74 'your opponent's unit is placed on RC' -> rest that unit"""
        df = next(c.id for c in ti.DB["cards"].values() if c.code == "G-BT04/009")
        g_unit = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ti.set_vg(g, 0, df)
        for _ in range(2):
            gu = g._new(g_unit, 0)
            g.p[0].gzone.append(gu)
            g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
            g.move(g.p[0].deck[-1], "soul")
        u = ti.take(g, 1, next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and not c.code.startswith("G-")))
        g.call(u, "FL")
        ti.settle(g)
        self.assertTrue(g.inst[u].rested)

    def test_jumpgal_front_row(self):
        """048 #1 (CONT GB1): 2+ other grade 1 or less rear-guards AND this unit on front-left OR front-right (the exe's OR
        condition list: count_compare high half 2) -> +5000; not in the back row, not with one other rear-guard"""
        jg = next(c.id for c in ti.DB["cards"].values() if c.code == "G-BT04/048")
        g_unit = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
        low = [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and c.grade <= 1 and not c.code.startswith("G-")][:2]
        for pos, others, bonus in (("FL", ("FR", "BC"), 5000), ("FR", ("FL", "BC"), 5000), ("BL", ("FR", "BC"), 0),
                                   ("FL", ("BC",), 0)):
            with self.subTest(pos=pos, others=others):
                g = ti.game(ti.V)
                ti.main_of(g, 0)
                gu = g._new(g_unit, 0)
                g.p[0].gzone.append(gu)
                g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
                u = ti.put(g, 0, jg, pos)
                for o, cid in zip(others, low):
                    ti.put(g, 0, cid, o)
                g._cc = None
                self.assertEqual(g.power(u, battle_bonus=False) - g.card(u).power, bonus)

    def test_hollyhock_counts_rear_guards_named_as_a_vc_unit(self):
        """102 #0 (CONT RC): your turn + your vanguard is Legion -> +2000 per rear-guard with the vanguard's or the mate's name
        (action 56 + gc1.c filter 910); no Legion or the opponent's turn -> nothing"""
        hh = next(c.id for c in ti.DB["cards"].values() if c.code == "G-BT04/102")
        picks = {}
        for c in ti.DB["cards"].values():           # three different names (reprints share one)
            if c.type == cdb.T_UNIT and not c.code.startswith("G-") and c.name not in picks and len(picks) < 3:
                picks[c.name] = c.id
        a, b, other = picks.values()
        for legion, turn, bonus in ((True, 0, 4000), (False, 0, 0), (True, 1, 0)):
            with self.subTest(legion=legion, turn=turn):
                g = ti.game(ti.V)
                ti.main_of(g, turn)
                ti.set_vg(g, 0, a)
                if legion:
                    g.p[0].legion.append(g._new(b, 0))
                u = ti.put(g, 0, hh, "FL")
                ti.put(g, 0, a, "BL")
                ti.put(g, 0, b, "BR")
                ti.put(g, 0, other, "FR")
                g._cc = None
                self.assertEqual(g.power(u, battle_bonus=False) - g.card(u).power, bonus)


if __name__ == "__main__":
    unittest.main()
