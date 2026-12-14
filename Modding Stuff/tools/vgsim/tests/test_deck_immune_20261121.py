"""gc1.c gfix-engine-3 action 1961 / status 594 (G test): G-CB04/040 #0 Progress Second Dragon "cannot be put into your deck by
the effect of your cards with "Chronoscommand" in its card name" (effect_put_deck 0x1402ffb40 detour), mirrored as interp._deck_ok.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_deck_immune_20261121
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


class DeckImmune(unittest.TestCase):
    @ti.covers(("action", 1961))
    def test_961(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        prog, src = [u for u in g.p[0].hand if g.card(u).is_unit][:2]
        opp = next(u for u in g.p[1].hand)
        f = ip.Frame(None, 0, src, g.inst[src].cid, 2)
        flags = {prog: {("deck_immune", 15, 777)}}
        with mock.patch.object(type(g), "cont_flags", lambda self, u: flags.get(u, ())), \
                mock.patch.object(cdb, "has_name_part", lambda card, part, parts, accidents=True: part == 777):
            self.assertFalse(ip._deck_ok(g, f, prog))                      # your matching source: stays
            flags[prog] = {("deck_immune", 15, 778)}
            self.assertTrue(ip._deck_ok(g, f, prog))                       # the pair fails: it goes
            flags[prog] = {("deck_immune", 15, 777)}
            fo = ip.Frame(None, 1, opp, g.inst[opp].cid, 2)
            self.assertTrue(ip._deck_ok(g, fo, prog))                      # the opponent's card: it goes
            flags[prog] = set()
            self.assertTrue(ip._deck_ok(g, f, prog))                       # no 594: it goes


class ZeroCount(unittest.TestCase):
    def test_dynamic_zero_selects_nothing(self):
        """select_number 0x140311530: a count field of 0 = all candidates (raw field test at 0x1403115ae); a dynamic number
        (951-957 ...) that resolves to 0 writes request max 0 = nothing chosen (gfix-engine-3 2026-11-21, checker-3's sweep)"""
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        s = {"zone": 0x40001, "number": (952 << 16) | 1}             # your hand, "your retired this resolution" (none)
        st = {"selects": [s], "effects": [], "costs": [], "conditions": []}
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertTrue(ip._do_select(g, f, st, s))
        self.assertEqual([u for u in f.sel[0] if isinstance(u, int)], [])


class Action42(unittest.TestCase):
    @ti.covers(("action", 42))
    def test_42_reveal_bottom(self):
        """dispatcher case 42 (0x1402f559b, effect_put_deck flags 0, 1, 0, 1): revealed, then to the deck bottom"""
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        u = next(x for x in g.p[0].hand if g.card(x).is_unit)
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 2)
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 42, "target": 0x1B0000})
        self.assertEqual(g.p[0].deck[0], u)                                # deck bottom = index 0
        self.assertIn((ip.RES_TO_DECK, u), f.results)


if __name__ == "__main__":
    unittest.main()
