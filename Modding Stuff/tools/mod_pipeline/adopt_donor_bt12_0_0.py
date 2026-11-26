"""Donor DZ-BT12.0.0 engine merge (2026-11-14): their v10.6.114 (DZ-BT12 exact pass, dzbt12_e1..e5.c, + one line each in
dzbt11_e4.c / markers.c, prprint rows, shop row 69) and v10.6.115 (sealed.c token lists per sealed deck) into ours = v10.6.161.

Three-way per file as adopt_donor_lbt02_3_2.py: base = upstream 29e8b4c (DZ-LBT02.3.2, adopted as our 10.6.159), theirs =
upstream 147b240 (DZ-BT12.0.0), ours = mods/shared/native/donor_bt10_111 (10.6.160).

python -E -X utf8 adopt_donor_bt12_0_0.py OUT_DIR [--list]   (OUT_DIR = a staging copy of the engine source; --list only
prints each conflict)
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GAME = HERE.parents[2]
OURS_DIR = GAME / "mods" / "shared" / "native" / "donor_bt10_111"
REPO = HERE.parents[1] / "authors_repo" / "VGDD2-Fan-Mod"
BASE, THEIRS = "29e8b4c", "147b240"
MERGED = ["README.md", "dzbt11_e4.c", "exfmt.c", "markers.c", "prprint.c", "sealed.c", "vgdd2_engine.c"]
NEW = ["dzbt12_e1.c", "dzbt12_e2.c", "dzbt12_e3.c", "dzbt12_e4.c", "dzbt12_e5.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
BOTH = lambda o, t: o + t                                  # noqa: E731


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.160"' in o and '#define ENGINE_VERSION "10.6.115"' in t
    return o.replace('#define ENGINE_VERSION "10.6.160"', '#define ENGINE_VERSION "10.6.161"\n'
                     '/* Ours v10.6.161: donor DZ-BT12.0.0 merged (their v10.6.114 DZ-BT12 exact pass dzbt12_e1..e5.c, v10.6.115\n'
                     ' *                sealed.c token lists per sealed deck). Shop rows stay ours: DZ-BT12 is our tile 61 (their row 69). */')


PLAN = {
    "markers.c": [lambda o, t: t],                         # theirs = ours + their E1 event line
    # version; their DZ-BT12 prototypes (ours empty); shop rows: ours (our tiles, DZ-BT12 = 61)
    "vgdd2_engine.c": [version, BOTH, lambda o, t: o],
}


def show(rev, name):
    return subprocess.run(["git", "show", f"{rev}:engine/{name}"], cwd=REPO, capture_output=True, check=True).stdout


LIST = "--list" in sys.argv


def main():
    out = Path(sys.argv[1])
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(OURS_DIR, out)
    tmp = out.parent / (out.name + "_merge_tmp")
    tmp.mkdir(exist_ok=True)
    for name in MERGED:
        ours_raw = (OURS_DIR / name).read_bytes()
        crlf = b"\r\n" in ours_raw
        lf = lambda b: b.replace(b"\r\n", b"\n")      # noqa: E731
        for tag, data in (("base", show(BASE, name)), ("theirs", show(THEIRS, name)), ("ours", ours_raw)):
            (tmp / f"{tag}_{name}").write_bytes(lf(data))
        subprocess.run(["git", "merge-file", "-L", "ours", "-L", "base", "-L", "theirs", str(tmp / f"ours_{name}"),
                        str(tmp / f"base_{name}"), str(tmp / f"theirs_{name}")])
        text = (tmp / f"ours_{name}").read_bytes().decode("utf-8")
        found = CONFLICT.findall(text)
        if LIST:
            for i, (o, t) in enumerate(found):
                print(f"===== {name} conflict {i}\n--- ours\n{o}--- theirs\n{t}")
            continue
        plan = PLAN.get(name, [])
        assert len(found) == len(plan), f"{name}: {len(found)} conflicts, plan has {len(plan)}"
        steps = iter(plan)
        text = CONFLICT.sub(lambda m: next(steps)(m.group(1), m.group(2)), text)
        assert "<<<<<<<" not in text and ">>>>>>>" not in text, name
        data = text.encode("utf-8")
        (out / name).write_bytes(data.replace(b"\n", b"\r\n") if crlf else data)
        print(f"{name}: {len(found)} conflict(s) resolved")
    for name in NEW:
        (out / name).write_bytes(show(THEIRS, name))
        print(f"{name}: new (theirs)")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
