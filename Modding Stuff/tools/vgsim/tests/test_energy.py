"""Energy in standard fights: the Energy Generator crest every player has (charge timing, the limit of ten, the
[EB7] draw), Energy-Blast costs, and the 432 cards that need energy (skipped without the card cache).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_energy
"""
import unittest

from vgsim import carddb as cdb
from vgsim.engine import ENERGY_CAP, Game
from vgsim.players import GreedyPlayer
from vgsim.tests.test_interp import S, V, damage, game, main_of, put, set_vg, settle, to

GRAMGRACE, ESMEREE, ROROWA = 12500, 13178, 2811


def setUpModule():
    from vgsim.tests import test_interp
    try:
        test_interp.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def ride_from_deck(g):
    g.apply(next(m for m in g.legal_moves() if m[0] == "ride_deck"))
    settle(g)


def end_turn(g):
    """From the main phase to the next player's ride decision (no attacks, prompts answered by default)."""
    while g.pending and g.pending[1] != "ride":
        kind = g.pending[1]
        if kind in ("main", "attack"):
            g.apply(("end",))
        elif kind == "guard":
            g.apply(("done",))
        else:
            settle(g) if kind.startswith("ab_") or kind == "auto_order" else g.apply(g.legal_moves()[0])


class Crest(unittest.TestCase):
    def test_charge_timing(self):
        g = game(S, first=0)
        self.assertEqual((g.p[0].energy, g.p[0].crest), (0, False))
        ride_from_deck(g)                                   # P1's first ride: the crest enters, went first: no charge
        self.assertEqual((g.p[0].energy, g.p[0].crest), (0, True))
        end_turn(g)
        self.assertEqual(g.p[1].energy, 0)                  # P2's ride phase: the crest is still in the ride deck
        ride_from_deck(g)                                   # P2 rides: crest + EC3 (went second)
        self.assertEqual(g.p[1].energy, 3)
        end_turn(g)
        self.assertEqual(g.p[0].energy, 3)                  # P1's second ride phase: EC3 from the crest zone
        ride_from_deck(g)
        end_turn(g)
        self.assertEqual(g.p[1].energy, 6)                  # P2: 3 + 3

    def test_limit_of_ten(self):
        g = game(S)
        g.p[0].energy = 9
        self.assertEqual(g.energy_charge(0, 3), 1)
        self.assertEqual(g.p[0].energy, ENERGY_CAP)
        self.assertEqual(g.energy_charge(0, 3), 0)

    def test_vintage_has_no_energy(self):
        g = game(V, first=0)
        g.apply(next(m for m in g.legal_moves() if m[0] == "ride"))
        settle(g)
        end_turn(g)
        g.apply(next(m for m in g.legal_moves() if m[0] == "ride"))
        settle(g)
        self.assertEqual([p.energy for p in g.p], [0, 0])
        self.assertEqual([p.crest for p in g.p], [False, False])
        self.assertEqual(g.energy_charge(1, 3), 0)

    def test_crest_draw_once_per_turn(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        main_of(g, 0)
        g.p[0].crest, g.p[0].energy = True, 10
        g._run()
        self.assertIn(("crest_draw",), g.legal_moves())
        hand = len(g.p[0].hand)
        g.apply(("crest_draw",))
        self.assertEqual((len(g.p[0].hand), g.p[0].energy), (hand + 1, 3))
        self.assertNotIn(("crest_draw",), g.legal_moves())  # 1/Turn
        g.p[0].energy = 10
        self.assertNotIn(("crest_draw",), g.legal_moves())


class Blasts(unittest.TestCase):
    def test_esmeree_from_the_drop_needs_three_energy(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        es = to(g, 0, ESMEREE, "drop")
        main_of(g, 0)
        g.p[0].energy = 2
        g._run()
        self.assertFalse([m for m in g.legal_moves() if m[0] == "act" and m[1] == es])
        g.p[0].energy = 3
        g.pending = None
        g._run()
        act = [m for m in g.legal_moves() if m[0] == "act" and m[1] == es]
        self.assertTrue(act)
        g.apply(act[0])
        settle(g)
        self.assertIsNotNone(g.pos_of(es))                  # called from the drop
        self.assertEqual(g.p[0].energy, 0)                  # EB3 paid

    def test_gramgrace_critical_step_with_energy(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        set_vg(g, 1, ROROWA)                                # opponent's vanguard is grade 3
        to(g, 0, 363, "soul")
        bc = put(g, 0, 5586, "BC")
        main_of(g, 0)
        g.p[0].energy = 3
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == GRAMGRACE))
        settle(g)
        self.assertEqual((g.crit(bc), g.crit(g.vg(0))), (2, 2))   # both get +1 critical
        self.assertEqual(g.p[0].energy, 0)
        g2 = game(S)                                        # without energy the step is skipped
        set_vg(g2, 0, GRAMGRACE)
        set_vg(g2, 1, ROROWA)
        to(g2, 0, 363, "soul")
        bc = put(g2, 0, 5586, "BC")
        main_of(g2, 0)
        g2._run()
        g2.apply(next(m for m in g2.legal_moves() if m[0] == "act" and g2.inst[m[1]].cid == GRAMGRACE))
        settle(g2)
        self.assertEqual((g2.crit(bc), g2.crit(g2.vg(0))), (1, 1))

    def test_432_fights_now_use_energy(self):
        db = cdb.load_db()
        d0, d1 = cdb.load_deck(432, 1, db), cdb.load_deck(34, 1, db)
        esmeree_calls = crit_steps = 0
        for k in range(12):
            g = Game(db, d0, d1, seed=k, first=k % 2, log=True)
            agents = [GreedyPlayer(k), GreedyPlayer(k + 1)]
            while not g.over:
                g.apply(agents[g.decider].choose(g, g.legal_moves()))
            esmeree_calls += g.stats["abilities"].get(("D-PR/1081", 0), 0)
            crit_steps += sum(1 for l in g.log_lines if "Gramgrace Sieg: crit +1" in l)
            self.assertTrue(all(0 <= p.energy <= ENERGY_CAP for p in g.p))
        self.assertGreater(esmeree_calls, 0)
        self.assertGreater(crit_steps, 0)


if __name__ == "__main__":
    unittest.main()
