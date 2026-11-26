"""Give every mod loader preset the token rows its mods need (fight_token_card.tbb override).

A fight gives each deck the tokens of row 0 plus its nation's row of table/fight/fight_token_card.tbb.
The donor package's installer added its token cards there; the mod loader presets never got that table,
so these were missing:
  - row 3 (Brandt Gate): D-IB01/T01 Bomb marker, id 11010, x16, marker (customs mod)
  - row 5 (Stoicheia):   DZ-BT10/T01 Noblesserose "Rosarossa", id 10621, x2 (dzbt10 mod)
  - row 6 (Lyrical Monasterio): Plant for the Juicy-Fruity cards (DZ-BT10.1.2 "fruit gang can use tokens").
    The donor adds a reprint DZ-BT10/T02 (id 10622); here the game's own Plant D-BT05/T02 (id 2890) is
    used: same card and name (Plant filters compare names), and no new card for the presets.
The entries come from each mod's mod.json "tokens" list (since 2026-10-27) and are added only while that
mod is on (one of its cards is registered), so a preset with those mods off keeps the game's table.

For each preset (modloader/presets/*/cache) and the live modloader/cache: writes
overrides/table/fight/fight_token_card.tbb from the retail table, lists it in runtime.bin / runtime.json,
and updates preset_manifest.json (runtime_sha256, resources). Safe to rerun. The game must be closed.

python -I apply_token_rows.py [--dry-run]
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "deck_import"))
import decklog_import as dl  # noqa: E402

GAME = Path(__file__).resolve().parents[2]
LOADER = GAME / "modloader"
LOGICAL = "table/fight/fight_token_card.tbb"
FILE = "overrides/table/fight/fight_token_card.tbb"
ENTRIES = 10
ROW_SIZE = 4 + 16 * ENTRIES
def mod_tokens():
    """[(needed when, row, (card id, count, position 21 = token zone, kind 4 = marker / 0 = unit))] from
    every mod's mod.json "tokens" list; an entry is needed while its mod is on (a card of it is registered)."""
    out = []
    for manifest in sorted((GAME / "mods").glob("*/mod.json")):
        info = json.loads(manifest.read_text(encoding="utf-8-sig"))
        cards_json = manifest.parent / "data" / "cards.json"
        if not info.get("tokens") or not cards_json.exists():
            continue
        mod_ids = frozenset(c["card_id"] for c in json.loads(cards_json.read_text(encoding="utf-8-sig")))
        for t in info["tokens"]:
            out.append((lambda ids, codes, mod_ids=mod_ids: bool(mod_ids & ids), int(t["row"]),
                        (int(t["card_id"]), int(t["count"]), int(t.get("position", 21)), int(t.get("kind", 0)))))
    return out


TOKENS = mod_tokens()


def registry_cards(path: Path):
    b = path.read_bytes()
    if b[:4] != b"DCR1":
        raise SystemExit(f"{path}: not a card registry")
    _ver, count, stride, texts = struct.unpack_from("<4I", b, 4)
    ids, codes, cur = set(), set(), 52
    for _ in range(count):
        ids.add(struct.unpack_from("<I", b, cur)[0])
        codes.add(b[cur + 4:cur + 24].split(b"\0")[0].decode("ascii", "replace"))
        cur += stride
        for _ in range(texts):
            size = struct.unpack_from("<I", b, cur)[0]
            cur += 4 + (0 if size == 0xFFFFFFFF else size)
    return ids, codes


def token_table(retail: bytes, entries: list[tuple[int, tuple]]) -> bytes:
    data = bytearray(retail)
    if data[0x20:0x24] != b"TBL1" or struct.unpack_from("<I", data, 0x2C)[0] != ROW_SIZE:
        raise SystemExit("unexpected fight_token_card.tbb layout")
    rows = struct.unpack_from("<I", data, 0x28)[0] // ROW_SIZE
    # a nation the retail table has no row for (Buddyfight 19, 2026-11-14): append an empty row for it first
    # (fight_token_rows reads every row and keeps those of nation 0 and the deck's nation)
    have = {struct.unpack_from("<I", data, 0x30 + r * ROW_SIZE)[0] for r in range(rows)}
    for row_no in sorted({r for r, _ in entries} - have):
        sys.path.insert(0, str(Path(__file__).resolve().parent / "donor_modtool"))
        import tbb  # noqa: E402
        t = tbb.Tbb(bytes(data))
        t.sections[0].rows.append(struct.pack("<I", row_no) + bytes(ROW_SIZE - 4))
        data = bytearray(t.build())
        rows += 1
    for row_no, entry in entries:
        for r in range(rows):
            o = 0x30 + r * ROW_SIZE
            if struct.unpack_from("<I", data, o)[0] != row_no:
                continue
            slots = [struct.unpack_from("<4I", data, o + 4 + 16 * i) for i in range(ENTRIES)]
            if any(s[0] == entry[0] for s in slots):
                break
            free = next((i for i, s in enumerate(slots) if s[0] == 0), None)
            if free is None:
                raise SystemExit(f"token row {row_no} is full")
            struct.pack_into("<4I", data, o + 4 + 16 * free, *entry)
            break
        else:
            raise SystemExit(f"token row {row_no} not in the table")
    return bytes(data)


