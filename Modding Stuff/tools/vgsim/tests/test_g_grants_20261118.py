"""2026-11-18: end-of-turn parts the game loses, given to the called units instead (tools/mod_pipeline/g_grants.py,
time_leap(grant=True)); the EB12 given rows that were live on their own card; glint L5.

The game loses a delayed row held on "this card" by a G unit (G-BT02/033 Phoeniciax in game) or held by a card its own cost
moved (BT13/048, BT15/079). The fixed rows: the scheduling effect = action 88 on 0x6B (the units this ability called),
until end of turn; the given row = event 70 on RC acting on "this unit". Checked here:
  1. the shape of every fixed row (and glint finds no L1 on them);
  2. each given row, on a rear-guard that got it, does the printed end-of-turn part when the turn ends (deck bottom / soul /
     hand; Time Leap and Epoch-maker also call the remembered bound card back);
  3. glint L5 on a given row that is not hidden.
The grant itself (action 88 on 0x6B right after the call) ran in `scenario` for G-BT03/032, /080, /081, G-BT05/002, /101,
G-TD06/001, G-TD07/001 (2026-11-18: call + grant + the end-of-turn part, nothing missing). Its boards could not reach
G-FC01/008, /014, G-CB02/035 or G-TD06/014.

    cd "Modding Stuff/tools"
    set VGSIM_G_TEST=1 and VGSIM_EXTRA_MODS=<the 12 G test mods>
    python -E -X utf8 -m unittest vgsim.tests.test_g_grants_20261118
"""

import types
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import glint
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

# code: (paragraph, [(step, effect, given row)], {given row: where the unit ends, recall a remembered bound card})
CASES = {
    "G-BT03/032": (1, [(1, 2, 2)], {2: ("deck", False)}),
    "G-BT05/002": (1, [(0, 1, 2)], {2: ("soul", False)}),
    "G-FC01/008": (1, [(1, 2, 2)], {2: ("deck", True)}),
    "G-FC01/014": (1, [(2, 0, 2), (3, 0, 3)], {2: ("hand", False), 3: ("deck", False)}),
    "G-TD06/001": (2, [(1, 2, 3)], {3: ("deck", True)}),
    "G-TD07/001": (2, [(2, 0, 3)], {3: ("soul", False)}),
    "G-BT03/080": (1, [(1, 2, 2)], {2: ("deck", False)}),
    "G-BT03/081": (0, [(1, 2, 1)], {1: ("deck", False)}),
    "G-CB02/035": (1, [(0, 2, 2)], {2: ("hand", False)}),
    "G-TD06/014": (1, [(1, 0, 2)], {2: ("hand", False)}),
    "G-BT05/101": (1, [(1, 2, 2)], {2: ("deck", True)}),
    "G-TD06/002": (1, [(1, 2, 2)], {2: ("deck", True)}),     # a GIVEN Time Leap row (may go to the G vanguard)
}


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if not any(c.code == "G-BT03/032" for c in ti.DB["cards"].values()):
        raise unittest.SkipTest("the G test mods are not in the card cache (VGSIM_EXTRA_MODS)")


def card(code):
    return next(c for c in ti.DB["cards"].values() if c.code == code)


def row(c, idx):
    return next(a for a in c.abilities if a.index == idx)


class Shape(unittest.TestCase):
    def test_rows(self):
        for code, (para, sched, given) in CASES.items():
            c = card(code)
            with self.subTest(code=code):
                a = row(c, para)
                for s, e, h in sched:
                    eff = a.st[s]["effects"][e]
                    self.assertEqual((eff["action"], eff["target"], eff["amount"], eff["duration"]), (88, 0x6B0000, h, 1))
                for h in given:
                    d = row(c, h)
                    self.assertEqual((d.kind, d.events[0] & 0xFFFF, d.circles), (0, 70, (2,)))
                    self.assertEqual(d.st[0]["effects"][0]["target"], 0x210000)
                self.assertFalse([x for x in glint.lint(c) if x[0] in ("L1", "L5")])

    def test_shirayuki_branches_exclude_each_other(self):
        """G-FC01/014 / 012 "and if you do not": step 3 was the same heart check as step 2 (kind 5), so both ran"""
        for code in ("G-FC01/014", "G-FC01/012"):
            a = row(card(code), 1)
            self.assertEqual([a.st[k]["conditions"][0]["kind"] for k in (2, 3)], [5, 6], code)

    def test_epoch_maker_if_you_do(self):
        """G-FC01/008: the Super import kept their condition 227 for "If you do" / "if you put a card this way"; ours 227 counts
        put-into-soul results (retail DZ-BT02/005), so the call and the recall never happened"""
        c = card("G-FC01/008")
        self.assertEqual(row(c, 1).st[1]["conditions"][0]["kind"], 133)     # >= 1 card bound by this ability
        self.assertEqual(row(c, 2).st[1]["conditions"][0]["kind"], 61)      # >= 1 card returned to the deck


class Super227(unittest.TestCase):
    """Their condition 227 kept by the import is ours "put into soul" with compare 0 (always true): the printed "if" was
    lost. G-BT04/082 "if ten or more cards were returned, draw"; G-LD01/001 #2 "if two rear-guards were not retired"."""

    def test_counts(self):
        g = ti.game(ti.V)
        for code, idx, step, res, yes, no in (("G-BT04/082", 0, 2, ip.RES_TO_DECK, 10, 9),
                                              ("G-LD01/001", 2, 1, ip.RES_RETIRE, 1, 2)):
            c = card(code)
            a = row(c, idx)
            cond = a.st[step]["conditions"][0]
            for n, want in ((yes, True), (no, False)):
                f = ip.Frame(a, 0, g.vg(0), c.id, "auto")
                f.results = [(res, u) for u in g.p[0].deck[:n]]
                self.assertEqual(bool(ip.condition(g, f, cond)), want, (code, n))


