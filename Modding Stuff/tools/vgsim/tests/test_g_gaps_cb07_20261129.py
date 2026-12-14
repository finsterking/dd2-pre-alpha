"""g-gaps 2026-11-29 (helper h-cb07): forced tests of the parked G-CB07 rows (bench_ggaps/rows/g_cb07_divas_festa.py), built with
the build tool's own build_ability (rowlab) and put on the REAL cards of the vintage_g_cb07 overlay.

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 ../tools/lane.py run light --who h-cb07 --targets rows_h-cb07 -- \
        python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_cb07_20261129
"""
import contextlib
import importlib.util
import json
import os
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET, MOD = "g_cb07_divas_festa", "vintage_g_cb07"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:      # the set's own overlay list (as force_new.py)
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + [MOD]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import carddb as cdb          # noqa: E402
from vgsim import engine as E            # noqa: E402
from vgsim import interp as ip           # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import rowlab           # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_cb07", next(q for q in (ROOT / "sets" / SET / "_data" / "g_gaps_rows.py",
                                                                         BENCH / "rows" / f"{SET}.py") if q.exists()))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)
TEXT = {"from": "D-BT05/039#1", "set": {"keyword": 0}}
BY = {}
PROBES = []
FLAGGED = {}


def merged(spec):
    """hand_encodings._with_remaps: the importer's remaps of a flagged Super row go under the OWN entry's own sets"""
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
    if "G-CB07/002" not in BY:
        raise unittest.SkipTest("vintage_g_cb07 not in the card cache (VGSIM_EXTRA_MODS)")
    FLAGGED.update(json.loads((ROOT / "sets" / SET / "_data" / "super_hand.json").read_text(encoding="utf-8")).get("_flagged", {}))


def tearDownModule():
    for p in PROBES:
        print("PROBE", p)


def cid(code):
    return BY[code.upper()].id


class lab:
    """the rows file's rows of `base` (and its hidden rows) on card `code` (the base itself or a twin) for a with block"""

    def __init__(self, code, base=None, rows=None):
        base = base or code
        self.c = BY[code.upper()]
        self.items = dict(R.ROWS.get(base, {}) if rows is None else rows)
        for i, s in enumerate(R.HIDDEN.get(base, [])):
            if s is not None:
                self.items[i] = s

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


def labs(*codes):
    st = contextlib.ExitStack()
    for c in codes:
        st.enter_context(lab(c, R.TWINS.get(c, c)))
    return st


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
    """a NEW copy of card c (id) of player i in a zone / on a circle"""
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


def filler(g, i, pos, pred=lambda c: True):
    u = next(x for x in g.p[i].deck if g.card(x).is_unit and g.card(x).type != cdb.T_G and pred(g.card(x)))
    g.move(u, "circle", pos)
    return u


def battle(g):
    g._cc = None
    g.pending, g.phase = None, "battle_start"
    g._run()


def pump(g, u):
    g.add_mod(u, "power", 200000, g.turn)                  # the attack hits whatever the guard
    g._cc = None


def safe_top(g, n=3):
    """n non-trigger, non-grade-3 cards on top of player 0's deck: the drive checks are under control"""
    for _ in range(n):
        u = next(x for x in g.p[0].deck[5:] if not g.card(x).trigger_kind and g.card(x).type != cdb.T_G and g.card(x).grade != 3)
        g.move(u, "deck_top")


def attack(g, a, t="VC", boost=False):
    m = next(m for m in g._attack_moves(0) if m[1] == a and m[2] == t and bool(m[3]) == boost)
    g.apply(m)


def act(g, u, pick=None):
    if g.pending is None:
        g._run()
    ms = [m for m in g.legal_moves() if m[0] == "act" and m[1] == u]
    if not ms:
        return False
    g.apply(ms[0])
    ti.settle(g, pick)
    return True


def find(pred):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if pred(c))


def harmony(g, u):
    return ip.filter_ok(g, u, 8, R.IN_HARMONY)


OTHER_G = "G-CB07/003"


