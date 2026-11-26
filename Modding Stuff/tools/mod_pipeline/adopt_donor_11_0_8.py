"""Donor package DZ-BT11.0.8 (their engine 10.6.38-40, ours 10.6.47). The package is read only, install.exe is never run.
Engine hunks were merged by hand first (references/donor_dzbt11_0_8, backup output/backups/before_donor_11_0_8). This takes the changed
DZ-BT11 specs (Ad Vorefront family and Splashy Outstander abilities; the rest are notes), rebuilds mods/dzbt11 and mods/pr from the package,
builds and pins the engines, then the live preset. No new cards, so no free card grant. The game must be closed.

python -E -X utf8 adopt_donor_11_0_8.py ENGINE_DIR
"""
import glob
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
PY = [sys.executable, "-E", "-X", "utf8"]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT11.0.8\VGDD2-Fan-Mod-DZ-BT11.0.8")


def specs():
    """Copy a package spec over ours when they differ. A difference in anything but abilities and notes stops the run."""
    new = {}
    for f in glob.glob(str(PACKAGE / "data" / "cards" / "**" / "*.json"), recursive=True):
        d = json.load(open(f, encoding="utf-8"))
        if isinstance(d, dict) and d.get("code"):
            new[d["code"]] = (f, d)
    changed = []
    for f in glob.glob(str(WORK / "sets" / "dzbt11" / "cards" / "*.json")):
        d = json.load(open(f, encoding="utf-8"))
        source, theirs = new[d["code"]]
        keys = {k for k in set(d) | set(theirs) if d.get(k) != theirs.get(k)}
        if not keys:
            continue
        if keys - {"abilities", "_engine", "_status", "_test"}:
            raise SystemExit(f"{d['code']}: unexpected change in {keys - {'abilities', '_engine', '_status', '_test'}}")
        shutil.copyfile(source, f)
        changed.append(d["code"])
    print("specs taken:", changed)


def main():
    engine_dir = sys.argv[1]
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    specs()
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    raw = b.read_bytes().decode("utf-8")
    b.write_bytes(raw.replace("VGDD2-Fan-Mod-DZ-BT11.0.6", "VGDD2-Fan-Mod-DZ-BT11.0.8").encode("utf-8"))
    subprocess.run([*PY, str(b), "dzbt11"], cwd=b.parent, check=True)
    subprocess.run([*PY, str(WORK / "sets" / "pr" / "_data" / "build_mod.py"), "1.2.2"], cwd=WORK / "sets" / "pr" / "_data", check=True)
    subprocess.run([*PY, "-c", "import adopt_donor_11_0_5_build as a; a.pr_tile()"], cwd=HERE, check=True,
                   env={**os.environ, "PYTHONPATH": str(HERE)})
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(HERE / "build_engines.ps1"),
                    "-OutputDirectory", engine_dir], check=True)
    subprocess.run([*PY, str(HERE / "install_engines.py"), engine_dir, "v10.6.47: donor DZ-BT11.0.8 (their 10.6.38-40)"], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "make_shared_assets.py")], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "quick_install.py"), "--changed", "dzbt11", "pr", "shared", "fighters"], cwd=HERE, check=True)
    print("ALL DONE")


if __name__ == "__main__":
    main()
