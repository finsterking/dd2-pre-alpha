"""Make this project's numbers match donor package DZ-BT11.0.0, with our own additions around them (user, 2026-10-31: "move our dz-bt12 down we want to match theres").

  dzbt11    the package's ids 11501-11883 and choice labels, unchanged
  dzbt12    ids +7000 (18101-18610), choice labels +1000 (2100-2223)
  tiles     59 BT11, 60 DZ-BT11 (as the package), then ours: 61 DZ-BT12, 62 BT12, 63 CUSTOM (filter only, so after every sold pack)
  save      slot 0's collection and decks, and library.bin, converted last, after everything else worked; both backed up

Stops at the first failure. The game must be closed. Old replays (.vgr) keep the old numbers, so ones with these two sets will not play back correctly.

python -E -X utf8 match_donor_numbers.py
"""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
SETS = WORK / "sets"
SHARED = GAME / "mods" / "shared" / "resources"
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
BACKUP = WORK / "output" / "backups" / f"before_match_donor_{time.strftime('%Y%m%d_%H%M%S')}"
PY = [sys.executable, "-E", "-X", "utf8"]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool"), str(SETS / "dzbt11" / "_data")]
import build_mods as bm  # noqa: E402
import make_mod  # noqa: E402
import modtool  # noqa: E402
import savedata  # noqa: E402
import tbb  # noqa: E402

OFFSET_12, OFFSET_11, LABEL_12 = 7000, -5300, 1000
TILES = {59: 63, 60: 61, 61: 59, 62: 62, 63: 60}     # CUSTOM, DZ-BT12, BT11, BT12, DZ-BT11
CODES = {59: "CUSTOM", 60: "DZ-BT12", 61: "BT11", 62: "BT12", 63: "DZ-BT11"}
REC, SLOTS, SAVE_OFF = 0x258, 100, 0x4010
CARD_AREAS = ((0x000, 60), (0x0F0, 10), (0x15C, 30), (0x1E8, 1))
FLAG = 0x80000000


def run(*cmd, cwd=HERE):
    subprocess.run([*PY, *map(str, cmd)], cwd=cwd, check=True)


def ids_of(mod):
    return {c["card_id"] for c in json.loads((GAME / "mods" / mod / "data" / "cards.json").read_text(encoding="utf-8-sig"))}


def backup():
    BACKUP.mkdir(parents=True)
    shutil.copytree(SETS / "dzbt12" / "cards", BACKUP / "dzbt12_cards", ignore=lambda d, names: [n for n in names if not n.endswith(".json") and "." in n])
    for rel in (modtool.SUPPLY_TBB, modtool.PACK_LIST, modtool.SHOP_BUY, modtool.SUPPLY_MBB["jp"], modtool.SUPPLY_MBB["en"], "table/common/dlc/dlc.tbb",
                modtool.rate_path("DZ-BT11"), modtool.rate_path("DZ-BT12")):
        dst = BACKUP / "shared" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SHARED / rel, dst)
    for f in ("vgdd2_engine.c",):
        shutil.copyfile(ENGINE / f, BACKUP / f)
    for mod in ("dzbt12", "dzbt11"):
        shutil.copyfile(GAME / "mods" / mod / "mod.json", BACKUP / f"{mod}.mod.json")
        shutil.copyfile(GAME / "mods" / mod / "data" / "cards.json", BACKUP / f"{mod}.cards.json")
    print("backup:", BACKUP)


