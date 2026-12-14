"""Donor DZ-BT13.3.1 (2026-12-03, dd2fan.94): the author's DZ-SS13 / DZ-SS14 start decks + their -R / 15thSP printings took
28001-28354 = our Touken Ranbu ids. Author first: G-TB01 / G-TTD01 / G-TB02 (28001-28265, 114 cards) move +1000 -> 29001-29265
(checked free with g_ids_free.py and against his 13.3.1 package). Hanamaru G-THD01 / 02 (28401+) stay.
Rewrites every literal id (and the ID_BASE values) in the three sets, plus the vgsim Taroutachi id; backup + id_map.json in
output/backups/renumber_author_1331_<time> and output/backups/renumber_author_1331/id_map.json. The add-on ships the map as
id_moves tag "1331" (save convert). Rebuild the three test mods after (output/touken/scripts/set_build.ps1).

python -E -X utf8 renumber_author_1331.py [--dry-run]
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
SETS = ("g_tb01_touken_ranbu_online", "g_ttd01_touken_ranbu_online", "g_tb02_touken_ranbu_online_2")
SHIFT = 1000
BASES = {28000, 28060, 28100, 28160, 28200, 28260}   # make_specs / make_sp ID_BASE values (not card ids themselves)
DRY = "--dry-run" in sys.argv
LITERAL = re.compile(r"(?<![\dxX.#A-Za-z])(28[0-3]\d\d)(?!\d)")   # not hex (0x28000001), not inside hashes / colours


def main():
    ids = set()
    for s in SETS:
        for p in (WORK / "sets" / s / "cards").glob("**/*.json"):
            spec = json.loads(p.read_text(encoding="utf-8"))
            ids.add(spec["id"])
    assert len(ids) == 114 and min(ids) >= 28001 and max(ids) <= 28399, (len(ids), min(ids), max(ids))
    m = {i: i + SHIFT for i in sorted(ids)}
    files = [p for s in SETS for p in (WORK / "sets" / s).rglob("*")
             if p.is_file() and p.suffix in (".json", ".py", ".md", ".txt") and "dingdongdb" not in p.name]
    files += [WORK / "tools" / "vgsim" / "interp.py", WORK / "tools" / "vgsim" / "tests" / "test_touken_20261129.py"]
    backup = WORK / "output" / "backups" / f"renumber_author_1331_{time.strftime('%Y%m%d_%H%M%S')}"
    changed, n_all = [], 0
    for p in files:
        s = p.read_text(encoding="utf-8")
        n = [0]

        def sub(x):
            v = int(x.group(1))
            if v in m or v in BASES:
                n[0] += 1
                return str(v + SHIFT)
            return x.group(1)
        t = LITERAL.sub(sub, s)
        if t != s:
            changed.append((p.relative_to(WORK).as_posix(), n[0]))
            n_all += n[0]
            if not DRY:
                b = backup / p.relative_to(WORK)
                b.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, b)
                p.write_text(t, encoding="utf-8")
    if not DRY:
        mp = json.dumps({str(k): v for k, v in m.items()}, indent=0)
        (backup / "id_map.json").write_text(mp, encoding="utf-8")
        fixed = WORK / "output" / "backups" / "renumber_author_1331"
        fixed.mkdir(parents=True, exist_ok=True)
        (fixed / "id_map.json").write_text(mp, encoding="utf-8")
    print(("DRY RUN " if DRY else "") + f"{len(m)} ids {min(m)}-{max(m)} -> {min(m.values())}-{max(m.values())}; "
          f"{len(changed)} files, {n_all} literals" + ("" if DRY else f"; backup {backup}"))
    for f, n in changed:
        print(f"  {n:4} {f}")


if __name__ == "__main__":
    main()
