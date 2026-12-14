"""g-engine 2026-11-26 (commander: required port-trap guard): make_tester_addon refuses a set whose built rows use filter 913 with
the IS bit (value | 0x100, gc1.c GC1_913_IS) unless the add-on engine dll was compiled with GC1_913_IS (its self test string
"913 IS:"). An engine without it reads 0x100 as "NOT chosen, no list" = EVERY card passes."""
import sys
import unittest
from pathlib import Path

ADDON = Path(__file__).resolve().parents[2] / "addon"
sys.path.insert(0, str(ADDON))
import make_tester_addon as mta  # noqa: E402


def _rows(value, ftype=913, key="steps[1].effects[1].target_filter"):
    return {25000: {1: {"card_id": 25000, "index": 1, key: ftype, key + "_value": value}}}


class Gate913Is(unittest.TestCase):
    def test_is_rows_need_the_flag(self):
        self.assertTrue(mta.gate_913_is("vintage_g_bt12", _rows(0x100), b"engine without it"))
        self.assertEqual(mta.gate_913_is("vintage_g_bt12", _rows(0x100), b"..self test: 913 IS: the chosen card.."), [])

    def test_not_rows_and_other_filters_pass(self):
        self.assertEqual(mta.gate_913_is("vintage_g_fc03", _rows(0), b""), [])            # 913 NOT: every engine has it
        self.assertEqual(mta.gate_913_is("x", _rows(0x100, ftype=912), b""), [])            # another filter's value
        self.assertTrue(mta.gate_913_is("x", _rows(0x100, ftype=0x20000 | 913), b""))      # the type is the low half

    def test_condition_and_select_slots(self):
        for key in ("steps[1].conditions[0].filter2", "steps[0].selects[0].filter", "steps[2].effects[0].cond_filter"):
            self.assertEqual(len(mta.rows_913_is(_rows(0x100, key=key))), 1, key)


if __name__ == "__main__":
    unittest.main()
