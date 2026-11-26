"""Decompile the 3DS Vanguard game's AI scripts (ratonga engine, script/ai/recipe/NNN.rts, gzip after a u32 size) to readable
pseudo-code. Read only. Names come from CRC32 of every identifier in the decompressed game code + the script's own strings.
See notes/ai/cpu_ai_research_20261030.md.

python -E -X utf8 rts_decompile.py CODE_DEC.BIN AI_FOLDER OUT_FOLDER
"""
import collections
import gzip
import re
import struct
import sys
import zlib
from pathlib import Path

# (name, operand bytes). Stack ops are confirmed from the interpreter at 0x760ad0; arithmetic names are inferred.
LEN = {i: 1 for i in range(0x69)}
LEN.update({0x08: 2, 0x09: 5, 0x0a: 2, 0x0b: 3, 0x0c: 5, 0x0d: 5, 0x0e: 5, 0x4e: 2, 0x4f: 2, 0x50: 4, 0x51: 4, 0x52: 4, 0x56: 3,
            0x57: 3, 0x58: 3, 0x59: 4, 0x5b: 2, 0x5d: 3, 0x5e: 3, 0x5f: 3, 0x60: 3, 0x61: 5, 0x66: 5})
for op in (0x0f, 0x11, 0x13, 0x15, 0x17, 0x18, 0x1b, 0x1d, 0x1f, 0x21, 0x22, 0x24, 0x25, 0x26, 0x27, 0x28, 0x29):
    LEN[op] = 3
for op in (0x10, 0x12, 0x14, 0x16, 0x1a, 0x1c, 0x1e, 0x20):
    LEN[op] = 2
# operators: inferred from how the scripts use them (i < size, grade >= 3, 1 << n, flags |= 1024), not read from the handlers
BINARY = {0x34: "||", 0x35: "&&", 0x36: "==", 0x37: "!=", 0x38: "<=", 0x39: ">=", 0x3a: "<", 0x3b: ">", 0x3c: "|", 0x3d: "&",
          0x3e: "^", 0x3f: "<<", 0x40: ">>", 0x41: "+", 0x42: "-", 0x43: "*", 0x44: "/", 0x45: "%"}
UNARY = {0x46: "++", 0x47: "--", 0x48: "post++", 0x49: "post--", 0x4a: "-", 0x4b: "~", 0x4c: "!"}
ASSIGN = {op: f"as{op:02x}" for op in range(0x2a, 0x34)}
ASSIGN.update({0x2a: "+=", 0x2b: "-=", 0x31: "|=", 0x32: "&="})
CAST = {0x01: "cast01", 0x02: "bool", 0x03: "cast03", 0x04: "cast04", 0x05: "cast05"}


def varint(b, p):
    n = b[p]
    if n == 0xFC:
        return struct.unpack_from("<H", b, p + 1)[0], p + 3
    if n == 0xFD:
        return struct.unpack_from("<I", b, p + 1)[0], p + 5
    return n, p + 1


def named_prefix(data, crc):
    """Lock On Victory scripts start with their own name table, [varint count]([crc32][u8 length][name]...), then the G game's layout minus its first byte."""
    if data[0] == 0:
        return data, crc
    n, q = varint(data, 0)
    crc = dict(crc)
    for _ in range(n):
        h, length = struct.unpack_from("<IB", data, q)
        crc[h] = data[q + 5:q + 5 + length].decode("utf-8", "replace")
        q += 5 + length
    return bytes(1) + data[q:], crc


