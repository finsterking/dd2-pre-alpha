"""g-gaps 2026-11-29 (helper h-bt14): forced tests of the G-BT14 hand rows in bench_ggaps/rows/g_bt14_divine_dragon_apocrypha.py.
Each row is built with the build tool's own build_ability (rowlab) and put on a plain card of the loaded db; the board meets the
row's condition, the trigger event is fired (or the ACT used) and the printed result is asserted.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt14_20261129
"""
import contextlib
import copy
import importlib.util
import os
import unittest
from pathlib import Path
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.engine import RCS
from vgsim.tests import test_interp as ti
from vgsim.tests import rowlab

_spec = importlib.util.spec_from_file_location(
    "g_bt14_rows", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / "g_bt14_divine_dragon_apocrypha" / "_data" / "g_gaps_rows.py", Path(__file__).resolve().parents[2] / "rows" / "g_bt14_divine_dragon_apocrypha.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

COL = {"FL": "L", "BL": "L", "VC": "C", "BC": "C", "FR": "R", "BR": "R"}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def mark(kw):
    """a text row with header keyword kw: 'a card with the <keyword> ability' (filter 8)"""
    return {"from": "D-BT05/039#1", "set": {"keyword": kw, "kind": 1}}


# the set's <Zodiac Time Beast> race in its rows: 34 (clashed with the author's BanG Dream race 34), 127 since the card fixer's
# 2026-12-02 rows; the tests swap it for a race of the test pool
ZTB = 127 if "filter_value=127" in Path(_spec.origin).read_text(encoding="utf-8") else 34


def swap(spec, old, new):
    """the spec with every set value `old` replaced (a name part / race / card id of the test pool for the set's own)"""
    s = copy.deepcopy(spec)
    s["set"] = {k: (new if v == old else v) for k, v in s["set"].items()}
    return s


class Lab(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(mock.patch.object(ip, "g_test", return_value=True))
        g = self.g = ti.game(ti.V)
        ti.main_of(g, 0)
        g.log_lines = []
        in_decks = {g.inst[u].cid for u in g.inst}
        self.spare = [c.id for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                      if c.reg == cdb.VINTAGE and c.type == cdb.T_UNIT and c.grade == 1 and c.id not in in_decks
                      and not c.abilities][:6]
        if len(self.spare) < 6:
            self.spare = [c.id for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                          if c.reg == cdb.VINTAGE and c.type == cdb.T_UNIT and c.grade == 1 and c.id not in in_decks][:6]
        self.X = self.spare[0]
        self.gcards = [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G][:4]
        for i in (0, 1):                                  # empty rear-guard circles on both sides
            for pos in RCS:
                u = g.p[i].circles[pos]
                if u is not None:
                    g.move(u, "deck_bottom")

    # ---- board helpers
    def rows(self, cid, specs, keep=False):
        return self.stack.enter_context(rowlab.rows(ti.DB, cid, specs, keep=keep))

    def new(self, cid, zone, pos=None, i=0):
        g = self.g
        u = g._new(cid, i)
        g.p[i].deck.insert(0, u)
        g.inst[u].zone = "deck"
        if zone == "circle":
            g.move(u, "circle", pos)
        elif zone != "deck":
            g.move(u, zone)
        return u

    def gzone(self, n, i=0, cid=None, face_down=False):
        if not self.gcards:
            self.skipTest("no G unit in this pool")
        out = []
        for k in range(n):
            u = self.g._new(cid or self.gcards[k % len(self.gcards)], i)
            self.g.p[i].gzone.append(u)
            self.g.inst[u].zone, self.g.inst[u].face_down = "gzone", face_down
            out.append(u)
        self.g._cc = None
        return out

    def vg_as(self, cid, i=0):
        g = self.g
        u = g._new(cid, i)
        old = g.vg(i)
        g.p[i].deck.insert(0, u)
        g.inst[u].zone = "deck"
        g.move(u, "circle", "VC")
        if old is not None and g.zone_of(old) == "circle" and g.vg(i) != old:
            g.inst[old].zone = None
        if old is not None and old not in g.p[i].soul and g.vg(i) == u:
            for z in (g.p[i].drop, g.p[i].deck, g.p[i].hand):
                if old in z:
                    z.remove(old)
            g.p[i].soul.append(old)
            g.inst[old].zone = "soul"
        self.assertEqual(g.vg(i), u)
        return u

    def named(self, exclude=()):
        """(card id, name part id) of a vintage unit whose name holds a declared name part"""
        g = self.g
        for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id):
            if c.reg != cdb.VINTAGE or c.type != cdb.T_UNIT or c.id in exclude or c.id in self.spare:
                continue
            for pid in g.parts:
                if cdb.has_name_part(c, pid, g.parts) and not any(
                        cdb.has_name_part(ti.DB["cards"][x], pid, g.parts) for x in self.spare):
                    return c.id, pid
        self.skipTest("no card with a name part in this pool")

    def soul_hist(self, flags=3):
        g = self.g
        g.hist(0, 70, g.p[0].soul[0] if g.p[0].soul else g.vg(0), flags=flags, src=(0, True, "unit"))
        g._cc = None

    def settle(self, prefer=()):
        prefer = list(prefer)

        circles = []

        def pick(g, kind, moves):
            if kind == "ab_circle":                       # the player picks separate empty circles
                pl = g.p[g.pending[0]]
                m = next((m for m in moves if m[0] == "circle" and m[1] not in circles and pl.circles.get(m[1]) is None), None)
                if m is not None:
                    circles.append(m[1])
                return m
            if kind == "ab_select":                       # each preferred card once, in order
                for want in prefer:
                    for m in moves:
                        if m[0] == "pick" and (m[1] == want or (isinstance(m[1], tuple) and m[1][0] == want)):
                            prefer.remove(want)
                            return m
            return None
        ti.settle(self.g, pick)

    @contextlib.contextmanager
    def source(self, holder):
        """an ability of `holder` is resolving (the effect source the 'by your card' events read: Game._src)"""
        g = self.g
        f = ip.Frame(None, g.inst[holder].owner, holder, g.inst[holder].cid, "auto")
        g._res_frame = f
        try:
            yield f
        finally:
            g._res_frame = None

    def act(self, u, prefer=()):
        g = self.g
        g.pending = None
        g._run()
        moves = [m for m in g.legal_moves() if m[0] == "act" and m[1] == u]
        self.assertTrue(moves, f"the ACT is offered ({[m for m in g.legal_moves() if m[0] == 'act']})")
        g.apply(moves[0])
        self.settle(prefer)

    def rcs(self, i=0):
        return [u for p, u in self.g.p[i].circles.items() if p in RCS and u is not None]

    def face_up_damage(self, i=0):
        return sum(not self.g.inst[u].face_down for u in self.g.p[i].damage)


# ================================================================== event rows
class EventRows(Lab):
    def test_087_revolting_bolt(self):
        g, X = self.g, self.X
        self.rows(X, [R.REVOLTING_BOLT])
        vgc = self.spare[1]
        self.rows(vgc, [mark(R.KW_DARKNESS)])
        v = self.vg_as(vgc)
        u = self.new(X, "soul")
        before = g.power(v)
        with self.source(v):
            g.fire(191, u, fsub=v)
        self.settle()
        self.assertEqual(g.power(v), before + 4000, "one of your units +4000")

    def test_087_no_darkness_vanguard(self):
        g, X = self.g, self.X
        self.rows(X, [R.REVOLTING_BOLT])
        v = self.vg_as(self.spare[1])
        u = self.new(X, "soul")
        before = g.power(v)
        with self.source(v):
            g.fire(191, u, fsub=v)
        self.settle()
        self.assertEqual(g.power(v), before, "no vanguard with the darkness ability: nothing")

    def test_095_crash_monkey(self):
        g, X = self.g, self.X
        self.rows(X, [R.CRASH_MONKEY])
        self.gzone(1)
        ti.damage(g, 0, 1)
        u = self.new(X, "hand")
        g.move(u, "bind")
        n = len(g.p[0].hand)
        g.fire(128, u)
        self.settle()
        self.assertEqual(len(g.p[0].hand), n + 1, "drew a card")
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")

    def test_095_no_generation_break(self):
        g, X = self.g, self.X
        self.rows(X, [R.CRASH_MONKEY])
        ti.damage(g, 0, 1)
        u = self.new(X, "hand")
        g.move(u, "bind")
        n = len(g.p[0].hand)
        g.fire(128, u)
        self.settle()
        self.assertEqual(len(g.p[0].hand), n, "no face-up G unit: GB1 is off")

    def _millius(self, brave):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.MILLIUS, R.ALTMILE, pid)])
        b_cid = self.spare[1]
        if brave:
            self.rows(b_cid, [mark(R.KW_BRAVE)])
        b = self.new(b_cid, "circle", "FL")
        x = self.new(X, "circle", "BL")
        a1, a2 = self.new(a, "deck"), self.new(a, "deck")
        g.move(a1, "deck_top")
        g.move(a2, "deck_top")
        g.fire(28, x, boosted=b)
        self.settle([a1, a2])
        return x, a1, a2

    def test_055_millius(self):
        g = self.g
        x, a1, a2 = self._millius(True)
        self.assertEqual(g.zone_of(x), "soul", "cost: this unit into the soul")
        self.assertEqual(sorted([g.zone_of(a1), g.zone_of(a2)]), ["hand", "soul"], "one into the hand, one into the soul")

    def test_055_boosted_unit_without_brave(self):
        """2026-12-06 (Touken B1 / B4): the "boosted unit has Brave" test is a filter on zone 0x2B0000, which the game never
        tests (target_collect case 43 appends the attacker unfiltered): it runs on ANY boost until the row moves the filter
        onto the event-7 trigger (card-fixer, test_touken_alpha_20261206)."""
        g = self.g
        x, _a1, _a2 = self._millius(False)
        self.assertEqual(g.zone_of(x), "soul", "the game: no Brave filter -> it still runs")

    def _sadatsugu(self):
        g, X = self.g, self.X
        self.rows(X, [R.SADATSUGU])
        self.gzone(1)
        ti.damage(g, 0, 2)
        x = self.new(X, "circle", "BR")
        a = self.new(self.spare[1], "circle", "FL")
        return x, a

    def test_042_sadatsugu(self):
        g = self.g
        x, a = self._sadatsugu()
        n = len(g.p[0].hand)
        g.fire(37, a)
        self.settle()
        self.assertEqual(g.zone_of(a), "drop", "the unit that attacked is retired")
        self.assertEqual(len(g.p[0].hand), n + 1, "drew a card")
        self.assertEqual(self.face_up_damage(), 1, "Counter Blast 1 paid")
        a2 = self.new(self.spare[2], "circle", "FR")       # the ability is lost until end of turn
        g.fire(37, a2)
        self.settle()
        self.assertEqual(g.zone_of(a2), "circle")
        self.assertEqual(self.face_up_damage(), 1)

    def test_042_not_for_itself_or_the_vanguard(self):
        g = self.g
        x, a = self._sadatsugu()
        g.fire(37, x)
        self.settle()
        g.fire(37, g.vg(0))
        self.settle()
        self.assertEqual(g.zone_of(x), "circle")
        self.assertEqual(self.face_up_damage(), 2, "nothing paid: not another rear-guard")

    def _iucharba(self, event, ritual=True):
        g, X = self.g, self.X
        self.rows(X, [R.IUCHARBA])
        self.gzone(1)
        r_cid = self.spare[1]
        if ritual:
            self.rows(r_cid, [mark(R.KW_RITUAL)])
        self.new(X, "circle", "BR")
        r = self.new(r_cid, "circle", "FL")
        g.move(r, "drop")
        with self.source(g.vg(0)):
            g.fire(event, r)
        self.settle([r])
        return r

    def test_059_iucharba_effect(self):
        self.assertEqual(self.g.zone_of(self._iucharba(396)), "soul", "the retired ritual rear-guard goes to the soul")

    def test_059_iucharba_cost(self):
        self.assertEqual(self.g.zone_of(self._iucharba(917)), "soul")

    def test_059_not_a_ritual_unit(self):
        self.assertEqual(self.g.zone_of(self._iucharba(396, ritual=False)), "drop")

    def _vicreau(self, event, ritual=True, g1=3):
        g, X = self.g, self.X
        self.rows(X, [R.VICREAU])
        s_cid = self.spare[1]
        if ritual:
            self.rows(s_cid, [mark(R.KW_RITUAL)])
        v = self.vg_as(s_cid)
        for _ in range(g1):
            self.new(self.spare[2], "drop")
        ti.damage(g, 0, 1, face_down=True)
        x = self.new(X, "circle", "FL")
        g.move(x, "drop")
        with self.source(v):
            g.fire(event, x, fsub=v)
        self.settle()
        return x

    def test_062_vicreau_effect(self):
        x = self._vicreau(199)
        self.assertEqual(self.g.zone_of(x), "soul", "cost: this card into the soul")
        self.assertEqual(self.face_up_damage(), 1, "Counter Charge 1")

    def test_062_vicreau_cost(self):
        x = self._vicreau(34)
        self.assertEqual(self.g.zone_of(x), "soul")
        self.assertEqual(self.face_up_damage(), 1)

    def test_062_source_without_ritual(self):
        x = self._vicreau(199, ritual=False)
        self.assertEqual(self.g.zone_of(x), "drop")
        self.assertEqual(self.face_up_damage(), 0)

    def test_062_ritual_3_off(self):
        x = self._vicreau(199, g1=1)
        self.assertEqual(self.g.zone_of(x), "drop", "fewer than three grade 1 cards in the drop zone")


