"""Buddyfight (mods/dz_tb_buddyfight, installed 2026-11-14): vgsim's private Buddyfight rules (Gauge Zone crest, Call Cost,
Buddy Soul, Buddy Call, Arms, step 6) and the collab nation selector rows. The private rules are vgsim only (the game plays
those rows as text); skipped when the mod is not built.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_buddyfight
"""
import unittest

from vgsim import carddb as cdb
from vgsim.engine import BF_BSOUL_KIND, BF_GAUGE_KIND, Game
from vgsim.tests.test_interp import covers  # noqa: E402

JACKKNIFE = 11015            # DZ-TB01/005 Jackknife Dragon: Call Cost [Pay a gauge]
TB03_021 = 11171             # DZ-TB03/021: Call Cost [Pay two gauges or retire a rear-guard]
FLAG, GAUGE_ZONE = 11098, 11316   # DZ-TB01/088 Dragon World (a <Flag>), D-PR/1326 Gauge Zone
BUDDY = 11026                # DZ-TB01/016 Azi Dahaka, the commonest Buddy Monster
SUN_FIST, ONIMARU, RIKUDO = 11039, 11078, 11238   # Items: Sun Fist / Five Heavenly Swords, Onimaru / Blast Axe, Rikudo Zanma


def setUpModule():
    global DB, _OLD
    import os
    _OLD = os.environ.get("VGSIM_PRIVATE")
    os.environ["VGSIM_PRIVATE"] = "1"   # these classes test vgsim's private Buddyfight rules (the engine lacks them so far)
    DB = cdb.load_db()
    if JACKKNIFE not in DB["cards"] or GAUGE_ZONE not in DB["cards"]:
        raise unittest.SkipTest("mod dz_tb_buddyfight not built")


def new_game():
    main = [JACKKNIFE] * 4 + [11016] * 4 + [11014] * 42     # 11014 DZ-TB01/004: a grade 2 with "Jackknife" (no gauge needed to be in deck)
    d = cdb.Deck(recipe=0, reg=cdb.STANDARD, name="bf test", starter=FLAG, main=main, ride=[GAUGE_ZONE], ai_file=0, problems=[])
    return Game(DB, d, d, seed=1, first=0, log=True)


class CallCost(unittest.TestCase):
    def test_parse(self):
        g = new_game()
        self.assertEqual(g._call_cost(JACKKNIFE), [[("gauge", 1)]])
        self.assertEqual(g._call_cost(TB03_021), [[("gauge", 2)], [("retire",)]])
        self.assertIsNone(g._call_cost(FLAG))

    def test_needs_and_pays_gauge(self):
        g = new_game()
        jk = next(u for u in g.p[0].deck if g.inst[u].cid == JACKKNIFE)
        self.assertEqual(g._call_cost_payable(0, jk, "FL"), None)          # no gauge: no call
        for u in g.p[0].deck[-2:]:
            g.put_gauge(u, BF_GAUGE_KIND)
        opt = g._call_cost_payable(0, jk, "FL")
        self.assertEqual(opt, [("gauge", 1)])
        g._pay_call_cost(0, jk, "FL", opt)
        self.assertEqual(len(g.gauges(0, BF_GAUGE_KIND)), 1)                 # one gauge paid, to the drop


class BuddySoul(unittest.TestCase):
    def test_leaves_with_holder_and_soulguard(self):
        g = new_game()
        pl = g.p[0]
        unit = next(u for u in pl.deck if g.inst[u].cid == JACKKNIFE)     # no printed Soulguard
        a, b = [u for u in pl.deck if u != unit][-2:]
        g._move(unit, "circle", "FL")
        g.put_bsoul(a, unit)
        g.put_bsoul(b, unit)
        self.assertEqual(g.bsoul_of(unit), [a, b])
        text = g.db[g.inst[unit].cid].text
        g.db[g.inst[unit].cid].text = text + " {CONT}:[Soulguard]"         # give it Soulguard for the test
        try:
            g.retire(unit)
            self.assertEqual(g.inst[unit].zone, "circle")                     # stayed: one Buddy Soul card paid
            self.assertEqual(g.inst[a].zone, "drop")
        finally:
            g.db[g.inst[unit].cid].text = text
        g.retire(unit)                                                        # no Soulguard now: leaves, Buddy Soul too
        self.assertEqual(g.inst[unit].zone, "drop")
        self.assertEqual(g.inst[b].zone, "drop")

    def test_soulguard_does_not_stop_a_call_over(self):
        g = new_game()                                          # fights 2026-11-14: the kept unit lost its zone
        pl = g.p[0]
        guard = next(u for u in pl.deck if g.inst[u].cid == 11014)          # DZ-TB01/004 prints [Soulguard]
        g._move(guard, "circle", "FL")
        g.put_bsoul([u for u in pl.deck if u != guard][-1], guard)
        new = next(u for u in pl.deck if g.inst[u].cid == JACKKNIFE)
        g._move(new, "hand")
        g.call(new, "FL")
        self.assertEqual(pl.circles["FL"], new)
        self.assertEqual(g.inst[guard].zone, "drop")
        g.validate()

    def test_call_cost_over_unit(self):
        g = new_game()
        pl = g.p[0]
        jk = next(u for u in pl.deck if g.inst[u].cid == JACKKNIFE)
        g._move(jk, "circle", "FL")
        over = next(u for u in pl.deck if g.inst[u].cid == 11016)          # DZ-TB01/006: Call Cost [on top of a "Jackknife" unit]
        opt = g._call_cost_payable(0, over, "FL")
        self.assertEqual(opt, [("over", "Jackknife")])
        g._pay_call_cost(0, over, "FL", opt)
        g.call(over, "FL")
        self.assertEqual(g.bsoul_of(over), [jk])


