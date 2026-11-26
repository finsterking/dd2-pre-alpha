from __future__ import annotations

import re
import struct
from dataclasses import dataclass
from typing import Iterable


MAGIC = b"DCR1"
VERSION = 1
CARD_ROW_SIZE = 0xAC
TEXT_FIELD_COUNT = 9
NULL_TEXT_SIZE = 0xFFFFFFFF
MAX_CARD_NUMBER_BYTES = 15
HEADER = struct.Struct("<4sIIII32s")


class RegistryError(ValueError):
    pass


@dataclass(frozen=True)
class RegistryRecord:
    metadata: bytes
    texts: tuple[str | None, ...]

    @property
    def card_id(self) -> int:
        return struct.unpack_from("<I", self.metadata)[0]


@dataclass(frozen=True)
class CardRegistry:
    target_exe_sha256: str
    records: tuple[RegistryRecord, ...]


def card_number(metadata: bytes) -> str:
    if len(metadata) != CARD_ROW_SIZE:
        raise RegistryError(f"card metadata row must be {CARD_ROW_SIZE:#x} bytes")
    raw = metadata[4:0x18]
    end = raw.find(b"\0")
    if end < 1:
        raise RegistryError("card number must be non-empty and null-terminated")
    if end > MAX_CARD_NUMBER_BYTES:
        raise RegistryError(
            f"card number exceeds {MAX_CARD_NUMBER_BYTES} ASCII bytes"
        )
    try:
        number = raw[:end].decode("ascii")
    except UnicodeDecodeError as exc:
        raise RegistryError("card number must be ASCII") from exc
    if any(raw[end + 1 :]):
        raise RegistryError("card number padding must be zero")
    return number


def validate_record(record: RegistryRecord) -> tuple[int, str]:
    if len(record.metadata) != CARD_ROW_SIZE:
        raise RegistryError(f"card metadata row must be {CARD_ROW_SIZE:#x} bytes")
    card_id = record.card_id
    if card_id == 0 or card_id >= 0x8000:
        raise RegistryError(f"card ID out of range: {card_id}")
    if len(record.texts) != TEXT_FIELD_COUNT:
        raise RegistryError(f"card {card_id}: expected {TEXT_FIELD_COUNT} text fields")
    for value in record.texts:
        if value is not None and (not isinstance(value, str) or "\0" in value):
            raise RegistryError(f"card {card_id}: invalid text field")
    return card_id, card_number(record.metadata)


def parse_hash(value: str) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{64}", value):
        raise RegistryError("target executable SHA256 must be lowercase hexadecimal")
    return bytes.fromhex(value)


def encode_registry(
    records: Iterable[RegistryRecord], target_exe_sha256: str
) -> bytes:
    ordered = sorted(records, key=lambda record: record.card_id)
    seen_ids: set[int] = set()
    seen_numbers: set[str] = set()
    payload = bytearray(
        HEADER.pack(
            MAGIC,
            VERSION,
            len(ordered),
            CARD_ROW_SIZE,
            TEXT_FIELD_COUNT,
            parse_hash(target_exe_sha256),
        )
    )
    for record in ordered:
        card_id, number = validate_record(record)
        if card_id in seen_ids:
            raise RegistryError(f"duplicate card ID: {card_id}")
        if number in seen_numbers:
            raise RegistryError(f"duplicate card number: {number}")
        seen_ids.add(card_id)
        seen_numbers.add(number)
        payload += record.metadata
        for value in record.texts:
            if value is None:
                payload += struct.pack("<I", NULL_TEXT_SIZE)
                continue
            encoded = value.encode("utf-16le")
            payload += struct.pack("<I", len(encoded))
            payload += encoded
    return bytes(payload)


def decode_registry(data: bytes) -> CardRegistry:
    if len(data) < HEADER.size:
        raise RegistryError("truncated registry header")
    magic, version, count, row_size, text_count, exe_hash = HEADER.unpack_from(data)
    if magic != MAGIC or version != VERSION:
        raise RegistryError("unsupported card registry format")
    if row_size != CARD_ROW_SIZE or text_count != TEXT_FIELD_COUNT or count > 0x8000:
        raise RegistryError("invalid card registry dimensions")
    offset = HEADER.size
    records: list[RegistryRecord] = []
    for _ in range(count):
        row_end = offset + CARD_ROW_SIZE
        if row_end > len(data):
            raise RegistryError("truncated card metadata row")
        metadata = data[offset:row_end]
        offset = row_end
        texts: list[str | None] = []
        for _ in range(TEXT_FIELD_COUNT):
            if offset + 4 > len(data):
                raise RegistryError("truncated text length")
            size = struct.unpack_from("<I", data, offset)[0]
            offset += 4
            if size == NULL_TEXT_SIZE:
                texts.append(None)
                continue
            if size & 1 or size > len(data) - offset:
                raise RegistryError("invalid UTF-16 text length")
            try:
                value = data[offset : offset + size].decode("utf-16le")
            except UnicodeDecodeError as exc:
                raise RegistryError("invalid UTF-16 text") from exc
            offset += size
            texts.append(value)
        records.append(RegistryRecord(metadata, tuple(texts)))
    if offset != len(data):
        raise RegistryError("trailing card registry data")
    seen_ids: set[int] = set()
    seen_numbers: set[str] = set()
    previous_id = 0
    for record in records:
        card_id, number = validate_record(record)
        if card_id <= previous_id or card_id in seen_ids or number in seen_numbers:
            raise RegistryError("card registry records are not uniquely sorted")
        previous_id = card_id
        seen_ids.add(card_id)
        seen_numbers.add(number)
    return CardRegistry(exe_hash.hex(), tuple(records))