class Tirua(unittest.TestCase):
    """G-CB07/002 + S01 #2"""

    def _run(self, code, rows, gz_up, n_rg):
        g = game()
        z = gz(g, 0, cid(code), True)
        for _ in range(gz_up):
            gz(g, 0, cid(OTHER_G), False)
        with (lab(code, rows=rows) if rows is not None else contextlib.nullcontext()):
            g.stride(0, z)
            ti.settle(g)
            rgs = [filler(g, 0, pos) for pos in ("FL", "FR", "BL")[:n_rg]]
            d0 = g.drive(z)
            battle(g)
            g.stood, orig = [], g.stand
            g.stand = lambda u, by=None: (g.stood.append(u), orig(u, by))[1]
            attack(g, "VC")
            ti.finish_battle(g)
            ti.settle(g)
            return g, z, rgs, d0

    def test_built_row_is_dead(self):
        """the row as built in the set (their event 16 = the delayed-row event): nothing happens at the end of the battle"""
        g, z, rgs, d0 = self._run("G-CB07/002", None, 3, 3)
        PROBES.append(f"G-CB07/002#2 as built (event 16), GB3 by 3 face-up G cards: rear-guards put = "
                      f"{sum(g.zone_of(u) == 'deck' for u in rgs)}, stood = {z in g.stood}")
        self.assertTrue(all(g.zone_of(u) == "circle" for u in rgs))
        self.assertNotIn(z, g.stood)

    def test_two_put(self):
        g, z, rgs, d0 = self._run("G-CB07/002", {2: R.TIRUA}, 2, 2)
        self.assertTrue(all(g.zone_of(u) == "deck" for u in rgs), "both went to the deck")
        self.assertEqual(set(g.p[0].deck[:2]), set(rgs), "on the bottom")
        self.assertNotIn(z, g.stood, "only two put: no {STAND}")

    def test_exact_gb3(self):
        """Tirua on VC + two face-up G cards = GB3: the built row's extra G-zone test, then the rows file's row"""
        g, z, rgs, d0 = self._run("G-CB07/002", None, 2, 3)
        PROBES.append(f"G-CB07/002#2 as built, Tirua on VC + 2 face-up G cards (GB3): rear-guards put = "
                      f"{sum(g.zone_of(u) == 'deck' for u in rgs)}, stood = {z in g.stood}")
        for code in ("G-CB07/002", "G-CB07/S01"):
            with self.subTest(code=code):
                g, z, rgs, d0 = self._run(code, {2: R.TIRUA}, 2, 3)
                self.assertEqual(set(g.p[0].deck[:3]), set(rgs))
                self.assertIn(z, g.stood, "three put: this unit {STAND}s")
                self.assertEqual(g.drive(z), d0 - 2, "drive -2")
        g, z, rgs, d0 = self._run("G-CB07/002", {2: R.TIRUA}, 1, 3)       # GB2 only: the keyword gate holds
        self.assertTrue(all(g.zone_of(u) == "circle" for u in rgs), "GB2: no ability")


class Harmony(unittest.TestCase):
    """G-CB07/003 + S02 #1 (VC), 014 #0, 024 #0, 041 #0, 043 #1"""

    def test_rc(self):
        for code in ("G-CB07/014", "G-CB07/024", "G-CB07/041", "G-CB07/043"):
            with self.subTest(code=code), labs(code):
                g = game()
                h = new(g, 0, cid(code), "circle", "FL")
                self.assertTrue(ip.filter_ok(g, h, 8, R.KW_HARMONY), "has the harmony ability (keyword 146)")
                self.assertFalse(harmony(g, h))
                a, b = g.p[0].hand[0], g.p[0].hand[1]
                g.call(a, "FR")                                         # another column: nothing
                ti.settle(g)
                self.assertFalse(harmony(g, h))
                g.call(b, "BL")
                ti.settle(g)
                self.assertTrue(harmony(g, h), "this unit is in harmony")
                self.assertTrue(harmony(g, b), "the placed unit is in harmony")
                self.assertFalse(harmony(g, a))

    def test_vc(self):
        for code in ("G-CB07/003", "G-CB07/S02"):
            with self.subTest(code=code), labs(code):
                g = game()
                z = gz(g, 0, cid(code), True)
                g.stride(0, z)
                ti.settle(g)
                a, b = g.p[0].hand[0], g.p[0].hand[1]
                g.call(a, "FL")
                ti.settle(g)
                self.assertFalse(harmony(g, z))
                g.call(b, "BC")
                ti.settle(g)
                self.assertTrue(harmony(g, z))
                self.assertTrue(harmony(g, b))


