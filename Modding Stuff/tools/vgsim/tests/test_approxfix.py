"""Engine 10.6.137 approxfix.c (APPROX audit, 2026-11-11): action 909 + conditions 1068 / 1069 (turn slots), zone lows 0xE0
(same name as a unit on your VC) / 0xE1 (opponent's, not in this battle), and the cards re-encoded with them.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_approxfix
"""
import unittest

from vgsim import interp as ip
from vgsim.engine import Battle
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, damage, game, main_of, put, set_vg, settle, to
from vgsim.tests.test_fc02_promos import act, cid, legion_up, setUpModule  # noqa: F401  (loads the card cache)


def fresh(g, i, code, zone):
    """A NEW copy of the card in player i's zone (test_rules.take reuses a copy that is already in the hand / soul)."""
    u = g._new(cid(code), i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    g.move(u, zone)
    return u


def needs_engine():
    if not ip.engine_at_least(137):
        raise unittest.SkipTest("engine 10.6.137 not installed (VGSIM_ENGINE=137 tests the built one)")


class TurnSlots(unittest.TestCase):
    @covers(("action", 909), ("condition", 1068))
    def test_nyx_once_per_turn_for_all_copies(self):
        """EB12/005 Midnight Regalia, Nyx #1: hidden rows on every Nyx / Hemera leaving the soul share turn slot 1."""
        needs_engine()
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "EB12/005", "EB12/006")
        for code in ("EB12/005", "EB12/005", "EB12/006"):
            fresh(g, 0, code, "soul")
        self.assertGreaterEqual(len(g.p[0].soul), 3)              # + the vanguard set_vg moved there
        base, crit = g.power(vg, battle_bonus=False), g.crit(vg)
        g.soul_blast(0, len(g.p[0].soul))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False) - base, 5000)
        self.assertEqual(g.crit(vg) - crit, 1)

    @covers(("condition", 1068), ("condition", 1069))
    def test_slot_conditions(self):
        needs_engine()
        g = game(V)
        main_of(g, 0)
        a, b = fresh(g, 0, "EB09/002", "hand"), fresh(g, 0, "EB09/002", "hand")
        free, mine = {"kind": 1068, "count": 0}, {"kind": 1069, "count": 0}
        self.assertTrue(ip.condition(g, None, free, owner=0, holder=a))
        g.turn_slot[(0, 0)] = (g.turn, a)                       # what #1's action 909 notes (target 0x230000 = this card)
        g.turn_slot_cards[(0, 0)] = (g.turn, (a,))              # 10.6.142: every card that marked it this turn
        self.assertFalse(ip.condition(g, None, free, owner=0, holder=b))
        self.assertTrue(ip.condition(g, None, mine, owner=0, holder=a))
        self.assertFalse(ip.condition(g, None, mine, owner=0, holder=b))   # the second Cruel Dragon does not ride
        self.assertTrue(ip.condition(g, None, free, owner=1, holder=a))    # per player
        g.turn += 1
        self.assertTrue(ip.condition(g, None, free, owner=0, holder=a))
        self.assertFalse(ip.condition(g, None, mine, owner=0, holder=a))


class ZoneLows(unittest.TestCase):
    def test_e0_vanguard_or_mate_name(self):
        """BT17/044 Astro-reaper / BT17/084 Babysaurus: the same name as a unit on your VC (zone low 0xE0)."""
        needs_engine()
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("EB12/005"))
        nyx, hemera = to(g, 0, cid("EB12/005"), "drop"), to(g, 0, cid("EB12/006"), "drop")
        self.assertEqual(set(ip.zone_cards(g, 0, 0x600E0)), {nyx})
        g2 = game(V)
        main_of(g2, 0)
        legion_up(g2, 0, "EB12/005", "EB12/006")
        nyx2, hemera2 = to(g2, 0, cid("EB12/005"), "drop"), to(g2, 0, cid("EB12/006"), "drop")
        self.assertEqual(set(ip.zone_cards(g2, 0, 0x600E0)) & {nyx2, hemera2}, {nyx2, hemera2})
        self.assertNotIn(hemera, ip.zone_cards(g, 0, 0x6002E))

    def test_e1_not_attacking_or_boosting(self):
        """EB11/009 Etain: the opponent's rear-guards that are not attacking or boosting (zone low 0xE1)."""
        needs_engine()
        g = game(V)
        main_of(g, 1)
        any_g1 = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 1 and c.reg == 2)
        atk, boo, other = put(g, 1, any_g1, "FL"), put(g, 1, any_g1, "BL"), put(g, 1, any_g1, "FR")
        g.battle = Battle("FL", atk, [("VC", g.vg(0))])
        g.battle.booster = boo
        got = ip.zone_cards(g, 0, 0x300E1)
        self.assertIn(other, got)
        self.assertNotIn(atk, got)
        self.assertNotIn(boo, got)
        g.battle = None
        self.assertEqual(set(ip.zone_cards(g, 0, 0x300E1)) & {atk, boo, other}, {atk, boo, other})


