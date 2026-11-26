"""G-BT01's G sentinels (011 / 013 / 016 / 018 / 021 #1): [discard a card] placed on GC from hand: your vanguard being attacked
cannot be hit; then, if a card named this is in your drop zone, one damage card face up. Needs vintage_g_bt01 in the cache
(VGSIM_EXTRA_MODS=vintage_g_bt01 while it is not installed).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_g_sentinels
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti

SENTINELS = (31111, 31113, 31116, 31118, 31121)


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if any(c not in ti.DB["cards"] for c in SENTINELS):
        raise unittest.SkipTest("vintage_g_bt01 not in the card cache")


def guard(cid, copy_in_drop):
    """Player 1's vanguard attacks player 0's; player 0 guards with the sentinel. Returns (game, face-down damage before)."""
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 1)
    pl = g.p[0]
    for _ in range(3):
        u = pl.deck[0]
        pl.deck.remove(u)
        pl.damage.append(u)
        g.inst[u].zone, g.inst[u].face_down = "damage", True
    s = ti.to(g, 0, cid, "hand")
    if copy_in_drop:                            # a second copy (ti.to would take the hand one back)
        u = g._new(cid, 0)
        pl.deck.insert(0, u)
        g.inst[u].zone = "deck"
        g.move(u, "drop")
    g.phase = "battle"
    g._do_attack(1, ("attack", "VC", "VC", False), None)
    g._run()
    g.apply(("guard", s))
    for _ in range(30):
        if not g.pending:
            break
        if g.pending[1] == "guard":
            g.apply(("done",))
        elif g.pending[1].startswith("ab_") or g.frames or g.standby:
            ti.settle(g)
        else:
            break
    return g, 3


class GSentinel(unittest.TestCase):
    def test_cannot_be_hit_and_counter_charge(self):
        for cid in SENTINELS:
            with self.subTest(cid=cid):
                g, before = guard(cid, True)
                self.assertTrue(any("cannot be hit" in x for x in g.log_lines))
                self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), before - 1)

    def test_no_copy_no_counter_charge(self):
        for cid in SENTINELS:
            with self.subTest(cid=cid):
                g, before = guard(cid, False)
                self.assertTrue(any("cannot be hit" in x for x in g.log_lines))
                self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), before)


if __name__ == "__main__":
    unittest.main()
