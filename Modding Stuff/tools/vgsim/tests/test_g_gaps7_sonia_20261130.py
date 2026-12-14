"""g-gaps-7 2026-11-30: forced tests of G-CB07/040 #1 Chouchou, Sonia (sets/g_cb07_divas_festa/_data/g_gaps7_rows.py) on the real
card: with "Chouchou Debut Stage, Tirua" on VC, a Stride with no grade-3 discard in hand may put a Sonia from RC or hand into the
drop zone instead (P2: 1972 CONT + the hidden one-entry cost row).

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps7_sonia_20261130
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SET = "g_cb07_divas_festa"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_cb07"]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_g_gaps_p2_rows_20261130 import board, fresh, g_unit, log, stride   # noqa: E402

_spec = importlib.util.spec_from_file_location("g7_cb07", ROOT / "sets" / SET / "_data" / "g_gaps7_rows.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
FLAGGED = {}


def merged(spec):
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    return {**spec, "set": {**FLAGGED[key], **spec.get("set", {})}}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if not all(k in BY for k in ("G-CB07/040", "G-TD14/003")):
        raise unittest.SkipTest("G-CB07 / G-TD14 not in the card cache (VGSIM_EXTRA_MODS)")
    FLAGGED.update(json.loads((ROOT / "sets" / SET / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


class lab:
    def __init__(self):
        self.c = BY["G-CB07/040"]
        self.items = {1: R.ROWS["G-CB07/040"][1], 2: R.HIDDEN["G-CB07/040"][2]}

    def __enter__(self):
        self.old = self.c.abilities
        ab = list(self.old)
        for i, s in sorted(self.items.items()):
            while len(ab) <= i:
                ab.append(rowlab.build(TEXT, self.c.id, len(ab))[1])
            ab[i] = rowlab.build(merged(s), self.c.id, i)[1]
        self.c.abilities = ab
        E._EVMAP.pop(self.c.id, None)
        return self

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


class Sonia(unittest.TestCase):
    def _run(self, where, vg="G-TD14/003"):
        gu = g_unit(lambda c: True)
        g, z, low = board(gu)
        with lab():
            ti.set_vg(g, 0, BY[vg].id)
            s = fresh(g, BY["G-CB07/040"].id, "hand")
            if where == "RC":
                g.move(s, "circle", "BL")
            g._cc = None
            offered = bool(g.cont_player(0).get("alt_stride"))
            stride(g, z)
            return g, z, s, offered

    def test_from_hand(self):
        g, z, s, offered = self._run("hand")
        self.assertTrue(offered)
        self.assertEqual(g.vg(0), z, log(g))
        self.assertEqual(g.zone_of(s), "drop", "Sonia paid from the hand")

    def test_from_rc(self):
        g, z, s, offered = self._run("RC")
        self.assertTrue(offered)
        self.assertEqual(g.vg(0), z, log(g))
        self.assertEqual(g.zone_of(s), "drop", "Sonia paid from the RC")

    def test_other_vanguard(self):
        g, z, s, offered = self._run("hand", vg="G-CB07/002")
        self.assertFalse(offered, "vanguard is not Chouchou Debut Stage, Tirua: no offer")
        self.assertNotEqual(g.vg(0), z, log(g))


if __name__ == "__main__":
    unittest.main()