class GrantStepInScenario(unittest.TestCase):
    """The main row's grant step (action 88 on 0x6B after the call) on a scenario board, played to the end of the turn:
    the call, the grant and the printed end-of-turn part all happen. 8 of the 12 (the others' boards miss a condition)."""
    REACHED = ("G-BT03/032", "G-BT03/080", "G-BT03/081", "G-BT05/002", "G-BT05/101", "G-FC01/008", "G-TD06/001", "G-TD07/001")

    def test_reached(self):
        from vgsim import scenario as sc
        para = {code: p for code, (p, _s, _g) in CASES.items()}
        got = {}
        for c, a, deck, _d in sc.targets(ti.DB, mine=False):
            if c.code in self.REACHED and a.index == para[c.code] and c.code not in got:
                for k in range(6):
                    r, _g = sc.run_one(ti.DB, deck, c, a, seed=c.id + 7919 * k)
                    if r["result"] == "resolved" and not r.get("missing"):
                        break
                got[c.code] = r
        self.assertEqual(set(got), set(self.REACHED))
        for code, r in got.items():
            with self.subTest(code=code):
                self.assertEqual(r["result"], "resolved")
                self.assertEqual(r.get("missing"), [])
                self.assertTrue(r.get("observed", {}).get("grant"))
                self.assertIn("later", r)                       # the end-of-turn part ran and was compared


class GivenRowsAtEndOfTurn(unittest.TestCase):
    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE, ip._G_TEST = 198, True

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def end_turn(self, code, idx, where, recall):
        c = card(code)
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        unit = ti.put(g, 0, g.inst[g.p[0].deck[-1]].cid, "FL")
        bound = None
        if recall:                                          # a card remembered by Time Leap / 914, in the bind zone
            bound = g.p[0].deck[-1]
            g.move(bound, "bind")
            g.time_leaped[0].append(bound)
        g.inst[unit].granted.append([c.id, idx, g.turn])
        ti.settle(g)
        turn = g.turn
        while g.turn == turn and not g.over:
            ms = g.legal_moves()
            g.apply(next((m for m in (("end",), ("pass",), ("done",)) if m in ms), ms[0]))
        z = g.zone_of(unit)
        if where == "deck":
            self.assertEqual((z, g.p[0].deck.index(unit) if z == "deck" else None), ("deck", 0), f"{code} #{idx}")
        elif where == "hand":
            self.assertIn(z, ("hand", "drop"), f"{code} #{idx}")   # Shirayuki's row then discards a hand card
        else:
            self.assertEqual(z, where, f"{code} #{idx}")
        if recall:
            self.assertEqual(g.zone_of(bound), "circle", f"{code} #{idx}: the remembered bound card is called back")

    def test_each_given_row(self):
        for code, (_p, _s, given) in CASES.items():
            for idx, (where, recall) in given.items():
                with self.subTest(code=code, row=idx):
                    self.end_turn(code, idx, where, recall)


class LintL5(unittest.TestCase):
    def test_live_given_row(self):
        give = types.SimpleNamespace(index=1, kind=2, events=(12,), st=[{"conditions": [], "costs": [], "selects": [],
                                                                       "effects": [{"action": 88, "amount": 2, "target": 0x210000}]}])
        def given(kind, effects=True):
            return types.SimpleNamespace(index=2, kind=kind, events=(), st=[{"conditions": [], "costs": [], "selects": [],
                                                                         "effects": [{"action": 1, "amount": 5000,
                                                                                      "target": 0xE0007}] if effects else []}])
        with mock.patch.object(glint.cb, "ability_texts", return_value={}):
            for kind, effects, typ, want in ((1, True, cdb.T_UNIT, True), (0, True, cdb.T_UNIT, False),
                                             (1, False, cdb.T_G, False), (2, True, cdb.T_ORDER, False)):
                c = types.SimpleNamespace(type=typ, abilities=[give, given(kind, effects)])
                self.assertEqual(any(x[0] == "L5" for x in glint.lint(c)), want, (kind, effects, typ))

    def test_l6_l7_conditions(self):
        def ab(cond):
            return types.SimpleNamespace(index=0, kind=2, events=(12,), st=[{"conditions": [cond], "costs": [], "selects": [],
                                                                             "effects": []}])
        with mock.patch.object(glint.cb, "ability_texts", return_value={}):
            for cond, rule, want in (({"kind": 227, "count": 2, "count_compare": 0}, "L6", True),     # G-LD01/001 before
                                     ({"kind": 163, "count": 2, "count_compare": 4}, "L6", False),
                                     ({"kind": 5, "count": 0, "count_compare": 5}, "L7", True),       # G-FC01/014 before
                                     ({"kind": 5, "count": 0, "count_compare": 0x10000}, "L7", False),  # retail flag word
                                     ({"kind": 6, "count": 0, "count_compare": 0}, "L7", False)):
                c = types.SimpleNamespace(type=cdb.T_UNIT, abilities=[ab(cond)])
                self.assertEqual(any(x[0] == rule for x in glint.lint(c)), want, cond)


if __name__ == "__main__":
    unittest.main()
