"""Milestone 3 step 2 codes: the events the engine now fires (recorded where they happen), and the new conditions,
costs and actions on the real rows that use them. Registered with test_interp's @covers.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_codes_m3
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.engine import Game
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import S, V, covers, damage, finish_battle, game, main_of, put, set_vg, settle, to
from vgsim.tests.test_rules import stack, take, to_battle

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
    return _BY_CODE[code]


def record(g):
    """Wrap g.fire: [(event, subject)] in firing order."""
    log = []
    orig = g.fire

    def rec(event, subject, *a, **k):
        log.append((event, subject))
        return orig(event, subject, *a, **k)
    g.fire = rec
    return log


def evs(log):
    return [e for e, _s in log]


def fresh():
    g = Game(ti.DB, cdb.load_deck(V[1], V[0], ti.DB), cdb.load_deck(V[2], V[0], ti.DB), seed=11, first=0)
    return g


class EngineEvents(unittest.TestCase):
    """Where the engine fires each new event code."""

    @covers(("event", 9), ("event", 70), ("event", 317), ("event", 266))
    def test_phase_starts(self):
        g = fresh()
        log = record(g)
        g.apply(("mulligan", ()))
        g.apply(("mulligan", ()))
        self.assertIn(9, evs(log))                       # first player's ride phase
        while g.turn < 3 and not g.over:
            kind = g.pending[1]
            g.apply(("pass",) if kind == "ride" else ("end",) if kind in ("main", "attack") else
                    ("done",) if kind == "guard" else g.legal_moves()[0])
        self.assertIn(70, evs(log))                      # end phase of turn 1
        self.assertIn(317, evs(log))                     # draw phase draw
        g2 = game(V)
        log2 = record(g2)
        set_vg(g2, 0, cid("BT01/001"))
        put(g2, 0, cid("BT01/043"), "FL")
        to_battle(g2)
        self.assertIn(266, evs(log2))                    # beginning of the attack step

    @covers(("event", 192), ("event", 193), ("event", 288), ("event", 162), ("event", 124), ("event", 391), ("event", 47),
            ("event", 210), ("event", 256), ("event", 140), ("event", 395), ("event", 81), ("event", 171),
            ("event", 110), ("event", 64), ("event", 120), ("event", 295), ("event", 119), ("event", 230),
            ("event", 591), ("event", 27), ("event", 328), ("event", 298), ("event", 390))
    def test_zone_moves(self):
        g = game(V)
        main_of(g, 0)
        log = record(g)
        u = to(g, 0, cid("BT01/043"), "soul")
        log.clear()                                      # (deck -> soul fires the PutSoul events 203 / 212 / 368)
        g.move(u, "drop")
        self.assertEqual(evs(log)[:3], [192, 907, 193])   # 907: otherev.c re-fires 192 (engine 10.6.92)
        log.clear()
        u = put(g, 0, cid("BT01/011"), "FL")
        g.move(u, "hand")                                # FightActReturnHand: 124 for any return, 162 only when the
        self.assertEqual([e for e in evs(log) if e in (288, 124)], [288, 124])   # effect's source is on VC (0x1400f43cb)
        self.assertNotIn(162, evs(log))
        log.clear()
        u = put(g, 0, cid("BT01/011"), "FL")
        g.frames.append(ip.Frame(ti.DB["cards"][g.inst[g.vg(0)].cid].abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto"))
        g.move(u, "hand")
        g.frames.pop()
        self.assertEqual([e for e in evs(log) if e != 445][:3], [288, 124, 162])   # (445: this unit leaves the RC)
        log.clear()
        g.move(g.p[0].deck[0], "damage")
        self.assertIn(391, evs(log))
        log.clear()
        u = take(g, 0, cid("BT01/042"))
        g.move(u, "gc")
        g.retire(u)
        self.assertIn(47, evs(log))
        for origin, want in (("deck", (210, 256)), ("soul", (140, 395)), ("drop", (81, 171))):
            log.clear()
            u = take(g, 0, cid("BT01/021"))
            if origin != "deck":
                g.move(u, origin)
            g.call(u, "FR")
            for e in want + (64, 120, 295):
                self.assertIn(e, evs(log), (origin, e))
        log.clear()
        g.phase = "battle"
        g.call(to(g, 0, cid("BT01/041"), "hand"), "BR")
        self.assertIn(110, evs(log))
        log.clear()
        g._place_vg(0, take(g, 0, cid("BT01/009")), g.vg(0))
        self.assertTrue({119, 230, 591} <= set(evs(log)))
        main_of(g, 1)                                   # P2's main phase: P1's rear-guard to the drop
        log.clear()
        g.retire(g.p[0].circles["FR"], by=1)
        self.assertTrue({27, 328} <= set(evs(log)))
        main_of(g, 0)
        log.clear()
        g.retire(g.p[0].circles["BR"])
        self.assertIn(298, evs(log))
        g.phase = "end"
        log.clear()
        g.retire(put(g, 0, cid("BT01/042"), "FL"))
        self.assertIn(390, evs(log))

    @covers(("event", 54), ("event", 43), ("event", 80), ("event", 176), ("event", 165), ("event", 345),
            ("event", 283), ("event", 26), ("event", 24), ("event", 28), ("event", 268), ("event", 316),
            ("event", 307), ("event", 49), ("event", 305), ("event", 123), ("event", 40), ("event", 294),
            ("event", 269), ("event", 337), ("event", 303))
    def test_battle(self):
        g = game(V)
        set_vg(g, 0, cid("BT01/001"))
        set_vg(g, 1, cid("BT01/001"))
        put(g, 0, cid("BT01/021"), "FL")                 # grade 2 attacker
        put(g, 0, cid("BT01/042"), "BL")                 # grade 1 booster
        tgt = put(g, 1, cid("BT01/011"), "FL")
        to(g, 1, cid("BT01/043"), "hand")
        log = record(g)
        to_battle(g)
        g.apply(("attack", "FL", "FL", True))
        self.assertTrue({54, 43, 80, 176, 165} <= set(evs(log)))
        self.assertIn(345, evs(log))
        g.apply(next(m for m in g.legal_moves() if m[0] == "guard"))
        self.assertIn(283, evs(log))
        g.apply(("done",))
        finish_battle(g)
        g._run()
        hit = g.zone_of(tgt) == "drop"
        if hit:
            self.assertTrue({24, 28, 268} <= set(evs(log)))
        self.assertIn(49, evs(log))
        self.assertNotIn(305, evs(log))                  # 305: only a vanguard attacker that did not hit (close_step_events)
        g2 = game(V)
        set_vg(g2, 0, cid("BT01/001"))
        set_vg(g2, 1, cid("BT01/043"))                   # a grade 1 vanguard: the attack hits
        put(g2, 0, cid("BT01/021"), "FR")
        put(g2, 1, cid("BT01/011"), "FL")                # interceptor
        log2 = record(g2)
        to_battle(g2)
        g2.apply(("attack", "FR", "VC", False))
        icp = [m for m in g2.legal_moves() if m[0] == "intercept"]
        if icp:
            g2.apply(icp[0])
            self.assertIn(26, evs(log2))
        g2.apply(("done",))
        finish_battle(g2)
        g2._run()
        self.assertIn(123, evs(log2))
        self.assertTrue({316, 307} <= set(evs(log2)) or 24 not in evs(log2))
        while g2.pending and g2.pending[1] != "attack":
            g2.apply(g2.legal_moves()[0])
        log2.clear()
        g2.apply(("attack", "VC", "VC", False))
        g2.apply(("done",))
        finish_battle(g2)
        g2._run()
        self.assertTrue({269, 337, 303} <= set(evs(log2)))
        if 24 in evs(log2):
            self.assertTrue({40, 294} <= set(evs(log2)))

    @covers(("event", 342), ("event", 369), ("event", 401), ("event", 60), ("action", 17))
    def test_stand(self):
        g = game(V)
        main_of(g, 0)
        g.phase = "battle"
        u = put(g, 0, cid("BT01/011"), "FL")
        put(g, 0, cid("BT01/042"), "BL")
        g.inst[u].rested = True
        log = record(g)
        g.stand(u, by=0)
        self.assertFalse(g.inst[u].rested)
        self.assertEqual(g.inst[u].stood_turn, g.turn)
        self.assertTrue({342, 369, 401, 60} <= set(evs(log)))


class Reveal(unittest.TestCase):
    @covers(("action", 8), ("condition", 39), ("condition", 41))
    def test_devil_summoner_reveal_and_call(self):
        ds, g1, g3 = cid("BT02/042"), cid("BT01/075"), cid("BT01/020")   # Spike Brothers grade 1 / grade 3
        g = game(V)
        main_of(g, 0)
        stack(g, 0, [g1])
        top = g.p[0].deck[-1]
        g.call(to(g, 0, ds, "hand"), "FL")
        settle(g)
        self.assertEqual(g.zone_of(top), "circle")       # grade 1 Spike Brothers: called (condition 39)
        g = game(V)
        main_of(g, 0)
        stack(g, 0, [g3])
        top = g.p[0].deck[-1]
        g.call(to(g, 0, ds, "hand"), "FL")
        settle(g)
        self.assertEqual(g.zone_of(top), "deck")         # grade 3: not called, the deck is shuffled (41)


    def test_boost_filter_tests_the_boosted_unit(self):
        g = game(V)
        set_vg(g, 0, cid("BT01/002"))                    # Blaster Blade
        wingal = put(g, 0, cid("BT01/044"), "BC")        # "When this unit boosts a card named Blaster Blade"
        log = []
        g.probe = type("P", (), {"not_triggered": lambda s, *a: log.append(a[-1]),
                                 "__getattr__": lambda s, n: (lambda *a, **k: None)})()
        to_battle(g)
        g.apply(("attack", "VC", "VC", True))
        self.assertNotIn("trigger filter", log)
        self.assertTrue(any(e["holder"] == wingal for e in g.standby) or g.power(g.vg(0)) >= 14000)


    def test_zone_low_0x77_reads_the_last_history_card(self):
        def new(g, code, zone, pos=None, face_up=True):
            u = g._new(cid(code), 0)
            g.p[0].deck.insert(0, u)
            g.inst[u].zone = "deck"
            g.move(u, "circle", pos) if pos else g.move(u, zone)
            if zone == "damage":
                g.inst[u].face_down = not face_up
            return u
        import copy
        PALE_MOON = ("BT03/014", "BT03/016", "BT03/028", "BT03/029")   # grades 2, 1, 1, 1

        def venus(zone_low):
            """Venus Luquier BT15/007 #0 with its select on zone 0x800<low>: (soul before, soul after, called units)."""
            g = game(V)
            vg = set_vg(g, 0, cid("BT15/007"))
            for _ in range(4):
                new(g, "BT07/004", "damage")             # face-up "Silver Thorn" cards pay the CB
            for code in PALE_MOON:
                new(g, code, "soul")                     # Pale Moon units in the soul
            card = ti.DB["cards"][cid("BT15/007")]
            ab = copy.deepcopy(card.abilities[0])
            ab.st[1]["selects"][0]["zone"] = 0x80000 | zone_low
            g.ability_of = (lambda orig: lambda c, i: ab if (c, i) == (card.id, 0) else orig(c, i))(g.ability_of)
            main_of(g, 0)
            g._run()
            soul = len(g.p[0].soul)
            f = ip.Frame(ab, 0, vg, card.id, "act")
            for _ in range(40):
                if ip.run(g, f):
                    break
                opts = g.pending[2]["options"]
                f.answer = next((o for o in opts if o[0] == "pick"), opts[0])
                g.pending = None
            called = [u for c, u in g.p[0].circles.items() if c != "VC" and u is not None]
            return soul, len(g.p[0].soul), called, g
        # the game's 0x77 never reads the select's grade: with no history-0x11 card nothing can be called
        # (VGDD2.exe 0x1400b709a); this was the shipped row (0x80077, grade 6) = the user's bug
        soul, after, called, g = venus(0x77)
        self.assertEqual(after, soul + 2)
        self.assertEqual(called, [])
        # the fixed row (0x800FD, engine 10.6.86): up to five Pale Moon with grade sum <= 6 are called from the soul
        if ip.engine_at_least(86):
            soul, after, called, g = venus(0xFD)
            self.assertTrue(called)
            self.assertLessEqual(sum(g.card(u).grade for u in called), 6)
        # Alden D-BT13/011 #1 (zone 0x40077, no grade), from step 1 (its step-0 condition 100 is not in vgsim):
        # the rear-guard it returned is the history-0x11 card; up to two from the hand with grades summing to <= 2
        g = game(S)
        vg = set_vg(g, 0, cid("D-BT13/011"))
        h1 = [new(g, "DZ-BT01/052", "hand"), new(g, "DZ-BT01/053", "hand")]
        h2 = new(g, "DZ-BT01/005", "hand")                # grade 2: does not fit next to a grade 1
        g.p[0].history.append((ip.HIST_0x11, cid("DZ-BT01/005")))
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("D-BT13/011")].abilities[1], 0, vg, cid("D-BT13/011"), "auto")
        f.k = 1
        for _ in range(20):
            if ip.run(g, f):
                break
            opts = g.pending[2]["options"]
            f.answer = next((o for o in opts if o[0] == "pick" and o[1] in h1), opts[0])
            g.pending = None
        self.assertEqual(sorted(g.zone_of(u) for u in h1), ["circle", "circle"])
        self.assertEqual(g.zone_of(h2), "hand")

    def test_nouvelle_vague_hook_nullifies_opponent_triggers(self):
        g = game(V)                                      # eb09.c (engine 10.6.64+), keyed on the card id
        set_vg(g, 0, cid("EB09/001"))
        main_of(g, 0)
        crit = next(u for u in g.p[1].deck if g.card(u).trigger_kind == cdb.TR_CRIT)
        g.p[1].deck.remove(crit)
        g.p[1].deck.append(crit)                         # top of the opponent's deck: their damage check
        g._reveal(1, "damage")
        if ip.engine_at_least(64):
            self.assertTrue(g.trig.done)                 # nullified: no critical / power to give
            self.assertIsNone(g.pending)

    @covers(("action", 901), ("action", 902))
    def test_engine_10_6_87_win_and_face_down(self):
        if not ip.engine_at_least(87):
            self.skipTest("engine 10.6.87 not installed")
        # BT15/000 Omega Glendios #0: LB5, beginning of your main phase, the opponent has 5+ locked cards -> you win
        g = game(V)
        set_vg(g, 0, cid("BT15/000"))
        damage(g, 0, 5)
        for pos in ("FL", "FR", "BL", "BC", "BR"):
            g.lock(put(g, 1, cid("BT01/043"), pos), by=0)
        g.turn, g.tp, g.pending, g.battle, g.trig = 5, 0, None, None, None
        g.phase = "main_start"
        settle(g)
        self.assertTrue(g.over)
        self.assertEqual(g.winner, 0)
        # BT15/031 Cold Death #0: the opponent's top card onto an RC the opponent picks, locked, no placement events
        g = game(V)
        set_vg(g, 0, cid("BT13/007"))                    # a Link Joker vanguard
        damage(g, 0, 1)
        g.lock(put(g, 1, cid("BT01/043"), "FL"), by=0)   # the opponent has a locked card
        main_of(g, 0)
        top = g.p[1].deck[-1]
        log = record(g)
        cold = to(g, 0, cid("BT15/031"), "hand")
        g.call(cold, "FR")
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.zone_of(top), "circle")
        self.assertEqual(g.inst[top].owner, 1)
        self.assertTrue(g.inst[top].locked)
        self.assertNotIn((2, top), log)                  # put, not called: no "placed on RC" event for it
        # BT15/005 The Re-birth #0 step 1 counts YOUR locked cards (0x10064), not the opponent's
        g = game(V)
        mine = put(g, 0, cid("BT01/042"), "FL")
        g.lock(mine, by=0)
        g.lock(put(g, 1, cid("BT01/043"), "FL"), by=0)
        self.assertEqual(ip.zone_cards(g, 0, 0x10064), [mine])

    @covers(("action", 903))
    def test_engine_10_6_88_rubidium_redirects_the_attack(self):
        if not ip.engine_at_least(88):
            self.skipTest("engine 10.6.88 not installed")
        # BT15/032 Rubidium #0: placed on GC, [retire it], your VC is Omega Glendios -> your Я rear-guard is attacked
        # instead, and the guardians already called guard it (action 563, redirect.c)
        g = game(V)
        set_vg(g, 0, cid("BT01/042"))                    # the attacker: an 8000 vanguard
        omega = set_vg(g, 1, cid("BT15/000"))
        rg = put(g, 1, cid("BT12/003"), "FL")            # a rear-guard with Я in its name
        wall = to(g, 1, cid("BT01/048"), "hand")         # a vanilla 5000 shield
        rub = to(g, 1, cid("BT15/032"), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.pending[1], "guard")
        g.apply(("guard", wall))
        g.apply(("guard", rub))

        def pick(g_, k, ms):
            if ("yes",) in ms:
                return ("yes",)
            return next((m for m in ms if rg in m), None)
        settle(g, pick)
        b = g.battle
        self.assertEqual(b.targets, [("FL", rg)])
        self.assertEqual(b.guard_of[wall], rg)           # the shield now counts for the rear-guard
        self.assertEqual(g.zone_of(rub), "drop")         # retired for the cost
        self.assertEqual(g.power(rg), g.card(rg).power + g.shield(wall))
        self.assertEqual(g.power(omega), g.power(omega, battle_bonus=False))
        dmg = len(g.p[1].damage)
        finish_battle(g)
        self.assertEqual(len(g.p[1].damage), dmg)        # the vanguard was not hit
        self.assertEqual(g.zone_of(rg), "circle")        # 8000 < 11000 + 5000: no hit on the rear-guard either
        # no battle: nothing
        g = game(V)
        rg = put(g, 1, cid("BT12/003"), "FL")
        self.assertFalse(ip.redirect(g, rg))

    @covers(("condition", 45), ("condition", 33), ("condition", 28), ("condition", 134))
    def test_result_list_conditions_45_and_28(self):
        # VGDD2.exe: 45 / 33 = this ability's result list has / has no type 3 (FightActCall, FightActCallGuardian),
        # 28 / 134 = has / has no type 0x24 (FightActReturnDeck), at any earlier step of the ability
        g = game(V)
        f = ip.Frame(None, 0, None, 0, 2) if hasattr(ip, "Frame") else None
        if f is None:
            self.skipTest("no Frame class")
        c45, c33, c28, c134 = ({"kind": k} for k in (45, 33, 28, 134))
        self.assertEqual([ip.condition(g, f, c) for c in (c45, c33, c28, c134)], [False, True, False, True])
        f.results.append((ip.RES_CALL, 1))
        f.results.append((ip.RES_TO_DECK, 2))
        self.assertEqual([ip.condition(g, f, c) for c in (c45, c33, c28, c134)], [True, False, True, False])
        f.sel[0] = [3]                                   # a chosen card is not a call
        f.results = []
        f.step_done[0], f.k = True, 1
        self.assertFalse(ip.condition(g, f, c45))
        # BT15/014 Dragonic Burnout #0 (0.1.13): an Overlord from the drop to the bottom of the deck, "if you put a card
        # this way" (28), [SB1] retire an opponent's rear-guard
        g = game(V)
        set_vg(g, 0, cid("BT01/004"))                    # a Kagero vanguard
        ov = to(g, 0, cid("BT05/005"), "drop")           # an Overlord in the drop zone
        to(g, 0, cid("BT01/042"), "soul")
        their = put(g, 1, cid("BT01/042"), "FL")
        main_of(g, 0)
        burn = to(g, 0, cid("BT15/014"), "hand")
        soul = len(g.p[0].soul)
        g.call(burn, "FR")
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.p[0].deck[0], ov)             # the bottom of the deck
        self.assertEqual(len(g.p[0].soul), soul - 1)     # Soul Blast 1 paid
        self.assertEqual(g.zone_of(their), "drop")       # and the rear-guard retired

    def test_alfred_lb5_only_from_the_deck(self):
        # BT15/003 Alfred #0 (vintage_bt15 0.1.14): event 256 "your other unit is placed on RC from your deck" + the
        # trigger filter Blaster Blade Liberator; on event 64 (until 0.1.13) a hand call fired it too (user, in game)
        g = game(V)
        alf = set_vg(g, 0, cid("BT15/003"))
        if 256 not in g.card(alf).abilities[0].events:
            self.skipTest("vintage_bt15 older than 0.1.14 in the card cache")
        damage(g, 0, 5)
        main_of(g, 0)
        g.call(to(g, 0, cid("TD08/006"), "hand"), "FL")
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.crit(alf), 1)                 # from the hand: nothing
        g.call(to(g, 0, cid("TD08/006"), "deck"), "FR")
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.crit(alf), 2)                 # from the deck: +10000 / critical +1

    def test_grand_ezel_unlocks_only_your_cards(self):
        # BT14/003 Grand Ezel Scissors #0 (vintage_bt14 0.1.14): "unlock all of your locked cards" on zone 0x10064;
        # on 0x10066 (until 0.1.13) it unlocked the opponent's locked cards too
        g = game(V)
        ezel = set_vg(g, 0, cid("BT14/003"))
        st0 = g.card(ezel).abilities[0].st[0]
        # ours 0.1.14+: select zone 0x10064; the author's (DZ-LBT02.3.0, vintage_bt14 1.0.0): action 247 on target 0xC0064
        if not (st0["selects"] and st0["selects"][0]["zone"] == 0x10064 or st0["effects"][0]["target"] == 0xC0064):
            self.skipTest("vintage_bt14 older than 0.1.14 in the card cache")
        damage(g, 0, 4)
        for _ in range(2):
            to(g, 0, cid("BT01/042"), "soul")
        mine = put(g, 0, cid("BT01/048"), "FL")          # not BT01/042: put() would take the soul's copies
        theirs = put(g, 1, cid("BT01/043"), "FL")
        g.lock(mine, by=0)
        g.lock(theirs, by=0)
        main_of(g, 0)
        g._cc = None
        act = [m for m in g._act_moves(0) if m[1] == ezel and m[3] == 0]
        self.assertTrue(act)
        g.pending = (0, "main", None)
        g.apply(act[0])
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertFalse(g.inst[mine].locked)
        self.assertTrue(g.inst[theirs].locked)

    @covers(("event", 900))
    def test_engine_10_6_91_kokujyo_opponent_card_bound(self):
        # BT13/050 Kokujyo #0 (vintage_bt13 0.1.13): event 900 (oppbind.c), during your turn an opponent's card is put
        # into the bind zone (any card, any cause), Nubatama vanguard -> this unit +2000 until end of turn, per card
        if not ip.engine_at_least(91):
            self.skipTest("engine 10.6.91 not installed")
        g = game(V)
        set_vg(g, 0, cid("BT01/035"))                    # a Nubatama vanguard
        koku = put(g, 0, cid("BT13/050"), "FL")
        if 900 not in g.card(koku).abilities[0].events:
            self.skipTest("vintage_bt13 older than 0.1.13 in the card cache")
        base = g.power(koku)
        main_of(g, 0)
        for _ in range(2):
            g.move(to(g, 1, cid("BT01/042"), "hand"), "bind")
            settle(g)
        self.assertEqual(g.power(koku), base + 4000)    # two of the opponent's cards bound: two triggers
        g.move(to(g, 0, cid("BT01/043"), "hand"), "bind")
        settle(g)
        self.assertEqual(g.power(koku), base + 4000)    # your own card: nothing
        main_of(g, 1)
        g.move(to(g, 1, cid("BT01/042"), "hand"), "bind")
        settle(g)
        self.assertEqual(g.power(koku), base + 4000)    # the opponent's turn: nothing

    def test_engine_590_freezeray_and_stealth_dragon(self):
        # BT15/016 Freezeray Dragon #0 (0.1.16) and BT13/035 #1 (0.1.13) on the author's event 590 (bt12_e1.c): your
        # opponent's rear-guard is locked by your card's effect -> one trigger per lock
        g = game(V)
        fr = set_vg(g, 0, cid("BT15/016"))
        if 590 not in g.card(fr).abilities[0].events:
            self.skipTest("vintage_bt15 older than 0.1.16 in the card cache")
        damage(g, 0, 4)
        main_of(g, 0)
        base = g.power(fr)
        for pos in ("FL", "FR"):
            g.lock(put(g, 1, cid("BT01/042"), pos), by=0)
            settle(g)
        self.assertEqual(g.power(fr), base + 6000)
        g = game(V)
        set_vg(g, 0, cid("TD11/001"))                    # a Link Joker vanguard
        sd = put(g, 0, cid("BT13/035"), "FL")
        main_of(g, 0)
        g.lock(put(g, 1, cid("BT01/042"), "FR"), by=0)
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.zone_of(sd), "hand")          # "you may return this unit to your hand": yes

    @covers(("condition", 1063), ("action", 904))
    def test_engine_10_6_91_yatagarasu_one_guardian_per_battle(self):
        # BT14/004 Yatagarasu #1 (vintage_bt14 0.1.15): its Genesis guardians' row #3 (event 47) puts the guardian into
        # the soul only if slot 1 is unused in this battle (condition 1063), and marks it (action 904): one per battle
        if not ip.engine_at_least(91):
            self.skipTest("engine 10.6.91 not installed")
        g = game(V)
        ya = set_vg(g, 1, cid("BT14/004"))
        row = next(a for a in g.card(ya).abilities if a.index == 3)
        if not any(c.get("kind") == 1063 for c in row.st[0].get("conditions", [])):
            self.skipTest("vintage_bt14 older than 0.1.15 in the card cache")
        set_vg(g, 0, cid("BT01/042"))
        guards = [to(g, 1, cid("BT10/028"), "hand"), to(g, 1, cid("BT10/031"), "hand")]   # two different Genesis cards
        self.assertNotEqual(guards[0], guards[1])
        soul0 = len(g.p[1].soul)
        to_battle(g, 0, turn=5)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        for u in guards:
            g.apply(("guard", u))
        finish_battle(g)
        settle(g)
        self.assertEqual(len(g.p[1].soul), soul0 + 1)     # two Genesis guardians retired at once: one into the soul
        self.assertEqual(sorted(g.zone_of(u) for u in guards), ["drop", "soul"])
        g = game(V)                                       # a new battle: the slot is free again
        g.once_battle[(1, 1)] = (5, 1)
        f = ip.Frame(row, 1, None, ya, "auto")
        g.turn, g.tp = 5, 0
        g.p[0].battles = 1
        self.assertFalse(ip.condition(g, f, {"kind": 1063, "count": 1}))
        g.p[0].battles = 2
        self.assertTrue(ip.condition(g, f, {"kind": 1063, "count": 1}))

    @covers(("event", 333), ("event", 193), ("event", 395))
    def test_exe_event_categories(self):
        # VGDD2.exe trigger dispatcher 0x1402d5280 (2026-11-07, data/exe_events.json):
        # 193 = during your turn, THIS card from the soul into the drop zone (case 0x1402d5cad -> "this unit"): another
        # card going soul -> drop never reaches a rear-guard's 193 ability (why the Myth Guards moved to 907, 10.6.92)
        g = game(V)
        rg = put(g, 0, cid("BT14/069"), "FL")
        main_of(g, 0)
        u = to(g, 0, cid("BT01/042"), "soul")
        hits = []
        g._maybe_trigger = lambda a, c, h, ev, s, fs, ctx: hits.append((ev, h))
        g.move(u, "drop")
        self.assertNotIn((193, rg), hits)
        # 395 = your unit placed on RC from the soul, THIS unit too (sub_1402d7aa0): fired with this unit as the subject
        g = game(V)
        lion = to(g, 0, cid("BT15/078"), "soul")
        main_of(g, 0)
        seen = []
        orig = g.fire
        g.fire = lambda ev, subject, **kw: (seen.append((ev, subject)), orig(ev, subject, **kw))[1]
        g.call(lion, "FL")
        self.assertIn((395, lion), seen)
        # 333 = your opponent's unit is retired from GC: fired to the other player
        g = game(V)
        seen = []
        orig = g.fire
        g.fire = lambda ev, subject, **kw: (seen.append((ev, subject, kw.get("player"))), orig(ev, subject, **kw))[1]
        gd = to(g, 1, cid("BT01/042"), "hand")
        g.move(gd, "gc")
        g.retire(gd)
        self.assertIn((333, gd, 0), seen)

    @covers(("event", 905), ("event", 906), ("event", 907))
    def test_otherev_events(self):
        """otherev.c (ours, engine 10.6.92): 905 / 906 re-run the game's 307 / 395 for ANOTHER unit (live card not this
        one), 907 re-fires 192 (soul -> drop, any turn) to the owner's cards with the trigger filters on that card."""
        yes = lambda g_, k, ms: ("yes",) if ("yes",) in ms else None   # noqa: E731
        # 907: BT14/069 Myth Guard, Denebola on RC, another Denebola goes soul -> drop
        g = game(V)
        set_vg(g, 0, cid("BT14/004"))                    # a Genesis vanguard
        rg = put(g, 0, cid("BT14/069"), "FL")
        main_of(g, 0)
        base = g.power(rg)
        other = to(g, 0, cid("BT01/042"), "soul")        # a card of another name: nothing
        g.move(other, "drop")
        settle(g, yes)
        self.assertEqual(g.power(rg), base)
        u = to(g, 0, cid("BT14/069"), "soul")
        g.move(u, "drop")
        settle(g, yes)
        self.assertEqual(g.power(rg), base + 3000)
        # 906: BT15/078 Silver Thorn, Upright Lion: not for itself, yes for another Silver Thorn from the soul
        g = game(V)
        set_vg(g, 0, cid("BT15/007"))                    # a Pale Moon vanguard
        lion = to(g, 0, cid("BT15/078"), "soul")
        main_of(g, 0)
        g.call(lion, "FL")
        settle(g, yes)
        base = g.power(lion)
        self.assertEqual(base, g.card(lion).power)
        lydia = to(g, 0, cid("BT12/020"), "soul")         # Silver Thorn Hypnos, Lydia
        g.call(lydia, "FR")
        settle(g, yes)
        self.assertEqual(g.power(lion), base + 3000)
        # 905: BT14/056 Dolgal Liberator: another Liberator hits a vanguard -> +5000; its own hit -> nothing
        for own in (False, True):
            g = game(V)
            set_vg(g, 0, cid("BT15/012"))                # a Gold Paladin vanguard (Liberator, Holy Shine Dragon)
            set_vg(g, 1, cid("BT01/043"))                # a weak vanguard to hit
            damage(g, 0, 2)
            dol = put(g, 0, cid("BT14/056"), "FL" if own else "FR")
            if not own:
                put(g, 0, cid("BT10/012"), "FL")         # Liberator of the Flute, Escrad (9000)
            to_battle(g)
            base = g.power(dol)
            g.apply(("attack", "FL", "VC", False))
            finish_battle(g, yes)
            self.assertEqual(g.power(dol) - base, 0 if own else 5000, own)

    @covers(("action", 315))
    def test_action_315_power_per_same_name(self):
        # action 315 = status Power in the exe's action -> status table; retail BT04/079 Snogal "+1000 for each other unit
        # named Snogal": BT11/102 Mass Production Sailor counts its other copies on VC / RC
        g = game(V)
        a = put(g, 0, cid("BT11/102"), "FL")
        main_of(g, 0)
        base = g.power(a)
        put(g, 0, cid("BT11/102"), "FR")
        put(g, 0, cid("BT11/102"), "BL")
        g._cc = None
        self.assertEqual(g.power(a), base + 2000)

    def test_locked_zone_lows(self):
        g = game(V)                                      # VGDD2.exe: 0x65 = the opponent's locked cards, 0x66 = any player's
        mine = put(g, 0, cid("BT01/042"), "FL")
        theirs = put(g, 1, cid("BT01/043"), "FL")
        g.lock(mine, by=0)
        g.lock(theirs, by=0)
        self.assertEqual(ip.zone_cards(g, 0, 0x10065), [theirs])
        self.assertEqual(sorted(ip.zone_cards(g, 0, 0x10066)), sorted([mine, theirs]))

    def test_battle_zone_lows_are_global(self):
        # Psychic Grey BT08/050 on the booster: "the battle opponent of the boosted unit" through 0x10093
        g = game(V)
        vg = set_vg(g, 0, cid("BT03/020"))               # a Dimension Police vanguard
        put(g, 0, cid("BT08/050"), "BC")
        set_vg(g, 1, cid("BT01/043"))                    # an 8000-or-less vanguard to attack
        to_battle(g)
        before = g.power(vg, battle_bonus=False)
        g.apply(("attack", "VC", "VC", True))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), before + 4000)
        # Cobalt Wave BT13/018 on VC: "when your rear-guard attacks a vanguard, if it is the third battle or more"
        g = game(V)
        vg = set_vg(g, 0, cid("BT13/018"))
        damage(g, 0, 4)
        put(g, 0, cid("BT08/036"), "FL")                 # vanilla Aqua Force rear-guards (Cobalt Wave is a Lord)
        put(g, 0, cid("BT08/090"), "FR")
        to_battle(g)
        before = g.power(vg, battle_bonus=False)
        for attacker in ("VC", "FL"):
            g.apply(("attack", attacker, "VC", False))
            finish_battle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), before)                 # not before the third battle
        g.apply(("attack", "FR", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), before + 2000)

    def test_bind_all_opponent_rear_guards(self):
        g = game(V)
        set_vg(g, 0, cid("BT13/010"))                    # Kabukicongo: bind all opponent's rear-guards (action 49
        damage(g, 0, 4)                                  # on 0xe000e), then +10000 if their bind zone has 3+
        for code, pos in (("BT01/042", "FL"), ("BT01/043", "FR"), ("BT01/011", "BL")):
            put(g, 1, cid(code), pos)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(len(g.p[1].bind), 3)
        self.assertEqual(g.power(g.vg(0)), g.card(g.vg(0)).power + 10000)

    def test_battle_grant_ends_with_the_battle(self):
        g = game(V)
        vg = set_vg(g, 0, cid("EB08/001"))               # Immortal, Asura Kaiser #0 gives #3 until end of that battle
        g.inst[vg].granted.append([cid("EB08/001"), 3, ip.until_of(g, 2)])
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        finish_battle(g)
        self.assertFalse(g.inst[vg].granted)

    def test_act_from_the_soul(self):
        g = game(V)
        set_vg(g, 0, cid("BT03/020"))                    # a Dimension Police vanguard (Daiyusha)
        u = to(g, 0, cid("TD12/012"), "soul")            # Daimariner: {ACT}{Soul}:[put this card into the drop] +3000
        main_of(g, 0)
        g._run()
        act = [m for m in g.legal_moves() if m[0] == "act" and m[1] == u]
        self.assertTrue(act)
        before = g.power(g.vg(0), battle_bonus=False)
        g.apply(act[0])
        settle(g)
        self.assertEqual(g.zone_of(u), "drop")
        self.assertEqual(g.power(g.vg(0), battle_bonus=False), before + 3000)

    def test_rest_cost_rests_the_chosen_unit(self):
        g = game(V)
        kag = next(c for c in ti.DB["cards"].values() if c.clan == 8 and c.grade == 3 and not c.mod and c.is_unit)
        vg = set_vg(g, 0, kag.id)
        cruel = to(g, 0, cid("EB09/002"), "hand")        # [reveal, REST your grade 2+ Kagero vanguard] from the hand
        main_of(g, 0)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == cruel))
        settle(g)
        self.assertTrue(g.inst[vg].rested)
        self.assertEqual(g.zone_of(cruel), "hand")


