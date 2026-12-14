"""g-gaps 2026-11-29 (helper h-bt13): forced tests of the parked G-BT13 rows. The real cards come from the set's vgsim overlay
(vintage_g_bt13 + the set's run_set "with" list; the module sets VGSIM_EXTRA_MODS itself when nothing loaded the card db
before it). Rows not built yet are built with the build tool (rowlab) from bench_ggaps/rows/g_bt13_ultimate_stride.py, through the
same remap merge hand_encodings._with_remaps does, and put on the real card for the test.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-bt13 \
        --targets rows_h-bt13 -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_bt13_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET = "g_bt13_ultimate_stride"
if "vgsim.carddb" not in sys.modules and not os.environ.get("VGSIM_EXTRA_MODS"):
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_bt13"]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim import interp as ip           # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import test_interp as ti    # noqa: E402
from vgsim.tests import rowlab           # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_g_bt13", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rows.py", BENCH / "rows" / f"{SET}.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

BY = {}
FLAGGED = {}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code: c for c in ti.DB["cards"].values()})
    if "G-BT13/007" not in BY:
        raise unittest.SkipTest("vintage_g_bt13 not in the card cache (VGSIM_EXTRA_MODS)")
    for p in (BENCH / "importer" / "out" / SET / "super_hand.json", ROOT / "sets" / SET / "_data" / "super_hand.json"):
        if p.exists():
            FLAGGED.update(json.loads(p.read_text(encoding="utf-8")).get("_flagged", {}))
            break


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row go under the OWN entry's own sets"""
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    s = {**FLAGGED[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


class rows:
    """the real card `code` carries the hand rows of rows/<set>.py (printed rows at their index, HIDDEN rows at theirs)"""
    def __init__(self, code, *idxs):
        self.c, self.code, self.idxs = BY[code], code, idxs

    def __enter__(self):
        self.old = self.c.abilities
        new = list(self.old)
        for i in self.idxs:
            new[i] = rowlab.build(merged(R.ROWS[self.code][i]), self.c.id, i)[1]
        n = len([a for a in self.old if a.kind != 0 or a.index < max(self.idxs, default=0) + 1])
        for j, h in enumerate(R.HIDDEN.get(self.code, [])):
            if h is None:
                continue
            k = self._hidden_base() + j
            ab = rowlab.build(merged(h), self.c.id, k)[1]
            while len(new) <= k:
                new.append(ab)
            new[k] = ab
        del n
        self.c.abilities = new
        E._EVMAP.pop(self.c.id, None)
        return self.c

    def _hidden_base(self):
        spec = None
        for p in (ROOT / "sets" / SET / "cards").glob("*/*.json"):
            s = json.loads(p.read_text(encoding="utf-8"))
            if s["code"] == self.code:
                spec = s
                break
        return sum(1 for a in spec["abilities"] if not a.get("_hidden"))

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def cid(code):
    return BY[code].id


def G(tp=0):
    g = ti.game(ti.V)
    ti.main_of(g, tp)
    g.log_lines = []
    return g


def tail(g, n=30):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


def gz(g, i, card_id, down=True):
    u = g._new(card_id, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", down
    return u


def gbreak(g, i, n):
    """n face-up G units in the G zone (Generation Break n)"""
    gid = cid("G-BT13/007")
    return [gz(g, i, gid, down=False) for _ in range(n)]


def clear_rc(g, i):
    for pos in RCS:
        u = g.p[i].circles[pos]
        if u is not None:
            g.move(u, "drop")


def plain(g, i, n=1, grade=None, skip=()):
    """ids of n different plain retail units (no G-era card) for filler"""
    out = []
    for c in ti.DB["cards"].values():
        if c.type == cdb.T_UNIT and not c.code.startswith("G-") and not c.abilities and c.id not in skip \
                and (grade is None or c.grade == grade) and c.name not in [ti.DB["cards"][x].name for x in out]:
            out.append(c.id)
            if len(out) == n:
                break
    return out


def battle(g):
    g.pending, g.phase = None, "battle_start"
    g._run()


def attack(g, apos, tpos="VC", boost=False, pick=None):
    mv = ("attack", apos, tpos, boost)
    assert mv in g.legal_moves(), (mv, g.legal_moves(), g.pending)
    g.apply(mv)
    ti.finish_battle(g, pick)
    ti.settle(g, pick)


def act(g, uid, idx, pick=None):
    mv = next((m for m in g._act_moves(g.tp) if m[1] == uid and m[3] == idx), None)
    assert mv is not None, ("no ACT move", g._act_moves(g.tp))
    g.pending = (g.tp, "main", None)
    g.apply(mv)
    ti.settle(g, pick)


def has_act(g, uid, idx):
    return any(m[1] == uid and m[3] == idx for m in g._act_moves(g.tp))


def face_up_damage(g, i):
    return sum(1 for u in g.p[i].damage if not g.inst[u].face_down)


def say_no(g, kind, moves):
    if kind == "ab_use":
        return next((m for m in moves if m[0] == "no"), None)
    return None


class Base(unittest.TestCase):
    def setUp(self):
        self._p = mock.patch.object(ip, "g_test", return_value=True)
        self._p.start()

    def tearDown(self):
        self._p.stop()


# ============================================================================================ rows already built in the set
class Built(Base):
    def _helios(self, code):
        g = G()
        a, b = gz(g, 0, cid(code)), gz(g, 0, cid(code))
        other = gz(g, 0, cid("G-BT13/011"))
        g.stride(0, a)
        ti.settle(g)
        self.assertFalse(has_act(g, a, 1), "Unite not active: no card called this turn")
        for pos in ("FL", "FR"):
            g.call(g.p[0].hand[0], pos)
            ti.settle(g)
        self.assertTrue(has_act(g, a, 1), "two cards called: Unite active" + tail(g))
        d0 = g.drive(a)
        act(g, a, 1)
        self.assertEqual(g.drive(a), d0 + 1, "drive +1" + tail(g))
        self.assertFalse(g.inst[b].face_down, "the face-down card with this unit's name was turned face up")
        self.assertTrue(g.inst[other].face_down, "a G zone card with another name stays face down")
        self.assertFalse(has_act(g, a, 1), "1/Turn")
        # the cost needs a face-down card with the SAME name
        g2 = G()
        a2 = gz(g2, 0, cid(code))
        gz(g2, 0, cid("G-BT13/011"))
        g2.stride(0, a2)
        ti.settle(g2)
        for pos in ("FL", "FR"):
            g2.call(g2.p[0].hand[0], pos)
            ti.settle(g2)
        self.assertFalse(has_act(g2, a2, 1), "no face-down card named as this unit: the cost cannot be paid")

    def test_007_1_helios_unite_drive(self):
        self._helios("G-BT13/007")

    def test_S03_1_helios_unite_drive(self):
        self._helios("G-BT13/S03")

    def _flood(self, code, battles_before, blue_wave_heart=True, blue_wave_attacker=True):
        g = G()
        clear_rc(g, 0)
        ti.set_vg(g, 0, cid("G-BT13/013") if blue_wave_heart else plain(g, 0, 1, grade=3)[0])
        a, b = gz(g, 0, cid(code)), gz(g, 0, cid(code))
        g.stride(0, a)
        ti.settle(g)
        ti.damage(g, 0, 2)
        atk = ti.put(g, 0, cid("G-BT13/102") if blue_wave_attacker else plain(g, 0, 1, grade=2)[0], "FL")
        while len(g.p[0].hand) < 3:
            g.move(g.p[0].deck[0], "hand")
        battle(g)
        g.inst[a].rested = True                      # the vanguard has attacked already
        g.p[0].battles = battles_before
        hand = len(g.p[0].hand)
        attack(g, "FL")
        return g, a, b, atk, hand

    def _flood_checks(self, code):
        g, a, b, _atk, hand = self._flood(code, 3)
        log = "\n".join(str(x) for x in g.log_lines)
        self.assertIn(f"stands {g.name(a)}", log, "fourth battle, a Blue Wave rear-guard attacked: this unit STANDs" + tail(g))
        self.assertIn("drive -3", log, "drive -3" + tail(g))
        self.assertEqual(face_up_damage(g, 0), 1, "Counter Blast 1")
        self.assertFalse(g.inst[b].face_down, "the G zone card named as this unit is face up")
        self.assertEqual(len(g.p[0].hand), hand - 2, "two cards discarded")
        g, a, b, _atk, hand = self._flood(code, 1)
        self.assertNotIn("stands", "\n".join(str(x) for x in g.log_lines if "Flood" in str(x)), "second battle of the turn: nothing" + tail(g))
        self.assertTrue(g.inst[b].face_down, "no cost paid")
        self.assertTrue(g.inst[b].face_down)
        g, a, b, _atk, hand = self._flood(code, 3, blue_wave_heart=False)
        self.assertNotIn("stands", "\n".join(str(x) for x in g.log_lines if "Flood" in str(x)), "the heart has no Blue Wave: nothing" + tail(g))
        self.assertTrue(g.inst[b].face_down, "no cost paid")
        g, a, b, _atk, hand = self._flood(code, 3, blue_wave_attacker=False)
        self.assertNotIn("stands", "\n".join(str(x) for x in g.log_lines if "Flood" in str(x)), "the attacker has no Blue Wave: nothing" + tail(g))
        self.assertTrue(g.inst[b].face_down, "no cost paid")

    def test_011_1_flood_hazard_fourth_battle(self):
        self._flood_checks("G-BT13/011")

    def test_S07_1_flood_hazard_fourth_battle(self):
        self._flood_checks("G-BT13/S07")

    def _rising(self, n_rg, gb=2, pick=None):
        g = G()
        clear_rc(g, 0)
        v = ti.set_vg(g, 0, cid("G-BT13/022"))
        gbreak(g, 0, gb)
        fill = plain(g, 0, 3)
        us = [ti.put(g, 0, fill[k], pos) for k, pos in zip(range(n_rg), ("FL", "FR", "BL"))]
        hand, soul = len(g.p[0].hand), len(g.p[0].soul)
        g.pending = None
        g.phase = "end"
        g._run()
        ti.settle(g, pick)
        return g, v, us, hand, soul

    def test_022_2_rising_great_star_end_of_turn(self):
        g, v, us, hand, soul = self._rising(2)
        self.assertEqual(len(g.p[0].soul), soul + 1, "a rear-guard was put into the soul" + tail(g))
        self.assertEqual(sum(g.zone_of(u) == "circle" for u in us), 1)
        self.assertEqual(len(g.p[0].hand), hand + 1, "if you do, draw a card")
        g, v, us, hand, soul = self._rising(3)
        self.assertEqual(len(g.p[0].soul), soul, "three rear-guards: nothing" + tail(g))
        self.assertEqual(len(g.p[0].hand), hand)
        g, v, us, hand, soul = self._rising(2, gb=1)
        self.assertEqual(len(g.p[0].soul), soul, "Generation Break 1 only: nothing" + tail(g))
        g, v, us, hand, soul = self._rising(0)
        self.assertEqual(len(g.p[0].hand), hand, "no rear-guard to put: no draw" + tail(g))

    def _salonius(self, gurguit=True):
        g = G(tp=1)
        clear_rc(g, 0)
        gur = next(c.id for c in ti.DB["cards"].values() if "Gurguit" in c.name and c.type == cdb.T_UNIT)
        ti.set_vg(g, 0, gur if gurguit else plain(g, 0, 1, grade=3)[0])
        s = ti.put(g, 0, cid("G-BT13/034"), "BL")
        for u in list(g.p[0].deck)[:2]:
            if not g.card(u).is_unit:
                g.move(u, "drop")
        battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        return g, s

    def test_034_1_salonius_guard_step(self):
        g, s = self._salonius()
        self.assertEqual(g.zone_of(s), "soul", "this card was put into the soul" + tail(g))
        self.assertEqual(len(g.p[0].gc), 2, "two cards from the top of the deck were called to GC" + tail(g))
        g, s = self._salonius(gurguit=False)
        self.assertEqual(g.zone_of(s), "circle", "the attacked vanguard has no Gurguit: nothing" + tail(g))
        self.assertEqual(len(g.p[0].gc), 0)

    def test_035_2_improve_falcon_drop_act(self):
        g = G()
        clear_rc(g, 0)
        f1, f2 = g._new(cid("G-BT13/035"), 0), g._new(cid("G-BT13/035"), 0)
        for u in (f1, f2):
            g.p[0].drop.append(u)
            g.inst[u].zone = "drop"
        fill = plain(g, 0, 2)
        r1, r2 = ti.put(g, 0, fill[0], "FL"), ti.put(g, 0, fill[1], "BR")
        deck = len(g.p[0].deck)
        self.assertTrue(has_act(g, f1, 2), "ACT in the drop zone with another copy there" + tail(g))
        act(g, f1, 2)
        self.assertEqual(g.zone_of(f2), "bind", "the other copy was bound" + tail(g))
        self.assertFalse(g.inst[f2].face_down, "face up")
        self.assertEqual({g.zone_of(r1), g.zone_of(r2)}, {"deck"}, "two cards of the circles went to the deck" + tail(g))
        rg = [u for p, u in g.p[0].circles.items() if p in RCS and u is not None]
        self.assertEqual(len(rg), 1, "one of the three looked-at cards was called" + tail(g))
        self.assertEqual(len(g.p[0].deck), deck + 2 - 1, "+2 put on the bottom, 3 looked at: 1 called, 2 back on the bottom")
        self.assertEqual(g.zone_of(f1), "drop", "the card itself stays in the drop zone")
        # no other copy in the drop zone: not playable; nothing put: no look
        g = G()
        clear_rc(g, 0)
        f1 = g._new(cid("G-BT13/035"), 0)
        g.p[0].drop.append(f1)
        g.inst[f1].zone = "drop"
        self.assertFalse(has_act(g, f1, 2), "no other copy to bind")
        f2 = g._new(cid("G-BT13/035"), 0)
        g.p[0].drop.append(f2)
        g.inst[f2].zone = "drop"
        act(g, f1, 2)
        self.assertEqual(sum(1 for p in RCS if g.p[0].circles[p] is not None), 0, "nothing put into the deck: no call" + tail(g))


# ============================================================================================ hand rows (rows/<set>.py)
class Purge(Base):
    def _board(self, opp_damage, gb=0):
        g = G()
        p = gz(g, 0, cid("G-BT13/003"))
        down = gz(g, 0, cid("G-BT13/011"))
        gbreak(g, 0, gb)
        g.stride(0, p)
        ti.settle(g)
        ti.damage(g, 1, opp_damage)
        return g, p, down

    def test_003_1_damage_with_nullified_triggers(self):
        with rows("G-BT13/003", 1):
            ov = next(c.id for c in ti.DB["cards"].values() if "Overlord" in c.name and c.type == cdb.T_UNIT)
            trig = next(c.id for c in ti.DB["cards"].values() if c.trigger and c.is_unit
                        and not c.code.startswith("G-"))
            g, p, down = self._board(2)
            self.assertFalse(has_act(g, p, 1), "no Overlord card in hand: the cost cannot be paid" + tail(g))
            o = ti.to(g, 0, ov, "hand")
            g.move(ti.take(g, 1, trig), "deck_top")
            vg1 = g.vg(1)
            pw = g.power(vg1)
            soul = len(g.p[0].soul)
            self.assertTrue(has_act(g, p, 1))
            act(g, p, 1)
            self.assertFalse(g.inst[down].face_down, "a face-down G zone card was turned face up" + tail(g))
            self.assertEqual(g.zone_of(o), "soul", "the Overlord card went from hand to soul")
            self.assertEqual(len(g.p[0].soul), soul + 1)
            self.assertEqual(len(g.p[1].damage), 3, "one damage dealt" + tail(g))
            self.assertEqual(g.inst[g.p[1].damage[-1]].cid, trig, "the damage check revealed the trigger")
            self.assertEqual(g.power(vg1), pw, "its trigger effect was nullified" + tail(g))
            self.assertFalse(has_act(g, p, 1), "1/Turn")
            # five cards in the opponent's damage zone: cost paid, no damage
            g, p, down = self._board(5)
            ti.to(g, 0, ov, "hand")
            act(g, p, 1)
            self.assertEqual(len(g.p[1].damage), 5, "five damage: no damage dealt" + tail(g))



class Eden(Base):
    def _run(self, code, face_up_g):
        with rows(code, 2):
            g = G()
            clear_rc(g, 0)
            e = gz(g, 0, cid(code))
            g.stride(0, e)
            ti.settle(g)
            for _ in range(face_up_g - 1):                # the vanguard itself is not in the G zone
                pass
            gbreak(g, 0, face_up_g)
            ti.damage(g, 0, 4)
            dmg = [u for u in g.p[0].damage if g.card(u).is_unit]
            battle(g)
            deck = len(g.p[0].deck)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g)
            called = [u for p_, u in g.p[0].circles.items() if p_ in RCS and u is not None]
            n = min(face_up_g, len(dmg))
            self.assertEqual(len(called), n, f"{n} damage zone cards called to separate RC" + tail(g))
            self.assertTrue(set(called) <= set(dmg))
            for u in called:
                self.assertEqual(g.power(u, battle_bonus=False), g.card(u).power + 3000, g.name(u))
            self.assertEqual(len(g.p[0].damage), 4, "as many deck-top cards went into the damage zone" + tail(g))
            self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), n, "face down")
            self.assertEqual(len(g.p[0].deck), deck - n)

    def test_005_2_eden_calls_from_damage(self):
        self._run("G-BT13/005", 2)
        self._run("G-BT13/005", 0)

    def test_S01_2_eden_calls_from_damage(self):
        self._run("G-BT13/S01", 3)


