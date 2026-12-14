"""card-fixer 2026-12-06 (Lauris G-CB03/001 + S01, G-CB05/S44): a printed (not hidden) ability with no text in a set spec is
a leftover of an older hand run. apply_hand only drops rows marked _hidden, so it stays: the card gets an extra printed
ability, and every hidden row after it moves one index (Lauris #2 granted the 'in harmony' marker instead of its AUTO).
Why vgsim missed it: the rows were built and played as they stood; the Lauris test failed but was read as a vgsim gap.
    cd "Modding Stuff/tools"; python -E -X utf8 -m unittest vgsim.tests.test_spec_stale_rows_20261206
"""
import json
import unittest
from pathlib import Path

SETS = Path(__file__).resolve().parents[3] / "sets"


def stale_rows():
    out = []
    for p in SETS.glob("*/cards/**/*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError):
            continue
        ab = d.get("abilities") if isinstance(d, dict) else None
        for i, a in enumerate(ab or []):
            if (isinstance(a, dict) and not a.get("_hidden") and not (a.get("text") or "").strip()
                    and any(isinstance(b, dict) and b.get("_hidden") for b in ab[i + 1:])):
                out.append(f"{d.get('code')} #{i} ({p.parent.parent.parent.name})")
    return sorted(out)


class SpecStaleRows(unittest.TestCase):
    def test_no_textless_printed_row_before_hidden_rows(self):
        bad = stale_rows()
        self.assertEqual(bad, [], f"textless printed abilities left by an old hand run: {bad}")


if __name__ == "__main__":
    unittest.main()
