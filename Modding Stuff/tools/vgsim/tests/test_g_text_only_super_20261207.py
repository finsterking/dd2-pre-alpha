"""2026-12-07 user: build the G cards whose effects were text only, from the Super mod's rows (list:
notes/sets/g_text_only_vs_super_20261207.md). One test per card built this way.

- G-EB03/060 Daicrusher #0: their cond 808 on the soul-charge result -> kind 5 on 0x350000 (result type 0x23) + part 127.
- G-EB03/007 + S03 Grandgallop #0: no normal call unless a grade 4 Gallop (421) is on your VC or face up in your G zone: two
  kind 6 checks (0x20001, 0x470002) instead of their VC+G zone filter 0x2040002.
- G-CB06/026 Spiral Arm #0: shield +10000 to your units, -10000 to your Link Joker (clan 15) units.
- G-BT13/071 Ysaar #1 / 074 Naim #1: Super 17113#1 / 17116#1, blocked only by their name part 773 Blademaster -> ours 534
  (sets/g_era_parts.json). GB2 / GB1 -> header keyword 16 / 15; "blazing vanguard with Blademaster" = kind 5 on 0x20001 with
  filter 8 = 54 (has the blazing marker row) AND part 534.

    cd "Modding Stuff/tools"; $env:VGSIM_EXTRA_MODS="vintage_g_bt01,vintage_g_bt13"
    python -E -X utf8 -m unittest vgsim.tests.test_g_text_only_super_20261207
"""
import os
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
if "VGSIM_EXTRA_MODS" not in os.environ:
    os.environ["VGSIM_EXTRA_MODS"] = "vintage_g_bt01,vintage_g_bt13,vintage_g_eb03,vintage_g_cb06,vintage_g_chb03,vintage_g_td15,vintage_g_eb02,vintage_g_bt12,vintage_g_bt14,vintage_g_cb07,vintage_g_td09,vintage_g_bt09,vintage_g_chb01"

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402

BY, DB = {}, {}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})


def pairs(x):
    return [(x.get(f), x.get(f + "_value")) for f in ("filter", "filter2", "filter3")][:x.get("filters", 0)]


class BlademasterKnights(unittest.TestCase):
    def setUp(self):
        if "G-BT13/071" not in BY:
            self.skipTest("vintage_g_bt13 not in the card cache")

    def test_rows_built_from_super(self):
        for code, kw in (("G-BT13/071", 16), ("G-BT13/074", 15)):
            ab = BY[code].abilities[1]
            self.assertEqual(ab.keyword, kw, f"{code}: GB header keyword")
            conds = [c for c in ab.st[0]["conditions"] if c["kind"] == 5]
            self.assertTrue(conds and conds[0]["zone"] == 0x20001 and pairs(conds[0]) == [(8, 54), (2, 534)],
                            f"{code}: blazing Blademaster vanguard check, got {conds}")
            self.assertTrue(ab.st[0]["effects"], f"{code}: the row does something (not the text row)")

    def test_part_534_is_blademaster(self):
        self.assertEqual(DB["name_parts"].get(534, {}).get("en"), "Blademaster")
        blade = next((c for c in DB["cards"].values() if c.name.startswith("Dragonic Blademaster")), None)
        if blade is None:
            self.skipTest("no Dragonic Blademaster card (vintage_g_bt01) in the cache")
        self.assertTrue(cdb.has_name_part(blade, 534, DB["name_parts"]), f"{blade.name} counts as Blademaster")
        other = BY["G-BT13/071"]
        self.assertFalse(cdb.has_name_part(other, 534, DB["name_parts"]))


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _deck_unit(g, side, pred):
    return next(u for u in g.p[side].deck if pred(g.card(u)))


class SuperRowsRound0(unittest.TestCase):
    def setUp(self):
        if "G-EB03/060" not in BY or "G-CB06/026" not in BY:
            self.skipTest("vintage_g_eb03 / vintage_g_cb06 not in the card cache")

    def test_daicrusher_reads_the_soul_charged_card(self):
        ab = BY["G-EB03/060"].abilities[0]
        c = ab.st[1]["conditions"][0]
        self.assertEqual((c["kind"], c["zone"], pairs(c)), (5, 0x350000, [(2, 127)]))
        g = _game()
        f = ip.Frame(None, 0, g.vg(0), BY["G-EB03/060"].id, 0)
        robo = next((u for u in g.inst if cdb.has_name_part(g.card(u), 127, g.parts)), None)
        plain = next(u for u in g.inst if not cdb.has_name_part(g.card(u), 127, g.parts))
        f.results = [(0x23, plain)]
        self.assertFalse(ip.condition(g, f, c), "soul-charged a card without Dimensional Robo: no bonus")
        if robo is not None:
            f.results = [(0x23, robo)]
            self.assertTrue(ip.condition(g, f, c))

    def test_grandgallop_two_checks(self):
        for code in ("G-EB03/007", "G-EB03/S03"):
            ab = BY[code].abilities[0]
            cs = ab.st[0]["conditions"]
            self.assertEqual([(c["kind"], c["zone"]) for c in cs], [(6, 0x20001), (6, 0x470002)], code)
            self.assertTrue(all((2, 421) in pairs(c) for c in cs), code)
            self.assertIn((22, 4), pairs(cs[1]), f"{code}: grade 4 in the G zone")
            self.assertEqual(ab.st[0]["effects"][0]["action"], 189, code)

    def test_spiral_arm_shield(self):
        es = BY["G-CB06/026"].abilities[0].st[0]["effects"]
        got = [(e["action"], e["target"], e["amount"] - (1 << 32 if e["amount"] >= 1 << 31 else 0), pairs(
            {"filters": e["target_filters"], "filter": e["target_filter"], "filter_value": e["target_filter_value"]})) for e in es]
        self.assertEqual(got, [(2, 0x10001, 10000, []), (2, 0x10001, -10000, [(16, 15)])])


