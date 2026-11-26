"""reswr.py: result-list writer call sites -> (type in edx, owning class)."""
import sys, re, subprocess, os
RE = r"I:/Dear Days 2 Modded/Modding Stuff/authors_repo/VGDD2-Fan-Mod/re"
import importlib.util
spec = importlib.util.spec_from_file_location("vgre", RE + "/vgre.py"); vg = importlib.util.module_from_spec(spec); spec.loader.exec_module(vg)
import pefile, capstone, struct
pe = pefile.PE(os.environ["VGDD2_EXE"], fast_load=True); base = pe.OPTIONAL_HEADER.ImageBase
md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
out = {}
for line in open(sys.argv[1]):
    site = int(line.strip(), 16)
    code = pe.get_data(site - 64 - base, 64)
    best = None
    for off in range(0, 40):
        ins = list(md.disasm(code[off:], site - 64 + off))
        if ins and ins[-1].address + ins[-1].size == site:
            for i in ins:
                m = re.match(r"edx, (0x[0-9a-f]+|\d+)$", i.op_str) if i.mnemonic == "mov" else None
                if m: best = int(m.group(1), 0)
            break
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", RE + "/vgre.py", "func", hex(site), "-n", "1"], capture_output=True, text=True, cwd=RE)
    out.setdefault(best, []).append(hex(site))
for k in sorted(out, key=lambda x: (x is None, x)): print(hex(k) if k is not None else None, out[k][:6])
