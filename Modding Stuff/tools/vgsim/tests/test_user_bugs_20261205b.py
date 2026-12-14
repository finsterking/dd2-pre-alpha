"""User bugs 2026-12-05 (Great Nature: G-EB02 / G-TCB02 / G-CHB02, user screenshots), card-fixer. Run like test_user_bugs_20261201:

    $env:VGSIM_POOL="author"; $env:VGSIM_G_TEST="1"; python -E -X utf8 -W ignore -m unittest vgsim.tests.test_user_bugs_20261205b

- G-EB02/031 Sankalpa (G guardian, CB1): no rear-guard choice / +4000 per open circle / draw.
- G-EB02/003 Balaurl ACT: front row picked, no +4000 per face-up G card, no end-of-turn retire.
  Both ride on our action 918 ("+N for each X"), dead in the I: vt107 DLL (action 918 player fix = card_fixer_20261205 DLL).
- G-TCB02/039 Greybelly Success 20000, G-EB02/061 Stationery Hero "if you have a successful unit", G-CHB02/036 Kieltimka
  Success 25000 (a REAR-GUARD's power, not the vanguard's).
  Why vgsim missed Success: vgsim raises power at once (add_mod), the game's getter 0x1401173e0 right after append_exec_orig
  still shows the old power, so gc1_success_after never fired event 946 in game (0 "Success: rear-guard" lines in any log, while
  event 912 on the same hook logged Greybelly's raise). Engine fix: gc1.c gc1_success_raise (the act's own kind-1 records)."""
import unittest

from vgsim.tests import test_user_bugs_20261201 as ub
from vgsim.tests.test_rules import take

BALAURL, SANKALPA, STATIONERY, GREYBELLY, KIELTIMKA, BIGBELLY = 26003, 26031, 26061, 23339, 24286, 26007


def setUpModule():
    ub.setUpModule()


def g1():
    return ub.a_card(lambda c: c.grade == 1 and c.is_unit and c.type == 1)


def settle(g):
    if g.standby and g.pending and g.pending[1] == "main" and not g.frames:
        g.pending = None                                 # let the engine's loop resolve the standby AUTOs first
    ub.drive(g, stop=lambda g_: not g_.frames and not g_.standby)


def successful(g, u):
    return any(a.keyword == 203 for a, _giver in g.abilities_of(u))


def pump_to(g, u, n):
    g.add_mod(u, "power", n - g.power(u), g.turn)


