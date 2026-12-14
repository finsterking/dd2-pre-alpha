"""2026-11-19 G-BT06/104 Air Elemental, Twitterun (engine-requests, G test engine gc1.c; user approved the four pieces).

condition 1081  no unit was placed on your opponent's VC during the ride phase of their preceding turn (426 stamped in the
                ride phase / stride step)
action 1946      the first target into its owner's G zone face up; it counts as a G unit for Generation Break
circle 23       this card is face up in the G zone (the G-zone AUTO's circle)
event 941       a grade 3 or greater unit is placed on your opponent's VC (82 re-fired to the other player)

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_bt06_twitterun_20261119
"""

import dataclasses
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.engine import Game
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability


def _card(grade):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                if not c.mod and c.reg == ti.V[0] and c.type == cdb.T_UNIT and c.grade == grade)


class Twitterun(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def setUp(self):
        self.p = mock.patch.object(ip, "g_test", return_value=True)
        self.p.start()

    def tearDown(self):
        self.p.stop()

    @ti.covers(("condition", 1081))
    def test_1081(self):
        g = ti.game(ti.V)
        ti.main_of(g, 1, turn=4)
        g.phase = "ride"
        new = ti.set_vg(g, 1, _card(3).id)
        g._vc_placed_events(1, new, None, "hand")                  # player 1 rides in their turn 4
        self.assertEqual(g.ride_vc_turn[1], 4)
        ti.main_of(g, 0, turn=5)
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "act")
        self.assertFalse(ip.condition(g, f, {"kind": 1081}, 0, g.vg(0)))
        g.turn = 7
        self.assertTrue(ip.condition(g, f, {"kind": 1081}, 0, g.vg(0)))
        ti.main_of(g, 1, turn=6)                                    # a placement in the main phase: not stamped
        g._vc_placed_events(1, new, None, "hand")
        g.turn, g.tp = 7, 0
        self.assertTrue(ip.condition(g, f, {"kind": 1081}, 0, g.vg(0)))

    @ti.covers(("event", 941))
    def test_941(self):
        g = ti.game(ti.V)
        ti.main_of(g, 1, turn=4)
        new = ti.set_vg(g, 1, _card(3).id)
        fired = []
        real = Game.fire
        with mock.patch.object(Game, "fire", lambda s, ev, subj, *x, **k: (fired.append((ev, subj, k.get("player"))),
                                                                           real(s, ev, subj, *x, **k))[1]):
            g._vc_placed_events(1, new, None, "hand")
        self.assertIn((941, new, 0), fired)
        from vgsim.engine import EVENT_GATES
        self.assertEqual(EVENT_GATES[941]["base"], "opponent")

    @ti.covers(("action", 1946), ("circle", 23))
    def test_946_gb_and_circle_23(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, _card(1).id, "FL")
        gb0 = g.generation_break(0)
        f = ip.Frame(None, 0, u, g.inst[u].cid, "act")
        ip.effect(g, f, {"action": 1946, "target": 0x210000, "amount": 0, "duration": 0})
        self.assertEqual(g.inst[u].zone, "gzone")
        self.assertFalse(g.inst[u].face_down)
        self.assertIsNone(g.p[0].circles["FL"])
        self.assertEqual(g.generation_break(0), gb0 + 1)            # regarded as a G unit
        gz = dataclasses.replace(ability(990, 2, events=[941]), circles=(23,))
        self.assertTrue(g._zone_ok(gz, u))
        g.inst[u].face_down = True
        self.assertFalse(g._zone_ok(gz, u))                         # face down: not circle 23
        g.inst[u].face_down = False
        # the G-zone row hears 941 (the holders include the G zone for 941 only)
        g.inst[u].granted.append((g.inst[u].cid, 990, -1))
        real = g.ability_of
        with mock.patch.object(g, "ability_of", side_effect=lambda c, x: gz if x == 990 else real(c, x)):
            g.standby.clear()
            new = ti.set_vg(g, 1, _card(3).id)
            g._vc_placed_events(1, new, None, "hand")
        self.assertTrue(any(s.get("ab") is gz for s in g.standby))

    def test_946_off_without_test_engine(self):
        # g_test patched to False (c3-builder-b 2026-11-26): stopping the class mock let interp.g_test() fall back to the
        # VGSIM_G_TEST env var, so the test failed whenever a G test shell ran the suite
        with mock.patch.object(ip, "g_test", return_value=False):
            g = ti.game(ti.V)
            ti.main_of(g, 0)
            u = ti.put(g, 0, _card(1).id, "FL")
            f = ip.Frame(None, 0, u, g.inst[u].cid, "act")
            ip.effect(g, f, {"action": 1946, "target": 0x210000, "amount": 0, "duration": 0})
            self.assertEqual(g.inst[u].zone, "circle")


if __name__ == "__main__":
    unittest.main()
