"""vgsim-lead 2026-12-06: the alpha tester's Touken bugs (notes/bugs/touken_alpha_report_20261206.md, B1-B16).

Each test fails the way the game does, with a "why vgsim missed it" line.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_touken_alpha_20261206
    (the real-row checks need $env:VGSIM_POOL="author")
"""
import os
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

AUTHOR = os.environ.get("VGSIM_POOL", "").strip().lower() == "author"


def _boost_cond(filt, value):
    return {"kind": 5, "zone": 0x2B0000, "filters": 1, "filter": filt, "filter_value": value, "count": 0}


class B1B4BoostsAnyUnit(unittest.TestCase):
    """B1 / B4: "when this unit boosts a <race / keyword> unit" imported as a step-0 condition kind 5 on zone 0x2B0000 + a
    filter. Game: target_collect 0x1400b2790, zone high 0x2B -> 0x1400b34de calls sub_14014e0a0 (a booster exists -> the
    attacker) and appends it AFTER the query, like 0x20 (the attacker): the filter is never tested, so it passes on ANY boost.
    Why vgsim missed it: interp ran the 0x2B list through the condition's filters (zone note "inferred", never traced)."""

    @classmethod
    def setUpClass(cls):
        ti.setUpModule()

    def _frame(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        r = ti.put(g, 0, ti.find(lambda c: c.is_unit and c.grade == 1), "BC" if False else "RCS")
        return g, ip.Frame(None, 0, r, g.inst[r].cid, "auto", {"boosted": g.vg(0)})

    def test_filter_ignored_on_any_boost(self):
        g, f = self._frame()
        for filt, val in ((7, 43), (8, 148), (8, 149), (1, 999999)):
            self.assertTrue(ip.condition(g, f, _boost_cond(filt, val)), (filt, val))

    def test_no_boost_no_unit(self):
        g, f = self._frame()
        f.ctx.pop("boosted")
        self.assertFalse(ip.condition(g, f, _boost_cond(7, 43)))

    @unittest.skipUnless(AUTHOR, "author pool only")
    def test_real_rows_have_that_shape(self):
        """card-fixer's side: these rows pass on any boost in game until they move the filter onto the event-7 trigger."""
        db = cdb.load_db()
        bad = sorted({c.code for c in db["cards"].values() for a in c.abilities for st in a.st[:1]
                      for x in st.get("conditions", []) if x.get("zone", 0) >> 16 == 0x2B and x.get("filters", 0)})
        self.assertEqual(bad, [], f"{len(bad)} cards gate 'boosts a X' on the unfiltered 0x2B list: {bad}")


def _effects(db, pred):
    return sorted({f"{c.code} #{a.index}" for c in db["cards"].values() for a in c.abilities for st in a.st
                   for e in st["effects"] if pred(c, a, e)})


@unittest.skipUnless(AUTHOR, "author pool only")
class RowsDoWhatTheTextSays(unittest.TestCase):
    """Rows vgsim plays exactly as the game does, but not as the card text says. Why vgsim missed them: it ran the rows
    faithfully and nothing compared the row with the text."""

    @classmethod
    def setUpClass(cls):
        cls.db = cdb.load_db()

    def test_b2_attack_from_back_row_is_action_21(self):
        """B2 Mutsunokami Toku G-TB02/025 #0: action 54 = status 26 CanInterceptFromBackCircle (intercept), not 21 attack"""
        bad = sorted({c.code for c in self.db["cards"].values() if not c.code.startswith(("DZ-", "D-"))   # his: other shapes
                      and "can attack from the back row" in (c.text or "").lower()
                      and not any(e.get("action") == 21 for a in c.abilities for st in a.st for e in st["effects"])})
        self.assertEqual(bad, [], f"text 'can attack from the back row', no action 21: {bad}")

    def test_b11_counter_charge_targets_damage(self):
        """B11 Namazuo -Hanamaru- G-THD02/013 #1: CC1 as action 6 (FightActCounterCharge) on target 1 = no damage card is
        chosen, nothing turns face up (SC1, action 7 on target 1, works). Retail CC: select face-down damage + 6 / 128 on
        the chosen (0x1B0000)."""
        bad = _effects(self.db, lambda c, a, e: e.get("action") == 6 and e.get("target", 0) >> 16 not in (0x1B, 0x1C))
        self.assertEqual(bad, [], f"{len(bad)} Counter Charge rows choose no damage card: {bad}")

    def test_b5_every_taroutachi_g_unit_is_in_the_engine_list(self):
        """B5 Jiroutachi G-TB01/015 #1: action 1971 (gc1.c status 622) gives +2 only while a G unit in
        g_gc1_taroutachi_gunits strides; the list is {27508} (G-TB01/008), Taroutachi -Hanamaru- G-THD01/019 is missing.
        vgsim mirrors that list (interp.TAROUTACHI_GUNITS), so it failed the same way and nothing checked the list."""
        want = {c.id for c in self.db["cards"].values() if c.type == cdb.T_G and "Taroutachi" in c.name}
        self.assertEqual(sorted(want - ip.TAROUTACHI_GUNITS), [], "Taroutachi G units missing from gc1.c / vgsim list")

    def test_b7_your_drive_check_is_event_303(self):
        """B7 Hizamaru G-TB02/015 #1 (given by its CONT): event 269 = THIS unit's drive check (fired to the attacker only); a
        rear-guard that does not attack never sees it. "When your drive check reveals" = 303 (your vanguard's)."""
        bad = sorted({f"{c.code} #{a.index}" for c in self.db["cards"].values() if not c.code.startswith(("DZ-", "D-"))
                      and "your drive check reveals" in (c.text or "").lower()
                      and "this unit's drive check" not in (c.text or "").lower()
                      for a in c.abilities if any(e & 0xFFFF == 269 for e in a.events) and 1 not in a.circles
                      and a.circles})                    # on VC "this unit's" = your vanguard's: fine
        self.assertEqual(bad, [], f"text 'your drive check reveals' on event 269 (this unit's): {bad}")

    def test_b9_stride_grade_for_a_named_g_unit_is_1973(self):
        """B9 Hirano / Mutsunokami -Hanamaru- (G-THD02/018, G-THD01/018): action 206 (status StrideCostDiscardGrade) has
        no name test: replace_value 531 ("Hanamaru") is ignored and it works for ANY Stride. Our 1973 (gc1.c status 624)
        is the named one (replace 2 / replace_value)."""
        bad = _effects(self.db, lambda c, a, e: e.get("action") == 206 and e.get("replace_value", 0)
                       and not c.code.startswith(("DZ-", "D-")))
        self.assertEqual(bad, [], f"action 206 with a name ignored (use 1973): {bad}")


if __name__ == "__main__":
    unittest.main()
