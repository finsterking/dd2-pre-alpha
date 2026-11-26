"""The author's DZ-BT12.2.1 rule fixes (engine v10.6.153-173, adopted 2026-11-21), as vgsim models them.

- standtrig.c (v10.6.157): a stand trigger when every rear-guard circle holds only locked cards (or nothing) no longer
  hangs: a locked card is not a unit, so "stand one of your rear-guards" chooses nothing and only the power is given.
- rowlimit.c (v10.6.168): a card's ability rows 0..11 become abilities (the game made rows 0..8 only). vgsim never had
  that cap; BT13/019, BT15/005, BT15/008 (+ SPs) have a row 9 that now runs in the game too.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_dzbt12_2_1
"""
import unittest

from vgsim import carddb as cdb
from vgsim import engine as eng
from vgsim.tests import test_dzbt12_author as ta
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, main_of


def setUpModule():
    ti.setUpModule()


class StandTriggerAllLocked(unittest.TestCase):
    def test_no_locked_target(self):
        g = game(V)
        main_of(g, 0)
        rgs = ta.units(g, 0, 4)
        for u, pos in zip(rgs, ("FL", "FR", "BL", "BR")):
            g.move(u, "circle", pos)
            g.inst[u].rested = True
            g.inst[u].locked = True
        stand = next(c.id for c in ti.DB["cards"].values() if c.trigger_kind == cdb.TR_STAND)
        uid = ta.units(g, 0, 1)[0]
        g.inst[uid].cid = stand
        g.trig = eng.Trig(uid, 0, "damage")
        moves = g._trigger_moves(0)
        self.assertTrue(moves, "the trigger still has a power target (the vanguard)")
        self.assertFalse({m[1] for m in moves} & set(rgs), "a locked card is never the stand target")
        g._resolve_trigger(0, moves[0])
        self.assertTrue(all(g.inst[u].rested and g.inst[u].locked for u in rgs), "nothing locked stood")


class RowLimit(unittest.TestCase):
    def test_rows_past_8_are_abilities(self):
        c = next((c for c in ti.DB["cards"].values() if c.code == "BT15/005"), None)
        if c is None:
            self.skipTest("BT15/005 not in the card cache")
        self.assertIn(9, [a.index for a in c.abilities], "row 9 is an ability (rowlimit.c rows 0..11)")


if __name__ == "__main__":
    unittest.main()
