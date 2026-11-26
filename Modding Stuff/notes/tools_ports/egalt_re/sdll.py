# helpers over the Super mod DLL: string xrefs, function bounds (.pdata), disassembly
import re,sys,struct,bisect,pefile,capstone
P=r'F:\DD2 Super mod\dinput8.dll'
d=open(P,'rb').read(); pe=pefile.PE(data=d)
B=pe.OPTIONAL_HEADER.ImageBase
text=[s for s in pe.sections if s.Name.startswith(b'.text')][0]
T0=text.VirtualAddress; TD=d[text.PointerToRawData:text.PointerToRawData+text.SizeOfRawData]
funcs=sorted((e.struct.BeginAddress,e.struct.EndAddress) for e in pe.DIRECTORY_ENTRY_EXCEPTION)
starts=[f[0] for f in funcs]
def func_of(rva):
    i=bisect.bisect_right(starts,rva)-1
    return funcs[i] if i>=0 and funcs[i][0]<=rva<funcs[i][1] else None
def off2rva(o): return pe.get_rva_from_offset(o)
_leas=None
def leas():
    global _leas
    if _leas is None:
        _leas={}
        for m in re.finditer(rb'[\x48\x4c]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d]',TD):
            p=m.start(); disp=struct.unpack_from('<i',TD,p+3)[0]
            tgt=T0+p+7+disp; _leas.setdefault(tgt,[]).append(T0+p)
    return _leas
def xrefs_str(s):
    o=d.find(s.encode()); 
    if o<0: return []
    return leas().get(off2rva(o),[])
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64); md.skipdata=True
def strat(rva):
    try:
        o=pe.get_offset_from_rva(rva); e=d.find(b'\0',o)
        s=d[o:e]
        if 3<=len(s)<200 and all(32<=c<127 or c in (9,10) for c in s): return s.decode()
    except Exception: pass
def dis(lo,hi,out=sys.stdout):
    o=pe.get_offset_from_rva(lo)
    for ins in md.disasm(d[o:o+(hi-lo)],B+lo):
        t=f'{ins.address-B:x}: {ins.mnemonic} {ins.op_str}'
        m=re.search(r'\[rip ([+-]) 0x([0-9a-f]+)\]',ins.op_str)
        if m:
            tgt=ins.address-B+ins.size+(1 if m.group(1)=='+' else -1)*int(m.group(2),16)
            s=strat(tgt); t+=f'   ; {tgt:x}'+(f' "{s[:90]}"' if s else '')
        m=re.match(r'call 0x([0-9a-f]+)',f'{ins.mnemonic} {ins.op_str}')
        if m: t+=f'   ; fn {int(m.group(1),16)-B:x}'
        print(t,file=out)
if __name__=='__main__':
    for s in sys.argv[1:]:
        for x in xrefs_str(s):
            print(s[:50],'xref',hex(x),'func',[hex(v) for v in (func_of(x) or ())])
