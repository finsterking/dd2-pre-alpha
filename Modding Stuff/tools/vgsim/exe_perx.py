"""per_x_amount 0x1402f6780 read from VGDD2.exe (read-only): the 'for each X' count of each status action.

First switch (case = action - 0x20, byte table 0x1402f8dc4, dword table 0x1402f8cb8): builds the query -- a query
zone Z for the ability's owner (or the opponent: sub_140126e60), optional query flags (byte q+0x5fc ..) -- then the
default part adds the effect's filter pair (+0x74) and counts. Second switch (byte table 0x1402f9004, dword table
0x1402f8f4c) turns the count into the amount; case 0x1402f775a = count / amount * amount2 (the plain 'for every N').

Only cases of exactly that shape are decoded here; the rest stay for hand reading.

    python -E -X utf8 -m vgsim.exe_perx      -> data/exe_perx_auto.json
"""
from __future__ import annotations

import json
import re
import struct

from .exe_fire_sites import HERE, _exe

DEFAULT, END, STD = 0x1402F76C6, 0x1402F8C82, 0x1402F775A
OPP = 0x140126E60
QUERY_ADD_ZONE = 0x14011AE80
QUERY_ADD_CRITERION = 0x14011BD30
QUERY_REFERENCE = 0x14011B9A0                     # (q, card, 0, 0): the reference card (the ability's card: r14+0xd0)
PROLOGUE = {"edx": 1, "r9d": 3, "r13d": 2, "r10d": 8, "r11d": 6, "edi": 0}   # registers set before the jump table


def _case(x, a, bytes_at, dwords_at):
    i = a - 0x20
    if not 0 <= i <= 0x186:
        return None
    b = x.img[bytes_at + i]
    return 0x140000000 + struct.unpack_from("<I", x.img, dwords_at + b * 4)[0]


def decode(x, a):
    """{zone, opponent, flags, criteria} when the first case is the plain query shape and the second the plain formula
    (criteria = [(criterion, value)] added with constant arguments; reference = this card)."""
    c1 = _case(x, a, 0x2F8DC4, 0x2F8CB8)
    c2 = _case(x, a, 0x2F9004, 0x2F8F4C)
    if c1 is None or c2 != STD or c1 == DEFAULT:
        return None
    regs = dict(PROLOGUE)
    zone, opp, flags, crits, ref = None, False, [], [], False
    pc, steps = c1, 0
    while steps < 30:
        moved = False
        for addr, size, mn, op in x.md.disasm_lite(x.rd(pc, 0x100), pc):
            steps += 1
            m = re.match(r"(e\w\w|r\d+d), (0x[0-9a-f]+|\d+)$", op)
            if mn == "mov" and m:
                regs[m.group(1)] = int(m.group(2), 0)
                continue
            m = re.match(r"edx, (e\w\w|r\d+d)$", op)
            if mn == "mov" and m:
                regs["edx"] = regs.get(m.group(1))
                continue
            if mn == "call":
                t = int(op, 16) if op.startswith("0x") else None
                if t == QUERY_ADD_ZONE:
                    if zone is not None or regs.get("edx") is None:
                        return None
                    zone = regs["edx"]
                elif t == QUERY_ADD_CRITERION:
                    if regs.get("edx") is None or regs.get("r9d") is None:
                        return None
                    crits.append((regs["edx"], regs["r9d"], regs.get("r8d")))   # (criterion, value, compare)
                elif t == QUERY_REFERENCE:
                    ref = True
                elif t == OPP:
                    opp = True
                else:
                    return None
                continue
            m = re.match(r"byte ptr \[rbp \+ (0x[0-9a-f]+)\], 1$", op)
            if mn == "mov" and m:
                flags.append(int(m.group(1), 16) - 0x80)            # the query starts at rbp + 0x80
                continue
            if mn == "jmp":
                t = int(op, 16) if op.startswith("0x") else None
                if t == DEFAULT:
                    return ({"zone": zone, "opponent": opp, "flags": flags, "criteria": crits, "reference": ref}
                            if zone is not None else None)
                if t is None:
                    return None
                pc, moved = t, True
                break
            m = re.match(r"(r\d+d|e\w\w), (r\d+d|e\w\w)$", op)
            if mn == "mov" and m:
                regs[m.group(1)] = regs.get(m.group(2))
                continue
            m = re.match(r"(r\d+d|e\w\w), \1$", op)
            if mn == "xor" and m:
                regs[m.group(1)] = 0
                continue
            if mn in ("movzx", "lea", "mov", "movsx", "nop"):
                continue                                            # operand set-up (player word, query pointer)
            return None
        if not moved:
            return None
    return None


def main():
    x = _exe()
    acts = json.loads((HERE / "data" / "exe_actions.json").read_text(encoding="utf-8"))
    out = {}
    for k, v in acts.items():
        if "status 1 Power" not in v:
            continue
        d = decode(x, int(k))
        if d is not None:
            out[k] = d
    (HERE / "data" / "exe_perx_auto.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(out)} power actions decoded")


if __name__ == "__main__":
    main()
