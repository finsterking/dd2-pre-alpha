"""g-gaps-6 2026-11-30: G-BT08/005 (+ S03) Prehistoric Regalia, Urth #1 must GIVE this unit "{ACT}(VC):[SB6] +10000 / crit +1
until end of turn" until end of turn. 0.1.x kept the Super's action 25 (= our delayed end-of-battle row) and a kind-0 hidden row.
Fix (sets/g_bt08_absolute_judgment/_data/hand_encodings.py, end): action 363 (retail 'gets an ACT') amount 2 duration 1.
On the REAL card: a Regalia vanguard, Urth stridden (Regalia heart), CB1 + a face-down Urth turned face up, 2 face-up Regalia
in the G zone -> the ACT is offered, SB6 pays, +10000 / crit +1.

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps6_urth_20261130
"""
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
from vgsim import engine as E                    # noqa: E402
from vgsim.tests import rowlab                   # noqa: E402
from vgsim.tests import test_interp as ti        # noqa: E402

ROW1_SET = {"steps[0].costs[1].filter_value": 22675, "steps[0].conditions[0].kind": 5, "steps[0].conditions[0].zone": "0x360006"}
FIX1 = {"from": "super:14294#1", "set": {**ROW1_SET, "steps[1].effects[0].action": 363, "steps[1].effects[0].target": "0x210000",
                                         "steps[1].effects[0].amount": 2, "steps[1].effects[0].duration": 1}}
FIX2 = {"from": "super:14294#2"}                      # kept kind 0: 363 makes it an ACT
OLD1, OLD2 = {"from": "super:14294#1", "set": ROW1_SET}, {"from": "super:14294#2"}
BY = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code: c for c in ti.DB["cards"].values()})
    if "G-BT08/005" not in BY:
        raise unittest.SkipTest("G-BT08 not in the card cache (VGSIM_EXTRA_MODS)")


class urth:
    """rows 1 / 2 of the real Urth replaced by built specs"""

    def __init__(self, r1, r2):
        self.c, self.specs = BY["G-BT08/005"], (r1, r2)

    def __enter__(self):
        self.old = self.c.abilities
        self.c.abilities = [self.old[0]] + [rowlab.build(s, self.c.id, i + 1)[1] for i, s in enumerate(self.specs)]
        E._EVMAP.pop(self.c.id, None)
        return self.c

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def fresh(g, cid, zone, face_down=None):
    u = g._new(cid, 0)
    if zone == "gzone":
        g.p[0].gzone.append(u)
        g.inst[u].zone, g.inst[u].face_down = "gzone", bool(face_down)
        return u
    g.p[0].deck.insert(0, u)
    g.inst[u].zone = "deck"
    g.move(u, zone)
    return u


def strided(r1, r2):
    """(game, Urth uid on VC) after the Stride and its 'placed on VC' AUTO resolved (the player pays)"""
    cards = ti.DB["cards"].values()
    regalia_g3 = next(c for c in sorted(cards, key=lambda c: c.id)
                      if c.type == cdb.T_UNIT and c.grade == 3 and "Regalia" in c.name and c.code.startswith("G-"))
    regalia_g = next(c for c in sorted(cards, key=lambda c: c.id)
                     if c.type == cdb.T_G and "Regalia" in c.name and c.id != BY["G-BT08/005"].id)
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    ti.set_vg(g, 0, regalia_g3.id)
    for u in list(g.p[0].hand):
        g.move(u, "deck_bottom")
    fresh(g, regalia_g3.id, "hand")                       # the Stride cost (grade 3)
    z = fresh(g, BY["G-BT08/005"].id, "gzone", face_down=True)
    fresh(g, BY["G-BT08/005"].id, "gzone", face_down=True)     # the cost's face-down Urth
    fresh(g, regalia_g.id, "gzone", face_down=False)          # + it = 2 face-up Regalia
    while len(g.p[0].soul) < 8:
        g.move(g.p[0].deck[0], "soul")
    ti.damage(g, 0, 3)
    for u in g.p[0].damage:
        g.inst[u].face_down = False
    g._cc = None
    g._do_stride(0, ("stride", z), None)
    ti.settle(g)
    return g, z


def log(g, n=25):
    return "\n" + "\n".join(map(str, g.log_lines[-n:]))


class Urth(unittest.TestCase):
    def test_fixed_gives_the_act(self):
        with urth(FIX1, FIX2) as c:
            g, z = strided(FIX1, FIX2)
            self.assertEqual(g.vg(0), z, log(g))
            g.pending = None
            g._run()
            acts = [m for m in g.legal_moves() if m[0] == "act" and m[1] == z and m[3] == 2]
            self.assertTrue(acts, "the granted ACT (row 2) is offered" + log(g))
            p0, c0, s0 = g.power(z), g.crit(z), len(g.p[0].soul)
            g.apply(acts[0])
            ti.settle(g)
            self.assertEqual(g.power(z) - p0, 10000, log(g))
            self.assertEqual(g.crit(z) - c0, 1)
            self.assertEqual(s0 - len(g.p[0].soul), 6, "Soul Blast 6")
            self.assertTrue(c)

    def test_old_rows_give_nothing(self):
        with urth(OLD1, OLD2):
            g, z = strided(OLD1, OLD2)
            g.pending = None
            g._run()
            self.assertFalse([m for m in g.legal_moves() if m[0] == "act" and m[1] == z and m[3] == 2], log(g))


if __name__ == "__main__":
    unittest.main()
