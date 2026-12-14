"""The exe as an oracle (2026-11-09): run single VGDD2.exe functions in the Unicorn CPU emulator, without the game, on fabricated
arguments, and record what they really do: the memory they write and read in the objects we hand them, and the calls they make
(callees are not executed by default: each call is recorded with its arguments and returns 0, so a function's own logic is what
runs). Unmapped memory is mapped as zeros on first touch (globals read their initial file values).

    python -E -X utf8 -m vgsim oracle zonelows [--low N ...]     the exe's zone-low table: for every zone low (or the given ones)
        the query flags zone_low_qualifiers 0x1400b5f50 sets and the helpers it calls with which arguments
    python -E -X utf8 -m vgsim oracle trace FUNC [--rcx V --rdx V --r8 V --r9 V]   one call, everything it touched

Why: vgsim's meaning of a code comes from reading the disassembly; the oracle asks the exe itself. Menprius (BT16/027, 2026-11-09)
had a grade filter on select zone low 0, which the game ignored - the zonelows table shows which lows wire the select's grade in.
"""
import struct
from pathlib import Path

from . import carddb as cdb
from . import interp as ip

EXE = cdb.GAME / "VGDD2.exe"
STACK, STACK_SIZE = 0x7FFF00000000, 0x200000
HEAP, HEAP_SIZE = 0x7FFE00000000, 0x400000
STOP = 0x7FFD00000000                      # return address: reaching it ends the call


class Exe:
    def __init__(self, path=EXE):
        import capstone
        import pefile
        from unicorn import UC_ARCH_X86, UC_MODE_64, Uc
        from unicorn import x86_const as X
        self.X = X
        pe = pefile.PE(str(path), fast_load=True)
        self.base = pe.OPTIONAL_HEADER.ImageBase
        image = pe.get_memory_mapped_image()
        size = (len(image) + 0xFFF) & ~0xFFF
        self.uc = Uc(UC_ARCH_X86, UC_MODE_64)
        self.uc.mem_map(self.base, size)
        self.uc.mem_write(self.base, image)
        self.text = next((self.base + s.VirtualAddress, self.base + s.VirtualAddress + s.Misc_VirtualSize)
                         for s in pe.sections if s.Name.startswith(b".text"))
        self.uc.mem_map(STACK, STACK_SIZE)
        self.uc.mem_map(HEAP, HEAP_SIZE)
        self.uc.mem_map(STOP, 0x1000)
        self.uc.mem_write(STOP, b"\xC3" * 16)
        self.md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
        self.heap_top = HEAP
        self._dec = {}
        self._hooks()

    # ---- memory ---------------------------------------------------------------------------------------------------
    def alloc(self, n, fill=b"\0"):
        a = self.heap_top
        self.heap_top += (n + 0xF) & ~0xF
        self.uc.mem_write(a, fill * n if len(fill) == 1 else fill)
        return a

    def _hooks(self):
        from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_UNMAPPED, UC_HOOK_MEM_WRITE

        def unmapped(uc, access, addr, size, value, _):
            page = addr & ~0xFFF
            try:
                uc.mem_map(page, 0x1000)
            except Exception:
                return False
            self.unmapped.append(addr)
            return True

        def write(uc, access, addr, size, value, _):
            for name, (a, n) in self.watch.items():
                if a <= addr < a + n:
                    self.writes.append((name, addr - a, size, value & ((1 << (8 * size)) - 1)))

        def read(uc, access, addr, size, value, _):
            for name, (a, n) in self.watch.items():
                if a <= addr < a + n:
                    self.reads.append((name, addr - a, size))

        def code(uc, addr, size, _):
            self.steps += 1
            if self.steps > self.max_steps:
                uc.emu_stop()
                self.stopped = "step limit"
                return
            if self.depth_follow:
                return
            ins = self._dec.get(addr)
            if ins is None:
                ins = next(self.md.disasm(bytes(uc.mem_read(addr, size)), addr), None)
                self._dec[addr] = ins
            if ins is not None and ins.mnemonic == "call":
                X = self.X
                tgt = int(ins.op_str, 16) if ins.op_str.startswith("0x") else None
                if tgt in self.follow:
                    return
                regs = [uc.reg_read(r) for r in (X.UC_X86_REG_RCX, X.UC_X86_REG_RDX, X.UC_X86_REG_R8, X.UC_X86_REG_R9)]
                self.calls.append((addr, tgt if tgt is not None else ins.op_str, regs))
                uc.reg_write(X.UC_X86_REG_RAX, self.stub.get(tgt, 0))
                uc.reg_write(X.UC_X86_REG_RIP, addr + size)
        self.uc.hook_add(UC_HOOK_MEM_UNMAPPED, unmapped)
        self.uc.hook_add(UC_HOOK_MEM_WRITE, write)
        self.uc.hook_add(UC_HOOK_MEM_READ, read)
        self.uc.hook_add(UC_HOOK_CODE, code)

    # ---- a call -----------------------------------------------------------------------------------------------------
    def call(self, fn, rcx=0, rdx=0, r8=0, r9=0, stack_args=(), watch=None, follow=(), stub=None, max_steps=200000):
        X = self.X
        self.watch = dict(watch or {})
        self.writes, self.reads, self.calls, self.unmapped = [], [], [], []
        self.follow, self.stub = set(follow), dict(stub or {})
        self.steps, self.max_steps, self.stopped, self.depth_follow = 0, max_steps, None, False
        rsp = STACK + STACK_SIZE - 0x1000
        frame = struct.pack("<Q", STOP) + b"\0" * 0x20 + b"".join(struct.pack("<Q", v) for v in stack_args)
        rsp -= len(frame) + 8
        rsp &= ~0xF
        rsp -= 0          # entry: rsp % 16 == 8 after the return address is "pushed"
        self.uc.mem_write(rsp, frame)
        for reg, v in ((X.UC_X86_REG_RCX, rcx), (X.UC_X86_REG_RDX, rdx), (X.UC_X86_REG_R8, r8), (X.UC_X86_REG_R9, r9),
                       (X.UC_X86_REG_RSP, rsp)):
            self.uc.reg_write(reg, v)
        try:
            self.uc.emu_start(fn, STOP)
        except Exception as e:                    # noqa: BLE001 - an emulation fault is a finding, not a crash of the oracle
            self.stopped = f"fault: {e} at {self.uc.reg_read(X.UC_X86_REG_RIP):#x}"
        return self.uc.reg_read(X.UC_X86_REG_RAX)


