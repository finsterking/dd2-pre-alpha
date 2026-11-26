"""The author's DZ-BT12 engine codes (their engine 10.6.114, dzbt12_e1..e5.c; ours 10.6.161, 2026-11-14), on hand-made
boards: the DZ-BT12 cards are not in the plain card cache.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_dzbt12_author
"""
import unittest

from vgsim import carddb as cdb
from vgsim import engine as en
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, game, main_of


def setUpModule():
    ti.setUpModule()


def frame(g, holder, kind="auto", ab=None):
    return ip.Frame(ab or g.card(g.vg(0)).abilities[0], g.inst[holder].owner, holder, g.inst[holder].cid, kind)


def units(g, i, n, where="deck"):
    return [x for x in getattr(g.p[i], where) if g.card(x).type == cdb.T_UNIT][:n]


class AuthorDZBT12(unittest.TestCase):
    @covers(("action", 640), ("event", 700), ("action", 641))
    def test_gauges(self):
        """640: THIS card face up as the target unit's gauge (name 5) + event 700; 641: targets as THIS card's gauge;
        filter 190 = linked as a gauge with this card; zone low 0xE8 = this card's gauge"""
        g = game(V)
        main_of(g, 0)
        a, b = units(g, 0, 2)
        g.move(a, "circle", "FL")
        g.move(b, "circle", "BL")
        f = frame(g, b)
        f.sel[0] = [a]
        g.frames.append(f)
        fired = []
        orig = g.fire
        g.fire = lambda ev, uid, **k: fired.append((ev, uid)) or orig(ev, uid, **k)
        ip.effect(g, f, {"action": 640, "amount": 5, "target": 0x1b0000})
        self.assertEqual((g.zone_of(b), g.inst[b].gauge_kind, g.inst[b].gauge_on), ("gauge", 5, a))
        self.assertIn((700, b), fired)
        self.assertIn(700, en.SELF_EVENTS)
        f2 = frame(g, a)
        g.frames[-1] = f2
        self.assertTrue(ip.filter_ok(g, b, 190, 1))      # a's gauge, seen from a
        top = g.p[0].deck[-2:]
        ip.effect(g, f2, {"action": 641, "amount": 0, "target": 0x190001, "target_number": 2})
        self.assertEqual(sorted(ip.zone_cards(g, 0, 0xF000E8, f2, a)), sorted(top + [b]))
        self.assertTrue(all(g.inst[u].face_down for u in top))

    @covers(("action", 924), ("action", 925))
    def test_buddy_soul_of_another_card(self):
        """ours (buddyfight.c 10.6.178): 924 remembers the first target as the Buddy Soul holder; 925 puts the targets as
        kind-6 gauges linked to it (an order / a card in the drop can go into a unit's Buddy Soul)"""
        import os
        from vgsim import game_features as gf
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "178"
        gf.installed_engine.cache_clear()
        try:
            g = game(V)
            main_of(g, 0)
            a, b = units(g, 0, 2)
            g.move(a, "circle", "FL")
            g.move(b, "drop")
            f = frame(g, b)
            f.sel[0] = [a]
            g.frames.append(f)
            ip.effect(g, f, {"action": 924, "target": 0x1b0000})
            f.sel[0] = [b]
            ip.effect(g, f, {"action": 925, "amount": 6, "target": 0x1b0000})
            self.assertEqual((g.zone_of(b), g.inst[b].gauge_kind, g.inst[b].gauge_on), ("gauge", 6, a))
            g.move(a, "drop")                               # holder gone: nothing more is put
            c = units(g, 0, 1)[0]
            f.sel[0] = [c]
            ip.effect(g, f, {"action": 925, "amount": 6, "target": 0x1b0000})
            self.assertNotEqual(g.zone_of(c), "gauge")
        finally:
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()

    @covers(("action", 928))
    def test_thunder_mine_notice(self):
        """ours (buddyfight.c 10.6.178): 928 fires event 931 to this player with each target as the event card"""
        import os
        from vgsim import game_features as gf
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "178"
        gf.installed_engine.cache_clear()
        try:
            g = game(V)
            main_of(g, 0)
            opp = units(g, 1, 1)[0]
            g.move(opp, "circle", "FL")
            fired = []
            orig = g.fire
            g.fire = lambda ev, uid, **k: fired.append((ev, uid, k.get("player"))) or orig(ev, uid, **k)
            f = frame(g, g.vg(0))
            f.sel[0] = [opp]
            ip.effect(g, f, {"action": 928, "target": 0x1b0000})
            self.assertIn((931, opp, 0), fired)
        finally:
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()

    @covers(("action", 927))
    def test_only_one_order_this_turn(self):
        """ours (buddyfight.c 10.6.178): 927 = this player may play only order card `amount` this turn"""
        import os
        from vgsim import game_features as gf
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "178"
        gf.installed_engine.cache_clear()
        try:
            g = game(V)
            main_of(g, 0)
            plain = [c.id for c in g.db.values() if not c.mod and c.is_order and c.order_kind == 1 and c.grade == 0
                     and any(ab.kind == 4 and ab.st and not ab.st[0]["conditions"] and not ab.st[0]["costs"]
                             for ab in c.abilities)][:2]
            a, b = (g._new(cid, 0) for cid in plain)
            for u in (a, b):
                g.p[0].deck.insert(0, u)
                g.inst[u].zone = "deck"
                g.move(u, "hand")
            self.assertTrue(g._order_ok(0, b))
            f = frame(g, g.vg(0))
            ip.effect(g, f, {"action": 927, "amount": g.inst[a].cid, "target": 1})
            self.assertFalse(g._order_ok(0, b))
            self.assertTrue(g._order_ok(0, a))
        finally:
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()

    @covers(("action", 650))
    def test_call_replaces_into_soul(self):
        """650: a unit this resolution's call replaces goes to the soul instead of the drop"""
        g = game(V)
        main_of(g, 0)
        old, new = units(g, 0, 2)
        g.move(old, "circle", "FL")
        g.move(new, "soul")
        f = frame(g, g.vg(0))
        g._res_frame = f
        ip.effect(g, f, {"action": 650, "target": 0x210000})
        g.call(new, "FL")
        self.assertEqual((g.pos_of(new), g.zone_of(old)), ("FL", "soul"))

    @covers(("action", 651))
    def test_ride_keeps_trigger_gains(self):
        """651: the ride by this resolution keeps this unit's trigger power / critical of this turn; history 314"""
        g = game(V)
        main_of(g, 0)
        vg = g.vg(0)
        g.add_mod(vg, "power", 10000, g.turn)
        g.add_mod(vg, "trig_power", 10000, g.turn)
        g.add_mod(vg, "crit_t", 1, g.turn)
        nxt = units(g, 0, 1)[0]
        g.move(nxt, "drop")
        f = frame(g, vg)
        g._res_frame = f
        base = g.card(nxt).power
        ip.effect(g, f, {"action": 651, "target": 0x210000})
        g.ride_effect(nxt, 0)
        self.assertEqual(g.vg(0), nxt)
        self.assertEqual(g.power(nxt) - base, 10000)
        self.assertTrue(any(r[0] == 314 for r in g.p[0].turn_hist))

    @covers(("action", 670), ("action", 671), ("action", 402))
    def test_cost_reductions(self):
        """670: next remove cost of the unit's ability -1; 671: next CB of its ORIGINAL ACT -1; 402: next play of card X"""
        g = game(V)
        main_of(g, 0)
        vg = g.vg(0)
        f = frame(g, vg)
        ip.effect(g, f, {"action": 670, "amount": 1, "target": 0x210000})
        _, n = ip.cost_cands(g, f, {"cost": 0x10021, "zone": 0x80001})
        self.assertEqual(n, 0)
        act = next((a for a in g.card(vg).abilities), None)
        fa = ip.Frame(act, 0, vg, g.inst[vg].cid, "act")
        self.assertEqual(ip.cb_minus(g, fa), 0)
        ip.effect(g, f, {"action": 671, "amount": 1, "target": 0x210000})
        self.assertEqual(ip.cb_minus(g, fa), 1)
        self.assertEqual(ip.cb_minus(g, frame(g, vg)), 0)        # not for an AUTO
        cid = g.inst[vg].cid
        g.p[0].effects.append(["next_play_cb_minus", (1, 1, cid), g.turn])
        fo = ip.Frame(act, 0, vg, cid, "order")
        old = ip._ENGINE
        try:
            ip._ENGINE = 179                               # ordercut.c: every order
            self.assertEqual(ip.cb_minus(g, fo), 1)       # 402 only: 671 is for the ACT
            ip._ENGINE = 178                               # the game before it: set orders only
            self.assertEqual(ip.cb_minus(g, fo), 0)
            self.assertEqual(ip.cb_minus(g, ip.Frame(act, 0, vg, cid, "set")), 1)
        finally:
            ip._ENGINE = old

    @covers(("action", 672))
    def test_no_bind_same_name(self):
        """672: you cannot bind cards with this card's name from a drop this turn (costs and effects)"""
        g = game(V)
        main_of(g, 0)
        u = units(g, 0, 1)[0]
        g.move(u, "drop")
        f = frame(g, u)
        ip.effect(g, f, {"action": 672, "target": 1})
        cands, _ = ip.cost_cands(g, f, {"cost": 0x10009, "zone": 0x230000})
        self.assertNotIn(u, cands or [])
        ip.effect(g, f, {"action": 49, "target": 0x210000})
        self.assertEqual(g.zone_of(u), "drop")

    @covers(("action", 680))
    def test_cont_power_plus(self):
        """680: the target's CONT power increases get +amount (status read by Game._apply_cont)"""
        g = game(V)
        main_of(g, 0)
        u = units(g, 0, 1)[0]
        g.move(u, "circle", "FL")
        ip.effect(g, frame(g, u), {"action": 680, "amount": 5000, "target": 0x210000})
        self.assertEqual(sum(x[0][1] for x in g.inst[u].status if x[0][0] == "cont_power_plus"), 5000)

    @covers(("condition", 256), ("condition", 1340), ("condition", 1320), ("condition", 1330))
    def test_conditions(self):
        """256 put into the order zone this turn; 1340 opponent's turn; 1320 revealed grades; 1330 weighted paid count"""
        g = game(V)
        main_of(g, 0)
        vg = g.vg(0)
        f = frame(g, vg)
        self.assertFalse(ip.condition(g, f, {"kind": 256}, 0, vg))
        g.hist(0, 43, vg)
        self.assertTrue(ip.condition(g, f, {"kind": 256}, 0, vg))
        self.assertFalse(ip.condition(g, f, {"kind": 1340}, 0, vg))
        g.tp = 1
        self.assertTrue(ip.condition(g, f, {"kind": 1340}, 0, vg))
        mine, theirs = units(g, 0, 1)[0], units(g, 1, 1)[0]
        f.ctx["revealed_all"] = [mine, theirs]
        want = g.grade(mine) >= g.grade(theirs)
        self.assertEqual(ip.condition(g, f, {"kind": 1320, "count_compare": 1}, 0, vg), want)
        f.ctx["revealed_all"] = [mine]
        self.assertFalse(ip.condition(g, f, {"kind": 1320}, 0, vg))
        cost = {"cost": 0x50030, "zone": 0x30001}
        ab = type("Ab", (), {"st": [{"costs": [cost]}], "index": 0})()
        fc = ip.Frame(ab, 0, vg, g.inst[vg].cid, "act")
        fc.paid_by_entry = {id(cost): units(g, 0, 3)}
        self.assertTrue(ip.condition(g, fc, {"kind": 1330, "subject": 1, "count": 3, "count_compare": 1}, 0, vg))
        self.assertFalse(ip.condition(g, fc, {"kind": 1330, "subject": 1, "count": 4, "count_compare": 1}, 0, vg))
        self.assertEqual(ip.dyn_count(g, fc, 227), 3)

    def test_filters(self):
        """198 / 199 / 200 / 206"""
        g = game(V)
        main_of(g, 0)
        u, twin = units(g, 0, 2)
        f = frame(g, g.vg(0))
        g.frames.append(f)
        g.move(u, "hand")
        self.assertTrue(ip.filter_ok(g, u, 198, 1))
        g.move(twin, "soul")
        same = g.card(twin).name == g.card(u).name
        self.assertEqual(ip.filter_ok(g, u, 198, 1), not same)
        self.assertTrue(ip.filter_ok(g, u, 199, 1))
        self.assertFalse(ip.filter_ok(g, units(g, 1, 1)[0], 199, 1))
        self.assertTrue(ip.filter_ok(g, u, 200, 1))
        g.hist(1, 24, u)
        self.assertFalse(ip.filter_ok(g, u, 200, 1))
        c = units(g, 0, 1)[0]
        g.move(c, "drop")
        g._res_frame = frame(g, g.vg(0))
        g.call(c, "FR")
        self.assertTrue(ip.filter_ok(g, c, 206, 0))        # by a card with this card's (the vanguard's) name


if __name__ == "__main__":
    unittest.main()
