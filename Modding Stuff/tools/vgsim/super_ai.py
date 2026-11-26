"""The Super mod's CPU AI in vgsim: its dinput8.dll writes one Lua chunk per deck (prelude `local A = {...}` + switches, then
its helper and main AI, then `AF_DeckFix()`) and runs it in the AI's Lua state (caller rva 0x237af0). This module runs
the DLL's own chunk writer (FUN_2b60c4210, rva 0x234210) in Unicorn on a fabricated game card table, so every row value
(base numbers, the text analyser's nk / mt / rf ..., the static tags) is what the DLL itself computes.

Fabricated game memory (what the writer reads, decompile output/super_dll_re/out/root_typed.c + tag_analyser.c):
  [DLL 0x2b7157898] -> game; game+0xbfd220 -> card table; entry E(id) = table + 0x10 + id * 0x128:
  E+0 int != 0 (card exists), E+0x10 -> master row (the 172-byte file row: +0x2c clan, +0x30 races, +0x3c type ...),
  E+0x40 + 8k -> UTF-16 text of text-table section k (0 name, 4..9 the six ability texts; icons stay U+E06E + code).
Left null (set at run time by other DLL parts, not emulated): DAT_2b713e7c0 / b8 (printing classes: no AG_CL, no id
folding), c8, d8 (Premium side: off - vgsim has no Premium), e0 / e8 (AG_Formula / AG_FinalTurn from the live fight).
Switches: the ini reader's defaults (VGDD2Mod.ini sets no AiGood* / AiPm* key), see INI.

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.super_ai chunk sd:<deck> | ids <id,...>   # print the prelude part for a deck
"""
from __future__ import annotations

import re
import struct
import sys
from pathlib import Path

from . import super_tags as st

GB = st.GB
WRITER = 0x2b60c4210
GAME_PTR = 0x2b7157898
INI = {  # ini key -> (default, DLL variable); read from the ini reader at rva 0x233b00 (defaults: VGDD2Mod.ini sets none)
    "AiFixGate": (1, 0x2b60fd6c8), "AiGoodPlay": (1, 0x2b60fd6d4), "AiAutoPickByPos": (1, 0x2b60fd6d8),
    "AiGoodPos": (1, 0x2b60fd6dc), "AiGoodPlan": (1, 0x2b60fd6e0), "AiGoodLock": (1, 0x2b60fd6e4),
    "AiGoodNoSac": (1, 0x2b60fd6e8), "AiGoodDiscard": (1, 0x2b60fd6ec), "AiGoodVar": (1, 0x2b60fd6f0),
    "AiGoodVarPct": (100, 0x2b60fd710), "AiGoodKeep": (1, 0x2b60fd6f4), "AiGoodAtk": (1, 0x2b60fd6f8),
    "AiGoodGate": (1, 0x2b60fd6fc), "AiGoodVanilla": (1, 0x2b60fd700), "AiGoodMain": (1, 0x2b60fd704),
    "AiGoodGuard": (1, 0x2b60fd708), "AiGoodTransplant": (0, 0x2b60fd70c), "AiGoodOrders": (1, 0x2b60fd714),
    "AiGoodG4": (1, 0x2b60fd718), "AiGoodDom": (1, 0x2b60fd6b0), "AiGoodCallPos": (1, 0x2b60fd6ac),
    "AiGoodMinGuard": (1, 0x2b60fd6b8), "AiGoodHand": (1, 0x2b60fd6b4), "AiGoodPremium": (1, 0x2b60fd680),
    "AiPmRide": (1, 0x2b60fd684), "AiPmMain": (1, 0x2b60fd688), "AiPmAbil": (1, 0x2b60fd68c), "AiPmLeg": (1, 0x2b60fd690),
    "AiPmGuard": (1, 0x2b60fd694), "AiPmAtk": (1, 0x2b60fd698), "AiPmG": (1, 0x2b60fd69c), "AiPmGift": (1, 0x2b60fd6a0),
    "AiPmLbTake": (0, 0x2b60fd6a4),
}
SIDE, AI_NO, FIGHT = 0x2b60fd654, 0x2b60fd658, 0x2b7156d54

