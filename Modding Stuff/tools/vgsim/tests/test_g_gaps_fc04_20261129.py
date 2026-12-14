"""g-gaps 2026-11-29 (helper h-misc): forced tests of the parked G-FC04 rows (bench_ggaps/rows/g_fc04_g_fighters_collection_2017.py),
built with the build tool's own build_ability (rowlab) and put on the REAL cards of the vintage_g_fc04 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-misc --targets rows_h-misc -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_fc04_20261129
"""
import contextlib
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_fc04_g_fighters_collection_2017", "vintage_g_fc04"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:      # the set's own overlay list (as force_new.py)
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_fc04", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
GUARDIAN = "G-FC04/029"          # a plain G guardian of the set: the face-down card the GFLIP cost turns face up


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-FC04/006" not in BY:
        raise unittest.SkipTest("vintage_g_fc04 not in the card cache (VGSIM_EXTRA_MODS)")


def cid(code):
    return BY[code.upper()].id


def log(g, n=40):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


class lab:
    """the rows file's rows of `code` (and its hidden rows) on the real card for a with block"""

    def __init__(self, code):
        self.c = BY[code.upper()]
        self.items = dict(R.ROWS.get(code, {}))
        n = 1 + max(self.items, default=0)
        for i, s in enumerate(R.HIDDEN.get(code, [])):
            self.items[n + i] = s

    def __enter__(self):
        self.old = self.c.abilities
        ab = list(self.old)
        for i, s in sorted(self.items.items()):
            while len(ab) <= i:
                ab.append(rowlab.build(TEXT, self.c.id, len(ab))[1])
            ab[i] = rowlab.build(s, self.c.id, i)[1]
        self.c.abilities = ab
        E._EVMAP.pop(self.c.id, None)
        return self

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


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


def grade3(g, i):
    c = next(g.inst[u].cid for u in g.p[i].deck if g.card(u).grade == 3 and g.card(u).is_unit and g.card(u).type != cdb.T_G)
    return ti.set_vg(g, i, c)


def board(cb=3, soul=3):
    """player 0's main phase, turn 5: grade 3 vanguards, no rear-guards, `cb` face-up damage, `soul` soul cards"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
        grade3(g, i)
    for _ in range(cb):
        u = g.p[0].deck[-1]
        g.move(u, "damage")
        g.inst[u].face_down = False
    while len(g.p[0].soul) < soul:
        g.move(g.p[0].deck[-1], "soul")
    g._cc = None
    return g


def units(g, i, n, pred=lambda c: True):
    """n normal units of player i's deck with different names (uids)"""
    out, names = [], set()
    if n == 0:
        return out
    for u in list(g.p[i].deck):
        c = g.card(u)
        if c.is_unit and c.type == cdb.T_UNIT and not c.trigger_kind and c.name not in names and pred(c):
            out.append(u)
            names.add(c.name)
            if len(out) == n:
                return out
    raise AssertionError("too few units")


def fill(g, i, poss, pred=lambda c: True):
    us = units(g, i, len(poss), pred)
    for u, p in zip(us, poss):
        g.move(u, "circle", p)
    g._cc = None
    return us


def up(g, n):
    for _ in range(n):
        gz(g, 0, cid(GUARDIAN), False)


def to_battle(g):
    g.pending, g.battle, g.trig = None, None, None
    g.phase = "battle_start"
    g._run()


def opp_attack(g, attacker="VC"):
    """player 1's turn, their `attacker` attacks player 0's vanguard; returns at player 0's guard step"""
    ti.main_of(g, 1)
    to_battle(g)
    g.apply(("attack", attacker, "VC", False))
    ti.settle(g)
    assert g.pending and g.pending[1] == "guard", log(g)
    for _ in range(getattr(g, "_n_down", 0)):         # only now: the set's G guardians would call themselves at the guard step
        g._downs.append(gz(g, 0, cid(GUARDIAN), True))


