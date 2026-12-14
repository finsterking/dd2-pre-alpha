"""Softness audit items (scoreboard notes/vgsim/vgsim_one_to_one_20261204.md), one test each: vgsim must offer what the exe
offers, no softer.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_softness_20261205
"""
import unittest

from vgsim.tests import test_lua_ai as t


def setUpModule():
    t.setUpModule()


class AskSingle(unittest.TestCase):
    def test_lua_ai_turns_ask_single_on(self):
        """Item 1: the exe asks a prompt with one option too (FightActAbilityAutoAbility 0x14031ce00, 102152 #55), so the
        CPU's Lua hook runs on it. vgsim answered one-option prompts itself unless the oracle set ask_single; a game with
        a Lua AI player now has it on from that player's first decision (8 + 8 strict fights, 0 errors either way)."""
        g = t.reach("attack")
        g.ask_single = False
        p = t.scripted(g)
        p.choose(g, g.legal_moves())
        self.assertTrue(g.ask_single)


class CounterBlastAsked(unittest.TestCase):
    def _alfred(self):
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        if ti.DB is None:                                 # never replace another module's DB (test order leak)
            ti.setUpModule()
        g = ti.game(ti.V)
        alfred = next(c for c in g.db.values() if c.code == "BT01/001")
        ab = next(a for a in alfred.abilities if a.kind == 3)
        e = next(c for st in ab.st for c in st["costs"] if ip.cost_parts(c)[0] == 1)
        ti.set_vg(g, 0, alfred.id)
        for u in list(g.p[0].deck[-4:]):
            g.move(u, "damage")
        f = ip.Frame(ab, 0, g.vg(0), alfred.id, "act", {})
        return g, ip, f, e

    def test_cb_offers_the_damage_cards(self):
        """Item 2: the exe asks which face-up damage cards pay a Counter Blast (request 17; the CPU's Cost hook reads the
        CBCost column). vgsim paid the first N itself: CB 3 with 4 face-up damage = 4 choices."""
        g, ip, f, e = self._alfred()
        opts = ip.cost_options(g, f, e)
        self.assertEqual(len(opts or []), 4)
        self.assertTrue(all(len(o) == 3 for o in opts))

    def test_cb_pays_the_chosen_cards(self):
        g, ip, f, e = self._alfred()
        pick = sorted(g.p[0].damage)[1:]
        ip.pay_entry(g, f, e, pick)
        self.assertEqual(sorted(u for u in g.p[0].damage if g.inst[u].face_down), pick)


class RivalFieldCall(unittest.TestCase):
    def test_rival_circle_runs_the_hook(self):
        """Item 3: a call to the OTHER side's RC ("your opponent calls that card", D-SS09/001). vgsim skipped the CPU's
        AbilityCall_Position hook there and took FL / FR itself. The exe asks the choosing player's AI like any circle
        select (INFERRED: no rival-side branch seen); an AI Lua error in it = the game re-asks forever (Kouen freeze), so
        in strict mode it is a hang, not a quiet front circle."""
        import os
        from types import SimpleNamespace
        from unittest import mock
        from vgsim import lua_ai
        g = t.reach("attack")
        i = g.pending[0]
        p = t.scripted(g, AbilityCall_Position="error('index a nil value')")
        rival = next(u for u in g.p[1 - i].circles.values() if u is not None)
        f = SimpleNamespace(owner=1 - i, holder=rival, picks=[], kind="auto", k=0, cid=g.inst[rival].cid, ab=None)
        ctx = {"frame": f, "card": rival}
        with mock.patch.dict(os.environ, {"VGSIM_STRICT": "1"}):
            with self.assertRaises(lua_ai.AIHang):
                p._ab_circle(g, i, [("circle", "FL"), ("circle", "FR")], ctx)