class NoMove625(unittest.TestCase):
    """gc1.c 1974 -> status 625 (the Super's 935): kind 4 cannot be locked, kind 5 cannot be put into the soul. The engine cuts
    the card out of FightActLock / FightActPutSoul in state 0; vgsim's Game.lock / Game.move refuse it the same way."""

    def setUp(self):
        self.g = g = _game()
        self.u = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(self.u, "circle", "FL")
        self.flags = set()
        real = g.cont_flags
        self._p = mock.patch.object(g, "cont_flags", lambda uid: self.flags if uid == self.u else real(uid))
        self._p.start()
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()
        self._p.stop()

    def test_kind4_not_locked(self):
        self.flags = {("no_move", 4)}
        self.assertFalse(self.g.lock(self.u, by=1))
        self.assertFalse(self.g.inst[self.u].locked)
        self.flags = set()
        self.g.lock(self.u, by=1)
        self.assertTrue(self.g.inst[self.u].locked, "no status -> locked as usual")

    def test_kind5_not_into_soul(self):
        self.flags = {("no_move", 5)}
        self.g.move(self.u, "soul")
        self.assertEqual(self.g.pos_of(self.u), "FL", "stays on its RC")
        self.g.lock(self.u, by=1)
        self.assertTrue(self.g.inst[self.u].locked, "kind 5 does not stop a lock")

    def test_engine_without_the_piece(self):
        """vt123 (1.8.49-T) has no 1974: vgsim must lock / soul the card as that game does (engine_piece marker)"""
        from vgsim import game_features as gf
        self.flags = {("no_move", 4), ("no_move", 5)}
        with mock.patch.object(gf, "engine_piece", lambda mark: mark != gf.NO_MOVE_MARK):
            self.g.lock(self.u, by=1)
            self.assertTrue(self.g.inst[self.u].locked)

    def test_kind5_other_moves_still_work(self):
        self.flags = {("no_move", 5)}
        self.g.move(self.u, "drop")
        self.assertEqual(self.g.inst[self.u].zone, "drop")


class Round3Rows(unittest.TestCase):
    """Round 3 (2026-12-07): 1974 / 625 rows and the cost-990 rewrite (Super: hand card onto your RC as a locked card)."""

    def need(self, *codes):
        miss = [c for c in codes if c not in BY]
        if miss:
            self.skipTest(f"not in the card cache: {miss}")

    def test_no_move_rows(self):
        self.need("G-TD15/008", "G-CHB03/035", "G-CHB03/037")
        e = BY["G-TD15/008"].abilities[0].st[0]["effects"][0]
        self.assertEqual((BY["G-TD15/008"].abilities[0].kind, e["action"], e["amount"], e["target"]), (1, 1974, 4, 0x230000))
        for code in ("G-CHB03/035", "G-CHB03/037"):
            r3 = BY[code].abilities[3]
            self.assertEqual((r3.kind, r3.st[0]["effects"][0]["action"], r3.st[0]["effects"][0]["amount"]), (1, 1974, 5), code)
            grants = [(x["action"], x["amount"]) for x in BY[code].abilities[1].st[0]["effects"]]
            self.assertIn((18, 3), grants, f"{code} #1 gives row 3 until end of turn")

    def test_metallia_messiah_cannot_be_locked(self):
        self.need("G-TD15/008")
        g = _game()
        ti.put(g, 0, BY["G-TD15/008"].id, "FL")
        u = g.p[0].circles["FL"]
        with mock.patch.object(ip, "g_test", return_value=True):
            g._cc = None
            self.assertFalse(g.lock(u, by=1))
            self.assertFalse(g.inst[u].locked, "the CONT row gives status 625 kind 4")

    def test_cost_990_rewrite(self):
        self.need("G-EB03/009", "G-EB03/S05", "G-EB03/070")
        for code, zone, grade, steps in (("G-EB03/009", 0x40000, 0, 3), ("G-EB03/S05", 0x40000, 0, 3), ("G-EB03/070", 0x40009, 1, 2)):
            ab = BY[code].abilities[0]
            self.assertEqual(len(ab.st), steps, code)
            s = ab.st[0]["selects"][0]
            self.assertEqual((s["zone"], s["number"], s["place"], s.get("grade", 0)), (zone, 0x10019, 1, grade), code)
            self.assertEqual(ab.st[0]["effects"][0]["action"], 241, code)
            self.assertFalse(ab.st[0]["costs"], f"{code}: no cost 990 left")
            for k in range(1, steps):
                c = ab.st[k]["conditions"][0]
                self.assertEqual((c["kind"], c["zone"], pairs(c)), (5, 0x10064, [(913, 256)]), f"{code} step {k}")

    def test_p2_offers(self):
        self.need("G-EB02/020", "G-BT12/066")
        for code, idx, row, pair in (("G-EB02/020", 1, 2, (2, 167)), ("G-BT12/066", 0, 1, (0, 0))):
            e = BY[code].abilities[idx].st[0]["effects"][0]
            self.assertEqual((e["action"], e["amount"], (e["replace"], e["replace_value"])), (1972, row, pair), code)
            self.assertTrue(BY[code].abilities[row].st[0]["costs"], f"{code}: hidden row {row} holds the alternative cost")
        self.assertEqual(BY["G-EB02/020"].abilities[1].keyword, 15)
        c = BY["G-BT12/066"].abilities[0].st[0]["conditions"][0]
        self.assertEqual((c["kind"], pairs(c)), (5, [(2, 440)]), "Claret Sword Dragon vanguard")

    def test_cost_990_if_you_do(self):
        self.need("G-EB03/009")
        g = _game()
        c = BY["G-EB03/009"].abilities[0].st[1]["conditions"][0]
        f = ip.Frame(None, 0, g.vg(0), BY["G-EB03/009"].id, 0)
        g.frames.append(f)
        u = _deck_unit(g, 0, lambda x: x.is_unit and x.grade == 1)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertFalse(ip.condition(g, f, c), "nothing placed: no draw")
            g.move(u, "circle", "BR")
            g.inst[u].locked = True
            f.sel[0] = [(u, "BR")]
            self.assertTrue(ip.condition(g, f, c), "the hand card is now locked on your RC: draw")
            f.sel[0] = []
            self.assertFalse(ip.condition(g, f, c), "an older lock of yours does not count")


