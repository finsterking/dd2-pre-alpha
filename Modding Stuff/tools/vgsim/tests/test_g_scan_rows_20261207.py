"""2026-12-07 G scan: G-BT10/083 Robust Stealth Rogue, Terukage #1 gives its same-column rear-guards hidden row #3 "{CONT}{RC}:
Resist". The Super row #3 put action 147 (status 70 CannotGCallTriggerUnit, a PLAYER status) on "this unit": no Resist in game.
Resist = action 14 on 0x210000 (status 8 CannotChoice; retail D-BT01/020). Fix staged in
notes/handoffs/g_scan_20261207/stage_teruka_resist.py (after the pack's "install done"); this test skips until that build.
why missed: the row came "as is" from the Super; nothing checked that a player status sat on a unit (now vgsim.row_reach).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_g_scan_rows_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_bt10"

from vgsim import carddb as cdb   # noqa: E402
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


class TerukaResist(unittest.TestCase):
    def setUp(self):
        if "G-BT10/083" not in BY:
            self.skipTest("vintage_g_bt10 not in the card cache")
        if BY["G-BT10/083"].abilities[3].st[0]["effects"][0]["action"] == 147:
            self.skipTest("fix staged: run notes/handoffs/g_scan_20261207/stage_teruka_resist.py after the pack's install done")

    def test_row(self):
        e = BY["G-BT10/083"].abilities[3].st[0]["effects"][0]
        self.assertEqual((e["action"], e["target"]), (14, 0x210000))

    def test_same_column_rear_guard_cannot_be_chosen(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        t = take(g, 0, BY["G-BT10/083"].id)
        g.move(t, "circle", "FL")
        rg = next(u for u in g.p[0].deck if g.card(u).type == cdb.T_UNIT and u != t)
        g.move(rg, "circle", "BL")
        g._cc = None
        self.assertTrue(g.flag(rg, "unchoosable"), "the rear-guard behind Terukage has Resist")


if __name__ == "__main__":
    unittest.main()
