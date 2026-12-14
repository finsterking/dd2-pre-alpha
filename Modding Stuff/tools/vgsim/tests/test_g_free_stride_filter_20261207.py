"""2026-12-07 filtered free Stride (follow-up of the High Flame user bug, g-text-only-2): action 312 gives player status 168
CanNextStrideWithoutPayingCost; the exe asks it with NO card at its four Stride sites (0x140112a30(player card +0x68, 0xA8, NULL,
1) at 0x1402df2ea cost count / 0x140322d75 use-up / 0x1401465f3 cost UI / 0x14012b373 pay request), so a status that keeps the
effect's replace pair never matches. gc1.c (FS_CARD_MARK) passes the striding G unit there: the pair (record_filter_pairs
0x1400b1e20) is tested on it. The three rows get their Super filters back (High Flame 'Overlord' part 2, Dudley Jetter 'Dudley'
163, Tatiana 'Musketeer' 167); they need the engine with that piece (vt126 + filtered rows = the High Flame bug again).
Gaoield G-EB03/019 #1 keeps its filter (card 26219); its CONT moved from header circle 6 = hand (circle_check 0x140312ca0:
position 9, never a G unit's place) to circle 24 = face down in the G zone (circle_hook, GZ_DOWN_MARK).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_g_free_stride_filter_20261207
"""
import json
import os
import unittest
from pathlib import Path

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_bt13,vintage_g_bt09,vintage_g_chb01,vintage_g_eb03,vintage_g_td14"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import game_features as gf   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}
OVERLORD, DUDLEY, MUSKETEER, DELETOR, GAOIELD = 2, 163, 167, 406, 26219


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


def _gunit(g, cid):
    u = take(g, 0, cid)
    g.move(u, "gzone")
    g.inst[u].face_down = True
    return u


def _other_g(part):
    """a G unit with a Stride row whose names lack the name part"""
    return next(c.id for c in DB["cards"].values() if c.type == cdb.T_G and any(a.kind == 8 for a in c.abilities)
                and not cdb.has_name_part(c, part, DB["name_parts"]))


def staged(test):
    """skip while the filters wait in the stage script (source JSON still cleared, as handed for vt126); a restored source with a
    stale build stays red"""
    src = next((Path(__file__).resolve().parents[3] / "sets").glob("g_bt13_*/cards/kagero/G-BT13_073_doom_bringer_high_flame.json"))
    if json.loads(src.read_text(encoding="utf8"))["abilities"][1].get("set", {}).get("steps[0].effects[0].replace") == 0:
        test.skipTest("filters staged: run notes/handoffs/g_text_only_20261207/stage_free_stride_filters.py after the 1.8.51-T pack")


def _piece(on):
    return mock.patch.object(gf, "engine_piece", lambda m: on if m == gf.FS_CARD_MARK else True)


class FilteredStatus168(unittest.TestCase):
    """status 168 as action 312 leaves it: (amount, replace, replace_value)"""

    def setUp(self):
        if "G-BT13/003" not in BY:
            self.skipTest("vintage_g_bt13 not in the card cache")
        self.g = _game()
        self.purge = _gunit(self.g, BY["G-BT13/003"].id)   # Dragonic Overlord "The Purge": an Overlord G unit
        self.assertTrue(cdb.has_name_part(self.g.card(self.purge), OVERLORD, self.g.parts))
        self.other = _gunit(self.g, _other_g(OVERLORD))
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def give(self, *pairs):
        for p in pairs:
            self.g.p[0].effects.append(["free_stride", (0,) + p, ip.until_of(self.g, 1)])

    def stride(self, u, on):
        with _piece(on):
            self.g._do_stride(0, ("stride", u), None)
        return self.g.frames[-1].prepaid

    def left(self):
        return [x[1] for x in self.g.p[0].effects if x[0] == "free_stride"]

    def test_without_the_piece_a_filter_never_matches(self):
        """vt126: the exe's NULL card -> an empty filter context, the name pair fails"""
        self.give((2, OVERLORD))
        self.assertFalse(self.stride(self.purge, False), "Overlord filter, Overlord G unit, no piece: the cost is paid")
        self.assertEqual(self.left(), [(0, 2, OVERLORD)], "not used up")

    def test_piece_matches_the_named_g_unit(self):
        """no engine_piece mock: VGSIM_ENGINE_DLL = an engine without the self-test line -> red (checks FS_CARD_MARK itself)"""
        self.give((2, OVERLORD))
        self.g._do_stride(0, ("stride", self.purge), None)
        self.assertTrue(self.g.frames[-1].prepaid, "the striding G unit is an Overlord: free")
        self.assertEqual(self.left(), [], "used up")

    def test_piece_other_g_unit_pays(self):
        self.give((2, OVERLORD))
        self.assertFalse(self.stride(self.other, True), "not an Overlord: the cost is paid")
        self.assertEqual(self.left(), [(0, 2, OVERLORD)], "the status waits for an Overlord Stride this turn")

    def test_card_id_filter(self):
        """Gaoield's pair shape (replace 1 = card id) on the G unit itself"""
        self.give((1, self.g.inst[self.purge].cid))
        self.assertTrue(self.stride(self.purge, True))

    def test_unfiltered_either_way(self):
        """filter type 0 answers true whatever the card (0x1400b1fea): no change for the retail D-SS10/001 shape"""
        for on in (False, True):
            self.give((0, 0))
            self.assertTrue(self.stride(self.other, on), f"piece {on}")

    def test_use_up_removes_every_168(self):
        """0x140322d9e: 0x140112c50(list, 0xA8) deletes every kind-0xA8 entry once one matched"""
        self.give((2, DUDLEY), (2, OVERLORD))
        self.assertTrue(self.stride(self.purge, True))
        self.assertEqual(self.left(), [], "the Dudley one goes too")


