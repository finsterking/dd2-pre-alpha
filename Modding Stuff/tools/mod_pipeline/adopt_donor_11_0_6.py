"""Donor package DZ-BT11.0.6: the engine is the same as 11.0.5 (their 10.6.37), only D-PR specs changed (2025 sentinels, Knilfade).
The package is read only, install.exe is never run. Rebuilds mods/pr from it with its filter tile, then the live preset. The game must be closed.

python -E -X utf8 adopt_donor_11_0_6.py
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
PY = [sys.executable, "-E", "-X", "utf8"]


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    b = WORK / "sets" / "dzbt11" / "_data" / "build_mods.py"
    raw = b.read_bytes().decode("utf-8")
    if "VGDD2-Fan-Mod-DZ-BT11.0.5" in raw:
        b.write_bytes(raw.replace("VGDD2-Fan-Mod-DZ-BT11.0.5", "VGDD2-Fan-Mod-DZ-BT11.0.6").encode("utf-8"))
    subprocess.run([*PY, str(WORK / "sets" / "pr" / "_data" / "build_mod.py"), "1.2.1"], cwd=WORK / "sets" / "pr" / "_data", check=True)
    code = "import adopt_donor_11_0_5_build as a; a.pr_tile()"
    subprocess.run([*PY, "-c", code], cwd=HERE, check=True, env={**__import__("os").environ, "PYTHONPATH": str(HERE)})
    subprocess.run([*PY, str(HERE / "make_shared_assets.py")], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "quick_install.py"), "--changed", "pr"], cwd=HERE, check=True)
    subprocess.run([*PY, str(HERE / "grant_free_cards.py")], cwd=HERE, check=True)
    print("ALL DONE")


if __name__ == "__main__":
    main()
