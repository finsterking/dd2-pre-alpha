"""2026-12-12 Kaleb's first in-game report on GS-TD01 / GS-TD02 (relayed by the user; notes/sets/kaleb_customs_plan_20261210.md).

- Sora GS-TD01/001 #1 "[AUTO](VC) 1/Turn: when this unit is placed on (VC) or when your G unit is placed ... during your Stride
  Step": only the Stride half worked. The row's triggers[0] kept its base's (EB03/014#1) card-name filter 19201, so riding
  Sora never matched.
- Ryuma GS-TD01/017 #2 "when a <<Tetsugai>> with a different clan than this unit is put into your soul": event 427 is fired with
  a source, and the exe tests TRIGGER filters on the source (vgsim SOURCE_FIRED): during Ryuma's own ACT that is Ryuma, printed
  Dark Irregulars, so it never triggered. Fixed with no trigger filter + a step condition on the event card (zone 0x2e).
- Tap The Hyper GS-TD02/004 "when your unit's attack hits, put a Point Counter on this card": the exe fires event 24 through
  fire_event_list; the engine counted it in fire_hook only (KALEB_HIT_MARK = the fixed engine).
- "You can have up to five Point Counters on THIS card": a second keeper holds five more (KALEB_KEEPERS_MARK).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_kaleb_reports_20261212
"""
import os
import types
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "kaleb_gstd01,kaleb_gstd02"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import game_features as gf   # noqa: E402
from vgsim import interp as ip   # noqa: E402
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
    if "GS-TD01/017" not in BY or "GS-TD02/004" not in BY:
        raise unittest.SkipTest("output/test_mods/kaleb_gstd01 / kaleb_gstd02 not in the card cache")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _queued(g, code, index):
    return [s for s in ti.fired(g, code) if s["ab"].index == index]


def _without(mark):
    real = gf.engine_piece
    return mock.patch.object(gf, "engine_piece", side_effect=lambda m: m != mark and real(m))


class Reports(unittest.TestCase):
    def setUp(self):
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    # ---- Sora GS-TD01/001 #1: the ride half ----
    def test_sora_rides_triggers_his_second_auto(self):
        g = _game()
        ti.set_vg(g, 0, BY["GS-TD01/002"].id)
        g.standby.clear()
        g.ride_effect(take(g, 0, BY["GS-TD01/001"].id), 0)
        self.assertTrue(_queued(g, "GS-TD01/001", 1), "placed on VC by a ride: #1 triggers (no leftover name filter)")

    def test_sora_row_has_no_trigger_filter(self):
        ab = next(a for a in BY["GS-TD01/001"].abilities if a.index == 1)
        self.assertEqual([t["filters"] for t in ab.trig], [0, 0])

    # ---- Ryuma GS-TD01/017 #2: a <<Tetsugai>> of another clan into the soul, during Ryuma's own ACT ----
    def _ryuma(self):
        g = _game()
        vc = ti.set_vg(g, 0, BY["GS-TD01/017"].id)
        fl = ti.put(g, 0, BY["GS-TD01/010"].id, "FL")
        g.standby.clear()
        return g, vc, fl

    def _soul(self, g, vc, cid):
        u = ti.to(g, 0, cid, "soul")
        g._res_frame = types.SimpleNamespace(holder=vc)          # the effect running now = Ryuma's ACT (427's source)
        try:
            g.fire(427, u, player=0, fsub=vc)                     # put into your soul by Ryuma's ACT
        finally:
            g._res_frame = None
        return u

    def test_ryuma_tetsugai_of_another_clan_gives_front_row_2000(self):
        g, vc, fl = self._ryuma()
        before = g.power(fl, battle_bonus=False)
        self._soul(g, vc, BY["GS-TD01/001"].id)                   # Tetsugai + Gold Paladin
        self.assertTrue(_queued(g, "GS-TD01/017", 2), "427 heard although the source (Ryuma) is Dark Irregulars")
        ti.settle(g)
        g._cc = None
        self.assertEqual(g.power(fl, battle_bonus=False) - before, 2000, "front row +2000 until end of turn")

    def test_ryuma_same_clan_or_not_tetsugai_gives_nothing(self):
        ryuma = BY["GS-TD01/017"]
        same = next(c for k, c in BY.items() if k.startswith("GS-TD01/0") and c.is_unit and k != "GS-TD01/017"
                    and c.clan == ryuma.clan)
        gold = ti.find(lambda c: c.clan == BY["GS-TD01/001"].clan and c.is_unit and not c.code.upper().startswith("GS-"))
        for cid, why in ((same.id, "a Tetsugai of Ryuma's own printed clan"), (gold, "a Gold Paladin that is not Tetsugai")):
            g, vc, fl = self._ryuma()
            before = g.power(fl, battle_bonus=False)
            self._soul(g, vc, cid)
            ti.settle(g)
            g._cc = None
            self.assertEqual(g.power(fl, battle_bonus=False), before, why)

    # ---- Tap The Hyper GS-TD02/004: hits and keepers ----
    def test_hit_counts_only_with_the_list_fire_engine(self):
        g = _game()
        ti.to(g, 0, BY["GS-TD02/004"].id, "order_zone")
        unit = ti.put(g, 0, BY["GS-TD02/011"].id, "FL")
        with _without(gf.KALEB_HIT_MARK):
            g.fire(24, unit)
        self.assertEqual(g.kaleb_points(0), 0, "engines before KALEB_HIT_MARK never saw event 24 (Kaleb's report)")
        g.fire(24, unit)
        self.assertEqual(g.kaleb_points(0), 1, "the fixed engine: +1 per hit")

    def test_two_keepers_hold_ten(self):
        g = _game()
        for _ in range(2):
            ti.to(g, 0, BY["GS-TD02/004"].id, "order_zone")
        for _ in range(12):
            g.kaleb_add_points(0, 1)
        self.assertEqual(g.kaleb_points(0), 10, "five on each keeper")
        g.fire(70, None, player=0)
        self.assertEqual(g.kaleb_points(0), 0, "your end of turn removes all")
        with _without(gf.KALEB_KEEPERS_MARK):
            for _ in range(12):
                g.kaleb_add_points(0, 1)
        self.assertEqual(g.kaleb_points(0), 5, "engines before KALEB_KEEPERS_MARK: five in all")


if __name__ == "__main__":
    unittest.main()
