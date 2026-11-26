"""Daiyusha's rule on its high-rarity printings (donor patches/daiyusha_drive.json, DZ-BT11.0.5 and later): SEC05, FFR11 and SR20 have their own copies of
the ability row, so "all of your vanguards get drive -2" reached only DZ-BT03/011 (adopt_donor_1_10.py daiyusha). Adds them as retail replacement rows 18-20, in every
preset + the live cache, and pins hash + size in the loader source. Printed text is not changed: retail card text has no override here. The game must be closed.
Then quick_install.py --changed shared fighters rebuilds the loader.

python -E -X utf8 add_daiyusha_printings.py
"""
import hashlib
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(TOOLS), str(TOOLS / "donor_modtool")]
import abilities  # noqa: E402
import modtool  # noqa: E402

ML = GAME / "modloader"
ROW = 0x1BE8
OLD_SHA = "c908c93c81eb0b4603725cd097de86dcbe42f0a1590f2502be70d0df358fd32e"
CODES = ("DZ-BT03/SEC05#1", "DZ-BT03/FFR11#1", "DZ-BT03/SR20#1")
TARGET = "steps[0].effects[1].target"
BACKUP = TOOLS.parent / "output" / "backups" / "before_daiyusha_printings"


def key_count(arc, cid, code, row):
    """How many of the card's rows have this row's key (card id, ability index): the loader refuses anything but one."""
    return sum(1 for r in modtool.card_ability_rows(arc, cid, code.split("/")[0]) if r[:8] == row[:8])


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    modtool.set_home(tempfile.mkdtemp(prefix="daiyusha_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    old = (ML / "presets" / "all_off" / "cache" / "runtime" / "donor_v30_retail_replacements.bin").read_bytes()
    if hashlib.sha256(old).hexdigest() != OLD_SHA or len(old) != 17 * ROW:
        raise SystemExit("unexpected retail replacement file")
    keys = {old[k:k + 8] for k in range(0, len(old), ROW)}
    blob = old
    for code in CODES:
        cid, row = modtool.find_ability(arc, code)
        if len(row) != ROW or abilities.decode(row)[TARGET] != 0x210000:
            raise SystemExit(f"{code}: not the expected row")
        new = abilities.put(row, TARGET, 0xD0001)
        if abilities.decode(new)[TARGET] != 0xD0001 or new[:8] != row[:8]:
            raise SystemExit(f"{code}: the patch did not apply")
        if new[:8] in keys or key_count(arc, cid, code, row) != 1 or struct.unpack("<I", row[:4])[0] != cid:
            raise SystemExit(f"{code}: key {struct.unpack('<II', new[:8])} is not unique")
        keys.add(new[:8])
        blob += new
        print(code, "key", struct.unpack("<II", new[:8]))
    sha = hashlib.sha256(blob).hexdigest()
    BACKUP.mkdir(parents=True, exist_ok=True)
    (BACKUP / "donor_v30_retail_replacements.bin").write_bytes(old)
    cpp = ML / "native" / "dd2_modloader.cpp"
    shutil.copyfile(cpp, BACKUP / "dd2_modloader.cpp")
    s = cpp.read_bytes().decode("utf-8")
    if s.count(OLD_SHA) != 1 or s.count("g_donor_retail_replacements.size != 17 * 0x1BE8") != 1:
        raise SystemExit("loader source not as expected")
    cpp.write_bytes(s.replace(OLD_SHA, sha).replace("g_donor_retail_replacements.size != 17 * 0x1BE8",
                                                    "g_donor_retail_replacements.size != 20 * 0x1BE8").encode("utf-8"))
    n = 0
    for f in list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_replacements.bin")) + [ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin"]:
        f.write_bytes(blob)
        n += 1
    print(f"{len(blob) // ROW} rows, {n} files, sha {sha[:16]}")


if __name__ == "__main__":
    main()
