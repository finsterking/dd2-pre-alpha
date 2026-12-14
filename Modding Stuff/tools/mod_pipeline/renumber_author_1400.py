"""Donor DZ-BT14.0.0 (2026-12-14, dd2fan.08): the author's DZ-BT14 booster + Yakuza collab took 28801-29188 = our Touken Ranbu
(G-TB01 / G-TTD01 29001-29116) and Hanamaru (G-THD01 / 02 28801-28904) ids. Author first: we told him 28000-29900 is his
(notes/donors/our_reserved_numbers_for_author_SHORT_20261128.md), so all five sets leave it, each set's layout kept:
  Touken  G-TB01 / G-TTD01 / G-TB02 29001-29265 -1500 -> 27501-27765
  Hanamaru G-THD01 / G-THD02 28801-28949 (incl. its unbuilt S / SR room) -2000 -> 26801-26949
(both checked free with g_ids_free.py and against his 14.0.0 package). Copy of renumber_author_1331.py with per-set shifts.
Also fixes the engine / vgsim Hanamaru ids left at the pre-2026-12-09 284xx numbers (= his DZ-TBP01 cards since 13.5.1):
gc1.c g_gc1_taroutachi_gunits / g_gc1_as_531 and interp.py TAROUTACHI_GUNITS / STRIDE_AS_GUNITS.
Backup + id_map.json in output/backups/renumber_author_1400_<time>; output/backups/renumber_author_1400/id_map.json = the
SHIPPED (Touken) moves, shipped by the add-on as id_moves tag "1400" (save convert). Rebuild the five test mods after.

python -E -X utf8 renumber_author_1400.py [--dry-run]
"""
import json
import re
import shutil
import sys
import time
from pathlib import Path

WORK = Path(__file__).resolve().parents[2]
TOUKEN = ("g_tb01_touken_ranbu_online", "g_ttd01_touken_ranbu_online", "g_tb02_touken_ranbu_online_2")
HANAMARU = ("g_thd01_touken_ranbu_hanamaru", "g_thd02_touken_ranbu_hanamaru_2")
SHIFT = {**{s: -1500 for s in TOUKEN}, **{s: -2000 for s in HANAMARU}}
# make_specs / make_sp ID_BASE values (not card ids themselves)
BASES = {29000: -1500, 29060: -1500, 29100: -1500, 29160: -1500, 29200: -1500, 29260: -1500,
         28800: -2000, 28824: -2000, 28880: -2000, 28905: -2000}
# pre-2026-12-09 Hanamaru ids still in the engine / vgsim tables (G-THD01 28401+ / G-THD02 28431+ then): -> their new ids
STALE = {28401: 26801, 28402: 26802, 28403: 26803, 28404: 26804, 28419: 26819,
         28431: 26881, 28432: 26882, 28433: 26883, 28434: 26884, 28449: 26899}
EXTRA = [WORK / "output" / "engines" / "engine_g_test" / "gc1.c", WORK / "tools" / "vgsim" / "interp.py",
         WORK / "tools" / "vgsim" / "tests" / "test_touken_20261129.py", WORK / "tools" / "vgsim" / "tests" / "test_touken_alpha_20261206.py"]
DRY = "--dry-run" in sys.argv
LITERAL = re.compile(r"(?<![\dxX.#A-Za-z])(2[89]\d\d\d)(?!\d)")   # not hex (0x28000001), not inside hashes / colours


def main():
    m, shipped = {}, {}
    for s, d in SHIFT.items():
        ids = {json.loads(p.read_text(encoding="utf-8"))["id"] for p in (WORK / "sets" / s / "cards").glob("**/*.json")}
        lo, hi = (29001, 29265) if s in TOUKEN else (28801, 28949)
        assert ids and min(ids) >= lo and max(ids) <= hi, (s, len(ids), min(ids), max(ids))
        for i in ids:
            m[i] = i + d
            if s in TOUKEN:
                shipped[i] = i + d
    assert len(shipped) == 114 and len(m) == 161, (len(shipped), len(m))
    assert not set(m.values()) & set(m), "a new id is an old one"
    set_map = {**m, **{b: b + d for b, d in BASES.items()}}
    extra_map = {**set_map, **STALE}
    files = [(p, set_map) for s in SHIFT for p in (WORK / "sets" / s).rglob("*")
             if p.is_file() and p.suffix in (".json", ".py", ".md", ".txt") and "dingdongdb" not in p.name]
    files += [(p, extra_map) for p in EXTRA]
    backup = WORK / "output" / "backups" / f"renumber_author_1400_{time.strftime('%Y%m%d_%H%M%S')}"
    changed, n_all = [], 0
    for p, mp in files:
        s = p.read_bytes().decode("utf-8")           # raw: the file's own line ends stay
        n = [0]

        def sub(x):
            v = int(x.group(1))
            if v in mp:
                n[0] += 1
                return str(mp[v])
            return x.group(1)
        t = LITERAL.sub(sub, s)
        if t != s:
            changed.append((p.relative_to(WORK).as_posix(), n[0]))
            n_all += n[0]
            if not DRY:
                b = backup / p.relative_to(WORK)
                b.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, b)
                p.write_bytes(t.encode("utf-8"))
    if not DRY:
        backup.mkdir(parents=True, exist_ok=True)
        (backup / "id_map_all.json").write_text(json.dumps({str(k): v for k, v in sorted(m.items())}, indent=0), encoding="utf-8")
        mp = json.dumps({str(k): v for k, v in sorted(shipped.items())}, indent=0)
        (backup / "id_map.json").write_text(mp, encoding="utf-8")
        fixed = WORK / "output" / "backups" / "renumber_author_1400"
        fixed.mkdir(parents=True, exist_ok=True)
        (fixed / "id_map.json").write_text(mp, encoding="utf-8")
    print(("DRY RUN " if DRY else "") + f"{len(m)} ids ({len(shipped)} shipped Touken {min(shipped)}-{max(shipped)} -> "
          f"{min(shipped.values())}-{max(shipped.values())}); {len(changed)} files, {n_all} literals"
          + ("" if DRY else f"; backup {backup}"))
    for f, n in changed:
        print(f"  {n:4} {f}")


if __name__ == "__main__":
    main()
