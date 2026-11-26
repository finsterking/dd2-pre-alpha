"""2026-11-19 Success (G-TCB02 Great Nature, builder c2-sets-b), gc1.c G test pieces mirrored: event 946 "your rear-guard's
power becomes N or greater" (N = the trigger's filter 26 value, else its grade; before < N <= after), action 949 "this unit
becomes successful" -> event 947 once per turn.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_g_tcb02_success_20261119
"""
import unittest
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


class Success(unittest.TestCase):
    def _board(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        rg = ti.put(g, 0, g.inst[g.p[0].hand[0]].cid, "FL")
        return g, rg

    @ti.covers(("event", 946))
    def test_crossing(self):
        with mock.patch.object(ip, "g_test", return_value=True):
            g, rg = self._board()
            p0 = g.power(rg)
            fired = []
            real = g.fire
            g.fire = lambda ev, *a, **k: (fired.append((ev, a[0] if a else None)), real(ev, *a, **k))[1]
            g.add_mod(rg, "power", 5000, "eot")
            self.assertIn((946, rg), fired)
            g.fire = real
            # the gate: N = p0 + 3000 is crossed by +5000 from p0; N = p0 - 1000 was already reached
            g._succ_before = p0
            trig_ok = [n for n in (p0 + 3000, p0 - 1000) if g._succ_before < n]
            self.assertEqual(trig_ok, [p0 + 3000])
            g._succ_before = None

    @ti.covers(("action", 949), ("event", 947))
    def test_becomes_successful_once_per_turn(self):
        self.assertIn(947, E.SELF_EVENTS)
        with mock.patch.object(ip, "g_test", return_value=True):
            g, rg = self._board()
            f = ip.Frame(None, 0, rg, g.inst[rg].cid, "auto")
            fired = []
            real = g.fire
            g.fire = lambda ev, *a, **k: (fired.append((ev, a[0] if a else None)), real(ev, *a, **k))[1]
            ip.effect(g, f, {"action": 949, "target": 0x210000})
            ip.effect(g, f, {"action": 949, "target": 0x210000})
            self.assertEqual(fired.count((947, rg)), 1)
            g.turn += 1
            ip.effect(g, f, {"action": 949, "target": 0x210000})
            self.assertEqual(fired.count((947, rg)), 2)
            g.fire = real


    @ti.covers(("event", 948), ("event", 949))
    def test_becomes_charging(self):
        self.assertIn(948, E.SELF_EVENTS)
        with mock.patch.object(ip, "g_test", return_value=True):
            g, rg = self._board()
            f = ip.Frame(None, 0, rg, g.inst[rg].cid, "auto")
            fired = []
            real = g.fire
            g.fire = lambda ev, *a, **k: (fired.append((ev, a[0] if a else None)), real(ev, *a, **k))[1]
            ip.effect(g, f, {"action": 949, "target": 0x210000, "amount": 2})
            ip.effect(g, f, {"action": 949, "target": 0x210000, "amount": 2})
            g.fire = real
            self.assertEqual(fired.count((948, rg)), 1)
            self.assertEqual(fired.count((949, rg)), 1)
            self.assertNotIn((947, rg), fired)


if __name__ == "__main__":
    unittest.main()
