"""g-engine-3 2026-11-28: vgsim probes for the G-CB06 Delete rows encoded with RETAIL numbers only (no engine piece).
Each row = the Super's own row (F:\\DD2 Super Mod Data ... G-CB06 rows.json) + the hand spec below, built by modtool's
build_ability exactly as the set build does (find_ability mocked to the Super rows), decoded by carddb, run in vgsim.
The SPECS dict is the hand-off for c3-builder-b-2 (CB06 hand_encodings after the 1.8.29-T pack).

    cd "Modding Stuff/bench_genginee" && python -E -X utf8 -m unittest vgsim.tests.test_cb06_delete_probes_20261128
"""
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_rules import stack

ROWS = Path(r"F:\DD2 Super Mod Data\sets\2_G_era\G-CB06 - Rondeau of Chaos and Salvation\rows.json")
DELETOR = 406                                            # our name part (the Super's 691)
LOOK_CALL = {                                            # 045's step 1 shape: select one looked card -> call to RC
    "selects_count": 1, "selects[0].zone": 0x1A0000, "selects[0].number": 0x10002,   # mode 2 = a call select (card + circle)
    "effects_count": 1, "effects[0].target": 0x1B0000, "effects[0].action": 4}


def _step(k, fields):
    return {f"steps[{k}].{n}": v for n, v in fields.items()}


SPECS = {
    # 045 #0 Efames: retired from RC by your card's effect (199) or cost (34); their 802/9 -> true; 717 -> 1065
    "G-CB06/045#0": {"from": "super:17013#0", "set": {
        "triggers[0].join": 2, "triggers[0].event": 199, "triggers[1].event": 34,
        "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[1].kind": 1065}},
    # 038 #1 Zuiije: same triggers; their 1319 (look at the top card, call it) -> 9 + 045's select/call step; their steps 1 / 2
    # ("if you called a Deletor": 808/4 -> 45 + cond 5 on 0x6B0000) move to 2 / 3
    "G-CB06/038#1": {"from": "super:17006#1",
                     "steps": {"2": "super:17006#1:1", "3": "super:17006#1:2"}, "clear": ["steps[1]"],
                     "set": {
        "triggers[0].join": 2, "triggers[0].event": 199, "triggers[1].event": 34, "steps": 4,
        "steps[0].conditions[0].kind": 0, "steps[0].conditions[0].count": 0, "steps[0].conditions[1].kind": 1065,
        "steps[0].effects[0].action": 9, "steps[0].effects[0].target": 0x190001, "steps[0].effects[0].target_number": 1,
        **_step(1, LOOK_CALL),
        **{f"steps[{k}].conditions[0].{n}": v for k in (2, 3) for n, v in
           (("kind", 45), ("zone", 0), ("subject_value", 0), ("count", 0), ("count_compare", 0))},
        **{f"steps[{k}].conditions[1].filter_value": DELETOR for k in (2, 3)}}},
    # 016 #2 Igalga (drop zone AUTO): their 499 -> our 909 (as imported); vanish delete = cost 35 this card (0x230000)
    "G-CB06/016#2": {"from": "super:16984#2", "clear": ["steps[0].effects[1]"], "set": {
        "triggers[0].event": 909, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
        "steps[0].selects[0].filter_value": DELETOR,
        "steps[0].costs_count": 1, "steps[0].costs[0].cost": 0x10023, "steps[0].costs[0].zone": 0x230000,
        "steps[0].effects[0].target": 0x1B0000, "steps[0].effects[0].action": 1, "steps[0].effects[0].amount": 4000,
        "steps[0].effects[0].duration": 1}},
    # 008 #1 Greiend: Stride of a Deletor G unit (filter 9 0x20+part -> filter 2, the ORIGINAL name nuance is not kept);
    # their 1321 -> reveal (8) + select a revealed Deletor -> call (4) + the rest to the drop (27); their steps 1 / 2 -> 2 / 3;
    # the opponent binds two of their drop cards face down: chooser 1 + retail 243
    "G-CB06/008#1": {"from": "super:16976#1",
                     "steps": {"2": "super:16976#1:1", "3": "super:16976#1:2"}, "clear": ["steps[1]"],
                     "set": {
        "triggers[0].filter": 2, "triggers[0].filter_value": DELETOR, "steps": 4,
        "steps[0].effects[0].action": 8, "steps[0].effects[0].target": 0x190001, "steps[0].effects[0].target_number": 1,
        "steps[0].effects[0].replace": 0, "steps[0].effects[0].replace_value": 0,
        "steps[1].selects_count": 1, "steps[1].selects[0].zone": 0x1E0000, "steps[1].selects[0].number": 0x10002,
        "steps[1].selects[0].filters": 1, "steps[1].selects[0].filter": 2, "steps[1].selects[0].filter_value": DELETOR,
        "steps[1].effects_count": 2, "steps[1].effects[0].target": 0x1B0000, "steps[1].effects[0].action": 4,
        "steps[1].effects[1].target": 0x1E0000, "steps[1].effects[1].action": 27,
        # the opponent's own drop from the chooser's side = 0x60001 (retail chooser-1 shape, DZ-BT02/008); "two" = 0x20001
        "steps[3].selects[0].zone": 0x60001, "steps[3].selects[0].number": 0x20001, "steps[3].selects[0].chooser": 1,
        "steps[3].effects[0].action": 243}},
    # 019 #1 Ibiores: -1000 for each Deletor on VC / RC (retail per_x 180, zone 1) + face-up G (204, zone 16 face up)
    "G-CB06/019#1": {"from": "super:16987#1", "set": {
        "steps[0].conditions[0].filter_value": DELETOR, "steps[0].effects_count": 2,
        **{f"steps[0].effects[{i}].{n}": v for i, a in ((0, 180), (1, 204)) for n, v in
           (("target", 0x1B0000), ("action", a), ("amount", 1), ("amount2", -1000), ("replace", 2),
            ("replace_value", DELETOR), ("duration", 1))}}},
    # 025 hidden #1 Zakuelad: their 1307 -> retail 311 (status 167 CannotStride) on the opponent until their next turn ends
    "G-CB06/025#1": {"from": "super:16993#1", "set": {"steps[0].effects[0].action": 311, "steps[0].effects[0].duration": 4}},
    # 020 #0 Jagwokk: their 1316 (all fighters call their top card) -> you look + call, then the opponent looks + calls
    # (chooser 1: their own looked card, as retail BT11/060 / our G-CB04/008); their 1332 -> retail 98 on 0x1F0000 >= 3
    "G-CB06/020#0": {"from": "super:16988#0", "steps": {"4": "super:16988#0:1"}, "clear": ["steps[1]"], "set": {
        "steps": 5, "steps[0].conditions[0].kind": 1065,
        "steps[0].effects[0].action": 9, "steps[0].effects[0].target": 0x190001, "steps[0].effects[0].target_number": 1,
        **_step(1, LOOK_CALL),
        "steps[2].effects_count": 1, "steps[2].effects[0].action": 9, "steps[2].effects[0].target": 0x19000E,
        "steps[2].effects[0].target_number": 1,
        **_step(3, {**LOOK_CALL, "selects[0].chooser": 1}),
        "steps[4].conditions[0].kind": 98, "steps[4].conditions[0].zone": 0x1F0000}},
}