class Akari(unittest.TestCase):
    """G-CB07/041 #1"""

    def _board(self, in_harmony, attacker_is_akari=False):
        g = game()
        akari = new(g, 0, cid("G-CB07/041"), "circle", "FL" if attacker_is_akari else "BL")
        lauris = new(g, 0, cid("G-CB07/043"), "circle", "FR")
        other = g.p[0].hand[0]
        if in_harmony:
            g.call(other, "BL" if attacker_is_akari else "FL")
        else:
            g.move(other, "circle", "BR" if attacker_is_akari else "FL")
            if attacker_is_akari:
                pass
        ti.settle(g)
        return g, akari, lauris, other

    def test_boosted_hit(self):
        with labs("G-CB07/041", "G-CB07/043"):
            g, akari, lauris, other = self._board(True)
            self.assertTrue(harmony(g, akari))
            battle(g)
            pump(g, g.p[0].circles["FL"])
            h0 = len(g.p[0].hand)
            attack(g, "FL", boost=True)
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(g.zone_of(akari), "soul", "cost: this unit into the soul")
            self.assertEqual(g.zone_of(lauris), "hand", "the rear-guard with the harmony ability returned to hand")
            self.assertEqual(g.zone_of(other), "circle", "a unit without the harmony ability cannot be chosen")
            self.assertEqual(len(g.p[0].hand), h0 + 2, "drew one + the returned card")

    def test_own_attack_hit(self):
        with labs("G-CB07/041", "G-CB07/043"):
            g, akari, lauris, other = self._board(True, attacker_is_akari=True)
            self.assertTrue(harmony(g, akari))
            battle(g)
            pump(g, akari)
            h0 = len(g.p[0].hand)
            attack(g, "FL")
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(g.zone_of(akari), "soul")
            self.assertEqual(len(g.p[0].hand), h0 + 2)

    def test_not_in_harmony(self):
        with labs("G-CB07/041", "G-CB07/043"):
            g, akari, lauris, other = self._board(False)
            self.assertFalse(harmony(g, akari))
            battle(g)
            pump(g, g.p[0].circles["FL"])
            h0 = len(g.p[0].hand)
            attack(g, "FL", boost=True)
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(g.zone_of(akari), "circle", "not in harmony: no ability")
            self.assertEqual(len(g.p[0].hand), h0)


class DriveChecks(unittest.TestCase):
    def test_raindear(self):
        """G-CB07/010 + S09 #0: your drive check reveals this card"""
        for code in ("G-CB07/010", "G-CB07/S09"):
            with self.subTest(code=code), labs(code):
                g = game()
                r = new(g, 0, cid(code), "circle", "FR")
                safe_top(g)
                top = new(g, 0, cid(code), "deck_top")
                battle(g)
                d = g.drive(g.vg(0))
                h0, p0, c0 = len(g.p[0].hand), g.power(r), g.crit(r)
                attack(g, "VC")
                ti.finish_battle(g)
                ti.settle(g)
                self.assertEqual(g.zone_of(top), "hand", "the drive check card")
                self.assertEqual(len(g.p[0].hand), h0 + d - 1, "+ the drive checks, -1 discarded for the cost")
                self.assertEqual(g.power(r), p0 + 5000, "the Raindear unit +5000")
                self.assertEqual(g.crit(r), c0 + 1, "critical +1")

    def test_rumie(self):
        """G-CB07/046 #1: your drive check reveals a grade 3"""
        for grade3 in (True, False):
            with self.subTest(grade3=grade3), labs("G-CB07/046"):
                g = game()
                new(g, 0, cid("G-CB07/046"), "circle", "BR")
                d = new(g, 0, cid("G-CB07/010"), "drop")
                safe_top(g)
                if grade3:
                    new(g, 0, cid("G-CB07/014"), "deck_top")             # Nina, grade 3
                battle(g)
                attack(g, "VC")
                ti.finish_battle(g)
                ti.settle(g)
                self.assertEqual(g.zone_of(d), "hand" if grade3 else "drop")


