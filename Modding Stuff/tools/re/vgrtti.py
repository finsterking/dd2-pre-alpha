"""RTTI helper for VGDD2.exe: class name -> vtable(s), and the code that stores each vtable (constructors / destructors).

python -E vgrtti.py NAME_SUBSTRING [...]
"""
import re
import struct
import sys

EXE = r"I:\Dear Days 2 Modded\VGDD2.exe"
data = open(EXE, "rb").read()
pe = struct.unpack_from("<I", data, 0x3C)[0]
nsec = struct.unpack_from("<H", data, pe + 6)[0]
base = struct.unpack_from("<Q", data, pe + 24 + 24)[0]
so = pe + 24 + struct.unpack_from("<H", data, pe + 20)[0]
secs = []
for i in range(nsec):
    o = so + 40 * i
    vsz, va, rsz, raw = struct.unpack_from("<IIII", data, o + 8)
    secs.append((data[o:o + 8].rstrip(b"\0"), va, vsz, raw, rsz))


def rva_of(off):
    for _, va, vsz, raw, rsz in secs:
        if raw <= off < raw + rsz:
            return va + off - raw


def off_of(rva):
    for _, va, vsz, raw, rsz in secs:
        if va <= rva < va + rsz:
            return raw + rva - va


text = next(s for s in secs if s[0] == b".text")
tstart, tend = text[3], text[3] + text[4]
for want in sys.argv[1:]:
    for m in re.finditer(rb"\.\?AV[A-Za-z0-9_@]*" + re.escape(want.encode()) + rb"[A-Za-z0-9_@]*@@", data):
        name = m.group(0).decode()
        td_rva = rva_of(m.start() - 0x10)
        # complete object locators: signature 1, then offsets, then typedesc rva at +0xC
        for c in re.finditer(re.escape(struct.pack("<I", td_rva)), data):
            col_off = c.start() - 0xC
            if struct.unpack_from("<I", data, col_off)[0] != 1 or struct.unpack_from("<I", data, col_off + 4)[0] != 0:
                continue
            col_va = base + rva_of(col_off)
            for v in re.finditer(re.escape(struct.pack("<Q", col_va)), data):
                vt = base + rva_of(v.start()) + 8
                print(f"{name} vtable {vt:#x}  vf0 {struct.unpack_from('<Q', data, v.start() + 8)[0]:#x}")
                stores = []
                i = tstart
                while True:                         # lea r64, [rip+disp] -> vt
                    i = data.find(b"\x8d", i + 1, tend)
                    if i < 0:
                        break
                    if data[i - 1] in (0x48, 0x4c) and (data[i + 1] & 0xC7) == 0x05:
                        disp = struct.unpack_from("<i", data, i + 2)[0]
                        ip = base + rva_of(i + 6)
                        if ip + disp == vt:
                            stores.append(base + rva_of(i - 1))
                print("   lea at", [hex(s) for s in stores[:12]])
