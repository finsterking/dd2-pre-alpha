"""Move the vintage CPU fighters' retail decks to Easy (user, 2026-11-01). achievement.tbb sec 1, 12 u16:
chara, regulation (2 vintage), ..., [7..10] the deck recipes of the four CPU levels (read by the list builder 0x1401f0230 at
+0xE..+0x14), hardest first: 0 very hard, 1 hard, 2 normal (all three seen by the user), 3 inferred easy.
A one-deck fighter goes to slot 3. Kisato Kuga: 143 (AI 1610) slot 2, 144 (AI 1612, the higher AI number is the easier one in
the standard rows) slot 3. Fighters added by us (Ren, 50) are left alone. Only the slot changes: decks and AI scripts stay. Re-running changes nothing. mods/fighters holds the table:
update_fighters.py may rewrite it, run this again after that. Then quick_install.py --changed fighters.

python -E -X utf8 vintage_cpu_easy.py
"""
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "donor_modtool")]
import tbb  # noqa: E402

TABLE = GAME / "Modding Stuff" / "source" / "mods" / "fighters" / "resources" / "table" / "achievement" / "achievement.tbb"
BACKUP = HERE.parents[1] / "output" / "backups" / "before_vintage_cpu_easy_20261101"
FIRST_OURS = 47


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    if not (BACKUP / TABLE.name).exists():
        shutil.copyfile(TABLE, BACKUP / TABLE.name)
    t = tbb.Tbb(TABLE.read_bytes())
    moved = 0
    for k, r in enumerate(t.sections[1].rows):
        f = list(struct.unpack("<12H", r))
        if f[1] != 2 or f[0] >= FIRST_OURS:
            continue
        decks = [v for v in f[7:11] if v]
        new = [0] * (4 - len(decks)) + decks
        if new != f[7:11]:
            print("character", f[0], f[7:11], "->", new)
            f[7:11] = new
            t.sections[1].rows[k] = struct.pack("<12H", *f)
            moved += 1
    TABLE.write_bytes(t.build())
    print(moved, "rows moved; backup", BACKUP)


if __name__ == "__main__":
    main()