def place_gg(g, code, pick=None):
    """player 0's G guardian `code` lands on GC face up at rest guarding the vanguard (as gunits.c's call), event 6"""
    u = g._new(cid(code), 0)
    g.p[0].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", True
    g.move(u, "gc")
    g.inst[u].face_down, g.inst[u].rested = False, True
    g.battle.guard_of[u] = g.vg(0)
    g._cc = None
    g.fire(6, u)
    ti.settle(g, pick)
    return u


def gg_board(n_down=1):
    """GB1 (one face-up G card) + n_down face-down G guardians for the GFLIP cost"""
    g = board()
    up(g, 1)
    g._n_down, g._downs = n_down, []
    return g, g._downs


def picks(*uids):
    want = list(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            m = next((m for m in moves if m[0] == "pick" and m[1] in want), None)
            if m is not None:
                return m
            return next((m for m in moves if m[0] != "pick"), None)
        return None
    return p


def no(g, kind, moves):
    return ("no",) if kind == "ab_use" and ("no",) in moves else None


class Athena(unittest.TestCase):
    """G-FC04/006 #1: Soul Blast any number, rear-guards +2000 each, 3+ = +10000 / +1 critical"""

    def _run(self, n, gb_up=7):
        g = board(soul=4)
        up(g, gb_up)
        rgs = fill(g, 0, ["FL", "FR"])
        z = gz(g, 0, cid("G-FC04/006"), True)
        with lab("G-FC04/006"):
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(g.generation_break(0), gb_up + 1)
            souls = list(g.p[0].soul)[:n]
            p0, c0, r0 = g.power(z), g.crit(z), [g.power(u) for u in rgs]
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g, picks(*souls))
            return g, z, rgs, souls, p0, c0, r0

    def test_three(self):
        g, z, rgs, souls, p0, c0, r0 = self._run(3)
        self.assertTrue(all(g.zone_of(u) == "drop" for u in souls), "three soul cards Soul-Blasted" + log(g))
        self.assertEqual([g.power(u) for u in rgs], [p + 6000 for p in r0], "+2000 x 3 each rear-guard")
        self.assertEqual(g.power(z), p0 + 10000, "3+ Soul-Blasted: +10000")
        self.assertEqual(g.crit(z), c0 + 1)

    def test_two(self):
        g, z, rgs, souls, p0, c0, r0 = self._run(2)
        self.assertEqual(sum(g.zone_of(u) == "drop" for u in souls), 2, log(g))
        self.assertEqual([g.power(u) for u in rgs], [p + 4000 for p in r0])
        self.assertEqual(g.power(z), p0, "two only: no +10000")
        self.assertEqual(g.crit(z), c0)

    def test_gb7(self):
        g, z, rgs, souls, p0, c0, r0 = self._run(3, gb_up=6)
        self.assertEqual(len(g.p[0].soul), 4, "GB7: the GB8 gate holds" + log(g))
        self.assertEqual(g.power(z), p0)

    def test_none(self):
        g, z, rgs, souls, p0, c0, r0 = self._run(0)
        self.assertEqual(len(g.p[0].soul), 4, log(g))
        self.assertEqual([g.power(u) for u in rgs], r0)


