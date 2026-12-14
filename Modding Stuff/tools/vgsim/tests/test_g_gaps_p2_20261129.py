"""g-gaps P2 (2026-11-30): alternative Stride cost (gc1.c action 1972 -> status 623, engine._alt_stride_row). An offering card's
CONT row (1972 on your player card 0x260001, amount = the row index of a hidden row on the offering card, replace / replace_value =
the G-unit pair) lets your Stride pay that hidden row's step 0 cost 0 instead of the discard (the game's cost-option layout,
interp.run's cost type 18 path). Rows built with rowlab from real rows (Super 5791#1 = a VC CONT with one effect, D-BT01/015#1 =
SB3, D-BT02/005#1 = retire a named rear-guard).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_p2_20261129
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests import rowlab

RESCUE_KW = 56                                   # header keyword 56 (Rescue): G-unit pair = filter 8 value 56


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                       # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def offer(idx, ty=0, val=0, circle=1):
    """the offering card's CONT: 1972 on your player card; circle 1 = VC, 2 = RC"""
    return {"from": "super:5791#1",
            "set": {"circle_count": 1, "circle": circle,
                    **{f"steps[0].effects[0].{k}": v for k, v in dict(action=1972, target="0x260001", amount=idx, amount2=0,
                                                                     replace=ty, replace_value=val, duration=0).items()}}}


def hidden(src, **cost):
    """a hidden helper row (kind 0: never used by itself) whose step 0 cost 0 is the alternative cost"""
    return {"from": src, "set": {"kind": 0, "circle_count": 0, "circle": 0, "steps[0].effects_count": 0,
                                 **{f"steps[0].costs[0].{k}": v for k, v in cost.items()}}}


SB3 = hidden("D-BT01/015#1")                                    # G-BT11/005 shape: SB3 (stand-in for "cards with revelation")
CB1_RESCUE = hidden("D-BT01/015#1", cost="0x10001", filters=1, filter=8, filter_value=RESCUE_KW)   # G-BT13/006: CB1 of a rescue card
RESCUE_ROW = {"from": "BT01/073#0", "set": {"keyword": RESCUE_KW, "circle_count": 1, "circle": 23, "steps[0].effects_count": 0},
              "_note": "a row with header keyword 56 on the G unit (G zone only, no effect): the G unit 'has rescue'"}


def retire_named(cid):                                          # G-EB02/046 / G-BT14/054 shape: retire a named rear-guard
    return hidden("D-BT02/005#1", filter_value=cid)


def _g_unit():
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G and c.reg == cdb.VINTAGE
                and any(a.kind == 8 and a.st and len(a.st[0]["costs"]) == 1 and ip.cost_parts(a.st[0]["costs"][0])[0] == 27
                        for a in c.abilities))


def _unit(pred=lambda c: True, skip=()):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                if c.reg == cdb.VINTAGE and c.is_unit and c.type != cdb.T_G and c.id not in skip and pred(c))


def _board():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    gu = _g_unit()
    z = g._new(gu.id, 0)
    g.p[0].gzone.append(z)
    g.inst[z].zone, g.inst[z].face_down = "gzone", True
    for u in list(g.p[0].hand):                  # no grade-sum-3 discard: one grade 0 card in hand
        g.move(u, "deck_bottom")
    low = ti.to(g, 0, _unit(lambda c: c.grade == 0).id, "hand")
    for _ in range(4):                           # soul for SB3
        g.move(g.p[0].deck[0], "soul")
    ti.damage(g, 0, 3)
    return g, z, gu, low


def _stride(g, z):
    g._do_stride(0, ("stride", z), None)
    ti.settle(g, lambda g_, kind, moves: next((m for m in moves if m == ("option", 1)), None) if kind == "ab_option" else None)


