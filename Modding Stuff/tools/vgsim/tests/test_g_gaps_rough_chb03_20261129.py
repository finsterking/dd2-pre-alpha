"""g-gaps ROUGH rows 2026-11-29/30 (helper h-rough-a): forced tests of bench_ggaps/rows/
g_chb03_rummy_labyrinth_under_the_moonlight_rough.py (each row built with the build tool by rowlab, put on the real card of
the G-CHB03 vgsim overlay in place of the built INEXACT row).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rough_chb03_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_chb03"
os.environ.setdefault("VGSIM_G_TEST", "1")
_mods = [m for m in os.environ.get("VGSIM_EXTRA_MODS", "").replace(";", ",").split(",") if m.strip()]
if MOD not in _mods:
    _mods.append(MOD)
os.environ["VGSIM_EXTRA_MODS"] = ",".join(_mods)

from vgsim import carddb as cdb                 # noqa: E402
from vgsim import engine as E                   # noqa: E402
from vgsim import force                         # noqa: E402
from vgsim.engine import RCS                    # noqa: E402
from vgsim.tests import test_interp as ti       # noqa: E402
from vgsim.tests import rowlab                  # noqa: E402

SET = "g_chb03_rummy_labyrinth_under_the_moonlight"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rough_chb03", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rough_rows.py", BENCH / "rows" / f"{SET}_rough.py") if q.exists()))   # the set's copy once integrated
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
    if "G-CHB03/017" not in BY:
        raise unittest.SkipTest("the G-CHB03 test mod is not built")


def C(code):
    return BY[code.upper()]


class lab:
    """the card `code` carries its ROWS / HIDDEN specs (a twin: its base card's) inside the block"""
    def __init__(self, code):
        self.c = C(code)
        self.code = R.TWINS.get(code, code)

    def __enter__(self):
        self.old = self.c.abilities
        rows = list(self.old)
        for i, spec in R.ROWS.get(self.code, {}).items():
            rows[i] = rowlab.build(merged(spec), self.c.id, i)[1]
        for k, spec in enumerate(R.HIDDEN.get(self.code, [])):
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


def log(g):
    return "\n" + "\n".join((g.log_lines or [])[-40:])


def card_with(pred):
    return next((c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c)), None)


def unit(grade=None, name=None, pred=lambda c: True):
    c = card_with(lambda c: c.is_unit and c.type != cdb.T_G and not c.trigger and (grade is None or c.grade == grade)
                  and (name is None or name in c.name) and pred(c))
    if c is None:
        raise unittest.SkipTest(f"no grade {grade} {name} unit")
    return c.id


def vanilla(grade):
    return unit(grade, pred=lambda c: c.reg == 2 and c.id < 17000 and all(a.kind == 0 for a in c.abilities)
                and "Nightmare Doll" not in c.name and "Silver Thorn" not in c.name)


def to_battle(g):
    g.pending, g.phase = None, "battle_start"
    g._run()


def all_picks(g, kind, moves):
    if kind == "ab_select":
        return next((m for m in moves if m[0] == "pick"), None) or next((m for m in moves if m[0] != "pick"), None)
    return None


def prefer(*uids):
    """pick these cards first, then the default"""
    want = set(uids)

    def p(g, kind, moves):
        if kind == "ab_select":
            return next((m for m in moves if m[0] == "pick" and m[1] in want), None)
        return None
    return p


def magia(c):
    return any(a.keyword == 28 for a in c.abilities)


class GunSalute(unittest.TestCase):
    """G-CHB03/017 #1: +5000 for EACH card put from the soul into the drop"""
    def _run(self, n_soul):
        g = fresh()
        z = new(g, 0, "G-CHB03/017", "vc")
        for u in list(g.p[0].soul):
            g.move(u, "deck_bottom")
        for _ in range(n_soul):
            new(g, 0, vanilla(1), "soul")
        new(g, 1, vanilla(3), "vc")
        p0 = g.power(z, battle_bonus=False)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        return g, z, p0

    def test_three(self):
        with lab("G-CHB03/017"):
            g, z, p0 = self._run(3)
            self.assertEqual(len(g.p[0].soul), 0, "the soul went to the drop" + log(g))
            self.assertEqual(g.power(z, battle_bonus=False), p0 + 15000, log(g))

    def test_one(self):
        with lab("G-CHB03/017"):
            g, z, p0 = self._run(1)
            self.assertEqual(g.power(z, battle_bonus=False), p0 + 5000, log(g))

    def test_empty_soul(self):
        with lab("G-CHB03/017"):
            g, z, p0 = self._run(0)
            self.assertEqual(g.power(z, battle_bonus=False), p0, "nothing put: no power" + log(g))