class Conts(unittest.TestCase):
    @covers(("action", 268), ("action", 269))
    def test_alfred(self):
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        put(g, 0, cid("BT01/042"), "BC")                 # grade 1 booster behind the vanguard
        put(g, 0, cid("BT01/011"), "FL")
        main_of(g, 0)
        self.assertEqual(g.power(vg, battle_bonus=False), g.card(vg).power + 2 * 2000)
        to_battle(g)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "attack" and m[1] == "VC" and m[3]])

    @covers(("action", 288))
    def test_amon_soul(self):
        g = game(V)
        vg = set_vg(g, 0, cid("BT03/002"))
        main_of(g, 0)
        before = g.power(vg, battle_bonus=False)
        to(g, 0, cid("BT01/072"), "soul")                # a Dark Irregulars
        g._cc = None
        self.assertEqual(g.power(vg, battle_bonus=False), before + 1000)

    @covers(("action", 56))
    def test_garmore_counts_named(self):
        g = game(V)
        vg = set_vg(g, 0, cid("BT04/020"))
        main_of(g, 0)
        before = g.power(vg, battle_bonus=False)
        put(g, 0, cid("BT04/080"), "FL")                 # Brugal (the row's replace_value card)
        g._cc = None
        self.assertGreaterEqual(g.power(vg, battle_bonus=False), before)

    @covers(("action", 80), ("action", 334))
    def test_open_circles(self):
        g = game(V)
        vg = set_vg(g, 0, cid("BT14/008"))
        main_of(g, 0)
        open_rc = sum(1 for c in ip.RCS if g.p[0].circles[c] is None) + sum(1 for c in ip.RCS
                                                                          if g.p[1].circles[c] is None)
        self.assertEqual(g.power(vg, battle_bonus=False), g.card(vg).power + 2000 * open_rc)

    @covers(("action", 270), ("action", 271))
    def test_restraint(self):
        g = game(V)
        set_vg(g, 0, cid("BT01/001"))
        put(g, 0, cid("BT01/029"), "FL")                 # Brutal Jack: Restraint
        to_battle(g)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "attack" and m[1] == "FL"])
        u = g.p[0].circles["FL"]
        g.add_status(u, "no_restraint", g.turn)
        g._cc = None
        self.assertTrue([m for m in g._attack_moves(0) if m[0] == "attack" and m[1] == "FL"])

    @covers(("action", 359), ("action", 382))
    def test_cannot_attack_rg_and_also_clan(self):
        g = game(V)
        set_vg(g, 0, cid("BT01/001"))
        put(g, 0, cid("TD06/002"), "FL")
        put(g, 1, cid("BT01/011"), "FL")
        to_battle(g)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "attack" and m[1] == "FL" and m[2] != "VC"])
        b = put(g, 0, cid("BT09/019"), "FR")             # Blaster Blade Spirit: also a Gold Paladin
        g._cc = None
        self.assertTrue(ip.filter_ok(g, b, 16, 6))

    @covers(("action", 281), ("action", 73))
    def test_no_guard_calls(self):
        g = game(V)
        ott = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.clan == 3
                   and c.grade == 3 and c.type == cdb.T_UNIT)
        set_vg(g, 0, ott)                                # "if you have an <<Oracle Think Tank>> vanguard"
        set_vg(g, 1, ott)                                # Vintage guardians are grade <= the guarding vanguard
        put(g, 0, cid("BT02/017"), "FL")                 # Silent Tom: no grade 0 to GC in its battle
        to(g, 1, cid("BT01/043"), "hand")                # grade 1
        z = to(g, 1, cid("BT01/051"), "hand")            # grade 0
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        guards = [m[1] for m in g.legal_moves() if m[0] == "guard"]
        self.assertNotIn(z, guards)
        g.battle.no_gc_call = True                       # action 73
        self.assertEqual([m for m in g._guard_moves(1) if m[0] == "guard"], [])

    @covers(("action", 101))
    def test_no_guard_same_grade(self):
        """Action 101 (D-BT03/024, G-BT05/040): the opponent cannot call cards with select 0's grades to GC."""
        g = game(V)
        ott = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.clan == 3
                   and c.grade == 3 and c.type == cdb.T_UNIT)
        set_vg(g, 0, ott)
        set_vg(g, 1, ott)
        put(g, 0, cid("BT01/043"), "FL")
        g1 = to(g, 1, cid("BT01/043"), "hand")           # grade 1
        g0 = to(g, 1, cid("BT01/051"), "hand")           # grade 0
        chosen = put(g, 1, cid("BT01/043"), "FR")        # the chosen grade 1 rear-guard
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        f = ip.Frame(next(c for c in ti.DB["cards"].values() if c.abilities).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [chosen]
        ip.effect(g, f, {"action": 101, "target": 0x26000E, "duration": 2})
        guards = [m[1] for m in g._guard_moves(1) if m[0] == "guard"]
        self.assertNotIn(g1, guards)
        self.assertIn(g0, guards)


class Costs(unittest.TestCase):
    @covers(("cost", 6))
    def test_rest_this_unit(self):
        g = game(V)
        set_vg(g, 0, cid("BT01/001"))
        u = put(g, 0, cid("BT01/043"), "FL")             # Lien: [REST this unit & discard] draw
        to(g, 0, cid("BT01/011"), "hand")
        main_of(g, 0)
        g._run()
        act = [m for m in g._act_moves(0) if m[1] == u]
        self.assertTrue(act)
        g.apply(act[0])
        settle(g)
        self.assertTrue(g.inst[u].rested)

    @covers(("cost", 10), ("action", 29))
    def test_gene_top_of_deck_and_call_rest(self):
        g = game(V)
        set_vg(g, 0, cid("BT05/043"))                    # a Neo Nectar vanguard
        gene = put(g, 0, cid("BT05/022"), "FL")
        set_vg(g, 1, cid("BT01/043"))
        verdure = [take(g, 0, 15840), g._new(15840, 0)]  # the row's named card (filter 1 = 15840)
        g.p[0].deck.insert(0, verdure[1])
        g.inst[verdure[1]].zone = "deck"
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        g.apply(("done",))
        finish_battle(g)
        self.assertEqual(g.zone_of(gene), "deck")        # the attack hit and the cost was paid
        called = [u for u in verdure if g.zone_of(u) == "circle"]
        self.assertEqual(len(called), 2)
        self.assertTrue(all(g.inst[u].rested for u in called))

    @covers(("cost", 11), ("cost", 12), ("cost", 15), ("cost", 20), ("cost", 34), ("cost", 39), ("cost", 5))
    def test_cost_candidates(self):
        g = game(V)
        main_of(g, 0)
        for code, k, zone in (("BT05/034", 0, "circle"), ("BT02/003", 0, "circle"), ("BT06/002", 0, "gc"),
                              ("BT01/010", 1, "hand"), ("BT12/007", 0, "circle"), ("BT01/012", 0, "circle"),
                              ("BT15/052", 0, "circle")):
            c = ti.DB["cards"][cid(code)]
            ab = next(a for a in c.abilities if a.index == k)
            if zone == "circle":
                u = put(g, 0, c.id, "FR")
            elif zone == "gc":
                u = take(g, 0, c.id)
                g.move(u, "gc")
            else:
                u = to(g, 0, c.id, "hand")
            f = ip.Frame(ab, 0, u, c.id, "act")
            for e in ab.st[0]["costs"]:
                cands, n = ip.cost_cands(g, f, e)
                self.assertIsNotNone(cands, (code, hex(e["cost"])))
            g.move(u, "drop") if g.zone_of(u) != "drop" else None
        u = put(g, 0, cid("BT01/011"), "FL")             # lock as a cost (34)
        e = {"cost": 0x10022, "zone": 0x30001}
        f = ip.Frame(ti.DB["cards"][cid("BT12/007")].abilities[0], 0, g.vg(0), cid("BT12/007"), "act")
        ip.pay_entry(g, f, e, [u])
        self.assertTrue(g.inst[u].locked)


class Conditions(unittest.TestCase):
    @covers(("condition", 10), ("condition", 11), ("condition", 53), ("condition", 250), ("condition", 47),
            ("condition", 300), ("condition", 281), ("condition", 338), ("condition", 1060), ("condition", 1061),
            ("condition", 45), ("condition", 59), ("condition", 159), ("condition", 210), ("condition", 102))
    def test_condition_reads(self):
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT01/001")].abilities[0], 0, vg, cid("BT01/001"), "auto")
        p = g.power(vg, battle_bonus=False)
        self.assertTrue(ip.condition(g, f, {"kind": 10, "zone": 0x210000, "count": p, "count_compare": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 10, "zone": 0x210000, "count": p + 1, "count_compare": 1}))
        g.p[0].battles = 3
        self.assertTrue(ip.condition(g, f, {"kind": 53, "count": 3, "count_compare": 1}))
        self.assertTrue(ip.condition(g, f, {"kind": 11, "zone": 1, "count": 3, "count_compare": 1}))
        self.assertTrue(ip.condition(g, f, {"kind": 250}))         # 250: your vanguard has not hit this turn
        g.p[0].history.append((ip.HIST_VG_HIT, cid("BT01/001")))
        self.assertFalse(ip.condition(g, f, {"kind": 250}))
        self.assertTrue(ip.condition(g, f, {"kind": 46}))
        self.assertFalse(ip.condition(g, f, {"kind": 251, "count": 2, "count_compare": 1}))
        g.p[0].battles = 4
        self.assertTrue(ip.condition(g, f, {"kind": 1060, "count": 1, "count_compare": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 1061}))
        g.inst[vg].rested = True
        self.assertTrue(ip.condition(g, f, {"kind": 1061}))
        self.assertTrue(ip.condition(g, f, {"kind": 338}))
        g.inst[vg].stood_turn = g.turn
        self.assertFalse(ip.condition(g, f, {"kind": 338}))
        for u in [x for x in g.p[1].circles.values() if x is not None]:
            g.inst[u].rested = True
        self.assertTrue(ip.condition(g, f, {"kind": 281, "zone": 0x63000E}))
        f.k = 1
        f.step_done[0] = True                             # 59 / 159 / 210 read this ability's result list (types 8,
        f.results += [(ip.RES_RETIRE, vg), (ip.RES_CHOSEN, None)]   # 0x1a, 2), not the step before's select
        for k in (59, 159):
            self.assertTrue(ip.condition(g, f, {"kind": k}))
        self.assertFalse(ip.condition(g, f, {"kind": 45}))   # a chosen card is not a call (exe: result type 3)
        self.assertTrue(ip.condition(g, f, {"kind": 210}))
        f.results.append((ip.RES_DISCARD, vg))
        self.assertFalse(ip.condition(g, f, {"kind": 210}))
        self.assertFalse(ip.condition(g, f, {"kind": 102}))
        g.p[0].history.append((ip.HIST_RIDE_EFFECT, cid("BT01/001")))
        self.assertTrue(ip.condition(g, f, {"kind": 102}))
        # battle: no booster (47), boosted by a clan (300)
        g2 = game(V)
        set_vg(g2, 0, cid("BT01/001"))
        a = put(g2, 0, cid("BT01/021"), "FL")
        put(g2, 0, cid("BT01/042"), "BL")
        to_battle(g2)
        g2.apply(("attack", "FL", "VC", True))
        f2 = ip.Frame(ti.DB["cards"][cid("BT01/021")].abilities[0] if ti.DB["cards"][cid("BT01/021")].abilities
                      else ti.DB["cards"][cid("BT01/001")].abilities[0], 0, a, cid("BT01/021"), "auto")
        self.assertFalse(ip.condition(g2, f2, {"kind": 47}))
        self.assertTrue(ip.condition(g2, f2, {"kind": 300, "count": 2}))   # boosted by a Royal Paladin

    @covers(("condition", 1006), ("condition", 1007), ("condition", 1013), ("action", 441), ("action", 442),
            ("event", 483))
    def test_legion(self):
        g = game(V)
        vg = set_vg(g, 0, cid("TD14/002"))
        main_of(g, 0)
        ab = next(a for a in ti.DB["cards"][cid("TD14/002")].abilities if a.index == 1)
        f = ip.Frame(ab, 0, vg, cid("TD14/002"), "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 1006}))
        self.assertTrue(ip.condition(g, f, {"kind": 1007}))
        log = record(g)
        mate = take(g, 0, cid("TD14/005"))
        f.sel[0] = [mate]
        ip.effect(g, f, {"action": 442, "target": 0x210000})
        ip.effect(g, f, {"action": 441, "target": 0x1b0000})
        self.assertIn(483, evs(log))
        self.assertTrue(ip.condition(g, f, {"kind": 1006}))
        self.assertTrue(ip.condition(g, f, {"kind": 1013}))
        self.assertFalse(ip.condition(g, f, {"kind": 1007}))
        self.assertEqual(g.zone_of(mate), "legion")
        g.validate()

    @covers(("condition", 1050), ("condition", 1051), ("condition", 1052), ("condition", 1053), ("action", 520))
    def test_declare(self):
        g = game(V)
        vg = set_vg(g, 0, cid("EB07/004"))
        main_of(g, 0)
        ab = ti.DB["cards"][cid("EB07/004")].abilities[0]
        f = ip.Frame(ab, 0, vg, cid("EB07/004"), "auto")
        self.assertTrue(ip.condition(g, f, {"kind": 1050}))
        top = g.p[0].deck[-1]
        f.sel[0] = [top]
        ip.effect(g, f, {"action": 520, "target": 0x1b0000})
        ip.effect(g, f, {"action": 8, "target": 0x190001, "target_number": 1})
        self.assertTrue(ip.condition(g, f, {"kind": 1051}))
        self.assertTrue(ip.condition(g, f, {"kind": 1052}))
        self.assertFalse(ip.condition(g, f, {"kind": 1053}))


    @covers(("condition", 39), ("condition", 41), ("condition", 43), ("condition", 58), ("condition", 46),
            ("condition", 251))
    def test_exe_condition_helpers(self):
        """2026-11-07 exe reads: 41 = a card whose grade FAILS the test (0x1402eeaf0 flag 1), 43 = (yours - count)
        <cmp> the opponent's count of the SAME query, 47 = the subject is not a boosted attacker (no battle: true),
        281 with an empty list = this card stands, 10 = the highest power (0 when empty)."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT01/001")].abilities[0], 0, vg, cid("BT01/001"), "auto")
        g1, g2 = put(g, 0, cid("BT01/011"), "FL"), put(g, 0, cid("BT01/001"), "FR")   # grades 1 and 3 on RC
        both = {"zone": 0x30001, "count": 1, "count_compare": 5}
        self.assertTrue(ip.condition(g, f, dict(both, kind=39)))       # a grade 1 is there
        self.assertTrue(ip.condition(g, f, dict(both, kind=41)))       # and a card that is not grade 1
        g.move(g2, "drop")
        self.assertFalse(ip.condition(g, f, dict(both, kind=41)))      # only the grade 1 left
        for cid_ in (cid("BT01/011"), cid("BT01/001"), cid("BT01/011")):
            to(g, 0, cid_, "hand")
        to(g, 1, cid("BT01/011"), "hand")
        mine, theirs = len(g.p[0].hand), len(g.p[1].hand)
        self.assertEqual(ip.condition(g, f, {"kind": 43, "zone": 0x40001, "count_compare": 3}), mine > theirs)
        self.assertEqual(ip.condition(g, f, {"kind": 43, "zone": 0x40001, "count": mine - theirs,
                                             "count_compare": 3}), False)
        self.assertTrue(ip.condition(g, f, {"kind": 47, "zone": 0x20000E}))   # no battle: not boosted
        self.assertTrue(ip.condition(g, f, {"kind": 281, "zone": 0x30001, "filters": 1, "filter": 1,
                                            "filter_value": 999999}))    # empty list: this card stands
        g.inst[vg].rested = True
        self.assertFalse(ip.condition(g, f, {"kind": 281, "zone": 0x30001, "filters": 1, "filter": 1,
                                             "filter_value": 999999}))
        self.assertTrue(ip.condition(g, f, {"kind": 10, "zone": 0x30001, "count": 0, "count_compare": 5,
                                            "filters": 1, "filter": 1, "filter_value": 999999}))   # empty: 0
        self.assertFalse(ip.condition(g, f, {"kind": 102}))
        g.p[0].history.append((ip.HIST_RIDE_EFFECT, cid("BT01/001")))
        self.assertTrue(ip.condition(g, f, {"kind": 102}))       # any ride by an effect this turn
        g.p[0].history.append((ip.HIST_VG_HIT, cid("BT01/011")))
        g.p[0].history.append((ip.HIST_VG_HIT, cid("BT01/011")))
        self.assertTrue(ip.condition(g, f, {"kind": 46}))
        self.assertTrue(ip.condition(g, f, {"kind": 251, "count": 2, "count_compare": 1}))
        self.assertTrue(g1 in g.inst)

    def test_result_list_from_costs(self):
        """Paid cost parts write the result list (execute_cost_part 0x1403228b7 + the pay act): a CB writes 7 and
        0x1a, a retire cost 8, a discard cost 2. So 159 ("if you chose a card") is true once any cost was paid."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        damage(g, 0, 2)
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT01/001")].abilities[0], 0, vg, cid("BT01/001"), "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 159}))
        self.assertTrue(ip.condition(g, f, {"kind": 58}))
        ip.pay_entry(g, f, {"cost": 0x10001}, None)                  # CB 1
        self.assertTrue(ip.condition(g, f, {"kind": 159}))
        self.assertFalse(ip.condition(g, f, {"kind": 58}))
        self.assertFalse(ip.condition(g, f, {"kind": 59}))
        u = put(g, 0, cid("BT01/011"), "FL")
        ip.pay_entry(g, f, {"cost": 0x10007, "zone": 0x30001}, [u])  # retire one of your rear-guards
        self.assertTrue(ip.condition(g, f, {"kind": 59}))
        self.assertTrue(ip.condition(g, f, {"kind": 210}))
        h = to(g, 0, cid("BT01/011"), "hand")
        ip.pay_entry(g, f, {"cost": 0x10003, "zone": 0x40001}, [h])  # discard
        self.assertFalse(ip.condition(g, f, {"kind": 210}))

    def test_chosen_name_lows(self):
        """Zone low 0x1f = the same name as the LAST card chosen in select 0 (VGDD2.exe 0x1400b60fe); 0xF6 (engine
        10.6.93 namesel.c) = the FIRST one when two or more were chosen; a step's selects read the lists frozen at its
        start (BT14/019 Master Wisteria: one card for each chosen rear-guard)."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT14/019"))
        a, b = put(g, 0, cid("BT14/041"), "FL"), put(g, 0, cid("BT14/042"), "FR")
        for code in ("BT14/041", "BT14/042"):
            to(g, 0, cid(code), "deck")
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT14/019")].abilities[0], 0, vg, cid("BT14/019"), "auto")
        f.sel[0] = [a, b]
        last = ip.zone_cards(g, 0, 0x5001F, f, vg)
        self.assertTrue(last and all(g.card(u).name == g.card(b).name for u in last))
        first = ip.zone_cards(g, 0, 0x500F6, f, vg)
        if ip.engine_at_least(93):
            self.assertTrue(first and all(g.card(u).name == g.card(a).name for u in first))
        f.sel[0] = [a]
        self.assertEqual(ip.zone_cards(g, 0, 0x500F6, f, vg), [])
        f.ctx["sel_frozen"] = (f.k, [[a, b]])           # a step's selects see the list as the step started
        f.sel[0] = []
        self.assertTrue(all(g.card(u).name == g.card(b).name for u in ip.zone_cards(g, 0, 0x5001F, f, vg)))

    @covers(("condition", 162))
    def test_condition_162_own_locked(self):
        """Kind 162 (retail D-SS04/005: "any player has a locked card") reads only the OWNER's rear-guards: the query's
        player is [ctx+4], not 2 = both (0x1402e3f94)."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT01/001")].abilities[0], 0, vg, cid("BT01/001"), "auto")
        g.lock(put(g, 1, cid("BT01/042"), "FL"), by=0)
        self.assertFalse(ip.condition(g, f, {"kind": 162}))
        g.lock(put(g, 0, cid("BT01/042"), "FL"), by=0)
        self.assertTrue(ip.condition(g, f, {"kind": 162}))

    @covers(("condition", 1064))
    def test_condition_1064_different_names(self):
        """diffnames.c (engine 10.6.93): the number of different card NAMES among the selector's cards <cmp> count."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        main_of(g, 0)
        f = ip.Frame(ti.DB["cards"][cid("BT01/001")].abilities[0], 0, vg, cid("BT01/001"), "auto")
        for pos in ("FL", "FR"):
            put(g, 0, cid("BT12/003"), pos)              # two of one "Reverse" name
        put(g, 0, cid("BT13/004"), "BL")                 # and another one
        c = {"kind": 1064, "zone": 0x30001, "filters": 1, "filter": 2, "filter_value": 273, "count_compare": 1}
        self.assertTrue(ip.condition(g, f, dict(c, count=2)))
        self.assertFalse(ip.condition(g, f, dict(c, count=3)))
        self.assertTrue(ip.condition(g, f, {"kind": 7, "zone": 0x30001, "filters": 1, "filter": 2, "filter_value": 273,
                                            "count": 3, "count_compare": 1}))   # kind 7 counts cards: 3

    def test_cont_durations(self):
        """duration_active 0x1403186c0: 0x80000 during your turn but not in the end phase, 0xA0000 the opponent's
        turn, 0x10000 while this card is the battle's attacker."""
        g = game(V)
        vg = set_vg(g, 0, cid("BT01/001"))
        main_of(g, 0)
        self.assertTrue(g._cont_duration_active(8, 0, vg))
        self.assertFalse(g._cont_duration_active(8, 1, vg))
        self.assertTrue(g._cont_duration_active(10, 1, vg))
        self.assertFalse(g._cont_duration_active(1, 0, vg))        # no battle
        g.phase = "end"
        self.assertFalse(g._cont_duration_active(8, 0, vg))
        self.assertFalse(g._cont_duration_active(10, 1, vg))


