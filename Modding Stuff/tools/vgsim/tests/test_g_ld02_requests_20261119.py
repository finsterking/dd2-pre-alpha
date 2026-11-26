"""2026-11-19 G-LD02/001 Nouvelle Vague L'Express (c2-4-sets R1 / R2).

R1: action 281 = status 0x96 CannotNormalCallGuardianGradeEqual: the hand -> GC check (sub_1401329f0 0x140132c08) refuses a
    guardian whose grade == the status value (= the effect's amount; retail BT02/017 uses amount 0). No engine piece.
R2: gc1.c action 945 (G test engine) = status 590 on a player card (a CONT on 0x26000e = the opponent's): while it holds,
    every trigger check of that player has no trigger effect (eb09_nullify_card).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_ld02_requests_20261119
"""

import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability, step, to_battle

FAKE_IDX = 990      # granted-row index no real card has


def _grant(g, i, holder, effects):
    """a granted CONT row on `holder` (player i) with these (action, target, amount, duration) effects"""
    fake = ability(FAKE_IDX, 1, steps=[step(effects=effects)])
    real = g.ability_of
    g.p[i].granted.append((g.inst[holder].cid, FAKE_IDX, -1, holder))
    g._cc = None
    return mock.patch.object(g, "ability_of", side_effect=lambda c, x: fake if x == FAKE_IDX else real(c, x))


class GradeEqualGuard(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def _hand(self, g):
        by = {}
        for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id):
            if not c.mod and c.reg == cdb.VINTAGE and c.type == cdb.T_UNIT and c.grade in (0, 1, 2) and c.grade not in by:
                by[c.grade] = c.id
        return {gr: ti.to(g, 1, cid, "hand") for gr, cid in by.items()}

    def _board(self):
        g = ti.game(ti.V)
        g3 = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.grade == 3
                  and c.type == cdb.T_UNIT)
        ti.set_vg(g, 0, g3)
        ti.set_vg(g, 1, g3)
        return g

    @ti.covers(("action", 281))
    def test_281_effect_amount(self):
        """an AUTO / ACT 281 with amount 1: grade 1 cannot guard from hand, grades 0 and 2 can"""
        g = self._board()
        hand = self._hand(g)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        ip.effect(g, f, {"action": 281, "target": 0x26000E, "amount": 1, "duration": 2})
        guards = [m[1] for m in g._guard_moves(1) if m[0] == "guard"]
        self.assertNotIn(hand[1], guards)
        self.assertIn(hand[0], guards)
        self.assertIn(hand[2], guards)

    @ti.covers(("action", 281))
    def test_281_cont_amount(self):
        """the CONT (G-LD02/001 granted row 2 shape: 0x26000e, duration 0xC0000 = while this unit attacks a vanguard)"""
        g = self._board()
        hand = self._hand(g)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        with _grant(g, 0, g.vg(0), [(281, 0x26000E, 1, 0xC0000)]):
            guards = [m[1] for m in g._guard_moves(1) if m[0] == "guard"]
        self.assertNotIn(hand[1], guards)
        self.assertIn(hand[0], guards)
        self.assertIn(hand[2], guards)


class NullAllTriggers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def _checked(self, test):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        trig = next(c.id for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                    if not c.mod and c.reg == ti.V[0] and c.trigger_kind == cdb.TR_CRIT)
        g.move(ti.take(g, 1, trig), "deck_top")
        g.log_lines = []
        with mock.patch.object(ip, "g_test", return_value=test), _grant(g, 0, g.vg(0), [(945, 0x26000E, 0, 0)]):
            on = bool(g.cont_player(1).get("null_triggers"))
            g._reveal(1, "damage")
        return on, any("nullified (status 590" in x for x in g.log_lines)

    @ti.covers(("action", 945))
    def test_945(self):
        """a CONT 945 on the opponent's player card: their checked critical trigger has no effect"""
        self.assertEqual(self._checked(True), (True, True))

    def test_945_off_without_test_engine(self):
        self.assertEqual(self._checked(False), (False, False))


class GradePlus(unittest.TestCase):
    """status 12 Grade ADDS (card_grade 0x140116e30 = printed grade + status_sum(12)): G-LD02/004 The Legend #0 ACT,
    retail D-BT04/100 #0 'gets grade +1 until end of turn'; CONT D-BT08/078 amount -1."""

    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("action", 99))
    def test_99_adds(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        vg = g.vg(0)
        base = g.card(vg).grade
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, "auto")
        ip.effect(g, f, {"action": 99, "target": 0x210000, "amount": 1, "duration": 1})
        self.assertEqual(g.grade(vg), base + 1)
        with _grant(g, 0, vg, [(99, 0x210000, -1, 0)]):
            self.assertEqual(g.grade(vg), base)                # the effect's +1 and a CONT's -1 add up


if __name__ == "__main__":
    unittest.main()