class Masher(unittest.TestCase):
    """G-CHB03/031 #0: +2000 for EACH card put into the soul"""
    def _run(self, grades):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        top = [new(g, 0, unit(gr, "Silver Thorn") if gr is not None else vanilla(1)) for gr in grades][::-1]
        soul0 = len(g.p[0].soul)
        u = new(g, 0, "G-CHB03/031", "hand")
        p0 = g.power(u, battle_bonus=False)
        g.call(u, "FL")
        ti.settle(g, all_picks)
        return g, u, p0, soul0, top

    def test_three_grades(self):
        with lab("G-CHB03/031"):
            g, u, p0, soul0, top = self._run([0, 1, 2])
            self.assertEqual(sum(g.zone_of(t) == "soul" for t in top), 3, "three Silver Thorn of different grades into the soul"
                             + str([(g.name(t), g.zone_of(t)) for t in top]) + log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0 + 6000, log(g))

    def test_one(self):
        with lab("G-CHB03/031"):
            g, u, p0, soul0, top = self._run([1, None, None])
            self.assertEqual(sum(g.zone_of(t) == "soul" for t in top), 1, log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0 + 2000, log(g))

    def test_none(self):
        with lab("G-CHB03/031"):
            g, u, p0, soul0, top = self._run([None, None, None])
            self.assertEqual(sum(g.zone_of(t) == "soul" for t in top), 0, log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0, "nothing into the soul: no power" + log(g))


class Lappin(unittest.TestCase):
    """G-CHB03/009 #1: SC1, +2000; then +3000 more if the soul-charged card has magia"""
    def _run(self, magia_top):
        g = fresh()
        new(g, 0, unit(None, "Harri"), "vc")
        u = new(g, 0, "G-CHB03/009", "circle", "FL")
        top = new(g, 0, unit(None, None, magia) if magia_top else vanilla(1))
        new(g, 1, vanilla(3), "vc")
        p0 = g.power(u, battle_bonus=False)
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        return g, u, p0, top

    def test_magia(self):
        with lab("G-CHB03/009"):
            g, u, p0, top = self._run(True)
            self.assertEqual(g.zone_of(top), "soul", "SC1" + log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0 + 5000, log(g))

    def test_no_magia(self):
        with lab("G-CHB03/009"):
            g, u, p0, top = self._run(False)
            self.assertEqual(g.zone_of(top), "soul", "SC1" + log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0 + 2000, "not magia: +2000 only" + log(g))


class Natalie(unittest.TestCase):
    """G-CHB03/040 #1: a second look when a Nightmare Doll went into the soul"""
    def _run(self, doll):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        ti.damage(g, 0, 2)
        u = new(g, 0, "G-CHB03/040", "circle", "FL")
        for _ in range(6):
            new(g, 0, vanilla(1))
        nd = new(g, 0, unit(None, "Nightmare Doll", lambda c: c.id != C("G-CHB03/040").id) if doll else vanilla(1))
        soul0 = len(g.p[0].soul)
        g._run()
        mv = ("act", u, g.inst[u].cid, 1)
        self.assertIn(mv, g.legal_moves(), log(g))
        g.apply(mv)
        ti.settle(g, prefer(nd))
        return g, u, nd, soul0

    def test_doll(self):
        with lab("G-CHB03/040"):
            g, u, nd, soul0 = self._run(True)
            self.assertEqual(g.zone_of(u), "soul", "cost: this unit into the soul" + log(g))
            self.assertEqual(g.zone_of(nd), "soul", log(g))
            self.assertEqual(len(g.p[0].soul), soul0 + 3, "Natalie + the doll + one from the second look" + log(g))

    def test_no_doll(self):
        with lab("G-CHB03/040"):
            g, u, nd, soul0 = self._run(False)
            self.assertEqual(len(g.p[0].soul), soul0 + 2, "no Nightmare Doll: no second look (the cost Natalie does "
                                                         "not count)" + log(g))


class Luquier(unittest.TestCase):
    """G-CHB03/008 + S05 #1: the stride grants row #3 to the vanguard"""
    def _check(self, code):
        gu = card_with(lambda c: c.type == cdb.T_G and "Silver Thorn" in c.name)
        if gu is None:
            self.skipTest("no Silver Thorn G unit")
        with lab(code):
            g = fresh()
            new(g, 0, code, "vc")
            z = new(g, 0, gu.id, "gzone", True)
            ti.damage(g, 0, 1)
            g.stride(0, z)
            ti.settle(g)
            self.assertIn((C(code).id, 3), [(cid, idx) for cid, idx, *_ in g.inst[z].granted] +
                          [(x[0], x[1]) for x in g.p[0].granted], log(g))
            st = new(g, 0, unit(1, "Silver Thorn"), "soul")
            p0 = g.power(st, battle_bonus=False)
            g.call(st, "FL")
            ti.settle(g)
            self.assertEqual(g.power(st, battle_bonus=False), p0 + 3000, "Silver Thorn placed from the soul: +3000" + log(g))

    def test_008(self):
        self._check("G-CHB03/008")

    def test_s05(self):
        self._check("G-CHB03/S05")


