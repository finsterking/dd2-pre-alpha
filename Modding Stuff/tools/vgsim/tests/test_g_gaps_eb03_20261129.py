"""g-gaps 2026-11-29 (helper h-eb): forced tests of the parked G-EB03 rows (bench_ggaps/rows/g_eb03_the_galaxy_star_gate.py), built
with the build tool (rowlab.build) and put on the REAL cards of the set's vgsim overlay (vintage_g_eb03 + its run_set "with"
list; the module sets VGSIM_EXTRA_MODS itself when it is not given).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_eb03_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest import mock

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET = "g_eb03_the_galaxy_star_gate"
os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_eb03"]))

from vgsim import carddb as cdb          # noqa: E402
from vgsim import interp as ip           # noqa: E402
from vgsim.engine import RCS             # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests import rowlab           # noqa: E402

_spec = importlib.util.spec_from_file_location("rows_" + SET, next(q for q in (  # the set's copy once integrated
    ROOT / "sets" / SET / "_data" / "g_gaps_rows.py", ROOT / "bench_ggaps" / "rows" / (SET + ".py")) if q.exists()))
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

BY_CODE, PLAIN_G, FLAGGED = {}, None, []
FRONT = ("FL", "FR")


def setUpModule():
    global PLAIN_G
    try:
        ti.DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    for c in ti.DB["cards"].values():
        BY_CODE[c.code.upper()] = c
    if "G-EB03/021" not in BY_CODE:
        raise unittest.SkipTest("vintage_g_eb03 not in the card cache")
    plain = sorted((c for c in ti.DB["cards"].values() if c.type == cdb.T_G and len(c.abilities) == 1
                    and c.abilities[0].kind == 8), key=lambda c: c.id)
    PLAIN_G = plain[0].id if plain else next(c.id for c in ti.DB["cards"].values() if c.type == cdb.T_G)
    for p in (ROOT / "sets" / SET / "_data" / "super_hand.json", ROOT / "bench_ggaps" / "importer" / "out" / SET / "super_hand.json"):
        if p.exists():
            FLAGGED.append(json.loads(p.read_text(encoding="utf-8")).get("_flagged", {}))


def remapped(spec, flagged):
    """hand_encodings._with_remaps: the importer's remaps of the Super row under the spec's own sets"""
    key = spec["from"][6:] if str(spec.get("from", "")).startswith("super:") else None
    if key not in flagged:
        return spec
    s = {**flagged[key], **spec.get("set", {})}
    clear = list(spec.get("clear", [])) + list(s.pop("__clear__", []))
    return {**spec, "set": s, **({"clear": clear} if clear else {})}


class lab:
    """the rows (ROWS) and hidden rows (HIDDEN, by row number) of `code` on the real card, for a `with` block"""
    def __init__(self, code, as_code=None):
        self.c = BY_CODE[(as_code or code).upper()]
        self.code = code

    def __enter__(self):
        from vgsim import engine as E
        self.old = self.c.abilities
        new = list(self.old)
        cand_rows, cand_hidden = getattr(R, "CANDIDATES", {}).get(self.code, ({}, []))   # tested, not shipped (report: NEEDS)
        rows = {**R.ROWS.get(self.code, {}), **cand_rows}
        hidden = {r: s for r, s in enumerate(R.HIDDEN.get(self.code, cand_hidden)) if s is not None}
        for i, spec in {**rows, **hidden}.items():
            sp = remapped(spec, FLAGGED[0]) if i in rows and FLAGGED else spec
            ab = rowlab.build(sp, self.c.id, i)[1]
            while len(new) <= i:
                new.append(ab)
            new[i] = ab
        self.c.abilities = new
        E._EVMAP.pop(self.c.id, None)
        self._p = mock.patch.object(ip, "g_test", return_value=True)
        self._p.start()
        return self.c

    def __exit__(self, *x):
        from vgsim import engine as E
        self._p.stop()
        self.c.abilities = self.old
        E._EVMAP.pop(self.c.id, None)


def cid(code):
    return BY_CODE[code.upper()].id


def log(g, n=30):
    return "\n" + "\n".join(str(x) for x in g.log_lines[-n:])


def new(g, i, c, zone, pos=None):
    u = g._new(c, i)
    g.p[i].deck.insert(0, u)
    g.inst[u].zone = "deck"
    if zone != "deck":
        g.move(u, zone, pos)
    return u


def gcard(g, i, c=None, face_down=False):
    u = g._new(c or PLAIN_G, i)
    g.p[i].gzone.append(u)
    g.inst[u].zone, g.inst[u].face_down = "gzone", face_down
    return u


def board(vg=None, gb=1, cb=3, soul=3):
    """player 0's main phase, turn 5: no rear-guards on either side, `cb` face-up damage, `soul` soul cards, `gb` face-up G cards"""
    g = ti.game(ti.V)
    ti.main_of(g, 0)
    g.log_lines = []
    for i in (0, 1):
        for pos in RCS:
            u = g.p[i].circles[pos]
            if u is not None:
                g.move(u, "drop")
    if vg is not None:
        ti.set_vg(g, 0, vg)
    for _ in range(cb):
        u = g.p[0].deck[-1]
        g.move(u, "damage")
        g.inst[u].face_down = False
    while len(g.p[0].soul) < soul:
        g.move(g.p[0].deck[-1], "soul")
    for _ in range(gb):
        gcard(g, 0)
    g._cc = None
    return g


