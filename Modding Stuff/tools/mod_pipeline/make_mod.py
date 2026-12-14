"""Make a mod-loader card mod (mods/<id>/) from donor-style card specs.

    python -E make_mod.py --id dzbt12 --name "DZ-BT12 Chasm of Lost Souls" --set DZ-BT12 --priority 25 \
        --out DIR SPEC_OR_FOLDER... [--extra-assets DIR] [--no-art]

The donor's modtool builds every spec in memory against the game archive (read-only, donor_build.py);
from what it would have written this takes:
  compiled/card_rows.bin     the cards' 172-byte master rows, in spec order
  compiled/ability_rows.bin  their 7144-byte ability rows (modtool card_ability_rows), by card id
  data/cards.json            row fields + English texts (name, reading, flavor, illustrator, abilities)
  data/abilities.json        printed ability texts per card
  assets.lpkg / .0           every built texture (2NBF) of the cards, plus --extra-assets (pack art:
                             files named by their archive path under that folder)
  mod.json                   manifest with the compiled files' hashes
  shared_updates/            the shared choice table + labels with this mod's rows added (the build reads
                             the shared versions, so new label numbers follow the existing ones)
merge_shared.py applies shared_updates/ and the DLC copy rows; pack tiles, name parts and token rows are
not automated yet.
Proven on DZ-BT10 (2026-10-27): rows, ability rows and textures identical to mods/dzbt10.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import donor_build  # noqa: E402
import build_mod_lpkg as lpkgw  # noqa: E402
from donor_build import modtool  # noqa: E402
import abilities  # noqa: E402  (donor_modtool)
import tbb  # noqa: E402
from lpkg import lcd1_unpack, path_hash  # noqa: E402

GAME = HERE.parents[2]
SHARED = GAME / "Modding Stuff" / "source" / "mods" / "shared" / "resources"
# Shared files the build reads instead of the game's: the choice table and its labels (jp, en), so
# label numbers continue after every mod's labels and the result is the merged table (merge_shared.py).
SHARED_OVERLAY = ("table/fight/fight_ability_select.tbb", "table/fight/fight_ability_select.mbb",
                  "language/en/table/fight/fight_ability_select.mbb")
EXE_SHA = "e5a4d4bbecd8d403235b90e549beacaa0b1319f716b7398211070985bcf226e1"
TEXT_EN = 0x97545034


def spec_files(items) -> list[Path]:
    out = []
    for item in items:
        p = Path(item)
        out += sorted(p.glob("*.json")) if p.is_dir() else [p]
    return out


def readable(text: str | None) -> str:
    """Game text -> the mods' readable markup: U+E001 after a space is a word wrap (dropped), any other
    U+E001 a paragraph break (newline); icons back to {TAGS} (donor abilities.plain)."""
    text = text or ""
    text = "".join(("" if k > 0 and text[k - 1] == " " else "\n") if ch == "" else ch
                   for k, ch in enumerate(text))
    return abilities.plain(text)


def card_entry(row: bytes, spec: dict, base_id: int, en) -> dict:
    cid = struct.unpack_from("<I", row, 0)[0]
    u16, u32 = (lambda o: struct.unpack_from("<H", row, o)[0]), (lambda o: struct.unpack_from("<I", row, o)[0])
    if spec.get("abilities"):
        texts = [a.get("text") or "" for a in spec["abilities"]]
    else:                                         # copied from the base card: its game text
        texts = [readable(en.sections[4 + k].get(cid)) for k in range(8)]
        while texts and not texts[-1]:
            texts.pop()
    return {
        "card_id": cid,
        "card_number": spec["code"],
        "copies": int(spec.get("copies") or 0),
        "template_card_id": base_id,
        "rule_kind": u16(0x18), "series_id": u16(0x1A), "nation_id": u32(0x1C), "clan_id": u32(0x2C),
        "race_id": u32(0x30), "card_type_id": row[0x3C], "grade": row[0x3D], "persona_ride": bool(row[0x3F]),
        "rarity_id": row[0x40], "trigger_power": u32(0x44), "power": u32(0x48), "shield": u32(0x4C),
        "critical": u32(0x50), "card_flags_0x6c": u16(0x6C), "preserve_template_tags": True,
        "text": {"en": {
            "name": en.sections[0].get(cid) or spec["name"],
            "reading": en.sections[1].get(cid) or spec["name"],
            "flavor": (en.sections[2].get(cid) or "").replace("", "\n"),
            "illustrator": en.sections[3].get(cid) or "",
            "abilities": texts,
        }, **({"jp": {                              # for tools only (deck import matches JP deck lists by name);
            "name": spec["name_jp"],                # the registry the game reads carries the English texts
            "reading": spec.get("reading_jp") or spec["name_jp"],
            "flavor": spec.get("flavor_jp") or "",
        }} if spec.get("name_jp") else {})},
    }


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    path.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))


def write_assets(out: Path, files: list[tuple[int, int, str, bytes]]) -> int:
    """files: (h1, h2, path or '', payload) -> out/assets.lpkg + .0 (LCAC v130, uncompressed payloads)."""
    items = [lpkgw.InputFile(source=Path(p or f"{h1:08x}"), archive_path=p, full_hash=h1, stem_hash=h2,
                             original_size=len(data), stored=data, compressed=False)
             for h1, h2, p, data in files]
    items.sort(key=lambda i: (i.full_hash, i.stem_hash))
    parts = lpkgw.layout_parts(items, 0, 1)
    index = lpkgw.build_index(items, len(parts))
    for n, payload in enumerate(parts):
        lpkgw.atomic_write(out / f"assets.lpkg.{n}", payload)
    lpkgw.atomic_write(out / "assets.lpkg", lpkgw.lcd1(index, 6))
    # read back: every index row points at exactly its payload (lpkgw.verify re-reads source files)
    raw = lcd1_unpack((out / "assets.lpkg").read_bytes())
    with open(out / "assets.lpkg.0", "rb") as f:
        for n, item in enumerate(items):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            f.seek(off)
            if (h1, h2, part, size) != (item.full_hash, item.stem_hash, 0, len(item.stored)) or f.read(size) != item.stored:
                raise SystemExit(f"assets.lpkg row {n} does not read back")
    return len(items)


class AssetStream:
    """write_assets one file at a time, for packages too big for memory (mod ex_fighters, 2026-11-13: ~120 MB per fighter):
    each payload goes straight to assets.lpkg.0, the index (sorted by hash, as write_assets) is written by close(), which reads
    every row back against the SHA-1 taken when it was added. Same LCAC v130 single-part layout, alignment 1."""

    def __init__(self, out: Path):
        self.out = out
        self.tmp = out / ".assets.lpkg.0.stream.tmp"
        self.f = open(self.tmp, "wb")
        self.rows: dict[tuple[int, int], tuple[int, int, bytes]] = {}

    def add(self, h1: int, h2: int, data: bytes) -> None:
        if (h1, h2) in self.rows:
            raise SystemExit(f"asset {h1:08x}/{h2:08x} added twice")
        self.rows[(h1, h2)] = (self.f.tell(), len(data), hashlib.sha1(data).digest())
        self.f.write(data)

    def close(self) -> int:
        self.f.close()
        keys = sorted(self.rows)
        with open(self.tmp, "rb") as f:
            for k in keys:
                off, size, sha = self.rows[k]
                f.seek(off)
                if hashlib.sha1(f.read(size)).digest() != sha:
                    raise SystemExit(f"asset {k[0]:08x}/{k[1]:08x} does not read back")
        index = lpkgw.LCAC_HEADER.pack(b"LCAC", lpkgw.LCAC_VERSION, len(keys), 1) + b"".join(
            lpkgw.LCAC_RECORD.pack(h1, h2, 0, 0, self.rows[(h1, h2)][0], self.rows[(h1, h2)][1]) for h1, h2 in keys)
        (self.out / "assets.lpkg.0").unlink(missing_ok=True)
        self.tmp.replace(self.out / "assets.lpkg.0")
        lpkgw.atomic_write(self.out / "assets.lpkg", lpkgw.lcd1(index, 6))
        return len(keys)


def make_mod(args) -> None:
    specs = spec_files(args.specs)
    overlay = {p: (SHARED / p).read_bytes() for p in SHARED_OVERLAY if (SHARED / p).exists()}
    result = donor_build.build_specs(specs, GAME, args.scratch, art=not args.no_art,
                                     log=lambda s: None if args.quiet else print(s), overlay=overlay,
                                     helpers=spec_files(args.helper) if getattr(args, "helper", None) else ())
    arc, m = result.arc, modtool
    ids = [cid for _, _, cid in result.built]
    master = tbb.Tbb(arc.read(arc.by_path(m.MASTER_PATH))).sections[0].rows
    rows = {m.card_id_of(r): bytes(r) for r in master if m.card_id_of(r) in set(ids)}
    by_code = {m.card_code_of(r): m.card_id_of(r) for r in master}
    en = tbb.Tbb(arc.read(arc.by_h1(TEXT_EN)))
    out = args.out
    (out / "compiled").mkdir(parents=True, exist_ok=True)
    card_rows = b"".join(rows[i] for i in ids)
    codes = {i: s["code"] for _, s, i in result.built}
    ability_rows = b"".join(bytes(r) for i in sorted(ids)            # by card id
                            for r in m.card_ability_rows(arc, i, codes[i].split("/")[0]))
    (out / "compiled" / "card_rows.bin").write_bytes(card_rows)
    (out / "compiled" / "ability_rows.bin").write_bytes(ability_rows)
    cards = [card_entry(rows[i], s, by_code[s["base"]], en) for (_, s, i) in result.built]
    write_json(out / "data" / "cards.json", cards)
    write_json(out / "data" / "abilities.json",
               [{"card_id": c["card_id"], "card_number": c["card_number"], "printed_text": c["text"]["en"]["abilities"]}
                for c in cards])
    textures = []
    for e, stored in result.entries:
        data = lcd1_unpack(stored)
        if data[:4] == modtool.NBF_MAGIC:
            textures.append((e.h1, e.h2, "", data))
    if args.extra_assets:
        root = Path(args.extra_assets)
        for f in sorted(p for p in root.rglob("*") if p.is_file()):
            rel = f.relative_to(root).as_posix().lower()
            textures.append((*path_hash(rel), rel, f.read_bytes()))
    count = write_assets(out, textures)
    for p in SHARED_OVERLAY:                       # merged choice tables, applied by merge_shared.py
        data = arc.read(arc.by_path(p))
        if data != overlay.get(p):
            target = out / "shared_updates" / p
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    ability_count = len(ability_rows) // 7144
    manifest = {
        "schema": "dd2-set-mod/v1", "id": args.id, "name": args.name, "version": args.version,
        "enabled": True, "priority": args.priority, "overlay_mode": "additive", "target_exe_sha256": EXE_SHA,
        "content_counts": {"cards": len(cards), "abilities": ability_count, "packs": 0},
        "asset_root": "assets", "requires": ["shared"], "set_id": args.set,
        "card_id_range": [min(ids), max(ids)],
        "fragments": {"cards": "data/cards.json", "abilities": "data/abilities.json"},
        "precompiled_card_rows": {"file": "compiled/card_rows.bin", "row_size": 172,
                                  "sha256": hashlib.sha256(card_rows).hexdigest()},
        "precompiled_ability_rows": {"file": "compiled/ability_rows.bin", "row_size": 7144,
                                     "sha256": hashlib.sha256(ability_rows).hexdigest()},
    }
    write_json(out / "mod.json", manifest)
    print(f"{args.id}: {len(cards)} cards, {ability_count} ability rows, {count} asset files -> {out}")


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("specs", nargs="+")
    p.add_argument("--id", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--set", required=True)
    p.add_argument("--version", default="1.0.0")
    p.add_argument("--priority", type=int, required=True)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--scratch", type=Path, default=HERE.parents[1] / "output" / "work" / "mod_pipeline_scratch")
    p.add_argument("--extra-assets")
    p.add_argument("--helper", nargs="+", help="specs of other mods' cards these specs copy rows from (built, not output)")
    p.add_argument("--no-art", action="store_true")
    p.add_argument("--quiet", action="store_true")
    make_mod(p.parse_args())


if __name__ == "__main__":
    main()
