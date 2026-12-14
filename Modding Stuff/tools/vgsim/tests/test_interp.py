"""Interpreter tests: every condition / cost / action / event code vgsim implements, run on the real cards' rows from
the game data (skipped without the card cache). Each test says which codes it covers (@covers); the last test
checks that every code in interp.py's tables is covered.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest discover -s vgsim/tests -t .
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.engine import Game
from vgsim.tests.test_rules import take, to_battle

DB = None
V = (cdb.VINTAGE, 290, 291)
S = (cdb.STANDARD, 432, 34)
COVERED = {}


def covers(*codes):
    def deco(fn):
        for c in codes:
            COVERED.setdefault(c, []).append(fn.__name__)
        return fn
    return deco


def setUpModule():
    global DB
    try:
        DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def game(spec, first=0, seed=11):
    reg, a, b = spec
    g = Game(DB, cdb.load_deck(a, reg, DB), cdb.load_deck(b, reg, DB), seed=seed, first=first)
    g.apply(("mulligan", ()))
    g.apply(("mulligan", ()))
    return g


def main_of(g, i, turn=5):
    g.turn, g.tp, g.pending, g.battle, g.trig = turn, i, None, None, None
    g._cc = None
    g.standby.clear()
    g.frames.clear()
    g.phase = "main"


def default(kind, moves):
    if kind == "ab_use":
        return ("yes",)
    if kind == "ab_circle":                    # an empty circle first
        g = default.game
        pl = g.p[g.pending[0]] if g and g.pending else None
        empty = [m for m in moves if m[0] == "circle" and pl and pl.circles[m[1]] is None]
        return (empty or [m for m in moves if m[0] == "circle"] or moves)[0]
    if kind == "ab_select":
        return next((m for m in moves if m[0] == "pick"), moves[0])
    return moves[0]


default.game = None


def settle(g, pick=None):
    """Resolve the standby queue / frames, answering ability prompts (pick(g, kind, moves) -> move, or None)."""
    if g.pending is None or ((g.standby or g.frames) and not g.pending[1].startswith("ab_")):
        g.pending = None
        g._run()
    while g.pending and (g.pending[1].startswith("ab_") or g.pending[1] == "auto_order"):
        moves = g.legal_moves()
        default.game = g
        m = pick(g, g.pending[1], moves) if pick else None
        g.apply(m if m is not None else default(g.pending[1], moves))


def finish_battle(g, pick=None):
    while g.pending and g.battle is not None:
        kind = g.pending[1]
        if kind.startswith("ab_") or kind == "auto_order":
            settle(g, pick)
        elif kind == "guard":
            g.apply(("done",))
        elif kind == "trigger":
            g.apply(g.legal_moves()[0])
        else:
            break


def put(g, i, cid, pos):
    u = take(g, i, cid)
    g.move(u, "circle", pos)
    return u


def to(g, i, cid, zone):
    u = take(g, i, cid)
    g.move(u, zone)
    return u


def set_vg(g, i, cid):
    u = take(g, i, cid)
    old = g.vg(i)
    g.move(u, "circle", "VC")
    g.inst[old].zone = None
    g.p[i].soul.append(old)
    g.inst[old].zone = "soul"
    return u


def damage(g, i, n, face_down=False):
    for _ in range(n):
        u = g.p[i].deck[0]
        g.move(u, "damage")
        g.inst[u].face_down = face_down


def pick_card(cid):
    def p(g, kind, moves):
        if kind == "ab_select":
            return next((m for m in moves if m[0] == "pick" and g.inst[m[1]].cid == cid), None)
        return None
    return p


class Vintage(unittest.TestCase):
    @covers(("event", 3), ("condition", 5), ("action", 1))
    def test_radon_attack_power(self):
        g = game(V)
        set_vg(g, 0, 14837)                      # Chaos Breaker: "Star-vader" vanguard
        radon = put(g, 0, 13606, "FL")
        to_battle(g)
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(g.power(radon, battle_bonus=False), 9000 + 3000)
        g2 = game(V)
        radon = put(g2, 0, 13606, "FL")          # first vanguard White Night Fenrir: no "Star-vader"
        to_battle(g2)
        g2.apply(("attack", "FL", "VC", False))
        settle(g2)
        self.assertEqual(g2.power(radon, battle_bonus=False), 9000)

    @covers(("event", 12))
    def test_infinite_zero_attacks_vanguard(self):
        g = game(V)
        vg = set_vg(g, 0, 13601)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), 11000 + 2000)

    @covers(("event", 5), ("action", 242), ("event", 590))
    def test_infinite_zero_ride_locks(self):
        g = game(V)
        set_vg(g, 0, 13601)
        lan = put(g, 0, 14268, "BL")             # Lanthanum: +2000 when your card locks an opponent's rear-guard
        cb = to(g, 0, 14837, "hand")
        damage(g, 0, 4)                          # Limit Break 4
        fl, bl = put(g, 1, 16018, "FL"), put(g, 1, 16019, "BL")
        g.turn, g.tp, g.pending, g.phase = 7, 0, None, "ride"
        g._run()
        g.apply(("ride", cb))
        settle(g)
        self.assertTrue(g.inst[fl].locked and g.inst[bl].locked)
        self.assertEqual(g.power(g.vg(0), battle_bonus=False), 11000 + 10000)
        self.assertEqual(g.power(lan, battle_bonus=False), 7000 + 4000)
        g2 = game(V)                              # no Limit Break: nothing triggers
        set_vg(g2, 0, 13601)
        cb = to(g2, 0, 14837, "hand")
        fl = put(g2, 1, 16018, "FL")
        g2.turn, g2.tp, g2.pending, g2.phase = 7, 0, None, "ride"
        g2._run()
        g2.apply(("ride", cb))
        settle(g2)
        self.assertFalse(g2.inst[fl].locked)

    @covers(("event", 242), ("condition", 1062), ("action", 15), ("action", 5), ("cost", 2))
    def test_unlock_chaos_breaker_retires(self):
        g = game(V)
        set_vg(g, 0, 14837)
        damage(g, 0, 4)
        to(g, 0, 13606, "soul")                  # a "Star-vader" card for the filtered Soul-Blast
        fl = put(g, 1, 16018, "FL")
        g.lock(fl, by=0)
        self.assertNotIn(("attack", "VC", "FL", False), g._attack_moves(0))   # a locked card is not a unit
        main_of(g, 1, turn=8)                    # the opponent's turn ends: their locked card unlocks
        hand = len(g.p[0].hand)
        g.phase = "end"
        settle(g)
        self.assertNotEqual(g.pos_of(fl), "FL")
        self.assertEqual(len(g.p[0].hand), hand + 2)  # Chaos Breaker's draw + the draw of P1's next turn

    @covers(("condition", 7), ("action", 1), ("cost", 1))
    def test_nebula_lord_cont_and_act(self):
        g = game(V)
        vg = set_vg(g, 0, 14205)
        damage(g, 0, 4)
        radon = put(g, 0, 13606, "FL")
        a, b, c = put(g, 1, 16018, "FL"), put(g, 1, 16019, "BL"), put(g, 1, 16038, "BR")
        g.lock(a, by=0)
        g.lock(b, by=0)
        main_of(g, 0)
        self.assertEqual(g.power(radon, battle_bonus=False), 9000 + 2 * 3000)   # 2 locked cards, during your turn
        self.assertEqual(g.power(vg, battle_bonus=False), 11000 + 2 * 3000)
        main_of(g, 1)
        self.assertEqual(g.power(radon, battle_bonus=False), 9000)
        main_of(g, 0)
        g._run()
        act = [m for m in g.legal_moves() if m[0] == "act" and m[3] == 1]
        self.assertTrue(act)
        g.apply(act[0])
        settle(g)
        self.assertTrue(g.inst[c].locked)
        self.assertEqual(sum(1 for u in g.p[0].damage if g.inst[u].face_down), 2)

    @covers(("cost", 3))
    def test_chaos_breaker_act_once_per_turn(self):
        g = game(V)
        set_vg(g, 0, 14837)
        damage(g, 0, 2)
        to(g, 0, 13606, "hand")                  # a "Star-vader" to discard
        to(g, 0, 13611, "hand")
        a, b = put(g, 1, 16018, "FL"), put(g, 1, 16019, "BL")
        main_of(g, 0)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act"))
        settle(g)
        self.assertTrue(g.inst[a].locked or g.inst[b].locked)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "act" and m[3] == 1])   # 1/Turn

    @covers(("event", 2), ("action", 4), ("action", 12))
    def test_colony_maker_search_and_call(self):
        """BT13/015 "if your opponent has a locked card": kind 5 on zone 0x10065 (the opponent's locked units) since
        vintage_bt13 0.1.16; until then kind 162, which the game reads on the OWNER's rear-guards only (0x1402e3f94)."""
        for own in (False, True):
            g = game(V)
            set_vg(g, 0, 14837)
            damage(g, 0, 1)
            g.lock(put(g, 0 if own else 1, 16018, "BR" if own else "FL"), by=0)
            cm = to(g, 0, 14845, "hand")
            main_of(g, 0)
            g.call(cm, "FL")
            settle(g)
            called = [u for u in g.units(0) if g.card(u).grade <= 1 and g.pos_of(u) in ("FR", "BL", "BC")]
            self.assertEqual(bool(called), not own)
            if not own:
                self.assertTrue(cdb.has_name_part(g.card(called[0]), 217, g.parts))

    @covers(("event", 6), ("action", 13), ("cost", 3))
    def test_promethium_perfect_guard(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        set_vg(g, 0, 13601)
        pg = to(g, 0, 14214, "hand")
        to(g, 0, 13611, "hand")                  # a Link Joker to discard
        g.turn, g.tp, g.pending, g.phase = 4, 1, None, "battle_start"
        g._run()
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        g.apply(("guard", pg))
        settle(g)
        self.assertTrue(g.has_status(g.vg(0), "cant_be_hit"))
        finish_battle(g)
        self.assertEqual(len(g.p[0].damage), 0)

    @covers(("event", 330), ("event", 30), ("cost", 4))
    def test_fenrir_forerunner_and_boost_draw(self):
        g = game(V)                              # first vanguard White Night Fenrir
        fen = g.vg(0)
        ride = to(g, 0, 13611, "hand")           # Neon, grade 1 Link Joker
        g.turn, g.tp, g.pending, g.phase = 1, 0, None, "ride"
        g._run()
        g.apply(("ride", ride))
        settle(g, lambda g_, k, ms: ("circle", "BC") if k == "ab_circle" else None)
        self.assertEqual(g.pos_of(fen), "BC")
        set_vg(g, 0, 13601)                      # a Limit Break vanguard (filter 8 / keyword 26)
        damage(g, 0, 4)
        to_battle(g, tp=0, turn=3)
        hand = len(g.p[0].hand)
        g.apply(("attack", "VC", "VC", True))
        finish_battle(g)
        self.assertEqual(g.zone_of(fen), "soul")
        self.assertGreaterEqual(len(g.p[0].hand), hand + 1)

    @covers(("action", 18), ("action", 58))
    def test_vermillion_battles_the_front_row(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        damage(g, 1, 4)
        put(g, 0, 13606, "FL")
        put(g, 0, 13604, "FR")
        g.turn, g.tp, g.pending, g.phase = 6, 1, None, "main"
        g._run()
        act = next(m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == 16005)
        g.apply(act)
        settle(g)
        self.assertIn("multi", g.cont_flags(g.vg(1)))
        g.apply(("end",))
        self.assertIn(("attack", "VC", "ALL", False), g.legal_moves())
        g.apply(("attack", "VC", "ALL", False))
        self.assertEqual(len(g.battle.targets), 3)

    @covers(("action", 3))
    def test_the_blood_needs_five_damage(self):
        g = game(V, first=1)
        set_vg(g, 1, 16607)
        to(g, 1, 16005, "soul")                  # "Dragonic Kaiser Vermillion" in soul: CONT +2000
        damage(g, 1, 4)
        main_of(g, 1)
        g._run()
        self.assertEqual(g.power(g.vg(1), battle_bonus=False), 11000 + 2000)
        self.assertFalse([m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == 16607])
        damage(g, 1, 1)
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == 16607))
        settle(g)
        self.assertEqual(g.crit(g.vg(1)), 2)

    @covers(("condition", 222))
    def test_vermillion_minus_with_other_clan(self):
        g = game(V, first=1)
        vg = set_vg(g, 1, 16005)
        main_of(g, 1)
        self.assertEqual(g.power(vg, battle_bonus=False), 11000)
        put(g, 1, 13606, "FL")                   # a Link Joker on a Narukami field
        g._cc = None
        self.assertEqual(g.power(vg, battle_bonus=False), 11000 - 2000)

    @covers(("event", 1), ("action", 71))
    def test_shiden_stops_intercepts(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        ic = put(g, 0, 13604, "FL")              # Krypton, intercept
        sh = to(g, 1, 16006, "hand")
        main_of(g, 1)
        g.call(sh, "FR")
        settle(g)
        self.assertTrue(g.has_status(ic, "cant_intercept"))
        g2 = game(V)
        set_vg(g2, 0, 16005 if False else 13601)
        sh = take(g2, 0, 16006)                  # placed on VC by riding also triggers (event 1)
        self.assertTrue(any(e & 0xFFFF == 1 for e in g2.card(sh).abilities[0].events))

    @covers(("action", 15), ("cost", 1))
    def test_deathscythe_retires_grade_two_or_less(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        damage(g, 1, 2)
        small, big = put(g, 0, 13611, "FL"), put(g, 0, 13601, "FR")
        ds = to(g, 1, 16018, "hand")
        main_of(g, 1)
        g.call(ds, "FL")
        settle(g)
        self.assertIsNone(g.pos_of(small))
        self.assertEqual(g.pos_of(big), "FR")    # grade 3: not a candidate (filter 19 grade <= 2)

    @covers(("event", 14), ("action", 128))
    def test_garuda_counter_charges(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        damage(g, 1, 2, face_down=True)
        put(g, 1, 16037, "FL")
        to_battle(g, tp=1, turn=4)
        g.apply(("attack", "FL", "VC", False))
        finish_battle(g)
        self.assertEqual(sum(1 for u in g.p[1].damage if not g.inst[u].face_down), 1)

    @covers(("event", 41), ("condition", 7))
    def test_kohkaiji_boosted_vanguard(self):
        g = game(V, first=1)
        vg = set_vg(g, 1, 16005)
        put(g, 1, 10412, "BC")
        damage(g, 0, 3)
        to_battle(g, tp=1, turn=4)
        g.apply(("attack", "VC", "VC", True))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), 11000 + 4000)

    @covers(("action", 137), ("action", 65), ("event", 35), ("action", 105), ("event", 2))
    def test_ginkaku_borrows_a_damage(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        damage(g, 1, 1)
        gk = to(g, 1, 16498, "hand")
        main_of(g, 1)
        g.call(gk, "FL")
        settle(g)
        self.assertEqual(len(g.p[1].damage), 2)
        deck = len(g.p[1].deck)
        g.phase = "end"
        g.pending = None
        settle(g)
        self.assertEqual(len(g.p[1].damage), 1)
        self.assertEqual(len(g.p[1].deck), deck + 1)

    @covers(("cost", 2))
    def test_rising_phoenix_soul_blast_draw(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        to(g, 1, 10409, "soul")
        to(g, 1, 10409, "soul")
        rp = to(g, 1, 21055, "hand")
        main_of(g, 1)
        hand = len(g.p[1].hand)
        g.call(rp, "BL")
        settle(g)
        self.assertEqual(len(g.p[1].hand), hand)  # -1 called, +1 drawn
        self.assertEqual(len(g.p[1].soul), 1)     # the first vanguard is left

    @covers(("action", 9), ("action", 11), ("cost", 4))
    def test_spark_kid_searches_a_grade_three(self):
        g = game(V, first=1)
        sk = put(g, 1, 16093, "BL")
        damage(g, 1, 1)
        for cid in (16005, 10409, 10409, 10409, 10409):
            g.move(take(g, 1, cid), "deck_top")
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == sk))
        settle(g)
        self.assertTrue(any(g.inst[u].cid == 16005 for u in g.p[1].hand))
        self.assertEqual(g.zone_of(sk), "soul")
        self.assertFalse(g.p[1].looked)

    @covers(("action", 1))
    def test_djinn_powers_up_to_one(self):
        g = game(V, first=1)
        set_vg(g, 1, 16005)
        dj = put(g, 1, 16095, "BL")
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == dj))
        settle(g)
        self.assertEqual(g.power(g.vg(1), battle_bonus=False), 11000 + 3000)

    @covers(("action", 52))
    def test_lord_cannot_attack(self):
        g = game(V)
        set_vg(g, 0, 13601)
        to_battle(g)
        self.assertIn(("attack", "VC", "VC", False), g.legal_moves())
        g2 = game(V)
        set_vg(g2, 0, 13601)
        put(g2, 0, 16018, "FL")                  # a Narukami rear-guard: Lord
        to_battle(g2)
        self.assertFalse([m for m in g2.legal_moves() if m[:2] == ("attack", "VC")])