class Shibuki(unittest.TestCase):
    """G-CB07/034 #1: end of the battle this unit was boosted by a Shizuku unit"""

    def _run(self, shizuku):
        g = game()
        s = new(g, 0, cid("G-CB07/034"), "circle", "FL")
        if shizuku:
            c = find(lambda c: "Shizuku" in c.name and c.grade <= 1 and c.type != cdb.T_G and c.skill == cdb.SK_BOOST)
            new(g, 0, c.id, "circle", "BL")
        else:
            filler(g, 0, "BL", lambda c: c.grade <= 1 and c.skill == cdb.SK_BOOST)
        ti.damage(g, 0, 1)
        g.move(g.p[0].deck[0], "soul")
        battle(g)
        h0, s0 = len(g.p[0].hand), len(g.p[0].soul)
        attack(g, "FL", boost=True)
        ti.finish_battle(g)
        ti.settle(g)
        return g, s, h0, s0

    def test_boosted_by_shizuku(self):
        with labs("G-CB07/034"):
            g, s, h0, s0 = self._run(True)
            self.assertEqual(g.zone_of(s), "hand", "cost: this unit back to hand")
            self.assertEqual(len(g.p[0].soul), s0 - 1, "Soul Blast 1")
            self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), 1, "Counter Blast 1")
            self.assertEqual(len(g.p[0].hand), h0 + 2, "this unit + one drawn")

    def test_other_booster(self):
        with labs("G-CB07/034"):
            g, s, h0, s0 = self._run(False)
            self.assertEqual(g.zone_of(s), "circle")
            self.assertEqual(len(g.p[0].hand), h0)


class Lacol(unittest.TestCase):
    """G-CB07/042 #0"""

    def _run(self, deck_left):
        g = game()
        lacol = new(g, 0, cid("G-CB07/042"), "circle", "FL")
        gz(g, 0, cid(OTHER_G), False)
        gz(g, 0, cid(OTHER_G), False)
        icpt = filler(g, 1, "FL", lambda c: c.grade == 2)
        while len(g.p[0].deck) > deck_left:
            g.move(g.p[0].deck[0], "drop")
        battle(g)
        attack(g, "FL")
        ti.settle(g)
        return g, icpt

    def test_three_or_less(self):
        with labs("G-CB07/042"):
            g, icpt = self._run(3)
            log = "\n".join(g.log_lines)
            self.assertIn("the opponent cannot call to (GC) this battle", log)
            self.assertIn(f"{g.name(icpt)} cannot intercept", log)
            self.assertFalse(g.pending is not None and g.pending[1] == "guard", "no guard move was left: the step passed")

    def test_four_cards(self):
        with labs("G-CB07/042"):
            g, icpt = self._run(4)
            self.assertEqual(g.pending[1], "guard")
            self.assertNotIn("cannot intercept", "\n".join(g.log_lines))
            self.assertFalse(g.has_status(icpt, "cant_intercept"))
            self.assertTrue([m for m in g.legal_moves() if m != ("done",)], "the opponent may guard")


class Lucille(unittest.TestCase):
    """G-CB07/036 #0"""

    def _run(self, by_effect, turn_of=0):
        g = game()
        gz(g, 0, cid(OTHER_G), False)
        gz(g, 0, cid(OTHER_G), False)
        filler(g, 0, "FR")
        filler(g, 0, "BR")
        u = new(g, 0, cid("G-CB07/036"), "hand")
        g.tp = turn_of
        base = {x: g.power(x) for x in g.units(0)}
        base[u] = g.card(u).power
        g._cc = None
        if by_effect:                                           # an ability of your vanguard is resolving (its frame = the source)
            g._res_frame = SimpleNamespace(holder=g.vg(0), owner=0, cid=g.inst[g.vg(0)].cid, results=[], called=[], ctx={})
        try:
            g.call(u, "FL", by=g.vg(0) if by_effect else None)
        finally:
            g._res_frame = None
        ti.settle(g)
        return sum(g.power(x) == base[x] + 5000 for x in g.units(0))

    def test_placed_by_effect(self):
        with labs("G-CB07/036"):
            self.assertEqual(self._run(True), 3, "three units +5000")

    def test_normal_call(self):
        with labs("G-CB07/036"):
            self.assertEqual(self._run(False), 0, "a normal call is not 'for the effect or cost of cards'")

    def test_opponents_turn(self):
        with labs("G-CB07/036"):
            self.assertEqual(self._run(True, turn_of=1), 0, "not during your turn")


