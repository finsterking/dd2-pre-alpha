"""2026-11-20 tester reports (the G test engine / add-on missed both; vgsim already modelled the rule, these pin it):

1. A heart card keeps only its power and card name (CR 6.5.2.2.2-6.5.2.2.3): its CONT and ACT rows do not apply. G-TD02/002 Blue
   Sky Knight, Altmile #0 ({CONT}{VC} GB2: your front row units get +5000 during your turn) gave +5000 from under a G unit in
   game. Engine fix: gunits.c gates FightTableAbility vf15 (cont_zone_check 0x1400b03f0) for kind 1 / 3 rows of a 0x8000 card.
   AUTO rows still hear event 186 from a heart (the Legion heart row, Chronojet DZ-BT06/FFR17#1).
2. <<Cray Elemental>> cards (own clan 1) belong to every clan (CR 2.2.4) in One Clan decks: clanfmt.c cf_card_mask.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_heart_rows_20261120
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

ALTMILE = 31022        # G-TD02/002 Blue Sky Knight, Altmile (Royal Paladin G3)
CHRONOJET = 31002      # G-TD01/002 Chronojet Dragon: #1 [AUTO](VC) when your G unit strides
ATMOS = 31143         # G-BT01/043 Miracle Element, Atmos (Cray Elemental, clan 1)


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if ALTMILE not in ti.DB["cards"] or ti.DB["cards"][ALTMILE].code != "G-TD02/002":
        raise unittest.SkipTest("vintage_g_td01_td03 not in the card cache")


class HeartRows(unittest.TestCase):
    def setUp(self):
        self._gt = mock.patch.object(ip, "g_test", return_value=True)
        self._gt.start()

    def tearDown(self):
        self._gt.stop()

    def _board(self):
        """Altmile on VC, a unit on FL, GB2 (two face-up G units in the G zone), your turn; one G unit left to Stride"""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        alt = ti.set_vg(g, 0, ALTMILE)
        fl = next(u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT and g.card(u).grade <= 2)
        g.move(fl, "circle", "FL")
        gcid = next(c for c, card in ti.DB["cards"].items() if card.type == cdb.T_G)
        gunits = [g._new(gcid, 0) for _ in range(3)]
        for u in gunits:
            g.move(u, "gzone")
            g.inst[u].face_down = u != gunits[-1]
        for u in gunits[:2]:
            g.inst[u].face_down = False
        g._cc = None
        return g, alt, fl, gunits[-1]

    def test_altmile_cont_off_as_heart(self):
        g, alt, fl, gunit = self._board()
        self.assertGreaterEqual(g.generation_break(0), 2)
        on_vc = g.power(fl)
        self.assertEqual(on_vc, g.card(fl).power + 5000)               # control: on VC the CONT applies
        g.stride(0, gunit)
        g._cc = None
        self.assertEqual(g.zone_of(alt), "heart")
        self.assertEqual(g.power(fl), g.card(fl).power)                 # as a heart it gives nothing

    def test_heart_has_no_act_moves(self):
        g, alt, fl, gunit = self._board()
        g.stride(0, gunit)
        self.assertFalse([m for m in g._act_moves(0) if m[1] == alt])   # a heart's ACTs are never offered

    def test_chronojet_heart_auto_still_fires(self):
        """a Chronojet-style "when your G unit strides" AUTO on the heart still triggers (CR 11.9.6.1.5 kind)"""
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        ti.set_vg(g, 0, CHRONOJET)
        gunit = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        g.standby.clear()
        g.stride(0, gunit)
        self.assertIn((CHRONOJET, 1), [(x["cid"], x["ab"].index) for x in g.standby])

    def test_legion_heart_row_948_off(self):
        """the hidden Legion heart row (g_grants.legion_heart_row: event 186 -> action 1948) does NOT trigger on the heart leader
        since gunits.c gu_heart_row_off (2026-11-22 stopgap: the game's select could not pick a heart); with the stopgap off it does.
        Modelled engine = 1.8.43 (no card-list hook); with the hook a human's 1948 row works: test_heart_pick_list_20261204."""
        import copy
        from vgsim.tests.test_stride_legion_20261119 import StrideOntoLegion
        has948 = lambda ab: any(e.get("action") == 1948 for st in ab.st for e in st["effects"])
        g, leader, mate, gunit = StrideOntoLegion._board(None)
        card = g.card(leader)
        row = copy.deepcopy(ti.DB["cards"][CHRONOJET].abilities[1])   # the row's base: Chronojet's "when your G unit strides"
        row.st[0]["effects"][0]["action"] = 1948                       # (g_grants.LEGION_HEART_ROW from DZ-BT06/FFR17#1)
        row.index = len(card.abilities)
        from vgsim import engine as eng
        with mock.patch.object(card, "abilities", card.abilities + [row]), mock.patch.dict(eng._EVMAP), \
                mock.patch.object(eng.Game, "heart_pick_by_player", return_value=False):   # the 1.8.43 engine
            eng._EVMAP.pop(g.inst[leader].cid, None)                   # the event map is cached per card id
            g.standby.clear()
            g.stride(0, gunit)
            self.assertEqual(g.zone_of(leader), "heart")
            self.assertFalse(any(x["cid"] == g.inst[leader].cid and has948(x["ab"]) for x in g.standby),
                             "the hidden 1948 heart row triggered despite gu_heart_row_off")
            g2, leader2, mate2, gunit2 = StrideOntoLegion._board(None)
            with mock.patch.object(eng, "LEGION_HEART_AUTO_OFF", False):
                g2.standby.clear()
                g2.stride(0, gunit2)
            self.assertTrue(any(x["cid"] == g2.inst[leader2].cid and has948(x["ab"]) for x in g2.standby),
                            "without the stopgap the 1948 heart row triggers on the heart")


class CrayElementalOneClan(unittest.TestCase):
    def test_every_clan(self):
        if ATMOS not in ti.DB["cards"]:
            self.skipTest("vintage_g_bt01 not in the card cache")
        atmos, altmile = ti.DB["cards"][ATMOS], ti.DB["cards"][ALTMILE]
        self.assertEqual(atmos.clan, cdb.CLAN_CRAY_ELEMENTAL)
        self.assertEqual(cdb.one_clan_clans(atmos), cdb.ALL_CLANS)
        self.assertEqual(cdb.one_clan_of([altmile, atmos, atmos]), altmile.clan)   # Royal Paladin + Elementals = one clan
        self.assertEqual(cdb.one_clan_of([atmos]), 2)
        kagero = next(c for c in ti.DB["cards"].values() if c.clan == 8)
        self.assertEqual(cdb.one_clan_of([altmile, kagero, atmos]), 0)              # two clans stay mixed
        self.assertEqual(cdb.one_clan_of([]), 0)

    def test_clan_1_is_only_elementals(self):
        """the engine's rule reads clan 1 only: no retail card carries it"""
        odd = [c.code for c in ti.DB["cards"].values() if c.clan == 1 and "lement" not in c.name]
        self.assertEqual(odd, [])


if __name__ == "__main__":
    unittest.main()
