"""Donor DZ-BT12.1.1 (2026-11-15): what the author's recheck of our BT15 found that vgsim had missed, as vgsim rules.

  board files     the author's scenario format (tools/scenario, engine scenario.c) set up in vgsim (board.py)
  delayed rows    a delayed row (action 65 / 25) on a card that moved is NOT run (the game: BT13/048 Gadriel 2026-11-12,
                  BT15/079 / 080 / 069 / 071 in the recheck)
  textcheck       event 46 vs 176, "separate RC" place 1, "{REST} it" cost on 0x30001, "this way" in one step, Lord
                  without its row, two "also a clan" statuses on one unit; the BT15 rows as adopted pass them all

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_donor_recheck_20261115
"""
import unittest

from vgsim import board
from vgsim import carddb as cdb
from vgsim import textcheck as tc
from vgsim.runner import make_agent
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game

NEW_RULES = {"separate RC", "rest cost", "this way", "lord", "double clan"}
GLENDIOS = cdb.HERE.parent / "scenario" / "scenarios" / "glendios_lock_win.txt"


def setUpModule():
    global DB
    ti.setUpModule()
    DB = cdb.load_db()


class BoardFile(unittest.TestCase):
    def test_glendios_board_is_laid_out_and_wins(self):
        cfg, entries, sc = board.read(GLENDIOS, DB)
        g = board.setup(DB, cfg, entries, sc, seed=1)
        cpu = g.p[1].circles
        self.assertEqual(sum(1 for p in ("FL", "FR", "BL", "BC", "BR") if cpu[p] and g.inst[cpu[p]].locked), 5)
        self.assertEqual(g.card(g.vg(0)).code, "BT15/000")
        self.assertEqual(len(g.p[0].damage), 5)
        self.assertEqual(len(g.p[0].hand), 5)                     # turn 1: no draw (the drawn card went back on top)
        agents = [make_agent("greedy", 3, None), make_agent("greedy", 4, None)]
        while not g.over and g.turn <= 1:
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
        self.assertTrue(g.over)
        self.assertEqual(g.winner, 0)                             # Omega Glendios #0: 5 locked cards at main phase


class DelayedRows(unittest.TestCase):
    """2026-12-05 (vgsim-lead): a holder that moved AFTER the row was scheduled keeps it (zone_change_status_reset 0x140168ad0
    keeps statuses 15 / 35; 20261205-111835 #78: Stationery Hero's end-of-turn row ran from the soul) while the event walk
    reaches its zone; the deck is not walked. The 11-15 cases (Gadriel pattern) moved inside their own resolution: the
    scheduling-time stale check (interp action 65 / 25) still drops those."""

    def _fire(self, zone):
        g = game(V)
        u = g.p[0].deck[-1]
        g.move(u, zone)
        card = g.card(u)
        ab = next(iter(card.abilities), None)
        if ab is None:
            self.skipTest("no ability on the top card")
        before = len(g.standby)
        g._fire_delayed({"owner": 0, "cid": card.id, "index": ab.index, "holder": u, "held": [(u, "circle", "FL")],
                         "when": "turn", "turn": g.turn, "ctx": {}})
        return len(g.standby) - before

    def test_moved_to_the_soul_still_runs(self):
        self.assertEqual(self._fire("soul"), 1)

    def test_moved_into_the_deck_does_not_run(self):
        self.assertEqual(self._fire("deck_bottom"), 0)


class TextRules(unittest.TestCase):
    def test_adopted_bt15_rows_pass_the_new_rules(self):
        also = tc.also_clan_vanguards(DB["cards"])
        self.assertIn(17600, also)
        self.assertIn(17606, also)
        bad = []
        for c in DB["cards"].values():
            if not c.code.startswith("BT15/"):
                continue
            bad += [(c.code, i, r) for i, r, _m in tc.check_card(c, DB, also)]
            for a, text in tc.rows_of(c):
                bad += [(c.code, a.index, r) for r, _m in tc.check(c, a, text, DB) if r in NEW_RULES]
                bad += [(c.code, a.index, r) for r, m in tc.check(c, a, text, DB) if r == "event" and "[46]" in m]
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main()
