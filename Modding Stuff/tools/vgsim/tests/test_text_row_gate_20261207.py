"""text_row_gate (2026-12-07): every clause bites on a hand-made row of the bug shape it was made for and passes the fixed
shape (the G-CHB01 / G-CB06 / G-CB03 / EB11 user bugs and super_fix64's table); the gate fails only on NEW findings on our
cards. The pool test runs on the AUTHOR pool only (red while the installed rows still hold a fixed bug: the next install
turns it green).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_text_row_gate_20261207
    $env:VGSIM_POOL="author"; python -X utf8 capped.py -- python -E -X utf8 -m unittest vgsim.tests.test_text_row_gate_20261207
"""
import os
import unittest
import unittest.mock
from types import SimpleNamespace as NS

from vgsim import text_row_gate as g


def step(conditions=(), costs=(), selects=(), effects=()):
    return {"conditions": list(conditions), "costs": list(costs), "selects": list(selects), "effects": list(effects)}


def card(text, *steps, code="G-XX/001", kind=3, keyword=0, trig=(), circles=(), extra=(), type=None):
    ab = NS(index=0, kind=kind, keyword=keyword, circles=circles, events=tuple(t["event"] for t in trig),
            trig=list(trig), st=list(steps))
    c = NS(id=1, code=code, name="X", text=text, abilities=[ab, *extra])
    if type is not None:
        c.type = type
    return c


def clauses_of(c, db=None):
    db = dict(db or {})
    db.setdefault("cards", {c.id: c})
    db.setdefault("name_parts", {})
    return sorted({f["clause"] for f in g.findings(db)})


SEARCH = "{ACT}{{RC}}:[{SB:1}] Search your deck for up to one grade 1 or greater card, call it to {RC}, and shuffle your deck."
DECK = {"zone": 0x50001, "number": 0x10002, "chooser": 0x100}
CALL = [{"action": 4, "target": 0x1B0000}, {"action": 12, "target": 1}]


class Grade(unittest.TestCase):
    def test_emit_hammer_dead_grade_field_bites(self):          # G-CHB01/022 before vintage_g_chb01 0.1.14
        sel = dict(DECK, grade=1, grade_compare=1)
        self.assertEqual(clauses_of(card(SEARCH, step(costs=[{"cost": 0x10002}], selects=[sel], effects=CALL))), ["grade"])

    def test_search_without_any_grade_bites(self):
        self.assertEqual(clauses_of(card(SEARCH, step(costs=[{"cost": 0x10002}], selects=[DECK], effects=CALL))), ["grade"])

    def test_readers_pass(self):                                  # super_fix64's "right" rows
        for sel in (dict(DECK, filters=1, filter=18, filter_value=1),                  # the 0.1.14 fix: pair 18 / 1
                    dict(DECK, filters=1, filter=20, filter_value=0),                  # > 0 = >= 1
                    dict(DECK, zone=0x50009, grade=1, grade_compare=1),                # low 9 reads the grade
                    dict(DECK, filters=4, grade=18, grade_compare=1)):                 # Sunshine Clear's 4th pair
            self.assertEqual(clauses_of(card(SEARCH, step(costs=[{"cost": 0x10002}], selects=[sel], effects=CALL))), [], sel)

    def test_globuladia_condition(self):                          # G-CB06/023: kind 5 on 0x20001 ignored the grade
        text = "{AUTO}:When this unit is placed on {RC}, if you have a grade 3 or greater vanguard, draw a card."
        trig = [{"event": 2}]
        bad = {"kind": 5, "zone": 0x20001, "grade": 3, "grade_compare": 1}
        self.assertEqual(clauses_of(card(text, step([bad], effects=[{"action": 5, "amount": 1}]), kind=2, trig=trig)), ["grade"])
        ok = dict(bad, zone=0x20009)
        self.assertEqual(clauses_of(card(text, step([ok], effects=[{"action": 5, "amount": 1}]), kind=2, trig=trig)), [])

    def test_action_shape_is_not_a_pick(self):                    # BT09/002: action 74 amount 1, no select
        text = ("{AUTO}{{VC}}:When this unit attacks, your opponent cannot call grade 1 or greater cards from his or her hand "
                "to {GC}, and choose one of your rear-guards.")
        c = card(text, step(selects=[{"zone": 0x30001, "number": 0x10001}], effects=[{"action": 74, "amount": 1}]),
                 kind=2, trig=[{"event": 3}])
        self.assertEqual(clauses_of(c), [])