class RowsKeepTheirFilter(unittest.TestCase):
    """the Super's pairs are back (name parts 2 / 163 / 167 are ours, declared); red until the sets are rebuilt"""

    def test_rows(self):
        staged(self)
        rows = [(c, i, v) for c, i, v in (("G-BT13/073", 1, OVERLORD), ("G-BT09/037", 0, DUDLEY), ("G-CHB01/040", 0, MUSKETEER))
                if c in BY]
        if not rows:
            self.skipTest("vintage_g_bt13 / bt09 / chb01 not in the card cache")
        for code, idx, part in rows:
            e = BY[code].abilities[idx].st[0]["effects"][0]
            self.assertEqual((e["action"], e["replace"], e["replace_value"]), (312, 2, part), code)
            self.assertTrue(DB["name_parts"].get(part), f"{code}: part {part} declared")

    def test_gaoield_keeps_its_card_filter(self):
        if "G-EB03/019" not in BY:
            self.skipTest("vintage_g_eb03 not in the card cache")
        e = BY["G-EB03/019"].abilities[1].st[0]["effects"][0]
        self.assertEqual((e["action"], e["replace"], e["replace_value"]), (312, 1, GAOIELD))


class HighFlameFlow(unittest.TestCase):
    """G-BT13/073 High Flame #1 through its own AUTO: beginning of the ride phase, retire it, then Stride"""

    def setUp(self):
        if "G-BT13/073" not in BY or "G-BT13/003" not in BY:
            self.skipTest("vintage_g_bt13 not in the card cache")
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def _run(self, gunit_cid, on):
        g = _game()
        hf = take(g, 0, BY["G-BT13/073"].id)
        g.move(hf, "circle", "FL")
        u = _gunit(g, gunit_cid)
        g.phase, g.p[0].ride_phase_fired = "ride", None
        with _piece(on):
            g._phase_ride()
            ti.settle(g)
            self.assertNotEqual(g.zone_of(hf), "circle", "High Flame retired for its cost")
            self.assertTrue(any(x[0] == "free_stride" for x in g.p[0].effects), "status 168 given")
            g._do_stride(0, ("stride", u), None)
        return g.frames[-1].prepaid

    def test_overlord_free_with_the_piece(self):
        self.assertTrue(self._run(BY["G-BT13/003"].id, True))

    def test_other_g_unit_pays(self):
        staged(self)
        self.assertFalse(self._run(_other_g(OVERLORD), True), "the row's 'Overlord' filter")

    def test_vt126_filtered_row_pays(self):
        """the filtered row on an engine without the piece = the user's bug: never ship one without the other"""
        staged(self)
        self.assertFalse(self._run(BY["G-BT13/003"].id, False))


def _off(*marks):
    return mock.patch.object(gf, "engine_piece", lambda m: m not in marks)


