"""g-gaps-8 2026-11-30: "when this unit is put into your deck from RC" (the Super's event 499 sub-event 22 / 0x2FA and 11 / 0x2FC)
= event 445 (this unit leaves the RC) + trigger filter 907 0x100 (its position is now the deck, ePosition 8), as G-TCB01's
_sub22 rows. Rows: sets/<set>/_data/super_hand.json (import_super.py maps them since g-gaps-8). Forced on the REAL cards:
G-CB07/031 #0 Schera, G-CB07/035 #1 Verne (GB2), G-BT13/046 #3 Cunning Brain, G-BT13/101 #1 Mecha Instructor (GB1).

Exe read (why the row works in game): FightActReturnDeck state 6 (sub_1400f1990) collects the act's records by position 8
(0x1400c8670, edx 8) and fires 166 / 169 / 287 / 445 per record (fire 445 at 0x1400f1d65); fire_event -> event_core_walk
0x140313200 walks position 8 (the deck) first, so a card already in the deck hears its own 445.

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps8_deck_from_rc_20261130
"""
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SETS = {"G-CB07": "g_cb07_divas_festa", "G-BT13": "g_bt13_ultimate_stride"}
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _mods = []
    for _s, _m in (("g_cb07_divas_festa", "vintage_g_cb07"), ("g_bt13_ultimate_stride", "vintage_g_bt13")):
        _cfg = json.loads((ROOT / "sets" / _s / "_data" / "run_set.json").read_text(encoding="utf-8"))
        _mods += _cfg.get("with", []) + [_m]
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_mods))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb                  # noqa: E402
from vgsim.tests import rowlab                   # noqa: E402
from vgsim.tests import test_interp as ti        # noqa: E402

TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
HAND = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    for code in ("G-CB07/031", "G-CB07/035", "G-BT13/046", "G-BT13/101"):
        if code not in BY:
            raise unittest.SkipTest(f"{code} not in the card cache (VGSIM_EXTRA_MODS)")
    for pre, s in SETS.items():
        HAND[pre] = json.loads((ROOT / "sets" / s / "_data" / "super_hand.json").read_text(encoding="utf-8"))


def spec(code, i):
    return HAND[code[:6]][code][str(i)]


def specs(code, i):
    return [TEXT] * i + [spec(code, i)]


def log(g, n=25):
    return "\n" + "\n".join(map(str, g.log_lines[-n:]))


def board(face_up_g=0, vg_is_g=False):
    """player 0's main phase, `face_up_g` face-up G units in the G zone (+ a G unit on VC when vg_is_g)"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    gus = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G]
    for k in range(face_up_g):
        z = g._new(gus[k].id, 0)
        g.p[0].gzone.append(z)
        g.inst[z].zone, g.inst[z].face_down = "gzone", False
    if vg_is_g:
        v = g._new(gus[face_up_g].id, 0)
        g.p[0].deck.insert(0, v)
        g.inst[v].zone = "deck"
        ti.set_vg(g, 0, gus[face_up_g].id)
    return g


def on_rc(g, code, pos="BL"):
    u = g.p[0].circles[pos]
    if u is not None:
        g.move(u, "drop")
    x = g._new(BY[code].id, 0)
    g.p[0].deck.insert(0, x)
    g.inst[x].zone = "deck"
    g.move(x, "circle", pos)
    return x


class Schera031(unittest.TestCase):
    """G-CB07/031 #0: CC1 + SC1 when put into the deck from RC (no GB, no cost)"""
    def _go(self, where):
        g = board()
        with rowlab.rows(ti.DB, BY["G-CB07/031"].id, specs("G-CB07/031", 0), keep=False):
            ti.damage(g, 0, 2, face_down=True)
            x = on_rc(g, "G-CB07/031")
            soul, fd = len(g.p[0].soul), sum(g.inst[u].face_down for u in g.p[0].damage)
            g.move(x, where)
            ti.settle(g)
            return g, len(g.p[0].soul) - soul, fd - sum(g.inst[u].face_down for u in g.p[0].damage)

    def test_deck_bottom(self):
        g, ds, cc = self._go("deck_bottom")
        self.assertEqual((ds, cc), (1, 1), "SC1 + CC1" + log(g))

    def test_deck_top(self):
        g, ds, cc = self._go("deck_top")
        self.assertEqual((ds, cc), (1, 1), "deck top counts too" + log(g))

    def test_drop_does_not_fire(self):
        g, ds, cc = self._go("drop")
        self.assertEqual((ds, cc), (0, 0), "retired: no fire" + log(g))

    def test_hand_does_not_fire(self):
        g, ds, cc = self._go("hand")
        self.assertEqual((ds, cc), (0, 0), "back to hand: no fire" + log(g))


