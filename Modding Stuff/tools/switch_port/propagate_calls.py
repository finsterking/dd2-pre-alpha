"""Grow PC -> Switch function matches through ordered call lists. For every matched pair, the calls of both functions
(in address order, from a linear sweep) are aligned on the calls already matched; between two such anchors, segments
of equal length are paired by position. Repeated until nothing new; a pair is taken when no other candidate competes
for either side. PC bounds come from .pdata, Switch bounds from the Ghidra function starts (sw_funcs.tsv).
Seeds: matches.tsv (col 1 pc, col 2 sw) + align_*.tsv + manual.tsv.
usage: python -X utf8 propagate_calls.py   -> analysis/switch_port/matches_calls.tsv"""
import re, struct, collections, glob
from pathlib import Path
import capstone, pefile

HERE = Path(__file__).resolve().parent
AN = HERE.parents[1] / 'analysis/switch_port'
GAME = HERE.parents[2]


def pc_calls():
    pe = pefile.PE(str(GAME / 'VGDD2.exe'), fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_EXCEPTION']])
    base = pe.OPTIONAL_HEADER.ImageBase
    img = pe.get_memory_mapped_image()
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
    out = {}
    for rf in pe.DIRECTORY_ENTRY_EXCEPTION:
        s, e = rf.struct.BeginAddress, rf.struct.EndAddress
        if base + s in out:
            continue
        calls = []
        for ins in md.disasm(img[s:e], base + s):
            if ins.mnemonic in ('call', 'jmp') and ins.op_str.startswith('0x'):
                t = int(ins.op_str, 16)
                if ins.mnemonic == 'call' or not base + s <= t < base + e:
                    calls.append(t)
        out[base + s] = calls
    return out


def sw_calls():
    b = (AN / 'switch_main_1_7_2.bin').read_bytes()
    starts = sorted({int(l.split('\t')[0], 16) for l in open(AN / 'sw_funcs.tsv')})
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.skipdata = True
    out = {}
    for i, s in enumerate(starts):
        e = starts[i + 1] if i + 1 < len(starts) else s + 0x400
        calls = []
        for ins in md.disasm(b[s:min(e, s + 0x40000)], s):
            if ins.mnemonic in ('bl', 'b') and ins.op_str.startswith('#0x'):
                t = int(ins.op_str[1:], 16)
                if ins.mnemonic == 'bl' or not s <= t < e:
                    calls.append(t)
        out[s] = calls
    return out


def seeds():
    pairs = {}
    for f in [AN / 'matches.tsv', *glob.glob(str(AN / 'align_*.tsv')), AN / 'manual.tsv']:
        if not Path(f).exists():
            continue
        for line in open(f):
            p = line.split('\t')
            if len(p) >= 2 and re.fullmatch(r'(0x)?[0-9a-fA-F]+', p[0].strip()) and re.fullmatch(r'(0x)?[0-9a-fA-F]+', p[1].strip()):
                a, s = int(p[0], 16), int(p[1], 16)
                if a >= 0x140000000:
                    pairs.setdefault(a, s)
    return pairs


def anchors(A, B, known):
    """longest chain of (i, j) with known[A[i]] == B[j], increasing in both"""
    n, m = len(A), len(B)
    if n * m > 400000:
        return []
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            dp[i][j] = max(dp[i + 1][j], dp[i][j + 1], dp[i + 1][j + 1] + 1 if known.get(A[i]) == B[j] else 0)
    out, i, j = [], 0, 0
    while i < n and j < m:
        if known.get(A[i]) == B[j] and dp[i][j] == dp[i + 1][j + 1] + 1:
            out.append((i, j)); i += 1; j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return out


def main():
    P, S = pc_calls(), sw_calls()
    known = seeds()
    print('seeds', len(known))
    for rnd in range(30):
        rev = {v: k for k, v in known.items()}
        votes = collections.Counter()
        for a, s in list(known.items()):
            A, B = P.get(a), S.get(s)
            if not A or not B:
                continue
            anc = [(-1, -1)] + anchors(A, B, known) + [(len(A), len(B))]
            for (i0, j0), (i1, j1) in zip(anc, anc[1:]):
                sa, sb = A[i0 + 1:i1], B[j0 + 1:j1]
                if sa and len(sa) == len(sb):
                    for x, y in zip(sa, sb):
                        if x not in known and y not in rev and x in P and y in S:
                            votes[(x, y)] += 1
        by_pc, by_sw = collections.defaultdict(set), collections.defaultdict(set)
        for x, y in votes:
            by_pc[x].add(y); by_sw[y].add(x)
        new = {x: y for (x, y) in votes if len(by_pc[x]) == 1 and len(by_sw[y]) == 1}
        print('round', rnd, 'new', len(new))
        if not new:
            break
        known.update(new)
    with open(AN / 'matches_calls.tsv', 'w') as f:
        for a, s in sorted(known.items()):
            f.write(f'{a:x}\t{s:x}\n')
    print('total', len(known))


if __name__ == '__main__':
    main()