class GaoieldCont(unittest.TestCase):
    """G-EB03/019 #1 CONT 'may Stride without paying the cost' (pack gate 4, 1.8.51-T: status-filter-dead). It sat on header circle
    6 = hand (circle_check 0x140312ca0 case 6 = position 9), never true for a G unit; now circle 24 (circle_hook GZ_DOWN_MARK: face
    down in the G zone; cont_collect 0x140326f10 walks every card of the fighter). Its 168 keeps filter 1 = its own id 26219, which
    FS_CARD_MARK tests on the striding G unit."""

    def setUp(self):
        if "G-EB03/019" not in BY or "G-BT13/003" not in BY:
            self.skipTest("vintage_g_eb03 / vintage_g_bt13 not in the card cache")
        if 24 not in BY["G-EB03/019"].abilities[1].circles:
            self.skipTest("g_eb03 built before circle 24 (run stage_free_stride_filters.py --gaoield)")
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()
        g = self.g = _game()
        dele = next(c.id for c in DB["cards"].values() if c.type != cdb.T_G and c.is_unit and c.grade == 3
                    and cdb.has_name_part(c, DELETOR, DB["name_parts"]))
        g.move(g.vg(0), "soul")
        g.move(take(g, 0, dele), "circle", "VC")
        for h in list(g.p[0].hand)[1:]:
            g.move(h, "drop")                               # hand = 1 card
        self.gao = _gunit(g, GAOIELD)
        self.purge = _gunit(g, BY["G-BT13/003"].id)
        g.phase = "stride_step"
        g._cc = None

    def tearDown(self):
        self._t.stop()

    def stride(self, u, *off):
        with _off(*off):
            self.g._cc = None
            self.g._do_stride(0, ("stride", u), None)
        return self.g.frames[-1].prepaid

    def test_row(self):
        ab = BY["G-EB03/019"].abilities[1]
        self.assertEqual((ab.kind, tuple(ab.circles)), (1, (24,)))

    def test_gaoield_strides_free(self):
        with _off():
            self.g._cc = None
            self.assertEqual(self.g.cont_player(0).get("free_stride"), (0, 1, GAOIELD), "the CONT works face down in the G zone")
        self.assertTrue(self.stride(self.gao), "Gaoield's own Stride is free")

    def test_other_g_unit_pays(self):
        self.assertFalse(self.stride(self.purge), "filter 1 = Gaoield's id: another G unit pays")

    def test_without_circle_24(self):
        with _off(gf.GZ_DOWN_MARK):
            self.g._cc = None
            self.assertIsNone(self.g.cont_player(0).get("free_stride"), "no circle 24: the CONT never runs (the old circle 6 too)")
        self.assertFalse(self.stride(self.gao, gf.GZ_DOWN_MARK))

    def test_without_the_card_piece(self):
        self.assertFalse(self.stride(self.gao, gf.FS_CARD_MARK), "the CONT applies, but its filtered 168 is asked with no card")

    def test_hand_of_two(self):
        g = self.g
        g.move(next(u for u in g.p[0].deck if g.card(u).is_unit), "hand")
        self.assertFalse(self.stride(self.gao), "hand 2: the CONT's condition fails")

    def test_cont_168_is_not_used_up(self):
        """the use-up deletes the list's 168s, the next CONT pass builds it again"""
        self.assertTrue(self.stride(self.gao))
        with _off():
            self.g._cc = None
            self.assertIsNotNone(self.g.cont_player(0).get("free_stride"))


class TiruaCont(unittest.TestCase):
    """G-TD14/003 Tirua #1 CONT (VC, GB1): during your ride phase, with one or fewer rear-guards, Stride without the cost (312, no
    filter). The exe's 168 list holds CONT statuses too; vgsim's _do_stride read effect statuses only until 2026-12-07"""

    def test_free_in_the_stride_step(self):
        tirua = next((c.id for c in DB["cards"].values() if c.code.upper() == "G-TD14/003"), None)
        if tirua is None or "G-BT13/003" not in BY:
            self.skipTest("vintage_g_td14 / vintage_g_bt13 not in the card cache")
        with mock.patch.object(ip, "g_test", return_value=True):
            g = _game()
            g.move(g.vg(0), "soul")
            g.move(take(g, 0, tirua), "circle", "VC")
            for pos in ("FL", "FR", "BL", "BC", "BR"):
                u = g.p[0].circles.get(pos)
                if u is not None:
                    g.move(u, "drop")
            up = _gunit(g, BY["G-BT13/003"].id)
            g.inst[up].face_down = False                    # GB1: a face-up G unit in the G zone
            gu = _gunit(g, BY["G-BT13/003"].id)
            g.phase = "stride_step"
            g._cc = None
            self.assertIsNotNone(g.cont_player(0).get("free_stride"), "Tirua's CONT holds")
            g._do_stride(0, ("stride", gu), None)
            self.assertTrue(g.frames[-1].prepaid)


if __name__ == "__main__":
    unittest.main()
