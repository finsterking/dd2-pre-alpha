import re,sys,pefile
dll=open(r'F:\DD2 Super mod\dinput8.dll','rb').read()
exe=open(sys.argv[1],'rb').read()
pe=pefile.PE(data=exe,fast_load=True)
def rva(off):
    for s in pe.sections:
        if s.PointerToRawData<=off<s.PointerToRawData+s.SizeOfRawData: return off-s.PointerToRawData+s.VirtualAddress
# walk strings in the EgAlt pattern region: pattern lines followed by a name
items=[m for m in re.finditer(rb'[\x20-\x7e]{3,}',dll[0x2b4600:0x2b4f10])]
name=None
for m in items:
    s=m.group().decode()
    if re.fullmatch(r'([0-9A-F?]{2} ?)+',s.strip()):
        toks=s.split()
        rx=b''.join(b'.' if t=='??' else re.escape(bytes([int(t,16)])) for t in toks)
        hits=[hex(0x140000000+rva(h.start())) for h in re.finditer(rx,exe,re.S)]
        print(f'{s[:60]:60s} hits={hits[:4]}{"..." if len(hits)>4 else ""}')
    else:
        print('   name:',s)
