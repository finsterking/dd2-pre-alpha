"""PR/0316 Lizard Soldier, Bellog #0 (2026-12-07, text_row_gate gc-grant). The Super's row gave the chosen vanguard an AUTO from
the GC (88), which can never fire: an 88 grant dies once the guardian leaves the GC (replay 165938 Kundalini; Engine.grant_alive)
and guardians retire before the close step's 417. Now the retail self shape: #0 (GB1, placed on GC, your vanguard is being
attacked: kind 5 on 0x2002c as D-BT07/076#0) gives BELLOG #1 (88 to 0x210000 as DZ-BT06/048#0); #1 = event 47 "put into the
drop zone from GC" + gc1.c 1077 (no hit) -> retire one of the opponent's REST rear-guards.

The control is retail DZ-BT06/048 itself: vgsim did not run its self-given event-47 row until engine.retire() passed the rows a
GC card gave ITSELF (88) to event 47, as it already passed its CONT-given ones (the control failed before that change). The
first Bellog case needs both the 0.1.5 rows and that change; the three "does nothing" cases only guard against over-firing
(a dead row passes them too). None was run on the 0.1.4 rows.

PR/0379 + G-RC01/033 Dragon Knight, Rulen #0 have the same text on "when this unit intercepts" (event 26: the unit is on the GC
by then) and got the same rows the same day (vintage_pr06 0.1.16, vintage_g_rc01 0.1.11): the same four cases, intercepting
from the front row instead of guarding from hand.

    cd "Modding Stuff/tools"; $env:VGSIM_EXTRA_MODS="vintage_pr,vintage_pr06,vintage_g_rc01"
    python -X utf8 capped.py --mb 4000 -- python -E -X utf8 -m unittest vgsim.tests.test_bellog_gc_self_row_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
os.environ.setdefault("VGSIM_EXTRA_MODS", "vintage_pr,vintage_pr06,vintage_g_rc01")

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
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


def need(t, *codes):
    miss = [c for c in codes if c not in BY]
    if miss:
        t.skipTest(f"not in the card cache: {miss}")


def _vanilla(reg, grade, power_min=0):
    """a unit with no AUTO / ACT (vintage grade 3s carry keyword rows)"""
    return next(c.id for c in sorted(DB["cards"].values(), key=lambda c: c.id)
                if c.reg == reg and c.is_unit and c.type != cdb.T_G and c.grade == grade and c.power >= power_min
                and not c.trigger and all(a.kind not in (2, 3) for a in c.abilities))


def _attack(g, guard, at="VC", pick=None):
    """P1 attacks `at` of P2 with its vanguard; P2 guards with `guard` (a card in hand, or a move tuple); the battle runs out"""
    g.pending, g.phase = None, "battle_start"
    g._run()
    g.apply(("attack", "VC", at, False))
    ti.settle(g)
    g.apply(guard if isinstance(guard, tuple) else ("guard", guard))
    ti.settle(g, pick)
    ti.finish_battle(g, pick)


class Control(unittest.TestCase):
    def test_retail_salamander_self_row_runs_from_the_drop(self):
        need(self, "DZ-BT06/048")
        kot = next(c.id for c in DB["cards"].values() if "Kotihblaze" in c.name and c.grade >= 3 and c.type != cdb.T_G)
        g = ti.game(ti.S)
        ti.main_of(g, 0)
        ti.set_vg(g, 0, _vanilla(cdb.STANDARD, 3, 13000))
        ti.set_vg(g, 1, kot)
        sal = ti.to(g, 1, BY["DZ-BT06/048"].id, "hand")
        _attack(g, sal, pick=lambda g_, k, ms: ("yes",) if ("yes",) in ms else None)
        self.assertEqual(g.zone_of(sal), "soul", "#1 'when retired from GC, you may put this card into soul'")


class Bellog(unittest.TestCase):
    CODE = "PR/0316"

    def _guardian(self, g):
        """(the card, the guard move): Bellog guards from hand"""
        u = ti.to(g, 1, BY[self.CODE].id, "hand")
        return u, ("guard", u)

    def _game(self, gb=True, hit=False):
        need(self, self.CODE)
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        atk = ti.set_vg(g, 0, _vanilla(cdb.VINTAGE, 3))
        dfd = ti.set_vg(g, 1, _vanilla(cdb.VINTAGE, 3))
        g.add_mod(atk if hit else dfd, "power", 100000, g.turn)   # the outcome does not hang on drive / damage triggers
        if gb:                                              # GB1: a face up G unit in the G zone
            gu = take(g, 1, next(c.id for c in sorted(DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G))
            g.move(gu, "gzone")
            g.inst[gu].face_down = False
        self.rested = ti.put(g, 0, _vanilla(cdb.VINTAGE, 1), "FL")
        g.inst[self.rested].rested = True
        self.standing = ti.put(g, 0, _vanilla(cdb.VINTAGE, 2), "FR")
        self.unit, self.move = self._guardian(g)
        return g

    def _run(self, g, at="VC"):
        with mock.patch.object(ip, "g_test", return_value=True):
            _attack(g, self.move, at, pick=lambda g_, k, ms: next((m for m in ms if self.rested in m), None))

    def test_vanguard_attacked_no_hit_retires_a_rest_rear_guard(self):
        g = self._game()
        self._run(g)
        self.assertEqual(g.zone_of(self.rested), "drop", "the opponent's REST rear-guard is retired")
        self.assertEqual(g.zone_of(self.standing), "circle", "a standing one is not a candidate")

    def test_hit_does_nothing(self):
        g = self._game(hit=True)
        self._run(g)
        self.assertEqual(g.zone_of(self.rested), "circle")

    def test_guarding_a_rear_guard_does_nothing(self):
        g = self._game()
        rg = ti.put(g, 1, _vanilla(cdb.VINTAGE, 2), "FR")
        g.add_mod(rg, "power", 100000, g.turn)
        self._run(g, at="FR")
        self.assertEqual(g.zone_of(rg), "circle")
        self.assertEqual(g.zone_of(self.rested), "circle", "the vanguard was not attacked")

    def test_without_gb1_does_nothing(self):
        g = self._game(gb=False)
        self._run(g)
        self.assertEqual(g.zone_of(self.rested), "circle")


class RulenPR0379(Bellog):
    CODE = "PR/0379"

    def _guardian(self, g):
        """Rulen intercepts from the front row"""
        return ti.put(g, 1, BY[self.CODE].id, "FL"), ("intercept", "FL")


class RulenGRC01(RulenPR0379):
    CODE = "G-RC01/033"


if __name__ == "__main__":
    unittest.main()
