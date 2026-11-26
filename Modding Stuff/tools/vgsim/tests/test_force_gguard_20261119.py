"""force / audit (2026-11-19, G-FC03): a G guardian row (circle 22, event 311) is forced with the card face down in the G zone
and a real attack of the opponent's vanguard, so the call to (GC) shows; its Heal-discard cost (filter 17) gets a Heal in hand.
Built like vgsim.gguard_test: a retail G unit carries Uluru's call row (EB01/025#0) on circle 22 with a Heal-discard cost.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_force_gguard_20261119
"""
import copy
import unittest

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import force


class ForceGGuard(unittest.TestCase):
    def test_g_guardian_called_to_gc(self):
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        deck = cdb.load_deck(11, cdb.STANDARD, db)
        G = copy.deepcopy(cards[next(x for x in deck.main if cards[x].type == cdb.T_G)])
        call = copy.deepcopy(next(x for x in cards.values() if x.code == "EB01/025").abilities[0])
        call.circles, call.index = (22,), 0
        call.st[0]["conditions"] = []
        call.st[0]["costs"] = [{"zone": 0x40001, "filters": 1, "filter": 17, "filter_value": 4, "cost": 0x10003}]
        G.abilities = [call]
        old = cards[G.id]
        cards[G.id] = G
        E._EVMAP.clear()
        try:
            r = force.run_one(db, deck, G, call)
        finally:
            cards[G.id] = old
            E._EVMAP.clear()
        self.assertEqual(r["result"], "resolved", r)
        self.assertTrue(any("attacks VC" in x for x in r["log"]), r["log"])
        self.assertTrue(any("to (GC)" in x for x in r["log"]), r["log"])


class ForceForerunner(unittest.TestCase):
    """2026-11-19 (G-CB03): a forerunner row (event 330) is forced by a real ride of a same-clan unit on this card."""

    def test_forerunner_rides(self):
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        fr = next((c for c in sorted(cards.values(), key=lambda c: c.id) if c.id < 20000 and c.is_unit
                   and any(e & 0xFFFF == 330 for a in c.abilities for e in a.events)), None)
        deck = next((d for d in (cdb.load_deck(i, cdb.VINTAGE, db) for i in sorted(db["recipes"][cdb.VINTAGE]))
                     if fr is not None and sum(cards[x].clan == fr.clan for x in d.main) >= 10), None)
        if deck is None:
            self.skipTest("no forerunner / same-clan vintage deck")
        ab = next(a for a in fr.abilities if any(e & 0xFFFF == 330 for e in a.events))
        r = force.run_one(db, deck, fr, ab)
        self.assertFalse(any("forerunner" in n for n in r["notes"]), r)
        self.assertIn(r["result"], ("resolved", "resolved, cost declined"), r)


class ForceHandGuard(unittest.TestCase):
    """2026-11-19 (G-BT07): a 'placed on GC from hand' row (event 283) is forced by a real guard with this card."""

    def test_guards_from_hand(self):
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        gu = next((c for c in sorted(cards.values(), key=lambda c: c.id) if c.id < 20000 and c.is_unit and c.grade <= 2
                   and any(a.kind == 2 and a.events and a.events[0] & 0xFFFF == 283 for a in c.abilities)), None)
        if gu is None:
            self.skipTest("no retail card with a 283 row")
        deck = cdb.load_deck(sorted(db["recipes"][cdb.VINTAGE])[0], cdb.VINTAGE, db)   # any deck: it guards from the hand
        ab = next(a for a in gu.abilities if a.kind == 2 and a.events and a.events[0] & 0xFFFF == 283)
        r = force.run_one(db, deck, gu, ab)
        self.assertTrue(any("guards with" in x for x in r["log"]), r)


