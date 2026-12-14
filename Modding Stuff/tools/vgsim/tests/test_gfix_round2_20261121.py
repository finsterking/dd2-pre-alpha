"""gfix ROUND 2 (gfix-engine-2, 2026-11-21; G test engine gc1.c / tleap.c, DD2_G_TEST), mirrored in vgsim:
conditions 1085 / 1086 / 1087, number 956, zone lows 0x1A0-0x1A3 (+ 0x1A4), unlock result type 0x1E.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gfix_round2_20261121
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _unit(g, side, grade, zone="deck"):
    return next(u for u in getattr(g.p[side], zone) if g.card(u).is_unit and g.card(u).grade == grade)


class ResultCounts(unittest.TestCase):
    """1085 Unlock results (Flageolet), 1086 Discard results of both players (MiMi), 1087 same-grade mill (Slow Divider #2),
    number 956 = this ability's PutDrop results (Goauche)."""

    @ti.covers(("condition", 1085), ("condition", 1086), ("condition", 1087), ("number", 956))
    def test_counts(self):
        g = _game()
        a, b = _unit(g, 0, 1), _unit(g, 0, 2)
        f = ip.Frame(None, 0, None, g.inst[a].cid, 2)
        f.results = [(0x1E, a), (0x1E, b), (0x1E, a), (ip.RES_DISCARD, a), (4, a), (4, b)]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1085, "count": 3, "count_compare": 1}, 0))
            self.assertFalse(ip.condition(g, f, {"kind": 1085, "count": 4, "count_compare": 1}, 0))
            self.assertTrue(ip.condition(g, f, {"kind": 1086, "count": 2, "count_compare": 4}, 0))   # one discard < 2
            self.assertFalse(ip.condition(g, f, {"kind": 1087}, 0))      # grades 1 and 2
            self.assertEqual(ip.dyn_count(g, f, 956), 2)
            b1 = next(u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).grade == 1 and u != a)
            f.results = [(4, a), (4, b1)]
            self.assertTrue(ip.condition(g, f, {"kind": 1087}, 0))       # two grade 1 cards
            f.results = [(4, a)]
            self.assertFalse(ip.condition(g, f, {"kind": 1087}, 0))      # one card only
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertEqual(ip.dyn_count(g, f, 956), 956)

    def test_unlock_writes_1e(self):
        g = _game()
        u = _unit(g, 0, 1, "hand")
        g.move(u, "circle", "FL")
        g.lock(u, by=1)
        f = ip.Frame(None, 0, None, g.inst[u].cid, 2)
        f.sel = [[u]]
        g._res_frame = f
        ip.effect(g, f, {"action": 247, "target": 0x1B0000})   # action 247 unlocks the chosen card
        g._res_frame = None
        self.assertFalse(g.inst[u].locked)
        # behaviour, not source text (c3-builder-b 2026-11-26): ONE unlock stores 0x1E ONCE (g.unlock writes it; interp's
        # second append counted every unlock twice: per_x 249 / 1085)
        self.assertEqual(sum(1 for t_, x in f.results if t_ == 0x1E and x == u), 1)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1085, "count": 1, "count_compare": 1}, 0))