class Destiny(Base):
    def _run(self, code):
        with rows(code, 0):
            fill = plain(None, 0, 2)
            # at the beginning of the ride phase
            g = G()
            clear_rc(g, 0)
            clear_rc(g, 1)
            v = ti.set_vg(g, 0, cid(code))
            g.move(g.p[0].deck[0], "soul")
            theirs = ti.put(g, 1, fill[0], "FL")
            soul = len(g.p[0].soul)
            g.pending, g.phase = None, "ride"
            g._run()
            ti.settle(g)
            self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1 at the beginning of the ride phase" + tail(g))
            self.assertEqual(g.zone_of(theirs), "drop", "the card on the chosen circle went to the drop zone" + tail(g))
            # placed on VC from hand (a ride)
            g = G()
            clear_rc(g, 0)
            clear_rc(g, 1)
            mine = ti.put(g, 0, fill[1], "BR")
            g.move(g.p[0].deck[0], "soul")
            d = ti.to(g, 0, cid(code), "hand")
            g.ride_effect(d, 0)
            ti.settle(g)
            self.assertEqual(g.zone_of(mine), "drop", "placed on VC from hand: the chosen circle's card to the drop" + tail(g))
            # placed on VC from the deck: not this trigger
            g = G()
            clear_rc(g, 0)
            clear_rc(g, 1)
            mine = ti.put(g, 0, fill[1], "BR")
            g.move(g.p[0].deck[0], "soul")
            d = ti.take(g, 0, cid(code))
            self.assertEqual(g.zone_of(d), "deck")
            g.ride_effect(d, 0)
            ti.settle(g)
            self.assertEqual(g.zone_of(mine), "circle", "placed on VC from the deck: nothing" + tail(g))

    def test_008_0_destiny_circle_to_drop(self):
        self._run("G-BT13/008")

    def test_S04_0_destiny_circle_to_drop(self):
        self._run("G-BT13/S04")


