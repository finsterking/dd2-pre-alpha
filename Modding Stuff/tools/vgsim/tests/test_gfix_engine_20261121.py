"""2026-11-21 gfix-engine pieces (G test engine, DD2_G_TEST), mirrored in vgsim.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gfix_engine_20261121
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _spy(g):
    fired = []
    real = g.fire
    g.fire = lambda ev, *x, **k: (fired.append((ev, x[0] if x else None, k.get("player"))), real(ev, *x, **k))[1]
    return fired, real


class OppRetired955(unittest.TestCase):
    """B7 (gfix-engine-2): number 955 = the OPPONENT's cards this resolution retired (G-FC02/003 #1)."""
    @ti.covers(("number", 955))
    def test_955(self):
        g = SimpleNamespace(inst={1: SimpleNamespace(owner=0), 2: SimpleNamespace(owner=1), 3: SimpleNamespace(owner=1)})
        f = SimpleNamespace(owner=0, holder=None, ab=None,
                            results=[(ip.RES_RETIRE, 1), (ip.RES_RETIRE, 2), (ip.RES_RETIRE, 3), (4, 2)])
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.dyn_count(g, f, 955), 2)
            self.assertEqual(ip.dyn_count(g, f, 952), 1)
        with mock.patch.object(ip, "g_test", return_value=False):
            self.assertEqual(ip.dyn_count(g, f, 955), 955)


class ToDamage954(unittest.TestCase):
    """E1: event 1954 = this card is put into the damage zone (G-BT09/046 Machariel #0)."""

    @ti.covers(("event", 1954))
    def test_this_card_to_damage(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a = g.p[0].hand[0]
        self.assertIn(1954, E.SELF_EVENTS)
        fired, real = _spy(g)
        with mock.patch.object(ip, "g_test", return_value=True):
            g.move(a, "damage")
        g.fire = real
        self.assertIn((1954, a, None), fired)

    def test_off_without_g_test(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a = g.p[0].hand[0]
        fired, real = _spy(g)
        with mock.patch.object(ip, "g_test", return_value=False):
            g.move(a, "damage")
        g.fire = real
        self.assertNotIn(1954, [e for e, _, _ in fired])


class StridePlus955(unittest.TestCase):
    """E2: actions 1955 / 1956 = statuses 592 / 593 (Stride-cost discards grade +2 / +3, not bound)."""

    @ti.covers(("action", 1955), ("action", 1956))
    def test_plus(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        gu, go = g.p[0].deck[-1], g.p[0].deck[-2]            # stand-ins for the striding G units (only the name is read)
        real_card = g.card
        names = {gu: 'Dark Dragon, Phantom Blaster "Diablo"', go: "Mystery-flare Dragon"}

        def fake_card(x):
            return SimpleNamespace(name=names[x]) if x in names else real_card(x)
        for act, plus, key in ((1955, 2, "stride_p2"), (1956, 3, "stride_p3_blaster")):
            ab = SimpleNamespace(st=[{"conditions": [], "effects": [{"action": act, "target": 0x260001, "duration": 0}]}], index=0)
            pflags = {0: {}, 1: {}}
            with mock.patch.object(ip, "g_test", return_value=True):
                g._apply_cont_body(ip.Frame(ab, 0, vg, g.inst[vg].cid, "cont"), ab, vg, 0, vg, {}, {}, pflags, None)
            self.assertEqual(pflags, {0: {key: True}, 1: {}})
            u = g.p[0].hand[0]
            f = ip.Frame(None, 0, gu, g.inst[gu].cid, "stride")
            if act == 1956:                                    # a non-Blaster G unit's Stride: no +3 (G-LD01/003 text)
                with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "card", side_effect=fake_card), \
                        mock.patch.object(g, "cont_player", return_value={key: True}):
                    self.assertEqual(ip.stride_grade(g, u, ip.Frame(None, 0, go, g.inst[go].cid, "stride")), g.grade(u))
            with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "card", side_effect=fake_card), \
                    mock.patch.object(g, "cont_player", return_value={key: True}):
                self.assertEqual(ip.stride_grade(g, u, f), g.grade(u) + plus)
                ip.pay_entry(g, f, {"cost": (3 << 16) | 27}, [u])
                self.assertEqual(g.zone_of(u), "drop")                  # discarded, not bound (unlike 951)
            with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "cont_player", return_value={}):
                self.assertEqual(ip.stride_grade(g, g.p[0].hand[0], f), g.grade(g.p[0].hand[0]))


