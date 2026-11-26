"""BT16 Legion of Dragons & Blades (mod vintage_bt16, installed 2026-11-08): the engine numbers bt16_mirror.py mirrors
(delete.c / legion.c, engine 10.6.95+; the 10.6.110 rule that a deleted vanguard's ACTs cannot be used).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_bt16
"""
import unittest

from vgsim import bt16_mirror as bm
from vgsim import interp as ip
from vgsim.tests import test_interp as ti
from vgsim.tests.test_interp import V, covers, damage, game, main_of, set_vg, settle

_BY_CODE = {}


def setUpModule():
    ti.setUpModule()


def cid(code):
    if not _BY_CODE:
        for c in ti.DB["cards"].values():
            _BY_CODE.setdefault(c.code, c.id)
    if code not in _BY_CODE:
        raise unittest.SkipTest(f"{code} is not in the card cache")
    return _BY_CODE[code]


def record_events(g):
    fired = []
    fire0 = g.fire

    def fire(ev, u=None, **kw):
        fired.append(ev)
        return fire0(ev, u, **kw)

    g.fire = fire
    return fired


def oksizz_ready(g, i):
    """Daunting Deletor, Oksizz on VC with its ACT payable: [CB3 Deletor cards & put a rear-guard into the soul]."""
    vg = set_vg(g, i, cid("BT16/009"))
    rg = g._new(cid("BT16/048"), i)                     # the rear-guard for the soul cost
    g.move(rg, "circle", "BC")
    for _ in range(3):                                  # Idolizing Deletor, Guim x3: "Deletor" cards for the counter blast
        u = g._new(cid("BT16/048"), i)                  # (a new copy each: test_interp.to reuses a card already taken)
        g.move(u, "damage")
    damage(g, i, 1)
    return vg


class Delete(unittest.TestCase):
    @covers(("action", 905), ("event", 909), ("condition", 1065))
    def test_act_deletes_the_opponents_vanguard_until_their_turn_ends(self):
        g = game(V)
        main_of(g, 0)
        vg0 = oksizz_ready(g, 0)
        vg1 = g.vg(1)
        fired = record_events(g)
        g._run()
        self.assertIn(("act", vg0, g.inst[vg0].cid, 0), g.legal_moves())
        g.apply(("act", vg0, g.inst[vg0].cid, 0))
        settle(g)
        self.assertIn(909, fired)                                  # "your opponent's vanguard is deleted" to player 0
        self.assertTrue(any(d[0] == vg1 for d in g.deleted))
        self.assertEqual(g.deleted[-1][2], g.turn + 1)             # the owner's turn is the next one
        self.assertTrue(ip.condition(g, None, {"kind": 1065}, owner=0))     # player 0: the opponent has a deleted VG
        self.assertFalse(ip.condition(g, None, {"kind": 1065}, owner=1))    # player 1: it is its own
        g.turn += 2                                                # after the owner's turn: no longer deleted
        self.assertFalse(ip.condition(g, None, {"kind": 1065}, owner=0))

    def test_a_deleted_vanguard_has_no_acts(self):              # engine 10.6.110 (delete.c ab_usable_hook)
        g = game(V)
        main_of(g, 1)
        vg1 = oksizz_ready(g, 1)
        g._run()
        act = ("act", vg1, g.inst[vg1].cid, 0)
        self.assertIn(act, g.legal_moves())
        g.deleted = [(vg1, 1, g.turn)]                          # deleted by player 0, until the end of this turn
        g._cc = None
        self.assertNotIn(act, g.legal_moves())
        g.turn += 1                                                # the owner's turn ended: usable again
        main_of(g, 1, turn=g.turn)
        g._run()
        self.assertIn(("act", vg1, g.inst[vg1].cid, 0), g.legal_moves())


class Legion(unittest.TestCase):
    @covers(("event", 908), ("condition", 1066))
    def test_legion_fires_908_and_marks_the_turn(self):
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("BT16/008"))                            # Juxtapose Deletor, Zaele (Legion 20000)
        fired = record_events(g)
        self.assertFalse(ip.condition(g, None, {"kind": 1066}, owner=0))
        g.legion(0, g.p[0].deck[0])
        self.assertIn(908, fired)
        self.assertEqual(g.p[0].legion_turn, g.turn)
        self.assertTrue(ip.condition(g, None, {"kind": 1066}, owner=0))
        self.assertFalse(ip.condition(g, None, {"kind": 1066}, owner=1))
        g.turn += 1
        self.assertFalse(ip.condition(g, None, {"kind": 1066}, owner=0))


if __name__ == "__main__":
    unittest.main()


