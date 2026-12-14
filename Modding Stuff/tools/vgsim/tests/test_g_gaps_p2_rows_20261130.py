"""g-gaps-5 2026-11-30: forced tests of the P2 rows (bench_ggaps/rows/p2_rows.py) on the REAL cards: the offering card's 1972
CONT + its hidden one-entry cost row let a Stride with no grade-3 discard in hand pay the alternative cost instead.

    cd "Modding Stuff/bench_ggaps" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_p2_rows_20261130
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]          # "Modding Stuff" from the bench and from tools/vgsim/tests
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / "g_bt14_divine_dragon_apocrypha" / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_bt14", "vintage_g_eb02"]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("p2_rows", ROOT / "sets" / "g_bt13_ultimate_stride" / "_data" / "g_gaps_p2_rows.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
FLAGGED = {}


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row under the entry's own sets"""
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    return {**spec, "set": {**FLAGGED[key], **spec.get("set", {})}}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if not all(k in BY for k in ("G-BT13/006", "G-BT14/054", "G-EB02/046", "G-BT11/005")):
        raise unittest.SkipTest("G sets not in the card cache (VGSIM_EXTRA_MODS)")
    for s in {v[0] for v in R.P2.values()}:
        FLAGGED.update(json.loads((ROOT / "sets" / s / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


class lab:
    """p2_rows' CONT row (+ the appended hidden row) on the real card"""

    def __init__(self, code):
        self.c = BY[code]
        base = R.TWINS.get(code, code)
        folder, ci, row, hi, append, label = R.P2[base]
        self.items = {ci: row, **({hi: append} if append else {})}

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


def g_unit(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                if c.type == cdb.T_G and any(a.kind == 8 for a in c.abilities) and pred(c))


def has_kw(c, kw):
    return any(a.keyword == kw for a in c.abilities if a.kind != 0)


def unit(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.is_unit and c.type != cdb.T_G and pred(c))


def fresh(g, cid, zone):
    """a NEW instance of card cid into zone (ti.to moves the deck's one copy again)"""
    u = g._new(cid, 0)
    g.p[0].deck.insert(0, u)
    g.inst[u].zone = "deck"
    g.move(u, zone)
    return u


def board(gu, hand=1):
    """player 0's main phase: G unit `gu` face down in the G zone, `hand` grade 0 cards in hand (no grade-3 discard), 3 face-up
    damage, 4 soul"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    z = g._new(gu.id, 0)
    g.p[0].gzone.append(z)
    g.inst[z].zone, g.inst[z].face_down = "gzone", True
    for u in list(g.p[0].hand):
        g.move(u, "deck_bottom")
    low = [fresh(g, unit(lambda c: c.grade == 0).id, "hand") for _ in range(hand)]
    while len(g.p[0].soul) < 4:
        g.move(g.p[0].deck[0], "soul")
    ti.damage(g, 0, 3)
    for u in g.p[0].damage:
        g.inst[u].face_down = False
    return g, z, low


def stride(g, z, opt=1):
    g._cc = None
    g._do_stride(0, ("stride", z), None)
    asked = []
    ti.settle(g, lambda g_, kind, moves: (asked.append(sorted(moves)) or ("option", opt)) if kind == "ab_option" else None)
    return asked


def log(g, n=30):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


class P2Rows(unittest.TestCase):
    def _vc(self, g, code):
        return ti.set_vg(g, 0, BY[code].id)

    def test_bt11_005_sb3_revelation(self):
        for code in ("G-BT11/005", "G-BT11/S03"):
            gu = g_unit(lambda c: True)
            g, z, low = board(gu)
            with lab(code):
                self._vc(g, code)
                rev = unit(lambda c: has_kw(c, 69))
                for u in list(g.p[0].soul):
                    g.move(u, "deck_bottom")
                revs = [fresh(g, rev.id, "soul") for _ in range(3)]
                g._cc = None
                self.assertTrue(g.cont_player(0).get("alt_stride"), code)
                stride(g, z)
                self.assertEqual(g.vg(0), z, code + log(g))
                self.assertEqual([g.zone_of(u) for u in revs], ["drop"] * 3, code + ": SB3 revelation cards paid")   # its own
                # "when your G unit strides" SC2 then refills the soul
                self.assertTrue(all(u in g.p[0].hand for u in low))

    def test_bt11_005_needs_revelation_cards(self):
        gu = g_unit(lambda c: True)
        g, z, low = board(gu)
        with lab("G-BT11/005"):
            self._vc(g, "G-BT11/005")
            for u in list(g.p[0].soul):               # 4 soul cards without the revelation ability
                if has_kw(g.card(u), 69):
                    g.move(u, "deck_bottom")
            while len(g.p[0].soul) < 4:
                fresh(g, unit(lambda c: not has_kw(c, 69)).id, "soul")
            stride(g, z)
            self.assertNotEqual(g.vg(0), z, "no revelation cards in soul: no alternative cost" + log(g))

    def test_bt13_006_cb1_rescue(self):
        for code in ("G-BT13/006", "G-BT13/S02"):
            gu = g_unit(lambda c: has_kw(c, 56))
            g, z, low = board(gu)
            with lab(code):
                self._vc(g, code)
                for _ in range(2):                    # GB2: two face-up G zone cards
                    u = g._new(gu.id, 0); g.p[0].gzone.append(u); g.inst[u].zone, g.inst[u].face_down = "gzone", False
                resc = unit(lambda c: has_kw(c, 56))
                d0 = g.p[0].damage[0]
                g.move(d0, "drop")
                r = fresh(g, resc.id, "damage")
                g.inst[r].face_down = False
                stride(g, z)
                self.assertEqual(g.vg(0), z, code + log(g))
                self.assertTrue(g.inst[r].face_down, code + ": the rescue card was Counter Blasted")

    def test_bt13_006_gb2_needed(self):
        gu = g_unit(lambda c: has_kw(c, 56))
        g, z, low = board(gu)
        with lab("G-BT13/006"):
            self._vc(g, "G-BT13/006")
            g._cc = None
            self.assertFalse(g.cont_player(0).get("alt_stride"), "GB0: the CONT is off")

    def test_bt14_014_no_offer_on_vt125(self):
        """user game 2026-12-07 (1.8.50-T, engine vt125): Chronojet Dragon Z on VC, a Stride: no cost prompt. An engine without
        gc1.c's ability-table fallback (P2_TABLE_MARK) never offers the hidden row's cost."""
        from vgsim import game_features as gf
        from unittest import mock
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.P2_TABLE_MARK):
            g = ti.game((cdb.VINTAGE, 225, 225))
            ab = next(a for a in g.db[next(c.id for c in ti.DB["cards"].values() if c.code == "G-BT09/009")].abilities if a.kind == 8)
            self.assertIs(g._alt_stride_row(0, None, ab), ab)

    def test_bt14_014_bind_zodiac(self):
        for code in ("G-BT14/014", "G-BT14/S09"):
            gu = g_unit(lambda c: True)
            g, z, low = board(gu)
            with lab(code):
                self._vc(g, code)
                ztb_race = next(c for c in ti.DB["cards"].values() if c.code == "G-BT14/014").abilities[2].st[0]["costs"][0]["filter2_value"]
                ztb = fresh(g, unit(lambda c: c.grade == 3 and ztb_race in c.races).id, "drop")   # the race the row asks for (127 in test mods,
                #                                    129 on I:; the old 34 was the Super's number - 2026-12-07)
                stride(g, z)
                self.assertEqual(g.vg(0), z, code + log(g))
                self.assertEqual(g.zone_of(ztb), "bind", code)

    def test_bt14_054_gyoonmy_retires_itself(self):
        gu = g_unit(lambda c: True)
        g, z, low = board(gu, hand=1)
        with lab("G-BT14/054"):
            gy = ti.put(g, 0, BY["G-BT14/054"].id, "FL")
            g._cc = None
            self.assertTrue(g.cont_player(0).get("alt_stride"), "Brave: 1 card in hand")
            stride(g, z)
            self.assertEqual(g.vg(0), z, log(g))
            self.assertEqual(g.zone_of(gy), "drop", "Gyoonmy retired itself")

    def test_bt14_054_brave_off(self):
        gu = g_unit(lambda c: True)
        g, z, low = board(gu, hand=4)
        with lab("G-BT14/054"):
            ti.put(g, 0, BY["G-BT14/054"].id, "FL")
            g._cc = None
            self.assertFalse(g.cont_player(0).get("alt_stride"), "4 cards in hand: Brave off")

    def test_eb02_046_dark_device_g_unit(self):
        gu = g_unit(lambda c: has_kw(c, 67))
        g, z, low = board(gu)
        with lab("G-EB02/046"):
            vb = ti.put(g, 0, BY["G-EB02/046"].id, "FL")
            stride(g, z)
            self.assertEqual(g.vg(0), z, log(g))
            self.assertEqual(g.zone_of(vb), "drop")

    def test_eb02_046_other_g_unit(self):
        gu = g_unit(lambda c: not has_kw(c, 67))
        g, z, low = board(gu)
        with lab("G-EB02/046"):
            vb = ti.put(g, 0, BY["G-EB02/046"].id, "FL")
            stride(g, z)
            self.assertNotEqual(g.vg(0), z, "a G unit without dark device: no offer")
            self.assertEqual(g.zone_of(vb), "circle")


if __name__ == "__main__":
    unittest.main()
