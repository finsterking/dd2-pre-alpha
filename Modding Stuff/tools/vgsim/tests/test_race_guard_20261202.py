"""Race guard (2026-12-02, user: G cards showed BanG Dream races in game; card fixer: our G sets kept the DD2 Super mod's race
numbers, e.g. Zodiac Time Beast = 34 = "Pastel＊Palettes" in the game's table). The game names a race by its number in common.mbb
section 9 (en: language/en/table/common/common.mbb, jp: table/common/common.mbb; races 0-126 on the author's install). With
VGSIM_EXTRA_MODS (the built test mods as the add-on ships them) the table also holds the add-on's own rows (make_tester_addon
G_RACES, 127-133). For OUR cards, as installed (VGSIM_POOL=author) or as shipped:
  - every race / race2 must exist in that table and be one of the card's DingDongDB races (sets/*/cards/*/*.json "_ddb");
  - every race filter (filter type 7, any join half) must exist in that table and name a race the card's text names.

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"   # + $env:VGSIM_EXTRA_MODS="..." for the built sets before install
    python -E -X utf8 lane.py run light --who NAME -- python -E -X utf8 -m unittest vgsim.tests.test_race_guard_20261202
"""
import ast
import json
import re
import sys
import tempfile
import unittest

from vgsim import carddb as cdb
from vgsim.tests.test_name_part_guard_20261201 import our_ids

ALIAS = {"winged dragon": "wing dragon", "skeleton": "skelton"}      # DingDongDB spelling -> the game's race name
RACE_FILTER = 7
# (card id, ability index): why a race filter outside the table is right
ALLOW_FILTER = {(18242, 1): "DZ-BT12/042 Gargrex: the AUTHOR's row (step 1 race 9999 = his never-true placeholder for 'if you "
                            "discarded a <Dinodragon>'); our card file clears that step (the ids overlap)",
                (13642, 1): "D-PR/1248 Gargrex: the same author row"}
SETS = cdb.WORK / "sets"
ADDON = cdb.WORK / "tools" / "addon" / "make_tester_addon.py"


def _norm(s):
    s = (s or "").replace("＊", "*").strip().casefold()
    return ALIAS.get(s, s)


def addon_races():
    """{number: (en, jp)} as the add-on SHIPS them: make_tester_addon's G_RACES literal moved by its RACE_REMAP (1.8.42: +2 after
    the author's 127 / 128), read from the source (importing the builder would run its setup)"""
    races, remap = {}, {}
    for node in ast.parse(ADDON.read_text(encoding="utf-8")).body:
        names = [getattr(t, "id", None) for t in getattr(node, "targets", ())]
        if isinstance(node, ast.Assign) and "G_RACES" in names and not races:
            races = ast.literal_eval(node.value)
        elif isinstance(node, ast.Assign) and "RACE_REMAP" in names and races:
            remap = eval(compile(ast.Expression(node.value), "RACE_REMAP", "eval"), {"G_RACES": races})   # our own builder's line
    return {remap.get(k, k): v for k, v in races.items()}