class CallShapes(unittest.TestCase):                              # test_text_call_shape_20261206 (EB11 Fianna / Rias / Witch)
    TEXT = ("{ACT}{{VC}}:Retire one of your rear-guards, your opponent reveals the top card of his or her deck, chooses a "
            "card from among them, and you call it to that {RC}.")

    def rows(self, chooser=1, place=8, action=8):
        return step(selects=[{"zone": 0x1A0001, "number": 0x10002, "chooser": chooser, "place": place}],
                    effects=[{"action": action, "target": 0x19000E, "target_number": 1}])

    def test_strict_row_passes(self):
        self.assertEqual(clauses_of(card(self.TEXT, self.rows())), [])

    def test_each_loose_shape_bites(self):
        self.assertEqual(clauses_of(card(self.TEXT, self.rows(chooser=0x101))), ["up-to"])
        self.assertEqual(clauses_of(card(self.TEXT, self.rows(place=1))), ["call-circle"])
        self.assertEqual(clauses_of(card(self.TEXT, self.rows(action=9))), ["reveal"])


class Other(unittest.TestCase):
    TEXT = "{ACT}{{RC}}:Choose one of your other rear-guards, and it gets {POWER}5000 until end of turn."

    def test_other(self):
        pw = {"action": 1, "amount": 5000, "target": 0x1B0000, "duration": 1}
        self.assertEqual(clauses_of(card(self.TEXT, step(selects=[{"zone": 0x30001, "number": 0x10001}], effects=[pw]))),
                         ["other"])
        for lo in (6, 0x2D, 0xB, 0x55):
            self.assertEqual(clauses_of(card(self.TEXT, step(selects=[{"zone": 0x30000 | lo, "number": 0x10001}],
                                                             effects=[pw]))), [], hex(lo))

    def test_other_than_that_unit_is_not_judged(self):            # G-BT10/101: filter 913 / count 2 exclude THAT unit
        text = "{AUTO}:When this unit is placed on {RC}, if you have another unit with the same card name as that unit, draw a card."
        c = card(text, step([{"kind": 7, "zone": 0x1001F, "count": 2, "count_compare": 1}], effects=[{"action": 5, "amount": 1}]),
                 kind=2, trig=[{"event": 2}])
        self.assertEqual(clauses_of(c), [])


class CostsAndPower(unittest.TestCase):
    def test_cost_count(self):
        text = "{ACT}{{RC}}:[{CB:1}] Draw a card."
        self.assertEqual(clauses_of(card(text, step(costs=[{"cost": 0x20001}], effects=[{"action": 5, "amount": 1}]))),
                         ["cost-count"])
        self.assertEqual(clauses_of(card(text, step(costs=[{"cost": 0x10001}], effects=[{"action": 5, "amount": 1}]))), [])

    def test_printed_inert_stride_ability(self):
        text = '{AUTO}{{VC}}:When your "Blue Wave" G unit Strides, choose an opponent\'s vanguard.'
        dormant = card(text, code="G-BT13/013", kind=1)
        self.assertIn("printed-inert", {f["clause"] for f in g.findings({"cards": {dormant.id: dormant},
                                                                            "name_parts": {}})})

    def test_cost_in_a_granted_ability_counts(self):              # G-FC02/011: the given row pays the quoted CB
        given = NS(index=1, kind=0, keyword=0, events=(), trig=[], st=[step(costs=[{"cost": 0x10001}])])
        text = '{ACT}{{VC}}:[{CB:1}] This unit gets "{AUTO}{{VC}}:[{CB:1}] When this unit attacks, draw a card." until end of turn.'
        c = card(text, step(costs=[{"cost": 0x10001}], effects=[{"action": 88, "amount": 1, "target": 0x210000}]), extra=[given])
        self.assertEqual(clauses_of(c), [])

    def test_power(self):
        text = "{ACT}{{RC}}:This unit gets {POWER}5000 until end of turn."
        bad = step(effects=[{"action": 1, "amount": 3000, "target": 0x210000, "duration": 1}])
        self.assertEqual(clauses_of(card(text, bad)), ["power"])
        ok = step(effects=[{"action": 1, "amount": 5000, "target": 0x210000, "duration": 1}])
        self.assertEqual(clauses_of(card(text, ok)), [])
        minus = "{ACT}{{RC}}:This unit gets {i:11}4000 until end of turn."          # U+E071 = the minus glyph
        self.assertEqual(clauses_of(card(minus, step(effects=[{"action": 1, "amount": -4000, "target": 0x210000}]))), [])


