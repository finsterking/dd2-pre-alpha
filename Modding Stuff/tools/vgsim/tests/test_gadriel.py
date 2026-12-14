"""Puncture Celestial, Gadriel BT13/048 (2026-11-12 user report: paid at the start of turn 11, the top card went to damage, but no
damage card came back at the end of that turn; the author's package / our add-on). Its old #1 paid [CB1 & this unit into
soul] and then scheduled the end-of-turn row with action 65 on THIS card; vgsim fired every delayed row from one global
list, so it could not miss the holder, and the scenario stopped before the end of the turn.

Now (engine 10.6.142): #1 marks turn slot 4 on itself (action 909), #2 is an always-on AUTO on event 35 from the soul / drop
with condition 1069 (every copy that marked the slot counts). These tests also pin the three vgsim checks added that day:
the shapes lint (delayed holder + self-moving cost), the holder gap in Game._fire_delayed, and the scenario's end-of-turn part.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_gadriel
    (before the install: VGSIM_ENGINE=142 VGSIM_EXTRA_MODS=vintage_bt13, after deleting cache/carddb_vintage_bt13.pkl)
"""
import copy
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim import shapes
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, put, set_vg, settle
from vgsim.tests.test_fc02_promos import any_card, cid


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def gadriel():
    return ti.DB["cards"][cid("BT13/048")]


def new_rows():
    """The 10.6.142 rows are installed (or loaded with VGSIM_EXTRA_MODS) and vgsim runs that engine."""
    c = gadriel()
    return ip.engine_at_least(142) and any(e.get("action") == 909 for st in c.abilities[1].st for e in st.get("effects", []))


def old_row():
    """#1 as it was until vintage_bt13 0.1.23: action 65 on this card (0x230000), amount 2."""
    ab = copy.deepcopy(gadriel().abilities[1])
    ab.st[0]["effects"][1].update(action=65, target=0x230000, amount=2, duration=0)
    return ab


def board(n=1):
    """Angel Feather vanguard, n Gadriels on RCs, one face-up damage each (to pay CB1; 2 x 3 would lose at 6)."""
    g = game(V)
    set_vg(g, 0, any_card(clan=4, grade=3))
    set_vg(g, 1, any_card(grade=3))
    gs = [put(g, 0, cid("BT13/048"), pos) for pos in ("FL", "FR", "BL")[:n]]
    for _ in range(n):
        u = g.p[0].deck[0]
        g.move(u, "damage")
        g.inst[u].face_down = False
    return g, gs


def ride_phase_to_end(g, after_pay=None):
    """Start player 0's ride phase (event 9: each Gadriel pays), then play to the end of that turn."""
    g.turn, g.tp, g.pending, g.battle, g.trig = 5, 0, None, None, None
    g.standby.clear()
    g.frames.clear()
    g.phase = "ride"
    g._run()
    settle(g)
    damage_after_pay = len(g.p[0].damage)
    if after_pay:
        after_pay(g)
    turn = g.turn
    while g.pending and g.turn == turn:
        kind = g.pending[1]
        if kind in ("main", "attack"):
            g.apply(("end",))
        elif kind.startswith("ab_") or kind == "auto_order":
            settle(g)
        elif kind == "ride":
            g.apply(("pass",) if ("pass",) in g.legal_moves() else g.legal_moves()[0])
        else:
            g.apply(g.legal_moves()[0])
    return damage_after_pay


class Lint(unittest.TestCase):
    def test_the_old_shape_is_unseen_in_retail(self):
        """An innate AUTO whose own cost moves this card, then 65 on this card: no retail row (Magician / Ferret are ACTs,
        Manticore DZ-SS02/005 a given row). The lint must flag it; the 10.6.142 row has no delayed shape at all."""
        (shape, _k), = shapes.delayed_shapes(old_row())
        self.assertEqual(shape, "ability kind 2 action 65 holder 0x23 self-moving cost True")
        retail = {s for c in ti.DB["cards"].values() if not c.mod for a in c.abilities for s, _k in shapes.delayed_shapes(a)}
        self.assertNotIn(shape, retail)
        self.assertIn("ability kind 3 action 65 holder 0x23 self-moving cost True", retail)   # BT07/016 Magician
        if new_rows():
            self.assertEqual(shapes.delayed_shapes(gadriel().abilities[1]), [])

    def test_a_rest_cost_does_not_move_the_card(self):
        charon = next(a for c in ti.DB["cards"].values() if c.code == "D-BT02/105" for a in c.abilities if a.index == 0)
        self.assertEqual([s for s, _k in shapes.delayed_shapes(charon)],
                         ["ability kind 2 action 65 holder 0x23 self-moving cost False"])