class Mandala(unittest.TestCase):
    """G-FC04/010 #1 + the hidden Shadowstitch row. No printed non-G card has Mandala Ryuou's name: a deck unit is given it"""

    def setUp(self):
        self.twin = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                         if c.type == cdb.T_UNIT and c.grade == 2 and not c.trigger_kind and c.is_unit and c.id < 20000)
        self.old_name, self.twin.name = self.twin.name, BY["G-FC04/010"].name

    def tearDown(self):
        self.twin.name = self.old_name

    def _run(self):
        g = board()
        up(g, 7)
        z = gz(g, 0, cid("G-FC04/010"), True)
        d = [new(g, 0, self.twin.id, "deck") for _ in range(2)]
        for u in units(g, 0, 2):
            g.move(u, "drop")
        with lab("G-FC04/010"):
            g.stride(0, z)
            ti.settle(g)
            d0 = len(g.p[0].drop)
            g.pending = None
            g._run()
            m = next((m for m in g.legal_moves() if m[0] == "act" and m[1] == z), None)
            self.assertIsNotNone(m, log(g))
            g.apply(m)
            ti.settle(g)
            self.assertEqual(len(g.p[0].drop), d0 - 2, "cost: two drop zone cards to the deck" + log(g))
            self.assertTrue(all(g.zone_of(u) == "circle" for u in d), "two same-name cards called" + log(g))
            self.assertEqual(len({g.pos_of(u) for u in d}), 2, "to separate RC")
            g.pending = None
            g._run()
            self.assertIsNone(next((m for m in g.legal_moves() if m[0] == "act" and m[1] == z), None), "1/turn")
            return g, z, d

    def _battle(self, hit, stand=True):
        g, z, d = self._run()
        with lab("G-FC04/010"):
            if not stand:
                for u in d:
                    g.inst[u].rested = True
            for u in [x for x in g.p[0].deck if not g.card(x).trigger_kind][:3]:
                g.move(u, "deck_top")                         # no trigger: the drive checks change nothing
            opp = g.vg(1)
            g.add_mod(opp, "power", -200000 if hit else 200000, g.turn)
            g._cc = None
            h0 = len(g.p[0].hand)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            said = []

            def once(g_, kind, moves):                        # pay for the first Shadowstitch only
                if kind == "ab_use":
                    said.append(1)
                    return ("yes",) if len(said) == 1 else ("no",)
                return None
            ti.finish_battle(g, once)
            ti.settle(g, once)
            return g, z, d, h0

    def test_shadowstitch_not_hit(self):
        g, z, d, h0 = self._battle(False)
        self.assertEqual(sum(g.pos_of(u) == "VC" for u in d), 1, "a STAND called unit moved to VC" + log(g))
        v = next(u for u in d if g.pos_of(u) == "VC")
        self.assertFalse(g.inst[v].rested, "as {STAND}")
        self.assertEqual(len(g.p[0].hand), h0 + 3 - 3, "+3 drive checks, -3 discarded for the cost")

    def test_shadowstitch_hit(self):
        g, z, d, h0 = self._battle(True)
        self.assertTrue(all(g.pos_of(u) != "VC" for u in d), "the attack hit: no move" + log(g))

    def test_shadowstitch_rest_unit(self):
        g, z, d, h0 = self._battle(False, stand=False)
        self.assertTrue(all(g.pos_of(u) != "VC" for u in d), "a {REST} unit is not moved" + log(g))


class Lindroos(unittest.TestCase):
    """G-FC04/024 #1"""

    def test_three_called(self):
        g = board()
        up(g, 7)
        z = gz(g, 0, cid("G-FC04/024"), True)
        rg = fill(g, 0, ["BC"])[0]
        same = [new(g, 0, g.inst[rg].cid, "deck") for _ in range(3)]
        drop = units(g, 0, 3)
        for u in drop:
            g.move(u, "drop")
        with lab("G-FC04/024"):
            g.stride(0, z)
            ti.settle(g)
            p0, d0 = g.power(z), len(g.p[0].drop)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g, picks(rg, *drop, *same))
            self.assertEqual(len(g.p[0].drop), d0 - 3, "cost: three normal units from the drop zone to the deck" + log(g))
            self.assertTrue(all(g.zone_of(u) == "circle" for u in same), "three same-name cards called" + log(g))
            for u in same:
                self.assertEqual(g.power(u), g.card(u).power + 30000, "called unit +10000 x 3" + log(g))
            self.assertEqual(g.power(z), p0 + 30000, "this unit +10000 x 3")


