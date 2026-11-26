"""Donor DZ-BT12.0.1 card data on I: (2026-11-14; the engine part is adopt_donor_bt12_0_1.py = our 10.6.164).

  gunits   deck builder G unit rule (their modtool.gunit_updates, spec "gunit_ride_deck"): Enma Stealth Rogue, Mujinlord
           DZ-BT12/001 (18201) joins D-SS09/018's row, Draganger Ogma DZ-BT12/011 (18211) D-SS10/018's (the printings pass by
           card name). Written as mods/shared/resources/table/menu/deck_menu/deck_menu.tbb (build_presets SHARED_ORDER).
  caezar   patches/caezar_silhouette_ride.json: Caezar, Silhouette D-BT11/077 #0 is rode upon by any grade 3 "Silhouette"
           (event 0x500ad, name part 95), as retail replacement row 22 in every preset + the live cache, hash + size pinned
           in the loader source (as add_daiyusha_printings.py). Printed text is NOT changed: retail card text has no override.
Then quick_install.py --changed shared rebuilds the presets and the loader. The game must be closed.

python -E -X utf8 add_dzbt12_0_1_cards.py
"""
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = HERE.parents[2]
PACKAGE = WORK / "references" / "donor_dzbt12_0_1"
sys.path.insert(0, str(PACKAGE / "source"))           # their modtool: gunit_updates, patch_rows (12.0.1)
import abilities  # noqa: E402
import modtool  # noqa: E402

ML = GAME / "modloader"
ROW = 0x1BE8
DECK_MENU = GAME / "mods" / "shared" / "resources" / "table" / "menu" / "deck_menu" / "deck_menu.tbb"
GUNITS = [(18201, "D-SS09/018"), (18211, "D-SS10/018")]
BACKUP = WORK / "output" / "backups" / "before_dzbt12_0_1_cards"


def gunits(arc):
    """Their gunit_updates for each card, on one table: the card id goes into the free slot of the row holding the G unit."""
    tab = modtool.load_table(arc, arc.by_path(modtool.GUNIT_TABLE))
    rows = [list(struct.unpack("<4I", r)) for r in tab.sections[1].rows]
    ids = {m[4:24].split(b"\0")[0].decode(): struct.unpack_from("<I", m, 0)[0] for m in modtool.master_rows(arc)}
    for cid, code in GUNITS:
        i = next(k for k, r in enumerate(rows) if ids[code] in r)
        if cid not in rows[i]:
            rows[i][rows[i].index(0)] = cid
        print(f"G unit row {i}: ride deck {struct.unpack('<4I', tab.sections[0].rows[i])} -> G units {rows[i]}")
    if 18201 not in rows[2] or 18211 not in rows[3]:
        raise SystemExit(f"deck_menu rows not as expected: {rows[:6]}")
    tab.sections[1].rows = [struct.pack("<4I", *r) for r in rows]
    DECK_MENU.parent.mkdir(parents=True, exist_ok=True)
    DECK_MENU.write_bytes(tab.build())
    print("deck_menu.tbb ->", DECK_MENU)


def caezar(arc):
    patch = json.loads((PACKAGE / "data" / "patches" / "caezar_silhouette_ride.json").read_text(encoding="utf-8"))
    (cid, (path, rows, code)), = modtool.patch_rows(arc, patch).items()
    row = next(r for r in rows if abilities.get(r, "index") == 0)
    f = abilities.decode(row)
    if code != "D-BT11/077" or f["triggers[0].event"] != 0x500AD or f["triggers[0].filter_value"] != 95 or len(row) != ROW:
        raise SystemExit(f"Caezar row not as expected: {code} {f.get('triggers[0].event')}")
    live = ML / "cache" / "runtime" / "donor_v30_retail_replacements.bin"
    old = live.read_bytes()
    n_old = len(old) // ROW
    keys = {old[k:k + 8] for k in range(0, len(old), ROW)}
    if len(old) % ROW or row[:8] in keys:
        raise SystemExit("replacement file has an odd size, or Caezar #0 is in it already")
    old_sha, blob = hashlib.sha256(old).hexdigest(), old + row
    sha = hashlib.sha256(blob).hexdigest()
    cpp = ML / "native" / "dd2_modloader.cpp"
    s = cpp.read_bytes().decode("utf-8")
    pin = f"g_donor_retail_replacements.size != {n_old} * 0x1BE8"
    if s.count(old_sha) != 1 or s.count(pin) != 1:
        raise SystemExit("loader source: the retail replacement pin is not where expected")
    files = list((ML / "presets").glob("*/cache/runtime/donor_v30_retail_replacements.bin")) + [live]
    if any(p.read_bytes() != old for p in files):
        raise SystemExit("a preset's replacement file differs from the live one")
    BACKUP.mkdir(parents=True, exist_ok=True)
    (BACKUP / "donor_v30_retail_replacements.bin").write_bytes(old)
    shutil.copyfile(cpp, BACKUP / "dd2_modloader.cpp")
    cpp.write_bytes(s.replace(old_sha, sha).replace(pin, f"g_donor_retail_replacements.size != {n_old + 1} * 0x1BE8").encode("utf-8"))
    for p in files:
        p.write_bytes(blob)
    print(f"Caezar D-BT11/077 #0 (id {cid}) = retail replacement row {n_old + 1}: {len(files)} files, sha {sha[:16]}")


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        raise SystemExit("Close the game first.")
    modtool.set_home(tempfile.mkdtemp(prefix="dzbt12_0_1_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)            # the loader never edits app\data.lpkg: pristine
    gunits(arc)
    caezar(modtool.Archive(modtool.APP_DIR))


if __name__ == "__main__":
    main()
