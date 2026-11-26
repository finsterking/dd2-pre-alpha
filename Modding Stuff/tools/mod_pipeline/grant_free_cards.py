"""Give the save the free copies of mod cards it does not own yet (the deck editor drops cards you do not own). Only adds missing cards: owned counts are never changed.
Copies = each card's "copies" in mods/*/data/cards.json; tokens (copies 0) are skipped. Backs the save up first. The game must be closed.

python -E -X utf8 grant_free_cards.py [--dry-run]
"""
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import savedata  # noqa: E402


def main():
    dry = "--dry-run" in sys.argv
    if not dry and b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    paths = savedata.save_paths(0)
    save = savedata.SaveFile(paths[0])
    owned = {r[1] for r in save.collection()}
    on = json.loads((GAME / "modloader" / "set_mods.json").read_text(encoding="utf-8-sig"))
    added = 0
    for mod, enabled in on.items():
        f = GAME / "mods" / mod / "data" / "cards.json"
        if not enabled or not f.exists():
            continue
        new = [c for c in json.loads(f.read_text(encoding="utf-8-sig")) if c["copies"] > 0 and c["card_id"] not in owned]
        if new:
            print(mod, len(new), "cards to add")
        if not dry:
            for c in new:
                save.set_card(c["card_id"], c["copies"])
        added += len(new)
    if dry or not added:
        print(added, "cards missing" + (" (dry run, nothing written)" if dry else ""))
        return
    backup = GAME / "Modding Stuff" / "output" / "backups" / f"save_before_grant_{time.strftime('%Y%m%d_%H%M%S')}"
    backup.mkdir(parents=True)
    for p in paths:
        shutil.copy2(p, backup / os.path.basename(p))
    data = save.to_bytes()
    for p in paths:
        with open(p + ".tmp", "wb") as out:
            out.write(data)
        os.replace(p + ".tmp", p)
    print(added, "cards added; save backed up to", backup)


if __name__ == "__main__":
    main()