def none_pick(g, kind, moves):
    if kind == "ab_select":
        return next((m for m in moves if m[0] != "pick"), None)
    if kind == "ab_use":
        return next((m for m in moves if m != ("yes",)), None)
    return None


def hollow(c):
    return any(a.keyword == 30 for a in c.abilities)


class Demetria(unittest.TestCase):
    """G-CHB03/012 #0: only a LOWER grade Ghostie; the ability is lost only when a unit was called"""
    def _board(self):
        g = fresh()
        z = new(g, 0, "G-CHB03/012", "vc")
        for u in list(g.p[0].drop):
            g.move(u, "deck_bottom")
        return g, z

    def test_lower_grade_only(self):
        with lab("G-CHB03/012"):
            g, z = self._board()
            same = new(g, 0, unit(2, "Ghostie"), "drop")
            rg = new(g, 0, unit(2, None, lambda c: "Ghostie" not in c.name), "circle", "FL")
            g.retire(rg, by=0)
            ti.settle(g)
            self.assertEqual(g.zone_of(same), "drop", "a grade 2 Ghostie is not lower than the grade 2 retired unit" + log(g))
            low = new(g, 0, unit(1, "Ghostie"), "drop")
            rg2 = new(g, 0, unit(2, None, lambda c: "Ghostie" not in c.name), "circle", "FR")
            g.retire(rg2, by=0)
            ti.settle(g)
            self.assertEqual(g.zone_of(low), "circle", "a grade 1 Ghostie is called" + log(g))
            low2 = new(g, 0, unit(1, "Ghostie"), "drop")
            rg3 = new(g, 0, unit(2, None, lambda c: "Ghostie" not in c.name), "circle", "BL")
            g.retire(rg3, by=0)
            ti.settle(g)
            self.assertEqual(g.zone_of(low2), "drop", "the ability is lost after a call" + log(g))

    def test_declined_keeps_it(self):
        with lab("G-CHB03/012"):
            g, z = self._board()
            low = new(g, 0, unit(1, "Ghostie"), "drop")
            rg = new(g, 0, unit(2, None, lambda c: "Ghostie" not in c.name), "circle", "FL")
            g.retire(rg, by=0)
            ti.settle(g, none_pick)
            self.assertEqual(g.zone_of(low), "drop", log(g))
            rg2 = new(g, 0, unit(2, None, lambda c: "Ghostie" not in c.name), "circle", "FR")
            g.retire(rg2, by=0)
            ti.settle(g)
            self.assertEqual(g.zone_of(low), "circle", "not called the first time: the ability still works" + log(g))


class Dragut(unittest.TestCase):
    """G-CHB03/002 #1: as many calls as your rear-guards; one opponent retire per hollow unit called"""
    def _run(self, n_rg, hollow_drop, opp_rg=3):
        g = fresh()
        z = new(g, 0, "G-CHB03/002", "vc")
        gc = card_with(lambda c: c.type == cdb.T_G)
        for _ in range(2):
            new(g, 0, gc.id, "gzone", False)
        ti.damage(g, 0, 2)
        for u in list(g.p[0].drop):
            g.move(u, "deck_bottom")
        new(g, 0, vanilla(1), "hand")
        for p in ("FL", "FR", "BL", "BC")[:n_rg]:
            new(g, 0, vanilla(1), "circle", p)
        hc = unit(1, None, hollow) if hollow_drop else vanilla(1)
        drop = [new(g, 0, hc if i < 3 else vanilla(2), "drop") for i in range(5)]
        opp = [new(g, 1, vanilla(1), "circle", p) for p in ("FL", "FR", "BL")[:opp_rg]]
        self.hand0 = len(g.p[0].hand)
        g._run()
        mv = ("act", z, g.inst[z].cid, 1)
        self.assertIn(mv, g.legal_moves(), log(g))
        g.apply(mv)
        ti.settle(g, prefer(*drop[:3]))
        called = [u for u in drop if g.zone_of(u) == "circle"]
        return g, called, opp

    def test_two_hollow(self):
        with lab("G-CHB03/002"):
            g, called, opp = self._run(2, True)
            self.assertEqual(len(called), 2, "two rear-guards: two called" + log(g))
            self.assertEqual(sum(g.zone_of(u) == "drop" for u in opp), 2, "two hollow called: two retired" + log(g))
            self.assertEqual(len(g.p[0].hand), self.hand0 - 1, "one opponent rear-guard left: no draw" + log(g))

    def test_no_rear_guards(self):
        with lab("G-CHB03/002"):
            g, called, opp = self._run(0, True)
            self.assertEqual(len(called), 0, "no rear-guards: nothing called (count 0 is not 'all')" + log(g))

    def test_retire_all_then_draw(self):
        with lab("G-CHB03/002"):
            g, called, opp = self._run(2, True, opp_rg=1)
            self.assertEqual(len(called), 2, log(g))
            self.assertEqual(g.zone_of(opp[0]), "drop", "his or her only rear-guard retired" + log(g))
            self.assertEqual(len(g.p[0].hand), self.hand0 - 1 + 1, "discard 1 (cost), then no opponent rear-guard left: draw 1" + log(g))

    def test_no_hollow(self):
        with lab("G-CHB03/002"):
            g, called, opp = self._run(3, False)
            self.assertEqual(len(called), 3, log(g))
            self.assertEqual(sum(g.zone_of(u) == "drop" for u in opp), 0, "no hollow called: nothing retired" + log(g))


