"""g-gaps 2026-11-29 (helper h-bt1x): forced tests of the hand rows in bench_ggaps/rows/g_bt11_demonic_advent.py
(each row is built with the build tool by rowlab and put on the real card of the set's vgsim overlay).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt11_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_bt11"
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

SET = "g_bt11_demonic_advent"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rows_bt11", next(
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
    if "G-BT11/033" not in BY:
        raise unittest.SkipTest("the G-BT11 test mod is not built")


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
def vanilla(grade, not_name="Blademaster"):
    return next(c.code for c in ti.DB["cards"].values() if c.reg == 2 and c.is_unit and c.grade == grade and c.id < 17000
                and not_name not in c.name and not c.trigger and all(a.kind == 0 for a in c.abilities))



from vgsim import interp as ip                  # noqa: E402

REST_RG = dict(steps=[step(selects=[(0x30001, 0x10001)], effects=[(1, 0x1b0000, 3000, 1), (94, 0x1b0000, 0, 0)])])
#                                                 test ACT: a rear-guard +3000 (so its power is not its original), then {REST} it


def all_picks(g, kind, moves):
    """answer every select with every card it offers (any number = all)"""
    if kind == "ab_select":
        return next((m for m in moves if m[0] == "pick"), None) or next((m for m in moves if m[0] != "pick"), None)
    return None


def blaze(g, i):
    """your vanguard becomes blazing: the blazing marker row (G-BT11/034 hidden row 2, keyword 54) given until end of turn"""
    v = g.vg(i)
    g.inst[v].granted.append([C("G-BT11/034").id, 2, ip.until_of(g, 1)])
    return v


def card_with(pred):
    return next((c for c in ti.DB["cards"].values() if pred(c)), None)


class AbdSalam(unittest.TestCase):
    """G-BT11/033 #1 and its SP twin S29"""
    def _run(self, code, attacker_pos="VC", opp_rgs=("FL", "FR")):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        new(g, 1, vanilla(3), "vc")
        ti.damage(g, 0, 1)
        for p in opp_rgs:
            new(g, 1, vanilla(1), "circle", p)
        abd = new(g, 0, code, "hand")
        g.tp = 1
        to_battle(g)
        g.apply(("attack", attacker_pos, "VC", False))
        self.assertEqual(g.pending[1], "guard", log(g))
        g.apply(("guard", abd))
        ti.settle(g)
        return g, abd

    def _check(self, code):
        with lab(code):
            g, abd = self._run(code)                            # FL FR taken: three open RCs
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(g.shield(abd), C(code).shield + 30000, "+10000 per open RC" + log(g))

    def test_three_open_rcs(self):
        self._check("G-BT11/033")

    def test_sp_twin(self):
        self._check("G-BT11/S29")

    def test_attacked_by_a_rear_guard(self):
        with lab("G-BT11/033"):
            g, abd = self._run("G-BT11/033", attacker_pos="FL")
            self.assertEqual(face_down_damage(g, 0), 0, "the attacker is not a vanguard: no trigger" + log(g))
            self.assertEqual(g.shield(abd), C("G-BT11/033").shield)


class Mbudi(unittest.TestCase):
    """G-BT11/034 #1 and its SP twin S30"""
    def setUp(self):
        self.bm = card_with(lambda c: "Dragonic Blademaster" in c.name and c.is_unit and c.grade == 3 and c.type != cdb.T_G)
        if self.bm is None:
            self.skipTest("no Dragonic Blademaster")

    def test_pool_blademasters(self):
        """the _close: every card named with Blademaster carries Dragonic Blademaster (name part 418)"""
        odd = [c.code for c in ti.DB["cards"].values() if "Blademaster" in c.name and "Dragonic Blademaster" not in c.name]
        self.assertEqual(odd, [])

    def _run(self, code, vg_code=None, blazing=True, extra_rgs=()):
        g = fresh()
        new(g, 0, vg_code or self.bm.code, "vc")
        for p in extra_rgs:
            new(g, 0, vanilla(1), "circle", p)
        g_card(g, 0)
        g_card(g, 0)                                            # Generation Break 2
        ti.damage(g, 0, 1)
        if blazing:
            blaze(g, 0)
        mb = new(g, 0, code, "circle", "FL")
        new(g, 1, vanilla(3), "vc")
        new(g, 1, vanilla(1), "circle", "FL")
        new(g, 1, vanilla(1), "circle", "BR")                  # three open RCs
        hand = len(g.p[0].hand)
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        return g, mb, len(g.p[0].hand) - hand

    def _check(self, code):
        with lab(code):
            g, mb, drew = self._run(code)
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(drew, 1, "draw a card" + log(g))
            self.assertEqual(g.power(mb, battle_bonus=False), C(code).power + 6000, "+2000 per open RC" + log(g))

    def test_blazing_blademaster(self):
        self._check("G-BT11/034")

    def test_sp_twin(self):
        self._check("G-BT11/S30")

    def test_printed_blaze_same_attack(self):
        """no forced marker: Mbudi's own Blaze row (#0, event 46) makes the vanguard blazing on this same attack
        (3 rear-guards vs 2), and #1 (event 12) then sees it"""
        with lab("G-BT11/034"):
            g, mb, drew = self._run("G-BT11/034", blazing=False, extra_rgs=("BL", "FR"))
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(drew, 1, log(g))
            self.assertEqual(g.power(mb, battle_bonus=False), C("G-BT11/034").power + 6000, log(g))

    def test_not_blazing(self):
        with lab("G-BT11/034"):
            g, mb, drew = self._run("G-BT11/034", blazing=False)
            self.assertEqual((face_down_damage(g, 0), drew), (0, 0), log(g))
            self.assertEqual(g.power(mb, battle_bonus=False), C("G-BT11/034").power)

    def test_blazing_other_name(self):
        with lab("G-BT11/034"):
            g, mb, drew = self._run("G-BT11/034", vg_code=vanilla(3))
            self.assertEqual((face_down_damage(g, 0), drew), (0, 0), "not a Blademaster: no trigger" + log(g))


