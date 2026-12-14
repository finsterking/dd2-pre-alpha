"""2026-12-07 (user: "keep improving vgsim so it dont miss anything"): `vgsim inventory` over every G set listed codes vgsim did
not play. Two were real gaps (the rest were mirrored in code but missing from the tables, now registered):
- zone high 0x8C "the battle's attacker if it is on an RC" (retail DZ-BT06/086; G-BT07/016 + S21 #1 moved there after the
  2026-12-01 user bugs, zone high 0x20 ignores filters): vgsim's _zone_cards had no case and returned nothing.
- action 184 -> status 91 OriginStartupAbilityCostCB (D-LBT03/022 Phyl, G-BT02/012 Dragonic Kaiser Crimson #1): the target's
  original ACT costs CB N until end of turn. cost_request_build 0x1402dbad0 (0x1402dbb63): card has status 0x5b + ACT (vf28 ==
  3) + its own row (0x140118e30) -> cost part 0 = CB (status amount 0x140112720), other parts emptied. vgsim ignored 184.
why missed: inventory's "missing" list was full of table-less codes, so nobody read it for real gaps.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_inventory_gaps_20261207
"""
import unittest

from vgsim import carddb as cdb
from vgsim import coverage as cv
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, game, main_of


def setUpModule():
    ti.setUpModule()


def frame(g, holder, kind="auto", ab=None):
    return ip.Frame(ab or g.card(g.vg(0)).abilities[0], g.inst[holder].owner, holder, g.inst[holder].cid, kind)


class InventoryGaps(unittest.TestCase):
    @covers(("zone high", 0x8C))
    def test_zone_high_8c(self):
        g = game(V)
        main_of(g, 0)
        rg = next(u for u in g.p[1].deck if g.card(u).type == cdb.T_UNIT)
        g.move(rg, "circle", "FR")
        g.battle = type("B", (), {"attacker": rg, "booster": None, "extra_boosters": [], "guard_of": [],
                                  "target_uids": lambda self: []})()
        self.assertEqual(ip.zone_cards(g, 0, 0x8C000E), [rg], "the opponent's attacking rear-guard")
        g.battle.attacker = g.vg(1)
        self.assertEqual(ip.zone_cards(g, 0, 0x8C000E), [], "an attacking vanguard is not in 0x8C")
        g.battle = None
        self.assertEqual(ip.zone_cards(g, 0, 0x8C000E), [], "no battle")

    @covers(("action", 184))
    def test_action_184_act_cost_becomes_cb(self):
        g = game(V)
        main_of(g, 0)
        vg = g.vg(0)
        act = g.card(vg).abilities[0]
        fa = ip.Frame(act, 0, vg, g.inst[vg].cid, "act")
        self.assertIsNone(ip.orig_act_cost_cb(g, fa))
        ip.effect(g, frame(g, vg), {"action": 184, "amount": 1, "target": 0x210000})
        self.assertEqual(ip.orig_act_cost_cb(g, fa), 1, "its original ACT costs CB 1 this turn")
        self.assertIsNone(ip.orig_act_cost_cb(g, frame(g, vg)), "an AUTO keeps its cost")
        other = ip.Frame(act, 0, vg, g.inst[vg].cid + 1, "act")
        self.assertIsNone(ip.orig_act_cost_cb(g, other), "not the card's own row (0x140118e30)")

    @covers(("action", 184))
    def test_action_184_paid_as_cb_end_to_end(self):
        """D-LBT03/022 Phyllis's own ACT costs [SB 2]; with status 91 its cost is paid as CB 1 (part 0) and nothing else"""
        from vgsim.tests.test_interp import settle
        from vgsim.tests.test_rules import take
        g = game(V)
        main_of(g, 0)
        phyl = take(g, 0, 3421)
        g.move(phyl, "circle", "FL")
        for u in [x for x in g.p[0].deck if g.card(x).is_unit][:2]:
            g.move(u, "soul")
        for u in list(g.p[0].deck)[:2]:
            g.move(u, "damage")
            g.inst[u].face_down = False
        g.add_status(phyl, ("orig_act_cost_cb", 1), g.turn)
        soul0, up0 = len(g.p[0].soul), sum(1 for u in g.p[0].damage if not g.inst[u].face_down)
        g._run()
        mv = ("act", phyl, g.inst[phyl].cid, 0)
        self.assertIn(mv, g.legal_moves())
        g.apply(mv)
        settle(g)
        self.assertEqual(len(g.p[0].soul), soul0, "no Soul Blast (the printed SB 2 is replaced)")
        self.assertEqual(sum(1 for u in g.p[0].damage if not g.inst[u].face_down), up0 - 1, "CB 1 paid instead")

    def test_registry_knows_the_g_pieces(self):
        """the codes inventory called missing although vgsim plays them"""
        for tab, code in ((ip.CONDITIONS, 1555), (ip.CONDITIONS, 1096), (ip.ACTIONS, 975), (ip.ACTIONS, 184), (ip.ZONE_HI, 0x8C),
                          (ip.FILTERS, 919), (cv.KEYWORD, 146)):
            self.assertIn(code, tab)
        for ev in (1976, 1967, 1005, 226):
            self.assertIn(ev, ip.EVENTS)


if __name__ == "__main__":
    unittest.main()