class Verne035(unittest.TestCase):
    """G-CB07/035 #1 (GB2): a unit gets +5000; the header keyword is the only GB gate (no 'face-up G zone >= 2' condition)"""
    def _go(self, face_up_g, vg_is_g):
        g = board(face_up_g, vg_is_g)
        with rowlab.rows(ti.DB, BY["G-CB07/035"].id, specs("G-CB07/035", 1), keep=False):
            x = on_rc(g, "G-CB07/035")
            v = g.vg(0)
            p0 = g.power(v)
            g.move(x, "deck_bottom")
            ti.settle(g)
            return g, g.power(v) - p0

    def test_gb2_with_g_unit_on_vc(self):
        g, d = self._go(1, True)            # VC G unit + 1 face-up = GB2 (the old 0x470002 >= 2 condition refused this)
        self.assertEqual(d, 5000, "GB2 with a G unit on VC" + log(g))

    def test_gb1_refused(self):
        g, d = self._go(0, True)
        self.assertEqual(d, 0, "GB1 only" + log(g))

    def test_row_has_no_second_gb_gate(self):
        _, ab = rowlab.build(spec("G-CB07/035", 1), BY["G-CB07/035"].id, 1)
        self.assertEqual(ab.keyword, 16)
        self.assertFalse([c for st in ab.st for c in st.get("conditions", []) if c.get("kind") == 7], ab.st)


class CunningBrain046(unittest.TestCase):
    """G-BT13/046 #3: bind up to 3 from drop face up, a unit gets +10000 per face-up Cunning Brain in the bind zone"""
    def test_two_in_bind(self):
        g = board()
        cid = BY["G-BT13/046"].id
        with rowlab.rows(ti.DB, cid, specs("G-BT13/046", 3), keep=False):
            for _ in range(2):
                b = g._new(cid, 0)
                g.p[0].deck.insert(0, b)
                g.inst[b].zone = "deck"
                g.move(b, "bind")
                g.inst[b].face_down = False
            x = on_rc(g, "G-BT13/046")
            v = g.vg(0)
            p0 = g.power(v)
            g.move(x, "deck_bottom")
            ti.settle(g)
            self.assertIn(x, g.p[0].deck, "the card itself stays in the deck (not counted)")
            self.assertEqual(g.power(v) - p0, 20000, "+10000 x 2 face-up Cunning Brain" + log(g, 40))


class MechaInstructor101(unittest.TestCase):
    """G-BT13/101 #1 (GB1, cost: a hand card into the soul): bind one of your rear-guards face up and call it again"""
    def test_gb1_binds_and_calls(self):
        g = board(1)
        with rowlab.rows(ti.DB, BY["G-BT13/101"].id, specs("G-BT13/101", 1), keep=False):
            x = on_rc(g, "G-BT13/101")
            other = on_rc(g, "G-BT13/046", "FL")         # the rear-guard to bind and call again
            soul = len(g.p[0].soul)
            g.move(x, "deck_bottom")
            ti.settle(g)
            self.assertEqual(len(g.p[0].soul), soul + 1, "cost paid (hand -> soul)" + log(g, 40))
            self.assertEqual(g.zone_of(other), "circle", "bound face up, then called again" + log(g, 40))
            self.assertTrue(any("bind" in str(line).lower() for line in g.log_lines), "it was bound first" + log(g, 40))

    def test_gb0_refused(self):
        g = board(0)
        with rowlab.rows(ti.DB, BY["G-BT13/101"].id, specs("G-BT13/101", 1), keep=False):
            x = on_rc(g, "G-BT13/101")
            soul = len(g.p[0].soul)
            g.move(x, "deck_bottom")
            ti.settle(g)
            self.assertEqual(len(g.p[0].soul), soul, "no GB1: no cost, no effect" + log(g))


def _g8_rows():
    import importlib.util
    sp = importlib.util.spec_from_file_location("g8_bt13", ROOT / "sets" / "g_bt13_ultimate_stride" / "_data" / "g_gaps8_rows.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m.ROWS


class Laser094(unittest.TestCase):
    """G-BT13/094 #2 (GB1, CB1 + hand -> soul): search a non-grade 2 card with the charge ability and call it"""
    def _go(self, face_up_g):
        g = board(face_up_g)
        row = _g8_rows()["G-BT13/094"][2]
        with rowlab.rows(ti.DB, BY["G-BT13/094"].id, [TEXT, TEXT, row], keep=False):
            ti.damage(g, 0, 2)
            for u in g.p[0].damage:
                g.inst[u].face_down = False
            x = on_rc(g, "G-BT13/094")
            charge = sorted((c for c in ti.DB["cards"].values() if c.code.upper().startswith("G-BT13/")
                             and any(a.keyword == 63 for a in c.abilities) and c.is_unit), key=lambda c: c.id)
            for c in [next(c for c in charge if c.grade == 2), next(c for c in charge if c.grade != 2)]:
                u = g._new(c.id, 0)
                g.p[0].deck.insert(0, u)
                g.inst[u].zone = "deck"
            called_before = [u for u in g.p[0].circles.values() if u is not None]
            g.move(x, "deck_bottom")
            ti.settle(g)
            new = [u for u in g.p[0].circles.values() if u is not None and u not in called_before]
            return g, new

    def test_gb1_calls_a_charge_card(self):
        g, new = self._go(1)
        first = next(str(x) for x in g.log_lines if " calls " in str(x))   # later calls are the called card's own AUTO
        hit = [u for u in new if g.name(u) in first]
        self.assertTrue(hit, "Laser called a card" + log(g, 40))
        self.assertNotEqual(g.grade(hit[0]), 2, log(g, 40))
        self.assertTrue(any(a.keyword == 63 for a in g.card(hit[0]).abilities), "has the charge ability" + log(g, 40))

    def test_gb0_refused(self):
        g, new = self._go(0)
        self.assertEqual(new, [], log(g))


if __name__ == "__main__":
    unittest.main()
