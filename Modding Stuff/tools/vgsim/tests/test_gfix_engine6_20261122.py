"""gfix-engine-6 (2026-11-22): gunits.c action 1965 (G-BT04/035 Balih's granted ACT): after 963, the hearts named like card
<amount> go to the deck bottom (the game's action 41); other hearts stay."""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_gfix_engine4_20261121 import _game, _unit, setUpModule  # noqa: F401 (loads ti.DB)


def _strode(g):
    g_unit = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
    gu = g._new(g_unit, 0)
    g.p[0].gzone.append(gu)
    g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
    old_vg = g.vg(0)
    g.stride(0, gu)
    return gu, g_unit, old_vg


class HeartBottom965(unittest.TestCase):
    def _run(self, amount_of):
        g = _game()
        gu, g_unit, old_vg = _strode(g)
        new = _unit(g, 0, 3)
        f = ip.Frame(None, 0, gu, g_unit, 1)
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(ip, "targets", return_value=[new]):
            ip.effect(g, f, {"action": 1963, "target": 0x1b0000})
            ip.effect(g, f, {"action": 1965, "target": 0, "amount": amount_of(g, old_vg)})
        return g, gu, old_vg, new, f

    @ti.covers(("action", 1965))
    def test_named_heart_to_deck_bottom(self):
        g, gu, old_vg, new, f = self._run(lambda g, u: g.inst[u].cid)
        self.assertEqual(g.heart_of(gu), new)
        self.assertEqual(g.p[0].deck[0], old_vg)                        # bottom = index 0 (Game.move)
        self.assertIn((ip.RES_TO_DECK, old_vg), f.results)
        g._stride_end(0)
        self.assertEqual(g.vg(0), new)

    def test_other_name_stays_a_heart(self):
        other = lambda g, u: next(c.id for c in g.db.values() if getattr(c, "name", None) and c.name != g.card(u).name)
        g, gu, old_vg, new, f = self._run(other)
        self.assertEqual(g.heart_of(gu), new)                           # the placed card is still THE heart
        self.assertEqual((g.inst[old_vg].zone, g.inst[old_vg].pos), ("heart", gu))
        self.assertFalse(f.results)

    def test_amount_zero_does_nothing(self):
        g, gu, old_vg, new, f = self._run(lambda g, u: 0)
        self.assertEqual((g.inst[old_vg].zone, g.inst[old_vg].pos), ("heart", gu))
        self.assertIsNone(g.__dict__.get("art_place"))


class Remembered3F(unittest.TestCase):
    """zone high 0x3F (target_collect case 63 -> sub_1400bfa90 mode 2): a card 174 remembered is read only while its version
    is the one stored (store_card_mode_check 2 = not moved). G-BT06/097 Cropmaker: retire THEN 174, so the drop copies count."""

    def test_moved_card_drops_out(self):
        g = _game()
        a, b = _unit(g, 0, 1), _unit(g, 0, 2)
        g.move(a, "drop")
        g.move(b, "drop")
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)
        with mock.patch.object(ip, "targets", return_value=[a, b]):
            ip.effect(g, f, {"action": 174, "target": 0x1b0000})
        self.assertEqual(sorted(ip._zone_cards(g, 0, 0x3F0000, f)), sorted([a, b]))
        g.move(b, "hand")                                              # moved after it was remembered
        self.assertEqual(ip._zone_cards(g, 0, 0x3F0000, f), [a])


class TurboHearts(unittest.TestCase):
    """G-FC01/005 Turbo #1 (FC01 0.1.10): step 0 = status 128 amount 2; step 1 = 2+ cards in 0x360006 (kind 7 count >= 2) ->
    amount 5. The attack reads the MAX status 128 value (exe sub_1401126a0 at 0x140129fae; Engine._do_attack)."""
    TWO = {"kind": 7, "zone": 0x360006, "count": 2, "count_compare": 1}

    def _run(self, legion):
        with mock.patch.object(ip, "g_test", return_value=True):
            g = _game()
            leader = g.vg(0)
            if legion:
                g.legion(0, next(u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT and g.inst[u].cid != g.inst[leader].cid))
            gu = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
            g.stride(0, gu)
            g._cc = None
            f = ip.Frame(None, 0, gu, g.inst[gu].cid, 1)
            with mock.patch.object(ip, "targets", return_value=[gu]):
                ip.effect(g, f, {"action": 254, "target": 0x210000, "amount": 2, "duration": 1})
                two = ip.condition(g, f, self.TWO, owner=0, holder=gu)
                if two:
                    ip.effect(g, f, {"action": 254, "target": 0x210000, "amount": 5, "duration": 1})
            n = max(s[0][1] for s in g.inst[gu].status if isinstance(s[0], tuple) and s[0][0] == "vc_and_rcs")
            return two, n

    def test_one_heart_vc_plus_two(self):
        self.assertEqual(self._run(False), (False, 2))

    def test_legion_two_hearts_vc_plus_five(self):
        self.assertEqual(self._run(True), (True, 5))


