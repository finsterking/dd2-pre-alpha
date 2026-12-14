"""G-BT07 lower items (2026-11-20, G test engine gc1.c): event 1951 "your vanguard becomes blazing" (action 18 giving a
keyword-54 row to your vanguard, first time per turn), 952 "any card is put into the bind zone" (both players), 953 "your
opponent's rear-guard is put into the drop zone by a card's effect" (the game's 177 re-fired to the other player).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_bt07_lower_20261120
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


class Lower(unittest.TestCase):
    def _spy(self, g):
        seen = []
        real = g.fire

        def fire(ev, subject, *a, **k):
            if ev in (1951, 1952, 1953):                         # recorded, not matched (the test's row mock is no real row)
                seen.append((ev, subject, k.get("player")))
                return None
            return real(ev, subject, *a, **k)
        return seen, fire

    @ti.covers(("event", 1951))
    def test_951_blazing(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, 2)
        marker = mock.Mock(keyword=54, events=())   # a keyword row, no trigger events (action 18 gives it as a CONT)
        seen, fire = self._spy(g)
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "fire", side_effect=fire), \
                mock.patch.object(g, "ability_of", return_value=marker), mock.patch.object(ip, "targets", return_value=[vg]):
            ip.effect(g, f, {"action": 18, "amount": 2, "target": 0x20001, "duration": 1})
            ip.effect(g, f, {"action": 18, "amount": 2, "target": 0x20001, "duration": 1})   # already blazing this turn
            self.assertEqual(seen, [(1951, None, 0)])
            marker.keyword = 15
            g.turn += 1
            ip.effect(g, f, {"action": 18, "amount": 2, "target": 0x20001, "duration": 1})
            self.assertEqual(len(seen), 1)                                # another keyword: not blazing

    @ti.covers(("event", 1952))
    def test_952_any_bound_and_953(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        seen, fire = self._spy(g)
        u = g.p[1].hand[0]
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "fire", side_effect=fire):
            g.move(u, "bind")
        self.assertEqual([(e, p) for e, s, p in seen if s == u], [(1952, 0), (1952, 1)])

    @ti.covers(("event", 1953))
    def test_953_opponent_rg_retired_by_effect(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        seen, fire = self._spy(g)
        u = g.p[1].hand[0]
        g.move(u, "circle", "FL")
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 2)
        with mock.patch.object(ip, "g_test", return_value=True), mock.patch.object(g, "fire", side_effect=fire), \
                mock.patch.object(g, "_res_frame", f, create=True):
            g.retire(u)                                       # retired by player 0's card's effect
        self.assertIn((1953, u, 0), seen)                      # heard by the retired unit's opponent


if __name__ == "__main__":
    unittest.main()
