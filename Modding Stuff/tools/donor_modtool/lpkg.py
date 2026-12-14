"""Read and patch VGDD2's data.lpkg archive.

Layout (reverse-engineered from VGDD2.exe):
  app/data.lpkg     index: b'LCD1' + u32 raw size + zlib(raw)
                    raw = b'LCAC' u32 version(0x82) u32 count u32 npacks,
                          then count x 32-byte entries sorted by (h1, h2):
                          u32 h1, u32 h2, u32 pack, u32 0, u64 offset, u64 size
  app/data.lpkg.N   pack files, N in [0, npacks); entries are stored either
                    raw or as b'LCD1' + u32 raw size + zlib(raw).

Dear Days 1 uses index version 0x78 with 24-byte entries (u32 h1, u32 pack,
u64 offset, u64 size) and no h2; it is supported read-only.
"""
import os
import struct
import zlib

INDEX_MAGIC = b'LCAC'
INDEX_VERSION = 0x82
INDEX_VERSION_DD1 = 0x78
LCD1 = b'LCD1'

_CRC_TABLE = []
for _i in range(256):
    _c = _i
    for _ in range(8):
        _c = (_c >> 1) ^ 0xEDB88320 if _c & 1 else _c >> 1
    _CRC_TABLE.append(_c)


def _crc(data, init):
    # CRC32 table walk seeded with the length and no final xor, as in the exe.
    h = init
    for b in data:
        h = _CRC_TABLE[(h ^ b) & 0xFF] ^ (h >> 8)
    return h


def normalize(path):
    p = path.replace('\\', '/').lower()
    while '//' in p:
        p = p.replace('//', '/')
    if p.startswith('./'):
        p = p[2:]
    elif p.startswith('/'):
        p = p[1:]
    return p


def basename_hash(name):
    """h2 for a basename without extension, e.g. 'D-LBT04_002'."""
    b = name.lower().encode('utf-8')
    return _crc(b, len(b))


def path_hash(path):
    """(h1, h2) for a full archive path, e.g. 'table/fight/fight_result.tbb'."""
    b = normalize(path).encode('utf-8')
    base = b.rsplit(b'/', 1)[-1]
    if b'.' in base:
        base = base[:base.rfind(b'.')]
    return _crc(b, len(b)), _crc(base, len(base))


def lcd1_pack(raw):
    return LCD1 + struct.pack('<I', len(raw)) + zlib.compress(raw, 6)


def lcd1_unpack(data):
    if data[:4] != LCD1:
        return data
    return zlib.decompress(data[8:])


class Entry:
    __slots__ = ('h1', 'h2', 'pack', 'pad', 'offset', 'size')

    def __init__(self, h1, h2, pack, pad, offset, size):
        self.h1, self.h2, self.pack, self.pad, self.offset, self.size = h1, h2, pack, pad, offset, size

    def key(self):
        return (self.h1, self.h2)


class Archive:
    def __init__(self, app_dir, index_path=None):
        self.app_dir = app_dir
        self.index_path = index_path or os.path.join(app_dir, 'data.lpkg')
        raw = lcd1_unpack(open(self.index_path, 'rb').read())
        magic, self.version, count, self.npacks = struct.unpack_from('<4sIII', raw, 0)
        if magic != INDEX_MAGIC or self.version not in (INDEX_VERSION, INDEX_VERSION_DD1):
            raise ValueError(f'unexpected index header {magic!r} {self.version:#x}')
        if self.version == INDEX_VERSION:
            self.entries = [Entry(*struct.unpack_from('<IIIIQQ', raw, 16 + i * 32)) for i in range(count)]
        else:
            self.entries = []
            for i in range(count):
                h1, pack, offset, size = struct.unpack_from('<IIQQ', raw, 16 + i * 24)
                self.entries.append(Entry(h1, 0, pack, 0, offset, size))
        self._by_h1 = None
        self._files = {}

    def pack_path(self, n):
        return os.path.join(self.app_dir, f'data.lpkg.{n}')

    def by_basename(self, name):
        h2 = basename_hash(name)
        return [e for e in self.entries if e.h2 == h2]

    def by_h1(self, h1):
        if self._by_h1 is None:
            # two files may share h1 with different h2 (the exe bsearches both, comparator 0x1403aed00): by_h1 gives the
            # first, by_path the exact one
            self._by_h1, self._by_key = {}, {}
            for e in self.entries:
                self._by_h1.setdefault(e.h1, e)
                self._by_key[(e.h1, e.h2)] = e
        return self._by_h1.get(h1)

    def by_path(self, path):
        h1, h2 = path_hash(path)
        e = self.by_h1(h1)
        return e if self.version == INDEX_VERSION_DD1 else self._by_key.get((h1, h2))

    def _read_raw(self, entry, size):
        f = self._files.get(entry.pack)
        if f is None:
            f = self._files[entry.pack] = open(self.pack_path(entry.pack), 'rb')
        f.seek(entry.offset)
        return f.read(size)

    def read(self, entry, decompress=True):
        data = self._read_raw(entry, entry.size)
        return lcd1_unpack(data) if decompress else data

    def read_head(self, entry, n):
        return self._read_raw(entry, min(n, entry.size))

    def is_compressed(self, entry):
        return self.read_head(entry, 4) == LCD1

    def close(self):
        for f in self._files.values():
            f.close()
        self._files.clear()

    def serialize_index(self):
        if self.version != INDEX_VERSION:
            raise ValueError('only the Dear Days 2 index format can be written')
        self.entries.sort(key=Entry.key)
        out = bytearray(struct.pack('<4sIII', INDEX_MAGIC, INDEX_VERSION, len(self.entries), self.npacks))
        for e in self.entries:
            out += struct.pack('<IIIIQQ', e.h1, e.h2, e.pack, e.pad, e.offset, e.size)
        return lcd1_pack(bytes(out))