class LegionRuleCheck(unittest.TestCase):
    """The exe's attached-card rule check (sub_1400d5290) vs unattach_hook keeping a D-Legion mate: after a Stride onto a Legion
    the heart mate would be listed and kept every frame (the 2026-11-22 freeze) unless gunits.c gu_lg_check_cb skips it."""

    def _board(self):
        g = _game()
        leader = g.vg(0)
        mate = next(u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT and g.inst[u].cid != g.inst[leader].cid)
        g.legion(0, mate)
        gu = next(u for u in g.p[0].gzone if g.card(u).type == cdb.T_G)
        return g, leader, mate, gu

    def test_hook_on_no_loop_and_legion_back(self):
        with mock.patch.object(ip, "g_test", return_value=True):
            g, leader, mate, gu = self._board()
            g.stride(0, gu)
            self.assertEqual((g.zone_of(leader), g.zone_of(mate)), ("heart", "heart"))
            g._attach_rule()                                              # checked again: still no loop
            g._stride_end(0)
            self.assertEqual((g.vg(0), g.legion_of(0)), (leader, mate))

    def test_hook_off_reports_the_freeze(self):
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(E, "LEGION_HEART_CHECK_SKIP", False):
            g, leader, mate, gu = self._board()
            with self.assertRaisesRegex(RuntimeError, "FREEZE"):
                g.stride(0, gu)


class PerHeartConcept(unittest.TestCase):
    """describe: "for each of your heart cards" needs a row that counts hearts (kind 7 on zone high 0x36). Turbo 0.1.9 (254
    amount 2 only) is flagged; 0.1.10 (step 1 kind 7 0x360006 count 2 -> 254 amount 5) is not."""
    TEXT = ("{ACT}{{VC}}:[{CB:1}] this unit gets \"{CONT}{{VC}}:When this unit would choose a unit to attack, for each of your "
            "heart cards, choose up to three of your opponent's units, and this unit battles all of the chosen units.\"")

    @staticmethod
    def _card(*steps):
        from types import SimpleNamespace as NS
        ab = NS(index=1, st=[{"conditions": list(c), "costs": [], "selects": [], "effects": list(e)} for c, e in steps])
        return NS(code="T/001", abilities=[ab]), ab

    def test_fixed_amount_flagged(self):
        from vgsim import describe as d
        card, ab = self._card(([], [{"action": 254, "amount": 2}]))
        self.assertIn("per heart card", d.diff(card, ab, self.TEXT)[0])

    def test_heart_count_ok(self):
        from vgsim import describe as d
        card, ab = self._card(([], [{"action": 254, "amount": 2}]),
                              ([{"kind": 7, "zone": 0x360006, "count": 2, "count_compare": 1}], [{"action": 254, "amount": 5}]))
        self.assertNotIn("per heart card", d.diff(card, ab, self.TEXT)[0])


class LegionHeartAutoOff(unittest.TestCase):
    """gunits.c gu_heart_row_off stopgap: after a Stride onto a Legion, AUTO rows of the leader / mate hearts do not trigger,
    so the hidden heart-pick row (event 186 -> 948) never asks; the rule pick stands for humans too."""

    def _check(self, off):
        from vgsim.tests import test_rules as tr
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(E, "LEGION_HEART_AUTO_OFF", off):
            g, leader, mate, gu = LegionRuleCheck._board(self)
            rule_pick = g.card(mate).power > g.card(leader).power and mate or leader
            g.stride(0, gu)
            row = tr.ability(9, 2, events=(186,))
            why = [g._trigger_check(row, g.inst[u].cid, u, 186, None, None, {}) for u in (leader, mate)]
            return why, g.heart_of(gu), rule_pick

    @ti.covers(("action", 948))
    def test_heart_pick_row_never_triggers(self):
        why, heart, rule_pick = self._check(True)
        self.assertTrue(all(w and "Legion pair's heart" in w for w in why))
        self.assertEqual(heart, rule_pick)

    def test_without_the_stopgap_it_is_not_refused_for_that(self):
        why, _h, _r = self._check(False)
        self.assertFalse(any(w and "Legion pair's heart" in w for w in why))


if __name__ == "__main__":
    unittest.main()
