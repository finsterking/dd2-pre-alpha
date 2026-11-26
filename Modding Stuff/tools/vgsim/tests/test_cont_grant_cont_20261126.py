"""2026-11-26 (c3-builder-b): a CONT row that a CONT gives (action 18) applies too.

G-TD03/002 Ranunculus Flower Maiden, Ahsha (installed, vintage_g_td01_td03): GB2 VC CONT action 18 gives every unit of yours
hidden row #2 "during your turn, if you have another unit with the same name, this unit +5000". vgsim read the grants with
cont_flags(), which is empty while CONTs are applied, so the given CONT never applied (two Patricias stayed at 11000).
Engine._cont_granted now reads the previous pass's flags and _cont runs a second pass when a CONT gave a row.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_cont_grant_cont_20261126
"""

import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    ti.setUpModule()


def _card(code):
    return next((c for c in ti.DB["cards"].values() if c.code == code), None)


class ContGivenCont(unittest.TestCase):
    def board(self, pair):
        ahsha, g_unit = _card("G-TD03/002"), next(c for c in ti.DB["cards"].values() if c.type == cdb.T_G)
        if ahsha is None:
            self.skipTest("vintage_g_td01_td03 not loaded")
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        for _ in range(2):                                   # Generation Break 2: two face-up G units in the G zone
            u = ti.to(g, 0, g_unit.id, "gzone")
            g.inst[u].face_down = False
        ti.set_vg(g, 0, ahsha.id)
        mate = next(c for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and not c.abilities and c.grade == 2)
        a = ti.put(g, 0, mate.id, "FL")
        if pair:
            ti.put(g, 0, mate.id, "FR")
        g._cc = None
        return g, a, mate

    def test_two_same_name_units_get_5000(self):
        g, a, mate = self.board(True)
        self.assertEqual(g.power(a), mate.power + 5000)

    def test_a_lone_unit_gets_nothing(self):
        g, a, mate = self.board(False)
        self.assertEqual(g.power(a), mate.power)


if __name__ == "__main__":
    unittest.main()
