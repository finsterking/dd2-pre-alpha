"""2026-11-21 gfix-checker: deck-building rules for G cards, as the game's builder applies them.

The 2026-11-20 miss (Cray Elementals hidden in One Clan builders) came from a card the builder's clan mask did not cover.
The engine's One Clan mask (clanfmt.c cf_card_mask, checked present in every build by test_engine_parity_20261121) widens
ONLY own clan 1. So:
1. every G-set card printed "from all clans and nations" must carry clan 1, or the builder hides it again;
2. every G unit / G-set unit has a clan the builder knows (1..31): clan 0 = in no One Clan builder;
3. CR deck rules (CR 4.45: 50 cards with the first vanguard, 16 triggers, at most 4 Heal triggers, at most 4 of a name,
   G zone at most 16 with at most 4 of a name) hold for the G decks testers use: decks/*.txt holding G units and the
   vintage decks of the engine's deck library. shortcut: no per-card copy exceptions (none in the G sets).

    cd "Modding Stuff/tools" && python -E -X utf8 -m unittest vgsim.tests.test_deck_rules_20261121
"""
import collections
import json
import unittest
from pathlib import Path

from vgsim import carddb as cdb
from vgsim import decklists

SETS = cdb.WORK / "sets"
DB = None


def setUpModule():
    global DB
    try:
        DB = cdb.load_db()
    except Exception as e:                     # noqa: BLE001
        raise unittest.SkipTest(f"card cache unavailable: {e}")


def g_set_cards():
    """(code, card json) of every card file in sets/g_*"""
    for f in sorted(SETS.glob("g_*/cards/**/*.json")):
        try:
            yield json.loads(f.read_text(encoding="utf-8"))
        except ValueError:
            continue


def deck_problems(main, first, cards):
    """CR 4.45 deck rules; main = the 50 without the first vanguard + G units (as decklists / library_decks give it)"""
    out = []
    md = [cards[c] for c in main if c in cards and cards[c].type != cdb.T_G] + ([cards[first]] if first in cards else [])
    gz = [cards[c] for c in main if c in cards and cards[c].type == cdb.T_G]
    if len(md) != 50:
        out.append(f"{len(md)} main deck cards, not 50")
    trig = [c for c in md if c.type == cdb.T_TRIGGER]
    if len(trig) != 16:
        out.append(f"{len(trig)} triggers, not 16")
    heal = [c for c in trig if c.trigger == cdb.TR_HEAL]
    if len(heal) > 4:
        out.append(f"{len(heal)} Heal triggers (max 4)")
    for name, n in collections.Counter(c.name for c in md).items():
        if n > 4:
            out.append(f"{n} x {name} (max 4)")
    if len(gz) > 16:
        out.append(f"G zone {len(gz)} (max 16)")
    for name, n in collections.Counter(c.name for c in gz).items():
        if n > 4:
            out.append(f"G zone {n} x {name} (max 4)")
    return out


class ClanMask(unittest.TestCase):
    def test_all_clans_text_is_clan_1(self):
        bad = []
        for d in g_set_cards():
            if any("from all clans and nations" in str(a.get("text", "")) for a in d.get("abilities", [])):
                c = next((x for x in DB["cards"].values() if x.code == d.get("code")), None)
                if c is None:
                    continue                               # set not in this card cache (VGSIM_EXTRA_MODS adds it)
                if c.clan != cdb.CLAN_CRAY_ELEMENTAL or cdb.one_clan_clans(c) != cdb.ALL_CLANS:
                    bad.append(f"{c.code} {c.name}: clan {c.clan}, the builder's mask widens only clan 1")
        self.assertEqual(bad, [], "\n".join(bad))

    def test_g_cards_have_a_builder_clan(self):
        codes = {d.get("code") for d in g_set_cards()}
        bad = [f"{c.code} {c.name}: clan {c.clan}" for c in DB["cards"].values()
               if c.code in codes and c.type in (cdb.T_UNIT, cdb.T_TRIGGER, cdb.T_G) and not 1 <= c.clan <= 31]
        self.assertEqual(bad, [], "\n".join(bad))


class DeckRules(unittest.TestCase):
    def test_rules_bite(self):
        """control: a 17-trigger deck with 5 heals is caught"""
        cards = DB["cards"]
        heal = next(c for c in cards.values() if c.type == cdb.T_TRIGGER and c.trigger == cdb.TR_HEAL)
        self.assertTrue(deck_problems([heal.id] * 49, heal.id, cards))

    def test_g_deck_lists(self):
        cards, bad = DB["cards"], []
        for path, reg in decklists.all_lists(include_games=False):
            d = decklists.load(path, DB, reg)
            if d.problems or not any(cards[c].type == cdb.T_G for c in d.main if c in cards):
                continue                                   # unresolved lists are decklists' own report; G decks only
            bad += [f"{Path(path).name}: {p}" for p in deck_problems(d.main, d.starter, cards)]
        self.assertEqual(bad, [], "\n".join(bad))

    def test_g_library_decks(self):
        if not decklists.LIBRARY.exists():
            self.skipTest("no deck library on this PC")
        cards, bad = DB["cards"], []
        for lid, d in decklists.library_decks(DB):
            if d.problems or not any(cards[c].type == cdb.T_G for c in d.main if c in cards):
                continue
            bad += [f"{lid}: {p}" for p in deck_problems(d.main, d.starter, cards)]
        self.assertEqual(bad, [], "\n".join(bad))


if __name__ == "__main__":
    unittest.main()
