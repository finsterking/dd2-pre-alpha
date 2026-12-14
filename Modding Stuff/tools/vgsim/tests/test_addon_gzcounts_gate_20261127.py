"""g-engine 2026-11-27 (commander: port-trap guard): make_tester_addon refuses a set whose built selects count with gc1.c number
963 / 964 (GC1_GZ_COUNTS) unless the add-on engine dll was compiled with it (its self test string "963: two for each"). An engine
without it reads 963 as a literal count = every card."""
import sys
import unittest
from pathlib import Path

ADDON = Path(__file__).resolve().parents[2] / "addon"
sys.path.insert(0, str(ADDON))
import make_tester_addon as mta  # noqa: E402


def _rows(number, key="steps[1].selects[0].number"):
    return {25000: {1: {"card_id": 25000, "index": 1, key: number}}}


class GateGzCounts(unittest.TestCase):
    def test_963_964_need_the_flag(self):
        for n in (963, 964):
            self.assertTrue(mta.gate_gz_counts("vintage_g_cb05", _rows((n << 16) | 2), b"engine without it"))
            self.assertEqual(mta.gate_gz_counts("vintage_g_cb05", _rows((n << 16) | 2), b"..963: two for each face-up.."), [])

    def test_other_counts_pass(self):
        self.assertEqual(mta.gate_gz_counts("x", _rows((954 << 16) | 2), b""), [])         # 954: older, in every G engine
        self.assertEqual(mta.gate_gz_counts("x", _rows(0x10002), b""), [])                 # a plain count
        self.assertEqual(mta.gate_gz_counts("x", _rows((963 << 16) | 2, key="steps[1].effects[0].amount"), b""), [])   # not a select


if __name__ == "__main__":
    unittest.main()