class HolderGap(unittest.TestCase):
    def test_a_delayed_row_whose_holder_moved_is_reported(self):
        g, (u,) = board()
        g.delayed.append({"owner": 0, "cid": cid("BT09/070"), "index": 1, "holder": u, "held": [(u, "circle", "FL")],
                          "when": "turn", "turn": g.turn, "ctx": {"that": []}})
        g.move(u, "deck_bottom")                         # 2026-12-05: a later move to the soul keeps the row (111835 #78);
        before = len(g.standby)                          # into the deck (not walked) it is lost and reported
        g._fire_delayed(g.delayed.pop())
        self.assertTrue(any(k[0].startswith("delayed row held by a card that moved since") for k in g.stats["unknown"]))
        self.assertEqual(len(g.standby), before)

    def test_a_holder_that_stayed_is_not_reported(self):
        g, (u,) = board()
        g._fire_delayed({"owner": 0, "cid": cid("BT09/070"), "index": 1, "holder": u, "held": [(u, "circle", "FL")],
                         "when": "turn", "turn": g.turn, "ctx": {"that": []}})
        self.assertFalse(any(k[0] == "delayed row held by a card that moved since" for k in g.stats["unknown"]))


class Gadriel(unittest.TestCase):
    def setUp(self):
        if not new_rows():
            self.skipTest("needs the 10.6.142 rows (VGSIM_ENGINE=142 VGSIM_EXTRA_MODS=vintage_bt13 before the install)")

    def test_the_damage_card_comes_back_at_the_end_of_the_turn(self):
        g, (u,) = board()
        paid = ride_phase_to_end(g)
        self.assertEqual(g.zone_of(u), "soul")
        self.assertEqual(len(g.p[0].damage), paid - 1)

    def test_soul_blasting_gadriel_later_that_turn_changes_nothing(self):
        g, (u,) = board()
        paid = ride_phase_to_end(g, after_pay=lambda g_: g_.move(u, "drop"))
        self.assertEqual(g.zone_of(u), "drop")
        self.assertEqual(len(g.p[0].damage), paid - 1)

    def test_two_gadriels_return_two_cards(self):
        g, us = board(2)
        paid = ride_phase_to_end(g)
        self.assertTrue(all(g.zone_of(u) == "soul" for u in us))
        self.assertEqual(len(g.p[0].damage), paid - 2)

    def test_nothing_comes_back_without_paying(self):
        g, (u,) = board()
        g.move(u, "soul")                             # in the soul, but #1 never marked the slot this turn
        before = len(g.p[0].damage)
        ride_phase_to_end(g)
        self.assertEqual(len(g.p[0].damage), before)

    def test_scenario_checks_the_end_of_turn_part(self):
        from vgsim import scenario as sc
        card = gadriel()
        _c, ab, deck, _d = next(t for t in sc.targets(ti.DB, False) if t[0] is card and t[1].index == 1)
        r, _g = sc.run_one(ti.DB, deck, card, ab, seed=card.id)
        self.assertEqual(r["later"]["expected"], {"to deck": True})
        self.assertEqual(r["missing"], [])
        saved = copy.deepcopy(card.abilities[2].st)
        try:                                          # the row never runs: the scenario must say so now
            card.abilities[2].st[0]["conditions"][0]["count"] = 5
            r, _g = sc.run_one(ti.DB, deck, card, ab, seed=card.id)
            self.assertEqual(r["missing"], ["at the end of the turn: to deck"])
        finally:
            card.abilities[2].st = saved


if __name__ == "__main__":
    unittest.main()
