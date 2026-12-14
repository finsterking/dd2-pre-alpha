"""Rules tests for vgsim, on small made-up decks (no game files needed), plus a smoke test on the real CPU decks
when the card cache can be built.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest discover -s vgsim/tests -t .
"""
import unittest

from vgsim import carddb as cdb
from vgsim.engine import Game
from vgsim.players import GreedyPlayer, RandomPlayer

STD, VIN = cdb.STANDARD, cdb.VINTAGE
EV_PLACED_GC, EV_ATTACKS, EV_RODE_UPON, EV_FORERUNNER = 6, 3, 5, 330
KW_SENTINEL, KW_ACTIVE_DAMAGE = 1, 26
Z_ATTACKED_UNIT, Z_THIS_CARD, Z_HAND = 0x250000, 0x230000, 0x40001
COST_CB = 1


def _full(st):
    """Tuple steps -> the field dicts interp.py reads (as carddb decodes real rows)."""
    out = []
    for s in st:
        out.append({
            "conditions": [{"kind": k, "zone": z, "count": n, "count_compare": cc} for k, z, n, cc in s["conditions"]],
            "costs": [{"cost": (a << 16) | t, "zone": Z_HAND if t == 3 else 0, "filters": 1 if f else 0,
                       "filter": f, "filter_value": v} for t, a, f, v in s["costs"]],
            "selects": [{"zone": z, "number": n} for z, n in s["selects"]],
            "effects": [{"action": a, "target": t, "amount": n, "duration": d} for a, t, n, d in s["effects"]]})
    return out


def ability(index, kind, events=(), steps=(), keyword=0, active_kind=0, active_value=0, flags=0):
    steps = list(steps)
    return cdb.Ability(index=index, kind=kind, circles=(), keyword=keyword, active_kind=active_kind,
                       active_value=active_value, flags=flags, events=tuple(events), steps=steps, source="test",
                       trig=[{"event": e, "filters": 0, "grade": 0} for e in events], st=_full(steps))


def step(conditions=(), costs=(), selects=(), effects=()):
    return {"conditions": list(conditions), "costs": list(costs), "selects": list(selects), "effects": list(effects)}


def card(cid, grade=1, power=8000, shield=5000, type=cdb.T_UNIT, trig=0, tpow=0, skill=0, persona=0, name=None,
         clan=1, reg=STD, abilities=()):
    return cdb.Card(id=cid, code=f"T/{cid:03d}", name=name or f"Card {cid}", reg=reg, nation=1, clan=clan, type=type,
                    grade=grade, skill=skill, persona=persona, trigger=trig, trigger_power=tpow, power=power,
                    shield=shield, para_kinds=(0,) * 8, limit=0, text="", mod=False, abilities=list(abilities))


SENTINEL_THEN = [ability(0, 1, keyword=KW_SENTINEL),
                 ability(1, 2, events=[EV_PLACED_GC], steps=[
                     step(selects=[(Z_ATTACKED_UNIT, 0x10001)], effects=[(13, 0x1b0000, 0, 2)]),
                     step(conditions=[(7, Z_HAND, 2, 1)], selects=[(Z_HAND, 0x10001)],
                          effects=[(27, 0x1b0000, 0, 0)])])]
SENTINEL_COST = [ability(0, 1, keyword=KW_SENTINEL),
                 ability(1, 2, events=[EV_PLACED_GC], steps=[
                     step(costs=[(3, 1, 16, 1)], selects=[(Z_ATTACKED_UNIT, 0x10001)],
                          effects=[(13, 0x1b0000, 0, 2)])])]
LB4_ON_ATTACK = [ability(0, 2, events=[EV_ATTACKS], keyword=KW_ACTIVE_DAMAGE, active_kind=1,
                         active_value=4, steps=[step(effects=[(1, 0x210000, 5000, 1)])])]
STARTER_DRAW = [ability(0, 2, events=[EV_RODE_UPON], steps=[step(conditions=[(1, 0, 0, 0)],
                                                                      effects=[(5, 1, 1, 0)])])]
FORERUNNER = [ability(0, 2, events=[EV_FORERUNNER], flags=0x10000,
                      steps=[step(selects=[(Z_THIS_CARD, 0x10002)], effects=[(4, 0x1b0000, 0, 0)])])]


