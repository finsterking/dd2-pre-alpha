"""Unit tests for vgsimlimit improvements (2026-12-09):
- Status 161 guard_diff in engine.Game + lua_ai Host (IsAdditional / GetAdditionalMaxValue / GetAdditionalMinValue)
- Fan.DeckMarks([side=1]) in fan_bridge.Notebook + fan_table (hand, kept, bottom, looked, leave/shuffle clearing)
- scenario.negatives() Generation Break one-short check
- force.board() staging for Ultimate Stride / Gyze conditions 1096 and 1555
"""
import unittest

from vgsim import carddb as cdb
from vgsim import engine, fan_bridge as fb, force, scenario


class GuardDiffLuaAI(unittest.TestCase):
    def test_engine_guard_diff_and_lua_host_kind_161(self):
        from vgsim.tests import test_lua_ai as tl
        tl.setUpModule()
        g = tl.reach("main")
        p = tl.scripted(g)
        kind_161 = getattr(tl.lua_ai._e(), "eAdditionalKind_NotGuardianGCallEachDiffGradeLowerLimit", 161)

        self.assertEqual(g.guard_diff(0), 0)
        self.assertFalse(p.L.execute(f"return Fight.IsAdditional({kind_161})"))
        self.assertEqual(p.L.execute(f"return Fight.GetAdditionalMaxValue({kind_161})"), 0)
        self.assertEqual(p.L.execute(f"return Fight.GetAdditionalMinValue({kind_161})"), 0)

        g.p[0].effects.append(["guard_diff", 3, g.turn])
        self.assertEqual(g.guard_diff(0), 3)
        self.assertTrue(p.L.execute(f"return Fight.IsAdditional({kind_161})"))
        self.assertEqual(p.L.execute(f"return Fight.GetAdditionalMaxValue({kind_161})"), 3)
        self.assertEqual(p.L.execute(f"return Fight.GetAdditionalMinValue({kind_161})"), 3)

        # Opposing side (RFight) also queries side=1 -> player 1's guard_diff
        self.assertFalse(p.L.execute(f"return RFight.IsAdditional({kind_161})"))
        g.p[1].effects.append(["guard_diff", 2, g.turn])
        self.assertTrue(p.L.execute(f"return RFight.IsAdditional({kind_161})"))
        self.assertEqual(p.L.execute(f"return RFight.GetAdditionalMaxValue({kind_161})"), 2)


class FanDeckMarks(unittest.TestCase):
    def _make_game(self):
        from vgsim.tests import test_interp as ti
        ti.setUpModule()
        g = ti.game(ti.V)
        g.turn = 2
        return g

    def test_deck_marks_lifecycle_and_lua_table(self):
        from vgsim.tests import test_lua_ai as tl
        g = self._make_game()
        nb = fb.notebook(g)

        # Put hand card of player 1 on top and another on bottom -> observer 0 sees both, owner 1 sees none
        u_top = g.p[1].hand.pop()
        g.p[1].hand.append(u_top)
        u_bot = g.p[1].hand[-2]
        g.move(u_bot, "deck_bottom")
        g.move(u_top, "deck_top")

        marks = nb.deck_marks(0, 1)
        self.assertEqual(len(marks), 2)
        self.assertEqual(marks[0], {"pos": 0, "how": "hand", "from": 9, "turn": g.turn})
        self.assertEqual(marks[1], {"pos": len(g.p[1].deck) - 1, "how": "bottom", "from": 9, "turn": g.turn})
        self.assertEqual(nb.deck_marks(1, 0), [])
        self.assertEqual(nb.deck_marks(0, 0), [])

        # Look + return_looked marks untouched card as "looked" while preserving "hand" mark
        u_mid = g.p[1].deck[-2]
        g.p[1].deck.pop()
        g.p[1].looked.append(u_top)
        g.inst[u_top].zone = "looked"
        g.p[1].deck.pop()
        g.p[1].looked.append(u_mid)
        g.inst[u_mid].zone = "looked"
        g.return_looked(1)
        marks = nb.deck_marks(0, 1)
        hows = [(m["pos"], m["how"], m["from"]) for m in marks]
        self.assertIn((1, "looked", 8), hows)
        self.assertIn((0, "hand", 9), hows)

        # Look + kept via move(..., "deck_top") -> "kept" from 20 (using an unmarked deck card)
        u_k = g.p[1].deck.pop(-3)
        g.p[1].looked.append(u_k)
        g.inst[u_k].zone = "looked"
        g.move(u_k, "deck_top")
        self.assertEqual(nb.deck_marks(0, 1)[0], {"pos": 0, "how": "kept", "from": 20, "turn": g.turn})

        # Card leaving deck drops mark; shuffle clears remaining marks
        g.move(u_k, "drop")
        self.assertEqual(len(nb.deck_marks(0, 1)), 3)
        g.shuffle(1)
        self.assertEqual(nb.deck_marks(0, 1), [])

        # Lua Fan.DeckMarks wrapper check if game AI files exist
        try:
            tl.setUpModule()
            p = tl.scripted(g)
            g.move(g.p[1].hand[-1], "deck_top")
            self.assertEqual(p.L.execute("return #Fan.DeckMarks()"), 1)
            self.assertEqual(p.L.execute("return Fan.DeckMarks()[1].how"), "hand")
            self.assertEqual(p.L.execute("return #Fan.DeckMarks(0)"), 0)
        except unittest.SkipTest:
            pass


class ScenarioGBAndForceGyze(unittest.TestCase):
    def test_scenario_negatives_gb_one_short(self):
        db = cdb.load_db()
        gb_pair = next(
            ((c, a) for c in db["cards"].values() if c.code.startswith("G-BT01/")
             for a in c.abilities if a.kind in (2, 3) and a.keyword in (15, 16)
             and scenario.card_text(c, a).startswith(("{AUTO}", "{ACT}"))),
            None,
        )
        if gb_pair is None:
            self.skipTest("no G-BT01 GB card in active carddb")
        card, ab = gb_pair
        from vgsim import decklists
        lib = [dk for _id, dk in decklists.library_decks(db)]
        deck = next((dk for dk in lib if card.id in dk.main), lib[0])
        checks = scenario.negatives(db, deck, card, ab, seed=card.id)
        gb_chk = [c for c in checks if c["check"].startswith("Generation Break ")]
        self.assertTrue(gb_chk, checks)
        self.assertTrue(all(c["ok"] for c in gb_chk), gb_chk)

    def test_force_stages_gyze_cond_1096_and_1555(self):
        db = cdb.load_db()
        c = db["cards"].get(engine.NEON_GYZE)
        if c is None:
            self.skipTest("Neon Gyze (26400) not in active carddb")
        from vgsim import decklists
        lib = [dk for _id, dk in decklists.library_decks(db)]
        deck = lib[0]
        ab3 = next((a for a in c.abilities if a.index == 3), None)
        ab6 = next((a for a in c.abilities if a.index == 6), None)
        if ab3 is not None:
            g3, h3 = force.board(db, deck, c, ab3, c.id)
            self.assertEqual(g3.inst[h3].zone, "gzone")
            if all(zc in db["cards"] for zc in (25801, 25802, 26001, 26402, 26403)):
                self.assertTrue(g3.gyze_ready(0))
        if ab6 is not None:
            g6, h6 = force.board(db, deck, c, ab6, c.id)
            self.assertEqual(g6.inst[h6].cid, engine.GYZE)


if __name__ == "__main__":
    unittest.main()
