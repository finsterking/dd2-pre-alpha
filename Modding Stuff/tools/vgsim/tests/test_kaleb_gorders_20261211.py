"""2026-12-11 piece G: Kaleb's G Orders GS-TD01/020 Evocation Of Memories / GS-TD02/020 Counter Sweep (engine kaleb_clan.c).

- A G Order is a type-22 card face down in the G zone; condition 2795 = released (both vanguards grade 3+) and you played no
  G Order this turn; action 2795 = you played one; a face-up G Order is not a G unit for Generation Break.
- TD01/020 #1: CONT circle 24 gives your vanguard hidden ACT #2 (action 363): [REST a rear-guard & discard 1 & turn a face down
  Evocation Of Memories face up] draw, then 3+ units with different clans (condition 2794) -> STAND a rear-guard.
- TD02/020 #1: AUTO circle 24 on event 476 (beginning of your drive step) while your opponent has a Sentinel on GC: [discard 1
  & turn this face up] a Point Counter, one of your units +1000 per your REST unit until end of turn.
Every test has TWO face-down copies in the G zone (the decks run 020 x2): one play, one flip.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_gorders_20261211
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "kaleb_gstd01,kaleb_gstd02"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})
    if "GS-TD01/020" not in BY or "GS-TD02/020" not in BY:
        raise unittest.SkipTest("output/test_mods/kaleb_gstd01 / kaleb_gstd02 0.1.10 / 0.1.16 (G Orders) not in the card cache")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    for i in (0, 1):
        for u in list(g.p[i].gzone):                              # the test deck's own G zone out: only what a test puts
            g.p[i].gzone.remove(u)
            g.inst[u].zone = None
    return g


def _gzone(g, code, n=1, face_down=True, i=0):
    out = []
    for _ in range(n):
        u = g._new(BY[code].id, i)
        g.p[i].gzone.append(u)
        g.inst[u].zone, g.inst[u].face_down = "gzone", face_down
        out.append(u)
    return out


def _down(g, us):
    return sum(1 for u in us if g.inst[u].face_down)


def _prefer(*uids):
    """answer ab_select with the first listed card that is offered (else the default)"""
    def p(g, kind, moves):
        if kind == "ab_select":
            for u in uids:
                m = next((m for m in moves if m[0] == "pick" and m[1] == u), None)
                if m is not None:
                    return m
        return None
    return p


class GOrders(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    # ---- the rules ----
    def test_specs_are_g_zone_cards_without_a_stride_row(self):
        for code in ("GS-TD01/020", "GS-TD02/020"):
            c = BY[code]
            self.assertEqual(c.type, cdb.T_G, code)
            self.assertFalse(any(a.kind == 8 for a in c.abilities), f"{code}: no Stride row")

    def test_face_up_g_order_does_not_count_for_generation_break(self):
        g = _game()
        _gzone(g, "GS-TD01/020", face_down=False)
        _gzone(g, "GS-TD02/020", face_down=False)
        self.assertEqual(g.generation_break(0), 0, "two face-up G Orders: GB 0")
        _gzone(g, "GS-TD01/017", face_down=False)
        self.assertEqual(g.generation_break(0), 1, "a face-up G unit still counts")

    # ---- GS-TD01/020: the ACT given to your vanguard ----
    def _td01(self, opp_vg="GS-TD02/001", rgs=(("GS-TD01/010", "FL"), ("GS-TD01/007", "FR"), ("GS-TD01/002", "BL"))):
        g = _game()
        vc = ti.set_vg(g, 0, BY["GS-TD01/001"].id)                # Gold Paladin + Tetsugai, grade 3
        ti.set_vg(g, 1, BY[opp_vg].id)
        units = [ti.put(g, 0, BY[code].id, pos) for code, pos in rgs]
        orders = _gzone(g, "GS-TD01/020", 2)
        g._cc = None
        return g, vc, units, orders

    def _act(self, g, vc):
        return ("act", vc, BY["GS-TD01/020"].id, 2)

    def test_td01_act_offered_to_the_vanguard_draw_then_stand(self):
        g, vc, (fl, fr, bl), orders = self._td01()
        g._run()
        self.assertIn(self._act(g, vc), g.legal_moves(), "the vanguard gets row #2 while a face-down copy is in the G zone")
        hand = len(g.p[0].hand)
        g.apply(self._act(g, vc))
        ti.settle(g, _prefer(fl))                                  # rest FL for the cost, then stand FL
        self.assertEqual(_down(g, orders), 1, "one copy turned face up")
        self.assertEqual([g.zone_of(u) for u in orders].count("drop"), 1, "2026-12-12 Kaleb: the played copy goes to the drop")
        self.assertEqual(sum(1 for u in orders if g.zone_of(u) == "gzone" and g.inst[u].face_down), 1,
                         "the other copy stays face down in the G zone")
        self.assertEqual(len(g.p[0].hand), hand, "discard 1, draw 1")
        self.assertFalse(g.inst[fl].rested, "GP+T / Nova+T / Kagero+T units = 3 different clans: FL stood again")
        g._cc = None
        g._run()
        self.assertNotIn(self._act(g, vc), g.legal_moves(), "one G Order a turn: the second copy waits")
        g.turn += 1
        g._cc = None
        self.assertIn(self._act(g, vc), g.legal_moves(), "next turn the second copy can be played")

    def test_td01_two_clans_draw_but_no_stand(self):
        g, vc, (fl, fr), orders = self._td01(rgs=(("GS-TD01/003", "FL"), ("GS-TD01/010", "FR")))   # GP+T, GP+T, Nova+T
        g._run()
        hand = len(g.p[0].hand)
        g.apply(self._act(g, vc))
        ti.settle(g, _prefer(fl))
        self.assertEqual(len(g.p[0].hand), hand, "discard 1, draw 1")
        self.assertTrue(g.inst[fl].rested, "2 different clans: no stand")

    def test_td01_not_released_under_a_grade_2_opponent(self):
        g, vc, _u, _o = self._td01(opp_vg="GS-TD02/008")         # grade 2 vanguard
        self.assertLess(BY["GS-TD02/008"].grade, 3)
        g._run()
        self.assertNotIn(self._act(g, vc), g.legal_moves())

    # ---- GS-TD02/020: the drive-step AUTO ----
    def _td02(self, guard="GS-TD01/012", opp_vg="GS-TD01/001"):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD02/001"].id)                      # grade 3
        ti.set_vg(g, 1, BY[opp_vg].id)
        ti.to(g, 0, BY["GS-TD02/004"].id, "order_zone")           # the point keeper
        rested = [ti.put(g, 0, BY["GS-TD02/011"].id, pos) for pos in ("BL", "BR")]
        for u in rested:
            g.inst[u].rested = True
        fr = ti.put(g, 0, BY["GS-TD02/011"].id, "FR")              # stands: the one that gets the power
        orders = _gzone(g, "GS-TD02/020", 2)
        sentinel = take(g, 1, BY[guard].id)
        g._cc = None
        ti.to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        while g.pending and g.pending[1] == "guard":
            if g.zone_of(sentinel) != "gc":
                g.move(sentinel, "gc")                             # the guard, then end the guard step
            g.apply(("done",))
            ti.settle(g, _prefer(fr))
        return g, fr, orders

    def test_td02_sentinel_on_gc_point_counter_and_power(self):
        g, fr, orders = self._td02()
        before = BY["GS-TD02/011"].power
        self.assertEqual(_down(g, orders), 1, "two copies hear 476: exactly one is played (one G Order a turn)")
        self.assertEqual([g.zone_of(u) for u in orders].count("drop"), 1, "2026-12-12 Kaleb: the played copy goes to the drop")
        hit = 1 if g.p[1].damage else 0                              # the keeper's own +1 when the attack hits
        self.assertEqual(g.kaleb_points(0) - hit, 1, "one Point Counter from the G Order")
        self.assertEqual(g.power(fr, battle_bonus=False) - before, 3000, "3 REST units (BL, BR, the attacking VC) x 1000")

    def test_td02_no_sentinel_no_play(self):
        g, fr, orders = self._td02(guard="GS-TD02/011")            # a normal guardian
        self.assertEqual(_down(g, orders), 2)
        self.assertEqual(g.kaleb_points(0), 1 if g.p[1].damage else 0, "only the keeper's +1 for the hit")

    def test_td02_not_released_under_a_grade_2_opponent(self):
        g, fr, orders = self._td02(opp_vg="GS-TD02/008")
        self.assertEqual(_down(g, orders), 2)


if __name__ == "__main__":
    unittest.main()