class Rides(unittest.TestCase):
    def test_salena(self):
        """G-CB07/025 #0"""
        for mermaid in (True, False):
            with self.subTest(mermaid=mermaid), labs("G-CB07/025"):
                g = game()
                if mermaid:
                    ti.set_vg(g, 0, R.MERMAID_IDOL)
                old = g.vg(0)
                sup = new(g, 0, R.SUPER_IDOL, "deck")
                s = new(g, 0, cid("G-CB07/025"), "hand")
                h0 = len(g.p[0].hand)
                used = act(g, s)
                self.assertEqual(used, mermaid, "only with Mermaid Idol, Riviere as your vanguard")
                if mermaid:
                    self.assertEqual(g.vg(0), sup, "rode Super Idol, Riviere")
                    self.assertFalse(g.inst[sup].rested)
                    self.assertEqual(g.zone_of(s), "soul", "cost: this card into the soul")
                    self.assertEqual(g.zone_of(old), "soul")
                    self.assertEqual(len(g.p[0].hand), h0 - 2, "this card + one discarded")

    def test_fria(self):
        """G-CB07/029 #0"""
        for grade0 in (True, False):
            with self.subTest(grade0=grade0), labs("G-CB07/029"):
                g = game()
                if not grade0:
                    ti.set_vg(g, 0, R.SUPER_IDOL)
                else:
                    self.assertEqual(g.grade(g.vg(0)), 0)
                mer = new(g, 0, R.MERMAID_IDOL, "deck")
                s = new(g, 0, cid("G-CB07/029"), "hand")
                h0 = len(g.p[0].hand)
                used = act(g, s)
                self.assertEqual(used, grade0, "only with a grade 0 vanguard")
                if grade0:
                    self.assertEqual(g.vg(0), mer, "rode Mermaid Idol, Riviere")
                    self.assertEqual(g.zone_of(s), "soul")
                    self.assertEqual(len(g.p[0].hand), h0 - 2)

    def test_trois(self):
        """G-CB07/008 + S07 #0"""
        for code in ("G-CB07/008", "G-CB07/S07"):
            for from_g3 in (True, False):
                with self.subTest(code=code, from_g3=from_g3), labs(code):
                    g = game()
                    ti.set_vg(g, 0, cid("G-CB07/014") if from_g3 else R.SUPER_IDOL)     # Nina grade 3 / Super Idol grade 2
                    ti.damage(g, 0, 1)
                    top = new(g, 0, R.TOP_IDOL, "deck")
                    leg = gz(g, 0, cid("G-CB05/008"), True)                        # Legendary Idol, Riviere (G unit)
                    t = new(g, 0, cid(code), "hand")
                    h0, n_deck = len(g.p[0].hand), len(g.p[0].deck)
                    self.assertTrue(act(g, t))
                    self.assertIn(g.pos_of(t), RCS, "this card was called to RC")
                    self.assertEqual(sum(g.inst[u].face_down for u in g.p[0].damage), 1, "Counter Blast 1")
                    self.assertEqual(len(g.p[0].hand), h0 - 2, "this card + one hand card to the deck")
                    self.assertEqual(len(g.p[0].deck), n_deck, "+1 hand card, -1 Top Idol")
                    if from_g3:
                        self.assertEqual(g.vg(0), leg, "rode from a grade 3: the Riviere G unit Strides")
                        self.assertIn(top, g.p[0].heart, "on Top Idol, Riviere as its heart")
                    else:
                        self.assertEqual(g.vg(0), top, "rode Top Idol, Riviere")
                        self.assertFalse(g.inst[top].rested, "as {STAND}")
                        self.assertEqual(g.zone_of(leg), "gzone", "rode from a grade 2: no Stride")

    def test_trois_grade1_vanguard(self):
        with labs("G-CB07/008"):
            g = game()
            ti.damage(g, 0, 1)
            top = new(g, 0, R.TOP_IDOL, "deck")
            t = new(g, 0, cid("G-CB07/008"), "hand")
            v = g.vg(0)
            act(g, t)
            self.assertEqual(g.vg(0), v, "vanguard below grade 2: no ride")
            self.assertEqual(g.zone_of(top), "deck")


