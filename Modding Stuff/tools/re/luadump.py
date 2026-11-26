"""Minimal Lua 5.3 chunk reader: functions, constants, source. usage: luadump.py file.bla [--all]"""
import struct, sys, collections
from pathlib import Path


class R:
    def __init__(s, d):
        s.d, s.p = d, 0

    def b(s):
        s.p += 1
        return s.d[s.p - 1]

    def i(s):
        s.p += 4
        return struct.unpack_from("<i", s.d, s.p - 4)[0]

    def st(s):
        n = s.b()
        if n == 0xFF:
            n = struct.unpack_from("<Q", s.d, s.p)[0]
            s.p += 8
        if n == 0:
            return None
        v = s.d[s.p:s.p + n - 1]
        s.p += n - 1
        return v.decode("utf-8", "replace")


def func(r):
    f = {"source": r.st(), "line": r.i(), "last": r.i(), "params": r.b(), "vararg": r.b(), "stack": r.b()}
    f["stack_at"] = r.p - 1
    f["code_at"] = r.p
    n = r.i()
    f["code"] = struct.unpack_from(f"<{n}I", r.d, r.p)
    r.p += 4 * n
    f["k_at"] = r.p
    ks = []
    for _ in range(r.i()):
        t = r.b()
        if t == 0:
            ks.append(None)
        elif t == 1:
            ks.append(bool(r.b()))
        elif t == 3:
            ks.append(struct.unpack_from("<d", r.d, r.p)[0]); r.p += 8
        elif t == 0x13:
            ks.append(struct.unpack_from("<q", r.d, r.p)[0]); r.p += 8
        elif t in (4, 0x14):
            ks.append(r.st())
        else:
            raise ValueError(t)
    f["k"] = ks
    f["k_end"] = r.p
    nup = r.i()
    r.p += 2 * nup
    f["protos"] = [func(r) for _ in range(r.i())]
    f["lines_at"] = r.p
    n = r.i(); r.p += 4 * n
    f["lines_end"] = r.p
    f["locals"] = []
    for _ in range(r.i()):
        f["locals"].append(r.st()); r.i(); r.i()
    for _ in range(r.i()):
        r.st()
    return f


def load(path):
    return load_bytes(Path(path).read_bytes())


def load_bytes(d):
    r = R(d)
    r.p = 4 + 1 + 1 + 6 + 5 + 8 + 8
    r.b()
    return func(r)


def names(f):
    """Global functions defined by the main chunk: CLOSURE then SETTABUP _ENV "name"."""
    out = []
    code = f["code"]
    for idx, ins in enumerate(code):
        op = ins & 0x3F
        if op == 8:  # SETTABUP
            kb = (ins >> 23) & 0x1FF
            if kb & 0x100:
                out.append(f["k"][kb & 0xFF])
    return out


def strings(f):
    s = [k for k in f["k"] if isinstance(k, str)]
    for p in f["protos"]:
        s += strings(p)
    return s


def nums(f):
    s = [k for k in f["k"] if isinstance(k, int) and not isinstance(k, bool)]
    for p in f["protos"]:
        s += nums(p)
    return s


if __name__ == "__main__":
    for path in sys.argv[1:]:
        f = load(path)
        s = strings(f)
        print(f"== {Path(path).name}: source {f['source']}, {len(f['protos'])} functions, {len(s)} strings")
        print("  globals set:", names(f)[:80])
        print("  calls/strings:", [k for k, _ in collections.Counter(s).most_common(90)])
