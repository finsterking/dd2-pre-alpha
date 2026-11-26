"""Trigger dispatcher cases read from VGDD2.exe (read-only): the turn / phase gate each event case checks before it
jumps to a base rule.

    trigger dispatcher 0x1402d5280: case per event (data/exe_events.json "dispatcher case 0x...")
    base rules: 0x1402d52d6 this card, 0x1402d52f0 your card (this one too), 0x1402d5404 your other card,
                0x1402d5386 your opponent's card; 0x1402d5cc5 = no

A case of the shape [event card != null] + `cmp word ptr [holder + 4], <turn player>` + je / jne + optional
`cmp dword ptr [game + 0x33e0], N` + je / jne, ending in a jump to a base rule, decodes to
{"base": ..., "turn": "you" | "opponent" | None, "phase": [N, "==" | "!="] | None}.

    python -E -X utf8 -m vgsim.exe_dispatch      -> data/exe_event_gates.json
"""
from __future__ import annotations

import json
import re

from .exe_fire_sites import HERE, _exe

BASES = {0x1402D52D6: "this", 0x1402D52F0: "yours", 0x1402D5404: "other", 0x1402D5386: "opponent"}
NO = 0x1402D5CC5


def decode(x, case):
    turn, phase, steps = None, None, 0
    pending = None                                       # "turn" / "phase" compare waiting for its branch
    pc = case
    while steps < 24:
        moved = False
        for a, size, mn, op in x.md.disasm_lite(x.rd(pc, 0x80), pc):
            steps += 1
            if mn == "cmp" and re.match(r"word ptr \[r\w+ \+ (4|0x33d8)\], \w+$", op):
                pending = ("turn", None)
                continue
            m = re.match(r"dword ptr \[r\w+ \+ 0x33e0\], (\d+|0x[0-9a-f]+)$", op)
            if mn == "cmp" and m:
                pending = ("phase", int(m.group(1), 0))
                continue
            if mn == "cmp" and re.match(r"qword ptr \[r\w+ \+ 0xd0\], 0$", op):
                pending = ("null", None)
                continue
            if mn in ("je", "jne") and pending:
                t = int(op, 16)
                kind, val = pending
                pending = None
                if kind == "null":
                    if t != NO:
                        return None
                    continue                             # (event card present)
                if t == NO:                              # the branch out is "no": the other way is required
                    want = mn == "jne"                   # jne no -> equal required
                elif t in BASES:
                    want = mn == "je"
                    if kind == "turn":
                        turn = "you" if want else "opponent"
                    else:
                        phase = [val, "==" if want else "!="]
                    return {"base": BASES[t], "turn": turn, "phase": phase}
                else:
                    return None
                if kind == "turn":
                    turn = "you" if want else "opponent"
                else:
                    phase = [val, "==" if want else "!="]
                continue
            if mn in ("mov", "movzx"):
                continue
            if mn == "jmp":
                t = int(op, 16) if op.startswith("0x") else None
                if t in BASES:
                    return {"base": BASES[t], "turn": turn, "phase": phase}
                return None
            if mn == "xor":
                continue
            return None
        if not moved:
            return None
    return None


def main():
    x = _exe()
    ev = json.loads((HERE / "data" / "exe_events.json").read_text(encoding="utf-8"))
    out = {}
    for k, v in ev.items():
        m = re.match(r"dispatcher case (0x[0-9a-f]+)", v)
        if not m:
            continue
        c = int(m.group(1), 16)
        if c in BASES:
            continue
        d = decode(x, c)
        if d is not None and (d["turn"] or d["phase"]):
            out[k] = d
    (HERE / "data" / "exe_event_gates.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n",
                                                       encoding="utf-8")
    print(f"{len(out)} event gates decoded")


if __name__ == "__main__":
    main()