STACK, STACK_SIZE = 0x7FFF00000000, 0x400000
HEAP, HEAP_SIZE = 0x7FFE00000000, 0x4000000
STUB, STUB_SIZE = 0x7FFD00000000, 0x10000
STOP = STUB + STUB_SIZE - 0x10
GAME, TABLE, DATA = 0x7FF000000000, 0x7FF100000000, 0x7FF200000000
DATA_SIZE = 0x8000000
TABLE_SIZE = (0x10 + 0x8000 * 0x128 + 0xFFF) & ~0xFFF


def _vsprintf(read_mem, fmt, args):
    """The printf subset the writer uses; args = iterator of 8-byte va_list slots."""
    out, i = [], 0
    spec = re.compile(r"%([-+ 0#]*)(\*|\d+)?(?:\.(\*|\d+))?(hh|h|ll|l|z|I64)?([diuxXcsp%])")
    while i < len(fmt):
        if fmt[i] != "%":
            j = fmt.find("%", i)
            j = len(fmt) if j < 0 else j
            out.append(fmt[i:j])
            i = j
            continue
        m = spec.match(fmt, i)
        if not m:
            raise ValueError(f"printf spec at {fmt[i:i + 12]!r}")
        i = m.end()
        flags, width, prec, length, conv = m.groups()
        if conv == "%":
            out.append("%")
            continue
        if width == "*":
            width = str(struct.unpack("<i", struct.pack("<I", next(args) & 0xFFFFFFFF))[0])
        if prec == "*":
            prec = str(struct.unpack("<i", struct.pack("<I", next(args) & 0xFFFFFFFF))[0])
        v = next(args)
        if conv in "di":
            v = v if length in ("ll", "I64", "z") else v & 0xFFFFFFFF
            bits = 64 if length in ("ll", "I64", "z") else 32
            v = v - (1 << bits) if v >> (bits - 1) else v
            s = str(v)
        elif conv == "u":
            s = str(v if length in ("ll", "I64", "z") else v & 0xFFFFFFFF)
        elif conv in "xX":
            s = format(v if length in ("ll", "I64", "z") else v & 0xFFFFFFFF, conv)
        elif conv == "c":
            s = chr(v & 0xFF)
        elif conv == "p":
            s = format(v, "016X")
        else:
            n = int(prec) if prec not in (None, "") else None
            s = read_mem(v, n)
        if width and width.lstrip("-").isdigit() and len(s) < abs(int(width)):
            pad = abs(int(width)) - len(s)
            left = "-" in flags or int(width) < 0
            fill = "0" if "0" in flags and not left and conv not in "sc" else " "
            s = s + " " * pad if left else (("-" + "0" * pad + s[1:]) if fill == "0" and s.startswith("-") else fill * pad + s)
        out.append(s)
    return "".join(out)