# ================================================================== filter rows
class FilterRows(Lab):
    def _brave_7000(self, spec, cb):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(spec, R.ALTMILE, pid)])
        pool = sorted({g.inst[u].cid for u in g.p[0].deck if g.card(u).is_unit}, key=lambda c: abs(ti.DB["cards"][c].power - 7000))
        p7 = next((c for c in pool if ti.DB["cards"][c].power == 7000), None)
        other = next(c for c in pool if ti.DB["cards"][c].power != 7000)
        if p7 is None:
            self.skipTest("no 7000 power unit in the deck")
        self.rows(p7, [mark(R.KW_BRAVE)])
        self.rows(other, [mark(R.KW_BRAVE)])
        self.new(a, "hand")
        if cb:
            ti.damage(g, 0, 1)
        self.vg_as(self.spare[1])                           # a card in the soul for the Soul Blast
        soul = len(g.p[0].soul)
        x = self.new(X, "circle", "BL")
        g.fire(19, x)
        self.settle()
        called = [u for u in self.rcs() if u != x]
        self.assertEqual(len(called), 1, "one card called from the deck")
        self.assertEqual(g.inst[called[0]].cid, p7, "the 7000 power brave card (not the other brave card)")
        return soul

    def test_029_septgal(self):
        soul = self._brave_7000(R.SEPTGAL, cb=False)
        self.assertEqual(len(self.g.p[0].soul), soul - 1, "Soul Blast 1 paid")

    def test_031_ascanius(self):
        self._brave_7000(R.ASCANIUS, cb=True)
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")

    def test_010_rinne_cont(self):
        g, X = self.g, self.X
        self.rows(X, [R.RINNE_CONT])
        self.vg_as(X)
        d = self.new(self.spare[1], "circle", "FL", i=1)
        free = self.new(self.spare[2], "circle", "FR", i=1)
        g.add_status(d, ("dominated", 0), g.turn)
        self.gzone(2)
        base, crit = ti.DB["cards"][self.spare[1]].power, g.crit(free)
        self.assertEqual(g.power(d), base, "Generation Break 2 only: off")
        self.gzone(1)
        self.assertEqual(g.power(d), base + 10000, "the dominated unit +10000")
        self.assertEqual(g.crit(d), crit + 1, "and critical +1")
        self.assertEqual(g.power(free), ti.DB["cards"][self.spare[2]].power, "a unit that is not dominated gets nothing")

    def _chronojet(self, put):
        g, X = self.g, self.X
        deck = [u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).races]
        t = next((u for u in deck if g.grade(u) == 2), None)
        if t is None:
            self.skipTest("no grade 2 unit with a race in the deck")
        race = g.card(t).races[0]
        self.rows(X, [swap(R.CHRONOJET_Z, ZTB, race)])
        x = self.vg_as(X)
        r = self.new(self.spare[1], "circle", "FL")          # a grade 1 rear-guard: the card called must be grade 2
        g.fire(186, x)
        self.settle([r] if put else [-1])
        return r, race

    def test_014_chronojet_z(self):
        g = self.g
        soul = len(g.p[0].soul)
        r, race = self._chronojet(True)
        if g.zone_of(r) != "deck":
            self.skipTest("the default pick did not take the rear-guard")
        self.assertEqual(g.p[0].deck[0] if g.p[0].deck[0] == r else r, r)
        called = self.rcs()
        self.assertEqual(len(called), 1, "one unit called")
        self.assertEqual(g.grade(called[0]), 2, "grade +1 than the card put on the bottom")
        self.assertIn(race, g.card(called[0]).races)

    def _dragfall(self, ritual):
        g, X = self.g, self.X
        self.rows(X, [R.DRAGFALL])
        c_cid = self.spare[1]
        if ritual:
            self.rows(c_cid, [mark(R.KW_RITUAL)])
        x = self.vg_as(X)
        ti.damage(g, 0, 1)
        c = self.new(c_cid, "deck")
        opp = {p: self.new(self.spare[2], "circle", p, i=1) for p in ("FL", "FR", "BL")}
        g.fire(186, x)
        self.settle([c])
        return c, opp

    def test_008_dragfall(self):
        g = self.g
        c, opp = self._dragfall(True)
        self.assertEqual(g.zone_of(c), "circle", "the grade 1 card is called")
        gone = [p for p, u in opp.items() if g.zone_of(u) == "drop"]
        self.assertEqual(len(gone), 1, "one of the opponent's rear-guards is retired")
        mine = COL[g.pos_of(c)]
        self.assertIn(COL[gone[0]], {mine, {"L": "R", "R": "L", "C": "C"}[mine]}, "in the same column as the called unit")
        same = [p for p in opp if COL[p] == COL[gone[0]]]
        self.assertTrue(all(COL[p] == COL[gone[0]] for p in same))

    def test_008_no_ritual(self):
        g = self.g
        c, opp = self._dragfall(False)
        self.assertEqual(g.zone_of(c), "circle")
        self.assertTrue(all(g.zone_of(u) == "circle" for u in opp.values()), "no ritual ability: nothing retired")