class BuddyCall(unittest.TestCase):
    def test_buddyfighter_and_buddy_call_rows(self):
        """engine 10.6.171 + mod 1.0.3 rows: the Gauge Zone's row #1 step 2 puts the Buddy Monster (filter 920) from the ride
        deck into the order zone, the order-zone rule keeps it there, and its hidden order-zone ACT calls it to RC with a
        grade 3+ vanguard (Buddy Call)"""
        from vgsim.engine import bf_buddy_ids
        if not any(a.kind == 3 and 8 in a.circles for a in DB["cards"][BUDDY].abilities):
            self.skipTest("mod 1.0.3+ rows not loaded (installed older): run with VGSIM_EXTRA_MODS=dz_tb_buddyfight")
        self.assertIn(BUDDY, bf_buddy_ids())
        self.assertNotIn(FLAG, bf_buddy_ids())
        main = [JACKKNIFE] * 4 + [11016] * 4 + [11014] * 42
        d = cdb.Deck(recipe=0, reg=cdb.STANDARD, name="bf buddy", starter=FLAG, main=main,
                     ride=[GAUGE_ZONE, BUDDY], ai_file=0, problems=[])
        g = Game(DB, d, d, seed=1, first=0, log=True)
        pl = g.p[0]
        self.assertEqual(pl.buddies, [])                                     # rows, not the private Stand Up rule
        buddy = next(u for u in pl.ride_deck if g.inst[u].cid == BUDDY)
        g.move(buddy, "order_zone")
        g._order_zone_rule()
        self.assertEqual(g.inst[buddy].zone, "order_zone")                   # kept (buddyfight.c order-zone exception)
        acts = lambda: [m for m in g._main_moves(0) if m[0] == "act" and m[1] == buddy]
        self.assertFalse(acts())                                             # the Flag (grade 0) is the vanguard
        flag = pl.circles["VC"]
        g3 = g._new(11012, 0)                                                # DZ-TB01/002 Tasuku, grade 3
        g._move(flag, "soul")
        pl.circles["VC"] = None
        g._move(g3, "circle", "VC")
        g.phase = "main"
        self.assertTrue(acts())                                              # Buddy Call offered with a grade 3 vanguard
        g.validate()


class Arms(unittest.TestCase):
    def _armed(self, items):
        d = cdb.Deck(recipe=0, reg=cdb.STANDARD, name="bf arms", starter=11012, main=items * 4 + [11014] * (50 - 4 * len(items)),
                     ride=[GAUGE_ZONE], ai_file=0, problems=[])
        g = Game(DB, d, d, seed=1, first=0, log=True)
        for u in g.p[0].deck[-4:]:
            g.put_gauge(u, BF_GAUGE_KIND)
        return g

    def _play(self, g, cid):
        it = next(u for u in g.p[0].deck if g.inst[u].cid == cid)
        g._move(it, "hand")
        g.phase, g.tp, g.pending = "main", 0, (0, "main", None)
        g.apply(("order", it))
        k = 0
        while (g.frames or g.standby or (g.pending and g.pending[1] != "main")) and k < 30:
            g.apply(g.legal_moves()[0])
            k += 1
        return it

    def test_item_is_armed_and_replaced(self):
        g = self._armed([SUN_FIST, RIKUDO])
        a = self._play(g, SUN_FIST)
        self.assertEqual(g.p[0].arms, [a])                                   # gauge paid, armed on the vanguard
        g.p[0].orders_played = 0
        b = self._play(g, RIKUDO)
        self.assertEqual(g.p[0].arms, [b])                                   # "If a new Item is armed": the old one to drop
        self.assertEqual(g.inst[a].zone, "drop")
        g.validate()

    def test_armed_attack_event_reaches_the_item(self):
        g = self._armed([ONIMARU])
        it = self._play(g, ONIMARU)
        heard = []
        orig = g.fire
        g.fire = lambda ev, *a, **k: (heard.append((ev, k.get("holders"))), orig(ev, *a, **k))[1]
        g.fire(4485, g.vg(0), holders=list(g.p[0].arms))
        self.assertIn(it, heard[0][1])
        self.assertFalse(any(a.events and a.events[0] & 0xFFFF == 4485 for a in g.card(it).abilities))  # installed build: text only


class Step6(unittest.TestCase):
    def test_double_attack_condition_is_retail_stand_vanguard(self):
        a = next(a for a in DB["cards"][11026].abilities if a.index == 3)   # DZ-TB01/016 #3 [Double Attack]
        kinds = [(c["kind"], c["zone"]) for c in a.st[0]["conditions"]]
        self.assertIn((5, 0x20005), kinds)                                  # their 397 -> "you have a {STAND} vanguard"

    def test_order_guards_for_15000(self):
        from vgsim.engine import Battle
        g = new_game()
        shield = next(u for u in g.p[1].deck if g.inst[u].cid == JACKKNIFE)
        order = g._new(11304, 1)                                           # D-PR/1415 Green Dragon Shield
        g.inst[order].zone = "hand"
        g.p[1].hand.append(order)
        g.battle = Battle("VC", g.vg(0), [("VC", g.vg(1))])
        self.assertIn(("guard", order), g._guard_moves(1))
        g.move(order, "gc")
        self.assertEqual(g.shield(order), 15000)
        del shield

    def test_link_attack_adds_power(self):
        from vgsim.engine import Battle
        g = new_game()
        rg = next(u for u in g.p[0].deck if g.inst[u].cid == 11014)
        g._move(rg, "circle", "FL")
        g.battle = Battle("VC", g.vg(0), [("VC", g.vg(1))])
        before = g.power(g.vg(0))
        g.battle.link = [rg]
        self.assertEqual(g.power(g.vg(0)), before + g.power(rg, battle_bonus=False))


class GaugeZone(unittest.TestCase):
    def test_crest_enters_on_ride(self):
        g = new_game()
        pl = g.p[0]
        flag = pl.circles["VC"]
        g._move(flag, "soul")                                                # as after the first ride
        pl.circles["VC"] = None
        gz = next(u for u in pl.ride_deck if g.inst[u].cid == GAUGE_ZONE)
        g._gauge_zone_enter(0, gz)
        self.assertTrue(pl.gauge_crest)
        self.assertEqual(g.inst[flag].zone, "order_zone")
        self.assertEqual(len(g.gauges(0, BF_GAUGE_KIND)), 3)                 # top 2 + the hand card on entering


def tearDownModule():
    import os
    if _OLD is None:
        os.environ.pop("VGSIM_PRIVATE", None)
    else:
        os.environ["VGSIM_PRIVATE"] = _OLD


