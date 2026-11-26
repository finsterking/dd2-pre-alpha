"""Donor DZ-BT12.3.0 (2026-11-24, dd2fan.76): the author's new D-TB02 20201-20392, D-TTD02 20401-20437, D-MBX 20441, D-TTD03
20451-20487, D-TB06 20501-20697 and DZ-BT12 extras 20701-20792 took ids of our G sets. Author first (plan shown to the user
2026-11-24): EVERY set of ours in 20000-20999 moves +11000 (+13000 first, corrected the same day: ids must stay below 0x8000, see FIX below):
  G-EB01 20241+, G-BT02 20301+, G-LD01 20451+, G-FC01 20471+, G-BT03 20531+, G-CB01 20681+, G-BT04 20741+, G-CMB01 20901+
  -> 31241-31965 (checked free with g_ids_free.py and below against his 3.0 package)
Same machinery as renumber_author_227.py (backup + id_map.json in output/backups/renumber_author_230_<time>). The save half is
save_convert_230.py; the add-on ships the map as id_moves tag "230".

python -E -X utf8 renumber_author_230.py [--dry-run] [--save]
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import renumber_fc02_dzbt12 as rn  # noqa: E402

AUTHOR = Path(r"I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.3.0")
MOVE_SETS = ("g_eb01_cosmic_roar", "g_bt02_soaring_ascent_of_gale_and_blossom", "g_ld01_the_dark_ren_suzugamori",
             "g_fc01_g_fighters_collection_2015", "g_bt03_sovereign_star_dragon", "g_cb01_academy_of_divas",
             "g_bt04_soul_strike_against_the_supreme", "g_cmb01_vanguard_and_deletor")
SHIFT = 11000
# FIX (2026-11-24): the first run used +13000 = 33241-33965, but the ModLoader registry (dd2_card_registry.validate_record) takes
# card ids below 0x8000 only (the author's top id is 32100). --fix-13000 moves 33241-33965 -> 31241-31965 (-2000) with its own
# backup folder renumber_author_230fix_*, then rewrites the first run's id_map.json to 20xxx -> 31xxx.
FIX = "--fix-13000" in sys.argv

# 2026-11-24: writes on I: fail now and then with OSError 22 (another process maps the file for a moment): retry, never half-write
_write_text = Path.write_text


def _retry_write(self, *a, **k):
    for n in range(20):
        try:
            return _write_text(self, *a, **k)
        except OSError as e:
            if e.errno != 22 or n == 19:
                raise
            time.sleep(0.5)


Path.write_text = _retry_write
_write_bytes = Path.write_bytes


def _retry_bytes(self, data):
    for n in range(20):
        try:
            return _write_bytes(self, data)
        except OSError as e:
            if e.errno != 22 or n == 19:
                raise
            time.sleep(0.5)


Path.write_bytes = _retry_bytes


def shift(i):
    if FIX:
        return i - 2000 if 33000 <= i <= 33999 else None
    return i + SHIFT if 20000 <= i <= 20999 else None


def id_map():
    if FIX:   # from the first run's map (a fix pass stopped half-way leaves some specs on 31xxx already); resumable
        import glob
        first = sorted(glob.glob(str(WORK / "output" / "backups" / "renumber_author_230_*" / "id_map.json")))[-1]
        vals = json.loads(Path(first).read_text(encoding="utf-8")).values()
        return {v: v - 2000 for v in vals} if all(v >= 33000 for v in vals) else {v + 2000: v for v in vals}
    m = {}
    for d in MOVE_SETS:
        for p in (WORK / "sets" / d / "cards").glob("**/*.json"):
            try:
                spec = json.loads(p.read_text(encoding="utf-8"))
            except ValueError:
                continue
            i = spec.get("id") if isinstance(spec, dict) else None
            if isinstance(i, int) and shift(i):
                m[i] = shift(i)
    return m


def check_free(m):
    """Targets must be unused by the retail game, his 3.0 package, every spec of ours and every mod of ours."""
    import tempfile
    import struct
    import modtool  # noqa: E402
    modtool.set_home(tempfile.mkdtemp(prefix="renumber230_"), str(GAME))
    used = {struct.unpack_from("<I", bytes(r), 0)[0] for r in modtool.master_rows(modtool.Archive(modtool.APP_DIR))}
    used |= {c["id"] for c in json.loads((AUTHOR / "data" / "package.json").read_text(encoding="utf-8"))["cards"]}
    for p in (WORK / "sets").glob("*/cards/**/*.json"):
        try:
            spec = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(spec, dict) and isinstance(spec.get("id"), int) and spec["id"] not in m:
            used.add(spec["id"])
    for cj in list((GAME / "mods").glob("*/data/cards.json")) + list((WORK / "output" / "test_mods").glob("*/data/cards.json")):
        used |= {c["card_id"] for c in json.loads(cj.read_text(encoding="utf-8-sig")) if c["card_id"] not in m}
    bad = sorted(set(m.values()) & used)
    if bad:
        sys.exit(f"target ids already used: {bad[:10]} ... ({len(bad)})")
    his = set(m) & {c["id"] for c in json.loads((AUTHOR / "data" / "package.json").read_text(encoding="utf-8"))["cards"]}
    print(f"{len(m)} ids -> {min(m.values())}-{max(m.values())}: targets free (retail, his 3.0, our specs and mods); "
          f"{len(his)} of the old ids are his now")


# text files that name the moved ids (rg 2026-11-23); run outputs (tools/vgsim/runs, tools/re listings) are not rewritten
SOURCES = [*(WORK / "sets").glob("*/_data/*.py"), *(WORK / "sets").glob("*/_data/*.json"),
           *(WORK / "sets" / "fighters").glob("*/fighter.json"), *(WORK / "sets" / "fighters").glob("_*/*.json"),
           *(WORK / "tools" / "vgsim" / "tests").glob("*.py"),   # super_decks.json: 20xxx there are deck names / URLs (yt-20405), not ids
           *(WORK / "tools" / "mod_pipeline").glob("*.py"), *(WORK / "tools" / "addon").glob("*.py"),
           *(WORK / "sets" / "fighters").glob("*/*.txt"), WORK / "tools" / "vgsim" / "engine.py",
           *[d / f for d in (WORK / "output" / "engines" / "engine_g_test", GAME / "mods" / "shared" / "native" / "donor_bt10_111")
             for f in ("bt17.c", "gc1.c", "geb01.c")]]   # bt17.c LB4 ids (linear scan), gc1.c G-LD01/001 Blaster gunits + 915 test
SKIP_SOURCES = {"renumber_author_227.py", "renumber_author_230.py", "save_convert_227.py", "save_convert_230.py", "renumber_fc02_dzbt12.py", "convert_dzbt12_ids.py", "adopt_donor_bt12_0_0_build.py",
                "match_donor_numbers.py", "dingdongdb.json"}
LITERAL = re.compile(r"(?<![\d.x#])(33[2-9]\d\d)(?![\d])" if FIX else r"(?<![\d.x#])(20[2-9]\d\d)(?![\d])")


# id bases in the moved sets' spec makers (ID_BASE + N): not card ids themselves, but they must move with them
BASES = {20240, 20280, 20300, 20420, 20450, 20465, 20470, 20520, 20530, 20650, 20680, 20726, 20740, 20860, 20900, 20950}
if FIX:
    BASES = {b + 13000 for b in BASES}


def sources(m):
    for p in SOURCES:
        if not p.exists() or p.name in SKIP_SOURCES:
            continue
        s = p.read_text(encoding="utf-8")
        n = [0]
        base_file = p.name in ("make_specs.py", "make_sp.py") and p.parent.parent.name in MOVE_SETS

        def sub(x):
            v = int(x.group(1))
            if v in m:
                n[0] += 1
                return str(m[v])
            if base_file and v in BASES:
                n[0] += 1
                return str(v - 2000 if FIX else v + SHIFT)
            return x.group(1)
        t = LITERAL.sub(sub, s)
        if t != s:
            rn.bump(f"source {p.relative_to(GAME)}", n[0])
            rn.keep(p)
            if not rn.DRY:
                p.write_text(t, encoding="utf-8")


def mods_data():
    for rel in ("updated_fighters/data/recipes.json", "fighters/data/characters.json", "ex_fighters/data/characters.json"):
        p = GAME / "mods" / rel
        new = rn.json_ids(json.loads(p.read_text(encoding="utf-8-sig")))
        rn.keep(p)
        if not rn.DRY:
            p.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ai(m):
    import struct
    for p in sorted((GAME / "mods").rglob("*.bla")):
        data = p.read_bytes()
        new = data
        for o, n in m.items():
            new = new.replace(b"\x13" + struct.pack("<q", o), b"\x13" + struct.pack("<q", n))
        if new != data:
            rn.keep(p)
            rn.bump("ai bytecode files")
            if not rn.DRY:
                p.write_bytes(new)
    for p in sorted((WORK / "tools" / "vgsim" / "ai_patches").rglob("*.lua")):
        text = p.read_text(encoding="utf-8")
        new = re.sub(r"\b(33[2-9]\d\d)\b" if FIX else r"\b(20[2-9]\d\d)\b", lambda x: str(m.get(int(x.group(1)), x.group(1))), text)
        if new != text:
            rn.keep(p)
            rn.bump("ai patch sources")
            if not rn.DRY:
                p.write_text(new, encoding="utf-8")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    m = id_map()
    rn.MAP = m
    rn.DRY = "--dry-run" in sys.argv
    rn.BACKUP = WORK / "output" / "backups" / f"renumber_author_230{'fix' if FIX else ''}_{time.strftime('%Y%m%d_%H%M%S')}"
    rn.LABEL_FROM = 10 ** 9      # no label moves this time
    if not FIX:   # fix targets 31241-31965 checked free with g_ids_free.py 31233-32000 (2026-11-24)
        check_free(m)
    rn.specs()
    sources(m)
    mods_data()
    rn.tables()
    rn.choice_owners()
    ai(m)
    if "--save" in sys.argv:
        rn.save()
    if not rn.DRY:
        if FIX:   # the shipped map stays old -> final: the first run's folder gets 20xxx -> 31xxx
            import glob
            first = Path(sorted(glob.glob(str(WORK / "output" / "backups" / "renumber_author_230_*" / "id_map.json")))[-1])
            old = {int(k): v for k, v in json.loads(first.read_text(encoding="utf-8")).items()}
            if all(v in m for v in old.values()):   # (a resumed fix: already rewritten)
                first.write_text(json.dumps({str(k): m[v] for k, v in sorted(old.items())}, indent=0), encoding="utf-8")
            (rn.BACKUP / "fix_map.json").write_text(json.dumps({str(k): v for k, v in sorted(m.items())}, indent=0), encoding="utf-8")
        else:
            (rn.BACKUP / "id_map.json").write_text(json.dumps({str(k): v for k, v in sorted(m.items())}, indent=0), encoding="utf-8")
    print(("DRY RUN " if rn.DRY else "") + json.dumps(rn.counts, indent=1))


if __name__ == "__main__":
    main()
