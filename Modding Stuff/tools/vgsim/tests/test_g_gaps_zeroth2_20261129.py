"""g-gaps 2026-11-29 (second session): Megiddo, Zoa and Stark's "placed on VC" rows as the build tool makes them (rowlab; rows
in zeroth_rows.py). Data only: every number is the exe's own or ours already shipped (901 winaction.c, 0x6B the units this
ability called, condition 86 this unit's attacks this turn).

    cd "Modding Stuff/bench_ggaps" && python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_zeroth2_20261129
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.engine import RCS
from vgsim.tests import test_interp as ti
from vgsim.tests import rowlab, zeroth_rows as Z


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _board():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    cid = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
    z = g._new(cid, 0)
    g.p[0].gzone.append(z)
    g.inst[z].zone, g.inst[z].face_down = "gzone", True
    ti.damage(g, 0, 3)
    for pos in RCS:                             # an empty board: the calls and their circles are this ability's
        u = g.p[0].circles[pos]
        if u is not None:
            g.move(u, "drop")
    return g, z, cid


def _battle(g):
    g.pending, g.phase = None, "battle_start"
    g._run()


class Megiddo(unittest.TestCase):
    def test_calls_from_hand_and_drop(self):
        g, z, cid = _board()
        for u in list(g.p[0].hand)[2:]:
            g.move(u, "deck")
        for _ in range(4):
            g.move(g.p[0].deck[0], "drop")
        hand, drop = list(g.p[0].hand), [u for u in g.p[0].drop if g.card(u).is_unit]
        self.assertEqual(len(hand), 2)
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, Z.megiddo(0), keep=False):
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(sum(not g.inst[u].face_down for u in g.p[0].damage), 1, "Counter Blast 2 paid")
            called = [u for u in g.p[0].circles.values() if u is not None and u != z and g.pos_of(u) in RCS]
            self.assertEqual(len(called), 5, "five cards called, each to its own RC")
            self.assertTrue(set(called) & set(hand), "from the hand")
            self.assertTrue(set(called) & set(drop), "and from the drop zone")
            for u in called:
                self.assertEqual(g.power(u), g.card(u).power + 5000, g.name(u))
            # the granted AUTO: at the end of the battle it attacked, it exchanges with another rear-guard
            _battle(g)
            a = g.p[0].circles["FL"]
            other = {p: g.p[0].circles[p] for p in RCS}
            g.apply(("attack", "FL", "VC", False))
            ti.finish_battle(g)
            ti.settle(g)
            self.assertNotEqual(g.pos_of(a), "FL", "the attacker exchanged positions")
            self.assertEqual(g.p[0].circles["FL"], other[g.pos_of(a)], "with the rear-guard that was there")


class Zoa(unittest.TestCase):
    def test_call_cont_and_win(self):
        g, z, cid = _board()
        n_hand, n_deck = len(g.p[0].hand), len(g.p[0].deck)
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, Z.zoa(0), keep=False):
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(len(g.p[0].deck), n_deck - 1, "drew one")
            self.assertEqual(len(g.p[0].hand), n_hand, "+1 drawn, -1 called")
            called = [u for p, u in g.p[0].circles.items() if p in RCS and u is not None]
            self.assertEqual(len(called), 1)
            u = called[0]
            self.assertEqual(g.power(u), 99999)
            self.assertIn("unchoosable", g.cont_flags(u), "cannot be chosen by card effects")
            _battle(g)
            self.assertIsNone(g.winner)
            g.apply(("attack", g.pos_of(u), "VC", False))
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(g.winner, 0, "its attack hit the vanguard: the opponent loses")


class Stark(unittest.TestCase):
    def test_three_attacks(self):
        g, z, cid = _board()
        g.move(g.p[0].deck[0], "circle", "FL")           # a standing rear-guard: the battle phase goes on after the third attack
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, Z.stark(0), keep=False):
            g.stride(0, z)
            d0 = None
            ti.settle(g)
            self.assertEqual(g.drive(z), max(0, (3 if g.flag(z, "triple_drive") else g.card(z).drive) - 2), "drive -2")
            d0 = g.drive(z)
            _battle(g)
            for n in (1, 2):
                self.assertIn(("attack", "VC", "VC", False), g._attack_moves(0), f"attack {n}")
                g.apply(("attack", "VC", "VC", False))
                ti.finish_battle(g)
                ti.settle(g)
                if g.winner is not None:
                    self.skipTest("the fight ended before the third attack")
                self.assertFalse(g.inst[z].rested, f"stands again after attack {n}")
            g.apply(("attack", "VC", "VC", False))
            ti.finish_battle(g)
            ti.settle(g)
            if g.winner is None:
                self.assertEqual(g.tp, 0, "still your battle phase")
                self.assertTrue(g.inst[z].rested, "stays {REST} after the third attack")
                self.assertTrue(g.has_status(z, "cant_attack"))
                g.inst[z].rested = False                     # even if something stands it: no fourth attack
                self.assertNotIn(("attack", "VC", "VC", False), g._attack_moves(0))
            self.assertIsNotNone(d0)


if __name__ == "__main__":
    unittest.main()