class DelayedRetireShapes(unittest.TestCase):
    def test_only_the_shapes_seen_in_game_are_lost(self):
        """The delayed-row retire skip covers only what the recordings showed (0x86; 0x21 held by another card); retail
        0x21 held by the scheduling card itself (D-BT08/016 Maple) and 0x7b / 0x6b targets still retire."""
        from types import SimpleNamespace as N
        from vgsim.interp import delayed_retire_lost as lost
        row = lambda holder, sched: N(holder=holder, ctx={"delayed_row": True, "scheduler": sched})   # noqa: E731
        from unittest import mock
        from vgsim import game_features as gf
        self.assertTrue(lost(row(5, 5), {"target": 0x860000}))
        with mock.patch.object(gf, "modelled_version", lambda: 293):   # vt107: 111835 Bigbelly #3 on the called Koala
            self.assertTrue(lost(row(7, 5), {"target": 0x210000}))
        with mock.patch.object(gf, "modelled_version", lambda: 307):   # vt109: 163818 end of turn 5, the Tiger retired
            self.assertFalse(lost(row(7, 5), {"target": 0x210000}))
        self.assertFalse(lost(row(5, 5), {"target": 0x210000}))      # retail: held by the card itself
        self.assertFalse(lost(row(7, 5), {"target": 0x7B0000}))
        self.assertFalse(lost(row(7, 5), {"target": 0x6B0000}))
        self.assertFalse(lost(N(holder=5, ctx={}), {"target": 0x860000}))   # not a delayed row


class CompareDefault(unittest.TestCase):
    def test_unknown_compare_op_is_false(self):
        """Item 6 (compare op): ecompare 0x1402c8220 handles 0 any, 1 >=, 2 <=, 3 >, 4 <, 5 ==, 6 !=; its default
        (op > 6) returns false (0x1402c8265 xor al, al). vgsim answered True. 0 rows on I: use an op > 6."""
        from vgsim.interp import cmp
        self.assertFalse(cmp(3, 7, 3))
        self.assertFalse(cmp(3, 0x20, 3))
        self.assertTrue(cmp(3, 0, 99))
        self.assertTrue(cmp(3, 6, 4))


class ZoneDefault(unittest.TestCase):
    def test_unknown_zone_high_is_empty(self):
        """Item 6 (zone): zone_high_resolve 0x1400b8980 switches on high - 1 up to 0x94; anything above returns at
        0x1400b8eac with no zone added = an empty query. vgsim's [] matches (pinned, no change)."""
        from vgsim import interp as ip
        g = t.reach("attack")
        self.assertEqual(ip.zone_cards(g, 0, 0x960000), [])


class OracleComparesAbilities(unittest.TestCase):
    """Item 7: oracle_replay now compares the .vgx "A" lines (an ability step began to resolve) with vgsim's
    interp.note_began list, as multisets of (owner, card) up to each decision."""

    def test_rules(self):
        from types import SimpleNamespace as N
        from vgsim.oracle_replay import _began_differs as diff
        g = N(db={}, began=[(0, 100), (1, 511)])
        a = [(3, 0, 100, 0, 1), (5, 1, 13790, 0, 1)]          # a promo Energy Generator printing = 511
        self.assertIsNone(diff(g, a, 5))
        self.assertIsNone(diff(N(db={}, began=[(0, 100), (0, 7)]), [(3, 0, 100, 0, 1), (6, 0, 7, 0, 1)], 5))   # 1 ahead
        self.assertIn("only in vgsim", diff(N(db={}, began=[(0, 100), (0, 7)]), [(3, 0, 100, 0, 1)], 5) or "")
        self.assertIn("only in the game", diff(N(db={}, began=[]), [(3, 0, 100, 0, 1)], 5) or "")


class HostStubs(unittest.TestCase):
    def test_lose_damage_and_gauge_follow_the_game(self):
        """Item 8: Fight.GetLoseDamageNum was always 6 and Fight.GetGaugeNum always 0. vgsim models both: status 55
        LoseDamageNum (action 102, the engine's own loss check) and the gauge zone."""
        g = t.reach("attack")
        p = t.scripted(g)
        me = p.me
        real = g.pstatus
        g.pstatus = lambda i, name: (5,) if (i == me and name == "lose_damage") else real(i, name)
        u = g.p[me].deck[-1]
        g.move(u, "gauge")
        try:
            self.assertEqual(p.L.execute("return Fight.GetLoseDamageNum()"), 5)
            self.assertEqual(p.L.execute("return RFight.GetLoseDamageNum()"), 6)
            self.assertEqual(p.L.execute("return Fight.GetGaugeNum()"), len(g.p[me].gauge))
            self.assertGreater(len(g.p[me].gauge), 0)
        finally:
            g.pstatus = real


