"""User bugs 1-12 of 2026-12-01 (in game on I: 1.8.38-T, handoff-reset-20261201.md), one test each, on the cards AS INSTALLED in
the author's game (VGSIM_POOL=author reads I:\\Dear Days 2 Author's archive; the engine pieces come from its dinput8.dll).
Every test asserts the RESULT the card text promises (a card moved / bound / retired, power or shield, the picker offered only
the right cards, the CC1-or-SC1 choice came), never "the ability fired". Red = the game's bug is mirrored in vgsim.

    cd "Modding Stuff/tools"
    $env:VGSIM_POOL="author"; $env:VGSIM_G_TEST="1"; python -E -X utf8 -W ignore -m unittest vgsim.tests.test_user_bugs_20261201
    (bug 2 green check: + $env:VGSIM_ENGINE_DLL="..\\output\\engines\\g_gaps9_events\\dinput8.dll", the g-gaps-9 owner-key fix)
"""
import unittest

from vgsim import carddb as cdb
from vgsim.engine import Game
from vgsim.players import GreedyPlayer
from vgsim.tests.test_rules import take

DB = None
GRIFFIN, CHRONOJET_Z, GEARNEXT, PULSAR, RESEPH, SPARKING = 23016, 26414, 24759, 24771, 22015, 24758
MAGELLANIC, ABD_SALAM, JANNAT, ZIEGENBURG, TAITEN, ASCEND, TARA, VBUSTER, KOUEN = (
    26222, 25533, 31544, 25506, 23005, 25836, 25818, 24756, 25507)


def setUpModule():
    global DB
    if cdb.POOL != "author":
        raise unittest.SkipTest("run with VGSIM_POOL=author (the cards as installed on I:)")
    DB = cdb.load_db()


def cards(pred):
    return sorted((c for c in DB["cards"].values() if pred(c)), key=lambda c: c.id)


def fresh(tp=0, turn=6):
    rec = sorted(DB["recipes"][cdb.VINTAGE])[0]
    deck = cdb.load_deck(rec, cdb.VINTAGE, DB)
    g = Game(DB, deck, deck, seed=11, first=0)
    g.apply(("mulligan", ()))
    g.apply(("mulligan", ()))
    g.turn, g.tp, g.pending, g.battle, g.trig = turn, tp, None, None, None
    g._cc = None
    g.standby.clear()
    g.frames.clear()
    g.phase = "main"
    for i in (0, 1):                                   # a clean board: nothing but what each test puts there
        for pos, u in list(g.p[i].circles.items()):
            if u is not None and pos != "VC":
                g.move(u, "deck_bottom")
        for u in list(g.p[i].hand):
            g.move(u, "deck_bottom")
    return g


def set_vg(g, i, cid):
    u = take(g, i, cid)
    old = g.vg(i)
    g.move(u, "circle", "VC")
    if old is not None and old != u:
        g.move(old, "soul")
    return u


def gzone(g, i, cid, face_down=True):
    u = take(g, i, cid)
    g.move(u, "gzone")
    g.inst[u].face_down = face_down
    return u


def stride_over(g, i, heart_cid, g_cid):
    """heart_cid on VC, g_cid strided on it (the engine's own Stride placement, no cost)"""
    set_vg(g, i, heart_cid)
    gu = gzone(g, i, g_cid)
    g.stride(i, gu)
    g.standby.clear()                                  # board setup only: no "when your G unit Strides" AUTOs
    return gu


def damage(g, i, n, face_down=False):
    for _ in range(n):
        u = g.p[i].deck[0]
        g.move(u, "damage")
        g.inst[u].face_down = face_down


def soul(g, i, n):
    for _ in range(n):
        g.move(g.p[i].deck[0], "soul")


def a_card(pred):
    return cards(pred)[0].id


def heal_cid():
    return a_card(lambda c: c.reg == cdb.VINTAGE and c.trigger_kind == cdb.TR_HEAL and c.id not in (MAGELLANIC, TARA))