def build(key):
    """The spec's row through modtool.build_ability (the set build's own path), decoded as vgsim decodes card rows."""
    sys.path[:0] = [str(cdb.WORK / "tools"), str(cdb.WORK / "tools" / "donor_modtool")]
    import abilities as ab
    import modtool
    rows = json.loads(ROWS.read_text(encoding="utf-8"))
    find = lambda _arc, ref: (int(ref[6:].split("#")[0]), bytes.fromhex(rows[ref[6:].split(":")[0]]))   # noqa: E731
    spec = SPECS[key]
    with mock.patch.object(modtool, "find_ability", find):
        row, _notes = modtool.build_ability(None, spec, 99000 + int(key[7:10]), int(key.split("#")[1]))
    return cdb._decode_ability(row, "probe", ab)


@unittest.skipUnless(ROWS.exists(), "the Super Mod Data extract (F:) is not mounted")
class CB06DeleteProbes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ti.setUpModule()
        cls.deletor = next(c.id for c in ti.DB["cards"].values() if c.code == "BT16/008")   # Juxtapose Deletor, Zaele (G3)
        cls.deletor_g1 = next(c.id for c in ti.DB["cards"].values() if c.code == "BT16/047")

    def setUp(self):
        self.g = ti.game(ti.V)
        ti.main_of(self.g, 0)

    def frame(self, ab, holder):
        f = ip.Frame(ab, 0, holder, self.g.inst[holder].cid, "auto")
        self.g.frames.append(f)
        ti.settle(self.g)
        return f

    def delete_opp_vg(self):
        self.g.deleted = [(self.g.vg(1), 1, self.g.turn + 1)]

    def test_all_specs_build_without_their_numbers(self):
        theirs = {1307, 1316, 1319, 1321, 1322, 1323, 1332, 717, 802, 499, 691, 0x200002B3}
        for key in SPECS:
            ab_ = build(key)
            used = {v for st in ab_.st for part in st.values() for e in part for v in e.values()} | set(ab_.events)
            self.assertFalse(used & theirs, f"{key}: {used & theirs}")
            self.assertLessEqual(len(ab_.st), 5, key)

    def test_045_triggers_and_call(self):
        ab_ = build("G-CB06/045#0")
        self.assertEqual(set(ab_.events), {199, 34})
        u = ti.put(self.g, 0, self.deletor_g1, "FL")
        self.assertTrue(self.frame(ab_, u).ctx.get("cancelled"))          # opponent's vanguard not deleted
        self.delete_opp_vg()
        top = self.g.p[0].deck[-1]
        f = self.frame(ab_, u)
        self.assertFalse(f.ctx.get("cancelled"), self.g.log_lines[-12:])
        self.assertEqual(self.g.zone_of(top), "circle", self.g.log_lines[-12:])

    def test_038_calls_then_soul_and_cc_only_for_a_deletor(self):
        ab_ = build("G-CB06/038#1")
        self.assertEqual(set(ab_.events), {199, 34})
        self.assertEqual([st["conditions"][0]["kind"] for st in ab_.st[2:4]], [45, 45])
        u = ti.put(self.g, 0, self.deletor_g1, "FL")
        self.delete_opp_vg()
        stack(self.g, 0, [self.deletor])                               # a Deletor on top
        f = self.frame(ab_, u)
        self.assertIn(self.g.zone_of(u), ("soul",), self.g.log_lines[-14:])

    def test_016_vanish_delete_cost_and_909(self):
        ab_ = build("G-CB06/016#2")
        self.assertEqual(ab_.events, (909,))
        self.assertEqual(ab_.st[0]["costs"][0]["cost"] & 0xFFFF, 35)
        me = ti.to(self.g, 0, self.deletor_g1, "drop")
        f = ip.Frame(ab_, 0, me, self.g.inst[me].cid, "auto")
        e = f.ab.st[0]["costs"][0]
        self.assertTrue(ip.cost_payable(self.g, f, e))
        ip.pay_entry(self.g, f, e, None)
        self.assertTrue(self.g.zone_of(me) == "bind" and self.g.inst[me].face_down)

    def test_008_reveal_call_rest_drop_and_opponent_binds(self):
        ab_ = build("G-CB06/008#1")
        self.assertEqual([e["action"] for e in ab_.st[1]["effects"]], [4, 27])
        self.assertEqual(ab_.st[3]["selects"][0]["chooser"], 1)
        for top_is_deletor in (True, False):
            self.setUp()
            vg = self.g.vg(0)
            opp_drop = list(self.g.p[1].deck[-3:])                         # three distinct cards
            for x in opp_drop:
                self.g.move(x, "drop")
            stack(self.g, 0, [self.deletor if top_is_deletor else ti.cid_of("BT01/011")])
            top = self.g.p[0].deck[-1]
            self.frame(ab_, vg)
            self.assertEqual(self.g.zone_of(top), "circle" if top_is_deletor else "drop", self.g.log_lines[-14:])
            bound = [u for u in opp_drop if self.g.zone_of(u) == "bind"]
            self.assertEqual(len(bound), 2, self.g.log_lines[-14:])
            self.assertTrue(all(self.g.inst[u].face_down for u in bound))

    def test_019_minus_1000_per_deletor_units_and_face_up_g(self):
        ab_ = build("G-CB06/019#1")
        self.assertEqual([(e["action"], e["amount2"], e["replace_value"]) for e in ab_.st[0]["effects"]],
                         [(180, -1000, DELETOR), (204, -1000, DELETOR)])
        ti.set_vg(self.g, 0, self.deletor)
        ti.put(self.g, 0, self.deletor_g1, "FL")
        ti.put(self.g, 0, ti.cid_of("BT01/011"), "FR")                   # not a Deletor
        gz = ti.to(self.g, 0, self.deletor, "gzone")
        self.g.inst[gz].face_down = False
        opp = ti.put(self.g, 1, ti.cid_of("BT01/011"), "FL")
        before = self.g.power(opp)
        f = ip.Frame(ab_, 0, self.g.vg(0), self.g.inst[self.g.vg(0)].cid, "auto")
        f.sel[0] = [opp]
        for e in ab_.st[0]["effects"]:
            ip.effect(self.g, f, e)
        self.assertEqual(self.g.power(opp), before - 3000, self.g.log_lines[-6:])   # VC + FL + face-up G

    def test_025_opponent_cannot_stride_until_their_turn_ends(self):
        ab_ = build("G-CB06/025#1")
        e = ab_.st[0]["effects"][0]
        self.assertEqual((e["action"], e["target"], e["duration"]), (311, 0x26000E, 4))
        f = ip.Frame(ab_, 0, self.g.vg(0), self.g.inst[self.g.vg(0)].cid, "auto")
        ip.effect(self.g, f, e)
        self.assertIsNotNone(self.g.pstatus(1, "no_stride"))
        self.assertIsNone(self.g.pstatus(0, "no_stride"))

    def test_020_both_call_and_grade_sum(self):
        ab_ = build("G-CB06/020#0")
        self.assertEqual(len(ab_.st), 5)
        self.assertEqual(ab_.st[4]["conditions"][0]["kind"], 98)
        u = ti.put(self.g, 0, self.deletor_g1, "FL")
        self.delete_opp_vg()
        ti.to(self.g, 0, ti.cid_of("BT01/011"), "damage")             # for the CB1
        stack(self.g, 0, [self.deletor])                               # grade 3
        stack(self.g, 1, [ti.cid_of("BT01/011")])
        mine, theirs = self.g.p[0].deck[-1], self.g.p[1].deck[-1]
        before = self.g.power(u)
        f = self.frame(ab_, u)
        self.assertEqual((self.g.zone_of(mine), self.g.zone_of(theirs)), ("circle", "circle"), self.g.log_lines[-16:])
        self.assertEqual(self.g.inst[theirs].owner, 1)
        self.assertEqual(self.g.power(u), before + 5000, self.g.log_lines[-16:])


if __name__ == "__main__":
    unittest.main()
