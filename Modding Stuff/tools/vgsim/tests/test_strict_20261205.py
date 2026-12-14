"""Strict mode (VGSIM_STRICT=1, 2026-12-05): vgsim fails where the game fails.

The 1.8.43-T Kouen crash (output/crash_20261204_0858): the retail Common_StandTrigger threw inside our stand_rested
wrapper, the exe got no answer, asked kind 14 again for 78 s and hung. vgsim only counted the error and played on.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_strict_20261205
"""
import os
import unittest

from vgsim import lua_ai
from vgsim.tests import test_lua_ai as t


def setUpModule():
    t.setUpModule()


class Strict(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get("VGSIM_STRICT")
        os.environ["VGSIM_STRICT"] = "1"

    def tearDown(self):
        if self._old is None:
            os.environ.pop("VGSIM_STRICT", None)
        else:
            os.environ["VGSIM_STRICT"] = self._old

    def test_hook_error_is_a_hang(self):
        g = t.reach("attack")
        p = t.scripted(g, Attacker="error('boom')")
        with self.assertRaises(lua_ai.AIHang) as cm:
            p.choose(g, g.legal_moves())
        self.assertIn("boom", str(cm.exception))

    def test_endless_lua_loop_is_a_hang(self):
        g = t.reach("attack")
        p = t.scripted(g, Attacker="while true do end")
        with self.assertRaises(lua_ai.AIHang) as cm:
            p.choose(g, g.legal_moves())
        self.assertIn("instruction limit", str(cm.exception))

    def test_stand_trigger_error_is_a_hang(self):
        """the crash's own hook: an error in FightLuaUpdate_StandTrigger"""
        g = t.reach("trigger")
        p = t.scripted(g, StandTrigger="error('SetWeight nil')", Power="error('SetWeight nil')",
                       Critical="error('SetWeight nil')", Heal="error('SetWeight nil')")
        with self.assertRaises(lua_ai.AIHang):
            p.choose(g, g.legal_moves())

    def test_ai_debug_wrapped_file_logs_the_error_and_goes_on(self):
        """2026-12-05 (AI lead + I: vgdd2_ai_debug.log lines 40282 / 50773): files built with ai_debug.wrapped (0099, our
        62xx / 67xx AIs) xpcall every FightLuaUpdate_* hook when the log opens; an error is logged, the list stays as it
        was and the game goes on. vgsim: no AIHang for those, still one for an endless loop (xpcall does not stop it)."""
        g = t.reach("attack")
        p = t.scripted(g, Attacker="error('boom')")
        p.wrapped = True
        self.assertIn(p.choose(g, g.legal_moves()), g.legal_moves())
        p = t.scripted(g, Attacker="while true do end")
        p.wrapped = True
        with self.assertRaises(lua_ai.AIHang):
            p.choose(g, g.legal_moves())

    def test_wrapped_is_read_from_the_files(self):
        self.assertTrue(lua_ai.LuaAIPlayer(6297, 1).wrapped)
        self.assertFalse(lua_ai.LuaAIPlayer(3000, 1).wrapped)

    def test_off_by_default_keeps_the_old_fallback(self):
        os.environ.pop("VGSIM_STRICT", None)
        g = t.reach("attack")
        p = t.scripted(g, Attacker="error('boom')")
        self.assertIn(p.choose(g, g.legal_moves()), g.legal_moves())


if __name__ == "__main__":
    unittest.main()
