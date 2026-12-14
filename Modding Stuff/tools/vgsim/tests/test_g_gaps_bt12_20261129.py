"""g-gaps 2026-11-29 (helper h-bt1x): forced tests of the hand rows in bench_ggaps/rows/g_bt12_dragon_kings_awakening.py
(each row is built with the build tool by rowlab and put on the real card of the set's vgsim overlay).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt12_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_bt12"
os.environ.setdefault("VGSIM_G_TEST", "1")
_mods = [m for m in os.environ.get("VGSIM_EXTRA_MODS", "").replace(";", ",").split(",") if m.strip()]
for _m in (MOD, "vintage_g_bt07"):                  # G-BT07: Chronofang Tiger (the vanguard 043 / 044 ask for)
    if _m not in _mods:
        _mods.append(_m)
os.environ["VGSIM_EXTRA_MODS"] = ",".join(_mods)

from vgsim import carddb as cdb                 # noqa: E402
from vgsim import engine as E                   # noqa: E402
from vgsim import force                         # noqa: E402
from vgsim.engine import RCS                    # noqa: E402
from vgsim.tests import test_interp as ti       # noqa: E402
from vgsim.tests import rowlab                  # noqa: E402
from vgsim.tests.test_rules import ability, step   # noqa: E402

SET = "g_bt12_dragon_kings_awakening"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rows_bt12", next(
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
    if "G-BT12/043" not in BY:
        raise unittest.SkipTest("the G-BT12 test mod is not built")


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
def vanilla(grade, not_name=None):
    return next(c.code for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and c.grade == grade and c.id < 17000
                and (not_name is None or not_name not in c.name) and not c.trigger and all(a.kind == 0 for a in c.abilities))



def all_picks(g, kind, moves):
    """answer every select with every card it offers (any number = all)"""
    if kind == "ab_select":
        return next((m for m in moves if m[0] == "pick"), None) or next((m for m in moves if m[0] != "pick"), None)
    return None


def card_with(pred):
    return next((c for c in ti.DB["cards"].values() if pred(c)), None)


def unit_card(grade, pred):
    return card_with(lambda c: c.is_unit and c.type != cdb.T_G and c.grade == grade and not c.trigger and pred(c))


def opp_has_status(g, name):
    return g.pstatus(1, name) is not None


class Luard(unittest.TestCase):
    """G-BT12/001 #1"""
    def _run(self, discard, ritual=7):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        z = g_card(g, 0, face_down=True, code="G-BT12/001")
        g.stride(0, z)
        ti.settle(g)
        g_card(g, 0)                                            # GB2: this G unit + one face-up G card
        for u in list(g.p[0].drop):
            g.move(u, "deck_bottom")
        for _ in range(ritual):
            new(g, 0, vanilla(1), "drop")
        rgs = [new(g, 0, vanilla(1), "circle", p) for p in ("FL", "FR")]
        for u in list(g.p[0].hand):
            g.move(u, "deck_bottom")
        hand = [new(g, 0, vanilla(2), "hand") for _ in range(3)]
        want = set(hand[:discard]) | set(rgs)
        new(g, 1, vanilla(3), "vc")
        crit0, drive0, p0 = g.crit(z), g.drive(z), g.power(z, battle_bonus=False)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g, only(*want))
        return g, z, rgs, hand, (crit0, drive0, p0)

    def test_three_discarded(self):
        with lab("G-BT12/001"):
            g, z, rgs, hand, (c0, d0, p0) = self._run(3)
            self.assertTrue(all(g.zone_of(u) == "drop" for u in rgs), "cost: two rear-guards retired" + log(g))
            self.assertTrue(all(g.zone_of(u) == "drop" for u in hand), "three discarded" + log(g))
            self.assertEqual(g.power(z, battle_bonus=False), p0 + 9000, log(g))
            self.assertEqual((g.crit(z), g.drive(z)), (c0 + 1, d0 + 1), log(g))
            self.assertEqual(g.pstatus(1, "guard_grade_ge")[0], 1, "no grade 1+ to GC" + log(g))

    def test_one_discarded(self):
        with lab("G-BT12/001"):
            g, z, rgs, hand, (c0, d0, p0) = self._run(1)
            self.assertEqual(g.power(z, battle_bonus=False), p0 + 3000, log(g))
            self.assertEqual((g.crit(z), g.drive(z)), (c0, d0), "one discarded: no bonus" + log(g))
            self.assertIsNone(g.pstatus(1, "guard_grade_ge"), log(g))

    def test_ritual_6_off(self):
        with lab("G-BT12/001"):
            g, z, rgs, hand, (c0, d0, p0) = self._run(3, ritual=6)
            self.assertTrue(all(g.zone_of(u) == "circle" for u in rgs), "Ritual 7 not met: no trigger" + log(g))
            self.assertEqual(g.power(z, battle_bonus=False), p0, log(g))


