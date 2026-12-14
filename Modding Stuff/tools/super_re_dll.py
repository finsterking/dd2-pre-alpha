"""Decompile and organise the DD2 Super mod's engine DLL (dinput8.dll) into F:\\DD2 Super Mod Data\\engine_dll.

READ-ONLY on the Super mod install. Three steps, one command:
  1. byte pre-pass (capstone): every call site's register arguments -> the DLL's helpers (log, AOB scanners, ini reader)
     get real signatures, and every AOB scan (name, exe rva, byte pattern, replacement function) is listed;
  2. Ghidra headless (tools/re/SuperDllExport.java, heap 6 GB, project + JVM temp on H:) -> raw C + per-function facts;
  3. post-pass: names (log [Tag] / scan names), subsystem groups, exe hook map vs OUR engine, extension numbers vs ours.

    python -X utf8 tools/super_re_dll.py                      # FIX54 DLL, their exe, default out
    python -X utf8 tools/super_re_dll.py --dll D --exe E --out O [--skip-ghidra] [--old-dll OLD]
Ghidra is skipped when H:\\ghidra_super\\raw already holds an export of the same DLL (md5) and the same pre-pass sigs.
Not under capped.py: the Ghidra JVM caps itself at 6 GB; the Python part stays under ~1 GB.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

MS = Path(__file__).resolve().parents[1]
DATA = Path(r"F:\DD2 Super Mod Data")
DLL = DATA / "changelog" / "FIX54_patch_20261202" / "dinput8_FIX54.dll"
EXE = Path(r"F:\DD2 Super mod\VGDD2.exe")
OLD = MS / "output" / "super_dll_re" / "super_dinput8.dll"  # 11-15 DLL, for "new since"
WORK = Path(r"H:\ghidra_super")
GHIDRA = Path(r"E:\ReverseEngineering\ghidra_12.1.3_PUBLIC\support\analyzeHeadless.bat")
OUR_SRC = MS / "engine" / "src"
VGSIM = MS / "tools" / "vgsim"
EXE_BASE = 0x140000000
PAT_RX = re.compile(r"^(?:[0-9A-F?]{2} ){2,}[0-9A-F?]{2}$")
TAG_RX = re.compile(r"\[([A-Za-z][A-Za-z0-9_]{1,29})\]")

# log tag -> subsystem (tags from the DLL's own "[Tag] ..." lines; see by_subsystem/*.README.md)
GROUPS = {
    "premium_vintage_rules": "Premium PremiumAI? ZerithRule StdRestrict DeckRulesP20 AliasLimit ClanFight RideLockNotRace ParAlias "
                             "VTC KiryuCount Kiwame Training DLegion P7".split(),
    "set_mechanics": "TB01Ext BT09Ext MonstExt ToukenExt Mushiking MonsterBox CoroCoro Music Volundr A8Club A8Dress "
                     "A8DressDeck A8Seza A8SezaHistory A8SezaNative A8Workshop A8Xover RedirectAttack LastEffects Forge "
                     "OverSoul WinOp ShamanExt LoveBerryCall SeratousiaCost RideCopy SpPrev FinalTurn NotHit UnlockExt "
                     "BoosterEnd VpBonus CollabExt TokAlt AbilGuard".split(),
    "ext_ops_filters_conds": "ExtOps ExtFilters ExtCond PlaceExt StepExt CallExt BattleExt ZoneBackRow TextSlot".split(),
    "cpu_ai": "AiFix PremiumAI CpuFlair AutoFight CpuFightModes FightDirect FightStart Drive Headless AnswerBoost".split(),
    "deck_editor_shop": "DeckLimit DeckLegalGuard DeckListOwnedSync DeckUX DeckEditorGTrig SmEditor XnEditor DeckCopy "
                        "DeckDelete AutoFill YukiDeck Nations PackCap PackCap2 PackWide PackDetailCap EgAlt".split(),
    "ui": "UiArt UiBranding Grade5 SkipSplash MainMenuGuard FightMenu CostCancel PhaseSkip YesNoText NgWordFilter "
          "DD1Fighters Capture RefreshRate WindowedRefresh Power Critical DisableOnline".split(),
    "performance": "SmoothFPS StutterProbe TexPerf TexUpload LuaPerf ZlibPerf EditorPerf StartupPerf LoopPerf GpuPollFix "
                   "NoBgThrottle PoolUnpin TimerRes1ms TickRate FaIndex StatusFastCheck AbilityPool".split(),
}
TAG_GROUP = {t.rstrip("?"): g for g, ts in GROUPS.items() for t in ts if not t.endswith("?")}
GROUP_INFO = {
    "premium_vintage_rules": "Premium (vintage / older-format) rule engine: format detection from the deck recipe, Stride / "
                             "Legion / Zerith / Standard-list rules, alias copy limits, Kiwame, D-Legion, Clan Fight.",
    "set_mechanics": "Per-set card mechanics the retail engine lacks (Touken, Monster Strike, Mushiking, CoroCoro, Music, "
                     "Volundr, Shaman King, Over Soul, Forge, Redirect Attack ...). Mostly new conditions / ops / timings "
                     "registered into the ext frameworks, plus hooks on retail fight code.",
    "ext_ops_filters_conds": "The extension frameworks: extra card ops (ExtOps: GetAdditionalKind clamp + handler slots), extra "
                             "condition kinds (ExtCond: a ja-stub after the retail switch), extra search filters / subtypes "
                             "(ExtFilters), timing raises (PlaceExt), select/step extensions, call destinations, battle info.",
    "worker_modules": "W2Mn / W2Pn worker modules (the Super mod's equivalent of our dzbtNN_eN.c workers): each adds a block of "
                      "conditions, ops, timings and filters for one wave of sets.",
    "cpu_ai": "CPU AI: the Lua prelude / card tags writer, AI fixes, CPU flair (printing classes), AutoFight batch runner, "
              "CPU fight modes and the scripted Drive / Headless test harness.",
    "deck_editor_shop": "Deck editor, deck list (unlimited decks), legality guards, nation pages, shop packs / recipes and "
                        "pack capacity patches, EG / token alt arts.",
    "ui": "Menus, prompts, text and art presentation, splash skip, cost-chooser cancel, refresh rate, capture.",
    "performance": "Frame pacing (SmoothFPS), texture / Lua / zlib speedups, startup and editor speedups, timer and power "
                   "throttling, ability-record index, stutter sampler.",
    "core": "Infrastructure: logging, ini reader, AOB scanners, byte patch / near-trampoline helpers, RTTI lookups, the "
            "DirectInput8 proxy entry and generic helpers shared by every group.",
    "runtime_lib": "Statically linked runtime / third-party code (CRT, zlib, ...).",
    "unknown": "Not reached from any tagged function and no strings: left unnamed.",
}
# hand-written "how it works" per group (from reading the FIX54 decompile); exe addresses are retail
GROUP_HOWTO = {
    "core": """1. The game loads their `dinput8.dll` as a DirectInput proxy: `DirectInput8Create` forwards to the system DLL; the
   other exports are `smoothfps_*` counters (performance group). DllMain starts the installers.
2. Every feature has an `X_install` function. It first reads its switch from `VGDD2Mod.ini` (`ini_get_*`, see
   `ini_keys.tsv`; every key has a default, so a missing ini = defaults).
3. It finds each exe site with an AOB scanner (`aob_<shape>_<rva>`): either "expected rva + byte pattern" (checked at
   that address) or a whole-image search that must match exactly once ("[%s] pattern matched %d times - patch skipped").
   Wildcards `??` cover rel32 operands, so the same pattern survives small exe changes.
4. It double-checks bytes around the site (`*(char *)(site + n) == ...`), then gets a 1 MB RWX page within rel32 range
   (`alloc_near_page`), writes a small stub there (often hand-assembled bytes: re-run the stolen instructions, call a C
   handler, jump back), and finally writes a 5/6-byte `jmp`/`ja`/`call` at the site with `patch_write` (VirtualProtect +
   memcpy + FlushInstructionCache).
5. It logs one line: "[Tag] installed ..." or "[Tag] NOT installed - <reason>" and leaves the game vanilla on any
   mismatch. C detours are the `hk_*` functions; game objects are found by RTTI class name (FUN_1e1fd7e70) and vtables.
