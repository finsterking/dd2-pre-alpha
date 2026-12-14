"""G test engine cost pieces (2026-11-20, gc1.c; the user approved): action 1951 = Chronofang G-BT07/010 CONT status 591 (Stride-cost
discards count grade +3 and are bound face up), 952 = Pichan G-BT08/104 (this unit's column loses Resist this turn), 953 = Hyakko
G-BT07/104 (your vanguard's next CB4+ / SB6+ ability costs [0] this turn).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_cost_pieces_20261120
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class CostPieces(unittest.TestCase):
    def _game(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        return g

    @ti.covers(("action", 1951))
    def test_951_chronofang(self):
        g = self._game()
        vg = g.vg(0)
        ab = SimpleNamespace(st=[{"conditions": [], "effects": [{"action": 1951, "target": 0x260001, "duration": 0}]}], index=0)
        pflags = {0: {}, 1: {}}
        with mock.patch.object(ip, "g_test", return_value=True):
            g._apply_cont_body(ip.Frame(ab, 0, vg, g.inst[vg].cid, "cont"), ab, vg, 0, vg, {}, {}, pflags, None)
        self.assertEqual(pflags, {0: {"cf_stride": True}, 1: {}})
        u = next(x for x in g.p[0].hand if g.grade(x) == 0) if any(g.grade(x) == 0 for x in g.p[0].hand) else g.p[0].hand[0]
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, "stride")
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(g, "cont_player", return_value={"cf_stride": True}):
            self.assertEqual(ip.stride_grade(g, u, f), g.grade(u) + 3)
            ip.pay_entry(g, f, {"cost": (3 << 16) | 27}, [u])
            self.assertEqual(g.zone_of(u), "bind")                      # bound face up, not discarded
            self.assertFalse(g.inst[u].face_down)
        u2 = g.p[0].hand[0]
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "cont_player", return_value={}):
            self.assertEqual(ip.stride_grade(g, u2, f), g.grade(u2))

    @ti.covers(("action", 1952))
    def test_952_pichan(self):
        g = self._game()
        me = g.p[0].hand[0]
        g.move(me, "circle", "FL")
        opp_r, opp_l = g.p[1].hand[0], g.p[1].hand[1]
        g.move(opp_r, "circle", "FR")                                    # their right = your left
        g.move(opp_l, "circle", "FL")
        f = ip.Frame(None, 0, me, g.inst[me].cid, "act")
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.resist_lost(g, opp_r))
            ip.effect(g, f, {"action": 1952})
            self.assertTrue(ip.resist_lost(g, opp_r))
            self.assertFalse(ip.resist_lost(g, opp_l))
            with mock.patch.object(g, "cont_flags", return_value={"unchoosable"}),                     mock.patch.object(ip, "zone_cards", return_value=[opp_r, opp_l]):
                cands = ip.select_cands(g, f, {"zone": 0x30002})          # both have Resist (status 8)
                self.assertIn(opp_r, cands)
                self.assertNotIn(opp_l, cands)
            g.turn += 1
            self.assertFalse(ip.resist_lost(g, opp_r))                   # until end of turn
        with mock.patch.object(ip, "g_test", return_value=False):
            g.turn -= 1
            self.assertFalse(ip.resist_lost(g, opp_r))

    @ti.covers(("action", 1953))
    def test_953_hyakko(self):
        g = self._game()
        vg = g.vg(0)
        big = SimpleNamespace(index=1, st=[{"conditions": [], "costs": [{"cost": (4 << 16) | 1}, {"cost": (6 << 16) | 2}],
                                            "selects": [], "effects": []}])
        small = SimpleNamespace(index=2, st=[{"conditions": [], "costs": [{"cost": (4 << 16) | 1}, {"cost": (5 << 16) | 2}],
                                              "selects": [], "effects": []}])
        f = ip.Frame(big, 0, vg, g.inst[vg].cid, "act")
        rg = g.p[0].hand[0]
        g.move(rg, "circle", "FL")
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.hyakko_free(g, f))
            ip.effect(g, ip.Frame(None, 0, rg, g.inst[rg].cid, "act"), {"action": 1953})
            self.assertTrue(ip.hyakko_free(g, f))
            self.assertTrue(g._playable(big, 0, vg))                     # payable with an empty damage zone
            self.assertFalse(ip.hyakko_free(g, ip.Frame(small, 0, vg, g.inst[vg].cid, "act")))
            self.assertFalse(ip.hyakko_free(g, ip.Frame(big, 0, rg, g.inst[rg].cid, "act")))   # not the vanguard
            self.assertFalse(ip.hyakko_free(g, ip.Frame(big, 1, g.vg(1), g.inst[g.vg(1)].cid, "act")))
            g.turn += 1
            self.assertFalse(ip.hyakko_free(g, f))                       # until end of turn


if __name__ == "__main__":
    unittest.main()
