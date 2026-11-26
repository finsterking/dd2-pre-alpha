"""Donor DZ-LBT02.3.0 engine merge (2026-11-13; review notes/donors/donor_lbt02_3_0_review_20261113.md): their v10.6.95 (review
of our PR 4) + v10.6.96 (collab_mk.c / collab_qq.c / collab_lb.c) into ours = v10.6.145.

Three-way per file: base = upstream c179834 (the PR 4 branch as we sent it), theirs = upstream 093c66a (DZ-LBT02.3.0), ours =
mods/shared/native/donor_bt10_111. Line endings are normalised to LF for the merge (theirs are LF, most of ours CRLF: without
that every line conflicted) and put back to each of our files' own ending. Conflicts are resolved by PLAN below.
Our numbers that move (their numbers are the standard):
  - zone low 0xFD (our dzbt11_e5.c fixed-X total-grade select, BT15/007 Venus Luquier) -> 0xE3: theirs is collab_mk.c's.
  - otherev.c OE_FIRE_906_910 = 1: our BT15/078 (906) and FC02/013 + FC02 (910 / 906) rows need them; theirs is 0.

python -E -X utf8 adopt_donor_lbt02_3_0.py OUT_DIR        (OUT_DIR = a staging copy of the engine source; nothing else written)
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
BASE, THEIRS = "c179834", "093c66a"
MERGED = ["approxfix.c", "dzbt11_e2.c", "dzbt11_e4.c", "dzbt11_e5.c", "eb09.c", "markers.c", "namesel.c", "oncebattle.c",
          "otherev.c", "oppbind.c", "vgdd2_engine.c", "README.md"]
NEW = ["collab_mk.c", "collab_qq.c", "collab_lb.c"]
CONFLICT = re.compile(r"<<<<<<< ours\n(.*?)=======\n(.*?)>>>>>>> theirs\n", re.S)
OURS = lambda o, t: o                                      # noqa: E731
BOTH = lambda o, t: o + t                                  # noqa: E731
THEIRS_ = lambda o, t: t                                   # noqa: E731


def version(o, t):
    assert '#define ENGINE_VERSION "10.6.144"' in o
    return o.replace('#define ENGINE_VERSION "10.6.144"', '#define ENGINE_VERSION "10.6.145"\n'
                     '/* Ours v10.6.145: donor DZ-LBT02.3.0 merged (their v10.6.95 review of our BT14 / EB06 / EB09 + v10.6.96 collab_mk.c /\n'
                     ' *                 collab_qq.c / collab_lb.c: Mushiking, Quintuplets, Love and Berry). Our zone low 0xFD (Venus Luquier,\n'
                     ' *                 dzbt11_e5.c) moved to 0xE3: 0xFD is collab_mk.c\'s. otherev.c keeps firing 906 / 910 (our BT15 / FC02 rows). */')


def protos(o, t):
    keep = [ln for ln in t.splitlines(True) if re.search(r"\b(namesel_zone_low_every|oncebattle_fight_reset|approxfix_fight_reset|self_test_eb09)\(", ln)]
    return o + "".join(keep)


def dispatch(o, t):
    return "".join(ln for ln in t.splitlines(True) if "COLLAB" in ln) + o


def actions(o, t):
    return o + "".join(ln for ln in t.splitlines(True) if "COLLAB" in ln)


def zone_lows(o, t):
    o = o.replace("<= 0xFD) GUARDED(\"zone low 0xF9-0xFD\"", "<= 0xFC) GUARDED(\"zone low 0xF9-0xFC\"")
    assert "<= 0xFC) GUARDED(\"zone low 0xF9-0xFC\"" in o
    every = next(ln for ln in t.splitlines(True) if "0xF7" in ln)
    ours_e3 = ('        if (sel && *(uint16_t *)sel == 0xE3) GUARDED("zone low 0xE3", dzbt11_e5_zone_low((uint8_t *)ctx, sel, q));'
               '   /* v10.6.145: ours, was 0xFD (Venus Luquier; 0xFD is collab_mk.c\'s) */\n')
    return o + every + ours_e3


def includes(o, t):
    return o + "".join(ln for ln in t.splitlines(True) if "collab_" in ln)


PLAN = {
    "vgdd2_engine.c": [BOTH, version, protos, dispatch, actions, zone_lows, OURS, includes],
    "approxfix.c": [OURS, THEIRS_, OURS],
    "README.md": [BOTH, BOTH],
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
        if name == "otherev.c":
            assert "#define OE_FIRE_906_910     0" in text
            text = text.replace("#define OE_FIRE_906_910     0       /* 1 = also fire 906 after 395 and 910 after 283 (no row uses them here) */",
                                "#define OE_FIRE_906_910     1       /* ours: BT15/078 (906), FC02/013 (910) and FC02 (906) rows use them */")
        if name == "dzbt11_e5.c":
            assert text.count("#define E5_ZONE_FIXED_TOTAL   0xFD") == 1
            text = (text.replace("#define E5_ZONE_FIXED_TOTAL   0xFD     /* ours (v10.6.86): X = the select's grade */",
                                 "#define E5_ZONE_FIXED_TOTAL   0xE3     /* ours (v10.6.86, 0xFD until v10.6.145): X = the select's grade */")
                    .replace("*(uint16_t *)sel = 0xFD;", "*(uint16_t *)sel = E5_ZONE_FIXED_TOTAL;")
                    .replace("*(uint16_t *)(entry + 0x40) = 0xFD;", "*(uint16_t *)(entry + 0x40) = E5_ZONE_FIXED_TOTAL;")
                    .replace(" *   zone low 0xFD  (ours, v10.6.86)", " *   zone low 0xE3  (ours, v10.6.86; 0xFD until v10.6.145, now collab_mk.c's)"))
        data = text.encode("utf-8")
        (out / name).write_bytes(data.replace(b"\n", b"\r\n") if crlf else data)
        print(f"{name}: {len(found)} conflict(s) resolved")
    for name in NEW:
        (out / name).write_bytes(show(THEIRS, name))
        print(f"{name}: new (theirs)")
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
