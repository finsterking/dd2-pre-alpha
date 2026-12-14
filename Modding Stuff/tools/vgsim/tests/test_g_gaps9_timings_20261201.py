"""g-gaps-9 2026-12-01: forced tests of the event-499 one-card timings, on the REAL cards with the hand rows of
sets/g_bt13_ultimate_stride/_data/g_gaps9_rows.py and sets/g_cb07_divas_festa/_data/g_gaps9_rows.py (built by the build tool's own
build_ability through rowlab, so modtool's shared GB / Counter Charge rules apply as in a set build).

  077 Fire Chase Dragon   retail event 226 (exe dispatcher case 0x1402d5d74; vgsim never fired 226 before g-gaps-9) + filter 917
  078 Heavy Arzene #1     retail event 202 + trigger filter 8 62 on the source (your vanguard has Engorge)
  079 Savage Ranger       gc1.c 915 + marker 0x103 (your OTHER unit, g-gaps-9 dispatch) + trigger filter 907 0x2 (on VC)
  CB07/012 Elly #2        gc1.c event 1967 (into the G zone face up, g-gaps-9) on circle 23, 1957 turns it face down

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps9_timings_20261201
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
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
R = {}


def _rows(setdir):
    spec = importlib.util.spec_from_file_location(f"g9_{setdir}", ROOT / "sets" / setdir / "_data" / "g_gaps9_rows.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    for code in ("G-BT13/077", "G-BT13/078", "G-BT13/079", "G-CB07/012"):
        if code not in BY:
            raise unittest.SkipTest(f"{code} not in the card cache (VGSIM_EXTRA_MODS)")
    R["bt13"], R["cb07"] = _rows("g_bt13_ultimate_stride"), _rows("g_cb07_divas_festa")
    R["engorge"] = json.loads((ROOT / "sets" / "g_bt13_ultimate_stride" / "_data" / "super_hand.json")
                              .read_text(encoding="utf-8"))["G-BT13/078"]["0"]
    R["vanilla"] = next(c.id for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                        if c.type == 1 and c.grade == 1 and not c.abilities)


def log(g, n=30):
    return "\n" + "\n".join(map(str, g.log_lines[-n:]))


def board(face_up_g=0):
    """player 0's main phase (player 0's turn), `face_up_g` face-up G units in player 0's G zone"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    gus = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G]
    for k in range(face_up_g):
        z = g._new(gus[k].id, 0)
        g.p[0].gzone.append(z)
        g.inst[z].zone, g.inst[z].face_down = "gzone", False
    return g


def new(g, cid, i, where="circle", pos=None):
    x = g._new(cid, i)
    g.p[i].deck.insert(0, x)
    g.inst[x].zone = "deck"
    if where == "circle":
        u = g.p[i].circles[pos]
        if u is not None:
            g.move(u, "drop")
        g.move(x, "circle", pos)
    else:
        g.move(x, where)
    return x


class FireChase077(unittest.TestCase):
    """an opponent's RG in this unit's column retired during your turn: pay (retire this) -> the opponent's RGs of that column go"""
    def _go(self, tp=0):
        g = board(1)                                    # GB1: one face-up G zone card
        g.tp = tp
        with rowlab.rows(ti.DB, BY["G-BT13/077"].id, [R["bt13"].ROWS["G-BT13/077"][0]], keep=False):
            me = new(g, BY["G-BT13/077"].id, 0, pos="FL")
            front = new(g, R["vanilla"], 1, pos="FR")   # your left column = the opponent's right
            back = new(g, R["vanilla"], 1, pos="BR")
            other = new(g, R["vanilla"], 1, pos="FL")
            g.retire(front)
            ti.settle(g)
            return g, me, back, other

    @ti.covers(("event", 226))
    def test_column_retired(self):
        g, me, back, other = self._go()
        self.assertEqual((g.zone_of(me), g.zone_of(back), g.zone_of(other)), ("drop", "drop", "circle"),
                         "cost: this unit; effect: the back RG of that column only" + log(g))

    def test_not_in_opponents_turn(self):
        g, me, back, other = self._go(tp=1)
        self.assertEqual((g.zone_of(me), g.zone_of(back)), ("circle", "circle"), "opponent's turn: no trigger" + log(g))


class Retail226(unittest.TestCase):
    """the vgsim mirror of event 226 (D-BT10/016 #1's event): fired per retired opponent RG; column + your turn decide"""
    def test_other_column_does_not_fire(self):
        g = board(1)
        with rowlab.rows(ti.DB, BY["G-BT13/077"].id, [R["bt13"].ROWS["G-BT13/077"][0]], keep=False):
            me = new(g, BY["G-BT13/077"].id, 0, pos="FL")
            x = new(g, R["vanilla"], 1, pos="FL")         # the opponent's left = your right column
            g.retire(x)
            ti.settle(g)
            self.assertEqual(g.zone_of(me), "circle", "another column: no trigger" + log(g))


