import struct,pefile,capstone,sys
exe=open(r'I:\Dear Days 2 Modded\VGDD2.exe','rb').read(); pe=pefile.PE(data=exe,fast_load=True)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64); md.skipdata=True
B=0x140000000
def o(r): return pe.get_offset_from_rva(r)
def dis(lo,n,out):
    for i,ins in enumerate(md.disasm(exe[o(lo):o(lo)+n*10],B+lo)):
        if i>=n: break
        print(f'  {ins.address-B:x}: {ins.mnemonic} {ins.op_str}',file=out)
        if ins.mnemonic in('jmp','ret') : break
SW=[('build',0x1c7ea7,0x1c80e0),('count',0x1c8463,0x1c84e4),('owned',0x1c8f74,0x1c9158),('select',0x1c9967,0x1c9cf4),('grid',0x1ca2ef,0x1cb358),('preview',0x1cb5d2,0x1cb868),('detail',0x1cbb3f,0x1cc424),('frame',0x1cd3f7,0x1cd524)]
out=open('switches.asm','w')
for n,cmp,tab in SW:
    tg=[struct.unpack_from('<i',exe,o(tab)+4*i)[0] for i in range(8)]
    print(n,'targets',[hex(t) for t in tg])
    print(f'=== {n} cmp {cmp:x} table {tab:x}',file=out)
    dis(cmp-0x30,20,out)
    for i,t in enumerate(tg):
        print(f'-- case {i} @ {t:x}',file=out); dis(t,40,out)