class AltStrideCost(unittest.TestCase):
    def test_sb3_offer_from_vanguard(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        soul = len(g.p[0].soul)
        with mock.patch.object(ip, "g_test", return_value=True), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [offer(1), SB3], keep=False):
            g._cc = None
            self.assertTrue(g.cont_player(0).get("alt_stride"), "the 1972 CONT is active (status 623)")
            _stride(g, z)
            self.assertEqual(g.vg(0), z, "the Stride is paid with the alternative cost")
            self.assertEqual(g.zone_of(vc), "heart")
            self.assertEqual(len(g.p[0].soul), soul - 3, "SB3 paid")
            self.assertIn(low, g.p[0].hand, "nothing discarded")

    def test_no_offer_only_the_discard(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        with mock.patch.object(ip, "g_test", return_value=True), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [SB3], keep=False):          # the hidden row alone: no 1972 CONT
            g._cc = None
            ab = next(a for a in gu.abilities if a.kind == 8)
            self.assertIs(g._alt_stride_row(0, z, ab), ab, "no offer -> the Stride row as printed")
            _stride(g, z)
            self.assertNotEqual(g.vg(0), z, "the discard cannot be paid (grade 0 in hand): no Stride")
            self.assertIn(low, g.p[0].hand)

    def test_g_test_off_no_offer(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        with mock.patch.object(ip, "g_test", return_value=False), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [offer(1), SB3], keep=False):
            g._cc = None
            _stride(g, z)
            self.assertNotEqual(g.vg(0), z, "mainline vgsim: 1972 does nothing")

    def test_retire_named_rear_guard_filter(self):
        g, z, gu, low = _board()
        rg = _unit(lambda c: c.grade == 1)
        blister = ti.put(g, 0, rg.id, "FL")
        rows = [offer(1, 1, gu.id, circle=2), retire_named(rg.id)]                 # pair: filter 1 = the G unit's name
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, rg.id, rows, keep=False):
            g._cc = None
            _stride(g, z)
            self.assertEqual(g.vg(0), z, "Stride paid by retiring the named rear-guard")
            self.assertEqual(g.zone_of(blister), "drop", "the offering rear-guard paid with itself")
            self.assertIn(low, g.p[0].hand)

    def test_retire_filter_mismatch(self):
        g, z, gu, low = _board()
        rg = _unit(lambda c: c.grade == 1)
        blister = ti.put(g, 0, rg.id, "FL")
        rows = [offer(1, 1, rg.id, circle=2), retire_named(rg.id)]                 # pair names another card: no offer
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, rg.id, rows, keep=False):
            g._cc = None
            _stride(g, z)
            self.assertNotEqual(g.vg(0), z, "the G unit fails the pair: only the discard (unpayable)")
            self.assertEqual(g.zone_of(blister), "circle")

    def test_cb1_rescue_card_for_rescue_g_unit(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        dmg = list(g.p[0].damage)
        resc = g.inst[dmg[0]].cid
        with mock.patch.object(ip, "g_test", return_value=True), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [offer(1, 8, RESCUE_KW), CB1_RESCUE], keep=False), \
                rowlab.rows(ti.DB, gu.id, [RESCUE_ROW], keep=True), rowlab.rows(ti.DB, resc, [RESCUE_ROW], keep=True):
            g._cc = None
            _stride(g, z)
            self.assertEqual(g.vg(0), z, "a rescue G unit: Stride paid with CB1 of a rescue card")
            self.assertTrue(g.inst[dmg[0]].face_down, "the rescue card in damage was Counter Blasted")
            self.assertEqual(sum(g.inst[u].face_down for u in dmg), 1, "only one")
            self.assertIn(low, g.p[0].hand)

    def test_cb1_rescue_g_unit_without_rescue(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        resc = g.inst[g.p[0].damage[0]].cid
        with mock.patch.object(ip, "g_test", return_value=True), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [offer(1, 8, RESCUE_KW), CB1_RESCUE], keep=False), \
                rowlab.rows(ti.DB, resc, [RESCUE_ROW], keep=True):
            g._cc = None
            _stride(g, z)
            self.assertNotEqual(g.vg(0), z, "the G unit has no rescue: no offer")

    def test_normal_discard_still_offered(self):
        g, z, gu, low = _board()
        vc = g.vg(0)
        h3 = ti.to(g, 0, _unit(lambda c: c.grade == 3).id, "hand")
        soul = len(g.p[0].soul)
        with mock.patch.object(ip, "g_test", return_value=True), \
                rowlab.rows(ti.DB, g.inst[vc].cid, [offer(1), SB3], keep=False):
            g._cc = None
            g._do_stride(0, ("stride", z), None)
            asked = []
            ti.settle(g, lambda g_, kind, moves: (asked.append(sorted(moves)) or ("option", 0)) if kind == "ab_option" else None)
            self.assertEqual(asked, [[("option", 0), ("option", 1)]], "the Stride asks which cost to pay")
            self.assertEqual(g.vg(0), z)
            self.assertEqual(g.zone_of(h3), "drop", "option 0: the discard")
            self.assertGreaterEqual(len(g.p[0].soul), soul, "no Soul Blast")


if __name__ == "__main__":
    unittest.main()
