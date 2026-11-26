"""G-BT02 in-game bugs (user, 2026-11-18) as tests: vgsim must show what the game does with whichever rows the pool has.

Phoeniciax G-BT02/033 #1 "choose up to two of your rear-guards ... at the end of turn, retire those units": the Super mod row
scheduled the retire on the G unit itself as "this card" (action 65 on 0x23) and in game nothing was retired; the fixed spec
gives each chosen rear-guard an end-of-turn "retire this unit" row (action 88, Chatnoir BT13/020 shape).

    cd "Modding Stuff/tools"
    VGSIM_POOL=author python -E -X utf8 -m unittest vgsim.tests.test_g_bt02_fixes
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti

PHOENICIAX = 31333
BIGBELLY = 31308


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    if PHOENICIAX not in ti.DB["cards"]:
        raise unittest.SkipTest("G-BT02 not in this pool")


def pick_cards(g, kind, moves):
    return next((m for m in moves if m[0] == "select" and len(m) > 1), None) or (("yes",) if ("yes",) in moves else None)


class Phoeniciax(unittest.TestCase):
    def test_end_of_turn_retire_matches_the_game(self):
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        rgs = [ti.put(g, 0, g.inst[g.p[0].deck[-k]].cid, pos) for k, pos in ((1, "FL"), (2, "FR"))]
        gu = g._new(PHOENICIAX, 0)
        g.p[0].gzone.append(gu)
        g.inst[gu].zone, g.inst[gu].face_down = "gzone", True
        g.stride(0, gu)
        ab = next(a for a in g.card(gu).abilities if a.index == 1)
        g.frames.append(ip.Frame(ab, 0, gu, PHOENICIAX, "auto", {}))
        ti.settle(g, pick_cards)
        while g.turn == 5 and not g.over:                # play the turn out
            ms = g.legal_moves()
            g.apply(next((m for m in (("end",), ("pass",), ("done",)) if m in ms), ms[0]))
        held_on_g = any(e["action"] == 65 and e["target"] >> 16 == 0x23 for e in ab.st[0]["effects"])
        where = [g.zone_of(u) for u in rgs]
        if held_on_g:                                    # the installed Super row: the game retired nothing
            self.assertEqual(where, ["circle", "circle"])
        else:                                            # the fixed row: both chosen rear-guards are retired
            self.assertEqual(where, ["drop", "drop"])


class Bigbelly(unittest.TestCase):
    """G-BT02/008 #1 gives "{AUTO}{RC}: When an attack by a unit in the same column as this unit hits a vanguard, if the
    attacking unit's power is 20000 or greater, draw a card" (hidden row #3). In game (user 2026-11-18) the installed
    Super row drew for a rear-guard on the LEFT circle when the vanguard's attack hit: the game ignores the column low of
    the attacker zone 0x20000b. The fixed row asks for a unit in this unit's column that is the attacker or its booster."""

    def draws(self, pos):
        g = ti.game(ti.V)
        from vgsim.tests.test_rules import to_battle
        u = ti.put(g, 0, g.inst[g.p[0].deck[-1]].cid, pos)
        to_battle(g, 0, turn=5)
        g.inst[u].granted.append([BIGBELLY, 3, g.turn])
        g.add_mod(g.vg(0), "power", 30000, g.turn)          # the attacking unit's power 20000 or greater
        n, orig = [0], g.draw

        def draw(i, k=1):
            if any(f.cid == BIGBELLY for f in g.frames):
                n[0] += k
            return orig(i, k)
        g.draw = draw
        g.apply(("attack", "VC", "VC", False))
        while g.pending and g.battle is not None:
            kind = g.pending[1]
            if kind == "guard":
                g.apply(("done",))
            elif kind.startswith("ab_") or kind == "auto_order":
                ti.settle(g, pick_cards)
            else:
                g.apply(g.legal_moves()[0])
        ti.settle(g, pick_cards)
        return n[0]

    def test_column(self):
        row = next(a for a in ti.DB["cards"][BIGBELLY].abilities if a.index == 3)
        attacker_zone = any(c.get("kind") == 5 and c.get("zone", 0) >> 16 == 0x20 for c in row.st[0]["conditions"])
        self.assertEqual(self.draws("BC"), 1)                 # the vanguard's column: draw either way
        self.assertEqual(self.draws("FL"), 1 if attacker_zone else 0)   # installed row: draws (the bug); fixed: none


class ColumnNegative(unittest.TestCase):
    """scenario.negatives check 5 (2026-11-18): a unit in another column attacks -> the column row must not resolve. It
    passes on the fixed row and catches the installed-before row (the attacker zone 0x20000b, whose column the game ignores)."""

    def check(self):
        from vgsim import scenario as sc
        card = ti.DB["cards"][BIGBELLY]
        hit = next((t for t in sc.targets(ti.DB, mine=False) if t[0].id == BIGBELLY and t[1].index == 1), None)
        if hit is None:                                   # 2026-11-21: BT02 0.1.1 lives in output/test_mods (0.1.0 parked out of
            self.skipTest("G-BT02/008 #1 is no scenario target in this pool (run with VGSIM_EXTRA_MODS incl. vintage_g_bt02)")
        _c, ab, deck, _d = hit                            # mods/), so the default pool has no BT02 hunt target for it
        return [x for x in sc.negatives(ti.DB, deck, card, ab, seed=BIGBELLY) if "another column" in x["check"]]

    def test_fixed_and_old_rows(self):
        row = next(a for a in ti.DB["cards"][BIGBELLY].abilities if a.index == 3)
        cond = next(c for c in row.st[0]["conditions"] if c.get("kind") == 5)    # the column condition
        old_row = cond.get("zone", 0) >> 16 == 0x20
        got = self.check()
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0]["ok"], not old_row, got)
        saved = dict(cond)
        try:                                               # the row as installed before 2026-11-18: attacker zone + column low
            cond.update({"kind": 5, "zone": 0x20000B, "filters": 0, "filter": 0, "filter_value": 0})
            got = self.check()
            self.assertFalse(got[0]["ok"], got)
        finally:
            cond.clear()
            cond.update(saved)


if __name__ == "__main__":
    unittest.main()