class NativeSanctitude(unittest.TestCase):
    """Item 9, first native card: DZ-SS01/004 Elementaria Sanctitude (Blitz order, 10 installed decks) had no rows, so
    vgsim never offered it; the exe runs FightAbility_DZ_SS01_004_03 (vf29 / 33 / 36 / 39 / 42 read 2026-12-05)."""

    def _game(self):
        from vgsim.tests import test_interp as ti
        if ti.DB is None:
            ti.setUpModule()
        g = ti.game(ti.S)
        ti.set_vg(g, 0, ti.find(lambda c: c.is_unit and c.grade == 3 and c.power > 0))   # (an order's grade <= the VG's)
        sid = next(c.id for c in g.db.values() if c.code == "DZ-SS01/004")
        u = g._new(sid, 0)
        g.move(u, "hand")
        return g, u

    def test_play_discard_and_protect(self):
        from vgsim import interp as ip
        g, u = self._game()
        self.assertTrue(g._order_ok(0, u))
        hand0 = len(g.p[0].hand)
        g.pending = None
        g.play_order(0, u)
        g._run()
        while g.pending and g.pending[0] == 0 and g.pending[1] in ("ab_cost", "ab_select"):
            g.apply(g.legal_moves()[0])
        vg = g.vg(0)
        self.assertTrue(g.has_status(vg, "cant_be_hit") or any(g.has_status(x, "cant_be_hit")
                                                              for x in g.p[0].circles.values() if x is not None))
        self.assertEqual(g.zone_of(u), "removed")
        self.assertEqual(len(g.p[0].hand), hand0 - 2)    # the order itself + the discarded card
        self.assertIsNotNone(ip)

    def test_own_other_crest_blocks_it(self):
        g, u = self._game()
        other = next(x for x in g.p[0].deck if True)
        g.p[0].deck.remove(other)
        g.inst[other].zone = "crests"
        g.p[0].crests.append(other)
        self.assertFalse(g._order_ok(0, u))

    def test_opponent_other_crest_waives_the_cost(self):
        g, u = self._game()
        other = g.p[1].deck.pop()
        g.inst[other].zone = "crests"
        g.p[1].crests.append(other)
        hand0 = len(g.p[0].hand)
        g.pending = None
        g.play_order(0, u)
        g._run()
        self.assertNotEqual(g.pending and g.pending[1], "ab_cost")
        while g.pending and g.pending[0] == 0 and g.pending[1] == "ab_select":
            g.apply(g.legal_moves()[0])
        self.assertEqual(len(g.p[0].hand), hand0 - 1)    # only the order left the hand


class NativeTizkar(unittest.TestCase):
    """Item 9: DZ-BT01/005 Steam Gunner, Tizkar (9 decks) had no rows. #0 = the shared "GC / ride-deck discard: CB1 or EB3,
    draw" AUTO; #2 = FightAbility_DZ_BT01_005_2: persona ride + CB1 or EB3, you may SC1, then Boost and Power +5000."""

    def test_rows_and_boost(self):
        from vgsim import hardcoded as hc
        from vgsim.tests import test_interp as ti
        if ti.DB is None:
            ti.setUpModule()
        g = ti.game(ti.S)
        c = next(x for x in g.db.values() if x.code == "DZ-BT01/005")
        abs_ = hc.for_card(c)
        self.assertEqual([a.index for a in abs_], [0, 2])
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        me = g.p[0]
        me.persona_turn = g.turn
        me.energy = 3
        f = __import__("vgsim.interp", fromlist=["Frame"]).Frame(abs_[1], 0, u, c.id, "auto", {})
        base = g.power(u, battle_bonus=False)
        answers = iter([("yes",), ("yes",)])
        while not abs_[1].hard(g, f):
            f.answer = next(answers)
        self.assertEqual(g.power(u, battle_bonus=False) - base, 5000)
        self.assertTrue(g.has_skill(u, cdb_boost()))

    def test_not_offered_without_persona_ride(self):
        from vgsim import hardcoded as hc
        from types import SimpleNamespace as N
        g = N(turn=3, p=[N(persona_turn=2, damage=[], energy=5)], inst={})
        self.assertFalse(hc.tizkar_boost.live(g, {"player": 0}))


