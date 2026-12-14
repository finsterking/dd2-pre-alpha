"""g-gaps 2026-11-29: who runs a delayed row (action 25 / 65). The exe appends the row to the card HOLDING status 15 / 35
(ability_is_original 0x140118e30), so "this unit" = each held target; a card target that held no card puts no status anywhere
and the row never runs (it used to fall back to the scheduler: G-BT13 Genma on VC returned itself to hand). A player / no-card
target keeps the scheduler.

    cd "Modding Stuff/bench_ggaps" && python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_delayed_20261129
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class DelayedHolder(unittest.TestCase):
    def _fire(self, g, held, cards):
        vg = g.vg(0)
        dl = {"owner": 0, "cid": g.inst[vg].cid, "index": 3, "holder": vg, "held": held, "cards": cards,
              "when": "turn", "turn": g.turn, "ctx": {}}
        g.standby = []
        with mock.patch.object(g, "ability_of", return_value=object()):
            g._fire_delayed(dl)
        return [s["holder"] for s in g.standby]

    def test_holders(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        rg = next(u for u in g.p[0].hand if g.card(u).is_unit)
        g.move(rg, "circle", pos="BC")
        self.assertEqual(self._fire(g, [], True), [], "card target with no card: nothing runs (not the scheduler)")
        self.assertEqual(self._fire(g, [], False), [vg], "player / no-card target: the scheduler runs it")
        self.assertEqual(self._fire(g, [(rg, g.zone_of(rg), g.pos_of(rg))], True), [rg], "the held target runs it")


if __name__ == "__main__":
    unittest.main()
