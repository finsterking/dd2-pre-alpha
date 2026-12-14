"""g-gaps 2026-11-29 (helper h-cb07): forced tests of the parked G-CB06 lock rows (bench_ggaps/rows/
g_cb06_rondeau_of_chaos_and_salvation.py) on the REAL cards of the vintage_g_cb06 overlay (rowlab, as the CB07 test).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-cb07 --targets rows_h-cb07 -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_cb06_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_cb06_rondeau_of_chaos_and_salvation", "vintage_g_cb06"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_cb06", next(q for q in (ROOT / "sets" / SET / "_data" / "g_gaps_rows.py",
                                                                         BENCH / "rows" / f"{SET}.py") if q.exists()))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
BY, FLAGGED = {}, {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-CB06/005" not in BY:
        raise unittest.SkipTest("vintage_g_cb06 not in the card cache (VGSIM_EXTRA_MODS)")
    FLAGGED.update(json.loads((ROOT / "sets" / SET / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row go under the OWN entry's own sets"""
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    s = {**FLAGGED[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


class lab:
    def __init__(self, code):
        self.c = BY[code.upper()]
        self.items = R.ROWS[R.TWINS.get(code, code)]

    def __enter__(self):
        self.old = self.c.abilities
        ab = list(self.old)
        for i, s in self.items.items():
            ab[i] = rowlab.build(merged(s), self.c.id, i)[1]
        self.c.abilities = ab
        E._EVMAP.pop(self.c.id, None)

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def cid(code):
    return BY[code.upper()].id


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def game():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    return g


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


def filler(g, i, pos):
    u = next(x for x in g.p[i].deck if g.card(x).is_unit and g.card(x).type != cdb.T_G)
    g.move(u, "circle", pos)
    return u


def locked(g, i):
    return [u for p, u in g.p[i].circles.items() if p in RCS and u is not None and g.inst[u].locked]


def act(g, u):
    g.pending = None
    g._run()
    ms = [m for m in g.legal_moves() if m[0] == "act" and m[1] == u]
    if not ms:
        return False
    g.apply(ms[0])
    ti.settle(g)
    return True


def star_vader(grade):
    return find(lambda c: "Star-vader" in c.name and c.grade == grade and c.type != cdb.T_G and c.is_unit)


def strided(g, code, heart_cid, up=1):
    """heart_cid on VC, `code` strides; G zone: a face-down copy (for the cost) + `up` other face-up G cards"""
    ti.set_vg(g, 0, heart_cid)
    z = gz(g, 0, cid(code), True)
    gz(g, 0, cid(code), True)
    other = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G and c.id != cid(code))
    for _ in range(up):
        gz(g, 0, other.id, False)
    g.stride(0, z)
    ti.settle(g)
    g._cc = None
    return z


class Glueball(unittest.TestCase):
    """CB06-L3: G-CB06/005 + S03 #1"""

    def test_opponent_locks_per_face_up(self):
        for code in ("G-CB06/005", "G-CB06/S03"):
            with self.subTest(code=code), lab(code):
                g = game()
                z = strided(g, code, star_vader(3).id, up=1)              # the cost turns a second one face up: 2 face up
                g.move(g.p[0].deck[0], "soul")
                mine = [filler(g, 0, p) for p in ("FL", "FR")]
                theirs = [filler(g, 1, p) for p in ("FL", "FR", "BL")]
                n_soul = len(g.p[0].soul)
                self.assertTrue(act(g, z))
                self.assertEqual(len(g.p[0].soul), n_soul - 1, "Soul Blast 1")
                self.assertEqual(sum(not g.inst[u].face_down for u in g.p[0].gzone), 2)
                self.assertEqual(len(locked(g, 1)), 2, "two of the opponent's rear-guards locked (one per face-up G card)")
                self.assertTrue(set(locked(g, 1)) <= set(theirs))
                self.assertEqual(locked(g, 0), [], "none of yours")

    def test_no_star_vader_heart(self):
        with lab("G-CB06/005"):
            g = game()
            other = find(lambda c: c.grade == 3 and c.is_unit and c.type != cdb.T_G and "Star-vader" not in c.name)
            z = strided(g, "G-CB06/005", other.id)
            g.move(g.p[0].deck[0], "soul")
            [filler(g, 1, p) for p in ("FL", "FR")]
            act(g, z)
            self.assertEqual(locked(g, 1), [], "heart is not a Star-vader: nothing")


class Globuladia(unittest.TestCase):
    """CB06-L1 (drop zone): G-CB06/023 #0"""

    def _run(self, vg, pre_locked):
        with lab("G-CB06/023"):
            g = game()
            ti.set_vg(g, 0, vg)
            ti.damage(g, 0, 2)
            drop = [g.p[1].deck[k] for k in range(3)]
            for u in drop:
                g.move(u, "drop")
            if pre_locked:
                g.lock(filler(g, 1, "BR"), 0)
            u = new(g, 0, cid("G-CB06/023"), "hand")
            base = g.card(u).power
            g._cc = None
            g.call(u, "FL")
            ti.settle(g)
            return g, u, base, drop

    def test_puts_a_drop_card_locked(self):
        g, u, base, drop = self._run(star_vader(3).id, False)
        lk = locked(g, 1)
        self.assertEqual(len(lk), 1, "one opponent's card on RC as a locked card")
        self.assertIn(lk[0], drop, "from their drop zone")
        self.assertEqual(sum(g.inst[x].face_down for x in g.p[0].damage), 1, "Counter Blast 1")
        self.assertEqual(g.power(u), base + 3000, "+3000 (one locked card only)")

    def test_two_locked(self):
        g, u, base, drop = self._run(star_vader(3).id, True)
        self.assertEqual(len(locked(g, 1)), 2)
        self.assertEqual(g.power(u), base + 6000, "two or more locked: +3000 more")

    def test_no_star_vader(self):
        other = find(lambda c: c.grade == 3 and c.is_unit and c.type != cdb.T_G and "Star-vader" not in c.name)
        g, u, base, drop = self._run(other.id, False)
        self.assertEqual(locked(g, 1), [])
        self.assertEqual(g.power(u), base)


class Basaltis(unittest.TestCase):
    """CB06-L2: G-CB06/003 + S01 #1"""

    def _run(self, code, pre_locked):
        with lab(code):
            g = game()
            messiah = find(lambda c: 62 in c.races and c.grade == 3 and c.is_unit and c.type != cdb.T_G)
            z = strided(g, code, messiah.id, up=1)
            ti.damage(g, 0, 2)
            theirs = [filler(g, 1, p) for p in ("FL", "FR", "BL")]
            if pre_locked:
                g.lock(theirs[2], 0)
            g._cc = None
            g.pending, g.phase = None, "battle_start"
            g._run()
            h0 = len(g.p[0].hand)
            g.apply(next(m for m in g._attack_moves(0) if m[1] == "VC" and not m[3]))
            ti.settle(g)
            return g, theirs, h0

    def test_unlock_and_lock(self):
        for code in ("G-CB06/003", "G-CB06/S01"):
            with self.subTest(code=code):
                g, theirs, h0 = self._run(code, True)
                self.assertEqual(sum(g.inst[x].face_down for x in g.p[0].damage), 1, "Counter Blast 1")
                self.assertFalse(g.inst[theirs[2]].locked, "the locked card was unlocked")
                self.assertEqual(len(locked(g, 0)) + len(locked(g, 1)), 2, "two rear-guards locked (two face-up G cards)")
                self.assertEqual(len(g.p[0].hand), h0 + 1, "unlocked one or more: draw")

    def test_nothing_to_unlock(self):
        g, theirs, h0 = self._run("G-CB06/003", False)
        self.assertEqual(len(locked(g, 0)) + len(locked(g, 1)), 2)
        self.assertEqual(len(g.p[0].hand), h0, "none unlocked: no draw")


class Crisis(unittest.TestCase):
    """CB06-L5: G-CB06/007 + S05 #1"""

    def test_retire_unlocked(self):
        for code in ("G-CB06/007", "G-CB06/S05"):
            with self.subTest(code=code), lab(code):
                g = game()
                ti.set_vg(g, 0, cid(code))
                a, b = filler(g, 1, "FL"), filler(g, 1, "FR")
                g.lock(a, 0)
                g.lock(b, 0)
                h0 = len(g.p[0].hand)
                g.unlock(a)
                ti.settle(g)
                self.assertEqual(g.zone_of(a), "drop", "that unlocked unit is retired")
                self.assertEqual(len(g.p[0].hand), h0 + 1, "retired: draw")
                g.unlock(b)
                ti.settle(g)
                self.assertEqual(g.zone_of(b), "circle", "only once this turn")

    def test_own_unlock_ignored(self):
        with lab("G-CB06/007"):
            g = game()
            ti.set_vg(g, 0, cid("G-CB06/007"))
            u = filler(g, 0, "FL")
            g.lock(u, 1)
            g.unlock(u)
            ti.settle(g)
            self.assertEqual(g.zone_of(u), "circle", "your own card unlocked: no ability")


class Deluge(unittest.TestCase):
    """CB06-L1 (hand) + damage put: G-CB06/002 #1"""

    def _run(self, chaos=True, opp_damage=0):
        with lab("G-CB06/002"):
            g = game()
            heart = find(lambda c: "Chaos" in c.name and c.grade == 3 and c.is_unit and c.type != cdb.T_G) if chaos else                 find(lambda c: c.grade == 3 and c.is_unit and c.type != cdb.T_G and "Chaos" not in c.name)
            z = strided(g, "G-CB06/002", heart.id, up=2)
            g.move(g.p[0].deck[0], "soul")
            ti.damage(g, 1, opp_damage)
            d_up = [u for u in g.p[1].damage]
            h1, h0, s0 = list(g.p[1].hand), len(g.p[0].hand), len(g.p[0].soul)
            used = act(g, z)
            return g, used, h1, h0, s0, d_up

    def test_two_locked_one_to_damage(self):
        g, used, h1, h0, s0, d0 = self._run()
        self.assertTrue(used)
        self.assertEqual(len(g.p[0].soul), s0 - 1, "Soul Blast 1")
        self.assertEqual(len(g.p[0].hand), h0 - 1, "discard 1")
        moved = [u for u in h1 if g.zone_of(u) != "hand"]
        self.assertEqual(len(moved), 2, "two cards left the opponent's hand")
        lk = locked(g, 1)
        self.assertEqual(len(lk), 1, "one stays on RC as a locked card")
        self.assertIn(lk[0], moved)
        dmg = [u for u in moved if g.zone_of(u) == "damage"]
        self.assertEqual(len(dmg), 1, "the other locked card went into the opponent's damage zone")
        self.assertTrue(g.inst[dmg[0]].face_down, "face down")

    def test_five_damage_both_stay(self):
        g, used, h1, h0, s0, d0 = self._run(opp_damage=5)
        self.assertEqual(len(locked(g, 1)), 2, "damage 5: no card into the damage zone")
        self.assertEqual(len(g.p[1].damage), 5)

    def test_no_chaos_heart(self):
        g, used, h1, h0, s0, d0 = self._run(chaos=False)
        self.assertEqual(locked(g, 1), [])
        self.assertTrue(all(g.zone_of(u) == "hand" for u in h1))


class Photosphere(unittest.TestCase):
    """CB06-L4 as an effect: G-CB06/024 #0"""

    def _run(self, messiah=True, hand=True):
        with lab("G-CB06/024"):
            g = game()
            vg = find(lambda c: 62 in c.races and c.grade == 3 and c.is_unit and c.type != cdb.T_G) if messiah else                 find(lambda c: 62 not in c.races and c.grade == 3 and c.is_unit and c.type != cdb.T_G)
            ti.set_vg(g, 0, vg.id)
            other = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G)
            gz(g, 0, other.id, False)                                   # GB1
            p = new(g, 0, cid("G-CB06/024"), "circle", "FL")
            if not hand:
                for u in list(g.p[0].hand):
                    g.move(u, "drop")
            h = list(g.p[0].hand)
            g._cc = None
            g.pending, g.phase = None, "battle_start"
            g._run()
            base = g.power(p)
            g.apply(next(m for m in g._attack_moves(0) if m[1] == "FL" and m[2] == "VC" and not m[3]))
            ti.settle(g)
            return g, p, h, base

    def test_put_locked_and_power(self):
        g, p, h, base = self._run()
        put = [u for u in h if g.zone_of(u) != "hand"]
        self.assertEqual(len(put), 1, "one hand card left the hand")
        self.assertEqual(locked(g, 0), put, "on your RC as a locked card")
        self.assertEqual(g.power(p), base + 9000, "+9000 that battle")

    def test_empty_hand(self):
        g, p, h, base = self._run(hand=False)
        self.assertEqual(g.power(p), base, "cannot pay: no power")
        self.assertEqual(locked(g, 0), [])

    def test_not_messiah(self):
        g, p, h, base = self._run(messiah=False)
        self.assertEqual(g.power(p), base)
        self.assertTrue(all(g.zone_of(u) == "hand" for u in h))