def reorder_tiles(map12):
    # supply_list: new index in each row, rows in index order
    p = SHARED / modtool.SUPPLY_TBB
    t = tbb.Tbb(p.read_bytes())
    rows = []
    for r in t.sections[0].rows:
        r = bytearray(r)
        old = struct.unpack_from("<H", r, 32)[0]
        if old in TILES:
            if bytes(r[:32]).split(b"\0")[0].decode() != CODES[old]:
                raise SystemExit(f"tile {old} is not {CODES[old]}")
            struct.pack_into("<H", r, 32, TILES[old])
        rows.append(bytes(r))
    t.sections[0].rows = sorted(rows, key=lambda r: struct.unpack_from("<H", r, 32)[0])
    p.write_bytes(t.build())
    # pack_list: sections by index; DZ-BT12's ids move (DZ-BT11's rows are rebuilt by add_pack afterwards)
    p = SHARED / modtool.PACK_LIST
    t = tbb.Tbb(p.read_bytes())
    old = {k: t.sections[k] for k in TILES}
    for k, new in TILES.items():
        t.sections[new] = old[k]
    t.sections[61].rows = [struct.pack("<I", map12[struct.unpack("<I", r)[0]]) for r in t.sections[61].rows]
    p.write_bytes(t.build())
    # names and descriptions
    for rel in (modtool.SUPPLY_MBB["jp"], modtool.SUPPLY_MBB["en"]):
        p = SHARED / rel
        t = tbb.Tbb(p.read_bytes())
        for sec in t.sections[:2]:
            values = {k: sec.get(k) for k in TILES}
            for k, new in TILES.items():
                sec.set(new, values[k] or "")
        p.write_bytes(t.build())
    # shop_buy section 7: three featured cards per index
    p = SHARED / modtool.SHOP_BUY
    t = tbb.Tbb(p.read_bytes())
    sec = t.sections[7].rows
    while len(sec) < 3 * 64:
        sec.append(struct.pack("<I", 0))
    old = {k: sec[3 * k:3 * k + 3] for k in TILES}
    for k, new in TILES.items():
        sec[3 * new:3 * new + 3] = old[k]
    sec[3 * 61:3 * 61 + 3] = [struct.pack("<I", map12.get(struct.unpack("<I", r)[0], struct.unpack("<I", r)[0])) for r in sec[3 * 61:3 * 61 + 3]]
    p.write_bytes(t.build())
    # DZ-BT12's rates: same weights, new ids
    p = SHARED / modtool.rate_path("DZ-BT12")
    t = tbb.Tbb(p.read_bytes())
    for s in t.sections[:2]:
        s.rows = sorted((struct.pack("<III", map12[a], b, c) for a, b, c in (struct.unpack("<III", r) for r in s.rows)), key=lambda r: struct.unpack_from("<I", r)[0])
    p.write_bytes(t.build())


def clean_dlc(old_ids):
    p = SHARED / "table" / "common" / "dlc" / "dlc.tbb"
    t = tbb.Tbb(p.read_bytes())
    before = len(t.sections[0].rows)
    t.sections[0].rows = [r for r in t.sections[0].rows if struct.unpack("<III", r)[1] not in old_ids]
    p.write_bytes(t.build())
    print("dlc rows", before, "->", len(t.sections[0].rows))


def recipes_clean(map_all):
    for name in ("deck_recipe_standard.tbb", "deck_recipe_vintage.tbb"):
        p = next(SHARED.rglob(name), None)
        if p and any(struct.unpack_from("<H", r)[0] in map_all for s in tbb.Tbb(p.read_bytes()).sections[1:] for r in s.rows):
            raise SystemExit(f"{name} holds cards being renumbered: not handled")


