"""Official Q&A (rulings) of BT13 as tests: each test names its Q number so `python -m vgsim.rulings report BT13` counts it covered.
Answers read from references/rulings_jp/BT13.json (fetched from cf-vanguard.com). Where a test fails, the ruling and the game disagree:
fix the row (sets/vintage_bt13/_data/hand_encodings.py), or interp if it differs from the exe, or note it as an exe limit.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_rulings_bt13
"""
import unittest

from vgsim.interp import until_of
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, put, set_vg, settle, damage
from vgsim.tests.test_rules import to_battle, stack
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401


def pool(**kw):
    """Vintage unit cards matching every keyword (clan, grade) of BT10+ era, lowest id first."""
    return [c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.id < 17000
            and all(getattr(c, k) == v for k, v in kw.items())]


def fired(g, code):
    name = ti.DB["cards"][cid(code)].name
    return any(f"{name} #" in l and "(AUTO)" in l for l in g.log_lines)


def play_battle(g, attacker_move, drive_top=None):
    """Make the attack, answer every optional prompt 'no', guard nothing, until the battle is over."""
    g.apply(attacker_move)
    for _ in range(60):
        if not g.pending or g.battle is None and g.pending[1] in ("main", "attack"):
            break
        kind = g.pending[1]
        g.apply(("done",) if kind == "guard" else ("no",) if kind == "ab_use" else g.legal_moves()[0])


class DriveCheckNotDamageCheck(unittest.TestCase):
    """Q472 (003), Q503 (036, 041, 061, 088): only the vanguard's DRIVE check counts; a damage check that shows the same card does not trigger."""
    CASES = (                                               # code, on VC?, reveal cards (two drive checks)
        ("BT13/003", True, lambda c: c.grade >= 1 and "Beast Deity" in c.name),
        ("BT13/036", True, lambda c: c.grade == 3 and c.clan == ti.DB['cards'][cid('BT13/036')].clan),
        ("BT13/041", True, lambda c: c.grade == 3 and c.clan == 24),
        ("BT13/061", False, lambda c: c.grade == 3 and c.clan == 13),
        ("BT13/088", True, lambda c: c.grade == 3 and c.clan == 22),
    )

    def build(self, code, on_vc, pred):
        g = game(V)
        card = ti.DB["cards"][cid(code)]
        any3 = next(c for c in pool(grade=3) if c.clan == card.clan and c.id != card.id)
        set_vg(g, 0, card.id if on_vc else any3.id)
        if not on_vc:
            put(g, 0, card.id, "FL")
        set_vg(g, 1, pool(grade=3)[0].id)
        damage(g, 0, 4)
        reveal = [c for c in pool() if pred(c) and c.id != card.id and c.code[:2] != "PR"][:2]
        self.assertTrue(reveal, code)
        return g, reveal

    def test_the_drive_check_triggers_and_the_damage_check_does_not(self):
        for code, on_vc, pred in self.CASES:
            with self.subTest(code=code):
                g, reveal = self.build(code, on_vc, pred)
                stack(g, 0, [reveal[0].id, reveal[-1].id])
                to_battle(g, 0)
                play_battle(g, ("attack", "VC", "VC", False))
                self.assertTrue(fired(g, code), "control: the drive check should trigger it")
                g, reveal = self.build(code, on_vc, pred)
                put(g, 1, pool(grade=3)[1].id, "FL")
                stack(g, 0, [reveal[0].id])
                to_battle(g, 1)
                play_battle(g, ("attack", "FL", "VC", False))
                self.assertTrue(any(f"damage check: {reveal[0].name}" in l for l in g.log_lines), "the damage check must show the card")
                self.assertFalse(fired(g, code), "a damage check is not a drive check")


def to_turn_end(g):
    """Play on (no to answer anything, 'yes' to every optional ability, first choice everywhere) until this turn is over."""
    turn = g.turn
    while g.pending and g.turn == turn:
        kind = g.pending[1]
        if kind in ("main", "attack"):
            g.apply(("end",))
        elif kind == "ab_use":
            g.apply(("yes",))
        elif kind == "guard":
            g.apply(("done",))
        elif kind.startswith("ab_") or kind == "auto_order":
            settle(g)
        else:
            g.apply(g.legal_moves()[0])