# ---- questions ---------------------------------------------------------------------------------------------------------
ZONE_LOW_QUALIFIERS = 0x1400b5f50


def zone_low(exe, low, sel_extra=None):
    """Run zone_low_qualifiers for one zone low. Its arguments (from its entry): cx = player slot, rdx = context, r9 -> the select
    entry starting at the zone-low word (+0x24 = the select's grade word in the branches that read it), 5th = the query object."""
    sel = exe.alloc(0x80)
    exe.uc.mem_write(sel, struct.pack("<h", low))
    exe.uc.mem_write(sel + 0x24, struct.pack("<h", 3))          # a recognisable grade
    for off, val in (sel_extra or {}).items():
        exe.uc.mem_write(sel + off, struct.pack("<h", val))
    q = exe.alloc(0x800)
    ctx = exe.alloc(0x400)
    exe.call(ZONE_LOW_QUALIFIERS, rcx=0, rdx=ctx, r8=0, r9=sel, stack_args=[q],
             watch={"query": (q, 0x800), "select": (sel, 0x80), "ctx": (ctx, 0x400)})
    sel_reads = sorted({o for n, o, s in exe.reads if n == "select" and o != 0})
    flags = [(o, v) for n, o, s, v in exe.writes if n == "query"]
    calls = [(hex(t) if isinstance(t, int) else t, [hex(a) if a > 0xFFFF else a for a in regs]) for _site, t, regs in exe.calls]
    return {"low": low, "query_writes": flags, "select_reads": sel_reads, "calls": calls, "stopped": exe.stopped}


