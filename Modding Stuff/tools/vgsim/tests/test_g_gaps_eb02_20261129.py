"""g-gaps 2026-11-29 (helper h-eb): forced tests of the parked G-EB02 rows (bench_ggaps/rows/g_eb02_the_awakening_zoo.py), built
with the build tool (rowlab.build) and put on the REAL cards of the set's vgsim overlay (vintage_g_eb02 + its run_set "with"
list; the module sets VGSIM_EXTRA_MODS itself when it is not given).

    cd "Modding Stuff/bench_ggaps" && VGSIM_G_TEST=1 python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps_eb02_20261129
"""
import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest import mock

BENCH = Path(__file__).resolve().parents[2]
ROOT = BENCH.parent
SET = "g_eb02_the_awakening_zoo"
os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    _cfg = json.loads((ROOT / "sets" / SET / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_eb02"]))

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
    if "G-EB02/026" not in BY_CODE:
        raise unittest.SkipTest("vintage_g_eb02 not in the card cache")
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
        rows = dict(R.ROWS.get(self.code, {}))
        hidden = {r: s for r, s in enumerate(R.HIDDEN.get(self.code, [])) if s is not None}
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


class BolgWasp(unittest.TestCase):
    """G-EB02/026#0 (built in the set's spec): GB1 Dark Device, placed on RC: +2000; two or more face-down cards in the
    opponent's damage zone: {REST} all of the opponent's units, +5000"""
    def _run(self, down, blocker=False, gb=1):
        g = board(gb=gb)
        for k in range(3):
            u = g.p[1].deck[-1]
            g.move(u, "damage")
            g.inst[u].face_down = k < down
        other = [new(g, 1, g.inst[u].cid, "circle", p) for u, p in zip(units(g, 1, 2), ("FL", "BL"))]   # the other column
        if blocker:
            new(g, 1, g.inst[units(g, 1, 1)[0]].cid, "circle", "FR")       # a {STAND} unit in this unit's column
        wasp = new(g, 0, cid("G-EB02/026"), "hand")
        with mock.patch.object(ip, "g_test", return_value=True):
            g.call(wasp, "FL")
            ti.settle(g)
        return g, wasp, other

    def test_two_face_down(self):
        g, wasp, other = self._run(2)
        self.assertEqual(plus(g, wasp), 7000, log(g))
        self.assertTrue(all(g.inst[u].rested for u in other + [g.vg(1)]), "all of the opponent's units are {REST}" + log(g))

    def test_one_face_down(self):
        g, wasp, other = self._run(1)
        self.assertEqual(plus(g, wasp), 2000, log(g))
        self.assertFalse(any(g.inst[u].rested for u in other + [g.vg(1)]), log(g))

    def test_not_active(self):
        g, wasp, _ = self._run(2, blocker=True)
        self.assertEqual(plus(g, wasp), 0, "Dark Device off: a {STAND} unit in the column" + log(g))
        g, wasp, _ = self._run(2, gb=0)
        self.assertEqual(plus(g, wasp), 0, "no Generation Break 1" + log(g))


class Gredora(unittest.TestCase):
    def _run(self, gb=1, opp_up=3):
        g = board(vg=cid("G-EB02/006"), gb=gb)
        g.inst[g.p[0].damage[0]].face_down = True
        for k in range(3):
            u = g.p[1].deck[-1]
            g.move(u, "damage")
            g.inst[u].face_down = k >= opp_up
        soul = len(g.p[0].soul)
        with lab("G-EB02/006"):
            g.fire(9, None, player=0)
            ti.settle(g)
        return g, soul

    def test_opponent_turns_one_face_down_and_you_counter_charge(self):
        g, soul = self._run()
        self.assertEqual(len(g.p[0].soul), soul - 1, "Soul Blast 1 paid" + log(g))
        self.assertEqual(face_down(g, 1), 1, "the opponent turned a face-up damage card face down" + log(g))
        self.assertEqual(face_down(g, 0), 0, "Counter Charge 1" + log(g))

    def test_no_face_up_card_still_counter_charges(self):
        g, soul = self._run(opp_up=0)
        self.assertEqual(face_down(g, 1), 3, log(g))
        self.assertEqual(face_down(g, 0), 0, log(g))

    def test_needs_generation_break(self):
        g, soul = self._run(gb=0)
        self.assertEqual(len(g.p[0].soul), soul, log(g))
        self.assertEqual(face_down(g, 1), 0, log(g))


class Ahsha(unittest.TestCase):
    def _ride(self, rg=True):
        g = board(vg=cid("G-EB02/009"), gb=0)
        a = units(g, 0, 2)
        r = new(g, 0, g.inst[a[0]].cid, "circle", "FL") if rg else None
        for u in list(g.p[0].drop):
            g.move(u, "deck_bottom")
        d = new(g, 0, g.inst[a[1]].cid, "drop")
        hand, deck = len(g.p[0].hand), len(g.p[0].deck)
        with lab("G-EB02/009"):
            g.fire(9, None, player=0)
            ti.settle(g)
        return g, r, d, hand, deck

    def test_two_cards_draw_and_call(self):
        g, r, d, hand, deck = self._ride()
        self.assertEqual({g.zone_of(r), g.zone_of(d)}, {"deck"}, log(g))
        self.assertEqual(len(g.p[0].deck), deck + 2 - 1, "two to the deck bottom, one drawn" + log(g))
        self.assertEqual(len(g.p[0].hand), hand, "+1 drawn, -1 called" + log(g))
        self.assertEqual(sum(1 for p in RCS if g.p[0].circles[p] is not None), 1, "one card called from hand" + log(g))

    def test_one_card_no_draw(self):
        g, r, d, hand, deck = self._ride(rg=False)
        self.assertEqual(g.zone_of(d), "deck", log(g))
        self.assertEqual(len(g.p[0].hand), hand, "one card put: no draw, no call" + log(g))
        self.assertEqual(sum(1 for p in RCS if g.p[0].circles[p] is not None), 0, log(g))

    def _stride(self, twin=True):
        g = board(vg=cid("G-EB02/009"), gb=0)
        bloom = bloom_unit(0)
        deck_copy = new(g, 0, bloom.id, "deck")
        if twin:
            new(g, 0, bloom.id, "circle", "BL")
        g.inst[g.p[0].damage[0]].face_down = True          # one face-down card already (CC1 turns one face up)
        soul = len(g.p[0].soul)
        with lab("G-EB02/009"):
            stride(g, PLAIN_G)
            ti.settle(g, prefer(bloom.id))
        return g, deck_copy, soul

    def test_stride_call_and_charge(self):
        g, x, soul = self._stride()
        self.assertEqual(g.zone_of(x), "circle", "the bloom unit was called from the deck" + log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1 paid (2 face down), CC1 (1 face down)" + log(g))
        self.assertEqual(sum("Ahsha: Soul Charge 1" in str(x) for x in g.log_lines), 1, "Soul Charge 1" + log(g))

    def test_stride_one_unit_of_that_name(self):
        g, x, soul = self._stride(twin=False)
        self.assertEqual(g.zone_of(x), "circle", log(g))
        self.assertEqual(face_down(g, 0), 2, "CB1 paid, no Counter Charge" + log(g))
        self.assertFalse(any("Ahsha: Soul Charge" in str(x) for x in g.log_lines), "no Soul Charge" + log(g))


class AnguishSword(unittest.TestCase):
    def _run(self, opp_rest, vg_rest=True):
        g = board(gb=0)
        grade3(g, 0)
        mine = [new(g, 0, g.inst[u].cid, "circle", p) for u, p in zip(units(g, 0, 3), ("FL", "FR", "BL"))]
        theirs = [new(g, 1, g.inst[u].cid, "circle", p) for u, p in zip(units(g, 1, 3), ("FL", "FR", "BL"))]
        for u in theirs[:opp_rest]:
            g.inst[u].rested = True
        g.inst[g.vg(1)].rested = vg_rest
        with lab("G-EB02/023") as card:
            z = stride(g, card.id)
            ti.settle(g)
            g.inst[g.p[0].damage[0]].face_down = True
            hand = len(g.p[0].hand)
            used = act(g, z, 1)
        return g, mine, z, hand, used

    def test_three_units_draw_and_charge(self):
        g, mine, z, hand, used = self._run(2)                 # the opponent's vanguard + two rear-guards are {REST}
        self.assertTrue(used, log(g))
        self.assertEqual(sum(1 for u in mine + [z] if plus_eot(g, u) == 4000), 3, "three units +4000" + log(g))
        self.assertEqual(len(g.p[0].hand), hand + 1, "three chosen: draw" + log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1 paid, CC1" + log(g))

    def test_two_units_no_draw(self):
        g, mine, z, hand, used = self._run(1)
        self.assertTrue(used, log(g))
        self.assertEqual(sum(1 for u in mine + [z] if plus_eot(g, u) == 4000), 2, log(g))
        self.assertEqual(len(g.p[0].hand), hand, log(g))
        self.assertEqual(face_down(g, 0), 2, "CB1 paid, no CC" + log(g))

    def test_dark_device_off(self):
        g, mine, z, hand, used = self._run(2, vg_rest=False)
        self.assertFalse(used, "a {STAND} unit in the column: the ACT is not offered" + log(g))


def plus_eot(g, u):
    return sum(m[1] for m in g.inst[u].mods if m[0] == "power")


class Cymric(unittest.TestCase):
    def _run(self, old_grade=3, rider="G-EB02/016"):
        g = board(gb=0)
        if old_grade == 3:
            grade3(g, 0)
        else:
            ti.set_vg(g, 0, g.inst[units(g, 0, 1)[0]].cid)
        cym = new(g, 0, cid("G-EB02/033"), "drop")
        r = new(g, 0, cid(rider), "hand") if rider else new(g, 0, next(
            g.inst[u].cid for u in g.p[0].deck if g.card(u).grade == 3 and g.card(u).is_unit), "hand")
        with lab("G-EB02/033"):
            g._place_vg(0, r, g.vg(0))
            # 2026-12-11: decline every OTHER "you may" (the rider Chaverite's own #0, placed on VC: discard grade 3+ from hand);
            # the default "yes" discarded the Cymric that had just come back to the hand, so it ended in the drop
            ti.settle(g, lambda g_, k, ms: ("no",) if k == "ab_use" and ("no",) in ms and not self._cymric_asks(g_) else None)
        return g, cym

    @staticmethod
    def _cymric_asks(g):
        cym_id = cid("G-EB02/033")
        return any(getattr(f, "cid", None) == cym_id for f in g.frames[-1:]) or \
            any(s.get("cid") == cym_id for s in g.standby[:1] if isinstance(s, dict))

    def test_returns_to_hand(self):
        g, cym = self._run()
        self.assertEqual(g.zone_of(cym), "hand", log(g))
        self.assertGreaterEqual(face_down(g, 0), 1, "Counter Blast 1 paid" + log(g))

    def test_not_from_a_grade_2(self):
        g, cym = self._run(old_grade=2)
        self.assertEqual(g.zone_of(cym), "drop", log(g))

    def test_not_another_name(self):
        g, cym = self._run(rider=None)
        self.assertEqual(g.zone_of(cym), "drop", log(g))


class Breakweather(unittest.TestCase):
    def _run(self, n):
        g = board(gb=0)
        grade3(g, 0)
        for u in list(g.p[0].drop):
            g.move(u, "deck_bottom")
        us = units(g, 0, n)
        cards = [new(g, 0, g.inst[u].cid, "circle", p) for u, p in zip(us[:3], ("FL", "FR", "BL"))]
        cards += [new(g, 0, g.inst[u].cid, "drop") for u in us[3:]]
        g.inst[g.p[0].damage[0]].face_down = True
        with lab("G-EB02/037") as card:
            stride(g, card.id)
            ti.settle(g)
            hand, soul = len(g.p[0].hand), len(g.p[0].soul)
            g._stride_end(0)
            ti.settle(g)
        return g, cards, hand, soul

    def test_five_returned(self):
        g, cards, hand, soul = self._run(5)
        self.assertTrue(all(g.zone_of(u) == "deck" for u in cards), "five different normal units returned" + log(g))
        self.assertEqual(len(g.p[0].hand), hand + 1, "draw" + log(g))
        self.assertEqual(face_down(g, 0), 0, "CC1" + log(g))
        self.assertEqual(len(g.p[0].soul), soul + 1, "SC1" + log(g))

    def test_four_returned(self):
        g, cards, hand, soul = self._run(4)
        self.assertTrue(all(g.zone_of(u) == "deck" for u in cards), log(g))
        self.assertEqual(len(g.p[0].hand), hand, log(g))
        self.assertEqual(face_down(g, 0), 1, log(g))
        self.assertEqual(len(g.p[0].soul), soul, log(g))


def bloom_unit(not_id):
    """a grade 1-2 normal G-EB02 unit with the bloom ability; one whose own abilities have no cost first (their placed AUTOs
    would pay Counter Blasts the test counts)"""
    cands = [c for c in ti.DB["cards"].values() if 26001 <= c.id <= 26072 and c.type == cdb.T_UNIT and not c.trigger_kind
             and c.grade in (1, 2) and c.id != not_id and any(a.keyword == 52 for a in c.abilities)]
    free = [c for c in cands if not any(st.get("costs") for a in c.abilities for st in a.steps)]
    return (free or cands)[0]


class Leslie(unittest.TestCase):
    def _run(self, bloom=True):
        g = board(gb=1)
        grade3(g, 0)
        les = new(g, 0, cid("G-EB02/041"), "circle", "BL")
        x = bloom_unit(cid("G-EB02/041")).id if bloom else g.inst[units(g, 0, 1)[0]].cid
        atk = new(g, 0, x, "circle", "FL")
        copy = new(g, 0, x, "deck")
        soul = len(g.p[0].soul)
        with lab("G-EB02/041"):
            to_battle(g)
            g.apply(("attack", "FL", "VC", True))
            ti.finish_battle(g, prefer(x))
            ti.settle(g, prefer(x))
        return g, les, copy, soul

    def test_calls_the_same_name(self):
        g, les, copy, soul = self._run()
        self.assertEqual(g.zone_of(les), "drop", "retired for the cost" + log(g))
        self.assertEqual(len(g.p[0].soul), soul - 2, "Soul Blast 2" + log(g))
        self.assertEqual(g.zone_of(copy), "circle", "a card named as the boosted unit was called from the deck" + log(g))

    def test_not_a_bloom_unit(self):
        g, les, copy, soul = self._run(bloom=False)
        self.assertEqual(g.zone_of(les), "circle", log(g))
        self.assertEqual(g.zone_of(copy), "deck", log(g))


class Rhinos(unittest.TestCase):
    def _run(self, successful):
        g = board(gb=1)
        grade3(g, 0)
        grade3(g, 1)
        rh = new(g, 0, cid("G-EB02/055"), "circle", "FL")
        g0 = next(g.inst[u].cid for u in g.p[1].deck if g.card(u).grade == 0 and g.card(u).is_unit)
        z = new(g, 1, g0, "hand")
        with lab("G-EB02/055") as card:
            if successful:
                ix = next(a.index for a in card.abilities if a.keyword == 203)
                g.inst[rh].granted.append([card.id, ix, g.turn])
            g._cc = None
            p = plus(g, rh)
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            moves = g.legal_moves()
            kind = g.pending[1] if g.pending else None
        return g, p, kind, [m for m in moves if m[0] == "guard" and g.card(m[1]).grade == 0], z

    def test_successful(self):
        g, p, kind, zero, z = self._run(True)
        self.assertEqual(p, 4000, log(g))
        self.assertEqual(kind, "guard", log(g))
        self.assertEqual(zero, [], "no grade 0 from hand to GC in the battle it attacked" + log(g))

    def test_not_successful(self):
        g, p, kind, zero, z = self._run(False)
        self.assertEqual(p, 0, log(g))
        self.assertTrue(zero, "grade 0 guards are allowed" + log(g))


class Zebra(unittest.TestCase):
    def _run(self, success=True):
        g = board(gb=1)
        grade3(g, 0)
        top = next(c for c in ti.DB["cards"].values() if 26001 <= c.id <= 26072 and c.type == cdb.T_UNIT and c.id != cid("G-EB02/057")
                   and c.grade in (1, 2) and any(a.keyword == 66 for a in c.abilities)).id if success \
            else g.inst[units(g, 0, 1)[0]].cid
        zeb = new(g, 0, cid("G-EB02/057"), "hand")
        t = new(g, 0, top, "deck")
        g.move(t, "deck_top")
        with lab("G-EB02/057"):
            g.call(zeb, "FL")
            ti.settle(g)
        return g, zeb, t

    def test_success_unit_gives_its_power(self):
        g, zeb, t = self._run()
        self.assertEqual(g.zone_of(t), "circle", "the top card was called" + log(g))
        self.assertEqual(plus_eot(g, zeb), g.card(t).power, log(g))

    def test_other_unit_no_power(self):
        g, zeb, t = self._run(success=False)
        self.assertEqual(g.zone_of(t), "circle", log(g))
        self.assertEqual(plus_eot(g, zeb), 0, log(g))


class Spitter(unittest.TestCase):
    def _run(self, copies):
        g = board(gb=0)
        v = grade3(g, 0)
        sp = new(g, 0, cid("G-EB02/071"), "circle", "FL")
        for p in ("FR", "BL")[:copies]:
            new(g, 0, g.inst[v].cid, "circle", p)
        with lab("G-EB02/071"):
            used = act(g, sp, 0)
            names = set(g.names(sp))
        return g, sp, v, used, names

    # 2026-12-11: the 915 part ("this unit gains the vanguard's card name") is emptied: gc1.c 915 crashes the game (status 119
    # with no name, user crash on G-BT06/021 Thuria). The +5000 step stays: it counts the units already named as the vanguard.
    def test_no_name_gained(self):
        g, sp, v, used, names = self._run(1)                  # the vanguard and one rear-guard: two named
        self.assertTrue(used, log(g))
        self.assertNotIn(g.card(v).name, names, "915 part emptied: this unit keeps its own name" + log(g))
        self.assertEqual(plus_eot(g, sp), 0, log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1" + log(g))

    def test_three_named_without_this_unit(self):
        g, sp, v, used, names = self._run(2)                  # the vanguard and two rear-guards
        self.assertTrue(used, log(g))
        self.assertEqual(plus_eot(g, sp), 5000, log(g))


class Overwhelm(unittest.TestCase):
    def _run(self, rested):
        g = board(gb=0)
        grade3(g, 0)
        theirs = [new(g, 1, g.inst[u].cid, "circle", p) for u, p in zip(units(g, 1, 3), ("FL", "FR", "BL"))]
        for u in theirs[:rested]:
            g.inst[u].rested = True
        gcard(g, 0, face_down=True)
        with lab("G-EB02/002") as card:
            z = stride(g, card.id)
            ti.settle(g)
            hand, crit, drive = len(g.p[0].hand), g.crit(z), g.drive(z)
            used = act(g, z, 1)
        return g, z, used, len(g.p[0].hand) - hand, g.crit(z) - crit, g.drive(z) - drive

    def test_one_rested(self):
        g, z, used, drew, crit, drive = self._run(1)
        self.assertTrue(used, log(g))
        self.assertEqual((drew, crit, drive), (1, 1, 1), log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1" + log(g))

    def test_three_rested(self):
        g, z, used, drew, crit, drive = self._run(3)
        self.assertEqual((drew, crit, drive), (3, 0, 0), log(g))


class Tierney(unittest.TestCase):
    def _run(self, same=True):
        g = board(gb=0)
        grade3(g, 0)
        grade3(g, 1)
        t = new(g, 0, cid("G-EB02/021"), "drop")
        b = new(g, 0, bloom_unit(cid("G-EB02/021")).id, "drop")
        guard = new(g, 0, cid("G-EB02/021") if same else g.inst[units(g, 0, 1)[0]].cid, "hand")
        new(g, 1, g.inst[units(g, 1, 1)[0]].cid, "circle", "FL")
        with lab("G-EB02/021"):
            g.tp = 1
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            self.assertEqual(g.pending[1], "guard", log(g))
            g.apply(("guard", guard))
            ti.settle(g, prefer(g.inst[b].cid))
        return g, t, b

    def test_bind_and_return(self):
        g, t, b = self._run()
        self.assertEqual(g.zone_of(t), "bind", "this card is bound for the cost" + log(g))
        self.assertEqual(g.zone_of(b), "hand", "a bloom card returns from the drop zone" + log(g))

    def test_another_name(self):
        g, t, b = self._run(same=False)
        self.assertEqual(g.zone_of(t), "drop", log(g))


class EndOfTurnRetire(unittest.TestCase):
    def _end(self, g):
        g.pending = None
        g.phase = "end"
        g._run()
        ti.settle(g)

    def test_ocelot_on_vc_retires_the_chosen_unit_only(self):
        g = board(vg=cid("G-EB02/008"), gb=0)
        grade3(g, 1)
        other = new(g, 0, g.inst[units(g, 0, 1)[0]].cid, "circle", "FL")
        with lab("G-EB02/008"):
            v = g.vg(0)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.finish_battle(g)
            ti.settle(g)
            self.assertEqual(plus_eot(g, other), 4000, log(g))
            self._end(g)
            # 2026-12-05 vgsim-lead: the delayed end-of-turn row's retire retired nothing in every game seen (Bigbelly #3,
            # Stationery Hero #3, Sleepy Tapir: 111835 / 165938): the chosen unit stays
            self.assertEqual(g.zone_of(other), "circle", "a delayed row's retire retires nothing in game" + log(g))
            self.assertEqual(g.vg(0), v, "the vanguard stays" + log(g))

    def test_ocelot_act_draws_and_retires(self):
        g = board(gb=1)
        ti.set_vg(g, 0, next(c.id for c in ti.DB["cards"].values() if c.grade == 3 and c.is_unit and "Bigbelly" in c.name))
        oc = new(g, 0, cid("G-EB02/008"), "circle", "FR")
        other = new(g, 0, g.inst[units(g, 0, 1)[0]].cid, "circle", "FL")
        with lab("G-EB02/008"):
            self.assertTrue(act(g, oc, 1), log(g))
            self.assertEqual(plus_eot(g, other), 4000, log(g))
            hand = len(g.p[0].hand)
            self._end(g)
            self.assertEqual(g.zone_of(other), "circle", "a delayed row retires nothing in game (111835 #78: drew, no retire)" + log(g))
            self.assertEqual(g.zone_of(oc), "circle", "the acting unit stays" + log(g))
            self.assertEqual(len(g.p[0].hand), hand + 1, "draw a card at the end of that turn" + log(g))

    def test_stationery(self):
        g = board(gb=0)
        grade3(g, 0)
        st = new(g, 0, cid("G-EB02/061"), "circle", "FR")
        suc = next(c for c in ti.DB["cards"].values() if 26001 <= c.id <= 26072 and c.type == cdb.T_UNIT and c.grade in (1, 2)
                   and c.id != cid("G-EB02/061") and any(a.keyword == 66 for a in c.abilities)).id
        other = new(g, 0, suc, "circle", "FL")
        with lab("G-EB02/061"):
            self.assertTrue(act(g, st, 1, prefer(suc)), log(g))
            self.assertTrue(g.inst[st].rested, "{REST} this unit for the cost" + log(g))
            self.assertEqual(plus_eot(g, other), 4000, log(g))
            self._end(g)
            self.assertEqual(g.zone_of(other), "circle", "a delayed row retires nothing in game (111835 #79)" + log(g))
            self.assertEqual(g.zone_of(st), "circle", log(g))

    def test_balaurl_retires_the_front_row_rear_guards_not_the_vanguard(self):
        g = board(gb=0)
        grade3(g, 0)
        fl, bl = [new(g, 0, g.inst[u].cid, "circle", p) for u, p in zip(units(g, 0, 2), ("FL", "BL"))]
        gcard(g, 0, face_down=True)
        with lab("G-EB02/003") as card:
            z = stride(g, card.id)
            ti.settle(g)
            self.assertTrue(act(g, z, 1), log(g))
            up = len([u for u in g.p[0].gzone if not g.inst[u].face_down])
            self.assertEqual(plus_eot(g, fl), 4000 * up, "front row: +4000 for each face-up G zone card" + log(g))
            self.assertEqual(plus_eot(g, bl), 0, log(g))
            self.assertTrue(any(x[0] == card.id and x[1] == 2 for x in g.inst[fl].granted), "the AUTO is granted" + log(g))
            heart = g.heart_of(z)
            self._end(g)
            # 2026-12-05 vgsim-lead: the delayed row's retire on 0x86 retired nobody in game (165938 / 111835)
            self.assertEqual(g.zone_of(fl), "circle", "a delayed 0x86 retire retires nothing in game" + log(g))
            self.assertEqual(g.zone_of(bl), "circle", log(g))
            self.assertIsNotNone(g.vg(0), "a vanguard is still there" + log(g))
            self.assertIn(g.vg(0), (z, heart), log(g))


class Velhemina(unittest.TestCase):
    def test_two_same_name_bloom_units_to_two_rows(self):
        g = board(gb=0)
        grade3(g, 0)
        grade3(g, 1)
        x = bloom_unit(0).id
        a, b = new(g, 0, x, "deck"), new(g, 0, x, "deck")
        gcard(g, 0, face_down=True)
        with lab("G-EB02/004") as card:
            z = stride(g, card.id)
            ti.settle(g)
            to_battle(g)
            g.apply(("attack", "VC", "VC", False))
            ti.settle(g, prefer(x))
            self.assertEqual({g.zone_of(a), g.zone_of(b)}, {"circle"}, "both called" + log(g))
            rows = {g.pos_of(a) in FRONT, g.pos_of(b) in FRONT}
            self.assertEqual(rows, {True, False}, "one on the front row, one on the back row" + log(g))
            self.assertEqual(face_down(g, 0), 1, "CB1" + log(g))


class Chaverite(unittest.TestCase):
    def _run(self, gu="G-EB02/015"):
        g = board(vg=cid("G-EB02/016"), gb=0)
        g3 = next(g.inst[u].cid for u in g.p[0].deck if g.card(u).grade == 3 and g.card(u).is_unit and g.inst[u].cid != cid("G-EB02/016"))
        x = new(g, 0, g3, "deck")
        chav = g.vg(0)
        with lab("G-EB02/016"):
            z = stride(g, cid(gu) if gu else PLAIN_G)
            ti.settle(g, prefer(g3))
        return g, chav, x, z

    def test_heart_and_back_to_hand(self):
        g, chav, x, z = self._run()
        self.assertEqual(g.zone_of(chav), "hand", "this card returns to the hand" + log(g))
        self.assertEqual(g.zone_of(x), "heart", "the grade 3 is the new heart" + log(g))
        self.assertEqual(face_down(g, 0), 1, "CB1" + log(g))

    def test_not_an_honorary_professor_g_unit(self):
        g, chav, x, z = self._run(gu=None)
        self.assertEqual(g.zone_of(chav), "heart", log(g))
        self.assertEqual(g.zone_of(x), "deck", log(g))


class Sankalpa(unittest.TestCase):
    def _run(self, extra_rgs):
        g = board(gb=0)
        v = grade3(g, 0)
        grade3(g, 1)
        rg = new(g, 0, g.inst[units(g, 0, 1)[0]].cid, "circle", "FL")
        for p in ("FR", "BL", "BC", "BR")[:extra_rgs]:
            new(g, 0, g.inst[rg].cid, "circle", p)
        sank = new(g, 0, cid("G-EB02/031"), "hand")
        new(g, 1, g.inst[units(g, 1, 1)[0]].cid, "circle", "FL")
        with lab("G-EB02/031"):
            g.tp = 1
            to_battle(g)
            g.apply(("attack", "FL", "VC", False))
            hand = len(g.p[0].hand)
            g.apply(("guard", sank))
            ti.settle(g, lambda g_, k, m: next((x for x in m if x[0] == "pick" and x[1] == rg), None) if k == "ab_select" else None)
            return g, rg, v, len(g.p[0].hand) - hand

    def test_four_open_circles(self):
        g, rg, v, drew = self._run(0)                         # FL taken: 4 open RCs
        self.assertEqual(plus_eot(g, rg), 16000, log(g))
        self.assertEqual(plus_eot(g, v), 16000, log(g))
        self.assertEqual(drew, 0, "-1 the guardian, +1 drawn" + log(g))
        self.assertGreaterEqual(g.power(rg), 20000, "the test needs the 20000 branch" + log(g))

    def test_one_open_circle_no_draw(self):
        g, rg, v, drew = self._run(3)                         # FL FR BL BC taken: 1 open RC
        self.assertEqual(plus_eot(g, rg), 4000, log(g))
        self.assertEqual(plus_eot(g, v), 4000, log(g))
        self.assertLess(g.power(rg), 20000, log(g))
        self.assertEqual(drew, -1, "the guardian left the hand, no draw" + log(g))


if __name__ == "__main__":
    unittest.main()
