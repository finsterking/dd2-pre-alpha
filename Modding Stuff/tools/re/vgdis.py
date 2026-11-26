"""Read-only disassembly helper for VGDD2.exe (the project copy): callers of an address, or a listing from it.

python -E vgdis.py callers 14023c1a0
python -E vgdis.py list 1401257e0 [N]
(name kept off the stdlib's "dis": a script named dis.py breaks capstone's import of inspect)
"""
import struct
import sys

import capstone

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
text = next(s for s in secs if s[0] == b".text")
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.skipdata = True


def off(addr):
    rva = addr - base
    for _, va, vsz, raw, rsz in secs:
        if va <= rva < va + max(vsz, rsz):
            return raw + rva - va
    raise ValueError(hex(addr))


def callers(target):
    _, va, _, raw, rsz = text
    out = []
    for i in range(raw, raw + rsz - 5):
        if data[i] in (0xE8, 0xE9):
            src = base + va + (i - raw)
            if src + 5 + struct.unpack_from("<i", data, i + 1)[0] == target:
                out.append(src)
    return out


def listing(addr, n=60):
    o = off(addr)
    for ins in md.disasm(data[o:o + 16 * n], addr):
        print(f"{ins.address:x}: {ins.mnemonic} {ins.op_str}")
        n -= 1
        if n <= 0:
            break


if __name__ == "__main__":
    cmd, a = sys.argv[1], int(sys.argv[2], 16)
    if cmd == "callers":
        print(" ".join(hex(x) for x in callers(a)))
    else:
        listing(a, int(sys.argv[3]) if len(sys.argv) > 3 else 60)