class NativeAlfredStand(unittest.TestCase):
    def test_two_royal_paladins_stand_vs_grade_3(self):
        """Item 9: DZ-SS11/012 King of Knights, Alfred #3 (FightAbility_DZ_SS11_012_03 vf36: 2 when the opponent's VC is
        grade >= 3, else 1). The retail "King of Knights, Alfred" printings keep their own rows (no by-name graft)."""
        from vgsim import hardcoded as hc
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        if ti.DB is None:
            ti.setUpModule()
        g = ti.game(ti.S)
        c = next(x for x in g.db.values() if x.code == "DZ-SS11/012")
        retail = next(x for x in g.db.values() if x.code == "BT01/001")
        self.assertEqual(hc.for_card(retail), [])
        ti.set_vg(g, 0, c.id)
        ti.set_vg(g, 1, ti.find(lambda x: x.is_unit and x.grade == 3 and x.power > 0))
        rp = ti.find(lambda x: x.is_unit and x.clan == 2 and x.grade == 1)
        rgs = [g._new(rp, 0) for _ in range(3)]
        for u, p in zip(rgs, ("FL", "FR", "BL")):
            g.move(u, "hand")
            g.call(u, p)
            g.inst[u].rested = True
        d = g.p[0].deck[-1]
        g.move(d, "damage")
        ab = hc.for_card(c)[0]
        f = ip.Frame(ab, 0, g.vg(0), c.id, "auto", {})
        answers = iter([("yes",), ("pick", rgs[0]), ("pick", rgs[1])])
        while not ab.hard(g, f):
            f.answer = next(answers)
        self.assertEqual([g.inst[u].rested for u in rgs], [False, False, True])
        self.assertTrue(g.inst[d].face_down)


