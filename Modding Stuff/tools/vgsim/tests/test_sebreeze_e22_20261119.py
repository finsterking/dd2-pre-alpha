"""E22 (2026-11-19, G-FC03/049 Air Element, Sebreeze #1; G test engine gunits.c).

A G unit with a SECOND kind-8 row Strides by that row (its cost) when your vanguard is grade 3, the opponent's is grade 2,
no G zone card is face up and condition 1081 holds; on the normal board (both grade 3+) the first row is used as before.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_sebreeze_e22_20261119
"""
import copy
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


class SebreezeStride(unittest.TestCase):
    def setUp(self):
        self._gt = mock.patch.object(ip, "g_test", return_value=True)
        self._gt.start()
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        gz = [u for u in g.p[0].gzone if g.card(u).type == cdb.T_G]
        self.sb = gz[0]
        self.plain = next((u for u in gz if g.inst[u].cid != g.inst[self.sb].cid), None)
        card = g.card(self.sb)
        self._abs = card.abilities
        second = copy.copy(next(a for a in card.abilities if a.kind == 8))
        card.__dict__["abilities"] = list(card.abilities) + [second]   # the db card is shared: restored in tearDown
        self.second = second
        self.g = g
        self.grades = {g.vg(0): 3, g.vg(1): 2}
        self._gr = mock.patch.object(g, "grade", side_effect=lambda u: self.grades.get(u, 0))
        self._gr.start()

    def tearDown(self):
        self._gr.stop()
        self.g.card(self.sb).__dict__["abilities"] = self._abs
        self._gt.stop()

    def test_board_and_moves(self):
        g = self.g
        moves = g._stride_moves(0)
        self.assertIn(("stride", self.sb, 1), moves)
        if self.plain is not None:                          # a G unit without a second row is not offered
            self.assertFalse(any(m[1] == self.plain for m in moves))
        g._do_stride(0, ("stride", self.sb, 1), None)
        self.assertIs(g.frames[-1].ab, self.second)

    def test_normal_board_uses_first_row(self):
        g = self.g
        self.grades[g.vg(1)] = 3
        moves = g._stride_moves(0)
        self.assertIn(("stride", self.sb), moves)
        self.assertNotIn(("stride", self.sb, 1), moves)
        g._do_stride(0, ("stride", self.sb), None)
        self.assertIsNot(g.frames[-1].ab, self.second)

    def test_board_blocks(self):
        g = self.g
        self.grades[g.vg(0)] = 4                            # "a grade 3 vanguard": not 4
        self.assertEqual(g._stride_moves(0), [])
        self.grades[g.vg(0)] = 3
        g.ride_vc_turn[1] = g.turn - 1                      # 1081: the opponent rode last turn
        self.assertEqual(g._stride_moves(0), [])
        g.ride_vc_turn[1] = -100
        other = next(u for u in g.p[0].gzone if u != self.sb)
        g.inst[other].face_down = False                     # a face-up G zone card
        self.assertEqual(g._stride_moves(0), [])
        g.inst[other].face_down = True
        with mock.patch.object(ip, "g_test", return_value=False):   # live engines: no Sebreeze
            self.assertEqual(g._stride_moves(0), [])


if __name__ == "__main__":
    unittest.main()