class Stollen(unittest.TestCase):
    """G-BT12/003 #1 and its SP twin S01"""
    def _run(self, code, n_sisters, option=0, pick_all=True):
        sister = unit_card(1, lambda c: "Battle Sister" in c.name)
        if sister is None:
            self.skipTest("no Battle Sister")
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        z = g_card(g, 0, face_down=True, code=code)
        g.stride(0, z)
        ti.settle(g)
        flip = g_card(g, 0, face_down=True, code=code)
        ti.damage(g, 0, 1)
        for p in ("FL", "FR", "BL")[:n_sisters]:
            new(g, 0, sister.id, "circle", p)
        top = [new(g, 0, vanilla(1)) for _ in range(5)][::-1]  # top[0] = the deck's top card
        soul0 = len(g.p[0].soul)

        def pick(g_, kind, moves):
            if kind == "ab_option":
                return next(m for m in moves if m == ("option", option))
            if kind == "ab_select" and g_.frames and g_.frames[-1].k == 2:
                return all_picks(g_, kind, moves) if pick_all else only()(g_, kind, moves)
            return None
        act(g, z, 1, pick)
        return g, z, flip, top, soul0

    def _check(self, code):
        with lab(code):
            g, z, flip, top, soul0 = self._run(code, 2)
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertFalse(g.inst[flip].face_down, "the same-name G card turned face up" + log(g))
            self.assertEqual(len(g.p[0].soul), soul0 + 1, "option 0: Soul Charge 1" + log(g))
            self.assertEqual(g.zone_of(top[0]), "soul", log(g))
            bottom = g.p[0].deck[:2]
            self.assertEqual(set(bottom), {top[1], top[2]}, "two Battle Sisters: the next two looked at, both to the bottom" + log(g))
            self.assertEqual(g.p[0].deck[-1], top[3], "the third card was not looked at" + log(g))

    def test_two_sisters(self):
        self._check("G-BT12/003")

    def test_sp_twin(self):
        self._check("G-BT12/S01")

    def test_no_soul_charge_option(self):
        with lab("G-BT12/003"):
            g, z, flip, top, soul0 = self._run("G-BT12/003", 1, option=1)
            self.assertEqual(len(g.p[0].soul), soul0, "option 1: no Soul Charge" + log(g))
            self.assertEqual(g.p[0].deck[0], top[0], "one Battle Sister: only the top card looked at, to the bottom" + log(g))
            self.assertEqual(g.p[0].deck[-1], top[1], log(g))

    def test_keep_on_top(self):
        with lab("G-BT12/003"):
            g, z, flip, top, soul0 = self._run("G-BT12/003", 2, pick_all=False)
            self.assertEqual(g.p[0].deck[-2:], [top[2], top[1]], "none chosen: both stay on top" + log(g))


class Sharl(unittest.TestCase):
    """G-BT12/011 #0"""
    def test_only_same_name_as_your_units(self):
        ran = unit_card(3, lambda c: "Ranunculus" in c.name)
        if ran is None:
            self.skipTest("no Ranunculus")
        with lab("G-BT12/011"):
            g = fresh()
            new(g, 0, ran.id, "vc")
            sh = new(g, 0, "G-BT12/011", "circle", "FL")
            mate = vanilla(1)
            new(g, 0, mate, "circle", "BL")
            other = vanilla(2)
            for k in range(7):
                new(g, 0, other if k else mate)                  # one card named as a unit, six others
            new(g, 1, vanilla(3), "vc")
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))

            def pick(g_, kind, moves):                          # prefer a card WITHOUT a field name, if it is offered
                if kind == "ab_select":
                    p = [m for m in moves if m[0] == "pick" and g_.zone_of(m[1]) != "circle"]
                    bad = [m for m in p if g_.card(m[1]).code == C(other).code]
                    return (bad or p or [None])[0] or next((m for m in moves if m[0] != "pick"), None)
                return None
            ti.settle(g, pick)
            called = [u for u in g.p[0].circles.values() if u is not None and u not in (sh, g.vg(0))
                      and g.card(u).code in (C(mate).code, C(other).code) and g.pos_of(u) != "BL"]
            self.assertEqual([g.card(u).code for u in called], [C(mate).code], "only the card named as a unit is offered" + log(g))

    def test_no_ranunculus_vanguard(self):
        with lab("G-BT12/011"):
            g = fresh()
            new(g, 0, vanilla(3), "vc")
            new(g, 0, "G-BT12/011", "circle", "FL")
            new(g, 1, vanilla(3), "vc")
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            ti.settle(g)
            self.assertNotIn("looks at the top 7", log(g), "no Ranunculus vanguard: no trigger" + log(g))


