"""The Super mod AI's static card tags, read straight from its dinput8.dll.

The DLL builds the Lua prelude `local A = { {id,"name",12 numbers,ty=..,...}, ... }` per deck (writer rva 0x234210,
decompile in output/super_dll_re/out/root_typed.c). Part of each row comes from the game's card data and a text
analyser (dynamic); this module rebuilds the STATIC part: every field the DLL copies from its own tables, in the
order it prints them. Layout (Ghidra base 0x2b5e90000):

  T1 0x2b63124a0  6028 x 0x50  id u32; mu sx uc sb lk uf up mr mk bz bc u8 (+4..+0xe); sr lr pr cd s16 (+0x10..+0x16);
                               lg ul s8 (+0x18,+0x19); sc dd ts tp u16 (+0x1a..+0x20); ak[12] s8 (+0x22);
                               rq[6] vk[4] kn[6] u16 (+0x2e,+0x3a,+0x42); tw u16 (+0x4e)
  T2 0x2b62ec040  1795 x 0x28  id; cp ck cw ow ot u8 (+4..+8); xc xu u32 (+0xc,+0x10); xp qp qg qr u8 (+0x14..+0x17);
                               qk u16 (+0x18); qn s16 (+0x1a); qn2 u16 (+0x1c); x5 cs u32 (+0x20,+0x24)
  T3 0x2b62dec60  4518 x 0xc   id; rd rv rk rr dz hc hx rp u8 (+4..+0xb)
  cpid 0x2b626bc20  9528 x (u16 id, u16 parent)   printed for every card, the id itself when not listed
  blobs A/B/C  (u16 id, u16 len, u32 off) rows 12674 / 2452 / 1702 -> varint tag streams (decoder rva 0x232130)
  blob D       u32 ids 0x2b6254900 (7591) + u32 offsets 0x2b624d260 + data 0x2b6226220; ids without a row use
               their alias from 0x2b625bfa0 (8080 x (u32 id, u32 alias)), only for ids 899..31520

Not static (left to the caller): the 12 base numbers, ty tr sh pw ab pf nk pk gs tf ca ba ox du mt, gb..gp, so, gf,
ru cr, cl, trp, dv, ra, dr, zr, vs, rf. `cs` is printed only in the DLL's second mode (DAT_2b7156d48 set).

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.super_tags [dll] [out.json]   # -> output/super_dll_re/super_tags.json + .lua
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DLL = ROOT / "output" / "super_dll_re" / "super_dinput8.dll"
GB = 0x2b5e90000

T1, T1_N = 0x2b63124a0, 0x178c
T2, T2_N = 0x2b62ec040, 0x703
T3, T3_N = 0x2b62dec60, 0x11a6
CPID, CPID_N = 0x2b626bc20, 0x2538
BLOBS = [(0x2b62959a0, 0x3182, 0x2b62ae5c0), (0x2b628a780, 0x994, 0x2b628f420), (0x2b62826e0, 0x6a6, 0x2b6285c20)]
D_IDS, D_OFF, D_DATA, D_N = 0x2b6254900, 0x2b624d260, 0x2b6226220, 0x1da7
ALIAS, ALIAS_N = 0x2b625bfa0, 0x1f90
TAG_NAMES = 0x2b61aef40  # char *[26], index = blob opcode


class Image:
    """The DLL mapped by its section headers (no pefile needed)."""

    def __init__(self, path):
        raw = Path(path).read_bytes()
        pe = struct.unpack_from("<I", raw, 0x3c)[0]
        nsec, optsize = struct.unpack_from("<H", raw, pe + 6)[0], struct.unpack_from("<H", raw, pe + 20)[0]
        self.secs = []
        for i in range(nsec):
            o = pe + 24 + optsize + 40 * i
            vsize, va, rsize, roff = struct.unpack_from("<IIII", raw, o + 8)
            self.secs.append((va, max(vsize, rsize), raw[roff:roff + rsize]))

    def rd(self, va, n):
        rva = va - GB
        for sva, size, data in self.secs:
            if sva <= rva < sva + size:
                b = data[rva - sva:rva - sva + n]
                return b + bytes(n - len(b))  # .bss tail reads as zero
        raise ValueError(f"va {va:x} not mapped")

    def u(self, fmt, va):
        return struct.unpack_from(fmt, self.rd(va, struct.calcsize(fmt)))

    def cstr(self, va):
        b = self.rd(va, 64)
        return b[:b.index(0)].decode("latin1")


def _varint(b, i):
    """LEB128 as the DLL reads it: at most 5 bytes, stops at the end of the blob."""
    v = shift = 0
    while i < len(b):
        c = b[i]
        i += 1
        v |= (c & 0x7f) << shift
        if c < 0x80:
            break
        shift += 7
        if shift == 35:
            break
    return v & 0xffffffff, i


def _zigzag(v):
    return -((v + 1) >> 1) if v & 1 else v >> 1


# characters the DLL lets through in a pm="..." string (mask test at rva 0x232a00)
_PM_OK = {c for c in range(0x23, 0x5b) if (0xffffffc5ffe681 >> (c - 0x23)) & 1} | set(range(0x61, 0x7b))


def decode_blob(b, names):
    """One card's tag stream -> (Lua text exactly as the DLL prints it, {name: python value})."""
    out, vals, i = [], {}, 0

    def vlist(signed):
        nonlocal i
        n, i = _varint(b, i)
        items = []
        for _ in range(n):
            if i >= len(b):
                break
            v, i = _varint(b, i)
            items.append(_zigzag(v) if signed else v)
        return items

    def lua(items):
        return "{" + ",".join(map(str, items)) + "}"

    while i < len(b):
        op = b[i]
        i += 1
        if not 1 <= op <= 0x19:
            return "".join(out), vals, False
        if op == 0x19:  # pm: a raw name string, printed only when every byte is in the allowed set
            n, i = _varint(b, i)
            s = b[i:i + n]
            if n and n <= len(b) - i and all(c in _PM_OK for c in s):
                out.append(f',pm="{s.decode()}"')
                vals["pm"] = s.decode()
            i += min(n, len(b) - i)
            continue
        name = names[op]
        out.append(f",{name}=")
        if op < 3:  # {[k]={u,...},...}
            n, i = _varint(b, i)
            parts, d = [], {}
            for _ in range(n):
                if i >= len(b):
                    break
                k, i = _varint(b, i)
                d[k] = vlist(False)
                parts.append(f"[{k}]={lua(d[k])}")
            out.append("{" + ",".join(parts) + "}")
            vals[name] = d
        elif (1 << op) & 0x1112018:  # single unsigned
            v, i = _varint(b, i)
            out.append(str(v))
            vals[name] = v
        elif (1 << op) & 0x4001e0:  # {{u,...},...}
            n, i = _varint(b, i)
            lists = []
            for _ in range(n):
                if i >= len(b):
                    break
                lists.append(vlist(False))
            out.append("{" + ",".join(map(lua, lists)) + "}")
            vals[name] = lists
        elif op == 0xe:  # vg: {[k]={{{u,u,d,d},...},...},...}
            n, i = _varint(b, i)
            parts, d = [], {}
            for _ in range(n):
                if i >= len(b):
                    break
                k, i = _varint(b, i)
                groups = []
                if i < len(b):
                    m, i = _varint(b, i)
                    for _ in range(m):
                        if i >= len(b):
                            break
                        cnt, i = _varint(b, i)
                        quads = []
                        for _ in range(cnt):
                            if i >= len(b):
                                break
                            a, i = _varint(b, i)
                            q = [a, 0, 0, 0]
                            if i < len(b):
                                q[1], i = _varint(b, i)
                                if i < len(b):
                                    c, i = _varint(b, i)
                                    q[2] = _zigzag(c)
                                    if i < len(b):
                                        c, i = _varint(b, i)
                                        q[3] = _zigzag(c)
                            quads.append(q)
                        groups.append(quads)
                d[k] = groups
                parts.append(f"[{k}]={{" + ",".join("{" + ",".join(map(lua, g)) + "}" for g in groups) + "}")
            out.append("{" + ",".join(parts) + "}")
            vals[name] = d
        else:  # plain list; vx is signed
            items = vlist(op == 0xf)
            out.append(lua(items))
            vals[name] = items
    return "".join(out), vals, True


