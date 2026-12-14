"""Grade-low guard (2026-12-03, user: "make sure as many bugs are caught as possible"): a selector block's grade / compare
(+0x20 / +0x24) is read by the game ONLY through some zone lows (interp.GRADE_LOWS, from zone_low_qualifiers 0x1400b5f50:
every case walked; low 0 / 1 have no case). A row of OURS that sets a grade compare on a zone whose low ignores it gets NO
grade test in game: "a grade 3 or greater vanguard" becomes "a vanguard" (replay 20261201-094710 #36-#39: G-CB06/023
Globuladia's AUTO resolved under a grade 2 vanguard). Fix = zone low 9 (the grade criterion), a grade-reading low, or a grade
filter pair (types 18-23). Checked: conditions of kinds 5 / 6 / 7 / 43 (the zone query kinds), selects, cost entries. Not
checked: effect targets (target_number / target_compare share the offsets but mean counts for many zones).
As installed (VGSIM_POOL=author) or as the add-on ships the built test mods (+ VGSIM_EXTRA_MODS).

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"
    python -E -X utf8 lane.py run light --who NAME -- python -E -X utf8 -m unittest vgsim.tests.test_grade_low_guard_20261203
"""
import unittest

from vgsim import carddb as cdb
from vgsim import interp as ip
from vgsim.tests.test_text_numbers_guard_20261202 import known_texts, ours

QUERY_CONDS = {5, 6, 7, 43}
CMP = {1: ">=", 2: "<=", 3: ">", 4: "<", 5: "==", 6: "!="}
ALLOW = {}                                     # (card id, ability, step, part, index): why the ignored grade is right
OWN_GRADE_LOWS = {0x47}                        # zone_low case 71: the opponent's + q+0x624 = the grade of a card this ability
#                                                revealed (retail D-BT07/011 step 2, our G-CB04/031): its own grade test


def blocks(c):
    """(ability, step, part, index, selector dict) of a card's query blocks"""
    for a in c.abilities:
        for k, st in enumerate(a.st):
            for part in ("conditions", "selects", "costs"):
                for i, e in enumerate(st.get(part) or []):
                    if part == "conditions" and (e.get("kind", 0) & 0xFFFF) not in QUERY_CONDS:
                        continue
                    yield a.index, k, part, i, e


def findings(db, mine, known=None):
    known = known or {}
    bad = []
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.id not in mine:
            continue
        for ab, k, part, i, e in blocks(c):
            gc = e.get("grade_compare", 0) & 0xFFFF
            if not gc or e.get("filters", 0) >= 4 or ip.grade_read(e) or (c.id, ab, k, part, i) in ALLOW:
                continue
            if (e.get("zone", 0) & 0xFFFF) in OWN_GRADE_LOWS or any((t & 0xFFFF) in range(18, 24) for t, _v in ip._pairs(e)):
                continue                                 # the low's own grade criterion / a grade filter pair does the test
            if c.id in known and any(f"{e.get('grade', 0)}" in t for t in known[c.id]):
                continue                                 # a parked / INEXACT ability (a known gap)
            bad.append(f"{c.code} {c.id} #{ab} step {k} {part}[{i}]: grade {CMP.get(gc, gc)} {e.get('grade', 0)} on zone "
                       f"{e.get('zone', 0):#x} (low {e.get('zone', 0) & 0xFFFF:#x} ignores it in game: no grade test)")
    return bad


def pair_findings(db, mine):
    """filter pairs set beyond the block's filter count: build_card_query 0x1400b9740 loops [sel+4] pairs only, so the game
    drops them (a filter the card meant, or engine data that must say so); vgsim mirrors (interp._pairs)"""
    bad = []
    names = ("filter", "filter2", "filter3")
    for c in sorted(db["cards"].values(), key=lambda c: c.id):
        if c.id not in mine:
            continue
        for a in c.abilities:
            for j, t in enumerate(getattr(a, "trig", None) or []):   # trigger blocks: 2 pairs (BT17/015, G-CHB01/052)
                n = t.get("filters", 0)
                extra = [x for x, f in enumerate(names[:2], 1) if x > n and t.get(f, 0)]
                if extra and (c.id, a.index, "trig", j) not in PAIR_ALLOW:
                    bad.append(f"{c.code} {c.id} #{a.index} trigger[{j}]: filters = {n} but pair(s) {extra} set "
                               f"(the game ignores them)")
            for k, st in enumerate(a.st):
                for part, lst in st.items():
                    for i, e in enumerate(lst or []):
                        for pre in ("", "target_", "cond_"):
                            n = e.get(pre + "filters")
                            if n is None:
                                continue
                            extra = [j for j, f in enumerate(names, 1) if j > n and e.get(pre + f, 0)]
                            if extra and (c.id, a.index, k, part, i, pre) not in PAIR_ALLOW:
                                bad.append(f"{c.code} {c.id} #{a.index} step {k} {part}[{i}]: {pre}filters = {n} but pair(s) "
                                           f"{extra} set (the game ignores them)")
    return bad


PAIR_ALLOW = {}                                # (card id, ability, step, part, index, prefix): why the extra pair is data


class GradeLow(unittest.TestCase):
    def test_filter_pairs_within_count(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author")
        db = cdb.load_db()
        bad = pair_findings(db, ours(db))
        self.assertFalse(bad, f"{len(bad)} filter pair(s) beyond the count:\n" + "\n".join(bad))

    def test_grades_are_read_by_their_zone_low(self):
        if cdb.POOL != "author":
            self.skipTest("run with VGSIM_POOL=author (the rows as installed / as the add-on ships them)")
        db = cdb.load_db()
        bad = findings(db, ours(db), known_texts())
        self.assertFalse(bad, f"{len(bad)} grade test(s) the game never makes:\n" + "\n".join(bad))

    def test_guard_bites(self):
        """self-check: Globuladia's shape (kind 5 on 0x20001 with grade 3 >=) is caught; low 9 / a grade filter is not"""
        ab = type("A", (), {"index": 0, "st": [{"conditions": [{"kind": 5, "zone": 0x20001, "grade": 3, "grade_compare": 1}],
                                                 "selects": [], "costs": []}]})()
        card = type("C", (), {"id": 1, "code": "X/001", "abilities": [ab], "text": ""})()
        db = {"cards": {1: card}}
        self.assertEqual(len(findings(db, {1})), 1)
        ab.st[0]["conditions"][0]["zone"] = 0x20009          # the grade criterion low
        self.assertEqual(findings(db, {1}), [])
        ab.st[0]["conditions"][0].update(zone=0x20001, filters=4)   # the grade slot used as a 4th filter pair
        self.assertEqual(findings(db, {1}), [])


if __name__ == "__main__":
    unittest.main()
