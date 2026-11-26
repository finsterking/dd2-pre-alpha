"""2026-11-19 C2 keywords (c2-engine).

Resist (G-BT02+): CONT action 14 on 0x210000 = status 8 CannotChoice on THIS unit (retail D-BT01/020#0).

vgsim used to flag ALL the owner's rear-guards (and never the vanguard); now only the target units, and only the opponent's
selects skip them.
Darkness / Unite (import_super cond 804 / 803): condition 1000 on this turn's history, subject 70 PutSoul count 1 /
subject 50 EntryRearguard count 2 (shortcut kept: calls to GC are not counted).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_c2_keywords_20261119
"""

import unittest

from vgsim import interp as ip
from vgsim.tests import test_interp as ti


class Resist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("action", 14))
    def test_only_this_unit_and_only_the_opponent(self):
        g = ti.game(ti.V)
        res = ti.put(g, 1, ti.cid_of("D-BT01/020"), "FL")       # Resist-like unit (action 14 on itself)
        plain = ti.put(g, 1, g.inst[g.p[1].hand[0]].cid, "FR")
        g._cc = None
        self.assertIn("unchoosable", g.cont_flags(res))
        self.assertNotIn("unchoosable", g.cont_flags(plain))
        sel = {"zone": 0x1000E, "number": 0x10001}             # the opponent's rear-guards
        f0 = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        cands = ip.select_cands(g, f0, sel)
        self.assertNotIn(res, cands)
        self.assertIn(plain, cands)
        f1 = ip.Frame(None, 1, g.vg(1), g.inst[g.vg(1)].cid, "auto")
        own = ip.select_cands(g, f1, {"zone": 0x10003, "number": 0x10001})   # your rear-guards: your own effect may
        self.assertIn(res, own)


class DarknessUnite(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    @ti.covers(("condition", 1000))
    def test_darkness_and_unite(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        dark = {"kind": 1000, "subject": 70, "count": 1}
        unite = {"kind": 1000, "subject": 50, "count": 2}
        self.assertFalse(ip.condition(g, f, dark))
        g.move(g.p[0].hand[0], "soul")
        self.assertTrue(ip.condition(g, f, dark))
        g.call(g.p[0].hand[0], "FL")
        self.assertFalse(ip.condition(g, f, unite))
        g.call(g.p[0].hand[0], "FR")
        self.assertTrue(ip.condition(g, f, unite))
        self.assertFalse(ip.condition(g, ip.Frame(None, 1, g.vg(1), g.inst[g.vg(1)].cid, "auto"), unite))


if __name__ == "__main__":
    unittest.main()
