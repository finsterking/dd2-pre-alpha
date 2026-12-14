"""2026-11-27: two archive files may share h1 when h2 differs (G-BT11/102's ILLUST vs a stock pack-44 file).
The exe's three archive lookups bsearch the pair (h1, h2) (comparator 0x1403aed00), so lpkg / modtool must too.

    cd "Modding Stuff/tools/donor_modtool" && python -E -X utf8 test_two_files_one_h1_20261127.py [APP_DIR]
"""
import struct
import sys

import lpkg

ILLUST = 'ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc'


def main(app):
    h1, h2 = lpkg.path_hash(ILLUST)
    assert h1 == 0xD98AA8E4, hex(h1)
    arc = lpkg.Archive(app)
    stock = arc.by_h1(h1)
    assert stock is not None and stock.h2 != h2 and stock.pack == 44, 'expected the stock pack-44 file'
    assert arc.by_path(ILLUST) is None                       # the stock file is NOT this path
    new = lpkg.Entry(h1, h2, 53, 0, 0, 0)
    arc.entries.append(new)
    arc._by_h1 = None
    assert arc.by_h1(h1) is stock                            # the first stays the h1 answer
    assert arc.by_path(ILLUST) is new                        # the exact pair finds the new one
    raw = lpkg.lcd1_unpack(arc.serialize_index())
    keys = [struct.unpack_from('<II', raw, 16 + 32 * i) for i in range(struct.unpack_from('<I', raw, 8)[0])]
    assert keys == sorted(keys) and keys.count((h1, h2)) == 1 and keys.count((stock.h1, stock.h2)) == 1
    print('ok: two entries with h1 0x%08X (h2 0x%08X stock, 0x%08X new), index sorted by (h1, h2)' % (h1, stock.h2, h2))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else r'I:\Dear Days 2 Author\app')
