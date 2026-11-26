"""Donor DZ-BT12.3.0 (2026-11-24), the save half of renumber_author_230.py: our G cards in 20000-20999 (G-EB01 ... G-CMB01, +11000,
map = output/backups/renumber_author_230_*/id_map.json) get their new ids in the REAL save: every slot's collection + deck slots and
each slot's deck library. Run it BEFORE his 3.0 installer (it gives his new Monster Strike / DZ-BT12 cards free copies at the old
numbers). Backup first (output/backups/save_convert_230_<time>/), game closed, a second run is refused (marker converted_ids_230.txt).
Independent of the 227 step (disjoint ids, own marker).

python -E -X utf8 save_convert_230.py [--dry-run]
"""
import glob
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent / "donor_modtool")]
import match_donor_numbers as m  # noqa: E402
import savedata  # noqa: E402

DRY = "--dry-run" in sys.argv
SAVE = Path(savedata.SAVE_DIR)
LIB = SAVE.parent / "DeckLibrary"
MARK = SAVE.parent / "converted_ids_230.txt"


def load_map():
    maps = sorted(glob.glob(str(WORK / "output" / "backups" / "renumber_author_230_*" / "id_map.json")))
    if not maps:
        sys.exit("no id_map.json: run renumber_author_230.py first")
    mp = {int(k): v for k, v in json.loads(Path(maps[-1]).read_text(encoding="utf-8")).items()}
    assert mp and all(31241 <= v <= 31965 for v in mp.values()), "unexpected map"
    return mp


def convert_slot(slot, mp, keep):
    base, base2 = savedata.save_paths(slot)
    if not os.path.exists(base):
        return None
    lib = LIB / "library.bin" if slot == 0 else LIB / f"slot{slot:02d}" / "library.bin"
    for p in [base, base2, lib]:
        if os.path.exists(p):
            dst = keep / f"slot{slot}" / os.path.basename(p)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dst)
    save = savedata.SaveFile(base)
    recs = 0
    for off, cid, *_ in save.collection():
        if cid in mp:
            struct.pack_into("<I", save.body, off, mp[cid])
            recs += 1
    decks = sum(m.convert_record(save.body, m.SAVE_OFF + m.REC * s, mp) for s in range(m.SLOTS))
    lib_cards = lib_decks = 0
    b = None
    if lib.exists():
        b = bytearray(lib.read_bytes())
        if b[:4] != b"VGDL" or struct.unpack_from("<I", b, 16)[0] != m.REC:
            raise SystemExit(f"{lib}: unexpected header")
        if m.fnv(bytes(b[:-4])) != struct.unpack_from("<I", b, len(b) - 4)[0]:
            raise SystemExit(f"{lib}: checksum does not match before the change")
        lib_decks = struct.unpack_from("<I", b, 8)[0]
        head = 4 * 9 + 4 * m.SLOTS
        lib_cards = sum(m.convert_record(b, head + (4 + m.REC) * k + 4, mp) for k in range(lib_decks))
        region = bytes(save.body[m.SAVE_OFF:m.SAVE_OFF + m.REC * m.SLOTS + 12])
        struct.pack_into("<I", b, 20, m.fnv(region))
        struct.pack_into("<I", b, len(b) - 4, m.fnv(bytes(b[:-4])))
    if not DRY:
        data = save.to_bytes()
        for p in (base, base2):
            with open(p + ".tmp", "wb") as f:
                f.write(data)
            os.replace(p + ".tmp", p)
        if b is not None:
            with open(str(lib) + ".tmp", "wb") as f:
                f.write(b)
            os.replace(str(lib) + ".tmp", lib)
    return f"slot {slot}: {recs} collection records, {decks} deck cards; library: {lib_decks} decks, {lib_cards} cards"


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    if MARK.exists() and not DRY:
        sys.exit(f"already converted ({MARK.read_text(encoding='utf-8').strip()}): not run twice")
    mp = load_map()
    keep = WORK / "output" / "backups" / f"save_convert_230_{time.strftime('%Y%m%d_%H%M%S')}"
    if DRY:
        keep = Path(os.environ.get("TEMP", ".")) / "save_convert_230_dry"
    print(f"{len(mp)} ids; backup {keep}")
    for slot in range(10):
        line = convert_slot(slot, mp, keep)
        if line:
            print(("DRY RUN " if DRY else "") + line)
    if not DRY:
        MARK.write_text(f"{time.strftime('%Y-%m-%d %H:%M')} {len(mp)} ids, backup {keep}\n", encoding="utf-8")


if __name__ == "__main__":
    main()
