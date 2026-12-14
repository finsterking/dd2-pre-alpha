"""2026-12-04 (1.8.44-T item 8, bench_heart): the player picks the Legion heart from the game's card list (gunits.c, our port of
the Super mod's FIX44-1). The modelled DLL decides (game_features.HEART_PICK_MARK = a self-test line in the DLL):
  - the 1.8.43-T engine (output/addon/engine_vt107) keeps the 2026-11-22 stopgap: the hidden heart-pick row (event 186 ->
    action 1948, g_grants.legion_heart_row) never triggers, the rule pick stands (higher original power, tie = the leader);
  - the bench engine (output/engines/bench_heart_tristen, or VGSIM_HEART_DLL) lets a HUMAN player's 1948 row work: the player
    chooses 1 of the 2 hearts; a CPU keeps the rule pick; every other AUTO row of a Legion heart stays off.
test_new_engine_human_picks_the_heart fails on the 1.8.43 model (VGSIM_HEART_DLL=..\\output\\addon\\engine_vt107\\dinput8.dll).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_heart_pick_list_20261204
"""
import copy
import os
import unittest
from pathlib import Path
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as eng
from vgsim import game_features as gf
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_heart_rows_20261120 import CHRONOJET
from vgsim.tests.test_stride_legion_20261119 import ROW_SEL, StrideOntoLegion

MS = Path(__file__).resolve().parents[3]                       # Modding Stuff (tools/vgsim/tests or bench_x/vgsim/tests)
OLD_DLL = MS / "output" / "addon" / "engine_vt107" / "dinput8.dll"                  # 1.8.43-T
NEW_DLL = Path(os.environ.get("VGSIM_HEART_DLL") or MS / "output" / "engines" / "bench_heart_tristen" / "dinput8.dll")


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if CHRONOJET not in ti.DB["cards"]:
        raise unittest.SkipTest("G-TD01/002 Chronojet Dragon not in the card cache")


class HeartPickList(unittest.TestCase):
    def _need(self, dll, has):
        if not dll.is_file():
            self.skipTest(f"{dll} not built")
        if (gf.HEART_PICK_MARK in dll.read_bytes()) != has and dll != NEW_DLL:
            self.skipTest(f"{dll} {'lacks' if has else 'has'} the heart pick")

    def _strode(self, dll, cpu=False, action=1948):
        """a Stride onto player 0's Legion pair, the leader carrying the hidden heart-pick row (Chronojet's 186 row + 1948)"""
        with mock.patch.dict(os.environ, {"VGSIM_ENGINE_DLL": str(dll)}):
            g, leader, mate, gunit = StrideOntoLegion._board(None)
            if cpu:
                g.cpu_players = {0}
            rule = mate if g.card(mate).power > g.card(leader).power else leader
            card = g.card(leader)
            row = copy.deepcopy(ti.DB["cards"][CHRONOJET].abilities[1])
            row.st[0]["effects"][0]["action"] = action
            row.index = len(card.abilities)
            with mock.patch.object(card, "abilities", card.abilities + [row]), mock.patch.dict(eng._EVMAP):
                eng._EVMAP.pop(g.inst[leader].cid, None)          # the event map is cached per card id
                g.standby.clear()
                g.stride(0, gunit)
                queued = [x for x in g.standby if x["cid"] == g.inst[leader].cid and x["ab"].index == row.index]
                why = g._trigger_check(row, g.inst[leader].cid, leader, 186, None, None, {})
                pick = None
                if queued:                                        # the player's choice: the heart the rule would NOT pick
                    other = leader if rule == mate else mate
                    f = ip.Frame(row, 0, leader, g.inst[leader].cid, "auto")
                    self.assertEqual(set(ip.select_cands(g, f, ROW_SEL)), {leader, mate})
                    f.sel[0] = [other]
                    ip.effect(g, f, {"action": 1948, "target": 0x1b0000})
                    pick = other
            return g, gunit, rule, queued, why, pick

    def test_old_engine_keeps_the_rule_pick(self):
        self._need(OLD_DLL, False)
        g, gunit, rule, queued, why, _p = self._strode(OLD_DLL)
        self.assertEqual(queued, [], "1.8.43: the heart-pick row must not trigger (stopgap)")
        self.assertIn("Legion pair's heart", why or "")
        self.assertEqual(g.heart_of(gunit), rule)

    @ti.covers(("action", 1948))
    def test_new_engine_human_picks_the_heart(self):
        self._need(NEW_DLL, True)
        g, gunit, rule, queued, why, pick = self._strode(NEW_DLL)
        self.assertTrue(queued, "with the card-list hook a human's heart-pick row triggers after the Stride")
        self.assertIsNone(why)
        self.assertNotEqual(pick, rule)
        self.assertEqual(g.heart_of(gunit), pick, "the chosen heart (not the rule pick) gives the G unit its name and power")
        self.assertIn(g.card(pick).name, g.names(gunit))

    def test_new_engine_cpu_keeps_the_rule_pick(self):
        self._need(NEW_DLL, True)
        g, gunit, rule, queued, why, _p = self._strode(NEW_DLL, cpu=True)
        self.assertEqual(queued, [])
        self.assertIn("Legion pair's heart", why or "")
        self.assertEqual(g.heart_of(gunit), rule)

    def test_new_engine_other_heart_auto_rows_stay_off(self):
        self._need(NEW_DLL, True)
        _g, _gu, _r, queued, why, _p = self._strode(NEW_DLL, action=ti.DB["cards"][CHRONOJET].abilities[1].st[0]["effects"][0]["action"])
        self.assertEqual(queued, [])
        self.assertIn("Legion pair's heart", why or "")

    def test_marks(self):
        self.assertTrue(eng.heart_pick_row(type("A", (), {"st": [{"effects": [{"action": 1948}]}]})()))
        self.assertFalse(eng.heart_pick_row(type("A", (), {"st": [{"effects": []}]})()))
        self.assertFalse(eng.heart_pick_row(type("A", (), {"st": []})()))


if __name__ == "__main__":
    unittest.main()
