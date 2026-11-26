"""2026-11-19 (c2-checker): FightEndPhase sub_1400d9f20 fires 35 then 45 ("at the end of each turn", retail D-BT02/086)
for each player in turn (0x1400d9f5c / 0x1400d9f7a); vgsim never fired 45.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_event45_20261119
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class Event45(unittest.TestCase):
    @ti.covers(("event", 45))
    def test_fired_for_both_players_after_35(self):
        g = ti.game(ti.V)
        fired = []
        real = g.fire
        g.fire = lambda ev, *a, **k: (fired.append((ev, k.get("player"))), real(ev, *a, **k))[1]
        try:
            i = g.tp
            for _ in range(200):
                if g.tp != i or g.pending is None:
                    break
                g.apply(g.legal_moves()[-1] if g.pending[1] == "main" else g.legal_moves()[0])
        finally:
            g.fire = real
        ev = [x for x in fired if x[0] in (35, 45)]
        self.assertEqual(ev[:4], [(35, i), (45, i), (35, 1 - i), (45, 1 - i)])


if __name__ == "__main__":
    unittest.main()
