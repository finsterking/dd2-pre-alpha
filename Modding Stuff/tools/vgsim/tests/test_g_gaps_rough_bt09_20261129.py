"""g-gaps ROUGH rows (helper h-rough-b, 2026-11-30): forced tests of the G-BT09 rough rows
(bench_ggaps/rows/g_bt09_divine_dragon_caper_rough.py), built with rowlab and put on the REAL cards of the vintage_g_bt09 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-rough-b \
        --targets rows_h-rough-b -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rough_bt09_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_bt09_divine_dragon_caper", "vintage_g_bt09"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_bt09_rough", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rough_rows.py", BENCH / "rows" / f"{SET}_rough.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
BY, PROBES = {}, []


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-BT09/058" not in BY:
        raise unittest.SkipTest("vintage_g_bt09 not in the card cache (VGSIM_EXTRA_MODS)")


def tearDownModule():
    for p in PROBES:
        print("PROBE", p)


def _act(steps_set, note):
    """a plain VC ACT (helper row for the tests only), every field set from BT01/073#0"""
    return {"from": R.BASE, "set": {"kind": 3, "circle_count": 1, "circle": 1, "keyword": 0, "flags": 0, "triggers[0].join": 0,
                                   "triggers[0].event": 0, "steps": 1, "steps[0].conditions_count": 0, **steps_set}, "_note": note}


RETIRE_EFFECT = _act({"steps[0].costs_count": 0, "steps[0].selects_count": 1, "steps[0].selects[0].zone": 0x30001,
                      "steps[0].selects[0].number": 0x10001, "steps[0].selects[0].chooser": 256,
                      "steps[0].effects_count": 1, "steps[0].effects[0].target": 0x1b0000, "steps[0].effects[0].action": 20,
                      "steps[0].effects[0].amount": 0, "steps[0].effects[0].duration": 0}, "retire one of your RGs (effect)")
RETIRE_COST = _act({"steps[0].costs_count": 1, "steps[0].costs[0].zone": 0x30001, "steps[0].costs[0].cost": 0x10007,
                    "steps[0].selects_count": 0, "steps[0].effects_count": 1, "steps[0].effects[0].target": 0x210000,
                    "steps[0].effects[0].action": 1, "steps[0].effects[0].amount": 1000, "steps[0].effects[0].duration": 1},
                   "[retire one of your RGs] this unit +1000")
RETIRE_OPP = _act({"steps[0].costs_count": 0, "steps[0].selects_count": 1, "steps[0].selects[0].zone": 0x3000e,
                   "steps[0].selects[0].number": 0x10001, "steps[0].selects[0].chooser": 256,
                   "steps[0].effects_count": 1, "steps[0].effects[0].target": 0x1b0000, "steps[0].effects[0].action": 20,
                   "steps[0].effects[0].amount": 0, "steps[0].effects[0].duration": 0}, "retire one of the opponent's RGs")


def plain(c):
    return c.is_unit and c.type != cdb.T_G and not c.trigger_kind and not any(a.kind == 3 for a in c.abilities)


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def new(g, i, c, zone, pos=None):
    u = g._new(c, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone != "deck":
        g.move(u, zone, pos) if pos else g.move(u, zone)
    return u


def pick_uid(target):
    def p(g, kind, moves):
        return next((m for m in moves if (m[0] == "pick" and m[1] == target) or (m[0] == "cost" and m[1] == (target,))), None)
    return p


class Weitgore(unittest.TestCase):
    """G-BT09/058 #0: your OTHER rear-guard retired by an effect or cost -> +3000 (Raging vanguard)"""

    def _board(self, raging=True):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        g.log_lines = []
        for i in (0, 1):
            for pos in RCS:
                if g.p[i].circles[pos] is not None:
                    g.move(g.p[i].circles[pos], "drop")
        vc = find(lambda c: plain(c) and c.grade == 3 and ("Raging" in c.name) == raging)
        new(g, 0, vc.id, "deck")
        ti.set_vg(g, 0, vc.id)
        w = new(g, 0, BY["G-BT09/058"].id, "circle", "FL")
        mate = new(g, 0, find(plain).id, "circle", "FR")
        return g, w, mate, vc.id

    def _act(self, g, i, row, cid_, target):
        with rowlab.rows(ti.DB, cid_, [row], keep=True) as abs_:
            idx = len(abs_) - 1
            g._cc = None
            g.pending = None
            ti.main_of(g, i)
            g._run()
            ms = [m for m in g.legal_moves() if m[0] == "act" and m[-1] == idx]
            self.assertTrue(ms, "the helper ACT is offered")
            g.apply(ms[0])
            ti.settle(g, pick_uid(target))
            ti.main_of(g, 0)

    def _with(self, spec):
        return rowlab.rows(ti.DB, BY["G-BT09/058"].id, [spec], keep=False)

    def test_effect_and_cost_retire(self):
        for row, label in ((RETIRE_EFFECT, "effect"), (RETIRE_COST, "cost")):
            with self.subTest(by=label):
                g, w, mate, vcid = self._board()
                p0 = g.power(w)
                with self._with(R.ROWS["G-BT09/058"][0]):
                    self._act(g, 0, row, vcid, mate)
                    ti.settle(g)
                self.assertEqual(g.zone_of(mate), "drop", f"retired by {label}")
                self.assertEqual(g.power(w), p0 + 3000, f"+3000 once ({label})")

    def test_no_raging(self):
        g, w, mate, vcid = self._board(raging=False)
        p0 = g.power(w)
        with self._with(R.ROWS["G-BT09/058"][0]):
            self._act(g, 0, RETIRE_EFFECT, vcid, mate)
            ti.settle(g)
        self.assertEqual(g.zone_of(mate), "drop")
        self.assertEqual(g.power(w), p0, "no Raging vanguard: nothing")

    def test_call_over_and_itself(self):
        g, w, mate, vcid = self._board()
        p0 = g.power(w)
        with self._with(R.ROWS["G-BT09/058"][0]):
            h = new(g, 0, find(plain).id, "hand")
            g.call(h, "FR")                                     # a call over: a rule retire
            ti.settle(g)
            self.assertEqual(g.zone_of(mate), "drop")
            self.assertEqual(g.power(w), p0, "a call-over retire: nothing")
        PROBES.append(f"Weitgore new row: call-over gives +{g.power(w) - p0}")
        g, w, mate, vcid = self._board()
        with self._with(R.ROWS["G-BT09/058"][0]):
            self._act(g, 0, RETIRE_EFFECT, vcid, w)
            ti.settle(g)
        self.assertEqual(g.zone_of(w), "drop", "Weitgore itself retired: no 'other' trigger (it is gone anyway)")

    def test_opponent_effect_counts(self):
        """the remaining gap (_close): your opponent's card effect retiring your rear-guard also counts"""
        g, w, mate, vcid = self._board()
        p0 = g.power(w)
        opp_vc = g.p[1].circles["VC"]
        with self._with(R.ROWS["G-BT09/058"][0]):
            self._act(g, 1, RETIRE_OPP, g.inst[opp_vc].cid, mate)
            ti.settle(g)
        PROBES.append(f"Weitgore, retire by the OPPONENT's effect: mate {g.zone_of(mate)}, power +{g.power(w) - p0}")


if __name__ == "__main__":
    unittest.main()