class InstalledGame(unittest.TestCase):
    """vgsim's default mode plays what the installed game plays (user 2026-11-14: test without ever booting the game)"""
    def test_no_buddyfight_rules_without_the_engine(self):
        import os
        from vgsim import game_features as gf
        os.environ["VGSIM_PRIVATE"] = "0"
        try:
            self.assertIn("bf_gauge_zone", " ".join(gf.gaps()))
            g = new_game()
            pl = g.p[0]
            self.assertIsNone(g._call_cost(JACKKNIFE))                     # the game calls it for free
            flag = pl.circles["VC"]
            g._move(flag, "soul")
            pl.circles["VC"] = None
            self.assertFalse(pl.gauge_crest)
        finally:
            os.environ["VGSIM_PRIVATE"] = "1"


    def test_gauge_rule_drops_gauge_without_its_card(self):
        """the exe's check-timing rule (sub_1400d5df0, oracle `gaugerule`): a kind 2 gauge stays while the card that put it
        (action 314: this card) is on the field; the crest's own ownerless gauge is dropped unless the engine keeps it"""
        import os
        from vgsim import game_features as gf
        from vgsim.engine import BF_GAUGE_KIND
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_PRIVATE"], os.environ["VGSIM_ENGINE"] = "0", "177"    # before the 10.6.178 keep
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            pl = g.p[0]
            unit = pl.circles["VC"]
            a, b = pl.deck[-1], pl.deck[-2]
            g.put_gauge(a, BF_GAUGE_KIND, unit)
            g.put_gauge(b, BF_GAUGE_KIND)
            pl.gauge_crest = True                                              # the keep is not installed: dropped anyway
            g._gauge_rule()
            self.assertEqual(g.gauges(0, BF_GAUGE_KIND), [a])
            self.assertEqual(g.zone_of(b), "drop")
            g.move(unit, "drop")
            g._gauge_rule()
            self.assertEqual(g.gauges(0, BF_GAUGE_KIND), [])
        finally:
            os.environ["VGSIM_PRIVATE"] = "1"
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


    def test_gauge_keep_all_with_engine_178(self):
        """engine 10.6.178 buddyfight.c: a Buddyfight kind 2 gauge stays whatever its link (an order's gauge, its order in
        the drop; an unlinked one); a Buddy Soul (kind 6) gauge still goes with its unit"""
        import os
        from vgsim import game_features as gf
        from vgsim.engine import BF_GAUGE_KIND, BF_BSOUL_KIND
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_PRIVATE"], os.environ["VGSIM_ENGINE"] = "0", "178"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            pl = g.p[0]
            unit = pl.circles["VC"]
            x = pl.deck[-1]
            g.put_gauge(x, BF_GAUGE_KIND)
            g._gauge_rule()
            self.assertEqual(g.zone_of(x), "drop")                            # not a Buddyfighter yet: dropped
            a, b, c = pl.deck[-1], pl.deck[-2], pl.deck[-3]
            g.put_crest(next(u for u in pl.ride_deck if g.inst[u].cid == GAUGE_ZONE))
            g.put_gauge(a, BF_GAUGE_KIND, pl.deck[0])                          # linked to a card outside the field
            g.put_gauge(b, BF_GAUGE_KIND)
            g.put_gauge(c, BF_BSOUL_KIND, unit)
            g.move(unit, "drop")
            g._gauge_rule()
            self.assertEqual(sorted(g.gauges(0, BF_GAUGE_KIND)), sorted([a, b]))
            self.assertEqual(g.zone_of(c), "drop")
        finally:
            os.environ["VGSIM_PRIVATE"] = "1"
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


    def test_gauge_keep_with_engine_169(self):
        """engine 10.6.169 buddyfight.c: a kind 2 gauge linked to the Gauge Zone in the crest zone survives the rule; an
        unlinked one does not (the hook covers the linked-card test only)"""
        import os
        from vgsim import game_features as gf
        from vgsim.engine import BF_GAUGE_KIND
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_PRIVATE"], os.environ["VGSIM_ENGINE"] = "0", "169"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            pl = g.p[0]
            gz = next(u for u in pl.ride_deck if g.inst[u].cid == GAUGE_ZONE)
            g.put_crest(gz)
            a, b = pl.deck[-1], pl.deck[-2]
            g.put_gauge(a, BF_GAUGE_KIND, gz)
            g.put_gauge(b, BF_GAUGE_KIND)
            g._gauge_rule()
            self.assertEqual(g.gauges(0, BF_GAUGE_KIND), [a])
            self.assertTrue(pl.gauge_crest)
        finally:
            os.environ["VGSIM_PRIVATE"] = "1"
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


    def test_soulguard_engine_model(self):
        """engine 10.6.172: a [Soulguard] unit retired (not for a cost) stays and one Buddy Soul card (kind-6 gauge linked to
        it) is unlinked; the game's gauge rule then drops it"""
        import os
        from vgsim import game_features as gf
        from vgsim.engine import BF_BSOUL_KIND, bf_soulguard_ids
        old = os.environ.get('VGSIM_ENGINE')
        os.environ['VGSIM_PRIVATE'], os.environ['VGSIM_ENGINE'] = '0', '172'
        gf.installed_engine.cache_clear()
        try:
            sg = min(bf_soulguard_ids())
            g = new_game()
            pl = g.p[0]
            u = g._new(sg, 0)
            g._move(u, 'circle', 'FL')
            bs = pl.deck[-1]
            g.put_gauge(bs, BF_BSOUL_KIND, u)
            g.retire(u)
            self.assertEqual(g.pos_of(u), 'FL')
            g._gauge_rule()
            self.assertEqual(g.zone_of(bs), 'drop')
            g.retire(u)                                                        # no Buddy Soul left: retired
            self.assertEqual(g.zone_of(u), 'drop')
            os.environ['VGSIM_ENGINE'] = '174'
            gf.installed_engine.cache_clear()
            u2 = g._new(sg, 0)
            g._move(u2, 'circle', 'FR')
            g.put_gauge(pl.deck[-1], BF_BSOUL_KIND, u2)
            from vgsim import interp as ip_
            g._res_frame = ip_.Frame(None, 1, None, 0, 2)                      # the opponent's effect returns it to hand
            g.move(u2, 'hand')
            self.assertEqual(g.pos_of(u2), 'FR')
            g._res_frame = ip_.Frame(None, 0, None, 0, 2)                      # your own bounce works
            g.move(u2, 'hand')
            self.assertEqual(g.zone_of(u2), 'hand')
            g._res_frame = None
        finally:
            os.environ['VGSIM_PRIVATE'] = '1'
            if old is None:
                os.environ.pop('VGSIM_ENGINE', None)
            else:
                os.environ['VGSIM_ENGINE'] = old
            gf.installed_engine.cache_clear()