class GuessFixes(unittest.TestCase):
    """The 2026-11-07 fixes of abilities marked GUESS / APPROX (notes/vgsim/vgsim_exe_verify_20261107.md)."""
    yes = staticmethod(lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)

    @covers(("event", 391))
    def test_danielle_not_on_itself(self):
        # BT13/009: event 391 is "your card, this one too"; the step-0 condition 0x2e0006 (the event card is another
        # card) keeps Danielle from calling herself when she is the card put into the damage zone
        for itself in (True, False):
            g = game(V)
            set_vg(g, 0, cid("BT13/001"))                # an Angel Feather vanguard
            to(g, 0, cid("BT11/025"), "damage")          # a face up Celestial for the [CB1-another Celestial]
            dan = to(g, 0, cid("BT13/009"), "hand")
            main_of(g, 0)
            if not itself:
                g.move(dan, "damage")
                settle(g, self.yes)
            g.move(dan if itself else to(g, 0, cid("BT01/042"), "hand"), "damage")
            settle(g, self.yes)
            self.assertEqual(g.zone_of(dan) == "circle", not itself, itself)

    def test_deathly_dagger_namesake(self):
        # BT14/089: the boosted unit +3000 only when two or more of your units share its name (zone low 0x1f on the unit
        # chosen in step 0); until 0.1.16 zone low 0x5d made it true on almost every board
        for namesake in (False, True):
            g = game(V)
            vg = set_vg(g, 0, cid("BT14/014"))           # a Murakumo vanguard
            put(g, 0, cid("BT14/089"), "BC")
            if namesake:
                put(g, 0, cid("BT14/014"), "FL")
            set_vg(g, 1, cid("BT01/043"))
            to_battle(g)
            g.apply(("attack", "VC", "VC", True))
            settle(g, self.yes)
            got = any(m[0] == "power" and m[1] == 3000 for m in g.inst[vg].mods)
            self.assertEqual(got, namesake, namesake)

    def test_rebirth_lock_one_then_up_to_four(self):
        # BT15/005 Dragonic Overlord "The Re-birth": [lock one Kagero rear-guard] as the cost, then up to four more
        # locked by a select, as the 3DS games play it (user 2026-11-07); all five locked -> +10000
        g = game(V)
        vg = set_vg(g, 0, cid("BT15/005"))
        damage(g, 0, 4)
        rgs = [put(g, 0, cid("BT11/062"), c) for c in ("FL", "FR", "BL", "BC", "BR")]   # Kagero rear-guards
        main_of(g, 0)
        ab = next(a for a in ti.DB["cards"][cid("BT15/005")].abilities if a.kind == 3)
        lock_cost = next(e for e in ab.st[0]["costs"] if ip.cost_parts(e)[0] == 34)
        self.assertEqual(ip.cost_parts(lock_cost)[1], 1)
        self.assertEqual(ip.select_mode(ab.st[0]["selects"][0]), (1, 4))
        base = g.power(vg)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == vg))
        settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertTrue(all(g.inst[u].locked for u in rgs))
        self.assertEqual(g.power(vg), base + 10000)

    def test_sariel_needs_a_found_card(self):
        # BT11/025: "if you put a card into your damage zone this way" is kind 5 on 0x1b0000 (the card chosen in step 0),
        # no longer kind 159 (true once the CB is paid): with no Angel Feather in the deck nothing leaves the damage zone
        g = game(V)
        set_vg(g, 0, cid("BT13/001"))
        damage(g, 0, 3)
        for u in [u for u in g.p[0].deck if g.card(u).clan == 4]:
            g.move(u, "drop")
        sar = to(g, 0, cid("BT11/025"), "hand")
        main_of(g, 0)
        before = len(g.p[0].damage)
        g.call(sar, "FL")
        settle(g, self.yes)
        self.assertEqual(len(g.p[0].damage), before)