def game_races(with_addon):
    """{number: {"en": .., "jp": ..}} from the author install's common.mbb section 9 (+ the add-on's rows it does not have)"""
    for p in (cdb.WORK / "tools" / "re", cdb.WORK / "tools", cdb.WORK / "tools" / "donor_modtool"):
        if str(p) not in sys.path:
            sys.path.append(str(p))
    import modtool
    import tbb
    modtool.set_home(tempfile.mkdtemp(prefix="vgsim_races_"), str(cdb.AUTHOR_GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    out = {}
    for lang, path in (("en", "language/en/table/common/common.mbb"), ("jp", "table/common/common.mbb")):
        sec = tbb.Tbb(arc.read(arc.by_path(path))).sections[9]
        for i, v in enumerate(sec.strings):
            if v:
                out.setdefault(sec.first + i, {})[lang] = v
    if with_addon:
        for k, (en, jp) in addon_races().items():
            out.setdefault(k, {"en": en, "jp": jp})
    return out


def ddb_races():
    """{card id: [DingDongDB race names]} from every set's card files (the source the card fixer's race fix reads)"""
    out = {}
    for p in SETS.glob("*/cards/*/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        want = [r for r in ((d.get("_ddb") or {}).get("race") or []) if r]
        if want and isinstance(d.get("id"), int):
            out.setdefault(d["id"], want)
    return out


def race_filters(a):
    """(where, value) of every race filter of an ability row"""
    out = []
    for t in a.trig:
        for f in ("filter", "filter2", "filter3"):
            if t.get(f, 0) & 0xFFFF == RACE_FILTER:
                out.append(("trigger", t.get(f + "_value")))
    for k, st in enumerate(a.st):
        for kind, lst in st.items():
            for e in lst:
                for f in [x for x in e if "filter" in x and not x.endswith(("_value", "filters"))]:
                    if e[f] & 0xFFFF == RACE_FILTER and f + "_value" in e:
                        out.append((f"s{k}.{kind}.{f}", e[f + "_value"]))
    return out


def findings(db, table, ddb, ours):
    bad = []
    name = lambda n: (table.get(n) or {}).get("en", "")          # noqa: E731
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.id not in ours:
            continue
        want = {_norm(w) for w in ddb.get(c.id, ())}
        for r in c.races:
            if r not in table:
                bad.append(f"{c.code} {c.id}: race {r} is not in the game's race table")
            elif want and _norm(name(r)) not in want:
                bad.append(f"{c.code} {c.id}: race {r} = {name(r)!r} in game, the card is {sorted(ddb[c.id])}")
        have = {_norm(name(r)) for r in c.races}
        for w in sorted(want - have):
            if len(c.races) < len(want):                         # a DingDongDB race with no race number (Fairy Dragon on 0)
                bad.append(f"{c.code} {c.id}: the card is {w!r}, the game shows no such race (races {list(c.races)})")
        text = _norm(re.sub(r"\s+", " ", c.text or ""))
        for a in c.abilities:
            for where, v in race_filters(a):
                if v not in table and (c.id, a.index) not in ALLOW_FILTER:
                    bad.append(f"{c.code} {c.id} #{a.index} {where}: race filter {v} is not in the game's race table")
                elif text and _norm(name(v)) not in text:
                    bad.append(f"{c.code} {c.id} #{a.index} {where}: race filter {v} = {name(v)!r}, not named in the text")
    return bad


class RaceGuard(unittest.TestCase):
    def test_every_race_is_the_cards_race(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author (the races as installed / as the add-on ships them)")
        bad = findings(cdb.load_db(), game_races(bool(cdb.EXTRA_MODS)), ddb_races(), our_ids())
        self.assertFalse(bad, f"{len(bad)} race(s) the game shows differently from the card:\n" + "\n".join(bad))

    def test_guard_bites(self):
        """self-check on hand-made data: Zodiac Time Beast on 34 (= Pastel＊Palettes in game) is caught, on 127 it passes"""
        table = {34: {"en": "Pastel＊Palettes"}, 127: {"en": "Zodiac Time Beast"}}
        ab = type("A", (), {"index": 1, "trig": [], "st": [{"selects": [{"filter": 7, "filter_value": 34}]}]})()
        card = type("C", (), {"id": 1, "code": "G-BT12/009", "races": (34,), "abilities": [ab],
                              "text": "reveal up to three <<Zodiac Time Beast>> in total"})()
        db, ddb = {"cards": {1: card}}, {1: ["Zodiac Time Beast"]}
        self.assertEqual(len(findings(db, table, ddb, {1})), 2)             # the card's race + its filter
        card.races, ab.st[0]["selects"][0]["filter_value"] = (127,), 127
        self.assertEqual(findings(db, table, ddb, {1}), [])
        card.races = (133,)
        self.assertEqual(len(findings(db, table, ddb, {1})), 1, "a race the table lacks")
        self.assertEqual(_norm("Winged Dragon"), _norm("Wing Dragon"))
        self.assertNotIn(127, addon_races(), "1.8.42: the add-on ships ours after his 127 Aichi Icon (RACE_REMAP)")


if __name__ == "__main__":
    unittest.main()
