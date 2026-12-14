"""2026-12-11 (user: "can we fix vgsim to find that stuff?"): the hunt's quiet-point invariants now flag a G unit still on RC
on a turn after it was called there. G units on RC go to the G zone face up at the end of the turn (G-BT10/008 Yasuie Gouma
reminder text), and the exe returns only the VC G unit (FightEndPhase state 3), so a card that calls G units to RC needs its own
end-of-turn row. Before this check the hunt saw nothing wrong with a G unit sitting on RC for the rest of the fight.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_gunit_rc_invariant_20261211
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
os.environ.setdefault("VGSIM_EXTRA_MODS", "vintage_g_tcb02,vintage_g_bt10,vintage_g_bt13")

from vgsim import carddb as cdb  # noqa: E402
from vgsim import hunt  # noqa: E402
from vgsim.tests import test_interp as ti  # noqa: E402

DB = {}
TENMA = 23304          # G-TCB02/004, a "Yasuie" G unit
KEY = "INVARIANT: a G unit called to RC on an earlier turn is still on RC"


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if TENMA not in DB["cards"]:
        raise unittest.SkipTest("vintage_g_tcb02 not in the card cache")


class GUnitOnRc(unittest.TestCase):
    def _board(self, placed_turn_delta):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        u = ti.to(g, 0, TENMA, "gzone")
        g.p[0].gzone.remove(u)
        g.p[0].circles["FL"] = u
        g.inst[u].zone, g.inst[u].pos, g.inst[u].face_down = "circle", "FL", False
        g.inst[u].placed = g.turn + placed_turn_delta
        probe = hunt.Probe(DB)
        hunt.quiet_checks(g, probe)
        return probe.c[probe.key(TENMA, 0)][KEY]

    def test_g_unit_left_from_an_earlier_turn_is_flagged(self):
        self.assertEqual(self._board(-1), 1)

    def test_g_unit_called_this_turn_is_fine(self):
        self.assertEqual(self._board(0), 0)


class GUnitHomeScenario(unittest.TestCase):
    """The set audit (scenario._with_later) plays a card whose text has the "put all G units on {RC} into your G zone" reminder
    to the end of the turn and fails it if a G unit is still on RC (the reminder never matched LATER: it follows '. (')."""
    YASUIE = (25108, 25236, 25246, 23304, 23401, 25810, 25926)

    def _gouma(self):
        from vgsim import scenario
        return scenario.run_all(r"G-BT10/008$", False)["25108#1"]

    def test_fixed_rows_pass(self):
        r = self._gouma()
        self.assertEqual(r["result"], "resolved")
        self.assertFalse([m for m in r.get("missing") or [] if "G units still on RC" in m], r.get("missing"))

    def test_without_the_home_rows_it_fails(self):
        from vgsim import engine
        engine._EVMAP.clear()                              # card id -> event rows, cached by the run before
        saved = {}
        for cid in self.YASUIE:
            c = DB["cards"].get(cid)
            if c is None:
                continue
            saved[cid] = list(c.abilities)
            c.abilities[:] = [a for a in c.abilities if not (70 in {e & 0xFFFF for e in a.events}
                                                             and any(e["action"] == 207 for st in a.st for e in st["effects"]))]
        try:
            r = self._gouma()
        finally:
            for cid, abs_ in saved.items():
                DB["cards"][cid].abilities[:] = abs_
            engine._EVMAP.clear()
        self.assertTrue([m for m in r.get("missing") or [] if "G units still on RC" in m], r.get("missing"))


if __name__ == "__main__":
    unittest.main()