class Legion1013(unittest.TestCase):                              # G-CB04/031: the Super import's old Legion number
    def test_legion_on_1013_bites(self):
        text = "{AUTO}{{RC}}:When this unit attacks a vanguard, if your vanguard is Legion, this unit gets {POWER}2000."
        rows = lambda k: step([{"kind": k}], effects=[{"action": 1, "amount": 2000, "target": 0x210000, "duration": 2}])  # noqa: E731
        self.assertEqual(clauses_of(card(text, rows(1013), kind=2, trig=[{"event": 12}])), ["legion-1013"])
        self.assertEqual(clauses_of(card(text, rows(1093), kind=2, trig=[{"event": 12}])), [])


class FoldedRowShapes(unittest.TestCase):                         # test_gb_shape_20261206 / test_grant_shape_20261202
    def test_gb_g_zone_only(self):
        text = "{AUTO}{GB:1}:When this unit attacks, draw a card."
        bad = step([{"kind": 7, "zone": g.G_ZONE_FACE_UP, "count": 1, "count_compare": 1}], effects=[{"action": 5, "amount": 1}])
        self.assertEqual(clauses_of(card(text, bad, kind=2, trig=[{"event": 3}])), ["gb-g-zone"])
        ok = step([{"kind": 1095, "count": 1}], effects=[{"action": 5, "amount": 1}])
        self.assertEqual(clauses_of(card(text, ok, kind=2, trig=[{"event": 3}])), [])

    def test_gb_doubled(self):
        text = "{AUTO}{GB:2}:When this unit attacks, draw a card."
        c = card(text, step([{"kind": 7, "zone": g.G_ZONE_FACE_UP, "count": 2}], effects=[{"action": 5, "amount": 1}]),
                 kind=2, keyword=16, trig=[{"event": 3}])
        self.assertEqual(clauses_of(c), ["gb-doubled"])

    def test_grant_auto_with_action_18(self):
        given = NS(index=1, kind=0, keyword=0, events=(3,), trig=[{"event": 3}], st=[step(effects=[{"action": 5, "amount": 1}])])
        text = '{ACT}{{VC}}:This unit gets "{AUTO}:When this unit attacks, draw a card." until end of turn.'
        c = card(text, step(effects=[{"action": 18, "amount": 1, "target": 0x210000}]), extra=[given])
        self.assertEqual(clauses_of(c), ["grant-auto"])
        c.abilities[0].st[0]["effects"][0]["action"] = 88
        self.assertEqual(clauses_of(c), [])

    def test_gc_grant_to_another_unit(self):                         # PR/0316 Bellog #0 (vintage_pr 0.1.4)
        given = NS(index=1, kind=0, keyword=0, events=(417,), trig=[{"event": 417}],
                   st=[step([{"kind": 1077}], effects=[{"action": 15, "target": 0x1B0000}])])
        text = ('{AUTO}{GB:1}:When this unit is placed on {GC}, choose one of your vanguards, until end of that battle, it gets '
                '"{AUTO}{{VC}}:At the end of the battle that this unit was attacked, retire it.".')
        c = card(text, step(selects=[{"zone": 0x20001, "number": 0x10001}],
                            effects=[{"action": 88, "amount": 1, "target": 0x1B0000, "duration": 2}]),
                 kind=2, keyword=15, trig=[{"event": 6}], extra=[given])
        self.assertEqual(clauses_of(c), ["gc-grant"])
        c.abilities[0].st[0]["effects"][0]["action"] = 65            # a delayed row to the chosen unit: same clause
        self.assertEqual(clauses_of(c), ["gc-grant"])
        c.abilities[0].st[0]["effects"][0].update(action=88, target=0x210000)   # retail DZ-BT06/048: the guardian itself
        self.assertEqual(clauses_of(c), [])
        ab = c.abilities[0]                                           # a G guardian circle row (no GC event) to the vanguard
        ab.trig, ab.events, ab.hdr = [], (), {"circle_count": 1, "circle": 22}
        ab.st[0]["effects"][0]["target"] = 0x20001
        self.assertEqual(clauses_of(c), ["gc-grant"])
        ab.hdr = {"circle_count": 2, "circle": 0x30002}               # RC + GC in one field (16 bits per circle code)
        self.assertEqual(clauses_of(c), ["gc-grant"])
        ab.hdr = {"circle_count": 2, "circle": 0x20001}               # VC + RC: not a GC row
        self.assertEqual(clauses_of(c), [])