class TriggerAll1975(unittest.TestCase):
    """gc1.c 1975 (Ultima): this turn the player's trigger [Power] / [Critical] go to every unit of theirs."""

    def setUp(self):
        self.g = g = _game()
        self.rg = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(self.rg, "circle", "FL")
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def test_off_by_default(self):
        self.assertEqual(self.g._trig_all(0, self.g.vg(0)), [self.g.vg(0)])

    def test_this_turn_all_units(self):
        g = self.g
        g.p[0].trig_all_turn = g.turn
        self.assertEqual(set(g._trig_all(0, g.vg(0))), set(g.units(0)))
        self.assertIn(self.rg, g._trig_all(0, g.vg(0)))
        g.p[0].trig_all_turn = g.turn - 1
        self.assertEqual(g._trig_all(0, g.vg(0)), [g.vg(0)], "last turn's flag is over")

    def test_engine_without_1975(self):
        from vgsim import game_features as gf
        g = self.g
        g.p[0].trig_all_turn = g.turn
        with mock.patch.object(gf, "engine_piece", lambda mark: mark != gf.TRIG_ALL_MARK):
            self.assertEqual(g._trig_all(0, g.vg(0)), [g.vg(0)])

    def test_power_trigger_to_all(self):
        g = self.g
        g.p[0].trig_all_turn = g.turn
        trig = _deck_unit(g, 0, lambda c: c.trigger_kind == cdb.TR_CRIT)
        g.move(trig, "trigger")
        g.trig = type("T", (), {"uid": trig})()
        before = {u: g.power(u) for u in g.units(0)}
        with mock.patch.object(g, "_trigger_done"):
            g._resolve_trigger(0, ("trigger", g.vg(0), g.vg(0)))
        for u in g.units(0):
            self.assertGreater(g.power(u), before[u], f"{g.name(u)} got the trigger's power")


class RitualX972(unittest.TestCase):
    def test_number_972(self):
        g = _game()
        f = ip.Frame(None, 0, g.vg(0), g.inst[g.vg(0)].cid, 0)
        with mock.patch.object(ip, "g_test", return_value=True):
            self.assertEqual(ip.dyn_count(g, f, 972), 4, "empty drop: CB 4")
            g1 = [u for u in g.p[0].deck if g.grade(u) == 1][:5]
            for u in g1[:2]:
                g.move(u, "drop")
            self.assertEqual(ip.dyn_count(g, f, 972), 2)
            for u in g1[2:5]:
                g.move(u, "drop")
            self.assertEqual(ip.dyn_count(g, f, 972), 0, "never below 0")
        from vgsim import game_features as gf
        with mock.patch.object(gf, "engine_piece", lambda mark: mark != gf.RITUAL_X_MARK):
            self.assertEqual(ip.dyn_count(g, f, 972), 972, "an engine without 972: the raw word (the game's resolver)")

    def test_ultima_rows(self):
        if "G-BT14/002" not in BY:
            self.skipTest("vintage_g_bt14 not in the card cache")
        for code in ("G-BT14/002", "G-BT14/SR01"):
            st = BY[code].abilities[1].st
            self.assertEqual([e["action"] for e in st[0]["effects"]], [174, 12], f"{code}: remember the 4 found, shuffle")
            self.assertEqual(st[1]["selects"][0]["zone"] >> 16, 0x3F, code)
            self.assertEqual([e["action"] for e in st[1]["effects"]], [4], code)
            self.assertEqual(pairs(st[2]["selects"][0]), [(913, 0)], f"{code}: the rest = not the called ones")
            self.assertEqual([e["action"] for e in st[2]["effects"]], [39, 1975], code)

    def test_drachma_rows(self):
        for code in ("G-BT13/001", "G-BT14/SR02"):
            if code not in BY:
                self.skipTest(f"{code} not in the card cache")
            st = BY[code].abilities[1].st
            self.assertEqual(len(st), 4, code)
            self.assertEqual((st[0]["effects"][0]["action"], st[0]["effects"][0]["target"]), (49, 0xE000E), code)
            self.assertEqual([(s["selects"][0]["zone"], s["selects"][0]["chooser"]) for s in st[1:]],
                             [(0x4000E, 1), (0x3F0000, 1), (0x3F0000, 1)], code)
            self.assertEqual([s["effects"][0]["action"] for s in st[1:]], [174, 27, 132], code)
            self.assertEqual(pairs(st[3]["selects"][0]), [(913, 0)], code)

    def test_luard_rows(self):
        if "G-BT14/008" not in BY:
            self.skipTest("vintage_g_bt14 not in the card cache")
        for code in ("G-BT14/008", "G-BT14/S03"):
            e = BY[code].abilities[0].st[0]["effects"]
            self.assertEqual([(x["action"], x["amount"]) for x in e], [(1972, 2)], code)
            ab0 = BY[code].abilities[0]   # user game 2026-12-08: keyword 22 + active kind 0 = gate 0x140319200 never opens, no 623
            self.assertEqual((ab0.keyword, ab0.active_kind, ab0.active_value), (22, 1, 0), f"{code}: Ritual X gate open")
            cost = BY[code].abilities[2].st[0]["costs"][0]["cost"]
            self.assertEqual((cost >> 16, cost & 0xFFFF), (972, 1), f"{code}: CB x number 972")


