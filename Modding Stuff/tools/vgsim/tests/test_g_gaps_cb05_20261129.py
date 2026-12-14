"""g-gaps 2026-11-29 (helper h-misc): forced tests of the parked G-CB05 rows (bench_ggaps/rows/g_cb05_prismatic_divas.py),
built with rowlab and put on the REAL cards (and their SP / W twins) of the vintage_g_cb05 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-misc --targets rows_h-misc -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_cb05_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_cb05_prismatic_divas", "vintage_g_cb05"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_cb05", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-CB05/001" not in BY:
        raise unittest.SkipTest("vintage_g_cb05 not in the card cache (VGSIM_EXTRA_MODS)")


def cid(code):
    return BY[code.upper()].id


def log(g, n=40):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


def twins(base):
    return [base] + sorted(t for t, b in R.TWINS.items() if b == base)


class lab:
    """the rows of `base` on card `code` (the base or a twin) for a with block"""

    def __init__(self, code, base=None):
        base = base or R.TWINS.get(code, code)
        self.c = BY[code.upper()]
        self.items = dict(R.ROWS.get(base, {}))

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


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def plain(c, grade=None):
    return c.is_unit and c.type == cdb.T_UNIT and not c.trigger_kind and (grade is None or c.grade == grade)


def board(cb=3, soul=3, vg=None):
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    if vg is not None:
        ti.set_vg(g, 0, vg)
    for _ in range(cb):
        u = g.p[0].deck[-1]
        g.move(u, "damage")
        g.inst[u].face_down = False
    while len(g.p[0].soul) < soul:
        g.move(g.p[0].deck[-1], "soul")
    g._cc = None
    return g


def units(g, i, n, pred=lambda c: True):
    out, names = [], set()
    for u in list(g.p[i].deck):
        if len(out) == n:
            break
        c = g.card(u)
        if plain(c) and c.name not in names and pred(c):
            out.append(u)
            names.add(c.name)
    assert len(out) == n, "too few units"
    return out


def fill(g, i, poss, pred=lambda c: True):
    us = units(g, i, len(poss), pred)
    for u, p in zip(us, poss):
        g.move(u, "circle", p)
    g._cc = None
    return us


def other_g(g, n, face_down=False):
    return [gz(g, 0, cid("G-CB05/002"), face_down) for _ in range(n)]


def stride(g, code):
    z = gz(g, 0, cid(code), True)
    g.stride(0, z)
    ti.settle(g)
    return z


def act(g, u):
    g.pending = None
    g._run()
    m = next((m for m in g.legal_moves() if m[0] == "act" and m[1] == u), None)
    if m is None:
        return False
    g.apply(m)
    return True


def to_battle(g):
    g.pending, g.battle, g.trig = None, None, None
    g.phase = "battle_start"
    g._run()


def picks(*uids, stop=True):
    want = list(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            m = next((m for m in moves if m[0] == "pick" and m[1] in want), None)
            if m is not None:
                return m
            return next((m for m in moves if m[0] != "pick"), None) if stop else None
        return None
    return p


def seq(*uids):
    """pick these cards in this order, one each; a select offering none of the next ones stops"""
    want = list(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            for u in list(want):
                if ("pick", u) in [m[:2] for m in moves]:
                    want.remove(u)
                    return next(m for m in moves if m[:2] == ("pick", u))
            return next((m for m in moves if m[0] != "pick"), None)
        return None
    return p


def fd(g):
    return sum(g.inst[x].face_down for x in g.p[0].damage)


class Ange(unittest.TestCase):
    """G-CB05/001 + S01 #1"""

    def _run(self, code, mine, theirs, gb=True):
        g = board()
        z = stride(g, code)
        other_g(g, 1 if gb else 0)
        other_g(g, 1, True)
        a = fill(g, 0, RCS[:mine])
        b = fill(g, 1, RCS[:theirs])
        with lab(code):
            h0, p0, d0 = len(g.p[0].hand), g.power(z), g.drive(z)
            self.assertTrue(act(g, z), log(g))
            ti.settle(g, picks(*a, *b))
            return g, z, a, b, h0, p0, d0

    def test_seven(self):
        for code in twins("G-CB05/001"):
            with self.subTest(code=code):
                g, z, a, b, h0, p0, d0 = self._run(code, 3, 4)
                self.assertTrue(all(g.zone_of(u) == "hand" for u in a + b), "both players' rear-guards to hand" + log(g))
                self.assertEqual(fd(g), 2, "CB2")
                self.assertEqual(g.power(z), p0 + 35000, "+5000 x 7")
                self.assertEqual(len(g.p[0].hand), h0 + 3 + 1, "three back + 1 drawn (five or more)")
                self.assertEqual(g.drive(z), d0 + 1, "seven or more: drive +1")

    def test_five(self):
        g, z, a, b, h0, p0, d0 = self._run("G-CB05/001", 2, 3)
        self.assertEqual(g.power(z), p0 + 25000, log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 2 + 1)
        self.assertEqual(g.drive(z), d0)

    def test_gb1(self):
        g = board()
        z = stride(g, "G-CB05/001")
        other_g(g, 1, True)
        with lab("G-CB05/001"):
            self.assertEqual(g.generation_break(0), 1)
            self.assertFalse(act(g, z), "GB1: the GB2 gate holds" + log(g))

    def test_four(self):
        g, z, a, b, h0, p0, d0 = self._run("G-CB05/001", 2, 2)
        self.assertEqual(g.power(z), p0 + 20000, log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 2, "four: no draw")