class NegativeOwnCircle(unittest.TestCase):
    """2026-11-19 (G-TCB02/044): the 'printed event triggers it' negative calls the unit to the row's own circle (15 = FL)."""

    def test_left_column_row_triggers(self):
        from vgsim import scenario
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        src = next((c for c in sorted(cards.values(), key=lambda c: c.id) if c.id < 20000 and c.is_unit and any(
            a.kind == 2 and a.events and a.events[0] & 0xFFFF == 2 and not a.st[0]["conditions"] and not a.st[0]["costs"]
            for a in c.abilities)), None)
        if src is None:
            self.skipTest("no retail event-2 row without conditions")
        card = copy.deepcopy(src)
        ab = next(a for a in card.abilities if a.kind == 2 and a.events and a.events[0] & 0xFFFF == 2
                  and not a.st[0]["conditions"] and not a.st[0]["costs"])
        ab.circles = (15,)                                # the same row, on the left front RC only
        deck = cdb.load_deck(sorted(db["recipes"][cdb.VINTAGE])[0], cdb.VINTAGE, db)
        cards[card.id] = card
        E._EVMAP.clear()
        try:
            first = scenario.negatives(db, deck, card, ab)[0]
        finally:
            cards[card.id] = src
            E._EVMAP.clear()
        self.assertEqual(first["check"], "the printed event triggers it")
        self.assertTrue(first["ok"], first)


class NegativePositionFilter(unittest.TestCase):
    """2026-11-19 (G-BT08/027): trigger filter 907 (position placed on) never picks the 'unit the trigger does not name'."""

    def test_any_rc_mask_not_a_negative(self):
        from vgsim import scenario
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        ok = lambda a: a.kind == 2 and a.events and a.events[0] & 0xFFFF == 120 and a.trig   # noqa: E731
        src = next((c for c in sorted(cards.values(), key=lambda c: c.id) if c.id < 20000 and c.is_unit
                    and any(ok(a) for a in c.abilities)), None)
        if src is None:
            self.skipTest("no retail event-120 row")
        card = copy.deepcopy(src)
        ab = next(a for a in card.abilities if ok(a))
        ab.trig[0].update({"filters": 1, "filter": 907, "filter_value": 124, "filter2": 0, "filter2_value": 0})   # any RC
        ab.trig[1:] = []
        deck = cdb.load_deck(sorted(db["recipes"][cdb.VINTAGE])[0], cdb.VINTAGE, db)
        cards[card.id] = card
        E._EVMAP.clear()
        try:
            out = scenario.negatives(db, deck, card, ab)
        finally:
            cards[card.id] = src
            E._EVMAP.clear()
        self.assertFalse([c for c in out if c["check"] == "a unit the trigger does not name is placed" and not c["ok"]], out)


class ForceBindCount(unittest.TestCase):
    """2026-11-19 (Thunderstrike, G-FC03/017 / G-BT09/015): 'N or more cards in your opponent's bind zone' is met on the board."""

    def test_opponent_bind_filled(self):
        try:
            db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            self.skipTest(f"card cache unavailable: {e}")
        cards = db["cards"]
        ok = lambda a: (a.kind == 2 and a.events and a.events[0] & 0xFFFF in (3, 12) and not a.st[0]["conditions"]  # noqa: E731
                        and not a.st[0]["costs"] and 1 in a.circles)
        src = next((c for c in sorted(cards.values(), key=lambda c: c.id) if c.id < 20000 and c.is_unit and c.grade == 3
                    and any(ok(a) for a in c.abilities)), None)
        if src is None:
            self.skipTest("no retail VC attack row without conditions")
        card = copy.deepcopy(src)
        ab = next(a for a in card.abilities if ok(a))
        ab.st[0]["conditions"] = [{"zone": 0x9000E, "kind": 7, "count": 3, "count_compare": 1}]
        deck = next(d for d in (cdb.load_deck(i, cdb.VINTAGE, db) for i in sorted(db["recipes"][cdb.VINTAGE]))
                    if sum(cards[x].clan == card.clan for x in d.main) >= 10)
        cards[card.id] = card
        E._EVMAP.clear()
        try:
            r = force.run_one(db, deck, card, ab)
        finally:
            cards[card.id] = src
            E._EVMAP.clear()
        self.assertNotEqual(r["result"], "cancelled: step-0 condition false", r)


