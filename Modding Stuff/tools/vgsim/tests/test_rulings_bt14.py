"""Official Q&A (rulings) of BT14 as tests (references/rulings_jp/BT14.json). A failing test = the row, interp or the engine DLL differs from the ruling:
see notes/vgsim/rulings_triage_20261112.md.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_rulings_bt14
"""
import unittest

from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401


class OpenCircles(unittest.TestCase):
    def test_q581_a_circle_with_a_locked_card_is_not_an_open_rear_guard_circle(self):
        """Q581 (008): four rear-guards + two locked cards between both fighters: 10 circles - 6 = 4 open -> +8000."""
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("BT14/008"))
        set_vg(g, 1, cid("BT16/009"))
        for who, pos in ((0, "FL"), (0, "FR"), (1, "FL"), (1, "FR")):
            put(g, who, cid("BT16/045"), pos)
        for who, pos in ((0, "BL"), (1, "BL")):
            g.lock(put(g, who, cid("BT16/045"), pos), 1 - who)
        self.assertEqual(g.power(vg, battle_bonus=False), ti.DB["cards"][cid("BT14/008")].power + 8000)

    def test_q593_q594_the_unit_moves_to_any_open_circle_but_not_onto_a_locked_card(self):
        """Q593 / Q594 (037, 090): any circle with no unit of yours, not only a neighbour; a circle holding a locked card is not a rear-guard circle."""
        from vgsim.tests.test_fc02_promos import act
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, ti.DB["cards"][cid("BT14/006")].id)                     # a <<Murakumo>> vanguard would be exact: any clan check is in the row
        mura = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.grade == 3 and c.clan == ti.DB["cards"][cid("BT14/037")].clan and c.id < 17000)
        set_vg(g, 0, mura)
        set_vg(g, 1, cid("BT16/009"))
        me = put(g, 0, cid("BT14/037"), "FL")
        g.lock(put(g, 0, cid("BT16/045"), "BL"), 1)
        g.move(g._new(cid("BT16/045"), 0), "soul")
        g._run()
        g.apply(("act", me, g.inst[me].cid, 0))
        for _ in range(10):
            if g.pending[1] == "ab_circle":
                break
            g.apply(g.legal_moves()[0])
        circles = {m[1] for m in g.legal_moves() if m[0] == "circle"}
        self.assertEqual(g.pending[1], "ab_circle", "control: asked for a circle")
        self.assertIn("BR", circles, "any open circle, not only the neighbour")
        self.assertNotIn("BL", circles, "the locked card's circle is not an open rear-guard circle")


class DauntlessDominate(unittest.TestCase):
    def go(self, drive_cards):
        from vgsim.tests.test_rules import to_battle, stack
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("BT14/006"))
        set_vg(g, 1, cid("BT16/009"))
        damage(g, 0, 4)
        kag = [c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.clan == ti.DB["cards"][cid("BT14/006")].clan and c.grade == 1 and c.id < 17000]
        put(g, 0, kag[0].id, "FL")                                    # the rear-guard locked for the cost
        opp = [put(g, 1, cid("BT16/045"), pos) for pos in ("FL", "FR", "BL")]
        g._run()
        g.apply(("act", vg, g.inst[vg].cid, 0))
        for _ in range(10):
            if not g.pending or g.pending[1] == "main":
                break
            g.apply(g.legal_moves()[0])
        stack(g, 0, [kag[k % len(kag)].id for k in range(drive_cards)])
        g._run()
        to_battle(g, 0)
        base = g.power(vg, battle_bonus=False)
        g.apply(("attack", "VC", "VC", False))
        for _ in range(40):
            if not g.pending or g.pending[1] in ("main", "attack"):
                break
            g.apply(("done",) if g.pending[1] == "guard" else ("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return g, vg, opp, base

    def test_q576_q577_the_granted_ability_fires_for_every_drive_check_that_qualifies(self):
        """Q576 / Q577 (006): the granted AUTO has no "cannot be used for the rest of the turn": two qualifying drive checks retire two grade 1 or less rear-guards and give +3000 twice."""
        g, vg, opp, base = self.go(drive_cards=2)
        self.assertEqual(sum(g.zone_of(u) != "circle" for u in opp), 2)
        self.assertEqual(sum("power +3000" in l and "Dauntless" in l for l in g.log_lines), 2)


if __name__ == "__main__":
    unittest.main()
