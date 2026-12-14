"""Lip-sync rows for every fan fighter (47 and up) from the voice files already in the mods: fight_voice.tbb of mods/fighters and of
mods/dd2_rp_fighters (that mod's tables are the fighters mod's plus its own fighters). One 80-byte row per fight line, from
fanchars.lipsync_row (fitted on the retail lines 2026-11-05; the old rule left fan fighters' mouths nearly still). A line whose wav is
byte-for-byte a retail line (Yu-yu / Tohya DD1, Hao) gets that retail row. A line with no wav or a silent one keeps a zero row.
Backups of both tables go to output/backups/before_lipsync_<date>. The game must be closed; then quick_install.py --changed fighters dd2_rp_fighters.

python -E -X utf8 relip_fighters.py [--dry-run]
"""
from __future__ import annotations

import hashlib
import struct
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
WORK = HERE.parents[1]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import fanchars  # noqa: E402
import make_mod  # noqa: E402
import modtool  # noqa: E402
import tbb  # noqa: E402

MODS = ("fighters", "dd2_rp_fighters")
TABLE = Path("resources") / fanchars.FIGHT_VOICE
LINES = fanchars.FIGHT_LINES
FIRST_FAN = 47


def package(mod: Path) -> dict:
    """{(h1, h2): bytes} of a mod's assets.lpkg (single part)."""
    raw = make_mod.lcd1_unpack((mod / "assets.lpkg").read_bytes())
    out = {}
    with open(mod / "assets.lpkg.0", "rb") as f:
        for n in range((len(raw) - 16) // 32):
            h1, h2, part, _, off, size = struct.unpack_from("<IIiiQQ", raw, 16 + 32 * n)
            if part == 0:
                f.seek(off)
                out[(h1, h2)] = f.read(size)
    return out


def main():
    dry = "--dry-run" in sys.argv
    if not dry and b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    modtool.set_home(tempfile.mkdtemp(prefix="relip_"), str(GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    retail = tbb.Tbb(arc.read(arc.by_path(fanchars.FIGHT_VOICE)))
    known = {}
    for char in range(1, len(retail.sections) + 1):
        for line in range(1, LINES + 1):
            e = arc.by_path(f"sound/vo/vo_{char:03d}_fight/VO_{char:03d}_FIGHT_{line:03d}.wav")
            if e and line <= len(retail.sections[char - 1].rows):
                known[hashlib.sha1(arc.read(e)).digest()] = retail.sections[char - 1].rows[line - 1]
    packs = {m: package(GAME / "Modding Stuff" / "source" / "mods" / m) for m in MODS}
    backup = WORK / "output" / "backups" / f"before_lipsync_{time.strftime('%Y%m%d_%H%M%S')}"
    for mod in MODS:
        path = GAME / "Modding Stuff" / "source" / "mods" / mod / TABLE
        table = tbb.Tbb(path.read_bytes())
        report = []
        for char in range(FIRST_FAN, len(table.sections) + 1):
            rows = table.sections[char - 1].rows
            while len(rows) < LINES:
                rows.append(bytes(80))
            made = copied = empty = 0
            for line in range(1, LINES + 1):
                key = tuple(make_mod.path_hash(f"sound/vo/vo_{char:03d}_fight/VO_{char:03d}_FIGHT_{line:03d}.wav"))
                wav = packs[mod].get(key) or next((p[key] for p in packs.values() if key in p), None)
                row = bytes(80)
                if wav:
                    if hashlib.sha1(wav).digest() in known:
                        row = known[hashlib.sha1(wav).digest()]
                        copied += 1
                    else:
                        try:
                            x, rate = fanchars.wav_pcm(wav)
                            row = fanchars.lipsync_row(x, rate)
                        except (ValueError, TypeError, struct.error):
                            row = bytes(80)
                if any(row):
                    made += 1
                else:
                    empty += 1
                rows[line - 1] = row
            report.append(f"{char}: {made} lines with lip-sync ({copied} retail rows), {empty} silent")
        print(mod, "\n  " + "\n  ".join(report))
        if not dry:
            (backup / mod).mkdir(parents=True, exist_ok=True)
            (backup / mod / "fight_voice.tbb").write_bytes(path.read_bytes())
            path.write_bytes(table.build())
    print("dry run, nothing written" if dry else f"written; backups in {backup}")


if __name__ == "__main__":
    main()