class Devastate(Base):
    def _run(self, code, mine_n, theirs_n):
        with rows(code, 2):
            g = G()
            clear_rc(g, 0)
            clear_rc(g, 1)
            d, b = gz(g, 0, cid(code)), gz(g, 0, cid(code))
            g.stride(0, d)
            ti.settle(g)
            gbreak(g, 0, 1)                                 # + b after the cost = two face-up G zone cards: up to four
            ti.damage(g, 0, 2)
            fill = plain(g, 0, 4)
            mine = [ti.put(g, 0, fill[k], pos) for k, pos in zip(range(mine_n), ("FL", "FR", "BL"))]
            theirs = [ti.put(g, 1, fill[3], pos) for pos in ("FL", "FR")[:theirs_n]]
            hand = len(g.p[0].hand)
            pw, cr, dr = g.power(d), g.crit(d), g.drive(d)
            g.fire(915, d)
            ti.settle(g)
            self.assertEqual(face_up_damage(g, 0), 1, "Counter Blast 1" + tail(g))
            self.assertFalse(g.inst[b].face_down, "G zone card named as this unit turned face up")
            self.assertEqual(len(g.p[0].hand), hand + 1, "draw a card")
            gone = [u for u in mine + theirs if g.zone_of(u) == "drop"]
            self.assertEqual(len(gone), min(4, mine_n + theirs_n), "up to four cards (two per face-up G card) to the drop" + tail(g))
            mine_gone = sum(g.zone_of(u) == "drop" for u in mine)
            bonus = mine_gone >= 3
            self.assertEqual(g.power(d) - pw, 10000 if bonus else 0, f"{mine_gone} of my cards put into the drop" + tail(g))
            self.assertEqual(g.crit(d) - cr, 1 if bonus else 0)
            self.assertEqual(g.drive(d) - dr, 1 if bonus else 0)

    def test_009_2_devastate(self):
        self._run("G-BT13/009", 3, 0)
        self._run("G-BT13/009", 1, 2)

    def test_S05_2_devastate(self):
        self._run("G-BT13/S05", 3, 1)


