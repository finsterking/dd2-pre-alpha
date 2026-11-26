"""Action 910 "you get an additional turn" (engine 10.6.149 extraturn.c, the game's own turn queue): the next turn change
gives the turn to the queued player again, then play goes back to normal.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_extra_turn
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_energy import end_turn
from vgsim.tests.test_interp import V, game

MYSTERY_FLARE = 31001                           # G-TD01/001 (mod vintage_g_td01_td03 0.1.1+), its row #2


def setUpModule():
    from vgsim.tests import test_interp
    try:
        test_interp.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def ride(g):
    g.apply(next(m for m in g.legal_moves() if m[0] in ("ride", "ride_deck")))
    end_turn(g)


class ExtraTurn(unittest.TestCase):
    def test_queue_keeps_the_turn(self):
        g = game(V, first=0)
        self.assertEqual(g.tp, 0)
        g.extra_turns.append(0)                 # what action 910 does for player 0
        ride(g)
        self.assertEqual((g.tp, g.turn, g.extra_turns), (0, 2, []))   # player 0 again, turn number still counts up
        ride(g)
        self.assertEqual((g.tp, g.turn), (1, 3))                       # then the opponent, as usual


def mystery_flare(grades, cb=4):
    """Mystery-flare on VC hits: the deck top holds `grades` (top first), `cb` face-up damage; returns the game."""
    g = game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    ti.set_vg(g, 0, MYSTERY_FLARE)
    pl, top = g.p[0], []
    for gr in grades:
        top.append(next(u for u in pl.deck if g.card(u).grade == gr and u not in top))
    for u in top:
        pl.deck.remove(u)
    pl.deck.extend(reversed(top))               # the deck top is the end of the list
    for _ in range(cb):
        ti.to(g, 0, g.inst[pl.deck[0]].cid, "damage")
    for u in pl.damage:
        g.inst[u].face_down = False
    g.frames.append(ip.Frame(g.card(g.vg(0)).abilities[2], 0, g.vg(0), MYSTERY_FLARE, "auto"))
    ti.settle(g)
    return g


class MysteryFlare(unittest.TestCase):
    def setUp(self):
        c = ti.DB["cards"].get(MYSTERY_FLARE)
        if c is None or len(c.abilities) < 3 or not any(e[0] == 910 for st in c.abilities[2].steps for e in st["effects"]):
            self.skipTest("needs vintage_g_td01_td03 0.1.1+ (VGSIM_EXTRA_MODS=vintage_g_td01_td03 before it is installed)")
        if not ip.engine_at_least(149):
            self.skipTest("needs engine 10.6.149 (VGSIM_ENGINE=149 before it is installed)")

    def test_four_grades_pay_cb4(self):
        g = mystery_flare((0, 1, 2, 3))
        self.assertEqual(g.extra_turns, [0])
        self.assertFalse([u for u in g.p[0].damage if not g.inst[u].face_down])   # all four paid

    def test_three_grades_nothing(self):
        g = mystery_flare((1, 1, 2, 3))
        self.assertEqual(g.extra_turns, [])
        self.assertEqual(sum(not g.inst[u].face_down for u in g.p[0].damage), 4)

    def test_cb3_cannot_pay(self):
        self.assertEqual(mystery_flare((0, 1, 2, 3), cb=3).extra_turns, [])


if __name__ == "__main__":
    unittest.main()
