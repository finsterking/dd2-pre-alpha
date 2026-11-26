"""Official Q&A (rulings) of BT15 as tests (references/rulings_jp/BT15.json). A failing test = the row, interp or the engine DLL differs from the ruling:
see notes/vgsim/rulings_triage_20261112.md.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_rulings_bt15
"""
import unittest

from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401


class Guinevere(unittest.TestCase):
    def guard(self):
        from vgsim.tests.test_rules import to_battle
        g = game(V)
        set_vg(g, 0, cid("BT15/003"))                               # a vanguard with "Liberator" in its name
        set_vg(g, 1, cid("BT16/009"))
        gps = [put(g, 0, cid("BT12/052"), pos) for pos in ("FL", "FR", "BL")]     # three <<Gold Paladin>> rear-guards
        g.move(g._new(cid("BT16/013"), 0), "damage")
        put(g, 1, cid("BT16/045"), "FL")
        hand = g._new(cid("BT15/027"), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        to_battle(g, 1)
        g.apply(("attack", "FL", "VC", False))
        g.apply(("guard", hand))
        for _ in range(10):
            if g.pending[1] == "guard":
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return g, hand, gps

    def test_q634_the_shield_is_fixed_when_the_ability_resolves(self):
        """Q634 (027): +5000 per Gold Paladin rear-guard is counted once, at resolution: three -> 20000 (5000 + 15000), and an intercept afterwards changes nothing."""
        g, hand, gps = self.guard()
        before = g.shield(hand) if hasattr(g, "shield") else None
        self.assertEqual(before, g.card(hand).shield + 15000, "control: three Gold Paladins counted")
        g.retire(gps[0])
        self.assertEqual(g.shield(hand), before)


class Rebirth(unittest.TestCase):
    def run_act(self, n_locked, n_chosen):
        """The ACT of Dragonic Overlord "The Re-birth" (005): CB1 + lock n_chosen Kagero rear-guards; n_locked rear-guards were locked already."""
        from vgsim.tests.test_fc02_promos import act
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("BT15/005"))
        set_vg(g, 1, cid("BT16/009"))
        damage(g, 0, 4)
        kagero = [c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.clan == ti.DB["cards"][cid("BT15/005")].clan and c.grade == 1 and c.id < 17000]
        spots = ("FL", "FR", "BL", "BR", "BC")
        for k in range(n_locked):
            g.lock(put(g, 0, kagero[0].id, spots[k]), 0)
        for k in range(n_chosen):
            put(g, 0, kagero[0].id, spots[n_locked + k])
        base = g.power(vg, battle_bonus=False)
        g._run()
        g.apply(("act", vg, g.inst[vg].cid, 0))
        for _ in range(20):
            if not g.pending or g.pending[1] == "main":
                break
            moves = g.legal_moves()
            picks = [m for m in moves if m[0] == "pick"]
            g.apply(picks[0] if picks else ("stop",) if ("stop",) in moves else moves[0])
        return g, vg, g.power(vg, battle_bonus=False) - base

    def test_q614_q615_five_locked_cards_at_resolution_for_one_counter_blast(self):
        """Q614 / Q615 (005): locking five at once costs one counter blast; the condition is "five or more locked cards" when it resolves (three there already + two chosen)."""
        g, vg, bonus = self.run_act(n_locked=3, n_chosen=2)
        self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), 1, "one counter blast, not five")
        self.assertEqual(sum(g.inst[u].locked for u in g.p[0].circles.values() if u), 5)
        self.assertEqual(bonus, 10000)

    def test_four_locked_cards_are_not_enough(self):
        g, vg, bonus = self.run_act(n_locked=3, n_chosen=1)
        self.assertEqual(bonus, 0)


