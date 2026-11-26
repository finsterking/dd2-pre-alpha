"""2026-11-19 gc1.c action 918 in a CONT (builders' P1 / 11: the Super's 912 in a CONT): power (amount & 0xFF = 1) of amount2
per `per` (amount bits 8-15) cards the effect's own condition selector finds, re-counted every CONT pass.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_cont_per_zone_20261119
"""
import unittest
from unittest import mock

from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability, step

FAKE_IDX = 991
Z_YOUR_BIND = 0x90001     # your bind zone (zone high 9, low 1 = yours)


def _grant(g, i, holder, eff):
    fake = ability(FAKE_IDX, 1, steps=[step(effects=[(918, 0x210000, 0, 0)])])
    fake.st[0]["effects"][0].update(eff)
    real = g.ability_of
    g.p[i].granted.append((g.inst[holder].cid, FAKE_IDX, -1, holder))
    g._cc = None
    return mock.patch.object(g, "ability_of", side_effect=lambda c, x: fake if x == FAKE_IDX else real(c, x))


class ContPerZone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("action", 918))
    def test_power_per_two_bind_cards(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        vg = g.vg(0)
        base = g.power(vg, battle_bonus=False)
        with mock.patch.object(ip, "g_test", return_value=True), \
                _grant(g, 0, vg, {"amount": 0x201, "amount2": 5000, "cond_zone": Z_YOUR_BIND}):
            self.assertEqual(g.power(vg, battle_bonus=False), base)          # no bind card
            for u in g.p[0].hand[:3]:
                g.move(u, "bind")
            g._cc = None
            self.assertEqual(g.power(vg, battle_bonus=False), base + 5000)   # 3 cards / 2 = 1 x 5000
            g.move(g.p[0].hand[0], "bind")
            g._cc = None
            self.assertEqual(g.power(vg, battle_bonus=False), base + 10000)  # 4 cards / 2 = 2 x 5000 (re-counted)


if __name__ == "__main__":
    unittest.main()