class MissingRows(unittest.TestCase):
    """Gear Chronicle user report 2026-12-07: G-BT12/009 Gearnext's ACT paid for nothing (its granted row was a text row) and
    G-TD09/001 Huang-long's AUTO had no text and no row at all"""
    def test_cost_only(self):
        text = '{ACT}{{VC}}:[{SB:1}] This unit gets "{AUTO}:When this unit attacks, draw a card."'
        self.assertEqual(clauses_of(card(text, step(costs=[{"cost": 0x10002}]))), ["cost-only"])
        ok = step(costs=[{"cost": 0x10002}], effects=[{"action": 88, "amount": 1, "target": 0x210000}])
        given = NS(index=1, kind=0, keyword=0, events=(3,), trig=[{"event": 3}], st=[step(effects=[{"action": 5, "amount": 1}])])
        self.assertEqual(clauses_of(card(text, ok, extra=[given])), [])

    def test_ability_missing(self):
        old = g._OFFICIAL
        try:
            g._OFFICIAL = {"G-XX/001": ("X", "[CONT]:This card cannot be put in a deck after 2013.\n[AUTO](VC):[Counter-Blast 1] "
                                             "At the end of the battle ...\n[ACT](VC):[Soul-Blast 1] Draw a card.")}
            c = card("{ACT}{{VC}}:[{SB:1}] Draw a card.", step(costs=[{"cost": 0x10002}], effects=[{"action": 5, "amount": 1}]))
            self.assertEqual(clauses_of(c), ["ability-missing"])          # the deck rule line is not an ability
            c.name = "Another card"                                       # the same code is another card (BT16 / BT17 data)
            self.assertEqual(clauses_of(c), [])
        finally:
            g._OFFICIAL = old