class FlagRows(unittest.TestCase):
    """mod 1.0.6 (2026-11-15): the game makes no abilities for the Gauge Zone token, so the <Flag> does the setup with hidden
    rows; played in installed-game mode (engine 177, no private rules) with the user's deck shape (library 40)"""
    def test_flag_makes_a_buddyfighter(self):
        import os
        from vgsim import game_features as gf
        from vgsim.players import CuriousPlayer
        if not any(a.kind == 2 and 5 in a.events for a in DB["cards"][FLAG].abilities):
            self.skipTest("mod dz_tb_buddyfight 1.0.6 rows not loaded (VGSIM_EXTRA_MODS=dz_tb_buddyfight before installing)")
        old, priv = os.environ.get("VGSIM_ENGINE"), os.environ.pop("VGSIM_PRIVATE", None)
        os.environ["VGSIM_ENGINE"] = "181"                  # (mod 1.0.8 gauge rows use action 943, engine 10.6.181)
        gf.installed_engine.cache_clear()
        try:
            main = [11012] * 3 + [11014] * 2 + [JACKKNIFE] * 3 + [11016] * 2 + [11032, 11058] + [11306] * 3 +                    [11092] * 4 + [11093] * 4 + [11038] * 2 + [11065] * 3 + [11035] * 4 + [11301] + [11087] * 3 + [11102] * 4 +                    [11014] * 5
            d = cdb.Deck(recipe=0, reg=cdb.STANDARD, name="tasuku", starter=FLAG, main=main[:50],
                         ride=[11094, 11089, 11012, GAUGE_ZONE, JACKKNIFE], ai_file=0, problems=[])
            g = Game(DB, d, d, seed=3, first=0, log=False)
            agents = [CuriousPlayer(1), CuriousPlayer(2)]
            while not g.over and g.turn < 3:
                g.apply(agents[g.decider].choose(g, g.legal_moves()))
            pl = g.p[0]
            zone = lambda cid: [g.inst[u].zone for u in g.inst if g.inst[u].cid == cid and g.inst[u].owner == 0]  # noqa: E731
            self.assertIn("order_zone", zone(JACKKNIFE), "Raise the Flag: the Buddy Monster is in the order zone")
            self.assertIn("order_zone", zone(FLAG), "rode upon: the Flag went from soul to the order zone")
            self.assertTrue(pl.gauge_crest, "the Gauge Zone is the crest")
            self.assertGreaterEqual(len(g.gauges(0, BF_GAUGE_KIND)), 2, "gauge (on the crest or the Flag) survives the rule")
            self.assertTrue(any(g.inst[u].gauge_on in pl.crests for u in g.gauges(0, BF_GAUGE_KIND)), "943: under the Gauge Zone crest")
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            if priv is not None: os.environ["VGSIM_PRIVATE"] = priv
            gf.installed_engine.cache_clear()


class AbilityPool(unittest.TestCase):
    """2026-11-15: the user's Buddyfight deck (library 40) filled the game's 512-slot ability pool and its Gauge Zone had
    no ability. Engine 10.6.177 skips empty mod rows; a Buddyfight deck must now leave the CPU's side well over 200."""
    def test_buddyfight_deck_fits_the_pool(self):
        import os
        from vgsim import abilitypool as ap
        deck = [11012] * 3 + [11014] * 2 + [11015] * 3 + [11016] * 2 + [11032, 11058] + [11306] * 3 + [11092] * 4 +                [11093] * 4 + [11038] * 2 + [11065] * 3 + [11035] * 4 + [11301] + [11087] * 3 + [11102] * 4 +                [11012, 11089, 11094, FLAG, JACKKNIFE]
        old, priv = os.environ.get("VGSIM_ENGINE"), os.environ.pop("VGSIM_PRIVATE", None)   # installed-game mode
        try:
            os.environ["VGSIM_ENGINE"] = "176"
            ap._gf.installed_engine.cache_clear()
            before = ap.slots(DB, deck, 19)
            os.environ["VGSIM_ENGINE"] = "177"
            ap._gf.installed_engine.cache_clear()
            after = ap.slots(DB, deck, 19)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            if priv is not None: os.environ["VGSIM_PRIVATE"] = priv
            ap._gf.installed_engine.cache_clear()
        self.assertGreater(before - after, 30)          # (fewer empty rows since mod 1.0.7 imports more: was > 50)
        self.assertLess(after, ap.POOL - 280)


class ThunderMineFromBuddySoul(unittest.TestCase):
    """mod 1.0.7: DZ-TB01/018 Yamigedo "gets all of the Thunder Mine abilities of this unit's Buddy Soul" = a copy of each
    Thunder Mine row with one more condition: that card is in this unit's Buddy Soul (zone low 0xE8)"""
    def test_copy_needs_the_card_in_its_buddy_soul(self):
        from vgsim import interp as ip
        rows = [ab for ab in DB["cards"][11028].abilities if ab.kind == 2 and 931 in ab.events]
        if not rows:
            self.skipTest("mod dz_tb_buddyfight 1.0.7 rows not loaded (VGSIM_EXTRA_MODS=dz_tb_buddyfight before installing)")
        cond = next(c for c in rows[0].st[0]["conditions"] if c.get("filter_value") == 11043)      # DZ-TB01/033
        g = new_game()
        host = g._new(11028, 0)
        g.p[0].deck.insert(0, host)
        g.inst[host].zone = "deck"
        g.move(host, "circle", "FL")
        self.assertFalse(ip.condition(g, None, cond, owner=0, holder=host))
        soul = g._new(11043, 0)
        g.p[0].deck.insert(0, soul)
        g.inst[soul].zone = "deck"
        g.put_gauge(soul, 6, host)
        self.assertTrue(ip.condition(g, None, cond, owner=0, holder=host))


