"""g-engine 2026-11-26: the shared G import template (sets/g_bt01/_data/import_super.py, copied by every new C3 set).
- the engorged (1) / successful (3) STATE marker rows are granted-only (kind 0): a kind-1 row made the state always true
  (c3-builder-b's G-BT10 probe);
- Dominate needs no map: the exe's own keyword 21 + actions 290 / 291 (retail D-SS09/001 #1) are known numbers, so a Super
  Dominate row with them passes the importer's "numbers our cards never use" check."""
import importlib.util
import unittest
from pathlib import Path

from vgsim import carddb as cdb
from vgsim.super_check import values

TEMPLATE = Path(__file__).resolve().parents[3] / "sets" / "g_bt01" / "_data" / "import_super.py"


def _template():
    spec = importlib.util.spec_from_file_location("g_import_template", TEMPLATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class ImportTemplate(unittest.TestCase):
    def test_state_markers_are_granted_only(self):
        t = _template()
        for state in (1, 3):
            self.assertEqual(t.STATE_ROWS[state]["set"].get("kind"), 0, f"state {state} marker must be kind 0")
        self.assertEqual(t.STATE_ROWS[2]["from"], "D-LBT03/001#1")          # charging: the retail end-of-battle row

    def test_dominate_numbers_are_known(self):
        db = cdb.load_db()
        mukuro = next(c for c in db["cards"].values() if c.code == "D-SS09/001")
        row = next(a for a in mukuro.abilities if a.keyword == 21)
        got = values(row)
        for v in (("action", 290), ("action", 291)):
            self.assertIn(v, got)                                            # retail rows use them: known to the importer

    def test_802_only_count_5(self):                 # c3-builder-a: their 802 is a family keyed by count
        t = _template()
        self.assertEqual(t.map_802(5), (1074, None))                         # G-BT05 "from RC" (event 128)
        for n in (10, 11, 13, 14, 19, 9):
            ours, why = t.map_802(n)
            self.assertIsNone(ours, n)
            self.assertIn(f"sub-condition {n}", why)
        self.assertIn("223", t.map_802(10)[1])

    def test_hidden_rows_close_up_after_a_flagged_one(self):   # G-CHB02/009: 3 printed, hidden 3 (flagged) / 4 / 5
        t = _template()
        self.assertEqual(t.hidden_slots(3, [3, 4, 5], {3}), {4: 3, 5: 4})    # the STATE marker then goes to 5, no clash
        self.assertEqual(t.hidden_slots(3, [5, 3, 4], set()), {3: 3, 4: 4, 5: 5})


class StrideGrade833(unittest.TestCase):
    """their 833 'grade +N while paying the Stride cost' (amount2 1 = 'as grade N') -> retail 206 = the absolute grade"""
    K = "steps[0].effects[0].action"

    def _f(self, amount, kind=1, conds=0, amount2=0, replace=0):
        f = {self.K: 833, "steps[0].effects[0].amount": amount, "steps[0].conditions_count": conds}
        if kind:
            f["kind"] = kind                                 # the decoder leaves kind 0 out
        if amount2:
            f["steps[0].effects[0].amount2"] = amount2
        if replace:
            f["steps[0].effects[0].replace"] = replace
        return f

    def test_amounts(self):
        t = _template()
        self.assertEqual(t.map_833(self._f(2), self.K, 1), (3, None))           # the 24 plain grade-1 +2 rows
        self.assertEqual(t.map_833(self._f(1), self.K, 1), (2, None))           # G-CHB01/027 +1 (was +2)
        self.assertEqual(t.map_833(self._f(3, amount2=1), self.K, 1), (3, None))   # "as a grade 3"
        self.assertEqual(t.map_833(self._f(2), self.K, 0), (2, None))           # PR/0448 grade 0 +2 (was 3)

    def test_flagged(self):
        t = _template()
        self.assertIsNone(t.map_833(self._f(1, kind=0), self.K, 3)[0])          # G-CHB02/009 granted to every hand card
        self.assertIsNone(t.map_833(self._f(3, amount2=1, replace=2), self.K, 1)[0])   # G-CB06/027 only for Star-vader G units

    def test_shortcut_only_when_exact(self):
        t = _template()
        self.assertTrue(t.stride_grade_plain(self._f(2), 1))
        self.assertFalse(t.stride_grade_plain(self._f(2, conds=1), 1))          # G-BT10/093: its condition must stay
        self.assertFalse(t.stride_grade_plain(self._f(1), 1))
        self.assertFalse(t.stride_grade_plain(self._f(2), 0))


class GZoneCount905(unittest.TestCase):
    """their 905 'store the number of face up cards in your G zone' for step `amount`'s select -> number 954 in that select's
    count word, the 905 dropped (hand-proven: G-BT08/004, 008, G-CB03/001, G-CHB02/008)"""
    K = "steps[0].effects[0].action"

    def _f(self, **extra):
        f = {"steps": 2, "steps[0].effects_count": 1, self.K: 905, "steps[0].effects[0].target": 0x470002,
             "steps[0].effects[0].amount": 1, "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10002}
        f.update(extra)
        return f

    def test_plain_shape_maps_to_954(self):
        s, clear, why = _template().map_905_gzone(self._f(), self.K)
        self.assertIsNone(why)
        self.assertEqual(s, {"steps[1].selects[0].number": (954 << 16) | 2})      # the select's mode (up to) kept
        self.assertEqual(clear, ["steps[0].effects[0]"])

    def test_x2_and_plus1(self):                     # gc1.c GC1_GZ_COUNTS: "two for each" (G-BT11/011, CB05/004 ...) / "+1" (BT12/010)
        t = _template()
        s, clear, why = t.map_905_gzone(self._f(**{"steps[0].effects[0].replace_value": 2}), self.K)
        self.assertEqual(s, {"steps[1].selects[0].number": (963 << 16) | 2})
        s, clear, why = t.map_905_gzone(self._f(**{"steps[0].effects[0].while_value": 1}), self.K)
        self.assertEqual(s, {"steps[1].selects[0].number": (964 << 16) | 2})

    def test_other_shapes_flagged(self):
        t = _template()
        for extra in ({"steps[0].effects[0].replace_value": 3},              # "three for each": no number
                      {"steps[0].effects[0].replace_value": 2, "steps[0].effects[0].target_filters": 1},   # x2 of a filtered count
                      {"steps[0].effects[0].target_filters": 1},             # a filter with no type: no mapping
                      {"steps[1].selects_count": 2},                         # which select?
                      {"steps[0].effects_count": 2, "steps[0].effects[1].action": 4}):   # not at the tail: a clear would leave a hole
            self.assertIsNone(t.map_905_gzone(self._f(**extra), self.K)[0], extra)


class CountMaps905(unittest.TestCase):
    """piece 2 + item A (a): their 905 result counts and filtered G zone counts -> numbers 958+ / 952 / 955 (bench probe
    bench_genginee/probes/probe_called_counts_20261126.py proved the recipes on the real rows)"""

    def _f(self, amount, amount2, target=1, sel_low=0x0001, cond=None, k905=0, s_sel=1):
        f = {"steps": 3, f"steps[{k905}].effects_count": 2, f"steps[{k905}].effects[0].action": 15,
             f"steps[{k905}].effects[1].action": 905, f"steps[{k905}].effects[1].target": target,
             f"steps[{k905}].effects[1].amount": amount, f"steps[{k905}].effects[1].amount2": amount2,
             f"steps[{k905}].selects_count": 1, f"steps[{k905}].selects[0].zone": 0x30000 | sel_low,
             f"steps[{s_sel}].selects_count": 1, f"steps[{s_sel}].selects[0].number": 0x10002}
        if cond:
            f[f"steps[{s_sel}].conditions_count"] = 1
            f.update({f"steps[{s_sel}].conditions[0].{x}": y for x, y in cond.items()})
        return f

    K = "steps[0].effects[1].action"

    def test_called_count(self):                     # G-CHB01/001 / G-FC04/004 step 2
        t = _template()
        for cond in (None, {"kind": 808, "subject_value": 4, "count": 1, "count_compare": 1}):
            s, clear, why = t.map_905_results(self._f((0x20 << 16) | 1, 4, cond=cond), self.K)
            self.assertIsNone(why)
            self.assertEqual(s["steps[1].selects[0].number"], (959 << 16) | 2)
            self.assertEqual((s["steps[1].conditions[0].kind"], s["steps[1].conditions[0].zone"]), (5, 0x1F0000))
            self.assertEqual(clear, ["steps[0].effects[1]"])
        self.assertIsNone(t.map_905_results(self._f((0x20 << 16) | 1, 4, cond={"kind": 7}), self.K)[0])   # another condition

    def test_retired_count_by_whose(self):           # G-FC04/004 step 1 (your rear-guards) / an opponent's retire
        t = _template()
        self.assertEqual(t.map_905_results(self._f((0x20 << 16) | 1, 15), self.K)[0], {"steps[1].selects[0].number": (952 << 16) | 2})
        self.assertEqual(t.map_905_results(self._f((0x20 << 16) | 1, 15, sel_low=0xE), self.K)[0],
                         {"steps[1].selects[0].number": (955 << 16) | 2})
        self.assertIsNone(t.map_905_results(self._f((0x20 << 16) | 1, 242), self.K)[0])        # a count of another action

    def test_filtered_gzone_count(self):             # G-BT11/003: face-up brave G cards; G-BT10/010: face-up named G cards
        t = _template()
        f = {"steps": 2, "steps[0].effects_count": 1, "steps[0].effects[0].action": 905, "steps[0].effects[0].target": 0x470002,
             "steps[0].effects[0].amount": 1, "steps[0].effects[0].target_filters": 1, "steps[0].effects[0].target_filter": 9,
             "steps[0].effects[0].target_filter_value": 0x27000039, "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10002}
        s, clear, why = t.map_905_gzone(f, "steps[0].effects[0].action")
        self.assertIsNone(why)
        self.assertEqual(s["steps[1].selects[0].number"], (959 << 16) | 2)
        self.assertEqual((s["steps[1].conditions[0].kind"], s["steps[1].conditions[0].filter"], s["steps[1].conditions[0].filter_value"],
                          s["steps[1].conditions[0].count"], s["steps[1].conditions[0].count_compare"]), (7, 8, 57, 0, 1))   # always true
        g = dict(f, **{"steps[0].effects[0].target_filter": 1, "steps[0].effects[0].target_filter_value": 15580})
        self.assertEqual(t.map_905_gzone(g, "steps[0].effects[0].action", lambda v: 99)[0]["steps[1].conditions[0].filter_value"], 99)
        self.assertIsNone(t.map_905_gzone(g, "steps[0].effects[0].action", lambda v: None)[0])   # the named card isn't ours
        h = dict(f, **{"steps[1].conditions_count": 1})
        self.assertIsNone(t.map_905_gzone(h, "steps[0].effects[0].action")[0])   # the step already has a condition

    def test_912_per_unit_called(self):               # G-BT11/003 step 2: +2000 for each unit called
        t = _template()
        f = {"steps[2].effects[0].amount": 0x401, "steps[2].effects[0].cond_zone": 1, "steps[2].effects[0].cond_grade": 4,
             "steps[2].effects[0].cond_kind": 0x10007}
        s = t.map_912_called(f, "steps[2].effects[0]")
        self.assertEqual((s["steps[2].effects[0].action"], s["steps[2].effects[0].amount"], s["steps[2].effects[0].cond_zone"]),
                         (918, 1, 0x1F0000))
        self.assertIsNone(t.map_912_called(dict(f, **{"steps[2].effects[0].cond_grade": 15}), "steps[2].effects[0]"))


class DataExtensions(unittest.TestCase):
    """commander 2026-11-27: CB05/003, 008 (a soul count -> 958+), CB05/015 (their 938 store -> 958+ target_number), CHB03/017
    (912 per action-20 result -> 918 on number 956)"""

    def test_soul_count_with_a_name_part(self):      # G-CB05/008: rear-guards up to the cards in your soul with "Riviere"
        t = _template()
        f = {"steps": 2, "steps[0].effects_count": 1, "steps[0].effects[0].action": 905, "steps[0].effects[0].target": 0x80001,
             "steps[0].effects[0].amount": 1, "steps[0].effects[0].target_filters": 1, "steps[0].effects[0].target_filter": 2,
             "steps[0].effects[0].target_filter_value": 657, "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10001}
        s, clear, why = t.map_905_gzone(f, "steps[0].effects[0].action", None, lambda v: 512 if v == 657 else None)
        self.assertIsNone(why)
        self.assertEqual((s["steps[1].selects[0].number"], s["steps[1].conditions[0].zone"], s["steps[1].conditions[0].filter"],
                          s["steps[1].conditions[0].filter_value"]), ((959 << 16) | 1, 0x80001, 2, 512))   # our part id
        self.assertIsNone(t.map_905_gzone(f, "steps[0].effects[0].action", None, lambda v: None)[0])   # part not ours

    def test_938_look_count(self):                    # G-CB05/015: look at the same number of cards as your harmony units
        t = _template()
        f = {"steps": 3, "steps[0].effects_count": 1, "steps[0].effects[0].action": 938, "steps[0].effects[0].target": 0x10001,
             "steps[0].effects[0].amount": 1, "steps[0].effects[0].target_filters": 1, "steps[0].effects[0].target_filter": 9,
             "steps[0].effects[0].target_filter_value": 0x2700002E, "steps[1].effects_count": 1,
             "steps[1].effects[0].target": 0x190001, "steps[1].effects[0].target_number": 1, "steps[1].effects[0].action": 9}
        s, clear, why = t.map_938_count(f, "steps[0].effects[0].action")
        self.assertIsNone(why)
        self.assertEqual((s["steps[1].effects[0].target_number"], s["steps[1].conditions[0].filter"],
                          s["steps[1].conditions[0].filter_value"]), (959, 8, 46))
        g = dict(f, **{"steps[0].effects[0].amount": 0x30002})          # another 938 shape: not mapped
        self.assertIsNone(t.map_938_count(g, "steps[0].effects[0].action")[0])

    def test_912_per_card_put_into_the_drop(self):   # G-CHB03/017: +5000 for each soul card put into the drop
        t = _template()
        f = {"steps[0].effects[0].action": 20, "steps[0].effects[0].target": 0x80001, "steps[1].effects[0].action": 912,
             "steps[1].effects[0].amount": 0x401, "steps[1].effects[0].cond_zone": 1, "steps[1].effects[0].cond_grade": 20,
             "steps[1].effects[0].cond_kind": 0x10007}
        s = t.map_912_called(f, "steps[1].effects[0]")
        self.assertEqual((s["steps[1].effects[0].action"], s["steps[1].effects[0].cond_count"], s["steps[1].effects[0].cond_zone"]),
                         (918, 956, 0))
        g = dict(f, **{"steps[0].effects[0].target": 0x30001})          # action 20 on rear-guards = a retire: not 956
        self.assertIsNone(t.map_912_called(g, "steps[1].effects[0]"))
        h = dict(f, **{"steps[1].effects[0].cond_filters": 1})          # G-CHB03/023: only normal units counted
        self.assertIsNone(t.map_912_called(h, "steps[1].effects[0]"))


class NotACount905(unittest.TestCase):
    """c3-builder-b 2026-11-27: G-BT10/049 #0 'reveal three, choose one of the LOWEST grade': their 905 on the revealed cards
    (0x1E0000) with amount2 -9 is a select mode, not a count; mapping it as 958+ let the select take every revealed card"""

    def test_lowest_grade_flagged(self):
        t = _template()
        f = {"steps": 2, "steps[0].effects_count": 2, "steps[0].effects[0].action": 8, "steps[0].effects[1].action": 905,
             "steps[0].effects[1].target": 0x1E0000, "steps[0].effects[1].amount": 1, "steps[0].effects[1].amount2": -9,
             "steps[1].selects_count": 1, "steps[1].selects[0].number": 0x10001}
        for a2 in (-9, -6, -5, -13):
            self.assertIsNone(t.map_905_gzone(dict(f, **{"steps[0].effects[1].amount2": a2}), "steps[0].effects[1].action")[0], a2)
        self.assertIsNotNone(t.map_905_gzone(dict(f, **{"steps[0].effects[1].amount2": 1}), "steps[0].effects[1].action")[0])


class StrideByEffect950(unittest.TestCase):
    """piece C (2026-11-27): their 950 "Stride the chosen card" after a select on the face-down G zone -> gunits.c 968; such a
    row is imported (not dropped with their Stride machinery); our own 950 (power per retire) never keeps a Super 950"""

    def _f(self, zone=0x470003, nsel=1, target=0x1B0000, extra=None):
        f = {"steps[0].selects_count": nsel, "steps[0].selects[0].zone": zone, "steps[0].effects_count": 1,
             "steps[0].effects[0].action": 950, "steps[0].effects[0].target": target, "steps[0].effects[0].amount": 1}
        f.update(extra or {})
        return f

    def test_g_zone_stride_maps(self):               # G-CHB02/019, CB05/007, CHB02/061 (+ S07 / S11)
        t = _template()
        self.assertEqual(t.stride_effect_keys(self._f()), ["steps[0].effects[0].action"])
        self.assertTrue(t.stride_effect_only(self._f()))

    def test_other_shapes_stay_out(self):
        t = _template()
        self.assertEqual(t.stride_effect_keys(self._f(zone=0x40001)), [])          # not from the G zone
        self.assertEqual(t.stride_effect_keys(self._f(nsel=2)), [])                # which select?
        self.assertFalse(t.stride_effect_only(self._f(target=0x210000)))           # another 950 use
        self.assertFalse(t.stride_effect_only(self._f(extra={"steps[1].effects[0].action": 848})))   # their Stride machinery

    def test_gguard_package_maps(self):               # g-engine-2 2026-11-27: FC04/049-072 #1 (1963) + 025-048 #1 cost (919)
        t = _template()
        self.assertEqual(t.EV499[0x780002D4], 1963)
        text = ('{AUTO}:[Choose a grade 1 or less card from your hand, and discard it] When this card is discarded from hand for '
                'the cost of calling "Holy Beast, Divine Maskkgal" from the G zone, you may pay the cost. If you do, draw a card.')
        sets, bad = t.gguard_named({"triggers[0].event": 1963, "triggers[0].filters": 0}, [], text, {}, {"Holy Beast, Divine Maskkgal": 25325})
        self.assertEqual((sets["triggers[0].filters"], sets["triggers[0].filter"], sets["triggers[0].filter_value"], bad), (1, 1, 25325, []))
        sets, bad = t.gguard_named({"triggers[0].event": 1963}, [], text, {})
        self.assertEqual(len(bad), 1)                                       # an unknown name is flagged, never guessed
        self.assertIn("Holy Beast, Divine Maskkgal", bad[0])

    def test_950_not_unknown_on_a_stride_effect_row(self):   # g-engine-2 2026-11-27: the AUTO_KNOWN 950 fix (both check sites)
        t = _template()
        vals = {("action", 950), ("action", 1)}
        self.assertEqual(t.unknown_numbers(vals, {("action", 1)}, self._f()), [])
        self.assertEqual(t.unknown_numbers(vals, {("action", 1)}, self._f(target=0x210000)), [("action", 950)])   # other 950 use
        self.assertEqual(t.unknown_numbers(vals | {("action", 4242)}, {("action", 1)}, self._f()), [("action", 4242)])


class VcOrSoul(unittest.TestCase):
    """c3-builder-a 2026-11-27 heart bug: "<X> on your {VC} or in your soul" came as 0x20001 (vanguard only) and missed a heart
    under a G unit; the VC circle zone 0x360006 holds it (G-BT12/050, G-CB05/016, G-CHB01/015 #1, 016 #0, G-CB05/S36)"""

    def _f(self, or_flag=0x20000, soul=0x80001, part=706):
        return {"steps[0].conditions[0].kind": 5, "steps[0].conditions[0].zone": 0x20001, "steps[0].conditions[0].filter": 2,
                "steps[0].conditions[0].filter_value": 706, "steps[0].conditions[0].count_compare": or_flag,
                "steps[0].conditions[1].kind": 5, "steps[0].conditions[1].zone": soul, "steps[0].conditions[1].filter": 2,
                "steps[0].conditions[1].filter_value": part}

    def test_vc_or_soul_takes_the_vc_circle(self):
        self.assertEqual(_template().vc_or_soul_zones(self._f()), ["steps[0].conditions[0].zone"])

    def test_other_shapes_untouched(self):           # "your vanguard is X" (no soul half) / an AND pair / another name
        t = _template()
        for f in (self._f(or_flag=0), self._f(soul=0x30001), self._f(part=707)):
            self.assertEqual(t.vc_or_soul_zones(f), [])


def _row(*steps):
    """a flat decoded row: steps = [(selects, [(target, action, filter key or None)], conditions)]"""
    f = {"steps": len(steps)}
    for k, (sels, effs, conds) in enumerate(steps):
        f[f"steps[{k}].selects_count"] = sels
        f[f"steps[{k}].effects_count"] = len(effs)
        f[f"steps[{k}].conditions_count"] = conds
        for j, (tgt, act) in enumerate(effs):
            f[f"steps[{k}].effects[{j}].target"], f[f"steps[{k}].effects[{j}].action"] = tgt, act
    return f


class ChosenStepMap(unittest.TestCase):
    """the Super's filter 9 0x290000NN / 0x298000NN -> filter 913 (0x100 = IS) only where list 0 still holds step N's pick"""

    def setUp(self):
        self.m = _template().chosen_step_filter

    def test_same_step_effect_on_a_moved_card(self):   # G-BT12/008: s1 they choose, retire it, bind "that card" (0x29000001)
        f = _row((1, [(0x1B0000, 49)], 0), (1, [(0x1B0000, 15), (0x60018, 49)], 1))
        self.assertEqual(self.m(f, "steps[1].effects[1].target_filter", 0x29000001), 0x100)

    def test_later_step_condition(self):             # G-BT11/096: s0 pick the deck top + bind it; s1 "if it is a <clan>"
        f = _row((1, [(0x1B0000, 49)], 0), (0, [(1, 5)], 1))
        self.assertEqual(self.m(f, "steps[1].conditions[0].filter", 0x29000000), 0x100)

    def test_not_chosen(self):                       # G-BT11/S23: s0 the opponent picks 4; s1 "the others" -> 913 value 0
        f = _row((1, [], 0), (0, [(0x4000E, 243)], 0))
        self.assertEqual(self.m(f, "steps[1].effects[0].target_filter", 0x29800000), 0)

    def test_overwritten_by_a_later_select(self):    # G-CB05/050: s1 selects again; s2's condition reads step 0
        f = _row((1, [(0x1B0000, 1)], 0), (1, [(0x1B0000, 128)], 1), (1, [(0x1B0000, 22)], 1))
        self.assertIsNone(self.m(f, "steps[2].conditions[0].filter", 0x29000000))
        g = _row((1, [], 0), (1, [(0x10001, 916)], 1))                       # G-BT10/066: s1 effect after s1's own select
        self.assertIsNone(self.m(g, "steps[1].effects[0].target_filter", 0x29000000))

    def test_select_after_a_move_is_purged(self):    # G-BT08/031: s0 bind the chosen unit; s1's select reads it -> purged
        f = _row((1, [(0x1B0000, 49)], 0), (1, [(0x1B0000, 132)], 0))
        self.assertIsNone(self.m(f, "steps[1].selects[0].filter", 0x29000000))
        g = _row((1, [(0x1B0000, 17)], 0), (1, [], 0))                       # stood, not moved: the select may read it
        self.assertEqual(self.m(g, "steps[1].selects[0].filter", 0x29000000), 0x100)

    def test_unknown_shapes_flagged(self):
        f = _row((2, [], 0), (0, [(0x10001, 1)], 0))                         # step 0 has two selects: which list?
        self.assertIsNone(self.m(f, "steps[1].effects[0].target_filter", 0x29000000))
        f = _row((1, [], 0), (0, [(0x10001, 1)], 0))
        for v in (0x29010001, 0x29020014, 0x29810000, 0x29000101):           # their other 0x29 meanings: not guessed
            self.assertIsNone(self.m(f, "steps[1].effects[0].target_filter", v), hex(v))


if __name__ == "__main__":
    unittest.main()
