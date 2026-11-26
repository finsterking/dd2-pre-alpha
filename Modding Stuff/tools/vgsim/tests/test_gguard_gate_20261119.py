"""2026-11-19 (c2-checker request): vgsim G guardians only hear event 311 while gunits.c gb_available() holds: both
vanguards grade 3+, a face-down G zone card without a Stride row (a G guardian), 3 or less face-up G zone cards.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gguard_gate_20261119
"""
import unittest
from types import SimpleNamespace
from unittest import mock

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class GGuardGate(unittest.TestCase):
    def test_gate(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        gz = g.p[0].gzone
        self.assertTrue(gz)
        guard = gz[0]
        real = g.card
        as_guard = lambda u: SimpleNamespace(**{**real(u).__dict__, "abilities": []}) if u == guard else real(u)
        g3 = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.grade == 3
                  and c.type == cdb.T_UNIT)
        with mock.patch.object(g, "card", side_effect=as_guard):
            self.assertFalse(g.gguard_available(0))             # grade 0 starting vanguards
            ti.set_vg(g, 0, g3)
            ti.set_vg(g, 1, g3)
            for u in gz:
                g.inst[u].face_down = True
            self.assertTrue(g.gguard_available(0))
            g.inst[guard].face_down = False                       # no face-down G guardian left
            self.assertFalse(g.gguard_available(0))
            g.inst[guard].face_down = True
            others = [u for u in gz if u != guard]
            strides = [u for u in others if any(a.kind == 8 for a in real(u).abilities)][:4]
            for u in strides:
                g.inst[u].face_down = False
            self.assertTrue(g.gguard_available(0))               # 2026-11-21 CR 4.45 10.5.1.2.3: face-up Stride units don't count
            for u in strides:
                g.inst[u].face_down = True

    def test_four_face_up_guardians_close(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        g.p[0].gzone = gz = (g.p[0].gzone + g.p[0].deck)[:5]   # deck cards stand in as G zone cards (made guardians below)
        real = g.card
        as_guard = lambda u: SimpleNamespace(**{**real(u).__dict__, "abilities": []}) if u in gz[:5] else real(u)
        g3 = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.grade == 3
                  and c.type == cdb.T_UNIT)
        with mock.patch.object(g, "card", side_effect=as_guard):
            ti.set_vg(g, 0, g3)
            ti.set_vg(g, 1, g3)
            for k, u in enumerate(gz[:5]):
                g.inst[u].face_down = k == 0
            for k in range(1, 5):
                g.inst[gz[k]].face_down = False
            self.assertFalse(g.gguard_available(0))              # 4 face-up G guardians -> closed
            g.inst[gz[4]].face_down = True
            self.assertTrue(g.gguard_available(0))               # 3 -> open

    def test_three_face_up_strides_still_open(self):
        """user 2026-11-21: "it would not let me g-guard when i had 3 normal strides face up". 3 face-up Stride units + 0
        face-up G guardians = open; both vanguards must be grade 3+."""
        g = ti.game((cdb.VINTAGE, 225, 225))
        g.p[0].gzone = gz = (g.p[0].gzone + g.p[0].deck)[:4]
        guard, strides = gz[0], gz[1:4]
        real = g.card
        stride_row = SimpleNamespace(kind=8)
        fake = lambda u: (SimpleNamespace(**{**real(u).__dict__, "abilities": []}) if u == guard else
                          SimpleNamespace(**{**real(u).__dict__, "abilities": [stride_row]}) if u in strides else real(u))
        g3 = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.grade == 3
                  and c.type == cdb.T_UNIT)
        g2 = next(c.id for c in ti.DB["cards"].values() if not c.mod and c.reg == cdb.VINTAGE and c.grade == 2
                  and c.type == cdb.T_UNIT)
        with mock.patch.object(g, "card", side_effect=fake):
            g.inst[guard].face_down = True
            for u in strides:
                g.inst[u].face_down = False
            ti.set_vg(g, 0, g3)
            ti.set_vg(g, 1, g3)
            self.assertTrue(g.gguard_available(0))
            ti.set_vg(g, 1, g2)                              # the opponent's vanguard grade 2 -> closed
            self.assertFalse(g.gguard_available(0))
            ti.set_vg(g, 1, g3)
            ti.set_vg(g, 0, g2)                              # your vanguard grade 2 -> closed
            self.assertFalse(g.gguard_available(0))

    def test_turn_player_never_hears_311(self):
        """gunits.c (2026-11-21 native G guard): circle 22 only for the NON-turn player; event 311 at the guard step start."""
        g = ti.game((cdb.VINTAGE, 225, 225))
        with mock.patch.object(g, "gguard_available", return_value=True), mock.patch.object(g, "card", wraps=g.card):
            seen = []
            real_inst = g.inst
            g.tp = 0
            gz0 = set(g.p[0].gzone)
            orig = g.fire
            # holders are walked inside fire; a G zone card of the turn player must never be looked at for 311
            class Spy(dict):
                def get(s, k, d=None):
                    seen.append(k)
                    return dict.get(s, k, d)
            g.inst = Spy(real_inst)
            try:
                orig(311, None, player=0)
                self.assertFalse(gz0 & set(seen))
                seen.clear()
                g.tp = 1
                orig(311, None, player=0)
                self.assertTrue(gz0 & set(seen))
            finally:
                g.inst = real_inst


if __name__ == "__main__":
    unittest.main()
