"""BT13 (vintage_bt13): Chatnoir's given row (2026-11-10: in game it drew but did not retire the chosen unit).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_bt13
"""
import unittest

from vgsim import carddb as cdb
from vgsim.interp import until_of
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, put, set_vg, settle
from vgsim.tests.test_interp import finish_battle
from vgsim.tests.test_fc02_promos import any_card, cid
from vgsim.tests.test_rules import to_battle


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class Chatnoir(unittest.TestCase):
    def test_given_row_draws_and_retires_the_chosen_unit_at_end_of_turn(self):
        g = game(V)
        vg = set_vg(g, 0, any_card(clan=24, grade=3))
        g.inst[vg].granted.append([cid("BT13/020"), 3, until_of(g, 1)])   # what #0 gives the vanguard on the ride
        gn = any_card(clan=24, grade=1)
        rgs = [put(g, 0, gn, "FL"), put(g, 0, gn, "BL")]
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        before = [g.power(u, battle_bonus=False) for u in rgs]
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(sum(g.power(u, battle_bonus=False) for u in rgs) - sum(before), 4000)
        finish_battle(g)
        hand, turn = len(g.p[0].hand), g.turn
        while g.pending and g.turn == turn:                  # end_turn plays on to our next turn: stop at this one's end
            kind = g.pending[1]
            if kind in ("main", "attack"):
                g.apply(("end",))
            elif kind.startswith("ab_") or kind == "auto_order":
                settle(g)
            else:
                g.apply(g.legal_moves()[0])
        self.assertEqual(len(g.p[0].hand) - hand, 1)
        self.assertEqual(sum(g.zone_of(u) == "circle" for u in rgs), 1)

    def test_scenario_fires_the_given_row_to_the_end_of_the_turn(self):
        import copy
        from vgsim import scenario as sc
        card = ti.DB["cards"][cid("BT13/020")]
        _c, ab, deck, _d = next(t for t in sc.targets(ti.DB, False) if t[0] is card and t[1].index == 0)
        r, _g = sc.run_one(ti.DB, deck, card, ab, seed=card.id)
        self.assertEqual(r["given"][0]["observed"].get("retire"), 1)
        self.assertEqual(r["missing"], [])
        if len(card.abilities) != 5:                 # the bug replay below edits OUR 5-row layout (his BT13/020 has 6)
            self.skipTest("BT13/020 rows laid out differently in this pool")
        saved = copy.deepcopy([card.abilities[3].st, card.abilities[4].st])
        try:                                         # the 2026-11-10 bug: scheduled, retire target 0x86 -> no retire
            card.abilities[3].st[0]["effects"][1]["action"] = 65
            card.abilities[4].st[0]["effects"][1]["target"] = 0x860000
            r, _g = sc.run_one(ti.DB, deck, card, ab, seed=card.id)
            self.assertEqual(r["missing"], ["given #3: retire"])
        finally:
            card.abilities[3].st, card.abilities[4].st = saved


if __name__ == "__main__":
    unittest.main()