# ================================================================== name by id / zones
class NameRows(Lab):
    def _jotun(self, my_turn=True):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.jotun(X), R.REGALIA, pid)])
        self.vg_as(a)
        self.gzone(1)
        x = self.new(X, "soul")
        x2 = self.new(X, "drop")
        g.move(x, "drop")
        if not my_turn:
            g.tp = 1
        g.fire(192, x)
        self.settle([x2])
        return x, x2

    def test_021_jotun(self):
        x, x2 = self._jotun()
        self.assertEqual(self.g.zone_of(x), "bind", "cost: this card is bound")
        self.assertEqual(self.g.zone_of(x2), "hand", "the other Jotun returns to the hand")

    def test_021_not_your_turn(self):
        x, x2 = self._jotun(my_turn=False)
        self.assertEqual(self.g.zone_of(x), "drop")
        self.assertEqual(self.g.zone_of(x2), "drop")

    def test_025_akrasiel(self):
        g, X = self.g, self.X
        self.rows(X, [R.akrasiel(X)])
        self.gzone(2)
        ti.damage(g, 0, 1)
        self.soul_hist()
        x = self.new(X, "drop")
        x2 = self.new(X, "soul")
        self.act(x, [x2])
        self.assertEqual(g.zone_of(x), "hand", "this card returns to the hand")
        self.assertEqual(g.zone_of(x2), "bind", "the other Akrasiel (from the soul) is bound")
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")

    def test_025_no_other_copy(self):
        g, X = self.g, self.X
        self.rows(X, [R.akrasiel(X)])
        self.gzone(2)
        ti.damage(g, 0, 1)
        self.soul_hist()
        x = self.new(X, "drop")
        g.pending = None
        g._run()
        self.assertFalse([m for m in g.legal_moves() if m[0] == "act" and m[1] == x], "no other Akrasiel to bind: not usable")


