import re, struct, collections
from pathlib import Path

SP = Path(__file__).parent  # expects vgg/code.bin from cci_romfs.py next to this script
d = (SP / "vgg" / "code.bin").read_bytes()
info, inc = struct.unpack_from("<II", d, len(d) - 8)
top, bottom = info & 0xFFFFFF, info >> 24
print("blz top", hex(top), "bottom", hex(bottom), "inc", hex(inc), "len", hex(len(d)))
size = len(d) + inc
out = bytearray(size)
out[:len(d)] = d
src, dst = len(d) - bottom, size
stop = len(d) - top
while src > stop and dst > 0:
    src -= 1
    flags = d[src]
    for bit in range(8):
        if src <= stop:
            break
        if flags & (0x80 >> bit):
            src -= 2
            v = d[src] | d[src + 1] << 8
            disp = (v & 0xFFF) + 3
            n = (v >> 12) + 3
            for _ in range(n):
                dst -= 1
                out[dst] = out[dst + disp]
        else:
            src -= 1
            dst -= 1
            out[dst] = d[src]
print("finished src", hex(src), "dst", hex(dst))
(SP / "vgg" / "code_dec.bin").write_bytes(out)
code = bytes(out)
BASE = 0x100000
print("total", len(code))
for pat in (rb"script\.c", rb"opcodes\.cc", rb"\.rts\b", rb"GetCardId", rb"SetWeight", rb"think_card_order", rb"Weight", rb"vg_types"):
    print(pat, len(re.findall(pat, code)))
paths = sorted({m.decode() for m in re.findall(rb"[A-Za-z0-9_\\/.:\- ]{0,120}\.(?:c|cc|cpp|h)\b", code)})
print("source paths", len(paths))
for s in paths:
    if re.search(r"(?i)script|rts|\bai\b|\\ai|vm|gen|op", s):
        print("  ", s[:120])
names = sorted({m.decode() for m in re.findall(rb"[a-z][a-z0-9]*(?:_[a-z0-9]+){1,6}", code)})
print("snake_case identifiers", len(names), [n for n in names if re.search(r"card|think|weight|grade|soul|deck|hand|guard|ride|ability|drop|damage|vanguard|rear", n)][:220])
