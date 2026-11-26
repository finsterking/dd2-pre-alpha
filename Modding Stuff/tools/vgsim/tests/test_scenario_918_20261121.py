"""2026-11-21 gfix-checker: scenario.meet fills the zone a 918 CONT counts ("+N for each card in <zone>"), so the scenario
sees the power. Before, G-BT05/005 VOLTAGE's granted #3 (+3000 per card in the opponent's bind zone) was reported "power+
3000: nothing" on an empty bind zone: a false finding. (Needs vintage_g_bt05 in VGSIM_EXTRA_MODS, else skipped.)

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_scenario_918_20261121
"""
import unittest
from unittest import mock

from vgsim import carddb as cdb
from vgsim import interp as ip

VOLTAGE = 22005


class Scenario918(unittest.TestCase):
    def test_voltage_given_cont_seen(self):
        db = cdb.load_db()
        card = db["cards"].get(VOLTAGE)
        if card is None or card.code != "G-BT05/005" or len(card.abilities) < 4:
            self.skipTest("vintage_g_bt05 0.1.4+ not in the card cache")
        from vgsim import scenario
        from vgsim.hunt import generate
        deck = next(d for _, d, ids in generate(db)[0] if VOLTAGE in ids)
        with mock.patch.object(ip, "g_test", return_value=True):
            r = scenario.run_one(db, deck, card, card.abilities[1])
        r = r[0] if isinstance(r, tuple) else r
        given3 = [x for x in r.get("given", []) if x.get("row") == 3]
        self.assertTrue(given3, "the granted #3 row was not checked")
        self.assertEqual(given3[0]["missing"], [])


if __name__ == "__main__":
    unittest.main()
