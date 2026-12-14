"""vgsim-lead 2026-12-06: catch the Super-import GB shape before the game shows it.

A row printed {GB:N} must gate on the game's Generation Break count (VC G unit + face-up G zone: condition 1095 or the header
keyword 15 / 16 / 31 / 29), never on "kind 7, face-up cards in your G zone (0x470002)" alone, which misses the G unit on VC
(card-fixer's 124 rows, 2026-12-05). Reads the AUTHOR pool (I: install); skipped on the plain pool.

    cd "Modding Stuff/tools"; $env:VGSIM_POOL="author"; python -E -X utf8 -m unittest vgsim.tests.test_gb_shape_20261206
"""
import os
import re
import unittest

from vgsim import carddb as cdb

G_ZONE_FACE_UP = 0x470002
ALLOWED = {                                       # checked by card-fixer-3, 2026-12-06
    "G-BT09/001 #1", "G-BT12/006 #2", "G-BT12/S04 #2",  # the row is on the G unit on VC: 2 face-up in the G zone = GB3 exactly
    "G-BT09/001 #2",                                    # a named G-zone count, not GB
    "DZ-BT12/001 #1", "DZ-BT12/FFR01 #1", "DZ-BT12/SEC01 #1", "DZ-BT12/SR01 #1",   # the author's card: report only
}
GB_KEYWORDS = (15, 16, 29, 31)              # Generation Break 1 / 2 / value / 3 headers (Engine._gates_ok)


def offenders(db):
    out = []
    for c in db["cards"].values():
        if not re.search(r"\{GB:\d\}", c.text or ""):
            continue
        for a in c.abilities:
            if a.keyword in GB_KEYWORDS:                 # the header already gates on the game's count; a kind 7 there is
                continue                                 # another printed condition
            for st in a.st:
                if any(x.get("kind") == 7 and x.get("zone") == G_ZONE_FACE_UP for x in st.get("conditions", [])):
                    if f"{c.code} #{a.index}" not in ALLOWED:
                        out.append(f"{c.code} #{a.index}")
                    break
    return sorted(set(out))


GB_LEVEL = {15: 1, 16: 2, 31: 3}


def doubled_gates(db):
    """card-fixer 2026-12-06: a GB header (15 / 16 / 31 = the game's count) AND a step condition "kind 7 on 0x470002 >= N" with N
    = the GB level (the Super import's G-zone-only copy; donor_modtool._gb_single_gate drops it, the author's installer does
    not). The extra condition misses the G unit on VC: the ability is one face-up card short of GB in game."""
    out = []
    for c in db["cards"].values():
        if c.code.startswith(("DZ-", "D-")):           # his cards: report only (feedback-author-cards-not-ours)
            continue
        for a in c.abilities:
            n = GB_LEVEL.get(a.keyword)
            if n and any(x.get("kind") == 7 and x.get("zone") == G_ZONE_FACE_UP and x.get("count") == n
                         for st in a.st for x in st.get("conditions", [])):
                out.append(f"{c.code} #{a.index}")
    return sorted(set(out))


@unittest.skipUnless(os.environ.get("VGSIM_POOL", "").strip().lower() == "author", "author pool only")
class GbShape(unittest.TestCase):
    def test_no_gb_header_with_a_g_zone_copy(self):
        bad = doubled_gates(cdb.load_db())
        self.assertEqual(bad, [], f"{len(bad)} GB rows also gate on face-up G zone >= the GB level (one short in game): {bad}")

    def test_no_gb_row_counts_only_the_g_zone(self):
        bad = offenders(cdb.load_db())
        self.assertEqual(bad, [], f"{len(bad)} rows printed {{GB:N}} count only the G zone (use condition 1095): {bad[:20]}")

    def test_1095_rows_count_the_g_unit_on_vc(self):
        """1.8.46-T: the 1095 rows are on I: and the installed DLL is a G test build, so vgsim reads them as the game does:
        a G unit on VC with an empty G zone is GB1."""
        from vgsim import interp as ip
        from vgsim.tests import test_interp as ti
        db = cdb.load_db()
        rows = [x for c in db["cards"].values() for a in c.abilities for st in a.st for x in st.get("conditions", [])
                if x.get("kind") == 1095]
        self.assertGreater(len(rows), 100)               # card-fixer's 124 imported rows
        self.assertTrue(ip.g_test())                     # else condition 1095 is never true
        ti.setUpModule()
        g = ti.game(ti.V)
        ti.main_of(g, 0)
        gu = next(c for c in sorted(ti.DB["cards"].values(), key=lambda c: c.id) if c.type == cdb.T_G)
        ti.set_vg(g, 0, gu.id)
        self.assertTrue(ip.condition(g, None, {"kind": 1095, "count": 1}, owner=0))
        self.assertFalse(ip.condition(g, None, {"kind": 1095, "count": 2}, owner=0))


if __name__ == "__main__":
    unittest.main()
