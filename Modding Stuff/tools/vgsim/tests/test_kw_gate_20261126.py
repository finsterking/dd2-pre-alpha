"""Header keywords above 34 are never active in the game (bug-desk 2026-11-26, user: "I could not get Rescue to work").

The exe's ability-active test (FightTableAbility vf 0xa0 0x1400b0470 -> 0x140319200) switches on the row keyword with
`cmp ebx, 0x22; ja -> al = 0`: keyword 35+ = never active (CONT, AUTO trigger, ACT offer). His ms3_kw_active opens 45
([Strike Shot], 10.6.198); our hunk there opens the Super keyword marks 46-99 / 200-255 (game feature kw_gate_open).
Red without the hunk (as the game today: Rescue keyword 56 never triggers), green with it.

    cd "Modding Stuff/bench_bugdesk"; python -E -X utf8 -m unittest vgsim.tests.test_kw_gate_20261126
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as eng
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, put, set_vg
from vgsim.tests.test_fc02_promos import any_card, cid

RESCUE = [("G-BT07/046", 0), ("G-BT07/045", 0), ("G-BT07/023", 0), ("G-BT07/053", 0), ("G-BT07/012", 2), ("G-BT07/011", 1)]


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def engine(open_):
    """game features as the installed engine (kw_gate_open = the bug-desk hunk); everything else unchanged"""
    real = eng._gf.has
    return mock.patch.object(eng._gf, "has", lambda f: open_ if f == "kw_gate_open" else real(f))


def row(code, index):
    return next(a for a in ti.DB["cards"][cid(code)].abilities if a.index == index)


def nurse_board():
    """Treatment Nurse G-BT07/046 on an RC (its Rescue AUTO: RC, GB1, 'when this unit's attack hits a vanguard')."""
    g = game(V)
    set_vg(g, 0, any_card(clan=4, grade=3))
    set_vg(g, 1, any_card(grade=3))
    return g, put(g, 0, cid("G-BT07/046"), "FL")


class Gate(unittest.TestCase):
    def test_rescue_rows_carry_keyword_56(self):
        for code, i in RESCUE:
            self.assertEqual(row(code, i).keyword & 0xFFFF, 56, code)

    def test_closed_above_34_as_the_game_today(self):
        g, u = nurse_board()
        with engine(False):
            for code, i in RESCUE:
                self.assertFalse(g._gates_ok(row(code, i), 0, u), f"{code} #{i}: keyword 56 is never active in the game")

    def test_open_with_the_hunk(self):
        g, u = nurse_board()
        with engine(True):
            for code, i in RESCUE:
                self.assertTrue(g._gates_ok(row(code, i), 0, u), f"{code} #{i}")

    def test_author_text_rows_stay_closed(self):
        g, u = nurse_board()
        ab = row("G-BT07/046", 0)
        for kw in (35, 40, 41, 43, 44, 100, 199, 256):
            with engine(True), mock.patch.object(ab, "keyword", kw):
                self.assertFalse(g._gates_ok(ab, 0, u), kw)

    def test_the_rescue_auto_does_not_trigger_without_the_hunk(self):
        g, u = nurse_board()
        ab = row("G-BT07/046", 0)
        with engine(False):
            why = g._trigger_check(ab, cid("G-BT07/046"), u, 14, u, None, {})
        self.assertIsNotNone(why)
        self.assertIn("gate", why)
        with engine(True):
            why = g._trigger_check(ab, cid("G-BT07/046"), u, 14, u, None, {})
        self.assertTrue(why is None or "gate" not in why, why)


class ModelledEngine(unittest.TestCase):
    """kw_gate_open follows the engine vgsim models (commander 2026-11-26), not a version switch."""
    BENCH_DLL = cdb.WORK / "output" / "engines" / "bench_bugdesk" / "dinput8.dll"

    def gate(self, **env):
        from vgsim import game_features as gf
        gf.kw_gate_open.cache_clear()
        clean = {k: "" for k in ("VGSIM_G_TEST", "VGSIM_ENGINE_DLL", "VGSIM_POOL")}
        with mock.patch.dict("os.environ", {**clean, **env}):
            try:
                return gf.has("kw_gate_open")
            finally:
                gf.kw_gate_open.cache_clear()

    def test_g_test_engine_is_open(self):
        self.assertTrue(self.gate(VGSIM_G_TEST="1"))

    def test_installed_author_engine_without_the_hunk_is_closed(self):
        dll = cdb.AUTHOR_GAME / "dinput8.dll"
        if not dll.is_file():
            self.skipTest("no author install")
        from vgsim import game_features as gf
        if gf.KW_GATE_MARK in dll.read_bytes():
            self.skipTest("the installed engine already carries the hunk")
        self.assertFalse(self.gate(VGSIM_POOL="author"))

    def test_a_built_engine_with_the_hunk_is_open(self):
        if not self.BENCH_DLL.is_file():
            self.skipTest("no bench build")
        self.assertTrue(self.gate(VGSIM_ENGINE_DLL=str(self.BENCH_DLL)))

    def test_a_missing_dll_is_closed(self):
        self.assertFalse(self.gate(VGSIM_ENGINE_DLL=str(cdb.WORK / "no_such_engine.dll")))


class AuthorFirstKeywords(unittest.TestCase):   # ids-sprites 2026-11-27: his [Fantome Skill] = 46, our Harmony mark moved to 146
    """no card cache needed: a keyword above 34 is decided before anything else of the row is read"""
    @staticmethod
    def _gate(kw, feats):
        from types import SimpleNamespace
        g = eng.Game.__new__(eng.Game)
        g.p = {0: None, 1: None}
        real = eng._gf.has
        with mock.patch.object(eng._gf, "has", lambda f: feats.get(f, False) if f in ("kw_gate_open", "kw46_fantome", "kw47_rebirth") else real(f)):
            return g._gates_ok(SimpleNamespace(keyword=kw, active_kind=0, active_value=0), 0, None)

    def test_harmony_146_opens_with_our_gate_47_never(self):
        self.assertTrue(self._gate(146, {"kw_gate_open": True}), "Harmony (146) is active with our hunk")
        self.assertFalse(self._gate(146, {}), "146 is closed without our hunk")
        self.assertTrue(self._gate(147, {"kw_gate_open": True}), "147 (the 'in harmony' marker, was 47) is inside KW_OPEN")
        for kw in (47, 48, 49, 100, 145):
            self.assertFalse(self._gate(kw, {"kw_gate_open": True}), f"{kw} stays closed (KW_OPEN 50-99 / 146-255)")

    def test_his_46_follows_his_engine_not_our_gate(self):
        self.assertTrue(self._gate(46, {"kw46_fantome": True}), "his 10.6.213+ engine opens 46")
        self.assertFalse(self._gate(46, {"kw_gate_open": True}), "our hunk no longer opens 46")
        self.assertTrue(self._gate(47, {"kw47_rebirth": True}), "his 10.6.231+ engine opens 47 [Rebirth]")
        self.assertFalse(self._gate(47, {"kw_gate_open": True}), "our hunk never opens 47")


if __name__ == "__main__":
    unittest.main()