class Hesketh(unittest.TestCase):
    """G-CHB03/048 #1: only the card put from the deck top counts, not a Ghostie already in the drop"""
    def _run(self, ghostie_top):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        ti.damage(g, 0, 1)
        u = new(g, 0, "G-CHB03/048", "circle", "FL")
        g.inst[u].rested = True
        new(g, 0, unit(1, "Ghostie"), "drop")                 # a Ghostie already in the drop zone
        top = new(g, 0, unit(1, "Ghostie") if ghostie_top else vanilla(1))
        p0 = g.power(u, battle_bonus=False)
        g._run()
        mv = ("act", u, g.inst[u].cid, 1)
        self.assertIn(mv, g.legal_moves(), log(g))
        g.apply(mv)
        ti.settle(g)
        return g, u, top, p0

    def test_ghostie(self):
        with lab("G-CHB03/048"):
            g, u, top, p0 = self._run(True)
            self.assertEqual(g.zone_of(top), "drop", log(g))
            self.assertFalse(g.inst[u].rested, "{STAND}" + log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0 + 3000, log(g))

    def test_not_ghostie(self):
        with lab("G-CHB03/048"):
            g, u, top, p0 = self._run(False)
            self.assertEqual(g.zone_of(top), "drop", log(g))
            self.assertTrue(g.inst[u].rested, "the card put is not a Ghostie: no stand" + log(g))
            self.assertEqual(g.power(u, battle_bonus=False), p0, log(g))


class Matt(unittest.TestCase):
    """G-CHB03/054 #1: SC1 for one Ghostie put, CC1 more for two; Ghosties already in the drop do not count"""
    def _run(self, n_ghostie):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        ti.damage(g, 0, 2)
        for x in g.p[0].damage:
            g.inst[x].face_down = True
        u = new(g, 0, "G-CHB03/054", "circle", "FL")
        for _ in range(2):
            new(g, 0, unit(1, "Ghostie"), "drop")
        tops = [new(g, 0, unit(1, "Ghostie") if i < n_ghostie else vanilla(1)) for i in range(2)]
        soul0 = len(g.p[0].soul)
        g._run()
        mv = ("act", u, g.inst[u].cid, 1)
        self.assertIn(mv, g.legal_moves(), log(g))
        g.apply(mv)
        ti.settle(g)
        fd = sum(g.inst[x].face_down for x in g.p[0].damage)
        return g, u, tops, soul0, fd

    def test_two(self):
        with lab("G-CHB03/054"):
            g, u, tops, soul0, fd = self._run(2)
            self.assertTrue(all(g.zone_of(t) == "drop" for t in tops), log(g))
            self.assertEqual(len(g.p[0].soul), soul0 + 2, "this unit (cost) + SC1" + log(g))
            self.assertEqual(fd, 1, "CC1" + log(g))

    def test_one(self):
        with lab("G-CHB03/054"):
            g, u, tops, soul0, fd = self._run(1)
            self.assertEqual(len(g.p[0].soul), soul0 + 2, log(g))
            self.assertEqual(fd, 2, "one Ghostie: no CC" + log(g))

    def test_none(self):
        with lab("G-CHB03/054"):
            g, u, tops, soul0, fd = self._run(0)
            self.assertEqual(len(g.p[0].soul), soul0 + 1, "no Ghostie put: no SC (the drop's Ghosties do not count)" + log(g))
            self.assertEqual(fd, 2, log(g))


if __name__ == "__main__":
    unittest.main()
