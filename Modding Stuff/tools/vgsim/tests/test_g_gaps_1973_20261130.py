"""g-gaps-5 2026-11-30: gc1.c action 1973 / status 624 (G test): a {Hand} CONT "may be discarded as grade N for the Stride cost
of a G unit with name part V" (G-THD01/018, G-THD02/018 Hanamaru 531, G-CB06/027 Star-vader 217, 029 Deletor 406).
interp.stride_grade: N only while the striding G unit (f.holder) is in STRIDE_AS_GUNITS[V]; no pair = any G unit (as 206).

    cd "Modding Stuff/tools"
    VGSIM_G_TEST=1 python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_1973_20261130
"""
import copy
import os
import types
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
from vgsim import carddb as cdb, interp as ip    # noqa: E402
from vgsim.tests import test_interp as ti        # noqa: E402


class StrideAsNamedG(unittest.TestCase):
    def test_1973(self):
        ti.DB = cdb.load_db()
        g = ti.game(ti.V)
        g0 = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 0)
        gids = [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G][:2]
        u = ti.take(g, 0, g0)
        g.move(u, "hand")
        hanamaru, other = ti.take(g, 0, gids[0]), ti.take(g, 0, gids[1])
        eff = {"action": 1973, "target": 0x230000, "amount": 3, "replace": 2, "replace_value": 531}
        fake = copy.copy(g.card(u))
        fake.abilities = [types.SimpleNamespace(kind=1, st=[{"conditions": [], "effects": [eff]}])]
        orig_card = g.card
        g.card = lambda x: fake if x == u else orig_card(x)
        g._zone_ok = lambda ab, x: True
        g._gates_ok = lambda ab, o, x: True
        saved = ip.STRIDE_AS_GUNITS
        ip.STRIDE_AS_GUNITS = {531: {g.inst[hanamaru].cid}}
        try:
            f = types.SimpleNamespace(kind="stride", holder=hanamaru)
            self.assertEqual(ip.stride_grade(g, u, f), 3, "a Hanamaru G unit's Stride: grade 3")
            f.holder = other
            self.assertEqual(ip.stride_grade(g, u, f), 0, "another G unit: its own grade")
            eff["replace"] = 0
            self.assertEqual(ip.stride_grade(g, u, f), 3, "no pair: any G unit (as 206)")
            eff["replace"] = 2
            self.assertEqual(ip.stride_grade(g, u, types.SimpleNamespace(kind="ride", holder=hanamaru)), 0, "not a Stride cost")
        finally:
            ip.STRIDE_AS_GUNITS = saved


if __name__ == "__main__":
    unittest.main()
