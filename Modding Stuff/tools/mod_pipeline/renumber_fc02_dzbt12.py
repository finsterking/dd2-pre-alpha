"""Donor DZ-LBT02.3.0 (2026-11-13): their collab cards took ids 18001-18141, so OUR FC02 (18001-18100) and DZ-BT12 (18101-18610)
move by +12000 (30001-30100 / 30101-30610). Donor numbers are the standard. (A first run used +1000: 19xxx are the retail
game's own EB / promo ids (19000-19413, EB02/011 = 19108); it was undone from its backup. check_free() now refuses any target
that the retail game, the author's package or another mod of ours uses.)
Also DZ-BT12 choice labels 3100+ -> +200 (theirs pin 3000-3119).

Rewrites, in place (backups in output/backups/renumber_fc02_dzbt12_<time>):
  specs     every sets/*/cards spec: "id" and every int value under a key ending in "value" (filter values: Halcion 18018 rows
            in bt12-bt15, named-card filters) that is an old id; DZ-BT12 label_ids >= 3100
  sources   literal ids in sets/fc02/_data, sets/dzbt12/_data and a few tools (HALCION_ID, GRAND_ARMS, ...), the engine's
            dzbt12 G-zone entry {141, 0x10, 18101, 1}
  mods data mods/updated_fighters/data/recipes.json, mods/fighters/data/characters.json, and the card-id columns of the
            shared tables: dlc.tbb sec 0, pack_list.tbb, every rate_*.tbb, shop_buy.tbb sec 7, deck_recipe_*.tbb
            (headers u16 3 and 9-12, lists u16 0)
  save      collection, deck slots and the deck library (match_donor_numbers.convert_save, with its own backup)
Then rebuild fc02 / dzbt12 / bt12 / bt13 / bt15 (+ the engine) and quick_install. The game must be closed.

python -E -X utf8 renumber_fc02_dzbt12.py [--dry-run]
"""
import json
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import tbb  # noqa: E402

SHIFT, LO, HI = 12000, 18001, 18610
LABEL_FROM, LABEL_SHIFT = 3100, 200
MAP = {i: i + SHIFT for i in range(LO, HI + 1)}
DRY = "--dry-run" in sys.argv
BACKUP = WORK / "output" / "backups" / f"renumber_fc02_dzbt12_{time.strftime('%Y%m%d_%H%M%S')}"
SOURCES = [*(WORK / "sets" / "fc02" / "_data").glob("*.py"), *(WORK / "sets" / "dzbt12" / "_data").glob("*.py"),
           WORK / "tools" / "mod_pipeline" / "halcion_rows.py", WORK / "tools" / "vgsim" / "tests" / "test_fc02_new.py",
           WORK / "tools" / "vgsim" / "train_tristen.py", WORK / "tools" / "mod_pipeline" / "check_refs_all.py",
           WORK / "tools" / "switch_port" / "stock_check.py"]
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111" / "vgdd2_engine.c"
LITERAL = re.compile(r"(?<![\d.x])(18[0-6]\d\d)(?![\d])")
counts = {}


def keep(path):
    dst = BACKUP / path.relative_to(GAME)
    if not DRY and not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)


def bump(key, n=1):
    counts[key] = counts.get(key, 0) + n