class Arzene078(unittest.TestCase):
    """#1 (GB1, CB1): this unit retired from RC by your Engorge vanguard (effect or cost): look at 4, call up to 2 grade <= 2"""
    def _go(self, vg_engorge=True):
        g = board(1)
        ti.damage(g, 0, 2)
        aid = BY["G-BT13/078"].id
        with rowlab.rows(ti.DB, aid, [R["engorge"], R["bt13"].ROWS["G-BT13/078"][1]], keep=False):
            v = new(g, aid if vg_engorge else R["vanilla"], 0, pos="VC")
            x = new(g, aid, 0, pos="BL")
            on_rc = sum(1 for p in ("FL", "FR", "BL", "BC", "BR") if g.p[0].circles[p] is not None)
            fu = sum(not g.inst[u].face_down for u in g.p[0].damage)
            g.move(x, "drop")
            g.fire(202, x, fsub=v)
            ti.settle(g)
            return (g, fu - sum(not g.inst[u].face_down for u in g.p[0].damage),
                    sum(1 for p in ("FL", "FR", "BL", "BC", "BR") if g.p[0].circles[p] is not None) - (on_rc - 1))

    def test_by_engorge_vanguard(self):
        g, cb, called = self._go()
        self.assertEqual(cb, 1, "CB1 paid" + log(g))
        self.assertGreaterEqual(called, 1, "called from the top 4" + log(g))

    def test_vanguard_without_engorge(self):
        g, cb, called = self._go(vg_engorge=False)
        self.assertEqual((cb, called), (0, 0), "source without Engorge: no trigger" + log(g))


class Ranger079(unittest.TestCase):
    """(GB1, SB2 + retire this): your VANGUARD becomes engorged -> draw 1, CC2, up to two Engorge units become engorged"""
    def _go(self, whose="vc"):
        g = board(1)
        ti.damage(g, 0, 3, face_down=True)
        for _ in range(2):
            new(g, R["vanilla"], 0, where="soul")
        rid = BY["G-BT13/079"].id
        rows = [R["bt13"].ROWS["G-BT13/079"][0], R["bt13"].HIDDEN["G-BT13/079"][1]]
        with rowlab.rows(ti.DB, rid, rows, keep=False):
            me = new(g, rid, 0, pos="BL")
            v = g.vg(0)
            rg = new(g, R["vanilla"], 0, pos="FL")
            hand, fd = len(g.p[0].hand), sum(g.inst[u].face_down for u in g.p[0].damage)
            g.fire(915, {"vc": v, "rg": rg, "self": me}[whose])
            ti.settle(g)
            return (g, me, len(g.p[0].hand) - hand, fd - sum(g.inst[u].face_down for u in g.p[0].damage))

    def test_vanguard_engorged(self):
        g, me, dh, cc = self._go()
        self.assertEqual((g.zone_of(me), dh, cc), ("drop", 1, 2), "retired for the cost, draw 1, CC2" + log(g))

    def test_rear_guard_engorged_does_not(self):
        g, me, dh, cc = self._go("rg")
        self.assertEqual((g.zone_of(me), dh, cc), ("circle", 0, 0), "a rear-guard became engorged: no" + log(g))

    def test_itself_engorged_does_not(self):
        g, me, dh, cc = self._go("self")
        self.assertEqual((g.zone_of(me), dh), ("circle", 0), "0x103: not this card" + log(g))

    def test_cc2_select_mode(self):
        ab = rowlab.build(R["bt13"].ROWS["G-BT13/079"][0], BY["G-BT13/079"].id, 0)[1]
        sel = ab.st[0]["selects"][0]
        self.assertEqual((sel["zone"], sel["number"]), (0x70003, 0x20001), "CC2 = choose 2 (mode 1), not a call (mode 2)")


class Elly012(unittest.TestCase):
    """#2 (GB2, SB1): this card put into the G zone face up -> turn it face down"""
    def _go(self, face_up_g):
        g = board(face_up_g)
        new(g, R["vanilla"], 0, where="soul")
        eid = BY["G-CB07/012"].id
        with rowlab.rows(ti.DB, eid, [TEXT, TEXT, R["cb07"].ROWS["G-CB07/012"][2]], keep=False):
            e = g._new(eid, 0)
            g.p[0].gzone.append(e)
            g.inst[e].zone, g.inst[e].face_down = "gzone", False
            soul = len(g.p[0].soul)
            g.fire(1967, e)
            ti.settle(g)
            return g, g.inst[e].face_down, soul - len(g.p[0].soul)

    @ti.covers(("event", 1967))
    def test_gb2(self):
        g, down, sb = self._go(1)                       # another face-up card + Elly herself = GB2
        self.assertEqual((down, sb), (True, 1), "SB1, Elly face down" + log(g))

    def test_gb1_refused(self):
        g, down, sb = self._go(0)
        self.assertEqual((down, sb), (False, 0), "GB1 only" + log(g))


if __name__ == "__main__":
    unittest.main()
