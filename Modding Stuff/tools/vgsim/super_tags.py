"""The Super mod AI's static card tags, read straight from its dinput8.dll.

The DLL builds the Lua prelude `local A = { {id,"name",12 numbers,ty=..,...}, ... }` per deck (writer rva 0x234210,
decompile in output/super_dll_re/out/root_typed.c). Part of each row comes from the game's card data and a text
analyser (dynamic); this module rebuilds the STATIC part: every field the DLL copies from its own tables, in the
order it prints them. Every build moves the tables, so locate() finds them by shape (lea target + sorted ids + the
row count as a nearby imm32; ALIAS_SPAN from the repeated `x - 899 < SPAN` check). Layout of the 11-15 DLL
(Ghidra base 0x2b5e90000; FIX54 12-02: same row formats, 28,196 ids, alias span 899..32767):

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
    python -E -X utf8 -m vgsim.super_tags "F:/DD2 Super mod/dinput8.dll" "F:/DD2 Super Mod Data/cpu_ai/card_tags/super_tags.json"
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DLL = ROOT / "output" / "super_dll_re" / "super_dinput8.dll"  # the 11-15 DLL (super_ai.py emulates this one)
GB = 0x2b5e90000  # its image base; the constants below are ITS layout, kept as the locate() regression reference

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
        self.gb = struct.unpack_from("<Q", raw, pe + 24 + 24)[0]
        self.secs, self.named = [], {}
        for i in range(nsec):
            o = pe + 24 + optsize + 40 * i
            vsize, va, rsize, roff = struct.unpack_from("<IIII", raw, o + 8)
            self.secs.append((va, max(vsize, rsize), raw[roff:roff + rsize]))
            self.named[raw[o:o + 8].rstrip(b"\0").decode("latin1")] = self.secs[-1]

    def rd(self, va, n):
        rva = va - self.gb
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


def locate(img):
    """Find every table in THIS DLL by shape, not by fixed address (offsets move with each Super mod build).

    A table = an .rdata address the code loads with `lea r, [rip+X]` whose rows (fixed stride) have sorted ids, and
    whose row count n (or n-1, the binary search's hi) is an imm32 `mov` within 0x600 bytes of one of those leas."""
    import bisect
    from collections import defaultdict
    tva, tsize, text = img.named[".text"]
    rva_, rsize, _ = img.named[".rdata"]
    lea, ipos, ival = defaultdict(list), [], []
    for i in range(len(text) - 7):
        b = text[i]
        if b in (0x48, 0x4c) and text[i + 1] == 0x8d and (text[i + 2] & 0xc7) == 5:
            t = tva + i + 7 + struct.unpack_from("<i", text, i + 3)[0]
            if rva_ <= t < rva_ + rsize:
                lea[t].append(tva + i)
        if 0xb8 <= b <= 0xbf:
            ipos.append(tva + i)
            ival.append(struct.unpack_from("<I", text, i + 1)[0])
    rd = lambda rva, fmt: struct.unpack_from(fmt, img.rd(img.gb + rva, struct.calcsize(fmt)))

    def near_imm(t, vals, d=0x600):
        for p in lea[t]:
            for q in range(bisect.bisect_left(ipos, p - d), bisect.bisect_right(ipos, p + d)):
                if ival[q] in vals:
                    return True
        return False

    def run(t, stride, fmt, strict, maxid=65535):
        prev = n = 0
        while t + (n + 1) * stride <= rva_ + rsize:
            v = rd(t + n * stride, fmt)[0]
            if v > maxid or v < prev or (strict and (v == prev and n or v == 0)):
                break
            prev, n = v, n + 1
        return n

    def tables(stride, fmt, strict, ok=lambda t, n: True):
        out = []
        for t in sorted(lea):
            n = run(t, stride, fmt, strict)
            if n >= 200 and near_imm(t, (n - 1, n)) and ok(t, n):
                out.append((t, n))
        return out

    def one(name, found):
        if len(found) != 1:
            raise ValueError(f"super_tags.locate: {name} candidates {[(hex(t), n) for t, n in found]}")
        return found[0]

    def contiguous(t, n):  # blob index rows: u16 id, u16 len, u32 off with off[k+1] >= off[k] + len[k]
        rows = [rd(t + 8 * k, "<HHI") for k in range(n)]
        return all(rows[k + 1][2] >= rows[k][2] + rows[k][1] for k in range(n - 1))

    loc = {}
    for name, stride in (("T1", 0x50), ("T2", 0x28), ("T3", 0xc), ("D_IDS", 4)):
        found = tables(stride, "<I", True)
        probed = [(t, n) for t, n in found if near_imm(t, (rd(t + (n - 1) // 2 * stride, "<I")[0],))]
        loc[name] = one(name, probed if len(found) > 1 and probed else found)  # probe = the search's first mid key
    d_ids, d_n = loc["D_IDS"]
    cp = tables(4, "<H", False, lambda t, n: t != d_ids and run(t, 4, "<I", True, 1 << 31) < n)
    loc["CPID"] = max(cp, key=lambda x: x[1])  # shortcut: biggest u16-pair table near its count, re-check if tags look off
    blobs = tables(8, "<H", False, contiguous)
    alias = [x for x in tables(8, "<I", False) if not contiguous(*x)]
    a0 = max(alias, key=lambda x: x[1])
    if any(img.rd(img.gb + t, 8 * n) != img.rd(img.gb + a0[0], 8 * a0[1]) for t, n in alias if n == a0[1]):
        raise ValueError("super_tags.locate: alias table copies differ")
    loc["ALIAS"] = a0
    blob_rows = []
    for t, n in sorted(blobs, key=lambda x: min(lea[x[0]])):  # A, B, C = the order the writer's code reads them
        end = t + 8 * n
        data = min(x for x in lea if x >= end)
        last = rd(t + 8 * (n - 1), "<HHI")
        assert data - end < 0x40 and data + last[2] + last[1] <= rva_ + rsize, hex(t)
        blob_rows.append((t, n, data))
    if len(blob_rows) != 3:
        raise ValueError(f"super_tags.locate: {len(blob_rows)} blob tables, expected 3")
    loc["BLOBS"] = blob_rows
    near = sorted(lea)  # the offsets / data leas are not always close to the id search
    offs = [x for x in near if x + 4 * d_n < rva_ + rsize and rd(x, "<I")[0] == 0 and rd(x + 4 * d_n, "<I")[0]
            and all(rd(x + 4 * k, "<I")[0] <= rd(x + 4 * k + 4, "<I")[0] for k in range(d_n))]
    d_off = one("D_OFF", [(x, d_n + 1) for x in offs])[0]
    d_size = rd(d_off + 4 * d_n, "<I")[0]
    d_data = one("D_DATA", [(x, d_size) for x in near if x + d_size <= d_off and d_off - (x + d_size) < 0x40])[0]
    loc["D"] = (d_ids, d_off, d_data, d_n)
    def tag_names_at(x):  # char *[26] whose entries 1..3 are "ax" "ay" "pa"
        try:
            return all(img.cstr(rd(x + 8 * k, "<Q")[0]) == s for k, s in ((1, "ax"), (2, "ay"), (3, "pa")))
        except ValueError:
            return False
    names = [x for x in sorted(lea) if tag_names_at(x)]
    loc["TAG_NAMES"] = one("TAG_NAMES", [(x, 26) for x in names])[0]
    import re
    from collections import Counter
    span = Counter()  # alias ids: `lea r, [x - 899]; cmp r, SPAN-1` repeated at every id check
    for m in re.finditer(re.escape(struct.pack("<i", -899)), text):
        w = text[m.end():m.end() + 12]
        for k in range(len(w) - 5):
            o = k + 1 if w[k] == 0x3d else k + 2 if w[k] == 0x81 and w[k + 1] >= 0xf8 else None
            if o is not None and o + 4 <= len(w):
                span[struct.unpack_from("<I", w, o)[0]] += 1
    g = img.gb
    return {"ALIAS_SPAN": span.most_common(1)[0][0] + 1,
            "T1": (g + loc["T1"][0], loc["T1"][1]), "T2": (g + loc["T2"][0], loc["T2"][1]),
            "T3": (g + loc["T3"][0], loc["T3"][1]), "CPID": (g + loc["CPID"][0], loc["CPID"][1]),
            "BLOBS": [(g + t, n, g + d) for t, n, d in loc["BLOBS"]],
            "D": (g + d_ids, g + d_off, g + d_data, d_n), "ALIAS": (g + a0[0], a0[1]), "TAG_NAMES": g + loc["TAG_NAMES"]}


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
    loc = locate(img)
    T1, T1_N = loc["T1"]
    T2, T2_N = loc["T2"]
    T3, T3_N = loc["T3"]
    CPID, CPID_N = loc["CPID"]
    BLOBS = loc["BLOBS"]
    D_IDS, D_OFF, D_DATA, D_N = loc["D"]
    ALIAS, ALIAS_N = loc["ALIAS"]
    names = [None] + [img.cstr(img.u("<Q", loc["TAG_NAMES"] + 8 * k)[0]) for k in range(1, 0x19)]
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
        for key in (cid, alias.get(cid) if 899 <= cid < 899 + loc["ALIAS_SPAN"] else None):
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
