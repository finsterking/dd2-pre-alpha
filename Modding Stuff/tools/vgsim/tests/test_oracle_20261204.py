"""Replay oracle stops of 2026-12-04 (vgsim.oracle_replay on the CPU fights recorded that day), one test each, on the cards AS
INSTALLED in the author's game. Red = vgsim does something the game did not.

    cd "Modding Stuff/tools"
    $env:VGSIM_POOL="author"; python -E -X utf8 -W ignore -m unittest vgsim.tests.test_oracle_20261204
"""
import unittest

from vgsim import carddb as cdb
from vgsim import engine
from vgsim.tests import test_interp as ti


def setUpModule():
    if cdb.POOL != "author":
        raise unittest.SkipTest("run with VGSIM_POOL=author (the cards as installed on I:)")
    ti.DB = cdb.load_db()


class StrideReopens(unittest.TestCase):
    def test_fifty_returns_per_turn(self):
        """20261204-164553 #95-#195: the CPU picked its G unit and did not pay the Stride cost 50 times; the game opened the
        Stride select again each time (51 opens, the last answered pass). vgsim stopped reopening after 10 (#117 stop)."""
        g = ti.game((cdb.VINTAGE, 225, 225))
        gunit = next((u for u in g.p[0].gzone if any(a.kind == 8 for a in g.card(u).abilities)), None)
        if gunit is None:
            self.skipTest("recipe 225 has no G zone in this pool")
        ti.main_of(g, 0)
        g3 = ti.find(lambda c: c.is_unit and c.grade == 3 and c.power > 0)
        ti.set_vg(g, 0, g3)
        ti.set_vg(g, 1, g3)
        g.pstatus = (lambda real: lambda i, name: 1 if name == "can_stride" else real(i, name))(g.pstatus)
        for u in list(g.p[0].hand) + list(g.p[0].drop):  # nothing to discard: the Stride cost is never paid
            g.move(u, "deck_bottom")
        g.phase, g.pending = "stride_step", (0, "stride", None)
        opens = 0
        while g.pending and g.pending[1] == "stride" and opens < 200:
            opens += 1
            g.apply(("stride", gunit))
            ti.settle(g, lambda g_, kind, moves: ("no",) if ("no",) in moves else None)
        self.assertEqual(g.zone_of(gunit), "gzone")
        self.assertEqual(opens, engine.STRIDE_RETURNS + 1)
        self.assertEqual(opens, 51)


REPLAYS = __import__("pathlib").Path(r"C:\Users\finst\Saved Games\VGDD2\Replays")


def _reach(name, n):
    """the game right before decision n of a recording, or the oracle's difference text"""
    import io
    from vgsim import oracle_replay as o
    p = REPLAYS / f"{name}_CPU.vgr"
    if not p.exists():                                   # Saved Games rotates: a copy is kept next to the tests
        p = __import__("pathlib").Path(__file__).parent / "replays" / p.name
    if not p.exists():
        raise unittest.SkipTest(f"{p.name} not on this PC")
    out = io.StringIO()
    g = o.replay(p, ti.DB, out=out, upto=n)
    return g if g else out.getvalue()


