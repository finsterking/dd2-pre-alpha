# active-memory handoff: adopt-13 (VGDD2 phase 1: DZ-BT13 adoption, Tester Pack 1.8.29-T installed -> 1.8.30-T + faster pre-install check)

**Handoff #2** · 2026-11-28 · Lineage: #1 (2026-11-28): adopt-13 adopted DZ-BT13.0.3 -> 13.0.5, rebuilt 28 shipped mods, packed 1.8.28-T, prepared 1.8.29-T in a bench; #2 (2026-11-28): adopt-13-b: 1.8.28-T install FAILED (badge 64), user picked 13.1.0; built _clean_base_DZ-BT13.1.0, testers 1.8.29 (built), 1.8.29-T with 16 C3 sets INSTALLED on I: and read back; commander approved a faster pre-install check for 1.8.30-T.

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** You are **adopt-13** (3rd session of it), phase 1 lead of the VGDD2 C3 team (VGDD2 = Cardfight Vanguard Dear Days 2 fan-mod workbench `I:\Dear Days 2 Modded\Modding Stuff`). Next: (a) make the pre-install check_addon_build fast (approved plan, section 11); (b) 1.8.30-T = G-BT13 0.1.1 + FC04 0.1.4 + CB06 0.1.4 + BADGE_PX[65] + Witch engine hook (vt82) + frozen park copy, install on I:, RESULT; testers 1.8.30 if asked.
- **Done looks like:** faster check proven (forced-full vs cached give the same pass / fail on the 1.8.29-T data); 1.8.30-T installed on I: and read back; <= 6 zips.
- **Why:** user's plan `Modding Stuff/notes/handoffs/plan_dzbt13_then_c3_20261127.md`; user wants all of C3 to test in game.

## 2. About the user (as relevant to this work)
- Owner of the fan-mod project; plays / tests in game themself (Claude never launches the game). Credit in shared packages = "Tristen".
- Works through a team of Claude sessions; the **commander** relays user decisions. Commander #5 = `local_b6ec9497-b398-4e86-ac63-da8d909a4aa4`; **a new commander #6 takes over shortly** (user's order): the board `notes/sets/g_era_status.md` + its handoff will name it. Report to the new id once it messages you.
- Siblings: g-engine-3 `local_f5b6e5d7-1c20-4cf6-9f1a-fdc9d7637890` (only engine writer; replaced g-engine-2 local_52f6300e, which is off); ids-sprites `local_7ec65b85-e876-4820-ae19-fc1729e188ca` (name parts, ids, BADGE_PX; also called ids-sprites-2); bug-desk-3 `local_ab66152d-b6a6-4730-92c3-927f9f1281f2` (installer speed fix); builder A-2 `local_3bc6ee29-6d6d-4478-966e-82bf55584aee` (BT12, BT13, took CB06 + FC04 parks); builder B-2 `local_ebb9c52e-de0f-478b-b9b9-eb5f540fd7c4` (STOPPED, red; c3-builder-b-3 may follow). Old adopt-13 = `local_3cd7e95e-b999-46c3-8013-9a1cb5053921`.

## 3. Style & communication
- **Language:** English.
- **Tone:** plain, direct, short sentences ("ponytail" lazy-senior-dev mode: smallest complete change; end with what was skipped / risks).
- **Reply length:** short status; reports to the commander self-contained, first line = what it is about.
- **Formatting:** bullets; file links as markdown; PowerShell blocks tagged `powershell`.
- **Working style:** do the task, report at milestones (start, packs built, install RESULT). Heavy jobs via `tools/lane.py` in a VISIBLE Terminal tab. Task list (update_plan) + wrap_up each turn. Builders: tell them "packed" / "installed" so they can touch their folders / the park file again.
- **Avoid:** guessing data (JP titles etc.); blind retry loops; touching `mods/` with test builds; Japanese text in PowerShell args (edit files with Python / Edit instead).

