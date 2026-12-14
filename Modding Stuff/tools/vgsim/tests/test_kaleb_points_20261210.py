"""2026-12-10 Kaleb's Customs step 3: Point Counters (engine kaleb_points.c, test engine only). Your point keeper = a
GS-TD02/004 in your order zone (its own AUTO puts it there when rode upon by a grade 1). The engine keeps your count 0-5:
+1 when your unit's attack hits (event 24), all removed at the end of your turn (event 70); condition 2790, actions
2790 (put one) / 2791 (remove one), numbers 2795-2797 (1000 / 2000 / 3000 x your Point Counters).
vgsim: engine.py kaleb_* (KALEB_POINTS_MARK), interp condition / action / number 279x.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_points_20261210
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "kaleb_gstd01,kaleb_gstd02"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})
    if "GS-TD02/004" not in BY:
        raise unittest.SkipTest("output/test_mods/kaleb_gstd02 not in the card cache")


def _game(keeper=True):
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    if keeper:
        ti.to(g, 0, BY["GS-TD02/004"].id, "order_zone")
    return g


def _resolve(g, uid, index):
    cid = g.inst[uid].cid
    g.standby.append({"player": 0, "holder": uid, "ab": g.db[cid].abilities[index], "cid": cid, "ctx": {}})
    ti.settle(g)


class Points(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def test_004_goes_to_the_order_zone_when_rode_upon_by_a_grade_1(self):
        g = _game(keeper=False)
        tap = ti.set_vg(g, 0, BY["GS-TD02/004"].id)
        g.ride_effect(take(g, 0, BY["GS-TD02/011"].id), 0)          # Lightness Cool, grade 1
        ti.settle(g)
        self.assertEqual(g.zone_of(tap), "order_zone")
        self.assertTrue(g.kaleb_keeper(0))

    def test_hits_add_up_to_five_and_your_turn_end_clears(self):
        g = _game()
        unit = ti.put(g, 0, BY["GS-TD02/011"].id, "FL")
        for _ in range(7):
            g.fire(24, unit)
        self.assertEqual(g.kaleb_points(0), 5, "max 5")
        g.fire(70, None, player=1)
        self.assertEqual(g.kaleb_points(0), 5, "the opponent's end of turn keeps them")
        g.fire(70, None, player=0)
        self.assertEqual(g.kaleb_points(0), 0, "the end of your turn removes all")

    def test_no_keeper_no_points_and_opponents_hits_do_not_count(self):
        g = _game(keeper=False)
        g.fire(24, ti.put(g, 0, BY["GS-TD02/011"].id, "FL"))
        self.assertEqual(g.kaleb_points(0), 0, "no keeper")
        g = _game()
        g.fire(24, ti.put(g, 1, BY["GS-TD02/011"].id, "FL"))
        self.assertEqual(g.kaleb_points(0), 0, "the opponent's unit hit")

    def test_011_puts_a_point_then_draws(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/005"].id)                     # grade 3 vanguard
        cool = ti.put(g, 0, BY["GS-TD02/011"].id, "BL")
        while len(g.p[0].hand) > 4:
            g.move(g.p[0].hand[0], "drop")
        hand = len(g.p[0].hand)
        _resolve(g, cool, 0)
        self.assertEqual(g.kaleb_points(0), 1)
        self.assertEqual(g.zone_of(cool), "soul", "cost: into your soul")
        self.assertEqual(len(g.p[0].hand), hand + 1, "drew")

    def test_002_stands_only_with_a_point(self):
        for pts, stood in ((0, False), (1, True)):
            g = _game()
            gaiss = ti.put(g, 0, BY["GS-TD02/002"].id, "FL")
            g.inst[gaiss].rested = True
            g.kaleb_add_points(0, pts)
            ti.damage(g, 0, 2)
            _resolve(g, gaiss, 1)
            self.assertEqual(not g.inst[gaiss].rested, stood, f"{pts} point(s)")

    def test_001_puts_a_point_then_3000_each(self):
        g = _game()
        vg = ti.set_vg(g, 0, BY["GS-TD02/001"].id)
        g.kaleb_add_points(0, 2)
        ti.damage(g, 0, 2)
        g._cc = None
        before = g.power(vg)
        _resolve(g, vg, 1)
        self.assertEqual(g.kaleb_points(0), 3)
        self.assertEqual(g.power(vg) - before, 9000)

    def test_004_stays_in_the_soul_when_a_grade_2_rides(self):
        g = _game(keeper=False)
        tap = ti.set_vg(g, 0, BY["GS-TD02/004"].id)
        g.ride_effect(take(g, 0, BY["GS-TD02/007"].id), 0)          # Brute the Beast, grade 2
        ti.settle(g)
        self.assertEqual(g.zone_of(tap), "soul")
        self.assertFalse(g.kaleb_keeper(0))

    def test_002_fires_on_your_vanguards_attack_only_with_gb1(self):
        for gb in (False, True):
            g = _game()
            ti.set_vg(g, 0, BY["GS-TD02/006"].id)                   # grade 3, no AUTO of its own
            gaiss = ti.put(g, 0, BY["GS-TD02/002"].id, "FL")
            g.inst[gaiss].rested = True
            g.kaleb_add_points(0, 1)
            ti.damage(g, 0, 2)
            if gb:
                gu = g._new(BY["GS-TD02/019"].id, 0)
                g.p[0].gzone.append(gu)
                g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
            ti.to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g)
            self.assertEqual(not g.inst[gaiss].rested, gb, f"GB1 {gb}")

    def test_011_real_boosted_battle(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/006"].id)
        ti.put(g, 0, BY["GS-TD02/007"].id, "FL")
        cool = ti.put(g, 0, BY["GS-TD02/011"].id, "BL")
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", True))
        ti.settle(g)
        ti.finish_battle(g)
        ti.settle(g)
        self.assertEqual(g.zone_of(cool), "soul", "end of the battle it boosted: paid into the soul")
        self.assertGreaterEqual(g.kaleb_points(0), 1)

    def test_001_real_vc_attack_pays_cb_and_discard(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/001"].id)
        ti.damage(g, 0, 2)
        hand = len(g.p[0].hand)
        ti.to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        self.assertEqual(g.kaleb_points(0), 1)
        self.assertEqual(sum(1 for d in g.p[0].damage if g.inst[d].face_down), 1, "CB1")
        self.assertEqual(len(g.p[0].hand), hand - 1, "discarded 1")

    def _gzone_face_up(self, g, n):
        for _ in range(n):
            gu = g._new(BY["GS-TD02/019"].id, 0)
            g.p[0].gzone.append(gu)
            g.inst[gu].zone, g.inst[gu].face_down = "gzone", False

    def test_001_cont_2000_per_point_at_gb2_in_your_turn(self):
        for gb, turn, want in ((2, 0, 4000), (1, 0, 0), (2, 1, 0)):
            g = _game()
            ti.main_of(g, turn)
            ti.set_vg(g, 0, BY["GS-TD02/001"].id)
            fl = ti.put(g, 0, BY["GS-TD02/011"].id, "FL")
            self._gzone_face_up(g, gb)
            g._cc = None
            base = g.power(fl)
            g.kaleb_add_points(0, 2)                                  # clears the CONT cache
            self.assertEqual(g.power(fl) - base, want, f"GB {gb}, turn of player {turn}")

    def test_002_ride_looks_at_seven_for_god_hand_then_discards(self):
        g = _game(keeper=False)
        for end in (0, len(g.p[0].deck)):
            u = g._new(BY["GS-TD02/001"].id, 0)                       # God Hand Dragon, grade 3
            g.p[0].deck.insert(end, u)
            g.inst[u].zone = "deck"
        hand = len(g.p[0].hand)
        g.ride_effect(take(g, 0, BY["GS-TD02/002"].id), 0)
        ti.settle(g)
        self.assertEqual(sum(1 for u in g.p[0].hand if g.inst[u].cid == BY["GS-TD02/001"].id), 1)
        self.assertEqual(len(g.p[0].hand), hand, "+1 God Hand, -1 discarded")

    def test_006_point_then_stand_with_death_army_in_column(self):
        for partner, stood in (("GS-TD02/008", True), ("GS-TD02/011", False)):
            g = _game()
            cap = ti.put(g, 0, BY["GS-TD02/006"].id, "FL")
            ti.put(g, 0, BY[partner].id, "BL")
            hand = len(g.p[0].hand)
            _resolve(g, cap, 0)
            self.assertEqual(g.kaleb_points(0), 1)
            self.assertEqual(not g.inst[cap].rested, stood, partner)
            self.assertEqual(len(g.p[0].hand), hand, "on RC: no draw")

    def test_008_real_call_of_a_death_army_into_its_column(self):
        for called, want in (("GS-TD02/010", True), ("GS-TD02/011", False)):
            g = _game()
            lady = ti.put(g, 0, BY["GS-TD02/008"].id, "FL")
            g.standby.clear()
            g.call(take(g, 0, BY[called].id), "BL")
            self.assertEqual(bool([s for s in ti.fired(g, "GS-TD02/008") if s["ab"].index == 0]), want, called)
            if want:
                g.inst[lady].rested = True
                g.kaleb_add_points(0, 2)
                ti.damage(g, 0, 2)
                g._cc = None
                before = g.power(lady)
                ti.settle(g)
                self.assertFalse(g.inst[lady].rested)
                self.assertEqual(g.power(lady) - before, 2000)

    def test_009_point_and_no_restraint(self):
        g = _game()
        fort = ti.put(g, 0, BY["GS-TD02/009"].id, "FL")
        ti.put(g, 0, BY["GS-TD02/011"].id, "FR")
        _resolve(g, fort, 1)
        self.assertEqual(g.kaleb_points(0), 1)

    def test_010_discarded_removes_a_point_and_calls_to_the_back_row(self):
        for pts, called in ((1, True), (0, False)):
            g = _game()
            g.kaleb_add_points(0, pts)
            guy = take(g, 0, BY["GS-TD02/010"].id)
            g.move(guy, "drop")
            self._gzone_face_up(g, 1)                                  # GB1
            _resolve(g, guy, 0)
            self.assertEqual(g.pos_of(guy) in ("BL", "BC", "BR"), called, f"{pts} point(s)")
            if called:
                self.assertEqual(g.kaleb_points(0), 0, "the point was removed")
                self.assertTrue(g.inst[guy].rested)

    def test_019_point_then_cb_draw_with_four_or_less(self):
        g = _game()
        stiff = take(g, 0, BY["GS-TD02/019"].id)
        g.move(stiff, "gc")
        while len(g.p[0].hand) > 4:
            g.move(g.p[0].hand[0], "drop")
        ti.damage(g, 0, 1)
        hand = len(g.p[0].hand)
        _resolve(g, stiff, 1)
        self.assertEqual(g.kaleb_points(0), 1)
        self.assertEqual(len(g.p[0].hand), hand + 1)

    def test_007_real_attack_that_misses_retires_draws_and_adds(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/006"].id)
        brute = ti.put(g, 0, BY["GS-TD02/007"].id, "FL")
        self._gzone_face_up(g, 1)                                     # GB1
        g.add_mod(g.vg(1), "power", 100000, "turn")                  # the attack cannot hit
        hand = len(g.p[0].hand)
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        ti.finish_battle(g)
        ti.settle(g)
        self.assertNotEqual(g.zone_of(brute), "circle", "cost: retire this unit")
        self.assertEqual(len(g.p[0].hand), hand + 1, "drew")
        self.assertEqual(g.kaleb_points(0), 1, "2 or fewer points: +1")

    def test_017_rear_guard_attacks_points_per_rested_front_rg_then_stand(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/017"].id)
        fl = ti.put(g, 0, BY["GS-TD02/007"].id, "FL")
        fr = ti.put(g, 0, BY["GS-TD02/008"].id, "FR")
        g.inst[fr].rested = True                                        # FL rests by attacking: two rested front RGs
        ti.damage(g, 0, 1)
        gd = g._new(BY["GS-TD02/019"].id, 0)                          # a face-down G zone card for the flip cost
        g.p[0].gzone.append(gd)
        g.inst[gd].zone, g.inst[gd].face_down = "gzone", True
        g._cc = None
        before = g.power(fl, battle_bonus=False)
        face_down = sum(1 for u in g.p[0].gzone if g.inst[u].face_down)   # the test deck's own G zone + gd
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))                       # event 176: your rear-guard attacks
        ti.settle(g)
        self.assertEqual(g.kaleb_points(0), 2, "counted before the stand: two rested")
        self.assertFalse(g.inst[fl].rested, "STAND the attacking unit (target 0x200000)")
        self.assertEqual(sum(1 for u in g.p[0].gzone if g.inst[u].face_down), face_down - 1, "one G zone card turned face up")
        self.assertEqual(g.power(fl, battle_bonus=False) - before, 6000, "3000 x 2 points")

    def test_019_fires_on_event_6_placed_on_gc(self):
        g = _game()
        stiff = take(g, 0, BY["GS-TD02/019"].id)
        g.move(stiff, "gc")
        g.fire(6, stiff)                                              # what action 299 (FightActCallGuardian) fires
        self.assertTrue([s for s in ti.fired(g, "GS-TD02/019") if s["ab"].index == 1])

    def test_005_rc_attack_point_two_or_more_guard_rule_1000_each(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/006"].id)                         # grade 3, no AUTO of its own
        fighter = ti.put(g, 0, BY["GS-TD02/005"].id, "FL")
        ti.damage(g, 0, 2)
        g._cc = None
        before = g.power(fighter, battle_bonus=False)
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        self.assertEqual(g.kaleb_points(0), 1)
        self.assertEqual(g.guard_min(1), 2, "action 46: your opponent calls two or more from hand at the same time")
        self.assertEqual(g.power(fighter, battle_bonus=False) - before, 1000, "on RC: 1000 per point")
        ti.finish_battle(g)
        self.assertEqual(g.guard_min(1), 0, "until end of that battle")

    def test_005_vc_attack_3000_each(self):
        g = _game()
        vg = ti.set_vg(g, 0, BY["GS-TD02/005"].id)
        g.kaleb_add_points(0, 1)
        ti.damage(g, 0, 2)
        g._cc = None
        before = g.power(vg, battle_bonus=False)
        ti.to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        self.assertEqual(g.kaleb_points(0), 2)
        self.assertEqual(g.power(vg, battle_bonus=False) - before, 6000, "on VC: 3000 per point instead")

    def test_006_on_vc_draws(self):
        g = _game()
        cap = ti.set_vg(g, 0, BY["GS-TD02/006"].id)
        hand = len(g.p[0].hand)
        _resolve(g, cap, 0)
        self.assertEqual(g.kaleb_points(0), 1)
        self.assertEqual(len(g.p[0].hand), hand + 1, "on VC: draw")

    def test_without_the_engine_piece_nothing_counts(self):
        self._t.stop()
        try:
            with mock.patch.object(ip, "g_test", return_value=False), \
                    mock.patch("vgsim.game_features.engine_piece", return_value=False):
                g = _game()
                g.fire(24, ti.put(g, 0, BY["GS-TD02/011"].id, "FL"))
                self.assertEqual(g.kaleb_points(0), 0)
        finally:
            self._t.start()


if __name__ == "__main__":
    unittest.main()