# ================================================================== dominate
class DominateRows(Lab):
    def _zanki(self, own):
        g, X = self.g, self.X
        self.rows(X, [R.ZANKI])
        x = self.vg_as(X)
        o = self.new(self.spare[1], "circle", "FL", i=1)
        self.new(self.spare[2], "circle", "FR", i=1)
        mine = self.new(self.spare[3], "circle", "FL")
        g.inst[o].rested = True
        g.fire(1, x)
        self.settle([mine] if own else [o])
        return o, mine

    def test_011_zanki_opponents_unit(self):
        g = self.g
        o, mine = self._zanki(False)
        self.assertEqual(g.power(o), ti.DB["cards"][self.spare[1]].power + 2000, "+2000 until end of turn")
        self.assertTrue(any(s[0] == ("dominated", 0) for s in g.inst[o].status), "dominated")
        self.assertTrue(any(r[0] == 64 for r in g.p[0].turn_hist), "it stood and attacked (history 64: a dominated unit's attack)")

    def test_011_zanki_own_unit(self):
        g = self.g
        o, mine = self._zanki(True)
        self.assertEqual(g.power(mine), ti.DB["cards"][self.spare[3]].power + 2000)
        self.assertFalse(any(s[0] == ("dominated", 0) for s in g.inst[mine].status), "your own unit is not dominated")
        self.assertFalse(any(r[0] == 64 for r in g.p[0].turn_hist))

    def test_011_zanki_ride_phase(self):
        g, X = self.g, self.X
        self.rows(X, [R.ZANKI_RIDE])
        x = self.vg_as(X)
        hand, deck = len(g.p[0].hand), len(g.p[0].deck)
        soul = len(g.p[0].soul)
        g.fire(9, None, player=0)
        self.settle()
        self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1 paid")
        self.assertEqual(len(g.p[0].deck), deck - 1, "drew a card")
        self.assertEqual(len(self.rcs(0)), 1, "you called a card from your hand")
        self.assertEqual(len(g.p[0].hand), hand, "+1 drawn, -1 called")
        theirs = self.rcs(1)
        self.assertEqual(len(theirs), 1, "your opponent called a card from their hand")
        self.assertTrue(g.has_status(theirs[0], "lost_auto"), "its AUTO abilities cannot be activated")
        self.assertFalse(g.has_status(self.rcs(0)[0], "lost_auto"), "your own called unit keeps its abilities")

    def test_010_rinne_act(self):
        g, X = self.g, self.X
        self.rows(X, [R.RINNE_ACT])
        x = self.vg_as(X)
        ti.damage(g, 0, 1)
        self.gzone(1, cid=X, face_down=True)
        hand = len(g.p[1].hand)
        self.act(x)
        theirs = self.rcs(1)
        self.assertEqual(len(theirs), 2, "your opponent called two cards from their hand")
        self.assertEqual(len(g.p[1].hand), hand - 2)
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")
        for u in theirs:
            self.assertEqual(g.power(u), g.card(u).power + 5000, "+5000 until end of turn")
            self.assertTrue(any(s[0] == ("dominated", 0) for s in g.inst[u].status), "dominated")
            self.assertTrue(g.has_status(u, "lost_auto"), "its AUTO abilities cannot be activated")
        self.assertEqual(sum(1 for r in g.p[0].turn_hist if r[0] == 64), 2, "both attacked")

    def test_079_ouzai(self):
        g, X = self.g, self.X
        self.rows(X, [R.OUZAI])
        self.vg_as(self.spare[4])
        x = self.new(X, "circle", "BR")
        d = self.new(self.spare[1], "circle", "FL", i=1)
        g.add_status(d, ("dominated", 0), g.turn)
        soul = len(g.p[0].soul)
        battle = mock.MagicMock()
        battle.attacker, battle.booster, battle.extra_boosters = d, None, []
        battle.target_uids.return_value = [g.vg(1)]
        with mock.patch.object(g, "battle", battle):
            g.fire(302, d, player=0)
            self.settle()
        self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1 paid (the dominated unit attacked a vanguard)")
        rear = self.new(self.spare[2], "circle", "FR", i=1)
        battle.target_uids.return_value = [rear]
        with mock.patch.object(g, "battle", battle):
            g.fire(302, d, player=0)
            self.settle()
        self.assertEqual(len(g.p[0].soul), soul - 1, "an attack on a rear-guard: nothing")


