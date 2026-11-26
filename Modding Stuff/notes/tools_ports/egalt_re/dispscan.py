import re,struct,pefile,capstone
exe=open(r'I:\Dear Days 2 Modded\VGDD2.exe','rb').read(); pe=pefile.PE(data=exe,fast_load=True)
t=[s for s in pe.sections if s.Name.startswith(b'.text')][0]
TD=exe[t.PointerToRawData:t.PointerToRawData+t.SizeOfRawData]; T0=t.VirtualAddress
known=set(int(l.split()[0],16) for l in open('tables.txt') if re.match(r'^[0-9a-f]{6} 0x',l))
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64); md.detail=True
hits=[]
for m in re.finditer(rb'[\x90-\xcf\x00-\xff][\x43\x44]\x00\x00',TD):
    p=m.start(); v=struct.unpack_from('<I',TD,p)[0]
    if not (0x4380<=v<0x4580): continue
    for k in range(2,9):  # instruction start p-k
        s=p-k
        ins=next(md.disasm(TD[s:s+15],0x140000000+T0+s),None)
        if ins and ins.size>=k+4 and ins.disp_offset==k and ins.disp==v:
            hits.append((T0+p,v,f'{ins.address:x}: {ins.mnemonic} {ins.op_str}')); break
for r,v,s in hits:
    if 0x1c7000<=r<0x1ce000 or r in known or 0x36d000<=r<0x374000:
        print(('KNOWN ' if r in known else 'NEW   ')+f'{r:x} {v:#x} {s}')
print(len(hits),'total hits; known',len(known))