Compared with ours: our `hook()` / `mid_hook()` patch fixed addresses after an exact byte check (CHECK lines); theirs adds
pattern search + one-match rule + near pages for 5-byte jumps (techniques.md C4).""",
    "ext_ops_filters_conds": """The frameworks every set module plugs into (registration = write a function pointer into a slot):
1. **ExtOps_install** (ops = card action numbers): finds `GetAdditionalKind` (pattern `48 85 C9 75 03 33 C0 C3 48 0F BF
   41 68 ...`, the op -> kind table lookup) and rewrites it so op >= 424 returns kind 0 (no read past the retail table).
   Then finds the effect dispatcher's bounds check (`cmp eax, 0x1A6; ja default`, pattern ExtOps.DispatchBounds) and
   turns that `ja` into a jump to a near stub: ops 424..2099 call `ExtOps_dispatch_1630` (FUN_1e1fc1630), which calls
   slot `DAT_1e325f9e0[op - 424]` (1676 slots); an empty slot falls back to the retail default path. FightMgr* comes
   from pattern ExtOps.FightMgr.
2. **ExtCond_install** (condition kinds): in the condition evaluator (`cmp eax, 0x16B; ja` with the 0x6820 frame) the
   `ja` goes to a stub: kinds 364..2099 call `ExtCond_dispatch_1e0a0` (FUN_1e1fde0a0) -> per-kind slot; the stub
   re-joins the retail epilogue (checked: `4C 8D 9C 24 E0 68`).
3. **ExtFilters**: hooks the filter-entry matcher (exe 0x1400B1E20 family) and the selection builder 0x1400B9060; new
   subtypes of filter type 9 ("filter 9/%d: ...") with an argument and a negate flag.
4. **PlaceExt**: raises extra timings at placement points (card placed / chosen / persona ride / EntryRearguardFromDrop)
   and adds turn-data conditions and filters ("newest turn-data kind").
5. **StepExt / CallExt / BattleExt / ZoneBackRow / TextSlot**: step-level behaviour (forced intercept, late boost, token
   selects, drive decrease), call destinations 41-44 and (RC)-only call bans (main phase only), first-turn attacks and
   back-row attackers, back-row zone checks, card text box slot mapping.
Shared exe helpers they resolve: turn number (0x1400DA28C), condition switch (0x1402E3410), card_ref_init (0x140119920),
chosen zone (0x1400BFDB0). See ext_numbers.tsv for every registered number.""",
    "worker_modules": """W2Mn / W2Pn are numbered workers, one per wave of sets (like our dzbtNN_eN.c workers). Each one:
1. `W2Mn_install` reads its ini mode (key `W2Mn`), checks the shared "base helpers" (FightMgr, fighter getter, position
   getter, snapshot builder, matcher; else "base helpers missing ... NOT installed").
2. AOB-scans its own sites (names like `W2M14.PutOnVC`, `W2M12.EffectDispatchCall`, `W2M10.SnapBuild`).
3. Registers its numbers into the ext frameworks and logs one summary line, e.g. "[W2M4] mode %d: conds 424.. ops
   510.. filters .. dest 45, timings 528 ..." (the source of most rows in ext_numbers.tsv).
4. Condition handlers count something for a side/turn and compare it with the row's number and compare mode
   ("(number %d cmp %d) -> %d"); unsupported subjects (`who`) return false. Op handlers act on the item / fight /
   FightTableAbility and log "op %d (card %u#%u) ...". Timings are raised through PlaceExt ("raise %s route %s").
5. W2P workers also hold C detours (`hk_p9_*`, `hk_p10_*`, `hk_p11_*` ...) on retail fight functions, e.g. zone_insert
   0x1401323C0, filter pairs 0x1400B1E20, effect dispatcher 0x1400AFD00, cost amount 0x1400B0B20, ResolveEffectTargets
   0x1400B1090 (techniques.md B3), queued events 0x1400B19B0 / 0x1400B1A30.""",
    "set_mechanics": """Per-set modules (TB01Ext, BT09Ext, MonstExt, ToukenExt, Mushiking, MonsterBox, CoroCoro, Music,
Volundr, A8*, OverSoul, Forge, WinOp, ShamanExt, RedirectAttack, LastEffects ...). Same recipe as the workers:
1. install: find TurnNo (0x1400DA28C), GetFighter / PosGet, the attack declare (0x1400CF358) and battle attacker
   (0x14014DF00) helpers; verify layout offsets ("layout check failed ... disabled").
2. register their op / cond into the ExtOps / ExtCond slots ("op %d + cond %d registered"); "kind taken" if another
   module already owns the number.
