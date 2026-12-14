"""2026-12-07 (user: "keep improving vgsim so it dont miss anything"): the exe's CONT collector cont_collect 0x140326f10 walks
the fighter's whole card array (+0x448) and asks each CONT row's circles (vf15 -> circle_check 0x140312ca0 / circle_hook), so a
CONT works wherever its circle opens. vgsim walked a zone list that left out the deck (13), the ride deck (14) and the G zone
(22 / 23; 24 since Gaoield). Rows it missed: G-BT09/009 Metapulsar, Split Pegasus #1 (G zone face up: front-row Zodiac Time
Beasts +1000 in your turn), G-BT11/050 Knight of Pulsation, Starius #0 ("{CONT}(Deck)" grade +1 with an Altmile vanguard: what
deck searches see), G-BT11/001 Gancelot #2 (circle 22), 40 more deck CONTs (author / retail: Sephirog, Freydis ...).
why missed: vgsim's walk was a hand-made zone list; no check compared it with the exe's walk.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_cont_walk_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_bt09,vintage_g_bt11,vintage_g_td01_td03"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}
ZTB, ALTMILE = 127, 494


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _unit(pred):
    return next(c.id for c in DB["cards"].values() if c.type == cdb.T_UNIT and pred(c))


class ContWalk(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def test_split_pegasus_face_up_in_the_g_zone(self):
        if "G-BT09/009" not in BY:
            self.skipTest("vintage_g_bt09 not in the card cache")
        g = _game()
        beast = take(g, 0, _unit(lambda c: ZTB in (getattr(c, "races", None) or ()) or getattr(c, "race", None) == ZTB))
        g.move(beast, "circle", "FL")
        before = g.power(beast)
        peg = take(g, 0, BY["G-BT09/009"].id)
        g.move(peg, "gzone")
        g.inst[peg].face_down = False
        g._cc = None
        self.assertEqual(g.power(beast) - before, 1000, "face-up Split Pegasus: your front-row Zodiac Time Beast +1000")
        g.inst[peg].face_down = True
        g._cc = None
        self.assertEqual(g.power(beast), before, "face down: nothing")

    def test_starius_grade_in_the_deck(self):
        if "G-BT11/050" not in BY or "G-TD02/002" not in BY:
            self.skipTest("vintage_g_bt11 not in the card cache")
        g = _game()
        alt = BY["G-TD02/002"].id                          # Blue Sky Knight, Altmile (the row checks the VC name, part 494)
        g.move(g.vg(0), "soul")
        g.move(take(g, 0, alt), "circle", "VC")
        st = take(g, 0, BY["G-BT11/050"].id)
        if g.zone_of(st) != "deck":
            g.move(st, "deck")
        g._cc = None
        self.assertEqual(g.grade(st), BY["G-BT11/050"].grade + 1, "Starius in the deck with an Altmile vanguard: grade +1")


if __name__ == "__main__":
    unittest.main()