class TurnCounts(unittest.TestCase):
    """1088 cards put into YOUR damage zone this turn (Boxtreamer), 1089 / number 957 YOUR rear-guard attacks this turn
    (event 176; Thavas)."""

    @ti.covers(("condition", 1088), ("condition", 1089), ("number", 957))
    def test_turn_counts(self):
        g = _game()
        for _ in range(3):
            g.move(g.p[0].deck[-1], "damage")
        g.move(g.p[1].deck[-1], "damage")
        g.__dict__["rga_turn"] = {0: (g.turn, 2)}
        f = ip.Frame(None, 0, None, g.inst[g.p[0].hand[0]].cid, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1088, "count": 3, "count_compare": 1}, 0))
            f1 = ip.Frame(None, 1, None, f.cid, 2)
            self.assertFalse(ip.condition(g, f1, {"kind": 1088, "count": 2, "count_compare": 1}, 1))   # the opponent: one
            self.assertTrue(ip.condition(g, f, {"kind": 1089, "count": 2, "count_compare": 5}, 0))
            self.assertEqual(ip.dyn_count(g, f, 957), 2)
            g.turn += 1
            self.assertFalse(ip.condition(g, f, {"kind": 1088, "count": 1, "count_compare": 1}, 0))   # a new turn: zero
            self.assertEqual(ip.dyn_count(g, f, 957), 0)

    @ti.covers(("condition", 1092))
    def test_turn_attacks(self):
        g = _game()
        g.p[g.tp].battles = 4
        f = ip.Frame(None, 1 - g.tp, None, g.inst[g.p[0].hand[0]].cid, 2)   # the non-turn player's row reads the turn player
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1092, "count": 4, "count_compare": 1}, 1 - g.tp))
            self.assertFalse(ip.condition(g, f, {"kind": 1092, "count": 5, "count_compare": 1}, 1 - g.tp))

    def test_rg_attack_counted(self):
        with open(ip.__file__.replace("interp.py", "engine.py"), encoding="utf-8") as fh:
            src = fh.read()
        i = src.index('self.fire(176, attacker, player=i)')
        self.assertIn('"rga_turn"', src[i - 400:i])                # counted right where 176 fires


class CallsAndColumns(unittest.TestCase):
    """1090 this ability's Call results (Maread's critical, unrolled); zone low 0x1A4 the opponent's locked cards in this
    unit's column (Gemingar's 918 CONT)."""

    @ti.covers(("condition", 1090))
    def test_calls(self):
        g = _game()
        a, b = _unit(g, 0, 1), _unit(g, 0, 2)
        f = ip.Frame(None, 0, None, g.inst[a].cid, 2)
        f.results = [(ip.RES_CALL, a), (ip.RES_CALL, b), (4, a)]
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, {"kind": 1090, "count": 2, "count_compare": 1}, 0))
            self.assertFalse(ip.condition(g, f, {"kind": 1090, "count": 3, "count_compare": 1}, 0))

    @ti.covers(("condition", 1091))
    def test_slot_not_mine(self):
        g = _game()
        u = _unit(g, 0, 2)
        f = ip.Frame(None, 0, u, g.inst[u].cid, 2)
        c = {"kind": 1091, "count": 20}
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip.condition(g, f, c, 0, u))
            g.turn_slot_cards[(0, 20)] = (g.turn, (u,))
            self.assertFalse(ip.condition(g, f, c, 0, u))     # this card marked it this turn: its ACTs are lost
            g.turn_slot_cards[(0, 20)] = (g.turn - 1, (u,))
            self.assertTrue(ip.condition(g, f, c, 0, u))      # last turn's mark does not count

    def test_locked_column(self):
        g = _game()
        cid0 = g.inst[_unit(g, 0, 2)].cid
        cid1 = g.inst[_unit(g, 1, 2)].cid
        mine = ti.put(g, 0, cid0, "FL")                   # your front left = the opponent's front RIGHT column
        same = ti.put(g, 1, cid1, "FR")
        other = ti.put(g, 1, cid1, "FL")
        g.lock(same, 0)
        g.lock(other, 0)
        with mock.patch.object(ip, "g_test", return_value=True):
            got = ip.zone_cards(g, 0, 0x101A4, None, mine, {})
        self.assertEqual(got, [same])
        g.unlock(same)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.zone_cards(g, 0, 0x101A4, None, mine, {}), [])   # an unlocked unit does not count


class ChosenByOpponent962(unittest.TestCase):
    """Event 1962 (Marjukka): your card chosen by your opponent's card effect = the game's 359 for every chosen card,
    re-fired when the source is the other player's card."""

    @ti.covers(("event", 1962))
    def test_962_fire_site(self):
        self.assertIn(1962, ip.EVENTS)
        with open(ip.__file__, encoding="utf-8") as fh:
            src = fh.read()
        i = src.index("g.fire(1962, u, player=g.inst[u].owner)")
        block = src[i - 300:i]
        self.assertIn("g.inst[u].owner != f.owner", block)        # only the OTHER player's ability
        self.assertIn("g_test()", block)
        self.assertLess(src.index("g.fire(152, u, fsub=f.holder)"), i)   # in the chosen-cards loop (select_chosen_events)


