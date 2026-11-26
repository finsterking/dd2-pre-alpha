"""Match PC functions to Switch functions from the Ghidra exports (ExportFuncs.java).
Seeds: strings referenced by exactly one function in each build. Then spreads along the call graph.
usage: switch_port_propagate.py pc_funcs.tsv sw_funcs.tsv VGDD2.exe pc_addrs.txt out.tsv"""
import sys, collections, bisect, pefile

def load(path):
    fs = {}
    for line in open(path, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) < 7: continue
        e = int(p[0], 16)
        calls = [int(x, 16) for x in p[3].split(',') if x]
        fs[e] = dict(n=int(p[1]), ind=int(p[2]), calls=calls, consts=[x for x in p[4].split(',') if x],
                     strs=[s for s in p[5].split('\x01') if s])
    for f in fs.values(): f['calls'] = [c for c in f['calls'] if c in fs]
    callers = collections.defaultdict(set)
    for e, f in fs.items():
        for c in f['calls']: callers[c].add(e)
    return fs, callers

def uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x not in seen: seen.add(x); out.append(x)
    return out

def unique_key(fs, keyf):
    m = collections.defaultdict(list)
    for e, f in fs.items():
        for k in keyf(f): m[k].append(e)
    return {k: v[0] for k, v in m.items() if len(v) == 1}

def main():
    pc, pc_callers = load(sys.argv[1]); sw, sw_callers = load(sys.argv[2])
    m, back, why = {}, {}, {}
    def accept(props, tag):
        # keep proposals that are the single best choice from both sides
        best_f, best_g = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
        for (f, g), v in props.items(): best_f[f][g] += v; best_g[g][f] += v
        added = 0
        for f, c in best_f.items():
            if f in m: continue
            top = c.most_common(2); g = top[0][0]
            if g in back or (len(top) > 1 and top[1][1] == top[0][1]): continue
            t2 = best_g[g].most_common(2)
            if t2[0][0] != f or (len(t2) > 1 and t2[1][1] == t2[0][1]): continue
            m[f] = g; back[g] = f; why[f] = tag; added += 1
        return added

    # seeds: unique strings
    ps, ss = unique_key(pc, lambda f: set(f['strs'])), unique_key(sw, lambda f: set(f['strs']))
    props = collections.Counter()
    for s, f in ps.items():
        if s in ss and len(s) >= 6: props[(f, ss[s])] += 1
    print('string seeds', accept(props, 'string'))
    # seeds: unique sets of mid-size constants (cross-compiler stable enough when 3+ distinct values)
    sig = lambda f: [frozenset(c for c in f['consts'] if 3 <= len(c) <= 4)] if len({c for c in f['consts'] if 3 <= len(c) <= 4}) >= 3 else []
    pk, sk = unique_key(pc, sig), unique_key(sw, sig)
    props = collections.Counter({(f, sk[k]): 1 for k, f in pk.items() if k in sk})
    print('constant seeds', accept(props, 'consts'))

    for rnd in range(60):
        props = collections.Counter()
        for f, g in m.items():
            # callees: walk both ordered lists, pair single unknowns sitting between the same known neighbours
            a, b = uniq(pc[f]['calls']), uniq(sw[g]['calls'])
            ua, ub = [x for x in a if x not in m], [y for y in b if y not in back]
            if len(ua) == 1 and len(ub) == 1: props[(ua[0], ub[0])] += 2
            elif ua and len(a) == len(b) and all(m.get(x, y) == y for x, y in zip(a, b)):
                for x, y in zip(a, b):
                    if x not in m and y not in back: props[(x, y)] += 1
            else:
                ia = {x: i for i, x in enumerate(a)}; ib = {y: i for i, y in enumerate(b)}
                for x in ua:
                    i = ia[x]; prev = a[i - 1] if i else None; nxt = a[i + 1] if i + 1 < len(a) else None
                    if prev in m and nxt in m and m[prev] in ib and m[nxt] in ib and ib[m[nxt]] - ib[m[prev]] == 2:
                        y = b[ib[m[prev]] + 1]
                        if y not in back: props[(x, y)] += 1
            # callers: one unknown caller on each side
            ca = [x for x in pc_callers[f] if x not in m]; cb = [y for y in sw_callers[g] if y not in back]
            if len(ca) == 1 and len(cb) == 1: props[(ca[0], cb[0])] += 1
        n = accept(props, 'graph%d' % rnd)
        print('round', rnd, '+%d' % n, 'total', len(m))
        if not n: break

    # engine coverage
    pe = pefile.PE(sys.argv[3], fast_load=True); pe.parse_data_directories(directories=[3])
    IB = pe.OPTIONAL_HEADER.ImageBase
    starts = sorted(pc)
    def func_of(va):
        i = bisect.bisect_right(starts, va) - 1
        return starts[i] if i >= 0 else None
    text = next(s for s in pe.sections if s.Name.startswith(b'.text'))
    lo, hi = IB + text.VirtualAddress, IB + text.VirtualAddress + text.Misc_VirtualSize
    addrs = [int(l, 16) for l in open(sys.argv[4])]
    code = [a for a in addrs if lo <= a < hi]
    efuncs = {func_of(a) for a in code} - {None}
    got = efuncs & set(m)
    print('PC funcs %d, Switch funcs %d, matched %d (%.0f%% of PC)' % (len(pc), len(sw), len(m), 100 * len(m) / len(pc)))
    print('engine functions %d, matched %d (%.0f%%)' % (len(efuncs), len(got), 100 * len(got) / len(efuncs)))
    print('engine code addresses %d, in matched functions %d (%.0f%%)' % (len(code), sum(func_of(a) in m for a in code), 100 * sum(func_of(a) in m for a in code) / len(code)))
    # sanity: instruction-count ratio of matched pairs
    r = sorted(sw[g]['n'] / max(pc[f]['n'], 1) for f, g in m.items())
    print('size ratio sw/pc: p10 %.2f median %.2f p90 %.2f' % (r[len(r) // 10], r[len(r) // 2], r[len(r) * 9 // 10]))
    with open(sys.argv[5], 'w') as w:
        for f in sorted(m): w.write('%x\t%x\t%s\t%d\t%d\t%s\n' % (f, m[f], why[f], pc[f]['n'], sw[m[f]]['n'], 'engine' if f in efuncs else ''))

if __name__ == '__main__': main()
