"""card-fixer 2026-12-06 (user bug via commander): EB11/001 Fianna #1 / EB11/004 Rias #2 (+ EB11/S01), Shadow Paladin CB2 ACTs.

Text: choose your opponent's RC(s) with a rear-guard (Fianna up to two + Legion, Rias one); your opponent REVEALS the top
10 / 5, MUST choose grade 0 cards equal to the circles chosen (if there are any) and calls them OVER those RCs (the old
rear-guard is retired by the call), then shuffles.
Was: the chosen rear-guards retired first (action 15), the opponent LOOKS (action 9), MAY call (chooser 0x101, "up to")
to ANY RC it likes. Why vgsim missed it: it played the rows faithfully, and nothing compared the row with the text.
Encoding now = the author's G-FC02/028 / PR/0209 (place 20: the RC of the unit action 174 stored in slot 0; exe case 174
0x1402f59f3 clears slot [amount] and stores the targets), Fianna's 2nd circle = place 21 after a 2nd 174 (amount 1) on
zone 0x3F (slot 0 minus the moved card, store_card_mode_check mode 2).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_eb11_witch_overcall_20261206
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti

FIANNA, RIAS = 9501, 9504


def setUpModule():
    ti.setUpModule()


def _rows(cid, idx):
    c = ti.DB["cards"][cid]
    return next(a for a in c.abilities if a.index == idx)


def _hostile(avoid):
    """the opponent's answers: any circle but the chosen ones, and skip a pick when it may"""
    def p(g, kind, moves):
        if kind == "ab_circle":
            return next((m for m in moves if m[0] == "circle" and m[1] not in avoid), None)
        if kind == "ab_select" and g.pending and g.pending[0] == 1:
            return next((m for m in moves if m[0] != "pick"), None)
        if kind == "ab_select":
            return next((m for m in moves if m[0] == "pick" and g.zone_of(m[1]) == "circle"
                         and g.pos_of(m[1]) in avoid), None)
        return None
    return p


class WitchOvercall(unittest.TestCase):
    def _setup(self, vg, n_rg, n_g0, legion=False):
        g = ti.game(ti.V)
        ti.set_vg(g, 0, vg)
        ti.damage(g, 0, 2)
        if legion:
            g.p[0].legion.append(g._new(vg, 0))
        units = [x for x in g.p[1].deck if g.card(x).is_unit]
        rgs = [x for x in units if g.card(x).grade >= 1][:n_rg]
        for u, pos in zip(rgs, ("FL", "FR")):
            g.move(u, "circle", pos)
        g0 = [x for x in g.p[1].deck if g.card(x).is_unit and g.card(x).grade == 0][:n_g0]
        for u in g0:                                   # the grade 0s near the top of the deck
            g.p[1].deck.remove(u)
            g.p[1].deck.insert(len(g.p[1].deck) - 1, u)   # deck[-1] = the top
        ti.main_of(g, 0)
        g._run()
        return g, rgs, g0

    def _act(self, g, idx):
        m = next(m for m in g.legal_moves() if m[0] == "act" and m[1] == g.vg(0) and m[3] == idx)
        g.apply(m)

    def test_rows_overcall_not_retire(self):
        for cid, idx in ((FIANNA, 1), (RIAS, 2), (9561, 1)):
            a = _rows(cid, idx)
            effs = [e for st in a.st for e in st["effects"]]
            self.assertFalse(any(e.get("action") == 15 for e in effs), f"{cid}: retires the chosen rear-guard first")
            self.assertTrue(any(e.get("action") == 8 for e in effs), f"{cid}: the opponent reveals (action 8), not looks")
            calls = [s for st in a.st for s in st["selects"] if s.get("number", 0) & 0xFFFF == 2]
            self.assertTrue(calls and all(20 <= s.get("place", 0) <= 21 for s in calls), f"{cid}: call onto the chosen RC")
            self.assertTrue(all(s.get("chooser") == 1 for s in calls), f"{cid}: the opponent MUST choose (chooser 1)")

    def test_rias_overcalls_the_chosen_rc(self):
        g, (rg,), g0 = self._setup(RIAS, 1, 1)
        deck = len(g.p[1].deck)
        self._act(g, 2)
        ti.settle(g, _hostile({"FL"}))
        self.assertEqual(g.zone_of(rg), "drop")
        self.assertIn(g.p[1].circles["FL"], g0)
        self.assertEqual(len(g.p[1].deck), deck - 1)
        self.assertEqual(sum(1 for c in ("FR", "BL", "BC", "BR") if g.p[1].circles[c] is not None), 0)

    def test_fianna_two_circles(self):
        g, rgs, g0 = self._setup(FIANNA, 2, 2, legion=True)
        self._act(g, 1)
        ti.settle(g, _hostile({"FL", "FR"}))
        self.assertEqual([g.zone_of(u) for u in rgs], ["drop", "drop"])
        self.assertEqual({g.p[1].circles["FL"], g.p[1].circles["FR"]}, set(g0))

    def test_fianna_one_circle_no_extra_call(self):
        g, rgs, g0 = self._setup(FIANNA, 1, 2, legion=True)
        deck = len(g.p[1].deck)
        self._act(g, 1)
        ti.settle(g, _hostile({"FL"}))
        self.assertIn(g.p[1].circles["FL"], g0)
        self.assertEqual(len(g.p[1].deck), deck - 1)
        self.assertEqual(sum(1 for c in ("FR", "BL", "BC", "BR") if g.p[1].circles[c] is not None), 0)


    def test_drop_call_over_the_chosen_rc(self):
        """EB11/006 / 014: placed on RC [SB1], Witch vanguard: choose an opponent's RC with a rear-guard, the opponent chooses a
        grade 0 from their drop and calls it to that RC (was: retired first, called to any RC)"""
        for cid in (9506, 9514):
            g = ti.game(ti.V)
            ti.set_vg(g, 0, RIAS)
            ti.to(g, 0, next(x for x in g.p[0].deck if g.card(x).is_unit), "soul")
            me = ti.to(g, 0, cid, "hand")
            rg = next(x for x in g.p[1].deck if g.card(x).is_unit and g.card(x).grade >= 1)
            g.move(rg, "circle", "FL")
            g0 = next(x for x in g.p[1].deck if g.card(x).is_unit and g.card(x).grade == 0)
            g.move(g0, "drop")
            ti.main_of(g, 0)
            g._run()
            g.apply(("call", me, "BC"))
            ti.settle(g, _hostile({"FL"}))
            self.assertEqual((g.zone_of(rg), g.p[1].circles["FL"]), ("drop", g0), cid)
            self.assertEqual(sum(1 for c in ("FR", "BL", "BC", "BR") if g.p[1].circles[c] is not None), 0, cid)


if __name__ == "__main__":
    unittest.main()