class Coral(unittest.TestCase):
    """G-CB05/003 + S03 #1"""

    def _run(self, code, heart, coral_soul):
        coral = find(lambda c: plain(c) and "Coral" in c.name and not any(a.kind == 1 for a in c.abilities))
        g = board(vg=coral.id if heart else None)
        for u in list(g.p[0].soul):
            g.move(u, "drop")
        for _ in range(coral_soul):
            new(g, 0, find(lambda c: plain(c) and "Coral" in c.name and c.grade < 3).id, "soul")
        z = stride(g, code)
        gz(g, 0, cid("G-CB05/003"), True)               # a face-down Coral card for the cost
        a = fill(g, 0, ["FL", "FR", "BL"])
        top = find(lambda c: plain(c) and "Coral" in c.name and not any(a.kind == 2 for a in c.abilities))
        t = new(g, 0, top.id, "deck")
        with lab(code):
            p0, r0 = g.power(z), [g.power(u) for u in a]
            self.assertTrue(act(g, z), log(g))
            ti.settle(g, picks(a[0], t, a[1], a[2]))
            return g, z, a, t, p0, r0

    def test_coral_heart(self):
        for code in twins("G-CB05/003"):
            with self.subTest(code=code):
                g, z, a, t, p0, r0 = self._run(code, True, 1)
                self.assertEqual(g.zone_of(a[0]), "hand", "one rear-guard to hand" + log(g))
                self.assertEqual(g.zone_of(t), "soul", "a deck card into the soul")
                self.assertEqual(g.power(z), p0 + 10000, log(g))
                # two Coral cards in the soul now (1 + the searched Coral): both other rear-guards +2000
                self.assertEqual([g.power(u) for u in a[1:]], [r + 2000 for r in r0[1:]], log(g))

    def test_one_coral_in_soul(self):
        g, z, a, t, p0, r0 = self._run("G-CB05/003", True, 0)
        self.assertEqual(sum(g.power(u) == r + 2000 for u, r in zip(a[1:], r0[1:])), 1, "one Coral in the soul: one" + log(g))

    def test_no_heart(self):
        g, z, a, t, p0, r0 = self._run("G-CB05/003", False, 1)
        self.assertEqual(g.zone_of(a[0]), "circle", "no Coral heart: nothing" + log(g))
        self.assertEqual(g.power(z), p0)


class Lapria(unittest.TestCase):
    """G-CB05/005 + S05 #1"""

    def _run(self, code, heart, n_up, n_put):
        chou = find(lambda c: plain(c, 3) and "Chouchou" in c.name)
        g = board(vg=chou.id if heart else None)
        z = stride(g, code)
        other_g(g, n_up)
        gz(g, 0, cid(code), True)                        # the face-down card with this unit's name
        a = fill(g, 0, RCS[:n_put])
        for u in list(g.p[0].hand)[5:]:
            g.move(u, "drop")
        with lab(code):
            h0 = len(g.p[0].hand)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g)                                  # default answers: every rear-guard it may take, every hand card
            return g, z, a, h0

    def test_heart_four(self):
        for code in twins("G-CB05/005"):
            with self.subTest(code=code):
                g, z, a, h0 = self._run(code, True, 1, 3)       # 1 + the turned card = 2 face up: up to four
                self.assertTrue(all(g.zone_of(u) == "deck" for u in a), "three put on the deck bottom" + log(g))
                self.assertEqual(set(g.p[0].deck[:3]), set(a), "on the bottom")
                self.assertEqual(fd(g), 1, "CB1")
                on = [u for u in g.p[0].circles.values() if u is not None and u != z]
                self.assertTrue(on, "four drawn: hand cards called to RC" + log(g))
                self.assertEqual(len(on) + len(g.p[0].hand), h0 + 4, "3 + 1 drawn, then called from hand")

    def test_heart_three(self):
        g, z, a, h0 = self._run("G-CB05/005", True, 0, 2)        # one face up: up to two
        self.assertEqual(len(g.p[0].hand), h0 + 3, "2 + 1 drawn, no call" + log(g))
        self.assertTrue(all(g.p[0].circles[p] is None for p in RCS))

    def test_count_cap(self):
        g, z, a, h0 = self._run("G-CB05/005", False, 0, 3)       # one face up = two only
        self.assertEqual(sum(g.zone_of(u) == "deck" for u in a), 2, "up to two per face-up G card" + log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 2, "no Chouchou heart: no extra draw")


