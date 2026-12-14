"""User bugs 2026-12-04 (card-fixer, 2026-12-05). Run like test_user_bugs_20261201 (the cards as installed on I:):

    $env:VGSIM_POOL="author"; $env:VGSIM_G_TEST="1"; python -E -X utf8 -W ignore -m unittest vgsim.tests.test_user_bugs_20261205

With the I: DLL (vt107) it is RED (the game did nothing); with
$env:VGSIM_ENGINE_DLL="..\\output\\engines\\card_fixer_20261205\\dinput8.dll" (gc1.c action 918 player / context fix) it is GREEN.
- G-LD03/003 Great Flash, Iseult #1 (user screenshot 2026-12-04: CB1 paid with Blaster Blade Exceed on VC, no shield): action 918
  read the player from the effect executor (I: log "action 918: nothing (player 32758, stat 2, ... zone 0x30001").
Chronojet Dragon Z's Stride cost (same day) = test_user_bugs_20261201 test_bug02 (P2 on the Heartblaze layout)."""
import unittest

from vgsim.tests import test_user_bugs_20261201 as ub
from vgsim.tests.test_rules import take

ISEULT, BB_EXCEED = 24523, 24524


def setUpModule():
    ub.setUpModule()


class UserBugs1204(unittest.TestCase):
    def test_iseult_shield_per_rear_guard_with_a_blaster_vanguard(self):
        """[CB1] placed on GC, a vanguard with "Blaster" in its name: SHIELD +5000 per rear-guard you have until end of that
        battle. Three rear-guards -> +15000."""
        g = ub.fresh(tp=1)
        ub.set_vg(g, 0, BB_EXCEED)
        ub.set_vg(g, 1, ub.KOUEN)
        gz = ub.gzone(g, 0, ISEULT)
        g.move(take(g, 0, ub.heal_cid()), "hand")
        ub.damage(g, 0, 3)
        for pos in ("FL", "BL", "BR"):
            g.move(take(g, 0, ub.a_card(lambda c: c.grade == 1 and c.is_unit and c.type == 1)), "circle", pos)
        ub.attack(g, 1)
        best = []                                        # its shield on GC after each stat change (back to the G zone at
        add = g.add_mod                                  # the battle end with no decision in between)

        def spy(u, stat, amount, until, src=None):
            r = add(u, stat, amount, until, src)
            if u == gz:
                best.append(g.shield(gz))
            return r
        g.add_mod = spy
        ub.drive(g, ub.yes_to(ISEULT), stop=lambda g_: g_.battle is None)
        best.append(g.shield(gz) if g.zone_of(gz) == "gc" else 0)
        self.assertFalse(g.inst[gz].face_down, "Iseult was not called\n" + ub.log(g))
        self.assertEqual(max(best), ub.DB["cards"][ISEULT].shield + 15000, "no +5000 per rear-guard\n" + ub.log(g))


if __name__ == "__main__":
    unittest.main()
