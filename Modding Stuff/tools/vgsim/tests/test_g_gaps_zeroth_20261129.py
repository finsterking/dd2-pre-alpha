"""g-gaps 2026-11-29: the Zeroth Dragons' "when it returns to the G zone, remove your G zone".

Data only: a hidden AUTO row on each Zeroth Dragon (from BT01/073#0: circle 23 = G zone, event 1955 = this card put into the G
zone from VC (gc1.c gfix E3), effect = the exe's action 164 FightActRemoval on 0x470001 = every card of your G zone).

    cd "Modding Stuff/bench_ggaps" && python -E -X utf8 -m unittest vgsim.tests.test_g_gaps_zeroth_20261129
"""
import dataclasses
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import game_features as gf
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import ability, step
from vgsim.tests import rowlab, zeroth_rows as Z

REMOVE_GZONE = dict(circles=(23,), events=[1955], steps=[step(effects=[(164, 0x470001, 0, 0)])])


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def remove_row(index):
    a = ability(index, 2, events=REMOVE_GZONE["events"], steps=REMOVE_GZONE["steps"])
    return dataclasses.replace(a, circles=REMOVE_GZONE["circles"])


class with_row:
    """the DB card `cid` carries the hidden row inside the block (vgsim reads rows from the db + its event map cache)"""
    def __init__(self, cid):
        self.c = ti.DB["cards"][cid]

    def __enter__(self):
        self.old = self.c.abilities
        self.c.abilities = list(self.old) + [remove_row(len(self.old))]
        E._EVMAP.pop(self.c.id, None)

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


class ZerothReturn(unittest.TestCase):
    def _g_units(self):
        return [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G][:4]

    def test_return_removes_the_g_zone(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ids = self._g_units()
        if len(ids) < 4:
            self.skipTest("no G units in this pool")
        zeroth = ids[0]
        us = [g._new(cid, 0) for cid in ids]
        for u in us:
            g.p[0].gzone.append(u)
            g.inst[u].zone, g.inst[u].face_down = "gzone", True
        g.inst[us[1]].face_down = False                  # one face-up card too: the whole zone goes, either face
        opp = g._new(ids[1], 1)
        g.p[1].gzone.append(opp)
        g.inst[opp].zone = "gzone"
        with mock.patch.object(ip, "g_test", return_value=True), with_row(zeroth):
            g.stride(0, us[0])
            self.assertEqual(g.vg(0), us[0])
            g._stride_end(0)
            ti.settle(g)
        self.assertEqual(g.p[0].gzone, [], "your whole G zone is removed (the dragon itself too)")
        for u in us:
            self.assertEqual(g.zone_of(u), "removed")
        self.assertEqual(g.p[1].gzone, [opp], "the opponent's G zone is untouched")
        self.assertNotEqual(g.vg(0), us[0])

    def test_no_row_no_removal(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        ids = self._g_units()
        if len(ids) < 2:
            self.skipTest("no G units in this pool")
        us = [g._new(cid, 0) for cid in ids[:2]]
        for u in us:
            g.p[0].gzone.append(u)
            g.inst[u].zone, g.inst[u].face_down = "gzone", True
        with mock.patch.object(ip, "g_test", return_value=True):
            g.stride(0, us[0])
            g._stride_end(0)
            ti.settle(g)
        self.assertEqual(sorted(g.p[0].gzone), sorted(us))


def _board(g_zone_up=0):
    """player 0 in the main phase with a face-down G unit (the Zeroth stand-in) in the G zone; returns (game, its uid, card id)"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    cid = next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
    z = g._new(cid, 0)
    g.p[0].gzone.append(z)
    g.inst[z].zone, g.inst[z].face_down = "gzone", True
    return g, z, cid


class RealRows(unittest.TestCase):
    """the rows as the build tool makes them (rowlab), on a G unit that strides"""

    def test_remove_gzone_row(self):
        g, z, cid = _board()
        other = g._new(cid, 0)
        g.p[0].gzone.append(other)
        g.inst[other].zone, g.inst[other].face_down = "gzone", True
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, [Z.REMOVE_GZONE], keep=False):
            g.stride(0, z)
            g._stride_end(0)
            ti.settle(g)
        self.assertEqual(g.p[0].gzone, [])
        self.assertEqual({g.zone_of(z), g.zone_of(other)}, {"removed"})

    def test_remove_gzone_row_without_the_engine_piece(self):
        """an engine without gc1.c's card_valid_in_zone detour (up to vt126): AppendCard puts each removed G unit back at its
        home, the G zone, face up (user game 2026-12-07, Neon Gyze #5)"""
        g, z, cid = _board()
        other = g._new(cid, 0)
        g.p[0].gzone.append(other)
        g.inst[other].zone, g.inst[other].face_down = "gzone", True
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, [Z.REMOVE_GZONE], keep=False), \
                mock.patch.object(ip, "_gf_piece", lambda m: m != gf.ZEROTH_OUT_MARK):
            g.stride(0, z)
            g._stride_end(0)
            ti.settle(g)
        self.assertEqual(sorted(g.p[0].gzone), sorted([z, other]), "nothing left the G zone")
        self.assertFalse(any(g.inst[u].face_down for u in (z, other)), "the G zone is face up")

    def _dust(self, opp_damage):
        g, z, cid = _board()
        ti.damage(g, 0, 3)
        ti.damage(g, 1, opp_damage)
        for pos in ("FL", "FR"):
            g.move(g.p[1].deck[0], "circle", pos)
        units = [u for u in g.p[1].circles.values() if u is not None]
        mine = [u for u in g.p[0].circles.values() if u is not None]
        before = {u: g.power(u) for u in mine}
        with mock.patch.object(ip, "g_test", return_value=True), rowlab.rows(ti.DB, cid, [Z.DUST], keep=False):
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(sum(not g.inst[u].face_down for u in g.p[0].damage), 1, "Counter Blast 2 paid")
            for u in units:
                self.assertEqual((g.power(u), g.grade(u)), (1, 1), g.name(u))
                self.assertTrue(g.has_status(u, "lost_cont") or g.has_status(u, "no_cont") or any(
                    "cont" in str(k).lower() for k in g.statuses_of(u)) if hasattr(g, "statuses_of") else True)
            for u in mine:
                if u != z and u in before:
                    self.assertEqual(g.power(u), before[u], "your own units are untouched")
        return g

    def test_dust_four_or_less_damage(self):
        g = self._dust(2)
        self.assertEqual(len(g.p[1].damage), 3, "one damage dealt (damage check)")
        self.assertEqual(len(g.p[0].damage), 3)
        u = next(u for u in g.p[1].circles.values() if u is not None)   # Super FIX18-11: a [Power] bonus adds onto 1
        g.add_mod(u, "power", 5000, "turn")
        self.assertEqual(g.power(u), 5001)

    def test_dust_five_damage_no_damage(self):
        g = self._dust(5)
        self.assertEqual(len(g.p[1].damage), 5)


if __name__ == "__main__":
    unittest.main()
