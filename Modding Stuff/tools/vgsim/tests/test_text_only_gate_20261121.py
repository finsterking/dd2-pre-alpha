"""mod_pipeline/text_only_gate.py (gfix-checker-2 2026-11-21, round 2 "no card comes back as text only"): an unparked
text-only / _fallback / _todo G row fails; a parked one, a reminder TODO, a rough row, an LB4 enabler and a non-G card pass."""
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "mod_pipeline"))
import text_only_gate as tg  # noqa: E402


class TextOnlyGate(unittest.TestCase):
    def _files(self, specs):
        d = tempfile.mkdtemp()
        for k, s in enumerate(specs):
            with open(os.path.join(d, f"c{k}.json"), "w", encoding="utf8") as fh:
                json.dump(s, fh)
        return [os.path.join(d, f"c{k}.json") for k in range(len(specs))]

    def test_gate(self):
        specs = [
            {"code": "G-X/001", "abilities": [{"_close": "INEXACT: text only - no piece"}]},          # fails
            {"code": "G-X/002", "abilities": [{"_fallback": True}]},                                  # fails
            {"code": "G-X/003", "abilities": [{"_todo": True, "text": "TODO row"}]},                  # fails
            {"code": "G-X/004", "abilities": [{"_close": "text only"}]},                              # parked
            {"code": "G-X/005", "abilities": [{"_todo": True, "text": "(heal limit reminder)"}]},      # reminder
            {"code": "G-X/006", "abilities": [{"_close": "INEXACT: cap 4"}]},                         # rough
            {"code": "G-X/007", "id": 12345, "abilities": [{"_close": "text only", "_note": "LB4 enabler"}]},
            {"code": "BT16/001", "abilities": [{"_close": "text only"}]},                             # not G
        ]
        bad = tg.unparked(self._files(specs), {"G-X/004#0": "parked: reason"}, {12345})
        self.assertEqual([b[0] for b in bad], ["G-X/001#0", "G-X/002#0", "G-X/003#0"])

    def test_empty_reason_does_not_park(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "parked.json")
        with open(p, "w", encoding="utf8") as fh:
            json.dump({"_about": "x", "G-X/001#0": " ", "G-X/002#0": "why"}, fh)
        self.assertEqual(tg.load_parked(p), {"G-X/002#0": "why"})


if __name__ == "__main__":
    unittest.main()
