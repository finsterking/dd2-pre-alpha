"""VINTAGE-PR04 engine pieces (pr04.c, ours 2026-11-24; user: "fix the text only or not exact cards"):
  action 1966   the targets get [Power] + the ORIGINAL power of your front-row units (FL / FR) of clan replace_value (0 = any):
               VZ/001 Blaster Blade Burst #1
  history 370  your deck was shuffled by an effect of your card (an ability resolving, its card's owner = the deck's player),
               read with condition 1000 subject 370: PR/0236 Dandelion Musketeer, Mirkka
Both are vgsim-only until an installed engine ships pr04.c (game_features p4_front_orig / p4_shuffle_hist).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_pr04_engine_20261124
"""
import os
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

_OLD = None


def setUpModule():
    global _OLD
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    _OLD = os.environ.get("VGSIM_PRIVATE")
    os.environ["VGSIM_PRIVATE"] = "1"          # pr04.c is not in an installed engine yet


def tearDownModule():
    if _OLD is None:
        os.environ.pop("VGSIM_PRIVATE", None)
    else:
        os.environ["VGSIM_PRIVATE"] = _OLD


def _front(g):
    """two deck units of player 0 on FL / FR, one more on BC"""
    units = [u for u in g.p[0].deck if g.card(u).type in (cdb.T_UNIT, cdb.T_TRIGGER)][:3]
    for u, pos in zip(units, ("FL", "FR", "BC")):
        g._move(u, "circle", pos)
    return units


class FrontRowOriginalPower(unittest.TestCase):
    @ti.covers(("action", 1966))
    def test_966_sums_front_row_of_the_clan(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        fl, fr, bc = _front(g)
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, 2)
        for clan, want in ((g.card(fl).clan, sum(g.card(u).power for u in (fl, fr) if g.card(u).clan == g.card(fl).clan)),
                           (0, g.card(fl).power + g.card(fr).power)):
            before = g.power(vg)
            with mock.patch.object(ip, "targets", return_value=[vg]):
                ip.effect(g, f, {"action": 1966, "target": 0x210000, "replace_value": clan, "duration": 1})
            self.assertEqual(g.power(vg) - before, want, f"clan {clan}: back-row {g.name(bc)} must not count")

    def test_966_locked_card_is_not_a_unit(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        fl, fr, _bc = _front(g)
        g.inst[fl].locked = True
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, 2)
        before = g.power(vg)
        with mock.patch.object(ip, "targets", return_value=[vg]):
            ip.effect(g, f, {"action": 1966, "target": 0x210000, "replace_value": 0, "duration": 1})
        self.assertEqual(g.power(vg) - before, g.card(fr).power)


class DeckShuffledByYourCard(unittest.TestCase):
    def test_370_written_only_for_your_cards_effect(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        n370 = lambda i: sum(1 for r in g.p[i].turn_hist if r[0] == 1370)   # noqa: E731
        g._hist_ctx = None
        g.shuffle(0)
        self.assertEqual(n370(0), 0, "a rule shuffle (no ability resolving) writes nothing")
        g._hist_ctx = (3, (1, False, "unit", g.inst[g.vg(1)].cid))
        g.shuffle(0)
        self.assertEqual(n370(0), 0, "your opponent's card shuffling your deck writes nothing")
        g._hist_ctx = (3, (0, True, "unit", g.inst[vg].cid))
        g.shuffle(0)
        g._hist_ctx = None
        self.assertEqual((n370(0), n370(1)), (1, 0), "your card's effect shuffled your deck: one record in your list")

    @ti.covers(("cond", 1000))
    def test_condition_1000_subject_370(self):
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(None, 0, vg, g.inst[vg].cid, 2)
        cond = {"kind": 1000, "subject": 1370, "subject_value": 1, "count": 0, "count_compare": 0}
        self.assertFalse(ip.conditions_ok(g, f, [cond]), "no shuffle yet")
        g._hist_ctx = (3, (0, True, "unit", g.inst[vg].cid))
        g.shuffle(0)
        g._hist_ctx = None
        self.assertTrue(ip.conditions_ok(g, f, [cond]), "after your card's effect shuffled your deck")


if __name__ == "__main__":
    unittest.main()