class EngineNumbers(unittest.TestCase):
    """engine_numbers: what the shipped engine source says each number is; vgsim must not read alike what it splits"""
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.dir = Path(tempfile.mkdtemp())

    def write(self, name, text):
        (self.dir / name).write_text(text, encoding="utf-8")
        return self.dir / name

    def test_claims_read_code_defines_docs_and_ranges(self):
        from vgsim import engine_numbers as en
        self.write("markers.c", " *   condition 1013  the Bomb markers on your opponent's GC\n#define COND_BOMBS 1008\n")
        self.write("legion.c", "#define LEGION_COND_VC_LEGION 1093   /* 1013 until 2026-11-23 */\n")
        self.write("vgdd2_engine.c", "    if (kind >= 1009 && kind <= 1011)   /* (dzbt10.c) */\n"
                                     "    if (action == 917) return 0;   /* (gc1.c) */\n")
        c = en.claims(self.dir)
        self.assertEqual(c[("condition", 1013)], {"markers.c"})              # "1013 until" in legion.c is history, no claim
        self.assertEqual(c[("condition", 1008)], {"markers.c"})
        self.assertEqual(c[("condition", 1093)], {"legion.c"})
        self.assertEqual(c[("condition", 1010)], {"dzbt10.c"})
        self.assertEqual(c[("action", 917)], {"gc1.c"})

    def test_alias_split_bites_on_the_1013_branch_only(self):
        from vgsim import engine_numbers as en
        found = {("condition", 1093): {"legion.c"}, ("condition", 1013): {"markers.c"},
                 ("action", 454): {"dzbt10_e3.c"}, ("action", 561): {"lbt02_e3.c"}}
        f = self.write("interp.py", "def x(g, kind, a, owner):\n"
                                    "    if kind in (1093, 1013):\n        return g.legion_of(owner)\n"           # bites
                                    "    if kind in (1093, 1013) and not engine_at_least(185):\n        return 1\n"  # gated
                                    "    elif a in (454, 561):\n        s = 'eb' if a == 454 else 'discard'\n")     # split inside
        self.assertEqual(en.alias_splits(found, [f]), [("interp.py", 2, "condition", {1093: ["legion.c"], 1013: ["markers.c"]})])

    def test_number_clauses(self):
        g._NUMS, old = ({("condition", 1093): {"legion.c"}, ("condition", 1013): {"markers.c"}}, {("condition", 1013)}), g._NUMS
        try:
            text = "{AUTO}{{RC}}:When this unit attacks, draw a card."
            c = lambda k: card(text, step([{"kind": k}], effects=[{"action": 5, "amount": 1}]), kind=2, trig=[{"event": 3}])  # noqa: E731
            self.assertEqual(clauses_of(c(1093)), [])
            self.assertEqual(clauses_of(c(1013)), ["number-alias"])
            self.assertEqual(clauses_of(c(1777)), ["number-dead"])
        finally:
            g._NUMS = old

    def test_vgsim_reads_numbers_as_the_shipped_engine(self):
        from vgsim import engine_numbers as en
        src = en.shipped_src()
        if src is None:
            self.skipTest("no assembled add-on engine source")
        self.assertEqual(en.alias_splits(en.claims(src)), [])


