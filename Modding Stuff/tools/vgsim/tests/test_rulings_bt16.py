"""Official Q&A (rulings) of BT16 as tests (references/rulings_jp/BT16.json; some answers come from the standard-era card of the same name).
A failing test = the row, interp or the engine DLL differs from the ruling: see notes/vgsim/rulings_triage_20261112.md.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_rulings_bt16
"""
import unittest

from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle
from vgsim.tests.test_bt16 import oksizz_ready, record_events
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401


def another_rear_guard(g, i):
    """One more rear-guard for the soul cost of Oksizz (the counter blast cards are turned face up again by the test: six damage would end the game)."""
    g.move(g._new(cid("BT16/048"), i), "circle", "BL")


class Delete(unittest.TestCase):
    def two_deletes(self):
        g = game(V)
        main_of(g, 0)
        vg0 = oksizz_ready(g, 0)
        another_rear_guard(g, 0)
        progue = put(g, 0, cid("BT16/120"), "FL")
        base = g.power(progue, battle_bonus=False)
        fired = record_events(g)
        for _ in range(2):
            for u in g.p[0].damage:
                g.inst[u].face_down = False
            g._run()
            g.apply(("act", vg0, g.inst[vg0].cid, 0))
            settle(g)
        return g, vg0, progue, base, fired

    def test_q857_q880_deleting_a_deleted_vanguard_does_nothing_so_event_909_fires_once(self):
        """Q857 / Q880 (009, 113, 120): a second delete of an already deleted unit does nothing: "when your opponent's vanguard is deleted" (120) triggers once."""
        g, vg0, progue, base, fired = self.two_deletes()
        self.assertEqual(sum("pays CB 3" in l for l in g.log_lines), 2, "control: both ACTs were paid for")
        self.assertEqual(fired.count(909), 1)
        self.assertEqual(g.power(progue, battle_bonus=False) - base, 2000)


def seeker_board(n_rg, leader="BT16/012", mate="BT16/013", n_damage=2):
    """Legion vanguard + `mate` as the Legion mate, n_rg Seeker rear-guards, n_damage Seeker damage cards (the CB2 "Seeker" cost)."""
    g = game(V)
    main_of(g, 0)
    set_vg(g, 0, cid(leader))
    set_vg(g, 1, ti.DB["cards"][cid("BT16/009")].id)
    m = g._new(cid(mate), 0)
    g.p[0].deck.append(m)
    g.inst[m].zone = "deck"
    g.legion(0, m)
    settle(g)
    for pos in ("FL", "FR", "BL", "BR", "BC")[:n_rg]:
        put(g, 0, cid("BT16/013"), pos)
    for _ in range(n_damage):
        g.move(g._new(cid("BT16/013"), 0), "damage")
    return g, g.vg(0), m


class LegionMateCounts(unittest.TestCase):
    def egbert(self, n_rg):
        from vgsim.tests.test_fc02_promos import act
        g, vg, m = seeker_board(n_rg)
        base = g.power(vg, battle_bonus=False)
        act(g, vg, 1)
        return g.power(vg, battle_bonus=False) - base

    def test_q746_q747_q864_the_legion_mate_is_one_more_unit_for_a_count_of_units(self):
        """Q746 / Q747 / Q864 (012, 058, 062, 033, 060, ...): a Legion vanguard is two units; 012's "other units with Seeker is four or more"
        counts the mate: mate + three rear-guards = four -> +5000; mate + two = three -> nothing."""
        self.assertGreaterEqual(self.egbert(3), 5000)
        self.assertEqual(self.egbert(2), 0)

    def test_q868_critical_needs_five_rear_guards_not_five_seekers_less(self):
        """Q868 (001): Legion, five rear-guards without "Seeker" in the name -> critical +1; four -> no."""
        for n, bonus in ((4, 0), (5, 1)):
            with self.subTest(rear_guards=n):
                g = game(V)
                main_of(g, 0)
                set_vg(g, 0, cid("BT16/001"))
                m = g._new(cid("BT16/012"), 0)
                g.p[0].deck.append(m)
                g.inst[m].zone = "deck"
                g.legion(0, m)
                settle(g)
                base = g.crit(g.vg(0))
                for pos in ("FL", "FR", "BL", "BR", "BC")[:n]:
                    put(g, 0, cid("BT16/045"), pos)              # a unit without "Seeker" in its name
                self.assertEqual(g.crit(g.vg(0)) - base, bonus)