class Eleanor(unittest.TestCase):
    """G-CB05/015 + S14 #1"""

    def _run(self, code, n_harmony):
        g = board()
        other_g(g, 1)
        ti.damage(g, 0, 1)
        e = new(g, 0, cid(code), "circle", "FL")
        harm = find(lambda c: plain(c) and c.code.startswith("G-CB05") and
                    any(a.keyword == R.HARMONY for a in c.abilities))
        for p in ["FR", "BL", "BR"][:n_harmony]:
            new(g, 0, harm.id, "circle", p)
        tops = [u for u in g.p[0].deck[-4:]]
        with lab(code):
            h0 = len(g.p[0].hand)
            g.move(e, "hand")                             # fires 288 (returned to hand from RC)
            ti.settle(g, picks(tops[-1]))
            return g, e, tops, h0

    def test_two_harmony(self):
        for code in twins("G-CB05/015"):
            with self.subTest(code=code):
                g, e, tops, h0 = self._run(code, 2)
                self.assertEqual(g.zone_of(tops[-1]), "hand", "a looked-at card into the hand" + log(g))
                self.assertEqual(g.p[0].deck[0], tops[-2], f"the other one to the bottom {len(g.p[0].deck)} {g.p[0].deck[:3]} {g.p[0].deck[-3:]} {tops}" + log(g))
                self.assertEqual(g.zone_of(tops[-3]), "deck")
                self.assertEqual(g.p[0].deck[-1], tops[-3], "only two looked at: the third stays on top")

    def test_no_harmony(self):
        g, e, tops, h0 = self._run("G-CB05/015", 0)
        self.assertEqual(g.zone_of(tops[-1]), "deck", "no harmony unit: nothing looked at" + log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 1, "only Eleanor itself")


class Priani(unittest.TestCase):
    """G-CB05/013B, 013W, S49B, S49W #0"""

    def _run(self, code, n_reveal, other=0):
        g = board()
        v = ti.set_vg(g, 0, cid(code))
        for u in list(g.p[0].hand):                     # a known hand: n_reveal same-name Duo cards + `other` Duo cards of
            g.move(u, "drop")                           # another name (zone low 0x1f on the hand, g-gaps-7 2026-11-30)
        duo = find(lambda c: plain(c) and "Duo" in c.name and c.grade == 1)
        shown = [new(g, 0, duo.id, "hand") for _ in range(n_reveal)]
        duo2 = find(lambda c: plain(c) and "Duo" in c.name and c.name != duo.name)
        for _ in range(other):
            new(g, 0, duo2.id, "hand")
        g3 = find(lambda c: plain(c, 3) and "Duo" in c.name and "Priani" not in c.name)
        t = new(g, 0, g3.id, "deck")
        with lab(code):
            h0, s0 = len(g.p[0].hand), len(g.p[0].soul)
            g.fire(70, v, player=0)
            ti.settle(g, picks(*shown, t, stop=True))
            return g, v, t, h0, s0

    def test_three_revealed(self):
        for code in twins("G-CB05/013B"):
            with self.subTest(code=code):
                g, v, t, h0, s0 = self._run(code, 3)
                self.assertEqual(g.vg(0), t, "a grade 3 Duo rode" + log(g))
                self.assertTrue(g.inst[t].rested, "as REST")
                self.assertEqual(len(g.p[0].hand), h0 + 1, "three revealed: draw")

    def test_two_revealed(self):
        g, v, t, h0, s0 = self._run("G-CB05/013B", 2)
        self.assertEqual(g.vg(0), t, log(g))
        self.assertEqual(len(g.p[0].hand), h0, "two revealed: no draw")

    def test_one(self):
        g, v, t, h0, s0 = self._run("G-CB05/013B", 1)
        self.assertEqual(g.vg(0), v, "one Duo card: no ride" + log(g))
        self.assertEqual(len(g.p[0].hand), h0)

    def test_other_names_not_revealed(self):
        g, v, t, h0, s0 = self._run("G-CB05/013B", 1, other=2)
        self.assertEqual(g.vg(0), v, "one same-name card + two other Duo cards: only one revealed, no ride" + log(g))


