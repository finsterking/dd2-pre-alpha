"""Name parts "A|B|C" (engine 10.6.147 nameany.c, donor DZ-LBT02.3.1, 2026-11-13): First-Class Mage, Fern DZ-BT11/EX01 #2
looks for name part 284 "Frieren|Stark|Sein|Übel|Land|Heiter" in ONE select (it was three selects in a row and a tester
was only offered Stark). The game's wstr_contains takes each piece: the name contains any of them; "lacks" = lacks all.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m unittest vgsim.tests.test_nameany
"""
import unittest
from types import SimpleNamespace

from vgsim import carddb as cdb

PARTS = {284: {"en": "Frieren|Stark|Sein|Übel|Land|Heiter", "jp": "フリーレン|シュタルク|ザイン|ユーベル|ラント|ハイター"}}


def card(name, jp_name="", mod=True):
    return SimpleNamespace(name=name, jp_name=jp_name, mod=mod)


class NameAny(unittest.TestCase):
    def test_each_name_matches(self):
        for name in ("Journey to the Resting Place of Souls, Frieren", "Village Hero, Stark", "Priest With Innate Talent, Sein",
                     "Talkative Killer, Übel", "Illusionary Magic User, Land", "\"Priest\" Who Guides People, Heiter"):
            self.assertTrue(cdb.has_name_part(card(name), 284, PARTS), name)

    def test_other_names_do_not(self):
        for name in ("Einsam Extermination, Fern", "Tomboyish Ice Mage, Lawine", "Captain of the Northern Magic Regiment, Wirbel"):
            self.assertFalse(cdb.has_name_part(card(name), 284, PARTS), name)

    def test_retail_card_uses_the_japanese_pieces(self):
        self.assertTrue(cdb.has_name_part(card("x", "村の英雄 シュタルク", mod=False), 284, PARTS))
        self.assertFalse(cdb.has_name_part(card("Stark", "フェルン", mod=False), 284, PARTS))


if __name__ == "__main__":
    unittest.main()
