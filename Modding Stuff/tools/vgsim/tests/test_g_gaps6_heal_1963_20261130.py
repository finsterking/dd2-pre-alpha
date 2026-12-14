"""g-gaps-6 2026-11-30 (never_fired list): the errata'd Heal triggers G-BT14/016 / 018 / 022 / 023 / 026 / 027 + G-CB07/020
"when this card is discarded from hand for the cost of calling a G guardian, you may pay [bind this + another Heal from the
drop]: CC1 or SC1". Built from Super rows on their event 446 that the importer made event 311 (start of the guard step): the
hand card never heard it. Fix = G-BT13/015's row (Super 17057#0) on event 1963 (hand_encodings HEAL_1963). On the REAL cards,
in test_gguard_spec's G guardian fight (the opponent attacks, the greedy player calls a G guardian paying with the card).

    cd "Modding Stuff/tools" && python -E -X utf8 -W ignore -m unittest vgsim.tests.test_g_gaps6_heal_1963_20261130
"""
import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]          # "Modding Stuff"
if "VGSIM_EXTRA_MODS" not in os.environ and "vgsim.carddb" not in sys.modules:
    _cfg = json.loads((ROOT / "sets" / "g_bt14_divine_dragon_apocrypha" / "_data" / "run_set.json").read_text(encoding="utf-8"))
    os.environ["VGSIM_EXTRA_MODS"] = ",".join(dict.fromkeys(_cfg.get("with", []) + ["vintage_g_bt14", "vintage_g_cb07"]))
os.environ.setdefault("VGSIM_G_TEST", "1")

from vgsim import interp as ip                                  # noqa: E402
from vgsim.players import GreedyPlayer                          # noqa: E402
from vgsim.tests import rowlab                                  # noqa: E402
from vgsim.tests import test_gguard_spec_20261121 as spec       # noqa: E402

FIX = {"from": "super:17057#0",                                # = sets/g_bt14.../_data/hand_encodings.py HEAL_1963
       "set": {"triggers[0].event": 1963, "triggers[0].filters": 0, "triggers[0].filter": 0, "triggers[0].filter_value": 0,
               **{f"steps[0].conditions[0].{f}": 0 for f in ("kind", "count", "count_compare", "subject", "subject_value")}}}
OLD = {"from": "super:17535#0", "clear": ["steps[0].conditions[0]"],      # what 0.1.6 built (super_hand.json)
       "set": {"triggers[0].event": 311, "steps[0].effects[0].action": 299}}
CODES = ("G-BT14/016", "G-BT14/018", "G-BT14/022", "G-BT14/023", "G-BT14/026", "G-BT14/027", "G-CB07/020")


def setUpModule():
    spec.setUpModule()
    by = {c.code: c for c in spec.DB["cards"].values()}
    if not all(k in by for k in CODES):
        raise unittest.SkipTest("G-BT14 / G-CB07 not in the card cache (VGSIM_EXTRA_MODS)")


class Heal1963(unittest.TestCase):
    fight, gg = spec.Spec.fight, spec.Spec.gg

    def setUp(self):
        spec.Spec.setUp(self)
        self._gt = mock.patch.object(ip, "_G_TEST", True)
        self._gt.start()

    def tearDown(self):
        self._gt.stop()
        spec.Spec.tearDown(self)

    def play(self, code, row):
        """the card (only `row` on it) is player 0's one Heal in hand, another Heal in the drop; returns (game, card, other)"""
        card = next(c for c in spec.DB["cards"].values() if c.code == code)
        box = {}

        def setup(g, h):
            pl = g.p[0]
            for u in [u for u in pl.deck + pl.hand if g.card(u).trigger == 4]:
                g.move(u, "drop")
            box["other"] = next(u for u in pl.drop if g.card(u).trigger == 4)
            x = g._new(card.id, 0)
            pl.deck.insert(0, x)
            g.inst[x].zone = "deck"
            g.move(x, "hand")
            box["x"] = x
            while len(pl.soul) < 2:
                g.move(pl.deck[0], "soul")

        with rowlab.rows(spec.DB, card.id, [row], keep=False):
            g, _ = self.fight(setup)
            self.assertTrue(any(g.inst[u].zone == "gc" for u in self.gg(g)), code + ": no G guardian called")
            agents = [GreedyPlayer(1), GreedyPlayer(2)]
            for _ in range(60):                       # the AUTO resolves
                if g.over or not g.pending or (g.zone_of(box["x"]) == "bind" and not g.frames and not g.standby):
                    break
                g.apply(agents[g.decider].choose(g, g.legal_moves()))
        return g, box["x"], box["other"]

    def test_fixed_row_binds_and_charges(self):
        for code in CODES:
            with self.subTest(code=code):
                g, x, _ = self.play(code, FIX)
                self.assertEqual(g.zone_of(x), "bind", code + "\n" + "\n".join(map(str, g.log_lines[-25:])))
                self.assertEqual(len(g.p[0].bind), 2, code + ": + another Heal from the drop\n" + "\n".join(map(str, g.log_lines[-30:])))

    def test_old_row_never_fires(self):
        g, x, _ = self.play("G-BT14/016", OLD)
        self.assertEqual(g.zone_of(x), "drop", "0.1.6's event 311 row fired from the drop?")


if __name__ == "__main__":
    unittest.main()
