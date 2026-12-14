"""End-phase unlock fires the FightActUnlock events (C3 builder A 2026-11-27, g-engine RE: end_phase_unlock 0x1400daacc builds the
same FightActUnlock as an effect, vf38 0x1400eae30 fires 242 + 233 to the owner + 231). vgsim fired only 242 before, so 'this card
is unlocked during your turn' (231, G-CB06/012) and 'your other card is unlocked' (233, G-TD15/008) never saw the end-phase unlock."""
import unittest

from vgsim.tests import test_interp as ti


def setUpModule():
    ti.setUpModule()


class EndPhaseUnlock(unittest.TestCase):
    def test_end_phase_unlock_fires_233_and_231(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        u = ti.put(g, 0, ti.cid_of("BT01/001"), "FL")
        g.lock(u, 1)
        fired = []
        orig = g.fire
        g.fire = lambda ev, *a, **k: (fired.append(ev), orig(ev, *a, **k))[1]
        g._phase_end()
        self.assertFalse(g.inst[u].locked)
        for ev in (242, 233, 231):
            self.assertIn(ev, fired, f"event {ev} not fired by the end-phase unlock")


if __name__ == "__main__":
    unittest.main()
