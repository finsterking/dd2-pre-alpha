import struct,sdll,pefile,capstone
exe=open(r'I:\Dear Days 2 Modded\VGDD2.exe','rb').read(); epe=pefile.PE(data=exe,fast_load=True)
md=capstone.Cs(capstone.CS_ARCH_X86,capstone.CS_MODE_64)
def eins(rva,back=0):
    o=epe.get_offset_from_rva(rva)
    for i in md.disasm(exe[o:o+16],0x140000000+rva): return f'{i.mnemonic} {i.op_str}'
def ed(rva): return struct.unpack_from('<I',exe,epe.get_offset_from_rva(rva))[0]
def sd(rva,fmt): return struct.unpack_from(fmt,sdll.d,sdll.pe.get_offset_from_rva(rva))
print('== reloc sites (rva, expected dword)')
for i in range(0x1a0//8):
    r,v=sd(0x2d1a20+8*i,'<II'); ok='ok' if ed(r)==v else f'OURS {ed(r):x}'
    # find instruction containing r: try starts r-1..r-8
    ins=None
    for k in range(1,9):
        o=epe.get_offset_from_rva(r-k)
        for j in md.disasm(exe[o:o+16],0x140000000+r-k):
            if j.size>=k+4: ins=f'{j.address:x}: {j.mnemonic} {j.op_str}'
            break
        if ins: break
    print(f'{r:x} {v:#x} {ok:8s} {ins}')
print('== switches')
for i in range(8):
    e=0x2c8ac0+0x20*i; nm,=sd(e,'<Q'); a,b,c,dd=sd(e+8,'<IIII')
    print(sdll.strat(nm-sdll.B), hex(a),hex(b),hex(c),hex(dd), eins(a))
print('== pitch'); print([hex(x) for x in sd(0x2c8a70,'<7I')])
for x in sd(0x2c8a70,'<7I'): print(hex(x),eins(x))
