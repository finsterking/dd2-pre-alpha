"""2026-11-21 gfix-checker-2: scenario.meet puts two cards in the bind zone a select reads (the opponent's when the
opponent chooses, chooser 1). Before, G-TCB01/028 Kamojigusa #2 ("your opponent chooses a card from his or her bind zone
... if a card was put, CC1") was reported "missing counter charge" on an empty bind zone: a false finding (kamoji_probe.py:
the row works). (Needs vintage_g_tcb01 in VGSIM_EXTRA_MODS, else skipped.)

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_scenario_bind_20261121
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip

KAMO = 22238


class ScenarioBind(unittest.TestCase):
    def test_kamojigusa_counter_charge_seen(self):
        db = cdb.load_db()
        card = db["cards"].get(KAMO)
        if card is None or card.code != "G-TCB01/028" or len(card.abilities) < 3 or not card.abilities[2].st:
            self.skipTest("vintage_g_tcb01 0.1.2+ not in the card cache")
        from vgsim import scenario
        from vgsim.hunt import generate
        deck = next(d for _, d, ids in generate(db)[0] if KAMO in ids)
        with mock.patch.object(ip, "g_test", return_value=True):
            r = scenario.run_one(db, deck, card, card.abilities[2])
        r = r[0] if isinstance(r, tuple) else r
        self.assertEqual(r.get("result"), "resolved")
        self.assertNotIn("counter charge", r.get("missing") or [])


if __name__ == "__main__":
    unittest.main()
