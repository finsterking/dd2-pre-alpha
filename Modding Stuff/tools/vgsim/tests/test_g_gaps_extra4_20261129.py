"""g-gaps 2026-11-29 (helper h-misc): forced tests of the extra rows (bench_ggaps/rows/extra_g_gaps4.py: G-EB03 / G-BT13 keys),
built with rowlab through the sets' own importer-remap merge, put on the REAL cards (vintage_g_eb03 overlay list).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-misc --targets rows_h-misc -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_extra4_20261129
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
SET, MOD = "g_eb03_the_galaxy_star_gate", "vintage_g_eb03"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:      # the set's own overlay list (as force_new.py)
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_extra4", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / "g_eb03_the_galaxy_star_gate" / "_data" / "g_gaps_extra4_rows.py", BENCH / "rows" / "extra_g_gaps4.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
FLAGGED = {}
SETS = {"G-EB03": "g_eb03_the_galaxy_star_gate", "G-BT13": "g_bt13_ultimate_stride"}


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row go under the OWN entry's own sets"""
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    s = {**FLAGGED[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-EB03/020" not in BY or "G-BT13/075" not in BY:
        raise unittest.SkipTest("vintage_g_eb03 / g_bt13 not in the card cache (VGSIM_EXTRA_MODS)")
    for s in SETS.values():
        FLAGGED.update(json.loads((ROOT / "sets" / s / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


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
            ab[i] = rowlab.build(merged(s), self.c.id, i)[1]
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



def plain(c, grade=None):
    return c.is_unit and c.type == cdb.T_UNIT and not c.trigger_kind and (grade is None or c.grade == grade)


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


class Alththani(unittest.TestCase):
    """G-EB03/020 + S11 #1: the opponent locks two; could not lock two = draw 2 + two units +2000"""

    def _run(self, code, n_theirs, heart=True):
        g = board(soul=3)
        if heart:
            ti.set_vg(g, 0, find(lambda c: plain(c) and cdb.has_name_part(c, R.CHAOS, g.parts)).id)   # the JP name part
        z = gz(g, 0, cid(code), True)
        down = gz(g, 0, cid("G-EB03/020"), True)            # the face-down Chaos card for the cost
        theirs = fill(g, 1, RCS[:n_theirs])
        mine = fill(g, 0, ["FL", "FR"])
        with lab(code):
            h0, s0 = len(g.p[0].hand), len(g.p[0].soul)
            r0 = [g.power(u) for u in mine]
            g.stride(0, z)
            ti.settle(g, picks(*theirs, *mine))
            return g, z, down, theirs, mine, h0, s0, r0

    def test_locks_two(self):
        for code in ("G-EB03/020", "G-EB03/S11"):
            with self.subTest(code=code):
                g, z, down, theirs, mine, h0, s0, r0 = self._run(code, 3)
                self.assertEqual(sum(g.inst[u].locked for u in theirs), 2, "two locked" + log(g))
                self.assertFalse(g.inst[down].face_down, "cost: the Chaos card face up")
                self.assertEqual(len(g.p[0].soul), s0 - 1, "SB1")
                self.assertEqual(len(g.p[0].hand), h0, "locked two: no draw")
                self.assertEqual([g.power(u) for u in mine], r0)

    def test_only_one(self):
        g, z, down, theirs, mine, h0, s0, r0 = self._run("G-EB03/020", 1)
        self.assertTrue(g.inst[theirs[0]].locked, log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 2, "could not lock two: draw two" + log(g))
        self.assertEqual([g.power(u) for u in mine], [r + 2000 for r in r0], "two units +2000")

    def test_no_chaos_heart(self):
        g, z, down, theirs, mine, h0, s0, r0 = self._run("G-EB03/020", 2, heart=False)
        self.assertFalse(any(g.inst[u].locked for u in theirs), "no Chaos heart: nothing" + log(g))
        self.assertEqual(len(g.p[0].hand), h0)


class CosmoWreath(unittest.TestCase):
    """G-EB03/037 #1"""

    def _run(self, back):
        g = board()
        ti.damage(g, 0, 1)
        theirs = fill(g, 1, ["BL", "FL"] if back else ["FL", "FR"])
        opp_attack(g, "VC")
        with lab("G-EB03/037"):
            u = place_gg(g, "G-EB03/037", picks(*theirs))
        return g, u, theirs

    def test_back_row_locked(self):
        g, u, theirs = self._run(True)
        self.assertTrue(g.inst[theirs[0]].locked, "their back-row rear-guard locked" + log(g))
        self.assertFalse(g.inst[theirs[1]].locked, "never the front row")
        self.assertEqual(g.shield(u), g.card(u).shield + 5000, "they did: +5000")

    def test_no_back_row(self):
        g, u, theirs = self._run(False)
        self.assertFalse(any(g.inst[x].locked for x in theirs), log(g))
        self.assertEqual(g.shield(u), g.card(u).shield, "nothing locked: no shield")


class Dracokid(unittest.TestCase):
    """G-BT13/075 #1"""

    def _run(self, n_theirs, hit, blaze=True, boost=False):
        g = board()
        if blaze:
            ti.set_vg(g, 0, find(lambda c: c.is_unit and c.type != cdb.T_G and any(a.keyword == 53 for a in c.abilities)).id)
        d = new(g, 0, cid("G-BT13/075"), "circle", "BL" if boost else "FL")
        if boost:
            fill(g, 0, ["FL"])
        fill(g, 1, RCS[:n_theirs])
        with lab("G-BT13/075"):
            p0 = g.power(d)
            g.add_mod(g.vg(1), "power", -200000 if hit else 200000, g.turn)
            g._cc = None
            to_battle(g)
            g.apply(("attack", "FL", "VC", boost))
            ti.settle(g)
            pw = g.power(d)
            h0 = len(g.p[0].hand)
            ti.finish_battle(g)
            ti.settle(g)
            return g, d, p0, pw, h0

    def test_hit(self):
        g, d, p0, pw, h0 = self._run(2, True)
        self.assertEqual(pw, p0 + 3000, "three open RCs of the opponent: +3000" + log(g))
        self.assertEqual(g.zone_of(d), "soul", "the attack hit: into the soul" + log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 1, "and draw")

    def test_boost_hit(self):
        g, d, p0, pw, h0 = self._run(1, True, boost=True)
        self.assertEqual(pw, p0 + 4000, "boosting: four open RCs, +4000" + log(g))
        self.assertEqual(g.zone_of(d), "soul", "the delayed row runs on the booster" + log(g))
        self.assertEqual(len(g.p[0].hand), h0 + 1)

    def test_not_hit(self):
        g, d, p0, pw, h0 = self._run(5, False)
        self.assertEqual(pw, p0, "no open RC: +0" + log(g))
        self.assertEqual(g.zone_of(d), "circle", "no hit: stays")

    def test_no_blaze(self):
        g, d, p0, pw, h0 = self._run(0, True, blaze=False)
        self.assertEqual(pw, p0, "no blaze vanguard: no ability" + log(g))


class PurgeDrive(unittest.TestCase):
    """G-BT13/003 #2: CONT GB3 drive = cards in the opponent's damage zone"""

    def _z(self, up):
        g = board()
        for _ in range(up):
            gz(g, 0, cid("G-BT13/003"), False)
        z = gz(g, 0, cid("G-BT13/003"), True)
        g.stride(0, z)
        ti.settle(g)
        for u in list(g.p[1].damage):
            g.move(u, "drop")
        return g, z

    def test_minus_printed_drive(self):
        with lab("G-BT13/003"):
            g, z = self._z(2)                                     # GB3 = 2 face up + the G unit on VC
            self.assertEqual(g.drive(z), 0, "no damage: drive 0" + log(g))

    def test_drive_per_damage(self):
        """vgsim's CONT 918 takes stat 23 since g-gaps-7 2026-11-30 (gc1.c GC1_918_STAT_OK)"""
        for dmg in (2, 5):
            with lab("G-BT13/003"):
                g, z = self._z(2)
                for _ in range(dmg):
                    g.move(g.p[1].deck[-1], "damage")
                g._cc = None
                self.assertEqual(g.drive(z), dmg, log(g))

    def test_gb2(self):
        with lab("G-BT13/003"):
            g, z = self._z(1)
            for _ in range(5):
                g.move(g.p[1].deck[-1], "damage")
            g._cc = None
            self.assertEqual(g.drive(z), 3, "GB2: the printed triple drive")


if __name__ == "__main__":
    unittest.main()
