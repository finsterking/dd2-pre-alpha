from __future__ import annotations

import argparse
import json
import os
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path


LCAC_VERSION = 130
LCAC_HEADER = struct.Struct("<4sIII")
LCAC_RECORD = struct.Struct("<IIiiQQ")


def _make_crc32_table() -> tuple[int, ...]:
    table: list[int] = []
    for index in range(256):
        value = index
        for _ in range(8):
            value = (value >> 1) ^ (0xEDB88320 if value & 1 else 0)
        table.append(value)
    return tuple(table)


CRC32_TABLE = _make_crc32_table()


def lc_hash(data: bytes) -> int:
    """Lancarse path hash: CRC-32 update, length seed, no final xor."""
    value = len(data)
    for byte in data:
        value = (value >> 8) ^ CRC32_TABLE[(value ^ byte) & 0xFF]
    return value & 0xFFFFFFFF


def canonicalize_path(value: str) -> str:
    value = value.strip().replace("\\", "/").lower()
    components: list[str] = []
    for component in value.split("/"):
        if component in ("", "."):
            continue
        if component == "..":
            raise ValueError("archive paths may not contain '..'")
        if ":" in component:
            raise ValueError("archive paths may not contain drive prefixes")
        components.append(component)
    if not components:
        raise ValueError("archive path is empty")
    result = "/".join(components)
    try:
        result.encode("ascii")
    except UnicodeEncodeError as error:
        raise ValueError("archive paths must contain only ASCII characters") from error
    return result


def path_hashes(path: str) -> tuple[int, int]:
    encoded = path.encode("ascii")
    filename = path.rsplit("/", 1)[-1]
    stem = filename.rsplit(".", 1)[0] if "." in filename else filename
    return lc_hash(encoded), lc_hash(stem.encode("ascii"))


def lcd1(payload: bytes, level: int = 6) -> bytes:
    return b"LCD1" + struct.pack("<I", len(payload)) + zlib.compress(payload, level)


def align_up(value: int, alignment: int) -> int:
    return (value + alignment - 1) & -alignment


@dataclass
class InputFile:
    source: Path
    archive_path: str
    full_hash: int
    stem_hash: int
    original_size: int
    stored: bytes
    compressed: bool
    part: int = 0
    offset: int = 0


def collect_files(
    source_root: Path,
    prefix: str,
    compression: str,
    compression_level: int,
) -> list[InputFile]:
    source_root = source_root.resolve()
    if not source_root.is_dir():
        raise ValueError(f"source is not a directory: {source_root}")

    prefix = canonicalize_path(prefix) if prefix else ""
    files: list[InputFile] = []
    canonical_seen: dict[str, Path] = {}
    key_seen: dict[tuple[int, int], str] = {}

    for source in sorted(path for path in source_root.rglob("*") if path.is_file()):
        relative = source.relative_to(source_root).as_posix()
        archive_path = canonicalize_path(f"{prefix}/{relative}" if prefix else relative)
        previous = canonical_seen.get(archive_path)
        if previous is not None:
            raise ValueError(
                f"canonical path collision: {previous} and {source} -> {archive_path}"
            )
        canonical_seen[archive_path] = source

        full_hash, stem_hash = path_hashes(archive_path)
        key = (full_hash, stem_hash)
        previous_path = key_seen.get(key)
        if previous_path is not None:
            raise ValueError(
                f"archive-key collision: {previous_path} and {archive_path} -> "
                f"{stem_hash:08x}{full_hash:08x}"
            )
        key_seen[key] = archive_path

        payload = source.read_bytes()
        stored = payload
        compressed = False
        if compression != "none" and not payload.startswith(b"LCD1"):
            candidate = lcd1(payload, compression_level)
            if compression == "all" or len(candidate) < len(payload):
                stored = candidate
                compressed = True
        files.append(
            InputFile(
                source=source,
                archive_path=archive_path,
                full_hash=full_hash,
                stem_hash=stem_hash,
                original_size=len(payload),
                stored=stored,
                compressed=compressed,
            )
        )

    if not files:
        raise ValueError(f"source contains no files: {source_root}")

    # The retail LCAC index is monotonically sorted by the first uint32 hash.
    files.sort(key=lambda item: (item.full_hash, item.stem_hash))
    return files


def layout_parts(
    files: list[InputFile], part_size: int, alignment: int
) -> list[bytearray]:
    if alignment <= 0 or alignment & (alignment - 1):
        raise ValueError("alignment must be a positive power of two")
    if part_size < 0:
        raise ValueError("part size may not be negative")

    parts = [bytearray()]
    for item in files:
        part = parts[-1]
        offset = align_up(len(part), alignment)
        projected = offset + len(item.stored)
        if part_size and part and projected > part_size:
            parts.append(bytearray())
            part = parts[-1]
            offset = 0
        if offset > len(part):
            part.extend(bytes(offset - len(part)))
        item.part = len(parts) - 1
        item.offset = offset
        part.extend(item.stored)
    return parts


def build_index(files: list[InputFile], part_count: int) -> bytes:
    rows = bytearray(LCAC_HEADER.pack(b"LCAC", LCAC_VERSION, len(files), part_count))
    for item in files:
        rows.extend(
            LCAC_RECORD.pack(
                item.full_hash,
                item.stem_hash,
                item.part,
                0,
                item.offset,
                len(item.stored),
            )
        )
    return bytes(rows)


