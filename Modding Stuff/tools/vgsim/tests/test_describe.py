"""describe tuning (2026-11-11): reprints of retail cards must not show the over trigger / persona ride / call-to-{GC} false
positives (D-PR/1262 Dragveda, 1061, 1065, 1014 Gratias Gradale, 1447 / 1448 Fluctuate Buster Barrage), and a {REST} the text
prints still counts.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_describe
"""
import unittest

from vgsim import carddb as cdb
from vgsim import describe as d

TUNED = ["D-PR/1262", "D-PR/1061", "D-PR/1065", "D-PR/1014", "D-PR/1447", "D-PR/1448"]


class Describe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.db = cdb.load_db()
        except Exception as e:                     # noqa: BLE001
            raise unittest.SkipTest(f"card cache unavailable: {e}")
        cls.found = d.run(cls.db, mod="pr")

    def test_reprint_false_positives_gone(self):
        codes = {c.code for c in self.db["cards"].values()}
        missing = [c for c in TUNED if c not in codes]
        if missing:
            self.skipTest(f"not in the card cache: {missing}")
        left = [f for f in self.found if f["code"] in TUNED and f["concept"] in ("draw", "stand", "rest", "power")]
        self.assertEqual(left, [])

    def test_printed_rest_still_counts(self):
        self.assertIn("rest", d.text_concepts("{AUTO}:When your unit is attacked, {COST}[{SB:1} & {REST} this card], call it to {GC}."))

    def test_over_trigger_reminder_stripped(self):
        self.assertEqual(d.text_concepts("(You may only have one {i:24} trigger in a deck. When revealed as a trigger, remove "
                                         "that card, draw a card, choose one of your units, and it gets {POWER}100 Million!)"), set())


if __name__ == "__main__":
    unittest.main()


class GGuardian(unittest.TestCase):
    """2026-11-19 (G-FC03 G guardians): action 299 is a call; the reminder's "face up G guardians" is not the effect."""
    TEXT = ("[G Guardian](Usable when both fighters' vanguards are grade 3 or greater, and the number of face up G guardians in "
            "your G zone is three or less)-Opponent Turn's Guard Step-[Choose a card with \"{i:4}Heal\" from your hand, and "
            "discard it] Call this card to your {GC} from face down.")

    def test_reminder_not_face_up(self):
        self.assertEqual(d.text_concepts(self.TEXT), {"call"})

    def test_badge_reminder_not_face_up(self):   # 2026-11-21: the keyword as the {i:60} G Guardian badge
        self.assertEqual(d.text_concepts(self.TEXT.replace("[G Guardian]", "{i:60}")), {"call"})

    def test_299_is_call(self):
        self.assertIn(299, d.CONCEPTS["call"][0])