class Standard(unittest.TestCase):
    @covers(("condition", 97), ("action", 208))
    def test_gratias_gradale_persona(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        gr = to(g, 0, 4032, "hand")
        fl = put(g, 0, 363, "FL")
        main_of(g, 0)
        g._run()
        g.apply(("order", gr))
        settle(g)
        self.assertEqual(g.p[0].persona_turn, g.turn)
        self.assertEqual(g.power(fl, battle_bonus=False), 10000 + 10000)
        self.assertTrue(g.p[0].regalis_used)
        g2 = game(S)
        set_vg(g2, 0, 12500)
        gr = to(g2, 0, 4032, "hand")
        main_of(g2, 0)
        g2.p[0].rode_this_turn = True             # rode this turn: cannot be played
        g2._run()
        self.assertNotIn(("order", gr), g2.legal_moves())
        self.assertIsNotNone(vg)

    @covers(("action", 18), ("action", 21), ("cost", 36), ("event", 357), ("action", 22), ("condition", 80),
            ("action", 88), ("event", 35), ("action", 160))
    def test_gramgrace_back_row_attack(self):
        g = game(S)
        set_vg(g, 0, 12500)
        to(g, 0, 363, "soul")
        bc = put(g, 0, 5586, "BC")
        damage(g, 0, 2)
        main_of(g, 0)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == 12500))
        settle(g)
        self.assertIn("back_attack", g.cont_flags(bc))
        self.assertEqual(g.power(bc, battle_bonus=False), 8000 + 10000)
        self.assertEqual(g.crit(bc), 1)          # its second step's [EB3] cannot be paid without energy
        g.apply(("end",))
        g.turn = 5
        hand = len(g.p[0].hand)
        g.apply(("attack", "BC", "VC", False))
        finish_battle(g)
        self.assertEqual(g.zone_of(bc), "soul")
        g.apply(("end",)) if g.pending and g.pending[1] == "attack" else None
        settle(g)
        self.assertGreaterEqual(len(g.p[0].hand), hand + 1)   # draw at the end of that turn
        g3 = game(S)
        set_vg(g3, 0, 12500)
        back = put(g3, 0, 5586, "BL")
        main_of(g3, 0)
        g3.persona_ride(0)
        self.assertEqual(g3.power(back, battle_bonus=False), 8000 + 10000)   # persona also powers the back row

    @covers(("event", 11), ("action", 23), ("cost", 3))
    def test_ffernbael_end_of_battle(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        set_vg(g, 1, 2811)
        ff = put(g, 0, 13073, "BC")
        g.inst[ff].granted.append([12500, 3, 99])  # attacks from the back row (Gramgrace's ACT)
        to(g, 0, 363, "soul")
        to(g, 0, 1101, "hand")
        to_battle(g)
        g.apply(("attack", "BC", "VC", False))
        finish_battle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 10000)
        self.assertEqual(g.drive(vg), 3)

    @covers(("event", 12), ("condition", 83), ("condition", 58), ("cost", 1))
    def test_esmeree_back_center_or_instead(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        es = put(g, 0, 13178, "BC")
        g.inst[es].granted.append([12500, 3, 99])
        damage(g, 0, 1)
        to_battle(g)
        g.apply(("attack", "BC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 5000)
        self.assertEqual(g.drive(vg), 3)
        g2 = game(S)
        vg = set_vg(g2, 0, 12500)
        put(g2, 0, 13178, "FL")
        to_battle(g2)
        g2.apply(("attack", "FL", "VC", False))
        settle(g2)
        self.assertEqual(g2.power(vg, battle_bonus=False), 13000 + 5000)   # the "instead" step
        self.assertEqual(g2.drive(vg), 2)
        g3 = game(S)
        set_vg(g3, 0, 12500)
        to(g3, 0, 13178, "drop")
        main_of(g3, 0)
        g3._run()
        self.assertFalse([m for m in g3.legal_moves() if m[0] == "act" and g3.inst[m[1]].cid == 13178])  # [EB3]
        g3.p[0].energy = 3
        self.assertTrue([m for m in g3._act_moves(0) if g3.inst[m[1]].cid == 13178])

    @covers(("event", 239), ("condition", 164))
    def test_dfyn_center_column(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        df = put(g, 0, 363, "FL")
        damage(g, 0, 2)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 5000)
        g.p[0].center_attacks = 2
        finish_battle(g)
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(g.power(df, battle_bonus=False), 10000 + 15000)

    @covers(("event", 117), ("condition", 6))
    def test_maple_from_drop(self):
        g = game(S)
        set_vg(g, 0, 5582)
        mp = to(g, 0, 2817, "drop")
        g3 = to(g, 0, 12500, "hand")
        g.turn, g.tp, g.pending, g.phase = 5, 0, None, "ride"
        g._run()
        g.apply(("ride", g3))
        settle(g)
        self.assertIsNotNone(g.pos_of(mp))

    @covers(("cost", 40), ("action", 9), ("action", 4), ("condition", 33))
    def test_soudios_calls_from_the_top_five(self):
        g = game(S)
        so = set_vg(g, 0, 5582)
        for cid in (12500, 363, 5586):           # grades 3, 2, 1 in hand for the reveal cost
            to(g, 0, cid, "hand")
        for cid in (1101, 1101, 1101, 1101, 1101):
            g.move(take(g, 0, cid), "deck_top")
        new = to(g, 0, 12500, "hand")
        g.turn, g.tp, g.pending, g.phase = 5, 0, None, "ride"
        g._run()
        g.apply(("ride", new))
        settle(g, lambda g_, k, ms: ("stop",) if k == "ab_select" and ("stop",) in ms and g_.pending[2]["frame"].k == 1
                else None)
        self.assertIsNotNone(g.pos_of(so))       # nothing called from the deck: it calls itself

    @covers(("event", 309), ("action", 39), ("action", 27), ("condition", 18), ("action", 10))
    def test_aspronia_options(self):
        g = game(S)
        set_vg(g, 0, 12500)
        damage(g, 0, 1)
        to(g, 0, 4032, "drop")                   # a normal order for option 0
        asp = to(g, 0, 12413, "hand")
        top = g.p[0].deck[-1]
        main_of(g, 0)
        g.call(asp, "FL")
        choices = iter([("option", 1), ("option", 0)])
        settle(g, lambda g_, k, ms: next(choices) if k == "ab_option" else None)
        self.assertEqual(g.zone_of(top), "drop")
        self.assertTrue(any(g.inst[u].cid == 4032 for u in g.p[0].hand))

    @covers(("condition", 7), ("action", 27))
    def test_palladium_discards_with_two_cards(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        set_vg(g, 0, 12500)
        pg = to(g, 0, 3144, "hand")
        for u in list(g.p[0].hand):
            if u != pg:
                g.move(u, "drop")
        to(g, 0, 1101, "hand")
        to(g, 0, 1101, "hand")
        g.turn, g.tp, g.pending, g.phase = 4, 1, None, "battle_start"
        g._run()
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        g.apply(("guard", pg))
        settle(g)
        self.assertTrue(g.has_status(g.vg(0), "cant_be_hit"))
        self.assertEqual(len(g.p[0].hand), 1)

    @covers(("action", 221), ("event", 213))
    def test_saakab_marker_and_draw(self):
        g = game(S)
        set_vg(g, 0, 12500)
        damage(g, 0, 2)
        sk = to(g, 0, 4311, "hand")
        main_of(g, 0)
        g.call(sk, "BL")
        settle(g)
        self.assertTrue(any(g.p[0].markers.values()))
        df = to(g, 0, 363, "hand")
        hand = len(g.p[0].hand)
        g.call(df, "FL")                         # a rear-guard placed in front of it
        settle(g)
        self.assertEqual(len(g.p[0].hand), hand)  # -1 called, +1 drawn

    @covers(("event", 7), ("condition", 43), ("condition", 22), ("action", 25), ("event", 16), ("cost", 7),
            ("action", 41), ("action", 10))
    def test_cerrgaon_boost_then_dig(self):
        g = game(S)
        set_vg(g, 0, 12500)
        put(g, 0, 363, "FL")
        put(g, 0, 363, "FR")
        ce = put(g, 0, 13134, "BC")
        to_battle(g)
        hand = len(g.p[0].hand)
        deck = len(g.p[0].deck)
        g.apply(("attack", "VC", "VC", True))
        settle(g)
        self.assertEqual(g.power(ce, battle_bonus=False), 8000 + 5000)
        finish_battle(g)
        self.assertEqual(g.zone_of(ce), "drop")
        self.assertGreaterEqual(len(g.p[0].hand), hand + 1)
        self.assertLessEqual(len(g.p[0].deck), deck - 2)

    @covers(("event", 21))
    def test_blade_feather_after_boosting(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        put(g, 0, 363, "FL")                     # a second attacker keeps the battle phase (and the turn) open
        bf = put(g, 0, 1946, "BC")
        to_battle(g)
        g.apply(("attack", "VC", "VC", True))
        finish_battle(g)
        self.assertEqual(g.zone_of(bf), "soul")
        self.assertGreaterEqual(g.power(vg, battle_bonus=False), 13000 + 2000)

    @covers(("action", 2))
    def test_prorobi_shield_on_gc(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        set_vg(g, 0, 12500)
        pr = to(g, 0, 2253, "hand")
        g.turn, g.tp, g.pending, g.phase = 4, 1, None, "battle_start"
        g._run()
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        g.apply(("guard", pr))
        self.assertEqual(g.shield(pr), 5000 + 5000)

    @covers(("action", 10), ("action", 3))
    def test_idosfaro_over_text(self):
        g = game(S)
        vg = set_vg(g, 0, 12500)
        put(g, 0, 363, "FL")
        to(g, 0, 363, "drop")
        g.move(take(g, 0, 12201), "deck_top")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        finish_battle(g)
        self.assertTrue(any(g.inst[u].cid == 363 for u in g.p[0].hand))
        self.assertEqual(g.crit(vg), 2)

    @covers(("condition", 24), ("action", 31))
    def test_blessfavor_over_text_heals(self):
        g = game(S, first=1)
        vg = set_vg(g, 1, 2811)
        damage(g, 1, 2)
        damage(g, 0, 1)
        put(g, 1, 2812, "FL")
        g.move(take(g, 1, 1024), "deck_top")
        to_battle(g, tp=1, turn=4)
        g.apply(("attack", "VC", "VC", False))
        finish_battle(g)
        self.assertEqual(len(g.p[1].damage), 1)
        self.assertEqual(g.crit(vg), 2)

    @covers(("event", 100), ("cost", 19), ("action", 114))
    def test_rorowa_tokens_and_retire_for_power(self):
        g = game(S, first=1)
        vg = set_vg(g, 1, 2811)
        to(g, 1, 2888, "soul")
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and g.inst[m[1]].cid == 2811))
        settle(g)
        tokens = [u for u in g.units(1) if g.inst[u].token]
        self.assertEqual(len(tokens), 3)
        set_vg(g, 0, 12500)
        to_battle(g, tp=0, turn=5)
        g.apply(("attack", "VC", "VC", False))
        settle(g, lambda g_, k, ms: max(ms, key=lambda m: len(m[1])) if k == "ab_cost" else None)
        self.assertEqual(g.power(vg, battle_bonus=False), 13000 + 3 * 5000)
        self.assertFalse([u for u in g.units(1) if g.inst[u].token])
        g.validate()

    @covers(("event", 58), ("condition", 6), ("event", 94), ("cost", 29), ("action", 209))
    def test_flame_sword_radylina(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        set_vg(g, 0, 12500)
        rad = put(g, 1, 4010, "FL")
        g.turn, g.tp, g.pending, g.phase = 6, 1, None, "main_start"
        g._run()
        settle(g)
        mom = [u for u in g.units(1) if g.inst[u].cid == 2889]
        self.assertEqual(len(mom), 1)            # "if you do not have a Momokke token", call one
        hand = to(g, 1, 4010, "hand")
        g.pending = None
        g.apply(("end",)) if g.pending else None
        to_battle(g, tp=1, turn=6)
        g.apply(("attack", "FL", "VC", False))
        finish_battle(g)
        called = [u for u in g.units(1) if g.inst[u].cid == 4010 and u != rad]   # a copy from hand
        self.assertTrue(called and hand is not None)
        self.assertIsNone(g.pos_of(rad))
        self.assertEqual(g.power(called[0], battle_bonus=False), 13000 + 5000)

    @covers(("event", 4), ("action", 132), ("action", 88), ("event", 144), ("action", 208), ("condition", 215),
            ("condition", 9), ("action", 287), ("cost", 9), ("action", 65), ("action", 167), ("cost", 4))
    def test_emerence_viridescent_flash(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        set_vg(g, 0, 12500)
        em = to(g, 1, 13129, "hand")
        put(g, 1, 4010, "FR")                    # a {i:27} rear-guard
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == em))
        settle(g)
        self.assertEqual(g.inst[g.vg(1)].cid, 4913)
        toks = [u for u in g.units(1) if g.inst[u].token]
        self.assertEqual(len(toks), 2)
        self.assertEqual(g.p[1].persona_turn, g.turn)   # neither ride-phase placement nor a persona ride yet
        hand = len(g.p[1].hand)
        g.retire(toks[0])                        # the given AUTO: retired from RC -> draw
        settle(g)
        self.assertEqual(len(g.p[1].hand), hand + 1)
        g.apply(("end",))
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.crit(g.vg(1)), 2)
        finish_battle(g)
        if g.pending and g.pending[1] == "attack":
            g.apply(("end",))
        settle(g)
        self.assertEqual(g.inst[g.vg(1)].cid, 2811)     # the bound card rides back at the end of the turn
        g2 = game(S, first=1)
        set_vg(g2, 1, 2811)
        em = to(g2, 1, 13129, "hand")
        main_of(g2, 1)
        g2.p[1].ride_phase_vg_turn = g2.turn
        g2._run()
        g2.apply(next(m for m in g2.legal_moves() if m[0] == "act" and m[1] == em))
        settle(g2)
        self.assertNotEqual(g2.p[1].persona_turn, g2.turn)   # 287: no persona ride this turn

    @covers(("action", 22), ("action", 14), ("action", 280), ("action", 5))
    def test_bracing_angel_ladder(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        br = to(g, 1, 12304, "hand")
        rg = put(g, 1, 2812, "FL")
        main_of(g, 1)
        g._run()
        hand = len(g.p[1].hand)
        g.apply(("order", br))
        settle(g)
        self.assertEqual(g.zone_of(br), "soul")
        self.assertEqual(len(g.p[1].hand), hand)   # -1 played, +1 drawn
        self.assertEqual(g.power(g.vg(1), battle_bonus=False), 13000 + 5000)
        f0 = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")   # the opponent cannot choose its rear-guards
        self.assertNotIn(rg, ip.select_cands(g, f0, {"zone": 0x3000E, "number": 0x10001}))   # (status 8, select_cands)

    @covers(("cost", 7), ("event", 13), ("action", 11))
    def test_resolute_pair_of_eyes(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        damage(g, 1, 1)
        rp = to(g, 1, 13059, "hand")
        put(g, 1, 2812, "FL")
        g.move(take(g, 1, 4010), "deck_bottom")
        main_of(g, 1)
        g._run()
        g.apply(("order", rp))
        settle(g)
        self.assertEqual(g.zone_of(rp), "order_zone")
        self.assertTrue(any(cdb.has_name_part(g.card(u), 24, g.parts) for u in g.p[1].hand))
        tok = g.make_token(2890, 1)
        g.call(tok, "BL")
        settle(g)
        self.assertEqual(g.power(tok, battle_bonus=False), 5000 + 5000)   # back row tokens +5000 on your turn

    @covers(("action", 135))
    def test_dragritter_takes_a_token_power(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        damage(g, 1, 1)
        to(g, 1, 2888, "soul")
        dr = put(g, 1, 2812, "FL")
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == dr))
        settle(g, lambda g_, k, ms: ("circle", "BL") if k == "ab_circle" else None)
        self.assertTrue(any(g.inst[u].cid == 2889 for u in g.units(1)))
        g.apply(("end",))
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(g.power(dr, battle_bonus=False), 10000 + 5000)

    @covers(("event", 1), ("cost", 7))
    def test_world_3000_years_later(self):
        g = game(S, first=1)
        set_vg(g, 1, 2886)
        put(g, 1, 2812, "FL")
        new = take(g, 1, 2851)
        g.turn, g.tp, g.pending, g.phase = 4, 1, None, "ride"
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "ride_deck" and m[1] == new))
        settle(g)
        self.assertEqual(sum(1 for u in g.units(1) if g.inst[u].token), 2)

    @covers(("event", 4), ("condition", 1))
    def test_awakening_plant_to_back_center(self):
        g = game(S, first=1)                     # first vanguard Bioroid Youth, Rorowa
        new = take(g, 1, 2886)
        g.turn, g.tp, g.pending, g.phase = 2, 1, None, "ride"
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "ride_deck" and m[1] == new))
        settle(g)
        bc = g.p[1].circles["BC"]
        self.assertTrue(bc is not None and g.inst[bc].token)
        self.assertEqual(g.stats["abilities"].get(("D-BT05/090", 0)), 1)   # Bioroid Youth: went second, draws

    @covers(("cost", 4))
    def test_burrow_mushrooms(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        bm = put(g, 1, 4353, "BL")
        main_of(g, 1)
        g._run()
        g.apply(next(m for m in g.legal_moves() if m[0] == "act" and m[1] == bm))
        settle(g)
        self.assertEqual(g.zone_of(bm), "soul")
        self.assertEqual(sum(1 for u in g.units(1) if g.inst[u].token), 2)

    @covers(("event", 19), ("condition", 217), ("action", 178), ("action", 179))
    def test_coutir_order_from_drop(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        damage(g, 1, 1)
        put(g, 1, 2812, "FR")
        rp = take(g, 1, 13059)
        co = to(g, 1, 6436, "hand")
        to(g, 1, 632, "hand")
        main_of(g, 1)
        g.call(co, "BL")
        settle(g, pick_card(13059))
        rp = next(u for u in g.p[1].drop if g.inst[u].cid == 13059)   # (the deck has two copies)
        g._run()
        self.assertIn(("order", rp), g.legal_moves())
        g.apply(("order", rp))
        settle(g)
        self.assertEqual(g.zone_of(rp), "order_zone")   # a set order goes to the order zone either way

    @covers(("action", 21))
    def test_momokke_attacks_from_the_back(self):
        g = game(S, first=1)
        set_vg(g, 1, 2811)
        set_vg(g, 0, 12500)
        put(g, 1, 2812, "FL")
        mom = g.make_token(2889, 1)
        g.move(mom, "circle", "BL")
        g._cc = None
        g.turn, g.tp = 6, 1
        self.assertIn("back_attack", g.cont_flags(mom))


class EnergyCharge(unittest.TestCase):
    @covers(("action", 289))
    def test_energy_charge_effect_respects_the_limit(self):
        g = game(S)
        g.p[0].energy = 8
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        ip.effect(g, f, {"action": 289, "target": 1, "amount": 3})
        self.assertEqual(g.p[0].energy, 10)
        g2 = game(V)
        ip.effect(g2, ip.Frame(g2.card(g2.vg(0)).abilities[0], 0, g2.vg(0), g2.inst[g2.vg(0)].cid, "auto"),
                  {"action": 289, "target": 1, "amount": 3})
        self.assertEqual(g2.p[0].energy, 0)       # vintage: no energy


class OneOrMore(unittest.TestCase):
    @covers(("cost", 22))
    def test_maple_soul_blast_one_or_more(self):
        """Maple #1 needs a '{i:27}-Thegrea' vanguard (never in these decks): its frame is run directly."""
        g = game(S)
        set_vg(g, 0, 12500)
        mp = put(g, 0, 2817, "FL")
        for cid in (5586, 363):                  # grades 1 and 2 in soul
            to(g, 0, cid, "soul")
        target = to(g, 0, 13073, "soul")         # grade 3 = 1 + 2
        main_of(g, 0)
        f = ip.Frame(g.ability_of(2817, 1), 0, mp, 2817, "auto")
        g.frames.append(f)
        settle(g, lambda g_, k, ms: next((m for m in ms if m[0] == "cost" and
                                          sorted(g_.card(u).grade for u in m[1]) == [1, 2]), None)
              if k == "ab_cost" else None)
        self.assertEqual(g.zone_of(target), "hand")
        self.assertEqual(g.zone_of(mp), "soul")


HIST_KINDS = sorted(k for k, h in ip.HISTORY_CONDS.items() if h["type"] is not None
                    and not ip.CONDITIONS.get(k, ("", ""))[0].startswith(("your", "this", "you")))


class HistoryConditions(unittest.TestCase):
    """The condition kinds that are one history_query in the exe (data/exe_history_conditions.json): a record of the
    queried type, with the record flags / source the query's flag bits ask for, turns the condition (or, negated, off)."""

    @staticmethod
    def frame(g):
        return ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")

    @covers(*[("condition", k) for k in HIST_KINDS])
    def test_every_history_kind(self):
        g = game(S)
        f = self.frame(g)
        for k in HIST_KINDS:
            h = ip.HISTORY_CONDS[k]
            c = {"kind": k, "count": 1, "count_compare": 1}          # row compare / count: ">= 1"
            g.p[0].turn_hist = []
            self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k} with no record")
            q = h["flags"] or 0
            fl = (1 if q & 8 else 0) | (2 if q & 0x10 else 0) | (4 if q & 0x20 else 0)
            src = (1 if q & 2 else 0, bool(q & 4), "set" if q & 0x80 else "unit")
            g.p[0].turn_hist = [(h["type"], 1, fl, src)]
            self.assertEqual(ip.condition(g, f, c), not h["neg"], f"kind {k} with a record of type {h['type']}")
            g.p[0].turn_hist = [(h["type"] + 1000, 1, fl, src)]
            self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k}: another type does not count")
            if q & 8:                                                 # by an ability: a battle record does not count
                g.p[0].turn_hist = [(h["type"], 1, 0, None)]
                self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k}: needs a record by an ability")

    @covers(*[("condition", k) for k, h in ip.FILTERED_HISTORY.items() if h["type"] is not None
              and not ip.CONDITIONS.get(k, ("", ""))[0].startswith(("your", "this", "you"))])
    def test_every_filtered_history_kind(self):
        """Kinds that call sub_1402e1ed0 (one record, filter pairs on the record's card or its source, owner's or
        opponent's list): a record passing every pair turns them on, one failing a pair does not."""
        g = game(S)
        f = self.frame(g)
        cards = list(DB["cards"].values())
        for k, h in sorted(ip.FILTERED_HISTORY.items()):
            if h["type"] is None or ip.CONDITIONS[k][0].startswith(("your", "this", "you")):
                continue
            who = 0 if h["player"] == "owner" else 1
            c = {"kind": k}
            q = h["flags"] or 0
            fl = (1 if q & 8 else 0) | (2 if q & 0x10 else 0) | (4 if q & 0x20 else 0)

            def fits(block):
                want = [(ft, fv) for b, ft, fv in h["pairs"] if b == block]
                return next(x.id for x in cards if all(ip.card_filter_ok(g, x, ft, fv) for ft, fv in want))
            src = (0 if not q & 2 else 1, bool(q & 4), "set" if q & 0x80 else "unit", fits("source"))
            g.p[0].turn_hist, g.p[1].turn_hist = [], []
            self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k} with no record")
            g.p[who].turn_hist = [(h["type"], fits("card"), fl, src)]
            self.assertEqual(ip.condition(g, f, c), not h["neg"], f"kind {k} with a matching record")
            if h["pairs"]:
                b, ft, fv = h["pairs"][0]
                bad = next(x.id for x in cards if not ip.card_filter_ok(g, x, ft, fv))
                rec = (h["type"], bad if b == "card" else fits("card"), fl, src if b == "card" else src[:3] + (bad,))
                g.p[who].turn_hist = [rec]
                self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k}: a record failing {b} filter {ft}={fv}")

    @covers(*[("condition", k) for k in ip.SUBJECT_HISTORY
              if ip.CONDITIONS[k][0].endswith("(count 0: any)")])
    def test_every_subject_history_kind(self):
        """Kinds that call sub_1402e1e70: the row's subject (here "same name as card X") filters the record's card or
        source; count 0 = any record, else <cmp> count."""
        g = game(S)
        f = self.frame(g)
        x = g.inst[g.p[0].deck[0]].cid
        y = next(c.id for c in DB["cards"].values() if c.name != g.db[x].name)
        for k, h in ip.SUBJECT_HISTORY.items():
            if not ip.CONDITIONS[k][0].endswith("(count 0: any)"):
                continue
            q = h["flags"] or 0
            fl = (1 if q & 8 else 0) | (2 if q & 0x10 else 0) | (4 if q & 0x20 else 0)
            cards = list(DB["cards"].values())
            consts = [(b, ft, fv) for b, ft, fv in h["pairs"] if ft != "subject"]
            x = next(c.id for c in cards if all(ip.card_filter_ok(g, c, ft, fv) for b, ft, fv in consts if b == "card"))
            y = next(c.id for c in cards if c.name != g.db[x].name
                     and all(ip.card_filter_ok(g, c, ft, fv) for b, ft, fv in consts if b == "card"))
            card_x = x
            src = (0, bool(q & 4), "set" if q & 0x80 else "unit",
                   next(c.id for c in cards if all(ip.card_filter_ok(g, c, ft, fv) for b, ft, fv in consts if b == "source")))
            block = next((b for b, ft, _ in h["pairs"] if ft == "subject"), None)
            c = {"kind": k, "subject": 1, "subject_value": x, "count": 1, "count_compare": 1}
            g.p[0].turn_hist = []
            self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k} with no record")
            rec_src = src[:3] + (x,) if block == "source" else src
            g.p[0].turn_hist = [(h["type"], card_x, fl, rec_src)]
            self.assertEqual(ip.condition(g, f, c), not h["neg"], f"kind {k} with a matching record")
            if block is not None:
                bad = (h["type"], y if block == "card" else card_x, fl, src[:3] + (y,) if block == "source" else src)
                g.p[0].turn_hist = [bad]
                self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k}: the subject filters the {block} card")

    @covers(*[("condition", k) for k in ip.PER_CARD_HISTORY
              if ip.CONDITIONS[k][0].startswith("the last card the selector finds")])
    def test_every_per_card_history_kind(self):
        """per_card_history: only records about the selector's last card (zone 0 = this unit) count."""
        g = game(S)
        main_of(g, 0)
        me = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        other = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        f = ip.Frame(g.card(me).abilities[0] if g.card(me).abilities else g.card(g.vg(0)).abilities[0], 0, me,
                     g.inst[me].cid, "auto")
        cards = list(DB["cards"].values())
        for k, h in ip.PER_CARD_HISTORY.items():
            if not ip.CONDITIONS[k][0].startswith("the last card the selector finds"):
                continue
            q = h["flags"] or 0
            fl = (1 if q & 8 else 0) | (2 if q & 0x10 else 0) | (4 if q & 0x20 else 0)
            consts = [(b, ft, fv) for b, ft, fv in h["pairs"] if ft != "subject"]
            card_c = next(c.id for c in cards if all(ip.card_filter_ok(g, c, ft, fv) for b, ft, fv in consts if b == "card"))
            src_c = next(c.id for c in cards if all(ip.card_filter_ok(g, c, ft, fv) for b, ft, fv in consts if b == "source"))
            src = (0, bool(q & 4), "set" if q & 0x80 else "unit", src_c)
            c = {"kind": k, "zone": 0, "subject": 0}
            g.p[0].turn_hist = [(h["type"], card_c, fl, src, other)]
            self.assertEqual(ip.condition(g, f, c), h["neg"], f"kind {k}: a record about another card")
            g.p[0].turn_hist = [(h["type"], card_c, fl, src, me)]
            self.assertEqual(ip.condition(g, f, c), not h["neg"], f"kind {k}: a record about this card")

    @covers(*[("condition", k) for k in ip.RESULT_CONDS
              if ip.CONDITIONS[k][0].startswith("this ability's results")])
    def test_every_result_list_kind(self):
        """Kinds that ask this ability's result list for one act type (sub_1402df470): on with it, off without or with
        another type (negated kinds the other way)."""
        g = game(S)
        f = self.frame(g)
        for k, h in ip.RESULT_CONDS.items():
            if not ip.CONDITIONS[k][0].startswith("this ability's results"):
                continue
            f.results = []
            self.assertEqual(ip.condition(g, f, {"kind": k}), h["neg"], f"kind {k} with no result")
            f.results = [(h["type"], None)]
            self.assertEqual(ip.condition(g, f, {"kind": k}), not h["neg"], f"kind {k} with result {h['type']:#x}")
            f.results = [(h["type"] + 0x100, None)]
            self.assertEqual(ip.condition(g, f, {"kind": k}), h["neg"], f"kind {k} with another result")

    def test_result_writers(self):
        """While an ability's cost / effect runs, the engine writes the acts' result types into its list."""
        g = game(S)
        main_of(g, 0)
        f = self.frame(g)
        g._res_frame = f
        try:
            g.soul_charge(0, 1)
            g.move(g.p[0].deck[-1], "hand")
            g.move(g.p[0].soul[-1], "drop")
            g.p[0].damage and setattr(g.inst[g.p[0].damage[0]], "face_down", True)
            g.counter_charge(0, 1)
        finally:
            g._res_frame = None
        types = [t for t, _u in f.results]
        self.assertIn(0x23, types)                                    # SoulCharge
        self.assertNotIn(0xE, types)                                  # a soul charge is not FightActPutSoul
        self.assertIn(0, types)                                       # AppendHand
        self.assertIn(0x25, types)                                    # soul -> drop: SoulBlast
        g.move(g.p[0].deck[-1], "hand")                               # outside an ability: nothing written
        self.assertEqual(len(f.results), len(types))

    def test_compare_and_count_from_the_row(self):
        g = game(S)
        f = self.frame(g)
        g.p[0].turn_hist = [(7, 1, 3, (0, False, "unit"))] * 2        # two of the opponent's rear-guards retired
        self.assertTrue(ip.condition(g, f, {"kind": 34, "count": 2, "count_compare": 1}))     # >= 2
        self.assertFalse(ip.condition(g, f, {"kind": 34, "count": 3, "count_compare": 1}))    # >= 3
        self.assertTrue(ip.condition(g, f, {"kind": 34, "count": 2, "count_compare": 5}))     # == 2
        self.assertTrue(ip.condition(g, f, {"kind": 108, "count": 3, "count_compare": 1}))    # 108 = not (>= 3)

    def test_writers(self):
        """Records the engine writes, with the flags of a cost / an effect / neither."""
        g = game(S)
        main_of(g, 0)
        opp = next(x for x in (g.p[1].hand + g.p[1].deck) if g.card(x).type == cdb.T_UNIT)
        g.move(opp, "circle", "FR")
        g._hist_ctx = (1 | 2, (0, True, "unit"))                     # as interp sets it while an effect resolves
        g.retire(opp, by=0)
        g._hist_ctx = None
        t0 = [r[0] for r in g.p[0].turn_hist]
        t1 = [r[0] for r in g.p[1].turn_hist]
        self.assertIn(7, t0)                                         # OpponentRearguardRetreat in the retirer's list
        self.assertIn(6, t1)                                         # SelfRearguardRetreat in the owner's
        self.assertIn(8, t0)
        self.assertIn(8, t1)                                         # Either: both lists
        rec = next(r for r in g.p[0].turn_hist if r[0] == 7)
        self.assertEqual(rec[2], 3)
        self.assertEqual(rec[3], (0, True, "unit"))
        self.assertEqual(ip.hist_count(g, 0, 7, 8 | 0x10 | 1 | 4), 1)  # by an ability's effect, your VC card
        self.assertEqual(ip.hist_count(g, 0, 7, 0x20), 0)               # not for a cost
        n = g.soul_charge(0, 2)
        self.assertEqual(sum(1 for r in g.p[0].turn_hist if r[0] == 3), n)
        self.assertEqual(sum(1 for r in g.p[0].turn_hist if r[0] == 70), n)
        g.persona_ride(0)
        self.assertIn(1, [r[0] for r in g.p[0].turn_hist])

    @covers(("action", 174))
    def test_remember_targets(self):
        """Action 174 keeps its targets for a later select on zone 0x3F (D-SS09/001 #0 step 0)."""
        g = game(S)
        main_of(g, 0)
        f = self.frame(g)
        ip.effect(g, f, {"action": 174, "target": 0x20001})           # your vanguard
        self.assertEqual(f.ctx["remembered"], [g.vg(0)])


def cid_of(code):
    return next(c.id for c in DB["cards"].values() if c.code == code)


class Statuses(unittest.TestCase):
    @covers(("action", 130), ("condition", 84))
    def test_friends(self):
        """DZ-LBT01/030 Ravana #0 (CONT RC): with another unit in its column, both become "Friends" (status 62); condition
        84 reads it, also from another CONT (the second CONT pass)."""
        g = game(S)
        main_of(g, 0)
        rav = put(g, 0, cid_of("DZ-LBT01/030"), "FL")
        f = ip.Frame(g.ability_of(g.inst[rav].cid, 0), 0, rav, g.inst[rav].cid, "cont")
        self.assertNotIn("friend", g.cont_flags(rav))
        self.assertFalse(ip.condition(g, f, {"kind": 84, "zone": 0}))
        mate = next(u for u in g.p[0].hand + g.p[0].deck if g.card(u).type == cdb.T_UNIT and g.card(u).grade <= 1)
        g.move(mate, "circle", "BL")
        g._cc = None
        self.assertIn("friend", g.cont_flags(rav))
        self.assertIn("friend", g.cont_flags(mate))
        self.assertTrue(ip.condition(g, f, {"kind": 84, "zone": 0}))
        g._cc = None
        g._in_cont, g._cont_pre = True, {rav: {"friend"}}           # read while CONTs apply: the previous pass's
        try:
            self.assertTrue(ip.condition(g, f, {"kind": 84, "zone": 0}))
        finally:
            g._in_cont, g._cont_pre = False, {}


class Skills(unittest.TestCase):
    @covers(("action", 19), ("action", 70))
    def test_granted_boost_and_intercept(self):
        """Actions 19 / 70 (statuses 13 GetBoost / 38 GetIntercept) give a unit Boost / Intercept: as an effect until its
        duration ends, and as a CONT while it holds."""
        g = game(S)
        main_of(g, 0)
        u = next(x for x in g.p[0].hand + g.p[0].deck
                 if g.card(x).type == cdb.T_UNIT and g.card(x).skill not in (cdb.SK_BOOST, cdb.SK_INTERCEPT))
        g.move(u, "circle", "FL")
        self.assertFalse(g.has_skill(u, cdb.SK_BOOST))
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [u]
        ip.effect(g, f, {"action": 19, "target": 0x1B0000, "duration": 1})
        ip.effect(g, f, {"action": 70, "target": 0x1B0000, "duration": 1})
        self.assertTrue(g.has_skill(u, cdb.SK_BOOST))
        self.assertTrue(g.has_skill(u, cdb.SK_INTERCEPT))
        g.inst[u].status = [s for s in g.inst[u].status if not 0 < s[1] <= g.turn]   # the end of the turn
        self.assertFalse(g.has_skill(u, cdb.SK_INTERCEPT))


