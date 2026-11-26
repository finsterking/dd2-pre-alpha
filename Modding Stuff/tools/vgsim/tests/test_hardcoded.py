"""The hand-written abilities (hardcoded.py) and the AUTO-order decision, on the real decks (skipped without the
card cache).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_hardcoded
"""
import unittest

from vgsim import carddb as cdb
from vgsim import hardcoded
from vgsim.tests.test_interp import S, damage, game, main_of, put, set_vg, settle, to
from vgsim.tests.test_rules import take, to_battle

BISCOTTI, SEA_RUMBLE, HAKUSUI = 6110, 6113, 12414
GRAMGRACE, ROROWA, DFYN, GRATIAS, PALLADIUM, FFERNBAEL, PLANT = 12500, 2811, 363, 4032, 3144, 13073, 2890


def setUpModule():
    from vgsim.tests import test_interp
    try:
        test_interp.DB = cdb.load_db()         # the borrowed helpers read test_interp's module global
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def record(kind_wanted, choose=None):
    """A pick() for settle() that records the options of one prompt kind and answers with choose(options)."""
    seen = []

    def pick(g, kind, moves):
        if kind == kind_wanted:
            seen.append(list(moves))
            return choose(g, moves) if choose else None
        return None
    pick.seen = seen
    return pick


