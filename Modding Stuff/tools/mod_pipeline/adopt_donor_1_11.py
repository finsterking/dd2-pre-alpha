"""Merge donor package DZ-BT10.1.11 into this project (see notes/donors/donor_1_11_adopted_20261030.md). Only this project's source
is written; the package is read only and its install.exe is never run.

- engine: packfilter.c + introskip.c copied, their hunks added to our vgdd2_engine.c (our shop rows, number 141, name parts
  and fight tables stay)
- donor_modtool/modtool.py: their hunks except the one that would drop our deck_limit stat (pack limit 255, at_least)

python -E adopt_donor_1_11.py
"""
import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
PACKAGE = Path(r"C:\Users\finst\Downloads\VGDD2-Fan-Mod-DZ-BT10.1.11\VGDD2-Fan-Mod-DZ-BT10.1.11")
ENGINE = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
MODTOOL = HERE.parent / "donor_modtool" / "modtool.py"
BACKUP = GAME / "Modding Stuff" / "output" / "backups" / "before_donor_1_11_20261030"
HEADER = re.compile(rb"^(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?\r?\n$")


def hunks(ours: Path, theirs: Path):
    """(first ours line, last ours line, kind, their new lines) per hunk of `diff ours theirs`."""
    out = subprocess.run(["diff", str(ours), str(theirs)], capture_output=True).stdout
    found = []
    for line in out.splitlines(keepends=True):
        m = HEADER.match(line)
        if m:
            a = int(m[1])
            found.append([a, int(m[2] or a), m[3].decode(), []])
        elif line.startswith(b"> "):
            found[-1][3].append(line[2:])
    return found


def merge(ours: Path, theirs: Path, keep) -> None:
    lines = ours.read_bytes().splitlines(keepends=True)
    taken = [h for h in hunks(ours, theirs) if keep(h)]
    for a, b, kind, new in sorted(taken, reverse=True):
        if kind == "a":
            lines[a:a] = new
        else:
            lines[a - 1:b] = new
    ours.write_bytes(b"".join(lines))
    print(f"{ours.name}: {len(taken)} hunks merged")


def engine_hunk(hunk) -> bool:
    text = b"".join(hunk[3])
    if hunk[2] == "c":
        return b"ENGINE_VERSION" in text
    return hunk[2] == "a" and re.search(rb"v10\.6\.2[56]|pack_filter|intro_skip|packfilter|introskip", text) is not None


def modtool_hunk(hunk) -> bool:
    return b"'trigger': (0x42, 'H')}" not in b"".join(hunk[3])


def main():
    BACKUP.mkdir(parents=True, exist_ok=True)
    for f in (ENGINE / "vgdd2_engine.c", MODTOOL):
        shutil.copyfile(f, BACKUP / f.name)
    for name in ("packfilter.c", "introskip.c"):
        shutil.copyfile(PACKAGE / "source" / "engine" / name, ENGINE / name)
    merge(ENGINE / "vgdd2_engine.c", PACKAGE / "source" / "engine" / "vgdd2_engine.c", engine_hunk)
    merge(MODTOOL, PACKAGE / "source" / "modtool.py", modtool_hunk)


if __name__ == "__main__":
    main()