def drive(g, pick=None, stop=None, n=300):
    """play on with greedy players; pick(g, kind, moves) may answer first. Returns every ability prompt seen:
    [(card id, ability index, kind, moves)]"""
    agents = [GreedyPlayer(1), GreedyPlayer(2)]
    seen = []
    if g.pending is None:
        g._run()
    for _ in range(n):
        if g.over or not g.pending or (stop and stop(g)):
            break
        kind, ctx = g.pending[1], g.pending[2]
        moves = g.legal_moves()
        fr = ctx.get("frame") if isinstance(ctx, dict) else None
        if fr is not None:
            seen.append((fr.cid, fr.ab.index, kind, list(moves)))
        m = pick(g, kind, moves) if pick else None
        g.apply(m if m is not None else agents[g.decider].choose(g, moves))
    return seen


def yes_to(*cids):
    """answer yes / pay for these cards' abilities; leave the rest to greedy"""
    def p(g, kind, moves):
        fr = g.pending[2].get("frame") if isinstance(g.pending[2], dict) else None
        if fr is not None and fr.cid in cids and kind == "ab_use" and ("yes",) in moves:
            return ("yes",)
        return None
    return p


def draws_by(g, cid):
    """count the cards drawn while an ability of card `cid` resolves (drive checks put cards into the hand too)"""
    box = [0]
    real = g.draw

    def spy(i, n=1):
        k = real(i, n)
        if g.frames and g.frames[-1].cid == cid:
            box[0] += k
        return k
    g.draw = spy
    return box


def log(g, n=80):
    return "\n".join(map(str, g.log_lines[-n:]))


def attack(g, i, apos="VC", tpos="VC"):
    g.tp, g.phase = i, "battle"
    g.inst[g.p[i].circles[apos]].rested = False
    g._do_attack(i, ("attack", apos, tpos, False), None)