def grade3(g, i):
    """a plain grade 3 of the deck as that player's vanguard"""
    c = next(g.inst[u].cid for u in g.p[i].deck if g.card(u).grade == 3 and g.card(u).is_unit)
    return ti.set_vg(g, i, c)


def face_down(g, i):
    return sum(1 for u in g.p[i].damage if g.inst[u].face_down)


def plus(g, u):
    return g.power(u) - g.card(u).power


def units(g, i, n, exclude=()):
    """n different-name normal units of player i's deck (uids)"""
    out, names = [], set(exclude)
    for u in list(g.p[i].deck):
        c = g.card(u)
        if c.is_unit and c.type == cdb.T_UNIT and not c.trigger_kind and c.name not in names and c.grade in (1, 2):
            out.append(u)
            names.add(c.name)
            if len(out) == n:
                break
    assert len(out) == n, "the deck has too few different normal units"
    return out


def stride(g, c):
    z = gcard(g, 0, c, face_down=True)
    g.stride(0, z)
    return z


def act(g, u, index, pick=None):
    g.pending = None
    g._run()
    m = next((m for m in g._act_moves(0) if m[1] == u and m[3] == index), None)
    if m is None:
        return False
    g.apply(m)
    ti.settle(g, pick)
    return True


def prefer(*cids):
    def p(g, kind, moves):
        if kind == "ab_select":
            for c in cids:
                m = next((m for m in moves if m[0] == "pick" and g.inst[m[1]].cid == c), None)
                if m is not None:
                    return m
        return None
    return p


def to_battle(g):
    g.pending, g.battle, g.trig = None, None, None
    g.phase = "battle_start"
    g._run()


class Remaps(unittest.TestCase):
    def test_rows_do_not_depend_on_the_importer_remaps(self):
        """every printed row builds to the same bytes with the set's _flagged remaps, the bench importer's, and none"""
        for code, rows in R.ROWS.items():
            for i, spec in rows.items():
                plain = rowlab.build(spec, cid(code), i)[0]
                for fl in FLAGGED:
                    self.assertEqual(rowlab.build(remapped(spec, fl), cid(code), i)[0], plain, f"{code}#{i}")

    def test_twins_exist(self):
        for twin, base in R.TWINS.items():
            self.assertEqual(BY_CODE[twin.upper()].name, BY_CODE[base.upper()].name)
            self.assertIn(base, R.ROWS)



def plus_eot(g, u):
    return sum(m[1] for m in g.inst[u].mods if m[0] == "power")


def robo(not_grade=None, grade=None, exclude=()):
    """a normal unit with Dimensional Robo (part 127) in its name, G-EB03 first"""
    cs = sorted((c for c in ti.DB["cards"].values() if c.type == cdb.T_UNIT and not c.trigger_kind and "Dimensional Robo" in c.name
                 and c.id not in exclude and (grade is None or c.grade == grade) and (not_grade is None or c.grade != not_grade)),
                key=lambda c: (not 26200 <= c.id <= 26272, c.id))
    return cs[0]


def deletor(exclude=()):
    return next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_UNIT and "Deletor" in c.name
                and c.id not in exclude and c.grade in (1, 2))


def hand_to(g, n):
    while len(g.p[0].hand) > n:
        g.move(g.p[0].hand[-1], "deck_bottom")