class Actions(unittest.TestCase):
    def _frame(self, g, code, k=0, holder=None):
        c = ti.DB["cards"][cid(code)]
        ab = next(a for a in c.abilities if a.index == k)
        return ip.Frame(ab, 0, holder if holder is not None else g.vg(0), c.id, "auto")

    @covers(("action", 7), ("action", 20), ("action", 26), ("action", 28), ("action", 49), ("action", 94),
            ("action", 146), ("action", 243), ("action", 247), ("action", 257), ("action", 313), ("action", 319),
            ("action", 440), ("action", 900), ("action", 75), ("action", 138), ("action", 136), ("action", 530))
    def test_effects(self):
        g = game(V)
        main_of(g, 0)
        f = self._frame(g, "BT01/001")
        soul = len(g.p[0].soul)
        ip.effect(g, f, {"action": 7, "target": 1, "amount": 1})
        self.assertEqual(len(g.p[0].soul), soul + 1)
        u = put(g, 0, cid("BT01/011"), "FL")
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 94, "target": 0x1b0000})
        self.assertTrue(g.inst[u].rested)
        ip.effect(g, f, {"action": 146, "target": 0x1b0000, "duration": 4})
        self.assertTrue(g.has_status(u, "no_stand"))
        ip.effect(g, f, {"action": 28, "target": 0x1b0000})
        self.assertEqual(g.zone_of(u), "hand")
        d = len(g.p[1].damage)
        f.sel[0] = [g.vg(1)]
        ip.effect(g, f, {"action": 26, "target": 0x1b0000, "amount": 1})
        self.assertEqual((len(g.p[1].damage), f.ctx.get("pending_damage")), (d, [1]))   # pending until the step ends
        for side in f.ctx.pop("pending_damage"):                                        # (exe case 0x1402f5463)
            g.effect_damage(side)
        self.assertEqual(len(g.p[1].damage), d + 1)
        b = len(g.p[0].bind)
        ip.effect(g, f, {"action": 49, "target": 0x190001, "target_number": 2})
        self.assertEqual(len(g.p[0].bind), b + 2)
        h = g.p[1].hand[0]
        f.sel[0] = [h]
        ip.effect(g, f, {"action": 243, "target": 0x1b0000})
        self.assertTrue(g.zone_of(h) == "bind" and g.inst[h].face_down)
        dm = len(g.p[0].damage)
        ip.effect(g, f, {"action": 319, "target": 0x190001, "target_number": 1})
        self.assertEqual(len(g.p[0].damage), dm + 1)
        self.assertTrue(g.inst[g.p[0].damage[-1]].face_down)
        x = g.p[0].deck[-1]
        f.sel[0] = [x]
        ip.effect(g, f, {"action": 20, "target": 0x1b0000})
        self.assertEqual(g.zone_of(x), "drop")
        v = g.vg(0)
        f.sel[0] = [v]
        ip.effect(g, f, {"action": 313, "target": 0x1b0000, "duration": 1})
        self.assertEqual(g.drive(v), 1)
        g.add_status(v, "cant_be_hit", -1)
        ip.effect(g, f, {"action": 440, "target": 0x1b0000})
        self.assertFalse(g.has_status(v, "cant_be_hit"))
        n = sum(1 for u in g.p[0].bind if g.card(u).clan == 2)
        p0 = g.power(v, battle_bonus=False)
        ip.effect(g, f, {"action": 257, "target": 0x1b0000, "amount2": 2000, "replace": 16, "replace_value": 2,
                         "duration": 1})
        self.assertEqual(g.power(v, battle_bonus=False), p0 + 2000 * n)
        lk = put(g, 0, cid("BT01/042"), "FR")
        g.lock(lk, by=0)
        f.sel[0] = [lk]
        ip.effect(g, f, {"action": 247, "target": 0x1b0000})
        self.assertFalse(g.inst[lk].locked)
        ip.effect(g, f, {"action": 900 if ip.engine_at_least(89) else 560, "target": 1})   # nounlock.c
        self.assertTrue(g.p[1].keep_locked_turn)
        r1, r2 = put(g, 0, cid("BT01/021"), "BL"), put(g, 0, cid("BT01/041"), "BR")
        f.sel[0] = [r1, r2]
        ip.effect(g, f, {"action": 138, "target": 0x1b0000})
        self.assertEqual((g.pos_of(r1), g.pos_of(r2)), ("BR", "BL"))
        mv = put(g, 0, cid("BT01/043"), "FL")
        fm = self._frame(g, "BT01/001", 0, mv)
        fm.sel[0] = [("circle", "BC")]
        ip.effect(g, fm, {"action": 75, "target": 0x1b0000})
        self.assertEqual(g.pos_of(mv), "BC")
        g.validate()
        # 136: revealed matching cards to GC during a battle
        g2 = game(V)
        set_vg(g2, 1, cid("BT01/001"))
        put(g2, 1, cid("BT01/021"), "FL")
        to_battle(g2, tp=1)
        g2.apply(("attack", "FL", "VC", False))
        f2 = self._frame(g2, "BT14/011", 1, g2.vg(0))
        top = g2.p[0].deck[-1]
        f2.ctx["revealed"] = [top]
        ip.effect(g2, f2, {"action": 136, "target": 0x1e0000})
        if g2.card(top).is_unit:
            self.assertEqual(g2.zone_of(top), "gc")
        # 530: repeat from step `amount` when select 0's card is on RC
        f3 = self._frame(g, "BT12/002")
        f3.k = 3
        f3.sel[0] = [r1]
        ip.effect(g, f3, {"action": 530, "target": 0x210000, "amount": 2})
        self.assertEqual(f3.ctx.get("goto"), 2)