def walk(obj, dzbt12):
    """Old ids under keys ending in "value" -> new; DZ-BT12 label_ids moved."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if isinstance(v, int) and not isinstance(v, bool) and v in MAP and (k.endswith("value") or k == "id"):
                obj[k] = MAP[v]
                bump("spec values")
            elif k == "label_ids" and dzbt12 and isinstance(v, list):
                obj[k] = [i + LABEL_SHIFT if i >= LABEL_FROM else i for i in v]
                bump("dzbt12 label lists")
            else:
                walk(v, dzbt12)
    elif isinstance(obj, list):
        for v in obj:
            walk(v, dzbt12)


SKIP_SETS = {"collabs", "author_vintage"}       # the author's specs: collab ids 18001-18141 are THEIRS and stay


def check_free():
    """Every new id must be unused by the retail game, the author's 3.0 package and our other mods."""
    import tempfile
    import modtool  # noqa: E402
    modtool.set_home(tempfile.mkdtemp(prefix="renumber_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    used = {struct.unpack_from("<I", bytes(r), 0)[0] for r in modtool.master_rows(arc)}
    pkg = json.loads((WORK / "references" / "donor_dzlbt02_3_0" / "data" / "package.json").read_text(encoding="utf-8"))
    used |= {c["id"] for c in pkg["cards"]}
    for cj in (GAME / "mods").glob("*/data/cards.json"):
        if cj.parent.parent.name not in ("vintage_fc02", "dzbt12"):
            used |= {c["card_id"] for c in json.loads(cj.read_text(encoding="utf-8-sig"))}
    bad = sorted(set(MAP.values()) & used)
    if bad:
        sys.exit(f"target ids already used: {bad[:10]} ... ({len(bad)})")
    print(f"target {min(MAP.values())}-{max(MAP.values())}: free in the retail game, the author's package and our mods")


def specs():
    for p in sorted((WORK / "sets").glob("*/cards/**/*.json")):
        if p.relative_to(WORK / "sets").parts[0] in SKIP_SETS:
            continue
        raw = p.read_text(encoding="utf-8")
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        before = json.dumps(d, sort_keys=True)
        walk(d, p.parts[-3] == "dzbt12" or "dzbt12" in p.parts)
        if json.dumps(d, sort_keys=True) != before:
            bump("spec files")
            keep(p)
            if not DRY:
                p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def sources():
    for p in SOURCES:
        if not p.exists():
            continue
        s = p.read_text(encoding="utf-8")
        n = [0]

        def sub(m):
            v = int(m.group(1))
            if v in MAP:
                n[0] += 1
                return str(MAP[v])
            return m.group(1)
        t = LITERAL.sub(sub, s)
        if t != s:
            bump(f"source {p.name}", n[0])
            keep(p)
            if not DRY:
                p.write_text(t, encoding="utf-8")
    s = ENGINE.read_bytes().decode("utf-8")
    old = "{141, 0x10, 18101, 1},      /* ModLoader dzbt12 (2026-10-28)"
    assert s.count(old) == 1, "engine dzbt12 G-zone entry"
    keep(ENGINE)
    if not DRY:
        ENGINE.write_bytes(s.replace(old, "{141, 0x10, 30101, 1},      /* ModLoader dzbt12 (2026-10-28; id +12000 since 10.6.145)").encode("utf-8"))
    bump("engine entry")


def json_ids(obj):
    if isinstance(obj, dict):
        return {k: json_ids(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [json_ids(v) for v in obj]
    if isinstance(obj, int) and not isinstance(obj, bool) and obj in MAP:
        bump("mods json ids")
        return MAP[obj]
    return obj


def mods_data():
    for rel in ("updated_fighters/data/recipes.json", "fighters/data/characters.json"):
        p = GAME / "mods" / rel
        raw = p.read_text(encoding="utf-8-sig")
        new = json_ids(json.loads(raw))
        keep(p)
        if not DRY:
            p.write_text(json.dumps(new, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def remap_rows(sec, cols, fmt):
    size = struct.calcsize(fmt)
    out = []
    for r in sec.rows:
        r = bytearray(r)
        for c in cols:
            v = struct.unpack_from(fmt, r, c * size)[0]
            if v in MAP:
                struct.pack_into(fmt, r, c * size, MAP[v])
                bump("table cells")
        out.append(bytes(r))
    sec.rows = out


def tables():
    res = GAME / "mods" / "shared" / "resources"
    jobs = [(res / "table/common/dlc/dlc.tbb", lambda t: remap_rows(t.sections[0], [1], "<I")),
            (res / "table/shop/pack/pack_list.tbb", lambda t: [remap_rows(s, [0], "<I") for s in t.sections]),
            (res / "table/shop/shop_buy.tbb", lambda t: remap_rows(t.sections[7], [0], "<I"))]
    jobs += [(p, lambda t: [remap_rows(s, [0], "<I") for s in t.sections]) for p in res.glob("table/shop/pack/rate/*/rate_*.tbb")]
    for p in res.glob("table/common/deck_recipe/deck_recipe_*.tbb"):
        def recipe(t):
            remap_rows(t.sections[0], [3, 9, 10, 11, 12], "<H")
            for s in t.sections[1:]:
                remap_rows(s, [0], "<H")
        jobs.append((p, recipe))
    for p, fn in jobs:
        t = tbb.Tbb(p.read_bytes())
        before = counts.get("table cells", 0)
        fn(t)
        if counts.get("table cells", 0) != before:
            keep(p)
            if not DRY:
                p.write_bytes(t.build())
            print(f"  {p.relative_to(res)}: {counts['table cells'] - before} cells")


def choice_owners():
    """table/fight/fight_ability_select.tbb rows own their labels by card id (u32 +0; labels 4 x u16 at +20): rows of our old
    ids move with the cards, else make_mod refuses the card's own labels ("belongs to the game or another card"). Rows of the
    author's collab cards (same numbers, labels pinned in sets/collabs specs) stay."""
    path = GAME / "mods" / "shared" / "resources" / "table" / "fight" / "fight_ability_select.tbb"
    coll = {}
    for f in (WORK / "sets" / "collabs" / "cards").glob("*.json"):
        d = json.loads(f.read_text(encoding="utf-8"))
        coll[d["id"]] = {i for ch in d.get("choices") or [] for i in ch.get("label_ids") or []}
    t = tbb.Tbb(path.read_bytes())
    rows = []
    for r in t.sections[0].rows:
        r = bytearray(r)
        cid = struct.unpack_from("<I", r, 0)[0]
        labels = {i for i in struct.unpack_from("<4H", r, 20) if i}
        if cid in MAP and not (cid in coll and labels <= coll[cid]):
            assert cid not in coll, f"choice row of card {cid}: ours or the collab's? labels {sorted(labels)}"
            struct.pack_into("<I", r, 0, MAP[cid])
            bump("choice rows")
        rows.append(bytes(r))
    t.sections[0].rows = rows
    keep(path)
    if not DRY:
        path.write_bytes(t.build())


def save():
    import match_donor_numbers as m  # noqa: E402
    m.BACKUP = BACKUP
    BACKUP.mkdir(parents=True, exist_ok=True)
    if not DRY:
        m.convert_save(MAP)


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    if "--choice-owners-only" in sys.argv:          # 2026-11-13: the first full run missed this table
        choice_owners()
        print(json.dumps(counts))
        return
    check_free()
    specs()
    sources()
    mods_data()
    tables()
    choice_owners()
    save()
    print(("DRY RUN " if DRY else "") + json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