def needs_engine138():
    if not ip.engine_at_least(138):
        raise unittest.SkipTest("engine 10.6.138 not installed (VGSIM_ENGINE=138 tests the built one)")


def opp_field(g, code="BT16/045"):
    """Four rear-guards for player 1 on FL / FR / BL / BR (any cheap unit)."""
    us = {}
    for c in ("FL", "FR", "BL", "BR"):
        us[c] = fresh(g, 1, code, "hand")
        g.move(us[c], "circle", c)
    return us


class SecondRound(unittest.TestCase):
    """2026-11-11 'do the work on Big Bang Knuckle Buster, Blaster Joker, Dracokid / Haoka, Squirm Deletor' (engine 10.6.138)."""

    def row(self, code, idx):
        by = {c.code: c for c in ti.DB["cards"].values()}
        return next(a for a in by[code].abilities if a.index == idx)

    @covers(("condition", 1070), ("action", 909))
    def test_squirm_rows_and_condition(self):
        """BT16/113: #0 marks battle slot 2 (action 904), hidden row #2 needs 1070 on it; 1070 is true only in the marked battle."""
        needs_engine138()
        a0, a2 = self.row("BT16/113", 0), self.row("BT16/113", 2)
        self.assertIn(904, [e[0] for e in a0.steps[0]["effects"]])
        self.assertIn(1070, [c[0] for c in a2.steps[0]["conditions"]])
        g = game(V)
        main_of(g, 0)
        cnd = {"kind": 1070, "count": 2}
        self.assertFalse(ip.condition(g, None, cnd, owner=0, holder=None))
        g.once_battle[(0, 2)] = (g.turn, g.p[g.tp].battles)
        self.assertTrue(ip.condition(g, None, cnd, owner=0, holder=None))
        g.p[g.tp].battles += 1                                 # the next battle: the grant does nothing
        self.assertFalse(ip.condition(g, None, cnd, owner=0, holder=None))

    def test_knuckle_buster_battles_three_chosen_rear_guards(self):
        """BT16/006 ACT: choose three of your opponent's rear-guards (status 513) + the unit noted in slot 3: its attack also battles them."""
        needs_engine138()
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "BT16/006", "BT16/020")
        fresh(g, 0, "BT16/006", "hand")                           # a card with Big Bang Knuckle for the cost
        damage(g, 0, 1)
        opp = opp_field(g)
        act(g, vg, 1)
        self.assertEqual(g.turn_slot.get((0, 3)), (g.turn, vg))
        marked = [u for u in opp.values() if g.has_status(u, "also_battled")]
        self.assertEqual(len(marked), 3)
        also = [u for _c, u in g._also_battled(0, vg, "VC", "VC")]
        self.assertEqual(set(also), set(marked))
        other = fresh(g, 0, "BT16/006", "hand")
        g.turn_slot.pop((0, 3))
        self.assertEqual(g._also_battled(0, vg, "VC", "VC"), [])   # not noted: only a "Superbia" vanguard battles them

    def test_haoka_retires_in_the_column_of_the_retired_front_row_unit(self):
        """BT16/112: your turn, an opponent's FRONT-row rear-guard retired -> retire one in the same column (not the other column)."""
        needs_engine138()
        g = game(V)
        main_of(g, 0)
        haoka = put(g, 0, cid("BT16/112"), "BL")
        opp = opp_field(g)
        g.retire(opp["FL"], by=0)
        settle(g)
        self.assertEqual(g.zone_of(opp["BL"]), "drop")             # the unit behind the retired FL
        self.assertEqual(g.zone_of(opp["FR"]), "circle")
        self.assertEqual(g.zone_of(opp["BR"]), "circle")

    def test_haoka_ignores_a_back_row_retire(self):
        needs_engine138()
        g = game(V)
        main_of(g, 0)
        haoka = put(g, 0, cid("BT16/112"), "BL")
        opp = opp_field(g)
        g.retire(opp["BL"], by=0)
        settle(g)
        self.assertEqual({g.zone_of(opp[c]) for c in ("FL", "FR", "BR")}, {"circle"})
        self.assertEqual(g.zone_of(haoka), "circle")               # not paid: no front-row unit retired

    @covers(("action", 908))
    def test_blaster_joker_unattaches_the_opponents_mate_at_once(self):
        """BT17/009 ACT: the opponent's Legion mate goes to the drop zone NOW (908 + the game's 264), not in the end phase."""
        needs_engine138()
        g = game(V)
        main_of(g, 0)
        vg = legion_up(g, 0, "BT17/009", "TD17/005")
        ov = legion_up(g, 1, "PR/0146EN", "PR/0147EN")
        mate = g.p[1].legion[0]
        damage(g, 0, 2)
        for _ in range(2):
            g.p[0].soul.append(fresh(g, 0, "BT17/009", "soul"))
        sv = fresh(g, 0, "BT17/L05", "hand")
        g.move(sv, "circle", "BL")
        act(g, vg, 1)
        self.assertEqual(g.zone_of(mate), "drop")
        self.assertEqual(g.p[1].legion, [])
        self.assertIsNotNone(g.vg(1))                              # their leader stays