class GBT01Codes(unittest.TestCase):
    """2026-11-13 (G-BT01): action 910 (extraturn.c), events 911 (gbt01.c) / 174 / 437 (retreat_events)."""

    def setUp(self):
        self._eng, self._gt = ip._ENGINE, ip._G_TEST
        ip._ENGINE = 152                         # the engine these codes need (10.6.149 / 10.6.152)
        ip._G_TEST = True                        # + the DD2_G_TEST pieces (ip.g_test: gc1.c / tleap.c / gpower.c)

    def tearDown(self):
        ip._ENGINE, ip._G_TEST = self._eng, self._gt

    def _fired(self, g):
        seen = []
        orig = g.fire

        def rec(event, subject, fsub=None, player=None, holders=None, **ctx):
            seen.append((event, player, holders))
            return orig(event, subject, fsub=fsub, player=player, holders=holders, **ctx)
        g.fire = rec
        return seen

    @covers(("action", 910))
    def test_extra_turn_queued(self):
        g = game(V)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        ip.effect(g, f, {"action": 910, "target": 0x210000})
        self.assertEqual(g.extra_turns, [0])

    @covers(("event", 174), ("event", 437))
    def test_retire_by_your_effect(self):
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.move(u, "circle", "FL")
        seen = self._fired(g)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        g._res_frame = f
        g.retire(u)
        g._res_frame = None
        self.assertIn((174, 0), [(e, p) for e, p, _h in seen])
        self.assertIn((437, 0), [(e, p) for e, p, _h in seen])

    @covers(("event", 911))
    def test_opponent_rear_guard_to_deck_bottom(self):
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.move(u, "circle", "FL")
        seen = self._fired(g)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        g._res_frame = f
        g.move(u, "deck_bottom")
        g._res_frame = None
        ev = [h for e, _p, h in seen if e == 911]
        self.assertTrue(ev)
        self.assertNotIn(g.vg(0), ev[0])          # "your OTHER cards": the effect's source does not react

    @covers(("condition", 140))
    def test_attack_hit_a_vanguard_this_battle(self):
        """retail condition 140 (0x14014d860; D-BT09/007, G-BT02/008's granted row): this battle hit a vanguard"""
        from vgsim import engine as eng
        g = game(V)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 140}))
        g.battle = eng.Battle("VC", g.vg(0), [("VC", g.vg(1))])
        g.battle.hits[g.vg(1)] = False
        self.assertFalse(ip.condition(g, f, {"kind": 140}))
        g.battle.hits[g.vg(1)] = True
        self.assertTrue(ip.condition(g, f, {"kind": 140}))

    @covers(("event", 254))
    def test_bound_by_your_effect(self):
        """retail event 254 (gate 0x1402d6155, effect source's owner; G-BT02/025 Harbinger Dracokid)"""
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        seen = self._fired(g)
        g._res_frame = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        g.move(u, "bind")
        g._res_frame = None
        self.assertIn((254, 0), [(e, p) for e, p, _h in seen])
        seen.clear()
        u2 = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.move(u2, "bind")                       # no effect running: no event
        self.assertNotIn(254, [e for e, _p, _h in seen])

    @covers(("condition", 1071), ("condition", 1072), ("condition", 1073))
    def test_rested_counts(self):
        """gc1.c (10.6.158 test build): 1071 the opponent's rested rear-guards, 1072 / 1073 your rested front / back row"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        units = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT][:3]
        opp = [x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT][:3]
        for u, pos in zip(units, ("FL", "BL", "BR")):
            g.move(u, "circle", pos)
            g.inst[u].rested = True
        for u, pos in zip(opp, ("FL", "FR", "BC")):
            g.move(u, "circle", pos)
            g.inst[u].rested = True
        g.inst[g.vg(0)].rested = True
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        for kind, n, want in ((1071, 3, True), (1071, 4, False), (1072, 2, True), (1072, 3, False), (1073, 2, True), (1073, 3, False)):
            self.assertEqual(ip.condition(g, f, {"kind": kind, "count": n, "count_compare": 1}), want, (kind, n))

    @covers(("condition", 1074))
    def test_previous_position_rc(self):
        """gc1.c (10.6.158 test build): 1074 = this card's previous position was an RC (bound from RC, not from hand / VC)"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        a, b = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT][:2]
        g.move(a, "circle", "FL")
        g.move(a, "bind")
        g.move(b, "hand")
        g.move(b, "bind")
        for u, want in ((a, True), (b, False)):
            f = ip.Frame(g.card(u).abilities[0] if g.card(u).abilities else g.card(g.vg(0)).abilities[0], 0, u, g.inst[u].cid, "auto")
            self.assertEqual(ip.condition(g, f, {"kind": 1074}, holder=u), want)

    @covers(("condition", 1075))
    def test_soul_to_drop_this_turn(self):
        """gc1.c (10.6.158 test build): 1075 = a card of yours went from your soul to the drop zone this turn"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 1075}))
        u = g.p[0].deck[-1]
        g.move(u, "soul")
        g.move(u, "drop")
        self.assertTrue(ip.condition(g, f, {"kind": 1075}))
        g.turn += 1
        self.assertFalse(ip.condition(g, f, {"kind": 1075}))

    @covers(("filter", 904), ("action", 915))
    def test_grade_relative_and_regard_chosen(self):
        """gc1.c (10.6.158 test build): filter 904 grade == select 0's card grade + value; action 915 regarded as that card"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        units = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT]
        g2 = next(x for x in units if g.card(x).grade == 2)
        g1 = next(x for x in units if g.card(x).grade == 1)
        g3 = next(x for x in units if g.card(x).grade == 3)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [g2]
        g.frames.append(f)
        try:
            self.assertEqual((ip.filter_ok(g, g1, 904, -1 & 0xFFFFFFFF), ip.filter_ok(g, g3, 904, -1 & 0xFFFFFFFF),
                              ip.filter_ok(g, g3, 904, 1)), (True, False, True))
        finally:
            g.frames.remove(f)
        ip.effect(g, f, {"action": 915, "target": 0x210000, "duration": 1})
        self.assertIn(g.card(g2).name, g.names(g.vg(0)))

    @covers(("filter", 909), ("action", 916))
    def test_legion_filter_and_lb5_as_lb4(self):
        """gc1.c (10.6.158 test build): filter 909 = a card with a Legion ACT; action 916 = LB5 counts as LB4 while that unit
        is on an RC"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT)
        self.assertEqual(ip.filter_ok(g, u, 909, 0), bool(g.card(u).text and "{ACT}{{VC}}:{i:5" in g.card(u).text))
        lb5 = next((a for c in DB["cards"].values() for a in c.abilities if a.keyword == 26 and a.active_kind == 1 and a.active_value == 5), None)
        if lb5 is None:
            self.skipTest("no LB5 row in the cache")
        for _ in range(4):
            g.move(g.p[0].deck[-1], "damage")
        self.assertFalse(g._gates_ok(lb5, 0, g.vg(0)))
        g.move(u, "circle", "FL")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, u, g.inst[u].cid, "auto")
        ip.effect(g, f, {"action": 916, "target": 0x210000})
        self.assertTrue(g._gates_ok(lb5, 0, g.vg(0)))
        g.move(u, "drop")
        self.assertFalse(g._gates_ok(lb5, 0, g.vg(0)))

    @covers(("filter", 910))
    def test_vc_name_filter(self):
        """gc1.c (10.6.158 test build): filter 910 = shares a name with your vanguard or its Legion mate"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        units = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT]
        picks = []
        for x in units:
            if not any(g.names(x) & g.names(y) for y in picks + [g.vg(0)]):
                picks.append(x)
        mate, other = picks[:2]
        same = next((x for x in units if g.names(x) & g.names(g.vg(0))), None)
        self.assertFalse(ip.filter_ok(g, mate, 910, 0))
        g.p[0].legion.append(g._new(g.inst[mate].cid, 0))
        self.assertEqual((ip.filter_ok(g, mate, 910, 0), ip.filter_ok(g, other, 910, 0)), (True, False))
        if same is not None:
            self.assertTrue(ip.filter_ok(g, same, 910, 0))

    @covers(("filter", 911))
    def test_face_down_filter(self):
        """gc1.c (10.6.158 test build): filter 911 = a face down card"""
        ip._ENGINE = 158
        g = game(V)
        u = g.p[1].deck[0]
        g.move(u, "bind")
        g.inst[u].face_down = True
        self.assertTrue(ip.filter_ok(g, u, 911, 0))
        g.inst[u].face_down = False
        self.assertFalse(ip.filter_ok(g, u, 911, 0))

    @covers(("condition", 1076))
    def test_heart_name_in_damage(self):
        """gc1.c (10.6.158 test build): condition 1076 = a face up damage card shares a name with your heart card"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        vc = g.vg(0)
        heart = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT and not g.names(x) & g.names(vc))
        g._remove_from_zones(heart)                             # as Game.stride: the heart under the VC unit
        g.p[0].heart.append(heart)
        g.inst[heart].zone, g.inst[heart].pos = "heart", vc
        ok = lambda: ip.condition(g, None, {"kind": 1076}, owner=0, holder=vc)
        same = g._new(g.inst[heart].cid, 0)
        g.move(same, "damage")
        g.inst[same].face_down = True
        self.assertFalse(ok())                                  # face down
        g.inst[same].face_down = False
        self.assertTrue(ok())
        g.inst[heart].pos = None                                # not under the vanguard: no heart
        self.assertFalse(ok())

    @covers(("action", 917))
    def test_not_retired_by_own_effects(self):
        """gc1.c (10.6.158 test build): action 917 = this unit is not retired by its owner's card effects (opponent's: yes)"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT)
        g.move(u, "circle", "FL")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, u, g.inst[u].cid, "auto")
        ip.effect(g, f, {"action": 917, "target": 0x210000, "duration": 1})
        g.retire(u, by=0)
        self.assertEqual(g.pos_of(u), "FL")
        g.retire(u, by=1)
        self.assertNotEqual(g.pos_of(u), "FL")

    @covers(("filter", 908))
    def test_previous_position_mask_filter(self):
        """gc1.c (10.6.158 test build): filter 908 = the previous position is in the mask (0x1000 damage zone, 0x7C an RC)"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        a, b = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT][:2]
        g.move(a, "damage")
        g.move(a, "circle", "FL")
        g.move(b, "circle", "BR")
        g.move(b, "drop")
        self.assertEqual((ip.filter_ok(g, a, 908, 0x1000), ip.filter_ok(g, a, 908, 0x7C)), (True, False))
        self.assertEqual((ip.filter_ok(g, b, 908, 0x1000), ip.filter_ok(g, b, 908, 0x7C)), (False, True))

    @covers(("filter", 907))
    def test_position_mask_filter(self):
        """gc1.c (10.6.158 test build): filter 907 = the current position is in the mask (0x50 right column, 0x28 left)"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        a, b = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT][:2]
        g.move(a, "circle", "FR")
        g.move(b, "circle", "BL")
        self.assertEqual((ip.filter_ok(g, a, 907, 0x50), ip.filter_ok(g, a, 907, 0x28)), (True, False))
        self.assertEqual((ip.filter_ok(g, b, 907, 0x50), ip.filter_ok(g, b, 907, 0x28)), (False, True))
        self.assertTrue(ip.filter_ok(g, g.vg(0), 907, 0x2))

    @covers(("filter", 906))
    def test_previous_row_filter(self):
        """gc1.c (10.6.158 test build): filter 906 = the card left a front row (1) / back row (2) RC"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        a, b = [x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT][:2]
        g.move(a, "circle", "FR")
        g.move(a, "drop")
        g.move(b, "circle", "BL")
        g.move(b, "drop")
        self.assertEqual((ip.filter_ok(g, a, 906, 1), ip.filter_ok(g, a, 906, 2)), (True, False))
        self.assertEqual((ip.filter_ok(g, b, 906, 1), ip.filter_ok(g, b, 906, 2)), (False, True))

    @covers(("event", 913))
    def test_your_rearguard_to_deck_by_your_effect(self):
        """gbt01.c (10.6.158 test build): event 913 when YOUR card's effect puts your rear-guard on the deck bottom; the
        opponent's card's effect is event 911 instead"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        seen = self._fired(g)
        u = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT)
        g.move(u, "circle", "FL")
        g._res_frame = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        g.move(u, "deck_bottom")
        g._res_frame = None
        self.assertIn(913, [e for e, _p, _h in seen])
        seen.clear()
        u2 = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT and x != u)
        g.move(u2, "circle", "FR")
        g._res_frame = ip.Frame(g.card(g.vg(1)).abilities[0], 1, g.vg(1), g.inst[g.vg(1)].cid, "auto")
        g.move(u2, "deck_bottom")
        g._res_frame = None
        self.assertNotIn(913, [e for e, _p, _h in seen])

    @covers(("event", 912))
    def test_power_increased_by_your_effect(self):
        """gpower.c (10.6.158 test build): event 912 when an effect of YOUR card raises this unit's power; not the opponent's,
        not a decrease"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        seen = self._fired(g)
        u = g.vg(0)
        for side, amount, fires in ((0, 3000, True), (1, 3000, False), (0, -3000, False)):
            seen.clear()
            src = g.vg(side)
            g._res_frame = ip.Frame(g.card(src).abilities[0], side, src, g.inst[src].cid, "auto")
            g.add_mod(u, "power", amount, g.turn)
            g._res_frame = None
            self.assertEqual(912 in [e for e, _p, _h in seen], fires, (side, amount))

    @covers(("event", 425))
    def test_opponent_unit_placed_by_effect(self):
        """retail event 425 (case 0x1402d5d47, gate opponent / your turn; G-CMB01/039 Elro): an opponent's unit placed on RC
        by a card's effect, not one called without an effect running"""
        g = game(V)
        main_of(g, 0)
        seen = self._fired(g)
        u = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g._res_frame = ip.Frame(g.card(g.vg(1)).abilities[0], 1, g.vg(1), g.inst[g.vg(1)].cid, "auto")
        g.call(u, "FL")
        g._res_frame = None
        self.assertIn(425, [e for e, _p, _h in seen])
        seen.clear()
        u2 = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.call(u2, "FR")                         # no effect running: no event
        self.assertNotIn(425, [e for e, _p, _h in seen])

    @covers(("action", 914), ("filter", 905))
    def test_time_leap_remember(self):
        """tleap.c (10.6.158, test build only): action 914 remembers select 0's cards; filter 905 matches only those"""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        units = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT][:2]
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [units[0]]
        self.assertFalse(ip.filter_ok(g, units[0], 905, 0))
        ip.effect(g, f, {"action": 914, "target": 0x1b0000})
        self.assertTrue(ip.filter_ok(g, units[0], 905, 0))
        self.assertFalse(ip.filter_ok(g, units[1], 905, 0))

    @covers(("action", 302))
    def test_plus_original_power_of_called(self):
        """action 302 (per_x case like 381; G-BT04/038 Scorpion mk II): + the original power of the cards this ability called"""
        g = game(V)
        main_of(g, 0)
        called = [x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT and g.card(x).power > 0][:2]
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.results += [(ip.RES_CALL, u) for u in called]
        before = g.power(g.vg(0))
        ip.effect(g, f, {"action": 302, "target": 0x210000, "duration": 1})
        self.assertEqual(g.power(g.vg(0)) - before, sum(g.card(u).power for u in called))

    @covers(("action", 119))
    def test_cannot_normal_call(self):
        """status 59 CannotNormalCall (action 119, G-CB01/020 Leyte): the card cannot be normal called to RC nor called to GC
        from hand (exe 0x14011cf65 tests it for both q+0x601 lists, gfix-engine-3 2026-11-21); calls by effects work"""
        g = game(V)
        main_of(g, 0)
        u = next(x for x in g.p[0].hand if g.card(x).type == cdb.T_UNIT)
        self.assertTrue(g.can_call(0, u, normal=True))
        g.add_status(u, "no_normal_call", None)
        self.assertFalse(g.can_call(0, u, normal=True))
        self.assertFalse(g.can_call(0, u, normal=False))   # the guard list
        g.call(u, "FL")                                    # an effect's call does not ask can_call
        self.assertEqual(g.pos_of(u), "FL")

    @covers(("action", 913))
    def test_minus_original_power_of_chosen(self):
        """geb01.c (10.6.158, G-EB01/004 Omega): the targets -(original power of select 0's first card)."""
        ip._ENGINE = 158
        g = game(V)
        main_of(g, 0)
        mine = next(x for x in g.p[0].deck if g.card(x).type == cdb.T_UNIT and g.card(x).power > 0)
        opp = next(x for x in g.p[1].deck if g.card(x).type == cdb.T_UNIT)
        g.move(mine, "circle", "FL")
        g.move(opp, "circle", "FL")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        before = g.power(opp)
        f.sel[0], f.sel[1] = [mine], [opp]                # select 0 = the card put into soul, targets = select 1
        ip.effect(g, f, {"action": 913, "target": 0x1c0000, "duration": 1})
        self.assertEqual(g.power(opp), before - g.card(mine).power)
        f.sel[0] = []
        ip.effect(g, f, {"action": 913, "target": 0x1c0000, "duration": 1})
        self.assertEqual(g.power(opp), before - g.card(mine).power)      # nothing chosen -> nothing


class CounterCharge(unittest.TestCase):
    @covers(("action", 6))
    def test_counter_charge_chosen(self):
        """Action 6 (FightActCounterCharge) turns the chosen face-down damage cards face up (result 0x2E)."""
        g = game(S)
        main_of(g, 0)
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        g.inst[d].face_down = True
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [d]
        g._res_frame = f
        ip.effect(g, f, {"action": 6, "target": 0x1B0000})
        g._res_frame = None
        self.assertFalse(g.inst[d].face_down)
        self.assertIn((0x2E, d), f.results)


class Discards(unittest.TestCase):
    @covers(("event", 372), ("event", 22), ("event", 363), ("event", 132), ("event", 377), ("event", 79))
    def test_discard_events(self):
        """discard_act: a card leaving the hand for the drop fires 372 (always), 22 / 363 (owner's turn), and 132 / 377 /
        79 by the owner's phase."""
        for phase, want in (("ride", 132), ("main", 377), ("battle", 79)):
            g = game(S)
            main_of(g, 0)
            g.phase = phase
            fired = []
            real = g.fire
            g.fire = lambda ev, subj, *a, **k: fired.append(ev) or real(ev, subj, *a, **k)
            g.move(g.p[0].hand[0], "drop")
            g.fire = real
            self.assertTrue({372, 22, 363, want} <= set(fired), (phase, fired))
            self.assertFalse({132, 377, 79} - {want} & set(fired), (phase, fired))
        g = game(S)
        main_of(g, 1)                                                 # the opponent's turn: only 372
        fired = []
        real = g.fire
        g.fire = lambda ev, subj, *a, **k: fired.append(ev) or real(ev, subj, *a, **k)
        g.move(g.p[0].hand[0], "drop")
        g.fire = real
        self.assertIn(372, fired)
        self.assertFalse({22, 363, 132, 377, 79} & set(fired))


class BattleEvents(unittest.TestCase):
    @staticmethod
    def capture(g):
        fired = []
        real = g.fire
        g.fire = lambda ev, subj, *a, **k: fired.append((ev, subj)) or real(ev, subj, *a, **k)
        return fired, real

    @covers(("event", 38))
    def test_beginning_of_battle_phase(self):
        g = game(S)
        main_of(g, 0)
        g.phase = "battle_start"
        fired, real = self.capture(g)
        g._phase_battle_start()
        g.fire = real
        self.assertIn((38, None), fired)

    @covers(("event", 147), ("event", 164), ("event", 361))
    def test_boosting_a_vanguard(self):
        g = game(S)
        main_of(g, 0)
        bu = next(u for u in g.p[0].hand + g.p[0].deck if g.card(u).skill == cdb.SK_BOOST)
        g.move(bu, "circle", "BC")
        g.phase, g.pending = "battle", (0, "attack", None)
        fired, real = self.capture(g)
        g.apply(("attack", "VC", "VC", True))
        g.fire = real
        evs = [e for e, s in fired if s == bu]
        for ev in (7, 41, 147, 164, 361):
            self.assertIn(ev, evs)

    @covers(("event", 85), ("event", 101), ("event", 173), ("event", 453))
    def test_rode_upon(self):
        g = game(S)
        main_of(g, 0)
        old = g.vg(0)
        new = next(u for u in g.p[0].hand + g.p[0].deck if g.card(u).is_unit and g.grade(u) == 3)
        fired, real = self.capture(g)
        g.phase = "battle"
        g.ride_effect(new, 0)
        g.fire = real
        evs = [e for e, s in fired if s == old]
        for ev in (5, 101, 173, 453):
            self.assertIn(ev, evs)
        self.assertNotIn(85, evs)

    def test_cont_during_the_battle_this_unit_boosted(self):
        """DZ-BT01/028 #0: CONT duration 0x60000 = while this unit is the battle's booster (duration_active case 6)."""
        g = game(S)
        main_of(g, 0)
        bu = put(g, 0, cid_of("DZ-BT01/028"), "BC")
        self.assertTrue(g._cont_duration_active(6, 0, bu) is False)
        g.phase, g.pending = "battle", (0, "attack", None)
        g.apply(("attack", "VC", "VC", True))
        self.assertTrue(g._cont_duration_active(6, 0, bu))
        self.assertTrue(g._cont_duration_active(5, 0, bu))           # the attacker is the vanguard

    @covers(("event", 23))
    def test_trigger_unit_revealed(self):
        g = game(S)
        main_of(g, 0)
        trig = next(u for u in g.p[0].deck if g.card(u).trigger_kind)
        g.p[0].deck.remove(trig)
        g.p[0].deck.append(trig)                                      # on top
        fired, real = self.capture(g)
        g._reveal(0, "drive")                                         # (drive checks only: act +0x19a bit 0)
        g.fire = real
        self.assertIn((23, trig), fired)


class CardRules(unittest.TestCase):
    @covers(("action", 231), ("action", 343))
    def test_ride_and_call_rules(self):
        """DZ-BT06/002 #0 (231): only ridden from a grade 3 card with name part 74; D-PR/888 #0 (343): never ridden,
        called only with a vanguard that has name part 125."""
        g = game(S)
        main_of(g, 0)
        only = take(g, 0, cid_of("DZ-BT06/002"))
        g.move(only, "hand")
        ok_vg = next((c.id for c in DB["cards"].values() if c.grade == 3 and c.is_unit
                      and cdb.has_name_part(c, 74, DB["name_parts"])), None)
        other_vg = next(c.id for c in DB["cards"].values() if c.grade == 3 and c.is_unit
                        and not cdb.has_name_part(c, 74, DB["name_parts"]))
        set_vg(g, 0, other_vg)
        self.assertFalse(g.can_ride(0, only))
        if ok_vg:
            set_vg(g, 0, ok_vg)
            self.assertTrue(g.can_ride(0, only))
        mate = take(g, 0, cid_of("D-PR/888"))
        g.move(mate, "hand")
        self.assertFalse(g.can_ride(0, mate))
        self.assertFalse(g.can_call(0, mate))
        vy = next((c.id for c in DB["cards"].values() if c.is_unit and cdb.has_name_part(c, 125, DB["name_parts"])
                   and c.id != g.inst[mate].cid), None)
        if vy:
            set_vg(g, 0, vy)
            self.assertTrue(g.can_call(0, mate))

    @covers(("action", 376), ("action", 363))
    def test_unmovable_and_granted_act(self):
        """D-BT09/T01 #0 (376): the token cannot move to another circle; BT06/059 #0 (363): with an Angel Feather
        vanguard the unit gets hidden ACT row 1."""
        g = game(S)
        main_of(g, 0)
        tok = put(g, 0, cid_of("D-BT09/T01"), "FL")
        g._cc = None
        self.assertIn("unmovable", g.cont_flags(tok))
        g.relocate(tok, "BL")
        self.assertEqual(g.pos_of(tok), "FL")
        g2 = game(V)
        main_of(g2, 0)
        u = put(g2, 0, cid_of("BT06/059"), "FR")
        af = next(c.id for c in DB["cards"].values() if c.is_unit and c.grade == 3 and c.clan == g2.card(u).clan)
        set_vg(g2, 0, af)
        g2._cc = None
        self.assertIn(("grant", g2.inst[u].cid, 1), g2.cont_flags(u))


