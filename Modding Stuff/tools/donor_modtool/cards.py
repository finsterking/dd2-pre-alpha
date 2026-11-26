"""Card tables shared by Dear Days 1 and 2.

TBB1 = b'TBB1', u32 16, u32 section count, u32 size, then section offsets.
  TBL1 section: b'TBL1', u32 16, u32 data size, u32 row stride, rows.
  MTBL section: b'MTBL', u32 16, u32 size, u32 count, u32 1, count string
                offsets (relative to section + 16, 0 = empty), UTF-16LE strings.
Card text is indexed by card id - 1 in every language table.
"""
import re
import struct

CARD_TEXT = {  # language -> card_text.tbb path hash (h1); same in both games
    'jp': 0x16138098,
    'en': 0x97545034,
}
MASTER_DD2 = 0x1438ef11  # every card: u32 id, char[20] code ('D-BT01/001'), ...
MASTER_DD1 = 0x8e910ee0  # Dear Days 1 card list (also left unused in Dear Days 2)


def sections(data):
    count = struct.unpack_from('<I', data, 8)[0]
    return [(data[o:o + 4], o) for o in struct.unpack_from(f'<{count}I', data, 16)]


def mtbl_strings(data, offset):
    count = struct.unpack_from('<I', data, offset + 12)[0]
    out = []
    for rel in struct.unpack_from(f'<{count}I', data, offset + 20):
        if not rel:
            out.append(None)
            continue
        start = end = offset + 16 + rel
        while data[end:end + 2] != b'\0\0':
            end += 2
        out.append(data[start:end].decode('utf-16-le', 'replace'))
    return out


def master_codes(data):
    """card code ('D-BT01/001') -> card id."""
    kind, o = sections(data)[0]
    _, _, size, stride = struct.unpack_from('<4sIII', data, o)
    codes = {}
    for r in range(size // stride):
        row = data[o + 16 + r * stride:o + 16 + (r + 1) * stride]
        code = row[4:24].split(b'\0')[0].decode('latin1')
        if '/' in code:
            codes[code] = struct.unpack_from('<I', row, 0)[0]
    return codes


class CardText:
    def __init__(self, data, max_sections=8):
        self.columns = [mtbl_strings(data, o) for kind, o in sections(data)[:max_sections] if kind == b'MTBL']

    def get(self, card_id):
        i = card_id - 1
        return [col[i] if i < len(col) else None for col in self.columns]


def same_wording(a, b):
    """Equal ignoring in-game line breaks (U+E001) and whitespace."""
    strip = lambda texts: [None if t is None else re.sub(r'[\s]', '', t) for t in texts]
    return strip(a) == strip(b)


def face_path(code, size, lang):
    st, num = code.split('/', 1)
    prefix = '' if lang == 'jp' else f'language/{lang}/'
    return f'{prefix}ui/card/{st}/{size}/{st}_{num}.tpc'
