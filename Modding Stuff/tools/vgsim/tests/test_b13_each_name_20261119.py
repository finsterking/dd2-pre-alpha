"""B13 (2026-11-19, G-BT07/039 #0 Nine Break Hustler, G-TCB02/005 #0 Aragoto Spark): "search your deck for cards with the same
name as EACH of those units" = the live engine's zone low 0xF7 (namesel.c 10.6.95: ANY card chosen in select 0, OR). No new
engine piece; vgsim mirror added. shortcut: no "up to one of each name" cap (as the engine).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_b13_each_name_20261119
"""
import unittest
import unittest.mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class EachChosenName(unittest.TestCase):
    def test_any_chosen_name(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        deck = g.p[0].deck
        names = []
        picks = []
        for u in deck:                                       # two chosen cards with different names
            n = g.card(u).name
            if n not in names and sum(g.card(x).name == n for x in deck) >= 2:
                names.append(n)
                picks.append(u)
            if len(picks) == 2:
                break
        self.assertEqual(len(picks), 2)
        for u in picks:
            g.move(u, "drop")
        f = ip.Frame(None, 0, None, g.inst[picks[0]].cid, 2)
        f.sel[0] = list(picks)
        with unittest.mock.patch.object(ip, "engine_at_least", return_value=True):
            out = ip.zone_cards(g, 0, 0x500F7, f, None, {})
            last = ip.zone_cards(g, 0, 0x5001F, f, None, {})
        self.assertEqual({g.card(u).name for u in out}, set(names))      # both names (0x1f: only the last)
        self.assertEqual({g.card(u).name for u in last}, {names[1]})
        f.sel[0] = []
        with unittest.mock.patch.object(ip, "engine_at_least", return_value=True):
            self.assertEqual(ip.zone_cards(g, 0, 0x500F7, f, None, {}), [])   # nothing chosen -> nothing


if __name__ == "__main__":
    unittest.main()
