"""Fighters 100+ in mods/ex_fighters: their four layout UI files (adv / status_face / cutin_face / cutin_chara) were built with
CHR<number> one byte longer than the layout's CHRnn, which moved the packed part names and crashed fights in ui_chunk_load
(2026-11-13, Jaime Alcaraz 129; the fix is make_custom_fighter.renamed_gtx, which rebuilds the name blocks for CHR129). This rebuilds just those files with the fixed tool and
appends them to mods/ex_fighters/assets.lpkg.0, then points the index (and assets.lpkg.full, build_skins' unstripped copy) at them:
no 9.5 GB rebuild. Numbers whose rows are not in the index (skinned, build_skins.py) are left to build_skins.py build.
The game must be closed.

python -E -X utf8 patch_fighter_ui.py [NUMBER ...]      (no numbers: every fighter 100+)
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import build_ex_fighters as bex  # noqa: E402
import build_mod_lpkg as lpkgw  # noqa: E402
import build_skins as bs  # noqa: E402
import make_custom_fighter as mcf  # noqa: E402
import make_mod  # noqa: E402


def patch_index(path, new):
    """new: {(h1, h2): (offset, size)} -> rows of the index at `path` that have those hashes point there; returns rows changed."""
    version, parts, rows = bs.read_index(path)
    done = 0
    out = []
    for h1, h2, part, x, off, size in rows:
        if (h1, h2) in new:
            off, size = new[(h1, h2)]
            done += 1
        out.append((h1, h2, part, x, off, size))
    lpkgw.atomic_write(path, lpkgw.lcd1(lpkgw.LCAC_HEADER.pack(b"LCAC", version, len(out), parts) +
                                        b"".join(lpkgw.LCAC_RECORD.pack(*r) for r in out), 6))
    return done


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    index = bs.EX / "assets.lpkg"
    _, _, rows = bs.read_index(index)
    present = {(a, b) for a, b, *_ in rows}
    backup = mcf.WORK / "output" / "backups" / f"before_patch_fighter_ui_{time.strftime('%Y%m%d_%H%M%S')}"
    backup.mkdir(parents=True)
    for name in ("assets.lpkg", "assets.lpkg.full"):
        if (bs.EX / name).exists():
            shutil.copyfile(bs.EX / name, backup / name)
    print("backup", backup)
    mcf.modtool.set_home(tempfile.mkdtemp(prefix="patch_ui_"), str(mcf.GAME))
    arc = mcf.modtool.Archive(mcf.modtool.APP_DIR)
    new = {}
    payload = bs.EX / "assets.lpkg.0"
    with open(payload, "ab") as f:
        only = {int(a) for a in sys.argv[1:]}          # numbers on the command line: just those fighters (any number)
        for key, _, _, number, _, _ in bex.FIGHTERS:
            if (number not in only) if only else number < 100:
                continue
            folder = mcf.WORK / "sets" / "fighters" / key
            spec = json.loads((folder / "fighter.json").read_text(encoding="utf-8"))
            mcf.NUMBER = number
            main_art = mcf.Image.open(folder / "main.png").convert("RGBA")
            art = mcf.art_files(arc, folder, spec, main_art, main_art.crop(tuple(spec["face_box"])))
            kinds = {mcf.fanchars.paths(number)[kind][0] for kind in mcf.KINDS}
            for path in kinds:
                k = tuple(make_mod.path_hash(path.lower()))
                if k not in present:
                    continue
                data = art[path]
                new[k] = (f.tell(), len(data))
                f.write(data)
            print(number, key, sum(1 for p in kinds if tuple(make_mod.path_hash(p.lower())) in present), "files")
            del art, main_art
    # read back what was appended before any index points at it
    with open(payload, "rb") as f:
        for k, (off, size) in new.items():
            f.seek(off)
            if len(f.read(size)) != size:
                sys.exit(f"{k} does not read back: index left as it was")
    print("index rows patched:", patch_index(index, new))
    if (bs.EX / "assets.lpkg.full").exists():
        print("assets.lpkg.full rows patched:", patch_index(bs.EX / "assets.lpkg.full", new))


if __name__ == "__main__":
    main()
