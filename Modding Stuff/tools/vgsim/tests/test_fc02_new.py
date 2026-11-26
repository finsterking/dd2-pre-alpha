"""FC02 follow-ups (2026-11-08): the cards that were text only or approximate and got engine / row support:
Halcion (hidden rows on every Я card), Kasumi Rogue #0 (engine event 910), Weathercloth (the opponent looks at four and calls),
Blaukluger #1 (event 369).

    cd "Modding Stuff/tools"
    VGSIM_ENGINE=100 python -E -X utf8 -m unittest vgsim.tests.test_fc02_new
"""
import collections
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, damage, game, main_of, put, set_vg, settle, to
from vgsim.tests.test_rules import stack, to_battle

_BY_CODE = {}


def setUpModule():
    try:
        ti.DB = ti.DB or cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def cid(code):
    if not _BY_CODE:
        for c in ti.DB["cards"].values():
            _BY_CODE.setdefault(c.code, c.id)
    if code not in _BY_CODE:
        raise unittest.SkipTest(f"{code} is not in the card cache")
    return _BY_CODE[code]


def most_common_in_deck(g, i):
    return collections.Counter(g.inst[u].cid for u in g.p[i].deck).most_common(1)[0][0]


class Halcion(unittest.TestCase):
    def test_reverse_units_get_boost_intercept_and_link_joker(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("FC02/018"))
        damage(g, 0, 4)
        rg = put(g, 0, cid("BT12/003"), "FL")                  # a unit with Я in its card name
        other = put(g, 0, cid("BT01/043"), "BL")               # not a Я unit
        flags = g.cont_flags(rg)
        self.assertIn("get_boost", flags)
        self.assertIn("get_intercept", flags)
        self.assertIn(15, g.extra_clans(rg))                   # also a <<Link Joker>> (hidden row, id 32018)
        self.assertNotIn("get_boost", g.cont_flags(other))
        g2 = game(V)                                           # Boost / Intercept need four damage, the clan does not
        main_of(g2, 0)
        set_vg(g2, 0, cid("FC02/018"))
        rg2 = put(g2, 0, cid("BT12/003"), "FL")
        self.assertNotIn("get_boost", g2.cont_flags(rg2))
        self.assertIn(15, g2.extra_clans(rg2))

    def test_shield_when_it_intercepts(self):
        g = game(V)
        set_vg(g, 1, cid("FC02/018"))
        damage(g, 1, 4)
        rg = put(g, 1, cid("BT12/003"), "FL")
        set_vg(g, 0, cid("BT01/042"))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.pending[1], "guard")
        self.assertIn(("intercept", "FL"), g.legal_moves())
        g.apply(("intercept", "FL"))
        settle(g)
        self.assertEqual(g.shield(rg), g.card(rg).shield + 5000)   # 5000 Shield until end of that battle


class Ciao(unittest.TestCase):
    """Tester report 2026-11-24 'Ciao only works once per turn': FC02/023 #1 'When your unit is returned to your hand from RC'
    is ANY returning effect, once per unit. Its row had event 162, which the game fires only when the returning effect's source
    is on VC (Ciao's own #0); the fix (ours and the author's DZ-BT12.3.1) is event 124."""
    def _bounce(self, src_pos):
        import types
        g = game(V)
        main_of(g, 0)
        # the current build (32023 since the DZ-BT12.2.7 move): the workbench's old mods/vintage_fc02 still has 30023 on the old row
        ciao = set_vg(g, 0, max(c.id for c in ti.DB["cards"].values() if c.code == "FC02/023"))
        rg = put(g, 0, cid("BT01/043"), "FL")
        holder = put(g, 0, cid("BT01/043"), "RL") if src_pos == "RL" else ciao
        base = g.power(ciao)
        g.frames.append(types.SimpleNamespace(holder=holder))   # the effect returning the unit (only .holder is read)
        g.move(rg, "hand")
        g.frames.pop()
        settle(g)
        return g.power(ciao) - base

    def test_returned_by_a_rear_guard_effect(self):
        self.assertEqual(self._bounce("RL"), 3000)

    def test_returned_by_the_vanguard_effect(self):
        self.assertEqual(self._bounce("VC"), 3000)


class KasumiRogue(unittest.TestCase):
    @covers(("event", 910))
    def test_event_910_calls_the_same_name_to_guardian_circle(self):
        if not ip.engine_at_least(100):
            self.skipTest("engine 10.6.100 not installed (VGSIM_ENGINE=100 tests the built one)")
        g = game(V)
        set_vg(g, 1, cid("FC02/013"))
        damage(g, 1, 4)
        want = most_common_in_deck(g, 1)
        guard = to(g, 1, want, "hand")
        self.assertTrue(any(g.inst[u].cid == want for u in g.p[1].deck))
        set_vg(g, 0, cid("BT01/042"))
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        g.apply(("guard", guard))
        settle(g)                                               # the AUTO: pay CB1, search, call to GC
        gc = [g.inst[u].cid for u in g.p[1].gc]
        self.assertEqual(gc.count(want), 2, gc)


class Weathercloth(unittest.TestCase):
    def test_opponent_looks_at_four_and_calls_two_grade_2(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("FC02/010"))
        damage(g, 0, 4)
        kagero = next((c.id for c in ti.DB["cards"].values() if c.clan == 8 and c.grade == 3 and c.reg == 2), None)
        if kagero is None:
            self.skipTest("no Kagero grade 3")
        rider = to(g, 0, kagero, "hand")
        g2 = [u for u in g.p[1].deck if g.card(u).grade == 2]
        if len(g2) < 2:
            self.skipTest("the opponent's deck has fewer than two grade 2 units")
        stack(g, 1, [g.inst[u].cid for u in g2[:2]] + [cid("BT01/048")] * 2)
        put(g, 1, cid("BT01/011"), "FL")
        put(g, 1, cid("BT01/011"), "BL")
        called = len([p for p in g.p[1].circles.values() if p is not None])
        g.ride_effect(rider, 0)

        def pick(g_, kind, moves):
            if kind == "ab_select":
                return next((m for m in moves if m[0] == "pick"), None)
            return None
        settle(g, pick)
        after = len([p for p in g.p[1].circles.values() if p is not None])
        grade2_on_field = [u for p, u in g.p[1].circles.items() if u is not None and p != "VC" and g.card(u).grade == 2]
        self.assertGreaterEqual(len(grade2_on_field), 1)           # the opponent called from their own top four
        self.assertLessEqual(after, called + 2)


class Blaukluger(unittest.TestCase):
    def test_row_triggers_on_event_369(self):
        g = game(V)
        main_of(g, 0)
        vg = set_vg(g, 0, cid("FC02/015"))
        row = next((a for a in g.card(vg).abilities if a.index == 1), None)
        self.assertIsNotNone(row)
        self.assertIn(369, [e & 0xFFFF for e in row.events])


if __name__ == "__main__":
    unittest.main()