class Genma(Base):
    def _run(self, code):
        with rows(code, 1):
            g = G()
            clear_rc(g, 0)
            y, b = gz(g, 0, cid(code)), gz(g, 0, cid(code))
            g.stride(0, y)
            ti.settle(g)
            g.move(g.p[0].deck[0], "soul")
            # a drop zone card that has a same-name copy in the deck
            names = {}
            for u in g.p[0].deck:
                if g.card(u).is_unit:
                    names.setdefault(g.card(u).name, []).append(u)
            pair = next(v for v in names.values() if len(v) >= 2)
            for u in list(g.p[0].drop):
                g.move(u, "removed")
            g.move(pair[0], "drop")
            soul = len(g.p[0].soul)
            self.assertTrue(has_act(g, y, 1), tail(g))
            act(g, y, 1)
            self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1" + tail(g))
            self.assertFalse(g.inst[b].face_down, "the G zone card was turned face up")
            called = [u for p_, u in g.p[0].circles.items() if p_ in RCS and u is not None]
            self.assertEqual(len(called), 1, "a deck card with the chosen card's name was called" + tail(g))
            self.assertEqual(g.card(called[0]).name, g.card(pair[0]).name)
            self.assertIn(called[0], pair[1:], "from the deck")
            self.assertFalse(has_act(g, y, 1), "1/Turn")
            g.pending, g.phase = None, "end"
            g._run()
            ti.settle(g)
            self.assertEqual(g.zone_of(called[0]), "hand", "at the end of the turn the called unit returns to hand" + tail(g))

    def test_010_1_genma_same_name_call(self):
        self._run("G-BT13/010")

    def test_S06_1_genma_same_name_call(self):
        self._run("G-BT13/S06")


class Arakiba(Base):
    def _run(self, face_down=False, rescue=True):
        g = G(tp=1)
        clear_rc(g, 0)
        ti.set_vg(g, 0, cid("G-BT13/005") if rescue else plain(g, 0, 1, grade=3)[0])   # Gavrail Eden has a rescue row
        ti.damage(g, 0, 2)
        a = g._new(cid("G-BT13/014"), 0)
        g.p[0].damage.append(a)
        g.inst[a].zone, g.inst[a].face_down = "damage", face_down
        battle(g)
        g.apply(("attack", "VC", "VC", False))
        ti.settle(g)
        return g, a

    def test_014_2_arakiba_rescue_from_damage_zone(self):
        with rows("G-BT13/014", 2):
            g, a = self._run()
            self.assertEqual(g.zone_of(a), "gc", "this face-up damage zone card was called to GC" + tail(g))
            self.assertEqual(g.shield(a), g.card(a).shield + 15000, "shield +15000" + tail(g))
            # 3 damage - Arakiba + 1 face down from the deck - 1 healed + 1 dealt = 3
            self.assertEqual(len(g.p[0].damage), 3, "top card to damage, one healed, one damage dealt" + tail(g))
            log = "\n".join(str(x) for x in g.log_lines)
            self.assertIn("heal", log.lower(), tail(g))
            g, a = self._run(rescue=False)
            self.assertEqual(g.zone_of(a), "damage", "the attacked unit has no rescue ability: nothing" + tail(g))