class FightStates(unittest.TestCase):
    @covers(("action", 275), ("condition", 193), ("condition", 194))
    def test_unison_dress_state(self):
        """D-BT13/014 #0: "this unit is in the {i:35} state until end of this fight" (action 275, duration 3); 193 / 194
        read status 145 on the selector's card (your vanguard here)."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        c193, c194 = {"kind": 193, "zone": 0x20001}, {"kind": 194, "zone": 0x20001}
        self.assertFalse(ip.condition(g, f, c193))
        self.assertTrue(ip.condition(g, f, c194))
        f.holder = g.vg(0)
        ip.effect(g, f, {"action": 275, "target": 0x210000, "duration": 3})
        g.inst[g.vg(0)].status = [s for s in g.inst[g.vg(0)].status if not 0 < s[1] <= g.turn + 50]   # 50 turns later
        self.assertTrue(ip.condition(g, f, c193))
        self.assertFalse(ip.condition(g, f, c194))

    @covers(("action", 325), ("condition", 8))
    def test_counted_as_two_for_mythiarq(self):
        """DZ-BT03/080 #0 (action 325, amount 2) counts as two units for a "Mythiarq" card's condition 8."""
        g = game(S)
        main_of(g, 0)
        two = put(g, 0, cid_of("DZ-BT03/080"), "FL")
        g._cc = None
        myth = next(c for c in DB["cards"].values() if "Mythiarq" in c.name and c.abilities)
        f = ip.Frame(myth.abilities[0], 0, g.vg(0), myth.id, "auto")
        cond = {"kind": 8, "zone": 0x30001, "count": 2, "count_compare": 1}    # your rear-guards >= 2
        self.assertTrue(ip.condition(g, f, cond))
        other = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, other, cond))               # not a Mythiarq ability: one unit
        _ = two

    @covers(("action", 77))
    def test_cannot_ride_for_the_fight(self):
        """DZ-BT01/010: player status 44 CannotRide with (15, 112) = no card WITHOUT name part 112 can be ridden."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        u = next(x for x in g.p[0].hand + g.p[0].deck if g.card(x).is_unit and not cdb.has_name_part(g.card(x), 112, DB["name_parts"]))
        self.assertTrue(g.can_ride(0, u))
        ip.effect(g, f, {"action": 77, "target": 0x260001, "replace": 15, "replace_value": 112, "duration": 3})
        self.assertFalse(g.can_ride(0, u))


class PerX(unittest.TestCase):
    @covers(("action", 86), ("action", 304))
    def test_order_cards_in_bind(self):
        """D-BT03/109 Miscreant Beating #0: +5000 per face-up order card in your bind zone (per_x zone 0xA, criterion 9,
        face-up query flag); a face-down one does not count."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, cid_of("D-BT03/109"), "FL")
        base = g.power(u)
        orders = [c.id for c in DB["cards"].values() if c.type == cdb.T_ORDER][:3]
        for oc in orders[:2]:
            to(g, 0, oc, "bind")
        down = to(g, 0, orders[2], "bind")
        g.inst[down].face_down = True
        g._cc = None
        self.assertEqual(g.power(u) - base, 10000)
        f = ip.Frame(g.card(u).abilities[0], 0, u, g.inst[u].cid, "auto")
        before = g.power(u)
        ip.effect(g, f, {"action": 304, "target": 0x210000, "amount": 1, "amount2": 1000, "duration": 1})
        self.assertEqual(g.power(u) - before, 2000)

    @covers(("action", 418), ("action", 110), ("action", 274), ("action", 413))
    def test_set_orders_in_order_zone(self):
        """D-BT05/071 #0: during your turn +2000 per Set order in your order zone (criterion 11 = order kind 3)."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, cid_of("D-BT05/071"), "FL")
        base = g.power(u)
        sets = [c.id for c in DB["cards"].values() if c.type == cdb.T_SET_ORDER][:2]
        normal = next(c.id for c in DB["cards"].values() if c.type == cdb.T_ORDER)
        for sc in sets:
            to(g, 0, sc, "order_zone")
        to(g, 0, normal, "order_zone")
        g._cc = None
        self.assertEqual(g.power(u) - base, 4000)
        f = ip.Frame(g.card(u).abilities[0], 0, u, g.inst[u].cid, "auto")
        for a in (110, 274, 413):
            before = g.power(u)
            ip.effect(g, f, {"action": a, "target": 0x210000, "amount": 1, "amount2": 1000, "duration": 1})
            self.assertEqual(g.power(u) - before, 2000)


class OrderZone(unittest.TestCase):
    def test_order_zone_selectors(self):
        """Zone highs 0xA and 0x49 = your order zone (kind 5 zone 0x490001: "if your order zone has ...")."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 5, "zone": 0x490001}))
        to(g, 0, next(c.id for c in DB["cards"].values() if c.type == cdb.T_SET_ORDER), "order_zone")
        self.assertTrue(ip.condition(g, f, {"kind": 5, "zone": 0x490001}))
        self.assertEqual(len(ip.zone_cards(g, 0, 0xA0001, f, g.vg(0), None)), 1)


class Categories(unittest.TestCase):
    def test_order_category_and_race_filters(self):
        """Filter 6 = order category (World = 2, Prison = 1), filter 7 = race (master +0x30..+0x38)."""
        g = game(S)
        main_of(g, 0)
        world = to(g, 0, next(c.id for c in DB["cards"].values() if c.type == 10), "order_zone")
        prison = to(g, 0, next(c.id for c in DB["cards"].values() if c.type == 9), "order_zone")
        self.assertTrue(ip.filter_ok(g, world, 6, 2))
        self.assertFalse(ip.filter_ok(g, prison, 6, 2))
        self.assertTrue(ip.filter_ok(g, prison, 6, 1))
        unit = next(u for u in g.p[0].deck if g.card(u).races)
        self.assertTrue(ip.filter_ok(g, unit, 7, g.card(unit).races[0]))
        self.assertFalse(ip.filter_ok(g, unit, 7, 999))

    @covers(("action", 108), ("action", 400), ("action", 419))
    def test_worlds_in_order_zone(self):
        """D-BT06/027 Nuvorea #0: +2000 per World in your order zone (per_x 108: zone 0x2A, criterion 0xC = 2)."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, cid_of("D-BT06/027"), "FL")
        to(g, 0, next(c.id for c in DB["cards"].values() if c.type == 10), "order_zone")
        to(g, 0, next(c.id for c in DB["cards"].values() if c.type == 9), "order_zone")
        f = ip.Frame(g.card(u).abilities[0], 0, u, g.inst[u].cid, "auto")
        before = g.power(u)
        ip.effect(g, f, {"action": 108, "target": 0x210000, "amount": 1, "amount2": 2000, "duration": 2})
        self.assertEqual(g.power(u) - before, 2000)
        before = g.power(u)
        ip.effect(g, f, {"action": 400, "target": 0x210000, "amount": 1, "amount2": 2000, "duration": 2})
        ip.effect(g, f, {"action": 419, "target": 0x210000, "amount": 1, "amount2": 2000, "duration": 2})
        self.assertEqual(g.power(u) - before, 0)                      # no Sound System / category 0xF card here


def fired(g, code):
    return [s for s in g.standby if g.db[s["cid"]].code == code]


def find(test):
    return next(c.id for c in DB["cards"].values() if test(c))


class PutOrderZone(unittest.TestCase):
    @covers(("action", 84), ("event", 163), ("event", 13))
    def test_put_order_zone(self):
        """Action 84 (FightActPutOrderZone): the target goes into the order zone; DZ-BT01/062 Euryanthe #1 (event
        163, "when this card is put into your order zone") triggers."""
        g = game(S)
        main_of(g, 0)
        eury = to(g, 0, cid_of("DZ-BT01/062"), "hand")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        f.sel[0] = [eury]
        ip.effect(g, f, {"action": 84, "target": 0x1B0000})
        self.assertEqual(g.zone_of(eury), "order_zone")
        self.assertTrue(fired(g, "DZ-BT01/062"))

    @covers(("event", 20), ("event", 151), ("event", 262), ("event", 461), ("event", 380), ("event", 170),
            ("event", 275), ("event", 143))
    def test_order_zone_events(self):
        """The act's events: 20 a World (D-BT01/039 Cubisia on VC); 151 a Meteorite not from the drop zone (DZ-BT04/027
        Winona in drop); 262 this card during your turn (D-BT11/045 Trigent); 461 outside the battle phase (DZ-BT08/108
        Ymail); 380 your Set order (D-BT09/025 on RC); 170 a Research card (D-BT08/070); 275 a grade 2+ Set order
        (D-BT12/047); 143 only the Set order played from hand (D-BT06/008 in drop)."""
        g = game(S)
        main_of(g, 0)
        set_vg(g, 0, cid_of("D-BT01/039"))
        to(g, 0, find(lambda c: c.type == 10), "order_zone")
        self.assertTrue(fired(g, "D-BT01/039"))
        g.standby.clear()
        to(g, 0, cid_of("DZ-BT04/027"), "drop")
        meteor = find(lambda c: c.is_order and c.category == 6)
        to(g, 0, meteor, "order_zone")
        self.assertTrue(fired(g, "DZ-BT04/027"))
        g.standby.clear()
        m2 = to(g, 0, meteor, "drop")
        g.move(m2, "order_zone")
        self.assertFalse(fired(g, "DZ-BT04/027"))                       # from the drop zone: not 151
        g.standby.clear()
        to(g, 0, cid_of("D-BT11/045"), "order_zone")
        self.assertTrue(fired(g, "D-BT11/045"))
        g.standby.clear()
        g.tp = 1
        to(g, 0, cid_of("D-BT11/045"), "order_zone")
        self.assertFalse(fired(g, "D-BT11/045"))                        # opponent's turn
        g.tp = 0
        g.standby.clear()
        to(g, 0, cid_of("DZ-BT08/108"), "drop")
        to(g, 0, find(lambda c: c.is_order), "order_zone")
        self.assertTrue(fired(g, "DZ-BT08/108"))
        g.standby.clear()
        g.phase = "battle"
        to(g, 0, find(lambda c: c.is_order), "order_zone")
        self.assertFalse(fired(g, "DZ-BT08/108"))                       # battle phase
        g.phase = "main"
        g.standby.clear()
        put(g, 0, cid_of("D-BT09/025"), "FL")
        put(g, 0, cid_of("D-BT08/070"), "FR")
        put(g, 0, cid_of("D-BT12/047"), "BL")
        to(g, 0, find(lambda c: c.type == cdb.T_SET_ORDER and c.grade == 1 and c.category != 9), "order_zone")
        self.assertTrue(fired(g, "D-BT09/025"))
        self.assertFalse(fired(g, "D-BT08/070"))
        self.assertFalse(fired(g, "D-BT12/047"))                        # grade 1
        g.standby.clear()
        to(g, 0, find(lambda c: c.is_order and c.category == 9), "order_zone")
        self.assertTrue(fired(g, "D-BT08/070"))                         # a Research card
        g.standby.clear()
        to(g, 0, find(lambda c: c.type == cdb.T_SET_ORDER and c.grade >= 2), "order_zone")
        self.assertTrue(fired(g, "D-BT12/047"))
        g.standby.clear()
        to(g, 0, cid_of("D-BT06/008"), "drop")
        to(g, 0, find(lambda c: c.type == cdb.T_SET_ORDER), "order_zone")
        self.assertFalse(fired(g, "D-BT06/008"))                        # not played
        so = to(g, 0, find(lambda c: c.type == cdb.T_SET_ORDER), "order_area")
        g.standby.clear()
        g._played_order = so
        g.move(so, "order_zone")
        g._played_order = None
        self.assertTrue(fired(g, "D-BT06/008"))


SRC_CARDS = {31: ("D-BT02/009", 1), 48: ("D-BT03/016", 1), 69: ("D-BT04/026", 0), 122: ("D-PR/155", 1),
             131: ("D-PR/506", 1), 152: ("D-PR/248", 0), 202: ("D-PR/406", 1), 245: ("DZ-BT05/007", 1),
             301: ("DZ-BT10/002", 2), 312: ("DZ-BT01/062", 2), 356: ("DZ-LBT01/075", 1), 373: ("DZ-BT04/024", 1),
             385: ("DZ-BT11/007", 2), 399: ("DZ-BT05/053", 0)}


class SourceEvents(unittest.TestCase):
    def holder_in_zone(self, g, cid, ab):
        u = take(g, 0, cid)
        for z, pos in (("circle", "FL"), ("drop", None), ("order_zone", None), ("soul", None), ("hand", None)):
            g.move(u, z, pos)
            if g._zone_ok(ab, u):
                return u
        return u

    def vanguard_for(self, g, trig):
        """A vanguard passing the trigger's filter / grade (they read the effect source)."""
        pairs = [(trig["filter"], trig["filter_value"])] if trig.get("filters") else []
        if trig.get("filters", 0) >= 2:
            pairs.append((trig["filter2"], trig["filter2_value"]))
        hi = trig["event"] >> 16
        for c in sorted(DB["cards"].values(), key=lambda c: c.id):
            if not c.is_unit or (not pairs and not hi and c.grade != 3):
                continue
            vg = set_vg(g, 0, c.id)
            if ip.filters_ok(g, vg, pairs) and (not hi or ip.cmp(c.grade, hi, trig.get("grade", 0))):
                return vg
        self.fail("no vanguard passes the trigger")

    @covers(*[("event", e) for e in SRC_CARDS])
    def test_by_your_vanguards_ability(self):
        """Dispatcher case 0x1402d58ff (312: 0x1402d63c5): the event card is this card and the effect source (fsub) is
        your card on VC; the trigger's filter and grade read the source. A source on RC or none does not trigger."""
        for ev, (code, idx) in SRC_CARDS.items():
            with self.subTest(event=ev, card=code):
                g = game(S)
                main_of(g, 0)
                if ev == 312:
                    g.phase = "battle"
                c = DB["cards"][cid_of(code)]
                ab = c.abilities[idx]
                trig = next(t for t in ab.trig if t["event"] & 0xFFFF == ev)
                h = self.holder_in_zone(g, c.id, ab)
                vg = self.vanguard_for(g, trig)
                self.assertIsNone(g._trigger_check(ab, c.id, h, ev, h, vg, {}))
                rg = put(g, 0, g.inst[vg].cid, "FR")
                self.assertIsNotNone(g._trigger_check(ab, c.id, h, ev, h, rg, {}))
                self.assertIsNotNone(g._trigger_check(ab, c.id, h, ev, h, None, {}))
                if ev == 312:
                    g.phase = "main"
                    self.assertIsNotNone(g._trigger_check(ab, c.id, h, ev, h, vg, {}))

    @covers(("event", 76))
    def test_fire_sites(self):
        """The acts fire them with the running ability's holder as the source: put into soul from RC (48 / 373 / 356),
        {STAND} (69 / 245), retired (202 / 301; 122 for a cost)."""
        g = game(S)
        main_of(g, 0)
        incane = put(g, 0, cid_of("D-BT03/016"), "FL")
        vg = set_vg(g, 0, next(c.id for c in DB["cards"].values() if c.is_unit and c.grade == 3))
        g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        g.move(incane, "soul")
        self.assertTrue(fired(g, "D-BT03/016"))
        g.standby.clear()
        sparare = put(g, 0, cid_of("D-BT04/026"), "FR")
        g.inst[sparare].rested = True
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append(ev), real(ev, subject, fsub, player, **kw))
        try:
            g.stand(sparare)
        finally:
            g.fire = real
        self.assertIn(76, got)
        self.assertTrue(fired(g, "D-BT04/026"))
        g.standby.clear()
        grania = put(g, 0, cid_of("D-PR/155"), "BL")
        g.retire(grania)
        self.assertFalse(fired(g, "D-PR/155"))                          # not a cost
        grania = put(g, 0, cid_of("D-PR/155"), "BL")
        g._hist_ctx = (4, None)
        g.retire(grania)
        self.assertTrue(fired(g, "D-PR/155"))
        g._hist_ctx = g._res_frame = None

    @covers(("action", 190), ("event", 182), ("event", 183), ("event", 274))
    def test_operate(self):
        """Action 190 (FightActOperation): D-BT07/073 Freischutz's Operate AUTO (183) and D-BT07/007 Welstra #1 (182,
        "when you operate a Product") trigger; D-BT13/009 Berjina #1 (274: the event card is the source, "your other
        card") only when another card operated it; history 21 OperateSelfProduct."""
        g = game(S)
        main_of(g, 0)
        vg = set_vg(g, 0, cid_of("D-BT07/007"))
        berj = put(g, 0, cid_of("D-BT13/009"), "FL")
        fr = to(g, 0, cid_of("D-BT07/073"), "order_zone")
        g.standby.clear()
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        f.sel[0] = [fr]
        ip.effect(g, f, {"action": 190, "target": 0x1B0000})
        self.assertTrue(fired(g, "D-BT07/073"))
        self.assertTrue(fired(g, "D-BT07/007"))
        self.assertTrue(fired(g, "D-BT13/009"))
        self.assertEqual(ip.hist_count(g, 0, 21, 0, [], None), 1)
        g.standby.clear()
        f2 = ip.Frame(g.card(berj).abilities[0], 0, berj, g.inst[berj].cid, "auto")
        f2.sel[0] = [fr]
        ip.effect(g, f2, {"action": 190, "target": 0x1B0000})
        self.assertFalse(fired(g, "D-BT13/009"))                         # its own ability


class StatusActions(unittest.TestCase):
    def frame(self, g, i, u):
        return ip.Frame(g.card(u).abilities[0] if g.card(u).abilities else None, i, u, g.inst[u].cid, "auto")

    @covers(("action", 54), ("action", 46))
    def test_back_intercept_and_guardian_lower_limit(self):
        """54 (status 26): a back-row unit with Intercept may intercept; 46 (player status 22, target low 0xE = the
        opponent): hand guardians only two or more at the same time ("done" waits for the second)."""
        g = game(S)
        main_of(g, 0)
        icp = put(g, 1, find(lambda c: c.is_unit and c.skill == cdb.SK_INTERCEPT and c.grade == 2), "BL")
        f1 = self.frame(g, 1, g.vg(1))
        f1.sel[0] = [icp]
        ip.effect(g, f1, {"action": 54, "target": 0x1B0000, "duration": 1})
        f0 = self.frame(g, 0, g.vg(0))
        ip.effect(g, f0, {"action": 46, "target": 0x26000E, "amount": 2, "duration": 1})
        self.assertEqual(g.guard_min(1), 2)
        for u in list(g.p[1].hand):
            g.move(u, "drop")
        w1 = to(g, 1, find(lambda c: c.is_unit and c.grade == 1 and c.shield), "hand")
        w2cid = find(lambda c: c.is_unit and c.grade == 1 and c.shield and c.id != g.inst[w1].cid)
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        self.assertEqual(g.pending[1], "guard")
        moves = g.legal_moves()
        self.assertIn(("intercept", "BL"), moves)
        self.assertNotIn(("guard", w1), moves)                          # one card in hand: cannot call
        w2 = to(g, 1, w2cid, "hand")
        moves = g.legal_moves()
        self.assertIn(("guard", w1), moves)
        g.apply(("guard", w1))
        self.assertNotIn(("done",), g.legal_moves())                    # the second must follow
        g.apply(("guard", w2))
        self.assertIn(("done",), g.legal_moves())

    @covers(("action", 118))
    def test_cannot_be_retired_by_opponent(self):
        g = game(S)
        main_of(g, 0)
        u = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f1 = self.frame(g, 1, g.vg(1))
        f1.sel[0] = [u]
        ip.effect(g, f1, {"action": 118, "target": 0x1B0000, "duration": 4})
        g.retire(u, by=0)
        self.assertEqual(g.pos_of(u), "FL")
        g.retire(u, by=1)
        self.assertEqual(g.zone_of(u), "drop")

    @covers(("action", 93))
    def test_rear_guard_drive_check(self):
        """93 (status 52 DriveCheck): the rear-guard attacker performs drive checks."""
        g = game(S)
        main_of(g, 0)
        rg = put(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.drive == 2), "FL")
        f = self.frame(g, 0, rg)
        f.holder = rg
        ip.effect(g, f, {"action": 93, "target": 0x210000, "duration": 1})
        to_battle(g)
        g.log_lines = []
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        finish_battle(g)
        self.assertTrue(any("drive: 2 check(s)" in ln for ln in g.log_lines), g.log_lines[-12:])

    @covers(("action", 187), ("action", 188), ("action", 240))
    def test_set_critical_drive_and_power_per_grade(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = self.frame(g, 0, vg)
        ip.effect(g, f, {"action": 187, "target": 0x210000, "amount": 2, "duration": 1})
        ip.effect(g, f, {"action": 188, "target": 0x210000, "amount": 1, "duration": 1})
        self.assertEqual(g.crit(vg), 2)
        self.assertEqual(g.drive(vg), 1)
        g3 = to(g, 0, find(lambda c: c.is_unit and c.grade == 3), "drop")
        f.sel[0] = [g3]
        before = g.power(vg)
        ip.effect(g, f, {"action": 240, "target": 0x210000, "amount": 1, "amount2": 5000, "duration": 1})
        self.assertEqual(g.power(vg) - before, 15000)                     # Tremendous Cannonranger: 5000 per grade

    @covers(("action", 246))
    def test_this_card_becomes(self):
        """246 (status 124): D-PR/555 is "Relation Weaver, Petralka" in the deck ({Deck}); DZ-SS11/026 is "Soul Saver
        Dragon" anywhere."""
        g = game(S)
        main_of(g, 0)
        lys = take(g, 0, cid_of("D-PR/555"))
        self.assertEqual(g.names(lys), {"Relation Weaver, Petralka"})
        g.move(lys, "hand")
        self.assertEqual(g.names(lys), {g.card(lys).name})
        vyr = to(g, 0, cid_of("DZ-SS11/026"), "drop")
        self.assertEqual(g.names(vyr), {"Soul Saver Dragon"})


class AttackEvents(unittest.TestCase):
    def events(self, g, i, atk, apos, booster=None):
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, player, fsub))
        try:
            b = type("B", (), {"booster": booster})()
            g._attack_events(i, atk, apos, b)
        finally:
            g.fire = real
        return got

    @covers(*[("event", e) for e in (15, 302, 374, 25, 150, 178, 50, 452, 62, 83, 36, 55, 86, 358, 286, 381, 455,
                                     118, 149, 278, 63, 46, 434, 93, 65, 84, 248, 370, 267, 59, 244, 339, 398, 111,
                                     375)])
    def test_attack_declared_events(self):
        """attack_declared_events 0x1400cdad0: which events a vanguard / rear-guard / back-center / grade 0 / boosted
        attacker fires (15 and 374 to both players); D-BT01/026 ("when your vanguard attacks", 25) triggers."""
        g = game(S)
        main_of(g, 0)
        vg = set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and any(a.keyword == 20 for a in c.abilities)))
        ev = self.events(g, 0, vg, "VC")
        codes = [e for e, _p, _f in ev]
        for e in (15, 374, 25, 150, 178, 50, 452, 149, 63, 46, 434):
            self.assertIn(e, codes)
        self.assertIn((15, 1, None), ev)
        self.assertIn((374, 1, None), ev)
        for e in (62, 83, 36, 55, 86, 358, 118, 302):   # 302 = a DOMINATED attacker only (test_dominated_302_20261127)
            self.assertNotIn(e, codes)
        g0 = put(g, 0, find(lambda c: c.is_unit and c.grade == 0), "BC")
        bst = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        codes = [e for e, _p, _f in self.events(g, 0, g0, "BC", booster=bst)]
        for e in (62, 83, 36, 55, 86, 358, 286, 381, 455, 118):
            self.assertIn(e, codes)
        for e in (25, 150, 149):
            self.assertNotIn(e, codes)
        g.add_status(g0, "unison_dress", g.turn)
        self.assertIn(278, [e for e, _p, _f in self.events(g, 0, g0, "BC")])
        ovg = g.vg(1)
        t3 = set_vg(g, 1, find(lambda c: c.is_unit and c.grade == 3))
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, subject, fsub, player))
        try:
            b = type("B", (), {"booster": None, "targets": [("VC", t3)]})()
            g._attack_events(0, g0, "BC", b)
        finally:
            g.fire = real
        codes = {e for e, *_ in got}
        for e in (93, 65, 84, 248, 370, 267, 59, 244, 339, 398, 111):
            self.assertIn(e, codes)
        self.assertNotIn(375, codes)                                    # a rear-guard attacker
        self.assertIn((59, t3, None, 1), got)
        got.clear()
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._attack_events(0, vg, "VC", type("B", (), {"booster": None, "targets": [("VC", t3)]})())
        finally:
            g.fire = real
        self.assertIn(375, got)
        put(g, 0, cid_of("D-BT01/026"), "FR")
        g.standby.clear()
        g._attack_events(0, vg, "VC", type("B", (), {"booster": None})())
        self.assertTrue(fired(g, "D-BT01/026"))


PLACED = (68, 133, 438, 74, 51, 258, 465, 137, 338, 443, 198, 195, 243, 260, 234, 273, 439, 442, 77, 238, 251, 429, 87,
          161, 157, 190, 196, 102, 220, 223, 261, 103, 61, 175, 109, 456, 197, 214, 252, 52, 335, 116, 159, 114, 432,
          365)


