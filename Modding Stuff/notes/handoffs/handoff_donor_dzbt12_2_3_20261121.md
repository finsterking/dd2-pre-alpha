# Handoff: donor DZ-BT12.2.3 adoption (session local_4945feb5, 2026-11-21) — IN PROGRESS

Started for 12.2.1. The coordinator then RETARGETED it to **DZ-BT12.2.3** (engine v10.6.175, tag dd2fan.70).
Nothing is installed and nothing is committed. The review notes are `notes/donors/donor_dzbt12_2_3_review_20261121.md`.

## Done
- **Clean bases** in `I:\Dear Days 2 Author Package\Tester Pack\`:
  - `Install - DZ-BT12.2.1 + Tester Pack 1.8.17`: 8546/8546 manifest files OK.
  - `Install - DZ-BT12.2.3 + Tester Pack 1.8.17`: built by output/addon/clean_copy_2_2_3.ps1, which uses the generic clean_copy_2_2_1.py.
  - TRAP: `...\VGDD2-Fan-Mod-DZ-BT12.2.3` (formerly `...2.2.1`) is the OLD Nov-16 folder with 1.8.7 add-on leftovers. Never use it as AUTHOR_PKG.
  - The clean extraction is `...\VGDD2-Fan-Mod-DZ-BT12.2.3-update-from-DZ-BT12.1.0`.
- **authors_repo** is checked out detached at c4eb91be (12.2.3).
- **make_tester_addon.py** (mine):
  - EB10 and MT01 are out of SETS, PACKS and decks. The author has both with the same ids: EB10 16801-16968, MT01 29901-29913.
  - Decks TD14..G-TD05 moved to index 133-140. Recipes are kept at 163-170: his MT01 deck is 132 / 171, the same recipe id as ours, so saved MT01 purchases keep.
  - The deck check now reads his packs.json decks instead of assuming recipe = index + 31.
- **vgsim**: tests/test_dzbt12_2_1.py (2 OK) covers the stand trigger with only locked rear-guards (standtrig.c) and rows 0..11 (rowlimit.c).
  - No AI host call is missing from lua_ai.py.
- **FAN AI**: make_updated_fighters FAN_AI now points at references/donor_dzbt12_2_1 (slim copy), and author_deck_tables gained GC_SHIELD.
  - Updated_Fighters was rebuilt at 13:01, source only. The backup is output/backups/before_donor_bt12_2_1_20261121.
  - SUPERSEDED by the user's rule "no FAN AI versions": the 97NN files and their version entries are to be DROPPED. The author's 9100-9102 stay on his brain.

## Findings that still need work (in this order)
1. **NAME PART CLASH (blocks both packs)**: his BanG Dream parts 410-423 are ours too, with other texts:
   - 410 Witch, 411 Demon World Castle, 412 Myth Guard, 413 Metalborg, 414 Perdition, 415 Raizer, 416 Altmile, 417 Susanoo, 418 Dragonic Blademaster, 419 Victor, 420 Enigman, 421 Gallop, 422 Zeal, 423 Vanquisher.
   - About 100+ rows on 97 cards use them.
   - make_tester_addon line ~367 skips every part he declares, so our checks would silently match BanG names.
   - Plan (advisor-approved): remap in the add-on build only, to 488-501.
     - Decode our built rows for type-2 filters (filter / filter2 / filter3 / cond_filter / cond_filter2) with values 410-423.
     - Emit explicit "set" overrides at those exact paths.
     - Remap the name_parts declarations.
     - Assert the new numbers are free.
     - Make "his text differs from ours" a hard problem.
     - Verify with his build_ability before (must find ~100) and after (must find 0).
   - Also check badges: his {i:54} is now the Arma Arms logo; our Legion text uses {i:54}, and G Guardian uses {i:59}. Also check unit badges (675), icon sheet 194-200, and nation 7.
2. **Engine rebase** (mine; gfix-engine-2 handed it back) onto v10.6.175. Port list on gfix_board.md "donor-2.2.1", plus:
   - replay.c `nb_on_message` (nationbar.c);
   - shoplist.c is new (shop list cap 0x40 -> 0x100);
   - our EXTRA_SHOP_MAX must stay <= 200 (his self test checks 56 + EXTRA_SHOP_MAX <= 256).
   - Versions: Tristen vt57, testers vt58.
3. **FAN AI drop + tristen_ai layout** (user rules: memory feedback-our-ai-vs-his.md and feedback-tristen-ai-folder.md).
4. **Shop crash** = his 2.2.2 fix: the pack list held 64 entries; his shoplist.c raises it to 256.
   - CORRECTED: our add-on engine already raised it to 128 (2026-11-08), so our installs did not crash.
   - Our 128 hunk is REMOVED: it blocked his patch.
   - Details are in the review notes, section 4.
5. **EB10 Duo search fix** (2.2.3): our loader's vintage_eb10 has the old broken rows (Iori 001, Lily 004, Rhone 005, Darling 027 + SP B/W). This is a set-builder task for the loader.
6. Builds:
   - TESTER_VERSION 1.8.17 / 1.8.17-T;
   - Tristen's pack takes the newest CLEAN gfix set versions (gfix_board 11:40 list);
   - the promo pack only if its session marks it clean;
   - then report to the coordinator, who asks the user about the I: install.

## Numbers the author added since 1.7 (for our engine pieces)
- actions 700-723;
- events 750 and 751;
- conditions 1360-1392;
- statuses 595, 596, 600 and 605 (ours use 592 and 593; gfix-engine-2 was told to skip 595-609);
- place 70;
- BanG promo card ids 13900-13941, collab ids 19501-19770.

## Update 15:20
- Engines vt57 / vt58 are BUILT: self test 0 failed each. make_addon_engine.py is back with gfix-engine-2, which adds its round-2 hunks as vt59.
- **Tristen's 1.8.17-T is ON HOLD.** The round-2 set builds use G-test-only numbers that vt57 lacks. Build it after:
  - vt59;
  - the checker's round-2 CLEAN;
  - adding the promo pack vintage_pr 0.1.1 (sets/pr_vintage_promos/_data/pack_step.py ADDON_LINES; tile 97 also in SHOP_ROWS).
- The testers' 1.8.17 is building in Terminal tab c1: output/addon/build_1_8_17.ps1 tester.
- Done since the first part of this note:
  - addon_fighters.export_cpu drops the FAN AI (recipes 700-710, AI 9700-9710);
  - badge shift +1;
  - PART_REMAP;
  - review notes written.
- 15:35 gfix-sets-b-2 current versions (not final): FC01 0.1.6, CB04 0.1.13, FC03 0.1.10, FC02 0.1.7, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2.
  - TCB02 0.1.11 is on HOLD: they say ship 0.1.10.
  - TRAP: output/test_mods holds only the newest folder, so 0.1.10 needs a staged copy (VGDD2_ADDON_MOD_OVERRIDE) or their OK on 0.1.11 before the 1.8.17-T build.
  - CB04 040 / TCB02 002 may bump once more.
  - vt59 is now gfix-engine-3's (gfix-engine-2 went red; see handoff_gfix_engine2_round2_20261121.md UPDATE 15:30).
- 15:45 sets-b-2 list: FC01 0.1.7, CB04 0.1.13, FC03 0.1.10, FC02 0.1.8, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2, TCB02 0.1.10 (0.1.11 hold). Not final.
- 15:55 sets-b-2: TCB02 0.1.12 shippable (Obtirandus = the author's action 701, needs vt57+; the 0.1.10 staging trap is gone). List: FC01 0.1.7, CB04 0.1.13, FC03 0.1.10, FC02 0.1.8, TCB02 0.1.12, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2; only CB04 may bump.
- 16:00 promo: use vintage_pr 0.1.2 (Flower Pistol select number 0x10001), rebuild queued; same pack lines as 0.1.1.

## HANDOFF FOR THE REPLACEMENT (18:00, this chat is long: red)
State: the testers' 1.8.17 is BUILT (zips in Tester Pack, not on H:). Engines vt57 / vt58 are built; gfix-engine-3 BUILT **vt59** (output/addon/engine_vt59/dinput8.dll, sha1 8F484ADD165A = vt57 + round-2 hunks + DD2_GFIX on). Nothing installed or committed.
Coordinator decisions (user, 2026-11-21), all builds only:
1. **tristen_ai one-copy layout: YES**. Our CPU AIs live as text Lua in the author's layout data/packs/cpus/tristen_ai/<name>_logic.lua (+ _var).
   - The add-on / Updated_Fighters read or mirror that ONE copy; the author's copy wins on clashes; ours newer = PR candidates; add Hao / Matt / Tristen / Harvey.
   - Generator today: tools/mod_pipeline/make_upstream_cpus.py, from own_ai / ai_training / ai_debug.
   - Memories: feedback-tristen-ai-folder, feedback-our-ai-vs-his.
2. **Loader**:
   - remove the FAN AI versions: mods/updated_fighters/data/versions.json "fan_ai" -> [] and rebuild with output/addon/build_updated_fighters_2_2_1.ps1. Keep author_cpus 9100-9102.
   - The goal is the author's EB10 / MT01 in place of ours, with his 2.2.3 EB10 Duo search fix (cards/eb10 001 / 004 / 005 / 027 + SP B / W).
   - Install only on the user's OK.
3. **Suite + engine parity** in the heavy lane, with gfix-checker-2 (BUILDS vt57 / vt58 / vt59; Cray parity row = his marker; the add-on name-part model needs PART_REMAP).
4. **"Bought" marks (answer found)**:
   - The author's modtool.deck_updates comment: recipe owned = save bit 1600 + recipe id; shop deck bought = save bit **1900 + shop row** (rows <= 98).
   - Recipe ids are kept, so owned recipes stay. The bought marks follow the ROW: on I:, 2.2.3 inserts his MT01 at index 132, so TD14..G-TD05 (old 132-139) each move one row later.
   - Result: his MT01 shows our old TD14 mark; TD14 shows TD16's ... G-TD05 shows our old MT01 (140) mark. G-LD01+ (141+) unchanged.
   - Fix = a one-time save-bit rotation at install (new[1900+r(132)] = old[r(140)]; new[r(133..140)] = old[r(132..139)]), with tools/*/savedata.py; precedent: convert_dzbt12_ids.py.
   - Verify the row numbers on I:'s shop_buy section 1 first. Not written yet. It needs the user's OK, since it touches the real save.
5. **Tristen's 1.8.17-T**: use engine_vt59.
   - make_addon_engine ADDON_VERSION for tristen must say vt59, or make_tester_addon refuses the dll ("+vt59" check). gfix-engine-3 owns that line now.
   - Also needed: round-2 CLEAN from the checker; promo vintage_pr 0.1.2 added (sets/pr_vintage_promos/_data/pack_step.py ADDON_LINES: SETS, PACKS, PACK_EXTRA_PREFIXES, PACK_TEXTS; SHOP_ROWS tile 97 in the engine).
   - Latest sets-b-2 list: FC01 0.1.7, CB04 0.1.13, FC03 0.1.11, FC02 0.1.8, TCB02 0.1.12, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2.
   - Then `output/addon/build_1_8_17.ps1 tristen`, and report "ready to install" to the coordinator (local_fc3a5f4e).
Lessons:
- make_tester_addon's name-part remap stops on a moved part in a built row the spec does not list (correct).
- A watcher on build_1_8_17.log must check the mtime (the old log fooled me once).
- The log is UTF-16 (read it with iconv).
- 18:10 promo vintage_pr 0.1.2 BUILT + checked by the tools (run 20261121_175550: all steps ok, 0 text-only, 12800 fights 0 crashes). FINAL for 1.8.17-T.
- 18:15 sets-b-2 list: FC01 0.1.8, CB04 0.1.13, FC03 0.1.12, FC02 0.1.8, TCB02 0.1.12, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2 (only CB04 may bump).