def make_db(reg=STD):
    tp = 10000 if reg == STD else 5000
    sh = 15000 if reg == STD else 10000
    cards = [
        card(1, 0, 6000, 5000, skill=cdb.SK_BOOST, name="Starter", abilities=STARTER_DRAW),
        card(2, 0, 5000, 10000, skill=cdb.SK_BOOST, name="Forerunner", abilities=FORERUNNER),
        card(10, 1, 8000, 5000, skill=cdb.SK_BOOST, name="Booster"),
        card(11, 1, 8000, 5000, skill=cdb.SK_BOOST, name="Ride One"),
        card(20, 2, 10000, 5000, skill=cdb.SK_INTERCEPT, name="Interceptor"),
        card(21, 2, 10000, 5000, skill=cdb.SK_INTERCEPT, name="Ride Two"),
        card(30, 3, 13000, 0, skill=cdb.SK_TWIN, persona=1, name="Ace"),
        card(31, 3, 13000, 0, skill=cdb.SK_TWIN, persona=0, name="Other Three"),
        card(40, 0, 5000, sh, type=cdb.T_TRIGGER, trig=cdb.TR_CRIT, tpow=tp, skill=cdb.SK_BOOST, name="Crit"),
        card(41, 0, 5000, 5000, type=cdb.T_TRIGGER, trig=cdb.TR_DRAW, tpow=tp, skill=cdb.SK_BOOST, name="Draw"),
        card(42, 0, 5000, sh, type=cdb.T_TRIGGER, trig=cdb.TR_FRONT, tpow=tp, skill=cdb.SK_BOOST, name="Front"),
        card(43, 0, 5000, sh, type=cdb.T_TRIGGER, trig=cdb.TR_HEAL, tpow=tp, skill=cdb.SK_BOOST, name="Heal"),
        card(44, 0, 5000, 50000, type=cdb.T_TRIGGER, trig=cdb.TR_OVER, tpow=cdb.OVER_POWER, skill=cdb.SK_BOOST,
             name="Over"),
        card(45, 0, 5000, sh, type=cdb.T_TRIGGER, trig=cdb.TR_STAND, tpow=tp, skill=cdb.SK_BOOST, name="Stand"),
        card(46, 0, 5000, sh, type=cdb.T_TRIGGER, trig=cdb.TR_CRIT, tpow=tp, skill=cdb.SK_BOOST, clan=2,
             name="Other Clan Crit"),
        card(50, 0, 5000, 10000, skill=cdb.SK_BOOST, name="Plain Zero"),
        card(60, 1, 6000, 0, skill=cdb.SK_BOOST, name="Sentinel Then", abilities=SENTINEL_THEN),
        card(61, 1, 6000, 0, skill=cdb.SK_BOOST, name="Sentinel Cost", abilities=SENTINEL_COST),
        card(62, 1, 8000, 5000, clan=2, name="Other Clan"),
        card(70, 1, 0, 0, type=cdb.T_ORDER, name="Order",
             abilities=[ability(0, 4, steps=[step(costs=[(COST_CB, 1, 0, 0)])])]),
        card(80, 1, 8000, 5000, skill=cdb.SK_BOOST, name="LB Attacker", abilities=LB4_ON_ATTACK),
    ]
    for c in cards:
        c.reg = reg
    return {c.id: c for c in cards}


def make_deck(reg=STD, main=None, starter=1):
    main = list(main) if main else [10] * 50
    ride = [11, 21, 30] if reg == STD else []
    return cdb.Deck(recipe=0, reg=reg, name="test deck", starter=starter, main=main, ride=ride, ai_file=0,
                    problems=[])


def new_game(reg=STD, main0=None, main1=None, first=0, starter0=1, starter1=1):
    g = Game(make_db(reg), make_deck(reg, main0, starter0), make_deck(reg, main1, starter1), seed=7, first=first)
    g.apply(("mulligan", ()))
    g.apply(("mulligan", ()))
    return g


def take(g, i, cid):
    """A uid of card cid owned by player i, preferring the deck; a new copy at the bottom of the deck if none."""
    pl = g.p[i]
    for zone in (pl.deck, pl.hand, pl.drop, pl.soul, pl.damage, pl.ride_deck):
        for u in reversed(zone):
            if g.inst[u].cid == cid:
                return u
    u = g._new(cid, i)
    pl.deck.insert(0, u)
    g.inst[u].zone = "deck"
    return u


def to_battle(g, tp=0, turn=3):
    """Jump to the start of tp's battle phase (no pending decision left from earlier)."""
    g.turn, g.tp, g.pending, g.battle, g.trig = turn, tp, None, None, None
    g.phase = "battle_start"
    g._run()


def stack(g, i, cids):
    """Put cards on top of player i's deck; the last cid ends up on top."""
    for cid in cids:
        g.move(take(g, i, cid), "deck_top")


def set_vg(g, i, cid):
    u = take(g, i, cid)
    old = g.vg(i)
    g.move(u, "circle", "VC")
    g.move(old, "soul")
    return u


def damage(g, i, n, cid=10):
    for _ in range(n):
        g.move(take(g, i, cid), "damage")


def guard_done(g):
    while g.pending and g.pending[1] == "guard":
        g.apply(("done",))