class GyzeFlow(unittest.TestCase):
    """2026-12-07 user: 'Yes, swap them': G-BT14/001 Neon Gyze (26400) is the deck card, Gyze (26401) its back face. Pieces:
    gunits.c 1096 gate + the Stride act's G unit test, gc1.c T1b (1976) + Gyze's Unstride killed, the author's 975 / 1005 /
    1555 / 1556 flip (vgsim Engine.flip / FLIP_PAIRS)."""

    def setUp(self):
        if 26400 not in DB["cards"] or DB["cards"][26400].code != "G-BT14/001":
            self.skipTest("vintage_g_bt14 0.1.18+ (Neon Gyze as G-BT14/001) not in the card cache")
        self.g = g = _game()
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()
        from vgsim import engine as E
        self.E = E

    def tearDown(self):
        self._t.stop()

    def put(self, cid, zone, pos=None, side=0):
        g = self.g
        u = ti.take(g, side, cid) if hasattr(ti, "take") else None
        if u is None:
            from vgsim.tests.test_rules import take
            u = take(g, side, cid)
        g.move(u, zone, pos) if pos else g.move(u, zone)
        return u

    def test_rows(self):
        ab = DB["cards"][26400].abilities
        self.assertEqual([a.kind for a in ab[:4]], [2, 1, 1, 8])
        self.assertEqual(ab[3].st[0]["conditions"][0]["kind"], 1096, "Ultimate Stride gate marker")
        self.assertEqual((ab[5].events, [e["action"] for e in ab[5].st[1]["effects"]]), ((117,), [975]))
        self.assertEqual((ab[6].events, ab[6].st[0]["conditions"][0]["kind"]), ((1005,), 1555))
        self.assertEqual(self.g.card(self.put(26400, "hand")).name, "Neon Gyze")
        self.assertEqual(self.g.db[26401].abilities, ab, "the back face carries the front's rows (vgr_flip.c)")

    @ti.covers(("condition", 1096))
    def test_gate(self):
        g, E = self.g, self.E
        zs = [c for c in (25801, 25802, 26402, 26403, 26001, 26201) if c in g.db]
        if len(zs) < 6:
            self.skipTest("Zeroth Dragon sets missing")
        with mock.patch.object(g, "grade", lambda u: 3 if u == g.vg(0) else g.card(u).grade):
            for c in zs[:4]:
                self.put(c, "bind")
            self.assertFalse(g.gyze_ready(0), "four different Zeroth Dragons")
            self.put(26622, "bind")                    # Drachma SR02 = the same name as G-BT13/001
            self.assertFalse(g.gyze_ready(0), "an SR print of a name already there does not count")
            self.put(zs[4], "bind")
            self.assertTrue(g.gyze_ready(0), "five different names + grade 3 vanguard")
        self.assertFalse(g.gyze_ready(0), "vanguard not grade 3")

    @ti.covers(("condition", 1556))
    def test_flip_and_revert(self):
        g = self.g
        u = self.put(26400, "circle", "FL")
        f = ip.Frame(DB["cards"][26400].abilities[6], 0, u, 26400, 6)
        c1555 = {"kind": 1555}
        self.assertFalse(ip.condition(g, f, c1555))
        self.assertTrue(g.flip(u))
        self.assertEqual((g.inst[u].cid, g.card(u).name, g.card(u).grade), (26401, "Dragon Deity of Destruction, Gyze", 4))
        self.assertTrue(ip.condition(g, f, c1555))
        self.assertFalse(ip.condition(g, f, {"kind": 1556}), "1556 = not the back face")
        g.move(u, "drop")
        self.assertEqual(g.inst[u].cid, 26400, "off a circle it is the front face again")
        self.assertFalse(g.flip(u), "only on a circle")

    def test_neon_gyze_passes_the_stride_test(self):
        g = self.g
        u = self.put(26400, "gzone")
        self.assertTrue(g._stride_kind_ok(u))
        from vgsim import game_features as gf
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.GYZE_MARK):
            self.assertFalse(g._stride_kind_ok(u), "an engine without the piece: the Stride act ends (not a G unit)")

    @ti.covers(("event", 1976))
    def test_trigger_power_replaced_and_bind(self):
        g = self.g
        neon = self.put(26400, "gzone")
        g.inst[neon].face_down = True
        z = next((c for c in (25801, 26402) if c in g.db), None)
        if z is None:
            self.skipTest("no Zeroth Dragon in the cache")
        zu = self.put(z, "gzone")
        g.inst[zu].face_down = False
        trig = _deck_unit(g, 0, lambda c: c.trigger_kind == cdb.TR_CRIT)
        g.move(trig, "trigger")
        g.trig = type("T", (), {"uid": trig})()
        before = g.power(g.vg(0))
        with mock.patch.object(g, "_trigger_done"):
            g._resolve_trigger(0, ("trigger", g.vg(0), g.vg(0)))
        self.assertEqual(g.power(g.vg(0)), before, "no [Power] increase while Neon Gyze is in the G zone")
        ti.settle(g)
        self.assertEqual(g.inst[zu].zone, "bind", "the 1976 row bound the Zeroth Dragon face up")

    def test_vt125_drops_the_power_but_binds_nothing(self):
        """user game 2026-12-07 (1.8.50-T, vt125): a stand trigger with Neon Gyze in the G zone: no power, nothing bound, no
        'replaces' log line. vt125 keyed event 1976 on the status's granting card, which a trigger status does not have.
        why missed: vgsim fired 1976 on every replaced trigger (T1B_MARK only); now T1B_KEY_MARK (the trigger-zone key)."""
        from vgsim import game_features as gf
        g = self.g
        neon = self.put(26400, "gzone")
        g.inst[neon].face_down = True
        z = next((c for c in (25801, 26402) if c in g.db), None)
        if z is None:
            self.skipTest("no Zeroth Dragon in the cache")
        zu = self.put(z, "gzone")
        g.inst[zu].face_down = False
        trig = _deck_unit(g, 0, lambda c: c.trigger_kind == cdb.TR_CRIT)
        g.move(trig, "trigger")
        g.trig = type("T", (), {"uid": trig})()
        before = g.power(g.vg(0))
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.T1B_KEY_MARK):
            with mock.patch.object(g, "_trigger_done"):
                g._resolve_trigger(0, ("trigger", g.vg(0), g.vg(0)))
            ti.settle(g)
        self.assertEqual(g.power(g.vg(0)), before, "the power is still dropped")
        self.assertEqual(g.inst[zu].zone, "gzone", "nothing bound (the user's report)")

    def test_gyze_does_not_return(self):
        g = self.g
        v = g.vg(0)
        u = self.put(26400, "gzone")
        g.stride(0, u)
        self.assertEqual(g.pos_of(u), "VC")
        g.flip(u)
        g._stride_end(0)
        self.assertEqual((g.pos_of(u), g.inst[u].cid), ("VC", 26401), "Gyze stays on the VC at the end of the turn")
        self.assertNotEqual(g.pos_of(v), "VC")

    @ti.covers(("action", 975), ("event", 1005), ("condition", 1555))
    def test_ultimate_stride_flips_and_calls(self):
        g = self.g
        zs = [c for c in (25801, 25802, 26402, 26403, 26001) if c in g.db]
        if len(zs) < 5:
            self.skipTest("Zeroth Dragon sets missing")
        bound = [self.put(c, "bind") for c in zs]
        rg = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(rg, "circle", "BL")
        neon = self.put(26400, "gzone")
        g.inst[neon].face_down = True
        g.phase = "stride_step"
        g.stride(0, neon)
        ti.settle(g)
        self.assertEqual((g.pos_of(neon), g.inst[neon].cid), ("VC", 26401), "Neon Gyze strode, removed the rest, flipped to Gyze")
        self.assertEqual(g.inst[rg].zone, "removed", "your rear-guards are removed")
        on_rc = [u for u in bound if g.pos_of(u) in ("FL", "FR", "BL", "BC", "BR")]
        self.assertEqual(len(on_rc), 5, "Gyze called the five Zeroth Dragons from the bind zone")

    def test_full_ultimate_stride_turns(self):
        """user 2026-12-08 'make sure this skill works': the whole Gyze card through the Stride step's own offer + discard,
        then the main phase start (no damage the turn it strides), end of turn (Gyze and the five stay), the opponent's turn,
        and the beginning of the next own turn (one damage per Zeroth Dragon on RC)."""
        g = self.g
        zs = [c for c in (25801, 25802, 26402, 26403, 26001) if c in g.db]
        if len(zs) < 5:
            self.skipTest("Zeroth Dragon sets missing")
        g3 = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 3)
        vg = ti.set_vg(g, 0, g.inst[g3].cid)
        o3 = _deck_unit(g, 1, lambda c: c.is_unit and c.grade == 3)
        ti.set_vg(g, 1, g.inst[o3].cid)                    # Stride (6.6.2): both vanguards grade 3
        same = _deck_unit(g, 0, lambda c: c.name == g.card(vg).name and c.is_unit)
        g.move(same, "hand")
        bound = [self.put(c, "bind") for c in zs]
        rg = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(rg, "circle", "BL")
        soul = _deck_unit(g, 0, lambda c: c.is_unit)
        g.move(soul, "soul")
        other_g = next((u for u in g.inst if g.card(u).type == cdb.T_G and g.inst[u].owner == 0
                        and g.inst[u].cid not in zs and g.inst[u].cid != 26400), None)
        if other_g is not None:
            g.move(other_g, "gzone"); g.inst[other_g].face_down = True
        neon = self.put(26400, "gzone")
        g.inst[neon].face_down = True
        g.tp, g.phase = 0, "stride_step"
        moves = g._stride_moves(0)
        self.assertTrue(any(m[1] == neon for m in moves), f"the Stride step offers Neon Gyze: {moves}")
        g._do_stride(0, ("stride", neon), None)
        ti.settle(g)
        self.assertEqual((g.pos_of(neon), g.inst[neon].cid), ("VC", 26401), "strode and flipped to Gyze")
        self.assertEqual(g.inst[same].zone, "drop", "the cost: a card named like the vanguard discarded")
        self.assertEqual((g.inst[rg].zone, g.inst[soul].zone), ("removed", "removed"), "rear-guard + soul removed")
        if other_g is not None:
            self.assertEqual(g.inst[other_g].zone, "removed", "the rest of the G zone removed (not face up in the G zone)")
        on_rc = [u for u in bound if g.pos_of(u) in ("FL", "FR", "BL", "BC", "BR")]
        self.assertEqual(len(on_rc), 5, "the five Zeroth Dragons called to RC")
        dmg = len(g.p[1].damage)
        g._phase_main_start()
        ti.settle(g)
        self.assertEqual(len(g.p[1].damage), dmg, "no damage the turn Gyze strides (the text: at the beginning of your turn)")
        g._stride_end(0)
        ti.settle(g)
        self.assertEqual((g.pos_of(neon), sum(1 for u in bound if g.pos_of(u) in ("FL", "FR", "BL", "BC", "BR"))), ("VC", 5),
                         "end of turn: Gyze and the five stay")
        g.standby.clear(); g.frames.clear(); g.pending = None
        g.tp = 0
        g._phase_turn_start()                              # the opponent's turn
        g.phase = "ride"; g._phase_ride(); ti.settle(g)
        self.assertEqual(len(g.p[1].damage), dmg, "no damage on the opponent's turn")
        g.standby.clear(); g.frames.clear(); g.pending = None
        g._phase_turn_start()                              # the next own turn
        g.phase = "ride"; g._phase_ride(); ti.settle(g)
        self.assertEqual(len(g.p[1].damage), dmg + 5, "beginning of your turn: one damage per Zeroth Dragon on RC")

    def test_stride_list_needs_condition_1096(self):
        """user game 2026-12-08 (vt134): gate 'offered', our list filter kept Neon Gyze, the Stride list still had no Neon Gyze:
        the exe's list filter asks the row's can-activate, which reads the step-0 condition 1096; the engine did not answer it."""
        from vgsim import game_features as gf
        g = self.g
        zs = [c for c in (25801, 25802, 26402, 26403, 26001) if c in g.db]
        if len(zs) < 5:
            self.skipTest("Zeroth Dragon sets missing")
        g3 = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 3)
        ti.set_vg(g, 0, g.inst[g3].cid)
        o3 = _deck_unit(g, 1, lambda c: c.is_unit and c.grade == 3)
        ti.set_vg(g, 1, g.inst[o3].cid)
        for c in zs:
            self.put(c, "bind")
        neon = self.put(26400, "gzone")
        g.inst[neon].face_down = True
        g.tp = 0
        self.assertTrue(any(m[1] == neon for m in g._stride_moves(0)), "with the 1096 answer: offered")
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.GYZE_COND_MARK):
            self.assertFalse(any(m[1] == neon for m in g._stride_moves(0)), "vt134 (no 1096 answer): not offered, as in game")
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.GYZE_LIST_MARK):
            self.assertFalse(any(m[1] == neon for m in g._stride_moves(0)), "vt135 / vt136 (the query drops it): not offered, as in game")

    def test_gyze_call_and_ride_bans(self):
        """user 2026-12-08 'Yes, build it': Gyze #1 'You cannot ride nor call any rear-guards other than <Zeroth Dragon>' =
        292 (no ride) + the author's 701 call ban with gc1.c filter 930 (NOT race 128). Zeroth Dragons can still be called."""
        from vgsim import game_features as gf
        g = self.g
        z = next((c for c in (25801, 26402) if c in g.db), None)
        if z is None:
            self.skipTest("no Zeroth Dragon in the cache")
        gy = ti.set_vg(g, 0, 26400)
        g.flip(gy)
        self.assertEqual(g.inst[gy].cid, 26401)
        g.tp, g.phase = 0, "main"
        ti.settle(g)
        other = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(other, "hand")
        g.call(other, "FL")
        self.assertEqual(g.inst[other].zone, "hand", "a non-Zeroth unit cannot be called to RC")
        zu = self.put(z, "hand")
        g.call(zu, "FR")
        self.assertEqual(g.pos_of(zu), "FR", "a Zeroth Dragon can be called")
        g.phase = "ride"
        self.assertEqual(g._ride_moves(0), [("pass",)], "no ride while Gyze is on VC")
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.RACE_NOT_MARK):
            g.phase = "main"
            other2 = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
            g.move(other2, "hand")
            g.call(other2, "BL")
            self.assertEqual(g.pos_of(other2), "BL", "an engine without filter 930: the call is not refused")

    def test_normal_ride_over_neon_keeps_the_g_zone(self):
        """user game 2026-12-07 (1.8.50-T): riding over the starting Neon Gyze ran row #5 (event 117 = any vanguard placed in the
        ride phase) and its 'remove your G zone' turned every G unit there face up. #5 now needs Neon Gyze itself as the vanguard."""
        g = self.g
        old = g.vg(0)
        neon = ti.set_vg(g, 0, 26400)
        gz = [u for u in g.p[0].gzone]
        if not gz:
            gu = next((u for u in g.inst if g.card(u).type == cdb.T_G and g.inst[u].owner == 0), None)
            if gu is None:
                self.skipTest("no G unit in the test deck")
            g.move(gu, "gzone"); gz = [gu]
        for u in gz:
            g.inst[u].face_down = True
        g.phase, g.tp = "ride", 0
        new = _deck_unit(g, 0, lambda c: c.is_unit and c.grade == 1)
        g.move(new, "hand")
        g._do_ride(0, ("ride", new), None)
        ti.settle(g)
        self.assertTrue(all(g.inst[u].face_down for u in gz), "the G zone stays face down")
        self.assertEqual((g.inst[neon].zone, g.inst[neon].face_down), ("gzone", True), "Neon Gyze went to the G zone face down")
        del old

    def test_filter9_target_matches_nothing(self):
        g = self.g
        u = self.put(26400, "gzone")
        g.inst[u].face_down = False
        f = ip.Frame(None, 0, u, 26400, 0)
        e9 = {"target": 0x470002, "target_filters": 1, "target_filter": 9, "target_filter_value": 26400}
        e1 = dict(e9, target_filter=1)
        self.assertEqual(ip.targets(g, f, e9) if hasattr(ip, "targets") else ip._target_cards(g, f, e9), [])
        self.assertIn(u, ip.targets(g, f, e1) if hasattr(ip, "targets") else ip._target_cards(g, f, e1))

    def test_ridden_neon_goes_to_g_zone_face_down(self):
        g = self.g
        u = self.put(26400, "soul")
        f = ip.Frame(DB["cards"][26400].abilities[0], 0, u, 26400, "auto")
        g.frames.append(f)
        ti.settle(g)
        self.assertEqual((g.inst[u].zone, g.inst[u].face_down), ("gzone", True))