class Grizel(unittest.TestCase):
    """G-BT12/018 #0"""
    def _board(self):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        gr = new(g, 0, "G-BT12/018", "circle", "FL")
        other = new(g, 0, vanilla(1), "circle", "FR")
        new(g, 1, vanilla(3), "vc")
        for u in list(g.p[1].drop):
            g.move(u, "deck_bottom")
        d = new(g, 1, vanilla(1), "drop")
        return g, gr, other, d

    def test_attacked(self):
        with lab("G-BT12/018"):
            g, gr, other, d = self._board()
            g.tp = 1
            to_battle(g)
            g.apply(("attack", "VC", "FL", False))
            ti.settle(g)
            self.assertEqual(g.zone_of(d), "bind", "the opponent binds a card of their drop zone" + log(g))

    def _chosen(self, target):
        code = vanilla(3)
        with helper_row(code, 3, steps=[step(selects=[(0x3000E, 0x10001)], effects=[(1, 0x1b0000, 1000, 1)])]) as idx:
            g, gr, other, d = self._board()
            ov = g.vg(1)
            ov2 = new(g, 1, code, "vc")
            g.tp = 1
            act(g, ov2, idx, only(gr if target == "grizel" else other))
            return g, gr, other, d

    def test_chosen_by_opponent_effect(self):
        with lab("G-BT12/018"):
            g, gr, other, d = self._chosen("grizel")
            self.assertEqual(g.power(gr, battle_bonus=False), C("G-BT12/018").power + 1000, "the test ACT chose Grizel" + log(g))
            self.assertEqual(g.zone_of(d), "bind", log(g))

    def test_other_unit_chosen(self):
        with lab("G-BT12/018"):
            g, gr, other, d = self._chosen("other")
            self.assertEqual(g.power(other, battle_bonus=False), g.card(other).power + 1000, log(g))
            self.assertEqual(g.zone_of(d), "drop", "another unit was chosen: no bind" + log(g))


class Pulsar(unittest.TestCase):
    """G-BT12/022 #0"""
    def _run(self, top_card, opp=(3, 1)):
        zg3 = unit_card(3, lambda c: ZODIAC_RACE in (c.races or ()))
        if zg3 is None:
            self.skipTest("no Zodiac Time Beast grade 3")
        g = fresh()
        new(g, 0, zg3.id, "vc")
        new(g, 0, vanilla(1), "soul")
        pu = new(g, 0, "G-BT12/022", "hand")
        bound = new(g, 0, top_card)
        new(g, 1, vanilla(3), "vc")
        ou = [new(g, 1, vanilla(gr), "circle", p) for gr, p in zip(opp, ("FL", "FR"))]

        def pick(g_, kind, moves):                              # take the grade 3 rear-guard when it is offered
            if kind == "ab_select":
                p = [m for m in moves if m[0] == "pick" and m[1] in ou]
                return (sorted(p, key=lambda m: -g_.grade(m[1])) or [None])[0]
            return None
        g.call(pu, "BL")
        ti.settle(g, pick)
        return g, bound, ou

    def test_zodiac_grade_2(self):
        zg2 = unit_card(2, lambda c: ZODIAC_RACE in (c.races or ()))
        with lab("G-BT12/022"):
            g, bound, (g3, g1) = self._run(zg2.id)
            self.assertEqual(g.zone_of(bound), "bind", "the top card bound" + log(g))
            self.assertEqual(g.zone_of(g3), "circle", "grade 3 > 2: not offered" + log(g))
            self.assertEqual(g.zone_of(g1), "deck", "the grade 1 rear-guard to the bottom of the deck" + log(g))
            self.assertEqual(g.p[1].deck[0], g1)

    def test_zodiac_grade_3(self):
        zg3 = unit_card(3, lambda c: ZODIAC_RACE in (c.races or ()))
        with lab("G-BT12/022"):
            g, bound, (g3, g1) = self._run(zg3.id)
            self.assertEqual(g.zone_of(g3), "deck", "grade 3 <= 3" + log(g))

    def test_grade_0_zodiacs_in_pool(self):
        """the _close: a grade 0 Zodiac Time Beast does nothing; list how many the pool has"""
        n = [c.code for c in ti.DB["cards"].values() if c.is_unit and c.grade == 0 and ZODIAC_RACE in (c.races or ())]
        print("grade 0 Zodiac Time Beasts:", len(n), n[:8])

    def test_not_zodiac(self):
        with lab("G-BT12/022"):
            g, bound, (g3, g1) = self._run(C(vanilla(3)).id)
            self.assertEqual(g.zone_of(bound), "bind", log(g))
            self.assertEqual((g.zone_of(g3), g.zone_of(g1)), ("circle", "circle"), "not a Zodiac Time Beast" + log(g))


