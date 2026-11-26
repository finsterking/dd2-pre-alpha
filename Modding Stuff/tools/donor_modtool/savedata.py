"""Read and write VGDD2 save files (%USERPROFILE%/Saved Games/VGDD2/SAVELOAD/SV_000.dat).

Layout (reverse-engineered from VGDD2.exe, 2026-10-21):
  file    = b'LCSL', u16 0, u16 version, u32 body size, u32 body crc, body
            body crc = the engine's CRC32 variant (table walk seeded with the
            body size, no final xor), checked by the loader at 0x140260410.
  body    = u32 body size, u32 hash, data ..., u32 0x20040624 (last 4 bytes)
            hash = h*31 + byte over body[8:], checked at 0x1402d1610.
  SV_000 data holds the card collection at body + 0x13010: 8-byte records
  (u32 card id, u8 copies owned, u8 ?, u8 ?, u8 0) in the order cards were
  obtained, ended by a record with id 0. There is no separate count.
The game writes SV_000.dat and an identical SV_000.dat2.
"""
import os
import struct
import zlib

SAVE_DIR = os.path.join(os.environ.get('USERPROFILE', ''), 'Saved Games', 'VGDD2', 'SAVELOAD')
TRAILER = 0x20040624
COLLECTION = 0x13010
COLLECTION_END = 0x3fb90  # next data block; caps the list at 22896 records
# The main menu navigator, a character number (u32). The exe's save struct g_save (0x140CA6160) starts at the
# collection; the navigator menu's setter 0x1402CCE60 writes g_save +0x40038.
NAVIGATOR = COLLECTION + 0x40038
PLAIN_CHARS = 46          # characters 1-46 are the plain game's; 47+ exist only with the fan mod
DEFAULT_CHAR = 1          # always unlocked, in the navigator list, and the Fighter the game gives new decks


def engine_crc(data, init):
    return zlib.crc32(data, init ^ 0xFFFFFFFF) ^ 0xFFFFFFFF


def hash31(data):
    h = 0
    for b in data:
        h = (h * 31 + b) & 0xFFFFFFFF
    return h


class SaveFile:
    def __init__(self, path):
        self.path = path
        raw = open(path, 'rb').read()
        magic, self.pad, self.version, size, crc = struct.unpack_from('<4sHHII', raw, 0)
        if magic != b'LCSL' or len(raw) != 16 + size:
            raise ValueError(f'{path}: not a VGDD2 save file')
        self.body = bytearray(raw[16:])
        if engine_crc(bytes(self.body), size) != crc:
            raise ValueError(f'{path}: outer checksum mismatch')
        inner_size, inner_hash = struct.unpack_from('<II', self.body, 0)
        if inner_size != size or hash31(self.body[8:]) != inner_hash:
            raise ValueError(f'{path}: inner checksum mismatch')
        if struct.unpack_from('<I', self.body, size - 4)[0] != TRAILER:
            raise ValueError(f'{path}: missing end marker')

    def to_bytes(self):
        struct.pack_into('<I', self.body, 4, hash31(self.body[8:]))
        size = len(self.body)
        head = struct.pack('<4sHHII', b'LCSL', self.pad, self.version, size, engine_crc(bytes(self.body), size))
        return head + bytes(self.body)

    # --- card collection ---------------------------------------------------

    def collection(self):
        """List of (offset, card id, copies, flag1, flag2, flag3)."""
        out = []
        for off in range(COLLECTION, COLLECTION_END, 8):
            cid, n, a, b, c = struct.unpack_from('<IBBBB', self.body, off)
            if cid == 0:
                break
            out.append((off, cid, n, a, b, c))
        return out

    def set_card(self, card_id, copies):
        """Own `copies` of card_id. Returns 'updated' or 'added'."""
        recs = self.collection()
        for off, cid, *_ in recs:
            if cid == card_id:
                self.body[off + 4] = copies
                self.body[off + 5] = min(self.body[off + 5], copies)
                return 'updated'
        off = COLLECTION + 8 * len(recs)
        if off + 16 > COLLECTION_END or any(self.body[off:off + 16]):
            raise ValueError('collection list is full')
        # Same flag bytes as the starter cards in a fresh collection.
        struct.pack_into('<IBBBB', self.body, off, card_id, copies, copies, 0, 0)
        return 'added'


    def remove_card(self, card_id):
        """Drop a card's collection record (later records move up). Returns True if it was there."""
        recs = self.collection()
        idx = next((i for i, r in enumerate(recs) if r[1] == card_id), None)
        if idx is None:
            return False
        start = COLLECTION + 8 * idx
        end = COLLECTION + 8 * len(recs)
        self.body[start:end] = self.body[start + 8:end] + b'\0' * 8
        return True

    def card_references(self, card_id):
        """Body offsets of aligned u32s equal to card_id outside the collection list (e.g. decks)."""
        end = COLLECTION + 8 * len(self.collection())
        return [o for o in range(16, len(self.body) - 4, 4)
                if struct.unpack_from('<I', self.body, o)[0] == card_id and not COLLECTION <= o < end]


def save_paths(slot=0):
    base = os.path.join(SAVE_DIR, f'SV_{slot:03d}.dat')
    return base, base + '2'
