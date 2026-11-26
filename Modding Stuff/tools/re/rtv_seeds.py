"""Ride to Victory has no AI scripts: its AI is compiled into the game. Starting points for RtvAiExport.java over the whole program. Read only.

python -E -X utf8 rtv_seeds.py CODE_DEC.BIN SEEDS.txt      lines: "S addr" card name string, "F addr" Thumb function start, "A addr" ARM function start
"""
import collections
import re
import struct
import sys
from pathlib import Path

BASE = 0x100000
LIMIT = 0x3C0000
NAME = re.compile(rb"(?:[\x40-\xff]\x30|[\x00-\xff][\x4e-\x9f]|[\x00-\xff]\xff|\x20\x00|\x00\x30){3,40}\x00\x00")
BLOCK = 0x4000


def main():
    c = Path(sys.argv[1]).read_bytes()
    names = {}
    for m in NAME.finditer(c[:LIMIT]):
        if m.start() % 2:
            continue
        s = m.group()[:-2].decode("utf-16le", "ignore")
        off = m.start()
        while s and s[0] in "￿￾":
            s, off = s[1:], off + 2
        if re.search(r"[゠-ヿ]", s):
            names[off] = s
    thumb, arm = [], []
    for a in range(0, LIMIT, BLOCK):
        bl_arm = sum(1 for i in range(a, a + BLOCK, 4) if c[i + 3] == 0xEB)
        if bl_arm > 150:      # an ARM block: stmdb sp!, {..., lr}
            arm += [i for i in range(a, a + BLOCK, 4) if struct.unpack_from("<I", c, i)[0] & 0xFFFFC000 == 0xE92D4000]
        else:                 # a Thumb block: push {..., lr} right after a return or padding
            for i in range(a or 2, a + BLOCK, 2):
                if c[i + 1] != 0xB5:
                    continue
                before = c[i - 2] | c[i - 1] << 8
                if before >> 8 == 0xBD or before in (0x4770, 0x46C0, 0xBF00, 0) or (c[i - 4:i] and i % 4 == 0 and c[i - 1] < 0x80 and c[i - 1] != 0x47 and False):
                    thumb.append(i)
    with open(sys.argv[2], "w", encoding="ascii") as h:
        for o in sorted(names):
            h.write(f"S {BASE + o:x}\n")
        for f in thumb:
            h.write(f"F {BASE + f:x}\n")
        for f in arm:
            h.write(f"A {BASE + f:x}\n")
    Path(sys.argv[2]).with_suffix(".names.txt").write_text("\n".join(f"{BASE + o:08x} {s}" for o, s in sorted(names.items())), encoding="utf-8")
    print(len(names), "names,", len(thumb), "Thumb and", len(arm), "ARM function starts", collections.Counter("arm" if sum(1 for i in range(a, a + BLOCK, 4) if c[i + 3] == 0xEB) > 150 else "thumb" for a in range(0, LIMIT, BLOCK)))


if __name__ == "__main__":
    main()
