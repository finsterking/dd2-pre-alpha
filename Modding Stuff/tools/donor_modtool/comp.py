"""Read and rebuild 2NBF containers and COMP bundles.

2NBF is the engine's generic file container. A .tpc texture is a 2NBF holding
one file (the .dds); a COMP bundle is b'COMP' + u32 size of the rest + a 2NBF
holding many files.

  2NBF = b'2NBF', u32 count, u32 data offset (from the 2NBF start), u32 data
         alignment (16 in textures, 128 in bundles), then count records of
         char name[128], u64 offset (from the data start), u32 size;
         padded to the data offset, then the files, each aligned.

The game preloads groups of small files from COMP bundles instead of reading
each file through the index. The four language bundles (basename hash
0x4f58bb69) hold, among ~150 tables, their own copies of
table/common/cardinfo/cardinfo_new.tbb and that language's card_text.mbb, so
editing those standalone files alone has no effect in game. UI sprite sheets are
bundled the same way (ui/common/cardtxticon/cardtxticon.gtx and .tpc, for one).

Rebuilding an unmodified bundle gives back the original bytes.
"""
import struct

NAME_LEN = 128
RECORD = NAME_LEN + 12


def _align(n, a):
    return n + (-n % a)


def is_bundle(head):
    return head[:4] == b'COMP' and head[8:12] == b'2NBF'


def directory(data):
    """[(name, offset in data, size)] for a COMP bundle (only the directory part is needed)."""
    _, count, data_at, _ = struct.unpack_from('<4sIII', data, 8)
    out = []
    for i in range(count):
        o = 24 + i * RECORD
        name = data[o:o + NAME_LEN].split(b'\0')[0].decode('ascii')
        off, size = struct.unpack_from('<QI', data, o + NAME_LEN)
        out.append((name, 8 + data_at + off, size))
    return out


def directory_size(head):
    return 24 + struct.unpack_from('<I', head, 12)[0] * RECORD


class Bundle:
    def __init__(self, data):
        if not is_bundle(data):
            raise ValueError('not a COMP bundle')
        self.align = struct.unpack_from('<I', data, 20)[0]
        self.members = [[name, data[at:at + size]] for name, at, size in directory(data)]

    def replace(self, name, content):
        for m in self.members:
            if m[0] == name:
                m[1] = content
                return True
        return False

    def build(self):
        count = len(self.members)
        data_at = _align(16 + count * RECORD, self.align)
        dir_ = bytearray(struct.pack('<4sIII', b'2NBF', count, data_at, self.align))
        body = bytearray()
        for name, content in self.members:
            off = len(body)
            dir_ += name.encode('ascii').ljust(NAME_LEN, b'\0') + struct.pack('<QI', off, len(content))
            body += content + b'\0' * (-len(content) % self.align)
        dir_ += b'\0' * (data_at - len(dir_))
        rest = bytes(dir_) + bytes(body)
        return struct.pack('<4sI', b'COMP', len(rest)) + rest
