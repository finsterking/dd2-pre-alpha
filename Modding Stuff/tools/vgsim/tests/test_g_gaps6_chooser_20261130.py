"""g-gaps-6 2026-11-30: "your opponent chooses one of his or her rear-guards" Super rows with chooser 1 + zone low 0xE chose from
the ability OWNER's side (chooser 1 flips the query to the opponent, low 0xE flips it back; retail D-BT06/045 0x11000e = your
Prison). Fix = retail's chooser 1 + low 0x18. On the REAL cards (each row rebuilt from its set's hand_encodings):
G-CB06/007 Chaos Breaker Crisis (lock), G-TD15/013 Cluster Mine (each fighter locks one of their own).

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps6_chooser_20261130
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
from vgsim import interp as ip                   # noqa: E402
from vgsim.engine import RCS                     # noqa: E402
from vgsim.tests import rowlab                   # noqa: E402
from vgsim.tests import test_interp as ti        # noqa: E402

BY = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code: c for c in ti.DB["cards"].values()})
    if not all(k in BY for k in ("G-CB06/007", "G-TD15/013")):
        raise unittest.SkipTest("G sets not in the card cache (VGSIM_EXTRA_MODS)")


def rebuilt(code, i, zone):
    """the card's built row i with the select zone swapped (the hand_encodings fix) -> cdb.Ability"""
    a = next(x for x in BY[code].abilities if x.index == i)
    st = [dict(s, selects=[dict(x) for x in s["selects"]]) for s in a.st]
    for s in st:
        for x in s["selects"]:
            if x.get("chooser", 0) & 0xFF == ip.CHOOSE_OPP and x["zone"] & 0xFFFF == 0xE:
                x["zone"] = zone
    import copy
    b = copy.copy(a)
    b.st = st
    return b


def board():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "deck_bottom")
        for pos in ("FL", "FR"):
            u = next(x for x in g.p[i].deck if g.card(x).is_unit and g.card(x).grade in (1, 2))
            g.move(u, "circle", pos)
    ti.damage(g, 0, 3)
    for u in g.p[0].damage:
        g.inst[u].face_down = False
    return g


def run_frame(g, code, ab, holder):
    f = ip.Frame(ab, 0, holder, BY[code].id, "auto")
    g.frames.append(f)
    ti.settle(g)


def locked(g, i):
    return [u for u in g.p[i].circles.values() if u is not None and g.inst[u].locked]


class Chooser(unittest.TestCase):
    def _lock_one(self, code, i, zone):
        g = board()
        h = g.vg(0)
        run_frame(g, code, rebuilt(code, i, zone), h)
        return g

    def test_cb06_007_locks_the_opponents_rear_guard(self):
        for code, i in (("G-CB06/007", 0),):        # 026 / 039 / BT14/013 / CMB01 / CHB02 hidden: the same swap (data only)
            g = self._lock_one(code, i, 0x30018)
            self.assertEqual(len(locked(g, 1)), 1, code + "\n" + "\n".join(map(str, g.log_lines[-10:])))
            self.assertEqual(locked(g, 0), [], code)

    def test_cb06_007_old_zone_locked_your_own(self):
        g = self._lock_one("G-CB06/007", 0, 0x3000E)
        self.assertEqual(len(locked(g, 0)), 1, "0.1.x: the opponent's choice came from YOUR rear-guards")

    def test_td15_013_each_fighter_locks_one_of_theirs(self):
        g = self._lock_one("G-TD15/013", 0, 0x30018)
        self.assertEqual((len(locked(g, 0)), len(locked(g, 1))), (1, 1), "\n".join(map(str, g.log_lines[-10:])))


if __name__ == "__main__":
    unittest.main()