class Victor(unittest.TestCase):
    def _run(self, soul):
        g = board(vg=cid("G-EB03/005"), gb=0, cb=0, soul=soul)
        while len(g.p[0].soul) > soul:
            g.move(g.p[0].soul[-1], "deck_bottom")
        for k in range(3):
            u = g.p[0].deck[-1]
            g.move(u, "damage")
            g.inst[u].face_down = k > 0                        # one face up
        hand, s0 = len(g.p[0].hand), len(g.p[0].soul)
        with lab("G-EB03/005"):
            g.fire(70, None, player=0)
            ti.settle(g)
        return g, len(g.p[0].hand) - hand, len(g.p[0].soul) - s0

    def test_both_charges_draw(self):
        g, drew, sc = self._run(1)
        self.assertEqual(face_down(g, 0), 1, "CC1" + log(g))
        self.assertEqual(sc, 1, "SC1" + log(g))
        self.assertEqual(drew, 1, "CC and SC: draw" + log(g))

    def test_no_soul_charge_no_draw(self):
        g, drew, sc = self._run(3)
        self.assertEqual(face_down(g, 0), 1, "CC1" + log(g))
        self.assertEqual(sc, 0, log(g))
        self.assertEqual(drew, 0, log(g))


class Dainexus(unittest.TestCase):
    def test_vanguard_gets_the_called_units_original_power(self):
        g = board(vg=cid("G-EB03/008"), gb=0)
        r3 = robo(grade=3, exclude=(cid("G-EB03/008"),))
        new(g, 0, r3.id, "drop")
        r = robo(not_grade=3)
        t = new(g, 0, r.id, "deck")
        g.move(t, "deck_top")
        with lab("G-EB03/008"):
            z = stride(g, PLAIN_G)
            ti.settle(g, prefer(r.id, r3.id))
        self.assertEqual(g.zone_of(t), "circle", "the Dimensional Robo was called" + log(g))
        self.assertEqual(plus_eot(g, z), r.power, "the vanguard + its original power" + log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1" + log(g))


class Daibird(unittest.TestCase):
    def _run(self, all_robo=True):
        g = board(gb=0)
        grade3(g, 0)
        grade3(g, 1)
        d = cid("G-EB03/015")
        gcard(g, 0, d, face_down=True)
        r3 = robo(grade=3)
        other = g.inst[units(g, 0, 1)[0]].cid
        tops = [r3.id, robo(not_grade=3).id, robo(not_grade=3).id] if all_robo else [r3.id, robo(not_grade=3).id, other]
        top_u = [new(g, 0, c, "deck") for c in tops]
        for u in top_u:
            g.move(u, "deck_top")
        gu = next(g.inst[u].cid for u in g.p[1].deck if g.card(u).grade in (0, 1) and g.card(u).is_unit
                  and not g.card(u).sentinel)
        guard = new(g, 1, gu, "hand")
        with lab("G-EB03/015"):
            z = stride(g, d)
            ti.settle(g)
            self.assertTrue(act(g, z, 1), log(g))
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            self.assertEqual(g.pending[1], "guard", log(g))
            g.apply(("guard", guard))
            ti.settle(g, prefer(r3.id))
        return g, guard, top_u[0]

    def test_all_dimensional_robo(self):
        g, guard, r3 = self._run()
        self.assertEqual(g.zone_of(r3), "hand", "the grade 3 to hand" + log(g))
        self.assertNotEqual(g.zone_of(guard), "gc", "the guardian is retired" + log(g))
        self.assertIsNotNone(g.vg(1), log(g))

    def test_not_all_dimensional_robo(self):
        g, guard, r3 = self._run(all_robo=False)
        self.assertNotEqual(g.zone_of(r3), "hand", log(g))
        self.assertEqual(g.zone_of(guard), "gc", "no card to hand: the guardian stays" + log(g))


class Greigiil(unittest.TestCase):
    def _placed(self, on_vc):
        g = board(gb=0, soul=0)
        grade3(g, 0)
        grade3(g, 1)
        while g.p[0].soul:
            g.move(g.p[0].soul[-1], "deck_bottom")
        dl = deletor(exclude=(cid("G-EB03/021"),))
        for _ in range(2):
            new(g, 0, dl.id, "soul")
        gr = new(g, 0, cid("G-EB03/021"), "hand")
        with lab("G-EB03/021"):
            if on_vc:
                g._place_vg(0, gr, g.vg(0))
            else:
                g.call(gr, "FL")
            ti.settle(g)
            deleted = any(u == g.vg(1) for u, *_ in getattr(g, "deleted", ()))
        return g, gr, deleted

    def test_on_vc_deletes(self):
        g, gr, deleted = self._placed(True)
        self.assertEqual(plus_eot(g, gr), 5000, log(g))
        self.assertFalse(any(g.card(u).name == deletor(exclude=(cid("G-EB03/021"),)).name for u in g.p[0].soul),
                         "Soul Blast 2 Deletor cards" + log(g))
        self.assertTrue(deleted, "the opponent's vanguard is deleted" + log(g))

    def test_on_rc_no_delete(self):
        g, gr, deleted = self._placed(False)
        self.assertEqual(plus_eot(g, gr), 5000, log(g))
        self.assertFalse(deleted, log(g))

    def _retired(self, code, source_deletor, hand=2):
        g = board(gb=0)
        grade3(g, 0)
        u = new(g, 0, cid(code), "circle", "FL")
        src_c = deletor(exclude=(cid(code),)).id if source_deletor else g.inst[units(g, 0, 1)[0]].cid
        s = new(g, 0, src_c, "circle", "FR")
        hand_to(g, hand)
        h0 = len(g.p[0].hand)
        with lab(code):
            ab = g.card(s).abilities[0] if g.card(s).abilities else g.card(u).abilities[0]
            g._res_frame = ip.Frame(ab, 0, s, g.inst[s].cid, "auto")
            g.retire(u, by=0)
            g._res_frame = None
            ti.settle(g)
        return g, u, len(g.p[0].hand) - h0

    def test_retired_by_deletor_draws_once(self):
        g, u, drew = self._retired("G-EB03/021", True)
        self.assertEqual(drew, 1, log(g))

    def test_retired_by_other_card_no_draw(self):
        g, u, drew = self._retired("G-EB03/021", False)
        self.assertEqual(drew, 0, log(g))

    def test_four_cards_in_hand_no_draw(self):
        g, u, drew = self._retired("G-EB03/021", True, hand=4)
        self.assertEqual(drew, 0, log(g))

    def test_elinge_into_soul(self):
        g, u, _ = self._retired("G-EB03/043", True)
        self.assertEqual(g.zone_of(u), "soul", log(g))

    def test_elinge_other_source_stays_in_drop(self):
        g, u, _ = self._retired("G-EB03/043", False)
        self.assertEqual(g.zone_of(u), "drop", log(g))


class SeverTemper(unittest.TestCase):
    def test_retires_only_a_lower_power_front_rear_guard(self):
        g = board(gb=1)
        grade3(g, 0)
        st = new(g, 0, cid("G-EB03/025"), "circle", "FL")
        lo_c = min((g.card(u) for u in g.p[1].deck if g.card(u).is_unit and g.card(u).grade in (0, 1)), key=lambda c: c.power)
        hi_c = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: -c.power)
                    if c.type == cdb.T_UNIT and c.power > g.power(st) and c.grade <= 3)
        lo = new(g, 1, lo_c.id, "circle", "FL")
        hi = new(g, 1, hi_c.id, "circle", "FR")
        rev = new(g, 0, next(g.inst[u].cid for u in g.p[0].deck if g.card(u).grade == 3), "deck")
        with lab("G-EB03/025"):
            g.fire(303, rev, player=0)
            ti.settle(g, prefer(hi_c.id))
        self.assertEqual(g.zone_of(hi), "circle", "higher power: not a candidate" + log(g))
        self.assertNotEqual(g.zone_of(lo), "circle", "the lower-power front rear-guard is retired" + log(g))


class VelaJunior(unittest.TestCase):
    def _run(self, locks):
        g = board(gb=0)
        grade3(g, 0)
        grade3(g, 1)
        new(g, 0, cid("G-EB03/071"), "circle", "FL")
        for p, u in zip(("FL", "FR", "BL"), units(g, 1, 3)):
            x = new(g, 1, g.inst[u].cid, "circle", p)
            if locks > 0:
                g.lock(x, 0)
                locks -= 1
        new(g, 1, next(g.inst[u].cid for u in g.p[1].deck if g.card(u).grade == 0 and g.card(u).is_unit), "hand")
        with lab("G-EB03/071"):
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            ti.settle(g)
            self.assertEqual(g.pending[1], "guard", log(g))
            return g, [m for m in g.legal_moves() if m[0] == "guard" and g.card(m[1]).grade == 0]

    def test_two_locked(self):
        g, zero = self._run(2)
        self.assertEqual(zero, [], log(g))

    def test_one_locked(self):
        g, zero = self._run(1)
        self.assertTrue(zero, log(g))


if __name__ == "__main__":
    unittest.main()
