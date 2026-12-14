"""2026-12-11 (user: "the slowest part of the process is unziping the files"): the author's download zips -> our build base in
one step, no hand unzip and no second full copy. 7-Zip extracts every part (his parts are mostly STORED: a plain copy, which
Explorer does file by file and far slower), then the package.json manifest check (size + crc32) that build_base_13_5_x ran.

    python -E -X utf8 author_base_from_zips.py [ZIP_FOLDER] [--out PARENT]
      ZIP_FOLDER  default I:\\Dear Days 2 Author Package\\Dear Days 2 Author Package Zips (VGDD2-Fan-Mod-<ver>[-partNofM].zip)
      --out       default I:\\Dear Days 2 Author Package\\Tester Pack -> <PARENT>\\_build_base_<ver>
exit 0 = base ready and checked, 1 = a bad file, 2 = usage / missing parts. Nobody installs from the base."""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zlib
from pathlib import Path

SEVEN = r"C:\Program Files\7-Zip\7z.exe"
argv = sys.argv[1:]
if "--out" in argv:
    i = argv.index("--out"); out_arg = argv[i + 1]; del argv[i:i + 2]
else:
    out_arg = None
args = [a for a in argv if not a.startswith("--")]
zips_dir = Path(args[0] if args else r"I:\Dear Days 2 Author Package\Dear Days 2 Author Package Zips")
out_parent = Path(out_arg or r"I:\Dear Days 2 Author Package\Tester Pack")

parts = {}
for z in zips_dir.glob("VGDD2-Fan-Mod-*.zip"):
    m = re.fullmatch(r"VGDD2-Fan-Mod-(.+?)(?:-part(\d+)of(\d+))?\.zip", z.name)
    if m and "update-from" not in z.name:
        parts.setdefault(m.group(1), []).append((int(m.group(2) or 1), int(m.group(3) or 1), z))
if len(parts) != 1:
    print(f"want the zips of ONE version in {zips_dir}, found {sorted(parts) or 'none'}"); sys.exit(2)
ver, got = next(iter(parts.items()))
got.sort()
if [n for n, _, _ in got] != list(range(1, got[0][1] + 1)):
    print(f"{ver}: parts {[n for n, _, _ in got]} of {got[0][1]}: missing parts"); sys.exit(2)

base = out_parent / f"_build_base_{ver}"
tmp = out_parent / f"_unzip_{ver}"
if base.exists():
    print(f"{base} exists: delete or rename it first (nothing changed)"); sys.exit(2)
shutil.rmtree(tmp, ignore_errors=True)
t0 = time.time()
for n, total, z in got:
    r = subprocess.run([SEVEN, "x", str(z), f"-o{tmp}", "-y", "-bso0", "-bsp0"])
    if r.returncode:
        print(f"7-Zip failed on {z.name} (rc {r.returncode})"); sys.exit(1)
    print(f"part {n}/{total} {z.name}: {time.time() - t0:.0f} s", flush=True)
top = tmp / f"VGDD2-Fan-Mod-{ver}"            # his zips hold one top folder
if not (top / "data" / "package.json").exists():
    print(f"no {top.name}\\data\\package.json after the unzip"); sys.exit(1)
top.rename(base)
shutil.rmtree(tmp, ignore_errors=True)

pkg = json.loads((base / "data" / "package.json").read_text(encoding="utf-8"))
if pkg["version"] != ver:
    print(f"package.json says {pkg['version']}, the zips say {ver}"); sys.exit(1)
bad = 0
for p, (size, crc) in pkg["files"].items():
    f = base / p
    if not f.exists() or f.stat().st_size != size:
        bad += 1; print("BAD (missing / size):", p); continue
    if size <= 256 << 20:
        c = 0
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 22), b""):
                c = zlib.crc32(chunk, c)
        if c != crc:
            bad += 1; print("BAD crc:", p)
print(f"{base.name}: version {pkg['version']} tag {pkg['tag']}, manifest {len(pkg['files'])} files, {bad} bad, "
      f"{time.time() - t0:.0f} s in all")
sys.exit(1 if bad else 0)
