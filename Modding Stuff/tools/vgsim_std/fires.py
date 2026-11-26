"""fires.py EVENT ... : the places of the exe that fire an event number: every `mov edx, N` (BA imm32) followed within
a few instructions by a call of fire_event 0x140313080 / fire_event_source 0x140312ed0 / event_core_walk."""
import sys, subprocess, os, re
RE = r"I:/Dear Days 2 Modded/Modding Stuff/upstream/VGDD2-Fan-Mod/re"
os.environ["VGDD2_EXE"] = "I:/Dear Days 2 Modded/VGDD2.exe"


def vgre(*a):
    return subprocess.run([sys.executable, "-E", "-X", "utf8", os.path.join(RE, "vgre.py"), *a], cwd=RE,
                          capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


for ev in sys.argv[1:]:
    n = int(ev, 0)
    pat = "BA %02X %02X 00 00" % (n & 0xFF, n >> 8)
    hits = [l.split()[0] for l in vgre("find", pat).splitlines() if re.match(r"^14[0-9a-f]{7} ", l) and "ptr [" not in l]
    print("== event", n, len(hits), "immediates")
    for h in hits:
        d = vgre("dis", "-n", "7", "0x" + h)
        if re.search(r"fire_event|event_core_walk|0x140313080|0x140312ed0", d):
            where = next((l for l in vgre("find", pat).splitlines() if l.startswith(h)), h)
            print("  ", " ".join(where.split()[:2]))