def _g_units(g, cid, n, face_up=True):
    from vgsim.tests.test_rules import take
    out = []
    for _ in range(n):
        u = take(g, 0, cid)
        g.move(u, "gzone")
        g.inst[u].face_down = not face_up
        out.append(u)
    return out


class PurgeDrive918(unittest.TestCase):
    """2026-12-07 user: G-BT13/003 The Purge [CONT](VC)[GB3] 'drive = cards in your opponent's damage zone' was wrong in game. Its
    row = drive -3 + action 918 stat 23 (drive per opponent damage card); the engine's 918 in a CONT gave stats 1-3 only, so
    drive -3 stood alone (drive 0). gc1.c now takes stat 23 (PZ_DRIVE_MARK); vgsim gives it only with that piece.
    why missed: vgsim modelled stat 23 since g-gaps-7 while the engine never had it (no marker gate)."""

    def setUp(self):
        if "G-BT13/003" not in BY:
            self.skipTest("vintage_g_bt13 not in the card cache")
        self.g = _game()
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def _purge(self, damage=4):
        g, pid = self.g, BY["G-BT13/003"].id
        u = ti.set_vg(g, 0, pid)
        _g_units(g, pid, 2)                               # GB3 = the G unit on VC + two face-up G units
        for x in g.p[1].deck[:damage]:
            g.move(x, "damage")
        g._cc = None
        return u

    def test_drive_per_opponent_damage(self):
        u = self._purge(4)
        self.assertGreaterEqual(self.g.generation_break(0), 3)
        self.assertEqual(self.g.drive(u), 4, "drive 3 - 3 + 4 (four cards in the opponent's damage zone)")

    def test_engine_without_the_piece(self):
        from vgsim import game_features as gf
        u = self._purge(4)
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.PZ_DRIVE_MARK):
            self.g._cc = None
            self.assertEqual(self.g.drive(u), 0, "vt125: the drive -3 alone (the user's report)")


