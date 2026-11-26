"""2026-11-18: a row given with action 363 (status 154 AppendStartupAbility) is an ACT although its kind is 0 (Engine._act_row).

Retail BT06/059 Happy Bell, Nociel: CONT on RC "if you have an Angel Feather vanguard, this unit gets '{ACT}...'" = row #0
action 363 amount 1, row #1 kind 0. Before this, vgsim never offered #1 (only kind 3 rows) and ran it as a CONT ("cont action
10"). The G importers now turn the Super's 88 ACT grants into 363 (G-BT04/010 / 035, G-BT06/103 Lizbeth).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_act_grants_20261118
"""

import unittest
from unittest import mock

from vgsim.engine import Game
from vgsim.tests import test_interp as ti


def setUpModule():
    ti.setUpModule()


def _card(code):
    return next(c for c in ti.DB["cards"].values() if c.code == code)


class ActGrant(unittest.TestCase):
    def test_act_row(self):
        g = ti.game(ti.V)
        nociel = _card("BT06/059")
        self.assertTrue(g._act_row(nociel.id, 1))
        self.assertFalse(g._act_row(nociel.id, 0))

    def test_offered_not_cont(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        nociel = _card("BT06/059")
        vg = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                  if c.reg == nociel.reg and c.clan == nociel.clan and c.grade == 3 and c.is_unit)
        ti.set_vg(g, 0, vg.id)
        u = ti.put(g, 0, nociel.id, "FL")
        g.stats["unknown"].clear()
        self.assertIn((nociel.id, 1), g._cont_granted(u))           # the CONT gives row #1
        with mock.patch.object(Game, "_playable", return_value=True):
            self.assertIn(("act", u, nociel.id, 1), g._act_moves(0))   # ... and it is offered as an ACT
        self.assertFalse([k for k in g.stats["unknown"] if k[0] == "cont action"])   # never run as a CONT


class VcAndRcs(unittest.TestCase):
    @ti.covers(("action", 254), ("action", 363))
    def test_attack_battles_rcs(self):
        """Action 254 (status 128 AllBattleVCAndSelectRCUnit, retail D-BT11/002, G-FC01/005): attacking the vanguard
        also battles `amount` opponent rear-guards."""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        op = g.p[1]
        for pos in ("FL", "FR"):
            if op.circles[pos] is None:
                u = next(x for x in op.deck if g.card(x).is_unit)
                g.move(u, "circle", pos)
        g.add_status(g.vg(0), ("vc_and_rcs", 2), -1)
        g.phase = "battle"
        move = next(m for m in g._attack_moves(0) if len(m) == 4 and m[1] == "VC" and m[2] == "VC")
        g._do_attack(0, move, {})
        self.assertEqual({p for p, _u in g.battle.targets}, {"VC", "FL", "FR"})


if __name__ == "__main__":
    unittest.main()
