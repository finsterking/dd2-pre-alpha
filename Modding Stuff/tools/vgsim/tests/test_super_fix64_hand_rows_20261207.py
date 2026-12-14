"""2026-12-07: Super FIX57-64 fixes checked against OUR hand-built G rows (not super: imports as is).

- G-EB03/039 Dubnium #1 "If he or she did not [put a locked card], you draw and +10000": Super's bug = the step-1 check
  read an empty chosen list, so it drew even after a lock was placed. Ours = kind 6 zone 0x10065 (opponent's locked cards)
  + gc1.c filter 913 | 0x100 (IS one of select 0's cards): only the card THIS ability put counts, so an older lock on the
  opponent's field does not stop the draw either.
- G-BT09/009 + S07 Split Pegasus #2: Super set cmp 5 (==) on grade - 1. Ours = zone low 0x1A0 (chosen grade - 1) +
  grade_compare 5 (test_gfix_round2 covers 0x1A0 itself).
- G-BT05/007 / S05 / G-CB06/Re:01 Chaos Universe: "two or more face up cards in your G zone" = kind 7 zone 0x470002 >= 2.

    cd "Modding Stuff/tools"; $env:VGSIM_EXTRA_MODS="vintage_g_bt05,vintage_g_bt09,vintage_g_cb06,vintage_g_eb03"
    python -E -X utf8 -m unittest vgsim.tests.test_super_fix64_hand_rows_20261207
"""
import os
import unittest
from unittest import mock

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_bt05,vintage_g_bt09,vintage_g_cb06,vintage_g_eb03"

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

BY = {}
NEED = ("G-EB03/039", "G-BT09/009", "G-BT09/S07", "G-BT05/007", "G-BT05/S05", "G-CB06/RE:01")


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    missing = [c for c in NEED if c not in BY]
    if missing:
        raise unittest.SkipTest(f"not in the card cache (VGSIM_EXTRA_MODS): {missing}")


def _unit(g, side, grade):
    return next(u for u in g.p[side].deck if g.card(u).is_unit and g.card(u).grade == grade)


class DubniumDrawOnlyIfNothingPlaced(unittest.TestCase):
    def setUp(self):
        self.g = g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        self.cond = BY["G-EB03/039"].abilities[1].st[1]["conditions"][0]
        self.f = ip.Frame(None, 0, g.vg(0), BY["G-EB03/039"].id, 1)
        g.frames.append(self.f)                            # filter 913 reads the resolving frame (g.frames[-1])

    def _lock(self, side, circle):
        u = _unit(self.g, side, 1)
        self.g.move(u, "circle", circle)
        self.g.inst[u].locked = True
        return u

    def _draws(self, chosen):
        self.f.sel[0] = chosen
        with mock.patch.object(ip, "g_test", return_value=True):
            return ip.condition(self.g, self.f, self.cond)

    def test_lock_placed_no_draw(self):
        u = self._lock(1, "FL")
        self.assertFalse(self._draws([(u, "FL")]), "opponent put a locked card: no draw / no +10000")

    def test_declined_draws(self):
        self.assertTrue(self._draws([]), "opponent put nothing: draw + 10000")

    def test_declined_with_an_older_lock_draws(self):
        self._lock(1, "BR")                                # e.g. Chaos Universe locked it earlier this turn
        self.assertTrue(self._draws([]), "an older locked card is not 'placed by this ability'")

    def test_placed_with_an_older_lock_no_draw(self):
        self._lock(1, "BR")
        u = self._lock(1, "FL")
        self.assertFalse(self._draws([(u, "FL")]))


class SplitPegasusGradeMinusOne(unittest.TestCase):
    def test_call_is_exactly_grade_minus_one(self):
        for code in ("G-BT09/009", "G-BT09/S07"):
            s = BY[code].abilities[2].st[2]["selects"][0]
            self.assertEqual((s["zone"] & 0xFFFF, s.get("grade_compare")), (0x1A0, 5), code)


class ChaosUniverseFaceUpCount(unittest.TestCase):
    def test_two_or_more_face_up_in_g_zone(self):
        for code in ("G-BT05/007", "G-BT05/S05", "G-CB06/RE:01"):
            c = BY[code].abilities[1].st[3]["conditions"][0]
            self.assertEqual((c["kind"], c["zone"], c["count"], c["count_compare"]), (7, 0x470002, 2, 1), code)


if __name__ == "__main__":
    unittest.main()
