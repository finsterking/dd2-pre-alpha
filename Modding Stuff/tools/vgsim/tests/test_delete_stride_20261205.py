"""Striding over your own DELETED vanguard (Super mod fix list 2026-12-05, card-fixer triage). Run like test_user_bugs_20261201:

    $env:VGSIM_POOL="author"; $env:VGSIM_G_TEST="1"; python -E -X utf8 -W ignore -m unittest vgsim.tests.test_delete_stride_20261205

A BT16 delete (Daunting Deletor, Oksizz BT16/009 #0) gives the opponent's vanguard the game's statuses 103 ChangeBasePower 0,
LostContAbility, LostAutoAbility until the end of its owner's next turn, + delete.c's note (face down). The owner strides over it
in that turn: the exe's G unit power (card_original_power 0x1401163a0) = its printed 15000 + card_original_power(heart), and the
heart still carries status 0x67 = 0 -> a flat 15000. CR 6.5.2.2.2: a heart is no unit, so the delete (a state of a unit) ends:
the G unit gets 15000 + the heart's printed power."""
import unittest

from vgsim import interp as ip
from vgsim.tests import test_user_bugs_20261201 as ub



def setUpModule():
    ub.setUpModule()


def delete_vg(g, deleter_owner):
    """the four effects of Oksizz #0 step 0 + step 1's 905, on the opponent's vanguards (0x2000e), duration 4"""
    src = g.vg(deleter_owner)
    f = ip.Frame(None, deleter_owner, src, g.inst[src].cid, "act")
    for a in (203, 197, 300):
        ip.effect(g, f, {"action": a, "target": 0x2000e, "amount": 0, "duration": 4})
    ip.effect(g, f, {"action": 905, "target": 0x2000e})


class DeleteStride(unittest.TestCase):
    def test_stride_over_a_deleted_vanguard_gets_the_hearts_printed_power(self):
        g = ub.fresh(tp=1, turn=6)
        v = ub.set_vg(g, 0, ub.KOUEN)
        ub.set_vg(g, 1, ub.KOUEN)
        delete_vg(g, 1)
        self.assertEqual(g.power(v), 0, "setup: the deleted vanguard's power is 0\n" + ub.log(g))
        g.turn, g.tp = 7, 0                               # its owner's turn: still deleted
        gu = ub.gzone(g, 0, ub.GEARNEXT)
        g.stride(0, gu)
        g.standby.clear()
        want = (-ub.DB["cards"][ub.GEARNEXT].power - 1) + ub.DB["cards"][ub.KOUEN].power
        self.assertEqual(g.power(gu), want, "the G unit kept the delete's power 0 of its heart\n" + ub.log(g))
        self.assertFalse(g.has_status(v, "lost_auto") or g.has_status(v, "lost_cont"), "the heart kept the delete's statuses")


if __name__ == "__main__":
    unittest.main()
