"""Look-ahead player tests (lookahead.py) on the small made-up decks of test_rules: the evaluation, dealing the
hidden cards again, candidate pruning, the search picking a guard that saves the fight over a policy that would not,
the coach, and the train.py recorder on the same position.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_lookahead
"""
import random
import unittest

from vgsim import lookahead as la
from vgsim import train
from vgsim.players import GreedyPlayer
from vgsim.tests.test_rules import VIN, damage, new_game, set_vg, take, to_battle


class PassivePlayer(GreedyPlayer):
    """Greedy, but never guards: a rollout policy whose own guard choice the search has to overrule."""

    def _guard(self, g, i, moves, ctx):
        return ("done",)


def lethal_attack():
    """P1's 10000 rear-guard attacks P2's 10000 vanguard; P2 is at 5 damage and holds one 5000-shield card.
    The decision pending is P2's guard."""
    g = new_game(VIN, main0=[50] * 50, main1=[50] * 50)
    set_vg(g, 0, 31)
    set_vg(g, 1, 21)                                   # 10000
    damage(g, 1, 5, cid=50)
    to_battle(g)
    g.inst[g.vg(0)].rested = True                      # only the rear-guard can attack
    u = take(g, 0, 20)                                 # 10000
    g.move(u, "circle", "FL")
    pl = g.p[1]
    for x in list(pl.hand):
        g.move(x, "deck_bottom")
    shield = take(g, 1, 10)                            # 5000 shield
    g.move(shield, "hand")
    g._cc = None
    g.pending = None
    g._run()
    g.apply(("attack", "FL", "VC", False))
    assert g.pending[:2] == (1, "guard"), g.pending
    return g, shield


class TestEvaluate(unittest.TestCase):
    def test_finished_fight_scores_win_and_loss(self):
        g = new_game(VIN)
        g.over, g.winner = True, 0
        self.assertEqual(la.evaluate(g, 0, la.Weights()), la.WIN)
        self.assertEqual(la.evaluate(g, 1, la.Weights()), -la.WIN)
        g.winner = -1
        self.assertEqual(la.evaluate(g, 0, la.Weights()), 0.0)

    def test_damage_lowers_the_score(self):
        g = new_game(VIN)
        before = la.evaluate(g, 1, la.Weights())
        damage(g, 1, 3)
        self.assertLess(la.evaluate(g, 1, la.Weights()), before)
        self.assertGreater(la.evaluate(g, 0, la.Weights()), -before)

    def test_unknown_weight_is_an_error(self):
        with self.assertRaises(TypeError):
            la.Weights(nonsense=1)


class TestHiddenCards(unittest.TestCase):
    def test_deal_keeps_every_card_in_one_place(self):
        g = new_game(VIN, main0=[10] * 25 + [20] * 25, main1=[10] * 20 + [21] * 15 + [50] * 15)
        sim = g.clone()
        hand, deck = list(sim.p[1].hand), list(sim.p[1].deck)
        mine = list(sim.p[0].hand)
        la.determinize(sim, 0, random.Random(3))
        sim.validate()
        self.assertEqual(len(sim.p[1].hand), len(hand))
        self.assertEqual(sorted(sim.p[1].hand + sim.p[1].deck), sorted(hand + deck))
        self.assertEqual(sim.p[0].hand, mine)              # the own hand is known: unchanged

    def test_opponent_hand_is_dealt_again(self):
        g = new_game(VIN, main0=[10] * 50, main1=[10] * 20 + [21] * 15 + [50] * 15)
        real = sorted(g.inst[u].cid for u in g.p[1].hand)
        seen = set()
        for k in range(12):
            sim = g.clone()
            la.determinize(sim, 0, random.Random(k))
            seen.add(tuple(sorted(sim.inst[u].cid for u in sim.p[1].hand)))
        self.assertGreater(len(seen - {tuple(real)}), 0)

    def test_pinned_cards_stay(self):
        g = new_game(VIN, main0=[10] * 50, main1=[10] * 20 + [21] * 15 + [50] * 15)
        keep = g.p[1].hand[0]
        for k in range(8):
            sim = g.clone()
            la.determinize(sim, 0, random.Random(k), keep={keep})
            self.assertIn(keep, sim.p[1].hand)

    def test_the_real_game_is_not_changed(self):
        g, _ = lethal_attack()
        hand, deck = list(g.p[0].hand), list(g.p[0].deck)
        la.LookaheadPlayer(seed=1, rollouts=2).choose(g, g.legal_moves())
        self.assertEqual((g.p[0].hand, g.p[0].deck), (hand, deck))
        g.validate()