class EngineParam(unittest.TestCase):
    """G-BT13/003 The Purge (user 2026-12-07): action 918 in a CONT runs only for stats 1-3 in the engine, so its drive (23) gave
    nothing and the row's drive -3 stood alone (drive 0); vgsim gave the drive. Two checks: the gate reads the engine's guard and
    flags the row; vgsim's CONT code must accept exactly the values the guard of the engine it models accepts."""
    def test_guard_read_from_c(self):
        from vgsim import engine_numbers as en
        import tempfile
        from pathlib import Path
        d = Path(tempfile.mkdtemp())
        (d / "gc1.c").write_text("static int32_t gc1_per_zone_perx(void *rec)\n{\n        if (stat >= 1 && stat <= 3 && player <= 1)   /* x */\n"
                                 "}\n#define GC1_918_STAT_OK(s) (((s) >= 1 && (s) <= 3) || (s) == 23)\n", encoding="utf-8")
        self.assertEqual(en.guard_values(d, en.DOMAINS[0]), {1, 2, 3})
        self.assertEqual(en.guard_values(d, en.DOMAINS[1]), {1, 2, 3, 23})

    def test_the_purge_row_bites(self):
        old = g._ENG
        try:
            g._ENG = (set(range(2000)), {"918 CONT stat": {1, 2, 3}, "918 effect stat": {1, 2, 3, 23}})
            text = "{CONT}{{VC}}{GB:3}:This unit has the same number of drive as the number of cards in your opponent's damage zone."
            row = lambda s: step(effects=[{"action": 23, "amount": -3, "target": 0x210000},   # noqa: E731
                                          {"action": 918, "amount": s, "amount2": 1, "target": 0x210000, "cond_zone": 0x7000E}])
            self.assertEqual(clauses_of(card(text, row(23), kind=1, keyword=31)), ["engine-param"])
            self.assertEqual(clauses_of(card(text, row(1), kind=1, keyword=31)), [])
        finally:
            g._ENG = old

    def test_status_filter_dead(self):                             # G-BT13/073 #1 etc.: 312 + a G-unit filter never applied
        text = "{AUTO}{{VC}}:When this unit attacks, your next Stride this turn pays no cost."
        row = lambda rep: step(effects=[{"action": 312, "target": 0x260001, "replace": rep, "replace_value": 2 if rep else 0}])  # noqa: E731
        old = dict(g._SRC_HAS)
        try:
            g._SRC_HAS[g.CARD_ASKED_BY[312]] = False                  # shipped engine without gc1.c's free-Stride piece (vt126)
            self.assertEqual(clauses_of(card(text, row(2), kind=2, trig=[{"event": 3}])), ["status-filter-dead"])
            self.assertEqual(clauses_of(card(text, row(0), kind=2, trig=[{"event": 3}])), [])
            g._SRC_HAS[g.CARD_ASKED_BY[312]] = True                   # with it (FS_CARD_MARK in gc1.c): the filter works
            self.assertEqual(clauses_of(card(text, row(2), kind=2, trig=[{"event": 3}])), [])
        finally:
            g._SRC_HAS.clear(); g._SRC_HAS.update(old)

    def test_cont_inert(self):
        old = g._ENG
        try:
            g._ENG = ({1, 23}, {})
            text = "{CONT}{{VC}}:This unit gets {POWER}5000."
            self.assertEqual(clauses_of(card(text, step(effects=[{"action": 5, "amount": 1}]), kind=1)), ["cont-inert"])   # draw
            self.assertEqual(clauses_of(card(text, step(effects=[{"action": 1, "amount": 5000, "target": 0x210000}]), kind=1)), [])
        finally:
            g._ENG = old

    def test_vgsim_918_cont_matches_the_modelled_engine(self):
        from vgsim import engine_numbers as en
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        src = en.modelled_src()
        ok = en.guard_values(src, en.DOMAINS[0]) if src is not None else None
        if ok is None:
            self.skipTest("no engine source with the 918 CONT guard")
        ti.setUpModule()
        gm = ti.game(ti.V)
        ti.main_of(gm, 0)
        vg = gm.vg(0)
        ti.damage(gm, 1, 3)
        took = set()
        with unittest.mock.patch.object(ip, "g_test", return_value=True):
            for stat in range(0, 32):
                ab = NS(index=9, kind=1, st=[step(effects=[{"action": 918, "amount": stat, "amount2": 1, "target": 0x210000,
                                                              "cond_zone": 0x7000E}])])
                f = ip.Frame(ab, 0, vg, gm.inst[vg].cid, "cont")
                umods = {}
                gm._apply_cont_body(f, ab, vg, 0, vg, umods, {}, {0: {}, 1: {}}, None)
                if any(umods.get(vg, {}).values()):
                    took.add(stat)
        self.assertEqual(took, ok & set(range(32)), f"vgsim applies 918-in-a-CONT stats {sorted(took)}, the engine it models "
                                                   f"({src}) only {sorted(ok)}")