class Kuna(unittest.TestCase):
    """G-CB05/020B, 020W, S48B, S48W #1"""

    def _run(self, code, duo):
        g = board()
        z = stride(g, code)
        ti.damage(g, 0, 1, face_down=True)
        for u in list(g.p[0].hand):
            g.move(u, "drop")
        dc = find(lambda c: plain(c) and "Duo" in c.name)
        oc = find(lambda c: plain(c) and "Duo" not in c.name and c.code.startswith("G-CB05"))
        h = [new(g, 0, (dc if duo else oc).id, "hand"), new(g, 0, (dc if duo else oc).id, "hand")]
        t = new(g, 0, (dc if duo else oc).id, "deck")
        with lab(code):
            fd0 = fd(g)
            to_battle(g)
            g.add_mod(z, "power", 200000, g.turn)
            g._cc = None
            g.apply(("attack", "VC", "VC", False))
            base, self.offered = picks(*h, t), []

            def p(g_, kind, moves):
                if kind == "ab_select" and any(m[:2] == ("pick", t) for m in moves):
                    self.offered.append({g_.card(m[1]).name for m in moves if m[0] == "pick"})
                return base(g_, kind, moves)
            ti.finish_battle(g, p)
            ti.settle(g, p)
            self.assertTrue(self.offered and all(o == {g.card(t).name} for o in self.offered[-1:]),
                            f"the search offers only the chosen card's name: {self.offered}")
            return g, t, fd0

    def test_duo(self):
        for code in twins("G-CB05/020B"):
            with self.subTest(code=code):
                g, t, fd0 = self._run(code, True)
                self.assertEqual(g.zone_of(t), "hand", "the same-name card searched" + log(g))
                self.assertEqual(fd(g), fd0 - 1, "a Duo card: CC1")

    def test_not_duo(self):
        g, t, fd0 = self._run("G-CB05/020B", False)
        self.assertEqual(g.zone_of(t), "hand", log(g))
        self.assertEqual(fd(g), fd0, "no Duo: no CC")


class Paytonia(unittest.TestCase):
    """G-CB05/028B, 028W #0 (ACT in hand)"""

    def test_from_hand(self):
        for code in twins("G-CB05/028B"):
            with self.subTest(code=code):
                g = board()
                duo2 = find(lambda c: plain(c) and "Duo" in c.name and c.grade >= 2 and not c.code.startswith("G-CB05/028"))
                rg = new(g, 0, duo2.id, "circle", "FL")
                dd = new(g, 0, duo2.id, "damage")                 # the only Duo card in the damage zone: the CB takes it
                t = new(g, 0, duo2.id, "deck")
                me = new(g, 0, cid(code), "hand")
                with lab(code):
                    h0 = len(g.p[0].hand)
                    self.assertTrue(act(g, me), "usable from hand" + log(g))
                    def pick(g_, kind, moves):                  # rg, then t, then any other card (the discard)
                        if kind != "ab_select":
                            return None
                        ps = [m for m in moves if m[0] == "pick"]
                        for u in (rg, t):
                            if g_.zone_of(u) != "hand" and any(m[1] == u for m in ps):
                                return next(m for m in ps if m[1] == u)
                        return next((m for m in ps if m[1] not in (rg, t)), None)
                    ti.settle(g, pick)
                    # VGSIM GAP: vgsim's cost 3 never takes its own card (zone 0x230000 = this card, retail D-SS03/009 #1):
                    # it discards another hand card, so the hand count is the same either way
                    self.assertEqual(g.zone_of(rg), "hand", "the Duo rear-guard returned" + log(g))
                    self.assertEqual(g.zone_of(t), "hand", "the same-name card searched" + log(g))
                    self.assertEqual(len(g.p[0].hand), h0 - 1 + 2 - 1, "-1 cost, +2, -1 discarded")
                    self.assertTrue(g.inst[dd].face_down, "CB1 with the Duo damage card")
                    self.assertEqual(fd(g), 1)


if __name__ == "__main__":
    unittest.main()
