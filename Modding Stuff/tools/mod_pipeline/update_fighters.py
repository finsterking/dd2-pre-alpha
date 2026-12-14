"""Rebuild mods/fighters from a donor package's fighter export (data/chars/chars.json + chars.bin): asset package, the tables
in resources/ (fanchars.table_updates on the unmodded game, as the donor's installer does), data/characters.json,
mod.json, and the engine's list of fighters past the built-in 47-54 (vgdd2_fanchars.txt next to the project's exe).
Writes only into this project. The game must be closed for a real run. Rebuild presets afterwards.

python -E update_fighters.py PACKAGE_DIR [--check]     --check: compare with the installed mod, write nothing
"""
from __future__ import annotations

import argparse
import hashlib
import json
import mmap
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import make_mod  # noqa: E402
import modtool  # noqa: E402
import fanchars  # noqa: E402
import lpkg  # noqa: E402

MOD = GAME / "Modding Stuff" / "source" / "mods" / "fighters"
RESOURCE_TABLES = [fanchars.SND, fanchars.FIGHT_VOICE, fanchars.FIGHTERS_NOTE, fanchars.ACHIEVEMENT, fanchars.CHARA_COLOR,
                   *fanchars.COMMON_MBB.values()]


def tables(arc, specs, lips) -> dict[str, bytes]:
    lines: list[str] = []
    out = {}
    built = {e.h1: p for e, p in fanchars.table_updates(arc, arc, specs, lips, lines)}
    extra = sorted(set(built) - {arc.by_path(p).h1 for p in RESOURCE_TABLES})
    for path in RESOURCE_TABLES:
        data = built.get(arc.by_path(path).h1)
        if data is None:
            data = arc.read(arc.by_path(path))
        elif not isinstance(data, (bytes, bytearray)):
            data = bytes(data)
        out[path] = lpkg.lcd1_unpack(bytes(data)) if bytes(data[:4]) == b"LCD1" else bytes(data)
    if any(arc.read(arc.by_h1(h)) != lpkg.lcd1_unpack(bytes(built[h])) for h in extra):
        raise SystemExit("the fighters would change a table the mod does not override")
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("package", type=Path)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    index_path = args.package / "data" / "chars" / "chars.json"
    index = fanchars.load_export(str(index_path))
    specs = index["specs"]
    modtool.set_home(tempfile.mkdtemp(prefix="fighters_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)

    with open(index_path.parent / "chars.bin", "rb") as f:
        blob = memoryview(mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ))
    lips = {}
    for n, (at, size) in index["lips"].items():
        rows = bytes(blob[at:at + size])
        lips[int(n)] = [rows[i:i + 80] for i in range(0, size, 80)]

    old_specs = json.loads((MOD / "data" / "characters.json").read_text(encoding="utf-8-sig"))["specs"]
    old_ids = {s["id"] for s in old_specs}
    same = tables(arc, [s for s in specs if s["id"] in old_ids], lips)
    for path, data in same.items():
        cur = (MOD / "resources" / path).read_bytes()
        print(f"{'same' if cur == data else 'DIFFERENT':9} {path} ({len(cur)} / {len(data)} bytes)")
    print("new fighters:", [(s["id"], s["name"]["en"]) for s in specs if s["id"] not in old_ids])

    files, bad = [], 0
    for path, at, size, digest, *src in index["files"]:
        if at < 0:
            data = arc.read(arc.by_path(src[0]))
        else:
            data = bytes(blob[at:at + size])
        if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
            bad += 1
            print("BAD", path)
            continue
        rel = path.lower()
        files.append((*make_mod.path_hash(rel), rel, data))
    print(f"{len(files)} files, {sum(len(f[3]) for f in files) / 1e6:.0f} MB, {bad} bad")
    if bad:
        raise SystemExit("package files do not verify")
    if args.check:
        return
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    new_tables = tables(arc, specs, lips)
    for path, data in new_tables.items():
        (MOD / "resources" / path).write_bytes(data)
    print("assets:", make_mod.write_assets(MOD, files))
    cur = json.loads((MOD / "data" / "characters.json").read_text(encoding="utf-8-sig"))
    cur["specs"] = specs
    (MOD / "data" / "characters.json").write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    info = json.loads((MOD / "mod.json").read_text(encoding="utf-8-sig"))
    info["version"] = "1.2.0"
    info["content_counts"]["fighters"] = len(specs)
    (MOD / "mod.json").write_bytes((json.dumps(info, indent=2, ensure_ascii=False) + "\n").replace("\n", "\r\n").encode("utf-8"))
    print(fanchars.write_engine_list(specs, str(GAME)))


if __name__ == "__main__":
    main()
