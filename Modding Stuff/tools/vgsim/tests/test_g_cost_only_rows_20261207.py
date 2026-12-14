"""2026-12-07 text_row_gate findings that had no owner (notes/vgsim/text_row_gate_20261207.md, "Same shapes elsewhere"). One
test per card; each fails on the rows (or the gate) from before the fix.

- G-FC04/036 Gundreed #1 (cost-only): paid "turn a face down G guardian face up" for nothing. Its effect gives the vanguard an
  AUTO from the GC, and a G guardian's action-88 grant dies once the guardian leaves the GC (replay 165938, Kundalini
  G-FC03/047; vgsim Engine.grant_alive). Guardians leave before the close step's 417, so no exe shape works: text-only row
  (pays nothing), parked in notes/sets/g_parked_abilities.json.
- G-CB07/002 + S01 Tirua #1 (cost-only): the ACT's grant was cleared. Now action 18 -> hidden CONT #3: the front row's
  "Chouchou" units (part 506) get +5000 per open RC (action 334 on 0xC0007, the retail granted-CONT row DZ-BT01/049#1).
- G-CB07/013 Glister Emeral #0 (cost-only): the CB1 AUTO's grant was cleared. Now action 88 -> hidden #2: when the unit
  attacks, up to two rear-guards to hand, and if two went (gc1.c 1094, ReturnHand 0x11 == 2) call one from hand (select mode 2).
- PR/0250 Harmonics Messiah (ability-missing): not a card bug. Both printed scans (sets/pr05_vintage_promos/art/printed) carry
  only the all-clans CONT, as the spec does. dingdongdb lists the later D-PV01 / BCS2023 printings under the same key, which
  repeat the update text without the "Updated:" line. text_row_gate.official() keeps only the code's own printing (another
  session's 15:42 change); this test pins it.

    cd "Modding Stuff/tools"; $env:VGSIM_EXTRA_MODS="vintage_g_fc04,vintage_g_cb07"
    python -X utf8 capped.py -- python -E -X utf8 -m unittest vgsim.tests.test_g_cost_only_rows_20261207
"""
import json
import os
import types
import unittest

os.environ.setdefault("VGSIM_G_TEST", "1")
os.environ.setdefault("VGSIM_EXTRA_MODS", "vintage_g_fc04,vintage_g_cb07")

from unittest import mock   # noqa: E402

from vgsim import carddb as cdb   # noqa: E402
from vgsim import interp as ip   # noqa: E402
from vgsim import text_row_gate as trg   # noqa: E402
from vgsim.tests import test_interp as ti   # noqa: E402
from vgsim.tests.test_rules import take   # noqa: E402

BY, DB = {}, {}


def setUpModule():
    try:
        DB.update(cdb.load_db())
        ti.DB = DB
    except Exception as e:   # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")
    BY.update({c.code.upper(): c for c in DB["cards"].values()})


def need(t, *codes):
    miss = [c for c in codes if c not in BY]
    if miss:
        t.skipTest(f"not in the card cache: {miss}")


def _game():
    g = ti.game((cdb.VINTAGE, 225, 225))
    ti.main_of(g, 0)
    return g


def _gzone(g, cid, face_up=False):
    u = take(g, 0, cid)
    g.move(u, "gzone")
    g.inst[u].face_down = not face_up
    return u


def _grade3(g):
    return next(c.id for c in sorted(DB["cards"].values(), key=lambda c: c.id)
                if c.type != cdb.T_G and c.is_unit and c.grade == 3 and c.reg == cdb.VINTAGE)


def _clear_rcs(g, keep=()):
    for p, u in list(g.p[0].circles.items()):
        if p != "VC" and p not in keep and u is not None:
            g.move(u, "drop")


def _gate_keys(card, clause):
    return [f["key"] for f in trg.findings(dict(DB, cards={card.id: card})) if f["clause"] == clause]


class Gundreed(unittest.TestCase):
    def test_row_1_pays_nothing_and_is_parked(self):
        need(self, "G-FC04/036")
        c = BY["G-FC04/036"]
        self.assertEqual([st["costs"] for st in c.abilities[1].st if st["costs"]], [],
                         "#1 pays nothing: its grant from the GC cannot work in game")
        self.assertEqual(_gate_keys(c, "cost-only"), [])
        self.assertIn("{CC:1}", c.text, "the printed text stays")
        parked = json.loads((cdb.WORK / "notes" / "sets" / "g_parked_abilities.json").read_text(encoding="utf-8-sig"))
        self.assertTrue(str(parked.get("G-FC04/036#1", "")).strip(), "parked with a reason (text_only_gate)")


