"""Donor DZ-BT12.1.4 engine merge (2026-11-17): their v10.6.141-148 (bigrooms.c member list, lockpick.c zone low 0xED locked
cards selectable (EX29 Bronze Statues), lookback.c condition 1350 (Heartblaze stride AUTO, Gancelot DZ-BT12/012), lockleave.c
locked cards leaving a rear-guard circle lose the lock (Alfred BT15/003), grantchoice.c 4-label bound + condition 1126
(Krysrain DZ-BT11/016), dzbt11_e4.c imprisoned originalDress (Ars Vairina DZ-BT11/001), replay.c 3-pick commands; their
147 / 148 = OUR PR 12 collabnat.c + PR 13 skins.c / voice base, which we already have as 10.6.165-188) into ours.

Three-way per file: base = references/donor_dzbt12_1_3/source/engine (their 10.6.140, adopted as our 179), theirs =
references/_upd_dzbt12_1_4/source/engine, ours = mods/shared/native/donor_bt10_111. collabnat.c stays ours (theirs = our PR
12 without the Buddyfight showcase cards); where both sides changed one place for PR 13 ours is kept (one install of each hook).

python -E -X utf8 adopt_donor_bt12_1_4.py OUT_DIR [--list]   (OUT_DIR = a staging copy of the engine source; --list only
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
BASE, THEIRS = REFS / "donor_dzbt12_1_3" / "source" / "engine", REFS / "_upd_dzbt12_1_4" / "source" / "engine"
MERGED = ["aibridge.c", "bigrooms.c", "dzbt11_e3.c", "dzbt11_e4.c", "grantchoice.c", "replay.c", "skins.c", "vgdd2_engine.c",
          "README.md"]
NEW = ["lockleave.c", "lockpick.c", "lookback.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
BOTH = lambda o, t: o + t                                  # noqa: E731
OURS = lambda o, t: o                                      # noqa: E731
THEIRS_ = lambda o, t: t                                   # noqa: E731
VERSION_NOTE = ("/* Ours v10.6.189: donor DZ-BT12.1.4 merged (their v10.6.141-146: bigrooms.c member list, lockpick.c zone low 0xED,\n"
                " *                lookback.c condition 1350, lockleave.c, grantchoice.c 4 labels + condition 1126, dzbt11_e4.c\n"
                " *                imprisoned originalDress, replay.c 3 picks; their 147 / 148 = our collabnat.c / skins.c PR 12 / 13). */\n")


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.188"' in o
    return o.replace('"10.6.188"', '"10.6.189"', 1).replace("\n", "\n" + VERSION_NOTE, 1)


def new_only(o, t):
    """ours + only their lines for the three new files (the rest of their block is already in ours, elsewhere)"""
    return o + "".join(ln for ln in t.splitlines(True) if re.search(r"look(back|_?trigger)|lb_trigger|lockpick|lockleave", ln))


# ours already installs / includes / tests grantchoice and collabnat once; PR 12 / 13 places keep ours (one hook each)
PLAN = {"grantchoice.c": [BOTH],                      # our diagnostics + their 4-label bound patch
        "skins.c": [OURS, OURS],
        "vgdd2_engine.c": [version, OURS, new_only,
                           lambda o, t: t.splitlines(True)[0] + o,      # condition 1350 before ours
                           BOTH, new_only, OURS, new_only, OURS, new_only, OURS, new_only, OURS, new_only, OURS],
        "README.md": [THEIRS_, THEIRS_]}
LIST = "--list" in sys.argv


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
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
