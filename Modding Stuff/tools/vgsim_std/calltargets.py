"""calltargets.py N M ... : functions called right after `mov edx, N` for EVERY N given (the first call within 5
instructions); prints the call targets common to all values, with their sites. Finds "f(x, kind)" style functions."""
import sys, subprocess, os, re, collections
RE = r"I:/Dear Days 2 Modded/Modding Stuff/upstream/VGDD2-Fan-Mod/re"
os.environ["VGDD2_EXE"] = "I:/Dear Days 2 Modded/VGDD2.exe"


def vgre(*a):
    return subprocess.run([sys.executable, "-E", "-X", "utf8", os.path.join(RE, "vgre.py"), *a], cwd=RE,
                          capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


per = []
for v in sys.argv[1:]:
    n = int(v, 0)
    t = collections.defaultdict(list)
    for l in vgre("find", "BA %02X %02X 00 00" % (n & 0xFF, n >> 8)).splitlines():
        if not re.match(r"^14[0-9a-f]{7} ", l) or "ptr [" in l:
            continue
        h = l.split()[0]
        m = re.search(r"call\s+(0x14[0-9a-f]{7})", vgre("dis", "-n", "5", "0x" + h))
        if m:
            t[m.group(1)].append(h)
    per.append(t)
common = set(per[0])
for t in per[1:]:
    common &= set(t)
for c in sorted(common):
    print(c, " | ".join(",".join(t[c][:4]) for t in per))
