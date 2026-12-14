"""Build an upstream PR branch's engine (his build line, through make_addon_engine.build) and run the engine self test
(selftest.exe on the retail exe), as make_upstream_bt16.check_engine. python -E -X utf8 pr_engine_check.py WORKTREE OUT_NAME"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
sys.path.insert(0, str(WORK / "tools" / "addon"))
import make_addon_engine as mae  # noqa: E402

src = Path(sys.argv[1]) / "engine"
out = WORK / "output" / sys.argv[2]
if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
build_src = out / "src"
shutil.copytree(src, build_src, ignore=shutil.ignore_patterns("*.obj", "*.exp", "*.lib", "*.dll", "build"))
mae.build(build_src, out)
log = out / "selftest.log"
subprocess.run([str(WORK / "output" / "addon" / "engine" / "selftest.exe"), str(out / "dinput8.dll"), str(GAME / "VGDD2.exe"), str(log)],
               capture_output=True)
text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
fails = [ln for ln in text.splitlines() if "FAIL" in ln and "net: room link" not in ln]   # the room link probe needs the network
summary = [ln for ln in text.splitlines() if "self test" in ln.lower() and ("failed" in ln or "checks" in ln)]
print("\n".join(summary[-3:]) or "(no summary line)")
for ln in fails[:30]:
    print("  ", ln)
print("ENGINE:", "PASS" if text and not fails else "FAIL")
sys.exit(0 if text and not fails else 1)
