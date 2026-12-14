"""icons-6 2026-11-28 (user bugs on 1.8.29-T): every card text the add-on ships must draw its badges. The game draws U+E07C + N
as sprite N + 74, so only GB1-3 have pictures (GB8 showed the circled "2"), and "[G Guardian]" / 【Ｇガーディアン】 words at the
start of a text stayed words (G-FC04/029). make_tester_addon.convert turns them into our badges; this scans every set spec."""
import re
import sys
import unittest
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(MS / "tools" / "addon"))
LEFT = re.compile(r"^(?:\[G Guardian\]|【Ｇガーディアン】|Ultimate \{i:30\}|【究極超越】)|[^\x01-\x03]"
                  r"|^(?:\[UStride\]|\[Ultimate Stride\])|\[G Guardian\]|【Ｇガーディアン】")   # 2026-12-01: G Guardian words anywhere (Tara G-BT10/100); 2026-11-29: the Zeroth Dragons' word forms


class TextBadges(unittest.TestCase):
    def test_every_spec_text_draws_its_badges(self):
        import json
        import make_tester_addon as m
        bad = []
        for p in sorted((MS / "sets").glob("*/cards/**/*.json")):
            spec = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(spec, dict) or not spec.get("abilities"):
                continue
            for a in m.convert(spec).get("abilities") or []:
                bad += [f"{spec.get('code')} {k}" for k in ("text", "text_jp") if LEFT.search(a.get(k) or "")]
        self.assertEqual(bad, [], f"{len(bad)} texts keep badge words or a GB with no picture")

    def test_fc04_samples(self):
        import json
        import make_tester_addon as m
        cards = MS / "sets" / "g_fc04_g_fighters_collection_2017" / "cards"
        t018 = m.convert(json.loads(next(cards.glob("*/G-FC04_018_*.json")).read_text(encoding="utf-8")))["abilities"][1]["text"]
        t029 = m.convert(json.loads(next(cards.glob("*/G-FC04_029_*.json")).read_text(encoding="utf-8")))["abilities"]
        self.assertIn("{1/TURN}{i:63}:", t018)            # GB8 = our badge 63 (shipped 68 on 13.1.0)
        self.assertTrue(t029[0]["text"].startswith("{i:60}("))
        self.assertIn("\x01", t029[1]["text"])      # GB1 stays the game's own

    def test_zeroth_dragons_ultimate_stride_badge(self):
        """user 2026-11-29 (Zoa G-EB02/001 on 1.8.31-T showed "[UStride]" as words)"""
        import json
        import make_tester_addon as m
        for pat in ("g_eb02_*/cards/*/G-EB02_001_*.json", "g_bt14_*/cards/*/G-BT14_SR06_*.json", "g_bt14_*/cards/*/G-BT14_002_*.json",
                    "g_eb03_*/cards/*/G-EB03_001_*.json", "g_bt13_*/cards/*/G-BT13_001_*.json"):
            spec = json.loads(next((MS / "sets").glob(pat)).read_text(encoding="utf-8"))
            a = m.convert(spec)["abilities"][0]
            self.assertTrue(a["text"].startswith("{i:61}("), f"{spec['code']}: {a['text'][:40]!r}")
            self.assertTrue(a["text_jp"].startswith("{i:61}"), f"{spec['code']} JP: {a['text_jp'][:20]!r}")


if __name__ == "__main__":
    unittest.main()
