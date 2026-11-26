# Floor estimate: how many engine PC addresses sit in functions anchored by a unique string shared with the Switch build.
import re, sys, struct, bisect, pefile, collections
pc_path, sw_path, addr_path = sys.argv[1:4]
pe = pefile.PE(pc_path, fast_load=True); pe.parse_data_directories(directories=[3])
IB = pe.OPTIONAL_HEADER.ImageBase
img = pe.get_memory_mapped_image()
text = next(s for s in pe.sections if s.Name.startswith(b'.text'))
t0, t1 = text.VirtualAddress, text.VirtualAddress + text.Misc_VirtualSize
funcs = sorted((e.struct.BeginAddress, e.struct.EndAddress) for e in pe.DIRECTORY_ENTRY_EXCEPTION)
fstart = [f[0] for f in funcs]
def func_of(rva):
    i = bisect.bisect_right(fstart, rva) - 1
    return funcs[i][0] if i >= 0 and rva < funcs[i][1] else None

def str_offsets(buf):
    out = collections.defaultdict(list)
    for m in re.finditer(rb'(?<=\x00)[\x20-\x7e]{8,}(?=\x00)', buf): out[m.group()].append(m.start())
    return out
pcs, sws = str_offsets(img), None
sw = open(sw_path, 'rb').read(); sws = str_offsets(sw)
shared = {s for s in pcs if len(pcs[s]) == 1 and len(sws.get(s, ())) == 1}
pc_target = {pcs[s][0]: s for s in shared}; sw_target = {sws[s][0]: s for s in shared}

pc_refs = collections.defaultdict(list)  # string -> PC func rvas
for m in re.finditer(rb'[\x48\x4c]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d]', img[t0:t1]):
    ip = t0 + m.start(); tgt = ip + 7 + struct.unpack_from('<i', img, ip + 3)[0]
    if tgt in pc_target:
        f = func_of(ip)
        if f is not None: pc_refs[pc_target[tgt]].append(f)
sw_refs = collections.defaultdict(list)
code = struct.unpack_from('<%dI' % (0xd4fa20 // 4), sw, 0)
for i, ins in enumerate(code):
    if ins & 0x9F000000 != 0x90000000: continue
    rd = ins & 31; imm = ((ins >> 29) & 3) | (((ins >> 5) & 0x7FFFF) << 2)
    if imm & (1 << 20): imm -= 1 << 21
    page = ((i * 4) & ~0xFFF) + (imm << 12)
    for j in range(i + 1, min(i + 6, len(code))):
        a = code[j]
        if a & 0xFFC00000 == 0x91000000 and (a >> 5) & 31 == rd:
            tgt = page + ((a >> 10) & 0xFFF)
            if tgt in sw_target: sw_refs[sw_target[tgt]].append(i * 4)
            break
anchored = {}
for s, fl in pc_refs.items():
    if len(fl) == 1 and len(sw_refs.get(s, ())) == 1: anchored[fl[0]] = sw_refs[s][0]
print('PC functions', len(funcs), '| shared unique strings', len(shared), '| anchored PC functions', len(anchored))

addrs = [int(l, 16) - IB for l in open(addr_path)]
code_a = [a for a in addrs if t0 <= a < t1]; data_a = [a for a in addrs if not (t0 <= a < t1)]
hit = [a for a in code_a if func_of(a) in anchored]
nofunc = [a for a in code_a if func_of(a) is None]
print('engine addresses', len(addrs), '| in code', len(code_a), '| data/globals', len(data_a))
print('code addresses inside a string-anchored function: %d (%.0f%%)' % (len(hit), 100 * len(hit) / len(code_a)))
print('distinct PC functions touched', len({func_of(a) for a in code_a} - {None}), '| anchored', len({func_of(a) for a in hit}))
# data tables: same 32 bytes found exactly once in the Switch image?
found = blank = 0
for a in data_a:
    b = bytes(img[a:a + 32])
    if len(b) < 32 or b.count(0) > 24: blank += 1; continue
    if sw.count(b) == 1: found += 1
print('data addresses: %d copied tables found on Switch, %d are runtime globals (zero at load), %d other' % (found, blank, len(data_a) - found - blank))
