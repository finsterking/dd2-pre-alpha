"""G-EB01 Cosmic Roar checks on hand-built boards (2026-11-13; the forced audit's board has no battle for GC abilities).
Needs vintage_g_eb01 in the cache (VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01,vintage_g_eb01, VGSIM_G_TEST=1).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_eb01
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_g_sentinels import guard

GRANDGUARD, HAMMERHEL, OMEGA = 31247, 31267, 31244
GREAT_DAIEARTH, GRANDGALLOP, GRANDBEAT, NEW_ERA_ZEAL, BARRENGRADER = 31241, 31243, 31248, 31250, 31251
DAIJET, GRASSCUTTER, MAGMAFORK, DAVAIN = 31253, 31256, 31261, 31266
GALACTIC_ZEAL, DAIYUSHA = 16401, None          # BT08/002 (retail); DAIYUSHA: a grade 3 "Dimensional Robo" (found in setUpModule)


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in ti.DB["cards"] for c in (GRANDGUARD, HAMMERHEL, OMEGA)):
        raise unittest.SkipTest("vintage_g_eb01 not in the card cache")
    global DAIYUSHA
    DAIYUSHA = next(c.id for c in ti.DB["cards"].values() if c.code == "BT03/020")   # Super Dimensional Robo, Daiyusha


class GEB01(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 158, True   # + the DD2_G_TEST pieces (ip.g_test)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def test_grandsub_power_increased_by_your_effect(self):
        """012 #0 (RC GB1 1/turn): event 912 (gpower.c test build) = this unit's power is increased by an effect of YOUR card;
        13000+ after it -> your vanguard +4000. An opponent's effect does not trigger it."""
        for mine, fires in ((True, True), (False, False)):
            with self.subTest(mine=mine):
                g = ti.game(ti.V)
                ti.main_of(g, 0)
                gu = g._new(next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G), 0)   # face-up G unit: GB1
                g.p[0].gzone.append(gu)
                g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
                sub = ti.put(g, 0, 31252, "FL")               # Cosmic Hero, Grandsub (9000)
                side = 0 if mine else 1
                src = g.vg(side)                               # the effect's source: your / the opponent's vanguard
                f = ip.Frame(g.card(src).abilities[0], side, src, g.inst[src].cid, "auto")
                vg_before = g.power(g.vg(0))
                g._res_frame = f
                g.add_mod(sub, "power", 5000, g.turn)          # 9000 -> 14000
                g._res_frame = None
                ti.settle(g)
                self.assertEqual(g.power(g.vg(0)) - vg_before, 4000 if fires else 0)

    def test_grandguard_sentinel(self):
        """007 #1: [discard] placed on GC from hand: the attacked vanguard cannot be hit; a Grandguard in the drop -> CC1"""
        g, before = guard(GRANDGUARD, True)
        self.assertTrue(any("cannot be hit" in x for x in g.log_lines))
        self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), before - 1)
        g, before = guard(GRANDGUARD, False)
        self.assertTrue(any("cannot be hit" in x for x in g.log_lines))
        self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), before)

    def test_hammerhel_shield_per_vc_card(self):
        """027 #0: placed on GC [CB1 & SB1]: shield +5000 per card on your VC (one vanguard: +5000)"""
        orig = ti.main_of

        def with_soul(g, i):                       # SB1 needs a soul card, CB1 a face-up damage card
            orig(g, i)
            u = g.p[0].deck[-1]
            g.move(u, "soul")
            u = g.p[0].deck[-1]
            g.move(u, "damage")
            g.inst[u].face_down = False
        ti.main_of = with_soul
        try:
            g, _ = guard(HAMMERHEL, False)
        finally:
            ti.main_of = orig
        self.assertTrue(any("shield +5000 -> Metalborg, Hammerhel" in x for x in g.log_lines), g.log_lines[-12:])
        self.assertFalse(any("shield +5000" in x for x in g.log_lines if "Hammerhel" not in x))

    def _board(self, vg, rcs=(), cb=2, soul=2):
        """player 0's main phase: vanguard `vg`, rear-guards {pos: cid}, `cb` face-up damage, `soul` soul cards, one
        face-up G card (GB1)"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ti.set_vg(g, 0, vg)
        out = {p: ti.put(g, 0, c, p) for p, c in rcs.items()} if rcs else {}
        for _ in range(cb):
            u = g.p[0].deck[-1]
            g.move(u, "damage")
            g.inst[u].face_down = False
        for _ in range(soul):
            g.move(g.p[0].deck[-1], "soul")
        gu = g._new(GREAT_DAIEARTH, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
        return g, out

    def _run(self, g, holder, index, kind="act"):
        ab = g.card(holder).abilities[index]
        g.frames.append(ip.Frame(ab, 0, holder, g.inst[holder].cid, kind))
        g._run()
        ti.settle(g)

    def test_grandbeat_needs_a_gallop_vanguard(self):
        """008 #0 (scan text): your vanguard attacks [this into soul], a grade 3+ Gallop vanguard: draw, a vanguard +5000"""
        for vg, fires in ((GRANDGALLOP, True), (GALACTIC_ZEAL, False)):
            with self.subTest(vg=vg):
                g, rc = self._board(vg, {"FL": GRANDBEAT})
                hand, power = len(g.p[0].hand), g.power(g.vg(0))
                self._run(g, rc["FL"], 0, "auto")
                self.assertEqual(len(g.p[0].hand) == hand + 1, fires)
                self.assertEqual(g.power(g.vg(0)) - power, 5000 if fires else 0)

    def test_grasscutter_one_grade3_one_grade2_metalborg(self):
        """016 #0: [this into soul] your other grade 3 and grade 2 Metalborg units +3000 (not the grade 1)"""
        g, rc = self._board(GALACTIC_ZEAL, {"FL": GRASSCUTTER, "FR": BARRENGRADER, "BL": MAGMAFORK, "BR": HAMMERHEL})
        before = {p: g.power(u) for p, u in rc.items()}
        self._run(g, rc["FL"], 0)
        self.assertEqual(g.power(rc["FR"]) - before["FR"], 3000)
        self.assertEqual(g.power(rc["BL"]) - before["BL"], 3000)
        self.assertEqual(g.power(rc["BR"]) - before["BR"], 0)

    def test_davain_rides_a_zeal_of_the_vanguards_grade(self):
        """026 #0: [another RG into soul] placed on RC: a Zeal of the vanguard's grade from the deck, ride as STAND; then a
        card of that grade from the soul to RC, the opponent's vanguard -3000"""
        g, rc = self._board(GALACTIC_ZEAL, {"FR": MAGMAFORK})
        zeal = ti.to(g, 0, NEW_ERA_ZEAL, "deck")
        dav = ti.put(g, 0, DAVAIN, "FL")
        opp = g.power(g.vg(1))
        self._run(g, dav, 0, "auto")
        self.assertEqual(g.vg(0), zeal)
        self.assertEqual(g.power(g.vg(1)), opp - 3000)

    def test_daijet_drop_grade3_robo_to_deck(self):
        """013 #0: GB1 [a grade 3 Dimensional Robo from the drop to the deck top] shuffle, a vanguard +4000 + a draw-on-hit row"""
        g, rc = self._board(GALACTIC_ZEAL, {"FL": DAIJET})
        robo = ti.to(g, 0, DAIYUSHA, "drop")
        power = g.power(g.vg(0))
        self._run(g, rc["FL"], 0)
        self.assertEqual(g.inst[robo].zone, "deck")
        self.assertEqual(g.power(g.vg(0)) - power, 4000)

    def _strided_daiearth(self, heart_cid):
        g, _ = self._board(heart_cid)
        gu = g._new(GREAT_DAIEARTH, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", True
        g.p[0].strode_turn = -1
        g._do_stride(0, ("stride", gu), None)
        g._run()
        ti.settle(g)
        cost = g._new(GREAT_DAIEARTH, 0)
        g.p[0].gzone.append(cost)
        g.inst[cost].zone, g.inst[cost].face_down = "gzone", True
        return g, gu

    def test_great_daiearth_calls_a_grade3_and_a_grade2_robo(self):
        """001 #1: [CB2 + a face-down Great Daiearth face up] with a "Dimensional Robo" HEART: one grade 3 AND one grade 2
        Dimensional Robo to separate RCs; another heart: nothing (zone 0x360006 = the heart, not this G unit's own name)"""
        for heart, fires in ((DAIYUSHA, True), (GALACTIC_ZEAL, False)):
            with self.subTest(heart=heart):
                g, v = self._strided_daiearth(heart)
                self.assertEqual(g.vg(0), v)
                g3, g2 = ti.to(g, 0, DAIYUSHA, "deck"), ti.to(g, 0, DAIJET, "deck")
                self._run(g, v, 1)
                called = (g.inst[g3].zone, g.inst[g2].zone) == ("circle", "circle")
                self.assertEqual(called, fires)
                if fires:
                    self.assertNotEqual(g.pos_of(g3), g.pos_of(g2))

    def test_omega_hits_the_opponents_front_row(self):
        """004 #1 (target 0xC000F + action 913): the OPPONENT's front row, minus the soul'd card's original power"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        mine = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT and g.card(x).power > 0)
        opp = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.move(mine, "circle", "FL")
        g.move(opp, "circle", "FL")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [mine]
        mine_before, opp_before = g.power(mine), g.power(opp)
        ip.effect(g, f, {"action": 913, "target": 0xC000F, "duration": 1})
        self.assertEqual(g.power(opp), opp_before - g.card(mine).power)
        self.assertEqual(g.power(mine), mine_before)


if __name__ == "__main__":
    unittest.main()