class DogettsLegionCost(unittest.TestCase):
    """G-BT05/044 Dogetts (rough): while it is on any RC, a four-card deck-bottom cost (the Legion cost) takes grade 2+ only."""

    def test_dogetts(self):
        g = _game()
        for u in [x for x in g.p[0].deck if g.card(x).is_unit][:8]:
            g.move(u, "drop")
        f = ip.Frame(None, 0, None, g.inst[g.p[0].hand[0]].cid, 2)
        e = {"cost": 0x4000B, "zone": 0x60001}
        with mock.patch.object(ip, "g_test", return_value=True):
            base, n = ip.cost_cands(g, f, e)
            self.assertEqual(n, 4)
            self.assertTrue(any(g.grade(u) < 2 for u in base) and any(g.grade(u) >= 2 for u in base))
            rg = ti.put(g, 1, g.inst[_unit(g, 1, 2)].cid, "FL")
            if 22044 not in g.db:
                g.db[22044] = g.db[g.inst[rg].cid]
                self.addCleanup(g.db.pop, 22044, None)
            g.inst[rg].cid = 22044                           # a Dogetts on the opponent RC (all units)
            got, _n = ip.cost_cands(g, f, e)
            self.assertTrue(got and all(g.grade(u) >= 2 for u in got))
            self.assertEqual(ip.cost_cands(g, f, {"cost": 0x1000B, "zone": 0x60001})[0], base)   # not a 4-card cost


class GradeLows(unittest.TestCase):
    """0x1A0 your chosen grade - 1 (Split Pegasus), 0x1A1 the opponent's same grade as chosen (Slow Divider #1), 0x1A2 your
    same grade as the last card put into the drop (Raistutor), 0x1A3 the opponent's grade <= cards time leaped (Warp Drive)."""

    def test_chosen_and_drop(self):
        g = _game()
        g2 = _unit(g, 0, 2)
        f = ip.Frame(None, 0, None, g.inst[g2].cid, 2)
        f.sel[0] = [g2]
        with mock.patch.object(ip, "g_test", return_value=True):
            e9 = ip.zone_cards(g, 0, 0x501A0, f, None, {"grade_compare": 5})
            ea = ip.zone_cards(g, 0, 0x501A1, f, None, {"grade_compare": 5})
        self.assertTrue(e9 and all(g.inst[u].owner == 0 and g.grade(u) == 1 for u in e9))
        self.assertTrue(ea and all(g.inst[u].owner == 1 and g.grade(u) == 2 for u in ea))
        g3 = _unit(g, 0, 3)
        f.results = [(4, g3)]
        with mock.patch.object(ip, "g_test", return_value=True):
            eb = ip.zone_cards(g, 0, 0x501A2, f, None, {"grade_compare": 5})
        self.assertTrue(eb and all(g.inst[u].owner == 0 and g.grade(u) == 3 for u in eb))
        f.results = []
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.zone_cards(g, 0, 0x501A2, f, None, {"grade_compare": 5}), [])

    def test_time_leap_count(self):
        g = _game()
        h = _unit(g, 0, 3)
        f = ip.Frame(None, 0, h, g.inst[h].cid, 2)
        g.__dict__["tleap_last"] = (h, g.turn, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            ec = ip.zone_cards(g, 0, 0x501A3, f, h, {"grade_compare": 2})
        self.assertTrue(ec and all(g.inst[u].owner == 1 and g.grade(u) <= 2 for u in ec))
        self.assertTrue(any(g.grade(u) == 2 for u in ec))
        g.__dict__["tleap_last"] = (h, g.turn - 1, 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.zone_cards(g, 0, 0x501A3, f, h, {"grade_compare": 2}), [])


if __name__ == "__main__":
    unittest.main()
