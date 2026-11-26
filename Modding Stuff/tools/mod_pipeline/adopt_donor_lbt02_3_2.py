"""Donor DZ-LBT02.3.2 engine merge (2026-11-14): their v10.6.102-113 (logscreen.c Fighter Log screens for ranked history and
the replay list, roomset.c side-menu item, mpbadge.c SweetLink badge = fight sheet sprite 667, replay.c VIEW seat swap + list
cache, bigrooms.c rooms of 16) into ours = v10.6.159.

Three-way per file as adopt_donor_lbt02_3_1.py: base = upstream a7b16b0 (DZ-LBT02.3.1, adopted as our 10.6.147), theirs =
upstream 29e8b4c (DZ-LBT02.3.2), ours = mods/shared/native/donor_bt10_111. Their sprite 667 wins: our paralyze.c sparks move
to 668-676.

python -E -X utf8 adopt_donor_lbt02_3_2.py OUT_DIR [--list]   (OUT_DIR = a staging copy of the engine source; --list only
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
BASE, THEIRS = "a7b16b0", "29e8b4c"
MERGED = ["README.md", "clanfmt.c", "cpubutton.c", "mpbadge.c", "netguard.c", "ranked.c", "replay.c", "roomset.c", "roomsound.c",
          "sealed.c", "spectate.c", "vgdd2_engine.c"]
NEW = ["bigrooms.c", "bigrooms_sites.h", "logscreen.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
BOTH = lambda o, t: o + t                                  # noqa: E731


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.158"' in o and '#define ENGINE_VERSION "10.6.113"' in t
    return o.replace('#define ENGINE_VERSION "10.6.158"', '#define ENGINE_VERSION "10.6.159"\n'
                     '/* Ours v10.6.159: donor DZ-LBT02.3.2 merged (their v10.6.102-113: logscreen.c Fighter Log screens for ranked history\n'
                     ' *                and the replay list, roomset.c side-menu item, mpbadge.c SweetLink badge = fight sheet sprite 667,\n'
                     ' *                replay.c VIEW + list cache, bigrooms.c rooms of 16). Our paralyze.c sparks moved to sprites 668-676. */')


def includes(o, t):
    assert "paralyze.c" in o and "mpbadge.c" in t
    return t + o.splitlines(True)[1].replace("667-674", "668-676")


PLAN = {
    "README.md": [lambda o, t: o.replace("667-674", "668-675").replace("sprite 675", "sprite 676") + "\n" + t],
    "vgdd2_engine.c": [version, BOTH, lambda o, t: t + o, includes, BOTH],
}
SPRITES = [("667-674", "668-675"), ("667-675", "668-676"), ("sprites 667", "sprites 668"), ("and 675 (", "and 676 ("),
           ("No sprite 675", "No sprite 676"), ("#define PZ_FIRST_SPRITE  667", "#define PZ_FIRST_SPRITE  668"),
           ("a sheet with 676 sprites", "a sheet with 677 sprites"), ("markers 676 A", "markers 677 A"),
           ("(red), 677 B (blue), 678 U (green)", "(red), 678 B (blue), 679 U (green)")]


def paralyze(out):
    """Their SweetLink badge took sprite 667: our nine spark sprites follow it."""
    p = out / "paralyze.c"
    text = p.read_bytes().decode("utf-8")
    assert "#define PZ_FIRST_SPRITE  667" in text
    for a, b in SPRITES:
        text = text.replace(a, b)
    p.write_bytes(text.encode("utf-8"))
    print("paralyze.c: sparks at 668-676")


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
    if not LIST:
        paralyze(out)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
