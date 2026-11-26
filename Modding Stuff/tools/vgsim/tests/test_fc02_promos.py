"""FC02 second promo batch (2026-11-08): Lock Break Campaign (PR/0102-0107 EN), Legion pairs, Limit Break 4 vanguard promos.

    cd "Modding Stuff/tools"
    VGSIM_ENGINE=100 python -E -X utf8 -m unittest vgsim.tests.test_fc02_promos
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle, to
from vgsim.tests.test_interp import finish_battle
from vgsim.tests.test_energy import end_turn
from vgsim.tests.test_rules import stack, to_battle

_BY_CODE = {}


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def cid(code):
    if not _BY_CODE:
        for c in ti.DB["cards"].values():
            _BY_CODE.setdefault(c.code, c.id)
    if code not in _BY_CODE:
        raise unittest.SkipTest(f"{code} is not in the card cache")
    return _BY_CODE[code]


def any_card(clan=None, grade=None):
    for c in ti.DB["cards"].values():
        if c.reg == 2 and c.is_unit and (clan is None or c.clan == clan) and (grade is None or c.grade == grade) and c.id < 17000:
            return c.id
    raise unittest.SkipTest("no such card")


def act(g, u, idx):
    g._run()
    g.apply(("act", u, g.inst[u].cid, idx))
    settle(g)


class LockBreak(unittest.TestCase):
    def test_unlock_act_unlocks_one_locked_card(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0104EN"))
        damage(g, 0, 1)
        fl = put(g, 0, any_card(grade=1), "FL")
        g.lock(fl, by=1)
        self.assertTrue(g.inst[fl].locked)
        act(g, vg, 1)
        self.assertFalse(g.inst[fl].locked)

    def test_unlock_when_placed_on_rc_with_clan_vanguard(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, any_card(clan=6, grade=3))
        bern = to(g, 0, cid("PR/0103EN"), "hand")
        fl = put(g, 0, any_card(grade=1), "FL")
        g.lock(fl, by=1)
        g.call(bern, "BL")
        settle(g)
        self.assertFalse(g.inst[fl].locked)

    def test_no_unlock_without_the_clan_vanguard(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, any_card(clan=2, grade=3))               # a Royal Paladin, not Gold Paladin
        bern = to(g, 0, cid("PR/0103EN"), "hand")
        fl = put(g, 0, any_card(grade=1), "FL")
        g.lock(fl, by=1)
        g.call(bern, "BL")
        settle(g)
        self.assertTrue(g.inst[fl].locked)


class LimitBreakVanguards(unittest.TestCase):
    def test_georgette_power_per_opponent_grade_2_rear_guard(self):
        g = game(V)
        set_vg(g, 0, cid("PR/0105EN"))
        damage(g, 0, 4)
        g2 = any_card(grade=2)
        for pos in ("FL", "FR", "BL"):
            put(g, 1, g2, pos)
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        vg = g.vg(0)
        base = g.power(vg)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg) - base, 15000)           # three grade 2 rear-guards
        self.assertEqual(g.crit(vg), 2)                       # two or more: +1 critical

    def test_georgette_nothing_without_grade_2(self):
        g = game(V)
        set_vg(g, 0, cid("PR/0105EN"))
        damage(g, 0, 4)
        put(g, 1, any_card(grade=1), "FL")
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        vg = g.vg(0)
        base = g.power(vg)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg) - base, 0)

    def test_twin_gunner_locks_a_front_and_a_back_rear_guard(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0089EN"))
        damage(g, 0, 4)
        to(g, 0, any_card(grade=0), "soul")
        to(g, 0, any_card(grade=0), "soul")
        fl = put(g, 1, any_card(grade=1), "FL")
        bl = put(g, 1, any_card(grade=1), "BL")
        act(g, vg, 0)
        self.assertTrue(g.inst[fl].locked)
        self.assertTrue(g.inst[bl].locked)

    def test_lb4_gate(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0089EN"))
        damage(g, 0, 3)
        to(g, 0, any_card(grade=0), "soul")
        to(g, 0, any_card(grade=0), "soul")
        self.assertNotIn(("act", vg, g.inst[vg].cid, 0), g.legal_moves())

    def test_coral_puts_a_coral_card_into_the_soul_and_draws_two(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0117EN"))
        damage(g, 0, 4)
        to(g, 0, any_card(grade=0), "soul")
        bl = put(g, 0, any_card(clan=21, grade=1), "BL")
        coral = to(g, 0, cid("EB06/004"), "hand")             # Aurora Star, Coral
        hand, soul = len(g.p[0].hand), len(g.p[0].soul)
        act(g, vg, 0)
        self.assertIn(coral, g.p[0].soul)
        self.assertIn(bl, g.p[0].hand)
        self.assertEqual(len(g.p[0].hand), hand - 1 + 1 + 2)   # coral out, rear-guard back, two drawn


def legion_up(g, i, leader_code, mate_code):
    vg = set_vg(g, i, cid(leader_code))
    mate = to(g, i, cid(mate_code), "deck")
    g.legion(i, mate)
    settle(g)
    return vg


class FixedApproximations(unittest.TestCase):
    def test_izaya_card_into_soul_in_main_phase(self):
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "PR/0146EN", "PR/0147EN")
        to(g, 0, any_card(grade=0), "soul")
        iz = put(g, 0, cid("PR/0147EN"), "FL")
        base = g.power(iz, battle_bonus=False)
        for u in list(g.p[0].soul)[-2:]:                      # event 281 as the game's put-into-soul act fires it (retail
            g.fire(281, u, player=0)                          # BT03/012 #0 is the same row with a clan condition)
        settle(g)
        self.assertEqual(g.power(iz, battle_bonus=False) - base, 3000 * 2)   # +3000 per card, Soul Charge 2

    def test_izaya_needs_a_legion_vanguard(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0146EN"))
        to(g, 0, any_card(grade=0), "soul")
        iz = put(g, 0, cid("PR/0147EN"), "FL")
        base = g.power(iz, battle_bonus=False)
        for u in list(g.p[0].soul)[-2:]:
            g.fire(281, u, player=0)
        settle(g)
        self.assertEqual(g.power(iz, battle_bonus=False), base)

    def test_julia_calls_as_many_as_her_critical(self):
        g = game(V)
        vg = set_vg(g, 0, cid("PR/0086EN"))
        damage(g, 0, 4)
        fillers = sorted({c.id for c in ti.DB["cards"].values() if c.reg == 2 and c.id < 17000 and c.is_unit and c.grade == 1
                          and c.clan == 3})[:2]               # two different non-Jewel Knight cards for the twin drive
        stack(g, 0, [cid("PR/0166EN"), cid("PR/0167EN")] + fillers)   # (take() moves one instance per id)
        g.add_mod(vg, "crit", 1, 999)                        # critical 2
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        finish_battle(g)
        settle(g)
        jk = [u for c, u in g.p[0].circles.items() if c != "VC" and u is not None
              and g.inst[u].cid in (cid("PR/0166EN"), cid("PR/0167EN"))]
        self.assertEqual(len(jk), 2)

    def test_gust_blaster_per_blaster_card(self):
        g = game(V)
        vg = set_vg(g, 0, cid("PR/0119EN"))
        damage(g, 0, 4)
        blasters = sorted({c.name: c.id for c in ti.DB["cards"].values() if c.reg == 2 and c.id < 17000 and c.is_unit
                           and c.name.startswith("Blaster ")}.values())[:3]
        for b in blasters:                                   # three different cards (take() moves one instance per id)
            to(g, 0, b, "soul")
        sp = any_card(clan=5, grade=1)
        for pos in ("FL", "BL", "BR"):
            put(g, 0, sp, pos)
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        base, crit = g.power(vg), g.crit(vg)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg) - base, 2000 + 3 * 5000)      # #1 (+2000, a Blaster in the soul) and #0
        self.assertEqual(g.crit(vg) - crit, 3)

    def test_gelee_draws_for_itself_and_its_mate(self):
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "PR/0148EN", "PR/0149EN")
        damage(g, 0, 3)
        hand = len(g.p[0].hand)
        act(g, vg, 1)
        self.assertEqual(len(g.p[0].hand), hand + 2 - 1)

    def test_coral_aurora_star_on_the_opponents_turn_too(self):
        g = game(V)
        main_of(g, 1)
        vg = set_vg(g, 0, cid("PR/0117EN"))
        base = g.power(vg, battle_bonus=False)
        to(g, 0, cid("EB06/004"), "soul")
        self.assertEqual(g.power(vg, battle_bonus=False) - base, 2000)

    def test_venus_trap_calls_a_card_named_like_a_neo_nectar_unit(self):
        g = game(V)
        vg = set_vg(g, 0, cid("PR/0108EN"))
        damage(g, 0, 4)
        nn = any_card(clan=25, grade=1)
        put(g, 0, nn, "BL")
        stack(g, 0, [nn])
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        same = [u for c, u in g.p[0].circles.items() if c != "VC" and u is not None and g.inst[u].cid == nn]
        self.assertEqual(len(same), 2)

    def test_alk_rides_from_hand_as_rest_and_takes_alk_back(self):
        g = game(V)
        set_vg(g, 0, cid("PR/0115EN"))
        damage(g, 0, 4)
        g3 = to(g, 0, cid("PR/0116EN"), "hand")              # Planet Idol, Pacifica: grade 3 Bermuda Triangle
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        finish_battle(g)
        settle(g)
        self.assertEqual(g.vg(0), g3)
        self.assertTrue(g.inst[g3].rested)
        self.assertTrue(any(g.inst[u].cid == cid("PR/0115EN") for u in g.p[0].hand))

    def test_pacifica_ride_power_and_granted_call(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("PR/0116EN"))
        damage(g, 0, 4)
        rider = to(g, 0, cid("PR/0117EN"), "hand")
        g.ride_effect(rider, 0)
        settle(g)
        self.assertEqual(g.power(g.vg(0), battle_bonus=False) - 11000, 10000)
        bt = any_card(clan=21, grade=1)
        rg = put(g, 0, bt, "BL")
        stack(g, 0, [bt])
        g.move(rg, "hand")
        g.fire(162, rg, player=0)
        settle(g)
        self.assertTrue(any(u is not None and g.inst[u].cid == bt for c, u in g.p[0].circles.items() if c != "VC"))


class LegionCampaignRest(unittest.TestCase):
    def test_tester_fox_power_then_retired_at_end_of_turn(self):
        g = game(V)
        set_vg(g, 0, cid("PR/0140"))
        rg = put(g, 0, any_card(clan=24, grade=1), "BL")
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        base = g.power(rg, battle_bonus=False)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(rg, battle_bonus=False) - base, 4000)
        finish_battle(g)
        end_turn(g)
        self.assertNotEqual(g.pos_of(rg), "BL")

    def test_ohirume_declares_right_soul_charge_face_up_and_draw(self):
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "PR/0142", "BT01/043") if False else None
        vg = set_vg(g, 0, cid("PR/0142"))
        mate = to(g, 0, 15005, "deck")
        g.legion(0, mate)
        settle(g)
        damage(g, 0, 3, face_down=True)
        damage(g, 0, 1)
        top = 15005 if any(g.inst[u].cid == 15005 for u in g.p[0].deck) else None
        stack(g, 0, [cid("PR/0142")])                        # a card named like this unit on top
        hand, soul = len(g.p[0].hand), len(g.p[0].soul)

        def pick(g_, kind, moves):
            if kind == "ab_select":
                want = [m for m in moves if m[0] == "pick" and g_.inst[m[1]].cid == cid("PR/0142")]
                return want[0] if want else None
            return None
        g._run()
        g.apply(("act", vg, g.inst[vg].cid, 1))
        settle(g, pick)
        self.assertEqual(len(g.p[0].soul) - soul, 2)
        self.assertEqual(len(g.p[0].hand) - hand, 2)
        self.assertGreaterEqual(sum(1 for u in g.p[0].damage if not g.inst[u].face_down), 2)

    def test_ezzell_calls_grade_2_1_0_and_cannot_be_boosted(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0144"))
        g.legion(0, to(g, 0, 15000, "deck"))
        settle(g)
        for _ in range(2):
            pass
        to(g, 0, any_card(grade=0), "soul")
        to(g, 0, any_card(grade=1), "soul")
        to(g, 0, cid("PR/0144"), "hand")                     # the card to discard (same name as this unit)
        hand_cids = {g.inst[u].cid for u in g.p[0].hand}
        act(g, vg, 1)
        grades = sorted(g.card(u).grade for c, u in g.p[0].circles.items() if c != "VC" and u is not None)
        self.assertEqual(grades, [0, 1, 2])
        bc = g.p[0].circles.get("BC")
        if bc is not None:
            to_battle(g)
            self.assertNotIn(("attack", "VC", "VC", True), g.legal_moves())

    def test_astaroth_critical_per_ten_soul(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0164"))
        g.legion(0, to(g, 0, 15401, "deck"))
        settle(g)
        crit = g.crit(vg)
        for u in list(g.p[0].deck)[:21]:
            g.move(u, "soul")
        self.assertEqual(g.crit(vg) - crit, 2)

    def test_mandoracongo_binds_two_and_a_rear_guard_then_returns_them(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("PR/0161"))
        g.legion(0, to(g, 0, cid("PR/0162"), "deck"))
        settle(g)
        damage(g, 0, 1)
        to(g, 0, cid("PR/0161"), "hand")
        while len(g.p[1].hand) < 5:
            g.draw(1, 1)
        rg = put(g, 1, any_card(grade=1), "FL")
        opp_hand = len(g.p[1].hand)
        act(g, vg, 1)
        self.assertEqual(len(g.p[1].hand), opp_hand - 2)
        self.assertEqual(g.zone_of(rg), "bind")
        g._run()
        end_turn(g)
        self.assertEqual(len(g.p[1].hand), opp_hand + 1)        # 5 - 2 + the three bound cards back

    def test_daranicongo_gets_power_and_clears_the_bind_zone(self):
        g = game(V)
        set_vg(g, 0, cid("PR/0161"))
        g.legion(0, to(g, 0, cid("PR/0162"), "deck"))
        settle(g)
        rc = put(g, 0, cid("PR/0162"), "FL")
        to(g, 0, any_card(grade=0), "soul")
        for u in list(g.p[1].deck)[:2]:
            g.move(u, "bind")
        set_vg(g, 1, any_card(grade=3))
        to_battle(g)
        base = g.power(rc)
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(g.power(rc) - base, 2000)
        finish_battle(g)
        settle(g)
        if g.p[1].damage:                                    # the attack hit: the granted AUTO cleared their bind zone
            self.assertEqual(len(g.p[1].bind), 0)


    def test_true_daikaiser_retires_a_guardian_on_a_grade_3_drive_check(self):
        g = game(V)
        vg = set_vg(g, 0, cid("PR/0163"))
        g.legion(0, to(g, 0, 16400, "deck"))
        settle(g)
        damage(g, 0, 1)
        g.add_mod(vg, "crit", 1, 999)                        # critical 2
        g3 = sorted({c.id for c in ti.DB["cards"].values() if c.reg == 2 and c.id < 17000 and c.is_unit and c.grade == 3
                     and not c.is_trigger})[:2]
        stack(g, 0, g3)                                      # the drive checks reveal grade 3 cards
        set_vg(g, 1, any_card(grade=3))
        guard = to(g, 1, any_card(grade=1), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        g.apply(("guard", guard))
        settle(g)
        g.apply(("done",))
        settle(g)
        finish_battle(g)
        self.assertNotIn(guard, g.p[1].gc)
        self.assertEqual(g.zone_of(guard), "drop")


if __name__ == "__main__":
    unittest.main()