class Altwilder(unittest.TestCase):
    """G-FC04/014 #1"""

    def _run(self, dmg):
        g = board()
        up(g, 7)
        z = gz(g, 0, cid("G-FC04/014"), True)
        for _ in range(dmg):
            u = g.p[1].deck[-1]
            g.move(u, "damage")
        fill(g, 1, ["FL"])
        hand = [u for u in units(g, 1, 4)]
        for u in hand:
            g.move(u, "hand")
        with lab("G-FC04/014"):
            g.stride(0, z)
            ti.settle(g)
            h0 = len(g.p[1].hand)
            g.pending = None
            g._run()
            m = next((m for m in g.legal_moves() if m[0] == "act" and m[1] == z), None)
            self.assertIsNotNone(m, log(g))
            g.apply(m)
            ti.settle(g)
            return g, h0

    def test_two_damage(self):
        g, h0 = self._run(2)
        locked = [u for u in g.p[1].circles.values() if u is not None and g.inst[u].locked]
        self.assertEqual(len(locked), 2, "two hand cards put on open RCs as locked cards" + log(g))
        self.assertEqual(len(g.p[1].hand), h0 - 2)
        self.assertEqual(sum(g.inst[x].face_down for x in g.p[0].damage), 1, "CB1")
        self.assertEqual(g.p[1].circles["FL"] is not None and not g.inst[g.p[1].circles["FL"]].locked, True, "a unit stays")

    def test_five_damage_four_open(self):
        g, h0 = self._run(5)
        locked = [u for u in g.p[1].circles.values() if u is not None and g.inst[u].locked]
        self.assertEqual(len(locked), 4, "five damage, four open RCs: four" + log(g))