class PlumeWall(unittest.TestCase):
    """Q765 / Q876 (021, 025, 015): the card called to the guardian circle by the effect does not trigger the same ability (only a card placed there FROM HAND)."""

    def guard_with(self, code):
        from vgsim.tests.test_rules import to_battle, stack
        g = game(V)
        set_vg(g, 0, ti.DB["cards"][cid("BT16/009")].id)
        set_vg(g, 1, ti.DB["cards"][cid("BT16/009")].id)
        put(g, 1, cid("BT16/045"), "FL")
        g.move(g._new(cid("BT16/013"), 0), "damage")
        hand = g._new(cid(code), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        top = [g._new(cid(code), 0)] + [g._new(cid("BT16/045"), 0) for _ in range(4)]    # a second copy among the five that get called
        for u in top:
            g.p[0].deck.insert(0, u)
            g.inst[u].zone = "deck"
            g.move(u, "deck_top")                          # (a new copy each; the last ends up on top)
        to_battle(g, 1)
        g.apply(("attack", "FL", "VC", False))
        prompts = 0
        g.apply(("guard", hand))
        for _ in range(30):
            if not g.pending or g.pending[1] == "guard":
                break
            if g.pending[1] == "ab_use":
                prompts += 1
            g.apply(g.legal_moves()[0])
        return g, prompts, top

    def test_q765_called_copy_does_not_call_again(self):
        for code in ("BT16/015", "BT16/021"):
            with self.subTest(code=code):
                g, prompts, top = self.guard_with(code)
                self.assertEqual(prompts, 1, "control: the card guarded from hand asked once")
                self.assertTrue(all(g.inst[u].zone != "deck" for u in top), "control: the five on top were called (the second copy among them)")


class LimitBreakEnabler(unittest.TestCase):
    """Q841 / Q851 / Q852 (061, 079, 095, 141 and the BT17 ones): the rear-guard makes "LB4" of your vanguard active at 3 damage or fewer, but not LB5;
    it counts at once and as long as it stands, and only for abilities that are LB4."""

    def lb_ability(self, value):
        for c in ti.DB["cards"].values():
            if c.is_unit and c.reg == 2 and c.grade == 3 and c.id < 20000:
                for a in c.abilities:
                    if a.keyword == 26 and a.active_kind == 1 and a.active_value == value:
                        return c, a
        raise unittest.SkipTest(f"no LB{value} ability")

    def test_q841_q851_enabler_turns_on_lb4_not_lb5(self):
        from vgsim.engine import LB4_ENABLERS
        c4, a4 = self.lb_ability(4)
        c5, a5 = self.lb_ability(5)
        for en in sorted(LB4_ENABLERS):
            with self.subTest(enabler=ti.DB["cards"][en].code):
                for damage_n in (0, 3):
                    g = game(V)
                    main_of(g, 0)
                    set_vg(g, 0, c4.id)
                    damage(g, 0, damage_n)
                    self.assertFalse(g._gates_ok(a4, 0, g.vg(0)), "control: no enabler, no LB4")
                    put(g, 0, en, "FL")
                    self.assertTrue(g._gates_ok(a4, 0, g.vg(0)), f"LB4 at {damage_n} damage")
                    self.assertFalse(g._gates_ok(a5, 0, g.vg(0)), f"LB5 at {damage_n} damage stays off")


class LegionColumn(unittest.TestCase):
    def igo_fires(self, booster, leader, mate, pos="BC"):
        """Did the booster's own power ability fire?"""
        from vgsim.tests.test_rules import to_battle
        g = game(V)
        set_vg(g, 0, cid(leader))
        m = g._new(cid(mate), 0)
        g.p[0].deck.append(m)
        g.inst[m].zone = "deck"
        g.legion(0, m)
        settle(g)
        b = put(g, 0, cid(booster), pos)
        set_vg(g, 1, cid("BT16/009"))
        to_battle(g, 0)
        g.apply(("attack", "VC", "VC", True))
        answer = lambda g: g.battle is not None and g.pending and g.pending[1] == "guard"
        for _ in range(20):
            if answer(g) or not g.pending:
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return any("Igo: power +4000" in l or "Igo: power +4000" in l.replace("Brawler, ", "") for l in g.log_lines)

    def test_q769_grynngal_sees_the_blaster_blade_seeker_mate(self):
        """Q769 (031): a unit named Blaster Blade Seeker as the Legion mate is in the boosted vanguard's column: the AUTO draws when the attack hits (no Blaster Blade Seeker in the column: it triggers but draws nothing)."""
        from vgsim.tests.test_rules import to_battle
        for mate, expect in (("TD14/005", True), ("BT16/013", False)):
            with self.subTest(mate=mate):
                g = game(V)
                set_vg(g, 0, cid("BT16/002"))
                m = g._new(cid(mate), 0)
                g.p[0].deck.append(m)
                g.inst[m].zone = "deck"
                g.legion(0, m)
                settle(g)
                put(g, 0, cid("BT16/031"), "BC")
                g.move(g._new(cid("BT16/013"), 0), "damage")
                set_vg(g, 1, cid("BT16/009"))
                to_battle(g, 0)
                g.apply(("attack", "VC", "VC", True))
                for _ in range(20):
                    if not g.pending or g.pending[1] in ("main", "attack"):
                        break
                    g.apply(("done",) if g.pending[1] == "guard" else g.legal_moves()[0])
                self.assertTrue(any("HIT" in l for l in g.log_lines), "control: the attack hit")
                self.assertEqual(any("Grynngal Seeker: draws" in l for l in g.log_lines), expect)

    def test_q776_the_legion_mate_is_in_the_vanguards_column(self):
        """Q776 (100): the Legion pair sits in one (V), so a booster behind it is in the same column as the mate: Brawler, Igo boosting a Legion vanguard
        whose mate is "Brawler, Big Bang Knuckle Dragon" gives +4000 (the old row only looked at the boosted card)."""
        self.assertTrue(self.igo_fires("BT16/100", "BT16/006", "BT16/005"))

    def test_q776_no_knuckle_dragon_in_the_column_no_bonus(self):
        self.assertFalse(self.igo_fires("BT16/100", "BT16/006", "BT16/019"))


def knuckle_dragon_attack(opp_front=("FL", "FR"), opp_unit="BT16/045"):
    """Brawler, Big Bang Knuckle Dragon (005) + Slash (019) Legion, its ACT paid (CB2 of two Brawler cards): it battles all of the opponent's front row in one attack."""
    from vgsim.tests.test_approxfix import fresh
    from vgsim.tests.test_fc02_promos import act, legion_up
    from vgsim.tests.test_rules import to_battle
    g = game(V)
    main_of(g, 0)
    vg = legion_up(g, 0, "BT16/005", "BT16/019")
    for code in ("BT16/021", "BT16/019"):
        g.move(fresh(g, 0, code, "hand"), "damage")
    set_vg(g, 1, cid("BT16/009"))
    rgs = {}
    for pos in opp_front:
        rgs[pos] = fresh(g, 1, opp_unit, "hand")
        g.move(rgs[pos], "circle", pos)
    act(g, vg, 1)
    g._run()
    to_battle(g, 0)
    return g, vg, rgs


class BrawlerAllFront(unittest.TestCase):
    """005 (and 006): "battles all of your opponent's units in the front row in one attack" = Q816 / Q12784 / Q12785 / Q814 / Q818 / Q12782."""

    def test_q12784_the_vanguard_alone_cannot_be_chosen_when_there_are_front_row_units(self):
        g, vg, rgs = knuckle_dragon_attack()
        self.assertEqual([m for m in g.legal_moves() if m[0] == "attack"], [("attack", "VC", "ALL", False)])

    def test_q12784_no_front_row_units_means_only_the_vanguard_battles(self):
        g, vg, rgs = knuckle_dragon_attack(opp_front=())
        mv = [m for m in g.legal_moves() if m[0] == "attack"]
        self.assertEqual(len(mv), 1)
        g.apply(mv[0])
        self.assertEqual([p for p, _u in g.battle.targets], ["VC"])

    def test_q816_q12785_attacked_units_cannot_intercept(self):
        from vgsim import carddb as cdb
        icept = next(c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.id < 17000 and c.skill == cdb.SK_INTERCEPT)
        g, vg, rgs = knuckle_dragon_attack(opp_unit=icept.code)
        g.apply(("attack", "VC", "ALL", False))
        for _ in range(10):
            if g.pending and g.pending[1] == "guard":
                break
            g.apply(g.legal_moves()[0])
        self.assertEqual(g.pending[1], "guard")
        self.assertFalse([m for m in g.legal_moves() if m[0] == "intercept"], "both front row interceptors are being attacked")

    def test_q814_normal_number_of_drive_checks(self):
        g, vg, rgs = knuckle_dragon_attack()
        g.apply(("attack", "VC", "ALL", False))
        for _ in range(20):
            if g.pending and g.pending[1] == "guard":
                g.apply(("done",))
            elif g.pending and g.pending[1] == "ab_use":
                g.apply(("no",))
            else:
                break
        self.assertEqual(sum("drive check:" in l for l in g.log_lines), g.drive(vg))

    def test_q818_q12782_a_unit_the_hit_is_decided_for_retires_even_if_its_power_goes_up(self):
        """Q818 / Q12782: the damage check's trigger raises an attacked rear-guard's power; it is retired all the same."""
        from vgsim import carddb as cdb
        from vgsim.tests.test_rules import stack
        g, vg, rgs = knuckle_dragon_attack()
        clan = g.card(rgs["FL"]).clan                                    # Vintage: the trigger needs a unit of its clan
        draw = next(c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.id < 17000
                    and c.trigger_kind == cdb.TR_DRAW and c.clan == clan)
        stack(g, 1, [draw.id])
        g.apply(("attack", "VC", "ALL", False))
        raised = False
        for _ in range(30):
            if not g.pending or g.pending[1] in ("main", "attack"):
                break
            kind = g.pending[1]
            if kind == "guard":
                g.apply(("done",))
            elif kind == "ab_use":
                g.apply(("no",))
            elif kind == "trigger":
                u = rgs["FL"]
                g.apply(("trigger", None, u))
                g.add_mod(u, "power", 100000, 10 ** 9)               # the +5000 would not have been enough: make sure it outgrows the attacker
                raised = True
            else:
                g.apply(g.legal_moves()[0])
        self.assertTrue(raised, "control: the damage check showed a trigger and we answered it")
        self.assertTrue(any("HIT" in l for l in g.log_lines))
        self.assertTrue(all(g.zone_of(u) != "circle" for u in rgs.values()))


if __name__ == "__main__":
    unittest.main()
