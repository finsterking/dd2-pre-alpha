# active-memory handoff: VGDD2 G era - C1 recheck, G keywords, G-BT05

**Handoff #1** · 2026-11-17 · Lineage: #1 (2026-11-17): C1 test mods rechecked + fixed, G keyword catalogue for every clan, keyword pieces built (all but Dark Device / Afterimage), G-BT05 first test build

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** bring every G-era Cardfight!! Vanguard set into Vanguard Dear Days 2 (VGDD2) as VINTAGE test mods, testable in vgsim; schedule part C2 (G 2016) now, starting with G-BT05.
- **Done looks like:** each G release has a clean test build in `output/test_mods`, audited in vgsim (0 crashes, rows exact or labelled INEXACT), nothing installed until the user says so.
- **Current focus (user's order):** build every G keyword of every clan BEFORE its set comes up, "in order", then go back to the sets.

## 2. About the user (as relevant to this work)
- Runs a big VGDD2 fan mod (vintage sets for the original mod author; ModLoader + own engine DLL `dinput8.dll` + own rules simulator vgsim).
- Writes short, casual messages with typos; gives direction in one line ("Build in order", "Continue").
- Wants work done autonomously, tested in vgsim, never in the real game by Claude.

## 3. Style & communication
- **Language:** English.
- **Tone:** plain, direct; explain in game terms (cards, rows, keywords), not tool internals.
- **Reply length:** short status lines while working; a clear closing summary at the end of a turn.
- **Formatting:** markdown, bullets, links to files as `[name](path)`; tables for data.
- **Working style:** act, don't ask, for things settled; ask only for real choices (installing, scope).
- **Avoid:** installing anything, launching the game, rebuilding shipped engines without need, whole-file rewrites of files other sessions edit.

## 4. Hard rules (word for word)
1. "check over all the c1 mods for vintage fix anything and get ready for c2" (done; see section 10)
2. "brake down the key words to there basics on what they do it wil make it easyer"
3. "it was an example not the skill layed out" (the Time Leap line was only the FORMAT; keep the real rules)
4. "u should do all the keywords from evey clan befor they show up"
5. "Build in order"
6. "if u need to the super mod clams to have all of this in there already" + "so u can see and improve it" (read the Super mod DLL as reference and do better, not copy)
7. From memory (standing rules): never touch the real game files outside the mod workflow; never launch the game for tests (vgsim only); test sets stay in `Modding Stuff/output/test_mods`, never `mods/`; G engine pieces only behind `#ifdef DD2_G_TEST` and never installed without the user's ok; heavy Python via `tools/capped.py` (RAM cap), one heavy job at a time; use `python -X utf8`, never `python3`; use `cmd.exe`, not bare `cmd`; mirror every engine change in vgsim the same turn.

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Started G-BT05 card rows one by one | Break keywords into basic steps first, and build ALL clans' keywords before their sets |
| 2 | Read "time leap put unit to bottom of deck call one unit one grade higher" as a possible simplified rule | It was only an example of the plain-steps format; keep the real Time Leap |
| 3 | Planned new engine code for Charge / Engorge | Look at the Super mod's DLL, then improve on it (done: native marker rows instead of engine code) |

## 6. Decisions
| Decision | Why |
|---|---|
| Keyword catalogue in `notes/sets/g_keywords_basics.md`, status ready / map / build per keyword | user rule 4; build order by first set |
| Hollow needs no work | native in exe: status 208 (action 379), keyword 30, cond 321 / 322, events 410 / 411 |
| G guardian = importer map: their event 446 -> 311, action 832 -> 299, cond 732 cleared, + hidden return row BT01/073#0 on circle 9 with action 207 | gunits.c already offers circle-22 rows and checks the conditions; shape proven by vgsim gguard_test |
| Blaze = drop their action 903 (like Harmony's 993) | native event 46, cond 43, marker row via action 18 + filter 8 |
| Darkness = cond 1000 subject 70 (PutSoul) count 1 >=; Unite = cond 1000 subject 50 (EntryRearguard) count 2 >= | installed engine's history condition 1000 |
| Charge / Engorge = importer STATES: their 916 -> action 88 grant of a hidden marker row; their 806 -> cond 7 + filter 8 keyword 200+N; engorged keyword 201 (empty row D-BT05/039#1), charging keyword 202 = D-LBT03/001#1 without its draw, triggers 299 / 21 / 417 (end of its battle -> deck bottom) | improves on the Super (fake status / side table + DLL code); native only, any unit can be charging |
| Their 808 -> native 59 (retired) / 45 (called) / 28 (put into deck) for subject_value 15 / 4 / 41 with count 1 cmp 1; others flagged | 162 rows use 808; only these have native yes/no checks |
| New test events 918 "a rear-guard (either player's) is locked" (fired beside 590 in bt12_e1.c to both players) and 919 "beginning of your opponent's main phase" (58 re-fired to the other player from markers.c firecore_hook), both in gc1.c | exe has no such events |
| Time Leap tool gets `pick` ("0x210000" this unit / "0x2e0000" that unit) | zone low 0x89 needs a chosen card |
| gc1.c action 917 no longer hooks retire_allowed; buddyfight.c's Soulguard hook calls gc1_retire_refused under DD2_G_TEST | two hooks on 0x140115110: the second failed |

## 7. Changed / rejected
- G keywords per set as they come → all keywords first (user rule 4)
- Engine "unit state" piece for Charge / Engorge → importer STATES with native marker rows (better than the Super's way)
- Hollow listed as "build" → ready (native)
- G guardian / Darkness / Unite / Blaze "build" → importer maps
- Copying rows from our own mods (EB07/004) as build sources → ❌ impossible: build sources are only retail rows and `super:` rows
- Shared `name_part_not.h` for test cards → ❌ test lines go in private `output/test_mods/_test_name_part_not.h`
- Touken Ranbu keywords (Hissatsu, Shinken Hissatsu, Homare, Nitou Kaigan) → left out unless the user asks

## 8. Data & facts (exact)
| Item | Value |
|---|---|
| Installed engine | 10.6.189; another session built 10.6.191 / 193 / 194 today (not installed by us) |
| Plain build check (shipped engine unchanged) | core `01d86963dc32f8337dca5baa5af0d0939eef0b97384c5a8b5911e0c6ea1a856c`, fighters `67f60e83b90e8483f9c1f05581675b8f8a0bf90d7e4d37c094164746c3f8d891` = 10.6.194 |
| G test engine | `Modding Stuff/output/engines/engine_g_test` (copy of mainline + CL=/DDD2_G_TEST), self test 0 failed; run `build\selftest.exe "<full path>\engine_g_test\dinput8.dll" "I:\Dear Days 2 Modded\VGDD2.exe" build\selftest.log` (a bare `dinput8.dll` loads Windows' own copy and crashes; `build.bat test` points at a missing ..ackup\VGDD2.exe.orig, so build without `test` and run selftest by hand) |
| Mainline engine source | `I:\Dear Days 2 Modded\mods\shared\native\donor_bt10_111` |
| G test numbers in use | actions 913-917, events 912 / 913 / 914 / 918 / 919, conditions 1071-1076, filters 904-911; Buddyfight uses events / actions 920-943 |
| Free next | action 918 / 919, condition 1077+; zone lows 0xE5-0xE7 (0xE4 = Dark Device) |
| Card id plan | C1 20000-20999 + 21100-21999 (retail 21000-21092); C2 22000-23999 (free except G-BT05's own); C3 24000-25999, C4 26000-26999, D 27000-27999 (free) |
| G-BT05 | ids 22000+N, SP 22120+nn; parts 453 Gauntlet Buster, 454 Chaos, 455 Detonix; next G name part 456 (non-G parts sit at <= 412 and 600-631) |
| G-BT05 test build 0.1.0 | 117 specs, 13 SP (SR02 Pentagonal Magus skipped = vintage promo PR/0080); 2400 fights 0 crashes; 200 / 202 rows covered; negatives 0 failed; exe checks 0 |
| C1 recheck | 15 sets vgsim-only, 100 fights / deck: 0 crashes in 30 passes, 0 new scenario / negative / row findings; G tests 32 / 32; suite 690 tests, 1 FAIL = test_buddyfight TriggerOrderPower (not ours) |
| Super sub-events (event 499 + 0x780002fa, trigger grade) | 4 / 5 / 14 = hand-wired on G-BT05; 7 -> 0x103013E; 17 -> 0x1030396; 18 -> 919; 6 -> 911; 13 -> 443; 20 = Afterimage (no event yet) |
| Marker 0x103 | high half: "the event card is another card than this one" |
| Keyword counts (G era, Super data) | Stride 633, GB icons 1470, heart 190, G guardian 185, LB 73, Forerunner 62, Harmony 60, Brave 51, Wave 48, Legion 48, Bloom 43, Darkness 41, Ritual 40, Delete 37, Burst 35, Magia 34, Unite 34, Resist 31, Oracle 29, Blaze 25, Time Leap 23, Hollow 23, Rescue 23, Shadowstitch 23, Thunderstrike 21, Charge 21, Engorge 21, Dark Device 20, Rush 18, Dominate 17, Afterimage 13 |
| Super DLL | `F:\DD2 Super mod\dinput8.dll`, image base 0x2b5e90000; state check FUN_2b5f11ae0 (rva 0x81ba0), lookup FUN_2b5eb8080 (rva 0x28080) |

## 9. People, terms & names
- **People:** the original mod author (donor packages, Shonagon-Sei); other Claude sessions edit Buddyfight, engine and vgsim files the same day.
- **Terms:** C1 = G 2015 releases (done), C2 = G 2016 (G-BT05 ... G-TD10); "Super mod" = DD2 Super mod (F:\DD2 Super mod, data extract F:\DD2 Super Mod Data); STATES / G_GUARD / BLAZE / EV2FA / RESULT_808 = sections of `import_super.py`.
- **Names in use:** `tools/mod_pipeline/run_set.py SET VERSION [--only vgsim] -n N -j J`; `g_ids_free.py`; `g_new_parts.py`; `time_leap.py`; `check_name_parts.py`; `tools/capped.py`; `notes/sets/g_era_status.md` (board); `notes/sets/g_keywords_basics.md` (catalogue).

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| C1 test mods (15 sets) | rechecked clean | `output/test_mods/vintage_g_*` 0.1.0 | logs `output/c1_recheck_20261117/` (run_all.sh rerun recipe) |
| Keyword catalogue | current | `notes/sets/g_keywords_basics.md` | statuses + build order |
| Engine events 918 / 919, gc1/buddyfight retire fix | built (test only) | gc1.c, bt12_e1.c, markers.c, buddyfight.c, vgdd2_engine.c | vgsim mirrored in engine.py / interp.py |
| Importer maps (G_GUARD, BLAZE, Darkness/Unite, STATES, RESULT_808, EV2FA 7/17/18) | written, all 22 `sets/g_*/_data/import_super.py` copies patched identically | | not yet run on a real G-BT07 / G-BT09 / G-BT10 card |
| Dark Device | BUILT 2026-11-17 (test build) | gc1.c zone low 0xE4, mainline + engine_g_test in sync | cond kind 6 on 0x100E4; importer 813 mapped (other 813 shapes flagged); vgsim mirrored + 0x12 column flip fixed; self test 0 failed; plain build = pins 01d86963 / 67f60e83 |
| Afterimage | BUILT 2026-11-17 (test build) | gc1.c event 914 from hist_append_hook (store kinds 0 / 0x11), mainline + engine_g_test in sync | EV2FA 20 -> 914 (16/17 rows; G-BT10/077 flagged); vgsim mirrored; self test 0 failed; plain build = pins |
| G-BT05 | first test build | `output/test_mods/vintage_g_bt05` 0.1.0 | 18 flagged rows left: 005, 007, 009, 016, 029, 030, 034, 040, 044 Dogetts, 057, 065, 085, 086, old-text 012 / 015 / 018 / 021; then audit + board row |
| G-TCB01 | specs partial | `sets/g_tcb01_the_reckless_rampage` | make_specs stops: G-TCB01/013 needs OLD_TEXT (errata) |
| Tool fixes | done | g_ids_free.py (all donor packages), g_new_parts.py (skips other mods' numbers, warns on clashes), carddb.py (hash long cache names), make_sp.py (skip missing main, EN face fallback), check_name_parts.py + carddb read `_test_name_part_not.h` | |

## 11. Next steps
1. ~~Dark Device~~ done 2026-11-17 (zone low 0xE4).
2. ~~Afterimage~~ done 2026-11-17 (event 914).
3. ~~Rebuild engine_g_test~~ done 2026-11-17: self test 0 failed, plain build = pins 01d86963 / 67f60e83.
4. G-BT05 DONE 2026-11-17: 0.1.1, audit 191 ok / 15 INEXACT, 0 crashes. G-FC02 0.1.0 built (parts 456-469), audit next.
   New G test pieces: action 918, condition 1077, filter 912; vgsim action 101 (see notes/sets/g_keywords_basics.md).
   Follow-ups: G-BT05/101 Tick Tock time-leap return lost (holder moves to soul), 054 revealed-rest, 095 Lost City, per-zone CONT power (G-BT08).
5. G-FC02 DONE 2026-11-17: 0.1.0, audit 96 ok / 8 INEXACT, 0 crashes (C2.1 complete). Engine filter 912 added; plain build = 10.6.195 pins ef5394bf / 8ac3c79a.
6. G-TCB01 DONE 2026-11-17: 0.1.0, audit 198 ok / 8 INEXACT, 0 crashes; Engorge pieces action 919 / event 915 / cond 1078;
   importer write-order + marker-index bugs fixed (all 22 copies); LB4 ids 22256 / 22279 in bt17.c under DD2_G_TEST.
7. **Next action:** C2.3 = G-BT06 + G-TD08 + G-SD01 (Mar 2016): give G-TCB01/013 its OLD_TEXT, finish G-TCB01 specs, import, build, vgsim
   (G-TCB01 also exercises Afterimage: 010 / 024 / 027 / 028 / 043 / 045 / 047 / 048 / 053).
5. Back to G-BT05's 18 flagged rows, audit, board row; then C2 order (G-FC02, G-TCB01, G-BT06 ...).

## 12. Open questions ⚠️
- None blocking. Side items told to the user: part 263 "Blaster Blade Liberator" has two Japanese spellings (vintage_bt12 vs vintage_bt15), harmless now; the failing Buddyfight vgsim test belongs to another session.

## 13. Re-attach checklist
- Nothing to attach: everything is on disk (`Modding Stuff/notes/sets/g_keywords_basics.md`, `Modding Stuff/notes/sets/g_era_status.md`, memory `g-era-sets-run.md`, `feedback-keywords-first.md`).

---
<sub>Audit: 13/13 sections · 7 rules · 3 corrections · 18 data points · secrets removed: none found · generated by active-memory</sub>