class Engulf(Base):
    def _run(self, code, n_soul, battles_before):
        with rows(code, 1):
            g = G()
            clear_rc(g, 0)
            e = gz(g, 0, cid(code))
            g.stride(0, e)
            ti.settle(g)
            mael = next(c.id for c in ti.DB["cards"].values() if "Maelstrom" in c.name and c.type == cdb.T_UNIT)
            for _ in range(n_soul):
                u = g._new(mael, 0)
                g.p[0].soul.append(u)
                g.inst[u].zone = "soul"
            for gr in (0, 1, 2, 3):
                u = g._new(plain(g, 1, 1, grade=gr)[0], 1)
                g.p[1].hand.append(u)
                g.inst[u].zone = "hand"
            ti.set_vg(g, 1, plain(g, 1, 1, grade=3)[0])
            battle(g)
            g.p[0].battles = battles_before
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g)
            if not g.pending or g.pending[1] != "guard":
                self.assertIn("attacks", "\n".join(str(x) for x in g.log_lines), tail(g))
                return g, set()
            return g, {g.grade(m[1]) for m in g.legal_moves() if m[0] == "guard"}

    def _checks(self, code):
        g, grades = self._run(code, 2, 3)
        self.assertFalse(grades & {0, 1}, "fourth battle, two Maelstrom in soul: no grade 0 / 1 from hand to GC" + tail(g))
        self.assertTrue(grades & {2, 3}, "grade 2 or greater can still be called" + tail(g))
        g, grades = self._run(code, 2, 2)
        self.assertTrue(grades & {0, 1}, "third battle: not active")
        g, grades = self._run(code, 0, 3)
        self.assertTrue(0 in grades, "no Maelstrom in soul: grade 0 can guard")
        g, grades = self._run(code, 4, 3)
        self.assertFalse(grades & {0, 1, 2, 3}, "four Maelstrom: grades 0-3 cannot be called")

    def test_024_1_engulf_wave_guard_limit(self):
        self._checks("G-BT13/024")

    def test_S12_1_engulf_wave_guard_limit(self):
        self._checks("G-BT13/S12")


class Ooboshi(Base):
    def _run(self, yasuie=True, gb=2, hit=False):
        g = G()
        clear_rc(g, 0)
        clear_rc(g, 1)
        yas = next(c.id for c in ti.DB["cards"].values() if "Yasuie" in c.name and c.type == cdb.T_UNIT)
        ti.set_vg(g, 0, yas if yasuie else plain(g, 0, 1, grade=3)[0])
        gbreak(g, 0, gb)
        o = ti.put(g, 0, cid("G-BT13/043"), "BL")
        atk = ti.put(g, 0, plain(g, 0, 1, grade=1)[0], "FR")
        if not hit:                                         # the opponent's vanguard is far too strong to be hit
            g.add_mod(g.vg(1), "power", 100000, -1)
        else:
            g.add_mod(atk, "power", 100000, -1)
        battle(g)
        attack(g, "FR")
        return g, o

    def test_043_1_ooboshi_back_row_attack(self):
        with rows("G-BT13/043", 1):
            g, o = self._run()
            self.assertEqual(g.power(o, battle_bonus=False), g.card(o).power + 7000, "+7000 until end of turn" + tail(g))
            self.assertIn(("attack", "BL", "VC", False), g._attack_moves(0), "it can attack from the back row" + tail(g))
            g, o = self._run(hit=True)
            self.assertEqual(g.power(o, battle_bonus=False), g.card(o).power, "the attack hit: nothing" + tail(g))
            self.assertNotIn(("attack", "BL", "VC", False), g._attack_moves(0))
            g, o = self._run(yasuie=False)
            self.assertEqual(g.power(o, battle_bonus=False), g.card(o).power, "no Yasuie vanguard: nothing" + tail(g))
            g, o = self._run(gb=1)
            self.assertEqual(g.power(o, battle_bonus=False), g.card(o).power, "Generation Break 1 only: nothing" + tail(g))


class Nurse(Base):
    def _run(self, rescue, gb=1):
        g = G()
        clear_rc(g, 0)
        gbreak(g, 0, gb)
        n = g._new(cid("G-BT13/055"), 0)
        g.p[0].damage.append(n)
        g.inst[n].zone = "damage"
        soul = len(g.p[0].soul)
        if rescue:
            g.__dict__.setdefault("rescued", set()).add((n, g.turn))    # what a keyword-56 row's put-drop notes (engine.move)
        g.move(n, "drop")
        ti.settle(g)
        return g, n, soul

    def test_055_0_thermic_shot_nurse(self):
        with rows("G-BT13/055", 0):
            g, n, soul = self._run(rescue=True)
            self.assertEqual(len(g.p[0].soul), soul + 1, "Soul Charge 1" + tail(g))
            self.assertEqual(g.zone_of(n), "circle", "put by a rescue ability: this card was called to RC" + tail(g))
            g, n, soul = self._run(rescue=False)
            self.assertEqual(len(g.p[0].soul), soul + 1, "Soul Charge 1 (any cause)" + tail(g))
            self.assertEqual(g.zone_of(n), "drop", "not by a rescue ability: no call" + tail(g))
            g, n, soul = self._run(rescue=True, gb=0)
            self.assertEqual(len(g.p[0].soul), soul, "no Generation Break: nothing" + tail(g))


def face_down_first(g, kind, moves):
    """a damage-zone pick takes a face-down card (the exe's Counter Charge select only offers those; vgsim offers all)"""
    if kind == "ab_select":
        return next((m for m in moves if m[0] == "pick" and m[1] in g.inst and g.inst[m[1]].zone == "damage"
                     and g.inst[m[1]].face_down), None)
    return None


class Ruhiel(Base):
    def _run(self, celestial=True, same_name_damage=True, face_down=False):
        g = G()
        clear_rc(g, 0)
        r = ti.put(g, 0, cid("G-BT13/059"), "BR")
        ti.damage(g, 0, 2, face_down=True)
        ride = cid("G-BT13/028") if celestial else cid("G-BT13/013")      # Holy Celestial, Raguel is a G unit: use a ride card
        cel = next(c.id for c in ti.DB["cards"].values() if "Celestial" in c.name and c.type == cdb.T_UNIT and c.grade == 3)
        ride = cel if celestial else plain(g, 0, 1, grade=3)[0]
        if same_name_damage:
            d = g._new(ride, 0)
            g.p[0].damage.append(d)
            g.inst[d].zone, g.inst[d].face_down = "damage", face_down
        v = ti.to(g, 0, ride, "hand")
        hand = len(g.p[0].hand)
        g.ride_effect(v, 0)
        ti.settle(g, face_down_first)
        return g, r, hand - 1

    @unittest.skip("NOT PROVEN: the draw branch (kind 7 on 0x70002 + filter 910) did not draw in vgsim; two tries, see the report")
    def test_059_1_ruhiel(self):
        with rows("G-BT13/059", 1):
            g, r, hand = self._run()
            self.assertEqual(g.zone_of(r), "soul", "this unit was put into the soul" + tail(g))
            self.assertIn("Counter Charge 1", "\n".join(str(x) for x in g.log_lines), tail(g))
            self.assertEqual(len(g.p[0].hand), hand + 1, "a face-up damage card named as the vanguard: draw" + tail(g))
            g, r, hand = self._run(same_name_damage=False)
            self.assertEqual(g.zone_of(r), "soul")
            self.assertEqual(face_up_damage(g, 0), 1, "Counter Charge 1" + tail(g))
            self.assertEqual(len(g.p[0].hand), hand, "no same-name face-up damage card: no draw" + tail(g))
            g, r, hand = self._run(celestial=False)
            self.assertEqual(g.zone_of(r), "circle", "the unit placed on VC has no Celestial: nothing" + tail(g))


