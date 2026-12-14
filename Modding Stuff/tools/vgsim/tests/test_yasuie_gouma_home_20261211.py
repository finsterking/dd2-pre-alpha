"""2026-12-11 user bug (in game, Tester add-on 1.8.54-T): G-BT10/008 Rogue Deity of the Third Realm, Yasuie Gouma #1 calls up to
two face-up "Yasuie" G units from the G zone to RC; at the end of the turn they stayed on RC ("(At the end of the turn, put all
G units on RC into your G zone face up)"). The exe's end phase (FightEndPhase 0x1400dac20 state 3) unstrides the VC G unit only.
Fix: every "Yasuie" G unit (Gouma, Tenma, Genma: all 7 printings) gets a hidden RC row from retail D-BT13/067#1 (end of your
turn, this unit) with action 207: gc1.c gc1_unstride_207_effect sends a G unit off the VC home face up (no 1946 GB tally).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_yasuie_gouma_home_20261211
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
os.environ.setdefault("VGSIM_EXTRA_MODS", "vintage_g_tcb02,vintage_g_bt10,vintage_g_bt13")

from vgsim import carddb as cdb  # noqa: E402
from vgsim.engine import RCS  # noqa: E402
from vgsim.tests import test_interp as ti  # noqa: E402

DB = {}
GOUMA, TENMA, GENMA = 25108, 23304, 25810
YASUIE_G = {"G-BT10/008": GOUMA, "G-BT10/S06": 25236, "G-BT10/S16": 25246, "G-TCB02/004": TENMA, "G-TCB02/S01": 23401,
            "G-BT13/010": GENMA, "G-BT13/S06": 25926}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in DB["cards"] for c in YASUIE_G.values()):
        raise unittest.SkipTest("vintage_g_bt10 / g_tcb02 / g_bt13 not in the card cache")


def home_rows(cid):
    """RC rows on 'end of your turn' (70) that do 207 on this unit"""
    return [a for a in DB["cards"][cid].abilities if 2 in a.circles and 70 in {e & 0xFFFF for e in a.events}
            and any(e["action"] == 207 and e["target"] == 0x210000 for s in a.st for e in s["effects"])]


class YasuieGoumaHome(unittest.TestCase):
    def test_every_yasuie_g_unit_has_the_home_row(self):
        for code, cid in YASUIE_G.items():
            self.assertEqual(len(home_rows(cid)), 1, f"{code}: one hidden 'end of turn -> G zone face up' row")

    def test_called_g_units_go_home_at_end_of_turn(self):
        self._call_two_then_end(gouma_called=False)

    def test_called_gouma_goes_home_at_end_of_turn(self):
        """the user's board: the Gouma the cost turned face up is one of the two called"""
        self._call_two_then_end(gouma_called=True)

    def _call_two_then_end(self, gouma_called):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        gu = ti.to(g, 0, GOUMA, "gzone")
        g.stride(0, gu)
        g.standby.clear()
        down = ti.to(g, 0, GOUMA, "gzone")                  # the cost: a face-down Gouma turned face up
        g.inst[down].face_down = True
        called = [down] if gouma_called else [ti.to(g, 0, GENMA, "gzone")]
        called.insert(0, ti.to(g, 0, TENMA, "gzone"))
        for u in called[:1] + ([] if gouma_called else called[1:]):
            g.inst[u].face_down = False
        g.pending = (0, "main", None)
        act = ("act", gu, GOUMA, 1)
        self.assertIn(act, g.legal_moves())
        g.apply(act)

        def pick(g_, kind, moves):
            if kind != "ab_select":
                return None
            both = [m for m in moves if m[0] == "pick" and isinstance(m[1], (tuple, list)) and set(called) <= set(m[1])]
            one = [m for m in moves if m[0] == "pick" and m[1] in called]
            return (both or one or [m for m in moves if m[0] == "done"] or [None])[0]
        ti.settle(g, pick)
        log = lambda: "\n".join(map(str, g.log_lines[-60:]))   # noqa: E731
        self.assertTrue(all(g.pos_of(u) in RCS for u in called), "both G units called to RC\n" + log())
        g.phase, g.pending = "end", None
        g._run()
        while g.pending and g.tp == 0:
            ti.settle(g)
        for u in called:
            self.assertEqual((g.inst[u].zone, g.inst[u].face_down), ("gzone", False),
                             f"{g.name(u)} back in the G zone face up at the end of the turn\n" + log())
        self.assertTrue(all(g.p[0].circles[c] not in called for c in RCS))
        want = 3 if gouma_called else 4                    # the strided Gouma + the cost Gouma + the called, each once
        self.assertEqual(g.generation_break(0), want, "GB counts each face-up G unit once")


if __name__ == "__main__":
    unittest.main()