def atomic_write(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_bytes(payload)
    os.replace(temporary, path)


def verify(files: list[InputFile], index_file: Path) -> None:
    wrapped = index_file.read_bytes()
    if wrapped[:4] != b"LCD1":
        raise ValueError("written index lacks LCD1")
    declared = struct.unpack_from("<I", wrapped, 4)[0]
    index = zlib.decompress(wrapped[8:])
    if declared != len(index):
        raise ValueError("written index LCD1 size mismatch")
    magic, version, file_count, part_count = LCAC_HEADER.unpack_from(index)
    if (magic, version, file_count) != (b"LCAC", LCAC_VERSION, len(files)):
        raise ValueError("written LCAC header mismatch")
    if len(index) != LCAC_HEADER.size + file_count * LCAC_RECORD.size:
        raise ValueError("written LCAC record-table size mismatch")

    last_hash = -1
    for number, expected in enumerate(files):
        row = LCAC_RECORD.unpack_from(index, LCAC_HEADER.size + number * LCAC_RECORD.size)
        full_hash, stem_hash, part, flags, offset, size = row
        if full_hash < last_hash:
            raise ValueError("written LCAC index is not hash-sorted")
        last_hash = full_hash
        if row != (
            expected.full_hash,
            expected.stem_hash,
            expected.part,
            0,
            expected.offset,
            len(expected.stored),
        ):
            raise ValueError(f"written LCAC row {number} mismatch")
        if part < 0 or part >= part_count or flags != 0:
            raise ValueError(f"written LCAC row {number} contains invalid fields")
        with Path(f"{index_file}.{part}").open("rb") as stream:
            stream.seek(offset)
            stored = stream.read(size)
        if stored != expected.stored:
            raise ValueError(f"written payload mismatch: {expected.archive_path}")
        payload = stored
        if payload[:4] == b"LCD1":
            payload = zlib.decompress(payload[8:])
        if payload != expected.source.read_bytes():
            raise ValueError(f"round-trip mismatch: {expected.archive_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build a standalone Dear Days 2 LCAC v130 mod archive"
    )
    parser.add_argument("source", type=Path, help="folder containing logical game paths")
    parser.add_argument("output", type=Path, help="output index, normally NAME.lpkg")
    parser.add_argument(
        "--prefix",
        default="",
        help="prepend one logical archive directory to every source path",
    )
    parser.add_argument(
        "--payload-compression",
        choices=("none", "auto", "all"),
        default="none",
        help="LCD1-wrap payloads; native TPC/TBB assets normally use 'none'",
    )
    parser.add_argument("--compression-level", type=int, choices=range(0, 10), default=6)
    parser.add_argument(
        "--part-size",
        type=int,
        default=0,
        help="start another .N part before exceeding this size (0 = one part)",
    )
    parser.add_argument(
        "--alignment",
        type=int,
        default=1,
        help="payload offset alignment; engine accepts packed offsets (default 1)",
    )
    parser.add_argument(
        "--map",
        type=Path,
        help="optional JSON path/hash map (paths are not stored in LCAC itself)",
    )
    args = parser.parse_args()

    output = args.output.resolve()
    retail = (Path.cwd() / "app" / "data.lpkg").resolve()
    if output == retail:
        raise SystemExit("refusing to overwrite the retail app/data.lpkg")
    source_root = args.source.resolve()
    try:
        output.relative_to(source_root)
    except ValueError:
        pass
    else:
        raise SystemExit("output may not be inside the source directory")

    try:
        files = collect_files(
            args.source,
            args.prefix,
            args.payload_compression,
            args.compression_level,
        )
        parts = layout_parts(files, args.part_size, args.alignment)
        index = build_index(files, len(parts))
        for number, payload in enumerate(parts):
            atomic_write(Path(f"{output}.{number}"), payload)
        atomic_write(output, lcd1(index, args.compression_level))
        verify(files, output)
    except (OSError, ValueError, zlib.error) as error:
        raise SystemExit(str(error)) from error

    if args.map:
        mapping = {
            "format": "dd2-lcac-map/v1",
            "archive": str(output),
            "files": [
                {
                    "path": item.archive_path,
                    "key": f"{item.stem_hash:08x}{item.full_hash:08x}",
                    "part": item.part,
                    "offset": item.offset,
                    "stored_size": len(item.stored),
                    "original_size": item.original_size,
                    "lcd1": item.compressed,
                }
                for item in files
            ],
        }
        atomic_write(args.map.resolve(), json.dumps(mapping, indent=2).encode("utf-8") + b"\n")

    original = sum(item.original_size for item in files)
    stored = sum(len(item.stored) for item in files)
    print(
        f"built {output} files={len(files)} parts={len(parts)} "
        f"payload={original}->{stored} index={len(index)}->{output.stat().st_size}"
    )
    for number, payload in enumerate(parts):
        print(f"part {number}: {output}.{number} bytes={len(payload)}")
    print("verified: LCAC rows, hashes, offsets, payload bytes, LCD1 round trips")


if __name__ == "__main__":
    main()