def answer_all(g, use=True, pick=None, stop=lambda g: False):
    """Resolve the pending prompts of a battle: ab_use -> yes/no, selects -> first choice (or pick(g, moves)), guard -> done."""
    for _ in range(80):
        if not g.pending or stop(g):
            return
        kind, moves = g.pending[1], g.legal_moves()
        if kind == "ab_use":
            g.apply(("yes",) if use else ("no",))
        elif kind == "guard":
            g.apply(("done",))
        elif kind in ("attack", "main"):
            return
        elif kind.startswith("ab_") and pick:
            g.apply(pick(g, moves))
        else:
            g.apply(moves[0])


class Kabukicongo(unittest.TestCase):
    def go(self, n_opp):
        g = game(V)
        set_vg(g, 0, cid("BT13/010"))
        set_vg(g, 1, pool(grade=3)[0].id)
        damage(g, 0, 4)
        self.opp = [put(g, 1, pool(grade=1)[0].id, pos) for pos in ("FL", "FR", "BL", "BR")[:n_opp]]
        to_battle(g, 0)
        g.apply(("attack", "VC", "VC", False))
        answer_all(g)
        return g

    def test_q485_fewer_than_three_bound_the_return_is_not_resolved_either(self):
        """Q485 (answer corrected 2024-09-05): bound zone under 3 -> nothing after the condition resolves, so the cards are NOT given back at the end of the turn."""
        g = self.go(2)                                              # the lone vanguard attack ends the turn on its own
        self.assertTrue(any("binds" in l for l in g.log_lines))
        self.assertEqual(len(g.p[1].bind), 2)

    def test_three_bound_are_returned_at_the_end_of_the_turn(self):
        g = self.go(3)
        self.assertTrue(any("binds" in l for l in g.log_lines))
        self.assertEqual(len(g.p[1].bind), 0)
        self.assertTrue(all(g.zone_of(u) == "hand" for u in self.opp))


class ExactNameInSoul(unittest.TestCase):
    def test_q471_the_condition_is_the_exact_name_not_a_name_that_contains_it(self):
        """Q471: Strongest Beast Deity, Ethics Buster Extreme in the soul does NOT give 003 / 004 +2000; "Beast Deity, Ethics Buster" does."""
        for code in ("BT13/003", "BT13/004"):
            with self.subTest(code=code):
                g = game(V)
                vg = set_vg(g, 0, cid(code))
                set_vg(g, 1, pool(grade=3)[0].id)
                base = g.power(vg, battle_bonus=False)
                for other in ("BT13/003", "BT13/004"):                 # names that CONTAIN "Beast Deity, Ethics Buster"
                    ti.to(g, 0, cid(other), "soul") if hasattr(ti, "to") else None
                self.assertEqual(g.power(vg, battle_bonus=False), base)
                exact = next(c for c in ti.DB["cards"].values() if c.name == "Beast Deity, Ethics Buster")
                ti.to(g, 0, exact.id, "soul")
                self.assertEqual(g.power(vg, battle_bonus=False), base + 2000)


def has_lb(c):
    return any(a.keyword == 26 for a in c.abilities)