ZODIAC_RACE = 34


def chronofang():
    return card_with(lambda c: c.is_unit and c.type != cdb.T_G and "Chronofang" in c.name)


class Adadoapura(unittest.TestCase):
    """G-BT12/043 #0"""
    def _run(self, opp_rg):
        cf = chronofang()
        if cf is None:
            self.skipTest("no Chronofang")
        g = fresh()
        new(g, 0, cf.id, "vc")
        g_card(g, 0)                                            # GB1
        ti.damage(g, 0, 1)
        other = new(g, 0, vanilla(1), "circle", "FL")
        new(g, 0, vanilla(1))
        new(g, 0, vanilla(1))
        ad = new(g, 0, "G-BT12/043", "hand")
        new(g, 1, vanilla(3), "vc")
        o = new(g, 1, vanilla(1), "circle", "FL") if opp_rg else None
        hand0 = len(g.p[0].hand)
        g.call(ad, "FR")
        ti.settle(g)
        return g, ad, other, o, len(g.p[0].hand) - hand0

    def test_opponent_puts(self):
        with lab("G-BT12/043"):
            g, ad, other, o, dh = self._run(True)
            self.assertEqual(g.zone_of(other), "bind", "cost: the other rear-guard bound" + log(g))
            self.assertEqual(dh, -1 + 1, "called from hand, drew one" + log(g))
            self.assertEqual(g.power(ad, battle_bonus=False), C("G-BT12/043").power + 3000, log(g))
            self.assertEqual(g.zone_of(o), "deck", "the opponent's rear-guard to their deck" + log(g))
            self.assertEqual(face_down_damage(g, 0), 1, "it was put: no Counter Charge" + log(g))

    def test_opponent_did_not_put(self):
        with lab("G-BT12/043"):
            g, ad, other, o, dh = self._run(False)
            self.assertEqual(g.zone_of(other), "bind", log(g))
            self.assertEqual(face_down_damage(g, 0), 0, "nothing put: Counter Charge 1" + log(g))


class GearTiger(unittest.TestCase):
    """G-BT12/044 #0"""
    def _run(self, from_deck):
        cf = chronofang()
        if cf is None:
            self.skipTest("no Chronofang")
        st = step(effects=[(49, 0x190001, 0, 0)]) if from_deck else step(selects=[(0x40001, 0x10001)],
                                                                          effects=[(49, 0x1b0000, 0, 0)])
        with helper_row(cf.code, 3, steps=[st]) as idx:
            g = fresh()
            v = new(g, 0, cf.id, "vc")
            for _ in range(3):
                new(g, 0, vanilla(1))
            for u in list(g.p[0].hand):
                g.move(u, "deck_bottom")
            gt = new(g, 0, "G-BT12/044", None if from_deck else "hand")
            soul0 = len(g.p[0].soul)
            act(g, v, idx, only(gt))
            return g, gt, soul0

    def test_bound_from_hand(self):
        with lab("G-BT12/044"):
            g, gt, soul0 = self._run(False)
            self.assertEqual(g.zone_of(gt), "bind", log(g))
            self.assertEqual(len(g.p[0].bind), 2, "cost: the top card bound too" + log(g))
            self.assertEqual(len(g.p[0].soul), soul0 + 1, "Soul Charge 1" + log(g))

    def test_bound_from_deck(self):
        with lab("G-BT12/044"):
            g, gt, soul0 = self._run(True)
            self.assertEqual(g.zone_of(gt), "bind", "the test ACT bound it from the deck" + log(g))
            self.assertEqual((len(g.p[0].bind), len(g.p[0].soul)), (1, soul0), "from the deck: no trigger" + log(g))