def specs_12(map12):
    def walk(v, key=""):
        if isinstance(v, dict):
            return {k: walk(x, k) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x, key) for x in v]
        if key == "label_ids":
            return v + LABEL_12 if isinstance(v, int) else v
        if isinstance(v, int) and not isinstance(v, bool) and v in map12 and not re.search(r"amount|power|shield|count|stats", key, re.I):
            return map12[v]
        return v
    n = 0
    for p in (SETS / "dzbt12" / "cards").rglob("*.json"):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code"):
            p.write_text(json.dumps(walk(d), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            n += 1
    # the generators, so a re-run makes the same numbers (their choice labels are not shifted: printed by this note)
    extra = set(map12) | {11100, 11500}
    for p in (SETS / "dzbt12" / "_data").glob("*.py"):
        text = p.read_bytes().decode("utf-8")
        new = re.sub(r"(?<![0-9x.])(11[1-6][0-9]{2})(?![0-9])", lambda m: str(int(m[1]) + OFFSET_12) if int(m[1]) in extra else m[1], text)
        if new != text:
            p.write_bytes(new.encode("utf-8"))
    print(n, "DZ-BT12 specs moved; generators' ids moved, their choice labels NOT (add", LABEL_12, "if make_specs/apply_abilities is ever rerun)")


def engine():
    src = bm.PACKAGE / "source" / "engine"
    for f in src.glob("dzbt11_e*.c"):
        shutil.copyfile(f, ENGINE / f.name)
    c = ENGINE / "vgdd2_engine.c"
    raw = c.read_bytes().decode("utf-8")
    crlf = "\r\n" in raw
    text = raw.replace("\r\n", "\n")
    a = text.index('    {60, "DZ-BT12", 300, 4},')
    b = text.index('    {63, "DZ-BT11", 300, 4},')
    b = text.index("\n", b) + 1
    text = text[:a] + ('    {59, "BT11", 200, 9},       /* as donor DZ-BT11.0.0 (mod vintage_bt11): vintage tab 9 like BT10 */\n'
                       '    {60, "DZ-BT11", 300, 4},    /* as donor DZ-BT11.0.0 (mod dzbt11): DZ-BT tab */\n'
                       '    {61, "DZ-BT12", 300, 4},    /* ours, mod dzbt12: only listed while its tile is in supply_list (supply_has) */\n'
                       '    {62, "BT12", 200, 9},       /* ours, mod vintage_bt12; 63 = CUSTOM, a filter tile only */\n') + text[b:]
    text = text.replace('(supply row 59 = CUSTOM, a filter tile only) */', '*/')
    for old, new in (("{141, 0x10, 11101, 1},", "{141, 0x10, 18101, 1},"), ('#define ENGINE_VERSION "10.6.36"', '#define ENGINE_VERSION "10.6.37"')):
        if text.count(old) != 1:
            raise SystemExit("engine: " + old)
        text = text.replace(old, new)
    c.write_bytes((text.replace("\n", "\r\n") if crlf else text).encode("utf-8"))
    out = Path(tempfile.mkdtemp(prefix="eng37_"))
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "build_engines.ps1"), "-OutputDirectory", str(out)], check=True)
    run(HERE / "install_engines.py", out, "engine v10.6.37: donor numbers for DZ-BT11, shop rows as donor, DZ-BT12 moved")