def read_runtime(path: Path):
    b = path.read_bytes()
    if b[:4] != b"DDM1" or struct.unpack_from("<I", b, 4)[0] != 2:
        raise SystemExit(f"{path}: not a runtime index")
    header = bytearray(b[:80])
    resources, cur = [], 80
    n = struct.unpack_from("<I", header, 8)[0]

    def take():
        nonlocal cur
        size = struct.unpack_from("<I", b, cur)[0]
        s = b[cur + 4:cur + 4 + size]
        cur += 4 + size
        return s
    for _ in range(n):
        resources.append((take(), take()))
    return header, resources, b[cur:]


def write_runtime(path: Path, header: bytearray, resources, rest: bytes):
    struct.pack_into("<I", header, 8, len(resources))
    out = bytes(header) + b"".join(struct.pack("<I", len(x)) + x for pair in resources for x in pair) + rest
    path.write_bytes(out)


def write_json(path: Path, data):
    """as the loader's files are written: 2-space indent, CRLF, no BOM, final newline"""
    text = json.dumps(data, indent=2, ensure_ascii=False) + chr(10)
    path.write_bytes(text.replace(chr(10), chr(13) + chr(10)).encode("utf-8"))


def apply(cache: Path, retail: bytes, dry: bool):
    ids, codes = registry_cards(cache / "runtime" / "card_registry.bin")
    entries = [(row, entry) for need, row, entry in TOKENS if need(ids, codes)]
    header, resources, rest = read_runtime(cache / "runtime.bin")
    listed = any(l.decode() == LOGICAL for l, _ in resources)
    if not entries:
        return "no token cards", None
    if dry:
        return f"would add {[(r, e[0]) for r, e in entries]}", None
    target = cache / FILE
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(token_table(retail, entries))
    if not listed:  # runtime.bin paths are relative to the game folder; resources stay sorted by path
        resources.append((LOGICAL.encode(), ("modloader/cache/" + FILE).encode()))
        resources.sort()
        write_runtime(cache / "runtime.bin", header, resources, rest)
    meta_path = cache / "runtime.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8-sig"))
    if meta.get("resources", {}).get(LOGICAL) != FILE:
        meta.setdefault("resources", {})[LOGICAL] = FILE
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    digest = hashlib.sha256((cache / "runtime.bin").read_bytes()).hexdigest()
    return f"rows {[(r, e[0]) for r, e in entries]}{'' if listed else ' (resource added)'}", (digest, len(resources))


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    if not args.dry_run and dl.game_running():
        raise SystemExit("Close the game first.")
    retail = dl.Archive(GAME).by_path(LOGICAL)
    manifest_path = LOADER / "preset_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    if not args.dry_run:
        backup = GAME / "Modding Stuff" / "output" / "backups" / f"before_token_rows_{time.strftime('%Y%m%d_%H%M%S')}"
        backup.mkdir(parents=True)
        shutil.copy2(manifest_path, backup / "preset_manifest.json")
        for cache in [LOADER / "cache"] + sorted((LOADER / "presets").glob("*/cache")):
            name = "live_cache" if cache.parent == LOADER else cache.parent.name
            (backup / name).mkdir()
            for f in ("runtime.bin", "runtime.json"):
                shutil.copy2(cache / f, backup / name / f)
        print("backup:", backup)
    for cache in sorted((LOADER / "presets").glob("*/cache")):
        name = cache.parent.name
        what, result = apply(cache, retail, args.dry_run)
        if result and name in manifest:
            manifest[name]["runtime_sha256"], manifest[name]["resources"] = result
        print(f"{name:55} {what}")
    what, _ = apply(LOADER / "cache", retail, args.dry_run)
    print(f"{'(live cache)':55} {what}")
    if not args.dry_run:
        write_json(manifest_path, manifest)


if __name__ == "__main__":
    main()
