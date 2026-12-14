"""PR/0448 Thunder Elemental, Gororo #0 (grade 0, "{CONT}{Hand}{GB:1}: while paying the Stride cost, this card gets grade 2"):
interp.stride_grade = 0 without Generation Break 1, 2 with it (header keyword 15 gate, 2026-11-27 bug-desk).

    cd "Modding Stuff/tools"
    VGSIM_EXTRA_MODS=vintage_g_td01_td03,vintage_g_bt01,vintage_pr06 VGSIM_G_TEST=1 python -E -X utf8 -m unittest vgsim.tests.test_gororo_stride_grade_20261127
"""
import types
import unittest

from vgsim import carddb as cdb, interp as ip
from vgsim.tests import test_interp as ti


class GororoStrideGrade(unittest.TestCase):
    def test_gb1_gate(self):
        try:
            ti.DB = cdb.load_db()
            from vgsim.tests.test_fc02_promos import any_card, cid
            gid = cid("PR/0448")
        except Exception as e:                     # noqa: BLE001
            raise unittest.SkipTest(f"vintage_pr06 not in this overlay: {e}")
        g = ti.game(ti.V)
        ti.set_vg(g, 0, any_card(grade=3))
        ti.set_vg(g, 1, any_card(grade=3))
        u = ti.take(g, 0, gid)
        g.move(u, "hand")
        f = types.SimpleNamespace(kind="stride", holder=None)
        self.assertEqual(ip.stride_grade(g, u, f), 0, "GB0: its own grade")
        gu = ti.take(g, 0, next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G))
        g.move(gu, "gzone")
        g.inst[gu].face_down = False
        self.assertEqual(g.generation_break(0), 1)
        self.assertEqual(ip.stride_grade(g, u, f), 2, "GB1: grade 2 while paying the Stride cost")


if __name__ == "__main__":
    unittest.main()