class Jaugo(unittest.TestCase):
    """G-BT11/064 #2 (CONT)"""
    def _run(self, blazing, opp_back=("BL",)):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        g_card(g, 0)                                            # Generation Break 1
        if blazing:
            blaze(g, 0)
        j = new(g, 0, "G-BT11/064", "circle", "FL")
        new(g, 1, vanilla(3), "vc")
        new(g, 1, vanilla(1), "circle", "FL")                  # front row: not counted
        for p in opp_back:
            new(g, 1, vanilla(1), "circle", p)
        return g, j

    def test_blazing_open_back_row(self):
        with lab("G-BT11/064"):
            g, j = self._run(True)                              # BC BR open
            self.assertEqual(g.power(j, battle_bonus=False), C("G-BT11/064").power + 4000, log(g))
            g2, j2 = self._run(True, opp_back=())               # all three back-row RCs open
            self.assertEqual(g2.power(j2, battle_bonus=False), C("G-BT11/064").power + 6000, log(g2))

    def test_printed_blaze(self):
        """no forced marker: Jaugo's own Blaze row (#0) makes the vanguard blazing when a unit attacks (2 rear-guards vs 1)"""
        with lab("G-BT11/064"):
            g = fresh()
            new(g, 0, vanilla(3), "vc")
            g_card(g, 0)
            j = new(g, 0, "G-BT11/064", "circle", "FL")
            new(g, 0, vanilla(1), "circle", "BL")
            new(g, 1, vanilla(3), "vc")
            new(g, 1, vanilla(1), "circle", "FL")
            self.assertEqual(g.power(j, battle_bonus=False), C("G-BT11/064").power, "not blazing yet" + log(g))
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            ti.settle(g)
            self.assertEqual(g.power(j, battle_bonus=False), C("G-BT11/064").power + 6000, "blazing: 3 open back RCs" + log(g))

    def test_not_blazing(self):
        with lab("G-BT11/064"):
            g, j = self._run(False)
            self.assertEqual(g.power(j, battle_bonus=False), C("G-BT11/064").power, log(g))


class Agares(unittest.TestCase):
    """G-BT11/040 #1"""
    def _run(self, amon=True, soul=3):
        gu = card_with(lambda c: c.type == cdb.T_G and ("Amon" in c.name) == amon and any(a.kind == 8 for a in c.abilities))
        if gu is None:
            self.skipTest("no such G unit")
        g = fresh()
        ag = new(g, 0, "G-BT11/040", "vc")
        for u in list(g.p[0].soul):
            g.move(u, "drop")
        for _ in range(soul):
            new(g, 0, vanilla(1), "soul")
        for _ in range(10):
            new(g, 0, vanilla(1))                               # deck cards to soul-charge
        ti.damage(g, 0, 1)
        z = g_card(g, 0, face_down=True, code=gu.code)
        g.stride(0, z)
        ti.settle(g)
        self.assertEqual(g.vg(0), z, log(g))
        return g, ag

    def test_amon_strides(self):
        with lab("G-BT11/040"):
            g, ag = self._run(soul=3)
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(len(g.p[0].soul), 6, "three in the soul: Soul Charge three" + log(g))

    def test_other_g_unit_strides(self):
        with lab("G-BT11/040"):
            g, ag = self._run(amon=False, soul=3)
            self.assertEqual(face_down_damage(g, 0), 0, "not an Amon G unit: no trigger" + log(g))
            self.assertEqual(len(g.p[0].soul), 3, log(g))