class PlacedEvents(unittest.TestCase):
    def events(self, g, uid, pos, origin):
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._rc_placed_events(uid, 0, pos, origin)
        finally:
            g.fire = real
        return got

    @covers(*[("event", e) for e in PLACED])
    def test_rc_placed_events(self):
        """sub_140315350: the events of a unit placed on RC by previous position, circle, turn, phase and effect source."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        ev = self.events(g, u, "FL", "hand")                       # a normal call from hand in your main phase
        for e in (133, 438, 74, 439, 103, 251, 429, 61, 175, 252, 52, 335, 116, 159, 114, 432, 68):
            self.assertIn(e, ev)
        for e in (87, 102, 77, 109):
            self.assertNotIn(e, ev)
        vg = g.vg(0)
        g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        g.phase = "battle"
        all_ev = set()
        for pos, origin in (("BC", "drop"), ("BL", "soul"), ("BR", "bind"), ("FR", "deck")):
            all_ev |= set(self.events(g, u, pos, origin))
        for e in (51, 258, 465, 137, 338, 443, 198, 195, 243, 260, 234, 273, 442, 77, 87, 161, 157, 190, 196, 102,
                  220, 223, 261, 109, 456, 197, 365):
            self.assertIn(e, all_ev)
        self.assertNotIn(252, all_ev)                              # battle phase
        g.phase = "ride"
        self.assertIn(214, self.events(g, u, "FL", "deck"))
        g.phase = "main"
        self.assertIn(238, self.events(g, u, "FL", "order_zone"))
        g._res_frame = None
        g.standby.clear()                                          # a real card: D-BT05/080 #0 (102, "placed on RC by
        h = to(g, 0, cid_of("D-BT05/080"), "hand")                # a card's ability")
        g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        g.call(h, "FR", by=0)
        g._res_frame = None
        self.assertTrue(fired(g, "D-BT05/080"))


class VanguardPlacedEvents(unittest.TestCase):
    @covers(*[("event", e) for e in (145, 184, 282, 277, 42, 321, 379, 404, 371, 82, 426, 341)])
    def test_vc_placed_events(self):
        """vanguard_placed_events 0x140315b80: a ride from a grade 3 {i:35} vanguard to a grade 3 from the deck in your
        battle phase fires the whole list; D-BT06/032 (145, "placed by riding from a grade 3") triggers."""
        g = game(S)
        main_of(g, 0)
        old = set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3))
        g.add_status(old, "unison_dress", g.turn)
        put(g, 0, cid_of("D-BT06/032"), "FL")
        new = take(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.id != g.inst[old].cid))
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, subject, fsub)), real(ev, subject, fsub, player, **kw))
        g.phase = "battle"
        try:
            g._place_vg(0, new, old)
        finally:
            g.fire = real
        codes = {e for e, _s, _f in got}
        for e in (145, 184, 282, 277, 42, 321, 379, 404, 371, 82, 426):
            self.assertIn(e, codes)
        self.assertIn((145, old, None), got)                         # the old vanguard is the event card
        self.assertIn((282, new, old), got)
        self.assertTrue(fired(g, "D-BT06/032"))
        g.phase = "ride"
        got.clear()
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._vc_placed_events(0, new, None, "hand")
        finally:
            g.fire = real
        self.assertIn(341, got)
        self.assertNotIn(321, got)


class CloseStepEvents(unittest.TestCase):
    def events(self, g, i, b):
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, subject, fsub, player))
        try:
            g._close_events(i, b)
        finally:
            g.fire = real
        return got

    @covers(*[("event", e) for e in (130, 221, 318, 129, 158, 37, 167, 290, 304, 417, 299, 121, 160, 107, 347,
                                     305, 49)])
    def test_close_step_events(self):
        """close_step_events 0x1400cffd0: a boosted vanguard attack that hit the vanguard, and a back-center rear-guard
        attack on a rear-guard that did not hit."""
        from vgsim.engine import Battle
        g = game(S)
        main_of(g, 0)
        vg, ovg = g.vg(0), g.vg(1)
        bst = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "BC")
        b = Battle("VC", vg, [("VC", ovg)])
        b.booster, b.hits = bst, {ovg: True}
        ev = self.events(g, 0, b)
        codes = {e for e, *_ in ev}
        for e in (129, 158, 37, 123, 167, 417, 299, 121, 21, 107, 347):
            self.assertIn(e, codes)
        for e in (130, 357, 221, 318, 49, 290, 304, 305, 160):
            self.assertNotIn(e, codes)
        self.assertIn((417, ovg, vg, None), ev)                         # the attacked unit, the attacker as source
        self.assertIn((299, vg, ovg, None), ev)
        atk = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FL")
        tgt = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        b = Battle("BC", atk, [("FL", tgt)])
        b.booster, b.hits = None, {tgt: False}
        codes = {e for e, *_ in self.events(g, 0, b)}
        for e in (130, 357, 221, 318, 49, 290, 304):
            self.assertIn(e, codes)
        for e in (129, 37, 167, 305, 121, 107):
            self.assertNotIn(e, codes)
        b = Battle("VC", vg, [("VC", ovg)])
        b.booster, b.hits = None, {ovg: False}
        codes = {e for e, *_ in self.events(g, 0, b)}
        self.assertIn(305, codes)
        b.booster = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "BR")
        b2 = Battle("FR", atk, [("VC", ovg)])
        b2.booster, b2.hits = b.booster, {ovg: False}
        self.assertIn(160, {e for e, *_ in self.events(g, 0, b2)})


class SoulAndOrderEvents(unittest.TestCase):
    def events(self, g, fn):
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            fn()
        finally:
            g.fire = real
        return got

    @covers(*[("event", e) for e in (445, 191, 403, 138, 222, 281, 427, 331, 201, 259, 264, 203, 212, 368)])
    def test_put_soul_events(self):
        """FightActPutSoul sub_140335670 by origin, turn, phase and effect source; 445 for every unit leaving the RC."""
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        ev = self.events(g, lambda: g.move(u, "soul"))
        for e in (445, 356, 191, 403, 138, 222, 281, 427, 201, 259, 264, 203):
            self.assertIn(e, ev)
        for e in (331, 212, 368):
            self.assertNotIn(e, ev)
        g._res_frame = None
        g.phase = "battle"
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FR")
        ev = self.events(g, lambda: g.move(u, "soul"))
        self.assertIn(331, ev)
        self.assertNotIn(191, ev)                                     # no effect source
        d = take(g, 0, find(lambda c: c.is_unit and c.grade == 2))
        ev = self.events(g, lambda: g.move(d, "soul"))
        for e in (212, 368, 203):
            self.assertIn(e, ev)
        self.assertNotIn(445, ev)
        r = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "BL")
        self.assertIn(445, self.events(g, lambda: g.move(r, "hand")))

    @covers(("event", 72), ("event", 349), ("event", 98), ("event", 236))
    def test_play_order_events(self):
        """FightActAbilityPlayOrder sub_1403243a0: 72 / 349 (your turn) for every order, 98 / 236 for a normal one."""
        g = game(S)
        main_of(g, 0)
        o = to(g, 0, find(lambda c: c.order_kind == 1 and any(a.kind == 4 for a in c.abilities)), "hand")
        ev = self.events(g, lambda: g._do_main(0, ("order", o), None))
        for e in (72, 349, 98, 236):
            self.assertIn(e, ev)


class ContDurations(unittest.TestCase):
    @covers(("duration", 0x20000), ("duration", 0xA0000), ("duration", 0x70000))
    def test_cont_durations(self):
        """duration_active 0x1403186c0 high words: 2 this card is the attacker, 10 the opponent's turn (not the end
        phase), 7 this card attacks while boosted."""
        from vgsim.engine import Battle
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        self.assertFalse(g._cont_duration_active(2, 0, vg))
        g.battle = Battle("VC", vg, [("VC", g.vg(1))])
        self.assertTrue(g._cont_duration_active(2, 0, vg))
        self.assertFalse(g._cont_duration_active(7, 0, vg))
        g.battle.booster = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "BC")
        self.assertTrue(g._cont_duration_active(7, 0, vg))
        g.battle = None
        self.assertFalse(g._cont_duration_active(10, 0, vg))
        g.tp = 1
        self.assertTrue(g._cont_duration_active(10, 0, vg))
        g.phase = "end"
        self.assertFalse(g._cont_duration_active(10, 0, vg))


class MoreConditions(unittest.TestCase):
    @covers(("condition", 49), ("condition", 85), ("condition", 86), ("condition", 100), ("condition", 152),
            ("condition", 161), ("condition", 282))
    def test_conditions(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 1))
        set_vg(g, 1, find(lambda c: c.is_unit and c.grade == 3))
        vg = g.vg(0)
        f.holder = vg
        self.assertTrue(ip.condition(g, f, {"kind": 49, "zone": 0x20001, "count_compare": 4}))   # 1 < 3
        self.assertFalse(ip.condition(g, f, {"kind": 49, "zone": 0x20001, "count_compare": 1}))
        clan = g.card(vg).clan
        self.assertTrue(ip.condition(g, f, {"kind": 85, "zone": 0x20001, "count": clan}))
        self.assertFalse(ip.condition(g, f, {"kind": 85, "zone": 0x20001, "count": clan + 1}))
        g.hist(0, 27, vg, 0)
        g.hist(0, 27, vg, 0)
        self.assertTrue(ip.condition(g, f, {"kind": 86, "zone": 0x210000, "count": 2, "count_compare": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 86, "zone": 0x210000, "count": 3, "count_compare": 1}))
        for gr in (0, 1, 2):
            to(g, 0, find(lambda c, gr=gr: c.is_unit and c.grade == gr), "soul")
        n = len({g.grade(u) for u in g.p[0].soul})
        self.assertTrue(ip.condition(g, f, {"kind": 100, "zone": 0x80001, "count": n, "count_compare": 5}))
        self.assertFalse(ip.condition(g, f, {"kind": 152}))
        g.phase = "battle"
        self.assertTrue(ip.condition(g, f, {"kind": 152}))
        g.phase = "main"
        rg = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f.holder = rg
        self.assertFalse(ip.condition(g, f, {"kind": 161, "zone": 0x210000}))
        g.p[0].markers["FL"] = [7533]
        self.assertTrue(ip.condition(g, f, {"kind": 161, "zone": 0x210000, "subject": 1, "subject_value": 7533}))
        self.assertFalse(ip.condition(g, f, {"kind": 161, "zone": 0x210000, "subject": 1, "subject_value": 1}))
        g3 = take(g, 0, find(lambda c: c.is_unit and c.grade == 3))
        f.ctx["revealed"] = [g3]
        self.assertTrue(ip.condition(g, f, {"kind": 282, "subject": 22, "subject_value": 3}))   # grade == 3
        self.assertFalse(ip.condition(g, f, {"kind": 282, "subject": 22, "subject_value": 2}))


class ClansAndLows(unittest.TestCase):
    @covers(("action", 318), ("zone low", 0x53), ("zone low", 0x96), ("zone low", 0x90), ("zone low", 0x32))
    def test_only_clan_and_lows(self):
        """318: DZ-BT03/023 is only from Narukami (12) while you have a vanguard with only Narukami; lows 0x53 (only one
        clan), 0x96 (face down: the ride deck), 0x90 (face up, same name as this card), 0x32 (other Friends)."""
        g = game(S)
        main_of(g, 0)
        spark = to(g, 0, cid_of("DZ-BT03/023"), "hand")
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.clan == 12))
        self.assertEqual(g.only_clan(spark), 12)
        self.assertTrue(ip.filter_ok(g, spark, 16, 12))
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.clan not in (0, 12)))
        self.assertIsNone(g.only_clan(spark))
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        self.assertEqual(ip.zone_cards(g, 0, 0x20053, f, vg, None), [vg])
        rd = take(g, 0, find(lambda c: c.is_unit and c.grade == 3))
        g.move(rd, "ride_deck")
        self.assertIn(rd, ip.zone_cards(g, 0, 0xB0096, f, vg, None))
        rg = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        b = to(g, 0, g.inst[rg].cid, "bind")
        self.assertIn(b, ip.zone_cards(g, 0, 0x90090, f, rg, None))
        g.inst[b].face_down = True
        self.assertNotIn(b, ip.zone_cards(g, 0, 0x90090, f, rg, None))
        fr = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FR")
        g.add_status(fr, "friend", g.turn)
        self.assertEqual(ip.zone_cards(g, 0, 0x10032, f, rg, None), [fr])


class Prison(unittest.TestCase):
    @covers(("action", 24))
    def test_imprison(self):
        """Action 24: the opponent's rear-guard goes into your Prison (zone high 0x11) only while your order zone has a
        Prison; result 5 for conditions 48 / 230."""
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        rg = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f.sel[0] = [rg]
        g._res_frame = f
        ip.effect(g, f, {"action": 24, "target": 0x1B0000})
        self.assertEqual(g.pos_of(rg), "FL")                          # no Prison: nothing happens
        to(g, 0, find(lambda c: c.is_order and c.category == 1), "order_zone")
        ip.effect(g, f, {"action": 24, "target": 0x1B0000})
        g._res_frame = None
        self.assertEqual(g.zone_of(rg), "prison")
        self.assertEqual(ip.zone_cards(g, 0, 0x110001, f, vg, None), [rg])
        self.assertIn((5, rg), f.results)
        g.move(rg, "drop")                                            # leaves the Prison for its owner's drop
        self.assertIn(rg, g.p[1].drop)
        self.assertEqual(g.p[0].prison, [])


class AbilityZones(unittest.TestCase):
    @covers(("zone high", 0x3B), ("zone high", 0x61), ("zone high", 0x7F))
    def test_ability_zones(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        new = to(g, 0, find(lambda c: c.is_unit and c.grade == 3), "hand")
        f.sel[0] = [new]
        ip.effect(g, f, {"action": 132, "target": 0x1B0000})
        self.assertEqual(ip.zone_cards(g, 0, 0x3B0000, f, vg, None), [new])
        self.assertEqual(ip.zone_cards(g, 0, 0x7F0001, f, vg, None), [new])
        s1 = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "drop")
        f.ctx["paid_by_type"] = [(2, [s1]), (1, [g.p[0].deck[0]])]
        self.assertEqual(ip.zone_cards(g, 0, 0x610000, f, vg, None), [s1])


class SelectModes(unittest.TestCase):
    @covers(("select mode", 27))
    def test_different_names(self):
        """Mode 27 (DZ-BT01/141 "three of your rear-guards with different card names"): a second card with a name already
        chosen is not offered."""
        g = game(S)
        main_of(g, 0)
        cid = find(lambda c: c.is_unit and c.grade == 1)
        a = put(g, 0, cid, "FL")
        b = g._new(cid, 0)
        g.p[0].deck.insert(0, b)
        g.inst[b].zone = "deck"
        g.move(b, "circle", "FR")
        c = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "BL")
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        s = {"zone": 0x30001, "number": 0x3001B}
        st = {"selects": [s], "effects": [], "costs": [], "conditions": []}
        f.picks = [a]
        self.assertTrue(ip._do_select(g, f, st, s))                     # only c is left: taken, then nothing more
        self.assertEqual(f.sel[0], [a, c])


class ModConditions(unittest.TestCase):
    @covers(("condition", 1000), ("condition", 1001), ("condition", 1009), ("condition", 1010), ("condition", 1011),
            ("action", 445))
    def test_mod_conditions(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 1000, "subject": 63}))       # no Discard record yet
        self.assertTrue(ip.condition(g, f, {"kind": 1001, "subject": 63}))
        g.hist(0, 63, g.p[0].hand[0], 0)
        self.assertTrue(ip.condition(g, f, {"kind": 1000, "subject": 63}))
        self.assertFalse(ip.condition(g, f, {"kind": 1000, "subject": 63, "count": 2, "count_compare": 1}))
        self.assertTrue(ip.condition(g, f, {"kind": 1011}))
        g.tp = 1
        self.assertFalse(ip.condition(g, f, {"kind": 1011}))
        g.tp = 0
        self.assertFalse(ip.condition(g, f, {"kind": 1009}))
        self.assertTrue(ip.condition(g, f, {"kind": 1010}))
        set_vg(g, 0, cid_of("DZ-BT10/013"))                         # CONT: three rear-guards with name part 197,
        part = [c.id for c in DB["cards"].values() if c.is_unit and cdb.has_name_part(c, 197, g.parts)]   # your turn
        for pos in ("FL", "FR", "BL"):
            put(g, 0, part[0], pos)
        g._cc = None
        self.assertTrue(ip.condition(g, f, {"kind": 1009}))
        self.assertFalse(ip.condition(g, f, {"kind": 1010}))


class MiscActions(unittest.TestCase):
    @covers(("action", 164), ("action", 182), ("action", 45), ("action", 367), ("event", 397), ("event", 134),
            ("zone high", 0x36))
    def test_misc(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        a = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        b = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "BL")
        f = ip.Frame(g.card(a).abilities[0] if g.card(a).abilities else None, 0, a, g.inst[a].cid, "auto")
        f.sel[0] = [b]
        ip.effect(g, f, {"action": 182, "target": 0x1B0000})               # this unit <-> the target
        self.assertEqual((g.pos_of(a), g.pos_of(b)), ("BL", "FL"))
        d = to(g, 0, find(lambda c: c.is_unit), "drop")
        f.sel[0] = [d]
        ip.effect(g, f, {"action": 164, "target": 0x1B0000})
        self.assertEqual(g.zone_of(d), "removed")
        for _ in range(3):
            to(g, 0, find(lambda c: c.is_unit and c.grade == 0), "soul")
        n = len(g.p[0].soul)
        before = g.power(a)
        ip.effect(g, f, {"action": 45, "target": 0x210000, "amount": 3, "amount2": 2000, "duration": 1})
        self.assertEqual(g.power(a) - before, 2000 * (n // 3))
        before = g.power(a)
        ip.effect(g, f, {"action": 367, "target": 0x210000, "amount": 1, "amount2": 1000, "duration": 1})
        self.assertEqual(g.power(a) - before, 1000 * n)
        self.assertEqual(ip.zone_cards(g, 0, 0x360001, f, a, None), [vg])
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g.phase = "battle"
            g.retire(b)
        finally:
            g.fire = real
        self.assertIn(397, got)
        g.phase = "main"
        to_battle(g)
        bc = put(g, 0, find(lambda c: c.is_unit and c.grade == 1 and c.skill == cdb.SK_BOOST), "BC")
        got.clear()
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g.apply(("attack", "VC", "VC", True))
        finally:
            g.fire = real
        self.assertIn(134, got)


class PerXAuto(unittest.TestCase):
    @covers(*[("action", a) for a in __import__("vgsim.engine", fromlist=["PERX_AUTO"]).PERX_AUTO])
    def test_plain_per_x_cases(self):
        """vgsim.exe_perx: each decoded action counts its zone (yours / the opponent's) with its query flags."""
        from vgsim import engine
        for a, (zone, test, opp, other) in engine.PERX_AUTO.items():
            with self.subTest(action=a):
                g = game(S)
                main_of(g, 0)
                side = 1 if opp else 0
                for pos in ("FL", "FR"):
                    put(g, side, find(lambda c: c.is_unit and c.grade == 1), pos)
                for z in ("drop", "damage", "soul", "bind", "order_zone"):
                    for _ in range(2):
                        to(g, side, find(lambda c: c.is_unit and c.grade == 0), z)
                if zone == "prison":
                    for _ in range(2):
                        u = take(g, 1 - side, find(lambda c: c.is_unit and c.grade == 0))
                        g._remove_from_zones(u)
                        g.p[side].prison.append(u)
                        g.inst[u].zone = "prison"
                if zone in ("rc", "units"):
                    cards = [u for c, u in g.p[side].circles.items() if (c != "VC" or zone == "units") and u is not None]
                elif zone == "vc":
                    cards = [g.vg(side)]
                elif zone == "oz_prison":
                    cards = g.p[side].order_zone + g.p[side].prison
                else:
                    cards = getattr(g.p[side], zone)
                vg = g.vg(0)
                want = sum(1 for u in cards if test(g, u) and not (other and u == vg))
                self.assertEqual(g._cont_count(a, {"amount": 1, "amount2": 1000}, 0, vg), want)


class RetireEvents(unittest.TestCase):
    @covers(*[("event", e) for e in (71, 88, 89, 108, 329, 415, 199, 188, 396, 96, 34, 332)])
    def test_retire_events(self):
        """FightActRetreat sub_1403389e0 with the decoded dispatcher gates: which events reach which holders."""
        g = game(S)
        main_of(g, 0)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, player, fsub))
        vg = g.vg(0)
        try:
            u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
            g.retire(u)
            codes = {e for e, *_ in got}
            for e in (71, 88, 89, 108, 329, 415, 332):
                self.assertIn(e, codes)
            for e in (199, 188, 396, 96, 34):
                self.assertNotIn(e, codes)                              # not by an effect
            self.assertIn((71, 1, None), got)
            got.clear()
            u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FR")
            g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
            g._hist_ctx = (4, None)
            g.retire(u)
            codes = {e for e, *_ in got}
            for e in (199, 188, 396, 96, 34):
                self.assertIn(e, codes)
        finally:
            g.fire = real
            g._res_frame = g._hist_ctx = None
        # the gates: 89 = this unit during the opponent's turn only
        ab89 = next((c, a) for c in DB["cards"].values() for a in c.abilities if any(e & 0xFFFF == 89 for e in a.events))
        h = put(g, 0, ab89[0].id, "BL")
        self.assertIsNotNone(g._trigger_check(ab89[1], ab89[0].id, h, 89, h, None, {}))   # your turn: no
        g.tp = 1
        why = g._trigger_check(ab89[1], ab89[0].id, h, 89, h, None, {})
        self.assertNotIn(why, ("not that player's turn", "not this card"))


class StandEvents(unittest.TestCase):
    @covers(*[("event", e) for e in (33, 95, 125, 181, 235, 293, 194, 78, 460, 297)])
    def test_stand_events(self):
        g = game(S)
        main_of(g, 0)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, player))
        vg = g.vg(0)
        try:
            u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
            g.inst[u].rested = True
            g.stand(u)
            codes = {e for e, _p in got}
            for e in (194, 78, 460, 297):
                self.assertIn(e, codes)
            self.assertNotIn(125, codes)
            self.assertIn((460, 1), got)
            got.clear()
            g.inst[u].rested = True
            g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
            g.stand(u)
            codes = {e for e, _p in got}
            for e in (33, 95, 125, 181, 235, 293):
                self.assertIn(e, codes)
        finally:
            g.fire = real
            g._res_frame = None


class DiscardEvents(unittest.TestCase):
    @covers(*[("event", e) for e in (280, 384, 348, 353, 362, 106, 386)])
    def test_discard_events(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            h = g.p[0].hand[0]
            g.move(h, "drop")
            for e in (353, 362, 106, 386):
                self.assertIn(e, got)
            self.assertNotIn(280, got)
            got.clear()
            g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
            g.move(g.p[0].hand[0], "drop")
            for e in (280, 384, 348):
                self.assertIn(e, got)
        finally:
            g.fire = real
            g._res_frame = None
        ab = next((c, a) for c in DB["cards"].values() for a in c.abilities if any(e & 0xFFFF == 348 for e in a.events))
        h = to(g, 0, ab[0].id, "drop")
        self.assertEqual(g._trigger_check(ab[1], ab[0].id, h, 348, h, None, {}), "not by your card's effect")


class BindEvents(unittest.TestCase):
    @covers(*[("event", e) for e in (407, 431, 440, 240, 320, 464, 128, 334, 382, 450)])
    def test_bind_events(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, player))
        try:
            u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
            g.move(u, "bind")
            codes = {e for e, _p in got}
            for e in (320, 464, 128, 334, 382, 450):
                self.assertIn(e, codes)
            self.assertNotIn(407, codes)
            self.assertIn((382, 1), got)
            got.clear()
            g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
            u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FR")
            g.move(u, "bind")
            o = to(g, 0, find(lambda c: c.is_order), "order_zone")
            g.move(o, "bind")
            codes = {e for e, _p in got}
            for e in (407, 431, 440, 240):
                self.assertIn(e, codes)
        finally:
            g.fire = real
            g._res_frame = None
        ab = next((c, a) for c in DB["cards"].values() for a in c.abilities if any(e & 0xFFFF == 240 for e in a.events))
        h = set_vg(g, 0, ab[0].id) if g._zone_ok(ab[1], g.vg(0)) else put(g, 0, ab[0].id, "BL")
        self.assertEqual(g._trigger_check(ab[1], ab[0].id, h, 240, u, None, {}), "not by this card's effect")


class CallOverEvents(unittest.TestCase):
    @covers(("event", 200), ("event", 324), ("event", 444))
    def test_call_over_a_unit(self):
        g = game(S)
        main_of(g, 0)
        old = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        g.inst[old].token = True
        new = to(g, 0, find(lambda c: c.is_unit and c.grade == 2), "hand")
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, subject, fsub))
        try:
            g.call(new, "FL")
        finally:
            g.fire = real
        for e in (200, 324, 444):
            self.assertIn((e, new, old), got)


class DriveCheckEvents(unittest.TestCase):
    @covers(("event", 225), ("event", 104), ("event", 32))
    def test_drive_check_events(self):
        """0x1400cb040: 23 / 225 / 104 / 32 on drive checks only (a damage check reveals no 23)."""
        from vgsim.engine import Battle
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        g.battle = Battle("VC", vg, [("VC", g.vg(1))])
        trig = take(g, 0, find(lambda c: c.is_unit and c.trigger_kind))
        g.move(trig, "deck_top")
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._reveal(0, "drive")
            for e in (23, 225, 104, 32):
                self.assertIn(e, got)
            got.clear()
            g.trig = None
            t2 = take(g, 0, find(lambda c: c.is_unit and c.trigger_kind))
            g.move(t2, "deck_top")
            g._reveal(0, "damage")
            for e in (23, 225, 104, 32):
                self.assertNotIn(e, got)
        finally:
            g.fire = real
            g.battle = None


class PutDropEvents(unittest.TestCase):
    @covers(("event", 208), ("event", 75), ("event", 313))
    def test_order_zone_to_drop(self):
        g = game(S)
        main_of(g, 0)
        o = to(g, 0, find(lambda c: c.is_order), "order_zone")
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g.move(o, "drop")
        finally:
            g.fire = real
        for e in (208, 75, 313):
            self.assertIn(e, got)


class SoulBlastEvents(unittest.TestCase):
    @covers(("event", 148), ("event", 206), ("event", 462), ("event", 211))
    def test_soul_blast_count(self):
        """soul_blast_act: D-BT06/005 (148, "SB 2 or more at the same time") triggers on 2, not on 1; 211 per trigger."""
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        h = put(g, 0, cid_of("D-BT06/005"), "FL")
        ab = next(a for a in g.card(h).abilities if any(e & 0xFFFF == 148 for e in a.events))
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        g._res_frame = f
        try:
            self.assertEqual(g._trigger_check(ab, g.inst[h].cid, h, 148, None, vg, {"count": 1}), "count")
            self.assertNotEqual(g._trigger_check(ab, g.inst[h].cid, h, 148, None, vg, {"count": 2}), "count")
            got = []
            real = g.fire
            g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append((ev, kw.get("count")))
            t = to(g, 0, find(lambda c: c.is_unit and c.trigger_kind), "drop")
            g.soul_blast_events(f, [t, to(g, 0, find(lambda c: c.is_unit and not c.trigger_kind), "drop")])
            g.fire = real
            self.assertIn((148, 2), got)
            self.assertIn((206, 2), got)
            self.assertIn((462, 2), got)
            self.assertIn((211, None), got)
        finally:
            g._res_frame = None


