"""2026-11-21 (user, the Cardfight wiki G guardian rules; native G guard of gunits.c): one test per rule.
A G unit of standard deck 11 becomes a G guardian in memory: its call row (EB01/025#0 on circle 22, event 311, cost = discard a
Heal, action 299 as the G-BT07 rows), a "when placed on (GC)" AUTO (event 6, no cost) and the return row (BT01/073#0 on circle 9,
action 207). force.board + force._event_place make the opponent's vanguard attack yours; greedy players answer.

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_gguard_spec_20261121
"""
import copy
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import engine as E
from vgsim import force
from vgsim.players import GreedyPlayer

DB = None


def setUpModule():
    global DB
    try:
        DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def _ab(code, i):
    return copy.deepcopy(next(x for x in DB["cards"].values() if x.code == code).abilities[i])


def _guardian(cid):
    """card `cid` as a G guardian: call row (index 0), placed-on-GC AUTO (1), return row (2)"""
    G = copy.deepcopy(DB["cards"][cid])
    call, back = _ab("EB01/025", 0), _ab("BT01/073", 0)
    call.circles = (22,)
    call.events = tuple((e & ~0xFFFF) | 311 for e in call.events) or (311,)
    call.st[0]["conditions"] = []
    call.st[0]["costs"] = [{"zone": 0x40001, "filters": 1, "filter": 17, "filter_value": 4, "cost": 0x10003}]   # a Heal
    for s in call.st:
        for e in s["effects"]:
            e["action"] = 299
    placed = copy.deepcopy(back)                      # a costless AUTO on event 6 ("when placed on GC") that does nothing
    placed.circles = (7,)
    placed.events = (6,)
    for s in placed.st:
        s["effects"] = []
    back.circles = (9,)
    for s in back.st:
        for e in s["effects"]:
            e["action"] = 207
    G.abilities = [call, placed, back]
    for k, a in enumerate(G.abilities):
        a.index = k
    return G


