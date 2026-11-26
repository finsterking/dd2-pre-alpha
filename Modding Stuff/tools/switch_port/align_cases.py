"""Match PC -> Switch helper functions through a switch statement found on both platforms: for every case value,
the functions the PC case calls and the functions the Switch case calls are paired by position (when both cases call
the same number of functions); pairs that several cases agree on are printed (and appended to a votes file).
usage: python -X utf8 align_cases.py <name>   (a dispatcher from DISPATCHERS)"""
import sys, struct, collections
import capstone
from xdis import pc_bytes, sw_bytes

# name: (pc func, pc func end, pc dword table rva, pc byte table rva or None, sw func, sw func end, sw u16 table off,
#        sw base, sw index = value - this, first value, last value)
DISPATCHERS = {
    'cond': (0x1402e3410, 0x1402ebd00, 0x2eb0a0, None, 0x322a70, 0x326330, 0xdfb274, 0x322ab4, 0, 0, 0x16b),
    'effect': (0x1402f5140, 0x1402f6100, 0x2f616c, 0x2f62b4, 0x3388b0, 0x3391e0, 0xdfbd1a, 0x338904, 1, 1, 0x1a6),
    'trigger': (0x1402d5280, 0x1402d6700, 0x2d6694, 0x2d67e0, 0x310760, 0x3114c0, 0xdfabb0, 0x3107b4, 1, 1, 0x1d2),
}
X86 = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
ARM = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)


def _target(op):
    try:
        return int(op, 16) if op.startswith('0x') else int(op.lstrip('#'), 16)
    except ValueError:
        return None


def calls(md, data, start, lo, hi, limit=80):
    """call targets of the straight-line block at `start` (tail jumps out of [lo, hi) count as calls)"""
    out = []
    for i, ins in zip(range(limit), md.disasm(data, start)):
        m, t = ins.mnemonic, _target(ins.op_str)
        if m in ('call', 'bl') and t:
            out.append(t)
        elif m in ('jmp', 'b'):
            if t and not lo <= t < hi:
                out.append(t)
            break
        elif m in ('ret',) or m.startswith('br'):
            break
    return out


def main():
    name = sys.argv[1]
    pf, pe, ptab, pbyte, sf, se, stab, sbase, sub, first, last = DISPATCHERS[name]
    votes = collections.Counter()
    for k in range(first, last + 1):
        i = pc_bytes(0x140000000 + pbyte + k, 1)[0] if pbyte is not None else k
        prva = struct.unpack('<I', pc_bytes(0x140000000 + ptab + 4 * i, 4))[0]
        pcase = 0x140000000 + prva
        scase = sbase + struct.unpack('<H', sw_bytes(stab + 2 * (k - sub), 2))[0] * 4
        a = calls(X86, pc_bytes(pcase, 1200), pcase, pf, pe)
        b = calls(ARM, sw_bytes(scase, 320), scase, sf, se)
        if a and len(a) == len(b):
            for x, y in zip(a, b):
                votes[(x, y)] += 1
    best = {}
    for (x, y), v in votes.most_common():
        if x not in best:
            best[x] = (y, v, sum(c for (p, _), c in votes.items() if p == x))
    for x, (y, v, tot) in sorted(best.items()):
        print(f'{x:#x}\t{y:#x}\t{v}/{tot}')


if __name__ == '__main__':
    main()
