"""Official Q&A (rulings) of BT11 as tests (references/rulings_jp/BT11.json). A failing test = the row, interp or the engine DLL differs from the ruling:
see notes/vgsim/rulings_triage_20261112.md.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_rulings_bt11
"""
import unittest

from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle
from vgsim.tests.test_approxfix import fresh
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401


class BonusWithoutTargets(unittest.TestCase):
    """The power bonus is not conditional on the retire having a target: Q329 (004), Q341 (016)."""

    def act(self, code, damage_cards, extra=None):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid(code))
        set_vg(g, 1, cid("BT16/009"))
        for c in damage_cards:
            g.move(fresh(g, 0, c, "hand"), "damage")
        if extra:
            extra(g)
        base, crit = g.power(vg, battle_bonus=False), g.crit(vg)
        g._run()
        g.apply(("act", vg, g.inst[vg].cid, 0))
        for _ in range(12):
            if not g.pending or g.pending[1] == "main":
                break
            moves = g.legal_moves()
            picks = [m for m in moves if m[0] == "pick"]
            g.apply(("yes",) if ("yes",) in moves else picks[0] if picks else moves[0])
        return g, g.power(vg, battle_bonus=False) - base, g.crit(vg) - crit

    def test_q329_no_grade_2_rear_guard_to_retire_still_gets_10000(self):
        g, power, crit = self.act("BT11/004", ["BT11/004"] * 4)            # four "Seal Dragon" damage cards for the CB2 cost
        self.assertEqual(sum("pays CB 2" in l for l in g.log_lines), 1, "control: the ACT was paid for")
        self.assertEqual(power, 10000)

    def test_q341_no_front_row_rear_guards_still_gets_10000_and_two_critical(self):
        g, power, crit = self.act("BT11/016", ["BT11/004"] * 4)
        self.assertEqual(sum("pays CB 3" in l for l in g.log_lines), 1, "control: the ACT was paid for")
        self.assertEqual((power, crit), (10000, 2))


if __name__ == "__main__":
    unittest.main()
