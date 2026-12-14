"""g-gaps ROUGH rows (helper h-rough-b, 2026-11-30): forced tests of the G-CB03 rough rows made exact
(bench_ggaps/rows/g_cb03_blessing_of_divas_rough.py), built with rowlab and put on the REAL cards of the vintage_g_cb03 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-rough-b \
        --targets rows_h-rough-b -- python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_rough_cb03_20261129
"""
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_cb03_blessing_of_divas", "vintage_g_cb03"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim import interp as ip           # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_cb03_rough", next(q for q in (Path(__file__).resolve().parents[3] / "sets" / SET / "_data" / "g_gaps_rough_rows.py", BENCH / "rows" / f"{SET}_rough.py") if q.exists()))   # the set's copy once integrated
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
BY, FLAGGED, PROBES = {}, {}, []
CARDS = ROOT / "sets" / SET / "cards" / "bermuda_triangle"


def built(fname, i):
    """the row as built in the set today (the card spec)"""
    a = json.loads((CARDS / fname).read_text(encoding="utf-8"))["abilities"][i]
    return {k: v for k, v in a.items() if k in ("from", "set", "clear", "entries", "steps")}


def merged(spec):
    key = str(spec.get("from", ""))[6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in FLAGGED:
        return spec
    s = {**FLAGGED[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


def setUpModule():
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in ti.DB["cards"].values()})
    if "G-CB03/001" not in BY:
        raise unittest.SkipTest("vintage_g_cb03 not in the card cache (VGSIM_EXTRA_MODS)")
    FLAGGED.update(json.loads((ROOT / "sets" / SET / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


def tearDownModule():
    for p in PROBES:
        print("PROBE", p)


def cid(code):
    return BY[code.upper()].id


class lab:
    def __init__(self, code, rows):
        self.c, self.items = BY[code.upper()], rows

    def __enter__(self):
        self.old = self.c.abilities
        ab = list(self.old)
        for i, s in self.items.items():
            ab[i] = rowlab.build(merged(s), self.c.id, i)[1]
        self.c.abilities = ab
        E._EVMAP.pop(self.c.id, None)
        return self

    def __exit__(self, *x):
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def rows_of(code):
    return R.ROWS[R.TWINS.get(code, code)]


def game():
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    return g


def new(g, i, c, zone, pos=None):
    u = g._new(c, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone != "deck":
        g.move(u, zone, pos) if pos else g.move(u, zone)
    return u


def gz(g, i, c, face_down):
    u = g._new(c, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", face_down
    return u


def plain(c):
    return c.is_unit and c.type != cdb.T_G and not c.trigger_kind and not c.code.upper().startswith("G-CB03")


def filler(g, i, pos):
    u = next(x for x in g.p[i].deck if plain(g.card(x)))
    g.move(u, "circle", pos)
    return u


def battle(g):
    g._cc = None
    g.pending, g.phase = None, "battle_start"
    g._run()


def safe_top(g, n=4):
    for _ in range(n):
        u = next(x for x in g.p[0].deck[6:] if plain(g.card(x)) and g.card(x).grade != 3)
        g.move(u, "deck_top")


def attack(g, a, t="VC", i=0):
    m = next(m for m in g._attack_moves(i) if m[1] == a and m[2] == t and not m[3])
    g.apply(m)


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def other_g(g):
    return find(lambda c: c.type == cdb.T_G and not c.code.upper().startswith("G-CB03")).id


class Lauris(unittest.TestCase):
    """G-CB03/001 + S01 #4: 'if all of your units are in harmony' now reads the vanguard too (zone 0x10001)"""

    def _run(self, code, row4, vc_harmony):
        g = game()
        z = gz(g, 0, cid(code), True)
        with lab(code, {4: row4}):
            g.stride(0, z)
            ti.settle(g)
            lc = g.inst[z].cid
            until = ip.until_of(g, 1)
            rgs = [filler(g, 0, p) for p in ("FL", "FR")]
            for u in rgs:                                        # the rear-guards are in harmony
                g.inst[u].granted.append([lc, 3, until])
            if vc_harmony:                                       # a unit placed behind VC: Lauris's own Harmony AUTO (#1)
                h = next(x for x in g.p[0].deck if plain(g.card(x)))
                g.move(h, "hand")
                g.call(h, "BC")
                ti.settle(g)
                rgs.append(h)
            g.inst[z].granted.append([lc, 4, until])            # the AUTO granted by #2
            safe_top(g)
            battle(g)
            c0 = g.crit(z)
            p0 = {u: g.power(u) for u in rgs}
            attack(g, "VC")
            ti.settle(g)
            return g, z, rgs, c0, p0

    def test_built_row_ignores_vc(self):
        # card-fixer 2026-12-06: the build now carries the exact row (zone 0x10001), and a stale textless copy of it that sat at
        # visible index 3 (moving the hidden marker / AUTO to 4 / 5) is removed; so as built it no longer fires here
        g, z, rgs, c0, p0 = self._run("G-CB03/001", built("G-CB03_001_celebrate_voice_lauris.json", 4), False)
        self.assertEqual(g.crit(z), c0, "as built: the vanguard is not in harmony, no critical")

    def test_exact(self):
        for code in ("G-CB03/001", "G-CB03/S01"):
            with self.subTest(code=code):
                g, z, rgs, c0, p0 = self._run(code, rows_of(code)[4], False)
                self.assertFalse(ip.filter_ok(g, z, 8, 147), "the vanguard is not in harmony")
                self.assertEqual(g.crit(z), c0, "not all units in harmony: no critical")
                self.assertTrue(all(g.power(u) == p0[u] for u in rgs), "no +5000")
                g, z, rgs, c0, p0 = self._run(code, rows_of(code)[4], True)
                self.assertTrue(ip.filter_ok(g, z, 8, 147), "the VC Harmony AUTO put Lauris in harmony")
                self.assertEqual(g.crit(z), c0 + 1, "all units in harmony: this unit critical +1")
                self.assertTrue(sum(g.power(u) == p0[u] + 5000 for u in rgs) >= 2, "up to three units +5000")


class Coral(unittest.TestCase):
    """G-CB03/003 + S03 #1: return up to (Coral cards in soul) rear-guards, +5000 for each returned"""

    def _run(self, code, row1, n_soul):
        g = game()
        z = gz(g, 0, cid(code), True)
        gz(g, 0, other_g(g), True)                               # the face-down card the cost turns face up
        ti.damage(g, 0, 2)
        coral = find(lambda c: c.is_unit and c.type != cdb.T_G and "Coral" in c.name and c.id != cid("G-CB03/003"))
        with lab(code, {1: row1}):
            g.stride(0, z)
            ti.settle(g)
            for u in list(g.p[0].soul):                          # the soul holds exactly n Coral cards (+ a non-Coral one)
                g.move(u, "drop")
            for _ in range(n_soul):
                new(g, 0, coral.id, "soul")
            rgs = [filler(g, 0, p) for p in ("FL", "FR", "BL")]
            safe_top(g)
            battle(g)
            p0 = g.power(z)
            attack(g, "VC")
            ti.settle(g)
            back = [u for u in rgs if g.zone_of(u) == "hand"]
            return g, z, back, p0

    def test_built_row_caps_at_two(self):
        g, z, back, p0 = self._run("G-CB03/003", built("G-CB03_003_frontier_star_coral.json", 1), 3)
        PROBES.append(f"G-CB03/003#1 as built, 3 Coral in soul: returned {len(back)}, power +{g.power(z) - p0}")

    def test_exact(self):
        for code in ("G-CB03/003", "G-CB03/S03"):
            for n, want in ((3, 3), (1, 1), (0, 0)):
                with self.subTest(code=code, soul=n):
                    g, z, back, p0 = self._run(code, rows_of(code)[1], n)
                    self.assertEqual(len(back), want, "rear-guards returned = Coral cards in the soul (up to)")
                    self.assertEqual(g.power(z) - p0, 5000 * want, "+5000 for each returned unit")
                    self.assertEqual(len([u for u in g.p[0].soul if "Coral" not in g.card(u).name]), 1, "Soul Charge 1 paid")


class Liddy(unittest.TestCase):
    """G-CB03/008 + S08 #2: option 2 calls only to an OPEN RC"""

    def _run(self, code, row2, option):
        g = game()
        ti.main_of(g, 1)
        new(g, 0, cid(code), "deck")
        z = ti.set_vg(g, 0, cid(code))
        new(g, 0, find(plain).id, "soul")
        ti.damage(g, 0, 2)
        olds = {p: filler(g, 0, p) for p in ("FL", "FR", "BL", "BC")}   # BR is the only open RC
        h = next(x for x in g.p[0].deck if plain(g.card(x)))
        g.move(h, "hand")
        seen, circles = [], []

        def pick(g_, kind, moves):
            seen.append((kind, moves[:6]))
            if kind == "ab_option":
                return moves[option]
            if kind == "ab_select":
                return next((m for m in moves if m[0] == "pick" and m[1] == h), None)
            if kind == "ab_circle":                              # take an OCCUPIED circle when one is offered
                circles.append(sorted(m[1] for m in moves if m[0] == "circle"))
                return next((m for m in moves if m[0] == "circle" and g_.p[0].circles[m[1]] is not None), None)
            return None
        with lab(code, {2: row2}):
            battle(g)
            attack(g, "VC", "VC", 1)
            ti.settle(g, pick)
        return g, z, olds, h, seen, circles

    @unittest.skip("card-fixer 2026-12-06: the built row is no longer the option choice; it is the chosen-RC row (place 39), "
                   "tested by test_cb03_liddy_chosen_rc_20261206")
    def test_built_row_calls_over(self):
        g, z, olds, h, seen, circles = self._run("G-CB03/008", built("G-CB03_008_great_ascent_liddy.json", 2), 1)
        PROBES.append(f"G-CB03/008#2 as built: circles offered {circles}, called to {g.pos_of(h)}")
        self.assertTrue(circles and len(circles[0]) > 1, "as built: occupied RCs are offered too")

    def test_exact(self):
        for code in ("G-CB03/008", "G-CB03/S08"):
            with self.subTest(code=code):
                g, z, olds, h, seen, circles = self._run(code, rows_of(code)[2], 1)
                PROBES.append(f"{code} Liddy prompts: {[k for k, _ in seen]}, circles offered {circles}")
                self.assertEqual(circles, [["BR"]], "only the open RC is offered")
                self.assertEqual(g.pos_of(h), "BR", "called to the open RC")
                self.assertTrue(all(g.pos_of(u) == p for p, u in olds.items()), "no unit retired or moved")


class Sapphire(unittest.TestCase):
    """G-CB03/040 #1: the ORIGINAL name of the unit placed on VC (filter 33)"""

    def _board(self, row1):
        g = game()
        s = new(g, 0, cid("G-CB03/040"), "circle", "FL")
        mate = new(g, 0, cid("G-CB03/040"), "circle", "FR")      # another PR♥ISM rear-guard
        return g, s, mate

    def _stride_over_prism(self, row1, prism_g=False):
        g, s, mate = self._board(row1)
        prism3 = find(lambda c: c.is_unit and c.type != cdb.T_G and c.grade == 3 and "PR♥ISM" in c.name)
        gu = BY["G-CB03/002"] if prism_g else find(lambda c: c.type == cdb.T_G and "PR♥ISM" not in c.name
                                                   and c.code.upper().startswith("G-CB03"))
        with lab("G-CB03/040", {1: row1}):
            new(g, 0, prism3.id, "deck")
            ti.set_vg(g, 0, prism3.id)                           # the PR♥ISM heart, placed without events
            z = gz(g, 0, gu.id, True)
            g.stride(0, z)
            ti.settle(g)
            self.assertTrue(any("PR♥ISM" in n for n in g.names(z)), "the G unit has the heart's name (6.5.1.3)")
        return g, mate

    def test_built_row_reads_current_name(self):
        g, mate = self._stride_over_prism(built("G-CB03_040_brand_new_pr_ism_sapphire.json", 1))
        PROBES.append(f"G-CB03/040#1 as built, non-PR♥ISM G unit over a PR♥ISM heart: mate {g.zone_of(mate)}")
        g, mate = self._stride_over_prism(built("G-CB03_040_brand_new_pr_ism_sapphire.json", 1), prism_g=True)
        PROBES.append(f"G-CB03/040#1 as built, PR♥ISM G unit strides: mate {g.zone_of(mate)} (vgsim's filter 2 reads the printed name here)")

    def test_exact(self):
        g, mate = self._stride_over_prism(R.ROWS["G-CB03/040"][1])
        self.assertEqual(g.zone_of(mate), "circle", "a G unit without PR♥ISM in its original name: nothing")
        g, mate = self._stride_over_prism(R.ROWS["G-CB03/040"][1], prism_g=True)
        self.assertEqual(g.zone_of(mate), "hand", "a PR♥ISM G unit (Sunshine Vert) strides: the other PR♥ISM rear-guard returns")
        g, s, mate = self._board(None)
        prism3 = find(lambda c: c.is_unit and c.type != cdb.T_G and c.grade == 3 and "PR♥ISM" in c.name)
        with lab("G-CB03/040", {1: R.ROWS["G-CB03/040"][1]}):
            h = new(g, 0, prism3.id, "hand")
            g.ride_effect(h, 0)
            ti.settle(g)
        self.assertEqual(g.zone_of(mate), "hand", "a grade 3 PR♥ISM placed on VC: the other PR♥ISM rear-guard returns")


if __name__ == "__main__":
    unittest.main()