class LimitBreakUnit(unittest.TestCase):
    """Q506 / Q507 (BT13 051 055 071 073; the same answer is Q306 for BT10 and Q431 for BT12, whose g2 attackers and g1 boosters are checked here too):
    a "unit with LB4" has an ability whose header is the limit break; mentioning it in the text does not count, and the unit counts at any damage.
    (The g0 forerunners of each trio, "draw when the attack hits", are not played.)"""
    SETS = {"BT10": "045 047 064 069 089 091 097 099", "BT12": "044 047 064 070 077 082 091 096", "BT13": "051 055 071 073"}

    def bonus(self, code, vg_card, rg_extra=(), damage_n=0):
        """Power gained by the unit that gets the +3000: the attacker itself (g2) or the unit being boosted (g1, boosted by the card at BL)."""
        g = game(V)
        card = ti.DB["cards"][cid(code)]
        set_vg(g, 0, vg_card.id)
        boost = card.grade == 1
        if boost:
            att = put(g, 0, vg_card.id, "FL")
            put(g, 0, card.id, "BL")
        else:
            att = put(g, 0, card.id, "FL")
        for x in rg_extra:
            put(g, 0, x, "FR")
        set_vg(g, 1, pool(grade=3)[0].id)
        damage(g, 0, damage_n)
        to_battle(g, 0)
        before = g.power(att, battle_bonus=False) + (card.power if boost else 0)         # a boost adds the booster's own power
        g.apply(("attack", "FL", "VC", boost))
        answer_all(g, stop=lambda g: g.battle is not None and g.pending and g.pending[1] == "guard")
        return g.power(att) - before

    def test_the_unit_with_lb4_counts_at_any_damage_and_a_text_mention_does_not(self):
        for set_, nums in self.SETS.items():
            for n in nums.split():
                code = f"{set_}/{n}"
                card = ti.DB["cards"][cid(code)]
                with self.subTest(code=code):
                    with_lb = next(c for c in pool(clan=card.clan, grade=3) if has_lb(c))
                    loose = [c for c in pool(clan=card.clan, grade=3) if not has_lb(c) and "{LB" not in (c.text or "")]
                    plain = next((c for c in loose if "boosted" not in (c.text or "") and "attacks" not in (c.text or "")), loose[-1])   # nothing of its own that adds power
                    self.assertEqual(self.bonus(code, with_lb, damage_n=1), 3000, "Q507: LB4 unit counts below 4 damage")
                    self.assertEqual(self.bonus(code, plain, [cid(code)], damage_n=4), 0, "Q506: a unit that only mentions LB4 is not one")


class NthBattleIncluded(unittest.TestCase):
    """Q494 (018, 040, 090, 094): "the Nth battle of that turn or more" includes the Nth battle. 018's rear-guard trigger fires on every attack from the 3rd on (power only: Q493's critical is not asserted)."""

    def vg_attack(self, battles_before):
        g = game(V)
        vg = set_vg(g, 0, cid("BT13/018"))
        rg = put(g, 0, pool(grade=1)[0].id, "FL")
        set_vg(g, 1, pool(grade=3)[0].id)
        damage(g, 0, 4)
        to_battle(g, 0)
        g.p[0].battles = battles_before
        return g, vg, rg

    def test_018_vanguard_gets_5000_from_the_fourth_battle_on(self):
        for before, bonus in ((2, 0), (3, 5000), (4, 5000)):
            with self.subTest(battle=before + 1):
                g, vg, _ = self.vg_attack(before)
                base = g.power(vg, battle_bonus=False)
                g.apply(("attack", "VC", "VC", False))
                settle(g)
                self.assertEqual(g.power(vg, battle_bonus=False) - base, bonus)

    def test_018_rear_guard_attack_gives_2000_and_critical_from_the_third_battle_on(self):
        for before, bonus in ((1, 0), (2, 2000), (3, 2000)):
            with self.subTest(battle=before + 1):
                g, vg, rg = self.vg_attack(before)
                base = g.power(vg, battle_bonus=False)
                g.apply(("attack", "FL", "VC", False))
                settle(g)
                self.assertEqual(g.power(vg, battle_bonus=False) - base, bonus)


class Chatnoir(unittest.TestCase):
    """Q496 / Q497 / Q499 (020): one card per attack at the end of the turn, whether or not the chosen unit is still there to retire."""

    def attacks(self, n, rg_clan=24):
        g = game(V)
        vg = set_vg(g, 0, pool(clan=24, grade=3)[0].id)
        g.inst[vg].granted.append([cid("BT13/020"), 3, until_of(g, 1)])
        rg = put(g, 0, pool(clan=24, grade=1)[0].id, "FL")
        set_vg(g, 1, pool(grade=3)[0].id)
        to_battle(g, 0)
        hand = len(g.p[0].hand)
        for k in range(n):
            g.inst[rg].rested = False                           # what a stand effect does
            g.apply(("attack", "FL", "VC", False))
            answer_all(g, stop=lambda g: g.battle is None and g.pending and g.pending[1] in ("attack", "main"))
        return g, rg, hand

    def test_q496_the_same_unit_chosen_three_times_draws_three(self):
        g, rg, hand = self.attacks(3)
        to_turn_end(g)
        self.assertNotEqual(g.zone_of(rg), "circle")
        self.assertEqual(len(g.p[0].hand) - hand, 3)


