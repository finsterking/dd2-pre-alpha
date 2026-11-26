"""Own every card: each card of the game and of the mods that are on (modloader/cache/runtime/card_registry.bin) gets at
least max(4, its deck limit) copies in the save's collection (SV_000.dat + .dat2). Counts are only raised, never lowered;
tokens and markers (codes with /T, types 0 3 23 28 31) are left out. The save is backed up first. The game must be closed.
A mod turned on later (or a new set) needs another run.

python -E -X utf8 unlock_all_cards.py [--dry-run]
"""
import datetime
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "deck_import"), str(HERE.parent / "donor_modtool")]
import decklog_import as dl  # noqa: E402
import savedata  # noqa: E402

TOKEN_TYPES = {0, 3, 23, 28, 31}
TOKEN_CODE = re.compile(r"/T\d", re.I)
BACKUPS = GAME / "Modding Stuff" / "output" / "backups"


def main():
    dry = "--dry-run" in sys.argv
    if not dry and b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close Vanguard Dear Days 2 first: the game writes the save while it runs.")
    db = dl.CardDB(GAME)
    want = {c.id: max(4, min(c.limit or 4, 255)) for c in db.cards.values()
            if c.type not in TOKEN_TYPES and not TOKEN_CODE.search(c.code)}
    paths = savedata.save_paths(0)
    save = savedata.SaveFile(paths[0])
    have = {r[1]: r[2] for r in save.collection()}
    todo = {cid: n for cid, n in want.items() if have.get(cid, 0) < n}
    new = sum(1 for cid in todo if cid not in have)
    print(f"{len(want)} cards; owned now {len(have)} records; {len(todo)} to raise ({new} new, {len(todo) - new} more copies)")
    if dry or not todo:
        return
    backup = BACKUPS / ("save_before_unlock_all_" + datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    backup.mkdir(parents=True, exist_ok=True)
    for p in paths:
        if os.path.exists(p):
            shutil.copy2(p, backup)
    for cid, n in sorted(todo.items()):
        save.set_card(cid, n)
    data = save.to_bytes()
    for p in paths:
        with open(p + ".tmp", "wb") as f:
            f.write(data)
        os.replace(p + ".tmp", p)
    check = {r[1]: r[2] for r in savedata.SaveFile(paths[0]).collection()}
    short = [cid for cid, n in want.items() if check.get(cid, 0) < n]
    print(f"done: {len(check)} records in the collection, {len(short)} short; previous save in {backup}")


if __name__ == "__main__":
    main()
