"""Per-case dumps of the game's dispatchers, for reading code meanings from VGDD2.exe:
  conditions  0x1402e3410 (kind = entry+0x3C, 0..363)
  effects     0x1402f5140 (action, 0..422; data/exe_actions.json already names each case's act class / status)

    python -E -X utf8 -m vgsim.exe_cases            -> data/exe_condition_cases.txt + data/exe_conditions.json

Each case: up to 48 instructions from its address, stopping at a ret or a jump out of the case; calls are labelled with
names.txt / vtable owners. exe_conditions.json gives a one-line summary per kind (called functions, immediates); the
.txt is for reading. Read-only (the author's vgre.py on this project's VGDD2.exe).
"""
from __future__ import annotations

import json
import re

from .exe_fire_sites import HERE, _exe

DISPATCHERS = {"condition": 0x1402E3410}
CALL = re.compile(r"^0x([0-9a-f]+)$")


def dump(x, func):
    s, parts, _ = x.func_of(func)
    sw = max(x.switches(parts), key=lambda w: len(w["cases"]))
    cases = sw["cases"]
    targets = sorted(set(cases.values()))
    out, summ = [], {}
    for v in sorted(cases):
        t = cases[v]
        nxt = next((u for u in targets if u > t), t + 0x400)
        lines, calls, imms = [], [], []
        for a, size, mn, op in x.md.disasm_lite(x.rd(t, 0x600), t):
            lab = ""
            m = CALL.match(op)
            if mn == "call" and m:
                tgt = int(m.group(1), 16)
                name = x.names.get(tgt) or x.vf_name(tgt) or f"sub_{tgt:x}"
                calls.append(name)
                lab = f"   ; {name}"
            for h in re.findall(r"(?<![\w\[+])0x[0-9a-f]+(?![\w\]])", op):
                n = int(h, 16)
                if 1 < n < 0x10000 and mn in ("mov", "cmp", "sub", "add", "and", "test", "or"):
                    imms.append(n)
            lines.append(f"  {a:x}  {mn} {op}{lab}")
            if mn == "ret" or len(lines) >= 48 or a + size >= nxt and mn == "jmp":
                break
            if mn == "jmp" and m and not (t <= int(m.group(1), 16) < nxt):
                break
        out.append(f"== kind {v}  case {t:#x}" + (" (default)" if t == sw.get("default") else ""))
        out += lines
        summ[str(v)] = (f"case {t:#x}" + (" default" if t == sw.get("default") else "") +
                        (f": calls {', '.join(dict.fromkeys(calls))}" if calls else "") +
                        (f"; imm {', '.join(hex(n) for n in dict.fromkeys(imms))}" if imms else ""))
    return out, summ


HALF = {"ax": "eax", "bx": "ebx", "cx": "ecx", "dx": "edx", "si": "esi", "di": "edi", "r8w": "r8d", "r9w": "r9d",
        "r10w": "r10d", "r11w": "r11d", "r12w": "r12d", "r13w": "r13d", "r14w": "r14d", "r15w": "r15d"}


def history_conditions(text):
    """Condition kinds whose case is one history_query (0x14014f5b0) call: kind -> {type, flags (query +0x10), compare,
    count, neg}. The query sits on the stack: +0 player = [ctx+4] (`mov word [rbp+Q], dx` after `movzx edx, [rsi+4]`),
    +2 type; compare = r9d, count = [rsp+0x20]; "row" = the condition row's count_compare ([rbp+0x6838]) / count
    ([rbp+0x6840]); negated when the case ends in `xor al, 1`."""
    types = json.loads((HERE / "data" / "exe_history_types.json").read_text(encoding="utf-8"))
    blocks = re.split(r"^== kind (\d+) .*$", text, flags=re.M)
    out = {}
    for k, body in zip(blocks[1::2], blocks[2::2]):
        if body.count("history_query") != 1:
            continue
        q, vals, regs, cmp_, cnt = None, {}, {}, None, None
        lines = body.strip().splitlines()
        for ln in lines:
            ins = ln.split(None, 1)[1] if len(ln.split(None, 1)) > 1 else ""
            m = re.match(r"mov word ptr \[rbp \+ (0x[0-9a-f]+)\], dx$", ins)
            if m and q is None:
                q = int(m.group(1), 16)
            m = re.match(r"mov (\w+), (0x[0-9a-f]+|\d+)$", ins)
            if m:
                regs[m.group(1)] = int(m.group(2), 0)
            m = re.match(r"(?:movsx|movzx|mov) (\w+), (?:d?word ptr )?\[rbp \+ 0x68(38|40)\]$", ins)
            if m:
                regs[m.group(1)] = "row"
            m = re.match(r"mov (\w+), (\w+)$", ins)
            if m and m.group(2) in regs:
                regs[m.group(1)] = regs[m.group(2)]
            m = re.match(r"mov (?:word|dword|byte) ptr \[rbp \+ (0x[0-9a-f]+)\], (\w+)$", ins)
            if m and q is not None:
                src = m.group(2)
                v = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(HALF.get(src, src), src)
                vals[int(m.group(1), 16) - q] = v
            m = re.match(r"mov r9d, (.+)$", ins)
            if m:
                s = m.group(1)
                cmp_ = "row" if "0x6838" in s else regs.get(s, s)
            m = re.match(r"mov dword ptr \[rsp \+ 0x20\], (.+)$", ins)
            if m:
                s = m.group(1)
                cnt = "row" if "0x6840" in s else regs.get(s, s)
        t = vals.get(2)
        tail = body[body.index("history_query"):]
        out[k] = {"type": t if isinstance(t, int) else None,
                  "type_name": types.get(str(t), "?") if isinstance(t, int) else f"computed ({t})",
                  "flags": vals.get(0x10, 0) if isinstance(vals.get(0x10, 0), int) else None,
                  "compare": cmp_, "count": cnt, "neg": "xor al, 1" in tail.split("\n  ", 3)[1] if "\n  " in tail else False}
    return out


