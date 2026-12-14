"""g-gaps ROUGH rows 2026-11-29/30 (helper h-rough-a): forced tests of bench_ggaps/rows/
g_chb01_try3_next_rough.py (each row built with the build tool by rowlab, put on the real card of
the G-CHB01 vgsim overlay in place of the built INEXACT row).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rough_chb01_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_chb01"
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

SET = "g_chb01_try3_next"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rough_chb01", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rough_rows.py", BENCH / "rows" / f"{SET}_rough.py") if q.exists()))   # the set's copy once integrated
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
    if "G-CHB01/001" not in BY:
        raise unittest.SkipTest("the G-CHB01 test mod is not built")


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



def g_unit(g, code, n_face_up):
    new(g, 0, vanilla(3), "vc")
    z = new(g, 0, code, "gzone", True)
    gc = card_with(lambda c: c.type == cdb.T_G and c.code != code)
    for _ in range(n_face_up):
        new(g, 0, gc.id, "gzone", False)
    g.stride(0, z)
    ti.settle(g)
    return z


def brave(c):
    return any(a.keyword == 57 for a in c.abilities)


class BraveLancer(unittest.TestCase):
    """G-CHB01/001 #1: one discard for EACH unit called"""
    def _run(self, n_brave, n_hand):
        g = fresh()
        z = g_unit(g, "G-CHB01/001", 3)
        ti.damage(g, 0, 1)
        for u in list(g.p[0].hand):
            g.move(u, "deck_bottom")
        hand = [new(g, 0, vanilla(2), "hand") for _ in range(n_hand)]
        bc = unit(None, None, brave)
        braves = [new(g, 0, bc) for _ in range(n_brave)]
        new(g, 1, vanilla(3), "vc")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g, all_picks)
        called = [u for u in braves if g.zone_of(u) == "circle"]
        return g, hand, called

    def test_three_called_four_in_hand(self):
        with lab("G-CHB01/001"):
            g, hand, called = self._run(3, 4)
            self.assertEqual(len(called), 3, log(g))
            self.assertEqual(sum(g.zone_of(u) == "drop" for u in hand), 3, "three called: three discarded" + log(g))

    def test_three_called_two_in_hand(self):
        with lab("G-CHB01/001"):
            g, hand, called = self._run(3, 2)
            self.assertEqual(len(called), 3, log(g))
            self.assertEqual(sum(g.zone_of(u) == "drop" for u in hand), 2, "fewer in hand: the whole hand" + log(g))

    def test_one_called(self):
        with lab("G-CHB01/001"):
            g, hand, called = self._run(1, 4)
            self.assertEqual(len(called), 1, log(g))
            self.assertEqual(sum(g.zone_of(u) == "drop" for u in hand), 1, "one called: one discarded" + log(g))


class Inverno(unittest.TestCase):
    """G-CHB01/003 #1: normal units from RC AND the drop zone"""
    def _run(self, n_rc, n_drop):
        g = fresh()
        z = g_unit(g, "G-CHB01/003", 0)
        for u in list(g.p[0].drop) + list(g.p[0].soul):
            g.move(u, "deck_bottom")
        new(g, 0, card_with(lambda c: c.is_unit and c.type != cdb.T_G and c.trigger).id, "soul")   # SB1: not a normal unit
        ti.damage(g, 0, 2)
        for u in g.p[0].damage:
            g.inst[u].face_down = True
        rcs = [new(g, 0, vanilla(1), "circle", p) for p in ("FL", "FR", "BL")[:n_rc]]
        drop = [new(g, 0, vanilla(2), "drop") for _ in range(n_drop)]
        soul0, fd0 = len(g.p[0].soul), sum(g.inst[u].face_down for u in g.p[0].damage)
        g._run()
        mv = ("act", z, g.inst[z].cid, 1)
        self.assertIn(mv, g.legal_moves(), log(g))
        g.apply(mv)
        ti.settle(g, all_picks)
        return g, rcs, drop, soul0, fd0

    def test_five_from_rc_and_drop(self):
        with lab("G-CHB01/003"):
            g, rcs, drop, soul0, fd0 = self._run(2, 3)
            self.assertTrue(all(g.zone_of(u) == "deck" for u in rcs + drop), "two rear-guards + three drop cards to the deck" + log(g))
            self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), fd0 - 1, "CC1" + log(g))
            self.assertEqual(len(g.p[0].soul), soul0 - 1 + 1, "SB1 paid, SC1" + log(g))

    def test_four_no_bonus(self):
        with lab("G-CHB01/003"):
            g, rcs, drop, soul0, fd0 = self._run(1, 3)
            self.assertTrue(all(g.zone_of(u) == "deck" for u in rcs + drop), log(g))
            self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), fd0, "four returned: no CC" + log(g))
            self.assertEqual(len(g.p[0].soul), soul0 - 1, "no SC" + log(g))


class LinearFeed(unittest.TestCase):
    """G-CHB01/016 #1: the two Chronojet cards are the COST"""
    def _board(self, n_jet):
        g = fresh()
        new(g, 0, vanilla(3), "vc")
        u = new(g, 0, "G-CHB01/016", "circle", "FL")
        for x in list(g.p[0].hand):
            g.move(x, "deck_bottom")
        jc = unit(None, "Chronojet")
        jets = [new(g, 0, jc, "hand") for _ in range(n_jet)]
        other = new(g, 0, vanilla(1), "hand")
        for _ in range(5):
            new(g, 0, vanilla(2))
        g._run()
        return g, u, jets, other

    def test_cost_paid(self):
        with lab("G-CHB01/016"):
            g, u, jets, other = self._board(2)
            mv = ("act", u, g.inst[u].cid, 1)
            self.assertIn(mv, g.legal_moves(), log(g))
            n_deck = len(g.p[0].deck)
            g.apply(mv)
            ti.settle(g, all_picks)
            self.assertEqual(len(g.p[0].hand), 3, "two put back, two drawn" + log(g))
            self.assertEqual(len(g.p[0].deck), n_deck, "+2 back -2 drawn" + log(g))
            self.assertIn(other, g.p[0].hand, log(g))

    def test_one_jet_cannot_pay(self):
        with lab("G-CHB01/016"):
            g, u, jets, other = self._board(1)
            self.assertNotIn(("act", u, g.inst[u].cid, 1), g.legal_moves(), "one Chronojet: the cost cannot be paid" + log(g))


if __name__ == "__main__":
    unittest.main()
