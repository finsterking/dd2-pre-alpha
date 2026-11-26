"""Where VGDD2.exe fires each trigger event: every call to the fire functions with the event number (dx) traced back from
the call, the function it sits in and the C++ class whose vtable holds that function (or, for a helper, the classes of its
callers). An event's meaning is WHERE it is fired (RE note vgdd2-engine-triggers); the dispatcher case
(data/exe_events.json) only adds the turn / phase / subject checks.

    python -E -X utf8 -m vgsim.exe_fire_sites            -> data/exe_fire_sites.json

Read-only: uses the author's disassembler (authors_repo/VGDD2-Fan-Mod/re/vgre.py) on this project's VGDD2.exe.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parents[1]
GAME = WORK.parent
FIRE = {0x140313080: "fire_event", 0x140312ED0: "fire_event_source", 0x140313940: "fire_event_list",
        0x140313200: "event_core_walk"}
IMM = re.compile(r"^(?:0x)?([0-9a-f]+)$")
R32 = {"edx": "rdx", "ebx": "rbx", "esi": "rsi", "edi": "rdi", "ebp": "rbp", "eax": "rax", "ecx": "rcx",
       "r8d": "r8", "r9d": "r9", "r10d": "r10", "r11d": "r11", "r12d": "r12", "r13d": "r13", "r14d": "r14", "r15d": "r15"}
FAM = {v: k for k, v in R32.items()}


def _exe():
    sys.path.insert(0, str(WORK / "authors_repo" / "VGDD2-Fan-Mod" / "re"))
    import vgre
    return vgre.Exe(str(GAME / "VGDD2.exe"))


def _event_at(x, site):
    """The value in edx at `site` (a call): the last write to edx before it in its function piece, followed through one
    register move; None when it is not a constant."""
    s, e, _ = x.func_bounds(site)
    ins = [i for i in x.md.disasm_lite(x.rd(s, site - s), s)]
    want = {"edx", "dx", "rdx"}
    for a, _sz, mn, op in reversed(ins[-40:]):
        parts = [p.strip() for p in op.split(",")]
        if len(parts) != 2 or parts[0] not in want:
            continue
        if mn not in ("mov", "movzx", "xor", "lea"):
            return None
        src = parts[1]
        if mn == "xor" and src in want:
            return 0
        m = IMM.match(src)
        if m and mn == "mov":
            return int(m.group(1), 16)
        if mn in ("mov", "movzx") and (src in R32 or src in FAM):
            fam = src if src in FAM else R32[src]
            want = {fam, FAM[fam], {"rbx": "bx", "rsi": "si", "rdi": "di", "rax": "ax", "rcx": "cx"}.get(fam, "")}
            continue
        return None
    return None


def scan():
    x = _exe()
    rt = x.rtti()["slots"]
    sites = x.code_refs(lambda t: t in FIRE)
    out = defaultdict(list)
    unresolved = []
    callers_cache = {}

    def owners(func):
        o = rt.get(func)
        if o:
            return sorted({f"{c}::vf{i}" for c, _v, i, _ in o})[:4]
        if func not in callers_cache:
            refs = [r for r in x.code_refs(lambda t: t == func) if r[3] in ("call", "jmp")]
            names = set()
            for r in refs[:12]:
                f2 = x.func_of(r[0])[0]
                o2 = rt.get(f2)
                names |= {f"{c}::vf{i}" for c, _v, i, _ in o2} if o2 else {x.func_label(f2)}
            callers_cache[func] = sorted(names)[:6]
        return ["via " + n for n in callers_cache[func]]
    for site, target, _text, kind in sites:
        if kind != "call":
            continue
        ev = _event_at(x, site)
        func = x.func_of(site)[0]
        rec = {"site": f"{site:#x}", "fire": FIRE[target], "func": x.func_label(func), "owner": owners(func)}
        if ev is None:
            unresolved.append(rec)
        else:
            out[ev].append(rec)
    return {str(k): v for k, v in sorted(out.items())}, unresolved


def main():
    table, unresolved = scan()
    p = HERE / "data" / "exe_fire_sites.json"
    p.write_text(json.dumps({"events": table, "unresolved": unresolved}, indent=1) + "\n", encoding="utf-8")
    print(f"{sum(len(v) for v in table.values())} sites for {len(table)} events, {len(unresolved)} with a computed event -> {p}")


if __name__ == "__main__":
    main()
