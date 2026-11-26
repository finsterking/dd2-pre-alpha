"""Danielle BT13/009 (2026-11-12 tester report "not working during both turns"): played through vgsim on MY turn (a card effect
puts a card into my damage zone) and on the OPPONENT'S turn (a real attack and damage check), with each condition removed in turn.

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_danielle
"""
import unittest

from vgsim import interp as ip

from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, game, main_of, set_vg, settle, to, put, damage
from vgsim.tests.test_rules import to_battle
from vgsim.tests.test_fc02_promos import cid, setUpModule  # noqa: F401
def _af():
    return next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 3 and c.clan == 4 and c.reg == 2)


def _cel():
    return next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.clan == 4 and "Celestial" in (c.name or "") and c.code != "BT13/009" and c.reg == 2)


def put_damage(g, code_id, face_up=True):
    """A card straight into player 0's damage zone with NO events (so only the test's own damage fires them)."""
    u = g._new(code_id, 0)
    g.p[0].damage.append(u)
    g.inst[u].zone = "damage"
    g.inst[u].face_down = not face_up
    return u


def setup(dan_face_up=True, other_celestial=True, vg_clan_ok=True, same_name_copy=False):
    g = game(V)
    set_vg(g, 0, _af() if vg_clan_ok else next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 3 and c.clan == 12 and c.reg == 2))
    set_vg(g, 1, _af())
    dan = put_damage(g, cid("BT13/009"), dan_face_up)
    cl = put_damage(g, _cel(), True) if other_celestial else None
    if same_name_copy:
        put_damage(g, cid("BT13/009"), True)
    return g, dan, cl


def my_turn(**kw):
    """MY turn: a card effect puts a card into my damage zone."""
    g, dan, cl = setup(**kw)
    main_of(g, 0)
    g.move(g.p[0].deck[-1], "damage")
    settle(g)
    return g, dan, cl


def danielle_prompt(g):
    f = g.pending[2].get("frame") if g.pending and isinstance(g.pending[2], dict) else None
    return f is not None and getattr(f, "cid", None) == cid("BT13/009")


def opp_turn(answer_yes=True, **kw):
    """OPPONENT'S turn: their rear-guard attacks my vanguard, I do not guard, the damage check hits."""
    g, dan, cl = setup(**kw)
    put(g, 1, next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.grade == 3 and c.reg == 2 and c.power >= 10000 and c.clan == 12), "FL")
    to_battle(g, 1)
    seen = []
    for _ in range(80):
        if not g.pending or g.phase in ("main", "end") and g.tp == 0:
            break
        kind, moves = g.pending[1], g.legal_moves()
        if kind == "ab_use":
            mine = danielle_prompt(g)
            seen.append(("prompt", "Danielle" if mine else "other", g.pending[2].get("why")))
            mv = ("yes",) if (mine and answer_yes) else ("no",)
        elif kind in ("ab_select", "ab_circle"):
            seen.append((kind,))
            mv = moves[0]
        elif [m for m in moves if m[0] == "attack"] and g.tp == 1:
            mv = [m for m in moves if m[0] == "attack"][0] if len([m for m in moves if m[0] == "attack"]) == 1 else [m for m in moves if m[0] == "attack"][0]
        elif kind == "guard":
            mv = ("done",)
        else:
            mv = moves[0]
        g.apply(mv)
        if kind == "guard" and len(g.p[0].damage) > 2 and not g.battle:
            break
    return g, dan, cl, seen




class Danielle(unittest.TestCase):
    def test_my_turn(self):
        g, dan, _ = my_turn()
        self.assertEqual(g.zone_of(dan), "circle")

    def test_opponents_turn_after_the_damage_check(self):
        g, dan, _, seen = opp_turn()
        self.assertEqual(seen[0], ("prompt", "Danielle", "cost"))          # asked to pay; called (then hit by the next attack)
        self.assertTrue(any("P1 calls Emergency Celestial, Danielle" in l for l in g.log_lines))

    def test_declined_stays_in_the_damage_zone(self):
        g, dan, _, _ = opp_turn(answer_yes=False)
        self.assertEqual(g.zone_of(dan), "damage")

    def test_every_missing_condition_means_no_prompt(self):
        for kw in ({"other_celestial": False}, {"dan_face_up": False}, {"vg_clan_ok": False}):
            g, dan, _, seen = opp_turn(**kw)
            self.assertEqual(seen, [], kw)                                 # incl. no other face-up Celestial = nothing to pay with



