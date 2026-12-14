"""2026-11-21 in-game regression on vt52 (coordinator): Stride onto Legion sent the mate to soul ("D-Legion mate leaves with
its leader: to soul"), so the heart pick never offered the mate and the Legion was broken at end of turn. vgsim had the rule
right (test_stride_legion_20261119), so this pins the GAME side: vgsim.legion_log reads real engine logs and flags it, and
vgsim's own Stride onto Legion is held to the same three facts (two hearts, two pick options, Legion again at end of turn).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_legion_stride_parity_20261121
"""
import unittest

from vgsim import legion_log as ll

GOOD = """\
Stride onto Legion: leader 100 (power 11000) and mate 200 (power 9000) are hearts, 100 gives the G unit 300 its name and power (rule: higher original power, tie = leader)
Stride onto Legion: player 0 picked heart 200 for the G unit 300 (action 1948)
Stride onto Legion return: G unit 300 back; leader 100 zone 1 flags 00000000; mate 200 zone 1 attached 1 heart 0 still the leader's mate 1
D-Legion mate 200 leaves with its leader: to soul
""".splitlines()                                         # (the last line: a later ride over the leader, legal)

REGRESSION_AFTER = """\
Stride onto Legion: leader 100 (power 11000) and mate 200 (power 9000) are hearts, 100 gives the G unit 300 its name and power (rule: higher original power, tie = leader)
D-Legion mate 200 leaves with its leader: to soul
Stride onto Legion return: G unit 300 back; leader 100 zone 1 flags 00000000; mate 200 zone 10 attached 0 heart 0 still the leader's mate 0
""".splitlines()

REGRESSION_BEFORE = ["D-Legion mate 200 leaves with its leader: to soul; leader 100 heart 1"]


class LegionLog(unittest.TestCase):
    def test_good_log_passes(self):
        self.assertEqual(ll.check(GOOD), [])

    def test_mate_to_soul_while_heart(self):
        rules = [r for _, r, _ in ll.check(REGRESSION_AFTER)]
        self.assertIn("R2", rules)
        self.assertIn("R3", rules)

    def test_mate_to_soul_before_hearts_line(self):
        self.assertEqual([r for _, r, _ in ll.check(REGRESSION_BEFORE)], ["R4"])

    def test_no_return(self):
        self.assertEqual([r for _, r, _ in ll.check(GOOD[:2])], ["R1"])


class VgsimSide(unittest.TestCase):
    """the same three facts on vgsim's own Stride onto Legion (what the game must match)"""
    def test_two_hearts_two_options_legion_again(self):
        from unittest import mock
        from vgsim import carddb as cdb
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        from vgsim.tests.test_stride_legion_20261119 import StrideOntoLegion
        try:
            ti.DB = ti.DB or cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        with mock.patch.object(ip, "g_test", return_value=True):
            try:
                g, leader, mate, gunit = StrideOntoLegion._board(None)
            except Exception as e:                 # noqa: BLE001
                self.skipTest(f"no Legion board in this card cache: {e}")
            pl = g.p[0]
            g.stride(0, gunit)
            hearts = [h for h in pl.heart if g.inst[h].pos == gunit]
            self.assertEqual(sorted(hearts), sorted([leader, mate]))              # both are hearts
            self.assertEqual(len(hearts), 2)                                       # the 1948 pick has two options
            self.assertNotIn(mate, pl.soul)                                        # the mate never went to soul
            g._stride_end(0)
            self.assertEqual(pl.circles["VC"], leader)                             # leader is the vanguard again
            self.assertEqual(pl.legion, [mate])                                    # ... in Legion with its mate
            self.assertNotIn(mate, pl.soul)


if __name__ == "__main__":
    unittest.main()
