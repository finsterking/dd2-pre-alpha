"""ctx.py ADDR[:before[:after]] ... : compact context around an address of the exe (via vgre func dumps, cached)."""
import sys, subprocess, os, re
S = os.path.dirname(os.path.abspath(__file__))
RE = r"I:/Dear Days 2 Modded/Modding Stuff/upstream/VGDD2-Fan-Mod/re"
os.environ["VGDD2_EXE"] = "I:/Dear Days 2 Modded/VGDD2.exe"
cache = {}
def func(addr):
    p = os.path.join(S, "f_%x.txt" % addr)
    for k, v in cache.items():
        if any(l.startswith("%x" % addr) for l in v): return v
    subprocess.run([sys.executable, "-E", "-X", "utf8", os.path.join(RE, "vgre.py"), "func", hex(addr), "-o", p], cwd=RE, capture_output=True)
    v = [l.strip() for l in open(p, encoding="utf-8", errors="replace")]
    cache[addr] = v
    return v
BORING = re.compile(r"g_game|cmovne r|lea r\w+, \[r\w+ \+ 0x(6b0|d80|260)\]|^\w+  (xor e\w+, e\w+|test r\w+, r\w+|nop|int3)|xor ecx, ecx$")
for a in sys.argv[1:]:
    parts = a.split(":"); addr = int(parts[0], 16)
    before = int(parts[1]) if len(parts) > 1 else 14; after = int(parts[2]) if len(parts) > 2 else 2
    v = func(addr)
    i = next((k for k, l in enumerate(v) if l.startswith("%x" % addr)), None)
    print("==", hex(addr))
    if i is None: print("  not found"); continue
    for l in v[max(0, i - before): i + after + 1]:
        if BORING.search(l): continue
        l = re.sub(r"\s{2,};", " ;", l); l = re.sub(r"(qword|dword|word|byte) ptr ", lambda m: m.group(1)[0] + ":", l)
        print(" ", l[3:] if l[:3] == "140" else l)