class HighFlameFreeStride(unittest.TestCase):
    """2026-12-07 user: retired G-BT13/073 Doom Bringer High Flame (#1, beginning of the ride phase), the Stride still cost. Action
    312 gives player status 168; the Super's filter (replace 2 / value 2 = Overlord) stayed on it and the exe asks status 168 with
    no card (0x140112a30(.., 0xA8, NULL, 1)), so a filtered status never matches. Row fixed: no filter (INEXACT: any G unit).
    why missed: vgsim's free_stride ignored the status filter."""

    def test_row_has_its_filter(self):
        """High Flame + the same-pattern siblings: the Super's name filter is back since gc1.c FS_CARD_MARK (the follow-up
        session's test_g_free_stride_filter_20261207 tests the piece; filters cleared in g_bt13 0.1.18 / g_bt09 0.1.27 /
        g_chb01 0.1.15 only)"""
        from vgsim.tests.test_g_free_stride_filter_20261207 import staged
        staged(self)                                        # skipped while the filters wait in the stage script
        rows = [(c, i, v) for c, i, v in (("G-BT13/073", 1, 2), ("G-BT09/037", 0, 163), ("G-CHB01/040", 0, 167)) if c in BY]
        if not rows:
            self.skipTest("vintage_g_bt13 / bt09 / chb01 not in the card cache")
        for code, idx, part in rows:
            e = BY[code].abilities[idx].st[0]["effects"][0]
            self.assertEqual((e["action"], e["replace"], e["replace_value"]), (312, 2, part), code)

    def _stride_prepaid(self, filt):
        if "G-BT13/003" not in BY:
            self.skipTest("vintage_g_bt13 not in the card cache")
        g = _game()
        gu = _g_units(g, BY["G-BT13/003"].id, 1, face_up=False)[0]
        g.p[0].effects.append(["free_stride", (0,) + filt, ip.until_of(g, 1)])
        from vgsim import game_features as gf
        with mock.patch.object(ip, "g_test", return_value=True), \
                mock.patch.object(gf, "engine_piece", lambda m: m != gf.FS_CARD_MARK):   # an engine without gc1.c's 168 card piece
            g._do_stride(0, ("stride", gu), None)
        return g.frames[-1].prepaid

    def test_filtered_status_never_matches(self):
        self.assertFalse(self._stride_prepaid((2, 2)), "status 168 with a name filter: the exe's check (no card) fails")
        self.assertTrue(self._stride_prepaid((0, 0)), "no filter: the Stride is free")


