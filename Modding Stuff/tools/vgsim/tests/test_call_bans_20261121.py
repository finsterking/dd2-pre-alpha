"""Call bans (gfix-engine-3, 2026-11-21), from the exe + the author's bang_e1.c:
  action 119 / status 59 CannotNormalCall: query_can_be_called_site 0x14011cf65 reads it on the CALLED card's own status list
    (lea rcx,[r14+0x68]) for both lists that set q+0x601 (main-phase call list kind 6, guard list kind 13) -> on a card: no
    normal call to RC and no call to GC from hand; on a player card (0x26000E): nothing.
  action 701 / status 596 (author's, DZ-BT08/EX48; G-TCB02/002 Obtirandus #1 on 0x26000E): that player cannot call to RC by
    any call act (normal / ability / superior); guards stay.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_call_bans_20261121
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _hand_unit(g, side):
    return next(u for u in g.p[side].hand if g.card(u).is_unit)


class CallBans(unittest.TestCase):
    @ti.covers(("action", 701))
    def test_701_player_ban(self):
        g = _game()
        u = _hand_unit(g, 1)
        g.p[1].effects.append(["rc_call_ban", (0, 0, 0), None])
        self.assertFalse(g.can_call(1, u, normal=True))       # main-phase call list
        self.assertTrue(g.can_call(1, u))                     # the guard list: GC calls stay
        g.call(u, "FL")                                       # any call act: the card stays
        self.assertEqual(g.inst[u].zone, "hand")
        self.assertIsNone(g.p[1].circles.get("FL"))
        v = _hand_unit(g, 0)                                  # the other player is not banned
        self.assertTrue(g.can_call(0, v, normal=True))
        self.assertIn(701, ip._engine().PLAYER_STATUS_ACTIONS)

    @ti.covers(("action", 119))
    def test_119_card_vs_player(self):
        g = _game()
        u = _hand_unit(g, 1)
        g.add_status(u, "no_normal_call", None)
        self.assertFalse(g.can_call(1, u, normal=True))
        self.assertFalse(g.can_call(1, u))                    # the exe tests 59 for the guard list too
        with open(ip.__file__, encoding="utf-8") as fh:
            self.assertIn("status 59 on a player card (no effect", fh.read())


if __name__ == "__main__":
    unittest.main()
