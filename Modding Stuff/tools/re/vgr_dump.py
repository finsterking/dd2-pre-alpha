import struct, sys
p = sys.argv[1]
d = open(p, "rb").read()
magic, ver, hsize, stamp = struct.unpack_from("<4sIII", d, 0)
engine = d[16:24].rstrip(b"\0").decode(); tag = d[24:36].rstrip(b"\0").decode()
started, kind, reg, sdmg, tl = struct.unpack_from("<qiiii", d, 36)
print(magic, ver, hsize, engine, tag, "kind", kind, "reg", reg)
off = hsize
n = 0
while off + 4 <= len(d):
    t, size = struct.unpack_from("<HH", d, off); off += 4
    body = d[off:off + size]; off += size
    if t == 2:
        slot, side, req = struct.unpack_from("<HHi", body, 0)
        gv_len = struct.unpack_from("<H", body, 4 + 4 + 32 + 4)[0]
        gv = body[4 + 4 + 32 + 4 + 2:][:gv_len]
        print(f"{n:4d} slot {slot} side {side} req {req:3d} gv[{gv_len}] {gv[:40].hex(' ')}")
        n += 1
    else:
        print("event", t, size, body[:24].hex(" "))
