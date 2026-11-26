"""List (and with names, extract) the RomFS of VGG.cci, read only. usage: cci_romfs.py [extract-regex]"""
import collections, json, re, struct, sys
from pathlib import Path

PATH = r"I:\Emulators\Emulators\3DS\Roms\VGG.cci"
OUT = Path(__file__).parent / "vgg"
NCCH = 0x4000
f = open(PATH, "rb")
f.seek(NCCH)
n = f.read(0x200)
romfs = NCCH + struct.unpack_from("<I", n, 0x1B0)[0] * 0x200
exefs = NCCH + struct.unpack_from("<I", n, 0x1A0)[0] * 0x200
f.seek(romfs)
iv = f.read(0x60)
master = struct.unpack_from("<I", iv, 8)[0]
block = 1 << struct.unpack_from("<I", iv, 0x4C)[0]
lv3 = romfs + ((0x60 + master + block - 1) & ~(block - 1))
f.seek(lv3)
hdr = struct.unpack("<10I", f.read(40))
if hdr[0] != 0x28:
    sys.exit(f"unexpected level 3 header {hdr}")
_, _, _, dir_off, dir_size, _, _, file_off, file_size, data_off = hdr
f.seek(lv3 + dir_off); dirs = f.read(dir_size)
f.seek(lv3 + file_off); files = f.read(file_size)
listing = []


def walk_file(off, prefix):
    while off != 0xFFFFFFFF:
        parent, sib, doff, size, _hash, nlen = struct.unpack_from("<IIQQII", files, off)
        name = files[off + 0x20:off + 0x20 + nlen].decode("utf-16le")
        listing.append((prefix + name, lv3 + data_off + doff, size))
        off = sib


def walk_dir(off, prefix):
    parent, sib, child, first, _hash, nlen = struct.unpack_from("<6I", dirs, off)
    name = dirs[off + 0x18:off + 0x18 + nlen].decode("utf-16le")
    path = prefix + name + "/" if off else ""
    walk_file(first, path)
    c = child
    while c != 0xFFFFFFFF:
        walk_dir(c, path)
        c = struct.unpack_from("<I", dirs, c + 4)[0]


walk_dir(0, "")
print(len(listing), "files", sum(s for _, _, s in listing) // 2**20, "MB")
OUT.mkdir(exist_ok=True)
(OUT / "listing.txt").write_text("\n".join(f"{s:10d} {p}" for p, _, s in listing), encoding="utf-8")
exts = collections.Counter(Path(p).suffix.lower() for p, _, _ in listing)
print("types", exts.most_common(25))
tops = collections.Counter(p.split("/")[0] for p, _, _ in listing)
print("top folders", tops.most_common(30))
if len(sys.argv) > 1:
    rx = re.compile(sys.argv[1], re.I)
    for p, o, s in listing:
        if rx.search(p) and s < 64 * 2**20:
            t = OUT / "rom" / p
            t.parent.mkdir(parents=True, exist_ok=True)
            f.seek(o)
            t.write_bytes(f.read(s))
            print("extracted", p, s)
f.seek(exefs)
eh = f.read(0x200)
for i in range(10):
    nm, o, s = struct.unpack_from("<8sII", eh, i * 16)
    if s:
        print("exefs", nm.rstrip(b"\0"), o, s)
        if nm.startswith(b".code"):
            f.seek(exefs + 0x200 + o)
            (OUT / "code.bin").write_bytes(f.read(s))
