"""Zone tables read from VGDD2.exe (read-only, the author's vgre.py on this project's VGDD2.exe):

  zone_high_resolve 0x1400b8980   selector zone HIGH half (index = high - 1, two-level table) -> calls of
                                  query_add_zone(query, Z, sub) and other routines
  query_zone_physical 0x14011ef60 query zone Z -> ePosition list (case = Z - 1, checked against the cards' texts)
  zone_low qualifiers 0x1400b5f50 selector zone LOW half -> query criteria / flags

    python -E -X utf8 -m vgsim.exe_zones       -> data/exe_zone_high.json, data/exe_query_zones.json, data/exe_zone_low.txt
"""
from __future__ import annotations

import json
import re
import struct

from .exe_fire_sites import HERE, _exe

POSITIONS = {1: "VC", 2: "BC", 3: "FL", 4: "FR", 5: "BL", 6: "BR", 7: "GC", 8: "deck", 9: "hand", 10: "soul", 11: "drop",
             12: "damage", 13: "trigger", 14: "bind", 15: "removed", 16: "ride_deck", 17: "order_zone", 18: "generation",
             19: "crest", 20: "looked", 21: "token", 22: "fighter", 23: "order_area", 24: "prison", 25: "scout",
             26: "energy", 35: "gauge"}
CALL = re.compile(r"^0x([0-9a-f]+)$")


FUNC_LO, FUNC_HI = 0x1400B8980, 0x1400B8EB4


def _walk(x, start, stop, limit=120):
    """Instructions from start, following unconditional jumps inside the resolver, until ret (conditional branches are
    not taken: the straight path)."""
    out, pc, seen = [], start, set()
    while len(out) < limit and pc not in seen:
        seen.add(pc)
        moved = False
        for a, size, mn, op in x.md.disasm_lite(x.rd(pc, 0x400), pc):
            out.append((a, size, mn, op))
            if mn == "ret" or len(out) >= limit:
                return out
            if mn == "jmp":
                m = CALL.match(op)
                if m and FUNC_LO <= int(m.group(1), 16) < FUNC_HI:
                    pc, moved = int(m.group(1), 16), True
                    break
                return out                                  # (a tail jump out: the caller records it)
        if not moved:
            break
    return out


def zone_high(x):
    base = x.base
    res = {}
    targets = {}
    for idx in range(0, 0x95):
        tb = x.img[0xB8FC4 + idx]
        t = base + struct.unpack_from("<I", x.img, 0xB8EB4 + tb * 4)[0]
        targets.setdefault(t, []).append(idx + 1)
    starts = sorted(targets)
    for t in starts:
        nxt = next((u for u in starts if u > t), t + 0x200)
        regs, adds, calls, flags = {}, [], [], []
        for a, size, mn, op in _walk(x, t, nxt):
            m = re.match(r"(e\w\w|r\d+d), (0x[0-9a-f]+|\d+)$", op)
            if mn == "mov" and m:
                regs[m.group(1)] = int(m.group(2), 0)
            if mn == "xor":
                m2 = re.match(r"(e\w\w|r\d+d), \1$", op)
                if m2:
                    regs[m2.group(1)] = 0
            if mn == "or" and re.match(r"r8d, 0xffffffff$", op):
                regs["r8d"] = -1
            if mn in ("call", "jmp") and CALL.match(op) and (mn == "call" or int(op, 16) == 0x14011AE80):
                tgt = int(op, 16)
                if tgt == 0x14011AE80:
                    adds.append((regs.get("edx"), regs.get("r8d")))
                else:
                    calls.append(x.names.get(tgt) or f"sub_{tgt:x}")
            m = re.match(r"byte ptr \[r\w+ \+ (0x[0-9a-f]+)\], (\w+)$", op)
            if mn == "mov" and m:
                flags.append((m.group(1), m.group(2)))
        for hi in targets[t]:
            res[hi] = {"case": hex(t), "zones": adds, "calls": calls, "flags": flags}
    return res


def query_zones(x):
    """Query zone Z -> ePositions, from query_zone_physical's case Z - 1 (the words it appends)."""
    from .exe_cases import dump
    lines, _ = dump(x, 0x14011EF60)
    txt = "\n".join(lines)
    out = {}
    blocks = re.split(r"^== kind (\d+) +case (0x[0-9a-f]+).*$", txt, flags=re.M)
    for i in range(1, len(blocks), 3):
        k, body = int(blocks[i]), blocks[i + 2]
        pos = [int(v, 0) for v in re.findall(r"mov word ptr \[r\w+ \+ r\w+\*2\], (0x[0-9a-f]+|\d+)", body)]
        out[k + 1] = {"positions": pos, "names": [POSITIONS.get(p, p) for p in pos],
                      "calls": [c.split(";")[-1].strip() for c in re.findall(r"call [^\n]+", body)][:4]}
    return out


def main():
    x = _exe()
    zh = zone_high(x)
    (HERE / "data" / "exe_zone_high.json").write_text(json.dumps({str(k): v for k, v in sorted(zh.items())}, indent=1) + "\n",
                                                     encoding="utf-8")
    qz = query_zones(x)
    (HERE / "data" / "exe_query_zones.json").write_text(json.dumps({str(k): v for k, v in sorted(qz.items())}, indent=1) + "\n",
                                                       encoding="utf-8")
    from .exe_cases import dump
    lines, _ = dump(x, 0x1400B5F50)
    (HERE / "data" / "exe_zone_low.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"zone highs {len(zh)}, query zones {len(qz)}, zone low cases dumped")


if __name__ == "__main__":
    main()
