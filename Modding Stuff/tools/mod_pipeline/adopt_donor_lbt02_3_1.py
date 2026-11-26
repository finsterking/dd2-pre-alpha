"""Donor DZ-LBT02.3.1 engine merge (2026-11-13): their v10.6.97-101 (roomset.c ROOM SETTINGS, collab_mk.c condition 1213
Mushiking orders once, replay.c story replays, mainrow.c main menu REPLAY row, nameany.c name parts "A|B|C" for Fern) into
ours = v10.6.147.

Three-way per file as adopt_donor_lbt02_3_0.py: base = upstream 093c66a (DZ-LBT02.3.0, adopted whole as our 10.6.145), theirs =
upstream a7b16b0 (DZ-LBT02.3.1), ours = mods/shared/native/donor_bt10_111. Kept of ours: replay.c records kind 8 while autoplay
fights (ap_fighting) and its rp_fx_off reset; every eff_hook early return of ours (cmk_effect_seen goes first: the first effect
takes condition 1213); vintrules.c next to their roomset.c.

python -E -X utf8 adopt_donor_lbt02_3_1.py OUT_DIR        (OUT_DIR = a staging copy of the engine source; nothing else written)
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
BASE, THEIRS = "093c66a", "a7b16b0"
MERGED = ["README.md", "clanfmt.c", "collab_mk.c", "exfmt.c", "replay.c", "sealed.c", "spectate.c", "vgdd2_engine.c"]
NEW = ["mainrow.c", "nameany.c", "roomset.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
BOTH = lambda o, t: o + t                                  # noqa: E731


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.146"' in o and '#define ENGINE_VERSION "10.6.101"' in t
    return o.replace('#define ENGINE_VERSION "10.6.146"', '#define ENGINE_VERSION "10.6.147"\n'
                     '/* Ours v10.6.147: donor DZ-LBT02.3.1 merged (their v10.6.97 roomset.c ROOM SETTINGS, v10.6.98 collab_mk.c condition\n'
                     ' *                 1213 = a Mushiking order resolves once, v10.6.99 story replays, v10.6.100 mainrow.c main menu REPLAY\n'
                     ' *                 row, v10.6.101 nameany.c name parts "A|B|C" for Fern). replay.c still records kind 8 autoplay fights. */')


def eff_hook(o, t):
    seen = next(ln for ln in t.splitlines(True) if "cmk_effect_seen()" in ln)
    return seen + o


def replay_ok(o, t):
    assert "kind == 8" in o
    return t.replace("!rp_kind_recorded(r->h.kind)", "!(rp_kind_recorded(r->h.kind) || r->h.kind == 8)")


def replay_rec(o, t):
    keep = next(ln for ln in o.splitlines(True) if "rp_fx_off = 0" in ln)
    t = t.replace("(rp_kind_recorded(kind) ||", "(rp_kind_recorded(kind) || (kind == 8 && ap_fighting()) ||")
    assert "ap_fighting()" in t
    return t + keep


PLAN = {
    "vgdd2_engine.c": [version, eff_hook, BOTH, BOTH, BOTH],
    "replay.c": [replay_ok, replay_rec],
}


def show(rev, name):
    return subprocess.run(["git", "show", f"{rev}:engine/{name}"], cwd=REPO, capture_output=True, check=True).stdout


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