class PerUnit(unittest.TestCase):
    def test_maddan_counts_vanguard_and_legion_mate(self):
        """2026-11-11 user: Energy Seeker, Maddan (BT16/013) +1000 per other Seeker UNIT capped at the rear-guards (action
        55); action 107 = per_x zone 1 'other', which also sees the vanguard and the attached Legion mate."""
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("TD14/001"))                   # Sacred Wingal (Seeker)
        mate = g._new(cid("TD14/005"), 0)               # Blaster Blade Seeker
        g.p[0].deck.append(mate)
        g.inst[mate].zone = "deck"
        g.legion(0, mate)
        rgs = []
        for c in ("LC", "RC", "BC"):
            u = g._new(cid("BT16/013"), 0)
            g.move(u, "circle", c)
            rgs.append(u)
        e = {"action": 107, "amount2": 1000, "replace": 2, "replace_value": 404}
        self.assertEqual(g._cont_count(107, e, 0, rgs[0]), 4)      # VG + mate + the two other Maddans
        self.assertEqual(g._cont_count(55, dict(e, action=55), 0, rgs[0]), 2)   # the old row: rear-guards only

    def test_middle_column_sees_legion_mate(self):
        """2026-11-11 APPROX audit: zone 0x1000b ('another unit in your middle column', Tetra-burst BT16/010 #2) on VC; the
        exe's zone 1 query matches the attached mate (query_zone_match case 1) on the VC circle's column."""
        g = game(V)
        main_of(g, 0)
        set_vg(g, 0, cid("BT16/010"))
        vg = g.vg(0)
        self.assertEqual(ip.zone_cards(g, 0, 0x1000B, holder=vg), [])
        mate = g._new(cid("BT16/056"), 0)               # Blue Storm Marine General, Starless
        g.p[0].deck.append(mate)
        g.inst[mate].zone = "deck"
        g.legion(0, mate)
        self.assertEqual(ip.zone_cards(g, 0, 0x1000B, holder=vg), [mate])
        self.assertIn(mate, ip.zone_cards(g, 0, 0x10007, holder=vg))     # front row
        self.assertNotIn(mate, ip.zone_cards(g, 0, 0x10008, holder=vg))  # not the back row



def standby_of(g, cid_):
    return [s for s in g.standby if s["cid"] == cid_]


class TriggerFilterJoin(unittest.TestCase):
    """2026-11-12 tester: BT16/004 Prominence Core's AUTO never fired. trigger_filter_apply (0x1400b2510) tests every filter pair
    of ONE trigger record by its type's low word and needs all of them (the OR join selects honour is never read), so a
    trigger with "name A | OR | name B" asked for both names at once. vgsim ORed them (selector rule) and also only tried the
    first trigger record of an event: "A or B" is two records (retail DZ-BT08/038 Cephis), the ability triggers once."""

    def cephis(self):
        g = ti.game(ti.S)
        main_of(g, 0)
        holder = g._new(cid("DZ-BT08/038"), 0)
        g.move(holder, "circle", "FL")
        g.standby.clear()
        return g, holder

    def race_unit(self, race):
        return next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 1 and race in (c.races or ())
                    and c.code != "DZ-BT08/038")

    def test_retail_two_records_one_trigger_each(self):
        for race in (40, 61):                           # Tear Dragon, Mermaid (Cephis' two records, filter 7)
            g, holder = self.cephis()
            u = g._new(self.race_unit(race), 0)
            g.move(u, "circle", "FR")
            g.standby.clear()
            g.fire(458, u, player=0)                     # "your card stands" (vgsim does not fire 458 itself yet)
            self.assertEqual(len(standby_of(g, g.inst[holder].cid)), 1, race)

    def test_retail_other_card_does_not_trigger(self):
        g, holder = self.cephis()
        u = g._new(next(c.id for c in ti.DB["cards"].values() if c.is_unit and c.reg == 1 and not {40, 61} & set(c.races or ())), 0)
        g.move(u, "circle", "FR")
        g.standby.clear()
        g.fire(458, u, player=0)
        self.assertEqual(standby_of(g, g.inst[holder].cid), [])

    def test_or_join_on_one_record_never_fires(self):
        """The shape BT16/004 had until 2026-11-12 (filter 0x20001 = name A, OR, filter 1 = name B): the exe ANDs it."""
        g, holder = self.cephis()
        trig = ti.DB["cards"][g.inst[holder].cid].abilities[0].trig
        saved = [dict(t) for t in trig]
        try:
            trig[1:] = []
            trig[0].update(filters=2, filter=0x20007, filter_value=40, filter2=7, filter2_value=61, join=1)
            u = g._new(self.race_unit(40), 0)
            g.move(u, "circle", "FR")
            g.standby.clear()
            g.fire(458, u, player=0)
            self.assertEqual(standby_of(g, g.inst[holder].cid), [])
        finally:
            trig[:] = saved

    def test_prominence_core_both_names(self):
        """BT16/004 #1 (vintage_bt16 0.1.20+): called from the deck by its own ACT #2, a Prominence Core or an Aglovale
        triggers it once (+3000 / +1 critical)."""
        tr = ti.DB["cards"][cid("BT16/004")].abilities[1].trig
        if len(tr) < 2:
            raise unittest.SkipTest("BT16/004's two-record row is not loaded (VGSIM_EXTRA_MODS=vintage_bt16 before the install)")
        for called in ("BT16/004", "TD16/006"):
            g = game(V)
            main_of(g, 0)
            vg = set_vg(g, 0, cid("BT16/004"))
            mate = g._new(cid("TD16/006"), 0)
            g.p[0].deck.append(mate)
            g.inst[mate].zone = "deck"
            g.legion(0, mate)
            settle(g)
            damage(g, 0, 3)
            rg = g._new(cid("BT16/071"), 0)
            g.move(rg, "circle", "BL")
            u = g._new(cid(called), 0)
            g.p[0].deck.append(u)
            g.inst[u].zone = "deck"
            p0, c0 = g.power(vg, battle_bonus=False), g.crit(vg)
            g._run()
            g.apply(("act", vg, g.inst[vg].cid, 2))
            settle(g, lambda g_, kind, moves: next((m for m in moves if m[0] == "pick" and u in m), None))
            self.assertEqual(g.pos_of(u), "FL", called)
            self.assertEqual((g.power(vg, battle_bonus=False) - p0, g.crit(vg) - c0), (3000, 1), called)
