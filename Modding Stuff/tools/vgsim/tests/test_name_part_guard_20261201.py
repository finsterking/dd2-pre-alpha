"""Whole-pool name-part guard (2026-12-01, commander after user bugs 5 + 9: Reseph / Jannat shipped the author's BanG Dream parts
423 "Mutsumi" / 418 "Soyo Nagasaki"). Every name-part filter (type 2 / 15 / 33, any join half: 0x10002 too) in OUR rows, as
INSTALLED (VGSIM_POOL=author) or as the add-on will ship the built test mods (+ VGSIM_EXTRA_MODS), must resolve to a string the
card's printed text names ('"X" in its card name'). Spaces and case are ignored ("BattleSister" = "Battle Sister"); an "A|B" part
passes when any alternative is named. A row that checks another name on purpose goes in ALLOW with the reason.

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -E -X utf8 lane.py run light --who NAME -- python -E -X utf8 -m unittest vgsim.tests.test_name_part_guard_20261201
"""
import json
import re
import unittest
from pathlib import Path

from vgsim import carddb as cdb

def _no_bare_blademaster(db):
    """every card named "...Blademaster" (EN) / "...ブレードマスター" (JP) also holds "Dragonic Blademaster" (card-fixer scan,
    2026-12-02: all 9 do), so part 496 = the printed "Blademaster" for the whole pool"""
    return all(("Dragonic Blademaster" in c.name or "Blademaster" not in c.name)
               and ("ドラゴニック・ブレードマスター" in (c.jp_name or "") or "ブレードマスター" not in (c.jp_name or ""))
               for c in db["cards"].values())


# (card id, ability index, part): (why the row names a part its text does not quote, check that keeps the reason true on db)
ALLOW = {(25534, 1, 496): ("G-BT11/034 Mbudi: 'Blademaster' = 'Dragonic Blademaster' in this pool", _no_bare_blademaster),
         (25650, 1, 496): ("G-BT11/S30 Mbudi: same", _no_bare_blademaster)}
QUOTED = re.compile(r'"([^"]+)"\s+in\s+(?:its|their)\s+card\s+names?', re.I)
NAME_TYPES = (2, 15, 33)


def _norm(s):
    return re.sub(r"\s+", "", s or "").casefold()


def our_ids():
    """card ids of our sets: every card of output/test_mods/*/data/cards.json (the ranges overlap the author's ids)"""
    out = set()
    for p in cdb.TEST_MODS.glob("*/data/cards.json"):
        try:
            out |= {int(c["card_id"]) for c in json.loads(p.read_text(encoding="utf-8-sig"))}
        except (ValueError, OSError, TypeError, KeyError):
            continue
    return out


def _named(en, quoted, text):
    """the part text is a quoted name, or written in the text at all, or a spelling variant of a quoted name (translations:
    Zarevsael / Sarevsael, Ashturm / Asturm)"""
    import difflib
    for x in en.split("|"):
        n = _norm(x)
        if not n:
            continue
        if n in quoted or n in text or any(difflib.SequenceMatcher(None, n, q).ratio() >= 0.75 for q in quoted):
            return True
    return False


def name_filters(a):
    """(where, part) of every name-part filter of an ability row"""
    out = []
    for t in a.trig:
        for f in ("filter", "filter2", "filter3"):
            if t.get(f, 0) & 0xFFFF in NAME_TYPES:
                out.append(("trigger", t.get(f + "_value")))
    for k, st in enumerate(a.st):
        for kind, lst in st.items():
            for e in lst:
                for f in [x for x in e if "filter" in x and not x.endswith(("_value", "filters"))]:
                    if e[f] & 0xFFFF in NAME_TYPES and f + "_value" in e:
                        out.append((f"s{k}.{kind}.{f}", e[f + "_value"]))
    return out


def _allowed(db, key):
    a = ALLOW.get(key)
    return bool(a) and a[1](db)                          # re-flagged once a card breaks the reason (e.g. a bare "Blademaster")


def findings(db):
    ours = our_ids()
    parts = db["name_parts"]
    bad = []
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.id not in ours:
            continue
        quoted = {_norm(q) for q in QUOTED.findall(c.text or "")}
        if not quoted:
            continue                     # no quoted name in the text: nothing to compare (a hidden helper row, a reprint)
        for a in c.abilities:
            for where, v in name_filters(a):
                en = (parts.get(v) or {}).get("en", "")
                if _named(en, quoted, _norm(c.text)) or _allowed(db, (c.id, a.index, v)):
                    continue
                bad.append(f"{c.code} {c.id} #{a.index} {where}: part {v} = {en!r}, text names {sorted(quoted)}")
    return bad


class NamePartGuard(unittest.TestCase):
    def test_every_name_part_is_a_name_the_text_quotes(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author (the parts as installed / as the add-on ships them)")
        bad = findings(cdb.load_db())
        self.assertFalse(bad, f"{len(bad)} name-part filter(s) resolve to a name the card text does not quote:\n" + "\n".join(bad))

    def test_guard_catches_bugs_5_and_9(self):
        """self-check on hand-made data: the 1.8.38-T Reseph row (part 423 = 'Mutsumi') is caught, 501 'Vanquisher' passes"""
        ab = type("A", (), {})()
        ab.index, ab.st = 0, []
        ab.trig = [{"filter": 0x10002, "filter_value": 423}]
        card = cdb.Card(id=1, code="G-BT05/015", name="Reseph", reg=2, nation=0, clan=0, type=2, grade=0, skill=0, persona=0,
                        trigger=0, trigger_power=0, power=0, shield=0, para_kinds=(), limit=4, mod=False,
                        text='When your vanguard attacks, if you have a vanguard with "Vanquisher" in its card name, ...')
        card.abilities = [ab]
        global our_ids
        keep = our_ids
        our_ids = lambda: {1}          # noqa: E731
        try:
            db = {"cards": {1: card}, "name_parts": {423: {"en": "Mutsumi"}, 501: {"en": "Vanquisher"}}}
            self.assertEqual(len(findings(db)), 1)
            ab.trig[0]["filter_value"] = 501
            self.assertEqual(findings(db), [])
        finally:
            our_ids = keep


class AllowReason(unittest.TestCase):
    def test_bare_blademaster_reflags_mbudi(self):
        mk = lambda name, jp="": type("C", (), {"name": name, "jp_name": jp})()   # noqa: E731
        ok = {"cards": {1: mk('Dragonic Blademaster "Kouen"', "ドラゴニック・ブレードマスター “紅焔”")}}
        self.assertTrue(_no_bare_blademaster(ok))
        ok["cards"][2] = mk("Blademaster of Something")
        self.assertFalse(_no_bare_blademaster(ok), "a bare 'Blademaster' card must end the Mbudi allow")


if __name__ == "__main__":
    unittest.main()
