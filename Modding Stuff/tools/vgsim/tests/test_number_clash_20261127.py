"""g-engine 2026-11-27 (commander): no two of our pieces may claim the same engine ACTION number (the 966 clash: pr04.c's
installed "front-row original power" vs gc1.c P3's status 620, found only by hand). Scans the main engine source
(mods/shared/native/donor_bt10_111), the G test engine (output/engines/engine_g_test) and vgsim (interp.py / engine.py):
every line that handles `action == N` / `a == N` / `a in (N, ...)` for N in our ranges is tagged with its piece (the .c file
it lives in, or the .c file its comment names; vgsim lines by the .c file their comment names) and a number with two pieces
fails. Lines with no piece name are not counted (the dispatcher's plain routing)."""
import re
import unittest
from collections import defaultdict
from pathlib import Path

MS = Path(__file__).resolve().parents[3]
ENGINES = (MS / "engine" / "src", MS / "output" / "engines" / "engine_g_test")   # 2026-12-02 cut-over
VGSIM = MS / "tools" / "vgsim"
ONE = re.compile(r"\b(?:action|a)\s*==\s*(\d{3,4})\b")
MANY = re.compile(r"\b(?:action|a)\s+in\s+\(([\d,\s]+)\)")
TAG = re.compile(r"\b([a-z0-9_]+\.c)\b")
OURS = lambda n: 560 <= n <= 700 or 900 <= n <= 999 or 1900 <= n <= 1999   # noqa: E731 (our mod action ranges; retail < 560; 19xx = ours moved out of his DZ-BT13 blocks, 2026-11-27)


def _nums(code):
    out = [int(n) for n in ONE.findall(code)]
    for grp in MANY.findall(code):
        out += [int(x) for x in grp.replace(" ", "").split(",") if x]
    return [n for n in out if OURS(n)]


def claims():
    got = defaultdict(set)
    for d in ENGINES:
        for p in d.glob("*.c") if d.is_dir() else ():
            for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
                code, _, comment = line.partition("/*")
                nums = _nums(code)
                if not nums:
                    continue
                tags = [p.name] if p.name != "vgdd2_engine.c" else [t for t in TAG.findall(comment) if t != "vgdd2_engine.c"]
                for n in nums:
                    for t in tags[:1]:
                        got[n].add(t)
    for name in ("interp.py", "engine.py"):
        for line in (VGSIM / name).read_text(encoding="utf-8", errors="replace").splitlines():
            code, _, comment = line.partition("#")
            nums = _nums(code)
            tags = [t for t in TAG.findall(comment) if t != "vgdd2_engine.c"]
            for n in nums:
                for t in tags[:1]:
                    got[n].add(t)
    return got


class NumberClash(unittest.TestCase):
    def test_no_action_claimed_by_two_pieces(self):
        c = claims()
        self.assertTrue(c, "no engine source found to scan")
        clash = {n: sorted(t) for n, t in c.items() if len(t) > 1}
        self.assertEqual(clash, {}, f"action numbers claimed by two pieces: {clash}")

    def test_the_scan_sees_a_clash(self):            # the detector itself: the 2026-11-26 shape (pr04.c + gc1.c on one number)
        got = defaultdict(set)
        for line, tag in (("if (action == 966) { ... }", "pr04.c"), ("if (a == 966) return 620;", "gc1.c")):
            for n in _nums(line):
                got[n].add(tag)
        self.assertEqual({n: sorted(t) for n, t in got.items() if len(t) > 1}, {966: ["gc1.c", "pr04.c"]})
        self.assertEqual(_nums("elif a in (969, 970) and ip.g_test():"), [969, 970])


if __name__ == "__main__":
    unittest.main()
