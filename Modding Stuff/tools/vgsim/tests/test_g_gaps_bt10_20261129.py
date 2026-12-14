"""g-gaps 2026-11-29 (helper h-bt1x): forced tests of the hand rows in bench_ggaps/rows/g_bt10_raging_clash_of_the_blade_fangs.py
(each row is built with the build tool by rowlab and put on the real card of the set's vgsim overlay).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt10_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_bt10"
os.environ.setdefault("VGSIM_G_TEST", "1")
_mods = [m for m in os.environ.get("VGSIM_EXTRA_MODS", "").replace(";", ",").split(",") if m.strip()]
if MOD not in _mods:
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(_mods + [MOD])

from vgsim import carddb as cdb                 # noqa: E402
from vgsim import engine as E                   # noqa: E402
from vgsim import force                         # noqa: E402
from vgsim.engine import RCS                    # noqa: E402
from vgsim.tests import test_interp as ti       # noqa: E402
from vgsim.tests import rowlab                  # noqa: E402
from vgsim.tests.test_rules import ability, step   # noqa: E402

SET = "g_bt10_raging_clash_of_the_blade_fangs"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rows_bt10", next(
    q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py")
    if q.exists()))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
BY = {}
FLAGGED = json.loads((ROOT / "sets" / SET / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {})


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row go under the OWN entry's own sets"""
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    s = {**FLAGGED[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


def setUpModule():
    if MOD not in cdb.EXTRA_MODS:
        raise unittest.SkipTest(f"run this module alone: carddb was loaded without {MOD}")
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-BT10/022" not in BY:
        raise unittest.SkipTest("the G-BT10 test mod is not built")


def C(code):
    return BY[code.upper()]


class lab:
    """the card `code` carries its ROWS / HIDDEN specs (a twin: its base card's) inside the block; extra = {index: Ability}"""
    def __init__(self, code, extra=None, on=None):
        self.c = C(on or code)
        self.code = R.TWINS.get(code, code)
        self.extra = extra or {}

    def __enter__(self):
        self.old = self.c.abilities
        rows = list(self.old)
        for i, spec in R.ROWS.get(self.code, {}).items():
            rows[i] = rowlab.build(merged(spec), self.c.id, i)[1]
        for k, spec in enumerate(R.HIDDEN.get(self.code, [])):     # by row number, None = keep
            if spec is None:
                continue
            while len(rows) <= k:
                rows.append(rows[0])
            rows[k] = rowlab.build(merged(spec), self.c.id, k)[1]
        self.c.abilities = rows
        E._EVMAP.pop(self.c.id, None)
        return rows

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


class helper_row:
    """a test-only ability appended to a card of the db (the source of an effect)"""
    def __init__(self, code, kind, circles=(1,), **kw):
        self.c, self.kind, self.circles, self.kw = C(code), kind, circles, kw

    def __enter__(self):
        import dataclasses
        self.old = self.c.abilities
        self.index = len(self.old)
        a = dataclasses.replace(ability(self.index, self.kind, **self.kw), circles=tuple(self.circles))
        self.c.abilities = list(self.old) + [a]
        E._EVMAP.pop(self.c.id, None)
        return self.index

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def fresh():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    return g


def new(g, i, code, zone=None, pos=None):
    u = g._new(C(code).id if isinstance(code, str) else code, i)
    g.p[i].deck.append(u)                       # the top of the deck (deck[0] is the bottom)
    g.inst[u].zone = "deck"
    if zone == "circle":
        force._to_circle(g, u, pos)
    elif zone == "vc":
        force._set_vg(g, i, u)
    elif zone == "gzone":
        g.p[i].deck.remove(u)
        g.p[i].gzone.append(u)
        g.inst[u].zone, g.inst[u].face_down = "gzone", bool(pos)
    elif zone is not None:
        g.move(u, zone)
    return u


def g_card(g, i, face_down=False, code=None):
    cid = C(code).id if code else next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G and any(
        a.kind == 8 for a in c.abilities))
    return new(g, i, cid, "gzone", face_down)


def only(*uids):
    """answer selects with these cards only (then stop), everything else by the default"""
    want = set(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            for m in moves:
                if m[0] == "pick" and m[1] in want:
                    return m
            return next((m for m in moves if m[0] != "pick"), None)
        return None
    return p


def log(g):
    return "\n" + "\n".join((g.log_lines or [])[-40:])


def face_down_damage(g, i):
    return sum(1 for u in g.p[i].damage if g.inst[u].face_down)


def granted(g, u):
    return [(cid, idx) for cid, idx, _ in g.inst[u].granted]


def to_ride(g):
    g.turn, g.tp, g.pending, g.phase = 7, 0, None, "ride"
    g._run()


def to_battle(g):
    g.pending, g.phase = None, "battle_start"
    g._run()


def act(g, u, idx, pick=None):
    g._run()
    mv = ("act", u, g.inst[u].cid, idx)
    assert mv in g.legal_moves(), f"ACT #{idx} is not legal: {[m for m in g.legal_moves() if m[0] == 'act']}{log(g)}"
    g.apply(mv)
    ti.settle(g, pick)


STAND_RG = dict(steps=[step(selects=[(0x30001, 0x10001)], effects=[(17, 0x1b0000, 0, 0)])])     # test ACT: stand a rear-guard
GRADE3 = "BT04/008"            # Stern Blaukluger (grade 3, "Blau")


def other_g3(clan=None):
    return next(c.code for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and c.grade == 3 and "Blau" not in c.name
                and c.id < 17000 and not c.abilities)


def vanilla(grade, not_name="Blau"):
    return next(c.code for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and c.grade == grade and c.id < 17000
                and not_name not in c.name and not c.trigger and all(a.kind == 0 for a in c.abilities))


class Vollmond(unittest.TestCase):
    """G-BT10/022 #0"""
    def _ride(self, rider_code):
        g = fresh()
        vg = new(g, 0, "G-BT10/022", "vc")
        ti.damage(g, 0, 4)
        rider = new(g, 0, rider_code, "hand")
        to_ride(g)
        g.apply(("ride", rider))
        ti.settle(g)
        return g, vg, rider

    def test_blau_rides_it(self):
        with lab("G-BT10/022"):
            g, vg, rider = self._ride(GRADE3)
            self.assertEqual(g.vg(0), rider, log(g))
            self.assertEqual(face_down_damage(g, 0), 1, "Counter Blast 1 paid" + log(g))
            self.assertEqual(g.power(rider, battle_bonus=False), C(GRADE3).power + 10000, log(g))
            self.assertIn((C("G-BT10/022").id, 2), granted(g, rider), "the AUTO (hidden row 2) is given" + log(g))
            # the given AUTO: attacks a vanguard with three or more standing rear-guards: no sentinels to GC
            for pos in ("FL", "FR", "BL"):
                new(g, 0, vanilla(1), "circle", pos)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g)
            self.assertIsNotNone(g.pstatus(1, "no_g_sentinel"), "the opponent cannot call sentinels" + log(g))

    def test_other_name_rides_it(self):
        with lab("G-BT10/022"):
            g, vg, rider = self._ride(vanilla(3))
            self.assertEqual(g.vg(0), rider)
            self.assertEqual(face_down_damage(g, 0), 0, "not a Blau rider: no trigger" + log(g))
            self.assertEqual(g.power(rider, battle_bonus=False), g.card(rider).power)
            self.assertEqual(granted(g, rider), [])


class Venus(unittest.TestCase):
    """G-BT10/092 #0"""
    def _stand(self, vg_code):
        with helper_row(vg_code, 3, **STAND_RG) as idx:
            g = fresh()
            vg = new(g, 0, vg_code, "vc")
            g_card(g, 0)                                    # Generation Break 1
            venus = new(g, 0, "G-BT10/092", "circle", "BL")
            other = new(g, 0, vanilla(1), "circle", "FL")
            g.inst[venus].rested = g.inst[other].rested = True
            act(g, vg, idx, only(other))
            self.assertFalse(g.inst[other].rested, "the test ACT stood the other rear-guard" + log(g))
            return g, venus

    def test_stood_by_blau_vanguard(self):
        with lab("G-BT10/092"):
            g, venus = self._stand(GRADE3)
            self.assertFalse(g.inst[venus].rested, "Venus stands" + log(g))
            self.assertEqual(g.power(venus, battle_bonus=False), 7000 + 3000, log(g))

    def test_stood_by_another_vanguard(self):
        with lab("G-BT10/092"):
            g, venus = self._stand(vanilla(3))
            self.assertTrue(g.inst[venus].rested, "not a Blau vanguard: Venus stays at rest" + log(g))
            self.assertEqual(g.power(venus, battle_bonus=False), 7000)


class Uranus(unittest.TestCase):
    """G-BT10/038 #0"""
    def _board(self, vg_code):
        g = fresh()
        vg = new(g, 0, vg_code, "vc")
        ur = new(g, 0, "G-BT10/038", "circle", "FL")
        return g, vg, ur

    def _ride(self, vg_code, rider_code):
        g, vg, ur = self._board(vg_code)
        rider = new(g, 0, rider_code, "hand")
        to_ride(g)
        g.apply(("ride", rider))
        ti.settle(g)
        self.assertEqual(g.vg(0), rider, log(g))
        return g, ur

    def test_blau_rides_a_grade_3(self):
        with lab("G-BT10/038"):
            g, ur = self._ride(vanilla(3), GRADE3)
            self.assertEqual(g.power(ur, battle_bonus=False), 9000 + 5000, log(g))
            self.assertIn((C("G-BT10/038").id, 1), granted(g, ur), "the AUTO (hidden row 1) is given" + log(g))

    def test_other_name_rides_a_grade_3(self):
        with lab("G-BT10/038"):
            g, ur = self._ride(GRADE3, vanilla(3))
            self.assertEqual(g.power(ur, battle_bonus=False), 9000, "the new vanguard has no Blau" + log(g))
            self.assertEqual(granted(g, ur), [])

    def test_blau_rides_a_grade_2(self):
        with lab("G-BT10/038"):
            g, ur = self._ride(vanilla(2), GRADE3)
            self.assertEqual(g.power(ur, battle_bonus=False), 9000, "from a grade 2: no trigger" + log(g))

    def test_stride_on_blau(self):
        with lab("G-BT10/038"):
            g, vg, ur = self._board(GRADE3)
            z = g_card(g, 0, face_down=True)
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(g.vg(0), z, log(g))
            self.assertEqual(g.power(ur, battle_bonus=False), 9000 + 5000, "Stride on a Blau heart" + log(g))

    def test_stride_on_another_name(self):
        with lab("G-BT10/038"):
            g, vg, ur = self._board(vanilla(3))
            z = g_card(g, 0, face_down=True)
            g.stride(0, z)
            ti.settle(g)
            self.assertEqual(g.power(ur, battle_bonus=False), 9000, log(g))


class Cucumber(unittest.TestCase):
    """G-BT10/103 #0"""
    BLOOM = "G-BT10/043"            # a grade 1 or greater unit with the bloom ability (found in setUp)

    def setUp(self):
        self.bloom = next((c for c in ti.DB["cards"].values() if c.code.startswith("G-BT10/") and c.grade >= 1 and c.is_unit
                           and c.type != cdb.T_G and any((a.keyword & 0xFFFF) == 52 for a in c.abilities)), None)
        if self.bloom is None:
            self.skipTest("no bloom unit in the pool")

    def _call(self, code, drop_copy=True):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        cu = new(g, 0, "G-BT10/103", "circle", "BL")
        ti.damage(g, 0, 2)
        u = new(g, 0, code, "hand")
        copy = new(g, 0, code, "drop") if drop_copy else None
        new(g, 0, vanilla(1), "drop")
        g.call(u, "FL")
        ti.settle(g, only(copy) if copy else None)
        return g, cu, copy

    def test_bloom_unit_placed(self):
        with lab("G-BT10/103"):
            g, cu, copy = self._call(self.bloom.code)
            self.assertEqual(face_down_damage(g, 0), 1, "Counter Blast 1 paid" + log(g))
            self.assertEqual(g.zone_of(copy), "deck", "the same-name drop card went to the deck" + log(g))
            self.assertEqual(g.p[0].deck[0], copy, "to the bottom")
            self.assertEqual(g.power(cu, battle_bonus=False), 6000 + 3000, log(g))

    def test_no_same_name_card_in_the_drop(self):
        with lab("G-BT10/103"):
            g, cu, _ = self._call(self.bloom.code, drop_copy=False)
            self.assertEqual(len([u for u in g.p[0].drop]), 1, "the other drop card stays (not the same name)" + log(g))
            self.assertEqual(g.power(cu, battle_bonus=False), 6000, "nothing put: no power" + log(g))

    def test_unit_without_bloom(self):
        with lab("G-BT10/103"):
            g, cu, copy = self._call(vanilla(2))
            self.assertEqual(face_down_damage(g, 0), 0, "no bloom: no trigger" + log(g))
            self.assertEqual(g.zone_of(copy), "drop")
            self.assertEqual(g.power(cu, battle_bonus=False), 6000)


class PetitAce(unittest.TestCase):
    """G-BT10/096 #1"""
    def _act(self, target_code):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        g_card(g, 0)                                        # Generation Break 1
        ti.damage(g, 0, 1)
        ace = new(g, 0, "G-BT10/096", "circle", "BL")
        t = new(g, 0, target_code, "circle", "FL")
        g.inst[t].rested = True
        act(g, ace, 1, only(t))
        return g, ace, t

    def test_rush_unit(self):
        rush = next(c for c in ti.DB["cards"].values() if c.code.startswith("G-BT10/") and c.is_unit and c.type != cdb.T_G
                    and c.grade in (1, 2) and any((a.keyword & 0xFFFF) == 51 for a in c.abilities))
        with lab("G-BT10/096"):
            g, ace, t = self._act(rush.code)
            self.assertEqual(face_down_damage(g, 0), 1, "Counter Blast 1 paid" + log(g))
            self.assertFalse(g.inst[t].rested, "the chosen rear-guard stands" + log(g))
            self.assertEqual(g.power(t, battle_bonus=False), rush.power + 5000, "+ Petit Ace's power" + log(g))
            self.assertEqual(g.zone_of(ace), "drop", "Petit Ace is retired" + log(g))

    def test_unit_without_rush(self):
        code = vanilla(2)
        with lab("G-BT10/096"):
            g, ace, t = self._act(code)
            self.assertFalse(g.inst[t].rested, log(g))
            self.assertEqual(g.power(t, battle_bonus=False), C(code).power, "no rush: no power" + log(g))
            self.assertEqual(g.zone_of(ace), "drop")


class Katonslayer(unittest.TestCase):
    """G-BT10/077 #1 (+ the always-on hidden back-row row)"""
    def setUp(self):
        self.hy = [c for c in ti.DB["cards"].values() if "Hyakki" in c.name and c.is_unit and c.type != cdb.T_G]
        if not self.hy:
            self.skipTest("no Hyakki unit in the pool")

    def _place(self, katon_pos, where, code=None):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        k = new(g, 0, "G-BT10/077", "circle", katon_pos)
        ti.damage(g, 0, 2, face_down=True)
        new(g, 0, vanilla(1), "drop")
        code = code or next((c.code for c in self.hy if c.grade <= 2), self.hy[0].code)
        u = new(g, 0, code, "hand")
        if where == "VC":
            g3 = next((c.code for c in self.hy if c.grade == 3), None)
            if g3 is None:
                self.skipTest("no grade 3 Hyakki")
            g.move(u, "drop")
            u = new(g, 0, g3, "hand")
            to_ride(g)
            g.apply(("ride", u))
        else:
            g.call(u, where)
        ti.settle(g)
        return g, k

    def _did(self, g, k):
        return g.zone_of(k) == "soul" and face_down_damage(g, 0) == 1 and len(g.p[0].drop) == 0

    def test_front_row(self):
        with lab("G-BT10/077"):
            g, k = self._place("FL", "FR")
            self.assertTrue(self._did(g, k), "front row + front row: into soul, drop card to the deck, Counter Charge 1" + log(g))

    def test_front_row_and_vanguard(self):
        with lab("G-BT10/077"):
            g, k = self._place("FL", "VC")
            self.assertEqual(g.zone_of(k), "soul", "the VC is in the front row" + log(g))
            self.assertEqual(face_down_damage(g, 0), 1, log(g))

    def test_back_row(self):
        with lab("G-BT10/077"):
            g, k = self._place("BL", "BR")
            self.assertTrue(self._did(g, k), "back row + back row" + log(g))

    def test_other_row(self):
        with lab("G-BT10/077"):
            g, k = self._place("FL", "BR")
            self.assertEqual(g.zone_of(k), "circle", "front row + back row: no trigger" + log(g))
            self.assertEqual(face_down_damage(g, 0), 2)
            g, k = self._place("BL", "FR")
            self.assertEqual(g.zone_of(k), "circle", "back row + front row: no trigger" + log(g))

    def test_other_name(self):
        with lab("G-BT10/077"):
            g, k = self._place("FL", "FR", code=vanilla(1, not_name="Hyakki"))
            self.assertEqual(g.zone_of(k), "circle", "no Hyakki: no trigger" + log(g))


class Garmore(unittest.TestCase):
    """G-BT10/004 #1 and its SP twin S02"""
    def _act(self, code, n_beasts):
        beasts = [c for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and 55 in (c.races or ()) and c.type != cdb.T_G]
        others = [c for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and 55 not in (c.races or ()) and c.id < 17000
                  and c.type != cdb.T_G]
        if not beasts:
            self.skipTest("no High Beast in the pool")
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        z = g_card(g, 0, face_down=True, code=code)
        g_card(g, 0)                                        # a face-up G card: Generation Break 2 with the G unit on VC
        g.stride(0, z)
        ti.settle(g)
        new(g, 0, vanilla(1), "drop")
        units = [new(g, 0, vanilla(1), "circle", pos) for pos in RCS]
        for k in range(6):                                  # the top six: n High Beasts, the rest others
            new(g, 0, (beasts[k % len(beasts)] if k < n_beasts else others[k]).id)
        before = {u: g.power(u, battle_bonus=False) for u in units + [z]}
        act(g, z, 1)
        return g, z, before

    def _check(self, code, n, crit):
        with lab(code):
            g, z, before = self._act(code, n)
            got = [u for u, p in before.items() if g.power(u, battle_bonus=False) == p + 4000]
            self.assertEqual(len(g.p[0].drop), 0, "cost: the drop card went to the deck" + log(g))
            self.assertEqual(len(got), n, f"{n} High Beasts revealed: {n} units +4000" + log(g))
            self.assertEqual(g.crit(z), 1 + crit, log(g))

    def test_four_high_beasts(self):
        self._check("G-BT10/004", 4, 1)

    def test_two_high_beasts(self):
        self._check("G-BT10/004", 2, 0)

    def test_sp_twin(self):
        self._check("G-BT10/S02", 4, 1)


class Selfina(unittest.TestCase):
    """G-BT10/010 #1 and its SP twin S08"""
    def _act(self, code, face_up_copies):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        z = g_card(g, 0, face_down=True, code=code)
        g.stride(0, z)
        ti.settle(g)
        ti.damage(g, 0, 1)
        for _ in range(face_up_copies):
            g_card(g, 0, code=code)
        g_card(g, 0, face_down=True, code=code)            # the cost turns this one face up
        a, b = vanilla(1), vanilla(2)
        ra, rb = new(g, 0, a, "circle", "FL"), new(g, 0, b, "circle", "FR")
        copies = [new(g, 0, a), new(g, 0, b), new(g, 0, a)]
        act(g, z, 1)
        return g, z, (ra, rb), copies

    def _check(self, code):
        with lab(code):
            g, z, (ra, rb), copies = self._act(code, 1)     # two face-up Selfina after the cost
            self.assertEqual(face_down_damage(g, 0), 1, "Counter Blast 1 paid" + log(g))
            self.assertEqual(sum(not g.inst[u].face_down for u in g.p[0].gzone), 2, "the cost turned a G card face up" + log(g))
            for u in (ra, rb):
                self.assertEqual(g.power(u, battle_bonus=False), g.card(u).power + 2000, log(g))
            called = [u for u in copies if g.zone_of(u) == "circle"]
            self.assertEqual(len(called), 2, "two same-name cards called from the deck" + log(g))
            self.assertEqual(len({g.pos_of(u) for u in called}), 2, "to separate RC")
            self.assertEqual(g.crit(z), 2, "two called: critical +1" + log(g))

    def test_two_face_up(self):
        self._check("G-BT10/010")

    def test_sp_twin(self):
        self._check("G-BT10/S08")

    def test_one_face_up(self):
        with lab("G-BT10/010"):
            g, z, (ra, rb), copies = self._act("G-BT10/010", 0)    # one face-up G card after the cost
            up = [u for u in (ra, rb) if g.power(u, battle_bonus=False) == g.card(u).power + 2000]
            self.assertEqual(len(up), 1, "one face-up G card: one rear-guard" + log(g))
            called = [u for u in copies if g.zone_of(u) == "circle"]
            self.assertEqual(len(called), 1, log(g))
            self.assertEqual(g.card(called[0]).name, g.card(up[0]).name, "the same name as the chosen unit")
            self.assertEqual(g.crit(z), 1, "one called: no critical" + log(g))


class Victor(unittest.TestCase):
    """G-BT10/002 #1"""
    def _attack(self, n_rg, hand=5):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        z = g_card(g, 0, face_down=True, code="G-BT10/002")
        g.stride(0, z)
        ti.settle(g)
        for _ in range(3):
            g_card(g, 0)                                    # three face-up G cards
        ti.damage(g, 0, 3)
        for u in list(g.p[0].hand):
            g.move(u, "deck_bottom")
        for _ in range(hand):
            new(g, 0, vanilla(1), "hand")
        rgs = [new(g, 0, vanilla(1), "circle", pos) for pos in RCS[:n_rg]]
        for u in rgs:
            g.inst[u].rested = True
        to_battle(g)
        self.drop0 = len(g.p[0].drop)
        g.apply(("attack", "VC", "VC", False))
        ti.finish_battle(g)
        ti.settle(g)
        return g, z, rgs

    def test_three_stood_three_discarded(self):
        with lab("G-BT10/002"):
            g, z, rgs = self._attack(3)
            if g.winner is not None:
                self.skipTest("the fight ended")
            self.assertTrue(all(not g.inst[u].rested for u in rgs), "three rear-guards stood" + log(g))
            self.assertEqual(len(g.p[0].drop) - self.drop0, 1 + 3, "the cost's card + three discarded" + log(g))
            self.assertEqual(face_down_damage(g, 0), 2 - 1, "Counter Blast 2, Counter Charge 1" + log(g))
            self.assertFalse(g.inst[z].rested, "this unit stands" + log(g))

    def test_two_stood(self):
        with lab("G-BT10/002"):
            g, z, rgs = self._attack(2)
            if g.winner is not None:
                self.skipTest("the fight ended")
            self.assertTrue(all(not g.inst[u].rested for u in rgs), log(g))
            self.assertEqual(len(g.p[0].drop) - self.drop0, 1, "only two stood: only the cost's card discarded" + log(g))
            self.assertEqual(face_down_damage(g, 0), 2, "no Counter Charge" + log(g))
            self.assertTrue(g.inst[z].rested, "this unit stays at rest" + log(g))


if __name__ == "__main__":
    unittest.main()