class DllEmu:
    """super_dinput8.dll mapped at its own base in Unicorn; imports answered by Python stubs."""

    def __init__(self, dll=st.DLL):
        import pefile
        from unicorn import UC_ARCH_X86, UC_HOOK_CODE, UC_HOOK_MEM_UNMAPPED, UC_MODE_64, Uc
        from unicorn import x86_const as X
        self.X = X
        pe = pefile.PE(str(dll))
        assert pe.OPTIONAL_HEADER.ImageBase == GB, hex(pe.OPTIONAL_HEADER.ImageBase)
        image = pe.get_memory_mapped_image()
        self.uc = uc = Uc(UC_ARCH_X86, UC_MODE_64)
        self.regions = []
        self._map(GB, (len(image) + 0xFFF) & ~0xFFF)
        uc.mem_write(GB, image)
        for a, n in ((STACK, STACK_SIZE), (HEAP, HEAP_SIZE), (STUB, STUB_SIZE), (TABLE, TABLE_SIZE), (DATA, DATA_SIZE)):
            self._map(a, n)
        self._map(GAME + 0xbfd000, 0x1000)
        uc.mem_write(STUB, b"\xC3" * STUB_SIZE)
        self.stubs = {}
        k = 0
        for e in pe.DIRECTORY_ENTRY_IMPORT:
            for imp in e.imports:
                name = (imp.name or b"?").decode()
                addr = STUB + 16 * k
                k += 1
                self.stubs[addr] = name
                uc.mem_write(imp.address, struct.pack("<Q", addr))
        uc.mem_write(GAME_PTR, struct.pack("<Q", GAME))
        uc.mem_write(GAME + 0xbfd220, struct.pack("<Q", TABLE))
        for _key, (v, addr) in INI.items():
            uc.mem_write(addr, struct.pack("<I", v))
        self.missing = []
        uc.hook_add(UC_HOOK_CODE, self._stub, begin=STUB, end=STUB + STUB_SIZE - 1)
        uc.hook_add(UC_HOOK_MEM_UNMAPPED, self._unmapped)
        self.data_top = DATA

    def _map(self, a, n):
        self.uc.mem_map(a, n)
        self.regions.append((a, n))

    def _unmapped(self, uc, access, addr, size, value, _):
        self.fault = addr
        return False

    # ---- memory helpers -------------------------------------------------------------------------------------------
    def u64(self, a):
        return struct.unpack("<Q", bytes(self.uc.mem_read(a, 8)))[0]

    def cstr(self, a, n=None):
        out = bytearray()
        while n is None or len(out) < n:
            b = bytes(self.uc.mem_read(a + len(out), 256))
            z = b.find(0)
            out += b if z < 0 else b[:z]
            if z >= 0:
                break
        return (out if n is None else out[:n]).decode("latin1")

    def malloc(self, n):
        a = self.heap
        self.heap += (max(n, 1) + 0xF) & ~0xF
        if self.heap > HEAP + HEAP_SIZE:
            raise MemoryError("emulated heap full")
        return a

    def _mapped(self, a):
        return any(b <= a < b + n for b, n in self.regions)

    # ---- imports --------------------------------------------------------------------------------------------------
    def _stub(self, uc, addr, size, _):
        X = self.X
        name = self.stubs.get(addr)
        if name is None:
            return
        rcx, rdx, r8, r9 = (uc.reg_read(r) for r in (X.UC_X86_REG_RCX, X.UC_X86_REG_RDX, X.UC_X86_REG_R8, X.UC_X86_REG_R9))
        rsp = uc.reg_read(X.UC_X86_REG_RSP)
        rv = 0
        if name in ("malloc", "_aligned_malloc"):
            rv = self.malloc(rcx)
        elif name == "calloc":
            rv = self.malloc(rcx * rdx)
            uc.mem_write(rv, bytes(rcx * rdx))
        elif name in ("free", "_aligned_free"):
            rv = 0
        elif name in ("memcpy", "memmove"):
            uc.mem_write(rcx, bytes(uc.mem_read(rdx, r8)))
            rv = rcx
        elif name == "memset":
            uc.mem_write(rcx, bytes([rdx & 0xFF]) * r8)
            rv = rcx
        elif name == "memcmp":
            a, b = bytes(uc.mem_read(rcx, r8)), bytes(uc.mem_read(rdx, r8))
            rv = 0 if a == b else (1 if a > b else 0xFFFFFFFF)
        elif name == "strlen":
            rv = len(self.cstr(rcx))
        elif name == "VirtualQuery":
            hit = next(((b, n) for b, n in self.regions if b <= rcx < b + n), None)
            if hit:
                page = rcx & ~0xFFF
                uc.mem_write(rdx, struct.pack("<QQIHHQIII", page, hit[0], 4, 0, 0, 0x1000, 0x1000, 4, 0x20000))
                rv = 0x30
        elif name == "__stdio_common_vsprintf":
            buf, n, fmt = rdx, r8, r9
            va = self.u64(rsp + 0x30)
            args = (self.u64(va + 8 * k) for k in range(10 ** 6))
            s = _vsprintf(lambda p, m: self.cstr(p, m), self.cstr(fmt), args).encode("latin1")
            if n:
                w = s[:n - 1]
                uc.mem_write(buf, w + b"\0")
            rv = len(s)
        else:
            self.missing.append(name)
            uc.emu_stop()
        uc.reg_write(X.UC_X86_REG_RAX, rv & 0xFFFFFFFFFFFFFFFF)

    # ---- cards ----------------------------------------------------------------------------------------------------
    def put_card(self, cid, master, texts):
        """Fill entry E(cid): master row + the ten text sections (None = no text)."""
        uc = self.uc
        e = TABLE + 0x10 + cid * 0x128
        uc.mem_write(e, bytes(0x128))
        uc.mem_write(e, struct.pack("<I", 1))
        m = self._data(master)
        uc.mem_write(e + 0x10, struct.pack("<Q", m))
        for k, t in enumerate(texts[:10]):
            if t:
                uc.mem_write(e + 0x40 + 8 * k, struct.pack("<Q", self._data(t.encode("utf-16-le") + b"\0\0")))

    def _data(self, b):
        a = self.data_top
        n = (len(b) + 0xF) & ~0xF
        if a + n > DATA + DATA_SIZE:
            raise MemoryError("emulated card data area full")
        self.uc.mem_write(a, b)
        self.data_top += n
        return a

    # ---- the writer -----------------------------------------------------------------------------------------------
    def chunk(self, ids, side=1, ai_no=99, fight=1, force=0, max_steps=0):
        """The Lua chunk the DLL builds for a deck whose distinct card ids are `ids` (each put_card first)."""
        X, uc = self.X, self.uc
        self.heap = HEAP
        self.missing, self.fault = [], None
        uc.mem_write(SIDE, struct.pack("<i", side))
        uc.mem_write(AI_NO, struct.pack("<i", ai_no))
        uc.mem_write(FIGHT, struct.pack("<i", fight))
        lst = self.malloc(4 * len(ids))
        uc.mem_write(lst, b"".join(struct.pack("<I", i) for i in ids))
        out_len, out_rows = self.malloc(8), self.malloc(8)
        uc.mem_write(out_len, bytes(16))
        rsp = STACK + STACK_SIZE - 0x2000
        uc.mem_write(rsp, struct.pack("<Q", STOP) + bytes(0x20) + struct.pack("<Q", out_rows))
        for reg, v in ((X.UC_X86_REG_RCX, lst), (X.UC_X86_REG_RDX, len(ids)), (X.UC_X86_REG_R8, force),
                       (X.UC_X86_REG_R9, out_len), (X.UC_X86_REG_RSP, rsp)):
            uc.reg_write(reg, v)
        try:
            uc.emu_start(WRITER, STOP, count=max_steps)
        except Exception as ex:                                     # noqa: BLE001
            raise RuntimeError(f"DLL writer fault {ex} at {uc.reg_read(X.UC_X86_REG_RIP):#x} "
                               f"(addr {self.fault and hex(self.fault)})") from ex
        if self.missing:
            raise RuntimeError(f"DLL writer called unimplemented imports {self.missing}")
        buf = uc.reg_read(X.UC_X86_REG_RAX)
        n = self.u64(out_len)
        rows = struct.unpack("<i", bytes(uc.mem_read(out_rows, 4)))[0]
        return bytes(uc.mem_read(buf, n)).decode("latin1"), rows