class TiruaFrontRowCont(unittest.TestCase):
    def test_act_gives_5000_per_open_rc_to_chouchou_front_row(self):
        need(self, "G-CB07/002", "G-CB07/S01", "G-CB07/016")
        darina_cid = BY["G-CB07/016"].id                    # Chouchou Darina, a "Chouchou" unit
        for code in ("G-CB07/002", "G-CB07/S01"):
            card = BY[code]
            with self.subTest(code=code), mock.patch.object(ip, "g_test", return_value=True):
                g = _game()
                ti.set_vg(g, 0, _grade3(g))
                tirua = _gzone(g, card.id)
                g.stride(0, tirua)
                _gzone(g, card.id)                          # the cost: turn a face-down G zone card face up
                ti.settle(g)
                _clear_rcs(g)
                darina = ti.put(g, 0, darina_cid, "FL")
                ti.settle(g)
                before = g.power(darina), g.power(tirua)
                g._run()
                act = ("act", tirua, card.id, 1)
                self.assertIn(act, g.legal_moves(), "the ACT is offered")
                g.apply(act)
                ti.settle(g)
                g._cc = None
                open_rcs = sum(1 for p, u in g.p[0].circles.items() if p != "VC" and u is None)
                self.assertEqual(open_rcs, 4)
                self.assertEqual(g.power(darina) - before[0], 5000 * open_rcs, "front row Chouchou rear-guard")
                self.assertEqual(g.power(tirua) - before[1], 5000 * open_rcs, "Tirua itself (Chouchou, front row)")


class GlisterEmeral(unittest.TestCase):
    def test_heart_gives_the_attack_auto(self):
        need(self, "G-CB07/013", "G-CB07/002")
        gl, tir = BY["G-CB07/013"], BY["G-CB07/002"]
        with mock.patch.object(ip, "g_test", return_value=True):
            g = _game()
            ti.damage(g, 0, 2)                              # {CB:1}
            ti.set_vg(g, 0, gl.id)
            gu = _gzone(g, tir.id)
            _clear_rcs(g)
            rgs = []
            for p in ("FL", "FR"):
                u = next(u for u in g.p[0].deck if g.card(u).is_unit and g.card(u).type != cdb.T_G)
                g.move(u, "circle", p)
                rgs.append(u)
            g.stride(0, gu)                                 # Glister becomes the heart: "when your G unit Strides" (186)
            ti.settle(g)
            self.assertIn((gl.id, 2), [(x[0], x[1]) for x in g.inst[gu].granted], "#0 gives row #2 to the vanguard")
            g.fire(3, gu)                                   # the G unit attacks
            # both selects take the two rear-guards: off the RCs in step 0, one of them from the hand in step 1
            pick_rg = lambda g_, kind, moves: next((m for m in moves if m[0] == "pick" and m[1] in rgs), None) \
                if kind == "ab_select" else None
            ti.settle(g, pick_rg)
            self.assertEqual(sorted(g.inst[u].zone for u in rgs), ["circle", "hand"],
                             "both went to hand, then one of the two was called again")
            on_rc = [u for p, u in g.p[0].circles.items() if p != "VC" and u is not None]
            self.assertEqual(len(on_rc), 1, "two returned -> one card called from hand")


    def test_rode_upon_gives_the_attack_auto(self):
        """the other trigger: 'when your unit rides this unit' (event 5); the row has circle VC and the card is in the soul"""
        need(self, "G-CB07/013")
        gl = BY["G-CB07/013"]
        with mock.patch.object(ip, "g_test", return_value=True):
            g = _game()
            ti.damage(g, 0, 2)                              # {CB:1}
            old = ti.set_vg(g, 0, gl.id)
            new = next(u for u in g.p[0].hand + g.p[0].deck
                       if u != old and g.card(u).is_unit and g.card(u).type != cdb.T_G and g.grade(u) == 3)
            g.ride_effect(new, 0)
            ti.settle(g)
            self.assertEqual(g.vg(0), new)
            self.assertIn((gl.id, 2), [(x[0], x[1]) for x in g.inst[new].granted], "#0 gives row #2 to the new vanguard")


class HarmonicsMessiahPrintedText(unittest.TestCase):
    SPEC = cdb.WORK / "sets" / "pr05_vintage_promos" / "cards" / "cray_elemental" / "PR_0250_harmonics_messiah.json"

    def test_update_text_is_not_the_printed_card(self):
        self.assertNotIn("unlock", trg.official().get("PR/0250", ("", ""))[1],
                         "the D-PV01 update text (later printings without 'Updated:') is not our G card's text")
        spec = json.loads(self.SPEC.read_text(encoding="utf-8"))
        stub = types.SimpleNamespace(code=spec["code"], name=spec["name"],
                                     text="\n".join(a.get("text", "") for a in spec["abilities"] if a.get("text")))
        self.assertIsNone(trg.missing_abilities(stub))

    def test_cards_without_an_update_keep_their_printed_text(self):
        self.assertIn("G-TD09/001", trg.official(), "Huang-long (no update) is still checked")


if __name__ == "__main__":
    unittest.main()
