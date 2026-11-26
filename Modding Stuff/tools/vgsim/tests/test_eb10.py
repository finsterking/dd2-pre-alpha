"""EB10 Divas Duet (mod vintage_eb10, 2026-11-09): the "returned to your hand from RC" rows.

    cd "Modding Stuff/tools"
    VGSIM_EXTRA_MODS=vintage_eb10 python -E -X utf8 -m unittest vgsim.tests.test_eb10
"""
import unittest

from vgsim import carddb as cdb
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, damage, game, main_of, put, set_vg, settle, to

_BY_CODE = {}


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def cid(code):
    if not _BY_CODE:
        for c in ti.DB["cards"].values():
            _BY_CODE.setdefault(c.code, c.id)
    if code not in _BY_CODE:
        raise unittest.SkipTest(f"{code} is not in the card cache (VGSIM_EXTRA_MODS=vintage_eb10)")
    return _BY_CODE[code]


def face_down(g, i):
    return sum(1 for u in g.p[i].damage if g.inst[u].face_down)


def board(thames_in_hand):
    g = game(V)
    main_of(g, 0)
    set_vg(g, 0, cid("EB10/001B"))                  # Duo Stage Storm, Iori: a vanguard with "Duo"
    damage(g, 0, 4)
    g.inst[g.p[0].damage[0]].face_down = True       # one face down card to turn face up
    rg = put(g, 0, cid("EB10/013B"), "FL")          # Duo Blue Marine Chateau, Thames
    for code in ("EB10/013W", "EB10/013B")[:thames_in_hand]:   # the W print has the same name
        u = g._new(cid(code), 0)                    # a new copy (test_interp.to reuses a card already taken)
        g.p[0].hand.append(u)
        g.inst[u].zone = "hand"
    return g, rg


class Thames(unittest.TestCase):
    def test_three_named_in_hand_turn_a_damage_card_face_up(self):
        g, rg = board(2)
        hand = len(g.p[0].hand)
        g.move(rg, "hand")                          # event 288
        settle(g)
        self.assertEqual(len(g.p[0].hand), hand + 2)           # Thames back + the draw
        self.assertEqual(face_down(g, 0), 1)                   # CB1 turned one down, three Thames turned one up

    def test_fewer_than_three_only_draw(self):
        g, rg = board(0)
        g.move(rg, "hand")
        settle(g)
        self.assertEqual(face_down(g, 0), 2)                   # the counter blast only


class Avon(unittest.TestCase):
    def test_other_bermuda_returned_by_any_effect(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("EB10/001B"))
        avon = put(g, 0, cid("EB10/020B"), "FR")              # PR♥ISM-Duo, Avon (RC, event 124)
        other = put(g, 0, cid("EB10/010B"), "FL")
        before = g.power(avon)
        g.move(other, "hand")                                  # no effect source on VC: event 162 would not fire
        settle(g)
        self.assertEqual(g.power(avon), before + 3000)


class Meer(unittest.TestCase):
    def test_ridden_by_bermuda_gives_10000_and_the_attack_ability(self):
        g = game(V)
        set_vg(g, 0, cid("EB10/003B"))                         # Duo True Sister, Meer
        damage(g, 0, 4)                                        # Limit Break 4
        iori = to(g, 0, cid("EB10/001B"), "hand")
        g.turn, g.tp, g.pending, g.phase = 7, 0, None, "ride"
        g._run()
        g.apply(("ride", iori))
        settle(g)
        self.assertEqual(g.power(g.vg(0), battle_bonus=False), 11000 + 10000)


class Darling(unittest.TestCase):
    def test_returns_every_rear_guard_with_the_chosen_name(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("EB10/001B"))
        darling = put(g, 0, cid("EB10/027B"), "BC")
        a = put(g, 0, cid("EB10/005B"), "FL")
        b = g._new(cid("EB10/005W"), 0)                        # the same name, W print
        g.move(b, "circle", "FR")
        other = put(g, 0, cid("EB10/010B"), "BL")
        g._run()
        g.apply(("act", darling, g.inst[darling].cid, 1))
        settle(g, lambda g, kind, moves: next((m for m in moves if m[0] == "pick" and a in m), None))
        self.assertEqual((g.inst[a].zone, g.inst[b].zone, g.inst[other].zone), ("hand", "hand", "circle"))


if __name__ == "__main__":
    unittest.main()
