"""Donor DZ-BT13.0.5 (2026-11-28, ids-sprites; author first): our promo DZ-BT13/088 Durable Pacifist (18701, sets/pr) is HIS
DZ-BT13/088 (21288); ours left the add-on. The REAL save gets his id: every slot's collection + deck slots and each slot's deck
library (save_convert_230.convert_slot: backup, library checksum). Game closed; a second run is refused (marker
converted_ids_1303.txt next to SAVELOAD). Run as step 0b of the 1.8.28-T install, with the other save_convert_* steps.
The add-on ships the same move (id_move_sets tag "1303") for testers' saves.

python -E -X utf8 save_convert_1303.py [--dry-run]
"""
import os
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import save_convert_230 as sc  # noqa: E402

MOVES = {18701: 21288}
MARK = sc.SAVE.parent / "converted_ids_1303.txt"


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    if MARK.exists() and not sc.DRY:
        sys.exit(f"already converted ({MARK.read_text(encoding='utf-8').strip()}): not run twice")
    keep = sc.WORK / "output" / "backups" / f"save_convert_1303_{time.strftime('%Y%m%d_%H%M%S')}"
    if sc.DRY:
        keep = Path(os.environ.get("TEMP", ".")) / "save_convert_1303_dry"
    print(f"{len(MOVES)} ids (18701 -> 21288); backup {keep}")
    for slot in range(10):
        line = sc.convert_slot(slot, MOVES, keep)
        if line:
            print(("DRY RUN " if sc.DRY else "") + line)
    if not sc.DRY:
        MARK.write_text(f"{time.strftime('%Y-%m-%d %H:%M')} 18701 -> 21288, backup {keep}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
