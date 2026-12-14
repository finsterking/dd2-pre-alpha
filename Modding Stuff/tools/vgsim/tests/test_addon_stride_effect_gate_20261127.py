"""g-engine 2026-11-27 (commander: port-trap guard): make_tester_addon refuses a set whose built rows use action 1968 (gunits.c
GU_STRIDE_EFFECT, Stride by an effect) unless the add-on engine dll was compiled with it (self test "968: FightActStride built")."""
import sys
import unittest
from pathlib import Path

ADDON = Path(__file__).resolve().parents[2] / "addon"
sys.path.insert(0, str(ADDON))
import make_tester_addon as mta  # noqa: E402


def _rows(action):
    return {25000: {0: {"card_id": 25000, "index": 0, "steps[0].effects[0].action": action}}}


class GateStrideEffect(unittest.TestCase):
    def test_968_needs_the_flag(self):
        self.assertTrue(mta.gate_stride_effect("vintage_g_chb02", _rows(968), b"engine without it"))
        self.assertEqual(mta.gate_stride_effect("vintage_g_chb02", _rows(968), b"..968: FightActStride built like.."), [])

    def test_1968_after_renumber(self):
        self.assertTrue(mta.gate_stride_effect("vintage_g_chb02", _rows(1968), b"engine without it"))
        self.assertEqual(mta.gate_stride_effect("vintage_g_chb02", _rows(1968), b"..968: FightActStride built like.."), [])

    def test_other_actions_pass(self):
        self.assertEqual(mta.gate_stride_effect("x", _rows(950), b""), [])


if __name__ == "__main__":
    unittest.main()