def _bsearch(img, base, n, stride, cid, fmt="<I"):
    lo, hi = 0, n - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        k = img.u(fmt, base + mid * stride)[0]
        if k == cid:
            return mid
        lo, hi = (mid + 1, hi) if k < cid else (lo, mid - 1)
    return None


def extract(dll=DLL):
    img = Image(dll)
    names = [None] + [img.cstr(img.u("<Q", TAG_NAMES + 8 * k)[0]) for k in range(1, 0x19)]
    cards = {}

    def card(cid):
        return cards.setdefault(cid, {"text": [], "tags": {}})

    # T1 + T2 + T3 + cpid go out in one block per card, in the DLL's order
    t1 = {}
    for r in range(T1_N):
        rec = img.rd(T1 + r * 0x50, 0x50)
        cid = struct.unpack_from("<I", rec)[0]
        mu, sx, uc, sb, lk, uf, up, mr, mk, bz, bc = rec[4:0xf]
        sr, lr, pr, cd = struct.unpack_from("<4h", rec, 0x10)
        lg, ul = struct.unpack_from("<2b", rec, 0x18)
        sc, dd, ts, tp = struct.unpack_from("<4H", rec, 0x1a)
        ak = struct.unpack_from("<12b", rec, 0x22)
        rq, vk, kn = (struct.unpack_from(f"<{n}H", rec, o) for n, o in ((6, 0x2e), (4, 0x3a), (6, 0x42)))
        tw = struct.unpack_from("<H", rec, 0x4e)[0]
        f = []
        if mu: f.append(("mu", mu))
        if sx: f += [("sx", sx), ("sr", sr)]
        if uc: f.append(("uc", uc))
        if sb: f.append(("sb", sb))
        if sc: f.append(("sc", sc))
        if ts: f.append(("ts", ts))
        if tp: f.append(("tp", tp))
        if lk: f += [("lk", lk), ("lr", lr), ("lg", lg)]
        if ul >= 0: f += [("ul", ul), ("uf", uf)]
        if up: f.append(("up", up))
        if pr: f.append(("pr", pr))
        if mr: f.append(("mr", mr))
        if mk: f.append(("mk", mk))
        if bz: f.append(("bz", bz))
        if bc: f.append(("bc", bc))
        if dd: f.append(("dd", dd))
        if cd >= 0: f.append(("cd", cd))
        if tw: f.append(("tw", tw))
        t1[cid] = (f, {k: v for k, v in enumerate(ak) if v}, rq, vk, kn)

    t2 = {}
    for r in range(T2_N):
        rec = img.rd(T2 + r * 0x28, 0x28)
        cid = struct.unpack_from("<I", rec)[0]
        cp, ck, cw, ow, ot = rec[4:9]
        xc, xu = struct.unpack_from("<2I", rec, 0xc)
        xp, qp, qg, qr = rec[0x14:0x18]
        qk, = struct.unpack_from("<H", rec, 0x18)
        qn, qn2 = struct.unpack_from("<hH", rec, 0x1a)
        x5, cs = struct.unpack_from("<2I", rec, 0x20)
        f = []
        if cp: f += [("cp", cp), ("ck", ck)]
        if cw: f.append(("cw", cw))
        if ow or ot: f += [("ow", ow), ("ot", ot)]
        if xc: f.append(("xc", xc))
        if xu: f.append(("xu", xu))
        if xp: f.append(("xp", xp))
        if qp: f += [("qp", qp), ("qk", qk), ("qg", qg), ("qr", qr)]
        if qn or qn2: f += [("qn", qn), ("qn2", qn2)]
        if x5: f.append(("x5", x5))
        t2[cid] = (f, cs)

    t3 = {}
    for r in range(T3_N):
        rec = img.rd(T3 + r * 0xc, 0xc)
        cid = struct.unpack_from("<I", rec)[0]
        if any(rec[4:0xc]):
            t3[cid] = list(zip(("rd", "rv", "rk", "rr", "dz", "hc", "hx", "rp"), rec[4:0xc]))

    cpid = {}
    for r in range(CPID_N):
        k, v = img.u("<HH", CPID + 4 * r)
        cpid.setdefault(k, v)  # lower_bound: the first row with that id wins

    blobs = [{} for _ in range(4)]
    for t, (tab, n, data) in enumerate(BLOBS):
        for r in range(n):
            cid, ln, off = img.u("<HHI", tab + 8 * r)
            blobs[t].setdefault(cid, img.rd(data + off, ln))
    d_off = [img.u("<I", D_OFF + 4 * r)[0] for r in range(D_N + 1)]
    d_ids = {img.u("<I", D_IDS + 4 * r)[0]: r for r in range(D_N)}
    alias = {}
    for r in range(ALIAS_N):
        a, b = img.u("<II", ALIAS + 8 * r)
        alias.setdefault(a, b & 0x7fffffff)

    def blob_d(cid):
        for key in (cid, alias.get(cid) if 899 <= cid < 899 + 0x779e else None):
            if key is None:
                return None
            r = d_ids.get(key)
            if r is not None:
                lo, hi = d_off[r], d_off[r + 1]
                return img.rd(D_DATA + lo, hi - lo) if hi > lo else None
            if key == cid and alias.get(cid) == cid:
                return None
        return None

    ids = sorted(set(t1) | set(t2) | set(t3) | set(cpid) | set().union(*blobs) | set(d_ids) | set(alias))
    bad = []
    for cid in ids:
        c = card(cid)
        tags, text = c["tags"], c["text"]
        f1, ak = t1[cid][:2] if cid in t1 else ([], {})
        f2, cs = t2.get(cid, ([], 0))
        f3 = t3.get(cid, [])
        tags.update(f1 + f2 + f3)
        text.append("".join(f",{k}={v}" for k, v in f1))
        if ak:  # ak sits between T1 and T2 in the DLL's output
            tags["ak"] = ak
            text.append(",ak={" + "".join(f"[{k}]={v}," for k, v in ak.items()) + "}")
        text.append("".join(f",{k}={v}" for k, v in f2 + f3))
        if cs:
            tags["cs"] = cs
        if cid in t1:
            _, _, rq, vk, kn = t1[cid]
            for nm, vals, as_set in (("rq", rq, False), ("vk", vk, False), ("kn", kn, True)):
                vals = [v for v in vals if v]
                if vals:
                    tags[nm] = vals
                    text.append(f",{nm}={{" + "".join(f"[{v}]=true," if as_set else f"{v}," for v in vals) + "}")
        for t, blob in enumerate(blobs + [None]):
            raw = blob.get(cid) if blob is not None else blob_d(cid)
            if raw:
                s, v, ok = decode_blob(raw, names)
                text.append(s)
                for k, val in v.items():
                    tags.setdefault(k, val)  # first table wins when two carry the same tag
                if not ok:
                    bad.append((cid, "ABCD"[t]))
        c["cpid"] = cpid.get(cid, cid)
    return cards, bad, names


def main(argv):
    dll = Path(argv[0]) if argv else DLL
    out = Path(argv[1]) if len(argv) > 1 else DLL.parent / "super_tags.json"
    cards, bad, names = extract(dll)
    out.write_text(json.dumps({str(k): {"cpid": v["cpid"], "tags": v["tags"], "lua": "".join(v["text"])}
                               for k, v in cards.items()}, indent=0, default=list), encoding="utf-8")
    lua = out.with_suffix(".lua")
    with open(lua, "w", encoding="utf-8", newline="\n") as f:
        f.write("-- Super mod static card tags (vgsim.super_tags); row text = what the DLL appends after the base fields\n")
        f.write("SUPER_TAGS = {\n")
        for k, v in cards.items():
            f.write(f'[{k}]="{"".join(v["text"]).replace(chr(34), chr(92) + chr(34))}",\n')
        f.write("}\n")
    print(f"{len(cards)} cards -> {out} + {lua.name}; tag names {names[1:]}; undecodable blobs {len(bad)} {bad[:10]}")


if __name__ == "__main__":
    main(sys.argv[1:])