class UserBugs1205(unittest.TestCase):
    def test_sankalpa_rear_guard_and_vanguard_plus_4000_per_open_circle(self):
        """[CB1] placed on GC: choose one of your rear-guards, it and your vanguard +4000 per open circle until end of that
        battle; 1 rear-guard -> 4 open RCs -> +16000 each, then the rear-guard is >= 20000 -> draw."""
        g = ub.fresh(tp=1)
        vg = ub.set_vg(g, 0, ub.KOUEN)
        ub.set_vg(g, 1, ub.KOUEN)
        gz = ub.gzone(g, 0, SANKALPA)
        g.move(take(g, 0, ub.heal_cid()), "hand")
        ub.damage(g, 0, 3)
        rg = take(g, 0, g1())
        g.move(rg, "circle", "FL")
        p_rg, p_vg = g.power(rg), g.power(vg)
        ub.attack(g, 1)
        got = {rg: 0, vg: 0}                             # power granted (g.power of the defending VG adds the GC shield)
        add = g.add_mod

        def spy(u, stat, amount, until, src=None):
            if u in got and stat == "power" and amount > 0:
                got[u] += amount
            return add(u, stat, amount, until, src)
        g.add_mod = spy
        drawn = ub.draws_by(g, SANKALPA)
        ub.drive(g, ub.yes_to(SANKALPA), stop=lambda g_: g_.battle is None)
        self.assertFalse(g.inst[gz].face_down, "Sankalpa was not called\n" + ub.log(g))
        self.assertEqual(got[rg], 16000, "rear-guard: no +4000 per open circle\n" + ub.log(g))
        self.assertEqual(got[vg], 16000, "vanguard: no +4000 per open circle\n" + ub.log(g))
        self.assertEqual(drawn[0], 1 if p_rg + 16000 >= 20000 else 0, "draw\n" + ub.log(g))

    def test_balaurl_front_row_plus_4000_per_face_up_g_and_retire(self):
        """ACT 1/Turn [SB1 & a face-down G card face up]: the front row gets +4000 per face-up G zone card; at the end of that
        turn the rear-guards among them retire. 2 face-up before + the cost card = 3 -> +12000."""
        g = ub.fresh()
        v = ub.stride_over(g, 0, ub.KOUEN, BALAURL)       # Balaurl itself = 1 face-up card (the G unit is not in the G zone)
        ub.gzone(g, 0, ub.VBUSTER)
        ub.gzone(g, 0, ub.TAITEN, face_down=False)
        ub.gzone(g, 0, ub.ASCEND, face_down=False)
        ub.soul(g, 0, 2)
        fl, fr = take(g, 0, g1()), take(g, 0, g1())
        g.move(fl, "circle", "FL")
        g.move(fr, "circle", "FR")
        p_fl = g.power(fl)
        g.pending = (0, "main", None)
        act = ("act", v, BALAURL, 1)
        self.assertIn(act, g.legal_moves(), "the ACT is not offered\n" + ub.log(g))
        g.apply(act)
        settle(g)
        faceup = sum(1 for u in g.p[0].gzone if not g.inst[u].face_down)
        self.assertEqual(faceup, 3, "the G zone cost was not paid\n" + ub.log(g))
        self.assertEqual(g.power(fl), p_fl + 4000 * faceup, "no +4000 per face-up G card\n" + ub.log(g))
        g.phase = "end"
        g._end_turn() if hasattr(g, "_end_turn") else ub.drive(g, stop=lambda g_: g_.tp != 0)
        settle(g) if g.tp == 0 else None
        self.assertEqual((g.zone_of(fl), g.zone_of(fr)), ("drop", "drop"), "not retired at the end of the turn\n" + ub.log(g))

    def _success_board(self, extra_cid, extra_pos="BL"):
        g = ub.fresh()
        ub.set_vg(g, 0, BIGBELLY)
        ub.gzone(g, 0, ub.VBUSTER, face_down=False)      # GB1
        ub.damage(g, 0, 3)
        ub.soul(g, 0, 3)
        gb = take(g, 0, GREYBELLY)
        g.move(gb, "circle", "BC")
        x = take(g, 0, g1())
        g.move(x, "circle", "FL")
        e = None
        if extra_cid:
            e = take(g, 0, extra_cid)
            g.move(e, "circle", extra_pos)
        g.pending = (0, "main", None)
        g.standby.clear()
        return g, gb, x, e

    def test_greybelly_success_20000(self):
        """a rear-guard's power becomes 20000 or more -> Greybelly (RC) becomes successful (keyword 203 marker)"""
        g, gb, x, _ = self._success_board(None)
        self.assertFalse(successful(g, gb))
        pump_to(g, x, 20000)
        settle(g)
        self.assertTrue(successful(g, gb), "Greybelly did not become successful\n" + ub.log(g))

    def test_stationery_hero_draws_with_a_successful_unit(self):
        """ACT (RC) GB1 [put this unit into your soul]: if you have a successful unit, draw a card"""
        g, gb, x, st = self._success_board(STATIONERY)
        pump_to(g, x, 20000)
        settle(g)
        self.assertTrue(successful(g, gb), "setup: Greybelly not successful\n" + ub.log(g))
        act = ("act", st, STATIONERY, 2)
        self.assertIn(act, g.legal_moves(), "the ACT is not offered\n" + ub.log(g))
        drawn = ub.draws_by(g, STATIONERY)
        g.apply(act)
        settle(g)
        self.assertEqual(g.zone_of(st), "soul", "cost not paid\n" + ub.log(g))
        self.assertEqual(drawn[0], 1, "no draw with a successful unit\n" + ub.log(g))

    def test_stationery_hero_retires_the_chosen_unit_at_end_of_turn(self):
        """#1 ACT [CB1 & rest]: choose a rear-guard with the success ability, +4000, at the end of that turn retire THAT unit.
        Installed (1.8.43-T): 65 + a delayed row on 0x86 = nobody retired in game (vgsim-lead, user game 111835). 2026-12-05
        g_grants.EOT_TARGETS: the row acts on 0x7b (the cards this card chose this turn), as retail Trudeliese DZ-BT02/038.
        NOTE: green only once vgsim stops skipping every retire in delayed rows (vgsim-lead's 4-of-4 inference)."""
        g, gb, x, st = self._success_board(STATIONERY, "BL")
        act = ("act", st, STATIONERY, 1)
        self.assertIn(act, g.legal_moves(), "the ACT is not offered\n" + ub.log(g))
        g.apply(act)
        settle(g)
        self.assertEqual(g.zone_of(gb), "circle", "setup: Greybelly is the chosen success unit\n" + ub.log(g))
        g.pending, g.phase = None, "end"
        ub.drive(g, stop=lambda g_: g_.tp != 0 or g_.over)
        self.assertEqual(g.zone_of(gb), "drop", "the chosen unit was not retired at the end of the turn\n" + ub.log(g))

    def test_greybelly_successful_attack_with_bigbelly_vanguard(self):
        """#1 AUTO (RC) 1/Turn GB1 SB1: successful + attacks a vanguard + a "Bigbelly" vanguard -> pay -> up to two other
        rear-guards +4000"""
        g, gb, x, _ = self._success_board(None)
        pump_to(g, x, 20000)
        settle(g)
        self.assertTrue(successful(g, gb), "setup: Greybelly not successful\n" + ub.log(g))
        g.move(gb, "circle", "FR")                       # a front row attacker
        ub.set_vg(g, 1, ub.KOUEN)
        p_x = g.power(x)
        ub.attack(g, 0, "FR", "VC")
        ub.drive(g, ub.yes_to(GREYBELLY), stop=lambda g_: g_.battle is None or g_.battle.get("step") == "guard"
                 if isinstance(g_.battle, dict) else g_.battle is None)
        self.assertGreaterEqual(g.power(x), p_x + 4000, "Greybelly's AUTO did not fire\n" + ub.log(g))

    def test_kieltimka_success_25000_from_a_rear_guard(self):
        """Kieltimka (VC) Success 25000: a REAR-GUARD reaching 25000 makes it successful (event 947 AUTO); the vanguard's own
        power never counts"""
        g = ub.fresh()
        v = ub.stride_over(g, 0, ub.KOUEN, KIELTIMKA)
        x = take(g, 0, g1())
        g.move(x, "circle", "FL")
        g.pending = (0, "main", None)
        pump_to(g, v, 26000)
        settle(g)
        self.assertFalse(successful(g, v), "the vanguard's own power made it successful\n" + ub.log(g))
        pump_to(g, x, 25000)
        settle(g)
        self.assertTrue(successful(g, v), "a 25000 rear-guard did not make Kieltimka successful\n" + ub.log(g))


if __name__ == "__main__":
    unittest.main()