class UserBugs(unittest.TestCase):
    def test_bug01_denial_griffin_retires_only_an_attacking_rear_guard(self):
        """G-BT07/016 #1: 'choose one of your opponent's attacking REAR-GUARDS, retire it'. Game: the attacking VANGUARD could
        be chosen (ride loop). The picker must never offer the vanguard."""
        g = fresh(tp=1)
        set_vg(g, 0, KOUEN)
        opp = set_vg(g, 1, KOUEN)
        gzone(g, 0, GRIFFIN)
        take_h = take(g, 0, heal_cid())
        g.move(take_h, "hand")
        damage(g, 0, 3)
        attack(g, 1)                                     # the opponent's vanguard attacks yours: guard step, G guard offer
        seen = drive(g, yes_to(GRIFFIN), stop=lambda g_: g_.battle is None)
        self.assertTrue(any(g.inst[u].cid == GRIFFIN and g.inst[u].zone in ("gc", "gzone") and not g.inst[u].face_down
                            for u in g.inst), "Griffin was not called\n" + log(g))
        offered = [m[1] for cid, idx, kind, moves in seen if cid == GRIFFIN and idx == 1 and kind == "ab_select"
                   for m in moves if m[0] == "pick"]
        self.assertNotIn(opp, offered, "Griffin #1 offered the attacking VANGUARD\n" + log(g))
        self.assertEqual(g.zone_of(opp), "circle", "the attacking vanguard was retired\n" + log(g))

    def test_bug02_chronojet_dragon_z_binds_a_drop_zodiac_for_the_stride(self):
        """G-BT14/014 #0 (P2): pay 'bind a grade 3 Zodiac Time Beast from your drop' for the Stride. Game (vt99): the bind never
        went through. Green with the g-gaps-9 owner-key fix (VGSIM_ENGINE_DLL = output/engines/g_gaps9_events)."""
        g = fresh()
        set_vg(g, 0, CHRONOJET_Z)
        damage(g, 0, 3)
        gu = gzone(g, 0, VBUSTER)                       # Heartblaze layout -> plain discard (no Heartblaze), then the P2 offer
        # <Zodiac Time Beast>, read from G-TD06/014 Chrono Dran (21174: race 12 Gear Dragon + race2 Zodiac): 127 in sets/ since the
        # card fixer's race fix (2026-12-02; 34 = Pastel＊Palettes in game), 129 in the 1.8.42 add-on (his 127 = Aichi Icon)
        ztb = next((r for r in g.db[21174].races if r != 12), 34) if 21174 in g.db else 34
        zt = to_drop = take(g, 0, a_card(lambda c: c.grade == 3 and ztb in c.races and c.is_unit and c.type != cdb.T_G))
        g.move(to_drop, "drop")
        g._do_stride(0, ("stride", gu), None)

        def pick(g_, kind, moves):
            if kind == "ab_option":
                return next((m for m in moves if m == ("option", 1)), None)
            if kind in ("ab_select", "ab_cost"):
                return next((m for m in moves if zt in (m[1] if isinstance(m[1], (tuple, list)) else (m[1],))), None)
            return None
        drive(g, pick, stop=lambda g_: not g_.frames and not g_.standby)
        self.assertEqual(g.vg(0), gu, "no Stride\n" + log(g))
        self.assertEqual(g.zone_of(zt), "bind", "the Zodiac Time Beast was not bound from the drop\n" + log(g))

    def test_bug03_gearnext_g_zone_cost_offers_only_same_name(self):
        """G-BT12/009 #1 ACT: [SB1 & a face-down card with the SAME NAME as this unit from the G zone, face up]. Game: the
        picker lists every face-down G zone card."""
        g = fresh()
        gn = stride_over(g, 0, CHRONOJET_Z, GEARNEXT)
        twin = gzone(g, 0, GEARNEXT)
        others = [gzone(g, 0, VBUSTER), gzone(g, 0, TAITEN)]
        gzone(g, 0, ZIEGENBURG, face_down=False)
        gzone(g, 0, ASCEND, face_down=False)
        soul(g, 0, 3)
        g.pending = (0, "main", None)
        act = ("act", gn, GEARNEXT, 1)
        self.assertIn(act, g.legal_moves(), log(g))
        g.apply(act)
        seen = drive(g, stop=lambda g_: not g_.frames)
        offered = {u for cid, idx, kind, moves in seen if cid == GEARNEXT and idx == 1 and kind == "ab_cost"
                   for m in moves for u in (m[1] if isinstance(m[1], (tuple, list)) else (m[1],)) if u in g.inst
                   and g.inst[u].zone == "gzone"}
        self.assertFalse(offered & set(others), f"the G zone picker offered other names: {offered}\n" + log(g))
        self.assertFalse(g.inst[twin].face_down, "the same-name card was not turned face up\n" + log(g))

    def test_bug04_pulsar_with_a_chronojet_vanguard(self):
        """G-BT12/021 #0 (RC, GB1): 'if you have a vanguard with "Chronojet" in its card name' -> +2000 and the granted AUTO.
        Game: never. Vanguard = a G unit strided on Chronojet Dragon Z (the G unit has its heart's name), one face-up G card."""
        g = fresh()
        stride_over(g, 0, CHRONOJET_Z, GEARNEXT)
        gzone(g, 0, VBUSTER, face_down=False)
        p = take(g, 0, PULSAR)
        g.move(p, "circle", "FL")
        g._cc = None
        base = DB["cards"][PULSAR].power
        self.assertEqual(g.power(p), base + 2000, "Pulsar did not get +2000\n" + log(g))
        # the granted AUTO by its trigger (a granted row is kind 0 in retail too, DZ-BT05/003 #2): "when this unit attacks a
        # vanguard" = event 12, held by Pulsar while the CONT is on
        autos = [a for a, _giver in g.abilities_of(p) if any(ev & 0xFFFF == 12 for ev in a.events)]
        self.assertTrue(autos, "Pulsar did not get its AUTO (when it attacks a vanguard)")

    def _attack_soul_draw(self, vg_heart, vg_g, unit):
        g = fresh()
        stride_over(g, 0, vg_heart, vg_g)
        u = take(g, 0, unit)
        g.move(u, "circle", "BC")
        v = g.vg(0)
        p0 = g.power(v)
        drawn = draws_by(g, unit)
        best = []
        add = g.add_mod

        def spy(x, stat, amount, until, src=None):     # the vanguard's power right after the +5000
            r = add(x, stat, amount, until, src)
            if x == v:
                best.append(g.power(v))
            return r
        g.add_mod = spy
        attack(g, 0, "VC", "VC")
        drive(g, yes_to(unit), stop=lambda g_: g_.battle is None)
        return g, u, v, drawn, p0, best

    def test_bug05_reseph_with_a_vanquisher_g_unit(self):
        """G-BT05/015 (RC): 'when your vanguard attacks, if you have a grade 3+ vanguard with "Vanquisher" in its card name'
        [this unit into the soul]: draw, the vanguard +5000. Game: never true with VBUSTER strided on SPARKING."""
        g, u, v, drawn, p0, best = self._attack_soul_draw(SPARKING, VBUSTER, RESEPH)
        self.assertEqual(g.zone_of(u), "soul", "Reseph's cost was never offered\n" + log(g))
        self.assertEqual(drawn[0], 1, "no draw\n" + log(g))
        self.assertGreaterEqual(max(best or [0]), p0 + 5000, "no +5000\n" + log(g))

    def test_bug06_sparking_when_g_unit_strides(self):
        """G-BT12/008 #1 (VC) [CB1] 'when your G unit Strides: your opponent binds a card from their drop; if the G unit has
        thunderstrike, they retire one of their rear-guards and bind it'. Game: does nothing. VBUSTER has Thunderstrike."""
        g = fresh()
        set_vg(g, 0, SPARKING)
        damage(g, 0, 3)
        set_vg(g, 1, KOUEN)
        for _ in range(3):
            g.move(g.p[1].deck[0], "drop")
        rg = g.p[1].deck[0]
        g.move(rg, "circle", "FL")
        bind0 = len(g.p[1].bind)
        gu = gzone(g, 0, VBUSTER)
        g.stride(0, gu)
        drive(g, yes_to(SPARKING), stop=lambda g_: not g_.frames and not g_.standby)
        self.assertGreaterEqual(len(g.p[1].bind), bind0 + 1, "the opponent bound nothing from the drop\n" + log(g))
        self.assertEqual(g.zone_of(rg), "bind", "VBUSTER has thunderstrike: the rear-guard was not retired + bound\n" + log(g))

    def _heal_gguard(self, heal):
        g = fresh(tp=1)
        set_vg(g, 0, KOUEN)
        set_vg(g, 1, KOUEN)
        gzone(g, 0, ABD_SALAM)
        x = take(g, 0, heal)
        g.move(x, "hand")
        other = take(g, 0, heal_cid())
        g.move(other, "drop")
        damage(g, 0, 3)
        for u in g.p[0].damage[:1]:
            g.inst[u].face_down = True                   # CC1 possible
        attack(g, 1)
        seen = drive(g, yes_to(ABD_SALAM, heal), stop=lambda g_: g_.battle is None)
        return g, x, other, seen

    def test_bug07_gguard_heal_binds_another_heal_from_drop_and_charges(self):
        """G-EB03/022 Magellanic Stream + G-BT13/018 Tara: [bind this card & ANOTHER Heal from your DROP] -> CC1 or SC1.
        Game: the second picker opens the BIND zone offering the card itself, and the CC1 / SC1 choice never comes."""
        for heal in (MAGELLANIC, TARA):
            with self.subTest(card=DB["cards"][heal].code):
                g, x, other, seen = self._heal_gguard(heal)
                self.assertEqual(g.zone_of(x), "bind", "the heal itself was not bound\n" + log(g))
                self.assertEqual(g.zone_of(other), "bind", "the other Heal was not bound from the drop\n" + log(g))
                self.assertTrue(any(cid == heal and kind == "ab_option" for cid, idx, kind, moves in seen),
                                "the CC1-or-SC1 choice never came\n" + log(g))

    def test_bug08_abd_salam_shield_per_open_rc(self):
        """G-BT11/033 #1 [CB1] placed on GC in a battle where your vanguard is attacked by the opponent's vanguard: +10000
        shield per opponent's open RC. Opponent with 5 open RCs -> +50000. Game: CB paid, no shield."""
        g = fresh(tp=1)
        set_vg(g, 0, KOUEN)
        set_vg(g, 1, KOUEN)
        gz = gzone(g, 0, ABD_SALAM)
        g.move(take(g, 0, heal_cid()), "hand")
        damage(g, 0, 3)
        attack(g, 1)
        best = []                                        # its shield on GC after each stat change (it goes back to the G zone
        add = g.add_mod                                  # at the battle end with no decision in between)

        def spy(u, stat, amount, until, src=None):
            r = add(u, stat, amount, until, src)
            if u == gz:
                best.append(g.shield(gz))
            return r
        g.add_mod = spy
        drive(g, yes_to(ABD_SALAM), stop=lambda g_: g_.battle is None)
        best.append(g.shield(gz) if g.zone_of(gz) == "gc" else 0)
        self.assertFalse(g.inst[gz].face_down, "Abd Salam was not called\n" + log(g))
        self.assertEqual(max(best), DB["cards"][ABD_SALAM].shield + 50000, "no +10000 per open RC\n" + log(g))

    def test_bug09_jannat_with_a_blademaster_heart(self):
        """G-BT03/014 (RC): 'grade 3+ vanguard with "Dragonic Blademaster" in its card name' -> draw, +5000. Game: never offered
        with Flare Arms, Ziegenburg strided on Dragonic Blademaster "Kouen"."""
        g, u, v, drawn, p0, best = self._attack_soul_draw(KOUEN, ZIEGENBURG, JANNAT)
        self.assertEqual(g.zone_of(u), "soul", "Jannat's cost was never offered\n" + log(g))
        self.assertEqual(drawn[0], 1, "no draw\n" + log(g))

    def test_bug10_ziegenburg_discards_as_many_as_opponent_rear_guards(self):
        """G-BT11/006 #3 GB3 [CB1 & discard as many cards as the opponent's rear-guards] at the end of the battle it attacked,
        if blazing: stand, drive -2. Opponent 1 rear-guard -> 1 card discarded. Game: the chosen card was not discarded."""
        g = fresh()
        zg = stride_over(g, 0, KOUEN, ZIEGENBURG)
        for c in (VBUSTER, TAITEN, ASCEND):
            gzone(g, 0, c, face_down=False)
        damage(g, 0, 3)
        for c in (KOUEN, KOUEN, JANNAT):
            g.move(take(g, 0, c), "hand")
        set_vg(g, 1, KOUEN)
        g.move(g.p[1].deck[0], "circle", "FL")
        for pos in ("FL", "FR"):                         # more rear-guards than the opponent: Blaze
            g.move(take(g, 0, JANNAT), "circle", pos)
        hand = list(g.p[0].hand)
        self.assertGreaterEqual(len(hand), 1)
        attack(g, 0)
        seen = drive(g, yes_to(ZIEGENBURG), stop=lambda g_: g_.battle is None and not g_.frames and not g_.standby)
        self.assertTrue(any(cid == ZIEGENBURG and idx == 3 for cid, idx, kind, moves in seen), "#3 never asked\n" + log(g))
        self.assertEqual(sum(g.zone_of(u) == "drop" for u in hand), 1,
                         "one hand card should be discarded (opponent has 1 rear-guard)\n" + log(g))
        self.assertFalse(g.inst[zg].rested, "Ziegenburg did not stand\n" + log(g))

    def _act_g_zone(self, cid, idx, opp_rgs=2):
        g = fresh()
        v = stride_over(g, 0, KOUEN, cid)
        down = [gzone(g, 0, cid), gzone(g, 0, VBUSTER)]
        for c in (ZIEGENBURG, GEARNEXT):
            gzone(g, 0, c, face_down=False)
        damage(g, 0, 3)
        set_vg(g, 1, KOUEN)
        rgs = []
        for pos in ("FL", "FR")[:opp_rgs]:
            u = g.p[1].deck[0]
            g.move(u, "circle", pos)
            rgs.append(u)
        g.pending = (0, "main", None)
        act = ("act", v, cid, idx)
        self.assertIn(act, g.legal_moves(), "the ACT is not offered\n" + log(g))
        g.apply(act)

        def pick(g_, kind, moves):                       # the face-down same-name card for the G zone cost
            return next((m for m in moves if m[0] == "cost" and down[0] in (m[1] if isinstance(m[1], (tuple, list)) else
                                                                               (m[1],))), None) if kind == "ab_cost" else None
        drive(g, pick, stop=lambda g_: not g_.frames and not g_.standby)
        return g, v, down, rgs

    def test_bug11_taiten_act_pays_g_zone_cost_and_retires(self):
        """G-BT07/005 #2 ACT GB2 [CB1 & a face-down card from your G zone, face up]: retire up to as many opponent's
        rear-guards as face-up 'Taiten' in your G zone. Game: the cost is not paid (the ACT never resolved)."""
        g, v, down, rgs = self._act_g_zone(TAITEN, 2)
        self.assertFalse(g.inst[down[0]].face_down, "the G zone cost was not paid\n" + log(g))
        self.assertTrue(any(g.zone_of(u) == "drop" for u in rgs), "no rear-guard retired (1 face-up Taiten)\n" + log(g))

    def test_bug11_log_no_face_up_damage_no_act(self):
        """the user's fight (replays 20261201-102152): 4 damage, all face down (turn 7-12) -> the ACT's CB1 cannot be paid, so
        Taiten #2 is not offered at all (no act tip / cost / fight-log line in game)"""
        g = fresh()
        v = stride_over(g, 0, KOUEN, TAITEN)
        gzone(g, 0, TAITEN)
        for c in (ZIEGENBURG, GEARNEXT):
            gzone(g, 0, c, face_down=False)
        damage(g, 0, 4, face_down=True)
        g.pending = (0, "main", None)
        self.assertNotIn(("act", v, TAITEN, 2), g.legal_moves(), log(g))

    def test_bug12_ascend_grave_act_pays_g_zone_cost(self):
        """G-BT13/036 #2 ACT [CB1 & a face-down card from your G zone, face up]: until end of turn 'when this blazing unit
        attacks, draw, retire one of the opponent's rear-guards'. Game: not working (the ACT never resolved)."""
        g, v, down, rgs = self._act_g_zone(ASCEND, 2)
        self.assertFalse(g.inst[down[0]].face_down, "the G zone cost was not paid\n" + log(g))
        for pos in ("FL", "FR", "BL"):                   # blazing: more rear-guards than the opponent (2)
            g.move(take(g, 0, JANNAT), "circle", pos)
        drawn = draws_by(g, ASCEND)
        attack(g, 0)

        def blaze_first(g_, kind, moves):                # the player orders Blaze (#1) before the granted AUTO
            if kind == "auto_order":
                return next((m for m in moves if g_.standby[m[1]]["ab"].keyword == 53), None)
            return None
        drive(g, blaze_first, stop=lambda g_: g_.battle is None)
        self.assertEqual(drawn[0], 1, "no draw when the blazing unit attacked\n" + log(g))
        self.assertTrue(any(g.zone_of(u) == "drop" for u in rgs), "no rear-guard retired\n" + log(g))


if __name__ == "__main__":
    unittest.main()