class TestTriggers(unittest.TestCase):
    def attack_vg(self, g, top):
        """P1's grade 3 vanguard attacks; a standing FL unit keeps the turn going (and gives trigger choices,
        with one legal choice the engine resolves a trigger by itself)."""
        set_vg(g, 0, 30)
        set_vg(g, 1, 31)
        if g.p[0].circles["FL"] is None:
            g.move(take(g, 0, 50), "circle", "FL")
        stack(g, 0, top)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        guard_done(g)

    def test_critical_trigger_adds_damage(self):
        g = new_game(main0=[10] * 46 + [40, 40, 50, 50], main1=[50] * 50)
        self.attack_vg(g, [50, 40])            # first check: crit (top), second: plain
        self.assertEqual(g.pending[1], "trigger")
        a, b = g.vg(0), g.vg(0)
        g.apply(("trigger", a, b))
        self.assertEqual(g.crit(g.vg(0)), 2)
        self.assertEqual(g.pending[1], "attack")
        self.assertEqual(len(g.p[1].damage), 2)

    def test_draw_trigger_draws_and_powers(self):
        g = new_game(main0=[10] * 46 + [41, 50, 50, 50], main1=[50] * 50)
        hand = len(g.p[0].hand)
        self.attack_vg(g, [50, 41])
        vg = g.vg(0)
        g.apply(("trigger", None, vg))
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 10000)
        self.assertEqual(len(g.p[0].hand), hand + 3)       # trigger draw + both drive cards (twin drive)

    def test_front_trigger_powers_front_row(self):
        g = new_game(main0=[10] * 46 + [42, 20, 20, 50], main1=[50] * 50)
        fl = take(g, 0, 20)
        g.move(fl, "circle", "FL")
        back = take(g, 0, 10)
        g.move(back, "circle", "BL")
        self.attack_vg(g, [50, 42])
        self.assertEqual(g.power(fl, battle_bonus=False), 20000)
        self.assertEqual(g.power(back, battle_bonus=False), 8000)

    def test_heal_only_when_damage_not_lower(self):
        g = new_game(main0=[10] * 44 + [43, 43, 50, 50, 50, 50], main1=[50] * 50)
        damage(g, 0, 2)
        damage(g, 1, 3, cid=50)
        self.attack_vg(g, [50, 43])
        vg = g.vg(0)
        moves = g.legal_moves()
        self.assertTrue(all(m[1] is None for m in moves), "2 damage vs 3: no heal")
        g.apply(("trigger", None, vg))
        self.assertEqual(len(g.p[0].damage), 2)
        g2 = new_game(main0=[10] * 44 + [43, 43, 50, 50, 50, 50], main1=[50] * 50)
        damage(g2, 0, 3)
        damage(g2, 1, 2, cid=50)
        self.attack_vg(g2, [50, 43])
        moves = g2.legal_moves()
        self.assertTrue(all(m[1] is not None for m in moves), "3 damage vs 2: must heal")
        g2.apply(moves[0])
        self.assertEqual(len(g2.p[0].damage), 2)

    def test_stand_trigger_stands_rear_guard(self):
        g = new_game(main0=[10] * 46 + [45, 20, 50, 50], main1=[50] * 50)
        set_vg(g, 0, 30)
        set_vg(g, 1, 31)
        fl = take(g, 0, 20)
        g.move(fl, "circle", "FL")
        stack(g, 0, [50, 45])
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        guard_done(g)
        self.assertTrue(g.inst[fl].rested)
        g.apply(("attack", "VC", "VC", False))
        guard_done(g)
        g.apply(("trigger", fl, g.vg(0)))
        self.assertFalse(g.inst[fl].rested)

    def test_over_trigger_drive_and_damage(self):
        g = new_game(main0=[10] * 46 + [44, 50, 50, 50], main1=[10] * 46 + [44, 50, 50, 50])
        hand = len(g.p[0].hand)
        self.attack_vg(g, [50, 44])
        vg = g.vg(0)
        g.apply(("trigger", None, vg))
        self.assertEqual(len(g.p[0].removed), 1)
        self.assertGreaterEqual(g.power(vg, battle_bonus=False), cdb.OVER_POWER)
        self.assertEqual(len(g.p[0].hand), hand + 2)       # over draw + the other drive card
        # damage check: an over trigger is removed from the game instead of becoming damage
        g2 = new_game(main0=[50] * 50, main1=[10] * 46 + [44, 50, 50, 50])
        set_vg(g2, 0, 31)
        set_vg(g2, 1, 31)
        stack(g2, 0, [50, 50])
        stack(g2, 1, [44])
        to_battle(g2)
        g2.apply(("attack", "VC", "VC", False))
        guard_done(g2)                      # one unit: the engine gives the +100M to it by itself
        self.assertEqual(len(g2.p[1].damage), 0)
        self.assertEqual(len(g2.p[1].removed), 1)


