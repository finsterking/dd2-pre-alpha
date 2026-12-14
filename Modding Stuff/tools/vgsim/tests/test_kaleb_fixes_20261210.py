"""2026-12-10 evening: fixes after the user's first game with Kaleb's GS-TD01 on I: ("cards are not working right").

- Forerunner: the ride code fires event 330 only for the same PRINTED clan (0x14033B0C0); kaleb_clan.c's mid hook also
  counts two <<Tetsugai>> cards (vgsim: engine.py KALEB_FORERUNNER_MARK). In game: Ino (Nova Grappler) rode the starter
  Sora (Gold Paladin) and nothing was called.
- Every parked paragraph encoded: "Sora" = name part 567; kaleb_clan.c number 2794 (2000 x different printed clans among
  your <<Tetsugai>> units), condition / action 2793 (soul log, event 427), filter 932 (the lowest power); 018 Triple Drive.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_fixes_20261210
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


def _resolve(g, uid, index, pick=None):
    cid = g.inst[uid].cid
    g.standby.append({"player": g.inst[uid].owner, "holder": uid, "ab": g.db[cid].abilities[index], "cid": cid, "ctx": {}})
    ti.settle(g, pick)


def _gzone(g, code, n=1, face_down=False):
    for _ in range(n):
        u = g._new(BY[code].id, 0)
        g.p[0].gzone.append(u)
        g.inst[u].zone, g.inst[u].face_down = "gzone", face_down


def _top(g, i, code):
    u = take(g, i, BY[code].id)
    g.move(u, "deck")
    g.p[i].deck.remove(u)
    g.p[i].deck.append(u)                                         # the top = the end of the list (engine: deck.pop())
    return u


def _opp_rg(g, code, pos):
    return ti.put(g, 1, BY[code].id, pos)


class Fixes(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def _forerunner(self, rider_id):
        g = _game()
        sora = ti.set_vg(g, 0, BY["GS-TD01/004"].id)        # Dreaming Prince, Sora: Gold Paladin + Tetsugai, Forerunner
        g.ride_effect(take(g, 0, rider_id), 0)
        ti.settle(g)
        return g.zone_of(sora)

    def test_forerunner_tetsugai_of_another_printed_clan(self):
        self.assertEqual(self._forerunner(BY["GS-TD01/010"].id), "circle",
                         "Ino (Nova Grappler + Tetsugai) rides Sora: Forerunner calls Sora")

    def test_forerunner_same_printed_clan_still_works(self):
        self.assertEqual(self._forerunner(BY["GS-TD01/003"].id), "circle", "Young Impatient Prince, Sora (Gold Paladin)")

    def test_forerunner_not_for_a_retail_card_of_another_clan(self):
        nova = next(c.id for c in sorted(DB["cards"].values(), key=lambda c: c.id)
                    if c.id < 20000 and c.clan == 13 and c.grade == 1 and c.type == cdb.T_UNIT)
        self.assertEqual(self._forerunner(nova), "soul", "a retail Nova Grappler is not Tetsugai")

    # ---- "Sora" name part 567 ----
    def test_002_cont_sora_vanguard_plus_2000_else_minus_1000(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)
        rp = ti.put(g, 0, BY["GS-TD01/002"].id, "FL")
        g._cc = None
        self.assertEqual(g.power(rp), 11000, "a Sora vanguard: +2000")
        g2 = _game()
        ti.set_vg(g2, 0, BY["GS-TD01/008"].id)
        rp2 = ti.put(g2, 0, BY["GS-TD01/002"].id, "FL")
        g2._cc = None
        self.assertEqual(g2.power(rp2), 8000, "no Sora vanguard: -1000")

    def test_008_cont_sora_rear_guard(self):
        g = _game()
        yuma = ti.set_vg(g, 0, BY["GS-TD01/008"].id)
        g._cc = None
        base = g.power(yuma)
        ti.put(g, 0, BY["GS-TD01/003"].id, "BL")
        g._cc = None
        self.assertEqual(g.power(yuma), base + 2000)

    def test_006_vc_counts_different_sora_names_in_soul(self):
        g = _game()
        kiki = ti.set_vg(g, 0, BY["GS-TD01/006"].id)
        for code in ("GS-TD01/001", "GS-TD01/002", "GS-TD01/003", "GS-TD01/003"):
            ti.to(g, 0, BY[code].id, "soul")
        _top(g, 0, "GS-TD01/010")                                # the Soul Charge is not a Sora
        ti.damage(g, 0, 2)
        ti.to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        self.assertEqual(g.power(kiki), 11000 + 3 * 3000, "VC: 3 different Sora names x 3000")
        self.assertEqual(g.crit(kiki), 2, "three or more: critical +1")

    def test_006_rc_two_names(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/005"].id)
        kiki = ti.put(g, 0, BY["GS-TD01/006"].id, "FL")
        for code in ("GS-TD01/001", "GS-TD01/004"):
            ti.to(g, 0, BY[code].id, "soul")
        _top(g, 0, "GS-TD01/010")
        ti.damage(g, 0, 2)
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        self.assertEqual(g.power(kiki), 11000 + 2 * 2000, "RC: 2 names x 2000")
        self.assertEqual(g.crit(kiki), 1)

    def test_011_guard_soul_charges_a_sora(self):
        for code, plus in (("GS-TD01/002", 5000), ("GS-TD01/008", 0)):
            g = _game()
            enma = ti.put(g, 0, BY["GS-TD01/011"].id, "FL")
            g.move(enma, "gc")
            _top(g, 0, code)
            _resolve(g, enma, 1)
            self.assertEqual(g.shield(enma) - BY["GS-TD01/011"].shield, plus, code)

    # ---- existing rows (H) ----
    def test_004_act_plus_per_unit_then_drop_to_soul(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)
        sora = ti.put(g, 0, BY["GS-TD01/004"].id, "BL")
        for pos in ("FL", "FR", "BR"):
            ti.put(g, 0, BY["GS-TD01/010"].id, pos)
        drop = ti.to(g, 0, BY["GS-TD01/009"].id, "drop")
        _resolve(g, sora, 2)
        self.assertEqual(g.zone_of(sora), "soul", "cost")
        self.assertEqual(g.zone_of(drop), "soul", "4 units = +4000: a Tetsugai from the drop into the soul")

    def test_005_attack_plus_2000_per_extra_rear_guard(self):
        g = _game()
        arms = ti.set_vg(g, 0, BY["GS-TD01/005"].id)
        for pos in ("FL", "BL", "BR"):
            ti.put(g, 0, BY["GS-TD01/010"].id, pos)
        _opp_rg(g, "GS-TD02/011", "FL")
        _gzone(g, "GS-TD01/017")
        ti.to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        self.assertEqual(g.power(arms), 11000 + 2 * 2000, "3 against 1: +4000")

    def test_007_cont_and_placed(self):
        g = _game()
        nina = ti.put(g, 0, BY["GS-TD01/007"].id, "FL")
        _opp_rg(g, "GS-TD02/011", "FL")
        g._cc = None
        self.assertEqual(g.power(nina), 12000, "opponent has one rear-guard: +3000")
        _opp_rg(g, "GS-TD02/011", "FR")
        g._cc = None
        self.assertEqual(g.power(nina), 9000)
        g = _game()
        ti.damage(g, 0, 2)
        hand = len(g.p[0].hand)
        g.ride_effect(take(g, 0, BY["GS-TD01/007"].id), 0)
        ti.settle(g)
        self.assertEqual(len(g.p[0].hand), hand + 1, "no rear-guard retired (the opponent has none): draw")

    def test_008_not_hit_retire_this_counter_charge(self):
        g = _game()
        ti.set_vg(g, 1, BY["GS-TD01/005"].id)                    # 11000 vanguard: Yuma's 9000 cannot hit
        ti.set_vg(g, 0, BY["GS-TD01/005"].id)
        yuma = ti.put(g, 0, BY["GS-TD01/008"].id, "FL")
        ti.damage(g, 0, 3, face_down=True)
        _gzone(g, "GS-TD01/017")
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        ti.finish_battle(g)
        ti.settle(g)
        self.assertEqual(g.zone_of(yuma), "drop", "retired as the cost")
        self.assertEqual(sum(1 for d in g.p[0].damage if g.inst[d].face_down), 2, "CC1")

    def test_009_end_of_battle_into_soul_plus_3000(self):
        g = _game()
        vc = ti.set_vg(g, 0, BY["GS-TD01/005"].id)
        hinata = ti.put(g, 0, BY["GS-TD01/009"].id, "FL")
        _gzone(g, "GS-TD01/017")
        ti.to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        ti.finish_battle(g)
        ti.settle(g)
        self.assertEqual(g.zone_of(hinata), "soul")
        self.assertEqual(g.power(vc), 11000 + 3000)

    def test_019_opponent_retires_one(self):
        g = _game()
        ti.to(g, 0, BY["GS-TD01/010"].id, "soul")
        yoshi = g._new(BY["GS-TD01/019"].id, 0)
        g.p[0].gzone.append(yoshi)
        g.inst[yoshi].zone = "gzone"
        g.move(yoshi, "gc")
        rg = _opp_rg(g, "GS-TD02/011", "FL")
        _resolve(g, yoshi, 1)
        self.assertEqual(g.zone_of(rg), "drop")

    def test_td02_003_retires_the_lowest_power(self):
        g = _game()
        rose = ti.put(g, 0, BY["GS-TD02/003"].id, "FL")
        low = _opp_rg(g, "GS-TD02/012", "FL")                     # 5000
        high = _opp_rg(g, "GS-TD02/008", "FR")                    # 9000
        _resolve(g, rose, 0)
        self.assertEqual(g.zone_of(low), "drop")
        self.assertEqual(g.zone_of(high), "circle")

    # ---- engine pieces ----
    def test_001_number_counts_different_printed_tetsugai_clans(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/001"].id)                     # Gold Paladin
        for code, pos in (("GS-TD01/010", "FL"), ("GS-TD01/008", "BL"), ("GS-TD01/007", "FR"), ("GS-TD02/011", "BR")):
            ti.put(g, 0, BY[code].id, pos)                         # Nova, Nova, Kagero, a TD02 card (not Tetsugai)
        self.assertEqual(g.kaleb_tetsugai_clans(0), 3)

    def test_017_two_cards_of_different_clans_draw(self):
        for codes, drew in ((("GS-TD01/010", "GS-TD01/005"), True), (("GS-TD01/010", "GS-TD01/008"), False)):
            g = _game()
            ryuma = g._new(BY["GS-TD01/017"].id, 0)
            g.move(ryuma, "circle", "VC")
            _gzone(g, "GS-TD01/019", face_down=True)
            ti.damage(g, 0, 2)
            for code in reversed(codes):
                _top(g, 0, code)
            hand = len(g.p[0].hand)
            _resolve(g, ryuma, 1, pick=lambda g_, kind, moves: next(
                (m for m in moves if m[0] == "pick" and g_.inst[m[1]].cid in {BY[c].id for c in codes}), None)
                if kind == "ab_select" else None)
            self.assertEqual(len(g.p[0].hand) - hand, 1 if drew else 0, codes)

    def test_018_td01_act_gives_the_vanguard_triple_drive(self):
        g = _game()
        vc = ti.set_vg(g, 0, BY["GS-TD01/001"].id)
        kirin = ti.put(g, 0, BY["GS-TD01/018"].id, "FL")
        _gzone(g, "GS-TD01/019", face_down=True)
        ti.damage(g, 0, 2)
        _resolve(g, kirin, 1)
        self.assertEqual(g.drive(vc), 3, "Triple Drive")
        self.assertEqual(g.power(vc), 11000 + 5000)

    def test_018_td02_grants_the_stand_and_triple_drive(self):
        g = _game()
        vc = ti.set_vg(g, 0, BY["GS-TD02/001"].id)
        singh = ti.put(g, 0, BY["GS-TD02/018"].id, "FL")
        _gzone(g, "GS-TD02/019", face_down=True)
        ti.damage(g, 0, 2)
        _resolve(g, singh, 1)
        self.assertEqual(g.drive(vc), 3, "Triple Drive")
        self.assertTrue(any(cid == BY["GS-TD02/018"].id and idx == 4 for cid, idx, _u in g.inst[singh].granted), "row #4 granted")


if __name__ == "__main__":
    unittest.main()
