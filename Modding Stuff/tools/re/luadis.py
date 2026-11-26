"""Lua 5.3 bytecode lister on top of luadump. usage: luadis.py FILE [function-name-regex]"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import luadump

OPS = "MOVE LOADK LOADKX LOADBOOL LOADNIL GETUPVAL GETTABUP GETTABLE SETTABUP SETUPVAL SETTABLE NEWTABLE SELF ADD SUB MUL MOD POW DIV IDIV BAND BOR BXOR SHL SHR UNM BNOT NOT LEN CONCAT JMP EQ LT LE TEST TESTSET CALL TAILCALL RETURN FORLOOP FORPREP TFORCALL TFORLOOP SETLIST CLOSURE VARARG EXTRAARG".split()


def rk(f, x):
    return repr(f["k"][x & 0xFF]) if x & 0x100 else f"R{x}"


def fmt(f, ins):
    op = ins & 0x3F
    a, c, b = (ins >> 6) & 0xFF, (ins >> 14) & 0x1FF, (ins >> 23) & 0x1FF
    bx = (ins >> 14) & 0x3FFFF
    sbx = bx - 131071
    n = OPS[op]
    if n == "LOADK":
        return f"R{a} = {f['k'][bx]!r}"
    if n == "GETTABUP":
        return f"R{a} = _ENV[{rk(f, c)}]"
    if n == "SETTABUP":
        return f"_ENV[{rk(f, b)}] = {rk(f, c)}"
    if n == "GETTABLE":
        return f"R{a} = R{b}[{rk(f, c)}]"
    if n == "SETTABLE":
        return f"R{a}[{rk(f, b)}] = {rk(f, c)}"
    if n == "SELF":
        return f"R{a} = R{b}:{rk(f, c)}"
    if n in ("EQ", "LT", "LE"):
        return f"if ({rk(f, b)} {n} {rk(f, c)}) != {a} skip"
    if n in ("JMP", "FORLOOP", "FORPREP", "TFORLOOP"):
        return f"{n} {sbx:+d}"
    if n in ("CALL", "TAILCALL"):
        return f"R{a}.. = R{a}({b - 1} args) -> {c - 1}"
    if n == "CLOSURE":
        return f"R{a} = closure#{bx}"
    if n in ("ADD", "SUB", "MUL", "DIV"):
        return f"R{a} = {rk(f, b)} {n} {rk(f, c)}"
    return f"{n} {a} {b} {c}"


def dump(f, name="main"):
    print(f"--- {name} lines {f['line']}-{f['last']} params {f['params']}")
    for i, ins in enumerate(f["code"]):
        print(f"{i:4} {fmt(f, ins)}")


def global_names(f):
    out = {}
    code = f["code"]
    for i, ins in enumerate(code):
        if ins & 0x3F == 8 and (ins >> 23) & 0x100 and i and code[i - 1] & 0x3F == 44:
            out[f["k"][(ins >> 23) & 0xFF]] = (code[i - 1] >> 14) & 0x3FFFF
    return out


if __name__ == "__main__":
    f = luadump.load(sys.argv[1])
    if len(sys.argv) > 2:
        for n, idx in global_names(f).items():
            if re.search(sys.argv[2], n):
                dump(f["protos"][idx], n)
    else:
        dump(f)