class ResultCounts(unittest.TestCase):
    @covers(*[("condition", k) for k in ip.RESULT_COUNT], ("condition", 204), ("condition", 115))
    def test_result_counts(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        for k, t in ip.RESULT_COUNT.items():
            f.results = [(t, None), (t, None), (t + 0x100, None)]
            self.assertTrue(ip.condition(g, f, {"kind": k, "count": 2, "count_compare": 5}), k)
            self.assertFalse(ip.condition(g, f, {"kind": k, "count": 3, "count_compare": 1}), k)
        g._res_frame = f
        f.results = []
        h = to(g, 0, find(lambda c: c.is_order), "hand")
        g.move(h, "order_zone")
        g._res_frame = None
        self.assertIn((0xA, h), f.results)
        self.assertIn((0xF, h), f.results)
        self.assertTrue(ip.condition(g, f, {"kind": 93}))           # result 0xF (from the hand)
        g.p[0].orders_played = 2
        self.assertTrue(ip.condition(g, f, {"kind": 204, "count": 2, "count_compare": 1}))
        a = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        b = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FR")
        f.sel[0] = [a, b]
        self.assertTrue(ip.condition(g, f, {"kind": 115, "zone": 0x1B0000}))


class MoreLows(unittest.TestCase):
    @covers(*[("zone low", z) for z in (4, 5, 0x12, 0x38, 0x6D, 0x58)])
    def test_lows(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        mine = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        g.inst[mine].rested = True
        back = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "BL")
        their_fl = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        their_fr = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FR")
        self.assertIn(mine, ip.zone_cards(g, 0, 0x30004, f, vg, None))
        self.assertNotIn(mine, ip.zone_cards(g, 0, 0x30005, f, vg, None))
        col = ip.zone_cards(g, 0, 0x30012, f, mine, None)   # the exe's column test: your left column = their right
        self.assertIn(their_fr, col)
        self.assertNotIn(their_fl, col)
        self.assertEqual(ip.zone_cards(g, 0, 0x30038, f, vg, None), [back])
        self.assertIn(their_fl, ip.zone_cards(g, 0, 0x3006D, f, vg, None))
        k17 = [u for u in ip.zone_cards(g, 0, 0x30058, f, vg, None)]
        self.assertTrue(all(not any(a.keyword == 17 for a in g.card(u).abilities) for u in k17))


class DarkDevice(unittest.TestCase):
    """gc1.c zone low 0xE4 (G test engine): Dark Device = condition kind 6 on 0x100E4, no {STAND} opponent's unit in
    this unit's column (the game's 0x12 + {STAND})."""
    def setUp(self):
        self._gt = ip._G_TEST
        ip._G_TEST = True

    def tearDown(self):
        ip._G_TEST = self._gt

    @covers(("zone low", 0xE4))
    def test_dark_device(self):
        g = game(S)
        main_of(g, 0)
        mine = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f = ip.Frame(g.card(mine).abilities[0] if g.card(mine).abilities else g.card(g.vg(0)).abilities[0], 0, mine,
                     g.inst[mine].cid, "auto")
        dd = {"kind": 6, "zone": 0x100E4}
        self.assertTrue(ip.condition(g, f, dd))                       # nothing in that column
        their_fr = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FR")   # faces my FL
        their_fl = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")   # the other column
        self.assertFalse(ip.condition(g, f, dd))
        g.inst[their_fr].rested = True
        self.assertTrue(ip.condition(g, f, dd))                       # rested does not count; their FL is not in it
        self.assertEqual(ip.zone_cards(g, 0, 0x100E4, f, mine, None), [])
        g.inst[their_fr].rested = False
        self.assertEqual(ip.zone_cards(g, 0, 0x100E4, f, mine, None), [their_fr])
        self.assertNotIn(their_fl, ip.zone_cards(g, 0, 0x100E4, f, mine, None))
        center = ip.Frame(f.ab, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, center, dd))                 # VC: the opponent's standing vanguard


class GC1Events(unittest.TestCase):
    """gc1.c (G test engine): event 918 "a rear-guard is locked" to both players; 919 = 58 for the other player."""
    def setUp(self):
        self._gt = ip._G_TEST
        ip._G_TEST = True

    def tearDown(self):
        ip._G_TEST = self._gt

    @covers(("event", 918), ("event", 919))
    def test_lock_and_opponent_main(self):
        g = game(S)
        main_of(g, 0)
        seen = []
        g.fire = lambda ev, subject, *a, player=None, **k: seen.append((ev, subject, player))
        theirs = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        g.lock(theirs, 0)
        self.assertIn((918, theirs, 0), seen)
        self.assertIn((918, theirs, 1), seen)
        seen.clear()
        g._phase_main_start()
        self.assertEqual([(e, p) for e, _, p in seen], [(58, 0), (919, 1)])

    @covers(("event", 914))
    def test_afterimage_bind_to_hand(self):
        g = game(S)
        main_of(g, 0)
        seen = []
        g.fire = lambda ev, subject, *a, player=None, **k: seen.append((ev, subject, player))
        bound = to(g, 1, find(lambda c: c.is_unit and c.grade == 1), "bind")
        soul = to(g, 1, find(lambda c: c.is_unit and c.grade == 2), "soul")
        g.move(bound, "hand")
        g.move(soul, "hand")
        self.assertEqual([x for x in seen if x[0] == 914], [(914, bound, 0)])   # to the owner's opponent, bind only


class PerZone(unittest.TestCase):
    """gc1.c action 918 (G test engine): stat x amount2 per card the effect's own condition selector finds."""
    def setUp(self):
        self._gt = ip._G_TEST
        ip._G_TEST = True

    def tearDown(self):
        ip._G_TEST = self._gt

    @covers(("filter", 912))
    def test_rest_stand_filter(self):
        g = game(S)
        main_of(g, 0)
        u = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        self.assertTrue(ip.filter_ok(g, u, 912, 0) and not ip.filter_ok(g, u, 912, 1))
        g.inst[u].rested = True
        self.assertTrue(ip.filter_ok(g, u, 912, 1) and not ip.filter_ok(g, u, 912, 0))

    @covers(("action", 919), ("event", 915), ("condition", 1078))
    def test_engorge_count(self):
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FL")
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, u, g.inst[u].cid, "auto")
        f.results = [(ip.RES_RETIRE, 1), (ip.RES_RETIRE, 2)]
        fired = []
        real = g.fire
        g.fire = lambda ev, subject, *a, **k: fired.append((ev, subject)) if ev == 915 else real(ev, subject, *a, **k)
        self.assertFalse(ip.condition(g, f, {"kind": 1078, "count": 1, "count_compare": 1}))
        ip.effect(g, f, {"action": 919, "target": 0x210000})
        self.assertEqual(fired, [(915, u)])
        self.assertTrue(ip.condition(g, f, {"kind": 1078, "count": 2, "count_compare": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 1078, "count": 3, "count_compare": 1}))
        g.inst[u].reset()                                         # moved: a new card
        self.assertFalse(ip.condition(g, f, {"kind": 1078, "count": 1, "count_compare": 1}))

    @covers(("condition", 1077))
    def test_attack_missed(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 1077}))         # no battle
        class B: pass
        b = B(); b.targets = [("VC", g.vg(1))]; b.hits = {}
        g.battle = b
        self.assertTrue(ip.condition(g, f, {"kind": 1077}))
        b.hits = {g.vg(1): True}
        self.assertFalse(ip.condition(g, f, {"kind": 1077}))
        g.battle = None

    @covers(("action", 918))
    def test_power_per_opponent_bind_card(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        e = {"action": 918, "target": 0x210000, "amount": 1, "amount2": 2000, "duration": 1, "cond_zone": 0x9000E}
        before = g.power(vg)
        ip.effect(g, f, e)
        self.assertEqual(g.power(vg), before)                         # empty bind zone: nothing
        for gr in (1, 2, 3):
            to(g, 1, find(lambda c, gr=gr: c.is_unit and c.grade == gr), "bind")
        to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "bind")   # your own bind zone does not count
        ip.effect(g, f, e)
        self.assertEqual(g.power(vg), before + 6000)
        crit = g.crit(vg)
        ip.effect(g, f, {**e, "amount": 3, "amount2": 1})
        self.assertEqual(g.crit(vg), crit + 3)                        # amount 3 = critical, +1 per card


class TripleDrive(unittest.TestCase):
    @covers(("action", 72))
    def test_triple_drive(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        ip.effect(g, f, {"action": 72, "target": 0x210000, "duration": 1})
        self.assertEqual(g.drive(vg), 3)


class StatusBatch(unittest.TestCase):
    def frame(self, g, i):
        vg = g.vg(i)
        return ip.Frame(g.card(vg).abilities[0], i, vg, g.inst[vg].cid, "auto")

    @covers(("action", 63), ("action", 79), ("action", 298), ("action", 300), ("action", 197))
    def test_unit_statuses(self):
        g = game(S)
        main_of(g, 0)
        f = self.frame(g, 0)
        atk = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FL")
        bst = put(g, 0, find(lambda c: c.is_unit and c.grade == 1 and c.skill == cdb.SK_BOOST), "BL")
        put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "FL")
        g.phase = "battle_start"
        moves = g._attack_moves(0) if hasattr(g, "_attack_moves") else []
        self.assertIn(("attack", "FL", "VC", True), moves)
        f.sel[0] = [bst]
        ip.effect(g, f, {"action": 63, "target": 0x1B0000, "duration": 1})
        f.sel[0] = [atk]
        ip.effect(g, f, {"action": 79, "target": 0x1B0000, "duration": 1})
        moves = g._attack_moves(0)
        self.assertNotIn(("attack", "FL", "VC", True), moves)          # cannot boost
        self.assertFalse(any(m[0] == "attack" and m[1] == "FL" and m[2] == "VC" for m in moves))   # nor attack VG
        self.assertTrue(any(m[0] == "attack" and m[1] == "FL" and m[2] == "FL" for m in moves))
        g.phase = "main"
        ip.effect(g, f, {"action": 298, "target": 0x1B0000, "duration": 1})
        g.retire(atk, by=1)
        self.assertEqual(g.pos_of(atk), "FL")
        ip.effect(g, f, {"action": 300, "target": 0x1B0000, "duration": 1})
        ab = next((a for a in g.card(atk).abilities if a.kind == 2), None)
        if ab is not None:
            ev = ab.events[0] & 0xFFFF if ab.events else 2
            self.assertEqual(g._trigger_check(ab, g.inst[atk].cid, atk, ev, atk, None, {}), "lost its AUTO abilities")
        ip.effect(g, f, {"action": 197, "target": 0x1B0000, "duration": 1})
        self.assertTrue(g.has_status(atk, "lost_cont"))

    @covers(("action", 292), ("action", 74), ("action", 144), ("action", 140), ("action", 344), ("action", 202),
            ("action", 191))
    def test_player_statuses(self):
        g = game(S)
        main_of(g, 0)
        f = self.frame(g, 0)
        ip.effect(g, f, {"action": 344, "target": 0x260001, "duration": 1})
        o = to(g, 0, find(lambda c: c.order_kind == 1 and c.grade == 0 and any(a.kind == 4 for a in c.abilities)), "hand")
        self.assertFalse(g._order_ok(0, o))
        ip.effect(g, f, {"action": 292, "target": 0x260001, "duration": 1})
        self.assertEqual(g._ride_moves(0), [("pass",)])
        ip.effect(g, f, {"action": 202, "target": 0x26000E, "amount": 3, "duration": 4})
        g3 = take(g, 1, find(lambda c: c.is_unit and c.grade == 3))
        self.assertFalse(g.can_ride(1, g3))
        for a, test in ((74, lambda c: c.grade >= 1), (144, lambda c: c.sentinel), (140, lambda c: c.type == cdb.T_UNIT)):
            ip.effect(g, f, {"action": a, "target": 0x26000E, "amount": 1, "duration": 2})
        self.assertIsNotNone(g.pstatus(1, "guard_grade_ge"))
        self.assertIsNotNone(g.pstatus(1, "no_g_sentinel"))
        self.assertIsNotNone(g.pstatus(1, "no_g_normal"))
        cp = next((c.id for c in DB["cards"].values() for a in c.abilities if a.kind == 1 for st in a.st[:1]
                   if not st["conditions"] for e in st["effects"] if e.get("action") == 191
                   and (e.get("target", 0) >> 16) == 0x23), None)
        if cp is not None:
            self.assertTrue(g._cannot_play(take(g, 0, cp)))


class OverDress(unittest.TestCase):
    @covers(("keyword", 2), ("keyword", 12), ("select mode", 0))
    def test_definition_rows(self):
        g = game(S)
        main_of(g, 0)
        put(g, 0, 9, "FL")
        arcs = to(g, 0, cid_of("D-BT01/011"), "hand")
        self.assertTrue(g.dress_moves(0, arcs))
        self.assertFalse(g.dress_moves(0, to(g, 0, find(lambda c: c.is_unit and not any(
            a.keyword in (2, 12) for a in c.abilities)), "hand")))

    @covers(("event", 154), ("condition", 2), ("condition", 3), ("zone low", 0x1E), ("zone high", 0x10),
            ("zone high", 0x42), ("zone high", 0x68), ("event", 8), ("action", 81))
    def test_overdress(self):
        """D-BT01/011 Vairina Arcs overDresses on "Trickstar" (card 9): it takes the circle, Trickstar becomes its
        originalDress (event 154), Arcs is in the {i:23} state (conditions 2 / 3, low 0x1e); leaving the field puts
        the originalDress into the drop zone."""
        g = game(S)
        main_of(g, 0)
        trick = put(g, 0, 9, "FL")
        arcs = to(g, 0, cid_of("D-BT01/011"), "hand")
        moves = g.dress_moves(0, arcs)
        self.assertIn(("overdress", arcs, trick), moves)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, subject)), real(ev, subject, fsub, player, **kw))
        try:
            g._do_main(0, ("overdress", arcs, trick), None)
        finally:
            g.fire = real
        self.assertEqual(g.pos_of(arcs), "FL")
        self.assertEqual(g.zone_of(trick), "dress")
        self.assertIn((154, trick), got)
        self.assertIn((2, arcs), got)                                   # placed on RC (a call from hand)
        f = ip.Frame(g.card(arcs).abilities[1], 0, arcs, g.inst[arcs].cid, "auto")
        self.assertTrue(ip.condition(g, f, {"kind": 3, "zone": 0x210000}))
        self.assertTrue(ip.condition(g, f, {"kind": 2}))
        self.assertIn(arcs, ip.zone_cards(g, 0, 0x1001E, f, arcs, None))
        self.assertEqual(ip.zone_cards(g, 0, 0x100000, f, arcs, None), [trick])
        ft = ip.Frame(g.card(arcs).abilities[1], 0, trick, 9, "auto")
        self.assertEqual(ip.zone_cards(g, 0, 0x420000, ft, trick, None), [arcs])
        self.assertEqual(ip.zone_cards(g, 0, 0x680000, ft, trick, None), [arcs])
        d2 = to(g, 0, find(lambda c: c.is_unit and c.grade == 0), "drop")
        f.sel[0] = [d2]
        ip.effect(g, f, {"action": 81, "target": 0x1B0000})
        self.assertEqual(set(g.dress_of(arcs)), {trick, d2})
        got.clear()
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._attack_events(0, arcs, "FL", type("B", (), {"booster": None, "targets": [("VC", g.vg(1))]})())
        finally:
            g.fire = real
        self.assertIn(8, got)
        g.retire(arcs)
        self.assertEqual(g.zone_of(trick), "drop")
        self.assertEqual(g.zone_of(d2), "drop")
        g.validate()

    @covers(("event", 153), ("event", 185), ("event", 224), ("event", 271), ("action", 66))
    def test_xoverdress(self):
        """D-BT06/002 Bram Vairina XoverDresses on a "Trickstar" and a <Prayer Dragon> (race 90): both become its
        originalDress, {i:29} state, event 153; action 66 overDresses a card by an effect."""
        g = game(S)
        main_of(g, 0)
        trick = put(g, 0, 9, "FL")
        prayer = put(g, 0, find(lambda c: c.is_unit and 90 in c.races and c.grade <= 2), "BL")
        bram = to(g, 0, cid_of("D-BT06/002"), "hand")
        xs = [m for m in g.dress_moves(0, bram) if m[0] == "xoverdress"]
        self.assertTrue(xs)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append(ev), real(ev, subject, fsub, player, **kw))
        try:
            g._do_main(0, xs[0], None)
        finally:
            g.fire = real
        self.assertTrue(g.has_status(bram, "state29"))
        self.assertEqual(set(g.dress_of(bram)), {trick, prayer})
        self.assertIn(153, got)
        got.clear()
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: got.append(ev)
        try:
            g._attack_events(0, bram, g.pos_of(bram), type("B", (), {"booster": None, "targets": [("VC", g.vg(1))]})())
            g.inst[bram].rested = True
            vg = g.vg(0)
            g._res_frame = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
            g.stand(bram)
        finally:
            g.fire = real
            g._res_frame = None
        for e in (185, 224, 271):
            self.assertIn(e, got)
        g.validate()
        g2 = game(S)
        main_of(g2, 0)
        t2 = put(g2, 0, 9, "FR")
        arcs = to(g2, 0, cid_of("D-BT01/011"), "hand")
        vg = g2.vg(0)
        f = ip.Frame(g2.card(vg).abilities[0], 0, vg, g2.inst[vg].cid, "auto")
        f.sel[0] = [arcs]
        ip.effect(g2, f, {"action": 66, "target": 0x1B0000})
        self.assertEqual(g2.pos_of(arcs), "FR")
        self.assertEqual(g2.dress_of(arcs), [t2])


class OverDress2(unittest.TestCase):
    @covers(("condition", 112), ("zone low", 0x40), ("action", 510), ("action", 512), ("select mode", 33))
    def test_xover_state_and_dress_destination(self):
        """112 / low 0x40 = the {i:29} state; originalDress follow the outer to its zone (hand here) unless status 514
        (action 510, bit 1) sends them to the drop; 512 = AUTO abilities off this turn; mode 33 = N or more with
        different names (D-BT13/001 Stravairina: a Trickstar and two different <Prayer Dragon>)."""
        g = game(S)
        main_of(g, 0)
        trick = put(g, 0, 9, "FL")
        prayer = [c.id for c in DB["cards"].values() if c.is_unit and 90 in c.races and c.grade <= 2]
        names = []
        p1 = next(cid for cid in prayer)
        p2 = next(cid for cid in prayer if DB["cards"][cid].name != DB["cards"][p1].name)
        put(g, 0, p1, "BL")
        put(g, 0, p2, "BR")
        strav = to(g, 0, cid_of("D-BT13/001"), "hand")
        xs = [m for m in g.dress_moves(0, strav) if m[0] == "xoverdress"]
        self.assertTrue(xs and len(xs[0][2]) == 3)
        g._do_main(0, xs[0], None)
        f = ip.Frame(g.card(strav).abilities[0], 0, strav, g.inst[strav].cid, "auto")
        self.assertTrue(ip.condition(g, f, {"kind": 112}))
        self.assertIn(strav, ip.zone_cards(g, 0, 0x10040, f, strav, None))
        dress = g.dress_of(strav)
        self.assertEqual(len(dress), 3)
        g.move(strav, "hand")                                          # they go with it
        self.assertTrue(all(g.zone_of(d) == "hand" for d in dress))
        g2 = game(S)
        main_of(g2, 0)
        t2 = put(g2, 0, 9, "FL")
        arcs = to(g2, 0, cid_of("D-BT01/011"), "hand")
        g2._do_main(0, ("overdress", arcs, t2), None)
        f2 = ip.Frame(g2.card(arcs).abilities[1], 0, arcs, g2.inst[arcs].cid, "auto")
        ip.effect(g2, f2, {"action": 510, "target": 0x210000, "amount": 1, "duration": 1})
        g2.move(arcs, "hand")
        self.assertEqual(g2.zone_of(t2), "drop")                      # status 514 bit 1: not to the drop -> drop
        u = put(g2, 0, find(lambda c: c.is_unit and any(a.kind == 2 for a in c.abilities)), "FR")
        f2.sel[0] = [u]
        ip.effect(g2, f2, {"action": 512, "target": 0x1B0000})
        ab = next(a for a in g2.card(u).abilities if a.kind == 2)
        self.assertEqual(g2._trigger_check(ab, g2.inst[u].cid, u, ab.events[0] & 0xFFFF, u, None, {}),
                         "lost its AUTO abilities")


class ModConditions2(unittest.TestCase):
    @covers(*[("condition", k) for k in (1025, 1002, 1003, 1004, 1005, 1102, 1103, 1019, 1022, 1124)])
    def test_mod_conditions(self):
        g = game(S)
        main_of(g, 0)
        vg = g.vg(0)
        f = ip.Frame(g.card(vg).abilities[0], 0, vg, g.inst[vg].cid, "auto")
        self.assertTrue(ip.condition(g, f, {"kind": 1002, "subject": 4, "subject_value": 1}))   # your main phase
        self.assertFalse(ip.condition(g, f, {"kind": 1002, "subject": 5}))
        self.assertTrue(ip.condition(g, f, {"kind": 1003, "subject": 5}))
        self.assertFalse(ip.condition(g, f, {"kind": 1004, "subject": 50}))
        self.assertTrue(ip.condition(g, f, {"kind": 1005, "subject": 50}))
        g.hist(0, 50, vg, 1 | 2, (0, True, "unit", g.inst[vg].cid))
        self.assertTrue(ip.condition(g, f, {"kind": 1004, "subject": 50}))
        self.assertTrue(ip.condition(g, f, {"kind": 1102, "subject": 50, "subject_value": 0xD}))   # by your VG's ability
        self.assertFalse(ip.condition(g, f, {"kind": 1103, "subject": 50, "subject_value": 0xD}))
        g.hist(0, 50, vg, 0, None)                                    # a later plain record replaces it
        self.assertFalse(ip.condition(g, f, {"kind": 1102, "subject": 50, "subject_value": 0xD}))
        self.assertTrue(ip.condition(g, f, {"kind": 1025, "subject": 50}))
        self.assertTrue(ip.condition(g, f, {"kind": 1000, "subject": 50, "filters": 1, "filter": 1,
                                            "filter_value": g.inst[vg].cid}))   # (filter pairs: the record's card)
        f.paid = [1, 2]
        self.assertTrue(ip.condition(g, f, {"kind": 1019, "count": 2}))
        self.assertFalse(ip.condition(g, f, {"kind": 1019, "count": 3}))
        self.assertFalse(ip.condition(g, f, {"kind": 1022}))
        g.phase = "end"
        self.assertTrue(ip.condition(g, f, {"kind": 1022}))
        f.option = 1
        self.assertTrue(ip.condition(g, f, {"kind": 1124, "count": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 1124, "count": 0}))


class KeywordGates(unittest.TestCase):
    def ab(self, kw, kind=0, value=0, extra=0):
        a = next(a for c in DB["cards"].values() for a in c.abilities if a.keyword == kw)
        import copy
        a = copy.copy(a)
        a.active_kind, a.active_value = kind, value
        a.hdr = dict(a.hdr, active_extra=extra)
        return a

    def test_gates(self):
        """0x140319200: Generation Break (15 / 16 / 31 / 29), Ritual (22 / 23), odd / even bind (5 / 6), once per fight
        (20 / 32), never (2 / 12 / 33)."""
        g = game(S)
        main_of(g, 0)
        gb2 = self.ab(16)
        self.assertFalse(g._gates_ok(gb2, 0))
        gs = []
        for _ in range(2):
            gs.append(take(g, 0, find(lambda c: c.type == cdb.T_G)))
            g.move(gs[-1], "gzone")
            g.inst[gs[-1]].face_down = True
        self.assertFalse(g._gates_ok(gb2, 0))                         # face down
        for u in gs:
            g.inst[u].face_down = False
        self.assertTrue(g._gates_ok(gb2, 0))
        self.assertFalse(g._gates_ok(self.ab(31), 0))
        rit = self.ab(22, 1, 2)
        self.assertFalse(g._gates_ok(rit, 0))
        ones = [c.id for c in DB["cards"].values() if c.is_unit and c.grade == 1][:2]
        for cid in ones:
            to(g, 0, cid, "drop")
        self.assertTrue(g._gates_ok(rit, 0))
        self.assertTrue(g._gates_ok(self.ab(23, 2, 2, 2), 0))
        odd = self.ab(5)
        self.assertFalse(g._gates_ok(odd, 0))                         # no face-up card in the bind zone
        to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "bind")
        self.assertTrue(g._gates_ok(odd, 0))
        self.assertFalse(g._gates_ok(self.ab(6), 0))
        once = self.ab(20)
        self.assertTrue(g._gates_ok(once, 0))
        g.p[0].once_per_fight[20] = 1
        self.assertFalse(g._gates_ok(once, 0))
        for kw in (2, 12):
            self.assertFalse(g._gates_ok(self.ab(kw), 0))


class Columns(unittest.TestCase):
    @covers(("select mode", 3), ("zone low", 0x3F))
    def test_eugene_column(self):
        """DZ-BT05/020 Eugene #1 (ACT): choose a column (select mode 3), retire all of the opponent's rear-guards in it
        (target 0xe003f: the column, the other player's)."""
        g = game(S)
        main_of(g, 0)
        for pos in ("FR", "BR"):
            put(g, 0, find(lambda c: c.is_unit and c.grade == 1), pos)
        eu = set_vg(g, 0, cid_of("DZ-BT05/020"))
        fl = put(g, 1, find(lambda c: c.is_unit and c.grade == 2), "FL")
        bl = put(g, 1, find(lambda c: c.is_unit and c.grade == 1), "BL")
        fr = put(g, 1, find(lambda c: c.is_unit and c.grade == 0), "FR")
        f = ip.Frame(g.ability_of(g.inst[eu].cid, 1), 0, eu, g.inst[eu].cid, "act")
        self.assertEqual(ip.column_order(g, f)[0], "L")                   # two cards in the left column
        g.frames.append(f)
        asked = []
        settle(g, lambda g_, k, ms: asked.append(ms) or ms[0] if k == "ab_column" else None)
        self.assertEqual(asked[0][0], ("column", "L"))
        self.assertEqual(g.zone_of(fl), "drop")
        self.assertEqual(g.zone_of(bl), "drop")
        self.assertEqual(g.pos_of(fr), "FR")

    def test_opponent_chooses_from_their_drop(self):
        """DZ-BT02/008 Corner Citrus #0: chooser 1 on 0x60001 = the opponent picks from THEIR drop (not yours), and it is
        imprisoned in your Prison."""
        g = game(S)
        main_of(g, 0)
        mine = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "drop")
        theirs = to(g, 1, find(lambda c: c.is_unit and c.grade == 2), "drop")
        to(g, 1, find(lambda c: c.is_unit and c.grade == 3), "drop")
        to(g, 0, find(lambda c: c.is_order and c.category == 1), "order_zone")      # a Prison
        cc = put(g, 0, cid_of("DZ-BT02/008"), "FL")
        f = ip.Frame(g.ability_of(g.inst[cc].cid, 0), 0, cc, g.inst[cc].cid, "auto")
        g.frames.append(f)
        who = []
        settle(g, lambda g_, k, ms: who.append((g_.pending[0], [m[1] for m in ms if m[0] == "pick"])) if k == "ab_select" else None)
        self.assertEqual(who[0][0], 1)
        self.assertIn(theirs, who[0][1])
        self.assertNotIn(mine, who[0][1])
        self.assertEqual([g.inst[u].owner for u in g.p[0].prison], [1])

    @covers(("action", 176))
    def test_move_to_gc(self):
        """DZ-BT08/107 Sprightly Jumper, Aftir #0: when it attacks a vanguard, CB 1, the opponent's front row rear-guard
        moves to (GC) (FightActMoveGuardian): it guards the attacked vanguard and is retired at the end of the battle."""
        g = game(S)
        damage(g, 0, 2)
        aft = put(g, 0, cid_of("DZ-BT08/107"), "FL")
        rg = put(g, 1, find(lambda c: c.is_unit and c.grade == 1 and c.shield > 0), "FR")
        to_battle(g)
        before = g.power(g.vg(1))
        g.apply(("attack", "FL", "VC", False))
        settle(g)
        self.assertEqual(g.zone_of(rg), "gc")
        self.assertEqual(g.battle.guard_of.get(rg), g.vg(1))
        self.assertEqual(g.power(g.vg(1)), before + g.shield(rg))
        finish_battle(g)
        self.assertEqual(g.zone_of(rg), "drop")