3. hook retail switches for new qualifiers / cases (qualifier switch 0x1400B5F50, condition switch 0x1402E3410, effect
   dispatcher 0x1402F5140 / 0x1400AFD00) and keep per-turn history in DLL tables (e.g. "put into its Monster BOX this
   turn", "Forge [ACT] this turn").
4. AbilGuard (crash guard): aborts a FightActAbilityActivate whose granted ability was deleted, and keeps granted-ability
   slots alive per ini list `AbilGuardKeep`.""",
    "premium_vintage_rules": """"Premium" = their vintage / older-format rules mode.
1. Format detection at fight start: the deck recipe (deck_recipe_vintage etc., "recipefmt ... -> format 2"), the
   regulation field and ride deck decide which rule set is armed (ZerithRule "rule ARMED for side %u").
2. Rule switches by format: Stride by the vanguard's grade at the start of the turn (`stridealt`, 0x140166C10), guard
   rules (0x14012B3D0), trigger clan checks (0x14031C6F3), vanguard snapshots for trigger copy (VTC, 0x140135ED0),
   token / ticket existence (PE4 / PE5, CanExistAt 0x1401181E0), Legion and D-Legion state (DLegion, techniques.md B2).
3. Deck legality: the deck check 0x140284DD0 (Training ride list / order), official Standard restriction list
   (StdRestrict), alias copy limits through GetName sites (AliasLimit), Kiwame crests, Clan Fight rules.
4. PremiumAI pushes live-state getters to the AI (damage, G zone, Legion, Delete, LB) so the Lua AI knows the format.""",
    "cpu_ai": """1. The AI prelude writer (FUN_1e22413f0) builds `local A = {...}` per deck from the game's card struct, a text analyser
   and the static card tag tables (extracted to cpu_ai/card_tags by tools/vgsim/super_tags.py), then runs their AI Lua
   (explained by the cpu_ai/lua_explained job).
2. AiFix verifies the exe globals (1.7.2) before touching the AI; CpuFlair picks printing classes; CpuFightModes adds
   modes to CPU Fight.
3. Test harness: AutoFight (batch fights, tick registration, exit codes), FightStart (SkipVsScreen, AutoJanken hooks on
   the janken state machine 0x1400DFD80 / 0x1400DFF00), FightDirect (skips the fight-type menu, 0x1401F65FA), Drive
   (scripted input steps with timeouts), Headless (window kept off-screen, focus-steal imports blocked).""",
    "deck_editor_shop": """1. DeckLimit: unlimited decks (DeckList cells allocated by the DLL; save split 0..99 native / 100..N in their file).
2. Legality guards in the editor and at FightMgr::Init (DeckLegalGuard), owned-count sync after crafting
   (DeckListOwnedSync), editor UX (NoLegalityNag, NewDeckAuto), Stride deck dialog rules (SmEditor, 0x140361790),
   cross-nation pool rules (XnEditor), copy limit 0x1402773E0.
3. Nations: nation pages built from the card DB and common.mbb blocks.
4. Shop: pack capacity and recipe rows (PackCap / PackCap2 / PackWide / PackDetailCap: verified sites widened for more
   packs, draw history kept in the DLL), EG / token alt-art tabs (EgAlt 0x1401C93D0, TokAlt).""",
    "ui": """1. MainMenuGuard: sprite-draw bounds check (0x1403B7630), Gtsf_Load +0x2C repair (0x1403B8340), main-menu deck panel
   nation/clan fix (0x140382FDF) and clan emblem replacement (0x14027E870): techniques.md C2/C3.
2. Grade5 (grade-5 icon in the icon atlas), YesNoText (menu row aliases for parallels / granted abilities), CostCancel (X
   Cancel in cost choosers), PhaseSkip (end-phase confirmations follow Play Confirmation), NgWordFilter, SkipSplash,
   UiArt / UiBranding (DDS branding), refresh-rate options, Capture.""",
    "performance": """1. SmoothFPS: frame pacing / interpolation (the `smoothfps_*` exports are its counters); paused in fights unless
   `SmoothFpsInFights=1`.
2. Speedups with a vanilla fallback each: TexPerf (SSSE3 TGA RLE), TexUpload (one texture upload), LuaPerf (Lua state
   reuse), ZlibPerf, EditorPerf (keyword-set builder 0x1401CF5B0, text matcher 0x1401CEEF0), StartupPerf, LoopPerf (main
   loop 0x1403C8550), FaIndex (indexed ability-record search instead of the linear one at 0x1402F42F0),
   StatusFastCheck (status sums 0x1401128A0 / 0x140112A30), AbilityPool (more ability slots than the native 512).
3. System: TimerRes1ms, NoBgThrottle (EcoQoS opt-out), PoolUnpin (thread affinity), GpuPollFix, StutterProbe (sampler
   thread that logs where frames stall).""",
}
# key functions per group (FIX54 DLL addresses; a later build needs these re-checked) + how sure the write-up is
KEY_FUNCS = {
    "core": [(0x1e1fed210, "whole-image AOB scan by name + pattern; refuses unless exactly one match"),
             (0x1e1fd5ee0, "VirtualAlloc a 1 MB RWX page within +-2 GB of an exe site (for 5-byte jumps to stubs)"),
             (0x1e1fd63f0, "VirtualProtect + memcpy + FlushInstructionCache: every byte patch goes through here"),
             (0x1e200ed40, "VGDD2Mod.ini integer reader (section, key, default)"),
             (0x1e1fd7e70, "game class lookup by RTTI name (e.g. \"FightActStride\") -> vtable"),
             (0x1e1fc1540, "the logger behind every [Tag] line")],
    "ext_ops_filters_conds": [(0x1e1fee1f0, "ExtOps: clamp GetAdditionalKind + redirect the effect dispatcher's ja (exe 0x1402F5140)"),
                              (0x1e1fc1630, "ExtOps dispatcher: slot table DAT_1e325f9e0[op - 424], ops 424..2099"),
                              (0x1e1fee510, "ExtCond: redirect the condition switch's ja (exe 0x1402E3410)"),
                              (0x1e1fde0a0, "ExtCond dispatcher: kinds 364..2099 -> per-kind slots"),
                              (0x1e2116680, "ExtFilters installer (filter type 9 subtypes)"),
                              (0x1e2003150, "PlaceExt installer (extra timing raises at placement points)")],
    "worker_modules": [(0x1e211b310, "W2P9: queued events, filter pairs, and the CheckKeyword vtable swap (techniques A1)"),
                       (0x1e213bc60, "FightTableAbility vtable slot 0xA0 replacement: keyword 22/35/45/46/48-70 (A1)"),
                       (0x1e215bea0, "once-per-placement dedupe for AUTOs with 2+ trigger records, exe 0x140313A80 (A2)"),
                       (0x1e2172ed0, "after ResolveEffectTargets 0x1400B1090: recover placed targets (B3)"),
                       (0x1e20d2df0, "W2M14 installer incl. W2M14.PutOnVC (mid-resolution ride, B4)"),
                       (0x1e2128220, "card-ref / chosen-list refresh after a mid-resolution ride (B4)")],
    "set_mechanics": [(0x1e20c0c30, "CoroCoro installer, incl. the op 65 snapshot whitelist retarget at exe 0x1400B14A7 (B1)"),
                      (0x1e203a3c0, "op 65 snapshot id mapper: reprint -> base id -> 16200 (zone 134) / 16600 (zone 135) (B1)"),
                      (0x1e2027cc0, "[Dangerous Skill] bound from deck: sync live instance, raise 474 + 473 (A1)"),
                      (0x1e205a1b0, "P22A 6th-damage AUTO gate / trigger power detours, exe 0x14031C600 + 0x140132640 (A4)"),
                      (0x1e1ffb170, "OverSoul: model of a set module (resolve sites, register op 429 + cond 365 / 373)")],
    "premium_vintage_rules": [(0x1e1fe4a50, "Premium installer (format detection + rule sites)"),
                              (0x1e20efe30, "D-Legion mate attach / update (B2)"),
                              (0x1e20c0090, "ride over a Legion pair: relink the mate (hooked at 0x14032CAA8, B2)"),
                              (0x1e1fcac80, "D-Legion state sync (B2, mapping inferred)")],
    "cpu_ai": [(0x1e22413f0, "AI prelude writer: `local A = {...}` rows incl. the static card tags"),
               (0x1e2237f80, "AutoFight batch fight runner")],
    "ui": [(0x1e210c850, "MainMenuGuard: 4 sites, sprite bounds + Gtsf repair + emblem fixes (C2 / C3)"),
           (0x1e1fcf9e0, "Gtsf_Load detour: +0x2C colour offset repair (C2)"),
           (0x1e1fdb5d0, "main-menu deck panel nation / clan switch replacement, exe 0x140382FDF (C3)"),
           (0x1e1fdb570, "ClanEmblem_GetSprite replacement for clans 26..32, exe 0x14027E870 (C3)")],
    "performance": [(0x1e222e8a0, "SmoothFPS installer"), (0x1e20177b0, "FaIndex: indexed ability-record search"),
                    (0x1e200fc90, "LuaPerf: Lua state reuse")],
    "deck_editor_shop": [(0x1e2257320, "DeckLimit save split (0..99 native, 100.. in their file)"),
                         (0x1e2257550, "DeckLimit load of the extension header")],
}
CONFIDENCE = {
    "core": "Steps 1-5 come from code I read (scanner, alloc_near_page, patch_write, installers).",
    "ext_ops_filters_conds": "Steps 1-2 come from ExtOps_install / ExtCond_install code I read; 3-5 from log strings and scan names.",
    "worker_modules": "Steps come from log strings and scan names; the detours marked with a techniques.md letter were read in code.",
    "set_mechanics": "Steps come from log strings and scan names; the functions marked with a techniques.md letter were read in code.",
}
EXCERPTS = {
    "core": """```c
// a typical installer (W2P7, trimmed): resolve, verify, stub on a near page, then patch the site
site = aob_nrp_..("effect Stride orientation", 0xf53e2, "40 84 F6 0F 45 F8"); // expected rva + pattern
stub = alloc_near_page(...);                     // 1 MB RWX page within rel32 of the exe
if (rel32_ok(site, stub)) {                      // ((site - stub) + 0x7ffeffe8U < 0xfffe0001) etc.
  patch_write(stub, stub_bytes, 0x1e);           // stolen bytes + call into the DLL + jmp back
  patch_write(site, "\\xE9 rel32 \\x90", 6);       // the site now jumps to the stub
  dll_log("[W2P7] explicit Stand Stride: native move orientation 0x1400F53E2 -> %p", stub);
}
```""",
    "ext_ops_filters_conds": """```c
// ExtOps_dispatch_1630 (FUN_1e1fc1630), called from the near stub for ops 424..2099
if (op - 424U < 0x68c && ext_op_slot[op - 424] != NULL) {  // DAT_1e325f9e0, filled by modules
    ext_op_slot[op - 424](item);                             // module handler; result left in DAT_1e325f9b0
    return result;
}
return 0;                                                    // empty slot -> retail default path
```""",
}
NUM_WORDS = {"op": "action", "ops": "action", "cond": "condition", "conds": "condition", "condition": "condition",
             "conditions": "condition", "timing": "event", "timings": "event", "filter": "filter", "filters": "filter",
             "subtype": "filter", "exf": "filter", "who": "who", "keyword": "keyword", "qualifier": "qualifier",
             "qualifiers": "qualifier", "dest": "destination", "zone": "zone", "status": "status", "history": "history"}


# ---------------------------------------------------------------- PE helpers
class PE:
    def __init__(self, path):
        import pefile
        self.pe = pefile.PE(str(path), fast_load=True)
        self.pe.parse_data_directories(directories=[3])  # exception (.pdata)
        self.ib = self.pe.OPTIONAL_HEADER.ImageBase
        self.size = self.pe.OPTIONAL_HEADER.SizeOfImage
        self.secs = {s.Name.rstrip(b"\0").decode(): (s.VirtualAddress, s.Misc_VirtualSize, s.get_data()) for s in self.pe.sections}
        fs = [(e.struct.BeginAddress, e.struct.EndAddress) for e in getattr(self.pe, "DIRECTORY_ENTRY_EXCEPTION", [])]
        self.funcs = sorted(set(fs))
        self.fbeg = [b for b, _ in self.funcs]

    def func_of(self, rva):
        i = bisect.bisect_right(self.fbeg, rva) - 1
        return self.funcs[i][0] if i >= 0 and rva < self.funcs[i][1] else None

    def read(self, rva, n):
        for va, vs, d in self.secs.values():
            if va <= rva < va + max(vs, len(d)):
                return d[rva - va:rva - va + n]
        return b""

    def cstr(self, rva):
        b = self.read(rva, 400)
        e = b.find(b"\0")
        if e < 2:
            return None
        s = b[:e]
        return s.decode("latin1") if all(32 <= c < 127 or c in (9, 10) for c in s) else None


# ---------------------------------------------------------------- 1. byte pre-pass
REG_SLOT = {}
for slot, names in ((1, "rcx ecx cx cl"), (2, "rdx edx dx dl"), (3, "r8 r8d r8w r8b"), (4, "r9 r9d r9w r9b")):
    for n in names.split():
        REG_SLOT[n] = slot
LEA_RX = re.compile(r"^(\w+), \[rip ([+-]) (0x[0-9a-f]+|\d+)\]$")
IMM_RX = re.compile(r"^(\w+), (0x[0-9a-f]+|\d+)$")


def prepass(pe):
    """Every direct call in the DLL with what its 4 register arguments were last loaded with in the same block."""
    from capstone import CS_ARCH_X86, CS_MODE_64, Cs
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    tva, tvs, text = pe.secs[".text"]
    sites = []
    for beg, end in pe.funcs:
        if not tva <= beg < tva + tvs:
            continue
        args = {}
        for addr, size, mn, ops in md.disasm_lite(text[beg - tva:end - tva], pe.ib + beg):
            if mn == "call":
                if ops.startswith("0x"):
                    sites.append((addr - pe.ib, beg, int(ops, 16) - pe.ib, dict(args)))
                args = {}
                continue
            first = ops.split(",")[0]
            slot = REG_SLOT.get(first)
            if slot is None or mn in ("cmp", "test", "push") or "," not in ops:
                continue
            if mn == "lea" and (m := LEA_RX.match(ops)):
                t = addr + size + (int(m[3], 0) if m[2] == "+" else -int(m[3], 0)) - pe.ib
                if tva <= t < tva + tvs:
                    args[slot] = ("func", t)
                else:
                    s = pe.cstr(t)
                    args[slot] = ("str", s) if s is not None else ("data", t)
            elif mn == "mov" and (m := IMM_RX.match(ops)):
                args[slot] = ("imm", int(m[2], 0))
            elif mn == "xor" and ops.split(", ")[0] == ops.split(", ")[-1]:
                args[slot] = ("imm", 0)
            else:
                args[slot] = ("other", None)
    return sites


def helpers(sites):
    """{callee rva: (name, ret, types, varargs)} for the log, every AOB scanner and the ini reader."""
    by = defaultdict(list)
    for s in sites:
        by[s[2]].append(s[3])
    out = {}
    log_score = {c: sum(1 for a in v if a.get(1, ("",))[0] == "str" and str(a[1][1]).startswith("[")) for c, v in by.items()}
    log = max(log_score, key=log_score.get)
    out[log] = ("dll_log", "void", "p", True)
    for c, v in by.items():
        if c == log:
            continue
        pat = sum(1 for a in v if any(k == "str" and PAT_RX.match(x or "") for k, x in a.values()))
        ini = sum(1 for a in v if a.get(1) == ("str", "VGDD2Mod"))
        if not pat and not ini:
            continue
        arity, types, shape = 0, [], ""
        for slot in range(1, 5):
            kinds = Counter(a[slot][0] for a in v if slot in a)
            if sum(kinds.values()) * 2 < len(v):
                break
            arity = slot
            k = kinds.most_common(1)[0][0]
            ispat = sum(1 for a in v if slot in a and a[slot][0] == "str" and PAT_RX.match(a[slot][1] or "")) * 2 > len(v)
            types.append({"str": "p", "imm": "u", "func": "v"}.get(k, "l"))
            shape += "p" if ispat else {"str": "n", "imm": "r", "func": "d"}.get(k, "x")
        if pat * 2 >= len(v):
            out[c] = (f"aob_{shape}_{c:x}", "l", ",".join(types), False)
        elif ini * 2 >= len(v):
            out[c] = (f"ini_get_{c:x}", "l", ",".join(types), False)
    return out


def aob_sites(sites, helper, pe):
    """One row per AOB scan call: name, exe rva (when given), pattern, replacement function, DLL function."""
    rows = []
    for site, func, callee, a in sites:
        h = helper.get(callee)
        if not h or not h[0].startswith("aob_"):
            continue
        strs = [x for k, x in (a.get(i, ("", None)) for i in range(1, 5)) if k == "str"]
        pat = next((x for x in strs if PAT_RX.match(x or "")), None)
        if pat is None:
            continue
        name = next((x for x in strs if x is not pat), "")
        shape = h[0].split("_")[1]  # letters per argument: n name, r rva, p pattern, d detour, x other
        rva = next((x for i, (k, x) in ((i, a.get(i, ("", None))) for i in range(1, len(shape) + 1))
                    if shape[i - 1] in "rx" and k == "imm" and 0x1000 <= x < 0xd5d0000), None)
        det = next((x for i, (k, x) in ((i, a.get(i, ("", None))) for i in range(1, len(shape) + 1))
                    if shape[i - 1] == "d" and k == "func"), None)
        rows.append({"site": site, "func": func, "scanner": h[0], "name": name, "rva": rva, "pattern": pat, "detour": det})
    return rows


# ---------------------------------------------------------------- exe pattern scan
class ExeScan:
    def __init__(self, exe):
        self.pe = PE(exe)
        self.parts = [(va, d) for n, (va, vs, d) in self.pe.secs.items() if n in (".text", ".rdata")]
        self.cache = {}

    def find(self, pat):
        """all rvas where the pattern matches (?? = any byte), at most 5"""
        if pat in self.cache:
            return self.cache[pat]
        toks = pat.split()
        rx = re.compile(b"".join(b"." if t == "??" or "?" in t else re.escape(bytes([int(t, 16)])) for t in toks), re.S)
        runs, cur = [], []
        for i, t in enumerate(toks):
            if "?" in t:
                if cur:
                    runs.append(cur)
                cur = []
            else:
                cur.append(i)
        if cur:
            runs.append(cur)
        best = max(runs, key=len) if runs else None
        hits = []
        for va, d in self.parts:
            if best is None:
                break
            lit = bytes(int(toks[i], 16) for i in best)
            j = d.find(lit)
            while j >= 0 and len(hits) < 5:
                st = j - best[0]
                if st >= 0 and rx.match(d, st):
                    hits.append(va + st)
                j = d.find(lit, j + 1)
        self.cache[pat] = hits = sorted(set(hits))
        return hits

    def at(self, rva, pat):
        toks = pat.split()
        b = self.pe.read(rva, len(toks))
        return len(b) == len(toks) and all("?" in t or int(t, 16) == c for t, c in zip(toks, b))


# ---------------------------------------------------------------- 2. Ghidra
def run_ghidra(dll, raw, sigs_file, reimport):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "tmp").mkdir(exist_ok=True)
    (WORK / "proj").mkdir(exist_ok=True)
    local = WORK / dll.name
    if not local.exists() or md5(local) != md5(dll):
        shutil.copyfile(dll, local)  # Ghidra imports a copy; the Super mod folders stay untouched
    for f in ("DONE.txt",):
        (raw / f).unlink(missing_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GHIDRA_HEADLESS_MAXMEM="6G", TMP=str(WORK / "tmp"), TEMP=str(WORK / "tmp"),
               GHIDRA_HEADLESS_JAVA_OPTIONS=f"-Djava.io.tmpdir={WORK / 'tmp'}")
    head = ["-import", str(local), "-overwrite"] if reimport else ["-process", local.name, "-noanalysis"]
    cmd = ["cmd.exe", "/c", str(GHIDRA), str(WORK / "proj"), "superdll", *head, "-scriptPath", str(MS / "tools" / "re"),
           "-postScript", "SuperDllExport.java", str(raw), str(sigs_file)]
    print("ghidra:", " ".join(cmd), flush=True)
    with open(WORK / "ghidra.log", "w", encoding="utf-8", errors="replace") as log:
        subprocess.run(cmd, env=env, stdout=log, stderr=subprocess.STDOUT, check=False)
    if not (raw / "DONE.txt").exists():
        sys.exit(f"Ghidra export failed, see {WORK / 'ghidra.log'}")


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


# ---------------------------------------------------------------- our engine
def our_refs():
    """{exe rva: {"kinds": set, "names": set, "files": set}} from engine/src: code RVA(0x14..) = hook / patch / ref;
    comment addresses only give names."""
    refs = defaultdict(lambda: {"kinds": set(), "names": set(), "files": set()})
    addr = re.compile(r"0x14[0-9a-fA-F]{7}\b")
    for p in sorted(list(OUR_SRC.glob("*.c")) + list(OUR_SRC.glob("*.h"))):
        txt = p.read_text(encoding="utf-8", errors="replace")
        comments = re.findall(r"/\*.*?\*/|//[^\n]*", txt, re.S)
        code = re.sub(r"/\*.*?\*/|//[^\n]*", " ", txt, flags=re.S)
        for line in code.splitlines():
            for m in re.finditer(r"RVA\(\s*(0x14[0-9a-fA-F]{7})", line):
                a = int(m[1], 16) - EXE_BASE
                kind = "hook" if re.search(r"\b(mid_hook|hook|hook_base_lea)\s*\(", line) else \
                       "patch" if re.search(r"_patch\s*\(|rm_replace\s*\(|patch\w*\s*\(", line) else "ref"
                refs[a]["kinds"].add(kind)
                refs[a]["files"].add(p.name)
                if (d := re.search(r'\bhook\w*\(\s*"([^"]+)"', line)):
                    refs[a]["names"].add(d[1])
            for m in re.finditer(r"#define\s+(\w+)\s+(0x14[0-9a-fA-F]{7})", line):
                refs[int(m[2], 16) - EXE_BASE]["names"].add(m[1])
        for c in comments:
            for m in re.finditer(r"([A-Za-z_][\w:~]*(?: [A-Za-z_][\w:~]*){0,2}) (0x14[0-9a-fA-F]{7})\b", c):
                a = int(m[2], 16) - EXE_BASE
                if a in refs or len(refs) < 10**6:
                    refs[a]["names"].add(m[1][-60:])
    return refs


def our_numbers():
    """{(space, n): {piece}} our engine claims, via the number-clash test's own rules, + keyword / who greps."""
    sys.path.insert(0, str(MS / "tools"))
    from vgsim.tests import test_number_clash_author_20261127 as T
    got = defaultdict(set)
    for p in sorted(OUR_SRC.glob("*.c")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        for line in txt.splitlines():
            for sp, n in T.our_claims(line):
                got[(sp, n)].add(p.name)
        for sp, bl in T.blocks_in(txt).items():
            for lo, hi in bl:
                for n in range(lo, hi + 1):
                    got[(sp, n)].add(p.name + " (block)")
        for m in re.finditer(r"\b(?:kw|keyword)\w*\s*==\s*(\d{1,3})\b", txt):
            got[("keyword", int(m[1]))].add(p.name)
    for p in sorted(VGSIM.glob("*.py")):
        txt = p.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"\b(?:kw|keyword)\w*\s*==\s*(\d{1,3})\b", txt):
            got[("keyword", int(m[1]))].add("vgsim/" + p.name)
    return got


# ---------------------------------------------------------------- 3. post-pass
def split_chunks(src):
    out = {}
    parts = re.split(r"^// ==== (\S+) @ ([0-9a-f]+)\n", src, flags=re.M)
    for i in range(1, len(parts) - 2, 3):
        out[int(parts[i + 1], 16)] = (parts[i], parts[i + 2])
    return out


def call_args(text, start):
    """split the argument list of the call whose '(' is at text[start]"""
    depth, cur, args, i, q = 0, [], [], start, None
    while i < len(text):
        c = text[i]
        if q:
            cur.append(c)
            if c == "\\":
                cur.append(text[i + 1])
                i += 1
            elif c == q:
                q = None
        elif c in "\"'":
            q = c
            cur.append(c)
        elif c == "(":
            depth += 1
            if depth > 1:
                cur.append(c)
        elif c == ")":
            depth -= 1
            if depth == 0:
                args.append("".join(cur).strip())
                return args
            cur.append(c)
        elif c == "," and depth == 1:
            args.append("".join(cur).strip())
            cur = []
        else:
            cur.append(c)
        i += 1
    return args


def slug(s, n=5):
    w = re.findall(r"[A-Za-z][A-Za-z0-9]*", re.sub(r"%[-+ 0#]*\d*(?:l|ll|h)?[a-zA-Z]", " ", s))
    return "_".join(w[:n]).lower()[:48]


def cint(s):
    s = s.strip().rstrip("UuLl")
    try:
        return int(s, 0)
    except ValueError:
        return None


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dll", type=Path, default=DLL)
    ap.add_argument("--exe", type=Path, default=EXE)
    ap.add_argument("--out", type=Path, default=DATA / "engine_dll")
    ap.add_argument("--old-dll", type=Path, default=OLD)
    ap.add_argument("--raw", type=Path, default=WORK / "raw")
    ap.add_argument("--skip-ghidra", action="store_true")
    ap.add_argument("--readmes", type=Path, nargs="*", default=sorted((DATA / "changelog").glob("*/README.txt")))
    a = ap.parse_args(argv)
    out, raw = a.out, a.raw
    for d in (out, out / "decompiled", out / "by_subsystem"):
        d.mkdir(parents=True, exist_ok=True)

    print("pre-pass ...", flush=True)
    pe = PE(a.dll)
    sites = prepass(pe)
    helper = helpers(sites)
    sig_lines = ["rva\tname\tret\ttypes\tvarargs"] + [f"{c:x}\t{n}\t{r}\t{t}\t{int(v)}" for c, (n, r, t, v) in sorted(helper.items())]
    raw.mkdir(parents=True, exist_ok=True)
    sigs = raw / "sigs.tsv"
    stamp = md5(a.dll) + " " + hashlib.md5("\n".join(sig_lines).encode()).hexdigest()
    have = (raw / "stamp.txt").read_text().strip() if (raw / "stamp.txt").exists() else ""
    sigs.write_text("\n".join(sig_lines) + "\n", encoding="utf-8")
    if not a.skip_ghidra and (have != stamp or not (raw / "DONE.txt").exists()):
        same_dll = have.split(" ")[0] == md5(a.dll) and (WORK / "proj" / "superdll.rep").exists()
        run_ghidra(a.dll, raw, sigs, reimport=not same_dll)
        (raw / "stamp.txt").write_text(stamp)
    aobs = aob_sites(sites, helper, pe)

    print("post-pass ...", flush=True)
    rows = [l.rstrip("\n").split("\t") for l in open(raw / "funcs_raw.tsv", encoding="utf-8")][1:]
    chunks = split_chunks((raw / "all_functions_raw.c").read_text(encoding="utf-8", errors="replace"))
    F = {}
    for r in rows:
        r += [""] * (7 - len(r))
        ad = int(r[0], 16)
        F[ad] = {"addr": ad, "name": r[1], "size": int(r[2]), "callers": [x for x in r[3].split(",") if x],
                 "callees": [x for x in r[4].split(",") if x], "strings": [s for s in r[5].split(" ||| ") if s],
                 "scalars": [int(x, 16) for x in r[6].split(",") if x], "code": chunks.get(ad, ("", ""))[1]}
    ib = pe.ib
    # references between functions, from the C text (catches detours stored in globals, not just calls)
    tok = re.compile(r"\bFUN_([0-9a-f]{6,})\b")
    refs_from = {ad: {int(x, 16) for x in tok.findall(f["code"])} - {ad} for ad, f in F.items()}
    for ad, f in F.items():
        refs_from[ad] |= {ib + h for h in []}
    referrers = defaultdict(set)
    for ad, rs in refs_from.items():
        for r in rs:
            referrers[r].add(ad)
    for ad, f in F.items():
        for c in f["callers"]:
            if c.startswith("1"):
                referrers[ad].add(int(c, 16))

    # tags
    known_tags = Counter(t for f in F.values() for s in f["strings"] for t in TAG_RX.findall(s[:40]) if s.startswith("[") or s.startswith(" ["))
    det_name = {}
    for row in aobs:
        fa = ib + row["func"]
        if fa in F:
            F[fa].setdefault("aob", []).append(row)
        if row["detour"] is not None:
            det_name.setdefault(ib + row["detour"], row["name"] or row["pattern"][:20])
    for ad, f in F.items():
        tags = Counter()
        for s in f["strings"]:
            m = re.match(r"\s*\[([A-Za-z][A-Za-z0-9_]{1,29})\]", s)
            if m:
                tags[m[1]] += 1
        for row in f.get("aob", []):
            m = re.match(r"([A-Za-z][A-Za-z0-9]+)[. ]", row["name"])
            if m and m[1] in known_tags:
                tags[m[1]] += 1
        f["tags"] = tags
        f["tag"] = tags.most_common(1)[0][0] if tags else ""

    # names
    used = Counter()
    helper_by_addr = {ib + c: h[0] for c, h in helper.items()}

    def uniq(n):
        n = re.sub(r"\W", "_", n).strip("_") or "fn"
        if n[0].isdigit():
            n = "f_" + n
        used[n] += 1
        return n if used[n] == 1 else f"{n}_{used[n]}"
    for ad, f in sorted(F.items()):
        if ad in helper_by_addr:
            f["new"] = helper_by_addr[ad]
            used[f["new"]] += 1
            continue
        code = f["code"]
        if not f["name"].startswith("FUN_"):
            f["new"] = f["name"]
            continue
        if "VirtualProtect(" in code and len(referrers[ad]) >= 20:
            f["new"] = uniq("patch_write")
        elif "VirtualAlloc(" in code and "0x100000" in code and len(referrers[ad]) >= 10:
            f["new"] = uniq("alloc_near_page")  # 1 MB RWX page within rel32 of an exe site, for stubs
        elif ad in det_name:
            f["new"] = uniq("hk_" + slug(det_name[ad], 6))
        elif f["tag"]:
            msgs = [re.sub(r"^\s*\[[^\]]+\]\s*", "", s) for s in f["strings"] if s.lstrip().startswith("[" + f["tag"] + "]")]
            inst = any(re.search(r"\binstalled\b|\bdisabled\b|\bregistered\b", m) for m in msgs) and \
                   any("NOT installed" in m or "not installed" in m or "skipped" in m or "missing" in m for m in msgs)
            f["new"] = uniq(f"{f['tag']}_install" if inst else f"{f['tag']}_{slug(msgs[0] if msgs else '', 4)}")
        else:
            f["new"] = f["name"]
    # second pass: an unnamed function used by exactly one named, tagged function is its helper
    for ad, f in sorted(F.items()):
        rs = [r for r in referrers[ad] if r in F]
        if f["new"].startswith("FUN_") and len(rs) == 1 and F[rs[0]]["tag"] and not F[rs[0]]["new"].startswith("FUN_"):
            parent = F[rs[0]]
            role = "dispatch" if parent["new"] in ("ExtOps_install", "ExtCond_install") else "sub"
            f["new"] = uniq(f"{parent['tag']}_{role}_{ad - ib:x}")

    # groups: tag -> group, worker modules, helpers -> core, then propagate over referrers
    for ad, f in F.items():
        t = f["tag"]
        if ad in helper_by_addr or f["new"].startswith("patch_write") or f["name"] == "entry":
            f["group"], f["gsrc"] = "core", "helper"
        elif re.match(r"W2[MP]\d+$", t):
            f["group"], f["gsrc"] = "worker_modules", "tag"
        elif t in TAG_GROUP:
            f["group"], f["gsrc"] = TAG_GROUP[t], "tag"
        elif t:
            f["group"], f["gsrc"] = "core" if t in ("Test", "F2", "II") else "set_mechanics", "tag?"
        else:
            f["group"], f["gsrc"] = None, ""
    for rnd in range(4):
        changed = 0
        for ad, f in F.items():
            if f["group"]:
                continue
            gs = Counter(F[r]["group"] for r in referrers[ad] if r in F and F[r]["group"] and F[r]["group"] != "core")
            if gs:
                f["group"], f["gsrc"] = gs.most_common(1)[0][0], f"referrers r{rnd + 1}"
                changed += 1
        if not changed:
            break
    lib_rx = re.compile(r"inflate|deflate|zlib|libgcc|mingw|__mingw|_pei386|pthread|Mingw|_CRT_|msvcrt|terminate called", re.I)
    for ad, f in F.items():
        if f["group"]:
            continue
        if any(lib_rx.search(s) for s in f["strings"]):
            f["group"], f["gsrc"] = "runtime_lib", "strings"
        elif len(referrers[ad]) >= 3 or f["strings"]:
            f["group"], f["gsrc"] = "core", "shared"
        else:
            f["group"], f["gsrc"] = "unknown", ""

    # rename across the C text
    ren = {f["name"]: f["new"] for f in F.values() if f["new"] != f["name"]}
    rename = lambda s: re.sub(r"\bFUN_[0-9a-f]+\b", lambda m: ren.get(m[0], m[0]), s)

    # exe addresses each function touches
    exe_size = ExeScan(a.exe)
    xs = exe_size
    base_vars_g = set(re.findall(r"\b(_?DAT_[0-9a-f]+)\s*=\s*GetModuleHandle[AW]\(\(\w+\)0x0\)", "".join(f["code"] for f in F.values())))
    hooks = []  # their side
    for ad, f in F.items():
        code = f["code"]
        locs = set(re.findall(r"\b(\w+)\s*=\s*GetModuleHandle[AW]\(\(\w+\)0x0\)", code)) | base_vars_g
        f["exe"] = set()
        if locs:
            for m in re.finditer(r"\b(" + "|".join(map(re.escape, locs)) + r")\s*\+\s*(0x[0-9a-f]+)\b", code):
                off = int(m[2], 16)
                if 0x1000 <= off < xs.pe.size:
                    f["exe"].add(off)
                    hooks.append({"rva": off, "kind": "base+offset", "name": "", "dll": ad, "pattern": "", "status": ""})
        for s in f["strings"]:
            for m in re.finditer(r"([A-Za-z][\w:.~-]*(?: [A-Za-z][\w:.~-]*){0,3})\s+(0x14[0-9A-Fa-f]{7})\b", s):
                off = int(m[2], 16) - EXE_BASE
                f["exe"].add(off)
                hooks.append({"rva": off, "kind": "log-named", "name": m[1], "dll": ad, "pattern": "", "status": ""})
        for v in f["scalars"]:
            if EXE_BASE + 0x1000 <= v < EXE_BASE + xs.pe.size:
                f["exe"].add(v - EXE_BASE)
                hooks.append({"rva": v - EXE_BASE, "kind": "imm64", "name": "", "dll": ad, "pattern": "", "status": ""})
    for row in aobs:
        hits = xs.find(row["pattern"])
        if row["rva"] is not None:
            ok = xs.at(row["rva"], row["pattern"])
            st = "ok at rva" if ok else (f"moved to {hits[0]:#x}" if len(hits) == 1 else f"no match at rva ({len(hits)} elsewhere)")
            rv = row["rva"] if ok or len(hits) != 1 else hits[0]
        else:
            st = "unique" if len(hits) == 1 else f"{len(hits) if len(hits) < 5 else '5+'} matches in the whole exe (dead unless that scanner searches a narrower range)"
            rv = hits[0] if len(hits) == 1 else None
        kind = "aob+detour" if row["detour"] is not None else ("aob@rva" if row["rva"] is not None else "aob-find")
        h = {"rva": rv, "kind": kind, "name": row["name"], "dll": ib + row["func"], "pattern": row["pattern"], "status": st,
             "detour": ib + row["detour"] if row["detour"] is not None else None}
        hooks.append(h)
        if rv is not None and ib + row["func"] in F:
            F[ib + row["func"]]["exe"].add(rv)

    ours = our_refs()
    our_func = defaultdict(set)
    for r in ours:
        fo = xs.pe.func_of(r)
        our_func[fo if fo is not None else r].add(r)

    def exe_name(r):
        names = sorted(ours[r]["names"]) if r in ours else []
        fo = xs.pe.func_of(r) if r is not None else None
        if not names and fo is not None and fo in ours:
            names = [n + " (func)" for n in sorted(ours[fo]["names"])]
        return "; ".join(names)[:160]

    # ---- write functions.tsv + all_functions.c
    print("writing ...", flush=True)
    order = sorted(F)
    with open(out / "functions.tsv", "w", encoding="utf-8", newline="\n") as w:
        w.write("address\trva\tname\tsize\tcallers\tgroup\tgroup_source\tlog_tags\texe_addresses\tstrings\n")
        for ad in order:
            f = F[ad]
            tags = ",".join(f"{t}:{n}" for t, n in f["tags"].most_common())
            exe = ",".join(f"{EXE_BASE + x:#x}" for x in sorted(f["exe"]))[:400]
            strs = " | ".join(s.replace("\t", " ") for s in f["strings"])[:300]
            w.write(f"{ad:#x}\t{ad - ib:#x}\t{f['new']}\t{f['size']}\t{len(referrers[ad])}\t{f['group']}\t{f['gsrc']}\t{tags}\t{exe}\t{strs}\n")
    hdr = lambda f: (f"// ==== {f['new']} @ {f['addr']:#x} (rva {f['addr'] - ib:#x}, {f['size']} bytes) group={f['group']}"
                     + (f" tags={','.join(f['tags'])}" if f["tags"] else "") + "\n")
    with open(out / "decompiled" / "all_functions.c", "w", encoding="utf-8", newline="\n") as w:
        w.write(f"// DD2 Super mod engine DLL {a.dll.name} (md5 {md5(a.dll)}), image base {ib:#x}; decompiled by Ghidra, "
                f"renamed by tools/super_re_dll.py\n\n")
        for ad in order:
            w.write(hdr(F[ad]) + rename(F[ad]["code"]))

    # ---- by subsystem
    by = defaultdict(list)
    for ad in order:
        by[F[ad]["group"]].append(ad)
    ini_rows = []
    ini_names = {h[0] for h in helper.values() if h[0].startswith("ini_get")}
    for ad, f in F.items():
        for nm in ini_names:
            for m in re.finditer(r"\b" + nm + r"\(", f["code"]):
                ar = call_args(f["code"], m.end() - 1)
                if len(ar) >= 2 and ar[1].startswith('"'):
                    ini_rows.append((ar[1].strip('"'), ar[2] if len(ar) > 2 else "", f["new"], f["group"], ar[0].strip('"')))
    for g, ads in by.items():
        with open(out / "by_subsystem" / f"{g}.c", "w", encoding="utf-8", newline="\n") as w:
            w.write(f"// group {g}: {GROUP_INFO.get(g, '')}\n// {len(ads)} functions\n\n")
            for ad in ads:
                w.write(hdr(F[ad]) + rename(F[ad]["code"]))
        tags = Counter(t for ad in ads for t in F[ad]["tags"].elements())
        ex = {}
        for ad in ads:
            for s in F[ad]["strings"]:
                m = re.match(r"\s*\[([A-Za-z][A-Za-z0-9_]{1,29})\]\s*(.+)", s)
                if m and m[1] not in ex and len(m[2]) > 20:
                    ex[m[1]] = m[2][:140]
        inst = [F[ad]["new"] for ad in ads if F[ad]["new"].endswith("_install")]
        exe_funcs = {xs.pe.func_of(x) for ad in ads for x in F[ad]["exe"]} - {None}
        hooked = Counter()
        for h in hooks:
            fn = F.get(h["dll"])
            if fn and fn["group"] == g and h["rva"] is not None:
                fo = xs.pe.func_of(h["rva"])
                if fo is not None:
                    hooked[fo] += 1
        top = [f"- {EXE_BASE + fo:#x} ({n} sites){' - ours: ' + exe_name(fo) if exe_name(fo) else ''}"
               for fo, n in hooked.most_common(15)]
        keys = [f"- `{F[a]['new'] if a in F else hex(a)}` @ {a:#x}: {d}" for a, d in KEY_FUNCS.get(g, [])]
        lines = [f"# {g}", "", GROUP_INFO.get(g, ""), "",
                 "Confidence: " + CONFIDENCE.get(g, "steps come from log strings, scan names and the exe functions touched; "
                                                   "not every step was read in code."), "",
                 "## How it works", "", GROUP_HOWTO.get(g, "(no write-up)"), "",
                 *(["## Key functions", "", *keys, ""] if keys else []),
                 *(["## Excerpt", "", EXCERPTS[g], ""] if g in EXCERPTS else []),
                 "## Most-touched retail exe functions", "", *top, "",
                 "## Counts", "",
                 f"- functions: {len(ads)} ({sum(1 for ad in ads if F[ad]['gsrc'] == 'tag')} tagged by their own log lines, "
                 f"the rest reached from them)",
                 f"- retail exe functions touched: {len(exe_funcs)}", f"- ini keys read here: "
                 + (", ".join(sorted({r[0] for r in ini_rows if r[3] == g})) or "none"), "",
                 "## Log tags (count = log strings)", ""]
        lines += [f"- **{t}** ({n}): {ex.get(t, '')}" for t, n in tags.most_common()]
        if inst:
            lines += ["", "## Installers", "", ", ".join(inst[:200])]
        (out / "by_subsystem" / f"{g}.README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(out / "ini_keys.tsv", "w", encoding="utf-8", newline="\n") as w:
        w.write("key\tdefault\tsection\tdll_function\tgroup\n")
        for k, d, fn, g, sec in sorted(set(ini_rows)):
            w.write(f"{k}\t{d}\t{sec}\t{fn}\t{g}\n")

    # ---- exe hook map
    ours_seen = set()
    with open(out / "exe_hooks.tsv", "w", encoding="utf-8", newline="\n") as w:
        w.write("exe_address\texe_function\tkind\ttheir_name\tdll_function\tdll_detour\tsubsystem\tpattern_status\tours\t"
                "our_kinds\tour_names\tour_files\n")
        seen = set()
        for h in sorted(hooks, key=lambda h: (h["rva"] is None, h["rva"] or 0, h["kind"])):
            key = (h["rva"], h["kind"], h["name"], h["dll"])
            if key in seen:
                continue
            seen.add(key)
            r = h["rva"]
            fo = xs.pe.func_of(r) if r is not None else None
            hooks_ours = lambda rs: any(ours[x]["kinds"] & {"hook", "patch"} for x in rs)
            if r in ours:  # ours "ref" = we only call / read / byte-check it, no patch
                st = "both hook (same address)" if hooks_ours([r]) else "same address, ours only calls/reads"
                ours_seen.add(r)
            elif fo is not None and fo in our_func:
                st = "both hook (same function)" if hooks_ours(our_func[fo]) else "same function, ours only calls/reads"
                ours_seen |= our_func[fo]
            else:
                st = "only theirs"
            ref = ours.get(r) or (ours.get(fo) if fo in ours else None) or {"kinds": set(), "files": set()}
            fn = F.get(h["dll"], {"new": f"{h['dll']:#x}", "group": ""})
            det = F.get(h.get("detour"), {}).get("new", "") if h.get("detour") else ""
            w.write(f"{EXE_BASE + r:#x}\t" if r is not None else "?\t")
            w.write(f"{EXE_BASE + fo:#x}\t" if fo is not None else "\t")
            w.write(f"{h['kind']}\t{h['name']}\t{fn['new']}\t{det}\t{fn['group']}\t{h['status']}\t{st}\t"
                    f"{','.join(sorted(ref['kinds']))}\t{exe_name(r) if r is not None else ''}\t{','.join(sorted(ref['files']))[:120]}\n")
        for r in sorted(set(ours) - ours_seen):
            if not ours[r]["kinds"] & {"hook", "patch"}:
                continue
            fo = xs.pe.func_of(r)
            w.write(f"{EXE_BASE + r:#x}\t{EXE_BASE + fo:#x}\t" if fo is not None else f"{EXE_BASE + r:#x}\t\t")
            w.write(f"ours\t\t\t\t\t\tonly ours\t{','.join(sorted(ours[r]['kinds']))}\t{exe_name(r)}\t"
                    f"{','.join(sorted(ours[r]['files']))[:120]}\n")

    # ---- extension numbers: dll_log calls whose format names a number space, with constant args
    nums = defaultdict(lambda: {"msgs": [], "funcs": set(), "groups": set()})
    word = re.compile(r"\b(ops?|conds?|conditions?|timings?|filters?|subtype|EXF|who|keyword|qualifiers?|dest|zone|status|history)"
                      r"\s*(?:kinds?\s*)?(%[-+ 0#]*\d*l?[duxX]|\d{1,5}(?:\s*[/,]\s*\d{1,5})*)", re.I)
    spec = re.compile(r"%[-+ 0#]*(\*|\d+)?(?:\.\d+)?(?:hh|h|ll|l|z|I64)?([diuxXcsp%])")
    for ad, f in F.items():
        if f["group"] not in ("set_mechanics", "ext_ops_filters_conds", "worker_modules", "premium_vintage_rules", "cpu_ai"):
            continue
        code = f["code"]
        for m in re.finditer(r"\bdll_log\(", code):
            ar = call_args(code, m.end() - 1)
            if not ar or not ar[0].startswith('"'):
                continue
            fmt = re.sub(r'"\s*"', "", ar[0])[1:-1]
            specs = [s for s in spec.finditer(fmt) if s[2] != "%"]
            # map each %spec to its argument index (a '*' width eats one more)
            idx, pos = {}, 1
            for s in specs:
                if s[1] == "*":
                    pos += 1
                idx[s.start()] = pos
                pos += 1
            for wm in word.finditer(fmt):
                kind = NUM_WORDS.get(wm[1].lower(), wm[1].lower())
                val = wm[2]
                if val.startswith("%"):
                    i = idx.get(wm.start(2))
                    v = cint(ar[i]) if i is not None and i < len(ar) else None
                    vals = [v] if v is not None else []
                else:
                    vals = [int(x) for x in re.findall(r"\d+", val)]
                for v in vals:
                    if 0 < v < 100000:
                        e = nums[(kind, v)]
                        if len(e["msgs"]) < 3 and fmt not in e["msgs"]:
                            e["msgs"].append(fmt[:160])
                        e["funcs"].add(f["new"])
                        e["groups"].add(f["group"])
    readme_ctx = defaultdict(list)
    for rp in a.readmes:
        for line in rp.read_text(encoding="utf-8", errors="replace").splitlines():
            for wm in re.finditer(r"\b(op|cond|timing|EXF|who|keyword|filter|subtype)s?\s+(\d{1,5})", line, re.I):
                k = (NUM_WORDS.get(wm[1].lower(), wm[1].lower()), int(wm[2]))
                if len(readme_ctx[k]) < 2:
                    readme_ctx[k].append(f"{rp.parent.name}: " + line.strip()[:200])
    # numbers their changelogs name but no log line registers: find the functions that compare against them
    rule_groups = ("set_mechanics", "ext_ops_filters_conds", "worker_modules", "premium_vintage_rules")
    rule_code = [(f["new"], f["group"], f["code"]) for f in F.values() if f["group"] in rule_groups]
    for (kind, v), ctx in readme_ctx.items():
        if (kind, v) in nums or kind not in ("action", "condition", "event", "filter", "who", "keyword"):
            continue
        rx = re.compile(rf"(?:==|!=|case)\s*(?:{v}|{v:#x})\b(?!\.)")
        hit = [(n, g) for n, g, c in rule_code if rx.search(c)]
        e = nums[(kind, v)]
        e["msgs"].append("(README only; no DLL log line registers it" + ("" if hit else "; no compare found") + ")")
        e["funcs"] |= {n for n, _ in hit[:6]}
        e["groups"] |= {g for _, g in hit[:6]}
    ourn = our_numbers()
    with open(out / "ext_numbers.tsv", "w", encoding="utf-8", newline="\n") as w:
        w.write("kind\tnumber\tour_space\twhat_it_does (their log line)\tdll_functions\tsubsystem\treadme\tour_use\tclash\n")
        for (kind, v), e in sorted(nums.items(), key=lambda x: (x[0][0], x[0][1])):
            ou = sorted(ourn.get((kind, v), ()))
            readme_only = e["msgs"] and e["msgs"][0].startswith("(README only")
            # a README-only number is usually retail (both engines just use it); a registered one is their extension
            clash = ("both use (retail?)" if readme_only else "CLASH") if ou else ""
            w.write(f"{kind}\t{v}\t{kind if kind in ('action', 'event', 'condition', 'filter', 'status', 'history', 'keyword') else '-'}\t"
                    f"{' // '.join(e['msgs'])}\t{','.join(sorted(e['funcs']))[:200]}\t{','.join(sorted(e['groups']))}\t"
                    f"{' // '.join(readme_ctx.get((kind, v), []))}\t{', '.join(ou)[:160]}\t{clash}\n")

    # ---- new since the old DLL (strings only, no Ghidra)
    stats = {"dll": str(a.dll), "md5": md5(a.dll), "image_base": hex(ib), "functions": len(F),
             "decompile_failed": sum(1 for f in F.values() if "decompile failed" in f["code"][:200]),
             "named": sum(1 for f in F.values() if not f["new"].startswith("FUN_")),
             "groups": {g: len(v) for g, v in sorted(by.items())}, "aob_scans": len(aobs),
             "aob_status": Counter(h["status"].split(" (")[0].split(" to ")[0] for h in hooks if h["kind"].startswith("aob")),
             "hooks_rows": len(seen), "ext_numbers": len(nums),
             "clashes": sum(1 for k, e in nums.items() if ourn.get(k) and not e["msgs"][0].startswith("(README only")), "ini_keys": len({r[0] for r in ini_rows})}
    if a.old_dll and a.old_dll.exists():
        def strs(p):
            b = Path(p).read_bytes()
            return set(x.decode() for x in re.findall(rb"[\x20-\x7e]{6,}", b))
        so, sn = strs(a.old_dll), strs(a.dll)
        tg = lambda ss: {m for s in ss for m in TAG_RX.findall(s[:32]) if s.startswith("[")}
        to, tn = tg(so), tg(sn)
        ini_o = {s for s in so if re.fullmatch(r"[A-Z][A-Za-z0-9]{3,30}", s)}
        new_logs = sorted(s for s in sn - so if s.startswith("[") and TAG_RX.match(s))
        stats["new_tags"], stats["gone_tags"] = sorted(tn - to), sorted(to - tn)
        stats["new_ini_keys"] = sorted(r[0] for r in set(ini_rows) if r[0] not in ini_o)
        stats["new_log_lines"] = len(new_logs)
        (out / "new_since_old_dll.txt").write_text(
            f"old {a.old_dll} ({md5(a.old_dll)})\nnew {a.dll} ({md5(a.dll)})\n\nNEW TAGS: {' '.join(stats['new_tags'])}\n"
            f"GONE TAGS: {' '.join(stats['gone_tags'])}\nNEW INI KEYS: {' '.join(stats['new_ini_keys'])}\n\n"
            f"NEW LOG LINES ({len(new_logs)}):\n" + "\n".join(new_logs) + "\n", encoding="utf-8")
    (out / "stats.json").write_text(json.dumps(stats, indent=1, default=list), encoding="utf-8")
    print(json.dumps({k: v for k, v in stats.items() if k not in ("new_log_lines",)}, default=list)[:3000])


if __name__ == "__main__":
    main()