class NextOrderGaugeCut(unittest.TestCase):
    """engine 10.6.180 action 933 (DZ-TB01/099 Zagan): the next order you play this turn costs one gauge less; the first
    gauge entry of the play row only, used up when that play pays it"""
    @covers(("action", 933))
    def test_cut_and_use_up(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "180"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            order = g._new(11050, 0)                            # DZ-TB01/040 Art of Explosive Hades Fall: "pay a gauge"
            ab = next(a for a in DB["cards"][11050].abilities if a.kind == 4)
            f = ip.Frame(ab, 0, order, 11050, "order", {"flags": 0})
            e = next(c for c in ab.st[0]["costs"] if ip.cost_parts(c)[0] == 12)
            self.assertEqual(ip.cost_cands(g, f, e)[1], 1)
            ip.effect(g, f, {"action": 933, "target": 0x260001, "amount": 0})
            self.assertEqual(ip.cost_cands(g, f, e)[1], 0)
            self.assertEqual(ip.cost_cands(g, ip.Frame(ab, 1, order, 11050, "order", {"flags": 0}), e)[1], 1)   # per player
            ip.pay_entry(g, f, e, [])
            self.assertEqual(ip.cost_cands(g, f, e)[1], 1)      # used up
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class DiscardToStay(unittest.TestCase):
    """engine 10.6.180 id set 31 (DZ-TB01/013 Tsukikage, 030 Asmodai): in the opponent's turn the unit stays on its RC and
    event 934 queues its hidden AUTO (discard a card from hand); in its own turn or with an empty hand it is retired"""
    def _retire(self, tp, hand):
        g = new_game()
        u = g._new(11023, 0)
        g.p[0].deck.insert(0, u)
        g.inst[u].zone = "deck"
        g.move(u, "circle", "FL")
        del g.p[0].hand[hand:]
        g.tp = tp
        g.retire(u)
        return g, u

    def test_stays_only_in_the_opponents_turn_with_a_hand(self):
        import os
        from vgsim import game_features as gf
        if not any(934 in ab.events for ab in DB["cards"][11023].abilities):
            self.skipTest("mod dz_tb_buddyfight rows with event 934 not loaded")
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "180"
        gf.installed_engine.cache_clear()
        try:
            g, u = self._retire(1, 3)
            self.assertEqual(g.pos_of(u), "FL")
            self.assertTrue(any(s["holder"] == u and 934 in s["ab"].events for s in g.standby))
            g, u = self._retire(0, 3)
            self.assertIsNone(g.pos_of(u))                  # its own turn
            g, u = self._retire(1, 0)
            self.assertIsNone(g.pos_of(u))                  # no card in hand
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class BuddySoulAttackEvent(unittest.TestCase):
    """buddyfight.c 10.6.170 event 920 goes to every card linked to the attacker, its Buddy Soul (kind-6 gauges) too: mod
    1.0.8 DZ-TB03/086 #1 "when an <Armorknight> with this card in its Buddy Soul attacks" (gauge zone, circle 17)"""
    def test_buddy_soul_card_hears_its_holder_attack(self):
        if not any(920 in ab.events and 17 in ab.circles for ab in DB["cards"][11236].abilities):
            self.skipTest("mod dz_tb_buddyfight 1.0.8 rows not loaded")
        g = new_game()
        unit = g._new(11152, 0)                             # DZ-TB03/002, an <Armorknight>
        g.p[0].deck.insert(0, unit)
        g.inst[unit].zone = "deck"
        g.move(unit, "circle", "FL")
        soul = g._new(11236, 0)                             # DZ-TB03/086
        g.p[0].deck.insert(0, soul)
        g.inst[soul].zone = "deck"
        g.put_gauge(soul, BF_BSOUL_KIND, unit)
        g.tp, g.phase = 0, "battle"
        self.assertTrue(g.effect_attack(unit))
        self.assertTrue(any(s["holder"] == soul and 920 in s["ab"].events for s in g.standby))


class BuddySoulToDrop(unittest.TestCase):
    """engine 10.6.181 action 935 (the Super's 671; DZ-TB03/057 all, 042 one): N (0 = all) of the target's Buddy Soul cards
    are unlinked, the gauge rule drops them"""
    @covers(("action", 935))
    def test_all_and_one(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            for amount, left in ((0, 0), (1, 1)):
                g = new_game()
                unit = next(x for x in g.p[0].deck if g.card(x).is_unit)
                g.move(unit, "circle", "FL")
                for _ in range(2):
                    g.put_gauge(g.p[0].deck[0], BF_BSOUL_KIND, unit)
                ab = next(a for a in DB["cards"][11236].abilities if a.kind == 2)
                f = ip.Frame(ab, 0, unit, g.inst[unit].cid, "auto", {"flags": 0})
                f.sel = [[unit]]
                ip.effect(g, f, {"action": 935, "target": 0x1b0000, "amount": amount})
                self.assertEqual(len([x for x in g.p[0].gauge if g.inst[x].gauge_on == unit]), left)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class DropBindToStay(unittest.TestCase):
    """engine 10.6.181 id sets 32 / 33 (DZ-TB03/043 Terumi in the drop): a <Disaster> rear-guard that would be retired stays
    and event 936 queues 043's hidden AUTO (bind this card from the drop); without 043 in the drop it is retired"""
    def test_stays_while_terumi_is_in_the_drop(self):
        import os
        from vgsim import game_features as gf
        if not any(936 in ab.events and 9 in ab.circles for ab in DB["cards"][11193].abilities):
            self.skipTest("mod dz_tb_buddyfight rows with event 936 not loaded")
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            for in_drop in (True, False):
                g = new_game()
                unit = g._new(11166, 0)                      # DZ-TB03/016 (race <Disaster>)
                g.p[0].deck.insert(0, unit)
                g.inst[unit].zone = "deck"
                g.move(unit, "circle", "FL")
                terumi = g._new(11193, 0)
                g.p[0].deck.insert(0, terumi)
                g.inst[terumi].zone = "deck"
                if in_drop:
                    g.move(terumi, "drop")
                g.retire(unit)
                self.assertEqual(g.pos_of(unit) == "FL", in_drop)
                if in_drop:
                    self.assertTrue(any(s["holder"] == terumi and 936 in s["ab"].events for s in g.standby))
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class ThreeBuddySoulToStay(unittest.TestCase):
    """engine 10.6.181 id set 34 (DZ-TB03/010 Gremlin on the back center RC): with 3+ Buddy Soul cards it stays and three go;
    with two it is retired"""
    def test_needs_three(self):
        import os
        from vgsim import game_features as gf
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            for souls, stays in ((3, True), (2, False)):
                g = new_game()
                u = g._new(11160, 0)
                g.p[0].deck.insert(0, u)
                g.inst[u].zone = "deck"
                g.move(u, "circle", "BC")
                for _ in range(souls):
                    g.put_gauge(g.p[0].deck[0], BF_BSOUL_KIND, u)
                g.retire(u)
                self.assertEqual(g.pos_of(u) == "BC", stays)
                if stays:
                    self.assertEqual(len([x for x in g.p[0].gauge if g.inst[x].gauge_on == u]), 0)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class AbilityDamageCut(unittest.TestCase):
    """engine 10.6.181 action 938 (DZ-TB03/100): until the end of the opponent's next turn, action 26 damage to your vanguard
    is one less (1 -> none, 2 -> 1); afterwards the full amount"""
    @covers(("action", 938))
    def test_cut(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            ab = DB["cards"][11250].abilities[0]                                     # DZ-TB03/100 (any row: the frame)
            mine = ip.Frame(ab, 0, None, 11250, "order", {"flags": 0})
            ip.effect(g, mine, {"action": 938, "target": 0x260001})
            theirs = ip.Frame(ab, 1, None, 11250, "auto", {"flags": 0})
            theirs.sel = [[g.vg(0)]]
            for amount, got in ((1, 0), (2, 1)):
                before = g.p[0].vanguard_damage
                ip.effect(g, theirs, {"action": 26, "target": 0x1b0000, "amount": amount})
                self.assertEqual(g.p[0].vanguard_damage - before, got)
            g.turn += 2
            before = g.p[0].vanguard_damage
            ip.effect(g, theirs, {"action": 26, "target": 0x1b0000, "amount": 1})
            self.assertEqual(g.p[0].vanguard_damage - before, 1)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class PowerPerDifferentName(unittest.TestCase):
    """engine 10.6.181 action 939 (DZ-TB03/077): +amount per different card of id set 35 (<Disaster>, not <Buddyfighter>) on
    your rear-guards and in your drop; a second copy of one card counts once"""
    @covers(("action", 939))
    def test_counts_different_cards(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            def put(cid, where, pos=None):
                u = g._new(cid, 0)
                g.p[0].deck.insert(0, u)
                g.inst[u].zone = "deck"
                g.move(u, where, pos) if pos else g.move(u, where)
                return u
            put(11166, "circle", "FL")
            put(11167, "drop")
            put(11167, "drop")                              # the same card again
            vg = g.vg(0)
            base = g.power(vg, battle_bonus=False)
            f = ip.Frame(DB["cards"][11166].abilities[0], 0, vg, 11166, "auto", {"flags": 0})
            f.sel = [[vg]]
            ip.effect(g, f, {"action": 939, "target": 0x1b0000, "amount": 1000, "replace_value": 35, "duration": 2})
            self.assertEqual(g.power(vg, battle_bonus=False) - base, 2000)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class BuddySoulBecomesZero(unittest.TestCase):
    """engine 10.6.181 event 940 (DZ-TB03/108 in the order zone): when its last Buddy Soul card leaves, the next event makes
    its "draw a card" AUTO trigger"""
    def test_zero_fires_940(self):
        import os
        from vgsim import game_features as gf
        if not any(940 in ab.events for ab in DB["cards"][11258].abilities):
            self.skipTest("mod dz_tb_buddyfight rows with event 940 not loaded")
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            o = g._new(11258, 0)
            g.p[0].deck.insert(0, o)
            g.inst[o].zone = "deck"
            g.move(o, "order_zone")
            s1 = g.p[0].deck[0]
            g.put_gauge(s1, BF_BSOUL_KIND, o)
            g.fire(1, None)                                 # any event: the scan notes one card
            g.inst[s1].gauge_on = None                      # it leaves the Buddy Soul
            g.fire(1, None)
            self.assertTrue(any(s["holder"] == o and 940 in s["ab"].events for s in g.standby))
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class RetireSameGrade(unittest.TestCase):
    """engine 10.6.181 actions 941 / 942 (DZ-TB01/040): the noted grade of the discarded Buddy Soul card retires a placed unit
    of that grade only"""
    @covers(("action", 941), ("action", 942))
    def test_same_grade_only(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            for same in (True, False):
                g = new_game()
                opp = next(u for u in g.p[1].deck if g.card(u).is_unit)
                g.move(opp, "circle", "FL")
                gr = g.grade(opp)
                cid = next(c for c in (11014, 11016, JACKKNIFE, FLAG, 11050) if (DB["cards"][c].grade == gr) == same)
                noted = g._new(cid, 0)
                g.p[0].deck.insert(0, noted)
                g.inst[noted].zone = "deck"
                f = ip.Frame(DB["cards"][11050].abilities[0], 0, None, 11050, "auto", {"flags": 0})
                f.sel = [[noted]]
                ip.effect(g, f, {"action": 941, "target": 0x1b0000})
                f.sel = [[opp]]
                ip.effect(g, f, {"action": 942, "target": 0x1b0000})
                self.assertEqual(g.pos_of(opp) is None, same)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class CallCostGrade(unittest.TestCase):
    """user 2026-11-16 (installed 1.0.8): the Call Cost ACT's superior call let a grade 2 be called over a grade 1 vanguard.
    The hidden ACT now needs "this card's grade <= your vanguard's grade" (zone 0x23001B, grade_compare 2); Azi Dahaka (G4)
    OR "DZ-TB01/017 Kyoya Gaen is your vanguard" (Dragon Throne)"""
    def _ok(self, card, vg_cid):
        from vgsim import interp as ip, force
        g = new_game()
        v = g._new(vg_cid, 0)
        g.p[0].deck.insert(0, v)
        g.inst[v].zone = "deck"
        force._set_vg(g, 0, v)
        h = g._new(card, 0)
        g.p[0].hand.append(h)
        g.inst[h].zone = "hand"
        ab = next(a for a in DB["cards"][card].abilities if a.kind == 3 and 6 in a.circles)
        f = ip.Frame(ab, 0, h, card, "act", {"flags": 0})
        return ip.conditions_ok(g, f, ab.st[0]["conditions"], owner=0, holder=h)

    def test_grade_rule(self):
        if not any(c.get("zone", 0) == 0x23001B for a in DB["cards"][JACKKNIFE].abilities for st in a.st for c in st["conditions"]):
            self.skipTest("mod dz_tb_buddyfight rows with the Call Cost grade condition not loaded")
        g1 = next(c.id for c in DB["cards"].values() if 11011 <= c.id <= 11300 and c.grade == 1 and c.is_unit)
        g3 = next(c.id for c in DB["cards"].values() if 11011 <= c.id <= 11300 and c.grade == 3 and c.is_unit)
        jk = DB["cards"][JACKKNIFE].grade
        self.assertEqual(self._ok(JACKKNIFE, g1), jk <= 1)
        self.assertTrue(self._ok(JACKKNIFE, g3))
        self.assertFalse(self._ok(11026, g3))                   # DZ-TB01/016 Azi Dahaka (G4) over a G3
        self.assertTrue(self._ok(11026, 11027))                 # with 017 Kyoya Gaen on VC


class JackknifeOnTop(unittest.TestCase):
    """user 2026-11-16 (installed 1.0.8): DZ-TB01/005 Jackknife Dragon's ACT called the Jackknife to another circle; "call it
    on top of this unit" = select place 8 (the RC this unit is on, retail DZ-BT09/033), then this card into its Buddy Soul"""
    def test_called_on_its_circle(self):
        from vgsim import interp as ip
        ab = DB["cards"][JACKKNIFE].abilities[1]
        if ab.st[1]["selects"][0].get("place") != 8:
            self.skipTest("mod dz_tb_buddyfight with the place-8 fix not loaded")
        g = new_game()
        jk = next(u for u in g.p[0].deck if g.inst[u].cid == JACKKNIFE)
        g.move(jk, "circle", "FR")
        f = ip.Frame(ab, 0, jk, JACKKNIFE, "act", {"flags": 0})
        self.assertEqual(ip.free_circles(g, 0, ab.st[1]["selects"][0], f), ["FR"])


class TriggerOrderPower(unittest.TestCase):
    """user 2026-11-17: a checked Buddyfight trigger order (normal order + trigger icon) gave its effect but no power: the
    master row's trigger power (+0x44) was 0; now 10000, and a normal order with a trigger icon checks as a trigger"""
    def test_trigger_order(self):
        c = next(v for v in DB["cards"].values() if v.code == "DZ-TB01/094")      # Dragon Barrier, front trigger order
        self.assertTrue(c.is_order)
        self.assertEqual((c.trigger_kind, c.trigger_power), (c.trigger, 10000))


class GaugeOnTheCrest(unittest.TestCase):
    """engine 10.6.181 action 943 (user 2026-11-16: the gauge under the Gauge Zone crest, not the Flag): the gauge card links to
    your Gauge Zone crest; without one, to this card (as the game's 314)"""
    @covers(("action", 943))
    def test_links_to_the_crest(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "181"
        gf.installed_engine.cache_clear()
        try:
            for with_crest in (True, False):
                g = new_game()
                flag = next(u for u in list(g.p[0].deck) + list(g.p[0].ride_deck) + list(g.p[0].hand)
                            if g.inst[u].cid == FLAG) if any(g.inst[u].cid == FLAG for u in g.p[0].deck + g.p[0].hand) else g.vg(0)
                crest = None
                if with_crest:
                    crest = next((u for u in g.inst if g.inst[u].owner == 0 and g.inst[u].cid == GAUGE_ZONE), None)
                    if crest is None:
                        crest = g._new(GAUGE_ZONE, 0)
                        g.p[0].removed.append(crest)
                        g.inst[crest].zone = "removed"
                    if crest not in g.p[0].crests:
                        g.put_crest(crest)
                card = g.p[0].hand[0]
                f = ip.Frame(DB["cards"][FLAG].abilities[0], 0, flag, FLAG, "auto", {"flags": 0})
                f.sel = [[card]]
                ip.effect(g, f, {"action": 943, "target": 0x1b0000})
                self.assertEqual(g.inst[card].zone, "gauge")
                self.assertEqual(g.inst[card].gauge_on, crest if with_crest else flag)
        finally:
            if old is None: os.environ.pop("VGSIM_ENGINE", None)
            else: os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class CollabNation(unittest.TestCase):
    def test_buddyfight_is_a_selectable_nation(self):
        nations = cdb.nations_with_cards(DB)
        self.assertEqual(nations[:6], [1, 2, 3, 4, 5, 6])                  # the retail page's six
        self.assertIn(19, nations)                                          # + Buddyfight once the test mod is loaded
        self.assertTrue(all(DB["cards"][c].nation == 19 for c in (JACKKNIFE, BUDDY)))
        self.assertEqual(DB["cards"][GAUGE_ZONE].nation, 0)                 # nationless, as in the Super mod

    def test_page_rows_ready(self):
        """The engine's cn_nation_ready for Buddyfight (collabnat.c) on the installed tables: common.mbb rows from the shared
        text fixes (every copy that serves the file), the engine's showcase cards and the shared icon sheet (nation_icons.py)."""
        import struct
        import sys
        import tempfile
        sys.path.insert(0, str(cdb.GAME / "Modding Stuff" / "tools" / "donor_modtool"))
        import modtool
        import tbb
        res = cdb.GAME / "mods" / "shared" / "resources"      # the flag sheet is shared (a card mod's resources/ are not served)
        races = {r for c in DB["cards"].values() if 11011 <= c.id <= 11316 for r in c.races if r}
        for mod in ("shared", "fighters", "dd2_rp_fighters", "ex_fighters"):
            for pre in ("", "language/en/", "language/zhch/", "language/zhtw/"):
                common = tbb.Tbb((cdb.GAME / "mods" / mod / "resources" / (pre + "table/common/common.mbb")).read_bytes())
                where = f"{mod} {pre}common.mbb"
                self.assertTrue(common.sections[4].get(19), where + ": name (table 0x8E section 4)")
                self.assertTrue(common.sections[5].get(19), where + ": description (table 0x8E section 5)")
                self.assertTrue(all(common.sections[4].get(k) is not None for k in range(22)), where + ": a NULL nation row")
                self.assertTrue(all(common.sections[4].get(k) and common.sections[5].get(k) for k in (7, 8, 9, 10, *range(16, 22))),
                                where + ": a collab nation (collabnat.c g_cn_ext) without name / description")
                self.assertTrue(all(common.sections[9].get(k) for k in range(99, 241)), where + ": race names 99-240")
                self.assertTrue(all(common.sections[9].get(r) for r in races), where + ": a Buddyfight race without a name")
        # the showcase block comes from the engine (collabnat.c g_cn_ext: 11011 / 11012 / 11019 / 11022, all nation 19)
        self.assertTrue(all(DB["cards"][c].nation == 19 for c in (11011, 11012, 11019, 11022)))
        modtool.set_home(tempfile.mkdtemp(), str(cdb.GAME))
        arc = modtool.Archive(modtool.APP_DIR)
        dm = tbb.Tbb(arc.read(arc.by_path("table/menu/deck_menu/deck_menu.tbb")))
        self.assertGreater(len(dm.sections[2].rows), 19)                        # table 0x8A section 0x10 row 19 (retail)
        import atlas              # flag + emblems per collab nation (collabnat.c g_cn_ext): 19 = 199-202, then 7 ... 21
        icon = res / "ui" / "common" / "icon"
        gtx, tpc = atlas.Gtsf((icon / "icon.gtx").read_bytes()), atlas.Nbf((icon / "icon.tpc").read_bytes())
        pages = {p[0] for p in tpc.pages}
        self.assertEqual(gtx.nsprites, 239)
        for k, n in enumerate((19, 7, 8, 9, 10, 16, 17, 18, 20, 21)):
            for v in range(4):
                page = f"flag{n:02d}_mod_8888" if v == 0 else f"nation{n:02d}_4444"
                (at,) = gtx.sprite_parts(199 + 4 * k + v)
                self.assertEqual(gtx.pages[gtx.part(at)[0]][0], page)
                self.assertIn(page + ".dds", pages)


class Filters922And923(unittest.TestCase):
    """buddyfight.c 10.6.178: 922 = Buddy Soul count (kind-6 gauges on the unit) <cmp> N (value N | cmp << 8: 1 ==, 2 <=,
    4 >=); 923 = the unit's zone number is a bit of the mask (8 = front left)"""
    def test_count_and_circle(self):
        import os
        from vgsim import game_features as gf, interp as ip
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "178"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            pl = g.p[0]
            u = next(x for x in pl.deck if g.card(x).is_unit)
            g.move(u, "circle", "FL")
            g.put_gauge(pl.deck[-1], 6, u)
            g.put_gauge(pl.deck[-1], 2, u)
            self.assertTrue(ip.filter_ok(g, u, 922, 1 | 0x100))
            self.assertTrue(ip.filter_ok(g, u, 922, 1 | 0x400))
            self.assertFalse(ip.filter_ok(g, u, 922, 2 | 0x400))
            self.assertTrue(ip.filter_ok(g, u, 923, 0x18))
            self.assertFalse(ip.filter_ok(g, u, 923, 0x10))
        finally:
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class BuddySoulGrants(unittest.TestCase):
    """mod 1.0.7 hand rows + engine 10.6.178: a Buddy Soul card's gauge-zone CONT (circle 17) reaches the unit it is in
    (DZ-TB01/062 +5000 / +5000 vs a G3+ vanguard); DZ-TB01/078 in a unit's Buddy Soul gives it [Soulguard] (id set 30)"""
    def test_grants(self):
        import os
        from vgsim import game_features as gf
        if not any(ab.kind == 1 and 17 in ab.circles for ab in DB["cards"][11072].abilities):
            self.skipTest("mod dz_tb_buddyfight 1.0.7 rows not loaded (VGSIM_EXTRA_MODS=dz_tb_buddyfight before installing)")
        old = os.environ.get("VGSIM_ENGINE")
        os.environ["VGSIM_ENGINE"] = "178"
        gf.installed_engine.cache_clear()
        try:
            g = new_game()
            pl = g.p[0]
            unit = next(x for x in pl.deck if g.card(x).is_unit and g.card(x).grade == 2)
            g.move(unit, "circle", "FL")
            g._cc = None
            base = g.power(unit, battle_bonus=False)
            soul = g._new(11072, 0)                         # DZ-TB01/062 Nanomachine Ninja, Tsukikage "SD"
            pl.deck.insert(0, soul)
            g.inst[soul].zone = "deck"
            g.put_gauge(soul, 6, unit)
            g._cc = None
            self.assertEqual(g.power(unit, battle_bonus=False), base)      # the opponent's vanguard is the G0 Flag
            from vgsim import force
            g3 = g._new(11012, 1)                               # DZ-TB01/002 Tasuku (G3) as the opponent's vanguard
            g.p[1].deck.insert(0, g3)
            g.inst[g3].zone = "deck"
            force._set_vg(g, 1, g3)
            g._cc = None
            self.assertEqual(g.power(unit, battle_bonus=False), base + 5000)
            self.assertFalse(g.has_soulguard(unit) and g.inst[unit].cid not in __import__("vgsim.engine", fromlist=["x"]).bf_soulguard_ids())
            gift = g._new(11088, 0)                          # DZ-TB01/078 Ultimate Buddy!
            pl.deck.insert(0, gift)
            g.inst[gift].zone = "deck"
            g.put_gauge(gift, 6, unit)
            self.assertTrue(g.has_soulguard(unit))
        finally:
            if old is None:
                os.environ.pop("VGSIM_ENGINE", None)
            else:
                os.environ["VGSIM_ENGINE"] = old
            gf.installed_engine.cache_clear()


class OneInOrderZone(unittest.TestCase):
    """mod 1.0.7 hidden row (import_super.one_in_order_zone_row): DZ-TB01/027 cannot be played while your order zone has one;
    vgsim Game._cannot_play evaluates a conditional CannotPlay CONT in hand (2026-11-15)"""
    def test_second_copy_cannot_be_played(self):
        cid = 11037                                             # DZ-TB01/027 Hundred Demons Formation, Thunder Mine Stance
        if not any(ab.kind == 1 and ab.st and ab.st[0]["conditions"] for ab in DB["cards"][cid].abilities):
            self.skipTest("mod dz_tb_buddyfight 1.0.7 rows not loaded (VGSIM_EXTRA_MODS=dz_tb_buddyfight before installing)")
        g = new_game()
        a, b = g._new(cid, 0), g._new(cid, 0)
        for u in (a, b):
            g.p[0].deck.insert(0, u)
            g.inst[u].zone = "deck"
        g.move(a, "hand")
        self.assertFalse(g._cannot_play(a))
        g.move(b, "order_zone")
        g._cc = None
        self.assertTrue(g._cannot_play(a))


if __name__ == "__main__":
    unittest.main()