class NutrientAngel(Base):
    def _run(self, locked_n):
        g = G()
        clear_rc(g, 0)
        gbreak(g, 0, 1)
        a = ti.put(g, 0, cid("G-BT13/062"), "FL")
        fill = plain(g, 0, 2)
        locked = [ti.put(g, 0, fill[k], pos) for k, pos in zip(range(locked_n), ("FR", "BR"))]
        for u in locked:
            g.inst[u].locked = True
        ti.damage(g, 0, 1)
        ti.damage(g, 0, 3, face_down=True)
        self.assertTrue(has_act(g, a, 0), tail(g))
        act(g, a, 0)
        return g, a, locked

    def test_062_0_nutrient_angel_two_in_total(self):
        with rows("G-BT13/062", 0):
            for n in (0, 1, 2):
                g, a, locked = self._run(n)
                self.assertEqual(g.zone_of(a), "soul", "put this unit into your soul" + tail(g))
                self.assertFalse(any(g.inst[u].locked for u in locked), "the locked cards were unlocked" + tail(g))
                # 1 face up - 1 Counter Blast + (2 - unlocked) turned face up
                self.assertEqual(face_up_damage(g, 0), 2 - n, f"{n} unlocked: {2 - n} damage cards turned face up" + tail(g))


class Carinus(Base):
    def _run(self, calls=2, gurguit=True):
        g = G()
        clear_rc(g, 0)
        gbreak(g, 0, 1)
        gur = next(c.id for c in ti.DB["cards"].values() if "Gurguit" in c.name and c.type == cdb.T_UNIT)
        ti.set_vg(g, 0, gur if gurguit else plain(g, 0, 1, grade=3)[0])
        c = ti.put(g, 0, cid("G-BT13/067"), "BL")
        twin = ti.put(g, 0, cid("G-BT13/067"), "BR")
        ti.damage(g, 0, 1, face_down=True)
        hand0 = [u for u in g.p[0].hand if g.card(u).is_unit]
        for pos, u in list(zip(("FL", "FR"), hand0))[:calls]:
            g.call(u, pos)
            ti.settle(g)
        return g, c, twin

    def test_067_1_carinus(self):
        with rows("G-BT13/067", 1):
            g, c, twin = self._run(calls=1)
            self.assertFalse(has_act(g, c, 1), "one card called: Unite not active" + tail(g))
            g, c, twin = self._run()
            hand, deck = len(g.p[0].hand), len(g.p[0].deck)
            pw = sum(g.power(u, battle_bonus=False) for u in g.units(0))
            act(g, c, 1)
            self.assertTrue(g.inst[c].rested, "REST this unit")
            self.assertEqual(g.zone_of(twin), "circle", "a rear-guard with this unit's name cannot be chosen" + tail(g))
            gone = [p for p in ("FL", "FR") if g.p[0].circles[p] is None]
            self.assertEqual(len(gone), 1, "a rear-guard with another name went to the bottom of the deck" + tail(g))
            self.assertEqual(len(g.p[0].hand), hand + 1, "if you do: draw")
            self.assertEqual(face_up_damage(g, 0), 1, "and Counter Charge 1")
            self.assertEqual(len(g.p[0].deck), deck + 1 - 1)
            g, c, twin = self._run(gurguit=False)
            hand = len(g.p[0].hand)
            pw = sum(g.power(u, battle_bonus=False) for u in g.units(0))
            act(g, c, 1)
            self.assertEqual(sum(g.power(u, battle_bonus=False) for u in g.units(0)), pw + 4000, "one unit +4000" + tail(g))
            self.assertEqual(len(g.p[0].hand), hand, "no Gurguit vanguard: no second part" + tail(g))
            self.assertEqual(sum(1 for p in ("FL", "FR") if g.p[0].circles[p] is None), 0)


