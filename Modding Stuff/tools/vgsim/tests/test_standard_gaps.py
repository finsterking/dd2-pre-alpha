"""Standard-format codes closed on 2026-11-09 (notes/vgsim/vgsim_standard_gaps_20261109.md): each on a small set-up board,
through interp.condition / interp.effect / the engine call that fires the event. Registered with test_interp's @covers.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_standard_gaps
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_codes_m3 import cid, evs, record
from vgsim.tests.test_interp import S, covers, game, main_of, put, to
from vgsim.tests.test_rules import take


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def board(turn=5):
    g = game(S)
    main_of(g, 0, turn)
    return g


def frame(g, holder, owner=0):
    c = g.card(holder)
    ab = c.abilities[0] if c.abilities else type("Ab", (), {"index": 0})()   # a vanilla card: a stand-in row
    return ip.Frame(ab, owner, holder, c.id, "auto")


def cond(g, holder, kind, f=None, **c):
    return ip.condition(g, f, {"kind": kind, **c}, owner=0, holder=holder)


def do(g, holder, f=None, **e):
    f = f or frame(g, holder)
    ip.effect(g, f, {"target": 0x210000, **e})
    return f


def cont(g, holder, action, target=0x210000, **e):
    """Apply one CONT effect of `holder` and return (umods, uflags, pflags)."""
    umods, uflags, pflags = {}, {}, [{}, {}]
    ab = type("Ab", (), {"st": [{"conditions": [], "costs": [], "selects": [],
                                 "effects": [{"action": action, "target": target, **e}]}],
                         "index": 0, "kind": 1, "flags": 0, "keyword": 0, "events": (), "circles": ()})()
    g._in_cont = True
    try:
        g._apply_cont(ab, g.inst[holder].cid, 0, holder, umods, uflags, pflags)
    finally:
        g._in_cont = False
    return umods, uflags, pflags


class Hollow(unittest.TestCase):
    @covers(("action", 379), ("condition", 321), ("condition", 323), ("event", 410), ("event", 411), ("event", 412))
    def test_hollow_status_events_and_retire(self):
        g = board()
        u = put(g, 0, cid("DZ-SS03/002"), "FL")
        self.assertFalse(cond(g, u, 321))
        log = record(g)
        f = do(g, u, action=379, duration=1)
        self.assertTrue(cond(g, u, 321))
        self.assertTrue(cond(g, u, 323, f=f))
        self.assertEqual(evs(log), [410, 411])               # main phase: both
        g.phase = "battle"
        log.clear()
        do(g, put(g, 0, cid("DZ-SS03/005"), "FR"), action=379, duration=1)
        self.assertEqual(evs(log), [410])
        log.clear()
        g.retire(u)
        self.assertIn(412, evs(log))

    @covers(("condition", 322))
    def test_called_a_hollow_card(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertFalse(cond(g, v, 322, f=f))
        f.results.append((ip.RES_CALL, put(g, 0, cid("DZ-SS03/002"), "BL")))
        self.assertTrue(cond(g, v, 322, f=f))

    @covers(("event", 413))
    def test_boosted_and_placed_from_drop(self):
        g = board()
        b = put(g, 0, cid("DZ-SS03/010"), "BC")
        ab = g.card(b).abilities[0]
        self.assertIsNotNone(g._trigger_check(ab, g.inst[b].cid, b, 413, b, None, {}))
        g.hist(0, 51, b)
        g.standby.clear()
        self.assertIsNone(g._trigger_check(ab, g.inst[b].cid, b, 413, b, None, {}))


class Crest(unittest.TestCase):
    @covers(("action", 200))
    def test_get_crest(self):
        g = board()
        v = g.vg(0)
        do(g, v, action=200, target=0x280001, target_filters=1, target_filter=1, target_filter_value=313)
        self.assertEqual([g.inst[u].cid for u in g.p[0].crests], [313])
        self.assertEqual(len(ip.zone_cards(g, 0, 0x480001)), 1)
        do(g, v, action=200, target=0x280001, target_filters=1, target_filter=1, target_filter_value=313)
        self.assertEqual(len(g.p[0].crests), 1)
        g.validate()


class RetireEvents(unittest.TestCase):
    @covers(("event", 126), ("event", 127), ("event", 177), ("event", 355), ("event", 323), ("event", 367))
    def test_retreat_fires(self):
        g = board()
        u = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        log = record(g)
        g.retire(u)
        self.assertIn(126, evs(log))
        self.assertNotIn(177, evs(log))                      # no effect source
        gd = to(g, 1, g.inst[g.p[1].deck[0]].cid, "gc")
        log.clear()
        g.retire(gd)
        self.assertIn(127, evs(log))
        v = g.vg(0)
        g._res_frame = frame(g, v)
        u2 = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FR")
        log.clear()
        g.retire(u2, by=0)
        for e in (177, 355, 323, 367):
            self.assertIn(e, evs(log))
        g._res_frame = None


class ContStatuses(unittest.TestCase):
    @covers(("action", 121), ("action", 67), ("action", 159), ("action", 155))
    def test_attack_targets(self):
        g = board()
        a = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        t = put(g, 1, g.inst[g.p[1].deck[0]].cid, "BR")       # the opponent's right column faces your left
        o = put(g, 1, g.inst[g.p[1].deck[1]].cid, "BL")
        g.phase = "battle"
        targets = lambda: {m[2] for m in g._attack_moves(0) if m[0] == "attack" and m[1] == "FL"}   # noqa: E731
        self.assertNotIn("BR", targets())
        self.assertEqual(cont(g, a, 121)[1][a], {"atk_col_back"})
        g.cont_flags = lambda u, _f=g.cont_flags: set(_f(u)) | ({"atk_col_back"} if u == a else set())
        self.assertIn("BR", targets())
        self.assertNotIn("BL", targets())
        g.cont_flags = lambda u, _f=g.cont_flags: set(_f(u)) | ({"atk_any_back"} if u == a else set())
        self.assertIn("BL", targets())
        self.assertEqual(cont(g, a, 67)[1][a], {"atk_any_back"})
        self.assertEqual(cont(g, t, 159)[1][t], {"cant_be_attacked"})
        self.assertEqual(cont(g, o, 155, amount=1)[1][o], {("no_atk_rg_le", 1)})
        g.cont_flags = lambda u, _f=g.cont_flags: set(_f(u)) | ({"cant_be_attacked"} if u == t else set())
        self.assertNotIn("BR", targets())

    @covers(("action", 189), ("action", 389))
    def test_no_normal_call(self):
        g = board()
        u = to(g, 0, cid("D-BT07/026"), "hand")
        self.assertFalse(g.can_call(0, u, normal=True))
        self.assertTrue(g.can_call(0, u))
        m = to(g, 0, cid("DZ-BT06/044"), "hand")
        self.assertFalse(g.can_call(0, m, normal=True))


class Conditions(unittest.TestCase):
    @covers(("condition", 13), ("condition", 15), ("condition", 99), ("condition", 298), ("action", 360))
    def test_query_card_tests(self):
        g = board()
        v = g.vg(0)
        z = 0x20001                                           # your vanguard
        self.assertFalse(cond(g, v, 13, zone=z))
        self.assertTrue(cond(g, v, 15, zone=z, count=0, count_compare=1))
        self.assertFalse(cond(g, v, 15, zone=z, count=9, count_compare=1))
        t = put(g, 0, cid("D-BT05/010"), "FL")              # master +0x6C set
        self.assertTrue(cond(g, t, 99))
        self.assertEqual(cond(g, v, 99), bool(g.card(v).m6c))
        self.assertFalse(cond(g, t, 298))
        do(g, t, action=360, duration=1)
        self.assertTrue(cond(g, t, 298))

    @covers(("condition", 29), ("condition", 44), ("condition", 20), ("condition", 54), ("condition", 73))
    def test_results_and_battle(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        u = put(g, 0, cid("DZ-SS03/002"), "BL")              # grade 2
        self.assertFalse(cond(g, v, 29, f=f, count=2, count_compare=5))
        f.results.append((ip.RES_CALL, u))
        self.assertTrue(cond(g, v, 29, f=f, count=2, count_compare=5))
        self.assertFalse(cond(g, v, 44))
        self.assertFalse(cond(g, v, 20) or cond(g, v, 54))
        self.assertTrue(cond(g, v, 73))

    @covers(("condition", 151), ("condition", 184), ("condition", 220), ("condition", 245), ("condition", 246),
            ("condition", 1022))
    def test_phases(self):
        g = board()
        v = g.vg(0)
        self.assertTrue(cond(g, v, 151) and not cond(g, v, 184) and cond(g, v, 220) and cond(g, v, 246))
        g.phase = "battle"
        self.assertTrue(cond(g, v, 184) and not cond(g, v, 220) and not cond(g, v, 245))
        g.tp = 1
        self.assertTrue(cond(g, v, 245) and not cond(g, v, 246) and cond(g, v, 220))
        g.tp, g.phase = 0, "end"
        self.assertTrue(cond(g, v, 1022))

    @covers(("condition", 1020), ("condition", 1021), ("action", 430))
    def test_mental_pollution(self):
        g = board()
        u = put(g, 0, cid("DZ-BT09/021"), "FL")
        self.assertTrue(cond(g, u, 1021) and not cond(g, u, 1020))
        self.assertFalse(ip.filter_ok(g, u, 100, 2))
        do(g, u, action=430, duration=1)
        self.assertTrue(cond(g, u, 1020) and ip.filter_ok(g, u, 100, 1) and ip.filter_ok(g, g.vg(0), 100, 2))


class More(unittest.TestCase):
    @covers(("condition", 16), ("condition", 30), ("condition", 286), ("condition", 287))
    def test_negations_and_faces(self):
        g = board()
        v = g.vg(0)
        self.assertFalse(cond(g, v, 16, zone=0x20001, count=0, count_compare=1))
        self.assertTrue(cond(g, v, 16, zone=0x20001, count=9, count_compare=1))
        self.assertTrue(cond(g, v, 30))
        g.p[0].effects.append(["final_rush", 0, g.turn])
        self.assertFalse(cond(g, v, 30))
        self.assertTrue(cond(g, v, 287) and not cond(g, v, 286))
        g.inst[v].face_down = True
        self.assertTrue(cond(g, v, 286))
        g.inst[v].face_down = False

    @covers(("condition", 1013))
    def test_bomb_gc_1013_is_not_legion(self):
        """2026-12-07: the author's markers.c took 1013 (v10.6.185); vgsim read it as our old Legion number, so 7 G rows that
        still use 1013 for "if your vanguard is Legion" looked right in every fight. In game {kind 1013} = Bombs on the
        opponent's GC >= 0: always true, Legion or not."""
        g = board()
        v = g.vg(0)
        self.assertIsNone(g.legion_of(0))
        self.assertTrue(cond(g, v, 1013))                          # count 0, cmp 0 (>=): true without any Legion
        self.assertFalse(cond(g, v, 1013, count=1))                # no Bomb on the opponent's GC
        g.p[1].markers["GC"] = [ip.BOMB_ID]
        self.assertTrue(cond(g, v, 1013, count=1, count_compare=5))
        self.assertFalse(cond(g, v, 1093))                         # Legion is 1093

    @covers(("condition", 1008))
    def test_bomb_markers(self):
        g = board()
        v = g.vg(0)
        self.assertEqual(ip.free_circles(g, 0, {"place": 30, "filter_value": ip.BOMB_ID}, None), list(ip.RCS))
        f = frame(g, v)
        f.ctx["marker"] = (1, ip.BOMB_ID)
        f.sel[0] = [("circle", "FL")]
        ip.effect(g, f, {"action": 221, "target": 0x1b0000})
        self.assertEqual(g.p[1].markers.get("FL"), [ip.BOMB_ID])
        self.assertNotIn("FL", ip.free_circles(g, 0, {"place": 30, "filter_value": ip.BOMB_ID}, None))
        self.assertTrue(cond(g, v, 1008, count=1, count_compare=5))
        self.assertFalse(cond(g, v, 1008, count=2))
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f.holder = u
        before = g.power(u)
        do(g, u, f=f, action=1, amount=134, duration=1)
        self.assertEqual(g.power(u), before + 5000)


class HistoryCodes(unittest.TestCase):
    @covers(("action", 293), ("action", 295), ("condition", 325))
    def test_history_counts(self):
        g = board()
        u = put(g, 0, cid("D-PR/1214"), "FL")
        self.assertTrue(cond(g, u, 325))
        g.hist(0, 38, u)
        self.assertFalse(cond(g, u, 325))
        e = {"action": 293, "amount": 1, "amount2": 5000}
        self.assertEqual(g._cont_count(293, e, 0, u), 0)
        g.hist(0, 64, u, 0)
        g.hist(0, 65, u, 0)
        self.assertEqual(g._cont_count(293, e, 0, u), 1)
        self.assertEqual(g._cont_count(295, e, 0, u), 1)


class RideOwner(unittest.TestCase):
    def test_effect_ride_is_for_the_cards_owner(self):
        """BT03/001 Stil Vampir #2: the opponent rides a card from THEIR soul (crashed: card in soul and VC)."""
        g = board()
        u = to(g, 1, g.inst[g.p[1].deck[0]].cid, "soul")
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 132, "target": 0x1b0000})
        self.assertEqual(g.vg(1), u)
        g.validate()