class ExtendedGates(unittest.TestCase):
    def test_grant_inert(self):
        text = "{AUTO}{{VC}}:When this unit attacks, your rear-guard gets an ability until end of turn."
        missing = card(text, step(effects=[{"action": 88, "amount": 99, "target": 0x30001}]),
                       kind=2, trig=[{"event": 3}])
        self.assertEqual(clauses_of(missing), ["grant-inert"])
        empty_target = NS(index=1, kind=2, keyword=0, circles=(2,), events=(), trig=[], st=[step()])
        c_empty = card(text, step(effects=[{"action": 88, "amount": 1, "target": 0x30001}]),
                       kind=2, trig=[{"event": 3}], extra=(empty_target,))
        self.assertEqual(clauses_of(c_empty), ["grant-inert"])
        dynamic_copy = card(text, step(effects=[{"action": 1960, "amount": 1, "target": 0x20000},
                                                {"action": 88, "amount": 1, "target": 0x20000}]),
                            kind=2, trig=[{"event": 3}], extra=(empty_target,))
        self.assertEqual(clauses_of(dynamic_copy), [])
        good_target = NS(index=1, kind=2, keyword=0, circles=(2,), events=(3,), trig=[{"event": 3}],
                         st=[step(effects=[{"action": 5, "amount": 1}])])
        c_ok = card(text, step(effects=[{"action": 88, "amount": 1, "target": 0x30001}]),
                    kind=2, trig=[{"event": 3}], extra=(good_target,))
        self.assertEqual(clauses_of(c_ok), [])

    def test_delayed_self_move(self):
        text = "{AUTO}{{RC}}:At the end of the turn, put this unit into your soul, and draw a card."
        target_row = NS(index=1, kind=2, keyword=0, circles=(2,), events=(), trig=[],
                        st=[step(effects=[{"action": 5, "amount": 1}])])
        bad = card(text, step(costs=[{"cost": 0x21, "zone": 0x210000}],
                              effects=[{"action": 25, "amount": 1, "target": 0x210000}]),
                   kind=2, trig=[{"event": 8}], circles=(2,), extra=(target_row,))
        self.assertEqual(clauses_of(bad), ["delayed-self-move"])
        ok = card(text, step(costs=[{"cost": 0x21, "zone": 0x210000}], effects=[{"action": 5, "amount": 1}]),
                  kind=2, trig=[{"event": 8}], circles=(2,))
        self.assertEqual(clauses_of(ok), [])

    def test_keyword_gated(self):
        text = "{AUTO}{{VC}}:When placed, draw a card."
        self.assertEqual(clauses_of(card(text, step(effects=[{"action": 5, "amount": 1}]),
                                         kind=2, trig=[{"event": 1}], keyword=40)), ["keyword-gated"])
        self.assertEqual(clauses_of(card(text, step(effects=[{"action": 5, "amount": 1}]),
                                         kind=2, trig=[{"event": 1}], keyword=15)), [])

    def test_option_no_labels(self):
        text = "{ACT}{{VC}}:Choose one of the following."
        c = card(text, step(selects=[{"zone": 0, "number": 0x10004, "count": 2}],
                            effects=[{"action": 5, "amount": 1}]), kind=3)
        # Empty choice_rows stays quiet (retail calibration); populated choice_rows requires a label entry
        self.assertEqual(clauses_of(c, {"choice_rows": set()}), [])
        self.assertEqual(clauses_of(c, {"choice_rows": {(999, 0, 0)}}), ["option-no-labels"])
        self.assertEqual(clauses_of(c, {"choice_rows": {(1, 0, 0)}}), [])

    def test_row_reach_wired(self):
        text = "{AUTO}{{RC}}:When placed, draw a card."
        bad_circle = card(text, step(effects=[{"action": 5, "amount": 1}]), kind=2, trig=[{"event": 2}], circles=(22,))
        self.assertIn("circle-never", clauses_of(bad_circle))


class Gate(unittest.TestCase):
    def test_new_findings_only_ours_outside_the_baseline(self):
        found = [{"key": "grade A #0", "owner": "ours"}, {"key": "grade B #0", "owner": "ours"},
                 {"key": "grade DZ-C #0", "owner": "theirs"}]
        self.assertEqual([f["key"] for f in g.new_findings(found, {"grade A #0": "reviewed"})], ["grade B #0"])

    def test_baseline_needs_a_reason(self):
        for k, v in g.load_baseline().items():
            self.assertTrue(v.strip() and not v.startswith("TODO"), k)

    def test_author_cards_are_theirs(self):
        c = card(SEARCH, step(costs=[{"cost": 0x10002}], selects=[DECK], effects=CALL), code="DZ-SS11/025")
        self.assertEqual([f["owner"] for f in g.findings({"cards": {1: c}, "name_parts": {}}, {1})], ["theirs"])


@unittest.skipUnless(os.environ.get("VGSIM_POOL", "").strip().lower() == "author", "author pool only")
class AuthorPool(unittest.TestCase):
    def test_no_new_text_row_findings_on_our_cards(self):
        from vgsim import carddb as cdb
        from vgsim.tests.test_name_part_guard_20261201 import our_ids
        new = g.new_findings(g.findings(cdb.load_db(), our_ids()), g.load_baseline())
        self.assertEqual(new, [], "\n".join(f"{f['key']} | {f['message']}" for f in new))


if __name__ == "__main__":
    unittest.main()
