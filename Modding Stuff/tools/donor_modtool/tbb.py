"""Read and rebuild TBB1 table files.

  TBB1 = b'TBB1', u32 16, u32 section count, u32 total size, u32 section
         offsets, padded to 16. Sections follow, each padded to 16.
  TBL1 = b'TBL1', u32 16, u32 data size, u32 row stride, then fixed-size rows.
  MTBL = b'MTBL', u32 16, u32 data size, u32 count, then the data:
         u32 first index, count u32 string offsets (relative to the data, 0 =
         no string), padded to 16, then UTF-16LE strings with a 2-byte
         terminator, each starting on a 16-byte boundary.
         Entry i belongs to key (first index + i); card text uses card ids.

Rebuilding an unmodified file gives back the original bytes (checked by
`selftest`).
"""
import struct


def _pad16(b):
    return b + b'\0' * (-len(b) % 16)


class Tbl:
    def __init__(self, stride, rows):
        self.stride = stride
        self.rows = rows  # list of bytes, each `stride` long

    @classmethod
    def parse(cls, blob):
        _, _, size, stride = struct.unpack_from('<4sIII', blob, 0)
        return cls(stride, [blob[16 + i * stride:16 + (i + 1) * stride] for i in range(size // stride)])

    def build(self):
        assert all(len(r) == self.stride for r in self.rows)
        data = b''.join(self.rows)
        return _pad16(struct.pack('<4sIII', b'TBL1', 16, len(data), self.stride) + data)


class Mtbl:
    def __init__(self, first, strings):
        self.first = first      # key of strings[0]
        self.strings = strings  # list of str or None

    @classmethod
    def parse(cls, blob):
        _, _, size, count = struct.unpack_from('<4sIII', blob, 0)
        first = struct.unpack_from('<I', blob, 16)[0]
        strings = []
        for rel in struct.unpack_from(f'<{count}I', blob, 20):
            if not rel:
                strings.append(None)
                continue
            start = end = 16 + rel
            while blob[end:end + 2] != b'\0\0':
                end += 2
            strings.append(blob[start:end].decode('utf-16-le'))
        return cls(first, strings)

    def get(self, key):
        i = key - self.first
        return self.strings[i] if 0 <= i < len(self.strings) else None

    def set(self, key, text):
        """Set the string for `key`, growing the table if the key is outside it."""
        if not self.strings:
            self.first = key
            self.strings = [None]
        if key < self.first:
            self.strings[:0] = [None] * (self.first - key)
            self.first = key
        i = key - self.first
        if i >= len(self.strings):
            self.strings += [None] * (i + 1 - len(self.strings))
        self.strings[i] = text

    def build(self):
        head = 4 + 4 * len(self.strings)
        pos = head + (-(16 + head) % 16)
        offsets, body = [], bytearray()
        for s in self.strings:
            if s is None:
                offsets.append(0)
                continue
            offsets.append(pos + len(body))
            body += _pad16(s.encode('utf-16-le') + b'\0\0')
        data = struct.pack(f'<I{len(offsets)}I', self.first & 0xFFFFFFFF, *offsets)
        data = _pad16(b'\0' * 16 + data)[16:] + bytes(body)
        return struct.pack('<4sIII', b'MTBL', 16, len(data), len(self.strings)) + data


class Tbb:
    def __init__(self, data):
        magic, _, count, size = struct.unpack_from('<4sIII', data, 0)
        if magic != b'TBB1':
            raise ValueError('not a TBB1 table')
        offs = list(struct.unpack_from(f'<{count}I', data, 16)) + [size]
        self.sections = []
        for a, b in zip(offs, offs[1:]):
            kind = data[a:a + 4]
            blob = data[a:b]
            self.sections.append(Tbl.parse(blob) if kind == b'TBL1' else Mtbl.parse(blob) if kind == b'MTBL' else blob)

    def build(self):
        blobs = [s if isinstance(s, (bytes, bytearray)) else s.build() for s in self.sections]
        head = _pad16(b'\0' * (16 + 4 * len(blobs)))
        offs, pos = [], len(head)
        for b in blobs:
            offs.append(pos)
            pos += len(b)
        out = bytearray(struct.pack('<4sIII', b'TBB1', 16, len(blobs), pos))
        out += struct.pack(f'<{len(offs)}I', *offs)
        out = _pad16(bytes(out))
        return out + b''.join(blobs)


def selftest(data):
    return Tbb(data).build() == data
