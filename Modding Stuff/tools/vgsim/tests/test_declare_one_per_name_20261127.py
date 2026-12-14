"""2026-11-27 declare.c (Magus "declare a card name"): after condition 1050 the deck pick shows ONE card per name, by card
id, so neither the deck order nor the copy counts show (testers' report; user's pick). Action 520 / condition 1051 end it.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_declare_one_per_name_20261127
"""

import unittest

from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_codes_m3 import cid


def setUpModule():
    ti.setUpModule()


class DeclareOnePerName(unittest.TestCase):
    def test_pick_one_per_name(self):
        g = ti.game(ti.V)
        vg = ti.set_vg(g, 0, cid("EB07/004"))
        ti.main_of(g, 0)
        ab = ti.DB["cards"][cid("EB07/004")].abilities[0]
        sel = ab.st[1]["selects"][0]
        f = ip.Frame(ab, 0, vg, cid("EB07/004"), "auto")
        plain = ip.select_cands(g, f, dict(sel, filters=0))         # the whole deck, no clan filter
        names = [g.card(u).name for u in plain]
        self.assertGreater(len(names), len(set(names)), "the test deck needs copies")
        self.assertTrue(ip.condition(g, f, {"kind": 1050}))
        hidden = ip.select_cands(g, f, dict(sel, filters=0))
        hnames = [g.card(u).name for u in hidden]
        self.assertEqual(len(hnames), len(set(hnames)))             # one card per name
        self.assertEqual(set(hnames), set(names))                   # every name is there
        self.assertEqual([g.inst[u].cid for u in hidden], sorted(g.inst[u].cid for u in hidden))   # fixed order
        f.sel[0] = [hidden[0]]
        ip.effect(g, f, {"action": 520, "target": 0x1b0000})
        self.assertEqual(ip.select_cands(g, f, dict(sel, filters=0)), plain)   # 520: the whole deck again
        self.assertTrue(ip.condition(g, f, {"kind": 1050}))
        self.assertTrue(ip.condition(g, f, {"kind": 1051}))
        self.assertEqual(ip.select_cands(g, f, dict(sel, filters=0)), plain)   # 1051 too


if __name__ == "__main__":
    unittest.main()