def _events(g):
    g.pending = None
    g._run()


def _prompt(g):
    return bool(g.pending and g.pending[1] == "ab_use" and danielle_prompt(g))


class OfficialQA(unittest.TestCase):
    """cf-vanguard.com Q&A of BT13/009 (救急の守護天使 ダネル), all 2013-09-12; fetched with vgsim.rulings."""

    def test_q484_she_must_be_there_before_the_other_card(self):
        """Q484 (critical 2, two damage cards one by one): first card = her -> she can be called by the second; second card = her -> no."""
        g, dan, _ = setup()
        main_of(g, 0)
        g.move(g.p[0].deck[-1], "damage")
        _events(g)
        self.assertTrue(_prompt(g))
        g2 = game(V)
        set_vg(g2, 0, _af()); set_vg(g2, 1, _af()); main_of(g2, 0)
        put_damage(g2, _cel(), True)
        g2.move(g2._new(cid("BT13/009"), 0), "damage")                    # she arrives last
        _events(g2)
        self.assertFalse(_prompt(g2))

    def test_q483_turned_face_down_after_the_trigger_she_can_still_be_called(self):
        """Q483: the same card (no zone change), so the already triggered ability still calls her."""
        g, dan, _ = setup()
        main_of(g, 0)
        g.move(g.p[0].deck[-1], "damage")
        _events(g)
        self.assertTrue(_prompt(g))
        g.inst[dan].face_down = True
        g.apply(("yes",))
        settle(g)
        self.assertEqual(g.zone_of(dan), "circle")

    def test_q482_face_down_in_the_damage_zone_does_not_trigger(self):
        """Q482: a face-down damage card has no text."""
        g, dan, _ = setup(dan_face_up=False)
        main_of(g, 0)
        g.move(g.p[0].deck[-1], "damage")
        _events(g)
        self.assertFalse(_prompt(g))

    def test_q480_placed_together_with_other_angel_feathers_she_can_still_call(self):
        """Q480 (put into the damage zone with other Angel Feather cards by a cost): an AF card entering after her triggers her."""
        g, dan, _ = setup()
        main_of(g, 0)
        g.move(g._new(_af(), 0), "damage")
        _events(g)
        self.assertTrue(_prompt(g))
    # Q481 (called to the attacked rear-guard's circle: no hit, nobody retired) is battle bookkeeping, not tested here.


class AuthorMarkers(unittest.TestCase):
    """Donor DZ-LBT02.2.1 engine markers (their 10.6.94, ours 10.6.141; vgdd2_engine.c disp_hook + self-test): 0x103 = the
    event card is another card than this one, 0x104 = 0x103 and this card is face up. Danielle's row (theirs) uses 0x104."""

    def setUp(self):
        if not ip.engine_at_least(141):
            raise unittest.SkipTest("engine 10.6.141 not installed (VGSIM_ENGINE=141 tests the built one)")
        self.trig = ti.DB["cards"][cid("BT13/009")].abilities[0].trig[0]
        if self.trig["event"] != 0x1040187:
            raise unittest.SkipTest("Danielle's 2.2.1 row not loaded (VGSIM_EXTRA_MODS=vintage_bt13 before the install)")
        self.saved = dict(self.trig)

    def tearDown(self):
        if hasattr(self, "saved"):
            self.trig.clear()
            self.trig.update(self.saved)

    def fires(self, face_up, event):
        self.trig.update(event=event)
        g, dan, _ = setup(dan_face_up=face_up)
        main_of(g, 0)
        g.move(g.p[0].deck[-1], "damage")
        _events(g)
        return _prompt(g)

    def test_0x104_face_up_only(self):
        self.assertTrue(self.fires(True, 0x1040187))
        self.assertFalse(self.fires(False, 0x1040187))

    def test_0x103_face_down_still_passes(self):
        self.assertTrue(self.fires(True, 0x1030187))
        self.assertTrue(self.fires(False, 0x1030187))

    def test_this_card_itself_never_triggers(self):
        for event in (0x1030187, 0x1040187):
            self.trig.update(event=event)
            g = game(V)
            set_vg(g, 0, _af()); set_vg(g, 1, _af()); main_of(g, 0)
            put_damage(g, _cel(), True)
            g.move(g._new(cid("BT13/009"), 0), "damage")                # she is the event card herself
            _events(g)
            self.assertFalse(_prompt(g), hex(event))


if __name__ == "__main__":
    unittest.main()