# ---- card inputs per pool -----------------------------------------------------------------------------------------
def super_inputs():
    """{id: (master row, [10 texts])} of the Super pool (its archive, English text)."""
    import pickle
    from . import carddb as cdb
    cache = cdb.HERE / "cache" / "super_ai_inputs_super.pkl"
    if cache.exists():
        return pickle.loads(cache.read_bytes())
    sys.path[:0] = [str(cdb.WORK / "tools" / "re"), str(cdb.WORK / "tools"), str(cdb.WORK / "tools" / "donor_modtool")]
    import tempfile
    import modtool
    import tbb
    modtool.set_home(tempfile.mkdtemp(prefix="vgsim_super_"), str(cdb.SUPER_GAME))
    arc = modtool.Archive(modtool.APP_DIR)
    text = tbb.Tbb(arc.read(arc.by_h1(modtool.TEXT_TABLES["en"])))
    secs = [s if isinstance(s, tbb.Mtbl) else None for s in text.sections[:10]]
    out = {}
    for r in modtool.master_rows(arc):
        r = bytes(r)
        cid = struct.unpack_from("<I", r, 0)[0]
        out[cid] = (r, [s.get(cid) if s is not None else None for s in secs])
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_bytes(pickle.dumps(out, protocol=pickle.HIGHEST_PROTOCOL))
    return out


_EMU, _MAP, _BODY, _PRELUDE = None, None, None, {}
BODY_START = "local function istab"      # first line of the DLL's fixed helper: everything before it is the per-deck prelude


