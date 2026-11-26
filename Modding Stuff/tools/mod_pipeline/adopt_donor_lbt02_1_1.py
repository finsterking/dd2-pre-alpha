"""Donor package DZ-LBT02.1.1 (2026-11-08, tag dd2fan.52, their engine 10.6.73; reference references/donor_dzlbt02_1_1).
Fixes: Hop Lop Heart Rocclark DZ-LBT02/011 + FFR11 + SR11 (call select last), Minimum Tree Adobaera DZ-LBT02/089 (call select
last), Iron Emperor Dragon Gargrex D-PR/1248 (retire condition), Temporal Fist Dragon Crowind DZ-BT11/005 (engine only:
dzbt11_e5.c request copy, merged into mods/shared/native as 10.6.104). This script: the 5 changed specs -> sets/ and their
ability rows spliced into mods/dzlbt02 and mods/pr (splice_card_rows.py). Game closed; quick_install.py --changed after.

python -E -X utf8 adopt_donor_lbt02_1_1.py DOWNLOADS_PACKAGE_DATA_CARDS_DIR
"""
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
CHANGED = {"dzlbt02": ["011_hop_lop_heart_rocclark", "089_minimum_tree_adobaera", "FFR11_hop_lop_heart_rocclark",
                       "SR11_hop_lop_heart_rocclark"], "pr": ["1248_iron_emperor_dragon_gargrex"]}


def main():
    src = Path(sys.argv[1])            # the author's data/cards folder WITH art (the references copy has none)
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    specs = []
    for sset, names in CHANGED.items():
        for n in names:
            dest = WORK / "sets" / sset / "cards" / f"{n}.json"
            if not dest.exists():
                raise SystemExit(f"{dest} missing")
            shutil.copyfile(src / f"{n}.json", dest)
            specs.append(str(src / f"{n}.json"))
    subprocess.run([sys.executable, "-E", "-X", "utf8", str(HERE / "splice_card_rows.py"), "--why",
                    "donor DZ-LBT02.1.1 fix (2026-11-08)", *specs], check=True)


if __name__ == "__main__":
    main()
