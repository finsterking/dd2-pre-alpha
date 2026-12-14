"""g-gaps ROUGH rows (helper h-rough-b, 2026-11-30): forced tests of the G-FC03 rough rows
(bench_ggaps/rows/g_fc03_g_fighters_collection_2016_rough.py), built with rowlab and put on the REAL cards of the vintage_g_fc03 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-rough-b \
        --targets rows_h-rough-b -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rough_fc03_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_fc03_g_fighters_collection_2016", "vintage_g_fc03"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_fc03_rough", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rough_rows.py", BENCH / "rows" / f"{SET}_rough.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
BY, PROBES = {}, []


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-FC03/007" not in BY:
        raise unittest.SkipTest("vintage_g_fc03 not in the card cache (VGSIM_EXTRA_MODS)")


def tearDownModule():
    for p in PROBES:
        print("PROBE", p)



def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def new(g, i, c, zone, pos=None):
    u = g._new(c, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone != "deck":
        g.move(u, zone, pos) if pos else g.move(u, zone)
    return u


def gz(g, i, c, face_down):
    u = g._new(c, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", face_down
    return u


def built():
    a = json.loads(next((ROOT / "sets" / SET / "cards").glob("*/*_007_*.json")).read_text(encoding="utf-8"))["abilities"][1]
    return {k: v for k, v in a.items() if k in ("from", "set", "clear")}


class Maread(unittest.TestCase):
    """G-FC03/007 #1: critical + the sum of the original criticals of the units called (= one per called normal unit)"""

    def _run(self, row, face_up):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        g.log_lines = []
        for pos in RCS:
            if g.p[0].circles[pos] is not None:
                g.move(g.p[0].circles[pos], "drop")
        for u in list(g.p[0].drop):
            g.move(u, "deck")
        m = BY["G-FC03/007"].id
        z = gz(g, 0, m, True)
        for _ in range(face_up):
            gz(g, 0, m, False)
        gz(g, 0, m, True)                                        # the cost's face-down card (turned face up: N = face_up + 1)
        ti.damage(g, 0, 2)
        g1 = find(lambda c: c.is_unit and c.type != cdb.T_G and not c.trigger_kind and c.grade == 1
                  and not any(a.kind in (1, 2) for a in c.abilities))
        called0 = [new(g, 0, g1.id, "drop") for _ in range(5)]  # five grade-1 normal units (the grade sum caps at four)
        old = BY["G-FC03/007"].abilities
        ab = list(old)
        ab[1] = rowlab.build(row, m, 1)[1]
        BY["G-FC03/007"].abilities = ab
        E._EVMAP.pop(m, None)
        try:
            g.stride(0, z)
            ti.settle(g)
            ti.main_of(g, 0)
            g._run()
            c0 = g.crit(z)
            ms = [mv for mv in g.legal_moves() if mv[0] == "act" and mv[1] == z and mv[-1] == 1]
            self.assertTrue(ms, "the ACT is offered")
            g.apply(ms[0])
            ti.settle(g)
            called = [u for u in called0 if g.zone_of(u) == "circle"]
            return g, z, c0, called
        finally:
            BY["G-FC03/007"].abilities = old
            E._EVMAP.pop(m, None)

    def test_built_row_caps_at_three(self):
        g, z, c0, called = self._run(built(), 3)
        PROBES.append(f"G-FC03/007#1 as built, 4 face-up Maread: called {len(called)}, critical +{g.crit(z) - c0}")

    def test_exact(self):
        for face_up, want in ((3, 4), (1, 2), (0, 1)):
            with self.subTest(face_up=face_up + 1):
                g, z, c0, called = self._run(R.ROWS["G-FC03/007"][1], face_up)
                self.assertEqual(len(called), want, "up to N (face-up Maread) normal units called, grade sum <= 4")
                self.assertEqual(g.crit(z) - c0, len(called), "critical +1 per called unit (every unit's original critical is 1)")


if __name__ == "__main__":
    unittest.main()