class TestCandidates(unittest.TestCase):
    def test_copies_of_one_card_are_one_candidate(self):
        g, shield = lethal_attack()
        extra = g._new(10, 1)                          # a second copy of the shield card
        g.p[1].deck.insert(0, extra)
        g.inst[extra].zone = "deck"
        g.move(extra, "hand")
        moves = g.legal_moves()
        self.assertEqual(sum(1 for m in moves if m[0] == "guard"), 2)
        cands = la.candidates(g, moves, ("done",), 6)
        self.assertEqual(sum(1 for m in cands if m[0] == "guard"), 1)
        self.assertIn(("done",), cands)

    def test_width_keeps_the_policy_move(self):
        g = new_game(VIN, main0=[10] * 50, main1=[10] * 50)
        while g.pending[1] != "main":
            g.apply(GreedyPlayer(1).choose(g, g.legal_moves()))
        moves = g.legal_moves()
        base = moves[-1]
        cands = la.candidates(g, moves, base, 3)
        self.assertEqual(len(cands), 3)
        self.assertEqual(cands[0], base)


class TestSearch(unittest.TestCase):
    def test_guards_the_lethal_hit_the_policy_would_take(self):
        g, shield = lethal_attack()
        p = la.LookaheadPlayer(seed=2, rollouts=2, policy=PassivePlayer)
        self.assertEqual(PassivePlayer(0).choose(g, g.legal_moves()), ("done",))
        self.assertEqual(p.choose(g, g.legal_moves()), ("guard", shield))
        self.assertEqual(p.stats["changed"], 1)
        self.assertIn("look", g.ai_note)

    def test_coach_scores_the_pass_as_losing(self):
        g, shield = lethal_attack()
        coach = la.LookaheadPlayer(seed=3, rollouts=2, policy=PassivePlayer)
        sc, best, bsc, _ = coach.coach(g, g.legal_moves(), ("done",))
        self.assertEqual(best, ("guard", shield))
        self.assertEqual(sc, -la.WIN)
        self.assertGreater(bsc - sc, 50)

    def test_single_move_is_not_searched(self):
        g, _ = lethal_attack()
        p = la.LookaheadPlayer(seed=1)
        self.assertEqual(p.choose(g, [("done",)]), ("done",))
        self.assertEqual(p.stats["searched"], 0)

    def test_full_fight_against_greedy(self):
        g = new_game(VIN, main0=[10] * 20 + [20] * 14 + [30] * 8 + [40] * 8,
                     main1=[10] * 20 + [20] * 14 + [30] * 8 + [40] * 8)
        agents = [la.LookaheadPlayer(seed=5, width=3, rollouts=1), GreedyPlayer(6)]
        n = 0
        while not g.over and n < 3000:
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
            n += 1
        self.assertTrue(g.over)
        g.validate()
        self.assertGreater(agents[0].stats["searched"], 0)
        self.assertEqual(agents[0].stats["rollout_errors"], 0)


class TestRecorder(unittest.TestCase):
    def test_lethal_hit_taken_with_enough_shield(self):
        g, _ = lethal_attack()
        rec = train.Recorder()
        rec.see(g, g.legal_moves(), ("done",))
        self.assertEqual(rec.c["lethal hit taken with enough shield"], 1)

    def test_look_options(self):
        kw = train.look_options("look:w=4,r=2,h=1,m=0.2,hand=0.7")
        self.assertEqual((kw["width"], kw["rollouts"], kw["margin"]), (4, 2, 0.2))
        self.assertEqual(set(kw["horizon"].values()), {1})
        self.assertEqual(kw["weights"].hand, 0.7)
        self.assertEqual(train.look_options("look:6/3"), {"width": 6, "rollouts": 3})


if __name__ == "__main__":
    unittest.main()
