# Switch port check (2026-11-10)

Source: user's own dump, `I:\Emulators\Emulators\Switch\Roms\Card Games\Dear Days 2`
(base 0100B6F01DAF6000, update v1.7.2 = 0100B6F01DAF6800 v1441792, 33 DLC).
Code extracted with SAK hactoolnet + Citron/SAK prod.keys; title key from the update's .tik.

## Findings
- Same game version as PC: both binaries carry "1.7.2" and the same 84 card_ability tables.
- Same codebase: ~4,700 identical strings (enum names, table paths, Lua hooks).
- Switch main = ARM64 (Clang), no symbols (610 mangled names, SDK imports only). PC = x64 MSVC.
- Engine (mods/shared/native/donor_bt10_111): 1,532 PC addresses, 1,452 in code across 765 functions, 80 data.
- Matching by unique shared strings (tools/switch_port_match.py): anchors 314 of 25,672 PC functions,
  but only 7 of the 765 engine functions (1% of addresses). Game logic has no strings.
- Data: 5 of 80 data addresses are tables found byte-identical on Switch; 21 are runtime globals.

## Meaning
Nearly every hook target would be found by hand (or with Ghidra + BinDiff/Diaphora cross-arch diffing),
then every detour rewritten for ARM64 (exlaunch-style, loaded via Atmosphere/emulator exefs mods).
The author's engine releases would have to be ported again each time. Estimate: months, not weeks.
Cheap route stays a PC handheld (Steam Deck: WINEDLLOVERRIDES="dinput8=n,b" %command%).

