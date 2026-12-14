"""Stride onto Legion: real game (engine log) vs the rule vgsim models (engine.stride / _stride_end, CR 10.27.4 / 10.27.5).

vgsim's rule: the leader AND the mate become hearts of the G unit (both can be picked, action 1948), the mate never leaves
the field while it is a heart, and at end of turn both come back as the vanguard in Legion (the mate attached, no heart
flag, still the leader's mate). This reads vgdd2_engine.log files from real fights and lists every Stride onto Legion
whose log breaks that:

  R1  "Stride onto Legion: ... mate M ... are hearts" never followed by its "Stride onto Legion return: ... mate M" line
  R2  "D-Legion mate M leaves with its leader" between the hearts line and the return line (the 2026-11-21 vt52 regression)
  R3  the return line says the mate is not attached / still a heart / no longer the leader's mate
  R4  a "D-Legion mate M leaves with its leader" line whose engine says the leader is a heart ("leader L heart 1"; needs
      the engine's extended leaves line) -- the regression when the mate is sent to soul BEFORE the hearts line is written

    cd "Modding Stuff/tools" && python -E -X utf8 -m vgsim.legion_log <vgdd2_engine.log> [...]
shortcut: the log keeps only the first 20 Stride onto Legion lines per run (gu_lg_logs); later strides are not seen.
"""
from __future__ import annotations

import re
import sys

HEARTS = re.compile(r"Stride onto Legion: leader (\d+) \(power -?\d+\) and mate (\d+) \(power -?\d+\) are hearts, (\d+) gives "
                    r"the G unit (\d+)")
RETURN = re.compile(r"Stride onto Legion return: G unit (\d+) back; leader (\d+) zone -?\d+ flags [0-9a-fA-F]+; mate (\d+) "
                    r"zone -?\d+ attached (\d) heart (\d) still the leader's mate (\d)")
LEAVES = re.compile(r"D-Legion mate (\d+) leaves with its leader(?:.*?leader (\d+) heart (\d))?")


def check(lines):
    """[(line number, rule, text)] for every break of the rule; lines = the log's lines"""
    out, open_ = [], {}                                  # mate id -> (line no, gunit id) of a stride not yet returned
    for n, ln in enumerate(lines, 1):
        m = HEARTS.search(ln)
        if m:
            open_[m.group(2)] = (n, m.group(4))
            continue
        m = LEAVES.search(ln)
        if m:
            if m.group(1) in open_:
                out.append((n, "R2", f"mate {m.group(1)} left the field while a heart (stride at line {open_[m.group(1)][0]})"))
                open_.pop(m.group(1))
            elif m.group(3) == "1":
                out.append((n, "R4", f"mate {m.group(1)} sent away while its leader {m.group(2)} is a heart"))
            continue
        m = RETURN.search(ln)
        if m:
            mate = m.group(3)
            open_.pop(mate, None)
            if (m.group(4), m.group(5), m.group(6)) != ("1", "0", "1"):
                out.append((n, "R3", f"mate {mate} back as attached {m.group(4)} heart {m.group(5)} mate-of-leader {m.group(6)} "
                                     "(want 1 0 1: in Legion again)"))
    out += [(n, "R1", f"mate {mate}: no return line for the stride at line {n} (G unit {g})") for mate, (n, g) in open_.items()]
    return sorted(out)


def main(argv):
    bad = 0
    for p in argv:
        lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
        res = check(lines)
        strides = sum(1 for ln in lines if HEARTS.search(ln))
        print(f"{p}: {strides} Stride onto Legion, {len(res)} break(s)")
        for n, r, t in res:
            print(f"  line {n} {r}: {t}")
        bad += len(res)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