class GGuardian(unittest.TestCase):
    """the G guardians' 'placed on GC' rows (033, 037, 038, 039, 043, 048): GB1, GFLIP cost"""

    def test_bullish(self):
        for n_rg in (0, 2, 5):
            with self.subTest(n_rg=n_rg), lab("G-FC04/033"):
                g, downs = gg_board()
                fill(g, 0, RCS[:n_rg])
                opp_attack(g)
                u = place_gg(g, "G-FC04/033")
                self.assertFalse(g.inst[downs[0]].face_down, "cost: the face-down G guardian turned face up" + log(g))
                self.assertEqual(g.shield(u), g.card(u).shield + 5000 * (5 - n_rg), log(g))

    def test_bullish_no_cost(self):
        with lab("G-FC04/033"):
            g, downs = gg_board(0)
            opp_attack(g)
            u = place_gg(g, "G-FC04/033")
            self.assertEqual(g.shield(u), g.card(u).shield, "no face-down G guardian: the cost cannot be paid")

    def test_linus(self):
        for n_rg in (1, 2, 4):
            with self.subTest(n_rg=n_rg), lab("G-FC04/039"):
                g, downs = gg_board()
                rgs = fill(g, 0, RCS[:n_rg])
                opp_attack(g)
                u = place_gg(g, "G-FC04/039", picks(rgs[0]))
                self.assertFalse(g.inst[downs[0]].face_down)
                self.assertEqual(g.zone_of(rgs[0]), "soul", "one rear-guard into the soul" + log(g))
                open_ = 5 - (n_rg - 1)
                self.assertEqual(g.shield(u), g.card(u).shield + 10000 * (open_ // 2), log(g))

    def test_dolphin(self):
        for n_rg, charge in ((3, True), (2, False)):
            with self.subTest(n_rg=n_rg), lab("G-FC04/037"):
                g, downs = gg_board()
                fill(g, 0, RCS[:n_rg])
                ti.damage(g, 0, 1, face_down=True)
                fd0, s0 = sum(g.inst[x].face_down for x in g.p[0].damage), len(g.p[0].soul)
                opp_attack(g)
                u = place_gg(g, "G-FC04/037")
                self.assertEqual(g.shield(u), g.card(u).shield + 5000 * n_rg, log(g))
                self.assertEqual(g.shield(u) >= 30000, charge)
                self.assertEqual(sum(g.inst[x].face_down for x in g.p[0].damage), fd0 - (1 if charge else 0), "CC1")
                self.assertEqual(len(g.p[0].soul), s0 + (1 if charge else 0), "SC1")

    def test_dolphin_rear_guard_attack(self):
        with lab("G-FC04/037"):
            g, downs = gg_board()
            fill(g, 0, RCS[:3])
            fill(g, 1, ["FL"])
            opp_attack(g, "FL")
            u = place_gg(g, "G-FC04/037")
            self.assertTrue(g.inst[downs[0]].face_down, "a rear-guard attacked: no ability" + log(g))
            self.assertEqual(g.shield(u), g.card(u).shield)

    def test_carina(self):
        for n in (1, 3):
            with self.subTest(n=n), lab("G-FC04/038"):
                g, downs = gg_board()
                ti.damage(g, 0, 1)
                mine = fill(g, 0, RCS[:3])
                theirs = fill(g, 1, ["BL", "BC", "BR", "FL"])
                opp_attack(g)
                place_gg(g, "G-FC04/038", picks(*mine[:n], *theirs))
                self.assertEqual(sum(g.inst[x].locked for x in mine), n, "your rear-guards locked" + log(g))
                self.assertEqual(sum(g.inst[x].locked for x in theirs[:3]), n, "as many of their back row locked" + log(g))
                self.assertFalse(g.inst[theirs[3]].locked, "front row: never")

    def test_laurier(self):
        for n, plus in ((3, 15000), (2, 10000), (1, 0)):
            with self.subTest(n=n), lab("G-FC04/030"):
                g, downs = gg_board()
                for u in list(g.p[0].drop) + list(g.p[0].soul):
                    g.move(u, "deck")
                g1 = units(g, 0, 3, lambda c: c.grade == 1)
                g2 = units(g, 0, 1, lambda c: c.grade == 2)[0]
                for u in g1[:2]:
                    g.move(u, "drop")
                g.move(g1[2], "soul")
                g.move(g2, "drop")
                opp_attack(g)
                chosen = g1[:n]
                u = place_gg(g, "G-FC04/030", picks(chosen[0], *chosen, g2))
                self.assertFalse(g.inst[downs[0]].face_down, log(g))
                self.assertEqual(g.zone_of(g2), "drop", "another grade: never chosen")
                self.assertEqual([g.zone_of(x) == "deck" for x in chosen], [n >= 2] * n, "returned to the deck" + log(g))
                self.assertEqual(g.shield(u), g.card(u).shield + plus, log(g))

    def test_negronora(self):
        with lab("G-FC04/043"):
            g, downs = gg_board()
            a = units(g, 0, 1, lambda c: c.grade == 1)[0]
            b = units(g, 0, 1, lambda c: c.grade == 2)[0]
            g.move(a, "drop")
            g.move(b, "drop")
            s0 = len(g.p[0].soul)
            opp_attack(g)
            place_gg(g, "G-FC04/043", picks(a, b))
            self.assertEqual(len(g.p[0].soul), s0 - 1, "SB1" + log(g))
            self.assertEqual((g.zone_of(a), g.zone_of(b)), ("gc", "gc"), "two different grades called to GC" + log(g))

    def test_negronora_same_grade(self):
        with lab("G-FC04/043"):
            g, downs = gg_board()
            for u in list(g.p[0].drop) + list(g.p[0].soul):
                g.move(u, "deck")
            g.move(units(g, 0, 1, lambda c: c.grade == 1)[0], "soul")     # the SB1 card is grade 1 too
            same = units(g, 0, 2, lambda c: c.grade == 1)
            for u in same:
                g.move(u, "drop")
            opp_attack(g)
            place_gg(g, "G-FC04/043", picks(*same))
            self.assertEqual([g.zone_of(u) for u in same], ["drop", "drop"], "one grade only: nothing called" + log(g))

    def test_kosterina(self):
        for twin in (True, False):
            with self.subTest(twin=twin), lab("G-FC04/048"):
                g, downs = gg_board()
                ti.damage(g, 0, 1)
                rg = fill(g, 0, ["FL"])[0]
                h = new(g, 0, g.inst[rg].cid, "hand") if twin else units(g, 0, 1, lambda c: c.name != g.card(rg).name)[0]
                if not twin:
                    g.move(h, "hand")
                opp_attack(g)
                u = place_gg(g, "G-FC04/048", picks(h))
                self.assertEqual(g.zone_of(h), "circle", "called to RC" + log(g))
                self.assertEqual(g.shield(u), g.card(u).shield + 5000 + (10000 if twin else 0), log(g))


if __name__ == "__main__":
    unittest.main()
