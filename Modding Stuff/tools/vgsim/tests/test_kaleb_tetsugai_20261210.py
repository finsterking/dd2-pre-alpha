"""2026-12-10 Kaleb's Customs (private DLC on the tester pack): GS-TD01 cards keep their official clan and are ALSO
<<Tetsugai>> (clan 28) in every zone: engine kaleb_clan.c hooks card_clan_list 0x140126490 (the printed clan + one 2nd
entry, the slot a status-209 "is also a <<clan>>" uses), which every clan filter / select check / same-clan qualifier reads.
vgsim: engine.py extra_clans (KALEB_TD01, game_features.KALEB_CLAN_MARK).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_tetsugai_20261210
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "kaleb_gstd01,kaleb_gstd02"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}
TETSUGAI, GOLD_PALADIN, NOVA = 28, 6, 13


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})
    if "GS-TD01/004" not in BY or "GS-TD02/004" not in BY:
        raise unittest.SkipTest("output/test_mods/kaleb_gstd01 / kaleb_gstd02 not in the card cache")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


class Tetsugai(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def test_td01_is_also_tetsugai_in_every_zone(self):
        g = _game()
        sora = take(g, 0, BY["GS-TD01/004"].id)            # Dreaming Prince, Sora: Gold Paladin + Tetsugai
        for zone in ("deck", "drop", "soul"):
            g.move(sora, zone)
            g._cc = None
            self.assertEqual(g.extra_clans(sora), (TETSUGAI,), zone)
            self.assertTrue(ip.filter_ok(g, sora, 16, TETSUGAI), f"<<Tetsugai>> filter in the {zone}")
            self.assertTrue(ip.filter_ok(g, sora, 16, GOLD_PALADIN), f"<<Gold Paladin>> filter in the {zone}")
        g.move(sora, "circle", "RL")
        g._cc = None
        self.assertTrue(ip.filter_ok(g, sora, 16, TETSUGAI), "<<Tetsugai>> filter on RC")
        self.assertFalse(ip.filter_ok(g, sora, 16, NOVA), "not Nova Grappler")

    def test_td02_and_retail_cards_are_not_tetsugai(self):
        g = _game()
        td02 = take(g, 0, BY["GS-TD02/004"].id)             # a Nova Grappler-only deck
        self.assertEqual(g.extra_clans(td02), ())
        self.assertFalse(ip.filter_ok(g, td02, 16, TETSUGAI))
        gp = next(c.id for c in DB["cards"].values() if c.clan == GOLD_PALADIN and c.type == cdb.T_UNIT
                  and not c.code.upper().startswith("GS-"))
        u = take(g, 0, gp)
        self.assertFalse(ip.filter_ok(g, u, 16, TETSUGAI), "a retail Gold Paladin is not Tetsugai")

    def test_filter_931_not_printed_clan(self):
        g = _game()
        arms = take(g, 0, BY["GS-TD01/005"].id)             # Tetsuga Royal Arms: Kagero (8) + Tetsugai
        ino = take(g, 0, BY["GS-TD01/010"].id)              # Support Blade, Ino: Nova Grappler (13) + Tetsugai
        self.assertFalse(ip.filter_ok(g, arms, 931, 8), "Kagero is not 'a different clan than' Kagero")
        self.assertTrue(ip.filter_ok(g, ino, 931, 8), "Nova Grappler is a different clan than Kagero")
        self.assertTrue(ip.filter_ok(g, arms, 931, TETSUGAI), "931 reads the printed clan, never Tetsugai")
        self.assertTrue(ip.filter_ok(g, arms, 931, 8, record=True) is False, "trigger filters read it the same way")

    def _resolve(self, g, uid, index):
        cid = g.inst[uid].cid
        g.standby.append({"player": 0, "holder": uid, "ab": g.db[cid].abilities[index], "cid": cid, "ctx": {}})
        ti.settle(g)

    def test_010_ino_per_other_unit_of_another_clan(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)              # The Unprepared Prince, Sora: Gold Paladin
        ti.put(g, 0, BY["GS-TD01/005"].id, "FL")           # Tetsuga Royal Arms: Kagero
        ti.put(g, 0, BY["GS-TD01/008"].id, "FR")           # Royal Instructor, Yuma: Nova Grappler (same as Ino)
        ino = ti.put(g, 0, BY["GS-TD01/010"].id, "BL")     # Support Blade, Ino: Nova Grappler
        ti.damage(g, 0, 2)
        g.inst[ino].rested = True
        g._cc = None
        before = g.power(ino)
        self._resolve(g, ino, 0)
        self.assertFalse(g.inst[ino].rested, "{STAND} this unit")
        self.assertEqual(g.power(ino) - before, 2000, "Sora (GP) + Arms (Kagero) count; Yuma (Nova Grappler) does not")

    def test_005_arms_vanguard_of_another_clan(self):
        for vg_code, gain in (("GS-TD01/001", 5000), ("GS-TD01/007", 0)):   # Sora (GP) / Blazing Blade, Nina (Kagero)
            g = _game()
            ti.main_of(g, 0)
            ti.set_vg(g, 0, BY[vg_code].id)
            arms = ti.put(g, 0, BY["GS-TD01/005"].id, "FL")
            ti.damage(g, 0, 2)
            g._cc = None
            before = g.power(arms)
            self._resolve(g, arms, 1)
            self.assertEqual(g.power(arms) - before, gain, f"vanguard {vg_code}")

    def _queued(self, g, code, index):
        return [s for s in ti.fired(g, code) if s["ab"].index == index]

    def test_005_triggers_when_called_or_ridden(self):
        g = _game()
        g.call(take(g, 0, BY["GS-TD01/005"].id), "FL")
        self.assertTrue(self._queued(g, "GS-TD01/005", 1), "placed on RC")
        g.standby.clear()
        g.ride_effect(take(g, 0, BY["GS-TD01/005"].id), 0)   # the game's ride (event 1); set_vg only moves the card
        self.assertTrue(self._queued(g, "GS-TD01/005", 1), "placed on VC")

    def test_005_does_nothing_in_the_opponents_turn(self):
        g = _game()
        ti.main_of(g, 1)
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)
        arms = ti.put(g, 0, BY["GS-TD01/005"].id, "FL")
        ti.damage(g, 0, 2)
        g._cc = None
        before = g.power(arms)
        self._resolve(g, arms, 1)
        self.assertEqual(g.power(arms) - before, 0)
        self.assertEqual(len([d for d in g.p[0].damage if not g.inst[d].face_down]), 2, "no CB paid")

    def test_010_triggers_from_the_back_row_after_the_vanguard_attacked(self):
        for pos, want in (("BL", True), ("FL", False)):
            g = _game()
            ti.set_vg(g, 0, BY["GS-TD01/001"].id)
            ti.put(g, 0, BY["GS-TD01/010"].id, pos)
            g.fire(129, g.vg(0), player=0)
            self.assertEqual(bool(self._queued(g, "GS-TD01/010", 0)), want, pos)

    def test_003_attacks_gets_2000_then_goes_to_soul(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)               # a Tetsugai vanguard
        sora = ti.put(g, 0, BY["GS-TD01/003"].id, "FL")
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        self.assertEqual(g.power(sora, battle_bonus=False), 7000 + 2000)
        ti.finish_battle(g)
        self.assertEqual(g.zone_of(sora), "soul")

    def test_003_placed_on_vc_calls_as_rest(self):
        g = _game()
        for end in (0, len(g.p[0].deck)):                   # a grade 2 Tetsugai at both ends: "top 4" whichever end it is
            u = g._new(BY["GS-TD01/008"].id, 0)
            g.p[0].deck.insert(end, u)
            g.inst[u].zone = "deck"
        sora = ti.set_vg(g, 0, BY["GS-TD01/003"].id)
        self._resolve(g, sora, 0)
        called = [u for u in g.units(0) if g.pos_of(u) != "VC" and g.inst[u].cid == BY["GS-TD01/008"].id]
        self.assertEqual(len(called), 1)
        self.assertTrue(g.inst[called[0]].rested, "called as REST")

    def test_without_the_engine_piece_nothing_changes(self):
        self._t.stop()
        with mock.patch.object(ip, "g_test", return_value=False), mock.patch.dict(os.environ, {"VGSIM_POOL": ""}):
            os.environ.pop("VGSIM_ENGINE_DLL", None)
            g = _game()
            sora = take(g, 0, BY["GS-TD01/004"].id)
            self.assertEqual(g.extra_clans(sora), (), "no kaleb_clan.c: the card is only its printed clan")
        self._t.start()


if __name__ == "__main__":
    unittest.main()
