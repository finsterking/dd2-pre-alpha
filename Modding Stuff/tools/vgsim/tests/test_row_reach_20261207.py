"""vgsim.row_reach (2026-12-07): rows the exe can never run, from the exe's own readers. Born from G-BT13/073 High Flame (312 +
a name filter, status 168 read with no card) and G-EB03/019 Gaoield (a G unit's CONT on circle 6 = hand).

    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_row_reach_20261207
"""
import unittest
from types import SimpleNamespace as NS

from vgsim import carddb as cdb
from vgsim import row_reach as rr


def card(abilities, type_=cdb.T_UNIT, code="G-XX/001"):
    return NS(type=type_, code=code, name="test", abilities=abilities)


def ab(i=0, kind=2, circles=(), effects=()):
    return NS(index=i, kind=kind, circles=tuple(circles), st=[{"effects": list(effects)}])


def clauses(c, piece=lambda m: False):
    return [cl for _i, cl, _m in rr.card_findings(c, piece=piece)]


class StatusNoCard(unittest.TestCase):
    def test_free_stride_filter(self):
        c = card([ab(effects=[{"action": 312, "replace": 2, "replace_value": 2}])])
        self.assertEqual(clauses(c), ["status-no-card"], "High Flame's row on an engine without the piece")
        self.assertEqual(clauses(c, piece=lambda m: True), [], "gc1.c FS_CARD_MARK passes the G unit")

    def test_no_filter(self):
        self.assertEqual(clauses(card([ab(effects=[{"action": 312, "replace": 0}])])), [])

    def test_card_aware_status(self):
        """402 -> status 226 is asked with the played card (0x1402ddaa7 / 0x140322d0d)"""
        self.assertEqual(clauses(card([ab(effects=[{"action": 402, "replace": 1, "replace_value": 12308}])])), [])

    def test_power_per_x_pair_is_ignored(self):
        """retail D-BT04/047: action 56 -> status 1 keeps a counting pair; the amount sum 0x1401128a0 never tests it"""
        self.assertEqual(clauses(card([ab(effects=[{"action": 56, "replace": 1, "replace_value": 1120}])])), [])

    def test_mod_status(self):
        """a status above 236 belongs to its engine piece (it reads its own pair): not judged here"""
        st = rr.status_of_action()
        self.assertTrue(all(k <= rr.RETAIL_LAST_STATUS for k in st.values()), "the exe table holds retail kinds only")


class StatusWrongHolder(unittest.TestCase):
    def test_player_status_on_this_unit(self):
        """G-BT10/083 Teruka #3: action 147 (status 70, a player's) on 0x210000 where its text gives Resist (action 14)"""
        self.assertEqual(clauses(card([ab(kind=0, effects=[{"action": 147, "target": 0x210000}])])), ["status-wrong-holder"])

    def test_on_the_player(self):
        self.assertEqual(clauses(card([ab(effects=[{"action": 147, "target": 0x26000E}])])), [])

    def test_card_read_too(self):
        """retail D-PR/676: 157 on the chosen cards (0x1b0000) is read from them"""
        self.assertEqual(clauses(card([ab(effects=[{"action": 157, "target": 0x1B0000}])])), [])


class CircleNever(unittest.TestCase):
    def test_g_unit_on_hand_circle(self):
        """Gaoield G-EB03/019 #1 as first built (CONT circle 6)"""
        self.assertEqual(clauses(card([ab(kind=1, circles=(6,))], type_=cdb.T_G)), ["circle-never"])

    def test_g_unit_circles(self):
        for c in (1, 3, 22, 23, 24):
            self.assertEqual(clauses(card([ab(kind=1, circles=(c,))], type_=cdb.T_G)), [], c)

    def test_one_open_circle_is_enough(self):
        self.assertEqual(clauses(card([ab(kind=1, circles=(6, 24))], type_=cdb.T_G)), [])

    def test_face_down_g_zone_for_a_unit(self):
        self.assertEqual(clauses(card([ab(kind=2, circles=(24,))])), ["circle-never"])
        self.assertEqual(clauses(card([ab(kind=2, circles=(23,))])), [], "946 puts a normal card face up in the G zone")

    def test_g_guardian_drop_row(self):
        """G-BT07/011 #2: a retired G guardian is in the drop until the circle-9 row returns it to the G zone"""
        self.assertEqual(clauses(card([ab(kind=2, circles=(9,))], type_=cdb.T_G)), [])

    def test_given_rows_skipped(self):
        """G-RC01/001 #2 / #3: rows the G unit gives its rear-guards run there (circle 2 on the receiver)"""
        giver = ab(0, kind=2, circles=(1,), effects=[{"action": 88, "amount": 1}])
        self.assertEqual(clauses(card([giver, ab(1, kind=1, circles=(2,))], type_=cdb.T_G)), [])

    def test_hidden_rows_skipped(self):
        self.assertEqual(clauses(card([ab(kind=0, circles=(6,))], type_=cdb.T_G)), [])


class Derive(unittest.TestCase):
    def test_constants_match_the_exe(self):
        try:
            r = rr.derive()
        except Exception as e:   # noqa: BLE001 (no exe copy / capstone)
            self.skipTest(f"exe sweep unavailable: {e}")
        self.assertEqual(set(r["card"]), set(rr.CARD_AWARE))
        self.assertEqual(set(r["ignored"]), set(rr.PAIR_IGNORED))
        self.assertIn(168, r["null"], "status 168 (High Flame) is read only with no card")
        self.assertEqual(set(r["null_filtered"]), set(rr.NULL_FILTERED))

    def test_cannot_ride_filter_works(self):
        """advisor check: action 202 'cannot ride' keeps a working filter pair (status 102 is asked with the card, 0x14013327f)"""
        self.assertEqual(clauses(card([ab(effects=[{"action": 202, "replace": 2, "replace_value": 5}])])), [])


if __name__ == "__main__":
    unittest.main()