class Lemone(unittest.TestCase):
    """G-BT12/048 #2"""
    def _run(self, copy_on_rc):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        x = vanilla(1)
        if copy_on_rc:
            new(g, 0, x, "circle", "FL")
        new(g, 0, vanilla(2), "drop")
        tops = [new(g, 0, vanilla(1)) for _ in range(2)]
        gx = new(g, 0, x, "hand")
        le = new(g, 0, "G-BT12/048", "hand")
        new(g, 1, vanilla(3), "vc")
        g.tp = 1
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        g.apply(("guard", gx))
        g.apply(("guard", le))
        ti.settle(g, lambda g_, k, m: next((x for x in m if x == ("pick", gx)), None) if k == "ab_select" else None)
        return g, gx, le, tops

    def test_same_name_unit(self):
        with lab("G-BT12/048"):
            g, gx, le, tops = self._run(True)
            self.assertEqual(len(g.p[0].drop), 0, "cost: the drop card to the deck" + log(g))
            self.assertEqual(set(g.p[0].gc), {gx, le, *tops}, "the top two called to GC" + log(g))

    def test_no_same_name_unit(self):
        with lab("G-BT12/048"):
            g, gx, le, tops = self._run(False)
            self.assertEqual(set(g.p[0].gc), {gx, le}, "no other same-name unit: no call" + log(g))


class Dreadmaster(unittest.TestCase):
    """G-BT12/074 #0"""
    def _run(self, nubatama=True, my_hand=0, opp_hand=3):
        nb = card_with(lambda c: c.is_unit and c.type != cdb.T_G and c.clan == 9 and not c.trigger
                       and all(a.kind == 0 for a in c.abilities))
        if nb is None:
            self.skipTest("no Nubatama")
        g = fresh()
        vg = new(g, 0, nb.id if nubatama else C(vanilla(3)).id, "vc")
        ti.damage(g, 0, 1)
        dm = new(g, 0, "G-BT12/074", "circle", "BC")
        for u in list(g.p[0].hand):
            g.move(u, "deck_bottom")
        for _ in range(my_hand):
            new(g, 0, vanilla(1), "hand")
        new(g, 1, vanilla(1), "vc")                             # a grade 1 vanguard: the boosted attack hits
        for u in list(g.p[1].hand):
            g.move(u, "deck_bottom")
        for _ in range(opp_hand):
            new(g, 1, vanilla(1), "hand")
        drop0 = len(g.p[1].drop)
        to_battle(g)
        g.apply(("attack", "VC", "VC", True))
        ti.finish_battle(g)
        return g, len(g.p[1].drop) - drop0

    def test_hits_smaller_hand(self):
        with lab("G-BT12/074"):
            g, dropped = self._run()
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(dropped, 1, "the opponent discarded one" + log(g))

    def test_hand_not_smaller(self):
        with lab("G-BT12/074"):
            g, dropped = self._run(my_hand=3)
            self.assertEqual((face_down_damage(g, 0), dropped), (0, 0), "your hand is not smaller: no trigger" + log(g))

    def test_boosted_not_nubatama(self):
        with lab("G-BT12/074"):
            g, dropped = self._run(nubatama=False)
            self.assertEqual((face_down_damage(g, 0), dropped), (0, 0), log(g))


class Hardrod(unittest.TestCase):
    """G-BT12/082 #1"""
    def _run(self, opp_drop):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        ti.damage(g, 0, 1, face_down=True)
        hr = new(g, 0, "G-BT12/082", "circle", "FL")
        new(g, 1, vanilla(3), "vc")
        for u in list(g.p[1].drop):
            g.move(u, "deck_bottom")
        d = [new(g, 1, vanilla(1), "drop") for _ in range(opp_drop)]
        act(g, hr, 1, only(hr))
        return g, hr, d

    def test_opponent_could_not_bind(self):
        with lab("G-BT12/082"):
            g, hr, d = self._run(0)
            self.assertTrue(g.inst[hr].rested, "cost: rest this unit" + log(g))
            self.assertEqual(face_down_damage(g, 0), 0, "Counter Charge 1" + log(g))
            self.assertEqual(g.power(hr, battle_bonus=False), C("G-BT12/082").power + 3000, "the thunderstrike unit +3000" + log(g))

    def test_opponent_binds(self):
        with lab("G-BT12/082"):
            g, hr, d = self._run(1)
            self.assertEqual(g.zone_of(d[0]), "bind", log(g))
            self.assertEqual(face_down_damage(g, 0), 1, "bound: no Counter Charge" + log(g))
            self.assertEqual(g.power(hr, battle_bonus=False), C("G-BT12/082").power, log(g))


if __name__ == "__main__":
    unittest.main()