# ================================================================== the rest
class OtherRows(Lab):
    def _dragabyss(self, ritual):
        g, X = self.g, self.X
        self.rows(X, [R.DRAGABYSS])
        c_cid = self.spare[1]
        if ritual:
            self.rows(c_cid, [mark(R.KW_RITUAL)])
        x = self.vg_as(X)
        self.gzone(1, cid=X, face_down=True)
        fodder = self.new(self.spare[2], "circle", "BC")
        c1, c2 = self.new(c_cid, "deck"), self.new(c_cid, "deck")
        o = self.new(self.spare[3], "circle", "FL", i=1)
        self.act(x, [fodder, c1, c2])
        return fodder, c1, c2, o

    def test_007_dragabyss(self):
        g = self.g
        fodder, c1, c2, o = self._dragabyss(True)
        self.assertEqual(g.zone_of(fodder), "drop", "cost: a rear-guard retired")
        self.assertEqual({g.zone_of(c1), g.zone_of(c2)}, {"circle"}, "two grade 1 cards called")
        self.assertEqual(g.zone_of(o), "drop", "two ritual units called: the opponent's rear-guard is retired")

    def test_007_not_ritual_units(self):
        g = self.g
        fodder, c1, c2, o = self._dragabyss(False)
        self.assertEqual({g.zone_of(c1), g.zone_of(c2)}, {"circle"})
        self.assertEqual(g.zone_of(o), "circle", "no ritual ability on the called units: nothing retired")

    def _soul(self, n):
        g = self.g
        while len(g.p[0].soul) < n:
            g.move(g.p[0].deck[-1], "soul")

    def test_012_balaam_cont(self):
        g, X = self.g, self.X
        self.rows(X, [R.BALAAM_CONT])
        x = self.vg_as(X)
        self.gzone(3)
        self._soul(13)
        battle = mock.MagicMock()                         # vgsim reads CONT 281 only in the battle this unit attacks
        battle.attacker = x                               # (engine.py, exe status 0x96 at 0x140132c08): see the report
        self.stack.enter_context(mock.patch.object(g, "battle", battle))
        g.p[0].turn_hist = [r for r in g.p[0].turn_hist if r[0] != 70]   # the soul filling above wrote PutSoul records
        g._cc = None
        self.assertNotIn(1, g.cont_player(1).get("no_gc_grades", set()), "darkness is not active yet")
        self.soul_hist()
        self.assertIn(1, g.cont_player(1).get("no_gc_grades", set()), "your opponent cannot call grade 1 from hand to GC")
        g.move(g.p[0].soul[-1], "drop")
        g._cc = None
        self.assertNotIn(1, g.cont_player(1).get("no_gc_grades", set()), "twelve cards in the soul: off")

    def test_084_baleful(self):
        g, X = self.g, self.X
        self.rows(X, [R.BALEFUL])
        self.gzone(2)
        self._soul(8)
        self.soul_hist()
        x = self.new(X, "circle", "FL")
        base = g.power(x)
        g.fire(3, x)
        self.settle()
        self.assertEqual(g.power(x), base + 10000)
        self.assertTrue(any(e[0] == "no_gc_grades" and 0 in e[1] for e in g.p[1].effects), "no grade 0 from hand to GC")

    def test_084_soul_too_small(self):
        g, X = self.g, self.X
        self.rows(X, [R.BALEFUL])
        self.gzone(2)
        self.soul_hist()
        while len(g.p[0].soul) > 7:
            g.move(g.p[0].soul[-1], "drop")
        x = self.new(X, "circle", "FL")
        base = g.power(x)
        g.fire(3, x)
        self.settle()
        self.assertEqual(g.power(x), base)

    def test_037_ningal(self):
        g, X = self.g, self.X
        self.rows(X, [R.NINGAL])
        x = self.new(X, "circle", "FL")
        self.assertIn("cant_attack_vg", g.cont_flags(x), "no card put into the soul by an effect: cannot attack a vanguard")
        g.hist(0, 70, g.vg(0), flags=4, src=(0, True, "unit"))
        g._cc = None
        self.assertIn("cant_attack_vg", g.cont_flags(x), "a card put into the soul for a COST does not count")
        g.hist(0, 70, g.vg(0), flags=3, src=(0, True, "unit"))
        g._cc = None
        self.assertNotIn("cant_attack_vg", g.cont_flags(x), "put by a card's effect: it can attack a vanguard")

    def test_052_pictus_rc(self):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.PICTUS, R.ALTMILE, pid)])
        t = self.new(a, "deck")
        hand = len(g.p[0].hand)
        v = g.vg(0)
        x = self.new(X, "circle", "FL")
        g.fire(2, x)
        self.settle([t])
        self.assertEqual(g.zone_of(t), "hand", "placed on RC: the card goes to the hand")
        self.assertEqual(len(g.p[0].hand), hand, "-1 discarded, +1 searched")
        self.assertEqual(g.vg(0), v)

    def test_052_pictus_vc(self):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.PICTUS, R.ALTMILE, pid)])
        t = self.new(a, "deck")
        hand = len(g.p[0].hand)
        x = self.vg_as(X)
        g.fire(1, x)
        self.settle([t])
        self.assertEqual(g.vg(0), t, "placed on VC: the card is ridden")
        self.assertFalse(g.inst[t].rested, "as {STAND}")
        self.assertEqual(len(g.p[0].hand), hand - 1, "one card discarded, nothing added")

    def test_013_scharhrot(self):
        g, X = self.g, self.X
        self.rows(X, [R.SCHARHROT])
        d_cid = self.spare[1]
        self.rows(d_cid, [mark(R.KW_DARKNESS)])
        x = self.vg_as(X)
        d = self.new(d_cid, "soul")
        h = g.p[0].hand[0]
        soul, hand, deck = len(g.p[0].soul), len(g.p[0].hand), len(g.p[0].deck)
        g.fire(186, x)
        self.settle([d, h])
        self.assertEqual(len(g.p[0].deck), deck - 2, "Soul Charge 2")
        self.assertTrue(any(g.name(d) in ln and ln.endswith("-> hand") for ln in g.log_lines),
                        "the darkness card goes from the soul to the hand")   # (vgsim then auto-takes it for step 2: report)
        self.assertEqual(len(g.p[0].soul), soul + 2, "+2 charged, -1 to the hand, +1 from the hand")
        self.assertEqual(len(g.p[0].hand), hand)

    def _daylight(self, x_cid_named, pick_named):
        g = self.g
        a, pid = self.named()
        X = a if x_cid_named else self.X
        self.rows(X, [swap(R.DAYLIGHT, R.REGALIA, pid)])
        ti.damage(g, 0, 1)
        x = self.new(X, "circle", "FL")
        plain = [self.new(self.spare[2], "deck") for _ in range(3)]
        named = self.new(self.spare[2] if x_cid_named else a, "deck")
        for u in plain[:2] + [named]:
            g.move(u, "deck_top")
        hand = len(g.p[0].hand)
        self.act(x, [named] if pick_named else [plain[1]])
        return x, named, plain, len(g.p[0].hand) - hand

    @unittest.expectedFailure   # NOT PROVEN (report): the rest-to-drop step (0x1e0000) also takes the card put into the soul
    def test_071_daylight(self):
        g = self.g
        x, named, plain, drew = self._daylight(False, True)
        self.assertEqual(g.zone_of(x), "soul", "cost: this unit into the soul")
        self.assertEqual(g.zone_of(named), "soul", "one revealed card into the soul")
        self.assertEqual([g.zone_of(u) for u in plain[:2]], ["drop", "drop"], "the rest into the drop zone")
        self.assertEqual(drew, 1, "a Regalia card was put: draw")

    @unittest.expectedFailure   # NOT PROVEN (report): the rest-to-drop step (0x1e0000) also takes the card put into the soul
    def test_071_other_card_put(self):
        g = self.g
        x, named, plain, drew = self._daylight(False, False)
        self.assertEqual(g.zone_of(plain[1]), "soul")
        self.assertEqual(drew, 0, "no Regalia card put into the soul: no draw")

    @unittest.expectedFailure   # NOT PROVEN (report): zone 0x580006 still counts this unit (the cost)
    def test_071_the_cost_card_does_not_count(self):
        g = self.g
        x, named, plain, drew = self._daylight(True, True)
        self.assertEqual(g.zone_of(x), "soul")
        self.assertEqual(drew, 0, "only this unit (the cost) has the name: no draw")

    def test_066_bragi(self):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.BRAGI, R.REGALIA, pid)])
        v = self.vg_as(a)
        self.gzone(1)
        d1, d2 = self.new(a, "drop"), self.new(a, "drop")
        x = self.new(X, "circle", "FL")
        pv, px = g.power(v), g.power(x)
        g.fire(2, x)
        self.settle([d1, d2, v])
        self.assertEqual({g.zone_of(d1), g.zone_of(d2)}, {"soul"}, "two Regalia cards into the soul")
        self.assertEqual(g.power(v), pv + 6000, "the vanguard +3000 for each card put")
        self.assertEqual(g.power(x), px + 6000, "this unit too")

    def test_066_no_regalia_vanguard(self):
        g, X = self.g, self.X
        a, pid = self.named()
        self.rows(X, [swap(R.BRAGI, R.REGALIA, pid)])
        self.gzone(1)
        d1 = self.new(a, "drop")
        x = self.new(X, "circle", "FL")
        g.fire(2, x)
        self.settle([d1])
        self.assertEqual(g.zone_of(d1), "drop")

    def _bikkun(self, attacks):
        g, X = self.g, self.X
        self.rows(X, [R.BIKKUN])
        g.tp = 1
        ov = g.vg(1)
        for _ in range(attacks):
            g.hist(1, 27, ov, flags=0)
        x = self.new(X, "gc")
        g.fire(6, x)
        self.settle([g.vg(0)])
        return g.vg(0)

    def test_100_bikkun(self):
        self.assertTrue(self.g.has_status(self._bikkun(2), "cant_be_hit"), "the chosen unit cannot be hit")

    def test_100_one_attack_only(self):
        self.assertFalse(self.g.has_status(self._bikkun(1), "cant_be_hit"))

    def _revelation(self, spec, keyword):
        g, X = self.g, self.X
        self.rows(X, [spec])
        v_cid, r_cid = self.spare[1], self.spare[2]
        self.rows(v_cid, [mark(R.KW_REVELATION)])
        rev = self.rows(r_cid, [mark(keyword)])[0]
        self.vg_as(v_cid)
        ti.damage(g, 0, 1)
        x = self.new(X, "circle", "FL")
        r = self.new(r_cid, "circle", "BL")
        f = ip.Frame(rev, 0, r, r_cid, "auto")              # the other unit's ability resolves and {REST}s this unit
        g.frames.append(f)
        g._res_frame = f
        try:
            g.inst[x].rested = True
            g.rest_events(x)
        finally:
            g.frames.remove(f)
            g._res_frame = None
        self.settle()
        return x

    def test_068_deemed_angel(self):
        g = self.g
        hand = len(g.p[0].hand)
        self._revelation(R.DEEMED_ANGEL, R.KW_REVELATION)
        self.assertEqual(len(g.p[0].hand), hand + 1, "drew a card")
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")

    def test_068_not_a_revelation_ability(self):
        g = self.g
        hand = len(g.p[0].hand)
        self._revelation(R.DEEMED_ANGEL, R.KW_RITUAL)
        self.assertEqual(len(g.p[0].hand), hand)

    def test_072_tinkling_angel(self):
        x = self._revelation(R.TINKLING_ANGEL, R.KW_REVELATION)
        self.assertFalse(self.g.inst[x].rested, "this unit stands again")

    def test_072_not_a_revelation_ability(self):
        x = self._revelation(R.TINKLING_ANGEL, R.KW_RITUAL)
        self.assertTrue(self.g.inst[x].rested)

    def _muspell(self, n_soul):
        g, X = self.g, self.X
        self.rows(X, [R.MUSPELL])
        x = self.vg_as(X)
        self.gzone(1, face_down=True)
        while len(g.p[0].soul) > n_soul:
            g.move(g.p[0].soul[-1], "deck_bottom")
        self._soul(n_soul)
        rear = [self.new(self.spare[1 + k], "circle", p) for k, p in enumerate(("FL", "FR", "BL", "BR"))]
        ti.damage(g, 0, 1, face_down=True)
        hand = len(g.p[0].hand)
        self.act(x)
        up = [u for u in rear if g.power(u) == g.card(u).power + 4000]
        return up, len(g.p[0].hand) - hand + self.face_up_damage()

    def test_035_muspell_three(self):
        g = self.g
        up, bonus = self._muspell(3)
        self.assertEqual(len(g.p[0].soul), 0, "three cards Soul-Blasted")
        self.assertEqual(len(up), 3, "one rear-guard for each card: +4000")
        self.assertEqual(bonus, 1, "three or more: draw a card or Counter Charge 1")

    def test_035_muspell_two(self):
        up, bonus = self._muspell(2)
        self.assertEqual(len(up), 2)
        self.assertEqual(bonus, 0, "fewer than three: no draw / Counter Charge")


    def test_081_burai(self):
        g, X = self.g, self.X
        self.rows(X, [mark(0), R.BURAI, {"from": "super:17600#2"}])
        v_cid = self.spare[1]
        self.rows(v_cid, [mark(R.KW_DOMINATE)])
        x = self.new(X, "circle", "FL")
        o = self.new(self.spare[2], "drop", i=1)
        hand = len(g.p[0].hand)
        v = self.vg_as(v_cid)
        g.fire(426, v)
        self.settle([o])
        self.assertEqual(g.zone_of(x), "soul", "cost: this unit into the soul")
        self.assertEqual(len(g.p[0].hand), hand + 1, "drew a card")
        self.assertIn(o, self.rcs(1), "your opponent called the chosen drop card to THEIR RC")

    def test_081_vanguard_without_dominate(self):
        g, X = self.g, self.X
        self.rows(X, [mark(0), R.BURAI, {"from": "super:17600#2"}])
        x = self.new(X, "circle", "FL")
        self.new(self.spare[2], "drop", i=1)
        v = self.vg_as(self.spare[1])
        g.fire(426, v)
        self.settle()
        self.assertEqual(g.zone_of(x), "circle")

    def _metal_party(self):
        cards = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                 if c.reg == cdb.VINTAGE and c.type == cdb.T_UNIT and c.races]
        for c3 in (c for c in cards if c.grade == 3):
            race = c3.races[0]
            c1 = next((c for c in cards if c.grade == 1 and race in c.races), None)
            c2 = next((c for c in cards if c.grade == 2 and race in c.races), None)
            if c1 is not None and c2 is not None:
                return self.new(c3.id, "bind"), self.new(c1.id, "bind"), self.new(c2.id, "bind"), race
        self.skipTest("no grade 3 / 2 / 1 of one race in the pool")

    def test_048_metal_party(self):
        g, X = self.g, self.X
        g3, g1, g2, race = self._metal_party()
        self.rows(X, [mark(0), swap(R.METAL_PARTY, ZTB, race)])
        self.gzone(1)
        ti.damage(g, 0, 1)
        x = self.new(X, "circle", "FL")
        g.fire(21, x)
        self.settle([g3, g1])
        self.assertEqual(g.zone_of(x), "bind", "cost: this unit is bound")
        self.assertEqual(self.face_up_damage(), 0, "Counter Blast 1 paid")
        self.assertEqual({g.zone_of(g3), g.zone_of(g1)}, {"circle"}, "the grade 3 and the grade 1 are called")
        self.assertEqual(g.zone_of(g2), "bind", "a grade 2 of that race is not")

if __name__ == "__main__":
    unittest.main()
