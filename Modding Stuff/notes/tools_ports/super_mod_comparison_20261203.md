# Super mod pull + full reverse-engineering, 2026-12-03

User 2026-12-03: "tear apart" the updated Super mod (`F:\DD2 Super mod`, read-only), compare everything with ours, and put
all findings, organised, in `F:\DD2 Super Mod Data` (start page `README.md` there). Earlier pull:
`super_mod_comparison_20261113.md`.

## State pulled

- Data = **P22DB** patch (11-23) as installed. Installed `dinput8.dll` md5 4c30cd0d... = P22DB.
- **FIX54** (12-02) is NOT applied: 17 of its 21 tables are old in the install. The user said it was applied, but running
  `APPLY_FIX54.bat` from the copy in the game root runs P22DB's script, so it must be run from inside the FIX54 patch folder.
  We decompiled the FIX54 DLL from `changelog/FIX54_patch_20261202/` (md5 3327823b...).

## Rerun: one command

`Modding Stuff/tools/super_refresh.ps1` runs these steps:
1. keep the old pool + rebuild `carddb_super.pkl`
2. `super_extract.py --faces`
3. `super_extract_features.py`
4. `super_pool_compare.py`
5. `super_archive_diff.py` + `super_extract_ai.py`
6. `super_fixes.py`
7. `super_ai_explain.py --verify` (warns if their Lua AI changed)
8. `super_re_dll.py` (Ghidra headless, `H:\ghidra_super`, `re/SuperDllExport.java`) + `vgsim.super_tags`

"Ours" = `carddb_author.pkl` (author package + our tester pack) + `carddb.pkl` + set spec codes. Matching is by code.

## Findings

- **Pool:** 31,049 codes (2,154 new, 1,761 with changed rows). Ours and theirs share 15,000. 16,049 are only in Super
  (270 set folders), 488 only in ours.
- **Fixes:** all 326 (FIX4..FIX54) were checked against ours.
  - Confirmed: Koralia PR/0343 select value 16402 should be 16404 (commander, 1.8.43-T).
  - G-row bugs: G-BT14/048#1 Pulsar (event 21 -> 107), G-BT14/049#1, G-BT12/007#1 / S05#1 Sigma and G-BT12/077#1
    Dokukakuji (cond 250), G-BT14/007#2 / S02#2 Dragabyss (keyword 22).
  - Ports: FIX44-1 Legion heart pick, FIX11-1 mouse click on the AUTO-order popup, FIX42-1 heal for G guardian.
  - These were routed to the commander session on 2026-12-03.
- **Engine DLL:** `engine_dll/techniques.md` has the verdicts.
  - Port: A1 keyword 22 empty parameter (our gate opens 50-99 / 146-255, so our Ritual X rows are likely dead).
  - Port, we are exposed: B1 op 65 snapshot. Exe 0x1400B14A7 whitelists only ids 16200 / 16600.
  - Also port: B3 target recovery after 0x1400B1090, B4 mid-resolution ride (zone_insert hook), C2 Gtsf_Load trailer, C3
    emblems at 0x140382FDF / 0x14027E870 (clan 27 / nation 19), A2 multi-record AUTO dedupe at 0x140313A80.
  - 64 extension numbers clash with ours: 42 actions (ops 430-941), 19 timings, 3 filters.
- **Lua AI:** `cpu_ai/lua_explained/port_to_ours.md` ranks the rules.
  - Top 3: ride-keep, damage-budget take-or-guard, gdTrim.
  - Their gate (`AF_DeckFix`) skips the main AI for decks the AI file knows, so most rules never ran for their own CPUs.
  - Their archive Lua is identical to retail.
- **CPU:** 266 recipes (110 new, DD1 fighters at recipes 233-242).
  - Fighter numbers clash: theirs 48-55, ours start at 47.
  - Deck pool: 63 % Standard / 29 % Vintage buildable with our play pool by exact code.
  - `vgsim/data/super_decks.json` should be rebuilt (`vgsim.super_decks build`).

## Not done / risks

- `vgsim/super_ai.py` still has 11-15 DLL addresses. FIX54's row writer is `FUN_1e22413f0`. Card tags are static only.
- Nothing ran in game or vgsim; it is all static reading.
- Lua rules other than the top 10 were merged from 8 reader agents and not re-read. DLL techniques B1, B2 and A2 are
  partly inferred.
- After a new DLL, the hand-written `techniques.md`, `engine_dll/README.md` and `lua_explained` need a new read.

## FIX56 update (pulled 2026-12-04)

- The user applied FIX56 (built 12-03 19:19). The install is at FIX56: the archive has 163,414 entries, and dll md5 22197412.
  FIX56 contains FIX24..FIX55 (FIX54 included).
- `super_refresh.ps1` reran clean. The tools now read the installed patch label from `F:\DD2 Super mod\manifest.json`.
  The FIX54 overlay only applies over a P22DB install, and `super_fixes.py` reads the cumulative FIX56 README (with its
  duplicated FIX55 block deduped).
- Pool 31,153: 104 new (DZ-SS22 SEC/SP) and 664 with changed rows since 12-03. 16,153 only in Super. 292 CPU recipes
  (26 DZ-SS22 master decks). 11,862 deck lists.
- Engine: the C code is the same as FIX54's (4,277 functions, no new hooks / numbers / ini keys). Names carry the rva, which
  moved, so `engine_dll/fix54_to_fix56_names.tsv` maps them; techniques.md was moved over with it.
- Lua AI: about 600 new lines (Break Ride / Cross Ride overhaul, mostly Premium ride). The write-up was rebased onto FIX56
  and the new rules explained in `cpu_ai/lua_explained/changes_FIX56.md`.
- The FIX54 state as first extracted is kept in `changelog/FIX54_patch_20261202/as_extracted_20261203/`.
- Fixes vs ours: there is nothing new for vintage (the same-name vintage cards have other text). One G card to check:
  G-EB03/009 Ideal Ego Messiah, whose lock-from-hand cost should still draw + give +5000 (FIX55-3).
