"""Donor DZ-BT12.2.7 (2026-11-23): the author's DZ-BT10 extras took ids 20001-20155 and his V series starts at 30001 (V-TD01) /
30101 (V-GM). Author first: OUR sets in his blocks move (user 2026-11-23: "every set in his blocks"):
  G-TD01..G-TD05 + G-BT01   20001-20232 -> +11000 = 31001-31232
  FC02 + its PR promos      30001-30100 -> +2000  = 32001-32100
  D-PR/1002 Dinofest        30401       -> 32401
Only ids that a spec of ours has in those ranges move (sets/collabs, sets/author_vintage = his, skipped). Our retired DZ-BT12 specs
(30101-30610, replaced by his set in 2026-11-14) are not moved.

Rewrites, in place (backups in output/backups/renumber_author_227_<time>), reusing renumber_fc02_dzbt12 / convert_dzbt12_ids:
  specs     every sets/*/cards spec: "id" and int values under keys ending in "value"
  sources   literal ids in the set sources, fighters, vgsim data/tests and engine pieces that name them (SOURCES below)
  mods data mods/updated_fighters recipes.json, mods/fighters + mods/ex_fighters characters.json
  tables    the ModLoader shared tables (dlc, pack_list, shop_buy, rate_*, deck_recipe_*) and fight_ability_select owners
  ai        Lua integer constants in mods/**/*.bla and tools/vgsim/ai_patches/**/*.lua
  --save    also the real save's collection, deck slots and the deck library (separate yes from the user)
Then: gen_legion_ids.py (the engine's sorted Legion id list), rebuild the moved sets, vgsim build-db. The game must be closed.

python -E -X utf8 renumber_author_227.py [--dry-run] [--save]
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

AUTHOR = Path(r"I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.2.7")
MOVE_SETS = ("g_td01_td03", "g_td04_blue_cavalry_of_the_divine_marine_spirits", "g_td05_fateful_star_messiah", "g_bt01", "fc02",
             "dzbt12")   # dzbt12: only D-PR/1002 Dinofest 30401 (the rest is retired, outside the ranges)


def shift(i):
    if 20001 <= i <= 20232:
        return i + 11000
    if 30001 <= i <= 30100 or i == 30401:
        return i + 2000
    return None


def id_map():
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
    """Targets must be unused by the retail game, his 2.2.7 package, every spec of ours and every mod of ours."""
    import tempfile
    import struct
    import modtool  # noqa: E402
    modtool.set_home(tempfile.mkdtemp(prefix="renumber227_"), str(GAME))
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
    print(f"{len(m)} ids -> {min(m.values())}-{max(m.values())}: targets free (retail, his 2.2.7, our specs and mods); "
          f"{len(his)} of the old ids are his now")


# text files that name the moved ids (rg 2026-11-23); run outputs (tools/vgsim/runs, tools/re listings) are not rewritten
SOURCES = [*(WORK / "sets").glob("*/_data/*.py"), *(WORK / "sets").glob("*/_data/*.json"),
           *(WORK / "sets" / "fighters").glob("*/fighter.json"), *(WORK / "sets" / "fighters").glob("_*/*.json"),
           WORK / "tools" / "vgsim" / "data" / "super_decks.json", *(WORK / "tools" / "vgsim" / "tests").glob("*.py"),
           *(WORK / "tools" / "mod_pipeline").glob("*.py"), *(WORK / "tools" / "addon").glob("*.py"),
           WORK / "output" / "engines" / "engine_g_test" / "bt17.c",
           GAME / "mods" / "shared" / "native" / "donor_bt10_111" / "bt17.c"]
SKIP_SOURCES = {"renumber_author_227.py", "renumber_fc02_dzbt12.py", "convert_dzbt12_ids.py", "adopt_donor_bt12_0_0_build.py",
                "match_donor_numbers.py", "dingdongdb.json"}
LITERAL = re.compile(r"(?<![\d.x#])(20[0-2]\d\d|30[0-4]\d\d)(?![\d])")


# id bases in the moved sets' spec makers (ID_BASE + N): not card ids themselves, but they must move with them
BASES = {20000, 20020, 20040, 20060, 20080, 20100, 20220, 30000, 30040}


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
                return str(v + (11000 if v < 30000 else 2000))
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
        new = re.sub(r"\b(20[0-2]\d\d|30[0-4]\d\d)\b", lambda x: str(m.get(int(x.group(1)), x.group(1))), text)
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
    rn.BACKUP = WORK / "output" / "backups" / f"renumber_author_227_{time.strftime('%Y%m%d_%H%M%S')}"
    rn.LABEL_FROM = 10 ** 9      # no label moves this time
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
        (rn.BACKUP / "id_map.json").write_text(json.dumps({str(k): v for k, v in sorted(m.items())}, indent=0), encoding="utf-8")
    print(("DRY RUN " if rn.DRY else "") + json.dumps(rn.counts, indent=1))


if __name__ == "__main__":
    main()