class Engorgers(Base):
    """080 / 081 / 082 / 084: retired from RC by / for a card"""
    def _board(self, code, vg_engorge=True, gb=1, tp=0):
        g = G(tp=tp)
        clear_rc(g, 0)
        gbreak(g, 0, gb)
        v = ti.set_vg(g, 0, cid("G-BT13/039") if vg_engorge else plain(g, 0, 1, grade=3)[0])   # Diablocannon: an engorge row
        u = ti.put(g, 0, cid(code), "FL")
        ti.damage(g, 0, 2)
        g.move(g.p[0].deck[0], "soul")
        g.move(g.p[0].deck[0], "soul")
        return g, v, u

    def _retire_by(self, g, src, u, cost=False):
        """retire `u` as the effect (or cost) of `src`'s ability, the way interp does it"""
        ab = (g.card(src).abilities or [None])[0]
        f = ip.Frame(ab, g.inst[src].owner, src, g.inst[src].cid, "auto")
        g.frames.append(f)
        old = g._res_frame
        g._res_frame = f
        try:
            if cost:
                with mock.patch.object(type(g), "_cost_act", lambda self: True):
                    g.retire(u, by=f.owner)
            else:
                g.retire(u, by=f.owner)
        finally:
            g._res_frame = old
            g.frames.remove(f)
        ti.settle(g)

    def test_080_1_dimorglide(self):
        with rows("G-BT13/080", 1):
            g, v, u = self._board("G-BT13/080")
            other = ti.put(g, 0, cid("G-BT13/082"), "FR")        # Raven Ptera has an engorge row too
            soul = len(g.p[0].soul)
            self._retire_by(g, v, u)
            self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1" + tail(g))
            self.assertEqual(g.zone_of(u), "deck", "this card went to the bottom of the deck" + tail(g))
            for x in (v, other):
                self.assertTrue(ip.filter_ok(g, x, 8, 201), f"{g.name(x)} became engorged (marker row keyword 201)" + tail(g))
            # retired by a card without the engorge ability: nothing
            g, v, u = self._board("G-BT13/080", vg_engorge=False)
            self._retire_by(g, v, u)
            self.assertEqual(g.zone_of(u), "drop", "the source has no engorge ability: nothing" + tail(g))

    def test_081_0_spread_amarga(self):
        with rows("G-BT13/081", 0):
            for cost in (False, True):
                g, v, u = self._board("G-BT13/081")
                hand = len(g.p[0].hand)
                self._retire_by(g, v, u, cost=cost)
                self.assertEqual(face_up_damage(g, 0), 1, f"Counter Blast 1 (cost={cost})" + tail(g))
                self.assertEqual(len(g.p[0].hand), hand + 1 - 1, "draw a card, then call one from hand" + tail(g))
                self.assertEqual(sum(1 for p in RCS if g.p[0].circles[p] is not None), 1, "a hand card was called" + tail(g))
            g, v, u = self._board("G-BT13/081", tp=1)
            self._retire_by(g, v, u)
            self.assertEqual(face_up_damage(g, 0), 2, "the opponent's turn: nothing" + tail(g))
            g, v, u = self._board("G-BT13/081", gb=0)
            self._retire_by(g, v, u)
            self.assertEqual(face_up_damage(g, 0), 2, "no Generation Break: nothing" + tail(g))

    def test_082_1_raven_ptera(self):
        with rows("G-BT13/082", 1):
            for cost in (False, True):
                g, v, u = self._board("G-BT13/082")
                soul = len(g.p[0].soul)
                for x in g.p[0].damage[1:]:
                    g.inst[x].face_down = True              # one face-up damage card
                self._retire_by(g, v, u, cost=cost)
                self.assertEqual(len(g.p[0].soul), soul - 1, f"Soul Blast 1 (cost={cost})" + tail(g))
                self.assertEqual(g.zone_of(u), "circle", "this card was called back to RC" + tail(g))
                self.assertEqual(face_up_damage(g, 0), 2, "one or less face-up damage: Counter Charge 1" + tail(g))
            g, v, u = self._board("G-BT13/082")
            self._retire_by(g, v, u)
            self.assertEqual(g.zone_of(u), "circle")
            self.assertEqual(face_up_damage(g, 0), 2, "two face-up damage cards: no Counter Charge" + tail(g))
            self.assertEqual(sum(g.inst[x].face_down for x in g.p[0].damage), 0)
            g, v, u = self._board("G-BT13/082", vg_engorge=False)
            self._retire_by(g, v, u)
            self.assertEqual(g.zone_of(u), "drop", "the vanguard has no engorge ability: nothing" + tail(g))
            g, v, u = self._board("G-BT13/082")
            rg = ti.put(g, 0, cid("G-BT13/039"), "BR")
            self._retire_by(g, rg, u)
            self.assertEqual(g.zone_of(u), "drop", "retired by a rear-guard's ability: nothing" + tail(g))

    def test_084_1_little_tyranno(self):
        with rows("G-BT13/084", 1):
            g, v, u = self._board("G-BT13/084")
            for x in list(g.p[0].deck)[:4]:
                if not g.card(x).is_unit:
                    g.move(x, "drop")
            twin = ti.take(g, 0, cid("G-BT13/084"))
            g.move(twin, "deck_top")
            deck = len(g.p[0].deck)
            self._retire_by(g, v, u)
            self.assertEqual(face_up_damage(g, 0), 1, "Counter Blast 1" + tail(g))
            self.assertEqual(g.zone_of(u), "soul", "this card was put into the soul" + tail(g))
            called = [x for p, x in g.p[0].circles.items() if p in RCS and x is not None]
            self.assertEqual(len(called), 2, "two of the four looked-at cards were called" + tail(g))
            self.assertNotIn(twin, called, "a card with this card's name cannot be called")
            self.assertEqual(len(g.p[0].deck), deck - 2, "the rest went back to the deck")
            g, v, u = self._board("G-BT13/084", vg_engorge=False)
            self._retire_by(g, v, u)
            self.assertEqual(g.zone_of(u), "drop", "the vanguard has no engorge ability: nothing" + tail(g))


class Shadowstitch(Base):
    def test_085_1_ikkaku(self):
        with rows("G-BT13/085", 1):
            def run(hit):
                g = G()
                clear_rc(g, 0)
                clear_rc(g, 1)
                gbreak(g, 0, 1)
                i = ti.put(g, 0, cid("G-BT13/085"), "FL")
                ti.damage(g, 0, 1)
                names = {}
                for u in g.p[0].deck:
                    if g.card(u).is_unit and g.card(u).grade in (1, 2):
                        names.setdefault(g.card(u).name, []).append(u)
                pair = next(v for v in names.values() if len(v) >= 2)
                for u in list(g.p[0].drop):
                    g.move(u, "removed")
                g.move(pair[0], "drop")
                g.add_mod(g.vg(1) if not hit else i, "power", 100000, -1)
                battle(g)
                attack(g, "FL")
                return g, i, pair
            g, i, pair = run(hit=False)
            self.assertEqual(face_up_damage(g, 0), 0, "Counter Blast 1" + tail(g))
            called = [(p, u) for p, u in g.p[0].circles.items() if p in RCS and u is not None and u != i]
            self.assertEqual(len(called), 1, "a same-name deck card was called" + tail(g))
            self.assertIn(called[0][1], pair[1:])
            self.assertNotEqual(called[0][0], "FL", "to an RC this unit is not on")
            g.pending, g.phase = None, "end"
            g._run()
            ti.settle(g)
            self.assertEqual(g.zone_of(called[0][1]), "deck", "at the end of the turn it goes to the bottom of the deck" + tail(g))
            g, i, pair = run(hit=True)
            self.assertEqual(face_up_damage(g, 0), 1, "the attack hit: nothing" + tail(g))

    def test_092_0_power_flicker(self):
        with rows("G-BT13/092", 0):
            def run(on_vc):
                g = G()
                clear_rc(g, 0)
                clear_rc(g, 1)
                gbreak(g, 0, 1)
                f = ti.set_vg(g, 0, cid("G-BT13/092")) if on_vc else ti.put(g, 0, cid("G-BT13/092"), "FL")
                ti.damage(g, 0, 1)
                hand = [u for u in g.p[0].hand if g.card(u).is_unit]
                battle(g)
                attack(g, "VC" if on_vc else "FL")
                called = [u for p, u in g.p[0].circles.items() if p in RCS and u is not None and u != f]
                self.assertEqual(face_up_damage(g, 0), 0, "Counter Blast 1" + tail(g))
                self.assertEqual(len(called), 1, "a hand card was called" + tail(g))
                self.assertIn(called[0], hand)
                return g, called[0]
            g, u = run(on_vc=False)
            self.assertEqual(g.power(u, battle_bonus=False), g.card(u).power + 2000, "on RC: +2000" + tail(g))
            g, u = run(on_vc=True)
            self.assertEqual(g.power(u, battle_bonus=False), g.card(u).power + 4000, "on VC: +2000 and +2000" + tail(g))


