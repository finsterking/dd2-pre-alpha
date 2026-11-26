"""2026-11-19 G-BT06 leftovers (engine-requests).

058 #0 Abyss Summoner: otherev.c event 917 (G test engine) = the game's 34 "this unit is retired for the cost of your card's
    ability" re-fired to the retired card's owner's cards, "your OTHER" (not this unit).
019 #3 Negrolazy: no piece, retail event 412 "this hollowed unit is retired from RC" (fired before 144).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_bt06_requests_20261119
"""

import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.engine import Game
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability


def _unit():
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                if c.is_unit and c.grade == 1 and c.reg == ti.V[0])


class OtherCostRetire(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def _retire(self, cost, test=True):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a = ti.put(g, 0, _unit().id, "FL")
        b = ti.put(g, 0, _unit().id, "FR")
        fired = []
        real = Game.fire
        g._hist_ctx = (1 | 4, a) if cost else (1 | 2, a)
        with mock.patch.object(ip, "g_test", return_value=test), \
                mock.patch.object(Game, "fire", lambda s, ev, subj, *x, **k: (fired.append((ev, subj, k.get("player"))),
                                                                               real(s, ev, subj, *x, **k))[1]):
            g._res_frame = ip.Frame(None, 0, a, g.inst[a].cid, "act")    # a's ability pays / resolves
            g.retire(b, by=0)
        g._hist_ctx = g._res_frame = None
        return g, a, b, fired

    @ti.covers(("event", 917))
    def test_917(self):
        g, a, b, fired = self._retire(cost=True)
        self.assertIn((917, b, 0), fired)
        ab = ability(0, 2, events=[917])
        cid = g.inst[a].cid
        self.assertEqual(g._trigger_check(ab, cid, a, 917, a, None, {}), "'another' (not this unit)")
        self.assertNotEqual(g._trigger_check(ab, cid, a, 917, b, None, {}), "'another' (not this unit)")

    def test_917_not_for_effects_or_without_test_engine(self):
        self.assertNotIn(917, [e for e, *_ in self._retire(cost=False)[3]])
        self.assertNotIn(917, [e for e, *_ in self._retire(cost=True, test=False)[3]])


class HollowRetireGiven(unittest.TestCase):
    """019 #3 Negrolazy: a row GIVEN on RC (until end of turn) hears 412 when the hollowed unit is retired: the exe fires 412
    in retreat_events before 144, so the row is still there (vgsim fired it after the move to the drop: 0 triggers in fights)."""

    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("event", 412))
    def test_412_given_row(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, _unit().id, "FL")
        g.add_status(u, "hollow", -1)
        fake = ability(990, 2, events=[412])
        real = g.ability_of
        g.inst[u].granted.append((g.inst[u].cid, 990, g.turn))
        with mock.patch.object(g, "ability_of", side_effect=lambda c, x: fake if x == 990 else real(c, x)):
            g.retire(u)
        self.assertTrue(any(s.get("ab") is fake for s in g.standby))


if __name__ == "__main__":
    unittest.main()