def assets_of(folder):
    raw = make_mod.lcd1_unpack((folder / "assets.lpkg").read_bytes())
    out = {}
    with open(folder / "assets.lpkg.0", "rb") as f:
        for n in range((len(raw) - 16) // 32):
            h1, h2, _, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            f.seek(off)
            out[(h1, h2)] = f.read(size)
    return out


def build_12(map12):
    target = GAME / "mods" / "dzbt12"
    old = json.loads((target / "mod.json").read_text(encoding="utf-8-sig"))
    codes = {c["card_number"] for c in json.loads((target / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    files = []
    for p in sorted((SETS / "dzbt12" / "cards").rglob("*.json")):
        d = json.load(open(p, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code") in codes:
            files.append(str(p))
    if len(files) != len(codes):
        raise SystemExit(f"dzbt12: {len(files)} specs for {len(codes)} cards")
    keep = assets_of(target)
    out, info, _ = bm.build("dzbt12", old["name"], "DZ-BT12", old["priority"], "1.1.0", files)
    for key in ("name_parts", "decklog_aliases", "notes"):
        if key in old:
            info[key] = old[key]
    info["tokens"] = [{**t, "card_id": map12.get(t["card_id"], t["card_id"])} for t in old.get("tokens", [])]
    (out / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    have = assets_of(out)
    extra = {k: v for k, v in keep.items() if k not in have}
    make_mod.write_assets(out, [(a, b, "", v) for (a, b), v in {**have, **extra}.items()])
    bm.install(out, "dzbt12")
    print("dzbt12 built,", len(extra), "old assets kept")


def fnv(data):
    h = 2166136261
    for byte in data:
        h = ((h ^ byte) * 16777619) & 0xFFFFFFFF
    return h


def convert_record(buf, at, map_all):
    n = 0
    for off, count in CARD_AREAS:
        for k in range(count):
            o = at + off + 4 * k
            v = struct.unpack_from("<I", buf, o)[0]
            new = map_all.get(v & ~FLAG)
            if new is not None:
                struct.pack_into("<I", buf, o, new | (v & FLAG))
                n += 1
    return n


def convert_save(map_all):
    paths = savedata.save_paths(0)
    lib = Path(savedata.SAVE_DIR).parent / "DeckLibrary" / "library.bin"
    keep = BACKUP / "save"
    keep.mkdir()
    for p in [*paths, lib]:
        shutil.copy2(p, keep / os.path.basename(p))
    save = savedata.SaveFile(paths[0])
    recs = 0
    for off, cid, *_ in save.collection():
        if cid in map_all:
            struct.pack_into("<I", save.body, off, map_all[cid])
            recs += 1
    decks = sum(convert_record(save.body, SAVE_OFF + REC * s, map_all) for s in range(SLOTS))
    data = save.to_bytes()
    for p in paths:
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
    b = bytearray(lib.read_bytes())
    if b[:4] != b"VGDL" or struct.unpack_from("<I", b, 16)[0] != REC:
        raise SystemExit("library.bin: unexpected header")
    count = struct.unpack_from("<I", b, 8)[0]
    if fnv(bytes(b[:-4])) != struct.unpack_from("<I", b, len(b) - 4)[0]:
        raise SystemExit("library.bin: checksum does not match before the change")
    head = 4 * 9 + 4 * SLOTS
    cards = sum(convert_record(b, head + (4 + REC) * k + 4, map_all) for k in range(count))
    region = bytes(save.body[SAVE_OFF:SAVE_OFF + REC * SLOTS + 12])
    struct.pack_into("<I", b, 20, fnv(region))
    struct.pack_into("<I", b, len(b) - 4, fnv(bytes(b[:-4])))
    tmp = str(lib) + ".tmp"
    with open(tmp, "wb") as f:
        f.write(b)
    os.replace(tmp, lib)
    print(f"save: {recs} collection records, {decks} deck cards; library: {count} decks, {cards} cards; backup {keep}")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    old12, old11 = ids_of("dzbt12"), ids_of("dzbt11")
    if min(old11) < 16000 or min(old12) > 12000:
        sys.exit("already converted?")
    map12 = {i: i + OFFSET_12 for i in old12}
    spec12 = {json.load(open(p, encoding="utf-8")).get("id") for p in (SETS / "dzbt12" / "cards").rglob("*.json")} - {None}
    map12_all = {i: i + OFFSET_12 for i in old12 | spec12}
    map_all = {**map12, **{i: i + OFFSET_11 for i in old11}}
    used = {struct.unpack_from("<I", bytes(r), 0)[0] for r in modtool.master_rows(modtool_archive())}
    if used & {i + OFFSET_12 for i in map12_all}:
        sys.exit("target ids of DZ-BT12 are used by the game")
    recipes_clean(map_all)
    backup()
    clean_dlc(old12 | old11)
    reorder_tiles(map12)
    specs_12(map12_all)
    engine()
    text = (HERE / "adopt_donor_dzbt11.py").read_text(encoding="utf-8")
    text = text.replace("ID_OFFSET = 5300", "ID_OFFSET = 0").replace("LABELS = {1200: 1500, 1201: 1501, 1202: 1502, 1203: 1503}", "LABELS = {}")
    (HERE / "adopt_donor_dzbt11.py").write_text(text, encoding="utf-8")
    run(HERE / "adopt_donor_dzbt11.py", "specs")
    build_12(map12)
    bm.dzbt11()
    run(HERE / "make_shared_assets.py")
    run(HERE / "quick_install.py", "--changed", "dzbt11", "dzbt12", "shared")
    convert_save(map_all)
    run(HERE / "grant_free_cards.py", "--dry-run")
    print("ALL DONE")


def modtool_archive():
    modtool.set_home(tempfile.mkdtemp(prefix="match_"), str(GAME))
    return modtool.Archive(modtool.APP_DIR)


if __name__ == "__main__":
    main()