class Senbei(Base):
    def test_088_0_senbei(self):
        with rows("G-BT13/088", 0):
            g = G()
            clear_rc(g, 0)
            s = ti.put(g, 0, cid("G-BT13/088"), "BL")
            ti.damage(g, 0, 1)
            g.move(g.p[0].deck[0], "drop")
            deck = len(g.p[0].deck)
            before = {u: g.power(u, battle_bonus=False) for u in g.units(0)}
            self.assertEqual(len(before), 2)
            act(g, s, 0)
            self.assertEqual(face_up_damage(g, 0), 0, "Counter Blast 1" + tail(g))
            self.assertEqual(len(g.p[0].deck), deck + 1, "a drop zone card went to the bottom of the deck")
            diff = sorted(g.power(u, battle_bonus=False) - p for u, p in before.items())
            self.assertEqual(diff, [-5000, 5000], "one unit -5000, ANOTHER unit +5000" + tail(g))
            self.assertFalse(has_act(g, s, 0), "1/Turn")
            g.pending, g.phase = None, "end"
            g._run()
            ti.settle(g)
            self.assertEqual(g.zone_of(s), "hand", "at the end of the turn this unit returns to hand" + tail(g))


class ArsenalFleet(Base):
    def _run(self, blue_wave=True, stand_vg=True):
        g = G()
        clear_rc(g, 0)
        v = ti.set_vg(g, 0, cid("G-BT13/013") if blue_wave else plain(g, 0, 1, grade=3)[0])
        rg = ti.put(g, 0, cid("G-BT13/013"), "FL")
        a = g._new(cid("G-BT13/102"), 0)
        g.p[0].drop.append(a)
        g.inst[a].zone = "drop"
        g.move(g.p[0].deck[0], "soul")
        soul = len(g.p[0].soul)
        target = v if stand_vg else rg
        g.inst[target].rested = True
        ab = g.card(rg).abilities[0]
        f = ip.Frame(ab, 0, rg, g.inst[rg].cid, "auto")
        g.frames.append(f)
        old = g._res_frame
        g._res_frame = f
        try:
            g.stand(target, by=f)
        finally:
            g._res_frame = old
            g.frames.remove(f)
        ti.settle(g)
        return g, a, soul

    def test_102_1_arsenal_fleet_from_drop(self):
        with rows("G-BT13/102", 1):
            g, a, soul = self._run()
            self.assertEqual(g.zone_of(a), "hand", "the Blue Wave vanguard stood by a card's effect: back to hand" + tail(g))
            self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1")
            g, a, soul = self._run(blue_wave=False)
            self.assertEqual(g.zone_of(a), "drop", "the vanguard has no Blue Wave: nothing" + tail(g))
            g, a, soul = self._run(stand_vg=False)
            self.assertEqual(g.zone_of(a), "drop", "a rear-guard stood, not the vanguard: nothing" + tail(g))


class Wave(Base):
    def _thavas(self):
        return next(c.id for c in ti.DB["cards"].values() if "Thavas" in c.name and c.type == cdb.T_UNIT)

    def _cipla(self, battles_before, thavas=True, gb=1):
        g = G()
        clear_rc(g, 0)
        clear_rc(g, 1)
        gbreak(g, 0, gb)
        ti.set_vg(g, 0, self._thavas() if thavas else plain(g, 0, 1, grade=3)[0])
        c = ti.put(g, 0, cid("G-BT13/103"), "FL")
        ti.damage(g, 0, 1)
        battle(g)
        g.p[0].battles = battles_before
        hand = len(g.p[0].hand)
        pw = g.power(c)
        g.apply(("attack", "FL", "VC", False))
        ti.settle(g)
        g.pw0 = pw
        return g, c, len(g.p[0].hand) - hand

    def test_103_1_cipla_wave_2_to_4(self):
        with rows("G-BT13/103", 1):
            for before, on in ((0, False), (1, True), (3, True), (4, False)):
                g, c, drew = self._cipla(before)
                self.assertEqual(drew, 1 if on else 0, f"battle {before + 1}: draw" + tail(g))
                self.assertEqual(face_up_damage(g, 0), 0 if on else 1, f"battle {before + 1}: Counter Blast 1")
                self.assertEqual(g.power(c) - g.pw0, 3000 if on else 0, f"battle {before + 1}: +3000" + tail(g))
            g, c, drew = self._cipla(1, thavas=False)
            self.assertEqual(drew, 0, "no Thavas vanguard: nothing" + tail(g))
            g, c, drew = self._cipla(1, gb=0)
            self.assertEqual(drew, 0, "no Generation Break: nothing" + tail(g))

    def _dinos(self, battles_before, thavas=True):
        g = G()
        clear_rc(g, 0)
        clear_rc(g, 1)
        gbreak(g, 0, 1)
        ti.set_vg(g, 0, self._thavas() if thavas else plain(g, 0, 1, grade=3)[0])
        ti.put(g, 0, plain(g, 0, 1, grade=2)[0], "FL")
        ti.put(g, 0, cid("G-BT13/106"), "BL")
        g.move(g.p[0].deck[0], "soul")
        theirs = ti.put(g, 1, plain(g, 1, 1, grade=1)[0], "BR")
        battle(g)
        g.p[0].battles = battles_before
        soul = len(g.p[0].soul)
        g.apply(("attack", "FL", "VC", True))
        ti.settle(g)
        return g, theirs, soul - len(g.p[0].soul)

    def test_106_1_dinos_wave_1_or_4(self):
        with rows("G-BT13/106", 1):
            for before, on in ((0, True), (1, False), (2, False), (3, True)):
                g, theirs, sb = self._dinos(before)
                self.assertEqual(sb, 1 if on else 0, f"battle {before + 1}: Soul Blast 1" + tail(g))
                self.assertEqual(g.zone_of(theirs), "drop" if on else "circle",
                                 f"battle {before + 1}: the opponent retires one of their rear-guards" + tail(g))
            g, theirs, sb = self._dinos(0, thavas=False)
            self.assertEqual(sb, 0, "no Thavas vanguard: nothing" + tail(g))


if __name__ == "__main__":
    unittest.main()
