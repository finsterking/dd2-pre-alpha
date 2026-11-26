"""Read real sleeve .tpc files from I:'s data.lpkg: 2NBF pages + DDS header (format, size, mips). Read-only."""
import struct, sys
sys.path.insert(0, r'I:\Dear Days 2 Modded\Modding Stuff\authors_repo\VGDD2-Fan-Mod')
from lpkg import Archive
from atlas import Nbf
arc = Archive(r'I:\Dear Days 2 Author\app', None)
names = sys.argv[1:] or ['/ui/supply/sleeve/sleeve_001.tpc', 'ui/supply/sleeve/256/sleeve_default.tpc',
                         'ui/supply/sleeve/512/sleeve_default.tpc', 'ui/supply/sleeve/1024/sleeve_default.tpc']
for p in names:
    e = arc.by_path(p)
    if not e:
        print(p, 'NOT IN ARCHIVE'); continue
    d = arc.read(e)
    print(p, 'bytes', len(d), 'magic', d[:4])
    try:
        n = Nbf(d)
        for pg in n.pages:
            name, blob = pg[0], pg[-1]
            dds = blob
            if dds[:4] == b'DDS ':
                h, w, pitch, depth, mips = struct.unpack_from('<IIIII', dds, 12)
                pf_flags, fourcc = struct.unpack_from('<I4s', dds, 80)
                bits, rm, gm, bm, am = struct.unpack_from('<IIIII', dds, 88)
                dx10 = struct.unpack_from('<I', dds, 128)[0] if fourcc == b'DX10' else None
                print('   page', name, 'dds %dx%d mips %d pf 0x%x fourcc %r bits %d masks %08x %08x %08x %08x dx10 %s size %d' % (
                    w, h, mips, pf_flags, fourcc, bits, rm, gm, bm, am, dx10, len(dds)))
            else:
                print('   page', name, 'head', dds[:16])
    except Exception as ex:
        print('   nbf parse failed', ex, d[:64])