def mod_unseen(mod):
    """None, or why none of `mod`'s cards are mod cards in this pool (2026-12-11: a leftover VGSIM_POOL=author made all four exe
    checks print '0 mod ...' as ok: the add-on pool does not mark our cards as mod cards, so every row was skipped)"""
    import json
    import os
    ids = {x["card_id"] for x in json.loads((cdb.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    if not ids or any(c.mod and c.id in ids for c in cdb.load_db()["cards"].values()):
        return None
    return (f"none of {mod}'s {len(ids)} cards is a mod card in this pool (VGSIM_POOL={os.environ.get('VGSIM_POOL') or 'plain'}, "
            f"VGSIM_EXTRA_MODS={os.environ.get('VGSIM_EXTRA_MODS') or '-'}): nothing would be checked")


def main(args):
    why = mod_unseen(args.mod) if getattr(args, "mod", None) and args.what in ("conditions", "trigfilters", "triggers", "selects") else None
    if why:
        print(f"exe {args.what} check: ERROR {why}")
        return 1
    if args.what == "conditions":
        n, out = check_conditions(getattr(args, "mod", None))
        print(f"exe condition check: {n} mod conditions, {len(out)} the exe does not read as written")
        for code, ab, k, i, why in out:
            print(f"  EXE-COND {code} #{ab} step {k} conditions[{i}]: {why}")
        return 0
    if args.what == "trigfilters":
        n, out, bad = check_trigger_filters(getattr(args, "mod", None))
        print(f"exe trigger filter check: {n} mod trigger filter pairs, {len(out)} the exe does not read as written "
              f"(types it never tests: {bad}; OR joins it ignores)")
        for code, ab, why in out:
            print(f"  EXE-TFILT {code} #{ab}: {why}")
        return 0
    if args.what == "triggers":
        n, out = check_trigger_grades(getattr(args, "mod", None))
        print(f"exe trigger grade check: {n} mod triggers, {len(out)} with a grade / high half the event never reads")
        for code, ab, why in out:
            print(f"  EXE-TRIG {code} #{ab}: {why}")
        return 0
    if args.what == "selects":
        n, out = check_selects(getattr(args, "mod", None))
        print(f"exe selector check: {n} mod selectors, {len(out)} where the row says more than the exe reads")
        for code, ab, k, part, i, why in out:
            print(f"  EXE-SEL {code} #{ab} step {k} {part}[{i}]: {why}")
        return 0
    exe = Exe()
    if args.what == "zonelows":
        lows = args.low or list(range(0, 0xA6))
        for low in lows:
            r = zone_low(exe, low)
            if not (r["query_writes"] or r["calls"] or r["select_reads"]) and not args.low:
                continue                          # the default branch: nothing
            qw = ", ".join(f"q+{o:#x}={v}" for o, v in r["query_writes"])
            sr = ", ".join(f"sel+{o:#x}" for o in r["select_reads"])
            cs = "; ".join(f"{t}({', '.join(map(str, a))})" for t, a in r["calls"][:4])
            print(f"low {low:#04x}: {qw or '-'}" + (f" | reads {sr}" if sr else "") + (f" | calls {cs}" if cs else "")
                  + (f" | {r['stopped']}" if r["stopped"] else ""))
        return 0
    if args.what == "gaugerule":
        for name, dropped in gauge_rule(exe):
            print(f"  gauge card {name}: {'DROPPED' if dropped else 'kept'} by the check-timing rule")
        return 0
    if args.what == "trace":
        fn = int(args.func, 16)
        rax = exe.call(fn, rcx=int(args.rcx, 16), rdx=int(args.rdx, 16), r8=int(args.r8, 16), r9=int(args.r9, 16))
        print(f"rax {rax:#x}, {exe.steps} steps, stopped: {exe.stopped}")
        for site, t, regs in exe.calls[:40]:
            print(f"  call at {site:#x} -> {t if isinstance(t, str) else hex(t)} ({', '.join(hex(r) for r in regs)})")
        print(f"  unmapped touches: {len(exe.unmapped)}")
        return 0
    return 1


# ---- the check-timing gauge rule (2026-11-14: the game drops every ownerless gauge card) -------------------
GAUGE_RULE = 0x1400d5df0   # rule check state: fighter gauge list (fighter+0x9E8, 0x1401350d0) -> FightActPutDrop for the bad ones


def gauge_rule(exe):
    """Run the rule on fabricated gauge cards; a card is dropped when the rule hands it to card_ref_init (0x140119920) for
    its FightActPutDrop list. Kept = it has links (+0x3C / +0x48) and every linked card is not attached (+0x5C bit 10) and
    sits in zone (+0x20) 0x11 or 1-7. The list is the same for both fighters (the stub returns it twice)."""
    def card(zone=0, links=()):
        c = exe.alloc(0x200)
        arr = exe.alloc(8 * max(1, len(links)))
        exe.uc.mem_write(arr, b"".join(struct.pack("<Q", x) for x in links))
        exe.uc.mem_write(c + 0x20, struct.pack("<H", zone))
        exe.uc.mem_write(c + 0x3C, struct.pack("<i", len(links)))
        exe.uc.mem_write(c + 0x48, struct.pack("<Q", arr))
        return c
    rc_unit, dropped_unit = card(zone=3), card(zone=9)
    cases = {"ownerless (action 314)": card(0x23), "linked to a rear-guard": card(0x23, [rc_unit]),
             "linked to a unit in the drop": card(0x23, [dropped_unit])}
    lst = exe.alloc(0x20)
    arr = exe.alloc(8 * len(cases))
    exe.uc.mem_write(arr, b"".join(struct.pack("<Q", c) for c in cases.values()))
    exe.uc.mem_write(lst + 0xC, struct.pack("<i", len(cases)))
    exe.uc.mem_write(lst + 0x18, struct.pack("<Q", arr))
    act = exe.alloc(0x400)
    exe.uc.mem_write(act + 0x158, struct.pack("<Q", exe.alloc(0xB98 * 8)))
    exe.call(GAUGE_RULE, rcx=act, follow={0x1401189e0, 0x140116890, 0x140126390},
             stub={0x1400c8770: exe.alloc(0x1000), 0x1401350d0: lst}, max_steps=20000)
    dropped = {regs[1] for _site, t, regs in exe.calls if t == 0x140119920}
    return [(name, c in dropped) for name, c in cases.items()]


# ---- dispatchers (2026-11-09): which entry fields each condition kind / effect action really reads ---------------------
COND_DISPATCH, EFFECT_DISPATCH = 0x1402e3410, 0x1402f5140
FIELDS = {   # entry offset -> name (donor_modtool/abilities.py ARRAYS)
    "conditions": {0x10: "zone", 0x14: "filters", 0x18: "filter", 0x1C: "filter_value", 0x20: "filter2", 0x24: "filter2_value",
                   0x28: "filter3", 0x2C: "filter3_value", 0x30: "grade", 0x34: "grade_compare", 0x3C: "kind", 0x40: "subject",
                   0x44: "subject_value", 0x48: "count", 0x4C: "count_compare"},
    "effects": {0x10: "cond_zone", 0x40: "target", 0x44: "target_filters", 0x48: "target_filter", 0x4C: "target_filter_value",
                0x50: "target_filter2", 0x54: "target_filter2_value", 0x60: "target_number", 0x64: "target_compare",
                0x68: "action", 0x6C: "amount", 0x70: "amount2", 0x74: "replace", 0x78: "replace_value", 0x7C: "duration",
                0x80: "while", 0x84: "while_value", 0x88: "battle"},
}


def _selfref(exe, n=0x2000):
    """A block whose qwords all point at itself: null checks pass, so a function walks further before it gives up."""
    a = exe.alloc(n)
    exe.uc.mem_write(a, struct.pack("<Q", a) * (n // 8))
    return a


def _field(part, off):
    names = FIELDS[part]
    base = off - off % 4
    return names.get(base, f"+{base:#x}")


def condition_reads(exe, kind):
    entry = exe.alloc(0x100)
    exe.uc.mem_write(entry, bytes(range(1, 0x51)))            # recognisable values, never zero
    exe.uc.mem_write(entry + 0x3C, struct.pack("<I", kind))
    ctx = _selfref(exe)
    exe.call(COND_DISPATCH, rcx=ctx, rdx=0, r8=0, r9=0, stack_args=[kind, entry, _selfref(exe, 0x400), 1, 1],
             watch={"entry": (entry, 0x50)}, max_steps=60000)
    reads = sorted({_field("conditions", o) for n, o, s in exe.reads if n == "entry"} - {"kind"})
    passes = any(entry in regs for _s, _t, regs in exe.calls)
    return {"kind": kind, "reads": reads, "passes_entry": passes, "stopped": exe.stopped}


def effect_reads(exe, action):
    row = exe.alloc(0x1C00)
    eff = row + 0x3C4
    exe.uc.mem_write(eff, bytes(range(1, 0x8D)))
    exe.uc.mem_write(eff + 0x68, struct.pack("<I", action))
    exe.call(EFFECT_DISPATCH, rcx=_selfref(exe), rdx=0, r8=0, r9=_selfref(exe, 0x400),
             stack_args=[row, eff, _selfref(exe, 0x400), 0], watch={"entry": (eff, 0x8C)}, max_steps=60000)
    reads = sorted({_field("effects", o) for n, o, s in exe.reads if n == "entry"} - {"action"})
    passes = any(eff in regs for _s, _t, regs in exe.calls)
    return {"action": action, "reads": reads, "passes_entry": passes, "stopped": exe.stopped}


def dispatch_tables():
    import json
    exe = Exe()
    out = {"conditions": {}, "effects": {}}
    for k in range(0, 400):
        exe.heap_top = HEAP                       # fresh fake objects per call
        out["conditions"][k] = condition_reads(exe, k)
    for a in range(0, 600):
        exe.heap_top = HEAP
        out["effects"][a] = effect_reads(exe, a)
    path = Path(__file__).resolve().parent / "data" / "exe_dispatch_reads.json"
    path.write_text(json.dumps(out, indent=0), encoding="utf-8")
    return out, path


# ---- 2026-11-09 check 1 (notes/vgsim/vgsim_exe_plan_20261109.md): which grade / filter pairs of a selector the exe really uses ----
BUILD_QUERY, MARK = 0x1400b9740, 77
GRADE_FILTER_CMP = {18: 1, 19: 2, 20: 3, 21: 4, 22: 5, 23: 6}   # grade filters -> eCompare (>= <= > < == !=)
QUERY_ADDS = {0x14011bd30, 0x14011bde0, 0x14011ae80, 0x1400bf8f0, 0x1400bf740, 0x14011aeb0,
              0x14011af00}   # 2026-12-07: + the power criterion (filters 26-31; same shape as the grade one 0x14011aeb0,
#                               criterion 3): without it every power filter read as dead (G-CMB01/016, G-FC01/050 ...)


def selector_use(exe, sel):
    """Run build_card_query on one selector dict (zone, filters, filter[2,3](_value), grade, grade_compare): returns
    (grade used, number of filter pairs that added a criterion)."""
    pairs = [(sel.get(f"filter{s}", 0), sel.get(f"filter{s}_value", 0)) for s in ("", "2", "3")]
    n = min(sel.get("filters", 0) or 0, 4)                 # build_card_query loops [sel+4] pairs with no cap: a 4th pair is
    pairs4 = pairs + [(sel.get("grade", 0), sel.get("grade_compare", 0))]   # the grade slot (interp._pairs; G-CB03/026)
    b = struct.pack("<Ii", sel.get("zone", 0) & 0xFFFFFFFF, n) + b"".join(struct.pack("<II", f & 0xFFFFFFFF, v & 0xFFFFFFFF)
                                                                        for f, v in pairs)
    b += struct.pack("<ii", sel.get("grade", 0) if n >= 4 else MARK,   # marker grade: is it handed to any exe helper? (a 4th
                     sel.get("grade_compare", 0))                        # pair keeps its real type: the slot is that pair)
    p = exe.alloc(0x40)
    exe.uc.mem_write(p, b)
    exe.call(BUILD_QUERY, rcx=0, rdx=exe.alloc(0x400), r8=0, r9=p, stack_args=[exe.alloc(0x800)],
             follow=[0x1400b8980, 0x1400b5f50, 0x1400b9060])
    grade_used = any(MARK in regs[1:3] for _s, _t, regs in exe.calls)     # resolver (0x1403175e0) or grade helper (0x1400b1de0)
    adds = [t for _s, t, _r in exe.calls if t in QUERY_ADDS]
    n -= sum(1 for f, _v in pairs4[:n] if (f & 0xFFFF) >= 100)      # filter types 100+ are our engine's (DLL), not the exe's
    return grade_used, len(adds), n


def check_selects(mod=None):
    """Every select / cost selector of every mod card: a grade with a compare the exe never reads, or fewer criteria than
    filter pairs = the row says more than the game does (Menprius BT16/027 had zone low 1 + grade 3: grade ignored)."""
    db = cdb.load_db()
    exe = Exe()
    out, n = [], 0
    only = None
    if mod:
        import json
        only = {x["card_id"] for x in json.loads((cdb.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    for c in db["cards"].values():
        if not c.mod or (only is not None and c.id not in only):
            continue
        for a in c.abilities:
            for k, st in enumerate(a.st):
                for part in ("selects", "costs"):
                    for i, sel in enumerate(st.get(part, [])):
                        if not sel.get("zone"):
                            continue
                        exe.heap_top = HEAP                    # fresh heap per call: it is only scratch
                        g, adds, pairs = selector_use(exe, sel)
                        n += 1
                        lo_ = sel.get("zone", 0) & 0xFFFF                  # our engine's zone lows (DLL), unknown to the exe:
                        own_low = lo_ >= 0xF2 or "mod engine" in ip.ZONE_LO.get(lo_, ("",))[0]   # 0xF2+ and the registered
                        #   ones below (0xE3 dzbt11_e5.c fixed total grade = the select's grade: BT15/007, G-FC03/007)
                        same_pair = any((sel.get(f"filter{x}", 0) & 0xFFFF) in GRADE_FILTER_CMP and sel.get(f"filter{x}_value") ==
                                        sel.get("grade") and GRADE_FILTER_CMP[sel.get(f"filter{x}", 0) & 0xFFFF] ==
                                        sel.get("grade_compare") for x in ("", "2", "3"))   # a grade pair says it already
                        fourth = (sel.get("filters", 0) or 0) >= 4    # the grade slot is the 4th filter pair, not a grade
                        if sel.get("grade") and sel.get("grade_compare") and not g and not own_low and not same_pair and not fourth:
                            out.append((c.code, a.index, k, part, i, f"grade {sel.get('grade')} compare "
                                        f"{sel.get('grade_compare')} is never read (zone {sel.get('zone'):#x})"))
                        if adds < pairs:
                            out.append((c.code, a.index, k, part, i, f"{pairs} filter pairs, the exe added {adds} criteria"))
    return n, out


# ---- 2026-11-09 check 2a: trigger grade / event high half on events whose dispatcher case never reads them ----
# from the exe's event dispatcher 0x1402d5280 (memory vgdd2-engine-triggers): only these events honour the trigger's grade / high half
GRADE_EVENTS = {65, 117, 134, 145, 150, 152, 157, 158, 161, 164, 165, 168, 172, 173, 184, 200, 209, 228, 230, 234, 236, 239, 244,
                245, 255, 257, 269, 275, 282, 285, 292, 299, 301, 303, 337, 347, 373, 375, 378, 381, 399, 405, 409, 419, 421, 424,
                431, 440, 148, 204, 206, 263, 414, 427, 462}


def check_trigger_grades(mod=None):
    db = cdb.load_db()
    only = None
    if mod:
        import json
        only = {x["card_id"] for x in json.loads((cdb.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    out, n = [], 0
    for c in db["cards"].values():
        if not c.mod or (only is not None and c.id not in only):
            continue
        for a in c.abilities:
            for t in getattr(a, "trig", ()) or ():
                ev = t["event"] & 0xFFFF
                n += 1
                if ev > 467 or ev in GRADE_EVENTS:       # 468+: our engine's events (DLL), checked there
                    continue
                if t.get("grade") or (t["event"] >> 16) not in (0, 0x101, 0x102, 0x103, 0x104, 0x110, 0x111):   # 0x101 / 0x102 / 0x103: our engine's markers (v2, bt17.c)
                    out.append((c.code, a.index, f"event {ev} ignores the trigger's grade {t.get('grade')} / high half "
                                                 f"{t['event'] >> 16} (use filter 18 in the trigger's filter pairs)"))
    return n, out


# ---- 2026-11-09 check 2b: trigger filter pairs the exe's record_filter_pairs 0x1400b1e20 never tests ----
REC_FILTER = 0x1400b1e20


def filter_type_used(exe, ftype):
    """record_filter_pairs switches on the filter type through a jump table (0..0x1f, table at image + 0xb2490); a type past
    0x1f or whose case is the default (0x1400b1f9c) is never tested. Read from the exe image, nothing executed."""
    if not 0 <= ftype <= 0x1F:
        return False, "past the table"
    rel = struct.unpack("<i", bytes(exe.uc.mem_read(exe.base + 0xb2490 + 4 * ftype, 4)))[0]
    return exe.base + rel != 0x1400b1f9c, hex(exe.base + rel)


def check_trigger_filters(mod=None):
    db = cdb.load_db()
    exe = Exe()
    only = None
    if mod:
        import json
        only = {x["card_id"] for x in json.loads((cdb.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    cache, out, n = {}, [], 0
    for c in db["cards"].values():
        if not c.mod or (only is not None and c.id not in only):
            continue
        for a in c.abilities:
            for t in a.trig or ():
                for k in range(min(t.get("filters", 0) or 0, 2)):
                    full = t.get("filter" if k == 0 else "filter2") or 0
                    if full >> 16 not in (0, 1):                # trigger_filter_apply 0x1400b2510 reads the type's low word only
                        out.append((c.code, a.index, f"trigger filter {full:#x}: the join (high half {full >> 16}) is never "
                                    "read on a trigger, every pair is ANDed: use two trigger records (DZ-BT08/038)"))
                    f = full & 0xFFFF
                    if not f or f >= 100:                       # 100+: our engine's filter types (DLL)
                        continue
                    n += 1
                    if f not in cache:
                        cache[f] = filter_type_used(exe, f)[0]
                    if not cache[f]:
                        out.append((c.code, a.index, f"trigger filter type {f} (value "
                                    f"{t.get('filter_value' if k == 0 else 'filter2_value')}) is never tested by the exe"))
    return n, out, sorted(f for f, ok in cache.items() if not ok)


# ---- 2026-11-09 check 3a/3b: condition kinds the exe's dispatcher 0x1402e3410 does not implement; condition selectors ----
COND_TABLE, COND_MAX, COND_DEFAULT = 0x2eb0a0, 0x16b, 0x1402e3e95


def cond_kind_known(exe, kind):
    if not 0 <= kind <= COND_MAX:
        return False
    rel = struct.unpack("<i", bytes(exe.uc.mem_read(exe.base + COND_TABLE + 4 * kind, 4)))[0]
    return exe.base + rel != COND_DEFAULT


def check_conditions(mod=None):
    db = cdb.load_db()
    exe = Exe()
    only = None
    if mod:
        import json
        only = {x["card_id"] for x in json.loads((cdb.mod_dir(mod) / "data" / "cards.json").read_text(encoding="utf-8-sig"))}
    out, n = [], 0
    for c in db["cards"].values():
        if not c.mod or (only is not None and c.id not in only):
            continue
        for a in c.abilities:
            for k, st in enumerate(a.st):
                for i, cond in enumerate(st.get("conditions", [])):
                    kind = cond.get("kind", 0) & 0xFFFF
                    if not kind or kind >= 1000:          # 1000+: our engine's condition kinds (DLL)
                        continue
                    n += 1
                    if not cond_kind_known(exe, kind):
                        out.append((c.code, a.index, k, i, f"condition kind {kind} has no case in the exe (always the default)"))
                    elif cond.get("zone") and cond.get("grade") and cond.get("grade_compare") and \
                            (cond.get("zone", 0) & 0xFFFF) < 0xF2:
                        exe.heap_top = HEAP
                        if not selector_use(exe, cond)[0]:
                            out.append((c.code, a.index, k, i, f"kind {kind}: grade {cond.get('grade')} compare "
                                        f"{cond.get('grade_compare')} is never read (zone {cond.get('zone'):#x})"))
    return n, out