class FirstRoundCards(unittest.TestCase):
    """Rows re-encoded in the first APPROX round (engine 10.6.137): trigger filter on the boosted unit, shapes."""

    def test_gloria_and_johnny_need_a_grade_1_boosted_unit(self):
        g = game(V)
        main_of(g, 0)
        by = {c.code: c for c in ti.DB["cards"].values()}
        for code, idx in (("BT16/053", 0), ("BT16/138", 1)):
            card = by[code]
            ab = next(a for a in card.abilities if a.index == idx)
            holder = put(g, 0, cid(code), "BC")
            low = put(g, 0, any_grade(0), "BL")
            high = put(g, 0, any_grade(1), "FL")
            self.assertIsNotNone(g._trigger_check(ab, card.id, holder, 43, holder, low, {}), code + ": grade 0 must not trigger")
            self.assertIsNone(g._trigger_check(ab, card.id, holder, 43, holder, high, {}), code + ": grade 1 triggers")

    def test_twin_thunder_counts_before_it_retires(self):
        """FC02/014: +2 critical needs three or more rear-guards on the field (both players), counted before the retire."""
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("FC02/014"))
        for _ in range(3):
            fresh(g, 0, "FC02/014", "hand")
        damage(g, 0, 4)
        base = g.crit(vg)
        put(g, 1, any_grade(1), "FL")
        put(g, 1, any_grade(1), "FR")
        act(g, vg, 0)
        self.assertEqual(g.crit(vg), base)                     # two rear-guards: no critical (the retire still happens)
        self.assertEqual([u for u in g.p[1].circles.values() if u is not None and g.pos_of(u) != "VC"], [])

    def test_reit_discards_two_duo_cards_only_with_one_name(self):
        """EB10/002B: [CB2], stand + 3000 only when the two discarded Duo cards share a name (engine 1064)."""
        by = {c.code: c for c in ti.DB["cards"].values()}
        a = next(x for x in by["EB10/002B"].abilities if x.index == 0)
        st = a.steps
        self.assertEqual(len(st), 2)
        self.assertIn(1064, [c[0] for c in st[1]["conditions"]])
        self.assertEqual(st[0]["selects"][0][1] & 0xFFFF, 1)          # choose from the hand (mode 1), 0x20001


def any_grade(grade):
    for c in ti.DB["cards"].values():
        if c.reg == 2 and c.is_unit and c.grade == grade and c.id < 17000:
            return c.id
    raise unittest.SkipTest("no such card")


if __name__ == "__main__":
    unittest.main()
