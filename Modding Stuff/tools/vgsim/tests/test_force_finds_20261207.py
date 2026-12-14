"""2026-12-07 G-wide `vgsim force` (user: "keep improving vgsim ... then scan all the g sets"): G-FC02/010 Holy Seraph, Nociel #1
"started, not finished": its cost [Choose two of your rear-guards, and put them into your damage zone face up] is cost type 15
on zone 0x30001, and vgsim's cost type 15 always took HAND cards (two hand cards into the damage zone: 6 damage, lost). The exe
follows the cost's zone (retail D-BT02/101 uses type 15 on zone 0x21 = this unit), so the game pays with two rear-guards.
why missed: cost type 15 was mirrored from the Angel Feather hand rows only (zone 0x40001), never against another zone.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_force_finds_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_fc02"

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

BY, DB = {}, {}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})


class CostType15(unittest.TestCase):
    def setUp(self):
        self.g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(self.g, 0)
        g = self.g
        self.rgs = [u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT][:2]
        for u, pos in zip(self.rgs, ("FL", "FR")):
            g.move(u, "circle", pos)

    def cands(self, zone, holder=None):
        g = self.g
        h = holder if holder is not None else g.vg(0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, h, g.inst[h].cid, "auto")   # any row: the cost entry is what counts
        got, n = ip.cost_cands(g, f, {"cost": 0x2000F, "zone": zone})
        return set(got or []), n

    def test_rear_guards(self):
        """G-FC02/010 #1 / BT09/005: zone 0x30001"""
        got, n = self.cands(0x30001)
        self.assertEqual((got, n), (set(self.rgs), 2), "your rear-guards, not the hand")
        self.assertFalse(got & set(self.g.p[0].hand))

    def test_hand_rows_unchanged(self):
        got, _n = self.cands(0x40001)
        self.assertEqual(got, set(self.g.p[0].hand), "Angel Feather rows (zone 0x40001): the hand")

    def test_this_unit(self):
        """retail D-BT02/101: zone 0x21 = this unit"""
        got, _n = self.cands(0x210000, holder=self.rgs[0])
        self.assertEqual(got, {self.rgs[0]})

    @ti.covers(("condition", 1096))
    def test_condition_1096_is_read(self):
        """force: G-BT14/001 Neon Gyze #3 'did not start' with 'NOT IMPLEMENTED: condition 1096' (the Gyze gate was read only
        by the Stride offer); now interp.condition reads Engine.gyze_ready"""
        g = self.g
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        stubs = []
        orig = g.log
        g.log = lambda *a, **k: (stubs.append(a[0]) if a and "NOT IMPLEMENTED" in str(a[0]) else None, orig(*a, **k))[1]
        try:
            self.assertFalse(ip.condition(g, f, {"kind": 1096}, owner=0, holder=g.vg(0)), "no Zeroth Dragons bound: not ready")
        finally:
            g.log = orig
        self.assertEqual(stubs, [], "condition 1096 is implemented")

    def test_greedy_attack_with_chosen_rcs(self):
        """G hunt 2026-12-07: 11 crashes in gen_vintage_g_bt09_v12_* ('too many values to unpack (expected 4, got 5)'): action
        254 (status 128) attacks carry the chosen RCs as a 5th field (Engine attack moves), GreedyPlayer unpacked four"""
        from vgsim.players import GreedyPlayer
        g = self.g
        m5 = ("attack", "VC", "VC", False, ("FL",))
        self.assertEqual(GreedyPlayer(0)._attack(g, 0, [m5, ("end",)], None), m5)

    def test_cont_cannot_be_hit(self):
        """G hunt 2026-12-07: 'cont action 13' skipped 854 times. Action 13 -> status 7 CannotHit in a CONT (retail D-BT09/037
        Green-scaled Flame Knight, front-row RC: if your vanguard was not attacked this turn, all of your rear-guards cannot be
        hit): vgsim applied 13 as an effect only"""
        g = self.g
        knight = next((c.id for c in DB["cards"].values() if c.code.upper() == "D-BT09/037"), None)
        if knight is None:
            self.skipTest("D-BT09/037 not in the pool")
        from vgsim.tests.test_rules import take
        k = take(g, 0, knight)
        g.move(k, "circle", "BL")
        g._cc = None
        self.assertFalse(g.flag(self.rgs[0], "cant_be_hit"), "back row: the CONT is off")
        g.move(k, "circle", "BC")
        g.move(self.rgs[1], "drop")
        g.p[0].circles["FR"] = None
        g.move(k, "circle", "FR")
        g._cc = None
        self.assertTrue(g.flag(self.rgs[0], "cant_be_hit"), "front-row knight: your rear-guards cannot be hit")

    def test_nociel_row(self):
        if "G-FC02/010" not in BY:
            self.skipTest("vintage_g_fc02 not in the card cache")
        e = BY["G-FC02/010"].abilities[1].st[0]["costs"][0]
        self.assertEqual((e["cost"] & 0xFFFF, e["zone"]), (15, 0x30001))


if __name__ == "__main__":
    unittest.main()