HERITAGE = 26405


class HeritageFlow(unittest.TestCase):
    """2026-12-07 user: 'Yes, build Heritage' (G-BT14/005 Chronovisor Heritage #1). gc1.c 1977 = 910's push with the queued turn's
    SkipRidePhase byte (+0x33F1 -> main after the draw) + condition 1097 (this card, that turn) on hidden row #2 (circle 23, event
    58, 1968 Strides it). HERITAGE_MARK gates both."""

    def setUp(self):
        if HERITAGE not in DB["cards"] or "G-BT12/009" not in BY:
            self.skipTest("vintage_g_bt14 / vintage_g_bt12 not in the card cache")
        self.g = _game()
        self._t = mock.patch.object(ip, "g_test", return_value=True)
        self._t.start()

    def tearDown(self):
        self._t.stop()

    def test_rows(self):
        ab = DB["cards"][HERITAGE].abilities
        self.assertEqual((ab[1].kind, ab[1].events, tuple(ab[1].circles)), (2, (1955,), (23,)))
        self.assertEqual([[e["action"] for e in s["effects"]] for s in ab[1].st], [[], [1957], [1977]])
        self.assertEqual(ab[1].st[1]["selects"][0]["number"], 0x40001, "exactly four")
        self.assertEqual((ab[2].events, ab[2].st[0]["conditions"][0]["kind"], ab[2].st[0]["effects"][0]["action"]), ((58,), 1097, 1968))

    def _setup(self, others=4):
        g = self.g
        her = _g_units(g, HERITAGE, 1)[0]
        ztb = _g_units(g, BY["G-BT12/009"].id, others)    # Chronodragon Gearnext: a Zodiac Time Beast G unit
        return her, ztb

    def test_extra_turn_without_ride_then_stride(self):
        g = self.g
        her, ztb = self._setup(4)
        turn0 = g.turn
        g.fire(1955, her)                                 # Heritage returned to the G zone from VC (end of turn)
        ti.settle(g)
        self.assertTrue(all(g.inst[u].face_down for u in ztb), "the four Zodiac Time Beasts were turned face down")
        self.assertFalse(g.inst[her].face_down)
        self.assertEqual((g.extra_turns, g.skip_ride_turns), ([0], {turn0 + 1}))
        g.tp = 1
        g.standby.clear(); g.frames.clear(); g.pending = None
        g._phase_turn_start()
        self.assertEqual((g.tp, g.turn, g.phase), (0, turn0 + 1, "main_start"), "the additional turn skips its ride phase")
        g._phase_main_start()
        ti.settle(g)
        self.assertEqual(g.pos_of(her), "VC", "Heritage strode at the beginning of the main phase")

    def test_not_enough_face_up_beasts(self):
        g = self.g
        her, ztb = self._setup(3)
        g.fire(1955, her)
        ti.settle(g)
        self.assertFalse(any(g.inst[u].face_down for u in ztb), "three others: no cost, nothing turned face down")
        self.assertEqual(g.extra_turns, [])

    def test_engine_without_the_piece(self):
        from vgsim import game_features as gf
        g = self.g
        her, ztb = self._setup(4)
        with mock.patch.object(gf, "engine_piece", lambda m: m != gf.HERITAGE_MARK):
            g.fire(1955, her)
            ti.settle(g)
            self.assertEqual(g.extra_turns, [], "an engine without 1977: no additional turn")