class Honoka(unittest.TestCase):
    """G-CB07/033 #0"""

    def _run(self, option, coral_vg=True):
        g = game()
        corals = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                  if "Coral" in c.name and c.type != cdb.T_G and c.is_unit]
        if coral_vg:
            ti.set_vg(g, 0, corals[0].id)
        target = new(g, 0, corals[-1].id, "deck_top")
        h = new(g, 0, cid("G-CB07/033"), "hand")

        def pick(g_, kind, moves):
            if kind == "ab_option":
                return next(m for m in moves if m[1] == option)
            return None
        return g, h, target, act(g, h, pick)

    def test_hand(self):
        with labs("G-CB07/033"):
            g, h, target, used = self._run(0)
            self.assertTrue(used)
            self.assertEqual(g.zone_of(h), "drop", "cost: this card into the drop zone")
            self.assertEqual(g.zone_of(target), "hand")

    def test_soul(self):
        with labs("G-CB07/033"):
            g, h, target, used = self._run(1)
            self.assertEqual(g.zone_of(target), "soul")

    def test_no_coral_vanguard(self):
        with labs("G-CB07/033"):
            g, h, target, used = self._run(0, coral_vg=False)
            self.assertFalse(used)


class Rhone(unittest.TestCase):
    """G-CB07/045B / 045W #1"""

    def test_return_and_fetch(self):
        duo = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
               if c.name.startswith("Duo ") and c.type != cdb.T_G and c.is_unit and not c.trigger_kind]
        a = duo[0]
        b = next(c for c in duo if c.name != a.name)
        for code in ("G-CB07/045B", "G-CB07/045W"):
            with self.subTest(code=code), labs(code):
                g = game()
                new(g, 0, cid(code), "circle", "BC")
                rg = new(g, 0, a.id, "circle", "FR")
                same = [new(g, 0, a.id, "deck_top") for _ in range(2)]
                other = new(g, 0, b.id, "deck_top")
                for _ in range(3):                                          # cards above them: the drive check takes none of ours
                    u = next(x for x in g.p[0].deck[8:] if not g.card(x).trigger_kind and not g.card(x).name.startswith("Duo "))
                    g.move(u, "deck_top")
                battle(g)
                pump(g, g.vg(0))
                attack(g, "VC", boost=True)

                def pick(g_, kind, moves):                          # the cost: the Duo rear-guard on FR, not Rhone
                    return next((m for m in moves if len(m) > 1 and (m[1] == rg or m[1] == (rg,))), None)   # cost options are tuples
                ti.finish_battle(g, pick)
                ti.settle(g, pick)
                self.assertEqual(g.zone_of(rg), "hand", "the Duo rear-guard returned to hand\n" + "\n".join(g.log_lines[-45:]))
                self.assertTrue(all(g.zone_of(u) == "hand" for u in same), "the same-name cards of the seven went to hand\n"
                                + "\n".join(g.log_lines[-25:]))
                self.assertEqual(g.zone_of(other), "deck", "another name stays in the deck")

    def test_probe_trigger(self):
        """probe only: the Super's own steps on event 30 (does the trigger fire, does the effect return run)"""
        probe = {"from": "super:17711#1", "set": {"triggers[0].event": 30, **R.NOFILT}}
        duo = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
                   if c.name.startswith("Duo ") and c.type != cdb.T_G and c.is_unit and not c.trigger_kind)
        with lab("G-CB07/045B", rows={1: probe}):
            g = game()
            new(g, 0, cid("G-CB07/045B"), "circle", "BC")
            rg = new(g, 0, duo.id, "circle", "FR")
            battle(g)
            pump(g, g.vg(0))
            attack(g, "VC", boost=True)
            ti.finish_battle(g)
            ti.settle(g)
            PROBES.append(f"Rhone probe (Super steps, event 30): rear-guard now in {g.zone_of(rg)}; log: "
                          + " | ".join(l for l in g.log_lines if "Rhone" in l or "hits" in l or "boost" in l)[:900])

    def test_no_duo_rearguard(self):
        with labs("G-CB07/045B"):
            g = game()
            new(g, 0, cid("G-CB07/045B"), "circle", "BC")
            battle(g)
            pump(g, g.vg(0))
            n = len(g.p[0].deck)
            d = g.drive(g.vg(0))
            attack(g, "VC", boost=True)
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(len(g.p[0].deck), n - d, "nothing returned: no look, only the drive check left the deck")