if __name__ == "__main__":
    unittest.main()


class LaterPartBranch(unittest.TestCase):
    """G-BT08/018 Maja: a following "If ..." sentence is another branch, not part of "at the end of that turn"."""

    def test_if_sentence_cut(self):
        from vgsim import scenario as sc
        t = ("{AUTO}:When this unit is placed, call it to {RC}, and at the end of that turn, put the unit called with this "
             "effect into your soul. If you have a vanguard without the magia ability, you may {SC:3}.")
        self.assertEqual(sc.later_part(t).strip(), "put the unit called with this effect into your soul.")
        t2 = "{AUTO}:When this unit attacks, at the end of that turn, retire it. If you do, draw a card."
        self.assertIn("If you do", sc.later_part(t2))


class TimeLeapControlSkipped(unittest.TestCase):
    """G-CB04 0.1.4 (2026-11-20): a row with trigger filter 915 (placed by the resolving Time Leap row) is checked as
    'a plain call does not trigger it', not as 'the printed event triggers it' (that needs a Time Leap)."""

    def test_source_mentions_915(self):
        import inspect
        from vgsim import scenario as sc
        src = inspect.getsource(sc)
        self.assertIn("a plain call (no Time Leap) does not trigger it", src)
        self.assertIn("ft & 0xFFFF == 915", src)


class CuriousCallsGradeZero(unittest.TestCase):
    """2026-11-20 (G-BT05/067, 103, G-TD08/019): the curious hunt player calls an untried grade 0 unit with abilities
    (trigger units too) to an empty RC once a fight when greedy would end the main phase."""

    def test_once_per_card(self):
        from unittest import mock
        from vgsim import players
        from vgsim.tests import test_interp as ti
        ti.DB = ti.DB or cdb.load_db()
        g = ti.game((cdb.VINTAGE, 225, 225))
        ti.main_of(g, 0)
        cid = next(c.id for c in ti.DB["cards"].values() if c.reg == cdb.VINTAGE and c.is_unit and c.grade == 0
                   and c.is_trigger and c.abilities and not c.sentinel)
        u = g.p[0].hand[0]
        g.inst[u].cid = cid
        for p in ("FL", "BL"):
            g.p[0].circles[p] = None
        moves = [("call", u, "FL"), ("end",)]
        pl = players.CuriousPlayer(1)
        with mock.patch.object(players.GreedyPlayer, "_main", return_value=("end",)):
            self.assertEqual(pl._main(g, 0, moves, {}), ("call", u, "FL"))
            self.assertEqual(pl._main(g, 0, moves, {}), ("end",))


class SelfNameCostGUnitCopies(unittest.TestCase):
    """2026-11-20 G-CB03/Re:01 Olyvia: a G unit whose cost turns a face-down card of its own name face up gets two copies
    in the generated decks' G zone (one copy each when a clan has 9+ G units made that cost unpayable)."""

    def test_two_copies(self):
        from vgsim.hunt import generate
        db = cdb.load_db()
        C = db["cards"]
        found = 0
        for _i, d, _cv in generate(db)[0]:
            gz = [c for c in d.main if C[c].type == cdb.T_G]
            for g in set(gz):
                if any((e.get("filter", 0) & 0xFFFF) == 1 and e.get("filter_value") in C
                       and C[e["filter_value"]].name == C[g].name for a in C[g].abilities for st in a.st
                       for e in st["costs"]):
                    found += 1
                    self.assertGreaterEqual(gz.count(g), 2, C[g].code)
            self.assertLessEqual(len(gz), 16)
        if not found:
            self.skipTest("no self-name-cost G unit in this db")