class GearChronicleUserBugs(unittest.TestCase):
    """2026-12-07 user (1.8.50-T screenshots): G-TD09/001 Huang-long's AUTO had no row ('NO DATA'); G-BT12/009 + S07 Gearnext's
    ACT granted nothing (grant cleared, the granted AUTO was a text row). Rows from Super 14591#2 / 16811#1 + #3."""

    def need(self, *codes):
        miss = [c for c in codes if c not in BY]
        if miss:
            self.skipTest(f"not in the card cache: {miss}")

    def test_huang_long_row(self):
        self.need("G-TD09/001")
        ab = BY["G-TD09/001"].abilities[2]
        self.assertEqual((ab.kind, ab.events), (2, (123,)))
        st = ab.st
        self.assertEqual(st[0]["costs"][0]["cost"], 0x10001, "CB1")
        self.assertEqual((st[0]["selects"][0]["zone"], pairs(st[0]["selects"][0])), (0x90002, [(18, 1)]))
        self.assertEqual([[e["action"] for e in s["effects"]] for s in st], [[174], [10], [4]])
        if DB.get("choice_rows"):                         # author pool: the installed fight_ability_select rows
            self.assertIn((BY["G-TD09/001"].id, 2, 1), DB["choice_rows"], "the option select has its choice row")
        else:                                             # plain pool: the spec's "choices" the installer turns into that row
            import glob
            import json
            from pathlib import Path
            spec = glob.glob(str(Path(__file__).resolve().parents[3] / "sets" / "g_td09_*" / "cards" / "*" / "G-TD09_001_*.json"))
            ch = json.loads(Path(spec[0]).read_text(encoding="utf-8")).get("choices", [])
            self.assertIn((2, 1, 2), [(c["ability"], c["step"], len(c["options"])) for c in ch], "spec choices for #2 step 1")

    def test_huang_long_hand_or_call(self):
        self.need("G-TD09/001")
        cid = BY["G-TD09/001"].id
        for option, zone in ((0, "hand"), (1, "circle")):
            g = _game()
            hl = ti.set_vg(g, 0, cid)
            bound = _deck_unit(g, 0, lambda c: c.is_unit and c.grade >= 1)
            g.move(bound, "bind")
            g.move(g.p[0].deck[-1], "damage")
            f = ip.Frame(BY["G-TD09/001"].abilities[2], 0, hl, cid, "auto")
            g.frames.append(f)
            pick = lambda g_, kind, moves, o=option: ("option", o) if kind == "ab_option" and ("option", o) in moves else None
            with mock.patch.object(ip, "g_test", return_value=True):
                ti.settle(g, pick)
            self.assertEqual(g.inst[bound].zone, zone, f"option {option}")

    def test_gearnext_rows(self):
        self.need("G-BT12/009", "G-BT12/S07")
        for code in ("G-BT12/009", "G-BT12/S07"):
            ab = BY[code].abilities
            self.assertIn((88, 3), [(e["action"], e["amount"]) for e in ab[1].st[0]["effects"]], f"{code} #1 grants row 3")
            st = ab[3].st
            self.assertEqual((ab[3].events, st[0]["conditions"][0]["kind"], st[0]["conditions"][0]["zone"]), ((11,), 5, 0x360006), code)
            self.assertEqual(st[1]["selects"][0]["zone"], 0x7D0001, code)
            self.assertEqual([[e["action"] for e in s["effects"]] for s in st], [[], [8], [41], [17, 23]], code)
            c = st[3]["conditions"][0]
            self.assertEqual((c["kind"], c["count"], c["count_compare"]), (1094, (0x24 << 8) | 3, 5), code)

    def test_gearnext_granted_auto(self):
        self.need("G-BT12/009")
        g = _game()
        gn_card = BY["G-BT12/009"]
        gear, ztb = gn_card.races[0], gn_card.races[-1]
        heart = next((c for c in DB["cards"].values() if c.type != cdb.T_G and c.grade == 3 and gear in c.races), None)
        beasts = [c for c in DB["cards"].values() if c.type != cdb.T_G and c.is_unit and ztb in c.races][:3]
        if heart is None or len(beasts) < 3:
            self.skipTest("no Gear Dragon grade 3 / three Zodiac Time Beasts in the cache")
        ti.set_vg(g, 0, heart.id)
        gn = _g_units(g, gn_card.id, 1, face_up=False)[0]
        from vgsim.tests.test_rules import take
        hand = []
        for c in beasts:
            u = take(g, 0, c.id)
            g.move(u, "hand")
            hand.append(u)
        with mock.patch.object(ip, "g_test", return_value=True):
            g.stride(0, gn)
            g.inst[gn].rested = True
            g.frames.append(ip.Frame(gn_card.abilities[3], 0, gn, gn_card.id, "auto"))
            ti.settle(g)
            self.assertTrue(all(g.inst[u].zone == "deck" for u in hand), "three Zodiac Time Beasts to the deck bottom")
            self.assertFalse(g.inst[gn].rested, "three went -> stand")
            self.assertEqual(g.drive(gn), 1, "and drive -2")


class AuthorBaseLeftovers(unittest.TestCase):
    """user game 2026-12-08: Neon Gyze's Ultimate Stride was never offered on I: (every other G unit was). Its row is
    'from DZ-BT06/005#0' with costs[0] set; the AUTHOR's copy of that base (what his installer builds I: from) has the
    Heartblaze layout [marker 0x10012, discard 18/0, remove Heartblaze 0x3300F1 18/1], so parts 1-2 stayed = an unpayable
    cost. The loader archive (test builds, vgsim) has the 1-cost copy, so nothing here saw it. This reads the author's base
    rows on I: and refuses a spec that sets costs[0] over that marker without clearing parts 1-2 (13 Zeroth Dragon prints
    had it too)."""

    def test_no_heartblaze_leftovers(self):
        import glob
        import json
        import sys
        import tempfile
        author = r"I:\Dear Days 2 Author"
        if not os.path.exists(os.path.join(author, "VGDD2.exe")):
            self.skipTest("no author install")
        tools = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        sys.path[:0] = [tools, os.path.join(tools, "donor_modtool")]
        import abilities
        import modtool
        modtool.set_home(tempfile.mkdtemp(prefix="hb_base_"), author)
        arc = modtool.Archive(modtool.APP_DIR)
        marker = {}
        bad = []
        for fn in glob.glob(os.path.join(tools, "..", "sets", "*", "cards", "**", "*.json"), recursive=True):
            try:
                d = json.load(open(fn, encoding="utf-8"))
            except (OSError, ValueError):
                continue
            for i, a in enumerate(d.get("abilities") or []):
                if not isinstance(a, dict) or not str(a.get("from", "")).startswith("DZ-"):
                    continue
                s, cl = a.get("set") or {}, a.get("clear") or []
                if not any(k.startswith("steps[0].costs[0].") for k in s) or "steps[0].costs_count" in s:
                    continue
                if any("costs[1]" in c or c == "steps[0]" for c in cl):
                    continue
                ref = a["from"]
                if ref not in marker:
                    try:
                        marker[ref] = abilities.decode(modtool.find_ability(arc, ref)[1]).get("steps[0].costs[0].cost") == 0x10012
                    except BaseException:
                        marker[ref] = False
                if marker[ref]:
                    bad.append(f"{d.get('code')} #{i} (from {ref})")
        self.assertEqual(bad, [], "costs[0] set over the author's Heartblaze marker, parts 1-2 left (unpayable on I:)")


if __name__ == "__main__":
    unittest.main()