def filtered_history_conditions(text):
    """Condition kinds whose case fills a history query and calls sub_1402e1ed0 (history_query(hist, query.player, query,
    compare 1 '>=', count 1) = at least one record): kind -> {player "owner" / "opponent" (sub_140126e60 = 1 - p), type,
    flags (+0x10), pairs [(block, filter, value)], neg}. The pair list at query+0x20 filters the record's SOURCE card,
    at +0x3C the card the record is about (count dword, then (filter, value) dword pairs)."""
    types = json.loads((HERE / "data" / "exe_history_types.json").read_text(encoding="utf-8"))
    blocks = re.split(r"^== kind (\d+) .*$", text, flags=re.M)
    out = {}
    for k, body in zip(blocks[1::2], blocks[2::2]):
        if body.count("sub_1402e1ed0") != 1 or "history_query" in body:
            continue
        lines = [ln.split(None, 1)[1] for ln in body.strip().splitlines() if len(ln.split(None, 1)) > 1]
        q, player, regs, vals, pending, pairs = None, None, {}, {}, {}, []
        for i, ins in enumerate(lines):
            if ins.startswith("call") and "sub_140126e60" in ins:
                player = "opponent"
            m = re.match(r"movzx (\w+), word ptr \[rsi \+ 4\]$", ins)
            if m:
                player = player or "owner"
            m = re.match(r"mov word ptr \[rbp \+ (0x[0-9a-f]+)\], ax$", ins)
            if m and q is None and player:
                q = int(m.group(1), 16)
                continue
            m = re.match(r"mov (\w+), (0x[0-9a-f]+|\d+)$", ins)
            if m:
                regs[m.group(1)] = int(m.group(2), 0)
            m = re.match(r"mov (?:word|dword) ptr \[rbp \+ (0x[0-9a-f]+)\], (\w+)$", ins)
            if m and q is not None:
                src = m.group(2)
                v = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(HALF.get(src, src), regs.get(src))
                vals[int(m.group(1), 16) - q] = v
            m = re.match(r"mov dword ptr \[rsp \+ 0x3([04])\], (\w+)$", ins)
            if m:
                src = m.group(2)
                pending[m.group(1)] = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(src)
            m = re.match(r"mov qword ptr \[rbp \+ rcx\*8 \+ (0x[0-9a-f]+)\], rax$", ins)
            if m and q is not None and "0" in pending:
                off = int(m.group(1), 16) - q
                pairs.append(("source" if off == 0x24 else "card" if off == 0x40 else hex(off), pending.get("0"), pending.get("4")))
                pending = {}
        t = vals.get(2)
        tail = body[body.index("sub_1402e1ed0"):]
        nxt = tail.split("\n  ", 2)[1] if "\n  " in tail else ""
        out[k] = {"player": player, "type": t if isinstance(t, int) else None,
                  "type_name": types.get(str(t), "?") if isinstance(t, int) else "?",
                  "flags": vals.get(0x10, 0) if isinstance(vals.get(0x10, 0), int) else None,
                  "pairs": pairs, "neg": "xor al, 1" in nxt}
    return out


