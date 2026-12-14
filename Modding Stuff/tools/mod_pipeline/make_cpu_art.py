"""CPU list art for a fan fighter who is a CPU opponent: ui/supply/chr_picture, ui/supply/chara_mini and ui/adv/introduce (intro_char, the only
per-character art retail 1-37 have and Ren did not), which fanchars.py never made because fan fighters were off the CPU list. From Dear Days 1
(read only), its raw TGA files converted to Dear Days 2's 2NBF + DDS (retail form; byte-for-byte copies left the plate blank, 2026-11-01). Added to mods/fighters/assets.lpkg; asset packages are not hash-pinned,
so no preset rebuild. The game must be closed.

python -E make_cpu_art.py        (Ren: Dear Days 2 character 50 = Dear Days 1 character 28)
"""
from __future__ import annotations

import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import fanchars  # noqa: E402
import make_mod  # noqa: E402
import modtool  # noqa: E402

MOD = GAME / "Modding Stuff" / "source" / "mods" / "fighters"
DD1_APP = r"E:\Program Files\Steam\steamapps\common\VGDD\app"
CHARS = {50: 28}
PATHS = ("ui/supply/chr_picture/chara/chr_picture_chr{:03d}.tpc", "ui/supply/chara_mini/chara/chara_mini_{:03d}.tpc",
         "ui/adv/introduce/chara/intro_char_{:03d}.tpc", "ui/adv/introduce/chara_up/intro_char_up_{:03d}.tpc")


class LazyPackage:
    """A mod's asset package without loading it: (h1, h2) -> ("", payload), each payload read when asked (big packages, ex_fighters)."""

    def __init__(self, mod):
        raw = make_mod.lcd1_unpack((mod / "assets.lpkg").read_bytes())
        self.payload = mod / "assets.lpkg.0"
        self.rows = {}
        for n in range((len(raw) - 16) // 32):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            if part != 0:
                sys.exit("only single-part packages are handled")
            self.rows[(h1, h2)] = (off, size)

    def __contains__(self, key):
        return key in self.rows

    def __getitem__(self, key):
        off, size = self.rows[key]
        with open(self.payload, "rb") as f:
            f.seek(off)
            return "", f.read(size)

    def __iter__(self):
        return iter(self.rows)

    def __len__(self):
        return len(self.rows)

    def keys(self):
        return self.rows.keys()


def package():
    raw = make_mod.lcd1_unpack((MOD / "assets.lpkg").read_bytes())
    files = {}
    with open(MOD / "assets.lpkg.0", "rb") as f:
        for n in range((len(raw) - 16) // 32):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            if part != 0:
                sys.exit("only single-part packages are handled")
            f.seek(off)
            files[(h1, h2)] = ("", f.read(size))
    return files


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    modtool.set_home(tempfile.mkdtemp(prefix="cpu_art_"), str(GAME))
    dd1 = fanchars.Archive(DD1_APP)
    files = package()
    for n, c in CHARS.items():
        for pat in PATHS:
            data = dd1.read(dd1.by_path(pat.format(c)))
            image = fanchars.tpc_pages(data)[0][1]     # must read as a texture
            name = pat.format(n).rsplit("/", 1)[1].rsplit(".", 1)[0] + ".dds"
            data = fanchars.new_tpc([(name, fanchars.atlas.dds_rgba(image))])
            files[tuple(make_mod.path_hash(pat.format(n)))] = (pat.format(n), data)
            print(pat.format(n), len(data), "bytes from Dear Days 1", pat.format(c))
    print(make_mod.write_assets(MOD, [(h1, h2, *v) for (h1, h2), v in files.items()]), "entries")


if __name__ == "__main__":
    main()