class GZoneFromVC955(unittest.TestCase):
    """E3: event 1955 = this card put into the G zone from VC (end-of-turn return); action 1957 = turn targets face down."""

    def _g_unit(self, g):
        return next((c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G), None)

    @ti.covers(("event", 1955))
    def test_return_fires_955(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        cid = self._g_unit(g)
        if cid is None:
            self.skipTest("no G unit in this pool")
        gu = g._new(cid, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", True
        g.stride(0, gu)
        self.assertIn(1955, E.SELF_EVENTS)
        fired, real = _spy(g)
        with mock.patch.object(ip, "g_test", return_value=True):
            g._stride_end(0)
        g.fire = real
        self.assertEqual(g.zone_of(gu), "gzone")
        self.assertIn((1955, gu, None), fired)

    @ti.covers(("action", 207))
    def test_207_unstrides_vc_g_unit(self):
        """exe FightActUnstride state 0: a G unit on the VC (ePosition 1, kind 4) does the real Unstride (G-FC02/017)."""
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        cid = self._g_unit(g)
        if cid is None:
            self.skipTest("no G unit in this pool")
        heart = g.vg(0)
        gu = g._new(cid, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", True
        g.stride(0, gu)
        f = ip.Frame(None, 0, gu, cid, "act")
        with mock.patch.object(ip, "targets", return_value=[gu]):
            ip.effect(g, f, {"action": 207})
        self.assertEqual(g.zone_of(gu), "gzone")
        self.assertFalse(g.inst[gu].face_down)
        self.assertEqual(g.vg(0), heart)

    @ti.covers(("action", 1957))
    def test_face_down(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = g.p[0].hand[0]
        g.move(u, "damage")
        g.inst[u].face_down = False
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(ip, "targets", return_value=[u]):
            ip.effect(g, f, {"action": 1957})
        self.assertTrue(g.inst[u].face_down)


class IntoSoul958(unittest.TestCase):
    """E4: events 1958 (your card into your soul, any cause) / 1959 (by a keyword-69 Revelation row)."""

    @ti.covers(("event", 1958), ("event", 1959))
    def test_soul(self):
        from types import SimpleNamespace as NS
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a, b = g.p[0].hand[0], g.p[0].hand[1]
        fired, real = _spy(g)
        with mock.patch.object(ip, "g_test", return_value=True):
            g.move(a, "soul")
            g._res_frame = NS(ab=NS(keyword=69), owner=0, holder=None, results=[])
            try:
                g.move(b, "soul")
            finally:
                g._res_frame = None
        g.fire = real
        self.assertIn((1958, a, 0), fired)
        self.assertNotIn((1959, a, 0), fired)
        self.assertIn((1958, b, 0), fired)
        self.assertIn((1959, b, 0), fired)


class GfixA(unittest.TestCase):
    """Answers for gfix-sets-a: filter 916 (no keyword row), 917 (event card's column), event 1960 (opp GC in my attack)."""

    @ti.covers(("filter", 916))
    def test_916(self):
        g = ti.game(ti.V)
        u = g.p[0].hand[0]
        with mock.patch.object(ip, "g_test", return_value=True):
            for kw in (47, 9999):
                self.assertEqual(ip.filter_ok(g, u, 916, kw), not ip.filter_ok(g, u, 8, kw))

    @ti.covers(("filter", 917))
    def test_917(self):
        from types import SimpleNamespace as NS
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        a, b, c = g.p[0].hand[0], g.p[0].hand[1], g.p[0].hand[2]
        g.move(a, "circle", "FL"); g.move(b, "circle", "BL"); g.move(c, "circle", "BR")
        g.frames.append(NS(ctx={"subject": a}, holder=None))
        try:
            with mock.patch.object(ip, "g_test", return_value=True):
                self.assertTrue(ip.filter_ok(g, b, 917, 0))
                self.assertFalse(ip.filter_ok(g, c, 917, 0))
        finally:
            g.frames.pop()
        # the attacker has left (into the soul at the end of that battle): the record's circle still counts (gc1.c +0x10)
        g.frames.append(NS(ctx={"subject": a, "subject_pos": "FL", "subject_owner": 0}, holder=None))
        try:
            g.move(a, "soul")
            with mock.patch.object(ip, "g_test", return_value=True):
                self.assertTrue(ip.filter_ok(g, b, 917, 0))
                self.assertFalse(ip.filter_ok(g, c, 917, 0))
        finally:
            g.frames.pop()

    @ti.covers(("event", 1960))
    def test_960(self):
        from types import SimpleNamespace as NS
        g = ti.game(ti.V)
        atk, gd = g.vg(0), g.p[1].hand[0]
        g.battle = NS(attacker=atk)
        fired = []
        real = g._fire
        g._fire = lambda ev, s, fs, p, h, ctx: (fired.append((ev, s, tuple(h) if h else None)), real(ev, s, fs, p, h, ctx))[1]
        try:
            with mock.patch.object(ip, "g_test", return_value=True):
                g.fire(428, gd)
        finally:
            g._fire = real
            g.battle = None
        self.assertIn((1960, gd, (atk,)), fired)


class GearGroovy960(unittest.TestCase):
    """Gear Groovy: action 1960 notes the chosen cards' first AUTO; the next 88 grants of that card give them."""

    @ti.covers(("action", 1960))
    def test_copy(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        donor = next((c for c in ti.DB["cards"].values() if any(a.kind == 2 for a in c.abilities)), None)
        if donor is None:
            self.skipTest("no AUTO card")
        d = g._new(donor.id, 0)
        g.p[0].gzone.append(d)
        g.inst[d].zone, g.inst[d].face_down = "gzone", False
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, "act")
        first = next(a.index for a in donor.abilities if a.kind == 2)
        with mock.patch.object(ip, "g_test", return_value=True):
            with mock.patch.object(ip, "targets", return_value=[d]):
                ip.effect(g, f, {"action": 1960})
            with mock.patch.object(ip, "targets", return_value=[vg]), \
                    mock.patch.object(g, "ability_of", side_effect=lambda cid, ix: (cid, ix)):
                ip.effect(g, f, {"action": 88, "amount": 0, "duration": 1})
                ip.effect(g, f, {"action": 88, "amount": 0, "duration": 1})
        grants = [tuple(x[:2]) for x in g.inst[vg].granted]
        self.assertEqual(grants[0], (donor.id, first))           # the noted AUTO
        self.assertEqual(grants[1], (g.inst[vg].cid, 0))         # nothing left: the row's own placeholder


class RestByAbility961(unittest.TestCase):
    """E5: event 1961 = this unit rests while an ability of its owner resolves (not on an attack)."""

    @ti.covers(("event", 1961))
    def test_961(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = g.p[0].hand[0]
        g.move(u, "circle", "FL")
        fired, real = _spy(g)
        with mock.patch.object(ip, "g_test", return_value=True):
            with mock.patch.object(g, "_src", return_value=None):
                g.rest_events(u)                                 # no ability resolving (an attack)
            with mock.patch.object(g, "_src", return_value=g.vg(0)):
                g.rest_events(u)
        g.fire = real
        self.assertEqual([e for e, s, _ in fired if e == 1961], [1961])


if __name__ == "__main__":
    unittest.main()