def subject_history_conditions(text):
    """Condition kinds that call sub_1402e1e70(query, compare, count): history_query with that compare / count, or, when
    count is 0, sub_14014f760 = any matching record. Pairs as filtered_history_conditions; ("card" / "source",
    "subject") = the row's subject block copied in (`mov rax, [rbp+0x6830]; mov rcx, [rax]`). compare / count "row" =
    the row's count_compare ([rbp+0x6838]) / count ([rbp+0x6840])."""
    types = json.loads((HERE / "data" / "exe_history_types.json").read_text(encoding="utf-8"))
    blocks = re.split(r"^== kind (\d+) .*$", text, flags=re.M)
    out = {}
    for k, body in zip(blocks[1::2], blocks[2::2]):
        if body.count("sub_1402e1e70") != 1:
            continue
        lines = [ln.split(None, 1)[1] for ln in body.strip().splitlines() if len(ln.split(None, 1)) > 1]
        q, player, regs, vals, pending, pairs, subj, cmp_, cnt = None, None, {}, {}, {}, [], False, None, None
        for ins in lines:
            if "sub_1402e1e70" in ins:
                break
            if ins.startswith("call") and "sub_140126e60" in ins:
                player = "opponent"
            if re.match(r"movzx (\w+), word ptr \[rsi \+ 4\]$", ins):
                player = player or "owner"
            m = re.match(r"mov word ptr \[rbp \+ (0x[0-9a-f]+)\], (?:ax|dx)$", ins)
            if m and q is None and player:
                q = int(m.group(1), 16)
                continue
            m = re.match(r"mov (\w+), (0x[0-9a-f]+|\d+)$", ins)
            if m:
                regs[m.group(1)] = int(m.group(2), 0)
            if re.match(r"mov rax, qword ptr \[rbp \+ 0x6830\]$", ins):
                subj = True
            m = re.match(r"mov (?:word|dword) ptr \[rbp \+ (0x[0-9a-f]+)\], (\w+)$", ins)
            if m and q is not None:
                src = m.group(2)
                v = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(HALF.get(src, src), regs.get(src))
                vals[int(m.group(1), 16) - q] = v
            m = re.match(r"mov dword ptr \[rsp \+ 0x3([04])\], (\w+)$", ins)
            if m:
                src = m.group(2)
                pending[m.group(1)] = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(src)
            m = re.match(r"mov qword ptr \[rbp \+ r[cd]x\*8 \+ (0x[0-9a-f]+)\], r[ac]x$", ins)
            if m and q is not None:
                off = int(m.group(1), 16) - q
                block = "source" if off == 0x24 else "card" if off == 0x40 else hex(off)
                if subj:
                    pairs.append((block, "subject", None))
                    subj = False
                elif "0" in pending:
                    pairs.append((block, pending.get("0"), pending.get("4")))
                    pending = {}
            m = re.match(r"(?:mov|movsx|movzx) (edx|r8d), (.+)$", ins)
            if m:
                s = m.group(2)
                v = "row" if ("0x6838" in s or "0x6840" in s) else (int(s, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", s) else regs.get(s, s))
                if m.group(1) == "edx":
                    cmp_ = v
                else:
                    cnt = v
            if ins == "xor r8d, r8d":
                cnt = 0
        t = vals.get(2)
        tail = body[body.index("sub_1402e1e70"):]
        nxt = tail.split("\n  ", 2)[1] if "\n  " in tail else ""
        out[k] = {"player": player, "type": t if isinstance(t, int) else None,
                  "type_name": types.get(str(t), "?") if isinstance(t, int) else "?",
                  "flags": vals.get(0x10, 0) if isinstance(vals.get(0x10, 0), int) else None,
                  "pairs": pairs, "compare": cmp_, "count": cnt, "neg": "xor al, 1" in nxt}
    return out


def per_card_history_conditions(text):
    """Condition kinds that call per_card_history 0x1402f1190(ctx, selector, query, compare [rsp+0x20], count
    [rsp+0x28]): the selector's cards (build_card_query + target_collect), then sub_1402e2970 counts the matching
    records' entries about the LAST card of that list (live card + version); count 0 = at least one, else <cmp> count.
    Query fields and pairs as filtered_history_conditions."""
    types = json.loads((HERE / "data" / "exe_history_types.json").read_text(encoding="utf-8"))
    blocks = re.split(r"^== kind (\d+) .*$", text, flags=re.M)
    out = {}
    for k, body in zip(blocks[1::2], blocks[2::2]):
        if body.count("per_card_history") != 1:
            continue
        lines = [ln.split(None, 1)[1] for ln in body.strip().splitlines() if len(ln.split(None, 1)) > 1]
        q, player, regs, vals, pending, pairs, subj, cmp_, cnt = None, None, {}, {}, {}, [], False, None, None
        for ins in lines:
            if "per_card_history" in ins:
                break
            if ins.startswith("call") and "sub_140126e60" in ins:
                player = "opponent"
            if re.match(r"movzx (\w+), word ptr \[rsi \+ 4\]$", ins):
                player = player or "owner"
            m = re.match(r"mov word ptr \[rbp \+ (0x[0-9a-f]+)\], (?:ax|dx)$", ins)
            if m and q is None and player:
                q = int(m.group(1), 16)
                continue
            m = re.match(r"mov (\w+), (0x[0-9a-f]+|\d+)$", ins)
            if m:
                regs[m.group(1)] = int(m.group(2), 0)
            if re.match(r"xor (\w+), \1$", ins):
                r = re.match(r"xor (\w+), \1$", ins).group(1)
                regs[r] = 0
                for half, full in HALF.items():
                    if full == r:
                        regs[half] = 0
            if re.match(r"mov rax, qword ptr \[rbp \+ 0x6830\]$", ins):
                subj = True
            m = re.match(r"(?:movsx|movzx|mov) (\w+), (?:d?word ptr )?\[rbp \+ 0x68(38|40)\]$", ins)
            if m:
                regs[m.group(1)] = "row"
            m = re.match(r"mov (?:word|dword) ptr \[rbp \+ (0x[0-9a-f]+)\], (\w+)$", ins)
            if m and q is not None:
                src = m.group(2)
                v = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(HALF.get(src, src), regs.get(src))
                vals[int(m.group(1), 16) - q] = v
            m = re.match(r"mov dword ptr \[rsp \+ 0x3([04])\], (\w+)$", ins)
            if m:
                src = m.group(2)
                pending[m.group(1)] = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(src)
            m = re.match(r"mov qword ptr \[rbp \+ r[cd]x\*8 \+ (0x[0-9a-f]+)\], r[ac]x$", ins)
            if m and q is not None:
                off = int(m.group(1), 16) - q
                block = "source" if off == 0x24 else "card" if off == 0x40 else hex(off)
                if subj:
                    pairs.append((block, "subject", None))
                    subj = False
                elif "0" in pending:
                    pairs.append((block, pending.get("0"), pending.get("4")))
                    pending = {}
            m = re.match(r"mov (?:dword|word) ptr \[rsp \+ 0x2([08])\], (\w+)$", ins)
            if m:
                src = m.group(2)
                v = int(src, 0) if re.match(r"^(0x[0-9a-f]+|\d+)$", src) else regs.get(HALF.get(src, src), regs.get(src))
                if m.group(1) == "0":
                    cmp_ = v
                else:
                    cnt = v
        t = vals.get(2)
        tail = body[body.index("per_card_history"):]
        nxt = tail.split("\n  ", 2)[1] if "\n  " in tail else ""
        out[k] = {"player": player, "type": t if isinstance(t, int) else None,
                  "type_name": types.get(str(t), "?") if isinstance(t, int) else "?",
                  "flags": vals.get(0x10, 0) if isinstance(vals.get(0x10, 0), int) else None,
                  "pairs": pairs, "compare": cmp_, "count": cnt, "neg": "xor al, 1" in nxt}
    return out


def main():
    x = _exe()
    for dim, func in DISPATCHERS.items():
        lines, summ = dump(x, func)
        (HERE / "data" / f"exe_{dim}_cases.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        (HERE / "data" / f"exe_{dim}s.json").write_text(json.dumps(summ, indent=1) + "\n", encoding="utf-8")
        print(f"{dim}: {len(summ)} cases -> data/exe_{dim}_cases.txt, data/exe_{dim}s.json")
    hc = history_conditions((HERE / "data" / "exe_condition_cases.txt").read_text(encoding="utf-8"))
    (HERE / "data" / "exe_history_conditions.json").write_text(json.dumps(hc, indent=1) + "\n", encoding="utf-8")
    print(f"history conditions: {len(hc)} kinds -> data/exe_history_conditions.json")
    fh = filtered_history_conditions((HERE / "data" / "exe_condition_cases.txt").read_text(encoding="utf-8"))
    (HERE / "data" / "exe_filtered_history_conditions.json").write_text(json.dumps(fh, indent=1) + "\n", encoding="utf-8")
    print(f"filtered history conditions: {len(fh)} kinds -> data/exe_filtered_history_conditions.json")
    sh = subject_history_conditions((HERE / "data" / "exe_condition_cases.txt").read_text(encoding="utf-8"))
    (HERE / "data" / "exe_subject_history_conditions.json").write_text(json.dumps(sh, indent=1) + "\n", encoding="utf-8")
    print(f"subject history conditions: {len(sh)} kinds -> data/exe_subject_history_conditions.json")
    pc = per_card_history_conditions((HERE / "data" / "exe_condition_cases.txt").read_text(encoding="utf-8"))
    (HERE / "data" / "exe_per_card_history_conditions.json").write_text(json.dumps(pc, indent=1) + "\n", encoding="utf-8")
    print(f"per-card history conditions: {len(pc)} kinds -> data/exe_per_card_history_conditions.json")


if __name__ == "__main__":
    main()