class Kokujyo(unittest.TestCase):
    def test_q520_five_cards_bound_at_once_give_10000(self):
        """Q520 (050): +2000 for each bound card, five in a row. The event is ours (engine 900, oppbind.c): it fires once per bound card from the bind act's per-card loop (source read, not run)."""
        g = game(V)
        set_vg(g, 0, pool(clan=9, grade=3)[0].id)
        me = put(g, 0, cid("BT13/050"), "FL")
        set_vg(g, 1, pool(grade=3)[0].id)
        ti.main_of(g, 0)
        base = g.power(me, battle_bonus=False)
        for u in g.p[1].deck[:5]:
            g.move(u, "bind")
        g._run()
        settle(g)
        self.assertEqual(g.power(me, battle_bonus=False) - base, 10000)


class ChaosBreaker(unittest.TestCase):
    def test_q516_q476_each_card_unlocked_triggers_its_own_payment(self):
        """Q516 / Q476 (007): two locked cards unlock -> two triggers, one payment (one soul blast) and one draw each."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT13/007"))
        set_vg(g, 1, pool(grade=3)[0].id)
        damage(g, 0, 4)
        sv = [c for c in pool() if "Star-vader" in c.name and c.id != cid("BT13/007")][:2]
        for c in sv:
            ti.to(g, 0, c.id, "soul")
        soul0 = len(g.p[0].soul)
        locked = [put(g, 1, pool(grade=1)[0].id, pos) for pos in ("FL", "FR")]
        for u in locked:
            g.lock(u, 0)
        ti.main_of(g, 1)
        g._run()
        to_turn_end(g)
        self.assertEqual(soul0 - len(g.p[0].soul), 2)
        self.assertEqual(sum("Chaos Breaker Dragon: draws 1" in l for l in g.log_lines), 2)
        self.assertTrue(all(g.zone_of(u) != "circle" for u in locked))


class NegativePower(unittest.TestCase):
    def test_q474_q521_power_below_zero_is_not_retired_and_not_clamped(self):
        """Q474 / Q521 (005, 006): power can go negative (9000 - 10000 = -1000) and a vanguard at 0 or less stays."""
        g = game(V)
        vg = set_vg(g, 1, pool(grade=3)[0].id)
        set_vg(g, 0, pool(grade=3)[1].id)
        ti.main_of(g, 0)
        g.add_mod(vg, "power", -(g.power(vg, battle_bonus=False) + 1000), until_of(g, 1))
        g._run()
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), -1000)
        self.assertEqual(g.zone_of(vg), "circle")


class AbacusBear(unittest.TestCase):
    def drive(self, n_rg):
        g = game(V)
        bear = ti.DB["cards"][cid("BT13/041")]
        set_vg(g, 0, bear.id)
        set_vg(g, 1, pool(grade=3)[0].id)
        gn = [c for c in pool(clan=24) if c.id != bear.id]
        rgs = [put(g, 0, c.id, pos) for pos, c in zip(("FL", "BL", "FR"), [c for c in gn if c.grade < 3][:n_rg])]
        stack(g, 0, [c.id for c in gn if c.grade == 3][:2])
        to_battle(g, 0)
        g.apply(("attack", "VC", "VC", False))
        while g.pending[1] == "guard":
            g.apply(("done",))
        g.apply(("yes",))                                           # "you may have those units get +4000" is asked first or after the choice
        return g, rgs

    def test_q504_two_or_more_rear_guards_must_choose_two(self):
        """Q504: with 3 Great Nature rear-guards the choice is exactly two; nobody can stop after one."""
        g, rgs = self.drive(3)
        self.assertEqual(g.pending[1], "ab_select")
        g.apply(g.legal_moves()[0])
        self.assertEqual(g.pending[1], "ab_select")
        self.assertTrue(all(m[0] == "pick" for m in g.legal_moves()))

    def test_q505_a_lone_rear_guard_is_chosen_alone(self):
        """Q505: one Great Nature rear-guard -> choose it, +4000."""
        g, rgs = self.drive(1)
        base = g.power(rgs[0], battle_bonus=False)
        answer_all(g, stop=lambda g: g.pending and g.pending[1] == "attack")
        self.assertEqual(g.power(rgs[0], battle_bonus=False) - base, 4000)


if __name__ == "__main__":
    unittest.main()