class Burnout(unittest.TestCase):
    def play(self, overlord_in_drop):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("BT15/004"))                                # a <<Kagero>> vanguard
        set_vg(g, 1, cid("BT16/009"))
        for u in list(g.p[0].soul):                                  # the soul: only an "Overlord"
            g.move(u, "drop")
        g.move(g._new(cid("BT15/004"), 0), "soul")
        if overlord_in_drop:
            g.move(g._new(cid("BT15/004"), 0), "drop")
        opp = put(g, 1, cid("BT16/045"), "FL")
        hand = g._new(cid("BT15/014"), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        g._run()
        g.apply(("call", hand, "FL"))
        for _ in range(20):
            if not g.pending or g.pending[1] == "main":
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return g, opp

    def test_q626_the_soul_blast_is_paid_after_the_card_goes_to_the_deck_bottom(self):
        """Q626 (014): an "Overlord" put into the drop zone by this ability's own soul blast cannot be the card put on the bottom of the deck: the text
        order is (1) put a drop zone Overlord on the bottom, (2) if you did, pay the soul blast, (3) retire."""
        g, opp = self.play(overlord_in_drop=True)
        self.assertNotEqual(g.zone_of(opp), "circle", "control: with an Overlord already in the drop zone it works")
        g, opp = self.play(overlord_in_drop=False)
        self.assertEqual(g.zone_of(opp), "circle", "nothing could go to the bottom of the deck first, so nothing was retired")


class WilyMana(unittest.TestCase):
    def play(self, retire_it, lock_it=False):
        from vgsim.tests.test_rulings_bt13 import to_turn_end
        g = game(V)
        main_of(g, 0)
        sp = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.grade == 3 and c.clan == ti.DB["cards"][cid("BT15/023")].clan and c.id < 17000)
        set_vg(g, 0, sp)
        set_vg(g, 1, cid("BT16/009"))
        rev = next(c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.grade <= 1 and "Revenger" in c.name and c.id < 17000)
        target = g._new(rev.id, 0)
        g.p[0].deck.insert(0, target)
        g.inst[target].zone = "deck"
        hand = g._new(cid("BT15/023"), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        g._run()
        g.apply(("call", hand, "FL"))
        for _ in range(20):
            if not g.pending or g.pending[1] == "main":
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        self.assertEqual(g.zone_of(target), "circle", "control: the Revenger was called")
        if retire_it:
            g.retire(target)
        if lock_it:
            g.lock(target, 0)
        to_turn_end(g)
        return g, target

    def test_q632_the_called_unit_goes_to_the_deck_bottom_at_the_end_of_the_turn(self):
        g, target = self.play(retire_it=False)
        self.assertEqual(g.zone_of(target), "deck")

    def test_q632_a_unit_that_left_before_the_end_of_the_turn_is_another_card(self):
        """Q632 (023): put into the drop zone before the end of the turn, the called unit is another card: it is NOT put on the bottom of the deck.
        The exe agrees (target case 107, 0x1400b2e39: the call's history snapshot is kept only while the live card's version +0x60 is unchanged, 0x14011a090;
        every zone change / lock / unlock bumps it in the card reset 0x1401178c0)."""
        g, target = self.play(retire_it=True)
        self.assertEqual(g.zone_of(target), "drop")

    def test_q588_q489_a_called_unit_that_was_locked_is_another_card_too(self):
        """Q588 (BT14 014 / 015), Q489 / Q491 / Q495 (BT13): locked (a new card) before the end of the turn: the end-of-turn effect no longer finds it, it stays on its circle."""
        from vgsim.tests.test_rulings_bt13 import to_turn_end   # noqa: F401  (play() already ends the turn)
        g, target = self.play(retire_it=False, lock_it=True)
        self.assertEqual(g.zone_of(target), "circle")


class Bloodmaster(unittest.TestCase):
    def play(self, damage_n, trigger_on_top):
        from vgsim import carddb as cdb
        from vgsim.tests.test_rules import stack
        g = game(V)
        main_of(g, 0)
        sp = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.grade == 3 and c.clan == ti.DB["cards"][cid("BT15/009")].clan and c.id < 17000)
        set_vg(g, 0, sp)
        set_vg(g, 1, cid("BT16/009"))
        damage(g, 0, damage_n)
        trig = next(c for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and c.id < 17000 and c.trigger_kind == cdb.TR_CRIT)
        if trigger_on_top:
            stack(g, 0, [trig.id])
        hand = g._new(cid("BT15/009"), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        g._run()
        g.apply(("call", hand, "FL"))
        for _ in range(20):
            if not g.pending or g.pending[1] == "main":
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        return g

    def test_q619_a_trigger_unit_put_into_the_damage_zone_by_an_effect_does_nothing(self):
        """Q619 (009, 045, 069, 071): not a trigger check: no trigger effect. Power of the vanguard stays as it is, the card sits in the damage zone face down."""
        g = self.play(damage_n=1, trigger_on_top=True)
        self.assertEqual(len(g.p[0].damage), 2)
        self.assertFalse(any("trigger" in l.lower() and "damage check" not in l.lower() and "reveal" in l.lower() for l in g.log_lines[-6:]))
        self.assertIsNone(g.trig)

    def test_q620_five_damage_plus_the_effect_is_six_and_you_lose(self):
        g = self.play(damage_n=5, trigger_on_top=False)
        self.assertGreaterEqual(len(g.p[0].damage), 6)
        self.assertTrue(any("loses" in l for l in g.log_lines), g.log_lines[-4:])


class ColdDeath(unittest.TestCase):
    def test_q638_a_locked_card_cannot_be_placed_on_a_locked_card(self):
        """Q638 (031): the RC the opponent chooses cannot be one that already holds a locked card (it would stack lock on lock): FR is not offered. (vgsim offered the circles of the WRONG side here: the last pick of a circle select used the ability owner instead of the card's owner; fixed 2026-11-12.)"""
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("BT15/000"))
        set_vg(g, 1, cid("BT16/009"))
        damage(g, 0, 1)
        put(g, 1, cid("BT16/045"), "FL")
        g.lock(put(g, 1, cid("BT16/045"), "FR"), 0)
        hand = g._new(cid("BT15/031"), 0)
        g.p[0].hand.append(hand)
        g.inst[hand].zone = "hand"
        g._run()
        g.apply(("call", hand, "BL"))
        for _ in range(10):
            if g.pending[1] == "ab_circle":
                break
            g.apply(("yes",) if g.pending[1] == "ab_use" else g.legal_moves()[0])
        self.assertEqual(g.pending[1], "ab_circle", "control: the opponent is asked for a circle")
        self.assertNotIn(("circle", "FR"), g.legal_moves())