class Biscotti(unittest.TestCase):
    def test_guard_from_hand_draws_for_cb1(self):
        g = game(S, first=1)
        set_vg(g, 1, ROROWA)
        set_vg(g, 0, GRAMGRACE)
        damage(g, 0, 1)
        bi = to(g, 0, BISCOTTI, "hand")
        to_battle(g, tp=1, turn=4)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        hand = len(g.p[0].hand)
        g.apply(("guard", bi))
        self.assertEqual(g.pending[1], "ab_use")          # "you may pay [CB1 or EB3]"
        settle(g)
        self.assertEqual(len(g.p[0].hand), hand)          # -1 guard, +1 draw
        self.assertEqual(sum(1 for u in g.p[0].damage if g.inst[u].face_down), 1)
        self.assertEqual(g.stats["abilities"].get(("DZ-BT01/011", 0)), 1)

    def test_ride_deck_discard_draws(self):
        g = game(S)                                       # P1's first ride is pending
        damage(g, 0, 1)
        bi = to(g, 0, BISCOTTI, "hand")
        hand = len(g.p[0].hand)
        rd = next(m for m in g.legal_moves() if m[0] == "ride_deck" and m[2] == bi)
        g.apply(rd)
        settle(g)
        self.assertEqual(g.zone_of(bi), "drop")
        self.assertEqual(len(g.p[0].hand), hand)          # -1 discarded for the ride, +1 drawn
        self.assertEqual(g.stats["abilities"].get(("DZ-BT01/011", 0)), 1)

    def test_no_cost_no_prompt(self):
        g = game(S)                                       # 0 damage, 0 energy: the cost cannot be paid
        bi = to(g, 0, BISCOTTI, "hand")
        hand = len(g.p[0].hand)
        g.apply(next(m for m in g.legal_moves() if m[0] == "ride_deck" and m[2] == bi))
        self.assertNotEqual(g.pending[1] if g.pending else None, "ab_use")
        self.assertEqual(len(g.p[0].hand), hand - 1)

    def _placed_after_persona(self, option):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        damage(g, 0, 1)
        main_of(g, 0)
        g.p[0].persona_turn = g.turn
        bi = to(g, 0, BISCOTTI, "hand")
        top3 = [take(g, 0, c) for c in (1101, 1946, 3189)]
        for u in top3:
            g.move(u, "deck_top")                         # 3189 ends on top
        chosen = top3[1]
        picks = record("ab_select", lambda g_, ms: ("pick", chosen))
        opts = record("ab_option", lambda g_, ms: ("option", option))
        g.call(bi, "FL")
        settle(g, lambda g_, k, ms: picks(g_, k, ms) or opts(g_, k, ms))
        self.assertEqual(sorted(m[1] for m in picks.seen[0] if m[0] == "pick"), sorted(top3))
        self.assertIn(("stop",), picks.seen[0])            # "up to one"
        return g, chosen, [u for u in top3 if u != chosen]

    def test_placed_after_persona_ride_look_top(self):
        g, chosen, rest = self._placed_after_persona(0)
        self.assertEqual(g.p[0].deck[-1], chosen)         # the chosen card on top
        self.assertEqual(set(g.p[0].deck[:2]), set(rest))  # the rest at the bottom
        self.assertFalse(g.p[0].looked)

    def test_placed_after_persona_ride_call_instead(self):
        g, chosen, rest = self._placed_after_persona(1)
        self.assertIsNotNone(g.pos_of(chosen))            # called to RC instead of the top
        self.assertEqual(set(g.p[0].deck[:2]), set(rest))

    def test_placed_without_persona_ride_does_nothing(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        damage(g, 0, 1)
        main_of(g, 0)
        bi = to(g, 0, BISCOTTI, "hand")
        deck = list(g.p[0].deck)
        g.call(bi, "FL")
        settle(g)
        self.assertEqual(g.p[0].deck, deck)


class SeaRumble(unittest.TestCase):
    def test_salvage_candidates_and_discard(self):
        g = game(S, first=1)
        set_vg(g, 1, ROROWA)
        damage(g, 1, 1)
        main_of(g, 1)
        g.p[1].persona_turn = g.turn
        order = to(g, 1, GRATIAS, "drop")                 # an order: allowed
        unit = to(g, 1, DFYN, "drop")                     # grade 2 unit, different name: allowed
        to(g, 1, PALLADIUM, "drop")                       # Sentinel: not
        to(g, 1, SEA_RUMBLE, "drop")                      # same name: not
        to(g, 1, FFERNBAEL, "drop")                       # grade 3: not
        sr = to(g, 1, SEA_RUMBLE, "hand")
        keep = to(g, 1, 1946, "hand")
        picks = record("ab_select")
        answers = iter([("pick", unit), None])

        def pick(g_, k, ms):
            picks(g_, k, ms)
            if k == "ab_select":
                a = next(answers)
                if a is None:                              # the discard: anything but the salvaged card
                    return next(m for m in ms if m[1] != unit)
                return a
            return None
        hand = len(g.p[1].hand)
        g.call(sr, "FL")
        settle(g, pick)
        self.assertEqual(sorted(u for _, u in picks.seen[0]), sorted([order, unit]))
        self.assertEqual(g.zone_of(unit), "hand")
        self.assertEqual(len(g.p[1].hand), hand - 1)      # -1 called, +1 taken, -1 discarded
        self.assertEqual(g.stats["abilities"].get(("DZ-BT01/014", 1)), 1)
        self.assertIsNotNone(keep)

    def test_guard_draw_shared_ability(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        set_vg(g, 1, ROROWA)
        damage(g, 1, 1)
        sr = to(g, 1, SEA_RUMBLE, "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        hand = len(g.p[1].hand)
        g.apply(("guard", sr))
        settle(g)
        self.assertEqual(len(g.p[1].hand), hand)
        self.assertEqual(g.stats["abilities"].get(("DZ-BT01/014", 0)), 1)


class HakusuiRemred(unittest.TestCase):
    def _call(self, g, option, plant=True):
        hk = to(g, 1, HAKUSUI, "hand")
        choices = {"ab_use": iter([("yes",) if plant else ("no",), ("yes",)]),
                   "ab_circle": iter([("circle", "BL")]), "ab_option": iter([("option", option)])}
        g.call(hk, "FL")
        settle(g, lambda g_, k, ms: next(choices[k], None) if k in choices else None)
        return hk

    def test_plant_and_vanguard_power(self):
        g = game(S, first=1)
        vg = set_vg(g, 1, ROROWA)
        damage(g, 1, 1)
        main_of(g, 1)
        self._call(g, option=1)
        tokens = [u for u in g.units(1) if g.inst[u].token]
        self.assertEqual(len(tokens), 1)
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 5000)   # 3 units: +5000
        self.assertEqual(sum(1 for u in g.p[1].damage if g.inst[u].face_down), 1)

    def test_four_units_give_ten_thousand(self):
        g = game(S, first=1)
        vg = set_vg(g, 1, ROROWA)
        put(g, 1, DFYN, "FR")
        damage(g, 1, 1)
        main_of(g, 1)
        self._call(g, option=1)                           # VG + Dfyn + Hakusui + Plant = 4 units
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 10000)

    def test_ability_placed_rear_guards_get_power(self):
        g = game(S, first=1)
        set_vg(g, 1, ROROWA)
        damage(g, 1, 1)
        main_of(g, 1)
        hk = self._call(g, option=0)
        tok = next(u for u in g.units(1) if g.inst[u].token)
        self.assertEqual(g.power(tok, battle_bonus=False), 5000 + 5000)  # placed by the ability: +5000
        self.assertEqual(g.power(hk, battle_bonus=False), 10000)         # called normally: nothing
        later = g.make_token(PLANT, 1)                                    # a later ability call this turn
        g.call(later, "BR", by=object())
        self.assertEqual(g.power(later, battle_bonus=False), 10000)
        g.phase, g.pending = "end", None
        g._run()
        g.turn, g.tp = g.turn + 1, 0
        g._cc = None
        self.assertEqual(g.power(tok, battle_bonus=False), 5000)          # until end of turn

    def test_not_from_hand_during_battle(self):
        g = game(S, first=1)
        set_vg(g, 1, ROROWA)
        damage(g, 1, 1)
        hk = to(g, 1, HAKUSUI, "hand")
        g.turn, g.tp, g.phase, g.pending = 6, 1, "battle", None
        g.call(hk, "FL")                                  # (as if called during the battle phase)
        self.assertFalse(g.standby)

    def test_registry_covers_reprints_by_name(self):
        db = cdb.load_db()
        c = db["cards"][HAKUSUI]
        self.assertEqual(len(hardcoded.for_card(c)), 1)
        self.assertEqual(hardcoded.for_card(c), hardcoded.BY_NAME[c.name])


class AutoOrder(unittest.TestCase):
    def test_two_autos_are_a_decision(self):
        g = game(S)
        vg = set_vg(g, 0, GRAMGRACE)
        a, b = put(g, 0, DFYN, "FL"), put(g, 0, DFYN, "FR")   # both: "when your grade 3+ center unit attacks"
        to_battle(g)
        g.trace, g.moves = [], []                          # trace the order the abilities start in
        g.apply(("attack", "VC", "VC", False))
        self.assertEqual(g.pending[:2], (0, "auto_order"))
        opts = g.legal_moves()
        self.assertEqual(len(opts), 2)
        self.assertTrue(all(m[2] == "D-SS06/007#0" for m in opts))
        second = g.standby[opts[1][1]]["holder"]
        g.apply(opts[1])                                   # neither needs a decision: both resolve at once
        settle(g)
        starts = [s["src"] for s in g.trace if s["k"] == "auto"]
        self.assertEqual(starts, [second, a if second == b else b])   # the chosen one first
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 2 * 5000)

    def test_turn_player_resolves_first(self):
        g = game(S)
        set_vg(g, 0, GRAMGRACE)
        set_vg(g, 1, ROROWA)
        main_of(g, 0)
        p1 = put(g, 0, DFYN, "FL")
        p2 = put(g, 1, DFYN, "FL")
        ab = g.card(p1).abilities[0]
        g.standby = [{"player": 1, "holder": p2, "ab": ab, "cid": DFYN, "ctx": {}},
                     {"player": 0, "holder": p1, "ab": ab, "cid": DFYN, "ctx": {}}]
        n = len(g.log_lines)
        g.pending = None
        g._run()
        starts = [l for l in g.log_lines[n:] if "(AUTO)" in l]
        self.assertEqual([l.split("]")[0][-2:] for l in starts], ["P1", "P2"])   # one each, turn player first


if __name__ == "__main__":
    unittest.main()