class Ninnil(unittest.TestCase):
    """G-BT11/029 #1 and its SP twin S35"""
    def setUp(self):
        self.rev = card_with(lambda c: c.is_unit and c.grade == 3 and c.type != cdb.T_G and any(
            a.keyword == 69 for a in c.abilities))
        if self.rev is None:
            self.skipTest("no vanguard with the revelation ability")

    def _run(self, code, vg_code=None, rest_self=False):
        vg_code = vg_code or self.rev.code
        with helper_row(vg_code, 3, **REST_RG) as idx:
            g = fresh()
            vg = new(g, 0, vg_code, "vc")
            g_card(g, 0)                                        # Generation Break 1
            ti.damage(g, 0, 1)
            n = new(g, 0, code, "circle", "BL")
            other = new(g, 0, vanilla(1), "circle", "FL")
            act(g, vg, idx, only(n if rest_self else other))
            return g, n, other

    def _check(self, code):
        with lab(code):
            g, n, other = self._run(code)
            self.assertTrue(g.inst[other].rested, "the test ACT rested the other rear-guard" + log(g))
            self.assertEqual(face_down_damage(g, 0), 1, "CB1 paid" + log(g))
            self.assertEqual(g.power(n, battle_bonus=False), C(code).power + g.card(other).power,
                             "+ the rested unit's ORIGINAL power (not its +3000)" + log(g))

    def test_other_rear_guard_rested(self):
        self._check("G-BT11/029")

    def test_sp_twin(self):
        self._check("G-BT11/S35")

    def test_this_unit_rested(self):
        with lab("G-BT11/029"):
            g, n, other = self._run("G-BT11/029", rest_self=True)
            self.assertTrue(g.inst[n].rested, log(g))
            self.assertEqual(face_down_damage(g, 0), 0, "this unit is not 'other': no trigger" + log(g))

    def test_no_revelation_vanguard(self):
        with lab("G-BT11/029"):
            g, n, other = self._run("G-BT11/029", vg_code=vanilla(3))
            self.assertTrue(g.inst[other].rested, log(g))
            self.assertEqual(face_down_damage(g, 0), 0, log(g))
            self.assertEqual(g.power(n, battle_bonus=False), C("G-BT11/029").power)


class Daruma(unittest.TestCase):
    """G-BT11/083 #0"""
    def _run(self, choose=True):
        vg_code = vanilla(3)
        with helper_row(vg_code, 3, **STAND_RG) as idx:
            g = fresh()
            vg = new(g, 0, vg_code, "vc")
            g_card(g, 0)                                        # Generation Break 1
            d = new(g, 0, "G-BT11/083", "circle", "FL")
            t = new(g, 0, vanilla(1), "circle", "BL")          # the left column (FL / BL)
            far = new(g, 0, vanilla(1), "circle", "FR")
            new(g, 1, vanilla(3), "vc")
            opp_col = new(g, 1, vanilla(1), "circle", "FR")    # the opponent's right = facing your left
            opp_far = new(g, 1, vanilla(1), "circle", "FL")
            g.inst[t].rested = True
            hand = len(g.p[0].hand)
            act(g, vg, idx, lambda g_, k, m: (only(t)(g_, k, m) if not g_.frames or g_.frames[-1].holder == vg
                                              else (all_picks if choose else only())(g_, k, m)))
            self.assertFalse(g.inst[t].rested, "the test ACT stood the rear-guard" + log(g))
            return g, d, t, far, opp_col, opp_far, len(g.p[0].hand) - hand

    def test_stand_in_your_turn(self):
        with lab("G-BT11/083"):
            g, d, t, far, opp_col, opp_far, drew = self._run()
            self.assertEqual(g.zone_of(d), "drop", "cost: retire this unit" + log(g))
            self.assertEqual(g.power(t, battle_bonus=False), g.card(t).power + 2000, log(g))
            self.assertEqual(g.power(opp_col, battle_bonus=False), g.card(opp_col).power + 2000,
                             "the opponent's unit in that column" + log(g))
            self.assertEqual(g.power(far, battle_bonus=False), g.card(far).power, "other column" + log(g))
            self.assertEqual(g.power(opp_far, battle_bonus=False), g.card(opp_far).power, log(g))
            self.assertEqual(drew, 1, "one or more chosen: draw" + log(g))

    def test_none_chosen_no_draw(self):
        with lab("G-BT11/083"):
            g, d, t, far, opp_col, opp_far, drew = self._run(choose=False)
            self.assertEqual(g.zone_of(d), "drop", "cost paid" + log(g))
            self.assertEqual(g.power(t, battle_bonus=False), g.card(t).power, log(g))
            self.assertEqual(drew, 0, "none chosen: no draw" + log(g))


if __name__ == "__main__":
    unittest.main()
