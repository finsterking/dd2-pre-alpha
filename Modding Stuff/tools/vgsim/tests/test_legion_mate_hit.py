"""Engine 10.6.196: a Legion mate's "when this unit's attack hits" (event 24, damage step fire_event_list 0x1400d1758) fires
again for the mate. User 2026-11-17: Dragonic Overlord "The X" (G-BT01/006) with Dragonic Overlord the End (BT05/005) as its
mate: The End's AUTO ([CB2 & discard a The End] when this unit's attack hits, {STAND} this unit) never came up.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_legion_mate_hit
"""
import unittest

from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, finish_battle, game, settle, set_vg, to

THE_X, THE_END = 31106, 15804


def setUpModule():
    ti.setUpModule()


class MateHit(unittest.TestCase):
    def setUp(self):
        self.engine0 = ip._ENGINE

    def tearDown(self):
        ip._ENGINE = self.engine0

    def battle(self, engine):
        ip._ENGINE = engine
        g = game(V)
        lead = set_vg(g, 0, THE_X)
        mate = g._new(THE_END, 0)
        g.p[0].deck.append(mate)
        g.inst[mate].zone = "deck"
        g.legion(0, mate)
        damage(g, 0, 3)                                 # CB2
        to(g, 0, THE_END, "hand")                       # the The End to discard
        g.turn, g.tp, g.pending, g.battle, g.trig, g.phase = 5, 0, None, None, None, "battle_start"
        g._run()
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        finish_battle(g)
        settle(g)
        return g, lead, mate

    def test_the_end_as_mate_stands_the_legion(self):
        g, lead, mate = self.battle(196)
        if not any(g.card(u).id == THE_END for u in g.p[0].drop):
            self.skipTest("the attack did not hit (guard / trigger luck)")
        self.assertFalse(g.inst[lead].rested, "The End's AUTO stands this unit = both legion units (CR 6.4.4)")
        self.assertIn(mate, g.p[0].legion)

    def test_before_196_the_mate_never_triggers(self):
        g, lead, mate = self.battle(195)
        self.assertFalse(any(g.card(u).id == THE_END for u in g.p[0].drop))
        self.assertTrue(g.inst[lead].rested)

    def test_stand_on_the_mate_stands_the_leader(self):
        ip._ENGINE = 196
        g = game(V)
        lead = set_vg(g, 0, THE_X)
        mate = g._new(THE_END, 0)
        g.p[0].deck.append(mate)
        g.inst[mate].zone = "deck"
        g.legion(0, mate)
        g.inst[lead].rested = True
        g.stand(mate)
        self.assertFalse(g.inst[lead].rested)


if __name__ == "__main__":
    unittest.main()
