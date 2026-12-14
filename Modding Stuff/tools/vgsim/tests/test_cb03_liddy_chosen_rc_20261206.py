"""card-fixer 2026-12-06 (commander; text check test_text_call_shape): G-CB03/008 + S08 Great Ascent, Liddy #2.

Text: "choose one of your RC. If there is a unit on that RC, return that unit to your hand, and if not, choose up to one card
from your hand, and call it to that RC." Was a two-option choice whose call could land on ANY RC. Now: mode 0x15 picks the RC,
174 stores its unit; empty -> call with place 39 (gc1.c GC1_P7: only that RC); a unit -> back to hand.
    cd "Modding Stuff/tools"; $env:VGSIM_G_TEST="1"; python -E -X utf8 -m unittest vgsim.tests.test_cb03_liddy_chosen_rc_20261206
"""
import unittest

from vgsim.tests import test_g_gaps_rough_cb03_20261129 as R
from vgsim.tests import test_interp as ti


def setUpModule():
    R.setUpModule() if hasattr(R, "setUpModule") else ti.setUpModule()


class LiddyChosenRc(unittest.TestCase):
    def _run(self, code, want):
        g = R.game()
        ti.main_of(g, 1)
        R.new(g, 0, R.cid(code), "deck")
        ti.set_vg(g, 0, R.cid(code))
        R.new(g, 0, R.find(R.plain).id, "soul")
        ti.damage(g, 0, 2)
        olds = {p: R.filler(g, 0, p) for p in ("FL", "FR", "BL", "BC")}   # BR open
        h = next(x for x in g.p[0].deck if R.plain(g.card(x)))
        g.move(h, "hand")
        offered = []

        def pick(g_, kind, moves):
            if kind == "ab_rc":                                   # the mode 0x15 RC pick
                return next((m for m in moves if m[0] == "rc" and m[2] == want[0]), None)
            if kind == "ab_circle":
                offered.append(sorted(m[1] for m in moves if m[0] == "circle"))
                return next((m for m in moves if m[0] == "circle" and m[1] != want[0]), None)   # hostile: any other circle
            if kind == "ab_select":
                return next((m for m in moves if m[0] == "pick" and m[1] == h), None)
            return None
        R.battle(g)
        R.attack(g, "VC", "VC", 1)
        ti.settle(g, pick)
        return g, olds, h, offered

    def test_empty_rc_calls_there_only(self):
        for code in ("G-CB03/008", "G-CB03/S08"):
            with self.subTest(code=code):
                g, olds, h, offered = self._run(code, ["BR"])
                self.assertEqual(g.pos_of(h), "BR")
                self.assertTrue(all(g.pos_of(u) == p for p, u in olds.items()), "nothing retired or moved")

    def test_unit_on_rc_returns_no_call(self):
        for code in ("G-CB03/008", "G-CB03/S08"):
            with self.subTest(code=code):
                g, olds, h, offered = self._run(code, ["FL"])
                self.assertEqual(g.zone_of(olds["FL"]), "hand")
                self.assertEqual(g.zone_of(h), "hand", "no call after the return")
                self.assertIsNone(g.p[0].circles["FL"])


if __name__ == "__main__":
    unittest.main()