class Glendios(unittest.TestCase):
    """CB06-L1 (damage zone): G-CB06/004 + S02 #1"""

    def _run(self, code, opp_rg=0):
        with lab(code):
            g = game()
            z = strided(g, code, star_vader(3).id, up=0)
            ya = [new(g, 0, c.id, "circle", p) for c, p in zip(
                [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                 if "Я" in c.name and c.is_unit and c.type != cdb.T_G][:2], ("FL", "FR"))]
            for p in ("FL", "FR", "BL")[:opp_rg]:
                filler(g, 1, p)
            ti.damage(g, 1, 4)
            drop = [g.p[1].deck[k] for k in range(6)]
            for u in drop:
                g.move(u, "drop")
            dmg = list(g.p[1].damage)
            used = act(g, z)
            return g, used, ya, dmg, drop

    def test_damage_cards_locked_and_refilled(self):
        for code in ("G-CB06/004", "G-CB06/S02"):
            with self.subTest(code=code):
                g, used, ya, dmg, drop = self._run(code, opp_rg=2)
                self.assertTrue(used)
                self.assertTrue(all(g.zone_of(u) == "drop" for u in ya), "cost: two Я rear-guards retired")
                lk = locked(g, 1)
                self.assertEqual(len(lk), 3, "three open RCs: three damage cards put as locked cards")
                self.assertTrue(set(lk) <= set(dmg))
                refill = [u for u in drop if g.zone_of(u) == "damage"]
                self.assertEqual(len(refill), 3, "as many drop cards into the damage zone")
                self.assertFalse(any(g.inst[u].face_down for u in refill), "face up")
                self.assertEqual(len(g.p[1].damage), 4)
                self.assertEqual(g.p[1].keep_locked_turn, g.turn + 1, "locked cards stay locked in their next end phase")

    def test_damage_limits(self):
        g, used, ya, dmg, drop = self._run("G-CB06/004", opp_rg=0)
        self.assertEqual(len(locked(g, 1)), 4, "five open RCs, four damage cards: all four")
        self.assertEqual(sum(g.zone_of(u) == "damage" for u in drop), 4)


if __name__ == "__main__":
    unittest.main()