class CritConditions(unittest.TestCase):
    @covers(("condition", 89), ("condition", 90), ("condition", 91))
    def test_flow_crit_guard(self):
        """D-LBT03/028 Two Of Us, Flow #0 (put on GC): the attacking unit's critical >= 2 (89) AND (raised by a non-trigger
        effect (90) OR base critical >= 2 (91)); a critical trigger alone does not count."""
        g = game(S)
        main_of(g, 1)
        atk = g.vg(1)
        fl = to(g, 0, cid_of("D-LBT03/028"), "gc")
        ab = g.ability_of(g.inst[fl].cid, 0)
        conds = ab.st[0]["conditions"]
        f = ip.Frame(ab, 0, fl, g.inst[fl].cid, "auto", {"attacker": atk})
        z = conds[0]["zone"]
        self.assertEqual(z, 0x20000E)
        c89 = dict(conds[0], zone=0x20000E)
        self.assertFalse(ip.condition(g, f, c89))
        g.add_mod(atk, "crit_t", 1, g.turn)                               # a critical trigger
        self.assertTrue(ip.condition(g, f, c89))
        self.assertFalse(ip.condition(g, f, conds[1]))                    # 90: only the trigger's
        self.assertFalse(ip.condition(g, f, conds[2]))                    # 91: base critical 1
        g.add_mod(atk, "crit", 1, g.turn)                                 # an ability's critical
        self.assertTrue(ip.condition(g, f, conds[1]))
        self.assertTrue(ip.conditions_ok(g, f, conds))

    @covers(("condition", 77))
    def test_galnet_on_rc(self):
        """D-BT12/003 Galnet #0 step 1 condition 77: this unit is on RC (draw); on GC it is not."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, cid_of("D-BT12/003"), "FL")
        ab = g.ability_of(g.inst[u].cid, 0)
        c = ab.st[1]["conditions"][0]
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "auto")
        self.assertTrue(ip.condition(g, f, c))
        g.move(u, "gc")
        self.assertFalse(ip.condition(g, f, c))


class PickedOptions(unittest.TestCase):
    @covers(("action", 502))
    def test_cadenza_options(self):
        """DZ-BT11/016 Krysrain Cadenza #0: dynamic 160 = 4 different units chosen -> 2 options, 5 -> 4, a shared name
        -> 1; the choice picks that many different options and action 502 remembers them for condition 1124."""
        g = game(S)
        main_of(g, 0)
        kc = set_vg(g, 0, cid_of("DZ-BT11/016"))
        ab = g.ability_of(g.inst[kc].cid, 0)
        f = ip.Frame(ab, 0, kc, g.inst[kc].cid, "act")
        names, us = set(), []
        for c in DB["cards"].values():
            if c.is_unit and c.grade <= 2 and c.name not in names and len(us) < 5:
                names.add(c.name)
                us.append(put(g, 0, c.id, ip.RCS[len(us)]))
        f.sel[0] = us[:3]
        self.assertEqual(ip.options_to_pick(g, f, 160), 1)
        f.sel[0] = us[:4]
        self.assertEqual(ip.options_to_pick(g, f, 160), 2)
        f.sel[0] = us
        self.assertEqual(ip.options_to_pick(g, f, 160), 2 if ip.engine_at_least(189) else 4)   # 189: 1126 skips the choice
        st = {"conditions": [{"kind": 18, "count": 3}], "costs": [], "selects": [], "effects": []}
        sel = {"number": (160 << 16) | 4}
        self.assertFalse(ip._do_select(g, f, st, sel))                    # asks the first option
        picks = (2, 0) if ip.engine_at_least(189) else (2, 0, 3, 1)
        for k in (2, 0, 3, 1):
            if g.pending and g.pending[1] == "ab_option":
                f.answer = ("option", k)
                ip._do_select(g, f, st, sel)
        self.assertEqual(f.options, list(picks))
        self.assertEqual(f.option, 2)
        ip.effect(g, f, {"action": 502, "target": 0x210000})
        self.assertTrue(ip.condition(g, f, {"kind": 1124, "count": picks[-2]}))
        f.options = []
        self.assertTrue(ip.condition(g, f, {"kind": 1124, "count": picks[-1]}))   # the remembered list stays


class ClanIconZone(unittest.TestCase):
    @covers(("zone low", 0xF1))
    def test_zone_f1(self):
        """Zone low 0xF1 (mod engine): the zone's cards only while your vanguard has a clan icon."""
        g = game(S)
        main_of(g, 0)
        h = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "hand")
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.clan))
        self.assertIn(h, ip.zone_cards(g, 0, 0x400F1))
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and not c.clan))
        self.assertEqual(ip.zone_cards(g, 0, 0x400F1), [])


class RideDeckDiscard(unittest.TestCase):
    @covers(("event", 284), ("event", 272))
    def test_falhart_discarded_for_ride_deck(self):
        """DZ-BT01/003 Dragritter, Falhart #0: discarded from hand for the ride deck's cost (FightActPhaseUseRideDeck
        fires 284, and 272 when the ridden card is grade 3) -> CB 1 or EB 3, draw a card."""
        g = game(S)
        main_of(g, 0)
        g.phase = "ride"
        fal = to(g, 0, cid_of("DZ-BT01/003"), "hand")
        damage(g, 0, 1)
        r = next(u for u in g.p[0].ride_deck if g.grade(u) == g.vg_grade(0) + 1)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, subject)), real(ev, subject, fsub, player, **kw))
        try:
            g._do_ride(0, ("ride_deck", r, fal), {})
        finally:
            g.fire = real
        self.assertIn((284, fal), got)
        self.assertNotIn((272, fal), got)
        hand = len(g.p[0].hand)
        settle(g)
        self.assertEqual(len(g.p[0].hand), hand + 1)
        g = game(S)                                                      # riding a grade 3: 272 too
        main_of(g, 0)
        g.phase = "ride"
        r3 = next(u for u in g.p[0].ride_deck if g.grade(u) == 3)
        fal = to(g, 0, cid_of("DZ-BT01/003"), "hand")
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, subject)), real(ev, subject, fsub, player, **kw))
        try:
            g._do_ride(0, ("ride_deck", r3, fal), {})
        finally:
            g.fire = real
        self.assertLess(got.index((272, fal)), got.index((284, fal)))


class PersonaChecks(unittest.TestCase):
    @covers(("condition", 327), ("zone low", 0x9B))
    def test_persona_shield_ticket(self):
        """DZ-BT07/002 Qawsqozah #0: reveal a persona ride card from the ride deck (zone 0xb009b) OR have a persona ride
        vanguard (condition 327)."""
        g = game(S)
        main_of(g, 0)
        u = to(g, 0, cid_of("DZ-BT07/002"), "hand")
        ab = g.ability_of(g.inst[u].cid, 0)
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "auto")
        rd = ip.zone_cards(g, 0, 0xB009B, f, u)
        self.assertTrue(all(g.card(x).persona for x in rd))
        self.assertEqual(set(rd), {x for x in g.p[0].ride_deck if g.card(x).persona})
        c327 = {"zone": 0x20001, "kind": 327}
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.persona))
        self.assertTrue(ip.condition(g, f, c327))
        set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and not c.persona))
        self.assertFalse(ip.condition(g, f, c327))


class DifferentNameFromVanguard(unittest.TestCase):
    @covers(("zone low", 0x42))
    def test_summit_flare_look(self):
        """DZ-BT05/003 Summit Flare Dragon #1 step 1: among the looked-at cards, a grade 3 or greater card with a
        different card name from your vanguard (zone 0x1a0042)."""
        g = game(S)
        main_of(g, 0)
        vg = set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3))
        same = to(g, 0, g.inst[vg].cid, "looked")
        other = to(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.name != g.card(vg).name), "looked")
        low = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "looked")
        u = to(g, 0, cid_of("DZ-BT05/003"), "hand")
        ab = g.ability_of(g.inst[u].cid, 1)
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "act")
        sel = ab.st[1]["selects"][0]
        got = ip.select_cands(g, f, sel)
        self.assertIn(other, got)
        self.assertNotIn(same, got)
        self.assertNotIn(low, got)


class InlineResultConditions(unittest.TestCase):
    @covers(("condition", 208), ("condition", 242), ("condition", 261), ("condition", 284), ("condition", 328),
            ("condition", 336), ("condition", 202), ("condition", 264))
    def test_result_list(self):
        """Conditions written inline in condition_dispatcher over this ability's result list: 208 CounterBlast,
        242 not chosen, 261 CounterCharge, 284 / 336 (not) SoulBlast, 328 EnergyBlast; 202 a trigger unit soul charged,
        264 a trigger unit discarded."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f = ip.Frame(g.card(u).abilities[0] if g.card(u).abilities else None, 0, u, g.inst[u].cid, "auto")
        cond = lambda k: ip.condition(g, f, {"kind": k})
        self.assertFalse(cond(208))
        self.assertTrue(cond(242))
        self.assertTrue(cond(336))
        trig = to(g, 0, find(lambda c: c.type == cdb.T_TRIGGER), "soul")
        unit = to(g, 0, find(lambda c: c.type == cdb.T_UNIT), "drop")
        f.results += [(ip.RES_CB, u), (ip.RES_CHOSEN, None), (0x2E, u), (0x25, u), (0x31, None), (0x23, unit),
                      (ip.RES_DISCARD, unit)]
        for k in (208, 261, 284, 328):
            self.assertTrue(cond(k), k)
        self.assertFalse(cond(242))
        self.assertFalse(cond(336))
        self.assertFalse(cond(202))
        self.assertFalse(cond(264))
        f.results += [(0x23, trig), (ip.RES_DISCARD, trig)]
        self.assertTrue(cond(202))
        self.assertTrue(cond(264))


class CostStatuses(unittest.TestCase):
    @covers(("action", 156))
    def test_aundra_free_ride(self):
        """DZ-BT02/068 Unison Dragon, Aundra #0 (CONT on VC, "Child Dragon, Aundra" in soul): "Dragconnector,
        Grhyaundra" rides from the ride deck without the discard (status 76)."""
        g = game(S)
        main_of(g, 0)
        g.phase = "ride"
        au = set_vg(g, 0, cid_of("DZ-BT02/068"))
        tgt = to(g, 0, 6400, "ride_deck")
        g.inst[tgt].face_down = True
        if g.grade(tgt) != g.grade(au) + 1:
            self.skipTest("grades")
        self.assertNotIn(("ride_deck", tgt, None), g._ride_moves(0))
        to(g, 0, 6469, "soul")
        g._cc = None
        self.assertIn(("ride_deck", tgt, None), g._ride_moves(0))
        hand = len(g.p[0].hand)
        g._do_ride(0, ("ride_deck", tgt, None), {})
        self.assertEqual(g.vg(0), tgt)
        self.assertEqual(len(g.p[0].hand), hand)

    @covers(("action", 157), ("action", 195), ("zone high", 0x76))
    def test_cb_minus(self):
        """Status 77 (action 157): the next CB costs 1 less, then it is gone; status 97 (action 195): the unit's own
        AUTO abilities cost CB 1 less."""
        g = game(S)
        main_of(g, 0)
        damage(g, 0, 2)
        vg = g.vg(0)
        u = put(g, 0, cid_of("DZ-BT01/003"), "FL")
        f = ip.Frame(g.ability_of(g.inst[u].cid, 0), 0, u, g.inst[u].cid, "auto")
        cb2 = {"cost": 0x20001}
        self.assertEqual(ip.cost_cands(g, f, cb2)[1], 2)
        ip.effect(g, f, {"action": 157, "target": 0x260001, "amount": 1, "duration": 1})
        self.assertEqual(ip.cost_cands(g, f, cb2)[1], 1)
        ip.pay_entry(g, f, cb2, None)
        self.assertEqual(sum(1 for d in g.p[0].damage if g.inst[d].face_down), 1)
        self.assertEqual(ip.cost_cands(g, f, cb2)[1], 2)                  # used up
        ip.effect(g, f, {"action": 195, "target": 0x210000, "amount": 1, "duration": 1})
        self.assertEqual(ip.cost_cands(g, f, cb2)[1], 1)
        f2 = ip.Frame(g.ability_of(g.inst[u].cid, 0), 0, u, g.inst[u].cid, "act")
        self.assertEqual(ip.cost_cands(g, f2, cb2)[1], 2)                 # AUTO abilities only
        vg_ = g.vg(0)                                                     # status 77 on a card (D-PR/678: one of your
        cands = ip.zone_cards(g, 0, 0x760001, f, u)                       # vanguards or hearts, zone 0x76)
        self.assertEqual(cands, [vg_])
        fv = ip.Frame(None, 0, vg_, g.inst[vg_].cid, "act")
        ip.effect(g, f, {"action": 157, "target": 0x210000, "amount": 1, "duration": 1})   # (on u)
        self.assertEqual(ip.cost_cands(g, fv, cb2)[1], 2)
        self.assertEqual(ip.cost_cands(g, f2, cb2)[1], 1)
        ip.pay_entry(g, f2, cb2, None)
        self.assertEqual(ip.cost_cands(g, f2, cb2)[1], 2)


class EffectBoost(unittest.TestCase):
    @covers(("action", 165), ("zone low", 0x39), ("zone high", 0x3E))
    def test_lianorn_boost_all(self):
        """D-BT06/013 Grand March of Full Bloom, Lianorn #1: when it attacks, boost it with all of your back row {STAND}
        units with Boost (FightActBoost, target 0xc0039); with three or more (zone high 0x3e = this ability's boost
        results) it gets drive +1 and ..."""
        g = game(S)
        damage(g, 0, 1)
        lia = set_vg(g, 0, cid_of("D-BT06/013"))
        boosters = [c for c in DB["cards"].values() if c.is_unit and c.skill == cdb.SK_BOOST and c.grade == 1]
        us = [put(g, 0, boosters[k].id, pos) for k, pos in enumerate(("BL", "BC", "BR"))]
        for _ in range(2):
            to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "soul")
            to(g, 0, find(lambda c: c.is_unit and c.grade == 2), "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        before = g.power(lia)
        settle(g)
        self.assertTrue(all(g.inst[u].rested for u in us))
        self.assertEqual(sorted(g.battle.extra_boosters), sorted(us))
        self.assertEqual(g.power(lia), before + sum(g.power(u, battle_bonus=False) for u in us))

    @covers(("zone high", 0x44), ("zone high", 0x35), ("zone high", 0x31), ("zone high", 0x57), ("zone high", 0x5C))
    def test_result_highs(self):
        """Zone highs that target_collect resolves from this ability's result list: 0x44 the unit moved to GC (0x10),
        0x35 soul charged (0x23), 0x31 called (3), 0x57 stood (0x13), 0x5c unlocked (0x1e)."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f = ip.Frame(None, 0, u, g.inst[u].cid, "auto")
        for hi, t in ((0x44, 0x10), (0x35, 0x23), (0x31, 3), (0x57, 0x13), (0x5C, 0x1E)):
            self.assertEqual(ip.zone_cards(g, 0, hi << 16, f, u), [])
            f.results.append((t, u))
            self.assertEqual(ip.zone_cards(g, 0, hi << 16, f, u), [u])


class ChooseRCs(unittest.TestCase):
    @covers(("select mode", 0x15), ("zone high", 0x4A))
    def test_sublimate_lance(self):
        """D-BT08/035 Sublimate Lance Dragon #0: choose one of your opponent's RCs (select mode 0x15 on zone 0xe) and
        bind all of the cards on it (target 0x4a000e)."""
        g = game(S)
        main_of(g, 0)
        damage(g, 0, 2)
        sl = put(g, 0, cid_of("D-BT08/035"), "FL")
        weak = put(g, 1, find(lambda c: c.is_unit and c.grade == 0), "BL")
        strong = put(g, 1, find(lambda c: c.is_unit and c.grade == 3), "FR")
        f = ip.Frame(g.ability_of(g.inst[sl].cid, 0), 0, sl, g.inst[sl].cid, "auto")
        g.frames.append(f)
        asked = []
        settle(g, lambda g_, k, ms: asked.append(ms) or ms[0] if k == "ab_rc" else None)
        self.assertEqual(asked[0][0], ("rc", 1, "FR"))
        self.assertEqual(g.zone_of(strong), "bind")
        self.assertEqual(g.pos_of(weak), "BL")

    @covers(("zone high", 0x2C), ("zone high", 0x69), ("zone high", 0x52), ("zone high", 0x72), ("zone high", 0x73))
    def test_more_highs(self):
        g = game(S)
        main_of(g, 1)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        o = put(g, 1, find(lambda c: c.is_unit and c.grade == 2), "FR")
        f = ip.Frame(None, 0, u, g.inst[u].cid, "auto", {"attacker": g.vg(1), "subject": o})
        self.assertEqual(ip.zone_cards(g, 0, 0x2C000E, f, u), [g.vg(1)])
        self.assertEqual(ip.zone_cards(g, 0, 0x2C0000, f, u), [])
        self.assertEqual(ip.zone_cards(g, 0, 0x69000E, f, u), [o])
        d = to(g, 0, find(lambda c: c.is_unit and c.grade == 2), "drop")
        f.sel[0] = [d]
        self.assertEqual(ip.zone_cards(g, 0, 0x520000, f, u), [d, u])
        self.assertEqual(ip.zone_cards(g, 0, 0x720000, f, u), [o, u])
        self.assertIn(d, ip.zone_cards(g, 0, 0x730001, f, u))


class PowerSetters(unittest.TestCase):
    @covers(("action", 168), ("action", 203))
    def test_power_to_n(self):
        """Action 168: the power increases or decreases to N; action 203 (status 103 ChangeBasePower): the original
        power becomes N (other power changes still add)."""
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 1 and c.power == 8000), "FL")
        f = ip.Frame(None, 0, u, g.inst[u].cid, "auto")
        g.add_mod(u, "power", 3000, g.turn)
        ip.effect(g, f, {"action": 168, "target": 0x210000, "amount": 15000, "duration": 1})
        self.assertEqual(g.power(u, battle_bonus=False), 15000)
        v = put(g, 0, find(lambda c: c.is_unit and c.grade == 1 and c.power == 8000), "FR")
        g.add_mod(v, "power", 2000, g.turn)
        f2 = ip.Frame(None, 0, v, g.inst[v].cid, "auto")
        ip.effect(g, f2, {"action": 203, "target": 0x210000, "amount": 13000, "duration": 1})
        self.assertEqual(g.power(v, battle_bonus=False), 15000)

    @covers(("zone low", 0x15), ("zone low", 0x78), ("zone low", 0x5C), ("zone low", 0x36), ("zone low", 0x64))
    def test_lows(self):
        g = game(S)
        main_of(g, 0)
        a = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        b = put(g, 1, find(lambda c: c.is_unit and c.grade == 2), "FR")
        c = put(g, 1, find(lambda c: c.is_unit and c.grade == 0), "BR")
        self.assertEqual(set(ip.zone_cards(g, 0, 0x30015)), {a, b, c})
        self.assertEqual(set(ip.zone_cards(g, 0, 0x30078)), {a, b})
        self.assertEqual(ip.zone_cards(g, 0, 0x30036, None, a), [])
        self.assertEqual(ip.zone_cards(g, 1, 0x30036, None, c), [b])
        same = put(g, 0, g.inst[a].cid, "BL")
        self.assertNotIn(same, ip.zone_cards(g, 0, 0x3005C, None, a))
        g.inst[a].locked = True
        self.assertEqual(ip.zone_cards(g, 0, 0xC0064), [a])


class SmallConditions(unittest.TestCase):
    @covers(("condition", 143), ("condition", 183), ("condition", 12))
    def test_small(self):
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, cid_of("D-BT12/003"), "FL")
        f = ip.Frame(g.ability_of(g.inst[u].cid, 0), 0, u, g.inst[u].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 143}))
        ip.effect(g, f, {"action": 16, "target": 0x260001, "duration": 1})
        self.assertFalse(ip.condition(g, f, {"kind": 143}))               # Final Rush is not Final Burst
        ip.effect(g, f, {"action": 218, "target": 0x260001, "duration": 1})
        self.assertTrue(ip.condition(g, f, {"kind": 143}))
        self.assertFalse(ip.condition(g, f, {"kind": 183, "zone": 0x210000}))
        g.move(u, "gc")
        self.assertTrue(ip.condition(g, f, {"kind": 183, "zone": 0x210000}))
        f.ctx["revealed"] = []
        o = to(g, 0, find(lambda c: c.is_order), "drop")
        f.sel[0] = [o]
        self.assertFalse(ip.condition(g, f, {"kind": 12, "zone": 0x1b0000}))
        f.sel[0] = [o, u]
        self.assertTrue(ip.condition(g, f, {"kind": 12, "zone": 0x1b0000}))


class PerXDressMarkers(unittest.TestCase):
    @covers(("action", 47), ("action", 225))
    def test_per_dress_and_markers(self):
        """D-BT01/001 Vairina Valiente #1 (CONT): +5000 per originalDress (action 47); D-BT09/016 Griphogila #0: +5000
        per Dragontree marker on your RC (action 225)."""
        g = game(S)
        main_of(g, 0)
        va = put(g, 0, cid_of("D-BT01/001"), "FL")
        base = g.power(va, battle_bonus=False)
        d1 = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "drop")
        g.make_dress(d1, va)
        g._cc = None
        self.assertEqual(g.power(va, battle_bonus=False), base + 5000)
        gr = set_vg(g, 0, cid_of("D-BT09/016"))
        f = ip.Frame(None, 0, gr, g.inst[gr].cid, "auto")
        g.p[0].markers = {"FR": [4401], "BR": [4401]}
        self.assertEqual(g._cont_count(225, {"amount": 1}, 0, gr), 2)


class BindRetireCosts(unittest.TestCase):
    @covers(("cost", 35), ("cost", 48))
    def test_costs(self):
        """Cost 35 binds this unit face down (DZ-BT02/067 Implecarriage Dragon #0); cost 48 retires one or more, up to
        N (DZ-BT10/001 Dhinbarada #1: up to five)."""
        g = game(S)
        main_of(g, 0)
        im = put(g, 0, cid_of("DZ-BT02/067"), "FL")
        f = ip.Frame(g.ability_of(g.inst[im].cid, 0), 0, im, g.inst[im].cid, "auto")
        e35 = f.ab.st[0]["costs"][0]
        self.assertTrue(ip.cost_payable(g, f, e35))
        ip.pay_entry(g, f, e35, None)
        self.assertEqual(g.zone_of(im), "bind")
        self.assertTrue(g.inst[im].face_down)
        us = [put(g, 0, find(lambda c: c.is_unit and c.grade == 1), p) for p in ("FR", "BL", "BR")]
        e48 = {"zone": 0x30001, "place": 63, "cost": 0x50030}
        opts = ip.cost_options(g, f, e48)
        self.assertIn((min(us),), opts)
        self.assertIn(tuple(sorted(us)), opts)
        ip.pay_entry(g, f, e48, us[:2])
        self.assertEqual([g.zone_of(u) for u in us], ["drop", "drop", "circle"])
        self.assertEqual(sum(1 for t, _u in f.results if t == ip.RES_RETIRE), 2)


class RevolFormPlaced(unittest.TestCase):
    @covers(("event", 135), ("event", 136), ("event", 179))
    def test_placed_by_keyword_11(self):
        """A vanguard placed while a keyword 11 ({i:28}) ability resolves fires 135 / 136 / 179."""
        g = game(S)
        main_of(g, 0)
        src = next(c for c in DB["cards"].values() if any(a.keyword == 11 for a in c.abilities))
        ab = next(a for a in src.abilities if a.keyword == 11)
        holder = g.vg(0)
        f = ip.Frame(ab, 0, holder, src.id, "auto")
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append(ev), real(ev, subject, fsub, player, **kw))
        try:
            g._res_frame = f
            g._vc_placed_events(0, holder, None, "hand")
            g._res_frame = None
            n = len(got)
            g._vc_placed_events(0, holder, None, "hand")
        finally:
            g.fire = real
        self.assertTrue({135, 136, 179} <= set(got[:n]))
        self.assertFalse({135, 136, 179} & set(got[n:]))


class NameGradeModes(unittest.TestCase):
    @covers(("select mode", 15), ("select mode", 20))
    def test_same_name_and_different_grades(self):
        """Select mode 15: the chosen cards share a card name; mode 20: called cards have different grades."""
        g = game(S)
        main_of(g, 0)
        a = find(lambda c: c.is_unit and c.grade == 1)
        b = find(lambda c: c.is_unit and c.grade == 1 and DB["cards"][c.id].name != DB["cards"][a].name)
        d1, d2 = to(g, 0, a, "drop"), to(g, 0, b, "drop")
        d3 = g._new(a, 0)                                                 # a second copy
        g.p[0].hand.append(d3)
        g.inst[d3].zone = "hand"
        g.move(d3, "drop")
        u = g.vg(0)
        f = ip.Frame(None, 0, u, g.inst[u].cid, "auto")
        st = {"conditions": [], "costs": [], "selects": [], "effects": []}
        sel = {"zone": 0x60001, "number": 0x2000F}
        ip._do_select(g, f, st, sel)
        first = [m[1] for m in g.pending[2]["options"] if m[0] == "pick"]
        self.assertNotIn(d2, first)                                       # no partner with its name
        f.answer = ("pick", d1)
        self.assertTrue(ip._do_select(g, f, st, sel))                     # the only same-name partner is taken
        self.assertEqual(f.sel[0], [d1, d3])
        f2 = ip.Frame(None, 0, u, g.inst[u].cid, "auto")
        g2a = to(g, 0, find(lambda c: c.is_unit and c.grade == 2), "soul")
        s1 = to(g, 0, b, "soul")
        sel20 = {"zone": 0x80001, "number": 0x40014, "chooser": 256}
        f2.picks = [(s1, "FL")]
        ip._do_select(g, f2, st, sel20)
        opts = [m[1] for m in g.pending[2]["options"] if m[0] == "pick"]
        self.assertIn(g2a, opts)
        self.assertTrue(all(g.grade(x) != 1 for x in opts))


class BlitzOrders(unittest.TestCase):
    @covers(("action", 141), ("condition", 221))
    def test_blitz_in_guard_step(self):
        """10.5.1.2.5: the defending player may play a blitz order from hand in the guard step (order limit, grade);
        status 220 CannotPlayBlitzFromHand (action 141) stops it; condition 221 sees it for the rest of the battle."""
        g = game(S)
        main_of(g, 0)
        bz = next(c for c in DB["cards"].values() if c.is_order and c.order_kind == 2 and c.grade == 0
                  and any(a.kind == 4 and not a.st[0]["costs"] for a in c.abilities if a.st))
        u = to(g, 1, bz.id, "hand")
        to_battle(g)
        g.apply(("attack", "VC", "VC", False))
        settle(g)
        moves = g.legal_moves()
        self.assertEqual(g.pending[1], "guard")
        self.assertIn(("blitz", u), moves)
        g.apply(("blitz", u))
        settle(g)
        self.assertNotEqual(g.zone_of(u), "hand")
        f = ip.Frame(None, 1, g.vg(1), g.inst[g.vg(1)].cid, "auto")
        self.assertTrue(ip.condition(g, f, {"kind": 221}))
        self.assertNotIn(("blitz", u), g._guard_moves(1))                 # the order limit
        g2 = game(S)
        main_of(g2, 0)
        u2 = to(g2, 1, bz.id, "hand")
        f2 = ip.Frame(None, 0, g2.vg(0), g2.inst[g2.vg(0)].cid, "auto")
        ip.effect(g2, f2, {"action": 141, "target": 0x26000E, "duration": 1})
        to_battle(g2)
        g2.apply(("attack", "VC", "VC", False))
        settle(g2)
        self.assertNotIn(("blitz", u2), g2.legal_moves())


class OrderLimitAndVanguardHistory(unittest.TestCase):
    @covers(("condition", 196), ("condition", 197), ("action", 233))
    def test_conditions(self):
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 196}))
        self.assertTrue(ip.condition(g, f, {"kind": 197}))
        g.hist(1, 0x27, g.vg(1), flags=1)
        self.assertTrue(ip.condition(g, f, {"kind": 196}))
        self.assertFalse(ip.condition(g, f, {"kind": 197}))
        o = to(g, 0, find(lambda c: c.is_order and c.order_kind == 1 and c.grade == 0), "hand")
        g.p[0].orders_played = 1
        ok1 = g._order_ok(0, o)
        ip.effect(g, f, {"action": 233, "target": 0x260001, "amount": 2, "duration": 1})
        self.assertFalse(ok1)
        self.assertEqual(g.pstatus(0, "order_limit")[0], 2)