## Ghidra pass (same day)
Ghidra 12.1.3 headless (user's copy in E:\ReverseEngineering) on both builds; scripts and exports in
analysis/switch_port (Prep.java seeds Switch functions from BL targets, ExportFuncs.java dumps calls/consts/strings).
Matcher: tools/switch_port_propagate.py (string + constant seeds, then call-graph spreading), output matches.tsv.
- PC 21,333 functions, Switch 35,735. Matched 1,526 (7% of PC).
- Engine hook functions (Ghidra's bounds): 848, matched 84 (10%); 110 of 1,452 code addresses.
- Accuracy check: graph matches with strings on both sides agree 67 / disagree 7 (~90%).
- Reason it stays low: Clang on Switch inlines differently from MSVC, so call graphs diverge after a step or two.
Verdict unchanged: roughly 9 in 10 hooks are hand work. A BinDiff/Diaphora pass (IDA 9.1 is in E:\ReverseEngineering)
might add some, but would not change the order of magnitude.

## Data-only Switch build (same day): "DD2 Vintage Cards"
Tools in Modding Stuff/tools/switch_port: stock_check.py (which cards need no engine), name_parts.py (our parts 184+
in Japanese), xtx.py (PC DDS face -> Switch XTX), bake.py (build), verify.py (read back).
Output: Modding Stuff/output/switch/DD2 Vintage Cards/romfs/app (3.5 GB) + cards.txt, skipped_cards.json, verify.json.
- 1,095 of 1,552 vintage cards (15 vintage mods), 1,547 ability rows, 5,468 art files, all with DLC grant rows.
- Facts found: Switch 1.7.2 tables + comres table bundles are byte-identical to PC; the game reads cardinfo_new,
  card_text and dlc.tbb from comres/comres_table_pk.cmp (+ language/{en,zhch,zhtw}/comres/), stored uncompressed
  (COMP) on Switch; ability tables are standalone. Card art = 2NBF + XTX (RGBA8 block-linear, rows bottom first,
  LCD1-compressed): converting retail PC faces reproduces retail Switch files byte for byte.
- Name parts are card_text column 12 (data): written in Japanese (stock matching = Japanese part vs Japanese name),
  gaps filled. 19 parts have no Japanese spelling yet (184-191, 195-203, 280, 281): cards using them are skipped.
- Ability rows appended to vintage/card_ability_bt01.tbb: the game sorts the list after loading (retail tables are
  unsorted, lookups work; the loader sorts after its injection for the same reason).
- Cards come from DLC grant rows (dlc.tbb s0, DLC 1 for BT16+ that PC grants by save edit). Untested on Switch.
- Eden's own RomFS dump of this game is incomplete (no comres/, no language/en/table): bundles were built from the PC.
- hactoolnet --listromfs on base+update hung (>45 min CPU, no reads); not needed in the end.
- UNTESTED in an emulator. Install: Eden > right-click game > Open Mod Data Location, copy the "DD2 Vintage Cards"
  folder in (romfs inside). Atmosphere: sd:/atmosphere/contents/0100B6F01DAF6000/romfs.
- Not included: CPU decks, shop packs, filter tiles, our UI, choice labels (fight_ability_select), tokens.

## Engine order for a later code port (cards each code alone blocks, of the 457 skipped)
condition 1013 Legion (legion.c) 63; filter2 value 26 (triggers 32, conditions 15); action/event 908 BT17 21;
trigger scope 7/8 20; select zone 0x10064 11; 9 cards handled by id in loader/engine code.
293 of the 457 are blocked by a single code, so Legion first gives the most cards per hook.

## Packs in the shop (same day, user's choice: no retail slot given up)
bake.py HOST_PACK: BT10-17 -> BT01-08, EB06-10 -> EB01-05, EB11 -> BT09, EB12 -> VINTAGE-PR02, FC02 -> VINTAGE-PR03.
992 baked cards join the host's rate file (loose, table/shop/pack/rate/<CODE>/, identical on Switch) and pack_list
section (bundle member, deck-builder filter). Each rarity group keeps its retail total weight, split evenly over host +
our cards: per-rarity pull odds are retail (verify.py checks), single cards get rarer. Installed in Eden 2026-11-10.
Selling NEW packs needs the engine (56 fixed rate-file slots), as on PC.

## Legion on Switch: started 2026-11-10
- PC Legion = D-Legion system (~88 addresses, ~25 hooks: attach, power while attacking, stand/rest, mate to soul,
  vanguard zone queries, layout) + generic hooks for new events (disp 0x1402d5280), conditions, actions (0x1402f5140).
- Switch condition dispatcher = 0x322a70 (kind = 5th arg w4, sxth; `cmp w9,#0x16b; b.hi 0x324cc0` = default branch).
  Action dispatcher: no plain `cmp #0x1a6` on Switch; find next.
- exlaunch cloned to Modding Stuff/switch_codemod/exlaunch (f9f4b0d); needs devkitPro devkitA64 (GUI installer, the
  silent /S switch installs nothing). Game title id 0100B6F01DAF6000 for config.mk; npdm from exefs/main.npdm.

## Code mod step 1: exlaunch hook built + installed (2026-11-10)
- devkitPro: the GUI installer left out gcc; added with `pacman -S devkitA64 devkita64-gcc devkita64-newlib devkita64-rules switch-dev` (msys2 bash in C:\devkitPro). GCC 16.1.
- Project: Modding Stuff/switch_codemod/exlaunch (config.mk PROGRAM_ID 0100b6f01daf6000, CXX_FLAGS -Wno-error=non-c-typedef-for-linkage;
  config.json = the game's own npdm values + services, all syscalls, keys renamed title_id -> program_id for the new npdmtool).
- BUILD ONLY WITH `bash -l "Modding Stuff/switch_codemod/build.sh"` from devkitPro's msys2 bash: exlaunch makefiles break on spaces
  in the path (make recursed forever and spawned hundreds of make.exe; a junction does not help). The script builds in /tmp/dd2mod_build.
- exlaunch change: nn::ro::detail::g_LookupGlobalManualFunctionPointer is not exported by this game -> weak + guarded (rtld.hpp, ModuleObject.cpp).
- source/program/main.cpp: trampoline on the condition dispatcher 0x322a70 (checks first word 0xd10203ff = 1.7.2 only), signature
  (ctx, a2, a3, a4, u16 kind, sel, subj, int count, u16 cmp on stack) confirmed from the wrapper 0x322a30 (= PC). Logs first call + each
  new kind to sd:/dd2mod/dd2mod.log (Eden: %APPDATA%\eden\sdmc\dd2mod\dd2mod.log); kind 1013 returns 0 (stub).
- Installed: %APPDATA%\eden\load\0100B6F01DAF6000\DD2 Code Mod\exefs\{subsdk9, main.npdm}. NOT launched yet.
- Next: user launches + plays a fight -> read the log. Then D-Legion state (FC_LINKS, vanguard record) offsets on Switch, cond 1013/1066, events 483/908.
- 2026-11-10 17:03 USER-CONFIRMED: hook live in Eden. dd2mod.log: "condition hook live (first call, kind 5)"; SD mount works; game ran a fight with it.
  Only kind 5 was asked in that fight. Pipeline proven: exlaunch subsdk9 + main.npdm in Eden load/<tid>/<mod>/exefs.

## Speed add-on "DD2 Speed 90" (2026-11-10, user asked before Legion)
- Switch retail scene_setting.json (romfs/app, loose MessagePack): updateTargetFps 60, drawTargetFps 30 (PC 60/60).
- tools/switch_port/speed.py -> output/switch/DD2 Speed 90 (update 90 = PC Refresh Rate 90 = 1.5x speed, draw 60); installed as Eden
  add-on load/0100B6F01DAF6000/DD2 Speed 90. Data only. Untested. If Eden stutters: rerun with draw 30 (`speed.py src out 90 30`).
- Legion port PAUSED here: D-Legion core is ~25 hooks incl. ~40 PC call-site addresses (vgdd2_engine.c 1930-2760) to locate on Switch.

## Legion port: Switch 1.7.2 addresses (2026-11-10, found by hand + tools/switch_port/{xdis,align_cases,propagate_calls,vtables}.py)
Card / record (0xB98) / act (+0x110 state, +0x114 next, +0x11C switching, +0x120 frames in state, +0x14C/+0x158 cards) / game
(+0x620 fighter slots *0x38, +0x6A8, +0x33DC turn) offsets = PC. FIGHTER differs: zones at +0x9A48 (PC +0x9A50).
| what | PC | Switch |
|---|---|---|
| game ptr global | 0x140bfd3f0 | main+0x1996b10 (GOT 0x1257798) |
| condition dispatcher (ctx,a2,a3,a4,kind,sel,subj,count,cmp) | 0x1402e3410 | 0x322a70 |
| effect dispatcher (x,a,b,c,row,eff,targets,addl); kind-1 jump table | 0x1402f5140 | 0x3388b0 (case 263 attach -> 0x336f70) |
| trigger dispatcher (self,trig,ev,extra,list) | 0x1402d5280 | 0x310760 |
| subj_this_card | 0x1402d7920 | 0x314d20 |
| fire_event (player, ev, rec) / fire_event_src | 0x140313080 / 0x140312ed0 | 0x34bd90 / 0x34c990 |
| rec_init (rec, card) | 0x140119920 | 0x1070d4 |
| vanguard_placed_events | 0x140315b80 | 0x34f210 |
| vanguard_of(fighter) (zone 0 = VC) | 0x140135ed0 | 0x125ee0 |
| fighter_of(slot) | 0x1400549b0 | 0x85d28 (often inlined) |
| card_stand / card_rest | 0x1401197f0 / 0x140119780 | 0x1034d4 / 0x1034e4 |
| is_rearguard(rec) | 0x14011a2a0 | 0x107e0c |
| trigger card gate(rec) | 0x14011a3f0 | 0x107fcc |
| status value(entry) (kind 141 -> card_power) | 0x140112140 | 0xfd4b8 |
| card_power | 0x1401173e0 | 0x102cd0 |
| battle_attacker(battle, check) | 0x14014df00 | 0x1482f4 |
| card_owner | 0x140117590 | inlined (FC_PLAYER, dominated 0x1000 -> other) |
| attach act update (vtable 0x11d57e8, last slot) | 0x1400e2a80 | 0xc2630 |
| unattach act update (vtable 0x11d5938) state 3 = move (+0x278 card, +0xD40 dest), state 1 dest array +0x180 | 0x1400e2ff0 | 0xc3340 |
| status append executor (+0x1A0 card, +0x1B4/+0x1C0 records) | 0x14032ae00 | 0x367170 |
| end phase: collect attached units (rec in x0, `tbz w8,#5` = attached) | 0x1400da49c | inline at 0xb79d4 (clear W8 bit 5 = skip) |
Not found yet: query zone check 0x14011bee0 (mate as VC for selections), anim_mgr / zone_views_refresh (mate visual),
attack event re-fire sites. Switch vtables have no RTTI; act vtables end with 0x9f648 (set next state) + update.

## Legion on Switch, first version (2026-11-10 17:30)
- switch_codemod/exlaunch/source/program/legion.cpp (+ legion.hpp, main.cpp calls InstallLegion + LegionCondition): PC D-Legion core +
  legion.c ported: actions 441 (attach via the game's 263, rear-guard gate opened) / 442, conditions 1006 / 1007 / 1013 / 1066, events
  483 / 908 (trigger dispatcher), mate statuses 141/142 marked DL_END after the status append, mate's granted abilities dropped,
  legion power while the leader attacks (status value 141), stand/rest together, mate to soul with its leader (unattach update,
  states 1 + 3), mate not collected at end phase (inline hook clears W8 bit 5 at 0xb79d4), mate's own AUTO abilities (trigger gate).
- NOT ported: mate as a vanguard for selections (query zone check), attack events again for the mate, mate view refresh, domination.
- Logs on the first condition call: game ptr, turn (+0x33DC), turn player, phase -> checks the game offsets.
- Cards: stock_check.CODE_MOD marks those codes supported; Legion seals {i:54}-{i:58} become "[LEGION 20000]" etc. text on Switch
  (stock_check.LEGION_SEALS, bake.game_text). 162 more cards pass (93 by codes, the rest by the seal text).
- Installed: DD2 Code Mod subsdk9 (67570 bytes) 17:29. Card rebuild running. Untested in game.
- 17:50 CRASH at boot (user): Eden itself died (Windows: eden.exe 0xc0000005 at offset 0x6348b8), log cut 6.4 s in, right after
  the system fonts, before the point where exlaunch's "Inspecting memory layout" and LayeredFS lines came in the good run.
  Two changes went in together (Legion subsdk9 17:29 + 1,257-card romfs 17:49): not yet known which. New romfs looks clean
  (6305 files, none empty, max path 61, no case clashes). All 13 hook targets start with plain prologue code (b80d4 tbz relocated).
  Next: user boots with "DD2 Code Mod" unticked -> boots = code mod, else = data.
- 18:00 Boot crash FIXED by installing the Legion hooks from the first condition call (title / fight) instead of exl_main.
  (Installing 11 hooks at module start took Eden down; cause not pinned. The per-step log lines did not appear although the
  strings are in the binary and the hooks work: unexplained, diagnostic only.)
- 18:05 FIRST LEGION ON SWITCH WORKS (user): log "D-Legion used by card 17805 / attaching 17819 / mate placed / events 483, 908";
  game offsets confirmed (turn 1, player 1, phase 3). Bug: mate invisible = the PC v4 bug -> ported the show-mate refresh:
  anim_mgr 0x9f508 (PC 0x1400c51e0) + zone_views_refresh 0x38d060 (PC 0x14034af80) at attach state >= 2. Installed 18:19, untested.

## Legion freeze at end of turn: OPEN (18:46 trace build installed)
- User 18:34: Legion worked (log: attach, mate shown, placed, events 483/908), then the game froze when the turn ended.
- Cause: exlaunch hooks out of B range write 5 words (NOP+LDR X17+BR+quad when target+8 is not 8-aligned).
  card_stand 0x1034d4 / card_rest 0x1034e4 are 4 instructions each, back to back, and the "flag 2" setter 0x1034f4
  (17 callers) comes right after. The rest hook cut the stand hook's address literal, and its quad overwrote 0x1034f4.
- Fix (legion.cpp jump4): both get an exact 16-byte absolute jump (movz/movk/movk x17 + br x17, address < 2^48) to
  stand_cb / rest_cb. No trampoline needed. The other 9 Legion targets have no branches into their first 5 words.
- RULE for every Switch hook: check the target is >= 5 words AND that nothing branches into entry+4..+16 (the PC-style
  `cmp; b.ls +16` accessors do). Otherwise use jump4.
- Installed: Legion-only build (no shop code) in Eden DD2 Code Mod/exefs 18:41; previous subsdk9 kept as
  switch_codemod/subsdk9_before_standfix_1819.bak. Built in I:\tmp_dd2_legionfix (scratch copy; can be deleted).
- 18:45 CORRECTION: Eden loads rtld, main, subsdk9, sdk in that order (eden_log), so subsdk9 is within B range of main:
  REPLACE hooks were most likely written as a single B, so the stand/rest clobbering probably did NOT happen. jump4 stays
  (correct either way); the freeze cause is still unknown.
- 18:46 trace build (Legion only) installed: dd2mod.log gets "trace:" lines for turn/player/phase changes (from every
  condition call), attach act states, unattach act states, end-phase mate skip, stand/rest with partner, mate gate.
  Cap 300 lines (g_logs). The last trace line before a freeze names the step. Not yet ported from PC (none should
  freeze): field layout centring, query zone check (DL zone mark), mate attack events again, domination, legiondrive.

## Standard cards + new shop packs (2026-11-10 evening; user's choices: real new packs, customs in, add-on renamed)
- Add-on renamed "DD2 Mod Cards" (output/switch/DD2 Mod Cards; Eden load/0100B6F01DAF6000/DD2 Mod Cards; old "DD2 Vintage Cards" removed).
- bake.py default mods = vintage_* + STANDARD (dzbt09 dzbt10 dzbt11 dzbt12 dzlbt02 pr customs): 2,039 cards (standard 748 of 1,470
  + customs 34 of 44 + vintage 1,257), 10,187 art files, no id clashes. Standard blockers: ids handled in loader/engine code 111,
  text without ability rows 34, conditions 1000 / 1124, action 502, zone 524373, icons 50 / 52, name parts 184/185/280 (no Japanese).
- Packs (bake.py SHOP_PACKS, own supply rows, PC data re-indexed; no filter hook on Switch so rows <= 63, sold before filter-only):
  56 DZ-BT09 69 cards, 57 DZ-BT10 132, 58 DZ-BT11 117, 59 DZ-BT12 137, 60 DZ-LBT02 95 = SOLD (300 VP, tab 4; DZ-LBT02 tab 5);
  61 D-PR-2025 196 + 62 CUSTOM 34 = deck-builder filter tiles only (as PC; no pack art exists for them). Rate files = PC's filtered to
  baked cards (both sections non-empty, asserted), featured cards swapped for baked ones, names in 4 languages (zh = en), logo +
  list-pack art converted to XTX on DZ-BT08's Switch templates. verify.py checks all of it: problems none.
- Code mod shop.cpp (port of PC "extra shop booster packs v8"): ONE boot hook (trampoline on the shop builder 0x259328) installs on
  the first shop visit: inline hook on the loader call 0x2593a0 (extra rate paths, 57+n), rate row 0x2596ec, section count 0x259770
  (message callers return to 0x261b5c / 0x261bb8), shop_buy row0 0x2597c0 / row 0x2597d0 / count 0x259800 (virtual rows), using
  ctl_row 0x2f3978, ctl_count 0x2f3908, table_row 0x2a4a50, table_count 0x2a4a90, ShopRes global main+0x19fa1c0. First words of
  all targets checked (else no shop hooks). Hook lengths: all targets take 4 words (target+8 aligned) except 0x2596ec (5 of 6).
  Log lines "dd2mod: shop hooks installing/installed" and "shop: N extra pack(s)". Without the code mod rows 56-62 are filter tiles only.
- Installed 2026-11-10 19:15 (subsdk9 72,079 bytes, includes the Legion jump4 fix + trace). UNTESTED in game.

## Speed 120 + cross-play check (2026-11-10 19:56)
- "DD2 Speed 120" add-on (speed.py ... 120 120: logic 120 = 2x speed, draw 120) installed in Eden next to "DD2 Speed 90".
  Enable only ONE speed add-on (both write scene_setting.json). Untested; Eden may need its frame limiter off to draw 120.
- Cross-play with Steam: NOT feasible. Switch main has the NPLN online stack (386 strings) + LDN, no Steam; PC uses
  SteamNetworking / Steam lobbies. A bridge would mean a PC relay acting as a Steam client plus reversing both games' fight
  protocols, on top of Eden not reaching Nintendo's servers. Months of work, so not started.

## PC mod extras on Switch (2026-11-10 ~20:30, all untested in game)
- Lua AI: all 276 retail lua/*.bla are byte-identical PC <-> Switch. "DD2 Trained AI" add-on = mods/shared/resources/lua/fight_ai
  (126 trained retail overrides + our 0099 + var_0099) as romfs/app/lua/fight_ai. 0099's log uses `io and io.open`
  (no log on Switch). Own CPU AI per deck (6000+recipe) and Updated_Fighters versions need the engine (AI exists check, CPU list).
- Text: bake.py SHARED_TEXT copies the PC shared mod's common.mbb (4 languages, fighter names), fight_ability_select
  .tbb/.mbb (choice labels our rows use), en fight_common_msg and tutorial into DD2 Mod Cards (bundle members or loose).
  Not keyassign (PC keys), ng_word, fight_room (lobby). Rebaked --skip-art, verify clean, synced.
- "DD2 DD1 Fight Music" add-on: tools/switch_port/dd1music.py + dspenc.c/.exe (MSVC 2022 Professional vcvars64): the 18 DD1
  WAVs -> 25 BGM_*.dspadpcm.bfstm (fightmusic.c map; FIGHT4 = DD1 FIGHT1, track 3 = DD1 track 2), volume 56 %, loop
  moved to a 14336-sample block boundary like retail (original loop points stored too), k-means DSP coefficients,
  SNR 30-47 dB (--check). Switch music = BFSTM v0.6.4 DSP-ADPCM 44.1 kHz in romfs/app/sound (+ VG3.bfsar). Many base-game
  BGM files in Eden's dump are 5760-byte mono placeholders (the music is in the update), so every track uses FIGHT1's
  stereo looping layout; if a track stays silent / errors, the BFSAR's stream info probably wants another channel count.
  Header field +76 of stream info (a checksum, not matched by crc32 of any part) written as 0.
- Still PC only (need the code mod, big): Fight Music OPTION (the add-on replaces instead), FPS option rows (the Speed
  add-ons replace it), deck library / unlimited decks (PC draws its UI with D3D11), fan fighters (art -> XTX, tables, ~9
  hooks; voices would need BFSAR/BWAV work), CPU versions, replays, private hands, etc.

## Fan fighters 47-57 on Switch (2026-11-10 ~21:00, untested)
Data: tools/switch_port/fighters.py, called by bake.py (inside DD2 Mod Cards: 3 of the tables are comres bundle members,
and the navigator table without the art + sheet would crash). Art: 6 files per fighter from mods/fighters assets
(portrait bundle ui/adv/chf, cut-in body / face + HUD face bundles, chr_acce tile, vs_char) + the fighters mod's
fightmenu sheet (navigator sprites 0xB8 + id with no bound: the retail sheet is too short). xtx.to_switch_pages = any page
count, 16-bit pages expanded to RGBA8; retail PC card faces AND a retail PC portrait bundle convert to the retail Switch
files byte for byte. 2NBF: u32 count, u32 header size (16-aligned), 0x10, per page name[0x80] + u64 offset + u32 exact
size, pages 16-aligned. Tables: fighters mod's fighters_note (minus 61), achievement (fan rows keep index id-1, recipe ids
zeroed, vintage fan CPU rows dropped: Switch has only retail CPU decks), chara_color, fight_voice (loose), common.mbb x4
(shared + names). No voices (Switch voices are inside VG3.bfsar; snddata_win.tbb identical PC/Switch, names resolved in
the bfsar), so the fighters mod's snddata_win is NOT used.
Code: switch_codemod fighters.cpp (+ patch.hpp Jump4 / Write32, shared with legion.cpp). Boot: one trampoline on the
path builder; first call: if contents:/app/ui/adv/chf/47/ch_47_pk.cmp opens -> on. Switch 1.7.2 addresses:
| what | PC | Switch |
|---|---|---|
| character path builder (?, req{+4 kind, +8 id, +0x10/+0x50/+0x90 paths 0x40 each}) | 0x14006c560 | 0x288844 (trampoline: kind 0 -> ui/adv/chf) |
| portrait offsets (?, id<=57, set 0/2 = A, 1 = B) tables A 0xdbe758 / B 0xdbe928 | 0x14006af10 | 0x3d37c (Jump4) |
| cut-in scale 240 (?, id<=46, kind 1 = table else 1.0) table 0xdbeaf8 | 0x14006b240 | 0x3d3c8 (Jump4) |
| cut-in offset 360 / scale 4d0 / offset 580 / scale 6f0 (id<=46), tables 0xdbebb4 / 0xdbed2c / 0xdbede8 / 0xdbef60 | 0x14006b360 / 4d0 / 580 / 6f0 | 0x3dbe4 / 0x3dc08 / 0x3dc24 / 0x3dc48 (Jump4) |
| deck Fighter list count `mov w0, #47` | 0x1401c84d9 | 0x1e6994 (-> 58) |
| accessory unlock (self, kind, index); kind 7 -> character unlock 0x1e85bc | 0x1401c8ef0 | 0x1e699c (trampoline) |
| fight voice base table (58 u32, -1 = no voice; readers 0x16b688, 0x16bbf0) | stack table in 0x14016c4b0 | 0xdc6850 (47-57 -> -1) |
| menu voice table (58 u32, 47-57 = 0x10001f0 char 1) | 0x140bcd2d0 | main+0x197a850 (left as is) |
| RomFS mount | | "contents:/app/..." |
Not ported: navpic.c (pictures: fan navigators show whatever sprite 0xB8+id is in the fighters' sheet), CPU opponents,
fighters 58+ (Reverse Kai 61 needs navlimit.c), voices, Updated_Fighters versions.
Deck limit idea for Switch (not built): deck banks swapped by a button combo (PC's library UI is D3D11 drawing);
deck save code around 0x308000-0x30a000 (0xea60 = 100 slots x 0x258, as PC).
- 2026-11-10: user said skip the deck limit (deck banks) for now.

## Fighters round 2 (2026-11-10 22:02, INSTALLED, untested)
- Reverse Kai 61 in: navigator rows 1-57 + 61 = 58 = the game's list size (PC navlimit.c is only needed for 59+).
  Code: Fans {61, layout 1}, deck Fighter count 62 (58-60 have no row: unlock fails), inline hook 0x16b698 (cmn w8,#1
  after the fight voice table read, w0 = character): fan 58+ -> w8 = -1 (no voice instead of character 1's).
- Navigator pictures (PC navpic.c): the 5 Switch sites computing w3 = 0xB8 + character before the sprite draw 0x41dd20
  (sheet x2): 0x20f554 / 0x21fda8 / 0x230090 / 0x239a68 / 0x248d50; inline hooks on the next instruction
  (0x20f558 0x21fdac 0x230094 0x239a6c 0x248d54) remap 47 -> 0xF1, 57 -> 0xF2, 61 -> 0xF6 (the fighters' sheet: 0xE8-0xF0
  are 48-56's own pictures, 0xE7 is another sprite).
- CPU opponents: fighters.cpu_recipes adds the PC shared deck_recipe rows 247 (Chrono, AI 98), 170 (Ren), 173 / 292 / 296
  (Misaki), 290 / 291 (Reverse Kai) to the retail tables (bundle members); cards the Switch build lacks get stand-ins of
  the same card type / grade / trigger power from the deck (else same clan from the master), also in the recipe row's
  shown / first vanguard / ride fields (stand-ins printed by bake). CPU list rows keep only those recipes. Our AI 0099 +
  var_0099 moved from DD2 Trained AI into DD2 Mod Cards (vintage CPUs on retail 0099 hang on a stand trigger).
- Still missing: fighter voices (VG3.bfsar), characters 58-60.

## More cards without new engine code (2026-11-10 ~22:30): 2,039 -> 2,323 pass stock_check
stock_check.fields was stricter than the stock game:
- filter VALUES are data for comparison filters (VALUE_FILTERS: card id, unit kind, order type/category, race, header
  keyword (generic marker), card kind, nation, clan, trigger type, grade / power compares); name parts (2/15/33) only
  when the part has a Japanese spelling. Filter type fields carry flag bits (0x10000 / 0x20000): checked as
  'filter type' (low 16) + 'filter flags' across all slots (one filter routine; retail mixes types and flags freely).
- circle2 takes circle's place codes; header keywords > 34 (ours, e.g. 40 Happy Toys) are labels only.
- name_parts.JAPANESE_EXTRA: Japanese spellings for 18 of the 19 parts the engine header lacked, read off the cards'
  Japanese names and checked to match the same cards (Paradise = 楽園: 2 English-only "Paradise" names are other words
  in Japanese). 200 Baphormedes still none.
- The 129 "handled in loader/engine code" cards are mostly real: dd2_modloader.cpp has per-card code (print families,
  special cases) for the author's DZ-BT09 etc. Porting those = per card.
Greedy next (after the above): triggers.scope 7/8, conditions.zone 524373 / 131219 / 196626 / 7929856 / 2097153 /
65543, selects.zone 65636 (0x10064), conditions.kind 1009, effects.action 454, icons 50/52 (text only).

## Shop freeze (user, 2026-11-10 22:24): OPEN, diagnostic build 22:40 installed
- dd2mod.log ended at "shop hooks installed"; the loader hook's "shop: N extra pack(s)" line never came.
  Checked and fine: rate path format (Switch uses the same "table/shop/pack/rate/%s/rate_%s.tbb"), 57-entry layout
  (entry 56 = shop_msg at +0x4338), CtlCount / CtlRow bound-check sections (+0xcc), loader 0x2f2bd4 = PC shape,
  shop_buy row 28 bytes, all rate files + ListPack / LogoPack art present in DD2 Mod Cards, exlaunch far-BL fix-up.
- Found on the way: exlaunch trampoline pool JitSize 0x1000 = 20 slots of 200 bytes, and boot 3 + fighters 7 + shop 1 +
  Legion 9 = 20 (its bound check `i > HookMax` is off by one): JitSize -> 0x4000.
- Diagnostic build logs "shop step ..." once per step (loader args, rate row, section count, shop_buy count) and
  "shop first visit"; an empty sd:/dd2mod/no_shop (Eden: %APPDATA%\eden\sdmc\dd2mod\no_shop) turns the shop packs off.
- CPU list plates (user screenshot): Ren / Misaki right, Chrono had a white box (0xE7 is a game composite with a plain
  white part), Reverse Kai none (0xF5 empty). The fighters' sheet page fightmenuface_fan: rect 0 Misaki, 1.. = 48..
  So the earlier 47->0xF1 / 57->0xF2 / 61->0xF6 remap was wrong for this sheet: now only 47 -> -1 (no picture).
  Chrono / Reverse Kai plates would need new sprites (tools/mod_pipeline/make_cpu_plate.py).
- 22:43 log: "shop step loader args (57, 0)" + "shop: 5 extra pack(s)" then nothing: the thread stalled inside / right at
  the end of the exlaunch INLINE hook on the loader call (the next LogLine, two register stores later, never came).
  Legion's end-phase freeze site was also an inline hook. Since 22:56 NO inline hooks are used:
  * shop: the loader call 0x2593a0 is a plain `bl ShopLoader` (copies paths, appends rate files, calls 0x2f2bd4).
  * Legion end phase 0xb79d4 (`tbz w8,#5,0xb79a4`) -> `bl dd2_endphase_stub` (asm: saves x0-x18 + x30, C
    dd2_endphase_w8, restores, does the tbz itself via dd2_endphase_skip = main+0xb79a4). Function saves x30, no x16/x30 use.
  * fighters: voice site 0x16b698 + the 5 picture sites (the `add w3, wN, #0xb8/#0xb9` themselves) -> bl asm stubs that
    redo the add and remap 47->0xF1, 57->0xF2, 61->0xF6 (CORRECT for the fighters' sheet: rect 0 = Chrono, rect 10 =
    Misaki, rect 11 = Reverse Kai; the user's "Misaki" plate showed Chrono = no remap had run).
  * fighters now install at BOOT (the CPU list / deck screens come before any character art load, so the lazy install
    never ran): 2 trampolines + Jump4 x6 + count + voice table + 6 BL patches; the add-on check runs on the first fan()
    question (s_On -1 = unchecked). patch.hpp Bl() helper.
- Bake 22:51: 2,344 cards (stock_check fixes), verify clean, synced 22:57+.
- 2026-11-11: boot CRASH with the 22:56 build (Eden log stops after the system fonts, like 2026-11-10 17:50): the fighters'
  patches went in from exl_main. Now (06:32) exl_main installs only 3 trampolines (condition dispatcher, shop builder,
  table row count 0x2a4a90); the fighters' patches go in on the first table count call (FightersTrigger). RULE: nothing
  beyond single trampolines in exl_main.
- 23:10 log before that crash: the shop got past the loader (shop_buy count with 5 extra packs = 61 rows, section count)
  with the plain-BL ShopLoader: the inline hook was the shop stall.

## Vintage sets as own shop packs + trial decks (2026-11-11 morning)
User: "all the modded vintage packs and tds are still missing" (screenshot: VG-BT tab = retail BT01-BT09 only).
- bake.SHOP_PACKS: 5 standard + 16 vintage sold (rows 56-76: DZ-BT09..DZ-LBT02, BT10..BT17, EB06..EB12, FC02; PC prices /
  tabs 200 VP tab 9 BT, tab 10 EB/FC) + filter tiles D-PR-2025 77, CUSTOM 78. shop.cpp Extra = the 21 sold, same order.
  HOST_PACK / merge_rates REMOVED (retail boosters back to retail odds; stale merged rate files deleted from the output).
- Trial decks (VG-TD tab 5): PC shared supply sec 1 / shop_buy sec 1 rows 30+ (TD08-TD17, 9 decks), names in
  supply_list.mbb sections 2 / 3 by deck index, box art ui/supply/trial_deck_language/<code>_deck.tpc from the vintage
  mods' assets. Deck index = 100 + recipe ROW: fighters.cpu_recipes now keeps the PC recipe tables ROW FOR ROW (every
  non-retail recipe with stand-ins for cards the Switch build lacks). verify.py checks deck index -> recipe row -> id.
- Rows 64+ (and the deck-builder filter): the game keeps one u64 per filter category, so tiles 64-78 toggle the next
  category's bits (wrong filtering, no crash) until PC packfilter.c is ported. On Switch the filter constructor is inlined
  (0x210854, 0x3bf44c, 0x3c5ffc); test / set / reset not located yet.
- PC data bug found: on PC TD12 / TD14 / TD17 / TD13 sit one row off their deck index (Ren's CPU recipe 170 was inserted
  after TD11), so their shop PREVIEW shows another deck (buying uses the id and is right). Switch: fighters.place_trial_decks
  reorders the vintage recipe rows (only the preview reads by row). Not fixed on PC.
- Bake 07:25: 2,344 cards, 21 sold packs + 2 tiles, 9 trial decks (18 box art files), verify: problems none.
- 2026-11-11: USER-CONFIRMED: vintage packs + trial decks show up and work in the Switch shop (Eden).

## More cards, 2026-11-11: 2,344 -> 2,485 pass stock_check (no new engine code)
- triggers.scope: never read by the game (memory vgdd2-engine-triggers: trigger card/scope/index unread) -> data.
- zones (conditions/selects/costs .zone, effects.target_zone): (high << 16) | low, each half decoded on its own
  (zone_high_resolve / low qualifier 0x1400b5f50) -> checked as 'zone high' + 'zone low' against retail halves.
  Our engine's own halves (e.g. low 0xF6 namesel.c, high 0xFD) are not in retail, so those cards stay out.
- Left (real engine codes, greedy): conditions.kind 1020 / 1009 / 1000 / 1124, effects.action 454 / 458 / 502,
  triggers.event 590 etc., costs.place 62, conditions.subject. Bake 2026-11-11 ~08:00 running.

## Engine port: zone lows + Stray Garden (2026-11-11 ~08:20): 2,485 -> 2,526 pass stock_check
- 08:03 bake had exited without writing (cards.txt still the 07:25 2,344 list; it sat at 16 GB). Rebake started 08:22.
- Zone lows are the game's own code: the low-qualifier switch (PC 0x1400b5f50 jump table +0xb83fc; Switch 0x88230, u16
  table 0xdc0f34, base 0x88280, default 0x88f50) has a case for every value 2..0xA4 except 0x18 0x1A 0x24 0x25 0x69 on
  BOTH builds. stock_check.ZONE_LOW_CASES accepts them (e.g. 0x64-0x66 locked cards: BT14/BT15/FC02 promos, 13 cards).
- stock_check.NOT_IN_CODE: 12701 13628 13668 13669 17093 18101 are named only in engine self-tests / fixtures (or
  18101 Mujinlord only as what another card's count looks for). Together +22 cards, no code.
- world.cpp (PC v10.6.6 Stray Garden): action 445 -> status 495 via the generic status case, conditions 1009 / 1010 /
  1011 (your turn) / 1012 (intercepted). +19 cards. Switch 1.7.2 addresses:
| what | PC | Switch |
|---|---|---|
| status_of_effect (action -> status; Jump4 replaced, bound + 445 -> 495) | 0x1402f6460 | 0x330160 (first word 0xb40000a0) |
| action -> status table (0x1A7 s32, byte-identical) | 0x140802920 | 0xdfc068 |
| generic status case (x, a, targets, records) = dispatcher case 34 | 0x1402f9c30 | 0x3326b0 |
| effect dispatcher action jump table (u16, base 0x338904) | | 0xdfbd1a |
| status_has (list, kind, card, filtered) | 0x140112a30 | 0xfdea0 |
| player card list (fighter -> player card +0x68) | fighter +0x9A18 | 0x126a6c: fighter +0x9A10 |
  Hooks: none new (Jump4 + the existing EffHook / CondHook). InstallWorld runs from the first condition call after
  InstallLegion. Log lines "dd2mod: Stray Garden installed", "Stray Garden: action 445 applied".
- stock_check.CODE_MOD now also lists cond_kind (effects / selects) for the code-mod conditions.
- Code mod installed 08:20 (subsdk9 79,376; previous kept as switch_codemod/subsdk9_before_world_1111.bak). UNTESTED.
- Next (greedy, after these): Mental Pollution (action 430 / status 494, conditions 1020-1022, filter 100 via pair
  builder / criterion eval / record pair hooks, event 470 from the status append hook already hooked at 0x367170):
  6 more alone; action 454 [EB] reduction (cost setup hook) 9; costs.place 62 6; zone high 94 6; condition 1002 5.
- 09:14 bake done: 2,526 cards, 12,620 art files, verify "problems: none" / "pack / deck problems: none"; synced 09:23 to
  F:\eden\load\0100B6F01DAF6000\DD2 Mod Cards (Eden data moved to F:\eden 2026-11-11, %APPDATA%\eden = junction).
- Eden v0.2.1 graphics set by request (qt-config.ini [Renderer], backup .bak_before_gfx): resolution_setup 6 (2x),
  use_vsync 1 (Mailbox, lets the Speed add-ons run past 60), async shaders on, max_anisotropy 5 (16x), gpu_accuracy 2 (High).
- 2026-11-11 ~10:40: Eden now PORTABLE (user-confirmed): F:\eden\eden.exe + F:\eden\user. Add-ons go to F:\eden\user\load\0100B6F01DAF6000, code-mod log F:\eden\user\sdmc\dd2mod\dd2mod.log. (Claude app writes under AppData are MSIX-redirected; never use %APPDATA%\eden paths.)

## 2026-11-11 DLC state
2026-11-11 user fixed DLC themselves: DD2 folder = base only + Updates\v1.7.2 (old v1.4 update in Recycle Bin); DLC installed to NAND (stable 60 / nightly 75 registered). Nightly game folders now = stable (Roms, Card Games DEEP, Pokemon); _nightly_dd2 removed. Old DLC dumps were 13,312 bytes short each (nsp_keygen.py in that session's scratchpad).

## Options picked on Switch (2026-11-11 15:45): action 502 / condition 1124
- picks.cpp (+ picks.hpp): port of PC dzbt11_e3.c b3_remember_picks / b3_picked. Choice result list = hist (game+0x6B0)
  +0x1974 count / +0x1980 dword array: SAME offsets as PC (Switch kind 18 case 0x322ca0 reads +0xD80+0xBF4 / +0xC00;
  guard = its first word 0xb00079a8). EFFECT_CTX game+0x1430 (+0x10 = resolving card's record) as legion.cpp.
- Hooks: legion.cpp EffHook asks PicksEffect (502 queues nothing), main.cpp CondHook asks PicksCondition (count = option).
- Not ported: the record reset at a new fight (keyed by card + version + turn + ability instead); number 160 / 161 / 149
  (Krysrain Cadenza's option count and power match), so the 7 other 502 / 1124 cards stay off.
- stock_check: +1124 / +502 -> TOTAL 2543/3067 (+16). Code mod subsdk9 80,648 bytes installed F:\eden\user\load\...\DD2 Code Mod
  (backup switch_codemod/subsdk9_before_picks_1111.bak). Untested in game.

## Cost rules on Switch (2026-11-11 17:10): cost places 60 / 61 / 63, action 454 / status 500, condition 1019
- cost.cpp (+ cost.hpp; main.cpp InstallCost on the first condition call, CostCondition in the condition hook; world.cpp maps
  action 454 -> status 500 in status_of_effect and applies it like 445).
- Switch addresses (matched by hand, see cost.cpp header):
| what | PC | Switch |
|---|---|---|
| FightTableAbility vtable | 0x140802630 | 0x11d25b0 (47 slots, Itanium extra dtor at the end) |
| cost setup vf33 (self, player, ctx, step, index, out) | 0x1400b0aa0 | 0x862a4 |
| status sum (list, kind, filtered) | 0x1401128a0 | 0xfdc50 |
| is_original (card, ability) | 0x140118e30 | 0x106b50 (call at 0x318848, after the 0x61 check) |
| FightActAbilityCostPayment update | 0x14031eaf0 | 0x357260 (vtable 0x11ee020) |
  Cost request +8 / +0xC / +0x285 / +0x29C and payment act +0x1A0 lists / +0x210 / +0x218 = PC.
- Not ported: place 64 (own plant gauges), 72 (DZ-LBT02), the v10.6.38 [EB]-cut-to-0 Energy Blast record (condition 308
  "did not pay the [EB]" then still sees it unpaid), the fight reset of the paid records (keyed by turn + card instead).
- stock_check -> TOTAL 2567/3067 (+24). subsdk9 83,658 bytes INSTALLED (backup subsdk9_before_cost_1111.bak). Untested in game.
- bake.py: art no longer kept in memory and mod asset packs read on demand (Assets class): the bake used ~20 GB and died
  with MemoryError. SWITCH_DUMP (and dd1music.py) now F:/eden/user/dump (portable Eden).

## Mental Pollution + phase conditions + zone 0x5E on Switch (2026-11-11 17:45)
- world.cpp: action 430 -> status 494 (status_of_effect + generic status apply, like 445); conditions 1020 / 1021 (this unit
  has / lacks an active status 494: card +0x74 / +0x80 entries 0x2B8, +0x1C kind, +0x38 active = PC card_has_mp), 1022 (your
  end phase: phase g+0x33E0 == 6), 1002 / 1003 (phase = subject +0, subject +4 1 your / 2 opponent's turn; PC extra_condition).
  WorldCondition now takes the subject block (main.cpp passes it).
- Zone 0x5E (RC + drop) as a "choose" cost (PC dzbt10_fixes.c): Switch zone family test 0x8bfa0, byte table 0xdc11d6
  (byte-identical to PC 0x1400b4d08); byte 0xdc1228 0 -> 1 at InstallWorld (word 0x01010100 -> 0x01010101, guarded).
- Not ported for Mental Pollution: event 470 (becomes MP), filter 100, record-side rec_has_mp; cards needing those stay off.
- stock_check -> TOTAL 2583/3067 (+16). subsdk9 84,302 bytes INSTALLED (backup subsdk9_before_mp_1111.bak). Untested in game.

## History conditions on Switch (2026-11-11 19:05): 1000 / 1001 / 1025 / 1026
- history.cpp (+ history.hpp; main.cpp asks HistoryCondition with the dispatcher's a4 / sel / subj): ports PC history_condition
  (1000 / 1001: affected-card block +0x3C) and dzbt10_e4.c e4_condition (1025: source-card block +0x20; 1026: the same on THIS
  AUTO's trigger records, condition argument 4 = list +0xC count / +0x18 records).
- Switch: hist_query (hist, player, query, n, cmp) PC 0x14014f5b0 -> 0x14af90 (kind 169 tail 0x326254); rec_match (rec, query)
  PC 0x140150910 -> 0x14c390 (kind 289 via 0x31fe60 / 0x31fea0). Guards: first words 0xd101c3ff / 0xd10143ff.
- Not ported: subject flag 0x10000000 "same card name as your vanguard" (reads false); history types 200+ (written by the PC
  engine only: 200-204, 213-215, 220, 221, 240, 270, 271 ...).
- stock_check: HISTORY_KINDS; for those kinds subject < 200 and subject_value within 0x1FF count as supported (the game's own
  turn records) -> TOTAL 2617/3067 (+34). subsdk9 85,326 bytes INSTALLED (backup subsdk9_before_history_1111.bak). Untested.
- Next: select place 31 (place resolver PC 0x1400b8690 + E2_CUR record list +0x1818: not mapped on Switch yet), event 590
  (BT12 E1 lock event: needs a lock hook + event firing).

## Places, cost place 62, self-test ids (2026-11-11 19:45)
- place.cpp (+ place.hpp; InstallPlace on the first condition call): place resolver (player, &place, circle set) PC 0x1400b8690
  -> Switch 0x8b8a0 (same jump table; case 3 adds criterion 8 = circle set +8 unit). Place 31 (PC dzbt10_e2.c, Lurid Squeak):
  place 3 with the resolving ability's triggering unit (game+0x6B0+0xD80 list +0x1818, record +0xC = live +0x60, on RC).
  Places 20-29 (PC place_hook): the RC of the unit in chosen-card slot N (game+0x6B0 +0x2588 / +0x2590) as place 8, else 1.
- cost.cpp: cost place 62 (PC v9.3 cost_distinct_check) in the cost payment hook. think_of 0x9f13c (PC 0x1400c8840), think
  +0x274 / +0x128 result = PC; requests rebuilt with ability vf30 0x80a40 (PC 0x1400ac100; same call in Switch state 0 at
  0x3574a8), at most 3 re-chooses.
- stock_check: ids_in_code skips self_test_* bodies (fixtures only): 10510 10513 10537 10601 11529 13697 no longer count.
- TOTAL 2634/3067 (+17). subsdk9 87,563 bytes INSTALLED (backup subsdk9_before_place_1111.bak). Untested in game.

## Review checks after the place / history batch (2026-11-11 20:30)
- Confirmed on Switch disassembly (not just copied from PC):
  - Ability store ("cur" = hist +0xD80 = game +0x1430) list at cur+0x1818: allocator +0, count +0xC (0x1824), capacity +0x10,
    records pointer +0x18 (0x1830), stride 0xB98 inline (functions 0x146480 / 0x14a2a0). place.cpp place 31 reads exactly this.
  - Chosen-card slot lists: cur+0x1808 array / cur+0x1810 count (= hist +0x2588 / +0x2590): 41 paired reads, e.g. 0x5472c reads
    list[0], +0xC count, +0x18 records, stride 0xB98. place.cpp places 20-29 read exactly this.
  - History query (rec_match 0x14c390): record type vs query +2, flags +0x10, source ability +0x18, exact source card +8,
    source-card filter block +0x20 (call 0x8c680 on record+8), affected-card block +0x3C over records [rec+0xBB8] x [rec+0xBAC]
    stride 0xB98. history.cpp builds exactly this. Filter-pair routine 0x8c680: count at +0, then 8-byte pairs from +4 (type halfword at
    +4+8i, value word at +8+8i), the layout history.cpp copies from the selector (sel +4 count, +8 pairs).
- Engine-written history types are all >= 200 (202 203 220 240 270 271); 0x59 (AutoMOD) is written by the game, only read by the
  engine. So "types < 200 supported" in stock_check is safe.
- stock_check NEEDS_CODE = {13697}: D-PR/1442 "drive becomes 1" = action 188 as a set value (legiondrive.c): counts as engine-handled
  again (baked set -> 2,633). The other five self-test-only ids (10510 10513 10537 10601 11529) use only retail codes in their rows.
- Rollback chain (switch_codemod/*.bak, each = the subsdk9 installed BEFORE that step): current 87,563 (place) -> before_place
  85,326 (history) -> before_history 84,302 (mp) -> before_mp 83,658 (cost) -> before_cost 80,648 (picks) -> before_picks 79,376
  (world / Stray Garden) -> before_world 78,293 (Legion only) -> before_standfix 68,213.
- Lazy installs on the first condition call; dd2mod.log (F:\eden\user\sdmc\dd2mod\dd2mod.log) should show: "condition hook live",
  "Legion hooks installed", "Stray Garden installed", "cost zone 0x5E choosable", "cost hooks installed", "place hook installed",
  then on first use "picks (502 / 1124) on" and "history conditions on". A crash right after "condition hook live" = one of those installs.

- 2026-11-11 20:50 final bake of this batch: 2,624 cards (verify clean) synced to F:\eden\user\load. Down from 2,634 because (a) D-PR/1442 is engine-handled again and (b) another session rebuilt vintage_bt17 / eb10-12 at 20:14-20:22, so BT17/044 084 (zone low 224), EB10/002B 002W S02B S02W (cond 1064), EB11/009 (zone low 225), EB12/005 006 (cond 1068, action 909) now need engine pieces. A bake that overlaps another session's mod rebuild reads half-written packs ('not a DDS page'): check 'find mods -mmin -3' first.

## Action 458 / status 504, dynamic numbers 139 / 140, replace pair, dynamic-number check (2026-11-12 07:40)
- mirror.cpp (+ mirror.hpp; InstallMirror on the first condition call): status sum (list, kind, positive) PC 0x1401128a0 ->
  Switch 0xfdc50 (guard 0xa9ba7bfd) gets a trampoline: kind 1 / 2 adds, for every active status 504 whose card (+8) owns
  the list, the vanguard's active source-type-3 entries of that kind through status_value 0xfd4b8. world.cpp maps action 458
  -> status 504 (status_of_effect + generic status apply). PC: dzbt10_e4.c.
- cost.cpp: number resolver (ctx, value, a3, a4) PC 0x1403175e0 -> Switch 0x34f810 (the 0x63..0x7A switch at 0x34f828; guard
  0xa9bc7bfd). Numbers 139 (cards paid for the last cost payment of the card this turn) and 140 (5000 x that) via find_paid.
  The resolver's DEFAULT case returns the number itself, so an unported dynamic number reads as its own code (160 -> 160).
- stock_check: (a) replace / replace_value is a filter pair like filter / filter_value (name part 404 exists) -> +12;
  (b) NEW: the high half of selects.number / effects.amount / amount2 / target_number is the dynamic number and is now
  checked ('dynamic number' bucket, CODE_MOD {139, 140}). It had been ignored, so these baked cards were WRONG on Switch until now:
  160 (DZ-BT11/016 Krysrain Cadenza line, 4), 141 (DZ-BT12/001 line, 4), 131 (DZ-BT09/FFR04 SR08 SEC02, 3), 119 (PR/0086EN, 1).
  Still unported: 160 (option count: needs the 'all different names' test 0x1402e0620), 141 / 131 / 130 (count named cards:
  needs cq_init / cq_zone / cq_name / cq_count), 119 (soul-locked count), 147-149, 161, 185-189.
- Not ported: condition 1064 (needs the card collector PC 0x14011b590 + card_name_of 0x140277030; Switch kind 43 / 49 helpers
  0x3279a0 / 0x327ec0 build the query with 0x8bc90 but count through other functions).
- TOTAL 2625/3067. subsdk9 88,464 bytes INSTALLED (backup subsdk9_before_mirror_1112.bak). Untested in game.

## Review follow-up (2026-11-12 08:10): dynamic numbers, trampolines, resolver, offsets
- Dynamic-number rule in stock_check, tightened: the game's resolver (Switch 0x34f810) implements 99-122 and returns any other
  value UNCHANGED, so only 123+ can be an engine number: selects.number high half >= 123; effects.amount / amount2 low half
  123-255 for actions {1 2 3 4 5 6 7 46 289}; effects.target_number low half 123-255 for any action (retail uses dynamic amounts
  only under actions 5 7 46 289 and dynamic target_numbers under action 9; 236 / 343 amounts are card ids / literals).
  Supported on Switch: 132 (10000 x number 113), 133 (0), 139 (cards paid), 140 (5000 x that). Unsupported ones drop their cards:
  160 (Krysrain Cadenza line), 141 (DZ-BT12/001 line), 131 / 130, 185 (DZ-LBT02/053 FR31), others. 119 is fine again (resolver case).
- Resolver callers (21): select count = 0x33ac28 (4th-argument selector, ldrsh [x3 + 0x6e]) = PC 0x140311530; cost amount = 0x3167b0
  = PC 0x1402dd960. One hook at the entry covers all. It never reads x4 / x5, so forwarding x0-x3 is safe.
- Trampoline pool: JitSize 0x4000 / (50 words x 4 bytes) = 81 trampolines; in use ~27 (boot 1 + fighters 7 + shop 6 + Legion 8 +
  cost 3 + place 1 + mirror 1). Not the cause of the old boot crash (that was 11 at module start; installs are lazy now).
- Status entries confirmed on Switch (status sum 0xfdc50 walks them): stride 0x2B8, list +0x18 pointer, +0xC count, active byte
  +0x38, kind +0x1C. Not confirmed: +8 card, +0x18 source type (mirror.cpp guards `card + 0x68 == list`, so a miss adds nothing).

## Condition 1064 on Switch (2026-11-12 08:55): different card names among the selector's cards
- names.cpp (+ names.hpp; NamesCondition in the condition hook): port of PC diffnames.c. Switch addresses (by hand): query init
  0x108aa0 (memset 0x660), build_card_query 0x8bc90 (player, ctx, a2, selector, query: as the kind 5 / 7 helper 0x32d370),
  card collector 0x108de0 (query, CardList*) = PC 0x14011b590 (clears the list, tests query +4 / +0x30, word [query] == 2, alloc
  0x5c0), card_name_of 0x29d758 (uint32_t* id -> name pointer at master record +0x40), allocator 0x3f72f0. CardList = allocator
  +0, count +0xC, capacity +0x10, data +0x18. The query free (PC 0x140003200 -> 0x108ab8) is a bare ret: not called. Names compare as
  UTF-16 strings (own loop, no wcscmp). Guards: first words of the five functions.
- Now mapped and usable for more ports: the collector. Still unmapped: query setters (zone / name part / count: cq_zone, cq_name,
  cq_count), so dynamic numbers 130 / 131 / 141 (count named cards in a zone) stay off.
- Events: 269 / 385 use a retail low half with high half 0, retail uses other highs (269: 1, 5; 385: 1) for them: left unsupported
  (unknown whether high 0 behaves like 1). Most other flagged events are new engine-fired codes (476-482, 540-552, 560, 580-591,
  610-614, 630-639, 900-910) that each need a fire site.
- stock_check +1064 -> TOTAL 2632/3067 (+8). subsdk9 89,631 bytes INSTALLED (backup subsdk9_before_names_1112.bak). Untested.

## Filter hooks (filter 100) + filter3 checker fix (2026-11-12 09:00)
- filters.cpp (+ filters.hpp; InstallFilters on the first condition call): the game's card-filter machinery on Switch, all
  matched by hand. A selector filter pair goes three ways: pair builder (pair, query) PC 0x1400b9060 -> 0x8b470 (called by
  build_card_query 0x8bc90, type switch 1..0x22; guard 0xd100c3ff), criterion test (query, card, crit) PC 0x14011cb70 ->
  0x10d27c (crit +0 type, +4 a, +8 value, +0x8c flag; called by the collector 0x108de0), record test (rec, type, value) PC
  0x1400b1e20 -> 0x8c0d0 (pair loop 0x8c680; type switch 0..0x1f); add_criterion (query, type, a, value, flags, b) PC
  0x14011bd30 -> 0x10b8b8 (count at query +0x30, entries of 0x94 from +0x34, max 10) [0x10b91c is the NAME variant]. Unknown types
  fall to each routine's default case = match everything, so a missing hook makes a filter match ALL cards.
  Filter 100 ([Mental Pollution]: 0 not in it, 1 in it, 2 in it or a vanguard): record side reads the live card only (PC also
  has the record's status snapshot). Needs world.cpp CardHasMp + legion.cpp LegionActiveMate (new exports).
- Still unported filters: 122 (has Boost: needs x4_skill / card skill lookup), 140 (retire batch), 170 (clan icon, lbt02_e5),
  114, 130, 900-902, 105 (order-zone names).
- stock_check: 'filter3' is a filter slot like filter / filter2 (was plain data): +8 cards (BT13/003 004 S03 S04 filter type 15,
  DZ-BT09/EX05 EXS04, D-PR/1392 1393); filter 100 in VALUE_FILTERS + CODE_MOD 'filter type' -> +3. TOTAL 2643/3067.
- subsdk9 90,651 bytes INSTALLED (backup subsdk9_before_filters_1112.bak). Untested in game. 3 more trampolines (about 33 of 81).

## Filters 122 / 170 and dynamic numbers 130 / 131 / 141 (2026-11-12 09:30)
- filters.cpp: + filter 122 "has Boost" (status_has 0xfdea0 kinds 13 / 0xEA / 0xAC, else the printed skill: getter 0x29c78c =
  PC 0x140277490, byte at [[master+0x10]+0x3e] == 1; criterion side only like PC) and filter 170 "a card with a clan icon" (printed
  clan: getter 0x29c55c = PC 0x140276a80, word at [[master+0x10]+0x2c]; value 1 != 0, value 0 == 0; query pair, card and record paths).
- names.cpp NamedCount: dynamic numbers 130 (rear-guards with name part 184), 131 (name of card 8850 in your counted order zone),
  141 (face-up card 18101 in your G zone), from a SYNTHETIC selector {zone u32, filter count, pairs {s16 type, s16 flags, s32 value}}
  through build_card_query + the collector, called from cost.cpp's number resolver hook. Selector zone highs decoded from the PC
  zone-high resolver 0x1400b8980 (byte table +0xb8fc4, dword table +0xb8eb4): 0x3 -> query zone 3, 0x49 -> 0x2A, 0x47 -> 0x10 (low 2 =
  face-up only). The selector fills +0 zone (low half at +0, high at +2), +4 count, +8 pairs: CONFIRMED on Switch: zone resolver 0x8ad50 reads the zone high at [sel+2]
  (halfword table 0xdc107a, cases 0x3 -> zone 3, 0xA -> 0xC, 0x47 -> 0x10, 0x49 -> 0x2A); build_card_query 0x8bc90 reads the count
  at [sel+4], walks the pairs from sel+8 calling the pair builder 0x8b470, and gives the selector to the zone-low function 0x88230.
  The log line 'dynamic N: player P -> n card(s)' shows each result.
- stock_check: 'filter type' {100, 122, 170}, 'dynamic number' {130 131 132 133 139 140 141}, target_number 130. TOTAL 2659/3067.
- subsdk9 91,893 bytes INSTALLED (backup subsdk9_before_named_1112.bak). Untested in game.

## Faster bake (2026-11-12 10:30): art cache + worker pool + write-if-unchanged
- Measured: one card's art = 0.36 s (DDS -> XTX in numpy 0.29 s for the 1024 illust; zlib level 9 only ~20 %); ~4,400 cards -> ~24 min on ONE of
  16 cores, redone every bake; every file rewritten, so each Eden sync re-copied ~9 GB (~5 min).
- bake.py now: (1) art_cache.json (in output/switch/, NOT in the synced folder): per output path {sig = pack file + mtime + size + entry
  offset/size, key = sha1 of the source picture + ART_VERSION + name + size}; an unchanged entry is skipped WITHOUT reading the source,
  a rewritten pack is re-hashed and only really changed pictures are converted. Bump ART_VERSION in bake.py when xtx.py's output changes.
  (2) the pictures that do need converting run in a ProcessPoolExecutor (art_jobs.py, ART_WORKERS = cores - 2, max 14) in batches of 120.
  (3) write() leaves a file (and its timestamp) alone when the bytes are identical, so robocopy copies only what changed.
- Results (full bake, 9,400-card master, 13,285 art files): cold 612-634 s (was ~25-30 min), warm / nothing changed 68 s, 0 files
  converted. Output verified BYTE-IDENTICAL to the old bake: 13,519 files compared, 0 different.
- The cache file lives at output/switch/art_cache.json (Path(a.out).parent; the first version wrongly put it under romfs/, which
  robocopy would have synced to Eden). It is built by the first real bake with this code (cold, ~10 min, converts nothing it can
  skip because write() keeps byte-identical files); every later bake is the 1-minute path. Delete the file to force a full redo.
- Not done: the output folder is never cleaned (90 stale art files of dropped cards remain and get synced by /MIR); --mods <one mod>
  crashes in the shop-pack code (spare.pop) regardless of this change.

## Checker gaps closed, round 2 (2026-11-12 10:55): +31 cards at zero in-game risk -> 2,690
- stock_check.fields(): more slot variants of fields it already understood (all evaluated by the game's own retail code):
  zone words: cond_zone (effect / select embedded condition) and effects.target (retail highs 14, 12, 3, 1, 27 ... = zones) go to
  the 'zone high' / 'zone low' buckets; filter slots: cond_filter / cond_filter2 / cond_filter3, target_filter2 / 3 and replace
  (the per-X / status filter pair) go to 'filter type' + the value rules; plain data: cond_grade, cond_filters (a count), target_number
  (dynamic codes >= 123 are still caught by the dynamic-number rule). Left alone on purpose: cond_kind (needs a kind that runs
  without a subject block), circle, conditions.count_compare.
- Sized the next engine work (not started): a shared "re-fire after a base event + run the game's base case with the trigger's event word
  swapped" port (event core 0x34bf00 = PC 0x140313200; TrigHook cases) would give events 905 / 906 / 591 / 580-582 = +6 cards,
  +481 = +9, + LBT02 E2 610-614 = +15 -- a hook on the busiest event path for few cards. Event 590 also needs FightActLock.
- Diminishing returns: remaining blockers are ~100 PC-loader specials ('handled in code'), 38 'text without rows', and ~240 cards
  needing an engine event / condition / action / zone low, each unlocking 2-6 cards. Recommended next step: test in Eden first.
- bake 83 s (155 new art files), sync 3 s. TOTAL 2690/3067 synced; code mod unchanged (91,893 bytes).

## Delete mechanic + zone low 0xF1 on Switch (2026-11-12 11:25): 2,703 cards
- delete.cpp (+ delete.hpp), PC delete.c: action 905 (EffHook asks DeleteEffect: notes the targets until the end of their owner's next
  turn = turn + 1 when the owner is not the acting player, clears the face-up flag = bit 2 of card +0x5C [0x1034f4 sets it, 0x103504 clears
  it], fires event 909 through FireEvent 0x34bd90 with a RecInit 0x1070d4 record), event 909 (TrigHook: the event card is the holder's
  opponent's), condition 1065 (a noted card of the opponent's still on VC), a deleted vanguard's abilities cannot be used: hook on
  FightTableAbility vtable slot 19 = 0x8091c (PC 0x1400ac6d0) which takes a FIFTH argument (w4) on Switch: forwarded.
  Differences from PC: no fight-reset hook -> DeleteTick (every condition call) drops notes when the turn number goes DOWN (new fight)
  and turns the card face up when the turn passes `until` (PC: owner's event 70); the "visible in the detail panel" fix (privhands) not ported.
- filters.cpp: ZoneHook on the zone resolver 0x8ad50 (player, ctx, a3, selector, query) = PC 0x1400b8980: zone low 0xF1 = the selector
  finds nothing unless the player's vanguard has a printed clan icon (clan getter 0x29c55c on the vanguard record). The other engine
  zone lows (0xE0 / 0xE1 approxfix, 0xF6 namesel, 0xF9 / 0xFA / 0xFD DZ-BT11 E5 total grade) poke query internals (q[0x5FC], q+0x60B, a
  mid-hook) and stay off.
- Simulated yields before choosing (stock_check what-if): events 905 906 591 580-582 +6, + 481 / 610-614 / 590 +23, delete cluster +11,
  zone lows (all) ~+15, cost place 72 +4, actions 570 560 561 +9, 450 490-492 510-512 +8.
- stock_check: action 905, event 909, condition 1065, zone low 0xF1 -> TOTAL 2703/3067. subsdk9 94,107 bytes INSTALLED (backup
  subsdk9_before_delete_1112.bak, about 36 of 81 trampolines). bake 74 s, sync copied 143 MB. Untested in game.

## Cost place 72 (2026-11-12 11:40): 2,707 cards
- cost.cpp: cost place 72 "each with a different card name" for any cost type (PC lbt02_e3.c): sets the flag byte req +0x289 after the game built
  the part = the game's own rule of cost types 23 / 41 / 46. Switch: the cost flags function 0x316a10 writes it at 0x316adc, the choosable
  gate reads it at 0x163114. +4 cards. TOTAL 2707/3067; subsdk9 94,116 bytes (backup subsdk9_before_place72_1112.bak); bake 53 s.
- Looked at and NOT ported (reasons): action 570 / status 538 (DZ-LBT02 E4: a MID-function patch inside the trigger power function PC
  0x140127161, plus event 630 / number 185), actions 560 / 561 (DZ-LBT02 E3: need execute_cost_part's return address to use the
  reduction up), action 450 (DZ-BT10 E2: status 498 is consumed by an attack-commit hook and number 137 by the ability store),
  conditions 1122 / 1123 (status-append hook, history 240), actions 510 / 511 / 512 (DZ-BT11 E4: three mid hooks in FightActAppendCard /
  ReturnDeck, a query-zone-match hook, the trigger gate), zone lows 0xE0 / 0xE1 / 0xF6 / 0xF9 / 0xFA / 0xFD (query internals), events
  480-482 / 590 / 540-552 / 580-582 / 610-614 / 630 (each needs a fire site; shared re-fire hook on event core 0x34bf00 = +6, up to +23).
- State of the port: 2,707 of 3,067 cards (88 %). The other 360: ~100 are PC-loader special cases ('handled in loader/engine code'), 38 have text
  but no ability rows (author side), and ~220 need an engine event / condition / action / zone low whose hooks are mid-function patches
  or fire sites (2-6 cards each). Ten hook layers have never run on a real Switch build: test before more.

## Event 590 + re-fired events 905 / 906 / 591 / 580 / 581 / 582 (2026-11-12 11:50): 2,718 cards
- lock.cpp (+ lock.hpp): event 590 = a rear-guard is locked by your card (BT12/063, 068): FightActLock update PC 0x1400eaaf0 -> Switch
  0xcc048 (vtable 0x11d6a48; found by its record loop: +0x14c count, +0x158 records x 0xB98, then card_stand 0x1034d4, lock = flag-2 clear
  0x103504, clear dominate 0x106ca4, zone-change reset 0x162340; guard 0x39447008). After the first tick (+0x11C ? +0x114 == 1 : state 1 with
  +0x120 == -1) it fires 590 through fire_event_src 0x34c990 (player, ev, rec, src) to the opponent of each RC record's owner, source =
  game +0x1430 +0x10. TrigHook case: the game's case 328 with the trigger word (+0xC) set to 328, then the event card was on an RC.
  Trigger struct on Switch confirmed = PC: +0xC event word, +0xE high half, +0x10 grade (dispatcher 0x310760 reads them for subj_this_card).
- events.cpp (+ events.hpp): hook on the event core (player, ev, card, list) PC 0x140313200 -> 0x34bf00 (13 callers; guard 0xa9ba7bfd): after the
  game's dispatch of a base event the same call is made again as the new event when a position test passes: 905 after 307 and 906 after
  395 (always), 591 after 119 (card on VC), 580 after 301 (front RC 3 / 4), 581 after 124 (RC), 582 after 6 (GC with a previous RC). TrigHook runs
  the base case with the trigger word swapped and adds: 905 / 906 the event card's live card != self's; 591 event card on VC, self on an RC,
  same column; 580 front RC; 581 RC + same column; 582 on GC from an RC. Column test = same owner and same row of {1,2} {3,5} {4,6}
  (own code, the PC function 0x140126260 not mapped). Not ported: 907 / 910, 480-482, 540-552, 610-614, 630.
- legion.cpp TrigHook now asks EventsDispatch with a captureless lambda that calls Orig.
- stock_check triggers.event +{590 905 906 591 580 581 582} -> TOTAL 2718/3067. subsdk9 95,870 bytes INSTALLED (backup subsdk9_before_events_1112.bak,
  about 38 of 81 trampolines). bake 62 s, sync 134 MB. Untested in game. NOTE: the event core is the busiest hook so far.

## More re-fired events: 481, 907, 910, 610, 611, 612, 613, 614 (2026-11-12 12:05): 2,733 cards
- events.cpp now also ports (PC in brackets): 481 your vanguard chosen by the ability of your card in your order zone [dzbt10_e1.c, after 359];
  907 / 910 any card of the holder's player [otherev.c, after 192 / 283]; 610 this unit put on GC from deck / hand [lbt02_e2.c, after 6],
  611 your other unit intercepts from this unit's column [after 26]; 612 / 613 your card put into the soul from hand by your vanguard's ability
  (613 = in your main phase) [after 264], 614 your unit placed on RC from the soul by your vanguard's ability [after 190] (DZ-LBT02/008 Embeliell,
  011 Rocclark).
- Helpers written in C++ from the PC code: trig_filter_apply(list, trig +0x14) (all (type, value) pairs of the filter block through the record
  test 0x8c0d0 for each list record; true when one record passes all), filter_one (a one-record list), rec_on_vc (Legion mate aware), the column
  test, main_phase_of (game +0x33D8 turn player, +0x33E0 phase 4), effect_src (game +0x1430 +0x10).
- Snapshot bump for 612-614 (the AUTO's own card may have left a circle): the game's own tests are on Switch as three contiguous functions:
  rec_same_pos 0x108058 (PC 0x14011a060: rec +0x10 == card_zone(live) = live +0x20), rec_current 0x10808c (PC 0x14011a090: rec +0xC == live +0x60),
  rec_left_field 0x1080b0 (PC 0x14011a190); when !current && !same_pos && left_field the record's instance +0xC is bumped, on both self and the
  event card (PC e11_follow_move). Guards 0xa9be7bfd / 0xf9406808 / 0xa9bc7bfd checked against the binary.
- Approximation: "source on VC" (PC trigger_source_on_vc_check 0x14011a380: rec +0x324 == 1, not flag 0x2000, fighter test) = rec_on_vc(src).
- stock_check triggers.event +{481 907 910 610 611 612 613 614} -> TOTAL 2733/3067. subsdk9 98,347 bytes INSTALLED (backup subsdk9_before_events2_1112.bak,
  still about 38 of 81 trampolines: all of this rides on the one event-core hook). bake 89 s, sync 148 MB. Untested in game.
- Still not ported: 480 / 482 (resolution-store records), 540-552 (bind / deck detours), 630 (trigger check state), 475-479 (Bomb markers).

## Trigger markers 0x101-0x104, condition 1067, zone high 0xF0 (2026-11-12 12:20): 2,747 cards
- legion.cpp TrigHook + events.cpp MarkerOk (PC disp_hook): an event whose trigger high half (trig +0xE) is 0x101-0x104 runs the game's dispatcher
  with the high half ZEROED (a plain trigger), restores it, then adds the marker's test: 0x101 the event card is your opponent's; 0x102 by this unit's
  own ability (live card of the resolving ability's record game +0x1430 +0x10 +0xD0 == this live card); 0x103 the event card is another card
  (live cards compared); 0x104 = 0x103 and this card is face up (card +0x5C bit 1). Retail high halves are < 0x100. Not ported: 0x110 (BT17 column), 0x111
  (front row) markers [0 cards], event 242 with 0x101 (BT13/007, 081: end-phase test + unlock_note, tied to the unlock-target code).
  stock_check lists the exact event values (0x10101b3, 0x1030047, 0x1040047, 0x103001b, 0x102014d). +7.
- world.cpp: condition 1067 = it is the player's battle phase (turn player +0x33D8 == owner, phase +0x33E0 == 5), +3.
- filters.cpp ZoneHook: zone HIGH 0xF0 (the undercover gauge) = cq_zone(query, 0x14, -1) and the selector finds nothing else; cq_zone on Switch is 0x108c40
  (PC 0x14011ae80; query +4 = zone count, 8 bytes per zone, max 5; found as the tail call of every case of the zone resolver 0x8ad50), guard 0xb9800408, +4.
- TOTAL 2747/3067. subsdk9 98,747 bytes INSTALLED (backup subsdk9_before_markers_1112.bak). bake 71 s, sync 147 MB. Untested in game.

## count_compare halves + a data / engine mismatch found (2026-11-12 12:40): 2,745 cards
- stock_check: conditions.count_compare = (mode << 16) | comparison; retail uses every mode (0-2) with most comparisons, so the halves are independent
  ('count_compare mode' / 'count_compare cmp' buckets): +3 (DZ-BT12/040 FR38 SR37, value 0x10002).
- FOUND, not fixed (data vs engine, PC AND Switch): BT17/011 Dragonic Neoflame, 029 Tarayev, L02, 067 Maleikoh, 068 Maleisei carry trigger events
  0x1030047 / 0x103001b = marker 0x103 for "when your opponent's rear-guard in the same column as this unit is put into the drop zone", but the PC engine
  comment (vgdd2_engine.c line ~354) says the donor took 0x103 / 0x104 ("another card") and bt17.c's column test moved to marker 0x110
  (BT17_MARK_COLUMN). Unless something rewrites the value at load, those cards trigger on any other card on PC. They are NOT unlocked on Switch
  (removed from the supported event values) until the data uses 0x110; 0x1040047 (BT16/045, 112) is off too. The Switch MarkerOk handles
  0x101-0x104 only; the 0x110 column marker needs the game's column test for OPPOSING owners (mirrored columns), which is not mapped.
- TOTAL 2745/3067 synced (bake 78 s, sync 108 MB). Code mod unchanged (98,747 bytes).

## FIRST IN-GAME TEST (2026-11-12 12:05, user, Eden Nightly): crash at fight start -> fixed
- Symptom: "it freezes when you start a fight" (board drawn, nothing moves). Not a freeze: Eden's own log F:\eden_nightly\user\log\eden_log.txt had
  "Userspace PANIC ... SetTerminateResult result=0x35f202 (2002-6905)" with a guest backtrace: nnSdk Abort <- dd2mod_build +0xE168 <- vg3.nss.
  dd2mod.log had NO new lines (it still showed only the old Legion / shop sessions): the crash came before the first condition call.
  How to read a crash: Eden log tail -> backtrace; map `dd2mod_build` offsets with aarch64-none-elf-addr2line -f -C -e
  C:\devkitPro\msys2\tmp\dd2mod_build\dd2mod_build.elf 0xOFFSET (the ELF is the LAST build: map only crashes of the installed build).
- Cause: 0xE168 = fighters.cpp portrait_off -> fan() -> addon_present() -> nn::fs::OpenFile("contents:/app/ui/adv/chf/47/ch_47_pk.cmp"). nn::fs ABORTS the
  program for an invalid mount name ("contents:" is not a mount of this game) instead of returning an error. Latent since the fighters feature
  (2026-11-10, never tested in game); it fires when a fan character id 47-61 is drawn (fight setup with a fan fighter). NOT caused by the hooks added today.
- Fix: addon_present() now returns true without touching the file system (the game only asks for ids 47-61 when the add-on tables are installed).
  subsdk9 98,482 bytes INSTALLED (backup subsdk9_before_fighterfix_1112.bak). The hooks added today (cost, place, mirror, filters, names, delete, lock,
  events, markers) have still never run in game: the crash came first.
- Lesson: NEVER call nn::fs::OpenFile / other aborting fs calls with a path whose mount may not exist; only "sd:" after MountSdCard (LogLine does it).

## Kill switch for bisecting crashes (2026-11-12 12:15)
- main.cpp: on the first condition call (after Legion, which is proven in game) each hook group is installed only if no file sd:/dd2mod/off_<group> exists;
  sd:/dd2mod/off_new skips every group after Legion. Groups: world, cost, place, mirror, filters, delete, lock, events. The check runs only after LogLine
  mounted "sd" (an fs call on a missing mount ABORTS the game, the fighters crash). dd2mod.log says "<group> not installed" for each skipped group.
- On the PC the files are empty files in the emulator's SD folder: Eden Nightly F:\eden_nightly\user\sdmc\dd2mod\off_events (etc.), stable F:\eden\user\sdmc\dd2mod\.
  Bisect: off_new first (only Legion + data); if that works, delete it and add off_<group> files one by one.
- Audit of the lazy installs: exlaunch's relocator (lib/hook/nx64/hook_impl.cpp) handles b/bl, b.cond/cbz/tbz, ldr literal and adr/adrp in the 5 relocated
  instructions; every hooked function is long (no ret in its first 5 instructions); the trampoline pool holds 81 and ~38 are used. Condition / trigger /
  event hooks check the kind or event before touching a pointer.
- subsdk9 99,145 bytes INSTALLED (backup subsdk9_before_killswitch_1112.bak). Untested in game.

## Zone low 0xF9 (2026-11-12 13:00): 2,747 cards
- filters.cpp ZoneHook, after the game's zones (as PC zonehigh_hook -> dzbt11_e5_zone_low): zone low 0xF9 "in the same column as the RC this card was on before
  its last move" = column reference (card, instance, position = live +0x22 previous RC) + same-column flag, else match nothing. Query fields CONFIRMED on Switch:
  the game's column setter 0x108db0 writes q +0x650 card / +0x658 instance / +0x65C position (PC 0x14011b9c0 the same), zone low 0xA sets q +0x61F (same
  column), q +0x5FC (match nothing) is written by zone-low cases and read by the collector (0x108be4, 0x109a48). The query is 0x660 bytes on both.
- TOTAL 2747/3067 (+2: the other 0xF9 cards have more blockers). subsdk9 99,340 bytes INSTALLED (backup subsdk9_before_f9_1112.bak). Untested in game.

## Column test + marker 0x110 (2026-11-12 13:10): 2,753 cards
- The BT17 data was fixed meanwhile (by another session): BT17/011 029 L02 067 068 now use marker 0x110 (events 0x1100047 / 0x110001b), as bt17.c expects.
- events.cpp same_column = the game's column test PC 0x140126260, decoded fully: the row of pa in {1,2} {3,5} {4,6}; same owner -> pb in that row; OPPOSING owner ->
  pb in the mirrored row of {1,2} {4,6} {3,5} (codes 0x1B-0x22 for pb go through 0x140125aa0 first: not needed for positions 1-6). Before it returned false for
  different owners; same-owner results (591 581 611) are unchanged.
- MarkerOk 0x110 (PC bt17_marker_column): the event card is your opponent's and its RC (now, or the one it left) is in this unit's column; legion.cpp TrigHook
  handles 0x101-0x104 and 0x110. Not ported: 0x111 (BT16/045 112 also need filter 902).
- stock_check + 0x1100047 0x110001b 0x1040187 (BT13/009 Danielle: marker 0x104 on 391) -> TOTAL 2753/3067. subsdk9 99,543 bytes INSTALLED (backup
  subsdk9_before_m110_1112.bak). Untested in game.

## Action 570 / status 538 trigger power by race (2026-11-12 13:12): 2,757 cards
- PC lbt02_e4.c (DZ-LBT02/006 Folia ...): "the [Power] increase of the trigger effects of your trigger units of race R gets +N". world.cpp maps action 570 -> status 538
  (generic StatusApply on the player card); +0x20 = N, +0x24 = R (0 = any race).
- mirror.cpp TriggerPowerHook on the game's trigger power (card) PC 0x1401270d0 -> Switch 0x1168c0 (first word 0xa9bc7bfd): when Orig returns non-0 (the gates
  passed) it adds the active 538 entries on the owner's player card (fighter +0x9A10); owner = the game's own 0x1011c8 (+0xC, or the controller when +0x5D bit 4);
  race test = record filter 7 (RecInit 0x1070d4 + 0x8c0d0). PC adds at a mid point (0x140127161) before the drive-step sums; the result is the same sum.
  Kill switch: off_mirror (shared with status 504).
- stock_check effects.action +570 -> TOTAL 2757/3067. subsdk9 100,323 bytes INSTALLED (backup subsdk9_before_t570_1112.bak). bake 54 s. Untested in game.

## Reminder-text cards (2026-11-12 13:40): 2,783 cards
- stock_check / bake "text without ability rows" now skip cards whose every ability line is reminder text "(...)" (stock_check.needs_rows, shared by
  bake.py): 24 plain trigger units (DZ-BT09/EX27-EX31, D-PR/1147-1175 1266 1267 1421, BT10/052 078, TD08/017, TD09/017; trigger type from the template card)
  + 2 Plant tokens (DZ-BT10/T02, DZ-BT11/EX34). The game runs them from the card master, as retail trigger units. No code mod change.
- TOTAL 2783/3067; grant rows 2779; synced into Eden. Untested in game.
- Looked at next: 51 DZ-BT09 cards blocked only by "handled in code" = the author's per-card predicates in dd2_modloader.cpp (print families + custom
  condition values like DUN1 Drago-Unison): bespoke, about 2 cards each.

## History append hook: records 200 / 201 / 204 / 270 / 271 + conditions 1102 / 1103 (2026-11-12 14:40): 2,799 cards
- history.cpp: trampoline on the history append (list, rec) PC 0x140150670 -> Switch 0x14c5e0 (first word 0xa9bb7bfd; found as the 6th call of
  0x9fda0 = PC 0x1400c7480). Same record layout as PC (0xBD8; +0 type, +8 source copy, +0xBAC count, +0xBB8 cards of 0xB98) and the same lists
  (turn lists hist +0x10 + 0x28 * p, ability store hist +0x2540; +0xC count, +0x10 capacity, +0x18 records). After the game's append it re-appends
  a copy with the engine type (PC synth_history + lbt02_e1_history): 200 (6 in a main phase), 201 (30 in a main phase), 204 (store 11, or 34 / 28
  with a deck card -> source owner's turn list), 270 (39 in a battle phase), 271 (13 in a battle phase); our own records stop 32 short of a full list.
  Not ported: 202 / 203 (need the game's history writer 0x1400c54c0), 220 / 221, 240.
- conditions 1102 / 1103 (PC dzbt11_e1.c): this card's latest record of type `subject` in its owner's turn list matches the flags (rec_match).
- Kill switch: off_history. stock_check: _COND +1102 1103, HISTORY_KINDS +1102 1103, SWITCH_HISTORY_TYPES {200 201 204 270 271}
  -> TOTAL 2799/3067 (DZ-BT09 FR29 SR28 FR32 SR31, DZ-BT11 021 FR03 SR06, DZ-LBT02 002 015 + prints, D-PR/1271 1272).
- subsdk9 101,793 bytes INSTALLED (backup subsdk9_before_hist_1112.bak). bake 56 s. Untested in game.

## 2026-11-12 (later): "finish the rest + the updates" step 1 = 2,922 cards (from 2,799), code mod 111,442 bytes, INSTALLED + synced, untested
Backup: switch_codemod/subsdk9_before_port2_1112.bak. Checker (stock_check.py) and bake share the new rules.
- Checker fixes (false positives, +12): header circles are TWO u16 codes (each through circle_check); trigger event high half 1/2/5 on a
  grade-test event (vgsim GRADE_EVENTS + 580) is the shared grade compare mode; effects.cond_kind high 1/2/4/5/6 = mode, low = kind.
- Only mods in modloader/set_mods.json are baked (stock_check.registered). G-TD01-03 got registered on PC 17:05 by another session:
  its 51 normal cards are baked, its 6 G units are held back ('G unit in vintage': PC gunits.c / Stride is not on Switch).
- printings.cpp (PC prprint.c): hardcoded_ability_create PC 0x1402f4560 -> Switch 0x32fb84 (found as the callee of ability_row_lookup
  0x32f460, the 99999 bound); set factories read off the case code (byte table 0xdfb632, cases 0x32fbe0 + 4*b, `b factory`). Installed
  from the fighters' first-table trigger (abilities are built at fight setup, before any condition); no LogLine at install. 12 printings.
- history.cpp: 1004/1005 (per-card test PC 0x1402f1190 -> 0x32cc60), 1100 (1000 on the opponent's list), 1101 + store record 221,
  1200 (store kind 0xA), 1122/1123 + record 240; the game's history writer = record builder PC 0x1400c52e0 -> Switch 0x9d1f0 (act arg never
  read; source game +0x1440, ability [[game +0x1430]] +8), turn-list append wrapper PC 0x14014f380 -> 0x14ad14; records 202 / 203 / 220
  (deck return state 6 PC 0x1400f1990 -> 0xd5480, act flags PC 0x1400c8730 -> 0x9fbc4); 240 from legion.cpp's status-append hook.
- events.cpp: 540 / 542 from the bind act state 3 PC 0x1400e34e0 -> Switch 0xc4220 (source on VC 0x107d2c, fire_event_src 0x34c990);
  540 = the game's case 431 after the snapshot bump + source is this player's; 470 (status-append hook, kind 494).
- bt17.cpp: Limit Break count PC 0x140169a10 -> Switch 0x16a8b0 (Jump4; zone list 0x123f34; caller = ability gate 0x34e4a0) + the 8 LB4
  enablers; unit on a circle: 0x115830 / 0x1157b0, circles fighter +0x9A48 (0x80 each, +0x14 count, +0x20 records); filter 900 (filters.cpp).
- world.cpp 1060 (critical getter PC 0x1401167d0 -> 0x103000); slots.cpp 904 / 909, 1063 / 1068 / 1069 / 1070 (new fight = turn went back);
  actions.cpp 440 (kinds 7 / 43 granted by the target, circles 1-7).
- Search helpers (scratchpad, worth keeping): "functions that fire event N" (mov w1,#N before bl 0x34bd90 / 0x34c990 / 0x34bf00) and
  "functions that write history type N" (mov w2,#N before bl 0x9d1f0) found the bind act and the deck return without vtables
  (vtables.py pairs only 5 of 1,643 vtables).
- Not yet: Nouvelle Vague / action 907 (trigger-check act slot), 906 / 900 (unlock act), 908, 476 / 475 / 477 acts, D-IB01 markers, DZ-BT09 author
  special cases (69 cards), DZ-BT11 E2-E4 rest, DZ-LBT02 E2-E4, declare.c, BT15 900-903 / zone lows, dzbt10 450 / 480 / 243 / 140.

## 2026-11-12 step 2 = 2,951 cards (code mod 121,495 bytes), INSTALLED + synced, untested. Backup subsdk9_before_port3_1112.bak
- actions.cpp: 492 (event 163 for order-zone cards), numbers 147 (energy, query zone 0xF), 148 / condition 1110 (chosen list 0),
  160 / 161 / 149 (Krysrain: full power PC 0x1401173e0 -> 0x102cd0, critical 0x103000; different names via names.cpp), 185 (original
  Shield PC 0x140116480 -> 0x102fb4 of the last "discarded for a cost" store card).
- world.cpp: action 503 -> status 512 (heal lock): legion.cpp's effect hook skips action 31 when the source is on VC; 1120 / 1121.
- events.cpp: 560 = re-fire of 322 (damage check) with "your card" + trigger filters on the event card.
- cost.cpp: 560 / 561 (DZ-LBT02 next-[CB] / next-discard reductions), used up only when the cost-setup call comes from execute_cost_part
  (return address 0x358b34 = PC 0x1403226ea; ctx = act +0x1A8, lists +0xD48 / +0xD50).
- declare.cpp: 1050-1053 + 520 (+ note of action 8) as PC declare.c.
- lock.cpp: FightActUnlock update PC 0x1400eae30 -> Switch 0xcc410 (found by `mov w20, #0xf2` + fire_event loop), actions 900 / 906.
- stock_check: a filter value with type 0 in a block with no pairs is never read (BT17/045, 050).
- Trigger-check act on Switch is split into state functions around 0xa2000-0xa6000 (damage check helper 0xa4480 = PC 0x1400cb040, reached
  from 0xa299c); states 8-13 look like 0xa3b68 / 0xa3d04 / 0xa3e7c / 0xa3ff4 / 0xa416c / 0xa4308 (+0xa4888): NOT verified. Needed for
  Nouvelle Vague + BT17 907 (5 cards).
- DZ-BT09 (69 cards blocked by "id in the PC loader"): their compiled rows hold no sentinel values; every id sits in a print family of
  one of the author's runtime predicates in modloader/native/dd2_modloader.cpp (19,159 lines), so each needs reading before it is safe.

## 2026-11-12 step 3 = 2,979 cards (code mod 128,454 bytes), INSTALLED + synced 18:28, untested. Backup subsdk9_before_port4_1112.bak
- lock.cpp: unlock-target notes (event 242 + marker 0x101 -> legion.cpp TrigHook), target fill for actions 15 / 242 / 174 on target zone 0x2E,
  condition 1062 (PC unlocktarget.c).
- events.cpp: marker 0x111 (front-row RC noted) + filters 901 (Legion mate) / 902 (noted column) in filters.cpp; event 552 = refire of 105 (RC
  placed, not from hand: PC 0x140315350 fires 19 from hand / 105 otherwise) and 6 (GC); 476 drive step PC 0x1400d2f10 -> 0xad4d0 (state 0,
  empty record via RecInit(null) - null-safe), 475 discard act PC 0x140330f60 -> 0x36e140, 477 Soul Blast act PC 0x14033cbc0 -> 0x37cc10.
- legion.cpp: action 908 (Legion break: noted mate goes to the DROP in the unattach / end-phase paths; no retire animation).
- actions.cpp: action 530 repeat (activate_next_step PC 0x14031ae80 -> 0x3540d0, group "actions"), number 137 (chosen circle).
- battle.cpp (group "battle"): statuses 498 / 513 + Knuckle Buster slot 3; the PC attack result fill 0x140141060 is INLINED on Switch in the
  attack commit PC 0x140144f40 -> 0x13b850 (kind 9 written at 0x13ba44), so the commit is hooked and result list [1] (think +0x128 +0x20) is
  changed after it; "cannot be attacked by" PC 0x140118ca0 -> 0x1043ec. world.cpp: 450 -> 498, 501 -> 513. filters.cpp: filter 130.
- G-TD01-03 trial decks now also in the Switch shop (another session put them in the PC shared supply, 18:2x); their 3 G units are not on Switch.
- Kill-switch groups now: world cost place mirror filters delete lock events history bt17 actions battle (printings has none).
- LEFT (145 cards): DZ-BT09 author specials (~80, loader predicates), D-IB01 Bomb markers (8, markers.c: place 30 / 478 / 479 / 1008 / 134 /
  443 / 444), Nouvelle Vague + 907 (trigger-check act states), zone lows 0xFA / 0xFD (select hooks), 0xE0-0xE2 (query_add_same_name_live),
  0xF6, DZ-BT11 E2 Prison 490 + 385 / 491 / 114 / 550-551, E3 500 / 1125, E4 510-512, DZ-BT10 140 / 243 + 200 / 480 / 482 / place 64,
  DZ-LBT02 630 / cond_kind 284, BT15 901-903 + event 900, BT14 zone low 246.
- 18:39 subsdk9 128,864 installed (same backup): the new effect / condition handlers now obey kill switches (groups slots, declare, actions,
  lock; action 908 rides with bt17). printings.cpp has NO kill switch (installed from the fighters trigger, before the log can mount): if
  fights fail to start, roll back the code mod. The Switch trigger dispatcher 0x310760 returns "match" for events > 466 (= PC), so 475 / 476
  need no dispatch code. Not checked: whether 0x13b850 consumes result list [1] in the same call after the inlined fill (then 498 / 513 do nothing).

## 2026-11-12 step 4 = 3,004 cards (code mod 134,212 bytes), INSTALLED + synced 19:10, untested. Backup subsdk9_before_port5_1112.bak
- history.cpp: events 480 / 482 from store records (kind 0 to hand + kind 28 reveal / kind 8 retire, guardian = record position 7).
- filters.cpp zone hook: 0xF2 / 0xF3 (slot-0 column; q +0x605 back row is the game's own flag), 0xE0 / 0xE2 (same name as vanguard / mate /
  rear-guards: query_add_same_name_live PC 0x1400bf740 -> Switch 0x8a070, found as the zone-low 0x1F case's tail call), 0xF6 (first chosen
  card's name; chosen list getter PC sub_14014cb40 -> 0x146f38 = [ctx +0xBB0][i], which confirms the +0xBB0 offset of numbers 148 / 160).
- batch.cpp (group "batch"): filter 140 (ability_store_clear PC 0x14014c350 -> 0x146780 starts a batch; event 415 noted in the event-core hook).
- actions.cpp: 901 win (set_lost PC 0x140136720 -> 0x126968, fighter +0x99D8 on Switch), 902 face down + the Look-zone-as-deck fix on the RC
  placed events (PC 0x140315350 -> 0x34e900), 903 redirect (battle +0xBD4 / +0xBE0).
- events.cpp: 900 (bind loop); world.cpp + legion.cpp GateHook: 490 / status 510 Prison call block.
- name_parts.py: part 200 Baphormedes = バフォルメデス (retail card 12322); stock_check: cond_kind 284 is retail and needs no code; a trigger
  event high half 1/2/5 is the grade mode or unread, so the low half decides.
- Switch select_kind_setup (PC 0x140311a50) NOT found yet (0x349ad0 also writes req +0x288 but is another builder): zone lows 0xFA / 0xFD wait.
- DZ-BT09 (about 80 left): mods/dzbt09/compiled/ability_rows.bin == modloader/cache/runtime/ability_rows.bin for these ids (checked
  16), and the rows hold no sentinel values. The author's behaviour is runtime seams in modloader/native/dd2_modloader.cpp keyed by card id /
  print family (~40 families: Desolate Flare, Vivinay, Platina Ezel, Belgr, Reizan, Bakki DUN3/4, Happy Toys HPT2/4, Jaagra power <= 6000,
  Ancient Clock ACH1/2, Daikaiser D-Legion DLL1-3, ...). Without them a card plays from its plain rows with the special clause missing.
  Options for the user: port seam by seam, or bake them as plain rows (marked approximate).

## 2026-11-12 step 5 = 3,019 cards (code mod 139,568 bytes), INSTALLED + synced 21:04, untested. Backup subsdk9_before_port6_1112.bak
- bt17.cpp: trigger checks. FightActPhaseTriggerCheck = Switch vtable 0x11d39b8 (found from its name string 0xd7ba2c -> GetName 0xa532c),
  update 0xa2b38 (slot 39; PC slot 38), set_state slot +0x130 = 0x9f648 (PC +0x128 0x1400c8570, shared). State 7 (trigger type 0x29ca28 ->
  states 8-13 / 0xe) calls it at 0xa3b48, return 0xa3b4c: there a trigger state becomes 0xe for action 907 (BT17/003, owner's next check
  this turn, used up by any check) and Nouvelle Vague (EB09/001 / S01 as the turn player's vanguard, the other player's card). Action 226 is
  refused the same way for NV. Same act +0x1a0 / +0x114 / +0x11c / +0x19c / +0x1a8 offsets as PC.
- battle.cpp: action 500 (DZ-BT11/EX01 / EXS01 Fern) = the game's 291 with the new request's zone 1 entries set to 2 (VC); requests hist
  +0x2680 (0x8B0, count +0x2674, append 0x14c1ac), attackers INLINE at req +0x10 + 8 i (count +8), query +0x250 (query_add_zone 0x108c40:
  +4 count, +8 entries). Request end PC 0x14014fb00 -> 0x14beb0 (caller 0xb35b4) empties an action-500 request's attacker list (flag 0x1000
  cleared through 0x101bc0) = one attack. Condition 1125 (EX06 Stark) = hist +0xD78 minus the battles noted before the battle phase.
- filters.cpp: select_kind_setup FOUND = 0x339db0 (ctx, ability, entry, effects, req; jump table 0xdfc738; case 0x22 at 0x33a320 sets req +4
  0x10 / +0x288 / +0x10 like PC). Zone low 0xFD (BT15/007 Venus Luquier): per card grade <= X (add_criterion 0x10b8b8(q, 1, 2, X, 0, 0), what
  the game's inlined 0x77 case calls) + the total in the kind-setup hook. Zone low 0xE1 (EB11/009 Etain): q +0 = opponent + private criterion
  0x7E1 (not the attacker / booster via not_battling, not in the battle +0xBC8 list) instead of PC's mid hook.
- events.cpp: BT12/029 Dan Dan granted bind (PC grantbind.c) around the bind act; whole-fight store hist +0x2640 same as PC (zone 0x89 read
  at 0x8d950).
- actions.cpp: D-PR/1416 Lururatye over trigger order: FightActAbilityOverTrigger vtable 0x11ef050, update 0x3653d4, state 0 0x365564 (id list
  12200 / 12401 / 1024 / 1145 / 12400, flag act +0x1b0); hooked, +0x1b0 = 1 for 13690 after state 0.
- stock_check: D-PR/9003 (13199) is data on Switch (its choice row + "Nebula Knight" labels are in the shared fight_ability_select tables the
  bake copies); 17017 (DZ-LBT02/017) only appears in lbt02_e5.c test helpers.
- Unverified in a fight: the return-address test in SetStateHook (same pattern as cost.cpp); Dan Dan only works if the Switch bind act writes the
  type 0x14 records inside 0xc4220 (else it does nothing).
- About 47 of 80 trampoline slots used (JitSize 0x4000).
- LEFT (105): DZ-BT09 author specials (~75), D-IB01 Bomb markers (8), DZ-BT11 E4 510 / 512 originalDress (9: AppendCard state 2 mid hooks),
  0xFA Crowind (4: also cost-paid record, choosable / acceptable hooks, request copy), DZ-LBT02 630 (3: spawns FightActAbilityActivate from
  trigger check state 7, ~10 task functions unmapped), EX35 491, DZ-BT11/105 filter 114, DZ-BT10/T01 place 64, D-PR/1442 (legiondrive.c
  live-only guard; rows are plain 188), G-TD01-03 G units (3).

## 2026-11-13 step 6 = DZ-BT09 "port the rules": 3,089 baked (stock check 3,113 / 3,214), code mod 141,535 bytes, INSTALLED + synced 09:13, untested. Backup subsdk9_before_port7_1113.bak
- FINDING: modloader/native/dd2_modloader.cpp's DZ-BT09 handlers never run. The PC loader runs in donor_bt10 mode (dd2_modloader.log
  "donor v10.6.9 engine loaded through ModLoader; fighters enabled"), which returns right after loading the engine DLL, before any
  install_* of its card handlers (Ezel choice lookup, Mental Pollution / Drago-Unison bridges, Daikaiser stages, ...). They also use an OLDER
  DZ-BT09 numbering (8814 = Belgr there, Dissection Angel now; 8810 Platina Ezel there, Minerva now), and none of their 39 ASCII sentinels
  ("DUN3", "HPT1", "0452", ...) occurs in any row file (mods/dzbt09 compiled, modloader cache, donor_v30 blobs); nothing writes one at run
  time. stock_check.ids_in_code no longer reads the loader. The only live DZ-BT09 code is in the engine (mods/shared/native/donor_bt10_111).
- (A first attempt added the loader's 7 choice-menu rows to the Switch select table; reverted: they would have hit the wrong cards.)
- Ported: ride limits (actions.cpp, ride check PC 0x1401151e0 -> Switch 0x103558: Minerva 8810 / 9110 / 9222 / 9304 only by her own ability,
  EX01 9051 only during 9054's), action 511 / status 515 soul lock (world.cpp: query zone match PC 0x14011bee0 -> 0x10c9c0; counting scope =
  conditions < 1000 in main.cpp, numbers 99-129 in cost.cpp, per_x_amount 0x330b70, CONT update act 0x360b40 [vtable 0x11ee9c0]), filter 105
  (filters.cpp pair builder: order-zone names via query init 0x108aa0 / cq_zone / collector 0x108de0 + 0x8a070; none -> private criterion
  0x7E2), circles 20 / 21 (filters.cpp: circle test PC 0x140312ca0 -> 0x34b9e0), history subject 0x10000000 (history.cpp 1000 / 1001).
- Checker: 8808 / 8812 test helpers and 8818 (Heartblaze: PC code only changes how 16 G units' Stride asks) are not engine rules; 8850 is
  names.cpp's number 131; select cond_kind high halves = modes like effects (no PC code reads them).
- Donor update fallout fixed: names.cpp number 141 now counts 30101 (DZ-BT12 ids +12000); every other id in the code mod still matches.
- NOT covered: the new "collabs" mod (90 cards, 55 flagged by engine code: COLLAB MK ride lock / crests, COLLAB LB filters 185-187, ...) is
  not in bake.py's mod list yet.

## 2026-11-13 step 7 = collabs (Mushiking D-BT11/EX, Quintuplets D-BT12/EX + D-PR/573, Love and Berry DZ-BT05/EX): 3,182 baked (check 3,182 / 3,214), code mod 153,366 bytes, INSTALLED + synced 09:34, untested. Backup subsdk9_before_collabs_1113.bak
- New collabs.cpp (kill switch group "collabs"), port of PC collab_mk.c / collab_qq.c / collab_lb.c. New Switch addresses: order play check
  PC 0x140132c70 -> 0x127510, order-zone gate PC 0x140114ea0 -> 0x104e20 (PutOrderZone's call returns to 0xd1ac4), FightActPutOrderZone
  vtable 0x11d7618 / update 0xd198c, FightActPutDrop vtable 0x11f0400 / update 0x3716cc, damage step hit events PC 0x1400d1350 -> 0xabe50,
  FightStandPhase update 0xbd644 (states 0-8), FightActGetCrest update 0xca6e4, "your unit" event handler PC 0x1402d7aa0 -> 0x311500,
  battle attacked-list append PC 0x14014dc80 -> 0x148910, battle_attacker 0x1482f4, cost-part lists hist +0x2570 / +0x2578. Act classes are
  found from their name string: scratchpad tool actvt.py (GetName -> vtable; Switch update = slot 39).
- Wired into the shared hooks: conditions 1210-1212 / 1225 / 1240 (main.cpp), actions 591-593 / 605 / 606 / 620 (legion.cpp), 594 -> status
  550 (world.cpp), events 650 / 651 / 665-667 / 680 (events.cpp EventsDispatch) + marker 0x10F, crest store records (history.cpp), numbers
  197 / 198 / 205 / 206 (cost.cpp), filters 175 / 185-187 (filters.cpp), ride lock of the 3 crests (actions.cpp ride check).
- Donor update fallout (10.6.145): BT15/007's fixed-total select is zone low 0xE3 now (0xFD = Mushiking "one per filter pair", set in the
  select kind setup: req +0x291 when +0x28F), BT14/019 Wisteria uses 0xF7 ("any card chosen in select 0") - both ported in filters.cpp.
- bake.py: 'collabs' in STANDARD (no packs; cards by the DLC grant rows; the 3 crests have copies 0 like the other crests / tokens).
- LEFT (32): DZ-BT11 E4 originalDress 510 / 512 (9), Crowind 0xFA (4), D-IB01 markers (8), DZ-LBT02 630 (3), EX35 491, DZ-BT11/105 filter 114,
  DZ-BT10/T01 place 64, D-PR/1442, G-TD01-03 G units (3), DZ-BT12/FR39 + SR38 (text without ability rows: a data gap in mods/dzbt12).
- Review checks done: PutOrderZone and PutDrop are both allocated with 0x1A0 bytes on Switch (0x334570 / 0x35e698 vs 0x98048 / 0xb15f0 ...),
  vptr = vtable start + 0x10, both updates use the card list +0x14C / +0x158 -> the vtable swap is as safe as on PC. Hit events 0xabe50 has
  one exit through set_state(9): 666 / 667 fire once per battle. Donor 10.6.145 sweep: only 0xFD -> 0xE3, 0xF7 and 30101 moved (all ported).
- KNOWN GAP (since the first port): the PC loader applies modloader/cache/runtime/donor_v30_retail_replacements.bin (21 rows) and
  _additions.bin (16 rows) to RETAIL cards (ids 312 342 462 492 702 732 6710 6791 6818 6830 6905 7903 7905 7999 8001 8008 8011 8020 8022
  8083 8091; key = the row's leading bytes, dd2_modloader.cpp ~5440-5485). bake.py does not, so those retail cards play their old rows on Switch.
- Eden's save was NOT renumbered (renumber_fc02_dzbt12.py migrated only the PC save): Eden decks saved before 2026-11-13 with FC02 /
  DZ-BT12 cards (old ids 18001-18610) now point at collab cards. Not touched.
- Not ported: the PC's fight-start reset of collab notes (turn-keyed, only matters if a fight ends on the turn number a note was made).

## 2026-12-05 restart: bake from the I: install (user: "use I:// version as it has the most content")
- Source changes from our old mods/ test_mods to I:\Dear Days 2 Author (DZ-BT13.3.2 + add-on 1.8.44): the package writes every
  file into the archive (one appended pack 53; 57,387 new + 4,391 changed entries, 46 GB, mostly art). fanmod/backup/data.lpkg.orig
  = the retail index (packs 0-52 untouched), so diff current vs orig by KNOWN paths (card tables, 84 ability tables, card_text);
  no need to recover the 61k path hashes.
- New dry run tools/switch_port/install_check.py -> output/switch/install_check.json: 8,705 new cards + 859 changed retail cards;
  7,791 pass the Switch gate, 1,773 blocked. Name parts taken from the install's card_text column 12 (stock_check.PARTS was our
  old list: 540 false blocks). ids_in_code reads the package source/engine + Modding Stuff/engine/src.
- Biggest blockers (cards unlocked by one code): G engine (gunits.c action 1948 + circle 22 = G zone / Stride: 113+113; gc1.c 918 111,
  1077 39, 1074 21, 911/913/914/915/919), 'handled in code' 120, Legion 1093 (73, fixed below), 1963 (44), author 1350 lookback.c (21),
  author event 750 (18).
- Code mod renumbers: Legion "your vanguard is in Legion" 1013 -> 1093 (legion.cpp/.hpp; 1013 = author's Bomb GC, NOT on Switch);
  names.cpp number 141 Mujinlord id 30101 -> 18201. stock_check _COND 1013 -> 1093. Number-block sweep (author "Numbers of" headers
  vs CODE_MOD): every other code still belongs to the same file the port came from. Scratch backups of the two .cpp in that session.
- NOT done yet: bake.py card source switch (rows/text/art from I: instead of test_mods), new code mod not installed in Eden,
  Eden decks hold pre-renumber ids, switch_codemod/ is untracked in git.

## 2026-12-05 later: bake_install.py + keyword gate
- tools/switch_port/bake_install.py = bake from I: (install_check.check() pass list; retail base = I:'s retail index; changed
  retail cards that pass get I: master row + rows + text, blocked ones stay retail; text columns 0-11 per card + column 12
  whole; races = common.mbb section 9 from I:; DLC grants = I: grant, else 4 if in an I: pack / deck recipe or a playable
  type (not 23 crest / 28 Imaginary Gift); 21 shop packs by code from I: tables; trial decks + fighters as before).
  Output output/switch/DD2 Mod Cards I (old "DD2 Mod Cards" kept as rollback). verify.py: no problems (tables).
- install_check gate added: master fields vs retail (race = data when I: names it), non-retail text badges (TEXT_ICONS ->
  words), rows naming cards not on Switch (fixpoint), vintage G units (no gunits.c), Legion heart-pick rows (action 1948 at
  row +0x50C) DROPPED (Stride-only).
- NEW keywords.cpp (group "keywords"): thunk 0x34e4a0 (PC 0x1403191f0, only caller 0x86048 b) Jump4 -> KwActive: keywords
  45-47 / 50-99 / 146-255 asked as 0 (PC ms3_kw_active + kw_gate). The keyword test fn = 0x34e4b0 (PC 0x140319200, frame
  0x660, `cmp w8,#0x22; b.hi` = not active). Gate: header keywords no longer block (they act as on PC). Built subsdk9 154,076 B.
- Pass count 6,940 of 9,564 (new + changed). Next engine work by yield: G units in vintage 348 (gunits.c: deck builder
  0x140366870, is_g 0x140277770, recipe 0x1402879a0, stride 0x1401332f0, editor 0x140360c50 / tab cycle 0x140368170 - none
  mapped yet; Switch fn 0x3b0650 uses table 0x8a sections 0xf + 0xe, DeckCustom offsets differ from PC), nations 7/8 401
  (collabnat.c page; retail flag table has 16 entries so 7-10 draw nothing, no crash), handled-in-code 112, gc1.c 918 (72) /
  1077 / 1074 / 911-919.
- Art: full run is CPU-bound (~3.6k files / 45 min with other jobs running); cache = "DD2 Mod Cards I.art_cache.json".

## 2026-12-05 evening: synced to Eden + nation 7/8 page map (in progress)

- Art bake done (30,659 card art files); re-bake with the current gate: **6,940 cards** (6,139 new, 801 changed retail),
  verify.py "problems: none" (pass the folder: `verify.py "output/switch/DD2 Mod Cards I"`, no argument = the OLD folder).
  801 "without art" = exactly the changed retail cards (keep Switch art); 350 without a grant = 345 retail + 5 tokens.
- Eden backed up to `H:\dd2_eden_backup_20261205\` (DD2 Mod Cards 16,158 files + DD2 Code Mod), then /MIR synced
  `DD2 Mod Cards I` -> Eden `DD2 Mod Cards` and the keyword-gate subsdk9 (154,076 B) + main.npdm -> DD2 Code Mod/exefs.
  The /MIR removed old-build files of cards the stricter gate now blocks (e.g. DZ-BT09/SEC02 illust).
- Nations 7/8 (401 cards blocked only by nation; 16 Touken has no showcase on PC either, stays blocked). Switch map:
  - flag_draw 0x2a1ef0 (table 0xdf8a8c [16], no bounds check), flag_size 0x2a1fa0 (skips 7-10), second flag-like
    table 0xdf8acc used by 0x2a2010; emblem_draw 0x2a3010 / emblem_size 0x2a3130 (table 0xdf8c0c, -1 = skip).
  - sprite draw tail 0x72a4 -> 0x41dd20 returns at once for sprite -1: nations 7/8 = blank flags, harmless; a sprite
    past the sheet is NOT checked (only add flag sprites with the icon sheet).
  - page draw 0x3c39e0 (via 0x3c30f0, vtable slot 0x11f23b0) -> portrait piece 0x3c3c20, detail 0x3c40c0, list 0x3c4f20.
  - per-item nation int[6] {1..6} at 0x197c210, only load: GOT 0x1259f78 at 0x3c55f0 (item draw);
    portrait base int[6] {0,2,4,6,8,10} at 0x197c228, only load: GOT 0x1259f70 at 0x3c3f04. Redirect both GOT slots
    to int[8] arrays (portrait -1 for 7/8).
  - PC cursor sites are all item+1, so items 6/7 = nations 7/8 with no hook (check the Switch copies still).
  - reserve(page+0x45d0, 6) at 0x3c2958 (`mov w1,#6`, in 0x3c28c0); the ScrollList count store (PC [rbp-0x49]=6 at
    0x14037777f) NOT found yet on Switch: next step.
  - data: nationselect_cardlist.tbb (Switch = I: = 6 sections of 4 u32) -> bake appends sections 6/7 with the author's
    showcase ids 7 {19501, 19511, 19601, 19715}, 8 {20401, 20451, 20202, 20501} (assert they pass); common.mbb
    sections 4/5 rows 7/8 from I: (bake overlays only section 9 today); deck_menu.tbb tbb section 2 rows 7/8 exist.
  - win stats (PC 0x140041300) not mapped on Switch yet.
  - more (same evening): the item draw 0x3c4f20 gets the PAGE and loops x27 < [page+0x138] (count). Page ctor
    0x3c5db4 zeroes +0x128/+0x130/+0x138. Init 0x3c28c0: reserve(page+0x45d0, 6) then creates `capacity` entries
    (stride 0x28 at [page+0x45e8], size/capacity at page+0x45dc/+0x45e0), reserve(page+0x4600, 3) next. At
    0x3c2bb0 `bl 0x440d0(page+0x2c0, page+0x130, 0, 0, 0xc)` then per-cell positions 0x44434(page+0x2c0, i, 0, pos)
    UNROLLED for i = 0..5 (0x3c2c34 .. 0x3c2e58, sprites 0xb3 / 0xbb): cells 6/7 get no position unless added. The
    writer of the count at page+0x138 is still unknown (0x440d0 / the 0x2f45f0 list helpers are the suspects).
    Switch's page is not a 1:1 copy of PC's (no `[rbp-0x49]=6` struct), so this needs a Ghidra pass, not byte hunting.
  - Upgraded retail faces on I: (415 files, 222 cards) are LTXF (PC retail texture format), not 2NBF/DDS: not baked, Switch shows its retail face. Needs an LTXF decoder in xtx.py to bake them.

## 2026-12-05 night: G units in vintage (gunits.cpp)

- Switch sites (all checked against PC gunits.c's):
  - ride deck check 0x3b2160 (menu, card) = PC 0x140366870 (combination count menu+0xd6b4 = PC +0xd2bc, table 0x8a/0xf,
    list menu+0xc09c stride 0xc). Called from the editor add 0x3af3a0 (section 2 path: 0x3b1870 / 0x3b1f80 / 0x3b2070 refuse
    checks, then 0x3b2160 must say yes, add 0x3a3ef0).
  - DeckCustom G fields = PC + 0x3F8: section +0xd698, G flag +0xd69c, format +0xd6a0 (2 = vintage); cursor +0xd4e0
    (PC +0xd0e8); G entry count +0xc144 (PC +0xc14c). Tab enable 0x45f50 = PC 0x140073d60 (cursor, enable, tab), tab count
    0x461f0 = PC 0x140073490. Standard unlock site 0x3b1e14 (strb flag, enable tab 2). Tab cycle 0x3ac210 = PC 0x140368170
    (only caller 0x3ad02c after button 0x40000 on 0x2b1610).
  - Stride check 0x128f90 = PC 0x1401332f0 (status list fighter+0x9a10, G list +0x744 / +0x750, face up 0x1011f8);
    vintage = game (0x1996b10) +0x6A4 == 2 (as PC, seen at 0x10fe74).
  - card data 0x1989158, has_id 0xca68, info 0xca0c (+0x10 = master row) - from 0x29c55c / 0x29c38c (is G = type 0x16).
- gunits.cpp: AllowedHook (trampoline, vintage G unit -> yes), tab cycle + Stride check replaced whole (Jump4). Installed
  from exl_main (the editor runs before any fight), logged on the first condition call ("G units in vintage: ..."); no
  off_gunits kill switch (sd not mounted at boot). Stride onto a Legion vanguard refused in vintage (shortcut, PC needs the
  hearts + rule-check skip). G guard / Stride list hide / vintage recipe G decks / 5th-copy popup not ported.
- Gate: a vintage G unit passes when it has a kind 8 (Stride) row; 159 without one (G guardians) stay blocked.
  7,332 pass (was 6,940). subsdk9 156,086 B (backup deploy/subsdk9_before_gunits_1205.bak).

## 2026-12-05 late: "port everything to get G fully working" - rounds A-C

- Gate fixes first: install_check PACKAGE_ENGINE = newest `Install - *` folder (1.8.44-T -> 1.8.45-T rename had emptied the
  code scan: 42 cards passed wrongly) + assert > 50 sources; G engine tree output/engines/engine_g_test added to the scan
  (false hits 1917/1935/1937/1946/9012 -> NOT_IN_CODE); INSTALL_ICONS from the package's data/icons/icons.json + ours at
  his last +1..+4 (67 G Guardian, 68 Ultimate Stride, 69 GB4, 70 GB8 on 13.3.2): the old TEXT_ICONS turned the author's
  60-62 Imaginary Gift badges into "[G GUARDIAN]". bake_install uses INSTALL_ICONS.
- Round A (gc1.cpp, group "gc1"): filters 906 / 907 / 908 / 911 / 912 through filters.cpp's three hooks, conditions 1074 /
  1077 (battle +0xbc8 attacked list, +0xbfc / +0xc08 hit flags = PC; Switch 0x14899c / 0x1489c4).
- Round B: action 918 with a selector (query 0x8bc90 + collector, copy re-dispatched through legion.cpp EffHook's Orig via a
  lambda); rows with no selector / other stats stay blocked ("action 918 without a selector", 21 cards).
- Round C (gunits.cpp): native G guard = circle 22 in filters.cpp CircleHook (G zone 0x12, face down, first copy, owner not
  turn player game+0x33D8, gguard_available: vanguards record+0x2C >= 3, face-down non-Stride card, <= 3 face up), circle 23
  face up in G zone, Stride list hide on FightStrideStep update 0xbcb24 (vtable 0x11d4eb8 slot 39; player step+0x194),
  find ability 0x106610 (card, kind, index) = PC 0x140115710. Gate: circles 22 / 23 handled, no-Stride-row rule removed.
- Passing: 7,297 (fixed gate) -> 7,450 (A) -> 7,556 (B) -> 7,671 (C). subsdk9 160,885 B. Eden: 7,556 + round A/B synced,
  round C syncing. All untested in game.
- Bake helper: output/switch/bake_and_sync.ps1 (bake -> verify -> sync cards + code mod, stops when verify reports problems).
- Round D (same night): event 1963 (G guardian cost discard: events.cpp DiscardActHook, act flags 0x100, resolving row circle 22,
  source without a Stride row; dispatcher default matches), filter 919 (no Stride row), zone lows 0xE4 / 0x1A4 (filters.cpp
  ZoneHook: the game's 0x12 then q+0x5FE / q+0x633, both offsets read in the Switch zone-low cases 5 / 0x65), Time Leap
  (gc1.cpp: action 914 via legion.cpp EffHook, filters 905 / 915; reset when the turn number goes back). 7,777 pass.
  subsdk9 164,242 B.
- Kept blocked on purpose: master clan 1 (Cray Elementals, 22 G cards): no retail card has clan 1, the value indexes the clan
  logo sheet with no bound on Switch (PC needed cardfilter.c's sprite guard after the Touken crash). Touken (nation 16 /
  clan 27, 147): nation page work, PC lists it nowhere either.
- G still blocked (822 at the start of round D): handled in code (per-card gc1.c lists, ~30), events 1955 / 911 / 914 / 954 /
  958-959, actions 919 (Engorge) / 915 / 1949 / 1972 / 1944 / 1968, numbers 951 / 954 / 959 / 963, active values 8 / 20000,
  action 918 without a selector (21), cond 1094 / 1080 / 1013, Stride onto Legion hearts, vintage recipe G decks.

## G round E (2026-12-06)
I: is now 1.8.46-T (condition 1095 = GB count). The gate went from 7,679 (new I: rows) to 8,111 passing.
- cond 1095: the game's GB count, Switch 0x169c30(fighter, card, n) = PC 0x140169670 (check word 0x52801761 at +0x20). Shortcut: PC's 946 "regarded as G units" not added.
- cond 1094: this ability's store results, store query Switch 0x1472b0 = PC 0x14014c770 (words 0xd101c3ff, +0x20 0xb9800c68).
- cond 1078 + action 919 Engorge + event 915 (marker 0x103 = your other unit).
- events 1955 / 1967: Unstride step Switch 0xd93dc = PC 0x1400f5e10 (words 0x39447008, 0x340002c8, +0xa8 0xb944c408), events.cpp UnstrideHook.
- events 911 / 913 / 914: from history.cpp g_hist_events (turn-list type 18; store kinds 0 / 0x11 bind -> hand).
- numbers 951 / 954 / 958-962 / 963 / 964 (gc1.cpp Gc1Number, from cost.cpp NumberHook): synthetic selector 0x470002 face-up G zone.
- filter 913 (not / is chosen in select N), action 915 (= action 236 with the first chosen card's id).
- bt17.cpp LB_IDS + the 16 G LB4 enablers.
- Gate audit: 68 false "handled in code" ids -> NOT_IN_CODE (17600 Glendios = colour only, unlocked 29 cards); the G units only named in gc1.c Stride-cost lists -> NOT_IN_CODE. Fenrir 22671 stays blocked (needs the revelation veto).
- Still blocked (biggest): nation 7/8 page (401), handled in code 30, clan 1 (26), cond 1350 lookback (21, author's), rarity 16 (20), active_value 8 (16), action 1949 Success (14, needs a power read on the status-append path), 918 without selector (11), 1972, 1968, 1944, filter 903.
