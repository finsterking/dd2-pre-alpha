"""g-gaps 2026-11-29 (helper h-bt1x): forced tests of the hand rows in bench_ggaps/rows/g_bt03_sovereign_star_dragon.py
(each row is built with the build tool by rowlab and put on the real card of the set's vgsim overlay).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt03_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path

MOD = "vintage_g_bt03"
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

SET = "g_bt03_sovereign_star_dragon"
BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
_spec = importlib.util.spec_from_file_location("ggaps_rows_bt03", next(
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
    if "G-BT03/018" not in BY:
        raise unittest.SkipTest("the G-BT03 test mod is not built")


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



class Keios(unittest.TestCase):
    """G-BT03/018 #1"""
    def _attack(self, target):
        g = fresh()
        k = new(g, 0, "G-BT03/018", "vc")
        new(g, 1, vanilla(3), "vc")
        new(g, 1, vanilla(1), "circle", "FL")
        p0 = g.power(k, battle_bonus=False)
        to_battle(g)
        g.apply(("attack", "VC", target, False))
        ti.settle(g)
        return g, k, p0

    def test_attacks_a_vanguard(self):
        with lab("G-BT03/018"):
            g, k, p0 = self._attack("VC")
            self.assertEqual(g.power(k, battle_bonus=False), p0 + 2000, log(g))
            ti.finish_battle(g)
            self.assertEqual(g.power(k, battle_bonus=False), p0, "until end of that battle" + log(g))

    def test_attacks_a_rear_guard(self):
        with lab("G-BT03/018"):
            g, k, p0 = self._attack("FL")
            self.assertEqual(g.power(k, battle_bonus=False), p0, "not a vanguard: no trigger" + log(g))


if __name__ == "__main__":
    unittest.main()