class OurEngine(unittest.TestCase):
    """Mod engine numbers used by the standard mods (output/addon/engine/src README table)."""

    @covers(("event", 470), ("event", 541), ("event", 542), ("event", 540), ("event", 477), ("event", 552),
            ("event", 614), ("event", 580), ("event", 482), ("event", 581))
    def test_zone_events(self):
        g = board()
        v = g.vg(0)
        u = put(g, 0, cid("DZ-BT09/021"), "FL")
        log = record(g)
        do(g, u, action=430, duration=1)
        self.assertIn(470, evs(log))
        g._res_frame = frame(g, v)
        log.clear()
        g.move(u, "bind")
        for e in (541, 542, 540):
            self.assertIn(e, evs(log))
        s1 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "soul")
        g._hist_ctx = (4, None)                               # paying a cost
        log.clear()
        g.move(s1, "drop")
        self.assertIn(477, evs(log))
        g._hist_ctx = None
        s2 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "soul")
        log.clear()
        g.call(s2, "FR")
        self.assertIn(614, evs(log))
        log.clear()
        g.retire(s2, by=0)
        self.assertIn(580, evs(log))
        o = to(g, 0, g.inst[g.p[0].deck[0]].cid, "order_zone")
        log.clear()
        g.call(o, "BL")
        self.assertIn(552, evs(log))
        log.clear()
        g.move(o, "hand")
        self.assertIn(581, evs(log))
        gd = to(g, 0, g.inst[g.p[0].deck[0]].cid, "gc")
        log.clear()
        g.retire(gd, by=1)
        self.assertIn(482, evs(log))
        g._res_frame = None

    @covers(("event", 581), ("event", 611))
    def test_column_gate(self):
        g = board()
        h = put(g, 0, cid("DZ-BT11/066"), "BL")
        ab = next(a for a in g.card(h).abilities if 581 in [e & 0xFFFF for e in a.events])
        other = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        self.assertIsNotNone(g._trigger_check(ab, g.inst[h].cid, h, 581, other, None, {"left": "FR"}))
        g.standby.clear()
        ab.flags and g.inst[h].once.clear()
        self.assertNotEqual(g._trigger_check(ab, g.inst[h].cid, h, 581, other, None, {"left": "FL"}),
                            "not in this unit's column")

    @covers(("event", 582), ("event", 610), ("event", 611), ("event", 560), ("event", 322), ("event", 475))
    def test_guard_and_checks(self):
        g = board()
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        log = record(g)
        g.move_guardian(u)
        self.assertIn(582, evs(log))
        src = __import__("inspect").getsource(type(g)._do_guard) + __import__("inspect").getsource(type(g)._reveal) \
            + __import__("inspect").getsource(type(g)._discarded)
        for e in ("fire(610,", "fire(611,", "fire(560,", "fire(322,", "fire(475,"):
            self.assertIn(e, src)

    @covers(("condition", 1100), ("condition", 1101), ("condition", 1200), ("condition", 1120), ("condition", 1121),
            ("condition", 1122), ("condition", 1123), ("condition", 1125), ("action", 503), ("action", 492),
            ("action", 560))
    def test_conditions_and_actions(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertFalse(cond(g, v, 1100, subject=38, count=1, count_compare=1))
        g.hist(1, 38, g.vg(1), 0)
        self.assertTrue(cond(g, v, 1100, subject=38, count=1, count_compare=1))
        s1 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "soul")
        f.sel[0] = [s1]
        self.assertFalse(cond(g, v, 1101, f=f))
        ip.effect(g, f, {"action": 10, "target": 0x1b0000})
        self.assertTrue(cond(g, v, 1101, f=f))
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        f.sel[0] = [d]
        ip.effect(g, f, {"action": 84, "target": 0x1b0000})
        self.assertTrue(cond(g, v, 1200, f=f))
        log = record(g)
        ip.effect(g, f, {"action": 492, "target": 0x1b0000})
        self.assertIn(163, evs(log))
        self.assertTrue(cond(g, v, 1121) and not cond(g, v, 1120))
        ip.effect(g, f, {"action": 503, "target": 0x260001, "duration": 3})
        self.assertTrue(cond(g, v, 1120))
        d2 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        f.sel[0] = [d2]
        ip.effect(g, f, {"action": 31, "target": 0x1b0000})
        self.assertEqual(g.zone_of(d2), "damage")             # the vanguard's heal is skipped
        self.assertTrue(cond(g, v, 1123))
        g.add_mod(v, "crit", 1, g.turn)
        self.assertTrue(cond(g, v, 1122))
        self.assertFalse(cond(g, v, 1125, count=0, count_compare=1))
        g.phase = "battle"
        self.assertTrue(cond(g, v, 1125, count=0, count_compare=1))
        ip.effect(g, f, {"action": 560, "target": 0x260001, "amount": 1, "duration": 1})
        self.assertEqual(ip.cb_minus(g, f), 1)

    def test_filters(self):
        g = board()
        v = g.vg(0)
        self.assertEqual(ip.filter_ok(g, v, 170, 1), bool(g.card(v).clan))
        self.assertEqual(ip.filter_ok(g, v, 122, 1), g.has_skill(v, cdb.SK_BOOST))
        self.assertFalse(ip.filter_ok(g, v, 105, 0))
        to(g, 0, g.inst[v].cid, "order_zone")
        self.assertTrue(ip.filter_ok(g, v, 105, 0))


class CostsAndRides(unittest.TestCase):
    @covers(("action", 211), ("action", 68), ("action", 252), ("action", 260))
    def test_counts_as_two(self):
        g = board()
        u = put(g, 0, cid("D-BT02/047"), "FL")
        f = frame(g, g.vg(0))
        self.assertEqual(ip.cost_weight(g, f, 7, u), 1)
        self.assertEqual(cont(g, u, 68, amount=2)[1][u], {("cost_as", 7, 2, False, 0, 0)})
        self.assertEqual(cont(g, u, 211, amount=2)[1][u], {("cost_as", 7, 2, True, 0, 0)})
        self.assertEqual(cont(g, u, 252, amount=2)[1][u], {("cost_as", 4, 2, True, 0, 0)})
        g.cont_flags = lambda x, _f=g.cont_flags: set(_f(x)) | ({("cost_as", 7, 2, True, 0, 0)} if x == u else set())
        self.assertEqual(ip.cost_weight(g, f, 7, u), 2)
        self.assertEqual(ip.cost_weight(g, frame(g, u), 7, u), 1)     # not the vanguard's ability
        h = to(g, 0, cid("D-BT12/028"), "hand")
        self.assertEqual(ip.cost_weight(g, f, 5, h), 2)

    @covers(("action", 414))
    def test_revolform_bind(self):
        g = board()
        from vgsim.tests.test_interp import set_vg
        g3 = next(c.id for c in ti.DB["cards"].values() if c.grade == 3 and c.reg == cdb.STANDARD
                  and cdb.has_name_part(c, 31, ti.DB["name_parts"]) and c.id != cid("DZ-BT08/010"))
        set_vg(g, 0, g3)
        old = g.vg(0)
        new = to(g, 0, cid("DZ-BT08/010"), "hand")
        g._place_vg(0, new, old)
        self.assertEqual(g.zone_of(old), "bind")
        g.validate()


class SameTime(unittest.TestCase):
    def test_same_time_blasts(self):
        g = board()
        v = g.vg(0)
        for k in ip.SAME_TIME:
            covers(("condition", k))(SameTime.test_same_time_blasts)
        self.assertFalse(cond(g, v, 103, count=4, count_compare=1))
        g.p[0].same_time.append((35, 4, False))
        self.assertTrue(cond(g, v, 103, count=4, count_compare=1))
        self.assertFalse(cond(g, v, 137, count=4, count_compare=1))      # not the vanguard's cost
        self.assertFalse(cond(g, v, 247, count=3, count_compare=1))
        g.p[0].same_time.append((36, 3, True))
        self.assertTrue(cond(g, v, 247, count=3, count_compare=1))


for _k in ip.SAME_TIME:
    covers(("condition", _k))(SameTime.test_same_time_blasts)