class BoostedRearGuardOnly(unittest.TestCase):
    def test_hi_79_rc_only(self):
        """Zone high 0x79 (the boosted unit) takes only a rear-guard: DZ-BT10/029 Barwell #1 boosting the vanguard
        returned it to hand (the hunt's "no vanguard" crash)."""
        g = game(S)
        main_of(g, 0)
        r = put(g, 0, find(lambda c: c.is_unit and c.grade == 1), "FL")
        f = ip.Frame(None, 0, r, g.inst[r].cid, "auto", {"boosted": g.vg(0)})
        self.assertEqual(ip.zone_cards(g, 0, 0x790000, f, r), [])
        f.ctx["boosted"] = r
        self.assertEqual(ip.zone_cards(g, 0, 0x790000, f, r), [r])


class FaceChangeAndDistinctSB(unittest.TestCase):
    @covers(("action", 142), ("cost", 24))
    def test_face_change_and_sb_grades(self):
        g = game(S)
        main_of(g, 0)
        d = to(g, 0, find(lambda c: c.is_unit and c.grade == 1), "damage")
        g.inst[d].face_down = False
        f = ip.Frame(None, 0, d, g.inst[d].cid, "act")
        ip.effect(g, f, {"action": 142, "target": 0x230002})
        self.assertTrue(g.inst[d].face_down)
        for gr in (0, 1, 1, 2):
            g.p[0].soul.append(g._new(find(lambda c, gr=gr: c.is_unit and c.grade == gr), 0))
            g.inst[g.p[0].soul[-1]].zone = "soul"
        e = {"cost": 0x30018}
        self.assertTrue(ip.cost_payable(g, f, e))
        opts = ip.cost_options(g, f, e)
        self.assertTrue(opts and all(len({g.grade(u) for u in o}) == 3 for o in opts))
        self.assertFalse(ip.cost_payable(g, f, {"cost": 0x40018}))


class BT16Handover(unittest.TestCase):
    @covers(("event", 310), ("action", 296))
    def test_opponent_ride_phase_and_raizer(self):
        """FightRidePhase fires 9 to the turn player, then 310 to the opponent; EB01/001 Perfect Raizer #1: +3000 per
        "Raizer" (name part 0x72) card in soul (per_x 0x1402f71ca); PR/0092 (CONT {Hand}, action 292) cannot be
        normal ridden."""
        g = game(V)
        main_of(g, 0)
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, player)), real(ev, subject, fsub, player, **kw))
        try:
            g.phase, g.pending = "ride", None
            g.p[0].ride_phase_fired = 0
            g._phase_ride()
        finally:
            g.fire = real
        self.assertLess(got.index((9, 0)), got.index((310, 1)))
        self.assertEqual(g._cont_count(296, {"amount": 1}, 0, g.vg(0)),
                         sum(1 for u in g.p[0].soul if cdb.has_name_part(g.card(u), 0x72, g.parts)))
        ex = next((c for c in DB["cards"].values() if c.code == "PR/0092"), None)
        if ex is not None:
            g2 = game(V)
            main_of(g2, 0)
            u = to(g2, 0, ex.id, "hand")
            set_vg(g2, 0, find(lambda c: c.is_unit and c.grade == ex.grade - 1 and c.reg != 0))
            g2._cc = None
            self.assertNotIn(("ride", u), g2._ride_moves(0))


class Attach(unittest.TestCase):
    @covers(("action", 263), ("action", 264), ("zone high", 0x62), ("zone high", 0x78))
    def test_grand_arms_silhouette(self):
        """DZ-BT12/008 Grand Arms, Silhouette: #1 attaches up to two "Armed Arms" rear-guards with different names to
        the vanguard (action 263): it gets their power and abilities (StrongRight's CONT: both attached -> critical +1);
        #2 moves one back to an open RC as {STAND} (action 264, zone 0x62); D-PR/775 Winston reads zone 0x78; at the end
        phase the rest go to RCs at rest (9.11.6)."""
        g = game(S)
        main_of(g, 0)
        sil = set_vg(g, 0, cid_of("DZ-BT12/008"))
        r = put(g, 0, cid_of("DZ-BT12/028"), "FL")
        l = put(g, 0, cid_of("DZ-BT12/051"), "FR")
        base = g.power(sil, battle_bonus=False)
        f = ip.Frame(g.ability_of(g.inst[sil].cid, 1), 0, sil, g.inst[sil].cid, "auto")
        f.sel[0] = [r, l]
        ip.effect(g, f, {"action": 263, "target": 0x1B0000})
        self.assertEqual(g.zone_of(r), "attached")
        self.assertEqual(sorted(g.attached_to(sil)), sorted([r, l]))
        self.assertIsNone(g.p[0].circles["FL"])
        g._cc = None
        self.assertEqual(g.power(sil, battle_bonus=False),
                         base + g.power(r, battle_bonus=False) + g.power(l, battle_bonus=False))
        self.assertEqual(g.crit(sil), 2)                                     # StrongRight #0 on the vanguard
        self.assertEqual(sorted(ip.zone_cards(g, 0, 0x620001, f, sil)), sorted([r, l]))
        self.assertEqual(sorted(ip.zone_cards(g, 0, 0x780001, f, None)), sorted([r, l]))
        self.assertTrue(any(c == g.inst[r].cid for _a, c in g.abilities_of(sil)))
        g.validate()
        f2 = ip.Frame(g.ability_of(g.inst[sil].cid, 2), 0, sil, g.inst[sil].cid, "auto")
        g.frames.append(f2)
        settle(g, lambda g_, k, ms: next((m for m in ms if m[0] == "pick" and m[1] == l), None) if k == "ab_select"
              else (("circle", "BL") if k == "ab_circle" and ("circle", "BL") in ms else None))
        self.assertEqual(g.pos_of(l), "BL")
        self.assertFalse(g.inst[l].rested)
        g.validate()
        g.phase, g.pending = "end", None
        g._phase_end()
        self.assertEqual(g.zone_of(r), "circle")
        self.assertTrue(g.inst[r].rested)
        self.assertEqual(g.attached_to(sil), [])
        g.validate()

    def test_vanguard_leaves(self):
        """13.12: the attached unit's vanguard leaves VC -> it moves to an RC."""
        g = game(S)
        main_of(g, 0)
        sil = set_vg(g, 0, cid_of("DZ-BT12/008"))
        r = put(g, 0, cid_of("DZ-BT12/028"), "FL")
        self.assertTrue(g.attach(r, sil))
        nv = to(g, 0, find(lambda c: c.is_unit and c.grade == 3 and "Silhouette" not in c.name), "hand")
        g._place_vg(0, nv, sil)                                             # a ride: the old vanguard to the soul
        self.assertEqual(g.zone_of(sil), "soul")
        self.assertEqual(g.zone_of(r), "circle")
        g.validate()

    @covers(("action", 37), ("action", 38))
    def test_eldobreath_double(self):
        g = game(S)
        main_of(g, 0)
        u = put(g, 0, find(lambda c: c.is_unit and c.grade == 2), "FL")
        p0 = g.power(u, battle_bonus=False)
        f = ip.Frame(None, 0, u, g.inst[u].cid, "auto")
        ip.effect(g, f, {"action": 37, "target": 0xC0007, "amount": 2, "duration": 1})
        ip.effect(g, f, {"action": 38, "target": 0xC0007, "amount": 2, "duration": 1})
        self.assertEqual(g.power(u, battle_bonus=False), 2 * p0)
        self.assertEqual(g.crit(u), 2)


class StrideStep(unittest.TestCase):
    @covers(("cost", 27), ("action", 201), ("action", 206), ("event", 187), ("event", 186), ("event", 300),
            ("cost", 28), ("cost", 31), ("zone low", 0x5B))
    def test_stride_step(self):
        """DZ-BT06/005 Chronoscommand Dragon: with "you can perform Stride" (action 201) and grade 3 vanguards, the
        stride step offers it; its cost (cost 18 option: discard a total grade >= 3, cost 27) is paid, it strides on VC
        with the vanguard as its heart (name + power + 15000), event 187 for the discards; at end of turn it returns to
        the G zone face up (Generation Break 1) and the heart is the vanguard again."""
        g = game(S)
        main_of(g, 0)
        old = set_vg(g, 0, find(lambda c: c.is_unit and c.grade == 3 and c.power > 0))
        set_vg(g, 1, find(lambda c: c.is_unit and c.grade == 3 and c.power > 0))
        gu = take(g, 0, cid_of("DZ-BT06/005"))
        g.move(gu, "gzone")
        g.inst[gu].face_down = True
        self.assertEqual(g._stride_moves(0), [])                       # no "can Stride" effect yet
        f = ip.Frame(g.card(old).abilities[0], 0, old, g.inst[old].cid, "auto")
        ip.effect(g, f, {"action": 201, "target": 0x260001, "duration": 1})
        self.assertEqual(g._stride_moves(0), [("stride", gu)])
        for u in list(g.p[0].hand):
            g.move(u, "deck_bottom")
        h3 = to(g, 0, find(lambda c: c.is_unit and c.grade == 3), "hand")
        bunny = to(g, 0, cid_of("DZ-SS02/009"), "hand")
        fs = ip.Frame(g.card(gu).abilities[0], 0, gu, g.inst[gu].cid, "stride")
        self.assertEqual(ip.stride_grade(g, bunny, fs), 3)                # action 206: discarded as grade 3
        got = []
        real = g.fire
        g.fire = lambda ev, subject, fsub=None, player=None, **kw: (got.append((ev, subject)), real(ev, subject, fsub, player, **kw))
        try:
            g.phase, g.pending = "stride_step", None
            g._run()
            self.assertEqual(g.pending[1], "stride")
            g.apply(("stride", gu))
            settle(g)
        finally:
            g.fire = real
        self.assertEqual(g.vg(0), gu)
        self.assertEqual(g.zone_of(old), "heart")
        self.assertIn(g.card(old).name, g.names(gu))
        self.assertEqual(g.power(gu, battle_bonus=False), g.power(old, battle_bonus=False) + 15000)
        self.assertTrue(any(e == 187 for e, _u in got))
        self.assertTrue(any(r[0] == 69 for r in g.p[0].turn_hist))       # history 69 Stride
        self.assertTrue(any(e == 186 for e, _u in got))
        f28 = ip.Frame(g.card(gu).abilities[0], 0, gu, g.inst[gu].cid, "auto")
        g2u = take(g, 0, cid_of("DZ-BT06/009"))
        g.move(g2u, "gzone")
        g.inst[g2u].face_down = True
        ip.pay_entry(g, f28, {"zone": 0x470003, "cost": 0x1001C}, [g2u])
        self.assertFalse(g.inst[g2u].face_down)                        # cost 28: turned face up
        rd = next(iter(g.ride_deck_cards), None)
        if rd is not None:
            g.move(rd, "drop")
            self.assertIn(rd, ip.zone_cards(g, 0, 0x6005B, f28, gu, None))
            ip.pay_entry(g, f28, {"zone": 0x6005B, "cost": 0x1001F}, [rd])
            self.assertEqual(g.zone_of(rd), "ride_deck")                 # cost 31
        g._stride_end(0)
        self.assertEqual(g.vg(0), old)
        self.assertEqual(g.zone_of(gu), "gzone")
        self.assertFalse(g.inst[gu].face_down)
        self.assertEqual(g.generation_break(0), 2)                     # gu + the card cost 28 turned face up
        g.validate()


class Worlds(unittest.TestCase):
    @covers(("condition", 25), ("condition", 26), ("condition", 27), ("action", 34), ("action", 35))
    def test_dark_night_and_abyssal(self):
        """D-BT01/043 #2 (CONT, order zone): only Worlds in your order zone (condition 25) -> 1 card Dark Night (34),
        2+ Abyssal Dark Night (35); conditions 26 / 27 read them (fighter_has_world)."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        worlds = [c.id for c in DB["cards"].values() if c.type == 10 and c.abilities and any(a.kind == 1 for a in c.abilities)]
        w1 = to(g, 0, cid_of("D-BT01/043"), "order_zone")
        g._cc = None
        self.assertTrue(ip.condition(g, f, {"kind": 25}))
        self.assertTrue(ip.condition(g, f, {"kind": 26}))
        self.assertFalse(ip.condition(g, f, {"kind": 27}))
        to(g, 0, next(w for w in worlds if w != g.inst[w1].cid), "order_zone")
        g._cc = None
        self.assertFalse(ip.condition(g, f, {"kind": 26}))
        self.assertTrue(ip.condition(g, f, {"kind": 27}))
        to(g, 0, next(c.id for c in DB["cards"].values() if c.type == 9), "order_zone")   # a Prison: not only Worlds
        g._cc = None
        self.assertFalse(ip.condition(g, f, {"kind": 25}))
        self.assertFalse(ip.condition(g, f, {"kind": 27}))


class CostOptions(unittest.TestCase):
    @covers(("cost", 18))
    def test_cb_or_eb(self):
        """DZ-BT01/003 #0: [CB 1 or EB 3] (cost 18 header, entries with entry condition 18 = option): the player picks
        a payable option and pays only it."""
        g = game(S)
        main_of(g, 0)
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        g.inst[d].face_down = False
        g.p[0].energy = 5
        holder = to(g, 0, cid_of("DZ-BT01/003"), "gc")
        f = ip.Frame(g.ability_of(g.inst[holder].cid, 0), 0, holder, g.inst[holder].cid, "auto")
        g.frames.append(f)
        asked = []

        def pick(g_, kind, moves):
            if kind == "ab_option":
                asked.append(sorted(m[1] for m in moves))
                return ("option", max(m[1] for m in moves))        # the EB option
            return None
        settle(g, pick)
        self.assertEqual(asked, [[0, 1]])
        self.assertEqual(g.p[0].energy, 2)
        self.assertFalse(g.inst[d].face_down)

    @covers(("cost", 33))
    def test_removal_cost(self):
        """DZ-BT03/043 #3: cost 33 (FightActRemoval) on this card (zone 0x230000): it leaves the game."""
        g = game(S)
        main_of(g, 0)
        u = to(g, 0, cid_of("DZ-BT03/043"), "hand")
        ab = g.ability_of(g.inst[u].cid, 3)
        f = ip.Frame(ab, 0, u, g.inst[u].cid, "act")
        e = ab.st[0]["costs"][0]
        self.assertTrue(ip.cost_payable(g, f, e))
        ip.pay_entry(g, f, e, None)
        self.assertEqual(g.zone_of(u), "removed")

    @covers(("condition", 98))
    def test_grade_sum(self):
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        for u in list(g.p[0].soul):
            g.move(u, "drop")
        g3 = next(c.id for c in DB["cards"].values() if c.is_unit and c.grade == 3)
        g2 = next(c.id for c in DB["cards"].values() if c.is_unit and c.grade == 2)
        to(g, 0, g3, "soul")
        to(g, 0, g2, "soul")
        self.assertTrue(ip.condition(g, f, {"kind": 98, "zone": 0x80001, "count": 5, "count_compare": 5}))
        self.assertFalse(ip.condition(g, f, {"kind": 98, "zone": 0x80001, "count": 6, "count_compare": 1}))


class ExeZones(unittest.TestCase):
    def test_zone_unions(self):
        """Zone highs from zone_high_resolve: 0x15 deck + hand, 0x16 drop + bind, 0x67 drop + damage face-up only."""
        g = game(S)
        main_of(g, 0)
        n = len(g.p[0].deck) + len(g.p[0].hand)
        self.assertEqual(len(ip.zone_cards(g, 0, 0x150001, None, g.vg(0))), n)
        d = to(g, 0, g.inst[g.p[0].deck[0]].cid, "damage")
        g.inst[d].face_down = True
        drop = to(g, 0, g.inst[g.p[0].deck[0]].cid, "drop")
        got = ip.zone_cards(g, 0, 0x670001, None, g.vg(0))
        self.assertIn(drop, got)
        self.assertNotIn(d, got)
        self.assertEqual(ip.zone_cards(g, 0, 0x16000E, None, g.vg(0)), list(g.p[1].drop) + list(g.p[1].bind))   # opponent's


class PostLows(unittest.TestCase):
    def test_vanguard_grade_and_positions(self):
        """Zone lows 0x1B (grade <cmp> your vanguard's), 0x7B front-left, 0x3D no Sentinel, applied after any high."""
        g = game(S)
        main_of(g, 0)
        vg = g.grade(g.vg(0))
        hand = list(g.p[0].hand)
        got = ip.zone_cards(g, 0, 0x4001B, None, g.vg(0), {"grade_compare": 2})
        self.assertEqual(sorted(got), sorted(u for u in hand if g.grade(u) <= vg))
        fl = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FL")
        fr = put(g, 0, g.inst[g.p[0].deck[0]].cid, "FR")
        self.assertEqual(ip.zone_cards(g, 0, 0x3007B, None, g.vg(0)), [fl])
        sent = [u for u in g.p[0].deck if g.card(u).sentinel][:1]
        for u in sent:
            g.move(u, "hand")
        self.assertFalse(set(sent) & set(ip.zone_cards(g, 0, 0x4003D, None, g.vg(0))))
        _ = fr


class PlayerStatuses(unittest.TestCase):
    @covers(("action", 16), ("action", 218), ("condition", 4))
    def test_final_rush(self):
        """D-BT04/004 #0: "until end of turn, you 'Final Rush'" (action 16, target 0x260001 = you); condition 4 reads
        status 10 FinalRush or 111 FinalBurst (action 218, D-BT09/005) on your fighter."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        self.assertFalse(ip.condition(g, f, {"kind": 4}))
        ip.effect(g, f, {"action": 16, "target": 0x260001, "duration": 1})
        self.assertTrue(ip.condition(g, f, {"kind": 4}))
        g.p[0].effects = [e for e in g.p[0].effects if not 0 < e[2] <= g.turn]     # end of turn
        self.assertFalse(ip.condition(g, f, {"kind": 4}))
        ip.effect(g, f, {"action": 218, "target": 0x260001, "duration": 4})       # until your opponent's next turn ends
        g.p[0].effects = [e for e in g.p[0].effects if not 0 < e[2] <= g.turn]
        self.assertTrue(ip.condition(g, f, {"kind": 4}))


class DifferentNames(unittest.TestCase):
    @covers(("condition", 72))
    def test_different_names_in_the_soul(self):
        """Condition 72 counts different card names among the selector's cards (zone 0x80001 = your soul here)."""
        g = game(S)
        main_of(g, 0)
        f = ip.Frame(g.card(g.vg(0)).abilities[0], 0, g.vg(0), g.inst[g.vg(0)].cid, "auto")
        for u in list(g.p[0].soul):
            g.move(u, "drop")
        names = {}
        for u in g.p[0].deck:
            names.setdefault(g.card(u).name, []).append(u)
        two = [us for us in names.values() if len(us) >= 2][:1][0]
        other = next(us for n, us in names.items() if us is not two)
        for u in two[:2] + other[:1]:
            g.move(u, "soul")
        self.assertEqual(ip.different_names(g, list(g.p[0].soul)), 2)
        self.assertTrue(ip.condition(g, f, {"kind": 72, "zone": 0x80001, "count": 2, "count_compare": 1}))
        self.assertFalse(ip.condition(g, f, {"kind": 72, "zone": 0x80001, "count": 3, "count_compare": 1}))


class Regarded(unittest.TestCase):
    @covers(("action", 99))
    def test_grade_status_in_the_soul(self):
        """DZ-BT04/081 Labarna #0 "{CONT}{Soul}: This card gets grade 2" (status 12 Grade; works off the field)."""
        g = game(S)
        main_of(g, 0)
        lab = take(g, 0, cid_of("DZ-BT04/081"))
        g.move(lab, "hand")
        g._cc = None
        self.assertEqual(g.grade(lab), g.card(lab).grade)
        g.move(lab, "soul")
        g._cc = None
        self.assertEqual(g.grade(lab), g.card(lab).grade + 2)       # status 12 ADDS (card_grade 0x140116e30, 2026-11-19)
        self.assertTrue(ip.filter_ok(g, lab, 22, g.card(lab).grade + 2))   # grade filter 22 = grade == N (eCompare 5 + 17)

    @covers(("action", 236))
    def test_also_regarded_as(self):
        """DZ-BT03/001 Shojodoji #0 (VC): also regarded as card 4000 "Peak Personage Stealth Rogue, Shojodoji"."""
        g = game(S)
        main_of(g, 0)
        sho = put(g, 0, cid_of("DZ-BT03/001"), "FL")
        self.assertNotIn(g.db[4000].name, g.names(sho))              # its CONT works on VC only
        set_vg(g, 0, cid_of("DZ-BT03/001"))
        v = g.vg(0)
        g._cc = None
        self.assertIn(g.db[4000].name, g.names(v))
        self.assertTrue(ip.filter_ok(g, v, 1, 4000))                 # "a card named <4000>"
        self.assertFalse(ip.filter_ok(g, v, 3, 4000))                # filter 3 = not named <4000>

    @covers(("action", 166), ("action", 92))
    def test_persona_ride_statuses(self):
        """D-TD01/001 Lianorn #0: regarded as card 3112 when rode upon (riding 3112 from hand is a persona ride);
        D-BT05/010 Thegrea #0: a normal ride from hand by a unit with "Thegrea" (name part 10) and another name is a
        persona ride too."""
        g = game(S)
        main_of(g, 0)
        set_vg(g, 0, cid_of("D-TD01/001"))
        g._cc = None
        old = g.vg(0)
        new = take(g, 0, 3112)
        if g.card(new).persona:
            self.assertTrue(g._persona_by_ride(old, new))
        other = next(u for u in g.p[0].deck if g.card(u).persona and g.card(u).name not in g.names(old)
                     and g.card(u).name != g.db[3112].name)
        self.assertFalse(g._persona_by_ride(old, other))
        set_vg(g, 0, cid_of("D-BT05/010"))
        g._cc = None
        thg = g.vg(0)
        mates = [c.id for c in DB["cards"].values() if c.persona and cdb.has_name_part(c, 10, DB["name_parts"])
                 and c.name != g.card(thg).name]
        if mates:
            u = take(g, 0, mates[0])
            self.assertTrue(g._persona_by_ride(thg, u))
        no = take(g, 0, g.inst[other].cid)
        self.assertFalse(g._persona_by_ride(thg, no))


class Coverage(unittest.TestCase):
    def test_every_implemented_code_has_a_test(self):
        tables = {"condition": ip.CONDITIONS, "cost": ip.COSTS, "action": ip.ACTIONS, "event": ip.EVENTS}
        missing = [(t, c) for t, codes in tables.items() for c in codes if (t, c) not in COVERED]
        self.assertFalse(missing, f"codes without a test: {missing}")


class ForceGB(unittest.TestCase):
    def test_gb_keywords(self):
        """force._face_up_g_needed reads GB 1 / 2 / 3 (keywords 15 / 16 / 31) and 29 (active value), also on a granted row
        (G-BT05/005 VOLTAGE grants a GB3 CONT, 2026-11-13)"""
        from types import SimpleNamespace as N
        from vgsim import force
        row = lambda i, kw, val=0, st=(): N(index=i, keyword=kw, active_value=val, st=list(st))   # noqa: E731
        for kw, val, want in ((15, 0, 1), (16, 0, 2), (31, 0, 3), (29, 4, 4), (0, 0, 0)):
            self.assertEqual(force._face_up_g_needed(N(abilities=[]), row(0, kw, val)), want)
        granted = row(1, 31)
        act = row(0, 0, st=[{"conditions": [], "effects": [{"action": 18, "amount": 1}]}])
        self.assertEqual(force._face_up_g_needed(N(abilities=[act, granted]), act), 3)


if __name__ == "__main__":
    unittest.main()