class Results(unittest.TestCase):
    def test_meer(self):
        """G-CB07/005 + S04 #1"""
        duo = [c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id)
               if c.name.startswith("Duo ") and c.type != cdb.T_G and c.is_unit]
        a = next(c for c in duo if c.grade <= 2)
        b = next(c for c in duo if c.name != a.name and c.grade <= 2)
        heart = next(c for c in duo if c.grade == 3)
        for code in ("G-CB07/005", "G-CB07/S04"):
            for pick_a in (True, False):
                with self.subTest(code=code, pick_a=pick_a), labs(code):
                    g = game()
                    ti.set_vg(g, 0, heart.id)
                    z = gz(g, 0, cid(code), True)
                    gz(g, 0, cid(code), True)                                # the cost turns this one face up: one face-up Meer
                    g.stride(0, z)
                    ti.settle(g)
                    a1, a2 = new(g, 0, a.id, "circle", "FL"), new(g, 0, a.id, "circle", "FR")
                    b1 = new(g, 0, b.id, "circle", "BL")
                    x = filler(g, 0, "BR", lambda c: not c.name.startswith("Duo "))
                    p0, c0 = g.power(z), g.crit(z)
                    self.assertTrue(act(g, z, ti.pick_card(a.id if pick_a else b.id)))
                    self.assertEqual(g.zone_of(x), "circle")
                    if pick_a:
                        self.assertEqual([g.zone_of(u) for u in (a1, a2, b1)], ["hand", "hand", "circle"],
                                         "every rear-guard with the chosen name returned")
                        self.assertEqual(g.power(z), p0 + 5000, "two returned: +5000")
                        self.assertEqual(g.crit(z), c0 + 1, "two returned: critical +1")
                    else:
                        self.assertEqual([g.zone_of(u) for u in (a1, a2, b1)], ["circle", "circle", "hand"])
                        self.assertEqual((g.power(z), g.crit(z)), (p0, c0), "one returned: nothing per two")

    def test_ange(self):
        """G-CB07/009 + S08 #0"""
        for code in ("G-CB07/009", "G-CB07/S08"):
            for mine, theirs in ((True, True), (False, True), (True, False)):
                with self.subTest(code=code, mine=mine, theirs=theirs), labs(code):
                    g = game()
                    nina = new(g, 0, cid("G-CB07/014"), "deck")              # a card with GB2 (its #2 row has keyword 16)
                    m = filler(g, 0, "FL", lambda c: c.id != cid("G-CB07/014")) if mine else None
                    o = filler(g, 1, "FL") if theirs else None
                    ange = new(g, 0, cid(code), "hand")
                    h0, n_soul = len(g.p[0].hand) - 1, len(g.p[0].soul)
                    g.ride_effect(ange, 0)
                    g._cc = None
                    ti.settle(g, ti.pick_card(cid("G-CB07/014")))
                    self.assertEqual(g.vg(0), ange)
                    self.assertEqual(len(g.p[0].soul), n_soul + 1 - 1, "the old vanguard in, Soul Blast 1 out")
                    if mine:
                        self.assertEqual(g.zone_of(m), "hand")
                    if theirs:
                        self.assertEqual(g.zone_of(o), "hand")
                    self.assertEqual(g.zone_of(nina), "hand" if mine else "deck", "your card returned: the GB2 search")
                    self.assertEqual(len(g.p[0].hand), h0 + (2 if mine else 0) + (1 if theirs else 0),
                                     "your returned card + the searched card / one drawn for the opponent's")


if __name__ == "__main__":
    unittest.main()
