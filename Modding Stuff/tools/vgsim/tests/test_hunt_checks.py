"""The hunt's bug detectors (hunt.quiet_checks / play_one, 2026-11-18): each fires on a state broken on purpose and stays
quiet on a clean one.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_hunt_checks
"""
import unittest

from vgsim import carddb as cdb
from vgsim import hunt
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def quiet_game():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    probe = hunt.Probe(ti.DB)
    probe.last = ((1, 0), g.turn)              # the "last resolved ability" the leftovers are counted on
    return g, probe


def flags(probe):
    return {k for k in probe.c[(1, 0)] if k.startswith("INVARIANT")}


class QuietChecks(unittest.TestCase):
    def test_clean_board_is_quiet(self):
        g, probe = quiet_game()
        hunt.quiet_checks(g, probe)
        self.assertEqual(flags(probe), set())

    def test_missed_loss(self):
        g, probe = quiet_game()
        while len(g.p[1].damage) < 6:
            g.move(g.p[1].deck[-1], "damage")
        with self.assertRaises(AssertionError):
            hunt.quiet_checks(g, probe)

    def test_expired_effect(self):
        g, probe = quiet_game()
        g.turn = 6
        g.add_mod(g.vg(0), "power", 5000, 5)    # "until the end of turn 5", still there on turn 6
        hunt.quiet_checks(g, probe)
        self.assertEqual(flags(probe), {"INVARIANT: an expired effect is still on a card"})

    def test_bonus_left_on_a_card_out_of_play(self):
        g, probe = quiet_game()
        u = g.p[0].deck[-1]
        g.move(u, "drop")
        g.inst[u].mods.append(["power", 5000, 0])   # a move that skipped the reset
        hunt.quiet_checks(g, probe)
        self.assertEqual(flags(probe), {"INVARIANT: a card in the drop kept a bonus"})


class TextCounts(unittest.TestCase):
    def test_most_cards(self):
        m = hunt.most_cards
        self.assertEqual(m("{AUTO}:When this unit attacks, call up to one card from your soul to {RC}."), 1)
        self.assertEqual(m("Draw two cards, choose one card from your hand, and discard it."), 2)
        self.assertEqual(m("{ACT}{RC}{1/Turn}:{COST}[{CB:1}] Search your deck for up to 3 grade 2 cards"), 3)
        self.assertIsNone(m("Retire all of your opponent's rear-guards."))         # an open number: no bound
        self.assertIsNone(m("Power+5000 until end of turn."))                      # no card count printed
        self.assertIsNone(m("put the top card of your deck into your damage zone  [hidden row given by #0]"))


class EndlessFight(unittest.TestCase):
    def test_decision_cap(self):
        deck = cdb.load_deck(ti.V[1], ti.V[0], ti.DB)
        old = hunt.MAX_DECISIONS
        hunt.MAX_DECISIONS = 5
        try:
            with self.assertRaisesRegex(RuntimeError, "no end after 5 decisions"):
                hunt.play_one(ti.DB, deck, 1, 0, hunt.Probe(ti.DB), False)
        finally:
            hunt.MAX_DECISIONS = old

    def test_a_real_fight_passes_every_check(self):
        deck = cdb.load_deck(ti.V[1], ti.V[0], ti.DB)
        g = hunt.play_one(ti.DB, deck, 3, 0, hunt.Probe(ti.DB), True)
        self.assertTrue(g.over)


if __name__ == "__main__":
    unittest.main()