class Script:
    def __init__(self, data, crc):
        data, crc = named_prefix(data, crc)
        self.b, self.crc = data, dict(crc)
        self.has_wputs = struct.pack("<I", 0x368A5D91) in data
        b = data
        p = 2
        self.files = []
        for _ in range(b[1]):
            self.files.append(b[p + 1:p + 1 + b[p]].decode("utf-8", "replace"))
            p += 1 + b[p]
        n = b[p]
        self.types = {}
        for i in range(n):
            h, v = struct.unpack_from("<II", b, p + 1 + i * 8)
            self.types[v] = h
        self.funcs, self.table_end = self.walk()
        if self.has_wputs:
            n, c = varint(b, self.table_end + 7)
        else:          # h, count, count pairs (u32 code offset, u32 source position), u8, u8, varint length
            q = self.table_end + 5 + 8 * b[self.table_end + 4]
            n, c = varint(b, q + 2)     # after u8 params, u8 locals
        self.init = dict(hash=struct.unpack_from("<I", b, self.table_end)[0], native=False, nloc=0, code=c, len=n)
        self.pool = c + n
        if not self.has_wputs:      # the script's own functions come after the init code
            q = self.pool
            while len(self.funcs) < self.declared:
                h, flag = struct.unpack_from("<IB", b, q)
                if flag == 0:
                    self.funcs.append(dict(hash=h, native=True))
                    q += 5
                elif flag == 1:
                    h2 = struct.unpack_from("<I", b, q + 5)[0]
                    q2 = q + 10 + 8 * b[q + 9]
                    ln, c2 = varint(b, q2 + 2)
                    self.funcs.append(dict(hash=h, hash2=h2, native=False, nloc=b[q2 + 1], code=c2, len=ln))
                    q = c2 + ln
                else:
                    break
            self.pool = q

    def string(self, op, h):
        """Strings live after the code as [hash][varint length][bytes]: UTF-8 for op 0d, UTF-16 (length in characters) for 0e."""
        if h == 0xFFFFFFFF:
            return ""
        # the LAST copy of the hash: the same 4 bytes can also occur inside code after the pool start (11_narukami's names came
        # out as code bytes read as UTF-16, 2026-11-05)
        at = self.b.rfind(struct.pack("<I", h))
        if at < self.pool:
            return f"str_{h:08x}"
        n, q = varint(self.b, at + 4)
        raw = self.b[q:q + n] if op == 0x0d else self.b[q:q + n * 2]
        return raw.decode("utf-8" if op == 0x0d else "utf-16le", "replace")

    def typename(self, idx):
        return self.nm(self.types[idx]) if idx in self.types else f"type{idx}"

    def nm(self, h):
        return self.crc.get(h, f"fn_{h:08x}")

    def walk(self):
        b = self.b
        # the function table is the run of (hash, flag) records ending where the first scripted function's body starts:
        # search for the count that makes the records end cleanly
        low = 0x400 if self.has_wputs else 0        # Lock On Victory scripts drop unused natives, so its first record varies
        for start in range(low, min(len(b), 0x6000)):
            cnt, q = varint(b, start)
            if cnt < 40 or b[start] != 0xFC:
                continue
            first = struct.unpack_from("<I", b, q)[0]
            if self.crc.get(first) != "wputs" and (self.has_wputs or first not in self.crc):
                continue
            funcs, p = [], q
            self.declared = cnt
            for _ in range(cnt):
                h, flag = struct.unpack_from("<IB", b, p)
                if flag > 1:      # Lock On Victory: the count runs past the table, the init record comes first
                    if not self.has_wputs and len(funcs) > cnt // 2:
                        return funcs, p
                    break
                if flag == 0:
                    funcs.append(dict(hash=h, native=True))
                    p += 5
                else:
                    h2 = struct.unpack_from("<I", b, p + 5)[0]
                    if self.has_wputs:
                        nloc = b[p + 10]
                        ln, c = varint(b, p + 12)
                    else:      # Lock On Victory: h, 1, h2, k, k pairs (u32 type, u32 source position), u8 params, u8 locals, varint length
                        q2 = p + 10 + 8 * b[p + 9]
                        nloc = b[q2 + 1]
                        ln, c = varint(b, q2 + 2)
                    funcs.append(dict(hash=h, hash2=h2, native=False, nloc=nloc, code=c, len=ln))
                    p = c + ln
            if len(funcs) == cnt:
                return funcs, p
        raise SystemExit("function table not found")

    def fname(self, idx):
        if 0 <= idx < len(self.funcs):
            f = self.funcs[idx]
            return self.nm(f["hash"]) if f["native"] or f["hash"] in self.crc else f"sub_{idx}"
        return f"fn#{idx}"

    def call_base(self):
        """Lock On Victory calls: low numbers are built-in list and string methods, the rest the function table shifted by a per-file amount. Measured from is_rest = !is_stand."""
        if not hasattr(self, "_base"):
            self._base = 23
            names = [self.nm(f["hash"]) for f in self.funcs]
            if "card_t.is_rest" in names and "card_t.is_stand" in names:
                f = self.funcs[names.index("card_t.is_rest")]
                code = self.b[f["code"]:f["code"] + f["len"]]
                at = code.find(bytes([0x52]))
                if at >= 0:
                    self._base = struct.unpack_from("<H", code, at + 1)[0] - names.index("card_t.is_stand")
        return self._base

    def callee(self, idx):
        if self.has_wputs:
            return self.fname(idx)
        if idx < self.call_base():
            return {3: "size", 5: "push_back"}.get(idx, f"builtin{idx}")
        return self.fname(idx - self.call_base())

    def decompile(self, f):
        b = self.b
        pc, end = f["code"], f["code"] + f["len"]
        stack, out = [], []
        targets = set()
        q = pc
        while q < end:
            op = b[q]
            if op in (0x5d, 0x5f, 0x60):
                targets.add(q + struct.unpack_from("<h", b, q + 1)[0])
            q += LEN.get(op, 1)
        bad = q != end
        pop = lambda: stack.pop() if stack else "?"
        floor = 0        # a switch subject stays on the stack below this

        def flush():
            """A call whose value is left on the stack before a jump or label is a statement of its own: most score settings, __value_reset(v1, 9990000)."""
            while len(stack) > floor:
                out.append((pc, stack.pop(floor) + ";"))

        while pc < end:
            if pc in targets:
                flush()
                out.append((pc, f"L{pc - f['code']:x}:"))
            op = b[pc]
            ln = LEN.get(op, 1)
            u8 = b[pc + 1] if ln >= 2 else 0
            u16 = struct.unpack_from("<H", b, pc + 1)[0] if ln >= 3 else 0
            s16 = struct.unpack_from("<h", b, pc + 1)[0] if ln >= 3 else 0
            if op == 0x09:
                stack.append(str(struct.unpack_from("<i", b, pc + 1)[0]))
            elif op == 0x0a:
                stack.append(str(struct.unpack_from("<b", b, pc + 1)[0]))
            elif op == 0x0b:
                stack.append(str(s16))
            elif op == 0x0c:
                stack.append(f"{struct.unpack_from('<f', b, pc + 1)[0]:g}f")
            elif op in (0x0d, 0x0e):
                h = struct.unpack_from("<I", b, pc + 1)[0]
                stack.append(repr(self.string(op, h)))
            elif op in (0x0f, 0x10):
                stack.append(f"&{self.callee(u16 if op == 0x0f else u8)}")
            elif op in (0x11, 0x12):
                stack.append(f"g{u16 if op == 0x11 else u8}")
            elif op in (0x13, 0x14):
                stack.append(f"s{u16 if op == 0x13 else u8}")
            elif op in (0x15, 0x16):
                stack.append(f"v{u16 if op == 0x15 else u8}")
            elif op == 0x17:
                stack.append(f"{pop()}.f{u16}")
            elif op == 0x18:
                stack.append(f"this.f{u16}")
            elif op in (0x1b, 0x1c):
                stack.append(f"(g{u16 if op == 0x1b else u8} = {pop()})")
            elif op in (0x1d, 0x1e):
                stack.append(f"(s{u16 if op == 0x1d else u8} = {pop()})")
            elif op in (0x1f, 0x20):
                stack.append(f"(v{u16 if op == 0x1f else u8} = {pop()})")
            elif op == 0x21:
                v = pop(); o = pop()
                stack.append(f"({o}.f{u16} = {v})")
            elif op == 0x22:
                stack.append(f"(this.f{u16} = {pop()})")
            elif op in BINARY:
                r = pop(); l = pop()
                stack.append(f"({l} {BINARY[op]} {r})")
            elif op in UNARY:
                stack.append(f"{UNARY[op]}({pop()})")
            elif op in CAST:
                stack.append(f"{CAST[op]}({pop()})")
            elif op == 0x4d:
                r = pop(); l = pop()
                stack.append(f"{l}[{r}]")
            elif op == 0x06:
                stack.append("false")
            elif op == 0x07:
                stack.append("true")
            elif op == 0x28:
                if len(stack) > floor:
                    stack.append(f"(local v{u16} = {pop()})")
                else:
                    out.append((pc, f"local v{u16} = default;"))
            elif op == 0x58:
                stack.append(f"new {self.typename(u16)}")
            elif op in ASSIGN:
                r = pop(); l = pop()
                stack.append(f"({l} {ASSIGN.get(op, hex(op))} {r})")
            elif op == 0x50:
                argc = b[pc + 3]
                a = [pop() for _ in range(argc)][::-1]
                stack.append(f"{self.callee(u16)}({', '.join(a)})")
            elif op == 0x51:
                argc = b[pc + 3]
                o = pop()  # the interpreter takes the object from the top of the stack, then the arguments
                a = [pop() for _ in range(argc)][::-1]
                stack.append(f"{o}->{self.callee(u16)}({', '.join(a)})")
            elif op == 0x52:
                argc = b[pc + 3]
                a = [pop() for _ in range(argc)][::-1]
                stack.append(f"this->{self.callee(u16)}({', '.join(a)})")
            elif op == 0x59:
                argc = b[pc + 3]
                a = [pop() for _ in range(argc)][::-1]
                o = pop()
                stack.append(f"{o}->virt{u16}({', '.join(a)})")
            elif op in (0x4e, 0x4f):
                a = [pop() for _ in range(u8)][::-1]
                c = pop()
                stack.append(f"{c}({', '.join(a)})")
            elif op == 0x55:
                if stack:
                    out.append((pc, stack.pop() + ";"))
                floor = min(floor, len(stack))
            elif op == 0x53 or op == 0x5a:
                pass
            elif op == 0x54:
                stack.append(stack[-1] if stack else "?")
            elif op == 0x5b:
                pass
            elif op == 0x5c:
                pass
            elif op == 0x5d:
                flush()
                out.append((pc, f"goto L{pc + s16 - f['code']:x};"))
            elif op == 0x5f:
                out.append((pc, f"if (!{pop()}) goto L{pc + s16 - f['code']:x};"))
            elif op == 0x60:
                r = pop()
                floor = len(stack)
                out.append((pc, f"if (case {stack[-1] if stack else '?'} != {r}) goto L{pc + s16 - f['code']:x};"))
            elif op == 0x62:
                out.append((pc, "return;"))
            elif op == 0x63:
                out.append((pc, f"return {pop()};"))
            else:
                stack.append(f"<op{op:02x}{(' ' + b[pc + 1:pc + ln].hex()) if ln > 1 else ''}>")
            pc += ln
        return out, bad


