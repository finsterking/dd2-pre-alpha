"""2026-12-10 Kaleb's Customs step 4: X-Access (engine kaleb_xaccess.c, test engine only). GS-TD01/018 / GS-TD02/018's
X-Access paragraph is a kind-8 row ([discard 1]): the Stride step offers it like a Stride; the engine skips the Stride act and
fires 2798 at the card, whose hidden row #2 calls it to a front row RC (and schedules #3: end of turn, into the G zone face up).
X-Access is NOT a Stride (no 186); 2799 = "your G unit is placed on your circles during your Stride Step" (Stride or X-Access).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_xaccess_20261210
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
    if "GS-TD02/018" not in BY or "GS-TD01/018" not in BY:
        raise unittest.SkipTest("output/test_mods/kaleb_gstd01 / kaleb_gstd02 not in the card cache")


def _gzone(g, code, i=0):
    u = g._new(BY[code].id, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", True
    return u


def _board(vg="GS-TD02/006"):
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    ti.set_vg(g, 0, BY[vg].id)
    ti.set_vg(g, 1, BY["GS-TD02/006"].id)                      # both vanguards grade 3
    ti.to(g, 0, BY["GS-TD02/004"].id, "order_zone")              # a point keeper (TD02/001 #2's point)
    return g


def _stride_step(g):
    g.phase, g.pending = "stride_step", None
    g._phase_stride_step()
    return [m for m in g.legal_moves() if m[0] == "stride"]


class XAccess(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()
        self.events = []

    def tearDown(self):
        self._t.stop()

    def _record(self, g):
        real = g.fire

        def fire(event, subject, *a, **k):
            self.events.append(event)
            return real(event, subject, *a, **k)
        g.fire = fire

    def _xaccess(self, g, xa):
        moves = _stride_step(g)
        self.assertIn(("stride", xa), moves, "the Stride step offers X-Access")
        self._record(g)
        hand = len(g.p[0].hand)
        g.apply(("stride", xa))
        ti.settle(g)
        return hand

    def test_called_face_up_to_a_front_row_rc_instead_of_striding(self):
        g = _board()
        xa = _gzone(g, "GS-TD02/018")
        vg = g.vg(0)
        hand = self._xaccess(g, xa)
        self.assertEqual(g.zone_of(xa), "circle")
        self.assertIn(g.pos_of(xa), ("FL", "FR"), "front row RC")
        self.assertFalse(g.inst[xa].face_down)
        self.assertEqual(g.vg(0), vg, "not a Stride: the vanguard stays")
        self.assertLessEqual(len(g.p[0].hand), hand - 1, "cost: discard 1")
        self.assertEqual(g._stride_moves(0), [], "X-Access uses up the Stride")

    def test_not_a_stride_no_186_but_2799_heard_by_td02_001(self):
        g = _board(vg="GS-TD02/001")
        xa = _gzone(g, "GS-TD02/018")
        self._xaccess(g, xa)
        self.assertNotIn(186, self.events, "X-Access is not a Stride")
        self.assertIn(2799, self.events, "your G unit placed on your circles during your Stride Step")

    def test_td02_001_triggers_on_x_access(self):
        g = _board(vg="GS-TD02/001")
        xa = _gzone(g, "GS-TD02/018")
        _stride_step(g)
        g.apply(("stride", xa))
        seen = []
        real = g.fire

        def fire(event, subject, *a, **k):
            r = real(event, subject, *a, **k)
            if event == 2799:
                seen.extend(s["ab"].index for s in ti.fired(g, "GS-TD02/001"))
            return r
        g.fire = fire
        ti.settle(g)
        self.assertIn(2, seen, "001 #2 queued on 2799")

    def test_leaving_the_field_goes_home_face_up(self):
        g = _board()
        xa = _gzone(g, "GS-TD02/018")
        self._xaccess(g, xa)
        g.move(xa, "drop")
        self.assertEqual(g.zone_of(xa), "gzone")
        self.assertFalse(g.inst[xa].face_down)

    def test_x_access_unit_on_rc_counts_for_generation_break(self):
        g = _board()
        xa = _gzone(g, "GS-TD02/018")
        before = g.generation_break(0)
        self._xaccess(g, xa)
        self.assertEqual(g.generation_break(0), before + 1, "Kaleb: X-Access units on RC count for GB")
        g.move(xa, "drop")                                            # home face up: a face-up G unit in the G zone still counts
        self.assertEqual(g.generation_break(0), before + 1)

    def test_a_stride_fires_2799_too(self):
        g = _board(vg="GS-TD01/001")
        st = _gzone(g, "GS-TD01/017")
        for _ in range(2):
            ti.to(g, 0, BY["GS-TD02/006"].id, "hand")                 # grade 3s for the Stride cost
        moves = _stride_step(g)
        self.assertIn(("stride", st), moves)
        self._record(g)
        g.apply(("stride", st))
        ti.settle(g)
        self.assertIn(186, self.events)
        self.assertIn(2799, self.events)

    def test_without_the_engine_piece_it_strides(self):
        with mock.patch("vgsim.game_features.engine_piece",
                        side_effect=lambda mark: False if b"X-Access" in mark else True):
            g = _board()
            xa = _gzone(g, "GS-TD02/018")
            _stride_step(g)
            g.apply(("stride", xa))
            ti.settle(g)
            self.assertEqual(g.vg(0), xa, "no piece: the kind-8 row is a plain Stride")


if __name__ == "__main__":
    unittest.main()