class ReportShowsBehaviour(unittest.TestCase):
    """2026-11-18: the report said 0 findings while the hunt JSON held 1/Turn twice, CB overpaid and INVARIANT flags."""

    def test_flags_kept(self):
        from vgsim import bugreport
        cc = {"started": 9, "completed": 9, "1/Turn printed, resolved twice in a turn": 2,
              "Counter Blast 2 paid, 1 printed": 3, "INVARIANT: one effect moved 4 cards, the text counts at most 2": 1,
              "once per battle printed, resolved twice in a battle": 1, "Soul Blast 3 paid, 1 printed": 1,
              "NOT IMPLEMENTED: delayed row held by a G unit on 'this card' (0x23): lost in game X": 5,
              "NOT IMPLEMENTED: action 999": 4, "resolved 4+ times in a turn": 7, "cost paid, every effect found nothing": 2}
        got = dict(bugreport.behaviour_flags(cc))
        self.assertEqual(len(got), 6)
        self.assertNotIn("NOT IMPLEMENTED: action 999", got)        # a plain gap stays a simulator gap
        self.assertNotIn("resolved 4+ times in a turn", got)
        self.assertEqual(next(iter(got)), "NOT IMPLEMENTED: delayed row held by a G unit on 'this card' (0x23): lost in game X")


class ScheduledRowsKeepNoOnce(unittest.TestCase):
    def test_delayed_part_is_not_1_turn(self):
        t = ("{ACT}{{VC}}[1/turn]:[Choose a card from your hand, and discard it] ... call it to {RC}, and at the end of "
             "that turn, return the unit called with this effect to your hand.  [hidden row given by #2]")
        self.assertFalse(hunt.expectations(t)["once"])                     # G-BT03/015 #3: the scheduled return
        self.assertTrue(hunt.expectations(t.split("  [hidden")[0])["once"])  # the printed ACT keeps its 1/Turn
        g = '{AUTO}:... it gets "{ACT}{{RC}}[1/turn]:draw a card." [hidden row given by #0]'
        self.assertTrue(hunt.expectations(g)["once"])                      # a granted ability: judged by its own text


class ScenarioUnknownCards(unittest.TestCase):
    """2026-11-18: library decks holding cards this pool lacks (G-BT02 in old mode) failed 45 scenario boards (KeyError)."""

    def test_library_deck_drops_unknown_ids(self):
        from unittest import mock
        from vgsim import scenario as sc
        from vgsim.tests import test_interp as ti
        ti.DB = ti.DB or cdb.load_db()
        deck = cdb.load_deck(290, cdb.VINTAGE, ti.DB)
        deck.main = list(deck.main) + [987654321]
        with mock.patch("vgsim.decklists.library_decks", return_value=[("lib_x", deck)]), \
                mock.patch("vgsim.bugreport.mod_of_cards", return_value={c: "m" for c in deck.main}):
            got = sc.targets(ti.DB, mine=True)
        self.assertTrue(got)
        self.assertTrue(all(987654321 not in d.main for _c, _a, d, _id in got))
        self.assertIn(987654321, deck.main)                  # the library's own deck object is left as it was


class ScenarioSeesPlayerStatus(unittest.TestCase):
    """2026-11-18: "your opponent cannot call grade 0 cards from hand to GC" is a player status / a battle flag, not a unit
    status; scenario only recorded unit statuses for printed abilities, so 11 author-mode abilities read "status missing"."""

    def test_no_gc_call_status_seen(self):
        from vgsim import scenario as sc
        from vgsim.tests import test_interp as ti
        ti.DB = ti.DB or cdb.load_db()
        hit = [(c, a, d) for c, a, d, _i in sc.targets(ti.DB, mine=False) if c.code == "G-BT01/040" and a.index == 0]
        if not hit:
            self.skipTest("G-BT01/040 not in this pool")
        c, a, d = hit[0]
        r, _g = sc.run_one(ti.DB, d, c, a, seed=c.id)
        self.assertEqual(r["result"], "resolved")
        self.assertTrue(r["observed"].get("status"))
        self.assertNotIn("status", r["missing"])


