"""gfix-engine-4 (2026-11-21, vt61 / G test gc1.c), mirrored in vgsim:
Dogetts' Legion cost to the deck TOP (pay pair 0xC -> 0xB), the 4th selector filter pair (Sunshine Clear), Fenrir's
printed-Revelation veto (table_ability_can_trigger 0x1400b0270 detour).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gfix_engine4_20261121
"""
import unittest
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


def _as_id(test, g, uid, cid):
    if cid not in g.db:
        g.db[cid] = g.db[g.inst[uid].cid]
        test.addCleanup(g.db.pop, cid, None)
    g.inst[uid].cid = cid


class DogettsToTop(unittest.TestCase):
    """G-BT05/044: while a Dogetts is on any RC, the four-card deck-bottom (Legion) cost goes to the TOP of the deck."""

    def _pay(self, dogetts):
        g = _game()
        for u in [x for x in g.p[0].deck if g.card(x).is_unit and g.card(x).grade >= 2][:4]:
            g.move(u, "drop")
        if dogetts:
            rg = ti.put(g, 1, g.inst[_unit(g, 1, 2)].cid, "FL")
            _as_id(self, g, rg, 22044)
        f = ip.Frame(None, 0, None, g.inst[g.p[0].hand[0]].cid, 2)
        e = {"cost": 0x4000B, "zone": 0x60001}
        with mock.patch.object(ip, "g_test", return_value=True):
            cands, _n = ip.cost_cands(g, f, e)
            chosen = list(cands[:4])
            ip.pay_entry(g, f, e, chosen)
        return g, chosen

    def test_top_with_dogetts(self):
        g, chosen = self._pay(True)
        self.assertEqual(len(chosen), 4)
        self.assertEqual(set(g.p[0].deck[-4:]), set(chosen))     # deck list: the end is the top

    def test_bottom_without(self):
        g, chosen = self._pay(False)
        self.assertEqual(set(g.p[0].deck[:4]), set(chosen))


class FourthFilterPair(unittest.TestCase):
    """build_card_query 0x1400b9740 reads [sel+4] pairs with no cap: pair 4 = the grade / grade_compare slot."""

    def test_pairs_and_grade(self):
        sel = {"filters": 4, "filter": 0x20002, "filter_value": 135, "filter2": 0x20002, "filter2_value": 479,
               "filter3": 2, "filter3_value": 480, "grade": 18, "grade_compare": 1}
        self.assertEqual(ip._pairs(sel), [(0x20002, 135), (0x20002, 479), (2, 480), (18, 1)])
        g = _game()
        g0 = _unit(g, 0, 0)
        self.assertTrue(ip._grade_ok(g, g0, sel))            # the slot is a filter pair, not the grade compare
        self.assertFalse(ip.filter_ok(g, g0, 18, 1))         # ... and that pair refuses a grade 0 card
        self.assertTrue(ip.filter_ok(g, _unit(g, 0, 1), 18, 1))
        self.assertEqual(ip._pairs({"filters": 3, "grade": 18, "grade_compare": 1, "filter": 1, "filter_value": 2,
                                    "filter2": 1, "filter2_value": 3, "filter3": 1, "filter3_value": 4})[-1], (1, 4))


class FenrirVeto(unittest.TestCase):
    """G-BT08/001 Fenrir as the vanguard with GB2: a rear-guard's PRINTED keyword-69 row does not trigger."""

    def test_veto(self):
        import dataclasses
        g = _game()
        base = next(c for c in g.db.values() if c.is_unit and any(a.kind == 2 for a in c.abilities))
        a0 = next(a for a in base.abilities if a.kind == 2)
        a = dataclasses.replace(a0, keyword=69)                # a synthetic printed Revelation row (G sets are not in the pool)
        rev = dataclasses.replace(base, id=990069, abilities=[a])
        g.db[990069] = rev
        self.addCleanup(g.db.pop, 990069, None)
        rg = ti.put(g, 0, rev.id, "FL")
        vc = g.vg(0)
        old = g.inst[vc].cid
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "generation_break", return_value=2):
            self.assertFalse(g._fenrir_veto(a, rev.id, rg, 0))     # not Fenrir
            _as_id(self, g, vc, 22671)
            self.assertTrue(g._fenrir_veto(a, rev.id, rg, 0))
            with mock.patch.object(g, "generation_break", return_value=1):
                self.assertFalse(g._fenrir_veto(a, rev.id, rg, 0))  # GB1
            self.assertFalse(g._fenrir_veto(a, rev.id, vc, 0))      # not a rear-guard (holder is the VC card)
        g.inst[vc].cid = old