def id_maps():
    """(ours -> Super, Super -> ours): same id with the same code and name, else the Super card with that code and name."""
    global _MAP
    if _MAP is None:
        import pickle
        from . import carddb as cdb
        ours = cdb.load_db()["cards"]
        sup = pickle.loads((cdb.HERE / "cache" / "carddb_super.pkl").read_bytes())["cards"]
        bycode = {}
        for c in sup.values():
            bycode.setdefault((c.code, c.name), c.id)
        o2s = {}
        for o, c in ours.items():
            s = sup.get(o)
            s = o if s is not None and s.code == c.code and s.name == c.name else bycode.get((c.code, c.name))
            if s is not None:
                o2s[o] = s
        s2o = {}
        for o, s in sorted(o2s.items()):
            s2o.setdefault(s, o)
        _MAP = (o2s, s2o)
    return _MAP


def deck_prelude(dk, side, ai_no=99, gate=True):
    """The DLL's per-deck prelude for a vgsim deck (our ids), translated back to our ids; cards without a Super match are
    left out of the DLL's list (shortcut: 3 of 2,674 CPU-deck cards on 2026-11-15; feed their own rows when that grows).
    gate=True: as shipped (AiFixGate=1: their main AI only switches on when the deck holds a unit the AI file does not
    know - AF_DeckFix need()); False = AiFixGate=0 (AF_NoGate: on for every deck)."""
    global _EMU, _BODY
    o2s, s2o = id_maps()
    ids = [i for i in dict.fromkeys(dk.main + dk.ride + [dk.starter]) if i in o2s]
    key = (tuple(ids), side, ai_no, gate)
    if key not in _PRELUDE:
        if _EMU is None:
            _EMU = DllEmu()
        inp = super_inputs()
        sids = [o2s[i] for i in ids]
        for s in sids:
            _EMU.put_card(s, *inp[s])
        _EMU.uc.mem_write(INI["AiFixGate"][1], struct.pack("<I", int(gate)))
        text, _rows = _EMU.chunk(sids, side=side, ai_no=ai_no)
        cut = text.index(BODY_START)
        if _BODY is None:
            _BODY = text[cut:]
        pre = re.sub(r"^\{(\d+),", lambda m: "{%d," % s2o.get(int(m.group(1)), int(m.group(1))), text[:cut], flags=re.M)
        pre = re.sub(r"\b(cpid|bp)=(\d+)", lambda m: f"{m.group(1)}={s2o.get(int(m.group(2)), int(m.group(2)))}", pre)
        _PRELUDE[key] = pre
    return _PRELUDE[key]


ROW = re.compile(r'^\{(\d+),"([^"]*)",' + ",".join([r"(-?\d+)"] * 12), re.M)


def table_rows(dk):
    """{our id: (DeckCardTbl row, ComPrioList row)} from the DLL's base numbers, as its AF_DeckFix writes them for a card
    the AI file lacks: grade a3, prio a4, guardPrio a5, Skl*_prio 1, Commonflag 0; ComPrioList = a6..a13."""
    out = {}
    for m in ROW.finditer(deck_prelude(dk, 1)):
        cid, no = int(m.group(1)), m.group(2)
        a = [int(x) for x in m.groups()[2:]]
        out[cid] = ((cid, no, a[0], a[1], a[2], 1, 1, 1, 0, no), tuple(a[3:11]))
    return out


def deck_chunk(dk, side, ai_no=99, gate=True):
    """The whole chunk the DLL runs in the AI's Lua state for this deck: prelude + its fixed helper / main AI / AF_DeckFix()."""
    pre = deck_prelude(dk, side, ai_no, gate)
    # after the chunk the DLL pushes these two integers (rva 0x232fe0; FUN 0x6820 / 0x44f90): both 0 outside its
    # turn-limit challenge fights and formula state; 0 is truthy in Lua, so leaving them nil would differ
    return pre + _BODY + "\nAG_FinalTurn = 0\nAG_Formula = 0\n"


def main(argv):
    cmd = argv[0] if argv else "ids"
    if cmd in ("ids", "chunk"):
        ids = [int(x) for x in argv[1].split(",")]
        inp = super_inputs()
        emu = DllEmu()
        for i in ids:
            emu.put_card(i, *inp[i])
        text, rows = emu.chunk(ids)
        head = text[:text.find("local function istab")] if "local function istab" in text else text[:4000]
        print(head)
        print(f"-- {rows} rows, chunk {len(text)} bytes")


if __name__ == "__main__":
    main(sys.argv[1:])