class ScenarioRestAndUnlock(unittest.TestCase):
    """2026-11-18 author-mode scenario misses that were the checker's: "put the rest into your drop zone" when every revealed
    card was called (BT14/011 x12 cards), "choose one of your locked cards, and unlock it" with nothing locked (PR/0102EN x8)."""

    def test_rest_may_be_none(self):
        from vgsim import scenario as sc
        exp, _c = sc.expected("{AUTO}:[{CB:1}] When ..., reveal five cards from the top of your deck. Call all <<Genesis>> to "
                              "{GC} at {REST} from among them, and put the rest into your drop zone.")
        self.assertEqual(exp.get("to drop"), "rest")
        self.assertEqual(sc.missing(exp, {"to gc": 5}), [])
        exp2, _c = sc.expected("{AUTO}:When ..., choose a card from your hand, and put it into your drop zone.")
        self.assertIs(exp2.get("to drop"), True)
        self.assertEqual(sc.missing(exp2, {}), ["to drop"])

    def test_unlock_has_a_locked_card(self):
        from vgsim import scenario as sc
        from vgsim.tests import test_interp as ti
        ti.DB = ti.DB or cdb.load_db()
        hit = [(c, a, d) for c, a, d, _i in sc.targets(ti.DB, mine=False) if c.code == "PR/0102EN" and a.index == 1]
        if not hit:
            self.skipTest("PR/0102EN not in this pool")
        c, a, d = hit[0]
        r, _g = sc.run_one(ti.DB, d, c, a, seed=c.id)
        self.assertEqual(r["observed"].get("unlock"), 1)
        self.assertEqual(r["missing"], [])


class KeywordQuotedGrant(unittest.TestCase):
    """2026-11-18: a granted ability quoted with a keyword first ("Time Leap-{AUTO}...", "Magia-...") was read as the
    giver's own effects (G-TD06/002, G-BT05/041: "call" + an end-of-turn part expected from the giver)."""

    def test_time_leap_quote_is_a_grant(self):
        from vgsim import scenario as sc
        t = ('{AUTO}{GB:1}:When this unit is placed on {VC} or {RC}, choose up to one of your units, and until end of turn, '
             'it gets "Time Leap-{AUTO}{{VC}/{RC}}:When this unit\'s attack hits a vanguard, time leap it. (Bind it, call a '
             'grade +1 card from your deck, and shuffle your deck. At the end of the turn, put the called unit on the bottom '
             'of your deck, and call the bound card)".')
        self.assertEqual(sc.expected(t)[0], {"grant": True})
        self.assertEqual(sc.later_part(t), "")
        self.assertTrue(hunt.expectations('{AUTO}:..., it gets "Magia-{ACT}{{RC}}[1/turn]:draw." [hidden row given by #0]')
                        ["once"])                            # judged by the quoted (Magia-) ability's own 1/Turn


class BindResultCounts(unittest.TestCase):
    """2026-11-18: vgsim's bind (action 49) recorded no result, so condition 133 (this ability's Bind results, type 0x14)
    always counted 0. Retail D-BT08/034 Crumstego "your opponent chooses three cards from their drop, and binds them. If they
    could not bind three cards, this unit gets +10000" (133 count 3 compare 4 = < 3) therefore always got +10000."""

    def test_crumstego(self):
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        ti.DB = ti.DB or cdb.load_db()
        c = next((x for x in ti.DB["cards"].values() if x.code == "D-BT08/034"), None)
        if c is None:
            self.skipTest("D-BT08/034 not in this pool")
        ab = next(a for a in c.abilities if a.index == 0)
        for n, plus in ((3, False), (2, True)):
            g = ti.game(ti.V)
            drop = []
            for u in list(g.p[1].deck[-n:]):
                g.move(u, "drop")
                drop.append(u)
            f = ip.Frame(ab, 0, g.vg(0), c.id, "auto")
            f.k, f.sel[0] = 0, drop
            for e in ab.st[0]["effects"]:
                ip.effect(g, f, e)
            self.assertEqual(sum(1 for t, _u in f.results if t == 0x14), n)
            self.assertEqual(bool(ip.condition(g, f, ab.st[1]["conditions"][0])), plus, n)