class Spec(unittest.TestCase):
    def setUp(self):
        self.deck = cdb.load_deck(11, cdb.STANDARD, DB)
        gs = [x for x in self.deck.main if DB["cards"][x].type == cdb.T_G]
        self.ids = sorted(set(gs))[:2]
        self.old = {c: DB["cards"][c] for c in self.ids}
        for c in self.ids:
            DB["cards"][c] = _guardian(c)
        E._EVMAP.clear()

    def tearDown(self):
        DB["cards"].update(self.old)
        E._EVMAP.clear()

    def fight(self, setup=None, until_called=True):
        """the opponent's vanguard attacks; returns (game, G guardian uid in player 0's G zone)"""
        G = DB["cards"][self.ids[0]]
        g, h = force.board(DB, self.deck, G, G.abilities[0], 1)
        for u in g.p[0].gzone:
            g.inst[u].face_down = True
        if setup:
            setup(g, h)
        heals = [u for u in g.p[0].deck if g.card(u).trigger == 4]
        for u in heals[:2]:
            g.move(u, "hand")
        self.assertTrue(force._event_place(g, h, 311))
        g._run()                                          # as force.run_one after _event_place
        agents = [GreedyPlayer(1), GreedyPlayer(2)]
        for _ in range(300):
            if g.over or not g.pending or (until_called and any(g.inst[u].zone == "gc" for u in self.gg(g))):
                break
            g.apply(agents[g.decider].choose(g, g.legal_moves()))
        return g, h

    def gg(self, g):
        return [u for u in g.inst if g.inst[u].owner == 0 and g.inst[u].cid in self.ids]

    def finish_battle(self, g):
        agents = [GreedyPlayer(1), GreedyPlayer(2)]
        for _ in range(300):
            if g.over or g.battle is None or not g.pending:
                break
            g.apply(agents[g.decider].choose(g, g.legal_moves()))

    def test_1_called_face_up_at_rest_guarding(self):
        """rules 1-3: Heal paid, called from face down to GC face up at rest, guards the attacked unit"""
        g, _ = self.fight()
        on_gc = [u for u in self.gg(g) if g.inst[u].zone == "gc"]
        self.assertTrue(on_gc, g.log_lines[-30:])
        u = on_gc[0]
        self.assertFalse(g.inst[u].face_down)
        self.assertTrue(g.inst[u].rested)
        self.assertIn(g.battle.guard_of.get(u), g.battle.target_uids())
        self.assertTrue(any("discard" in ln.lower() for ln in g.log_lines), "the Heal cost was not paid")

    def test_2_placed_auto_fires(self):
        """rule 4: the 'when placed on (GC)' AUTO becomes standby when the G guardian lands"""
        fired = []
        real = E.Game.fire

        def spy(self_, event, subject, *a, **k):
            if event == 6 and subject is not None and self_.inst[subject].cid in self.ids:
                fired.append(subject)
            return real(self_, event, subject, *a, **k)
        with mock.patch.object(E.Game, "fire", spy):
            g, _ = self.fight()
        self.assertTrue(fired)

    def test_3_back_to_g_zone_face_up(self):
        """rule 5: at the end of the battle the G guardian goes to the G zone face up, not the drop"""
        g, _ = self.fight()
        u = next(u for u in self.gg(g) if g.inst[u].zone == "gc")
        self.finish_battle(g)
        if g.over:
            self.skipTest("the fight ended in this battle")
        self.assertEqual(g.inst[u].zone, "gzone")
        self.assertFalse(g.inst[u].face_down)
        self.assertNotIn(u, g.p[0].drop)

    def test_4_gb_counts_g_zone_not_gc(self):
        """detail: a G guardian on GC does not count for Generation Break; face up in the G zone it does"""
        g, _ = self.fight()
        self.assertTrue([u for u in self.gg(g) if g.inst[u].zone == "gc"])
        before = g.generation_break(0)                    # the one on GC is not counted
        self.assertEqual(before, sum(1 for x in g.p[0].gzone if not g.inst[x].face_down and g.card(x).type == cdb.T_G)
                         + (g.card(g.vg(0)).type == cdb.T_G))
        self.finish_battle(g)
        if g.over:
            self.skipTest("the fight ended in this battle")
        back = [u for u in self.gg(g) if g.inst[u].zone == "gzone" and not g.inst[u].face_down]
        self.assertTrue(back)
        self.assertEqual(g.generation_break(0), before + len(back))   # back in the G zone face up: they count, ONCE each
        # gfix-engine-2 2026-11-21 (gc1.c off-VC 207 -> G zone face up): a real G unit is not one of 946's "regarded as a G unit"
        # cards (gc1_gb_hook adds those on top of the exe's count), so the return must not mark it
        self.assertFalse(set(back) & set(getattr(g, "gz_gunits", ())))

    def test_5_works_under_guard_lock(self):
        """detail: an effect that stops calls from hand to GC (action 73, Diablo's lock) does not stop the G guardian"""
        real_init = E.Battle.__init__

        def locked(self_, *a, **k):
            real_init(self_, *a, **k)
            self_.no_gc_call = True
        with mock.patch.object(E.Battle, "__init__", locked):
            g, _ = self.fight()
        self.assertTrue(any(g.inst[u].zone == "gc" for u in self.gg(g)), g.log_lines[-30:])

    def test_6_turn_player_not_offered(self):
        """the offer is the NON-turn player's: player 0's G guardians stay put in their own turn's 311"""
        g, h = force.board(DB, self.deck, DB["cards"][self.ids[0]], DB["cards"][self.ids[0]].abilities[0], 1)
        for u in g.p[0].gzone:
            g.inst[u].face_down = True
        g.tp = 0
        g.fire(311, None, player=0)
        self.assertFalse([s for s in g.standby if s["cid"] in self.ids])

    def test_7_two_g_guardians_one_battle(self):
        """detail: no per-battle limit; two different G guardians can both be called in one guard step"""
        if len(self.ids) < 2:
            self.skipTest("deck 11 has one G unit")
        g, _ = self.fight(until_called=False)
        called = [ln for ln in g.log_lines if "to (GC)" in ln and "calls" in ln
                  and any(DB["cards"][c].name in ln for c in self.ids)]
        self.assertGreaterEqual(len(called), 2, called)

    def test_8_four_face_up_guardians_no_offer(self):
        """rule: 4 face-up G guardians in the G zone -> no G guard"""
        def four_up(g, h):                               # deck cards stand in: no Stride row = counted as G guardians
            for u in list(g.p[0].deck[:4]):
                g.move(u, "gzone")
                g.inst[u].face_down = False
        g, _ = self.fight(setup=four_up, until_called=False)
        self.assertFalse(any(g.inst[u].zone == "gc" for u in self.gg(g)))


if __name__ == "__main__":
    unittest.main()
