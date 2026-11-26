"""Donor DZ-BT12.1.3 engine merge (2026-11-16): their v10.6.128-140 (saveslots.c save slots, study.c study runs, ordercut.c
Aiden's CB cut on normal orders, netguard / onlinefps / ranked.c Ranked disconnect = loss + opponent SteamIDs, mpbadge.c +
collab_lb.c Love and Berry H/D/F badges = fight sheet sprites 668-674, our fighters PR 10 renumbered 10.6.133) into ours.

Three-way per file: base = references/donor_dzbt12_1_2/source/engine (their 10.6.127, adopted earlier), theirs =
references/_upd_dzbt12_1_3/source/engine, ours = mods/shared/native/donor_bt10_111. Their sprites 668-674 win; our
paralyze.c sparks (668-676) are removed (user 2026-11-16: "u can remove the paralyze sparks it never worked").

python -E -X utf8 adopt_donor_bt12_1_3.py OUT_DIR [--list]   (OUT_DIR = a staging copy of the engine source; --list only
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
REFS = HERE.parents[1] / "references"
BASE, THEIRS = REFS / "donor_dzbt12_1_2" / "source" / "engine", REFS / "_upd_dzbt12_1_3" / "source" / "engine"
MERGED = ["collab_lb.c", "deckfilter.c", "dinput8.def", "fightlog.c", "logscreen.c", "mainrow.c", "mpbadge.c", "navpic.c",
          "netguard.c", "onlinefps.c", "ranked.c", "replay.c", "sealed.c", "vgdd2_engine.c"]
NEW = ["ordercut.c", "saveslots.c", "study.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
BOTH = lambda o, t: o + t                                  # noqa: E731
OURS = lambda o, t: o                                      # noqa: E731
THEIRS_ = lambda o, t: t                                   # noqa: E731
VERSION_NOTE = ("/* Ours v10.6.179: donor DZ-BT12.1.3 merged (their v10.6.129-140: saveslots.c save slots, study.c study runs,\n"
                " *                ordercut.c action 402 CB cut for every order (Aiden), netguard.c / onlinefps.c Ranked disconnect =\n"
                " *                loss for the one who dropped, ranked.c opponent SteamIDs, mpbadge.c + collab_lb.c Love and Berry\n"
                " *                H/D/F badges = fight sheet sprites 668-674). Our paralyze.c sparks removed (they took 668-676). */\n")


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.178"' in o
    return o.replace('"10.6.178"', '"10.6.179"', 1).replace("\n", "\n" + VERSION_NOTE, 1)


# ours already had every fighter piece of their v10.6.133 (it is our PR 10); their comment history and include note win
PLAN = {"navpic.c": [OURS],
        "vgdd2_engine.c": [THEIRS_, version, OURS, OURS, OURS, OURS, OURS, OURS, OURS, THEIRS_, OURS, OURS]}
LIST = "--list" in sys.argv


def drop_paralyze(out):
    """paralyze.c out: its include, prototypes, install, fight reset and self test lines."""
    p = out / "vgdd2_engine.c"
    text = p.read_bytes().decode("utf-8")
    keep = [ln for ln in text.splitlines(True)
            if not re.search(r"\b(install_paralyze|self_test_paralyze|pz_fight_reset)\b|#include \"paralyze\.c\"", ln)]
    assert len(text.splitlines(True)) - len(keep) == 5, len(text.splitlines(True)) - len(keep)   # the include went in the merge
    p.write_bytes("".join(keep).encode("utf-8"))
    (out / "paralyze.c").unlink()
    print("paralyze.c removed")


def main():
    out = Path(sys.argv[1])
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(OURS_DIR, out, ignore=shutil.ignore_patterns("build", "*.dll", "*.obj", "*.exp", "*.lib"))
    tmp = out.parent / (out.name + "_merge_tmp")
    tmp.mkdir(exist_ok=True)
    lf = lambda b: b.replace(b"\r\n", b"\n")          # noqa: E731
    for name in MERGED:
        ours_raw = (OURS_DIR / name).read_bytes()
        crlf = b"\r\n" in ours_raw
        for tag, data in (("base", (BASE / name).read_bytes()), ("theirs", (THEIRS / name).read_bytes()), ("ours", ours_raw)):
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
        (out / name).write_bytes((THEIRS / name).read_bytes())
        print(f"{name}: new (theirs)")
    if not LIST:
        drop_paralyze(out)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