class TestGuardMath(unittest.TestCase):
    def setup_attack(self, reg=STD, main1=None):
        g = new_game(reg, main0=[50] * 50, main1=main1 or [10] * 40 + [40] * 4 + [60] * 3 + [61] * 3)
        set_vg(g, 0, 31)                    # 13000, twin drive
        set_vg(g, 1, 21)                    # 10000
        stack(g, 0, [50, 50])               # no triggers
        to_battle(g)
        return g

    def test_tie_hits(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        set_vg(g, 1, 31)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        guard_done(g)
        while g.pending and g.pending[1] == "trigger":
            g.apply(g.legal_moves()[0])
        self.assertEqual(len(g.p[1].damage), 1)

    def test_shield_stops_hit(self):
        g = self.setup_attack()
        g.apply(("attack", "VC", "VC", False))
        guard = take(g, 1, 40)
        g.move(guard, "hand")
        g.apply(("guard", guard))           # 10000 + 15000 = 25000 > 13000
        self.assertEqual(g.power(g.vg(1)), 25000)
        g.apply(("done",))
        self.assertEqual(len(g.p[1].damage), 0)
        self.assertIn(guard, g.p[1].drop)   # guardians retire after the battle

    def test_shield_one_short_is_hit(self):
        g = new_game(main0=[50] * 50, main1=[10] * 50)
        set_vg(g, 0, 30)                    # 13000
        set_vg(g, 1, 10)                    # 8000
        stack(g, 0, [50, 50])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        guard = [u for u in g.p[1].hand if g.inst[u].cid == 10][0]
        g.apply(("guard", guard))           # 8000 + 5000 = 13000 = attacker: hit
        g.apply(("done",))
        self.assertEqual(len(g.p[1].damage), 1)

    def test_boost_adds_power(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        bc = take(g, 0, 10)
        g.move(bc, "circle", "BC")
        to_battle(g)
        self.assertIn(("attack", "VC", "VC", True), g.legal_moves())
        g.apply(("attack", "VC", "VC", True))
        self.assertEqual(g.power(g.vg(0)), 13000 + 8000)
        self.assertTrue(g.inst[bc].rested)

    def test_intercept(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        set_vg(g, 1, 21)
        fl = take(g, 1, 20)
        g.move(fl, "circle", "FL")
        stack(g, 0, [50, 50])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        self.assertIn(("intercept", "FL"), g.legal_moves())
        g.apply(("intercept", "FL"))
        self.assertEqual(g.power(g.vg(1)), 15000)
        g.apply(("done",))
        self.assertEqual(len(g.p[1].damage), 0)
        self.assertIn(fl, g.p[1].drop)
        self.assertIsNone(g.p[1].circles["FL"])

    def test_attacked_unit_cannot_intercept(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        fl = take(g, 1, 20)
        g.move(fl, "circle", "FL")
        to_battle(g)
        g.apply(("attack", "VC", "FL", False))
        self.assertNotIn(("intercept", "FL"), g.legal_moves())

    def test_sentinel_then_standard(self):
        g = self.setup_attack(STD)
        g.apply(("attack", "VC", "VC", False))
        pg = take(g, 1, 60)
        g.move(pg, "hand")
        for _ in range(2):
            g.move(take(g, 1, 10), "hand")
        g.apply(("guard", pg))
        self.assertTrue(g.has_status(g.vg(1), "cant_be_hit"))
        self.assertEqual(g.pending[1], "ab_select")      # 2+ cards in hand: discard one
        g.apply(g.legal_moves()[0])
        g.apply(("done",))
        self.assertEqual(len(g.p[1].damage), 0)

    def test_sentinel_cost_vintage_clan_filter(self):
        g = new_game(VIN, main0=[50] * 50, main1=[10] * 40 + [62] * 5 + [61] * 5)
        set_vg(g, 0, 31)
        set_vg(g, 1, 21)
        stack(g, 0, [50, 50])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        pg = take(g, 1, 61)
        g.move(pg, "hand")
        other = take(g, 1, 62)
        g.move(other, "hand")              # clan 2: cannot pay the clan-1 cost
        g.apply(("guard", pg))
        self.assertNotEqual(g.pending[1], "ab_use")       # the clan-1 cost cannot be paid: nothing to ask
        self.assertFalse(g.has_status(g.vg(1), "cant_be_hit"))
        g2 = new_game(VIN, main0=[50] * 50, main1=[10] * 45 + [61] * 5)
        set_vg(g2, 0, 31)
        set_vg(g2, 1, 21)
        stack(g2, 0, [50, 50])
        to_battle(g2)
        g2.apply(("attack", "VC", "VC", False))
        pg = take(g2, 1, 61)
        g2.move(pg, "hand")
        g2.apply(("guard", pg))
        self.assertEqual(g2.pending[1], "ab_use")          # "you may pay the cost"
        g2.apply(("yes",))
        if g2.pending[1] == "ab_cost":
            g2.apply(g2.legal_moves()[0])
        self.assertTrue(g2.has_status(g2.vg(1), "cant_be_hit"))
        g2.apply(("done",))
        self.assertEqual(len(g2.p[1].damage), 0)


THIS_UNIT = 0x210000
COST_STEP0 = [ability(0, 2, events=[EV_ATTACKS], steps=[                 # "[CB1] you may pay. If you do, +1000 and +10000"
    step(costs=[(COST_CB, 1, 0, 0)], effects=[(1, THIS_UNIT, 1000, 1)]),
    step(effects=[(1, THIS_UNIT, 10000, 1)])])]
COST_STEP1 = [ability(0, 2, events=[EV_ATTACKS], steps=[                 # +1000, then a CB1 step (+10000), then +100
    step(effects=[(1, THIS_UNIT, 1000, 1)]),
    step(costs=[(COST_CB, 1, 0, 0)], effects=[(1, THIS_UNIT, 10000, 1)]),
    step(effects=[(1, THIS_UNIT, 100, 1)])])]


class TestVintageOldRules(unittest.TestCase):
    """Rules the exe keeps old in Vintage fights only (g+0x6A4 == 2), notes/rules/rules_history_20261112.md."""

    def attack(self, reg, top=(50, 50), new=False):
        g = new_game(reg, main0=[50] * 50, main1=[50] * 50)
        g.vintage_new = new                                # Options > Vintage Rules (vintrules.c)
        set_vg(g, 0, 30)
        set_vg(g, 1, 21)                                   # grade 2 vanguard guards
        stack(g, 0, list(top))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        return g

    def test_guardian_grade_at_most_vanguard_in_vintage(self):
        for reg, three_ok in ((VIN, False), (STD, True)):
            g = self.attack(reg)
            three, one = take(g, 1, 31), take(g, 1, 10)
            g.move(three, "hand")
            g.move(one, "hand")
            guards = {m[1] for m in g.legal_moves() if m[0] == "guard"}
            self.assertIn(one, guards)
            self.assertEqual(three in guards, three_ok, reg)

    def test_vintage_trigger_needs_a_unit_of_its_clan(self):
        g = self.attack(VIN, top=(50, 46))                 # the clan 2 crit is checked first; all units are clan 1
        self.assertNotEqual(g.pending[1], "trigger")
        guard_done(g)
        self.assertEqual(len(g.p[1].damage), 1)
        g = self.attack(VIN, top=(50, 40))                 # same-clan crit (one unit: it resolves by itself)
        guard_done(g)
        self.assertEqual(len(g.p[1].damage), 2)

    def test_new_vintage_rules_guard_any_grade_and_triggers_without_clan(self):
        g = self.attack(VIN, new=True)
        three = take(g, 1, 31)
        g.move(three, "hand")
        self.assertIn(three, {m[1] for m in g.legal_moves() if m[0] == "guard"})
        g = self.attack(VIN, top=(50, 46), new=True)       # the other-clan crit works under NEW
        guard_done(g)
        self.assertEqual(len(g.p[1].damage), 2)


class TestCostDecline(unittest.TestCase):
    """exe: an AUTO's step-0 cost is paid by FightActAbilityResolveAbility (state 3, 0x1403261b0) before the steps
    run; not paid -> state 6, the whole ability ends. A later step's cost is paid in FightActAbilityActivate (state 4);
    not paid -> only that step is skipped. 504 retail AUTOs with a step-0 cost have later steps without a condition."""

    def attack_with(self, abilities, answer):
        cid = 90 if abilities is COST_STEP0 else 91        # the engine caches a card id's AUTOs (_EVMAP)
        db = make_db(VIN)
        db[cid] = card(cid, 3, 10000, 0, skill=cdb.SK_TWIN, name="Cost Holder", reg=VIN, abilities=abilities)
        g = Game(db, make_deck(VIN, [50] * 50), make_deck(VIN, [50] * 50), seed=7, first=0)
        g.apply(("mulligan", ()))
        g.apply(("mulligan", ()))
        vg = set_vg(g, 0, cid)
        damage(g, 0, 2, cid=50)
        stack(g, 0, [50, 50])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        while g.pending and g.pending[0] == 0 and g.pending[1].startswith("ab_"):
            g.apply((answer,) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return g.power(vg, battle_bonus=False)

    def test_declined_step0_cost_ends_the_whole_ability(self):
        self.assertEqual(self.attack_with(COST_STEP0, "no"), 10000)
        self.assertEqual(self.attack_with(COST_STEP0, "yes"), 21000)

    def test_declined_later_cost_skips_only_its_step(self):
        self.assertEqual(self.attack_with(COST_STEP1, "no"), 11100)
        self.assertEqual(self.attack_with(COST_STEP1, "yes"), 21100)


OPPONENT_UNLOCKED = 242 | (0x101 << 16)             # event 242 + our marker 0x101 (the unlocked card is the opponent's)
CHOOSE_UNLOCKED = [ability(0, 2, events=[OPPONENT_UNLOCKED], steps=[   # Chaos Breaker's shape since engine 10.6.94
    step(conditions=[(1062, 0, 0, 0)], costs=[(COST_CB, 1, 0, 0)], effects=[(174, 0x2E0000, 0, 0)]),
    step(selects=[(0x3F0000, 0x10001)], effects=[(15, 0x1B0000, 0, 0)])])]


class TestChooseUnlocked(unittest.TestCase):
    """Engine 10.6.94 (unlocktarget.c): action 174 on 0x2e0000 remembers every unit noted for this card's unlock that can
    still be reached, and the player chooses one (select 0x3F); each activation, not the oldest unit first."""

    def test_player_chooses_which_unlocked_unit(self):
        from vgsim import interp as ip
        old = ip._ENGINE
        ip._ENGINE = 94
        try:
            db = make_db(VIN)
            db[93] = card(93, 3, 10000, 0, skill=cdb.SK_TWIN, name="Unlock Breaker", reg=VIN, abilities=CHOOSE_UNLOCKED)
            g = Game(db, make_deck(VIN, [50] * 50), make_deck(VIN, [10] * 50), seed=7, first=0)
            g.apply(("mulligan", ()))
            g.apply(("mulligan", ()))
            set_vg(g, 0, 93)
            damage(g, 0, 2, cid=50)
            fl = take(g, 1, 10)
            g.move(fl, "circle", "FL")
            fr = take(g, 1, 10)
            g.move(fr, "circle", "FR")
            g.inst[fl].locked = g.inst[fr].locked = True
            g.turn, g.tp, g.pending, g.battle, g.trig, g.phase = 4, 1, None, None, None, "end"
            g._run()
            offered = []
            while g.pending and g.pending[0] == 0:
                kind = g.pending[1]
                moves = g.legal_moves()
                if kind == "ab_select":
                    offered.append(sorted(m[1] for m in moves if m[0] == "pick"))
                    g.apply(("pick", fr) if ("pick", fr) in moves else ("pick", fl))
                else:
                    g.apply(("yes",) if kind == "ab_use" else moves[0])
            self.assertEqual(offered, [sorted([fl, fr])])            # both; then the one left needs no choice
            self.assertEqual(g.zone_of(fr), "drop")
            self.assertEqual(g.zone_of(fl), "drop")
        finally:
            ip._ENGINE = old


class TestDamageAndLosing(unittest.TestCase):
    def test_rear_guard_hit_is_retired_no_damage(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        fl = take(g, 1, 50)
        g.move(fl, "circle", "FL")
        to_battle(g)
        g.apply(("attack", "VC", "FL", False))
        guard_done(g)
        self.assertIn(fl, g.p[1].drop)
        self.assertEqual(len(g.p[1].damage), 0)

    def test_sixth_damage_loses(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 31)
        damage(g, 1, 5, cid=50)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        guard_done(g)
        self.assertTrue(g.over)
        self.assertEqual(g.winner, 0)
        self.assertEqual(g.end_reason, "6 damage")

    def test_heal_on_sixth_damage_check_survives(self):
        g = new_game(main0=[50] * 50, main1=[50] * 45 + [43] * 5)
        set_vg(g, 0, 31)
        damage(g, 0, 5, cid=50)
        damage(g, 1, 5, cid=50)
        stack(g, 0, [50, 50])
        stack(g, 1, [43])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        guard_done(g)
        self.assertEqual(g.pending[1], "trigger")
        heal = [m for m in g.legal_moves() if m[1] is not None][0]
        g.apply(heal)
        self.assertFalse(g.over)
        self.assertEqual(len(g.p[1].damage), 5)

    def test_deck_out_loses(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50, first=0)
        # P2's turn comes next: leave P2 one card, the draw empties the deck
        for u in list(g.p[1].deck)[1:]:
            g.move(u, "drop")
        g.apply(("end",)) if g.pending[1] == "main" else None
        while not g.over and g.tp == 0:
            g.apply(g.legal_moves()[-1])
        self.assertTrue(g.over)
        self.assertEqual(g.winner, 0)
        self.assertEqual(g.end_reason, "no cards left in the deck")


class TestRides(unittest.TestCase):
    def test_grade_limited_rides_vintage(self):
        g = new_game(VIN, main0=[10] * 10 + [21] * 10 + [30] * 10 + [50] * 20, main1=[50] * 50)
        self.assertEqual(g.pending[1], "ride")
        grades = {g.card(m[1]).grade for m in g.legal_moves() if m[0] == "ride"}
        self.assertTrue(grades <= {0, 1}, grades)          # grade 0 vanguard: same grade or +1
        set_vg(g, 0, 21)
        moves = g._ride_moves(0)
        grades = {g.card(m[1]).grade for m in moves if m[0] == "ride"}
        self.assertTrue(grades <= {2, 3})
        self.assertFalse(any(m[0] == "ride_deck" for m in moves))

    def test_ride_deck_costs_a_discard_and_exactly_plus_one(self):
        g = new_game(STD, main0=[50] * 50, main1=[50] * 50)
        moves = g.legal_moves()
        rd = [m for m in moves if m[0] == "ride_deck"]
        self.assertTrue(rd)
        self.assertTrue(all(g.card(m[1]).grade == 1 for m in rd))
        hand = len(g.p[0].hand)
        g.apply(rd[0])
        self.assertEqual(len(g.p[0].hand), hand - 1)
        self.assertEqual(g.card(g.vg(0)).grade, 1)
        self.assertEqual(len(g.p[0].ride_deck), 2)
        self.assertEqual(len(g.p[0].soul), 1)

    def test_persona_ride(self):
        g = new_game(STD, main0=[30] * 5 + [50] * 45, main1=[50] * 50)
        set_vg(g, 0, 30)
        ace = take(g, 0, 30)
        g.move(ace, "hand")
        fl = take(g, 0, 50)
        g.move(fl, "circle", "FL")
        g.turn, g.tp, g.pending, g.phase = 5, 0, None, "ride"
        g._run()
        hand = len(g.p[0].hand)
        g.apply(("ride", ace))
        self.assertEqual(g.p[0].persona_turn, 5)
        self.assertEqual(len(g.p[0].hand), hand)            # -1 ridden, +1 persona draw
        self.assertEqual(g.power(fl, battle_bonus=False), 5000 + 10000)
        self.assertEqual(g.power(g.vg(0), battle_bonus=False), 13000 + 10000)

    def test_no_persona_ride_from_ride_deck(self):
        g = new_game(STD, main0=[50] * 50, main1=[50] * 50)
        set_vg(g, 0, 21)
        g.turn, g.tp, g.pending, g.phase = 5, 0, None, "ride"
        g._run()
        g.apply([m for m in g.legal_moves() if m[0] == "ride_deck"][0])
        self.assertEqual(g.p[0].persona_turn, 0)

    def test_starter_draws_when_second(self):
        g = new_game(STD, main0=[50] * 50, main1=[50] * 50, first=0)
        hand = len(g.p[0].hand)
        g.apply([m for m in g.legal_moves() if m[0] == "ride_deck"][0])
        self.assertEqual(len(g.p[0].hand), hand - 1)          # P1 went first: only the ride-deck discard
        g.apply(("end",))
        hand = len(g.p[1].hand)
        g.apply([m for m in g.legal_moves() if m[0] == "ride_deck"][0])
        self.assertEqual(len(g.p[1].hand), hand - 1 + 1)      # went second: the starter draws

    def test_g_assist_vintage_only(self):
        g = new_game(VIN, main0=[50] * 45 + [10] * 5, main1=[50] * 50, first=0)
        hand = [u for u in g.p[0].hand]
        if any(g.card(u).grade == 1 for u in hand):     # make sure the hand has no grade 1
            for u in hand:
                g.move(u, "drop")
            for _ in range(5):
                g.move(take(g, 0, 50), "hand")
        stack(g, 0, [10, 50, 50])                       # a grade 1 in the top 5 after the draw
        g.turn, g.tp, g.pending, g.phase = 0, 1, None, "turn_start"
        g.first = 0
        g._run()
        self.assertEqual(g.pending[1], "g_assist")
        pick = [m for m in g.legal_moves() if m[0] == "g_assist" and m[1] is not None]
        self.assertTrue(pick)
        g.apply(pick[0])
        self.assertEqual(g.pending[1], "g_remove")
        before = len(g.p[0].hand)
        g.apply(g.legal_moves()[0])
        self.assertEqual(len(g.p[0].hand), before - 2)
        self.assertEqual(len(g.p[0].removed), 2)
        self.assertEqual(g.pending[1], "ride")
        g2 = new_game(STD, main0=[50] * 50, main1=[50] * 50)
        self.assertNotEqual(g2.pending[1], "g_assist")  # a ride deck skips the step (9.5.1)

    def test_no_g_assist_with_next_grade_in_hand(self):
        g = new_game(VIN, main0=[10] * 50, main1=[50] * 50)
        self.assertEqual(g.pending[1], "ride")

    def test_forerunner_same_clan(self):
        g = new_game(VIN, main0=[10] * 50, main1=[50] * 50, starter0=2)
        g.apply([m for m in g.legal_moves() if m[0] == "ride"][0])
        self.assertEqual(g.pending[1], "ab_use")            # optional ability (flags 0x10000): yes / no
        g.apply(("yes",))
        g.apply(("pick", g.pending[2]["frame"].holder))
        self.assertEqual(g.pending[1], "ab_circle")
        g.apply(("circle", "BC"))
        self.assertEqual(g.card(g.p[0].circles["BC"]).id, 2)


class TestMainPhase(unittest.TestCase):
    def test_first_player_cannot_attack_turn_one(self):
        g = new_game(main0=[50] * 50, main1=[50] * 50)
        g.apply([m for m in g.legal_moves() if m[0] == "ride_deck"][0])
        g.apply(("end",))
        self.assertEqual(g.turn, 2)
        self.assertEqual(g.tp, 1)

    def test_call_grade_limit(self):
        g = new_game(VIN, main0=[21] * 25 + [10] * 25, main1=[50] * 50)
        g.apply(("pass",)) if g.pending[1] == "ride" else None
        for m in g.legal_moves():
            if m[0] == "call":
                self.assertLessEqual(g.card(m[1]).grade, g.vg_grade(0))

    def test_one_order_per_turn_and_cost(self):
        g = new_game(STD, main0=[70] * 10 + [50] * 40, main1=[50] * 50)
        damage(g, 0, 2, cid=50)
        g.apply([m for m in g.legal_moves() if m[0] == "ride_deck"][0])
        for _ in range(2):
            g.move(take(g, 0, 70), "hand")
        orders = [m for m in g.legal_moves() if m[0] == "order"]
        self.assertTrue(orders)
        g.apply(orders[0])
        if g.pending and g.pending[1] == "ab_cost":       # the game asks which damage card pays the CB (softness item 2)
            g.apply(next(m for m in g.legal_moves() if m[0] == "cost"))
        self.assertEqual(sum(1 for u in g.p[0].damage if g.inst[u].face_down), 1)   # CB1 paid
        self.assertFalse([m for m in g.legal_moves() if m[0] == "order"])

    def test_limit_break_gate(self):
        g = new_game(VIN, main0=[50] * 50, main1=[50] * 50)
        g.move(take(g, 0, 80), "circle", "FL")
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        self.assertNotIn(("T/080", 0), g.stats["abilities"])        # 0 damage: Limit Break 4 not met
        guard_done(g)
        g2 = new_game(VIN, main0=[50] * 50, main1=[50] * 50)
        damage(g2, 0, 4, cid=50)
        g2.move(take(g2, 0, 80), "circle", "FL")
        to_battle(g2)
        g2.apply(("attack", "FL", "VC", False))
        self.assertEqual(g2.stats["abilities"].get(("T/080", 0)), 1)
        self.assertTrue(g2.limit_break(0))


class TestStateAndPlayers(unittest.TestCase):
    def test_clone_is_independent(self):
        g = new_game(main0=[10] * 50, main1=[10] * 50)
        c = g.clone()
        c.apply(c.legal_moves()[0])
        self.assertNotEqual(c.stats["decisions"], g.stats["decisions"])
        self.assertIs(c.db, g.db)
        g.validate()
        c.validate()

    def test_random_and_greedy_fights_keep_invariants(self):
        main = [10] * 12 + [20] * 10 + [30] * 6 + [60] * 4 + [40] * 6 + [41] * 4 + [43] * 4 + [45] * 2 + [70] * 2
        for reg in (STD, VIN):
            for k in range(30):
                g = Game(make_db(reg), make_deck(reg, main), make_deck(reg, main), seed=k, first=k % 2, log=False)
                agents = [RandomPlayer(k), GreedyPlayer(k)] if k % 2 else [GreedyPlayer(k), RandomPlayer(k)]
                while not g.over:
                    g.apply(agents[g.decider].choose(g, g.legal_moves()))
                    g.validate()
                self.assertIn(g.winner, (0, 1, -1))


class TestRealDecks(unittest.TestCase):
    """The milestone decks from the game data (skipped when the game files are not there)."""

    @classmethod
    def setUpClass(cls):
        try:
            cls.db = cdb.load_db()
        except Exception as e:                       # noqa: BLE001
            raise unittest.SkipTest(f"card cache unavailable: {e}")

    def test_decks_are_legal_sizes(self):
        for reg, rid in ((VIN, 290), (VIN, 291), (STD, 432), (STD, 34)):
            d = cdb.load_deck(rid, reg, self.db)
            self.assertFalse(d.problems, d.problems)
            self.assertEqual(len(d.main), 49 if reg == VIN else 50)
            trig = sum(1 for c in d.main if self.db["cards"][c].is_trigger)
            self.assertEqual(trig, 16, (rid, trig))
            if reg == STD:
                self.assertEqual([self.db["cards"][c].grade for c in d.ride], [1, 2, 3])

    def test_real_fights(self):
        from vgsim.runner import play
        for reg, a, b in ((VIN, 290, 291), (STD, 432, 34)):
            d0, d1 = cdb.load_deck(a, reg, self.db), cdb.load_deck(b, reg, self.db)
            for k in range(10):
                g = play(self.db, d0, d1, [GreedyPlayer(k), RandomPlayer(k)], seed=k, first=k % 2, log=False,
                         check=True)
                self.assertTrue(g.over)


if __name__ == "__main__":
    unittest.main()
