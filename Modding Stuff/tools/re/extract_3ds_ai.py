"""Pull the AI scripts and game code from an unencrypted 3DS Vanguard ROM, read only, for rts_decompile.py. Output is game-derived: keep it local.

python -E -X utf8 extract_3ds_ai.py ROM.cci OUT_FOLDER     writes every file but sound, textures and fonts under OUT (paths kept), OUT/code_dec.bin, OUT/listing.txt
"""
import struct
import sys
from pathlib import Path

NCCH = 0x4000


def blz(d):
    info, inc = struct.unpack_from("<II", d, len(d) - 8)
    top, bottom = info & 0xFFFFFF, info >> 24
    out = bytearray(len(d) + inc)
    out[:len(d)] = d
    src, dst, stop = len(d) - bottom, len(out), len(d) - top
    while src > stop and dst > 0:
        src -= 1
        flags = d[src]
        for bit in range(8):
            if src <= stop:
                break
            if flags & (0x80 >> bit):
                src -= 2
                v = d[src] | d[src + 1] << 8
                disp, n = (v & 0xFFF) + 3, (v >> 12) + 3
                for _ in range(n):
                    dst -= 1
                    out[dst] = out[dst + disp]
            else:
                src -= 1
                dst -= 1
                out[dst] = d[src]
    return bytes(out)


def main():
    rom, outdir = sys.argv[1], Path(sys.argv[2])
    outdir.mkdir(parents=True, exist_ok=True)
    with open(rom, "rb") as f:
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
        dir_off, dir_size, file_off, file_size, data_off = hdr[3], hdr[4], hdr[7], hdr[8], hdr[9]
        f.seek(lv3 + dir_off)
        dirs = f.read(dir_size)
        f.seek(lv3 + file_off)
        files = f.read(file_size)
        listing = []

        def walk_file(off, prefix):
            while off != 0xFFFFFFFF:
                _, sib, doff, size, _, nlen = struct.unpack_from("<IIQQII", files, off)
                listing.append((prefix + files[off + 0x20:off + 0x20 + nlen].decode("utf-16le"), lv3 + data_off + doff, size))
                off = sib

        def walk_dir(off, prefix):
            _, _, child, first, _, nlen = struct.unpack_from("<6I", dirs, off)
            path = prefix + dirs[off + 0x18:off + 0x18 + nlen].decode("utf-16le") + "/" if off else ""
            walk_file(first, path)
            while child != 0xFFFFFFFF:
                walk_dir(child, path)
                child = struct.unpack_from("<I", dirs, child + 4)[0]

        walk_dir(0, "")
        (outdir / "listing.txt").write_text("\n".join(f"{s:10d} {p}" for p, _, s in listing), encoding="utf-8")
        count = 0
        for p, o, s in listing:
            if not p.lower().endswith((".bcstm", ".ctpk", ".bcsar", ".bft", ".sav")):
                target = outdir / p
                target.parent.mkdir(parents=True, exist_ok=True)
                f.seek(o)
                target.write_bytes(f.read(s))
                count += 1
        f.seek(exefs)
        eh = f.read(0x200)
        for i in range(10):
            name, o, s = struct.unpack_from("<8sII", eh, i * 16)
            if name.startswith(b".code"):
                f.seek(exefs + 0x200 + o)
                raw = f.read(s)
                (outdir / "code_dec.bin").write_bytes(blz(raw))
    print(len(listing), "files,", count, "files extracted ->", outdir)


if __name__ == "__main__":
    main()