## 4. Hard rules (word for word where given)
1. Never launch the game. Say "checked by the tools".
2. "The author's numbers always win clashes; ours get renumbered. The user's decks and saves are kept."
3. "Heavy jobs go through `tools/lane.py` (2 heavy 6 GB + 2 light 1.5 GB) in a visible Terminal panel tab."
4. "No python3 in Bash. No Japanese in PowerShell args. Deletes go to the Recycle Bin. At most 6 zips in Tester Pack."
5. "Commit nothing unless the commander says so."
6. "Standing user yes for builds, id moves, engine ports and I: installs. H: gets a built testers zip only, no install."
7. "Anything outward (PR to the author, Discord) needs the user's yes, asked through the commander."
8. Only the commander edits the board `notes/sets/g_era_status.md`. g-engine-3 is the only engine writer.
9. Test builds go to `output/test_mods`, never `mods/`.
10. "If anything fails twice, stop and tell me; no blind loops." (commander #5)
11. Card ids < 32768. Never touch the real game `E:\...\steamapps\common\VGDD2`.
12. Run Python as `python -E -X utf8` (`-I` breaks PIL imports); heavy runs capped.
13. Commander #5 2026-11-28: "NO skipped checks": check_addon_build + his modtool load_icons / name-part dry run BEFORE every install.
14. User 2026-11-25: "dont back up the game that takes too long" (install with -NoBackup; save is still backed up / untouched).

## 5. Corrections log
| # | Claude did | The user / team wanted |
|---|---|---|
| 1 | Said our shop tiles move 75 -> 78 | 76 (ours follow his last sold pack DZ-BT13 = 75) |
| 2 | Said shop bought marks need rotate_shop_bought for the tile shift | No: bought marks are shop DECK rows; pack tiles carry none |
| 3 | First diff said "name parts unchanged" | His card SPECS declare parts (430-438, then 439/440 in 13.1.0) -> PART_REMAP |
| 4 | Rebuild wrapper rmtree crash | skip rmtree if the test copy is missing |
| 5 | Wrapper hit the "must not sit in mods/" guard | fixed; mods/ never written |
| 6 | Planned testers 1.8.28 | skipped; testers got 1.8.29 |
| 7 | Asked to redo pr06 | pr06 0.1.7 had completed |
| 8 | 1.8.28-T: pre-install check_addon_build skipped -> install died on badge 64 after a 70-min card build | run every check BEFORE the install (rule 13) |
| 9 | Commander asked testers on vt79 | vt79 is 13.0.5-based; testers need the 13.1.0 re-port (vt81) |
| 10 | Install script ran check_addon_build on $N\data (his unmerged package) | run it through cab_1_8_29.py (builds the merged package.json) |
| 11 | Recycle/zip-count regex '\_clean_base' broke in PowerShell | use '_clean_base' |
| 12 | Watched make_tester_addon with Git Bash `ps -W` (no command lines) | use PowerShell Get-CimInstance Win32_Process CommandLine |

## 6. Decisions
| Decision | Why |
|---|---|
| Option A: no 1.8.28-T retry; 1.8.29-T on 13.1.0 | user picked A |
| Testers' zip gets NO C3 | user: testers only get sets the user approves |
| 1.8.29-T = 16 C3 sets (FC04 0.1.3), G-BT13 -> 1.8.30-T | commander cut-off (user waited for BT12) |
| G-RC01 JP title = "Revival Collection" (EN-only set) | commander |
| G-BT07 ships 0.1.14 (= 0.1.13 heart fix + renumber; card 23050 steps[1].selects[0].zone = 0x360006) | checked in compiled rows |
| NeNe / ウィッチ Witch = known add-on shortcut, shipped; fix = g-engine-3 partalt.c in vt82 | check_name_parts KNOWN list; commander |
| Faster check plan approved: 1 measure, 2 content cache, 3 overlap, + frozen park copy | commander #5 |
| 1.8.30-T base (13.1.0 or new 13.1.1) | user's call (open) |

## 7. Changed / rejected
- 1.8.28-T install on 13.0.5 → FAILED (his 13.0.5 modtool takes badge codes 50-63 only; our G Guardian was 64) → skipped.
- Testers 1.8.28 → testers 1.8.29.
- Testers on vt79 → vt81.
- FC04 0.1.4 for 1.8.29-T → 0.1.3 (0.1.4 failed name_parts then; now cleared for 1.8.30-T).
- g-engine-2 → g-engine-3.
- ❌ Guessing JP pack titles.
- ❌ "his changed cards + ours" check without a cache (ours alone ~50 min).
- ❌ Mirroring the failed game folder as a backup (would overwrite the last good mirror).

## 8. Data & facts (exact)
**Bases:** `I:\Dear Days 2 Author Package\Tester Pack\_clean_base_DZ-BT13.1.0` = 13.0.5 base renamed + 13.1.0 update on top (output/addon/clean_base_13_1_0.py; recycled data/cards/nebula_knight_path.json + art face; manifest 11773 files, size+crc32, 0 bad; 148 engine files = his git 54d4a3bc). 13.1.0 update folder `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.1.0-update-from-DZ-BT12.1.0`. His 13.1.0 modtool FREE_ICON_CODES = range(50, 114); his badge 64 = Rebirth; ours G Guardian = 65.

**1.8.29 engines (main make_addon_engine 326ade04):** vt80 Tristen sha1 3CA005DDD6FA32093FD8FE97BA34C2C800909D16; vt81 testers BCBBE1ABF3465F97223C5A701A3A1B9BCF942C75; self test 0 both.
**1.8.30 engines (main make_addon_engine 84a983a0, g-engine-3):** vt82 / vt83 + partalt.c (Witch 魔女 also matches ウィッチ); g-engine-3 bench sha1 tristen 0a43b2fc / tester c6efe7c6. Self test with `output/addon/selftest_exe/VGDD2.exe` (NOT the I:\Dear Days 2 Modded copy: ~39 false failures). TESTER_VERSION / TESTER_NUMBER still "1.8.29": set "1.8.30-T" / "1.8.30" at pack time.
**install-addon.exe:** 1.8.29 = 9E3F811A9CB9BC5EACACFC71BC162A7DBBA92F17 (backup output/backups/install-addon_1.8.29-T_9e3f811a.exe); 1.8.30 = 36acdc0a (main addon_install.py 6c7b8e6c = c8de1cb2 + BADGE_PX block).

**Testers 1.8.29 (built 10:35, H: not installed):** 1476 cards; VGDD2-Vintage-Addon-1.8.29.zip 333,711,000 B; VGDD2-RP-Fighters-1.8.29.zip 116,738,340 B; check_addon_build 5454/5454 cards, 9404 rows; preinstall 0 problems.

**1.8.29-T RESULT (installed 14:30:51):** 3791 add-on cards (7769 total); zip 820,342,144 B + RP 116,738,340 B; install rc 0, 3355 s; status cards 7769/7769, fighters 64/64, files 11773 current, fingerprint 3764-1FF6, lobby dd2fan.84; dinput8 3CA005DD = vt80 MATCH; real save differences 0; 0 x 18701, 0 x 13199 (D-PR/9003; his swap to D-PR/1247 id 13808 only hit the sandbox); pre-checks check_addon_build 7769/7769 cards 14474 rows (11:55-13:33), his load_icons 50-65 ok, name parts 247 ids 0 clashes.
**C3 in 1.8.29-T:** RC01 0.1.2, TD11 0.1.3, TD12 0.1.2, TD13 0.1.2, TD14 0.1.2, TD15 0.1.2, LD03 0.1.1, CHB01 0.1.7, CHB02 0.1.8, CHB03 0.1.7, BT10 0.1.12, BT11 0.1.5, BT12 0.1.4, CB05 0.1.5, CB06 0.1.3, FC04 0.1.3.
**1.8.30-T queue:** vintage_g_bt13 0.1.1 (JP 究極超越 in main G_PACKS; ids 25801-25910, SP 25921-25932, Re 25941-25945; 127 cards; 74 parks added), vintage_g_fc04 0.1.4 (built 11:38; name_parts 0), vintage_g_cb06 0.1.4 (7 Delete rows unparked: 008#1, 016#2, 019#1, 020#0, 038#1, 045#0, S06#1), BADGE_PX[65], Witch hook (vt82), frozen park copy. g_parked_abilities.json now 184 keys (A-2; backup output/c3_builder_a/g_parked_abilities.before_unpark_20261128.json).
**Zips now (6):** Tristen's Install: 1.8.29-T x2, 1.8.27-T x2 (backup); Testers Install: 1.8.29 x2. 1.8.30-T build must recycle one family's old pair (e.g. 1.8.27-T once 1.8.30-T is installed, keep 1.8.29-T as backup).
**C3 JP titles:** in main make_tester_addon G_PACKS (table `notes/sets/g_c3_jp_titles_20261128.md`). C3 shop tiles 103-113 (RC01 103 ... BT13 113); no tiles: G-TD11-15, G-LD03.
**PART_REMAP (make_tester_addon):** 410-423 -> 488-501; 430-438 -> 510-518; 439 -> 519, 440 -> 520.
**Check timings:** testers cab 5454 cards ~30 min; -T cab 7769 cards ~98 min (superlinear; RAM cap 5000 MB suspected, not measured).

## 9. People, terms & names
- **Terms:** -T = Tristen's pack (I:); testers pack (H:, built only); C3 = G sets RC01..BT13 (2017); cab = check_addon_build run via cab_1_8_29.py; lane = tools/lane.py slot; bench = private copy (`bench_adopt13/addon`, now = main except addon_install.py: pull main before 1.8.30).
- **Install target:** game `I:\Dear Days 2 Author`; sandbox `I:\Dear Days 2 Author\_sandbox_profile`; real saves `C:\Users\finst\Saved Games\VGDD2\SAVELOAD\SV_00*.dat`.
- **Tester Pack:** `I:\Dear Days 2 Author Package\Tester Pack` (`Tristen's Install`, `Testers Install`, `logs`). Install folder now `Tristen's Install\Install - DZ-BT13.1.0 + Tester Pack 1.8.29-T`.
- **Scripts (output/addon):** build_1_8_29.ps1 (clean|engine|exe|pack; pack log logs\build_1_8_29-T.log), testers_1_8_29.ps1 + testers_1_8_29_checks.ps1, run_1_8_29_T.ps1 (C3 list -> scan -> pack_install), pack_install_1_8_29_T.ps1, install_i_1_8_29_T_on_13_1_0.ps1 (-NoBackup; checks before install), cab_1_8_29.py (tristen|tester), preinstall_check_1_8_29.py (his load_icons + name parts), scan_old_numbers_1_8_29.py (tristen|tester --wide; needs VGDD2_ADDON_C3_READY + VGDD2_ADDON_FROM_TEST_MODS), clean_base_13_1_0.py.
- tools/donor_modtool/modtool.py: + his 'nation2' (u32 0x20) and 'regalis' (u8 0x6D) stats (2026-11-28).

## 10. Work state
| Item | Status | Location | Notes |
|---|---|---|---|
| 1.8.29-T on I: | INSTALLED, read back, RESULT sent | game I:\Dear Days 2 Author | user tests in game |
| Testers 1.8.29 | BUILT, checks green, RESULT sent | Testers Install | user hands out |
| Faster check plan | APPROVED, not started | tools/addon/check_addon_build.py, cab_1_8_29.py | section 11 |
| Frozen park copy | not started | pack folder copy of notes/sets/g_parked_abilities.json; check reads the copy | for 1.8.30 |
| 1.8.30-T | queued | scripts = copies of the 1.8.29 ones | base 13.1.0 or 13.1.1 = user's call |
| Donor note | current | Modding Stuff/notes/donors/donor_dzbt13_0_3_adopted_20261127.md | 1.8.29 + 1.8.30 sections |

## 11. Next steps
1. **Next action:** step 1 MEASURE: run check_addon_build on the 1.8.29-T merged data already on disk (`output/addon/cab_1_8_29-T/data`) with per-phase timestamps (text-only gate / COMP bundle index / card build / table write) and peak RAM, in a heavy lane in a visible terminal tab; find why 7769 cards took ~98 min vs 5454 in ~30 min.
2. Step 2 CONTENT CACHE: per-card record of the last passing run = hash(spec + base/donor spec + make_mod / modtool / abilities sha + his package version); rebuild only changed cards (+ dependants); force full on package / tool / number-map change; gate + preinstall check stay full. Self-check: forced full vs cached = same pass / fail on 1.8.29-T data.
3. Step 3 OVERLAP: start the check on the packed add-on right after the pack (2nd heavy lane) while the install folder mirrors; the install waits for an OK file.
4. Frozen park copy: the pack copies g_parked_abilities.json into the pack folder; check_addon_build / text_only_gate reads that copy.
5. Report the plan results (time saved) to the commander (#6 when it messages).
6. 1.8.30-T when the user names the base: pull main into bench_adopt13; set TESTER_VERSION / NUMBER 1.8.30; build vt82 (+vt83 if testers), C3_READY + vintage_g_bt13; scan gate; pack; checks before install; install on I:; RESULT; <= 6 zips.

## 12. Open questions ⚠️
- 1.8.30-T base: 13.1.0 or the author's new 13.1.1 (user's call, via commander). If 13.1.1: new clean base = 13.1.0 base + update, manifest check, diff for clashes (ids, numbers, badges, name parts, shop rows).
- Testers 1.8.30: build it or not (not asked yet).
- Who is commander #6 (id comes in its first message / the board).

## 13. Re-attach checklist
- Nothing to attach (all files on disk). Read `Modding Stuff/notes/donors/donor_dzbt13_0_3_adopted_20261127.md` (1.8.29 / 1.8.30 sections) first.

---
<sub>Audit: 13/13 sections · 14 rules · 12 corrections · 60 data points · secrets removed: none found · generated by active-memory</sub>
