"""g-gaps-6 2026-11-30: "at the end of that turn" rows that kept the Super's action 25 (= OUR end-of-BATTLE delayed row):
G-BT14/077 Bakuren #0 (the opponent's card bound face down comes back to hand) and G-BT14/081 Burai #1 (retire the called
unit). Fix: action 65. On the REAL Bakuren: the bound card stays bound until the end phase, then goes to the hand.

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps6_end_of_turn_20261130
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # "Modding Stuff"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / "g_bt14_divine_dragon_apocrypha" / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_bt14"]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb                  # noqa: E402
from vgsim.tests import rowlab                   # noqa: E402
from vgsim.tests import test_interp as ti        # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "g_bt14_rows", ROOT / "sets" / "g_bt14_divine_dragon_apocrypha" / "_data" / "g_gaps_rows.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

GB1 = {"steps[0].conditions[0].kind": 7, "steps[0].conditions[0].zone": "0x470002"}
FIX = {"from": "super:17596#0", "set": {**GB1, "steps[0].effects[1].action": 65, "steps[0].effects[1].target": "0x210000",
                                        "steps[0].selects[0].zone": "0x40018"}}
OLD = {"from": "super:17596#0", "set": {**GB1, "steps[0].selects[0].zone": "0x40018"}}   # 0.1.6 timing (side fixed)
HIDDEN = {"from": "super:17596#1", "set": {"steps[0].effects[0].target": "0x4b000e"}}
BY = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code: c for c in ti.DB["cards"].values()})
    if "G-BT14/077" not in BY:
        raise unittest.SkipTest("G-BT14 not in the card cache (VGSIM_EXTRA_MODS)")


def bakuren(row):
    """player 0 calls Bakuren from hand (GB1), the opponent binds a hand card; returns (game, that card)"""
    c = BY["G-BT14/077"]
    with rowlab.rows(ti.DB, c.id, [row, HIDDEN], keep=False):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        g.log_lines = []
        gu = next(x for x in sorted(ti.DB["cards"].values(), key=lambda x: x.id) if x.type == cdb.T_G)
        z = g._new(gu.id, 0)
        g.p[0].gzone.append(z)
        g.inst[z].zone, g.inst[z].face_down = "gzone", False
        for u in list(g.p[1].bind):
            g.move(u, "drop")
        for pos in ("FL",):
            u = g.p[0].circles[pos]
            if u is not None:
                g.move(u, "deck_bottom")
        x = g._new(c.id, 0)
        g.p[0].deck.insert(0, x)
        g.inst[x].zone = "deck"
        g.move(x, "hand")
        g.move(x, "circle", "FL")
        g.fire(19, x)
        ti.settle(g)
        bound = list(g.p[1].bind)
        dl = [d["when"] for d in g.delayed]
        if bound:
            g._phase_end()
            ti.settle(g)
        return g, bound, dl


def log(g, n=20):
    return "\n" + "\n".join(map(str, g.log_lines[-n:]))


class EndOfTurn(unittest.TestCase):
    def test_077_back_to_hand_at_end_of_turn(self):
        g, bound, dl = bakuren(FIX)
        self.assertEqual(len(bound), 1, "the opponent bound one hand card" + log(g))
        self.assertEqual(dl, ["turn"], "scheduled for the end of the turn")
        self.assertIn(bound[0], g.p[1].hand, "back in hand at the end phase" + log(g))

    def test_077_old_row_waits_for_a_battle(self):
        g, bound, dl = bakuren(OLD)
        self.assertEqual(dl, ["battle"])
        self.assertIn(bound[0], g.p[1].bind, "0.1.6: still bound after the end phase")

    def test_081_burai_row_is_end_of_turn(self):
        _, ab = rowlab.build(R.BURAI, BY["G-BT14/081"].id, 1)
        acts = [e["action"] for st in ab.st for e in st["effects"]]
        self.assertIn(65, acts)
        self.assertNotIn(25, acts)


if __name__ == "__main__":
    unittest.main()