class ChooseAllEmptyAnswer(unittest.TestCase):
    def test_balaurl_front_row(self):
        """20261204-165938 #85: Omniscience Dragon, Balaurl #1 "choose all units in your front row" (select mode 5). The game
        asks request 15 and the CPU answers with NO cards, then goes on to its main phase (#86). The empty answer chooses
        NOTHING (163818 #106, the same select: no hit-draw and two draws in the three end-of-turn rows); vgsim's select now
        offers stop there. (An earlier "takes every candidate" reading was wrong.)"""
        g = _reach("20261204-165938", 87)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class ZoneChangeStatusReset(unittest.TestCase):
    """zone_change_status_reset 0x140168ad0 (move_apply_flags, act +0x198 bit 0; also append-return / lock / unlock): a card
    that changes zone loses its statuses, version + 1, except kinds 15 / 35 (the delayed "end of that battle / turn" rows)
    and 94 / 95. The main-phase move (FightActExchange 0x1400e8f20) does not call it."""

    def test_delayed_row_kept_in_the_soul(self):
        """20261205-111835 #77-#78: Stationery Hero #1 scheduled its end-of-turn row (status 35 on itself), then #2 put the Hero
        into the soul; the game still listed the row (#78, A #79). vgsim dropped it ("its card moved")."""
        g = _reach("20261205-111835", 79)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")

    @unittest.expectedFailure
    def test_granted_blazing_row_not_listed(self):
        """PARKED 20261205-085416 #111: Dragon Knight, Nadel got #3 (action 88; event 1951 "your vanguard becomes blazing")
        and was moved BR -> FR (FightActExchange: statuses stay). When Accend Grave Dragon's Blaze made the vanguard blazing
        the game listed nothing; vgsim lists Nadel #3. Not the move (exe read); next: gc1.c 1951 dispatch to a granted row
        ("checked by the tools, not seen in game")."""
        g = _reach("20261205-085416", 112)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class DelayedRowRetiresNothing(unittest.TestCase):
    """The retire of a delayed end-of-turn row retired nobody in every game seen, whatever its target: BT13/020 (2026-11-10,
    drew, did not retire), Sleepy Tapir #2 on 0x86 (165938 #64 -> #68, record 23 boosts at #87), Amazing Professor
    Bigbelly #3 on 0x21 and Stationery Hero #3 on 0x86 (111835 #77-#79: Koala and Greybelly are retired by Ardillo at #88;
    the draw half did happen, hand 3 -> 4). INFERRED from the recordings (retire_allowed 0x140115110 / the status-held
    row's source record not traced)."""

    def test_tapir_retires_nobody(self):
        g = _reach("20261204-165938", 88)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")

    def test_bigbelly_and_hero_retire_nobody(self):
        g = _reach("20261205-111835", 89)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class SuccessNotFromTriggerPower(unittest.TestCase):
    def test_drive_trigger_power_raises_no_success(self):
        """20261205-111835 #71-#73: two drive-check +5000 took Problem Child, Greybelly (G-TCB02/039, Success 20000, event
        946) from 13000 to 23000; the game drew all three drive cards with no Success row (INFERRED: trigger power is not a
        status-append act, the only acts gc1_success_after sees). vgsim stopped mid-drive for Greybelly #0."""
        g = _reach("20261205-111835", 74)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class SuccessFromTriggerPowerVt109(unittest.TestCase):
    def test_vt109_counts_trigger_power(self):
        """20261205-163818 (vt109, v10.6.307): a drive trigger's +5000 took Crayon Tiger 18000 -> 23000 and the engine
        logged event 946 (engine log: "got a [Power] increase from a trigger effect" -> "Success ... (event 946)"); the
        game listed Bigbelly's Success row (#68, A #69). vt107 did not (111835, SuccessNotFromTriggerPower).
        vt109's hook reads one raise LATE: the true power went 13000 -> 18000, the hook saw 18000 -> 23000 (its "before"
        is the true after, the raise counted twice; the same log shows Bigbelly's +4000 on a 9000 Tiger as 13000 -> 17000
        followed by "no raise seen (13000 -> 13000)"). So Success 20000 fired at 18000 in game: an engine bug vgsim mirrors."""
        g = _reach("20261205-163818", 69)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class BottomCostOrder(unittest.TestCase):
    def test_first_chosen_goes_lowest(self):
        """20261205-163818 #80: Brawler, Big Bang Knuckle Dragon's Legion cost put four drop cards on the bottom of the deck,
        then the Legion search shuffled it. Only "the answer's first card ends lowest" replays past #91 (to #125): vgsim
        paid them in its own sorted order and the shuffle gave other drive checks."""
        g = _reach("20261205-163818", 120)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")


class GGuardCostEvent1963(unittest.TestCase):
    """The installed DLL (gc1.c G guardian package, self test "G guardian package: event 1963 / filter 919") fires event 1963
    for each hand card discarded for a G guardian's call cost. vgsim fired it only with VGSIM_G_TEST=1."""

    @ti.covers(("event", 1963))
    def test_two_tara_rows_wait(self):
        """20261205-085416 #140-#144: the CPU called Denial Griffin and Advance Guard Dragon, discarding both Dragon Dancer,
        Tara (G-BT13/018, AUTO on event 1963). The game's waiting list at #144 holds both Tara rows: index 4 = Advance
        Guard Dragon #1 (#145 = its cost), A #150 = Tara #0. vgsim listed 3 entries."""
        from unittest import mock
        from vgsim import interp as ip
        from vgsim import oracle_replay as o            # isolates 1963 (DLL-gated itself) from the parked #111 gap; with
        with mock.patch.object(ip, "_G_TEST", False), \
                mock.patch.object(o, "_began_differs", lambda *a: None):   # G pieces off the A-line check stops at #72
            g = _reach("20261205-085416", 145)
        self.assertNotIsInstance(g, str, g if isinstance(g, str) else "")

    def test_g_test_follows_the_author_dll(self):
        """VGSIM_POOL=author without VGSIM_G_TEST: the play install's DLL is a G test build (gc1.c, tleap.c, gpower.c ...),
        so g_test() is on, as the game. An explicit VGSIM_G_TEST still wins."""
        from unittest import mock
        from vgsim import interp as ip
        env = {k: v for k, v in __import__("os").environ.items() if k != "VGSIM_G_TEST"}
        env["VGSIM_POOL"] = "author"
        for setting, want in ((None, True), ("0", False), ("1", True)):
            e = dict(env, **({"VGSIM_G_TEST": setting} if setting else {}))
            with mock.patch.dict(__import__("os").environ, e, clear=True), mock.patch.object(ip, "_G_TEST", None):
                self.assertEqual(ip.g_test(), want, setting)

    def test_engine_piece_in_author_dll(self):
        from vgsim import game_features as gf
        with __import__("unittest.mock").mock.patch.dict(__import__("os").environ, {"VGSIM_POOL": "author"}):
            self.assertTrue(gf.engine_piece(gf.GC1_GGUARD_MARK))


if __name__ == "__main__":
    unittest.main()
