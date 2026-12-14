"""Event 302 = "a unit dominated by you attacks" (retail D-SS09/002#1; exe dispatcher case 0x1402d65f9 needs card +0x320 bit
12, the bit dominate_act_update reads). Until 2026-11-27 vgsim fired 302 on every normal attack and never on a dominated
attack (c3-builder-b; G-TD13 / G-BT11 / G-BT12 rows on 302).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_dominated_302_20261127
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _board():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    plain = [c.id for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and not c.abilities]
    g3 = next(c for c in plain if ti.DB["cards"][c].grade == 3)
    g1 = [c for c in plain if ti.DB["cards"][c].grade == 1]
    ti.set_vg(g, 0, g3)
    ti.set_vg(g, 1, g3)
    return g, g1


def _record_302(g):
    seen = []
    old = g.fire

    def fire(ev, *a, **k):
        if ev == 302:
            seen.append(k.get("player"))
        return old(ev, *a, **k)
    g.fire = fire
    return seen


class Event302(unittest.TestCase):
    def test_normal_attack_does_not_fire(self):
        g, g1 = _board()
        ti.put(g, 0, g1[0], "FL")
        seen = _record_302(g)
        g.phase, g.pending = "battle", (0, "attack", None)
        mv = [m for m in g.legal_moves() if m[0] == "attack" and m[1] == "FL"]
        g.apply(mv[0])
        ti.settle(g)
        self.assertEqual(seen, [])

    def test_dominated_attack_fires_to_the_dominating_player(self):
        g, g1 = _board()
        ti.put(g, 1, g1[0], "FL")
        u = ti.put(g, 1, g1[1], "FR")
        seen = _record_302(g)
        g.dominated_attack(u, 0)
        self.assertEqual(seen, [0])

    def test_retail_dss09_002_still_fires(self):
        """retail D-SS09/002#1 (event 302, [CB1] the attacking unit +10000 until end of that battle): resolves on a dominated
        attack, not on its owner's normal attack. Judged by the CB paid: vgsim's dominated battle is over before its
        triggers resolve (shortcut in dominated_attack), so the battle-long +10000 is not visible after it."""
        dss = next(c.id for c in ti.DB["cards"].values() if c.code == "D-SS09/002")
        for dominated in (True, False):
            g, g1 = _board()
            ti.put(g, 0, dss, "BL")
            ti.damage(g, 0, 2)
            dmg = g.p[0].damage
            cb0 = sum(g.inst[d].face_down for d in dmg)
            if dominated:
                ti.put(g, 1, g1[0], "FL")
                g.dominated_attack(ti.put(g, 1, g1[1], "FR"), 0)
            else:
                ti.put(g, 0, g1[2], "FL")
                g.phase, g.pending = "battle", (0, "attack", None)
                g.apply([m for m in g.legal_moves() if m[0] == "attack" and m[1] == "FL"][0])
            ti.settle(g)
            g._cc = None
            self.assertEqual(sum(g.inst[d].face_down for d in dmg) - cb0, 1 if dominated else 0, f"dominated={dominated}")


if __name__ == "__main__":
    unittest.main()