class NativePansmermiaYumna(unittest.TestCase):
    def _g(self):
        from vgsim.tests import test_interp as ti
        if ti.DB is None:
            ti.setUpModule()
        g = ti.game(ti.S)
        return g, ti

    def test_pansmermia_searches_and_discards(self):
        """DZ-BT01/008 #2 (FightAbility_DZ_BT01_008_2): persona ride, EB3, a grade 3+ unit (other name than the VG) or a
        set order from the deck to hand, shuffle, then discard a hand card (only if one was revealed)."""
        from vgsim import hardcoded as hc
        from vgsim import interp as ip
        g, ti = self._g()
        c = next(x for x in g.db.values() if x.code == "DZ-BT01/008")
        ab = hc.for_card(c)[1]
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        me = g.p[0]
        me.persona_turn, me.energy = g.turn, 3
        want = next(x for x in me.deck if g.card(x).is_unit and g.card(x).grade >= 3
                    and g.card(x).name not in g.names(g.vg(0)))
        hand0 = len(me.hand)
        f = ip.Frame(ab, 0, u, c.id, "auto", {})
        answers = iter([("yes",), ("pick", want), ("pick", None)])
        while not ab.hard(g, f):
            a = next(answers)
            f.answer = ("pick", me.hand[0]) if a == ("pick", None) else a
        self.assertNotIn(want, me.deck)
        self.assertEqual(len(me.hand), hand0)            # + the searched card, - the discard

    def test_yumna_needs_two_or_less_opponent_rear_guards(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        me = g.p[0]
        d = me.deck[-1]
        g.move(d, "damage")
        me.energy = 2
        self.assertTrue(hc.yumna_boost.live(g, {"player": 0}))
        unit = ti.find(lambda x: x.is_unit and x.grade == 1)
        for p in ("FL", "FR", "BL"):
            x = g._new(unit, 1)
            g.move(x, "hand")
            g.call(x, p)
        self.assertFalse(hc.yumna_boost.live(g, {"player": 0}))


class NativeD13Dragons(unittest.TestCase):
    """Item 9: the five D-BT13 grade-4 support dragons (D-BT13 factory cases 5501 / 5504 / 5506 / 5509 / 5512, no RTTI names
    of their own) had no rows; modelled from the text with one builder."""

    def _g(self):
        from vgsim.tests import test_interp as ti
        if ti.DB is None:
            ti.setUpModule()
        return ti.game(ti.S), ti

    def _run(self, g, ab, u, answers=()):
        from vgsim import interp as ip
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "auto", {})
        it = iter(answers)
        while not ab.hard(g, f):
            f.answer = next(it)
        return f

    def test_marstoge_rc_and_gc(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = next(x for x in g.db.values() if x.code == "D-BT13/007")
        g4 = ti.find(lambda x: x.is_unit and x.grade == 4)
        ti.set_vg(g, 0, g4)                               # the vanguard is grade 4: no reveal needed
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        base, soul = g.power(u, battle_bonus=False), len(g.p[0].soul)
        self._run(g, hc.for_card(c)[0], u)
        self.assertEqual(g.power(u, battle_bonus=False) - base, 10000)
        self.assertEqual(len(g.p[0].soul), soul + 1)

    def test_nothing_without_a_grade_4(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        ti.set_vg(g, 0, ti.find(lambda x: x.is_unit and x.grade == 3 and x.power > 0))
        for x in [x for x in g.p[0].hand if g.card(x).grade == 4]:
            g.move(x, "deck_bottom")
        c = next(x for x in g.db.values() if x.code == "D-BT13/007")
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        base = g.power(u, battle_bonus=False)
        self._run(g, hc.for_card(c)[0], u)
        self.assertEqual(g.power(u, battle_bonus=False), base)

    def test_discard_draw(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = next(x for x in g.db.values() if x.code == "D-BT13/002")
        u = g._new(c.id, 0)
        g.move(u, "drop")
        hand = len(g.p[0].hand)
        self._run(g, hc.for_card(c)[1], u)
        self.assertEqual(len(g.p[0].hand), hand + 1)


class NativeStealthWalbrigia(NativeD13Dragons):
    def test_kudenmusubi_called_rested(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = next(x for x in g.db.values() if x.code == "DZ-BT01/053")
        u = g._new(c.id, 0)
        g.move(u, "drop")
        f = self._run(g, hc.for_card(c)[0], u, [("yes",), ("circle", "FL")])
        self.assertEqual((g.pos_of(u), g.inst[u].rested), ("FL", True))

    def test_kageichi_sb2_draw(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = next(x for x in g.db.values() if x.code == "DZ-BT01/078")
        u = g._new(c.id, 0)
        g.move(u, "drop")
        for x in g.p[0].deck[-2:]:
            g.move(x, "soul")
        hand, soul = len(g.p[0].hand), len(g.p[0].soul)
        self._run(g, hc.for_card(c)[0], u, [("yes",)])
        self.assertEqual((len(g.p[0].hand), len(g.p[0].soul)), (hand + 1, soul - 2))

    def test_walbrigia_rc(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        ti.set_vg(g, 0, ti.find(lambda x: x.is_unit and x.grade == 4))
        c = next(x for x in g.db.values() if x.code == "D-LBT04/003")
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        g.move(g.p[0].deck[-1], "damage")
        base, hand = g.power(u, battle_bonus=False), len(g.p[0].hand)
        self._run(g, hc.for_card(c)[0], u, [("yes",)])
        self.assertEqual((g.power(u, battle_bonus=False) - base, len(g.p[0].hand)), (10000, hand + 1))


class NativeTriumphMagnolia(NativeD13Dragons):
    """Item 9: DZ-BT01 Triumph / Magnolia support (factory cases, no RTTI names, no rows): rode-upon AUTOs + CONTs
    (engine._cont_pass hard_cont)."""

    def _card(self, g, code):
        return next(x for x in g.db.values() if x.code == code)

    def _named(self, ti, part):
        return ti.find(lambda x: x.is_unit and x.grade == 3 and part in x.name)

    def _ride_frame(self, g, ab, u, new, answers=()):
        from vgsim import interp as ip
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "auto", {"fsub": new})
        it = iter(answers)
        while not ab.hard(g, f):
            f.answer = next(it)
        return f

    def test_kitenraiz_calls_itself_when_rode_by_triumph(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-BT01/076")
        u = g._new(c.id, 0)
        g.move(u, "soul")
        new = g._new(self._named(ti, "Triumph Dragon"), 0)
        self._ride_frame(g, hc.for_card(c)[0], u, new, [("yes",), ("circle", "FL")])
        self.assertEqual(g.pos_of(u), "FL")

    def test_kitenraiz_not_by_another_name(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-BT01/076")
        u = g._new(c.id, 0)
        g.move(u, "soul")
        new = g._new(ti.find(lambda x: x.is_unit and x.grade == 3 and "Triumph" not in x.name), 0)
        f = self._ride_frame(g, hc.for_card(c)[0], u, new)
        self.assertNotEqual(f.asked, "ab_use")

    def test_karaleor_rc_power_with_triumph_vanguard(self):
        g, ti = self._g()
        c = self._card(g, "DZ-BT01/080")
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        base = g.power(u, battle_bonus=False)
        ti.set_vg(g, 0, self._named(ti, "Triumph Dragon"))
        g.tp = 0
        self.assertEqual(g.power(u, battle_bonus=False) - base, 5000)
        g.tp = 1
        self.assertEqual(g.power(u, battle_bonus=False), base)

    def test_lattice_salvages_a_grade3(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-BT01/121")
        u = g._new(c.id, 0)
        g.move(u, "soul")
        g.move(g.p[0].deck[-1], "soul")
        x = g._new(ti.find(lambda k: k.is_unit and k.grade == 3), 0)
        g.move(x, "drop")
        new = g._new(self._named(ti, "Magnolia"), 0)
        self._ride_frame(g, hc.for_card(c)[0], u, new, [("yes",), ("pick", x)])
        self.assertIn(x, g.p[0].hand)

    def test_spinoassaulter_power_on_retire_by_g3_vanguard(self):
        from vgsim import hardcoded as hc
        from vgsim import interp as ip
        g, ti = self._g()
        ti.set_vg(g, 0, ti.find(lambda k: k.is_unit and k.grade == 3))
        c = self._card(g, "DZ-BT01/075")
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "FL")
        foe = g._new(ti.find(lambda k: k.is_unit and k.grade == 1), 1)
        base = g.power(u, battle_bonus=False)
        f = ip.Frame(hc.for_card(c)[0], 0, u, c.id, "auto", {"subject": foe})
        hc.for_card(c)[0].hard(g, f)
        self.assertEqual(g.power(u, battle_bonus=False) - base, 10000)


class NativeBT02(NativeTriumphMagnolia):
    def test_vyrgilla_whole_deck_when_rode_by_vyrgilla(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-BT02/069")
        u = g._new(c.id, 0)
        g.move(u, "soul")
        x = g._new(ti.find(lambda k: k.is_unit and k.grade == 2), 0)
        g.move(x, "deck_bottom")                         # deep in the deck: only the whole-deck look finds it
        new = g._new(ti.find(lambda k: k.is_unit and k.grade == 3 and "Vyrgilla" in k.name), 0)
        deck = len(g.p[0].deck)
        self._ride_frame(g, hc.for_card(c)[0], u, new, [("pick", x)])
        self.assertIn(x, g.p[0].hand)
        self.assertEqual((len(g.p[0].deck), g.p[0].looked), (deck - 1, []))

    def test_baldareid_power_while_boosting(self):
        from vgsim import engine as en
        g, ti = self._g()
        ti.set_vg(g, 0, ti.find(lambda k: k.is_unit and k.grade == 3))
        c = self._card(g, "DZ-BT02/009")
        u = g._new(c.id, 0)
        g.move(u, "hand")
        g.call(u, "BL")
        for _ in range(2):
            o = g._new(ti.find(lambda k: en.is_set_order(k)), 0)
            g.move(o, "order_zone")
        base = g.power(u, battle_bonus=False)
        g.battle = en.Battle("FL", None, [])
        g.battle.booster = u
        self.assertEqual(g.power(u, battle_bonus=False) - base, 5000)


class NativeTriumphDragon(NativeTriumphMagnolia):
    def test_act_searches_same_name_and_power(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-SD01/001")
        ti.set_vg(g, 0, c.id)
        vg = g.vg(0)
        x = g._new(c.id, 0)
        g.move(x, "deck_bottom")
        for d in g.p[0].deck[-1:]:
            g.move(d, "damage")
        base = g.power(vg, battle_bonus=False)
        self._run(g, hc.for_card(c)[0], vg, [("pick", x)])
        self.assertIn(x, g.p[0].hand)
        self.assertEqual(g.power(vg, battle_bonus=False) - base, 10000)

    def test_auto_eb4_retires_and_crit(self):
        from vgsim import hardcoded as hc
        g, ti = self._g()
        c = self._card(g, "DZ-SD01/001")
        ti.set_vg(g, 0, c.id)
        vg = g.vg(0)
        foe = g._new(ti.find(lambda k: k.is_unit and k.grade == 1), 1)
        g.move(foe, "hand")
        g.call(foe, "FL")
        g.p[0].energy = 4
        self._run(g, hc.for_card(c)[1], vg, [("yes",), ("pick", foe)])
        self.assertEqual((g.zone_of(foe), g.p[0].energy), ("drop", 0))


class NativeFlareCosmor(NativeTriumphMagnolia):
    def test_called_behind_ezerwur_then_stands_with_it(self):
        from vgsim import hardcoded as hc
        from vgsim import interp as ip
        g, ti = self._g()
        c = self._card(g, "DZ-SS07/011")
        u = g._new(c.id, 0)
        g.move(u, "drop")
        ez = g._new(ti.find(lambda k: k.is_unit and "Ezerwur" in k.name), 0)
        g.move(ez, "hand")
        g.call(ez, "FR")
        g.move(g.p[0].deck[-1], "damage")
        ab = hc.for_card(c)
        f = ip.Frame(ab[0], 0, u, c.id, "auto", {"subject": ez})
        it = iter([("yes",)])
        while not ab[0].hard(g, f):
            f.answer = next(it)
        self.assertEqual(g.pos_of(u), "BR")
        g.inst[u].rested = True
        ab[1].hard(g, ip.Frame(ab[1], 0, u, c.id, "auto", {"subject": ez}))
        self.assertFalse(g.inst[u].rested)


class GivenRowDiesWhenGiverMoves(NativeD13Dragons):
    """085416 #111 / 165938 #166 (vt107): an AUTO row given by action 88 never starts once its giver left the place it gave
    from; a giver that stayed keeps it (Accend #4 on VC)."""

    def test_grant_alive(self):
        g, ti = self._g()
        giver = g._new(ti.find(lambda k: k.is_unit and k.grade == 1), 0)
        g.move(giver, "hand")
        g.call(giver, "BR")
        g.__dict__.setdefault("grant_from", {})[(giver, 1, 3)] = (giver, "circle", "BR")
        self.assertTrue(g.grant_alive(giver, 1, 3))
        g.inst[giver].pos = "FR"                         # swapped (FightActExchange)
        self.assertFalse(g.grant_alive(giver, 1, 3))
        self.assertTrue(g.grant_alive(giver, 1, 4))      # a row with no noted giver: alive


def cdb_boost():
    from vgsim import carddb as cdb
    return cdb.SK_BOOST


class FilterDefaults(unittest.TestCase):
    """Item 6 (filters): the exe has two filter switches. query_filter_pair 0x1400b9060 (selects / costs / conditions: the
    card query) switches on type - 1 (dec eax; vgre prints that index as "case N"): types 1-13, 15-23, 26-34 add a criterion,
    0 / 14 / 24 / 25 / > 34 add NONE (corrected 2026-12-05 night: I first read the labels as types and turned off 13 nation /
    23 grade). record_filter_pairs 0x1400b1e20 (trigger filters, no bias) handles 1-8, 10-13, 15-31; its default (9, 14,
    > 31) returns FALSE (0x1400b1f9c xor al, al)."""

    def setUp(self):
        from vgsim import interp as ip
        self.ip = ip
        self.g = t.reach("attack")
        self.u = self.g.vg(0)

    def test_query_path_14_24_25_add_no_criterion(self):
        for ft in (14, 24, 25):
            self.assertTrue(self.ip.filter_ok(self.g, self.u, ft, 12345), ft)

    def test_query_path_13_nation_23_grade_work(self):
        c = self.g.card(self.u)
        self.assertFalse(self.ip.filter_ok(self.g, self.u, 13, c.nation + 1))
        self.assertTrue(self.ip.filter_ok(self.g, self.u, 13, c.nation))

    def test_record_path_unknown_is_false(self):
        for ft in (9, 14, 34, 1999):
            self.assertFalse(self.ip.filter_ok(self.g, self.u, ft, 0, record=True), ft)
        c = self.g.card(self.u)
        self.assertTrue(self.ip.filter_ok(self.g, self.u, 13, c.nation, record=True))   # 13 = nation on this path


if __name__ == "__main__":
    unittest.main()
