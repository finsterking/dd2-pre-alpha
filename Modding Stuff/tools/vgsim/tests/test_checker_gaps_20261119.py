"""2026-11-19 c2-checker gaps: zone high 0x25 honours low 0xE (the opponent's attacked units: query zone 30 + the query
player), filter 33 (original name contains part V), action 330 (status 180: attack a vanguard from the back centre).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_checker_gaps_20261119
"""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability, step


class Gaps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def test_attacked_units_low_e(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        vg1 = g.vg(1)
        b = mock.Mock()
        b.target_uids.return_value = [vg1]
        with mock.patch.object(g, "battle", b):
            self.assertEqual(ip.zone_cards(g, 0, 0x25000E), [vg1])     # the attacker's side asks: the opponent's
            self.assertEqual(ip.zone_cards(g, 0, 0x250000), [])
            self.assertEqual(ip.zone_cards(g, 1, 0x250000), [vg1])     # the defender's own

    @ti.covers(("action", 330))
    def test_330_bc_attacks_vanguard(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        bc = ti.put(g, 0, g.inst[g.p[0].hand[0]].cid, "BC")
        fake = ability(992, 1, steps=[step(effects=[(330, 0x210000, 0, 0)])])
        real = g.ability_of
        g.p[0].granted.append((g.inst[bc].cid, 992, -1, bc))
        g._cc = None
        with mock.patch.object(g, "ability_of", side_effect=lambda c, x: fake if x == 992 else real(c, x)):
            self.assertIn("bc_atk_vg", g.cont_flags(bc))


    def test_delayed_row_runs_on_the_status_holder(self):
        """actions 25 / 65 on another card: the row's "this unit" is that card (status 15 / 35 holder)"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        sched = ti.put(g, 0, g.inst[g.p[0].hand[0]].cid, "FL")
        other = ti.put(g, 0, g.inst[g.p[0].hand[0]].cid, "FR")
        row = ability(993, 2, steps=[step(effects=[(22, 0x210000, 0, 0)])])
        real = g.ability_of
        with mock.patch.object(g, "ability_of", side_effect=lambda c, x: row if x == 993 else real(c, x)):
            f = ip.Frame(ability(994, 2), 0, sched, g.inst[sched].cid, "auto")
            f.sel[0] = [other]
            ip.effect(g, f, {"action": 65, "target": 0x1b0000, "amount": 993, "duration": 0})
            dl = g.delayed[-1]
            g.standby.clear()
            g._fire_delayed(dl)
        self.assertEqual([x["holder"] for x in g.standby], [other])


    @ti.covers(("event", 139))
    def test_139_placed_by_an_ability(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        fired = []
        real = g.fire
        g.fire = lambda ev, *a, **k: (fired.append((ev, a[0] if a else None)), real(ev, *a, **k))[1]
        u = g.p[0].hand[0]
        with mock.patch.object(g, "_src", return_value=g.vg(0)):
            g.call(u, "FL")
        v = g.p[0].hand[0]
        with mock.patch.object(g, "_src", return_value=None):
            g.call(v, "FR")
        g.fire = real
        self.assertIn((139, u), fired)
        self.assertNotIn((139, v), fired)


    def test_146_as_cont(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        rg = ti.put(g, 0, g.inst[g.p[0].hand[0]].cid, "FL")
        fake = ability(995, 1, steps=[step(effects=[(146, 0x210000, 0, 0)])])
        real = g.ability_of
        g.p[0].granted.append((g.inst[rg].cid, 995, -1, rg))
        g._cc = None
        with mock.patch.object(g, "ability_of", side_effect=lambda c, x: fake if x == 995 else real(c, x)):
            self.assertIn("no_stand", g.cont_flags(rg))


if __name__ == "__main__":
    unittest.main()