class ChosenListsLive(unittest.TestCase):
    """ability_select_state 0x14031a780 before EVERY select: chosen_lists_purge_moved 0x14014cd80, then that select's query.
    (a) a later select of the SAME step reads select 0's pick (retail D-LBT01/045 #0: select 0 your vanguard, select 1
    0x5001F = deck card with its name); (b) a card chosen and then moved is gone from the lists at the next select."""

    def _lyudia(self):
        lyu = next((c for c in ti.DB["cards"].values() if c.code == "D-LBT01/045"), None)
        if lyu is None:
            self.skipTest("D-LBT01/045 not in the cache")
        return lyu

    def test_same_step_0x1f(self):
        lyu = self._lyudia()
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ti.damage(g, 0, 2)
        vg = g.vg(0)
        same = g._new(g.inst[vg].cid, 0)
        g.move(same, "deck")
        for _ in range(2):
            n = g._new(g.inst[_unit(g, 0, 1)].cid, 0)
            g.move(n, "hand")
        rg = g._new(lyu.id, 0)
        g.move(rg, "circle", "FL")
        g.standby.clear(); g.frames.clear()
        a = g.ability_of(lyu.id, 0)
        g.frames.append(ip.Frame(a, 0, rg, lyu.id, "auto", {"subject": rg}))
        ti.settle(g, lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.inst[same].zone, "hand", "\n".join(g.log_lines[-20:]))

    def test_purge_moved(self):
        g = _game()
        u = _unit(g, 0, 1)
        f = ip.Frame(None, 0, None, g.inst[u].cid, 2)
        f.sel[0] = [u]
        f.ctx["sel_ver"] = {u: g.inst[u].version}
        ip._purge_moved_chosen(g, f)
        self.assertEqual(f.sel[0], [u])                       # not moved -> kept
        g.move(u, "hand")
        ip._purge_moved_chosen(g, f)
        self.assertEqual(f.sel[0], [])                        # moved -> gone (a 0x1F search then finds nothing)
        self.assertEqual(ip.chosen_name(g, f, 0x1F), set())


class MoveFlagBit0(unittest.TestCase):
    """gfix-engine-5 (2026-11-22): the version (+0x60) bumps only through card reset 0x1401178c0 = zone_change_status_reset
    (move_apply_flags when the AppendCard's +0x198 bit 0 is set), Lock / Unlock / AppendReturn, and the deck shuffle.
    AppendCard flags: ReturnHand / AppendHand 0x15, Call 0x57, PutDrop 0x17, PutBindZone 0x17 (Time Leap bind 49), PutSoul
    0x15 -> bump. FightActMove 0x140332c10 (RC moves, and MoveGuardian 176's child) never sets bit 0 -> no bump.
    Zone low 0x89 (case 137) reads the store with mode 0 (no version test), so Time Leap's grade + 1 still sees the bound card."""

    def test_bind_then_grade_ref(self):
        g = _game()
        u = _unit(g, 0, 1)
        f = ip.Frame(None, 0, None, g.inst[u].cid, 2)
        f.sel[0] = [u]
        f.ctx["sel_ver"] = {u: g.inst[u].version}
        g.move(u, "bind")
        ip._purge_moved_chosen(g, f)
        self.assertEqual(f.sel[0], [])                                 # 0x1F name: nothing (list 0 purged)
        self.assertEqual(ip.chosen_name(g, f, 0x1F), set())
        self.assertEqual(ip._ref_cards(g, f, "chosen"), [u])           # 0x89 grade + 1: still the bound card

    def test_guardian_move_keeps_record(self):
        g = _game()
        rg = ti.put(g, 0, g.inst[_unit(g, 0, 1)].cid, "FL")
        f = ip.Frame(None, 0, None, g.inst[rg].cid, 2)
        f.sel[0] = [rg]
        f.ctx["sel_ver"] = {rg: g.inst[rg].version}
        g.move_guardian(rg)
        ip._purge_moved_chosen(g, f)
        self.assertEqual(f.sel[0], [rg])                               # FightActMove: no bump (Shishiyuzuki finds)


class HeartPlace963(unittest.TestCase):
    """gunits.c 963 / 964 (gfix-engine-5, G-BT09/020 Artiom #2): a deck card goes under the G unit (attach, no version bump);
    964 makes it THE heart and puts the other hearts into the drop; at end of turn it is the vanguard."""

    @ti.covers(("action", 1963), ("action", 1964))
    def test_place_and_drop(self):
        g = _game()
        g_unit = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
        gu = g._new(g_unit, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", False
        old_vg = g.vg(0)
        g.stride(0, gu)
        self.assertEqual(g.heart_of(gu), old_vg)
        new = _unit(g, 0, 3)
        ver = g.inst[new].version
        f = ip.Frame(None, 0, gu, g_unit, 1)
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(ip, "targets", return_value=[new]):
            ip.effect(g, f, {"action": 1963, "target": 0x1b0000})
            self.assertEqual((g.inst[new].zone, g.inst[new].pos, g.inst[new].version), ("heart", gu, ver))
            ip.effect(g, f, {"action": 1964, "target": 0})
        self.assertEqual(g.heart_of(gu), new)
        self.assertEqual(g.zone_of(old_vg), "drop")
        g._stride_end(0)
        self.assertEqual(g.vg(0), new)

    def test_nothing_placed(self):
        g = _game()
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 1)
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(ip, "targets", return_value=[]):
            ip.effect(g, f, {"action": 1963, "target": 0x1b0000})
            ip.effect(g, f, {"action": 1964, "target": 0})
        self.assertEqual(g.zone_of(g.vg(0)), "circle")


if __name__ == "__main__":
    unittest.main()
