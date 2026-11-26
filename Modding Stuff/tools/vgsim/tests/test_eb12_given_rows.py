"""EB12 given rows that were live on their own card (2026-11-18, vgsim glint L5): runs in both pools.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_eb12_given_rows
"""
import dataclasses
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class EB12GivenRowsHidden(unittest.TestCase):
    """EB12/002 (+S02) #3 "+5000 to your front-row Witch rear-guards" and EB12/022 #1 are rows GIVEN by another row, but kept
    the kind of the row they were copied from (1 / 2): a live CONT / AUTO of the card itself. In the hunt Mint's +5000
    applied 110,373 times with no SB6 paid. Specs fixed to kind 0 (not yet built: EB12 builds into mods/ only)."""

    def test_specs_say_kind_0(self):
        import json
        from pathlib import Path
        sets = Path(cdb.WORK) / "sets" / "eb12" / "cards" / "genesis"
        for name, idx in (("EB12_002_", 3), ("EB12_S02_", 3), ("EB12_022_", 1)):
            spec = json.loads(next(sets.glob(name + "*.json")).read_text(encoding="utf-8"))
            self.assertEqual(spec["abilities"][idx]["set"]["kind"], 0, name)

    def test_live_until_hidden(self):
        mint = next((c for c in ti.DB["cards"].values() if c.code == "EB12/002"), None)
        witch = next((c.id for c in ti.DB["cards"].values() if c.code.startswith("EB12/") and "Witch" in c.name
                      and c.type == cdb.T_UNIT and c.grade <= 2), None)
        if mint is None or witch is None:
            self.skipTest("EB12 not in this pool")
        i3 = next(k for k, a in enumerate(mint.abilities) if a.index == 3)
        orig = mint.abilities[i3]

        def bonus(kind):
            mint.abilities[i3] = dataclasses.replace(orig, kind=kind)
            try:
                g = ti.game(ti.V)
                ti.main_of(g, 0)
                ti.set_vg(g, 0, mint.id)
                u = ti.put(g, 0, witch, "FL")
                return g.power(u) - g.card(u).power
            finally:
                mint.abilities[i3] = orig
        self.assertEqual(bonus(1), 5000)       # the row as built before: Mint gives +5000 with nothing paid
        self.assertEqual(bonus(0), 0)          # hidden: only the unit #1 gives it to (after SB6) has it


if __name__ == "__main__":
    unittest.main()
