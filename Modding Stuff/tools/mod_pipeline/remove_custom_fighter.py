"""Remove the custom fighter in slot 57 from mods/fighters: art, silent voices, table rows, engine list line, CPU recipe. Run make_cpu_plate.py and
quick_install.py --changed shared fighters after it. sets/fighters/ stays. The game must be closed.

python -E -X utf8 remove_custom_fighter.py
"""
from __future__ import annotations

import json
import struct
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent / "donor_modtool")]
import fanchars  # noqa: E402
import make_cpu_art  # noqa: E402
import make_custom_fighter as mc  # noqa: E402
import make_mod  # noqa: E402
import tbb  # noqa: E402

N = mc.NUMBER
RES = mc.RES


def art_paths():
    p = fanchars.paths(N)
    out = [p[k][0] for k in mc.KINDS] + [p["vs"], p["acce"]]
    out += [f"ui/supply/chr_picture/chara/chr_picture_chr{N:03d}.tpc", f"ui/supply/chara_mini/chara/chara_mini_{N:03d}.tpc",
            f"ui/adv/introduce/chara/intro_char_{N:03d}.tpc", f"ui/adv/introduce/chara_up/intro_char_up_{N:03d}.tpc"]
    return out + list(mc.voice_files())


def main():
    if b"vgdd2.exe" in subprocess.run(["tasklist"], capture_output=True).stdout.lower():
        sys.exit("Close the game first.")
    files = make_cpu_art.package()
    gone = 0
    for path in art_paths():
        if files.pop(tuple(make_mod.path_hash(path.lower())), None) is not None:
            gone += 1
    print(make_mod.write_assets(mc.MOD, [(h1, h2, *v) for (h1, h2), v in files.items()]), "asset entries left;", gone, "removed")

    def load(p):
        return tbb.Tbb((RES / p).read_bytes())

    ach = load(fanchars.ACHIEVEMENT)
    ach.sections[1].rows = [r for r in ach.sections[1].rows if struct.unpack_from("<H", r)[0] != N]
    (RES / fanchars.ACHIEVEMENT).write_bytes(ach.build())
    note = load(fanchars.FIGHTERS_NOTE)
    note.sections[0].rows = [r for r in note.sections[0].rows if struct.unpack("<I", r)[0] != N]
    (RES / fanchars.FIGHTERS_NOTE).write_bytes(note.build())
    color = load(fanchars.CHARA_COLOR)
    color.sections[0].rows = [r for r in color.sections[0].rows if struct.unpack_from("<I", r)[0] != N]
    (RES / fanchars.CHARA_COLOR).write_bytes(color.build())
    voice = load(fanchars.FIGHT_VOICE)
    if len(voice.sections) == N:
        del voice.sections[N - 1]
    (RES / fanchars.FIGHT_VOICE).write_bytes(voice.build())
    for p in fanchars.COMMON_MBB.values():
        m = load(p)
        m.sections[1].set(N, "")
        m.sections[8].set(N, "")
        (RES / p).write_bytes(m.build())
    snd = load(fanchars.SND)
    groups, sounds = snd.sections[1], snd.sections[2]
    ours = set(fanchars.sound_rows({"id": N, "voice_bank": 16}))
    for g in fanchars.TAIL_GROUPS:
        count, start, kind = struct.unpack("<III", groups.rows[g])
        held = sounds.rows[start:start + count]
        kept = [r for r in held if r not in ours]
        if len(kept) != len(held):
            sounds.rows[start:start + count] = kept
            removed = len(held) - len(kept)
            groups.rows[g] = struct.pack("<III", len(kept), start, kind)
            for other in range(len(groups.rows)):
                c, s, k = struct.unpack("<III", groups.rows[other])
                if s > start:
                    groups.rows[other] = struct.pack("<III", c, s - removed, k)
            print("sound rows removed:", removed, "from group", g)
    (RES / fanchars.SND).write_bytes(snd.build())
    path = GAME / fanchars.ENGINE_LIST_NAME
    lines = [ln for ln in path.read_text(encoding="ascii").splitlines() if not ln.startswith(f"{N} ")]
    path.write_text("\n".join(lines) + "\n", encoding="ascii", newline="\n")
    data = mc.MOD / "data" / "characters.json"
    cur = json.loads(data.read_text(encoding="utf-8-sig"))
    cur["specs"] = [s for s in cur["specs"] if s["id"] != N]
    data.write_text(json.dumps(cur, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("character", N, "removed")


if __name__ == "__main__":
    main()
