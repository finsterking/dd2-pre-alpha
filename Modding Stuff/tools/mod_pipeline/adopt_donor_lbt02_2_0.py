"""Donor DZ-LBT02.2.0: resolves the conflicts git merge-file left in mods/shared/native/donor_bt10_111 (run once, right
after the three-way merge of replay.c, vgdd2_engine.c, README.md; stops if the conflict count is not the expected one).

python -E adopt_donor_lbt02_2_0.py
"""
import re
from pathlib import Path

SRC = Path(__file__).resolve().parents[3] / "mods" / "shared" / "native" / "donor_bt10_111"
CONFLICT = re.compile(r"<<<<<<< ours\r?\n(.*?)=======\r?\n(.*?)>>>>>>> theirs\r?\n", re.S)

OURS = lambda o, t: o
THEIRS = lambda o, t: t
BOTH = lambda o, t: o + t

VERSION_NOTE = (
    " *  Ours v10.6.130: donor DZ-LBT02.2.0 merged (their v10.6.76-82: grantbind.c Dan Dan, exfmt.c EXTREME format,\r\n"
    " *                 optrows.c / fightmusic.c / dd1foil.c / facehq.c Dear Days 1 options, resulthide.c, cpubutton.c).\r\n"
    " *                 Their BT13 merge (10.6.81) is our own unlocktarget.c / oppbind.c: ours kept, shop rows ours.\r\n")


def header(o, t):
    return o.replace('#define ENGINE_VERSION "10.6.75"\r\n', "") + t + VERSION_NOTE


def includes(o, t):
    extra = "".join(line + "\n" for line in t.split("\n") if any(f in line for f in ("facehq.c", "optrows.c", "fightmusic.c", "dd1foil.c")))
    head, fps, tail = o.partition('#include "onlinefps.c"')
    assert fps and extra.count("#include") == 4
    return head + extra + fps + tail


def open_button(o, t):
    # their native REPLAYS button (cpubutton.c, x 1432-1637) and our VERSION button, which moves left of it
    return ("    char label[64];\r\n"
            "    int native = rp_native_tick && GetTickCount64() - rp_native_tick < 250;\r\n"
            "    if (native) memcpy(rp_rect[RP_HIT_OPEN], rp_native_rect, sizeof rp_native_rect);\r\n"
            "    else\r\n")


def hits(o, t):
    return o.replace("RP_HITS = RP_HIT_ROW + RP_ROWS };", "RP_HIT_RESULT = RP_HIT_ROW + RP_ROWS, RP_HITS };")


PLAN = {
    "replay.c": [hits, open_button],
    "README.md": [OURS, THEIRS],
    "vgdd2_engine.c": [
        header,
        lambda o, t: '#define ENGINE_VERSION "10.6.130"\r\n',
        OURS, OURS, OURS, OURS, OURS,                      # condition 1062, events 900-909, marker 0x101, action 174, shop rows
        lambda o, t: t.split("\n")[0] + "\n" + o,            # install_grantbind before our install_oppbind
        BOTH,                                              # install_gunits + install_extreme
        OURS,                                              # #include "unlocktarget.c"
        includes,
        BOTH,                                              # gunits.c / bt17.c + exfmt.c
        BOTH,                                              # self tests
    ],
}

for name, plan in PLAN.items():
    path = SRC / name
    text = path.read_bytes().decode("utf-8")
    found = CONFLICT.findall(text)
    assert len(found) == len(plan), f"{name}: {len(found)} conflicts, expected {len(plan)}"
    steps = iter(plan)
    text = CONFLICT.sub(lambda m: next(steps)(m.group(1), m.group(2)), text)
    if name == "replay.c":  # VERSION left of the native REPLAYS button; the old place when the overlay button draws
        old = "rp_button(RP_HIT_VERSION, 1110, 20, 1644, 72,"
        assert text.count(old) == 1
        text = text.replace(old, "rp_button(RP_HIT_VERSION, native ? 890.0f : 1110.0f, 20, native ? 1424.0f : 1644.0f, 72,")
    assert "<<<<<<<" not in text and ">>>>>>>" not in text
    path.write_bytes(text.encode("utf-8"))
    print(f"{name}: {len(plan)} conflicts resolved")