def main():
    code, folder, outdir = Path(sys.argv[1]).read_bytes(), Path(sys.argv[2]), Path(sys.argv[3])
    outdir.mkdir(parents=True, exist_ok=True)
    idents = {m.decode() for m in re.findall(rb"[A-Za-z_][A-Za-z0-9_.]{1,60}", code)}
    crc = {zlib.crc32(s.encode()): s for s in idents}
    usage = collections.Counter()
    ops = collections.Counter()
    bad = total = 0
    for p in sorted(folder.glob("*.rtz")):
        data = gzip.decompress(p.read_bytes()[4:])
        s = Script(data, crc)
        data = s.b
        lines = [f"// {p.name}: {s.files[0]}, clan header {s.files[-1]}, {len(s.funcs)} functions"]
        body, wrong = s.decompile(s.init)
        bad += wrong
        lines.append("\nfunction _global_init")
        lines += [f"    {t}" for _, t in body]
        for i, f in enumerate(s.funcs):
            if f["native"]:
                usage[s.nm(f["hash"])] += 1
                continue
            total += 1
            body, wrong = s.decompile(f)
            bad += wrong
            lines.append(f"\nfunction {s.fname(i)}  // #{i}, locals {f['nloc']}, {f['len']} bytes{' DECODE-MISMATCH' if wrong else ''}")
            lines += [f"    {t}" for _, t in body]
            q = f["code"]
            while q < f["code"] + f["len"]:
                ops[data[q]] += 1
                q += LEN.get(data[q], 1)
        (outdir / f"{p.stem}.txt").write_text("\n".join(lines), encoding="utf-8")
    print(f"functions {total}, decode mismatches {bad}")
    print("opcode use", [(hex(k), v) for k, v in ops.most_common(40)])
    print("native calls imported", len(usage))
    (outdir / "_native_names.txt").write_text("\n".join(sorted(usage)), encoding="utf-8")


if __name__ == "__main__":
    main()
