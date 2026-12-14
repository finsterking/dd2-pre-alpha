"""adopt-1335 2026-12-07: two Super FIX57-64 fixes that hit OUR imported G rows (super:14911#0, super:5403#3).

- G-CHB01/022 Emit Hammer Dragon #0 "search your deck for up to one grade 1 or greater card": our deck select kept Super's old
  zone low 1, which ignores grade / grade_compare (exe 0x1400b5f50: only the low-9 family reads them), so ANY card could be
  called. Super FIX6x moved it to low 9; ours uses the proven grade pair instead (filter 18 = grade >= V, value 1).
- G-FC01/033 Destruction Tyrant, Archraider #1 "you may pay the cost": Super's Tachikaze sweep set the optional flag 0x10000.

    cd "Modding Stuff/tools"; $env:VGSIM_EXTRA_MODS="vintage_g_chb01,vintage_g_fc01"; $env:VGSIM_G_TEST="1"
    python -E -X utf8 -m unittest vgsim.tests.test_super_fix64_rows_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_td01_td03,vintage_g_bt01,vintage_g_eb01,vintage_g_bt02,vintage_g_fc01,vintage_g_chb01"

from vgsim import carddb as cdb   # noqa: E402

BY = {}


def setUpModule():
    try:
        db = cdb.load_db()
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in db["cards"].values()})
    if "G-CHB01/022" not in BY or "G-FC01/033" not in BY:
        raise unittest.SkipTest("vintage_g_chb01 / vintage_g_fc01 not in the card cache (VGSIM_EXTRA_MODS)")


def pairs(sel):
    return [(sel.get(f), sel.get(f + "_value")) for f in ("filter", "filter2", "filter3")][:sel.get("filters", 0)]


class SuperFix64Rows(unittest.TestCase):
    def test_emit_hammer_searches_grade_1_or_greater_only(self):
        sel = [s for st in BY["G-CHB01/022"].abilities[0].st for s in st["selects"] if s["zone"] >> 16 == 5]
        self.assertEqual(len(sel), 1, "one deck search")
        s = sel[0]
        grade_low9 = (s["zone"] & 0xFFFF) == 9 and s.get("grade") == 1
        self.assertTrue(grade_low9 or (18, 1) in pairs(s), f"grade >= 1 must be checked: zone {s['zone']:#x}, pairs {pairs(s)}")

    def test_archraider_retire_cost_is_optional(self):
        self.assertTrue(BY["G-FC01/033"].abilities[1].flags & 0x10000, "\"you may pay the cost\" = flag 0x10000")


if __name__ == "__main__":
    unittest.main()
