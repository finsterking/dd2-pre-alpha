"""Build every EB06 / EB09 spec in memory, one by one, and list each failure (the donor tool stops at the first one).

python -E -X utf8 dry_check.py [CODE ...]
"""
import contextlib
import io
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE.parents[2] / "tools" / "ro_modtool.py"
sys.path.insert(0, str(HERE))
from hand_encodings import EXTRA_PARTS  # noqa: E402

fails = 0
for path in sorted((HERE.parent / "cards").glob("*/*.json")):
    spec = json.loads(path.read_text(encoding="utf-8"))
    if sys.argv[1:] and spec["code"] not in sys.argv[1:]:
        continue
    if spec.get("_printing_of"):
        continue
    if not any(a.get("_hand") for a in spec["abilities"]):
        continue
    r = subprocess.run([sys.executable, "-E", "-X", "utf8", str(TOOL), "build-card", str(path)], capture_output=True, text=True, encoding="utf-8")
    out = (r.stdout + r.stderr).strip().splitlines()
    if r.returncode or any("warn" in x.lower() for x in out):
        fails += 1
        print(spec["code"], r.returncode, " | ".join(x for x in out if "warn" in x.lower() or r.returncode)[:400])
print("checked,", fails, "with problems")