class SimultaneousCalls(unittest.TestCase):
    def test_q608_q652_units_called_at_the_same_time_each_see_the_others(self):
        """Q608 (003) / Q652 (078) / Q433-Q434 (BT12 052, 054): Monarch Sanctuary Alfred calls five Liberators at once; Overcast Liberator, Geraint gets +3000 for each OTHER Gold Paladin
        placed from the deck, so every Geraint ends at 9000 + 4 * 3000 = 21000 wherever it lands.
        The exe agrees: FightActCall's last state 0x14032faf0 calls the placed events sub_1403152e0 ONCE, which loops over the act's whole card list (stride 0xb98) and fires
        sub_140315350 for each card, after every card is placed; vgsim used to fire them card by card (fixed 2026-11-12 with Game.call_batch)."""
        from vgsim.tests.test_approxfix import fresh
        from vgsim.tests.test_fc02_promos import act
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("BT15/003"))
        set_vg(g, 1, cid("BT16/009"))
        damage(g, 0, 4)
        for _ in range(2):
            g.move(fresh(g, 0, "BT12/052", "hand"), "soul")
        for code in ("BT12/052", "BT12/052", "BT12/054", "BT12/054", "BT12/052"):
            g.move(fresh(g, 0, code, "hand"), "deck_top")
        g._run()
        g.apply(("act", vg, g.inst[vg].cid, 1))
        for _ in range(60):
            if not g.pending or g.pending[1] == "main":
                break
            g.apply(g.legal_moves()[0])
        geraints = [u for p, u in g.p[0].circles.items() if u and p != "VC" and "Geraint" in g.name(u)]
        self.assertEqual(len(geraints), 3, "control: five Liberators were called")
        self.assertEqual({g.power(u, battle_bonus=False) for u in geraints}, {21000})


if __name__ == "__main__":
    unittest.main()
