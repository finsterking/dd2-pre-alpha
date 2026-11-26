"""Side-by-side disassembly for the Switch code port: PC VGDD2.exe (x64, addresses 0x140000000+) and the Switch 1.7.2
main NSO (ARM64, offsets from the module base, as in Ghidra / exlaunch InstallAtOffset).
usage: python -X utf8 xdis.py pc 0x1401197f0 [count]
       python -X utf8 xdis.py sw 0x322a70 [count]"""
import sys
from pathlib import Path
import capstone

GAME = Path(__file__).resolve().parents[3]
SW_BIN = GAME / 'Modding Stuff/analysis/switch_port/switch_main_1_7_2.bin'
_pe = _sw = None


def pc_bytes(va, n):
    global _pe
    if _pe is None:
        import pefile
        _pe = pefile.PE(str(GAME / 'VGDD2.exe'), fast_load=True)
    return _pe.get_data(va - _pe.OPTIONAL_HEADER.ImageBase, n)


def sw_bytes(off, n):
    global _sw
    if _sw is None:
        _sw = SW_BIN.read_bytes()
    return _sw[off:off + n]


def dis(kind, addr, count=40):
    if kind == 'pc':
        md, data = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64), pc_bytes(addr, count * 15)
    else:
        md, data = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM), sw_bytes(addr, count * 4)
    return [(i.address, i.mnemonic, i.op_str) for _, i in zip(range(count), md.disasm(data, addr))]


if __name__ == '__main__':
    k, a = sys.argv[1], int(sys.argv[2], 16)
    for ad, m, o in dis(k, a, int(sys.argv[3]) if len(sys.argv) > 3 else 40):
        print(f'{ad:#x}  {m} {o}')