class RiotHorn221(unittest.TestCase):
    """BT10/092 Beast Deity, Riot Horn #1 (donor DZ-LBT02.2.1 row, event 194 + trigger filter 2 = name part 162 'Beast Deity'):
    a Beast Deity in this unit's column stands -> stand this unit, also by a stand trigger (not an ability; event 95 missed it)."""

    def setUp(self):
        a = ti.DB["cards"][cid("BT10/092")].abilities
        if len(a) < 2 or a[1].trig[0]["event"] != 194:
            raise unittest.SkipTest("Riot Horn's 2.2.1 row not loaded (VGSIM_EXTRA_MODS=vintage_bt10 before the install)")

    def run_stand(self, pos):
        g = game(V)
        main_of(g, 0)
        deity = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 2 and "Beast Deity" in (c.name or "")
                     and c.code != "BT10/092")
        horn = put(g, 0, cid("BT10/092"), "BL")
        other = put(g, 0, deity, pos)
        g.inst[horn].rested = g.inst[other].rested = True
        g.stand(other)                                       # a rule / trigger stand: no ability is the source
        settle(g)
        return g.inst[horn].rested

    @covers(("event", 194))
    def test_same_column_stand_trigger_stands_it(self):
        self.assertFalse(self.run_stand("FL"))

    def test_other_column_does_not(self):
        self.assertTrue(self.run_stand("FR"))


if __name__ == "__main__":
    unittest.main()
