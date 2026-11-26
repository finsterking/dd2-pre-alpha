"""Pair PC vtables (named through MSVC RTTI) with Switch vtables (no RTTI) by the slots already matched, and take
the other slots of a paired vtable as new function matches.
Reads analysis/switch_port/matches_calls.tsv (+ manual.tsv), writes vtables.tsv (class, pc vtable, sw vtable, agree/len)
and appends its new pairs to manual_vt.tsv (picked up by propagate_calls.py as align_vt seeds).
usage: python -X utf8 vtables.py"""
import struct, collections
from pathlib import Path
import pefile

HERE = Path(__file__).resolve().parent
AN = HERE.parents[1] / 'analysis/switch_port'
GAME = HERE.parents[2]
TEXT_END = 0xd4fa20          # Switch 1.7.2 main .text size


def pc_vtables():
    pe = pefile.PE(str(GAME / 'VGDD2.exe'), fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    img = pe.get_memory_mapped_image()
    text = next(s for s in pe.sections if s.Name.startswith(b'.text'))
    t0, t1 = base + text.VirtualAddress, base + text.VirtualAddress + text.Misc_VirtualSize
    rdata = next(s for s in pe.sections if s.Name.startswith(b'.rdata'))
    r0, r1 = rdata.VirtualAddress, rdata.VirtualAddress + rdata.Misc_VirtualSize
    out = {}
    for o in range(r0, r1 - 8, 8):
        col = struct.unpack_from('<Q', img, o)[0] - base
        if not r0 <= col < r1 - 24:
            continue
        sig, off, _, td, _, me = struct.unpack_from('<IIIIII', img, col)
        if sig != 1 or me != col or off != 0:
            continue
        name = img[td + 16:td + 16 + 200].split(b'\0')[0].decode('latin1')
        slots = []
        p = o + 8
        while True:
            v = struct.unpack_from('<Q', img, p)[0]
            if not t0 <= v < t1:
                break
            slots.append(v); p += 8
        if slots:
            out[base + o + 8] = (name, slots)
    return out


def sw_vtables(funcs):
    b = (AN / 'switch_main_1_7_2.bin').read_bytes()
    out = {}
    o = 0xd50000              # .rodata / .data.rel.ro / .data start after .text
    while o < len(b) - 24:
        if struct.unpack_from('<QQ', b, o) == (0, 0):
            slots, p = [], o + 16
            while p < len(b) - 8:
                v = struct.unpack_from('<Q', b, p)[0]
                if not (0x100 <= v < TEXT_END and v % 4 == 0):   # vtable methods are not in sw_funcs (never BL'd)
                    break
                slots.append(v); p += 8
            if len(slots) >= 3:
                out[o + 16] = slots
                o = p
                continue
        o += 8
    return out


def main():
    funcs = {int(l.split('\t')[0], 16) for l in open(AN / 'sw_funcs.tsv')}
    known = {}
    for f in ('matches_calls.tsv', 'manual.tsv', 'manual_vt.tsv'):
        if (AN / f).exists():
            for l in open(AN / f):
                a, s = l.split('\t')[:2]
                known.setdefault(int(a, 16), int(s, 16))
    pcv, swv = pc_vtables(), sw_vtables(funcs)
    print('pc vtables', len(pcv), 'sw vtables', len(swv))
    by_len = collections.defaultdict(list)
    for a, sl in swv.items():
        by_len[len(sl)].append(a)
    pairs, new = [], {}
    used = set()
    def mapped(ps, sl):
        """Switch slots for the PC slots: same length, or one extra Switch slot (Itanium's second destructor) at the
        insertion point that agrees best"""
        if len(sl) == len(ps):
            return [sl]
        if len(sl) == len(ps) + 1:
            return [sl[:k] + sl[k + 1:] for k in range(len(sl))]
        return []

    for pa, (name, ps) in sorted(pcv.items(), key=lambda kv: -len(kv[1][1])):
        best = []
        for sa in by_len.get(len(ps), []) + by_len.get(len(ps) + 1, []):
            for sl in mapped(ps, swv[sa]):
                agree = sum(known.get(x) == y for x, y in zip(ps, sl))
                clash = sum(x in known and known[x] != y for x, y in zip(ps, sl))
                if agree:
                    best.append((agree - clash, agree, sa, sl))
        best.sort(key=lambda t: (t[0], t[1]), reverse=True)
        if not best or best[0][0] < 2 or best[0][2] in used:
            continue
        if len(best) > 1 and best[1][0] == best[0][0] and best[1][2] != best[0][2]:
            continue
        score, agree, sa, sl = best[0]
        used.add(sa)
        pairs.append((name, pa, sa, agree, len(ps)))
        for x, y in zip(ps, sl):
            if x not in known:
                new.setdefault(x, y)
    rev = collections.Counter(new.values())
    with open(AN / 'vtables.tsv', 'w') as f:
        for name, pa, sa, agree, n in pairs:
            f.write(f'{name}\t{pa:x}\t{sa:x}\t{agree}/{n}\n')
    with open(AN / 'manual_vt.tsv', 'a') as f:
        for x, y in sorted(new.items()):
            if rev[y] == 1:      # a Switch function shared by several PC slots (base class) is not a clean pair
                f.write(f'{x:x}\t{y:x}\n')
    print('vtables paired', len(pairs), 'new pairs', sum(rev[y] == 1 for y in new.values()))


if __name__ == '__main__':
    main()