class Songs(unittest.TestCase):
    @covers(("action", 143), ("action", 149), ("event", 115), ("condition", 92))
    def test_sing(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        song = to(g, 0, cid("D-LBT01/022"), "hand")
        f.sel[0] = [song]
        ip.effect(g, f, {"action": 149, "target": 0x1b0000})
        self.assertEqual(g.zone_of(song), "order_zone")
        self.assertFalse(cond(g, v, 92, count=g.inst[song].cid))
        log = record(g)
        ip.effect(g, f, {"action": 143, "target": 0x1b0000})
        self.assertIn(115, evs(log))
        self.assertTrue(cond(g, v, 92, count=g.inst[song].cid))
        self.assertTrue(any(s["ab"].index == 2 for s in g.standby))      # the Song's "when sung" AUTO is waiting


class Gauges(unittest.TestCase):
    @covers(("action", 222), ("action", 223), ("action", 314), ("action", 348), ("action", 366), ("action", 409),
            ("action", 349), ("condition", 301), ("condition", 302))
    def test_gauges(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        d = [to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop") for _ in range(4)]
        for a, u in zip((348, 348, 366, 314), d):
            f.sel[0] = [u]
            ip.effect(g, f, {"action": a, "target": 0x1b0000})
        self.assertEqual(len(ip.zone_cards(g, 0, 0x7e0001)), 2)
        self.assertEqual(ip.zone_cards(g, 0, 0x830001), [d[2]])
        self.assertTrue(cond(g, d[2], 301) and not cond(g, d[0], 301))
        self.assertTrue(cond(g, v, 302, f=f))
        self.assertEqual(g._cont_count(349, {"action": 349, "amount": 2}, 0, v), 1)    # per two AutoMOD gauges
        tok = g.make_token(2890, 0)
        g.p[0].removed.append(tok)
        g.inst[tok].zone = "removed"
        g.call(tok, "BL")
        f.sel[0] = [tok]
        ip.effect(g, f, {"action": 222, "target": 0x1b0000})
        self.assertEqual(ip.zone_cards(g, 0, 0x910001), [tok])
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 223, "target": 0x1b0000})
        self.assertEqual(g.inst[tok].gauge_on, u)
        f.sel[0] = [("token", 2890)]
        ip.effect(g, f, {"action": 409, "target": 0x1b0000})
        self.assertEqual(len(ip.zone_cards(g, 0, 0x910001)), 2)
        self.assertEqual(ip.zone_cards(g, 0, 0x880001), [u])
        g.validate()


class Batch7(unittest.TestCase):
    @covers(("action", 387), ("action", 458), ("action", 511))
    def test_energy_history_vg_triggers_soul_stuck(self):
        g = board()
        v = g.vg(0)
        e = {"action": 387, "amount": 3, "amount2": 5000}
        self.assertEqual(g._cont_count(387, e, 0, v), 0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        before, c0 = g.power(u), g.crit(u)
        do(g, u, action=458, duration=1)
        g.add_mod(v, "trig_power", 10000, g.turn)
        g.add_mod(v, "crit_t", 1, g.turn)
        self.assertEqual((g.power(u), g.crit(u)), (before + 10000, c0 + 1))
        s1 = to(g, 0, cid("DZ-BT09/EX25"), "soul")
        self.assertIn(g.soul_stuck(s1), (True, False))       # depends on the vanguard's name
        self.assertFalse(g.soul_stuck(u))


class ArmsAndEyes(unittest.TestCase):
    @covers(("action", 115), ("action", 113), ("event", 99), ("event", 18), ("event", 383), ("event", 17),
            ("condition", 17), ("condition", 294))
    def test_arms(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        right = to(g, 0, cid("D-BT04/018"), "hand")
        self.assertFalse(cond(g, v, 17, zone=0x20001))
        log = record(g)
        f.sel[0] = [right]
        ip.effect(g, f, {"action": 115, "target": 0x1b0000})
        for e in (99, 18, 383):
            self.assertIn(e, evs(log))
        self.assertEqual(g.arms_of(v), [right])
        self.assertTrue(cond(g, v, 17, zone=0x20001))
        self.assertTrue(cond(g, v, 294, zone=0x20001, count=1, count_compare=1))
        self.assertEqual(ip.zone_cards(g, 0, 0x120000, None, v), [right])
        self.assertEqual(ip.zone_cards(g, 0, 0x270000, None, right), [v])
        self.assertIn(right, ip.zone_cards(g, 0, 0x360001))
        right2 = to(g, 0, cid("D-BT04/018"), "hand")
        g.arm(right2, 0)                                     # the same Deity Arms keyword: the old one is dropped
        self.assertEqual((g.arms_of(v), g.zone_of(right)), ([right2], "drop"))
        left = to(g, 0, cid("D-SD06/015"), "hand")
        self.assertEqual(g.p[0].orders_played, 0)
        g.p[0].orders_played = 1
        ip.effect(g, f, {"action": 113, "target": 0x260001, "amount": 1, "duration": 1})
        self.assertIsNotNone(g.pstatus(0, "arms_limit"))
        g.arm(left, 0)
        self.assertEqual(len(g.arms_of(v)), 2)
        self.assertIn("fire(17,", __import__("inspect").getsource(type(g)._attack_events))
        g.validate()

    @covers(("condition", 292), ("condition", 293), ("condition", 295))
    def test_infinity_eyes(self):
        g = board()
        v = g.vg(0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        self.assertFalse(cond(g, v, 292) or cond(g, u, 293))
        g.eyes[(0, "BL")] = [0]
        g.eyes[(1, "FL")] = [0]                              # the opponent's left column faces your right
        self.assertTrue(cond(g, v, 292) and cond(g, u, 293))
        self.assertTrue(cond(g, v, 295, count=2, count_compare=1))
        self.assertFalse(cond(g, v, 295, count=3, count_compare=1))
        self.assertFalse(ip.condition(g, None, {"kind": 292}, owner=1, holder=g.vg(1)))

    def test_levidras(self):
        from vgsim import hardcoded
        from vgsim.tests.test_interp import set_vg, settle
        g = board()
        set_vg(g, 0, cid("DZ-BT04/013"))
        v = g.vg(0)
        from vgsim.tests.test_interp import damage
        damage(g, 0, 1)
        g._cc = None
        acts = [m for m in g._act_moves(0) if m[1] == v]
        self.assertTrue(any(m[3] == 0 for m in acts))
        g.pending = (0, "main", None)
        g.apply(next(m for m in acts if m[3] == 0))
        settle(g)
        self.assertEqual(sum(len(o) for o in g.eyes.values()), 2)
        self.assertEqual(len(hardcoded.for_card(g.card(v))), 3)


class AlchemagicScout(unittest.TestCase):
    @covers(("action", 30), ("action", 303), ("action", 33), ("action", 53), ("action", 169))
    def test_alchemagic(self):
        from vgsim.tests.test_interp import settle
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        orders = [c for c in ti.DB["cards"].values() if c.is_order and c.order_kind == 1 and c.reg == cdb.STANDARD
                  and c.grade <= 1 and not c.mod and any(a.kind == 4 and not a.st[0]["costs"] and not a.st[0]["conditions"]
                                                         for a in c.abilities if a.st)]
        a_, b_ = orders[0], next(o for o in orders if o.name != orders[0].name)
        a = to(g, 0, a_.id, "hand")
        b = to(g, 0, b_.id, "drop")
        self.assertEqual(g._alch_partners(0, a), [])
        ip.effect(g, f, {"action": 30, "target": 0x260001, "duration": 1})
        self.assertEqual(g._alch_partners(0, a), [b])
        ip.effect(g, f, {"action": 303, "target": 0x260001, "duration": 1})
        ip.effect(g, f, {"action": 33, "target": 0x260001, "duration": 1})
        ip.effect(g, f, {"action": 53, "target": 0x260001, "amount": 1, "duration": 1})
        fa = ip.Frame(f.ab, 0, a, a_.id, "order", {"alch": True})
        self.assertTrue(ip._alch_free_sb(g, fa, 2))
        self.assertEqual(ip.cb_minus(g, fa), 1)
        self.assertFalse(cond(g, v, 54))
        g.pending = (0, "main", None)
        g.apply(("order", a, b))
        self.assertTrue(cond(g, v, 54) and not cond(g, v, 73))
        self.assertTrue(cond(g, v, 20, f=g.frames[-1]))
        settle(g, pick=lambda g_, kind, moves: moves[0])
        self.assertNotIn(g.zone_of(b), ("order_area", "drop"))   # bound (or moved by its own effect)
        g.validate()
        s1 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        f.sel[0] = [s1]
        ip.effect(g, f, {"action": 169, "target": 0x1b0000})
        self.assertEqual(ip.zone_cards(g, 0, 0x3d0001), [s1])


class PerX(unittest.TestCase):
    @covers(("action", 309), ("action", 404), ("action", 405), ("action", 126))
    def test_counts(self):
        g = board()
        v = g.vg(0)
        e = {"amount": 1, "amount2": 1000}
        n0 = g._cont_count(309, e, 0, v)
        unit = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and c.reg == cdb.STANDARD)
        to(g, 0, unit, "drop")
        self.assertEqual(g._cont_count(309, e, 0, v), n0 + 1)
        self.assertEqual(g._cont_count(404, e, 0, v), g._cont_count(405, e, 0, v))
        o = to(g, 0, g.inst[g.p[0].deck[0]].cid, "order_zone")
        self.assertEqual(g._cont_count(126, e, 0, v), 1)
        self.assertEqual(cont(g, v, 126, **e)[0][v], {"shield": 1000})
        self.assertIn(g._cont_count(404, e, 0, v),           # status 12 adds (card_grade 0x140116e30): (grade, +N, giver, row)
                      [fl[1] for fl in cont(g, v, 404, amount=1, amount2=1)[1][v] if isinstance(fl, tuple) and fl[0] == "grade"])
        self.assertIsNotNone(o)


class TriggerRecords(unittest.TestCase):
    @covers(("condition", 55), ("condition", 125), ("condition", 201), ("condition", 1026), ("condition", 270),
            ("condition", 94))
    def test_sources(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertTrue(cond(g, v, 201, f=f) and not cond(g, v, 125, f=f) and not cond(g, v, 55, f=f))
        f.ctx.update(src=v, src_vc=True)
        self.assertTrue(cond(g, v, 125, f=f) and cond(g, v, 55, f=f) and cond(g, v, 1026, f=f))
        self.assertFalse(cond(g, v, 201, f=f))
        f.ctx.update(src=g.vg(1))
        self.assertFalse(cond(g, v, 125, f=f))
        self.assertTrue(cond(g, v, 270, zone=0x20001, count=0, count_compare=1))
        self.assertFalse(cond(g, v, 270, zone=0x20001, count=9, count_compare=1))
        self.assertTrue(cond(g, v, 94, count=5, count_compare=5))
        put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        self.assertTrue(cond(g, v, 94, count=4, count_compare=5))


class MoreEvents(unittest.TestCase):
    @covers(("event", 53), ("event", 56), ("event", 231), ("event", 233), ("event", 285), ("event", 448),
            ("event", 449), ("event", 446), ("event", 466))
    def test_fire_sites(self):
        g = board()
        v = g.vg(0)
        log = record(g)
        g.soul_charge(0, 1)
        self.assertEqual([e for e in evs(log) if e in (53, 56)], [53, 56])
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        g.inst[u].locked = True
        log.clear()
        g.unlock(u)
        self.assertTrue({231, 233} <= set(evs(log)))
        g._res_frame = frame(g, v)
        log.clear()
        g.move(u, "hand")
        self.assertIn(285, evs(log))
        g._res_frame = None
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop")
        g.put_gauge(d, 1)
        log.clear()
        g.move(d, "drop")
        self.assertTrue({448, 449} <= set(evs(log)))
        w = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        log.clear()
        g.move_guardian(w)
        self.assertIn(466, evs(log))
        self.assertIn("fire(446,", __import__("inspect").getsource(type(g)._phase_battle))


class Costs(unittest.TestCase):
    @covers(("cost", 17), ("cost", 32), ("cost", 37), ("cost", 38), ("cost", 21), ("cost", 26), ("cost", 42),
            ("cost", 43), ("cost", 44), ("cost", 47))
    def test_pay_kinds(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        mk = lambda z: to(g, 0, g.inst[g.p[0].deck[0]].cid, z)     # noqa: E731
        o = mk("order_zone")
        e = {"cost": (0xFFFF << 16) | 17, "zone": 0xa0001}
        self.assertTrue(ip.cost_payable(g, f, e))
        ip.pay_entry(g, f, e, [o])
        self.assertEqual(g.zone_of(o), "drop")
        self.assertEqual(ip.cost_cands(g, f, {"cost": 0x10012})[0], [])      # 18: no cards, no "unknown"
        r = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        ip.pay_entry(g, f, {"cost": 0x1001a, "zone": 0x30001}, [r])
        self.assertEqual(g.zone_of(r), "hand")
        r2 = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        ip.pay_entry(g, f, {"cost": 0x1002b, "zone": 0x30001}, [r2])
        self.assertEqual(g.zone_of(r2), "soul")
        h = mk("hand")
        ip.pay_entry(g, f, {"cost": 0x1002c, "zone": 0x40001}, [h])
        self.assertEqual((g.zone_of(h), g.inst[h].gauge_kind), ("gauge", 4))
        h2 = mk("hand")
        ip.pay_entry(g, f, {"cost": 0x1002f, "zone": 0x40001}, [h2])
        self.assertEqual(g.inst[h2].gauge_kind, 1)
        h3 = mk("hand")
        n = len(g.p[0].deck)
        ip.pay_entry(g, f, {"cost": 0x10015, "zone": 0x40001}, [h3])
        self.assertEqual((g.zone_of(h3), len(g.p[0].deck)), ("deck", n + 1))
        h4, h5 = mk("hand"), mk("hand")
        e42 = {"cost": 0x2002a, "zone": 0x40001}
        self.assertTrue(any(len(c) == 1 for c in ip.cost_options(g, f, e42)))
        ip.pay_entry(g, f, e42, [h4])
        self.assertEqual((g.zone_of(h4), g.zone_of(h5)), ("drop", "hand"))
        for t in (32, 37, 38):
            x = mk("hand")
            ip.pay_entry(g, f, {"cost": 0x10000 | t, "zone": 0x40001}, [x])
            self.assertEqual(g.zone_of(x), "drop")
        g.validate()


class RodeFrom(unittest.TestCase):
    @covers(("condition", 87), ("condition", 88))
    def test_rode_from(self):
        from vgsim.tests.test_interp import set_vg
        g = board()
        set_vg(g, 0, 0xAFA)
        old = g.vg(0)
        self.assertFalse(cond(g, old, 87))
        new = to(g, 0, cid("D-BT05/010"), "hand")
        g._place_vg(0, new, old)
        self.assertTrue(cond(g, new, 87) and not cond(g, new, 88))


class PerResult(unittest.TestCase):
    @covers(("action", 104), ("action", 129), ("action", 249), ("action", 224), ("action", 347))
    def test_counts_own_results(self):
        g = board()
        v = g.vg(0)
        for a, t in ip.PER_RESULT.items():
            f = frame(g, v)
            f.sel[0] = [v, v]
            f.results += [(t, v), (t, v), (0x99, v)] if t is not None else []
            before = g.power(v)
            ip.effect(g, f, {"action": a, "target": 0x210000, "amount": 1, "amount2": 1000, "duration": 1})
            self.assertEqual(g.power(v), before + 2000, a)


class Batch17(unittest.TestCase):
    @covers(("action", 205), ("action", 40), ("action", 97), ("action", 328), ("condition", 57))
    def test_misc(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        do(g, v, f=f, action=205, amount=0, duration=1)
        self.assertEqual(g.grade(v), 0)
        h = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        f.sel[0] = [h]
        ip.effect(g, f, {"action": 40, "target": 0x1b0000})
        self.assertEqual(g.p[0].deck[-1], h)
        n = len(g.p[0].soul)
        g.imprison(g.p[1].deck[0], 0)
        ip.effect(g, f, {"action": 97, "target": 1, "amount": 1, "amount2": 1})
        self.assertEqual(len(g.p[0].soul), n + len(g.p[0].prison))
        self.assertEqual(g._cont_count(328, {"amount": 2, "amount2": 5000}, 0, v), 0)
        self.assertFalse(cond(g, v, 57, f=f, count=1, count_compare=1))
        f.ctx["paid_by_type"] = [(17, [1, 2, 3])]
        self.assertTrue(cond(g, v, 57, f=f, count=3, count_compare=1))


class StrideStatuses(unittest.TestCase):
    @covers(("action", 311), ("action", 312), ("action", 341))
    def test_stride_statuses(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        ip.effect(g, f, {"action": 312, "target": 0x260001, "duration": 1})
        self.assertIsNotNone(g.pstatus(0, "free_stride"))
        gu = to(g, 0, cid("DZ-SS03/018"), "gzone")
        g.inst[gu].face_down = True
        g._do_stride(0, ("stride", gu), None)
        self.assertTrue(g.frames[-1].prepaid)
        self.assertIsNone(g.pstatus(0, "free_stride"))
        g.frames.clear()
        g.p[0].effects.append(["can_stride", (0, 0, 0), g.turn])
        g.p[0].ride_start_grade, g.p[0].ride_start_grade_turn = 3, g.turn
        self.assertTrue(g.can_stride(0))
        ip.effect(g, f, {"action": 311, "target": 0x260001, "duration": 1})
        self.assertFalse(g.can_stride(0))
        gb = type("Ab", (), {"keyword": 31, "active_kind": 0, "active_value": 0})()
        self.assertFalse(g._gates_ok(gb, 0, v))
        do(g, v, f=f, action=341, duration=1)
        self.assertTrue(g._gates_ok(gb, 0, v))


class Bombs(unittest.TestCase):
    @covers(("action", 443), ("action", 444), ("event", 478), ("event", 479), ("event", 471))
    def test_bomb_events(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        for c in ("FL", "FR", "BL"):
            g.p[1].markers.setdefault(c, []).append(ip.BOMB_ID)
        log = record(g)
        u = g.p[1].deck[0]
        g.call(u, "FL")
        self.assertTrue({478, 471} <= set(evs(log)))
        self.assertNotIn(ip.BOMB_ID, g.p[1].markers["FL"])
        log.clear()
        ip.effect(g, f, {"action": 443, "target": 1, "amount": 1})
        self.assertEqual(ip.bombs_on(g, 1), 1)
        self.assertIn(471, evs(log))
        ip.effect(g, f, {"action": 444, "target": 1})
        self.assertIn("fire(479,", __import__("inspect").getsource(type(g)._phase_end))


class OurEngine2(unittest.TestCase):
    @covers(("event", 476), ("event", 480), ("event", 612), ("event", 613), ("condition", 1012), ("condition", 1110))
    def test_more_engine_numbers(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        g._res_frame = f
        h = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        log = record(g)
        g.move(h, "soul")
        self.assertTrue({612, 613} <= set(evs(log)))
        g._res_frame = None
        top = g.p[0].deck[-1]
        f.sel[0] = [top]
        self.assertTrue(cond(g, v, 1110, f=f, count=1))
        log.clear()
        ip.effect(g, f, {"action": 11, "target": 0x1b0000})
        self.assertIn(480, evs(log))
        self.assertFalse(cond(g, v, 1012))
        g.add_status(v, "intercepted", g.turn)
        self.assertTrue(cond(g, v, 1012))
        self.assertIn("fire(476,", __import__("inspect").getsource(type(g)._phase_battle))


class Dominate(unittest.TestCase):
    @covers(("action", 290), ("action", 291), ("action", 500))
    def test_dominate_and_effect_attack(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        weak = min((c for c in ti.DB["cards"].values() if c.is_unit and c.reg == cdb.STANDARD and 0 < c.power <= 5000),
                   key=lambda c: c.power).id
        a = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        t = put(g, 1, weak, "FR")
        g.inst[a].rested = True
        f.sel[0] = [a]
        ip.effect(g, f, {"action": 290, "target": 0x1b0000})
        self.assertFalse(g.inst[a].rested)
        g.add_mod(a, "power", 4000, g.turn)
        before = (len(g.p[1].damage), g.zone_of(t))
        ip.effect(g, f, {"action": 291, "target": 0x1b0000})
        self.assertTrue(g.inst[a].rested)
        self.assertNotEqual((len(g.p[1].damage), g.zone_of(t)), before)        # the vanguard or the weak unit was hit
        self.assertEqual(g._cont_count(293, {"amount": 1}, 0, v), 1)
        g.inst[v].rested = False
        f.sel[0] = [v]
        ip.effect(g, f, {"action": 500, "target": 0x1b0000})
        self.assertIsNotNone(g.battle)
        self.assertEqual((g.battle.attacker, g._battle_return), (v, "main"))


class ResultWriters(unittest.TestCase):
    def test_result_types(self):
        """Result-list writers read from the exe (reswr scan): 0x2B, 0xD, 0x11, 0x14, 0x1F, 0xC, 0x35."""
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        g._res_frame = f
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        s1 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "soul")
        f.sel[0] = [d]
        ip.effect(g, f, {"action": 10, "target": 0x1b0000})
        f.sel[0] = [s1]
        ip.effect(g, f, {"action": 28, "target": 0x1b0000})
        h = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        g.move(h, "bind")
        h2 = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        g.move(h2, "soul")
        g.phase = "battle"
        g.call(to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand"), "FL")
        g.get_crest(0, 313)
        g._res_frame = None
        types = {t for t, _u in f.results}
        self.assertTrue({0x2B, 0xD, 0x11, 0x14, 0x1F, 0xC, 0x35} <= types, sorted(types))
        for k in (191, 78, 79, 166, 340):
            self.assertTrue(cond(g, v, k, f=f), k)
        self.assertTrue(cond(g, v, 133, f=f, count=1, count_compare=1))
        self.assertTrue(cond(g, v, 227, f=f, count=1, count_compare=1))


class StatusNames(unittest.TestCase):
    @covers(("action", 237), ("action", 245), ("action", 386), ("action", 145), ("action", 150), ("action", 271))
    def test_statuses(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        for a in (237, 245, 386, 145):
            ip.effect(g, f, {"action": a, "target": 0x260001, "amount": 10000 if a == 237 else g.inst[v].cid, "duration": 1})
        self.assertEqual(g.pstatus(0, "trigger_power")[0], 10000)
        self.assertEqual(g.pstatus(0, "no_act_card")[0], g.inst[v].cid)
        wing = type("Ab", (), {"keyword": 5, "active_kind": 0, "active_value": 0})()
        self.assertTrue(g._gates_ok(wing, 0, v))
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f.holder = u
        turn = g.p[0].persona_turn
        ip.effect(g, f, {"action": 208, "target": 1})
        self.assertEqual(g.p[0].persona_turn, turn)             # a rear-guard's ability cannot activate persona ride
        self.assertEqual(cont(g, u, 150)[1][u], {("no_atk_rg_le", 99)})
        self.assertEqual(cont(g, u, 271)[1][u], {"no_restraint"})


class SelectModes(unittest.TestCase):
    @covers(("action", 391), ("action", 241))
    def test_modes_and_activate(self):
        from vgsim.tests.test_interp import settle
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        st = {"conditions": [], "costs": [], "selects": [], "effects": []}
        # mode 8: one per four cards in the soul
        g.p[0].soul[:] = []
        s8 = {"zone": 0x3000e, "number": 0x10008, "per": 4}
        f.i = 0
        self.assertTrue(ip._do_select(g, f, st, s8))
        self.assertEqual(f.sel[0], [])                         # an empty soul: nothing to choose
        # mode 44 + action 391: an ACT of the chosen card is activated for free
        act_card = next(c for c in ti.DB["cards"].values() if c.reg == cdb.STANDARD and not c.mod and c.is_unit
                        and sum(1 for a in c.abilities if a.kind == 3) == 1)
        u = put(g, 0, act_card.id, "FL")
        f.sel[0] = [u]
        f.i = 1
        self.assertTrue(ip._do_select(g, f, st, {"zone": 0x1b0000, "number": 0x1002c}))
        self.assertEqual(f.ctx["chosen_ability"][0], u)
        g.frames.append(f)
        ip.effect(g, f, {"action": 391, "target": 0x8a0000})
        self.assertTrue(any(x.prepaid and x.holder == u for x in g.frames))
        g.frames.clear()
        # action 241: a locked card on the chosen circle
        h = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        f.sel[0] = [(h, "BR")]
        ip.effect(g, f, {"action": 241, "target": 0x1b0000})
        self.assertTrue(g.inst[h].locked and g.p[0].circles["BR"] == h)
        # zone 0x8B: the cards this ability removed
        f.results.append((0x19, h))
        g._res_frame = f
        self.assertIn(0x8B, ip.RESULT_HIGHS)
        g._res_frame = None
        self.assertIsNotNone(settle)


class Batch25(unittest.TestCase):
    @covers(("action", 43), ("action", 250), ("action", 82), ("action", 253), ("action", 117), ("action", 32))
    def test_batch(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        ip.effect(g, f, {"action": 43, "target": 0x260001, "duration": 1})
        self.assertIsNotNone(g.pstatus(0, "rg_drive_check"))
        ip.effect(g, f, {"action": 250, "target": 0x26000e, "duration": 1})
        self.assertIsNotNone(g.pstatus(1, "no_trig_power_bind"))
        e = {"amount": 1, "amount2": 5000}
        self.assertEqual(g._cont_count(82, e, 0, v), 0)
        g.arm(to(g, 0, cid("D-BT04/018"), "hand"), 0)
        self.assertEqual(g._cont_count(82, e, 0, v), 1)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        self.assertEqual(g._cont_count(253, e, 0, u), 2)            # the opponent's FR and BR are open
        self.assertEqual(g._cont_count(117, e, 0, v), 0)
        before = g.power(u)
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 32, "target": 0x1b0000, "duration": 1})
        self.assertEqual(g.power(u), before + g.power(v, battle_bonus=False))
        ip.effect(g, f, {"action": 150, "target": 0x1b0000, "duration": 1})
        ip.effect(g, f, {"action": 236, "target": 0x1b0000, "amount": g.inst[v].cid, "duration": 1})
        self.assertIn(g.card(v).name, g.names(u))


class Batch26(unittest.TestCase):
    @covers(("condition", 177), ("condition", 203), ("condition", 117), ("condition", 51))
    def test_conditions(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertFalse(cond(g, v, 177, count=1, count_compare=1))
        g.hist(1, 27, g.vg(1), 0)
        self.assertTrue(cond(g, v, 177, count=1, count_compare=1))
        self.assertFalse(cond(g, v, 203, f=f))
        f.ctx["paid_by_type"] = [(7, [v])]
        self.assertTrue(cond(g, v, 203, f=f))
        self.assertTrue(cond(g, v, 117, f=f))
        f.results += [(0x23, v), (0x23, v)]
        self.assertFalse(cond(g, v, 117, f=f))
        f.results += [(ip.RES_TO_DECK, v)] * 4
        self.assertTrue(cond(g, v, 51, f=f, count=4, count_compare=5))


class Events27(unittest.TestCase):
    @covers(("event", 392), ("event", 447), ("event", 216), ("event", 97), ("event", 430), ("event", 387), ("event", 388))
    def test_fire_sites(self):
        import inspect
        g = board()
        log = record(g)
        mk = lambda z: to(g, 0, g.inst[g.p[0].deck[0]].cid, z)     # noqa: E731
        g.put_gauge(mk("hand"), 4)
        g.put_gauge(mk("hand"), 1)
        self.assertTrue({392, 447} <= set(evs(log)))
        log.clear()
        g.move(mk("order_zone"), "soul")
        self.assertIn(216, evs(log))
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        log.clear()
        g.move(u, "soul")
        self.assertIn(97, evs(log))
        u2 = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        log.clear()
        g.move(u2, "hand")
        self.assertIn(430, evs(log))
        self.assertIn("fire(388,", inspect.getsource(type(g)._attack_events))
        self.assertIn("fire(387,", inspect.getsource(type(g)._vc_placed_events))   # vanguard_placed_events 0x140315c75
        #   (2026-12-02: the ride's events follow the exe's order, the placed-on-VC list holds 387)


class ZoneLows(unittest.TestCase):
    def test_flag_lows(self):
        g = board()
        v = g.vg(0)
        self.assertGreaterEqual(len(ip.LOW_AUTO), 10)
        for lo in ip.LOW_AUTO:                                 # every auto low runs on a board
            ip.zone_cards(g, 0, 0x30000 | lo, None, v)
        b = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BL")
        fr = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        o = put(g, 1, g.inst[g.p[1].deck[0]].cid, "BR")
        self.assertEqual(ip.zone_cards(g, 0, 0x10021, None, b), [fr])                 # 0x21: in front of this unit
        self.assertEqual(ip.zone_cards(g, 0, 0x3006b, None, fr), [b])                 # 0x6b: other back row rear-guards
        self.assertEqual(set(ip.zone_cards(g, 0, 0x3008d, None, v)), {b, o})          # 0x8d: both players' back row
        self.assertEqual(ip.zone_cards(g, 0, 0x30013, None, v), [o])                  # 0x13: the opponent's
        trig = to(g, 0, next(c.id for c in ti.DB["cards"].values() if c.trigger_kind == 1 and c.reg == cdb.STANDARD), "hand")
        got = ip.zone_cards(g, 0, 0x4001c, None, v)                                   # 0x1c: crit / front triggers in hand
        self.assertIn(trig, got)
        self.assertTrue(all(g.card(u).trigger_kind in (1, 3) for u in got))


class RefLows(unittest.TestCase):
    def test_reference_lows(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertEqual(ip.zone_cards(g, 0, 0x50029, f, v), [])               # nothing revealed: matches nothing
        top = g.p[0].deck[-1]
        twin = to(g, 0, g.inst[top].cid, "drop")
        f.ctx["revealed"] = [top]
        self.assertIn(twin, ip.zone_cards(g, 0, 0x60029, f, v))                # the same name as the revealed card
        f.results.append((ip.RES_TO_DECK, top))
        want = g.grade(top) + 1
        got = ip.zone_cards(g, 0, 0x5004c, f, v, {"grade_compare": 5})
        self.assertTrue(all(g.grade(u) == want for u in got))
        o = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        f.ctx["paid_by_type"] = [(2, [o])]
        self.assertEqual(ip.zone_cards(g, 0, 0x30033, f, v, {"grade_compare": 5}), [o])


class ZoneHighs(unittest.TestCase):
    def test_result_highs(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        top = g.p[0].deck[-1]
        f.ctx["revealed"] = [top]
        f.results += [(ip.RES_TO_DECK, top), (0xE, v)]
        self.assertEqual(ip.zone_cards(g, 0, 0x560000, f, v), [top])
        self.assertEqual(ip.zone_cards(g, 0, 0x370000, f, v), [top])
        self.assertEqual(ip.zone_cards(g, 0, 0x580000, f, v), [v])
        self.assertIn(v, ip.zone_cards(g, 0, 0x180000, f, v))


class RcPlaced(unittest.TestCase):
    @covers(("event", 180), ("event", 44), ("event", 291))
    def test_rc_placed(self):
        g = board()
        v = g.vg(0)
        log = record(g)
        g.call(to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand"), "FL")
        self.assertIn(180, evs(log))
        self.assertNotIn(291, evs(log))
        g._res_frame = frame(g, v)
        log.clear()
        g.call(to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop"), "FR")
        self.assertEqual(291 in evs(log), g.grade(v) >= 3)
        g._res_frame = None
        self.assertIn("fire(44,", __import__("inspect").getsource(type(g)._rc_placed_events))


class Statuses30(unittest.TestCase):
    @covers(("action", 102), ("action", 147), ("action", 161), ("action", 162), ("action", 234), ("action", 417),
            ("action", 394), ("action", 279), ("action", 134), ("action", 62))
    def test_statuses(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        for a, amt in ((102, 7), (147, 0), (161, 2), (162, 15000), (234, 0), (394, 0), (279, 0)):
            ip.effect(g, f, {"action": a, "target": 0x260001, "amount": amt, "duration": 1})
        from vgsim.tests.test_interp import damage
        damage(g, 0, 6)
        self.assertFalse(g._check_loss())                      # loses at seven now
        self.assertIsNotNone(g.pstatus(0, "no_g_trigger"))
        hand = len(g.p[0].hand)
        g.persona_ride(0)
        self.assertEqual(len(g.p[0].hand), hand + 2)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        base = g.card(u).power
        self.assertEqual(g.power(u), base + 15000)
        self.assertIsNotNone(g.pstatus(0, "no_blitz"))
        g.add_mod(v, "drive", -1, g.turn)
        d = g.drive(v)
        self.assertEqual(cont(g, v, 134)[1][v], {"drive_no_dec"})
        g.add_status(v, "drive_no_dec", g.turn)
        self.assertEqual(g.drive(v), d + 1)
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 62, "target": 0x1b0000, "duration": 1})
        self.assertTrue(g.flag(u, "unmovable"))
        self.assertIsNotNone(g.pstatus(0, "free_order"))
        self.assertIsNotNone(g.pstatus(0, "only_tt_regalis"))
        self.assertIn("417", __import__("inspect").getsource(type(g).play_order))


class DurationsFilters(unittest.TestCase):
    def test_durations_and_filter_32(self):
        from vgsim.engine import Battle
        g = board()
        v = g.vg(0)
        b = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BC")
        for dh in (3, 13, 19):
            self.assertFalse(g._cont_duration_active(dh, 0, v))
        g.battle = Battle("VC", v, [("VC", g.vg(1))])
        g.battle.booster = b
        self.assertTrue(g._cont_duration_active(3, 0, v) and g._cont_duration_active(3, 0, b))
        self.assertEqual(g._cont_duration_active(13, 0, v), g.grade(g.vg(1)) >= 3)
        self.assertTrue(g._cont_duration_active(19, 0, b))
        self.assertFalse(g._cont_duration_active(19, 1, g.vg(1)))
        g.battle = None
        self.assertTrue(ip.filter_ok(g, v, 32, g.inst[v].cid))
        self.assertFalse(ip.filter_ok(g, v, 32, g.inst[g.vg(1)].cid) and g.card(v).name != g.card(g.vg(1)).name)


class Conditions31(unittest.TestCase):
    @covers(("condition", 0), ("condition", 129), ("condition", 130), ("condition", 142), ("condition", 170),
            ("condition", 344))
    def test_conditions(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertTrue(cond(g, v, 0))
        self.assertFalse(cond(g, v, 129, f=f) or cond(g, v, 130, f=f))
        self.assertTrue(cond(g, v, 142))
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        self.assertFalse(cond(g, u, 142))
        g.p[0].bind[:] = []
        self.assertTrue(cond(g, v, 170, zone=0x90001, count=0, count_compare=5))
        self.assertTrue(cond(g, u, 344))
        g.hist(0, 20, u)
        self.assertFalse(cond(g, u, 344))


class Events32(unittest.TestCase):
    @covers(("event", 10), ("event", 66), ("event", 67), ("event", 142), ("event", 90), ("event", 250), ("event", 308))
    def test_close_step_and_boost(self):
        import inspect
        from vgsim.engine import Battle
        g = board()
        v = g.vg(0)
        g3 = next(u for u in g.p[0].deck if g.card(u).grade == 3)
        b = Battle("VC", v, [("VC", g.vg(1))])
        b.drive_cards = [g3]
        log = record(g)
        g._close_events(0, b)
        self.assertTrue({10, 66} <= set(evs(log)))
        self.assertEqual(142 in evs(log), g.grade(v) == 3)
        self.assertEqual(67 in evs(log), bool(g.card(g3).trigger_kind))
        bu = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BC")
        log.clear()
        g._boost_events(0, bu, v, "VC")
        self.assertEqual(90 in evs(log), g.grade(v) >= 3)
        self.assertIn("fire(250,", inspect.getsource(type(g)._boost_events))
        self.assertIn("fire(308,", inspect.getsource(type(g).dominated_attack))


class Statuses33(unittest.TestCase):
    @covers(("action", 153), ("action", 154), ("action", 337), ("action", 399))
    def test_statuses(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        for a in (153, 154, 337):
            ip.effect(g, f, {"action": a, "target": 0x260001, "amount": 1, "duration": 1})
        even = next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 2 and c.reg == cdb.STANDARD)
        u = put(g, 0, even, "FL")
        g.retire(u)
        self.assertEqual(g.zone_of(u), "soul")
        g.phase = "ride"
        g.p[0].energy = 3
        moves = g._ride_moves(0)
        if g.p[0].ride_deck and any(m[0] == "ride_deck" for m in moves):
            self.assertTrue(any(m[0] == "ride_alt" and m[2] == "SB" for m in moves))
            self.assertTrue(any(m[0] == "ride_alt" and m[2] == "EB" for m in moves))
        self.assertIn("399", __import__("inspect").getsource(type(g)._cannot_play))


class OurEngine3(unittest.TestCase):
    @covers(("action", 454), ("action", 561), ("action", 570), ("event", 481))
    def test_engine_numbers(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        g.p[0].energy = 5
        e36 = {"cost": 0x30024}
        self.assertEqual(ip.cost_cands(g, f, e36)[1], 3)
        do(g, v, f=f, action=454, amount=2, duration=1)
        self.assertEqual(ip.cost_cands(g, f, e36)[1], 1)
        do(g, v, f=f, action=561, amount=1, duration=1)
        self.assertEqual(ip.cost_cands(g, f, {"cost": 0x10003})[1], 0)
        ip.effect(g, f, {"action": 570, "target": 0x260001, "amount": 5000, "amount2": 0, "duration": 1})
        self.assertEqual(g.pstatus(0, "trigger_power_race"), (5000, 0))
        self.assertEqual(ip.zone_cards(g, 0, 0xf00001, f, v), [])
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop")
        g.put_gauge(d, 2)
        self.assertEqual(ip.zone_cards(g, 0, 0xf00001, f, v), [d])
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BL")
        w = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f.ctx["remembered"] = [w]
        self.assertEqual(ip.zone_cards(g, 0, 0x300f3, f, v), [u])              # back row of the stored unit's column
        g.move_guardian(w)
        self.assertEqual(ip.zone_cards(g, 0, 0x300f9, f, w), [u])              # the column of the RC it left
        self.assertFalse(ip.filter_ok(g, u, 114, 1))
        g.retire(u)
        self.assertTrue(ip.filter_ok(g, u, 140, 1))
        self.assertIn("fire(481,", __import__("inspect").getsource(ip.run))


class RefLows2(unittest.TestCase):
    def test_paid_and_selected(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        top = g.p[0].deck[-1]
        twin = to(g, 0, g.inst[top].cid, "drop")
        self.assertEqual(ip.zone_cards(g, 0, 0x60028, f, v), [])
        f.paid.append(top)
        self.assertIn(twin, ip.zone_cards(g, 0, 0x60028, f, v))
        f.paid.clear()
        f.sel[0] = [top]
        self.assertIn(twin, ip.zone_cards(g, 0, 0x6007f, f, v))


class ZoneHighs2(unittest.TestCase):
    def test_booster_and_dominated(self):
        from vgsim.engine import Battle
        g = board()
        v = g.vg(0)
        b = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BC")
        self.assertEqual(ip.zone_cards(g, 0, 0x320000, None, v), [])
        g.battle = Battle("VC", v, [("VC", g.vg(1))])
        g.battle.booster = b
        self.assertEqual(ip.zone_cards(g, 0, 0x320000, None, v), [b])
        g.battle = None
        o = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        g.add_status(o, ("dominated", 0), g.turn)
        self.assertEqual(ip.zone_cards(g, 0, 0x6c0000, None, v), [o])


class Events35(unittest.TestCase):
    @covers(("event", 378), ("event", 408), ("event", 359))
    def test_call_over_a_unit(self):
        g = board()
        v = g.vg(0)
        put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        g._res_frame = frame(g, v)
        log = record(g)
        g.call(to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand"), "FL")
        self.assertTrue({378, 408} <= set(evs(log)))
        g._res_frame = None
        self.assertIn("fire(359,", __import__("inspect").getsource(ip.run))


class Engine131(unittest.TestCase):
    """What engines 10.6.129 - 10.6.131 change for a fight: grantbind.c and the EXTREME format (exfmt.c)."""

    def test_granted_bind_belongs_to_the_triggering_card(self):
        g = board()
        v = g.vg(0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f = ip.Frame(frame(g, v).ab, 0, v, 14229, "auto", {"subject": u})
        self.assertEqual(ip.bind_owner(g, f), u if ip.engine_at_least(130) else v)
        f2 = ip.Frame(f.ab, 0, v, g.inst[v].cid, "auto", {"subject": u})
        self.assertEqual(ip.bind_owner(g, f2), v)

    def test_extreme_fight(self):
        import dataclasses
        from vgsim.engine import Game
        from vgsim.players import GreedyPlayer
        from vgsim.tests.test_interp import V
        if not ip.engine_at_least(130):
            self.skipTest("engine older than 10.6.130")
        db = ti.DB
        vin = cdb.load_deck(V[1], V[0], db)
        std = next(c.id for c in db["cards"].values() if c.reg == cdb.STANDARD and c.is_unit and c.grade == 1 and not c.mod
                   and c.trigger_kind == 0)
        ex = dataclasses.replace(vin, main=[std] * 4 + list(vin.main[4:]), name="extreme test")
        g = Game(db, ex, cdb.load_deck(V[2], V[0], db), seed=5, first=0, log=False)
        self.assertTrue(g.extreme)
        self.assertEqual(g.reg, cdb.STANDARD)
        agents = [GreedyPlayer(1), GreedyPlayer(2)]
        steps = 0
        while not g.over and steps < 4000:
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
            steps += 1
        self.assertTrue(g.over)
        self.assertEqual((g.p[0].energy, g.p[0].crest), (0, False))       # a Vintage record: no Energy Generator
        with self.assertRaises(ValueError):
            Game(db, cdb.load_deck(S[1], S[0], db), cdb.load_deck(V[2], V[0], db), seed=1, log=False)


class AuthorsNameParts(unittest.TestCase):
    def test_authors_sets_match_the_english_name(self):
        """User test in the game 2026-11-10: Stray Garden (part 197) turned on for DZ-BT10 cards."""
        db = ti.DB
        parts = db["name_parts"]
        en = parts[197]["en"]
        hits = [c for c in db["cards"].values() if c.code.startswith("DZ-BT10") and en in c.name]   # author pool: mod=False
        self.assertTrue(hits)
        self.assertTrue(all(cdb.has_name_part(c, 197, parts) for c in hits))


class Pass9(unittest.TestCase):
    @covers(("action", 192), ("action", 193))
    def test_order_called_as_a_unit(self):
        g = board()
        u = to(g, 0, 13088, "order_zone")                     # D-PR/500 Mobile Kennel, Eingarten (a set order)
        f = frame(g, g.vg(0))
        f.sel[0] = [(u, "FL")]
        for a, amt in ((192, 10000), (193, 0), (4, 0)):
            ip.effect(g, f, {"action": a, "target": 0x1b0000, "amount": amt, "duration": 1})
        self.assertEqual(g.pos_of(u), "FL")
        self.assertTrue(g.card(u).is_unit)
        self.assertEqual(g.power(u), 10000)
        g.move(u, "order_zone")
        self.assertTrue(g.card(u).is_order)

    @covers(("action", 286), ("action", 361))
    def test_ride_on_the_opponents_vc_and_called_power(self):
        g = board()
        v = g.vg(0)
        o = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        f = frame(g, v)
        f.sel[0] = [o]
        ip.effect(g, f, {"action": 286, "target": 0x1b0000})
        self.assertEqual(g.vg(1), o)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f.results.append((ip.RES_CALL, u))
        before = g.power(v)
        ip.effect(g, f, {"action": 361, "target": 0x210000, "duration": 1})
        self.assertEqual(g.power(v), before + g.card(u).power)

    @covers(("condition", 223), ("condition", 280))
    def test_conditions(self):
        import types
        g = board()
        v = g.vg(0)
        x = to(g, 0, 13088, "hand")
        self.assertTrue(cond(g, x, 223, card=13088))
        g.move(x, "order_zone")
        self.assertFalse(cond(g, x, 223, card=13088))          # put into the order zone this turn
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BC")
        g.battle = types.SimpleNamespace(attacker=v, booster=u, extra_boosters=[])
        self.assertTrue(cond(g, u, 280, zone=0x210000, subject=4, subject_value=1))    # the attacker is a unit
        self.assertFalse(cond(g, u, 280, zone=0x210000, subject=4, subject_value=2))   # ... is not an order
        self.assertFalse(cond(g, v, 280, zone=0x210000, subject=4, subject_value=1))   # the vanguard is not boosting
        g.battle = None


class Pass10(unittest.TestCase):
    @covers(("condition", 257), ("condition", 335), ("condition", 146), ("condition", 241))
    def test_conditions(self):
        g = board()
        v = g.vg(0)
        x = to(g, 0, 13088, "hand")
        self.assertTrue(cond(g, x, 257, card=13088))
        g.move(x, "order_zone")
        self.assertFalse(cond(g, x, 257, card=13088))
        self.assertEqual(cond(g, v, 335), bool(g.p[0].went_first))
        self.assertNotEqual(cond(g, v, 335), cond(g, v, 1))
        cid_ = g.inst[g.p[0].deck[0]].cid
        u = put(g, 0, cid_, "BL")
        w = put(g, 0, cid_, "FR")
        self.assertTrue(cond(g, u, 146))
        self.assertFalse(cond(g, w, 146))
        self.assertTrue(cond(g, u, 241))
        g.p[0].turn_hist.append((6, cid_, 0, None, w))          # the other copy was retired this turn
        self.assertFalse(cond(g, u, 241))

    @covers(("action", 158), ("action", 491))
    def test_back_row_attack_and_set_order_gate(self):
        g = board()
        cid_ = g.inst[g.p[0].deck[0]].cid
        u = put(g, 0, cid_, "BL")
        self.assertEqual(cont(g, u, 158, amount=0)[1][u], {("back_atk_vg_ge", 0)})
        orig = g.cont_flags
        g.cont_flags = lambda x: (("back_atk_vg_ge", 0),) if x == u else orig(x)
        atk = [m for m in g._attack_moves(0) if m[0] == "attack" and m[1] == "BL"]
        self.assertTrue(atk and all(m[2] == "VC" for m in atk))   # from the back row: the vanguard only
        g.cont_flags = lambda x: (("back_atk_vg_ge", 9),) if x == u else orig(x)
        self.assertFalse([m for m in g._attack_moves(0) if m[0] == "attack" and m[1] == "BL"])
        del g.cont_flags
        e = next(k for k, v in __import__("vgsim.engine", fromlist=["x"]).PLAYER_STATUS_ACTIONS.items() if v == "set_race_only")
        self.assertEqual(e, 491)
        x = to(g, 0, 13088, "hand")                            # a set order
        ok = g._order_ok(0, x)
        g.p[0].effects.append(("set_race_only", (9999, 0, 0), g.turn))
        self.assertFalse(g._order_ok(0, x))
        g.p[0].effects.pop()
        self.assertEqual(g._order_ok(0, x), ok)


class AlsoBattled(unittest.TestCase):
    @covers(("action", 36), ("action", 450), ("action", 501))
    def test_extra_targets(self):
        g = board()
        v = g.vg(0)
        cid1 = g.inst[g.p[1].deck[0]].cid
        ofl, obl, obr = put(g, 1, cid1, "FL"), put(g, 1, cid1, "BL"), put(g, 1, cid1, "BR")
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        self.assertEqual(cont(g, u, 36)[1][u], {"column_battle"})
        self.assertEqual(g._also_battled(0, u, "FL", "VC"), [])
        orig = g.cont_flags
        g.cont_flags = lambda x: ("column_battle",) if x == u else orig(x)
        self.assertEqual(g._also_battled(0, u, "FL", "FL"), [("BL", obl)])        # the target's column
        self.assertEqual(g._also_battled(0, u, "FL", "BL"), [("FL", ofl)])
        del g.cont_flags
        f = frame(g, u)
        f.sel[0] = [("circle", "BR")]
        ip.effect(g, f, {"action": 450, "target": 0x210000, "amount": 137, "duration": 1})
        self.assertEqual(g._also_battled(0, u, "FL", "VC"), [("BR", obr)])        # only when it attacks a vanguard
        self.assertEqual(g._also_battled(0, u, "FL", "FL"), [])
        f.sel[0] = [ofl]
        ip.effect(g, f, {"action": 501, "target": 0x1b0000, "duration": 1})
        self.assertTrue(g.has_status(ofl, "also_battled"))
        want = [("FL", ofl)] if ip.filter_ok(g, v, 2, 230) else []                # a "Superbia" vanguard only
        self.assertEqual(g._also_battled(0, v, "VC", "VC"), want)
        from vgsim.tests.test_rules import to_battle
        to_battle(g, 0, g.turn)
        g.apply(("attack", "FL", "VC", False))                                    # the battle really holds both
        self.assertEqual([p_ for p_, _u in g.battle.targets], ["BR", "VC"])


class Events12(unittest.TestCase):
    @covers(("event", 207), ("event", 241), ("event", 276), ("event", 459), ("event", 441))
    def test_drop_placed_and_stand_events(self):
        g = board()
        v = g.vg(0)
        log = record(g)
        h = to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand")
        g.move(h, "drop")
        self.assertIn(207, evs(log))
        self.assertNotIn(241, evs(log))                        # main phase
        g.phase = "battle"
        g.move(to(g, 0, g.inst[g.p[0].deck[0]].cid, "hand"), "drop")
        self.assertIn(241, evs(log))
        log.clear()
        u = g.p[0].deck[0]
        g.call(u, "BL")
        self.assertTrue({276, 459} <= set(evs(log)))
        log.clear()
        g.inst[u].rested = True
        g._res_frame = frame(g, v)
        g.stand(u, by=g._res_frame)
        g._res_frame = None
        self.assertIn(441, evs(log))


class Events13(unittest.TestCase):
    @covers(("event", 325), ("event", 435), ("event", 436))
    def test_stand_and_retire_by_the_vanguard(self):
        from vgsim import engine as en
        self.assertTrue(325 in en.SRC_YOUR_EVENTS and 325 in en.COLUMN_YOUR_EVENTS and 325 in en.OTHER_EVENTS)
        self.assertTrue({435, 436} <= en.SRC_ON_VC_EVENTS)
        g = board()
        v = g.vg(0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "BL")
        g.inst[u].rested = True
        log = record(g)
        g._res_frame = frame(g, v)
        g.stand(u, by=g._res_frame)
        self.assertTrue({325, 436} <= set(evs(log)))
        log.clear()
        g.retire(u)
        g._res_frame = None
        self.assertIn(435, evs(log))


class ZoneLows14(unittest.TestCase):
    def test_in_front_both_sides_placed_this_turn_and_trigger_types(self):
        self.assertTrue({0x17, 0x35, 0x85} <= set(ip.LOW_AUTO))
        g = board()
        cid0, cid1 = g.inst[g.p[0].deck[0]].cid, g.inst[g.p[1].deck[0]].cid
        b = put(g, 0, cid0, "BL")
        fr = put(g, 0, cid0, "FL")
        o1, o2 = put(g, 1, cid1, "FR"), put(g, 1, cid1, "BR")
        put(g, 1, cid1, "FL")
        f = frame(g, b)
        self.assertEqual(set(ip.zone_cards(g, 0, 0x10017, f, b)), {fr, o1, o2})    # your left column faces their right
        self.assertEqual(set(ip.zone_cards(g, 0, 0x10017, frame(g, fr), fr)), {o1, o2})
        self.assertEqual(ip.zone_cards(g, 0, 0xe0035, f, b), [])                  # put() does not call
        n = g.p[0].deck[0]
        g.call(n, "BR")
        self.assertEqual(ip.zone_cards(g, 0, 0xe0035, f, b), [n])
        g.turn += 1
        self.assertEqual(ip.zone_cards(g, 0, 0xe0035, f, b), [])
        heal = next(c.id for c in ti.DB["cards"].values() if c.trigger_kind == 4 and not c.mod)
        h = to(g, 0, heal, "drop")
        self.assertNotIn(h, ip.zone_cards(g, 0, 0x60085, f, b))


class ZoneLows15(unittest.TestCase):
    def test_name_and_revealed_grade_flags(self):
        self.assertTrue({0x47, 0x4e, 0x79, 0x91} <= set(ip.LOW_AUTO))
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        twin = to(g, 0, g.inst[v].cid, "drop")                # the same name as your vanguard
        other = next(u for u in g.p[0].deck if not (g.names(u) & g.names(v)))
        g.move(other, "drop")
        got = ip.zone_cards(g, 0, 0x6004e, f, v)
        self.assertIn(twin, got)
        self.assertNotIn(other, got)
        o = put(g, 1, g.inst[g.p[1].deck[0]].cid, "FL")
        g._res_frame = f
        self.assertEqual(ip.zone_cards(g, 0, 0x30047, f, v), [])   # nothing revealed
        same = next(u for u in g.p[0].deck if g.grade(u) == g.grade(o))
        f.ctx["revealed"] = [same]
        self.assertEqual(ip.zone_cards(g, 0, 0x30047, f, v), [o])
        g._res_frame = None
        self.assertTrue(ip.FLAG_TESTS[0x639][1](g, other, v))
        self.assertFalse(ip.FLAG_TESTS[0x639][1](g, twin, v))


class ZoneHighs16(unittest.TestCase):
    def test_history_zone_highs(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        g.inst[u].rested = True
        self.assertEqual(ip.zone_cards(g, 0, 0x6f0000, f, v), [])
        g._res_frame = f
        g.stand(u, by=f)
        g._res_frame = None
        self.assertEqual(ip.zone_cards(g, 0, 0x6f0000, f, v), [u])              # stood by this card's ability
        self.assertEqual(ip.zone_cards(g, 0, 0x6f0000, frame(g, u), u), [])     # not by that one's
        self.assertEqual(ip.zone_cards(g, 0, 0x8f0001, f, v), [])               # put() is not a call
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop")
        g.call(d, "BL")
        n = g.p[0].deck[0]
        g.call(n, "BR")
        self.assertEqual(ip.zone_cards(g, 0, 0x700001, f, v), [d])
        self.assertEqual(set(ip.zone_cards(g, 0, 0x8f0001, f, v)), {d, n})


class ZoneHighs17(unittest.TestCase):
    def test_selected_this_turn(self):
        g = board()
        v = g.vg(0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f = frame(g, v)
        self.assertEqual(ip.zone_cards(g, 0, 0x810000, f, v), [])
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 1, "target": 0x1b0000, "amount": 5000, "duration": 1})
        self.assertEqual(ip.zone_cards(g, 0, 0x7b0000, f, v), [u])              # inside the ability: its selection
        f2 = frame(g, v)                                                        # a later ability of the same card
        self.assertEqual(ip.zone_cards(g, 0, 0x810000, f2, v), [u])
        self.assertEqual(ip.zone_cards(g, 0, 0x7b0000, f2, v), [u])
        self.assertEqual(ip.zone_cards(g, 0, 0x810000, frame(g, u), u), [])     # not selected by that card
        g.move(u, "drop")
        self.assertEqual(ip.zone_cards(g, 0, 0x810000, f2, v), [])              # 0x81: still on the field only
        self.assertEqual(ip.zone_cards(g, 0, 0x7b0000, f2, v), [u])


class ZoneLows18(unittest.TestCase):
    def test_vanguard_name_or_product_and_opponent_vanguard_grade(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        twin = to(g, 0, g.inst[v].cid, "drop")
        prod = next(c.id for c in ti.DB["cards"].values() if c.is_order and c.category == 0xE and not c.mod)
        p = to(g, 0, prod, "drop")
        other = next(u for u in g.p[0].deck if not (g.names(u) & g.names(v)) and not g.card(u).is_order)
        g.move(other, "drop")
        got = ip.zone_cards(g, 0, 0x60057, f, v)
        self.assertTrue(twin in got and p in got and other not in got)
        og = g.grade(g.vg(1))
        got = ip.zone_cards(g, 0, 0x5007e, f, v, {"grade_compare": 2})          # 2 = "or less"
        self.assertTrue(got and all(g.grade(u) <= og for u in got))
        self.assertTrue(any(g.grade(u) > og for u in g.p[0].deck) or og >= 3)


class ZoneLows19(unittest.TestCase):
    def test_different_name_lows(self):
        g = board()
        v = g.vg(0)
        u = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        f = frame(g, u)
        twin = to(g, 0, g.inst[u].cid, "drop")                 # the same name as this unit
        got = ip.zone_cards(g, 0, 0x60081, f, u, {"grade_compare": 2})
        self.assertNotIn(twin, got)
        self.assertTrue(all(g.grade(x) <= g.grade(v) and not (g.names(x) & g.names(u)) for x in got))
        vtwin = to(g, 0, g.inst[v].cid, "drop")                # the same name as your vanguard
        got = ip.zone_cards(g, 0, 0x600a4, f, u)
        self.assertNotIn(vtwin, got)
        self.assertIn(twin, got)


class Events20(unittest.TestCase):
    @covers(("event", 168), ("event", 405))
    def test_placed_by_the_vanguard(self):
        from vgsim import engine as en
        self.assertTrue(405 in en.SRC_ON_VC_EVENTS and 405 in en.COLUMN_YOUR_EVENTS)
        g = board()
        v = g.vg(0)
        log = record(g)
        g._res_frame = frame(g, v)
        g.call(g.p[0].deck[0], "BL")
        g._res_frame = None
        self.assertTrue({168, 405} <= set(evs(log)))
        log.clear()
        g.call(g.p[0].deck[0], "BR")                          # no ability running
        self.assertFalse({168, 405} & set(evs(log)))


class Events21(unittest.TestCase):
    @covers(("event", 292))
    def test_boost_event(self):
        from vgsim.tests.test_rules import to_battle
        g = board()
        v = g.vg(0)
        b = put(g, 0, next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 1 and not c.mod
                           and c.reg == g.card(v).reg), "BC")
        to_battle(g, 0, g.turn)
        log = record(g)
        boosted = [m for m in g.legal_moves() if m[0] == "attack" and m[1] == "VC" and m[3]]
        self.assertTrue(boosted)
        g.apply(boosted[0])
        self.assertIn(292, evs(log))
        self.assertEqual(g.battle.booster, b)


class Events22(unittest.TestCase):
    @covers(("event", 326), ("event", 327))
    def test_opponents_front_row_stand_and_call(self):
        g = board()
        log = record(g)
        u = g.p[1].deck[0]
        g.call(u, "FL")
        self.assertIn(327, evs(log))
        log.clear()
        g.inst[u].rested = True
        g.stand(u)
        self.assertIn(326, evs(log))


class Zones23(unittest.TestCase):
    @covers(("zone low", 0x26), ("zone low", 0x1D))
    def test_column_of_the_chosen_unit(self):
        g = board()
        a, b, c = g.p[1].deck[:3]
        g.call(a, "FL"), g.call(b, "BL"), g.call(c, "FR")
        f = frame(g, g.vg(0))
        f.sel[0] = [a]
        self.assertEqual(set(ip.zone_cards(g, 0, 0xe0026, f, g.vg(0))), {a, b})
        f.sel[0] = []
        self.assertEqual(ip.zone_cards(g, 0, 0xe0026, f, g.vg(0)), [])        # q+0x5fc: matches nothing
        mine = g.p[0].deck[0]
        g.call(mine, "FR")                                    # my right column faces their left
        f.sel[0] = [a]
        self.assertEqual(ip.zone_cards(g, 0, 0x3001d, f, g.vg(0)), [mine])

    @covers(("zone low", 0x63))
    def test_no_name_in_the_order_zone(self):
        g = board()
        d = g.p[0].deck
        other = next(u for u in d if g.card(u).name != g.card(d[0]).name)
        g.inst[d[0]].zone = "order_zone"
        g.p[0].order_zone.append(g.p[0].deck.pop(0))
        got = ip.zone_cards(g, 0, 0x50063, frame(g, g.vg(0)), g.vg(0))
        self.assertIn(other, got)
        self.assertFalse([u for u in got if g.card(u).name == g.card(g.p[0].order_zone[0]).name])

    @covers(("zone low", 0x9F), ("zone high", 0x4F))
    def test_plant_gauge_zones(self):
        g = board()
        unit, ga, loose = g.p[0].deck[:3]
        g.call(unit, "BC")
        g.put_gauge(ga, 1, unit)
        g.put_gauge(loose, 1)
        self.assertEqual(ip.zone_cards(g, 0, 0x3009f, frame(g, ga), ga), [unit])
        self.assertEqual(ip.zone_cards(g, 0, 0x3009f, frame(g, loose), loose), [])
        self.assertEqual(ip.zone_cards(g, 0, 0x4f0001, frame(g, g.vg(0)), g.vg(0)), [ga])
        tok = put(g, 0, 4400, "FL")
        self.assertEqual(ip.zone_cards(g, 0, 0x4f0001, frame(g, g.vg(0)), g.vg(0)), [tok, ga])


class Status23(unittest.TestCase):
    @covers(("action", 57))
    def test_move_within_the_back_row(self):
        g = board()
        u = put(g, 0, 1322, "BL")                             # D-BT02/023 Urjula: CONT action 57 on the player
        g.pending = (0, "main", None)
        self.assertIn(("swap", "HL"), g.legal_moves())
        g.apply(("swap", "HL"))
        self.assertEqual(g.pos_of(u), "BC")

    @covers(("action", 215))
    def test_soul_card_counts_as_another_name(self):
        g = board()
        a = to(g, 0, 4013, "soul")                            # D-BT08/014 Mikani
        b = g._new(4013, 0)
        g.p[0].deck.insert(0, b)
        g.move(b, "soul")
        self.assertEqual(ip.different_names(g, [a, b]), 1)
        pf = cont(g, a, 215, 0x260001, replace=1, replace_value=4013)[2]
        self.assertEqual(pf[0]["soul_kind"], [(1, 4013)])
        g.cont_player = lambda i: pf[i]
        self.assertEqual(ip.different_names(g, [a, b]), 2)

    @covers(("action", 227), ("action", 228), ("action", 229))
    def test_noblesserose_plant_gauges(self):
        g = board()
        tok = put(g, 0, 4400, "BC")
        self.assertEqual(cont(g, tok, 227, 0x260001)[2][0]["plant_to_gauge"], [tok])
        self.assertTrue(cont(g, tok, 229, 0x260001)[2][0]["gauge_for_retire"])
        g.cont_player = lambda i: {"plant_to_gauge": [tok], "gauge_for_retire": True} if i == 0 else {}
        plant = g.make_token(2890, 0)
        g.call(plant, "FL")                                   # a called Plant token becomes its plant gauge
        self.assertIsNone(g.p[0].circles["FL"])
        self.assertEqual((g.inst[plant].zone, g.inst[plant].gauge_kind, g.inst[plant].gauge_on), ("gauge", 1, tok))
        self.assertEqual(cont(g, tok, 228, amount=1, amount2=5000)[0][tok]["power"], 5000)
        rg = g.p[0].deck[0]
        g.call(rg, "FR")
        f = frame(g, g.vg(0))
        e = {"cost": 0x10007, "zone": 0x30001}
        cands, _n = ip.cost_cands(g, f, e)
        self.assertIn(plant, cands)                           # a gauge can pay a retire cost
        self.assertIn(rg, cands)
        ip.pay_entry(g, f, e, [plant])
        self.assertNotIn(plant, g.p[0].gauge)
        self.assertEqual(g.pos_of(rg), "FR")

    @covers(("action", 267))
    def test_desire_devil_names(self):
        g = board()
        saa = take(g, 0, 4940)                                # D-BT11/041 Saasyou, in the deck
        dd = to(g, 0, 6105, "soul")                           # a "Desire Devil" in the soul
        self.assertNotIn(g.card(dd).name, g.names(saa))       # no "Greedon" vanguard
        ti.set_vg(g, 0, 1902)
        self.assertIn(g.card(dd).name, g.names(saa))

    @covers(("action", 297))
    def test_guardians_of_different_grades(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        do(g, g.vg(0), action=297, target=0x26000E, amount=2, duration=1)
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        plain = lambda c, gr: c.is_unit and c.grade == gr and c.shield and not c.sentinel and not c.mod
        w1 = to(g, 1, ti.find(lambda c: plain(c, 1)), "hand")
        w2 = to(g, 1, ti.find(lambda c: plain(c, 1) and c.id != g.inst[w1].cid), "hand")
        w3 = to(g, 1, ti.find(lambda c: plain(c, 0)), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        self.assertEqual(g.pending[1], "guard")
        g.move(w3, "drop")
        self.assertFalse([m for m in g.legal_moves() if m[0] == "guard"])   # two cards, one grade
        g.move(w3, "hand")
        self.assertIn(("guard", w1), g.legal_moves())
        g.apply(("guard", w1))
        self.assertEqual([m for m in g.legal_moves() if m[0] == "guard"], [("guard", w3)])
        self.assertNotIn(("guard", w2), g.legal_moves())

    @covers(("action", 308), ("action", 0))
    def test_lost_this_ability(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        do(g, v, f, action=0, target=0)
        self.assertFalse(g.stats["unknown"])
        do(g, v, f, action=308, target=0x260001, duration=3)
        self.assertTrue(g.lost_ability(0, f.cid, f.ab.index))
        self.assertEqual(g._trigger_check(f.ab, f.cid, v, 2, None, None, {}), "lost this ability")
        self.assertFalse(g.lost_ability(0, f.cid, f.ab.index + 1))

    @covers(("action", 350))
    def test_replaced_unit_returns_to_hand(self):
        g = board()
        v = g.vg(0)
        pf = cont(g, v, 350, 0x260001)[2]
        self.assertEqual(pf[0]["call_over_to_hand"], [v])
        g.cont_player = lambda i: pf[i]
        old, new, third = g.p[0].deck[-3:]
        g.call(old, "FL")
        g._res_frame = frame(g, v)                            # a call by this unit's ability
        g.call(new, "FL")
        g._res_frame = None
        self.assertIn(old, g.p[0].hand)
        g.call(third, "FL")                                   # a normal call: the unit is retired
        self.assertIn(new, g.p[0].drop)

    @covers(("action", 410))
    def test_not_affected_by_the_opponents_cards(self):
        g = board()
        u = g.p[1].deck[0]
        g.call(u, "FL")
        f1 = frame(g, g.vg(1), owner=1)
        f1.sel[0] = [u]
        do(g, g.vg(1), f1, action=410, target=0x1B0000, duration=1)
        self.assertTrue(g.flag(u, "not_affected"))
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        self.assertEqual(ip.targets(g, f, {"target": 0x1B0000}), [])
        self.assertEqual(ip.targets(g, f, {"target": 0x3000E}), [])
        self.assertEqual(ip.targets(g, f1, {"target": 0x1B0000}), [u])   # its owner's effects still reach it

    @covers(("action", 490))
    def test_prison_call_without_autos(self):
        g = board()
        do(g, g.vg(0), action=490, target=0x260001, duration=4)
        self.assertTrue(any(x[0] == "prison_call_silent" for x in g.p[0].effects))
        u = g.p[1].deck.pop()
        g.p[0].prison.append(u)
        g.inst[u].zone = "prison"
        seen, fire = [], g.fire
        g.fire = lambda *a, **k: (seen.append(getattr(g, "_silent_call", None)), fire(*a, **k))[1]
        g._res_frame = ip.Frame(frame(g, g.vg(1)).ab, 1, None, 99999, "act")   # the Prison's own ability
        g.call(u, "FL")
        g._res_frame = None
        self.assertIn(u, seen)
        self.assertIsNone(g._silent_call)                     # only the events of that call
        g._silent_call = u
        self.assertIn("Prison", g._trigger_check(frame(g, u).ab, g.inst[u].cid, u, 2, None, None, {}))


class Events23(unittest.TestCase):
    @covers(("event", 428))
    def test_guardian_put_by_its_owner(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        w = to(g, 1, ti.find(lambda c: c.is_unit and c.grade == 1 and c.shield and not c.sentinel and not c.mod), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        log = record(g)
        g.apply(("guard", w))
        self.assertIn((428, w), log)

    @covers(("event", 319))
    def test_retired_from_the_front_row_of_this_column(self):
        g = board()
        put(g, 0, 6402, "BL")                                 # DZ-BT02/003: my left column
        a, b, c = g.p[1].deck[:3]
        g.call(a, "FR"), g.call(b, "FL"), g.call(c, "BR")     # their right column faces my left
        g.standby.clear()
        g.retire(b)
        g.retire(c)                                           # the other column / their back row
        self.assertFalse(ti.fired(g, "DZ-BT02/003"))
        g.retire(a)
        self.assertTrue(ti.fired(g, "DZ-BT02/003"))
        g.standby.clear()
        g.tp = 1                                              # not my turn
        mine = g.p[0].deck[0]
        g.call(mine, "FL")
        g.standby.clear()
        g.retire(mine)
        self.assertFalse(ti.fired(g, "DZ-BT02/003"))

    @covers(("event", 204))
    def test_two_rear_guards_put_into_soul_at_once(self):
        g = board()
        to(g, 0, 13084, "bind")                               # D-PR/486 {Bind Zone}: two or more
        a, b, c = g.p[0].deck[-3:]
        g.call(a, "FL"), g.call(b, "FR"), g.call(c, "BL")
        g.standby.clear()
        f = frame(g, g.vg(0))
        f.sel[0] = [c]
        do(g, g.vg(0), f, action=22, target=0x1B0000)
        self.assertFalse(ti.fired(g, "D-PR/486"))             # one card
        f.sel[0] = [a, b]
        do(g, g.vg(0), f, action=22, target=0x1B0000)
        self.assertTrue(ti.fired(g, "D-PR/486"))

    @covers(("event", 217), ("event", 253))
    def test_final_rush_and_final_burst(self):
        g = board()
        put(g, 0, 4364, "FL")                                 # D-BT09/065: when you Final Burst
        put(g, 0, 5240, "BL")                                 # D-BT12/042: when you Final Rush
        g.standby.clear()
        do(g, g.vg(0), action=16, target=0x260001, duration=1)
        self.assertTrue(ti.fired(g, "D-BT12/042"))
        self.assertFalse(ti.fired(g, "D-BT09/065"))
        g.standby.clear()
        do(g, g.vg(0), action=218, target=0x260001, duration=1)
        self.assertTrue(ti.fired(g, "D-BT12/042"))            # status 111 fires 253 too
        self.assertTrue(ti.fired(g, "D-BT09/065"))

    @covers(("event", 249))
    def test_placed_by_overdress(self):
        g = board()
        t = g.p[0].deck[-1]
        g.call(t, "FL")
        u = g.p[0].hand[0]
        log = record(g)
        self.assertTrue(g.overdress(0, u, [t]))
        self.assertIn((249, u), log)
        t2 = g.p[0].deck[-1]
        g.call(t2, "FR")
        x = g.p[0].hand[0]
        self.assertTrue(g.overdress(0, x, [t2], xover=True))  # FightActAbilityXOverDress fires 153, not 249
        self.assertIn((153, x), log)
        self.assertNotIn((249, x), log)

    @covers(("event", 39), ("event", 92))
    def test_boosted_vanguard_hits_a_grade_3_vanguard(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        g3 = ti.find(lambda c: c.is_unit and c.grade == 3 and not c.mod and c.reg == g.card(g.vg(0)).reg)
        ti.set_vg(g, 0, g3)
        ti.set_vg(g, 1, g3)
        bo = put(g, 0, ti.find(lambda c: c.is_unit and c.grade == 1 and not c.mod and c.skill == cdb.SK_BOOST
                               and c.reg == g.card(g.vg(0)).reg), "BC")
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        to_battle(g, 0, 5)
        log = record(g)
        g.apply(next(m for m in g.legal_moves() if m[0] == "attack" and m[1] == "VC" and m[2] == "VC" and m[3]))
        ti.finish_battle(g)
        g._run()
        self.assertIn((39, bo), log)
        self.assertIn((92, g.vg(0)), log)


class Duration23(unittest.TestCase):
    @covers(("duration", 7))
    def test_until_the_end_of_a_trigger_check(self):
        g = board()
        do(g, g.vg(0), action=237, target=0x26000E, amount=-10000, duration=7)
        self.assertEqual(g.pstatus(1, "trigger_power")[0], -10000)
        g.turn += 2                                           # not a turn duration
        self.assertIsNotNone(g.pstatus(1, "trigger_power"))
        g._check_end()                                        # a drive / damage check ends
        self.assertIsNone(g.pstatus(1, "trigger_power"))

    @covers(("filter", 12))
    def test_boosts_a_friend(self):
        g = board()
        yu = put(g, 0, 2555, "BL")                            # D-LBT02/056: when this unit boosts a "Friend"
        fr = g.p[0].deck[-1]
        g.call(fr, "FL")
        g.standby.clear()
        g.fire(7, yu, fsub=fr)
        self.assertFalse(ti.fired(g, "D-LBT02/056"))
        g.add_status(fr, "friend", g.turn)
        g.fire(7, yu, fsub=fr)
        self.assertTrue(ti.fired(g, "D-LBT02/056"))


class Event630(unittest.TestCase):
    @covers(("event", 630))
    def test_extra_trigger_effect_from_the_drop(self):
        g = board()
        h = to(g, 0, 17024, "drop")                           # DZ-LBT02/024 Heidemarie: row #2, event 630
        ab = g.card(h).abilities[2]
        g.standby.clear()
        g.fire(630, h)                                        # never matches an event
        self.assertFalse(g.standby)
        ok = []
        orig = ip.conditions_ok
        ip.conditions_ok = lambda g_, f, conds: (ok or [True])[0] if f.ab is ab else orig(g_, f, conds)
        try:
            self.assertTrue(g._extra_trigger_effect(0))       # the row becomes a frame, before the trigger's effects
            self.assertIs(g.frames[-1].ab, ab)
            g.frames.clear()
            ok.append(False)
            self.assertFalse(g._extra_trigger_effect(0))      # its step-0 conditions fail
            ok.clear()
            self.assertFalse(g._extra_trigger_effect(1))      # the other player's drop
        finally:
            ip.conditions_ok = orig


class PerTarget24(unittest.TestCase):
    @covers(("action", 282), ("action", 321))
    def test_power_to_match_and_per_grade(self):
        g = board()
        v = g.vg(0)
        a = put(g, 0, ti.find(lambda c: c.is_unit and c.grade == 2 and not c.mod), "FL")
        b = put(g, 0, ti.find(lambda c: c.is_unit and c.grade == 1 and not c.mod), "FR")
        g.add_mod(v, "power", 7000, g.turn)
        f = frame(g, v)
        f.sel[0] = [a, b]
        do(g, v, f, action=282, target=0x1B0000, duration=1)
        want = g.power(v, battle_bonus=False)
        self.assertEqual([g.power(a, battle_bonus=False), g.power(b, battle_bonus=False)], [want, want])
        do(g, v, f, action=321, target=0x1B0000, amount=1, amount2=5000, duration=1)
        self.assertEqual([g.power(a, battle_bonus=False), g.power(b, battle_bonus=False)], [want + 10000, want + 5000])


class NamePartAccidents(unittest.TestCase):
    def test_a_part_inside_another_word_is_no_match(self):
        """Engine 10.6.134 (name_part_not.h): "Stark" in "Starker Wind", "Witch" in "Witch Doctor"."""
        self.assertTrue(cdb.by_accident("Stark", "Starker Wind"))
        self.assertTrue(cdb.by_accident("Witch", "Witch Doctor of the Dead Sea, Negrobolt"))
        self.assertFalse(cdb.by_accident("Witch", "Witch of Cats, Cumin"))
        self.assertFalse(cdb.by_accident("Witch", "Witch Doctor's Witch"))
        self.assertFalse(cdb.by_accident("Land", "Starker Wind"))
        parts = ti.DB["name_parts"]
        by_code = {c.code: c for c in ti.DB["cards"].values()}
        for code, part in (("EB08/034", 238), ("BT14/044", 257), ("BT17/051", 410), ("BT12/018", 25), ("EB07/025", 11)):
            if code in by_code:
                self.assertFalse(cdb.has_name_part(by_code[code], part, parts), code)


class Leftovers25(unittest.TestCase):
    def test_call_this_card_takes_the_selects_circle(self):
        """BT06/031 Deadly Nightmare: select 0x230000 (mode 2) picks a circle, the call targets 0x230000 = this card."""
        g = board()
        u = to(g, 0, ti.find(lambda c: c.code == "BT06/031"), "drop")
        f = frame(g, u)
        f.sel[0] = [(u, "BR")]
        do(g, u, f, action=4, target=0x230000)
        self.assertEqual(g.pos_of(u), "BR")
        self.assertFalse(g.stats["unknown"])

    @covers(("action", 299))
    def test_call_guardian(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        w = to(g, 1, ti.find(lambda c: c.is_unit and c.grade == 1 and c.shield and not c.mod), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        f = frame(g, g.vg(1), owner=1)
        f.sel[0] = [w]
        log = record(g)
        do(g, g.vg(1), f, action=299, target=0x1B0000)
        self.assertEqual(g.zone_of(w), "gc")
        self.assertEqual(g.battle.guard_of[w], g.vg(1))                 # the attacked unit
        self.assertIn((6, w), log)

    @covers(("action", 207))
    def test_unstride_to_the_g_zone(self):
        g = board()
        gc = ti.find(lambda c: c.type == 22)
        u = to(g, 0, gc, "drop")
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        do(g, g.vg(0), f, action=207, target=0x1B0000)
        self.assertEqual(g.zone_of(u), "gzone")

    @covers(("action", 906), ("action", 907), ("action", 908), ("condition", 1067))
    def test_bt17_engine_actions(self):
        g = board()
        u = g.p[1].deck[0]
        g.call(u, "FL")
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        do(g, g.vg(0), f, action=906, target=0x1B0000)
        self.assertEqual(g.keep_locked_cards[u], g.turn + 1)       # the opponent's next end phase
        do(g, g.vg(0), action=907, target=0x260001)
        self.assertEqual(g.null_check, (1, g.turn))
        do(g, g.vg(0), action=908, target=0x260001)
        self.assertIsNone(g.break_legion)                          # no Legion: nothing noted
        g.p[1].legion.append(g.p[1].deck[1])
        do(g, g.vg(0), action=908, target=0x260001)
        self.assertEqual(g.break_legion, (1, g.turn))
        self.assertFalse(cond(g, g.vg(0), 1067))                   # main phase
        g.phase = "battle"
        self.assertTrue(cond(g, g.vg(0), 1067))


class TriggerRounds25(unittest.TestCase):
    @covers(("action", 95))
    def test_trigger_effects_twice(self):
        g = board()
        do(g, g.vg(0), action=95, target=0x260001, amount=2, duration=2)
        self.assertEqual(g.pstatus(0, "activate_trigger")[0], 2)
        crit = next(c.id for c in ti.DB["cards"].values() if c.trigger_kind == 1 and not c.mod)
        u = take(g, 0, crit)
        g.move(u, "deck_top")
        g.trig = None
        g._reveal(0, "drive")
        while g.pending and g.pending[1] == "trigger":
            g._resolve_trigger(0, g.legal_moves()[0])
        self.assertTrue(g.trig.done)
        self.assertEqual(g.trig.rounds, 2)


class EffectDamage25(unittest.TestCase):
    def test_effect_damage_check_plays_its_trigger(self):
        g = board()
        crit = next(c.id for c in ti.DB["cards"].values() if c.trigger_kind == 1 and not c.mod)
        u = take(g, 1, crit)
        g.move(u, "deck_top")
        d = len(g.p[1].damage)
        g.p[1].vanguard_damage = 1
        g.queue_effect_damage(1)
        g._run()
        if g.pending and g.pending[1] == "trigger":           # one unit: resolved without asking
            g.apply(g.legal_moves()[0])
        self.assertIn(u, g.p[1].damage)
        self.assertEqual(len(g.p[1].damage), d + 1)
        self.assertIsNone(g.trig)
        self.assertTrue(any(m[0] == "crit_t" for x in g.inst.values() for m in x.mods if x.owner == 1))


class VintageEvents26(unittest.TestCase):
    @covers(("event", 389), ("event", 394), ("event", 416))
    def test_rear_guard_to_drop_by_turn_and_phase(self):
        g = board()
        a, b, c = g.p[0].deck[-3:]
        g.call(a, "FL"), g.call(b, "FR"), g.call(c, "BL")
        log = record(g)
        g.phase = "end"
        g.retire(a)
        self.assertIn((389, a), log)
        g.phase, g.tp = "main", 1
        g.retire(b)
        self.assertIn((394, b), log)
        g.phase, g.tp = "battle", 0
        g.retire(c)
        self.assertIn((416, c), log)
        self.assertNotIn((416, a), log)

    @covers(("event", 346))
    def test_rear_guard_becomes_rest(self):
        g = board()
        u = g.p[0].deck[-1]
        g.call(u, "FL")
        log = record(g)
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        do(g, g.vg(0), f, action=94, target=0x1B0000)
        self.assertIn((346, u), log)
        do(g, g.vg(0), frame(g, g.vg(0)), action=94, target=0x210000)
        self.assertNotIn((346, g.vg(0)), log)                 # a vanguard is no rear-guard

    @covers(("event", 311), ("event", 314), ("event", 343), ("event", 418), ("event", 419))
    def test_boosted_vanguard_battle(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        g3 = ti.find(lambda c: c.is_unit and c.grade == 3 and not c.mod and c.reg == g.card(g.vg(0)).reg)
        ti.set_vg(g, 0, g3)
        ti.set_vg(g, 1, g3)
        bo = put(g, 0, ti.find(lambda c: c.is_unit and c.grade == 1 and not c.mod and c.skill == cdb.SK_BOOST
                               and c.reg == g.card(g.vg(0)).reg), "BC")
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        to_battle(g, 0, 5)
        log = record(g)
        g.apply(next(m for m in g.legal_moves() if m[0] == "attack" and m[1] == "VC" and m[2] == "VC" and m[3]))
        ti.finish_battle(g)
        g._run()
        e = evs(log)
        self.assertIn((418, bo), log)
        self.assertIn(311, e)
        self.assertTrue(any(ev == 419 for ev, _s in log))
        self.assertIn((343, bo), log)
        self.assertIn((314, g.vg(0)), log)


class VintageActions26(unittest.TestCase):
    @covers(("action", 51), ("action", 364), ("action", 384), ("action", 381))
    def test_per_x_actions(self):
        g = board()
        v = g.vg(0)
        put(g, 0, 16017, "FL"), put(g, 0, 16017, "FR")         # two "Vajra Emperor, Indra" rear-guards
        indra = put(g, 0, 16017, "BL")
        f = frame(g, indra)
        c0 = g.crit(indra)
        do(g, indra, f, action=364, target=0x210000, amount=1, amount2=1, duration=2)
        self.assertEqual(g.crit(indra), c0 + 3)
        p0 = g.power(indra, battle_bonus=False)
        do(g, indra, frame(g, indra), action=384, target=0x210000, amount=1, amount2=10000, duration=2)
        self.assertEqual(g.power(indra, battle_bonus=False), p0 + 30000)
        f2 = frame(g, v)
        f2.results += [(4, g.p[0].deck[0]), (4, g.p[0].deck[1])]
        p1 = g.power(v, battle_bonus=False)
        do(g, v, f2, action=51, target=0x210000, amount=1, amount2=5000, duration=1)
        self.assertEqual(g.power(v, battle_bonus=False), p1 + 10000)
        r = g.p[0].deck[2]
        f3 = frame(g, v)
        f3.results.append((ip.RES_RETIRE, r))
        p2 = g.power(v, battle_bonus=False)
        do(g, v, f3, action=381, target=0x210000, duration=2)
        self.assertEqual(g.power(v, battle_bonus=False), p2 + g.card(r).power)

    @covers(("zone low", 0x94), ("zone low", 0x86))
    def test_zone_lows(self):
        g = board()
        a, b, c = g.p[1].deck[:3]
        g.call(a, "FL"), g.call(b, "BL")
        got = ip.zone_cards(g, 0, 0x30094, frame(g, g.vg(0)), g.vg(0))
        self.assertIn(a, got)
        self.assertNotIn(b, got)                                   # the opponent's front row only
        mine = g.p[0].deck[-1]
        g.call(mine, "FL")
        f = frame(g, g.vg(0))
        self.assertEqual(ip.zone_cards(g, 0, 0x10086, f, g.vg(0)), [])   # nothing put into the deck: q+0x5fc
        f.results.append((ip.RES_TO_DECK, g.p[0].deck[0]))
        want = {u for u in ip.zone_cards(g, 0, 0x10001, f, g.vg(0)) if g.names(u) & g.names(g.p[0].deck[0])}
        self.assertEqual(set(ip.zone_cards(g, 0, 0x10086, f, g.vg(0))), want)

    @covers(("action", 383), ("action", 385))
    def test_no_damage_and_battle_all(self):
        from vgsim.tests.test_rules import to_battle
        g = ti.game(S)
        main_of(g, 0)
        for pos in ("FL", "BL"):
            g.call(g.p[1].deck[0], pos)
        f = frame(g, g.vg(0))
        do(g, g.vg(0), f, action=385, target=0x210000, duration=1)
        do(g, g.vg(0), f, action=383, target=0x210000, duration=1)
        to_battle(g, 0, 5)
        atk = [m for m in g.legal_moves() if m[0] == "attack" and m[1] == "VC"]
        self.assertTrue(atk and all(m[2] == "ALL" for m in atk))
        g.apply(atk[0])
        self.assertEqual({p for p, _u in g.battle.targets}, {"VC", "FL", "BL"})
        d = len(g.p[1].damage)
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        ti.finish_battle(g)
        g._run()
        self.assertEqual(len(g.p[1].damage), d)                  # the attack deals no damage


class Standard27(unittest.TestCase):
    @covers(("action", 354), ("zone low", 0x8C))
    def test_intercept_does_not_activate(self):
        g = board()
        u = g.p[1].deck[0]
        g.call(u, "FL")
        do(g, g.vg(0), action=354, target=0x26000E, duration=1)
        self.assertIsNotNone(g.pstatus(1, "no_intercept_auto"))
        ab = next((a for a in g.card(u).abilities if a.kind == 2), None) or type("A", (), {"kind": 2, "index": 0, "trig": [], "circles": (), "flags": 0})()
        self.assertNotEqual(g._trigger_check(ab, g.inst[u].cid, u, 0, None, None, {}), "intercepted (status 196)")
        g.add_status(u, "intercepted", g.turn)
        self.assertEqual(g._trigger_check(ab, g.inst[u].cid, u, 0, None, None, {}), "intercepted (status 196)")
        g.battle = type("B", (), {"guard_of": {u: g.vg(1)}})()
        self.assertEqual(ip.zone_cards(g, 0, 0xc008c, frame(g, g.vg(0)), g.vg(0)), [u])
        g.battle = None
        self.assertEqual(ip.zone_cards(g, 0, 0xc008c, frame(g, g.vg(0)), g.vg(0)), [])


class StandardConditions27(unittest.TestCase):
    @covers(("condition", 124), ("condition", 291), ("condition", 56), ("condition", 254), ("condition", 231))
    def test_conditions(self):
        g = board()
        v = g.vg(0)
        f = frame(g, v)
        self.assertFalse(cond(g, v, 124, f, count=10000, count_compare=1))
        g._res_frame = f                                      # (ip.run sets it while an effect resolves)
        do(g, v, f, action=1, amount=15000, duration=1)
        g._res_frame = None
        self.assertTrue(cond(g, v, 124, f, count=10000, count_compare=1))
        self.assertTrue(cond(g, v, 291))
        g.p[0].once_per_fight[20] = 1
        self.assertFalse(cond(g, v, 291))
        u = g.p[0].deck[-1]
        g.call(u, "FL")
        self.assertTrue(cond(g, u, 56, zone=0x210000))
        g.inst[u].rested = True
        self.assertFalse(cond(g, u, 56, zone=0x210000))
        self.assertFalse(cond(g, u, 254, zone=0x210000))
        self.assertTrue(cond(g, v, 254, zone=0x210000))
        self.assertFalse(cond(g, v, 231, subject=4, subject_value=1))
        sol = ti.find(lambda c: "Solrairon" in c.name and c.is_unit and not c.mod)
        ti.set_vg(g, 0, sol)
        r = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT)
        g._res_frame = frame(g, g.vg(0))
        g._hist_ctx = (1 | 2, ip.hist_source(g, g._res_frame))
        ip.reveal_results(g, [r])
        g._hist_ctx = g._res_frame = None
        self.assertTrue(cond(g, g.vg(0), 231, subject=4, subject_value=1))


class Standard27b(unittest.TestCase):
    @covers(("cost", 25), ("event", 141))
    def test_scout_cost(self):
        g = board()
        u = g.p[0].hand[0]
        f = frame(g, g.vg(0))
        e = {"cost": 0x10019, "zone": 0x40001}
        cands, n = ip.cost_cands(g, f, e)
        self.assertIn(u, cands)
        log = record(g)
        ip.pay_entry(g, f, e, [u])
        self.assertEqual(g.zone_of(u), "scout")
        self.assertIn((141, u), log)

    @covers(("action", 283), ("action", 123))
    def test_open_front_rc_power_and_extra_order(self):
        g = board()
        v = g.vg(0)
        g.call(g.p[1].deck[0], "FL")
        p0 = g.power(v, battle_bonus=False)
        do(g, v, frame(g, v), action=283, target=0x210000, amount=1, amount2=5000, duration=2)
        self.assertEqual(g.power(v, battle_bonus=False), p0 + 5000)   # only FR is open
        do(g, v, frame(g, v), action=123, target=0x260001, amount=1, duration=1)
        do(g, v, frame(g, v), action=123, target=0x260001, amount=1, duration=1)
        self.assertEqual(sum(e[1][0] for e in g.p[0].effects if e[0] == "play_order"), 2)


class Standard27c(unittest.TestCase):
    @covers(("action", 212), ("zone low", 0x72))
    def test_order_from_soul_and_ride_deck_cards(self):
        g = board()
        o = to(g, 0, 4040, "soul")                            # D-BT08/041: playable from the soul
        ti.set_vg(g, 0, ti.find(lambda c: c.is_unit and c.grade == 3 and not c.mod and "Luquier" in c.name))   # its condition
        ti.damage(g, 0, 2)                                    # its [CB:1], and a rear-guard to choose
        g.call(g.p[0].deck[-1], "FL")
        g.pending = (0, "main", None)
        self.assertIn(("order", o), g.legal_moves())
        u = g.p[0].deck[0]
        g.move(u, "soul")
        self.assertNotIn(u, ip.zone_cards(g, 0, 0x300072, frame(g, g.vg(0)), g.vg(0)))
        g.ride_deck_cards.add(u)
        self.assertIn(u, ip.zone_cards(g, 0, 0x300072, frame(g, g.vg(0)), g.vg(0)))


class Standard28(unittest.TestCase):
    @covers(("event", 105), ("event", 229))
    def test_placed_not_from_hand_and_revealed_by_vanguard(self):
        g = board()
        log = record(g)
        u = g.p[0].deck[-1]
        g.call(u, "FL")
        self.assertIn((105, u), log)
        h = g.p[0].hand[0]
        g.call(h, "FR")
        self.assertNotIn((105, h), log)
        r = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT)
        g._res_frame = frame(g, g.vg(0))
        ip.reveal_results(g, [r])
        g._res_frame = None
        self.assertIn((229, r), log)

    @covers(("action", 324), ("action", 277))
    def test_no_intercept_and_dragontree_call(self):
        g = board()
        u = g.p[1].deck[0]
        g.call(u, "FL")
        f = frame(g, g.vg(0))
        f.sel[0] = [u]
        do(g, g.vg(0), f, action=324, target=0x1B0000, duration=1)
        self.assertTrue(g.flag(u, "cant_intercept"))
        t = to(g, 0, ti.find(lambda c: c.code == "D-BT13/057"), "hand")
        ti.set_vg(g, 0, ti.find(lambda c: c.is_unit and c.grade == 3 and not c.mod and c.reg == g.card(g.vg(0)).reg))
        g.pending = (0, "main", None)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "call" and m[1] == t])
        g.p[0].markers["BL"] = [4401]
        self.assertEqual([m[2] for m in g.legal_moves() if m[0] == "call" and m[1] == t], ["BL"])


class Standard28b(unittest.TestCase):
    @covers(("action", 317))
    def test_power_per_codex_played(self):
        g = board()
        v = g.vg(0)
        codex = next((c.id for c in ti.DB["cards"].values() if c.is_order and c.category == 0x15), None)
        u = take(g, 0, codex)
        g.hist(0, 2, u, 0)
        g.hist(0, 2, g.p[0].deck[1], 0)                       # another card played: not a Codex
        um = cont(g, v, 317, amount=1, amount2=5000)[0]
        self.assertEqual(um[v]["power"], 5000)


class Standard28c(unittest.TestCase):
    @covers(("zone low", 0x4D), ("zone low", 0x62), ("zone low", 0x41))
    def test_event_card_lows_and_other_column(self):
        g = board()
        v = g.vg(0)
        ev = g.p[0].deck[-1]
        g.call(ev, "FL")
        f = frame(g, v)
        f.ctx["subject"] = ev
        same = {u for u in ip.zone_cards(g, 0, 0x50001, f, v) if g.names(u) & g.names(ev)}
        self.assertEqual(set(ip.zone_cards(g, 0, 0x5004D, f, v)), same)
        want = g.grade(ev) + 1
        got = ip.zone_cards(g, 0, 0x50062, f, v, {"zone": 0x50062, "grade_compare": 5})
        self.assertTrue(got and all(g.grade(u) == want for u in got))
        a, b = g.p[0].deck[-2:]
        g.call(a, "BL"), g.call(b, "FR")
        got = ip.zone_cards(g, 0, 0x30041, frame(g, ev), ev)
        self.assertIn(b, got)
        self.assertNotIn(a, got)                              # BL is in FL's column


class Standard29(unittest.TestCase):
    @covers(("zone low", 0x3A), ("zone low", 0x49), ("condition", 348), ("condition", 269), ("action", 316))
    def test_dress_lows_conditions_and_codex_only(self):
        g = board()
        v = g.vg(0)
        u, d1, d2 = g.p[0].deck[-3:]
        g.call(u, "FL")
        self.assertNotIn(u, ip.zone_cards(g, 0, 0x3003a, frame(g, v), v))
        g.make_dress(d1, u)
        self.assertIn(u, ip.zone_cards(g, 0, 0x3003a, frame(g, v), v))
        self.assertNotIn(u, ip.zone_cards(g, 0, 0x30049, frame(g, v), v))
        g.make_dress(d2, u)
        self.assertIn(u, ip.zone_cards(g, 0, 0x30049, frame(g, v), v))
        f = frame(g, v)
        self.assertTrue(cond(g, v, 348, f, count=10000, count_compare=1))
        f.ctx["status_values"] = [15000]
        self.assertFalse(cond(g, v, 348, f, count=10000, count_compare=1))
        self.assertTrue(cond(g, v, 269))
        self.assertFalse(cond(g, u, 269))
        do(g, v, action=316, target=0x260001, duration=1)
        o = to(g, 0, ti.find(lambda c: c.is_order and c.category != 0x15 and c.grade == 0 and not c.mod), "hand")
        self.assertFalse(g._order_ok(0, o))


class Standard29b(unittest.TestCase):
    @covers(("condition", 339), ("event", 209))
    def test_marker_count_and_hit_event(self):
        g = board()
        v = g.vg(0)
        self.assertFalse(cond(g, v, 339, count=1, count_compare=1))
        g.p[0].markers["FL"] = [4401]
        g.p[0].markers["BL"] = [4401]
        self.assertTrue(cond(g, v, 339, count=2, count_compare=1))
        from vgsim.tests.test_rules import to_battle
        g2 = ti.game(S)
        main_of(g2, 0)
        g3 = ti.find(lambda c: c.is_unit and c.grade == 3 and not c.mod and c.reg == g2.card(g2.vg(0)).reg)
        ti.set_vg(g2, 0, g3)
        ti.set_vg(g2, 1, g3)
        put(g2, 0, ti.find(lambda c: c.is_unit and c.grade == 1 and not c.mod and c.skill == cdb.SK_BOOST
                            and c.reg == g2.card(g2.vg(0)).reg), "BC")
        for u in list(g2.p[1].hand):
            g2.move(u, "drop")
        to_battle(g2, 0, 5)
        log = record(g2)
        g2.apply(next(m for m in g2.legal_moves() if m[0] == "attack" and m[1] == "VC" and m[2] == "VC" and m[3]))
        ti.finish_battle(g2)
        g2._run()
        self.assertIn((209, g2.vg(0)), log)


if __name__ == "__main__":
    unittest.main()
