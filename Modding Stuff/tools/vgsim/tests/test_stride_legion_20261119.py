"""2026-11-19 user bug report: Stride onto a vanguard in Legion (CR 1.48.1 10.27.4 / 10.27.5.1; engine 10.6.200 gunits.c).

Leader AND mate become hearts; the G unit takes the name and power of the chosen heart (by rule: the higher original power, a
tie = the leader); while they are hearts nothing is "in Legion" and the mate is no vanguard; at end of turn the leader is the
vanguard again with its mate = in Legion, and no "performed Legion" event (483 / 908) fires.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_stride_legion_20261119
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class StrideOntoLegion(unittest.TestCase):
    def setUp(self):                                     # engine 10.6.200 / the G test engine (gated in vgsim)
        self._gt = mock.patch.object(ip, "g_test", return_value=True)
        self._gt.start()

    def tearDown(self):
        self._gt.stop()

    @staticmethod
    def _board(self=None, mate_power=None):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        leader = g.vg(0)
        mate = next(u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT and g.inst[u].cid != g.inst[leader].cid)
        g.legion(0, mate)
        if mate_power is not None:
            g.card(mate).__dict__["power"] = mate_power   # this instance's card only (the db card is shared: restored)
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        return g, leader, mate, gunit

    def test_hearts_and_return(self):
        g, leader, mate, gunit = self._board()
        old = g.card(mate).power
        try:
            g.card(mate).__dict__["power"] = g.card(leader).power - 1000
            self.assertEqual(g.legion_of(0), mate)
            g.stride(0, gunit)
            self.assertEqual(g.vg(0), gunit)
            self.assertEqual(g.zone_of(mate), "heart")
            self.assertEqual(g.zone_of(leader), "heart")
            self.assertIsNone(g.legion_of(0))                             # nothing is in Legion while they are hearts
            self.assertFalse(ip.condition(g, None, {"kind": 1093}, owner=0, holder=None))
            self.assertEqual(g.heart_of(gunit), leader)                   # the stronger leader
            self.assertIn(g.card(leader).name, g.names(gunit))
            self.assertNotIn(g.card(mate).name, g.names(gunit) - {g.card(leader).name})
            fired = []
            real = g.fire
            g.fire = lambda ev, *a, **k: (fired.append(ev), real(ev, *a, **k))[1]
            try:
                g._stride_end(0)
            finally:
                g.fire = real
            self.assertEqual(g.vg(0), leader)
            self.assertEqual(g.legion_of(0), mate)                        # in Legion again
            self.assertEqual(g.zone_of(mate), "legion")
            self.assertIn(gunit, g.p[0].gzone)
            self.assertNotIn(mate, g.p[0].gzone)
            self.assertNotIn(483, fired)
            self.assertNotIn(908, fired)
        finally:
            g.card(mate).__dict__["power"] = old

    def test_stronger_mate_is_the_heart(self):
        g, leader, mate, gunit = self._board()
        old = g.card(mate).power
        try:
            g.card(mate).__dict__["power"] = g.card(leader).power + 2000
            g.stride(0, gunit)
            self.assertEqual(g.heart_of(gunit), mate)
            self.assertIn(g.card(mate).name, g.names(gunit))
            printed = g.card(gunit).power                                  # G power -N-1 = heart + N
            self.assertEqual(g.power(gunit, battle_bonus=False) - g._mods(gunit, "power") - g.cont(gunit).get("power", 0),
                             g.power(mate, battle_bonus=False) + (-printed - 1))
        finally:
            g.card(mate).__dict__["power"] = old


ROW_COND = {"kind": 7, "zone": 0x360000, "filters": 1, "filter": 19, "filter_value": 3, "count": 2, "count_compare": 1}
ROW_SEL = {"zone": 0x360000, "filters": 1, "filter": 19, "filter_value": 3, "number": 0x10001}   # (g_grants: filter 19 <= 3)


class HeartPick948(unittest.TestCase):
    """action 1948 + the hidden row g_grants.legion_heart_row adds to Legion leaders (user 2026-11-19: "You pick it")."""

    def _strode(self, cpu=False):
        g, leader, mate, gunit = StrideOntoLegion._board(None)
        if cpu:
            g.cpu_players = {0}
        g.stride(0, gunit)
        return g, leader, mate, gunit

    def _pick(self, g, leader, mate, gunit, choice):
        f = ip.Frame(None, 0, leader, g.inst[leader].cid, "auto")
        self.assertTrue(ip.condition(g, f, ROW_COND))                   # leader + mate (the G unit is grade 4)
        self.assertEqual(set(ip.select_cands(g, f, ROW_SEL)), {leader, mate})
        f.sel[0] = [choice]
        ip.effect(g, f, {"action": 1948, "target": 0x1b0000})
        return g.heart_of(gunit)

    @ti.covers(("action", 1948))
    def test_human_picks_the_mate(self):
        with mock.patch.object(ip, "g_test", return_value=True):
            g, leader, mate, gunit = self._strode()
            self.assertEqual(self._pick(g, leader, mate, gunit, mate), mate)
            self.assertIn(g.card(mate).name, g.names(gunit))
            g._stride_end(0)
            self.assertEqual((g.vg(0), g.legion_of(0)), (leader, mate))   # Legion again at end of turn

    def test_cpu_keeps_the_rule_pick(self):
        with mock.patch.object(ip, "g_test", return_value=True):
            g, leader, mate, gunit = self._strode(cpu=True)
            rule = g.heart_of(gunit)
            self.assertEqual(self._pick(g, leader, mate, gunit, mate if rule == leader else leader), rule)

    def test_replay_gives_the_same_heart(self):
        """online / replay: the pick travels as the select's answer, so the same answers rebuild the same state"""
        with mock.patch.object(ip, "g_test", return_value=True):
            out = []
            for _ in range(2):
                g, leader, mate, gunit = self._strode()
                out.append((g.inst[self._pick(g, leader, mate, gunit, mate)].cid, g.power(gunit, battle_bonus=False)))
            self.assertEqual(out[0], out[1])

    def test_installed_engine_keeps_the_old_shape(self):
        """before 10.6.200 (not installed): the mate stays in Legion under the G unit, no heart pick"""
        with mock.patch.object(ip, "g_test", return_value=False), mock.patch.object(ip, "engine_at_least", return_value=False):
            g, leader, mate, gunit = StrideOntoLegion._board(None)
            g.stride(0, gunit)
            self.assertEqual(g.zone_of(mate), "legion")

    def test_plain_stride_has_no_choice(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        g.stride(0, gunit)
        f = ip.Frame(None, 0, g.heart_of(gunit), g.inst[g.heart_of(gunit)].cid, "auto")
        self.assertFalse(ip.condition(g, f, ROW_COND))


if __name__ == "__main__":
    unittest.main()
