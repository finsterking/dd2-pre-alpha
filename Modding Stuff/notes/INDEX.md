# notes/ index

One folder per topic. **New notes go in the matching folder, named `<topic>_<YYYYMMDD>.md`; one note per topic, update it instead of starting another.**
Tools that write generated reports (vgsim audit / inventory / never / bugreport) still write to notes/ itself: move each finished one into `vgsim/` or `ai/` the same day.
Session hand-over files live in the workbench root as `handoff-*.md`; move them to `notes/handoffs/` once superseded.

## donors/ - adopting the original author's releases (one note per donor version)

- `donor_11_0_5_adopted_20261101.md` - Donor DZ-BT11.0.5 adopted (2026-11-01), our engine 10.6.42
- `donor_11_1_2_adopted_20261103.md` - Donor DZ-BT11.1.2 adopted (2026-11-03)
- `donor_11_2_0_adopted_20261104.md` - Donor DZ-BT11.2.0 adopted (2026-11-04)
- `donor_11_2_3_adopted_20261106.md` - Donor DZ-BT11.2.3 adopted (2026-11-06)
- `donor_11_2_4_adopted_20261106.md` - Donor DZ-BT11.2.4 adopted (2026-11-06)
- `donor_1_10_adopted_20261030.md` - Donor DZ-BT10.1.10 adopted (2026-10-30, user: "install new stuff from patch")
- `donor_1_11_adopted_20261030.md` - Donor DZ-BT10.1.11 adopted (2026-10-30)
- `donor_1_13_adopted_20261031.md` - Donor DZ-BT10.1.13 adopted + G guard round 2 (2026-10-31)
- `donor_1_1_5_adopted_20261028.md` - Donor package DZ-BT10.1.5 adopted (2026-10-28, user: "Adopt 1.1.5 first")
- `donor_1_1_6_staged_20261028.md` - Donor DZ-BT10.1.6 (2026-10-28): engine-only update, INSTALLED
- `donor_dzbt11_adopted_20261031.md` - Donor DZ-BT11.0.0 adopted (2026-10-31), user: "Yes, add it", "make dzbt11 its own mod"
- `donor_lbt02_1_1_adopted_20261108.md` - Donor DZ-LBT02.1.1 adopted (2026-11-08) - built and verified, NOT installed
- `donor_lbt02_1_2_adopted_20261109.md` - Donor DZ-LBT02.1.2 adopted (2026-11-09) - INSTALLED + tester add-on 1.3.3
- `donor_lbt02_1_adopted_20261108.md` - Donor DZ-LBT02.1.0 adopted (2026-11-08)
- `donor_lbt02_2_0_adopted_20261110.md` - Donor DZ-LBT02.2.0 adopted (2026-11-10) - INSTALLED + tester add-on 1.5.0
- `donor_lbt02_2_1_adopted_20261112.md` - Donor DZ-LBT02.2.1 adopted (2026-11-12) - INSTALLED 2026-11-12 (engine 10.6.141, markers 0x110 / 0x111)
- `donor_lbt02_3_0_adopted_20261113.md` - Donor DZ-LBT02.3.0 adopted (2026-11-13) - INSTALLED (engine 10.6.145, collabs mod, FC02 / DZ-BT12 ids 30001+)
- `donor_lbt02_3_1_adopted_20261113.md` - Donor DZ-LBT02.3.1 adopted (2026-11-13) - INSTALLED 2026-11-13 (engine 10.6.147: room settings, main menu REPLAY, Fern, Mushiking) + tester add-on 1.7.1
- `donor_lbt02_3_2_adopted_20261114.md` - Donor DZ-LBT02.3.2 adopted (2026-11-14) - INSTALLED 2026-11-14 (engine 10.6.159: rooms of 16, Fighter Log screens, replay VIEW, SweetLink 667 -> our sparks 668-676) + tester add-on 1.7.3 + Rukea BT15/044 fix
- DZ-LBT02.2.2 (GitHub cf12a3d, 2026-11-13 +0700): only their installer fix (cpus.py reads cards from the archive being built); same cards / engine 10.6.94 / lobby dd2fan.56 as 2.2.1: nothing to adopt, testers need it for FIRST installs (noted in add-on 1.6.6)
- `donor_lbt02_adopted_20261107.md` - Donor DZ-LBT02.0.0 adopted (2026-11-07)
- `token_rows_donor_1_1_2_20261027.md` - Token rows for the mod loader (donor DZ-BT10.1.2 fix) - 2026-10-27
- `upstream_contributions_20261105.md` - Contributions to the author's GitHub repo (Shonagon-Sei/VGDD2-Fan-Mod, private)

## ai/ - CPU decks, AI training, trained-AI installs
- `super_dll_tags_20261115.md` - Super mod AI's static card tags read from its dinput8.dll (tables T1/T2/T3/cpid + 4 varint tag blobs, 20,557 ids): `vgsim.super_tags` -> output/super_dll_re/super_tags.json/.lua (checked against the emulated DLL: 1,000/1,000 rows)
- `super_ai_in_vgsim_20261115.md` - the Super AI runs in vgsim (`vgsim.super_ai`: DLL chunk writer emulated in Unicorn; specs lua+super / lua+superall~area); paired run: their layer does not improve our CPUs (z -0.28 greedy, -1.59 CPU decks)
- `fan_ai_in_vgsim_20261115.md` - FAN AI brains 97NN now run in vgsim (source files load; `vgsim.fan_bridge` = the engine's Fan table; 11 host functions added; GetAccessIndex / main-phase lists / IsUpTo fixed for every AI)
- `auto_ability_exe_20261115.md` - exe trace: AutoAbility = weighted draw over waiting AUTOs, cost yes/no = SelectWindow; weight 0 drops optional AUTOs only when no mandatory one waits; ACT pick = same draw
- `handoffs/handoff-vgdd2-ai_1.md` - handoff #1 of the CPU AI / vgsim / Super AI chat (superseded by #2)
- `handoffs/handoff-vgdd2-ai_2.md` - handoff #2 of the same chat (2026-11-15; moved from the workbench root 2026-11-18)
- `handoffs/handoff-vgdd2-rulings-adoption-221.md` - rulings adoption for DZ-LBT02.2.1 (2026-11-12; moved 2026-11-18)
- `ai_file_bugs_20261115.md` - `vgsim.ai_table_gaps`: eCardName names AI code reads but lacks (0110 Gunsrod -> ai_patches/gunsrod_fix.lua; 9 standard AIs listed for the author); recorder: "attack below power" was mostly normal VC attacks (RG 0.01/fight)
- `ren_raging_order_20261115.md` - Ren (deck 170) attacked with the vanguard before rear-guards, then Raging Form retired them: raging_order.lua INSTALLED in AI 6170; new vgsim check; sweep of all vintage CPU decks; FAN AI 701 not covered
- `fan_ai_versions_20261112.md` - FAN AI versions of our fan fighters (author's fan AI on our trained AIs, recipes 700-710, AI 9700-9710) + vgdd2_ai_cards.txt builder - INSTALLED, not seen in game

- `card_tags_analyser_20261113.md` - Our own card analyser (vgsim/card_tags.py): tags + AI table values for any deck; Super pool decks 46 -> 51-54 % (z 4.2 / 6.2), the whole gain = calling G3s (NCall), vgsim only
- `ai_learning_loop_20261111.md` - CPU AI learning loop (vgsim.learn), 2026-11-11
- `ai_training_20261107.md` - CPU AI training (2026-11-07)
- `bt15_decks_20261106.md` - BT15 "Infinite Rebirth" era decks (2026-11-06)
- `cpu_ai_research_20261030.md` - G units and G guard in vintage: first look (2026-10-30, read only, nothing tried in game)
- `cpu_deck_upgrades_20261106.md` - CPU deck upgrades: who can get one (2026-11-06)
- `hao_ai_20261108.md` - Hao's CPU AI (recipe 295, Shojodoji), 2026-11-08
- `lov_ai_rules_20261101.md` - How Lock On Victory's AI works (2026-11-01)
- `never_completed_20261110.md` - Abilities that never completed in the sim (20261110)
- `testing_decks_20261109.md` - BT16 / FC02 / EB10 testing decks (2026-11-09)
- `tristen_sweep_20261108.md` - Tristen (recipe 294) vs every standard CPU deck, 2026-11-08
- `updated_fighters_20261106.md` - Updated_Fighters mod (2026-11-06)
- `vintage_cpu_ai_20261110.md` - Vintage CPU AI: Kai, Reverse Kai, Ren, Misaki, Harvey (2026-11-10)

## vgsim/ - vgsim audits, coverage, bug reports, rulings triage
- `trigger_filter_join_20261112.md` - Trigger filters are ANDed by the exe (no OR join): Prominence Core BT16/004 + 007 / 054 / PR/0138 never fired; vgsim + oracle rule fixed; Marius = works (VC only)

- `approx_audit_20261111.md` - APPROX audit, 2026-11-11
- `autoplay_20261109.md` - Autoplay: the game tests itself (engine 10.6.113, 2026-11-09)
- `card_bug_report_20261106/` (folder)
- `card_bug_report_20261106.md` - Card bug report, 2026-11-06: your vintage decks
- `card_bug_report_20261111/` (folder)
- `card_bug_report_20261111.md` - Card bug report, 2026-11-11
- `cbd_palladium_choose_20261107.md` - Chaos Breaker / Palladium: you choose the unit (2026-11-07)
- `danielle_20261111.md` - BT13/009 Emergency Celestial, Danielle: not working in game (testers' Discord, 2026-11-11)
- `guess_audit_20261109.md` - GUESS audit (2026-11-09): every "GUESS to test" row settled without the game
- `missed_bugs_20261106.md` - Bugs the card hunt missed (user reports, 2026-11-06)
- `name_parts_20261110.md` - Name parts failing in game (testers, 2026-11-10): cause, fix, and why vgsim missed it
- `rulings_triage_20261112.md` - Official Q&A (rulings) triage, 2026-11-12
- `vgsim_20261106.md` - vgsim milestone 1: a rules engine that plays real Dear Days 2 CPU decks (2026-11-06)
- `vgsim_all4_20261109.md` - vgsim: the four extra checks (2026-11-09, user: "do all 4")
- `vgsim_card_checks_20261107.md` - vgsim card checks, 2026-11-07: every vintage card
- `vgsim_coverage_20261110.md` - vgsim coverage: Legion in the fights, Legion pairs in decks, the "never completed" report (2026-11-10)
- `vgsim_exe_plan_20261109.md` - vgsim + the exe: plan (2026-11-09, rewritten after the user's rule: NO game launches for testing)
- `vgsim_exe_verify_20261107.md` - vgsim: code meanings checked against VGDD2.exe (2026-11-07)
- `vgsim_full_coverage_20261107.md` - vgsim: every ability in the game (started 2026-11-07)
- `vgsim_inventory_20261107.md` - vgsim inventory (2026-11-07 20:13)
- `vgsim_inventory_20261109.md` - vgsim inventory (2026-11-09 17:01)
- `vgsim_last_29_handover_20261110.md` - vgsim: the last 29 open codes (hand-over, 2026-11-10)
- `vgsim_lint_20261109.md` - Finding the bugs vgsim missed (2026-11-09)
- `vgsim_m2_20261106.md` - vgsim milestone 2: the game's own ability rows run in vgsim (2026-11-06)
- `vgsim_m3_20261106.md` - vgsim Milestone 3, step 1: the game's own CPU AI as a vgsim player (2026-11-06)
- `vgsim_mirror_audit_20261106.md` - vgsim mirror audit, 2026-11-06
- `vgsim_mirror_audit_20261107.md` - vgsim mirror audit, 2026-11-07
- `vgsim_mirror_audit_20261109.md` - vgsim mirror audit, 2026-11-09
- `vgsim_scenario_given_rows_20261110.md` - vgsim scenario: given rows are now fired (2026-11-10)
- `vgsim_standard_gaps_20261109.md` - vgsim: standard-format gaps (2026-11-09, eight passes)
- `vgsim_test_lbt02_bt12_20261110.md` - vgsim test: DZ-LBT02 Lyrical Monasterio + DZ-BT12 Chasm of Lost Souls (2026-11-10)
- `vgsim_unknown_all_cards_20261110.md` - vgsim: unknown codes over EVERY card (2026-11-10)

## sets/ - per-set plans and builds (BT11-BT17, EB, FC02, TD, DZ-BT12)

- `bt11_plan_20261029.md` - Vintage BT11 "Seal Dragons Unleashed" + TD10 "Purgatory Revenger" + TD11 "Star-vader Invasion" (2026-10-29)
- `bt12_plan_20261030.md` - BT12 "Binding Force of the Black Rings" (mod vintage_bt12, first install 0.1.0, 2026-10-30)
- `bt13_20261102.md` - BT13 "Catastrophic Outbreak" (mod vintage_bt13, 2026-11-02)
- `bt13_review_20261103.md` - BT13 + TD13 full review (2026-11-03)
- `bt14_20261103.md` - BT14 "Brilliant Strike" (mod vintage_bt14, 2026-11-03)
- `bt15_20261105.md` - BT15 "Infinite Rebirth" (mod vintage_bt15, 2026-11-05)
- `bt16_20261107.md` - BT16 "Legion of Dragons & Blades ver.E" + TD16 "Divine Judgment of the Bluish Flames" (mod vintage_bt16, 2026-
- `bt17_td17_20261109.md` - BT17 "Blazing Perdition ver.E" + TD17 "Will of the Locked Dragon" (mod vintage_bt17, 2026-11-09)
- `dzbt12_fixes_1_0_1_20261028.md` - DZ-BT12 1.0.1 fixes (2026-10-28, user test of 1.0.0)
- `dzbt12_plan_20261027.md` - DZ-BT12 "Chasm of Lost Souls" as a mod-loader mod - plan (2026-10-27)
- `dzbt12_plan_20261028_brandt_gate.md` - DZ-BT12 Brandt Gate encoding (2026-10-28): 20/20 encoded, dry-run clean (+ Re04 is the game card D-PR/388)
- `dzbt12_plan_20261028_dark_states.md` - DZ-BT12 Dark States encoding (started 2026-10-28, after the Dragon Empire test build)
- `dzbt12_plan_20261028_dark_states_batch3.md` - DZ-BT12 Dark States, batch 3 (2026-10-28): 19/20 + token T01 encoded, dry-run clean
- `dzbt12_plan_20261028_dragon_empire.md` - DZ-BT12 Dragon Empire encoding (started 2026-10-28)
- `dzbt12_release_1_0_0_20261028.md` - DZ-BT12 "Chasm of Lost Souls" mod 1.0.0 (2026-10-28, user: "do the rest of the cards and the pack")
- `dzbt12_test_build_20261028.md` - DZ-BT12 test build 0.1.0 installed (2026-10-28, user: "Build Dragon Empire test")
- `dzss13_research_20261028.md` - DZ-SS13 "Blaster Blade Start Deck" research (2026-10-28, user: "if i wanted to make a new starter deck ... is 
- `eb06_eb09_20261104.md` - EB06 "Dazzling Divas" + EB09 "Divine Dragon Progression" (mod vintage_eb06_eb09, 2026-11-04)
- `eb07_eb08_td12_20261031.md` - TD12 + EB07 + EB08 (2026-10-31)
- `eb10_20261109.md` - EB10 "Divas Duet" (mod vintage_eb10, 2026-11-09)
- `eb11_eb12_20261109.md` - EB11 "Requiem at Dusk" + EB12 "Waltz of the Goddess" (mods vintage_eb11 / vintage_eb12, 2026-11-09)
- `fc02_20261107.md` - FC02 "Fighters Collection 2014" (mod vintage_fc02, 2026-11-07)
- `fc02_promo_candidates_20261108.md` - Promos that could join FC02 (besides the Legion Campaign set) - for the user's approve / decline
- `frieren_clean_faces_20261103.md` - Frieren collab (DZ-BT11 EX) English faces from the user's clean scans, 2026-11-03
- `g_errata_scans_map_20261112.md` - Old-text (pre-errata) HD scans 1-108 -> printed codes; DingDongDB "Updated:" = errata, use the printed text
- `g_td01_td03_20261112.md` - G-TD01..03 (mod vintage_g_td01_td03, 2026-11-12): first G set, vgsim only, not installed
- `g_bt01_20261113.md` - G-BT01 Generation Stride: vintage_g_bt01 0.1.0 built for vgsim only, drafts from the Super mod's rows (2026-11-13)
- `g_era_status.md` - G era status board: one row per release (folder, ids, data / drafts / faces / SP / pack art / audit / build / installed)
- `g_era_engine_backlog.md` - G era rows encoded INEXACT until the engine has the piece (power-up event, heart, Legion filter, ...)
- `g_eb01_cosmic_roar_20261113.md` - G-EB01 Cosmic Roar: vintage_g_eb01 0.1.0 test build (output/test_mods), engine 10.6.158 geb01.c, audit 54 ok / 6 INEXACT / 3 text
- `g_td04_blue_cavalry_of_the_divine_marine_spirits_20261113.md` - G-TD04 trial deck: vintage_g_td04 0.1.0 test build, printed deck, audit 19 ok / 3 text
- `g_bt02_soaring_ascent_of_gale_and_blossom_20261113.md` - G-BT02: vintage_g_bt02 0.1.0 test build, importer rules, vgsim codes 140 / 0x9D / 254
- `g_td05_fateful_star_messiah_20261113.md` - g td05 fateful star messiah: test build 0.1.0 (output/test_mods)
- `g_ld01_the_dark_ren_suzugamori_20261113.md` - g ld01 the dark ren suzugamori: test build 0.1.0 (output/test_mods)
- `g_fc01_g_fighters_collection_2015_20261113.md` - g fc01 g fighters collection 2015: test build 0.1.0 (output/test_mods)
- `g_bt03_sovereign_star_dragon_20261113.md` - G-BT03: vintage_g_bt03 0.1.0 test build, audit 165 ok / 4 INEXACT
- `g_cb01_academy_of_divas_20261114.md` - G-CB01: vintage_g_cb01 0.1.0 test build (B/W Duo prints)
- `g_bt04_soul_strike_against_the_supreme_20261114.md` - G-BT04: vintage_g_bt04 0.1.0 test build, audit 165 ok / 15 INEXACT
- `g_cmb01_vanguard_and_deletor_20261114.md` - G-CMB01: vintage_g_cmb01 0.1.0 test build, audit 69 ok / 5 INEXACT
- `g_cb02_commander_of_the_incessant_waves_20261114.md` - G-CB02: vintage_g_cb02 0.1.0 test build
- `g_td06_rallying_call_of_the_interspectral_dragon_20261114.md` - G-TD06: vintage_g_td06 0.1.0, Time Leap text only
- `g_td07_illusionist_of_the_crescent_moon_20261113.md` - G-TD07: vintage_g_td07 0.1.0 test build, audit 18 ok / 2 INEXACT
- `dz_tb_buddyfight_20261114.md` - Buddyfight DZ-TB01 + DZ-TB03 + promos from the Super mod: INSTALLED 2026-11-14 as mods/dz_tb_buddyfight 1.0.0 (ids 11011-11316, labels 3400+, parts 600-631, races 99-240 named, nation 19 via engine 10.6.165); vgsim-only mechanics stay text in the game; 488 fights 0 crashes
- `collab_nation_selector_20261114.md` - collab nation selector INSTALLED + CONFIRMED in game 2026-11-14 (engine 10.6.167 collabnat.c; flag sheet served from mods/shared): flags for nations 16+, the new-deck nation page lists Buddyfight 19 when its rows exist, win statistics guard; site map + history of the private build
- `dz_tb_buddyfight_engine_design_20261114.md` - Buddyfight engine design (gauge, Call Cost, Buddy Soul, Arms ...): private plan; all 6 steps (gauge, Call Cost, Buddy Soul, Buddy Call, Arms, Double/Link Attack + orders on GC) DONE in vgsim (private rules, tests in vgsim/tests/test_buddyfight.py), no exe built
- `pr_souko_wo01_20261111.md` - D-PR/WO01EN Stealth Fiend, Souko (mods/pr 1.2.7), 2026-11-11
- `td13_20261102.md` - TD13 Successor of the Sacred Regalia (2026-11-02)
- `td14_20261105.md` - TD14 "Seeker of Hope" (inside mod vintage_bt15, 2026-11-05)
- `td14_bt15_review_20261105.md` - Review of TD14 + BT15 (2026-11-05, evening)

## tools_ports/ - pipeline, tester add-on, Switch port, deck import, fighter imports
- [lanes_and_benches_20261124.md](tools_ports/lanes_and_benches_20261124.md): TEAM RULES: tools/lane.py, 2 heavy + 2 light job lanes, benches (private vgsim / engine copies that merge back)
- [switch_to_author_way_20261117.md](tools_ports/switch_to_author_way_20261117.md): CHECKLIST to move from our mod loader to the author's package + installer, with per-set on/off
- [brainstorm_author_way_20261117.md](tools_ports/brainstorm_author_way_20261117.md): options for the switch (set picker, fast fixes, vgsim, order, risks, quick wins) + recommended path

- `custom_fighter_fix_prompt.md` - Fix the Dear Days 2 custom fighter packages
- `custom_fighter_import_20261101.md` - Original fighter import (2026-11-01), NOT seen in game yet
- `deck_import_export_decklog_20261027.md` - Deck import/export mod — Decklog codes (2026-10-27)
- `ex_zero_fighters_20261113.md` - Vanguard EX / ZERO fighters 63-99: source_art.py, mod ex_fighters, engine 10.6.146 (built, not installed)
- `fighter_skins_20261113.md` - fighter skins trial: Default / Reverse outfits for 11 ex_fighters, build_skins.py, launcher "S. Skins" (INSTALLED 2026-11-13, untested in game)
- `g_era_prep_20261109.md` - G era prep (2026-11-09) - schedule Part B, what is ready and what is left
- `g_units_in_vintage_howto.md` - G units in vintage: how it was done (test removed 2026-10-31)
- `mod_pipeline_20261027.md` - Mod pipeline (rebuilt 2026-10-27, proven on DZ-BT10)
- `mod_reorg_20261107.md` - Mod cleanup and reorganisation (2026-11-07)
- `mod_schedule_to_end_of_G_20261107.md` - Mod schedule: every release to the end of G (written 2026-11-07)
- `super_mod_comparison_20261113.md` - DD2 Super mod (F:) vs ours: how it is built, what it has that we lack (2026-11-13)
- `super_gbt01_look_20261113.md` - the Super mod's G-BT01 rows: how many our engine can play, vgsim fights, G-TD01-03 rows vs ours (2026-11-13)
- `F:\DD2 Super Mod Data` (2026-11-14) - every Super mod set we lack (264 sets / 19,138 cards: cards, raw rows, faces, decks, how.md) + its features by DLL log tag (set folders `<CODE> - <product name>` per numbered era, INDEX by era + product type, each tag labelled); rebuild: `tools/super_extract.py [--faces]` then `tools/super_extract_features.py`
- `paralyze_sparks_20261108.md` - ﻿# Paralysis lightning on units that cannot stand (engine 10.6.97, 2026-11-08)
- `switch_port_check_20261110.md` - Switch port check (2026-11-10)
- `tester_addon_20261104.md` - Tester add-on for the original author's package (2026-11-04)
- `test_layout_20261117.md` - where tests and checks live, target layout, `run_checks.py` plan, migration list (steps 1-4 DONE 2026-11-17, 5-9 open)

- `perf_engine_10_6_162_20261114.md` - engine 10.6.162 perf.c: 1 ms timer, no power throttling, exact GPU poll wait (INSTALLED 2026-11-14)

## rules/ - official rules history (Comprehensive Rules 2012-2025 in references/rules_history)

- `rules_history_20261112.md` - every gameplay rule change 2012 -> 2025 (mulligan, guard grade, G Assist, 1/Turn, ...) and old-rules toggle candidates
- [zero_voice_lines_20261113.md](tools_ports/zero_voice_lines_20261113.md): ZERO voice lines in fights: what is placed, added, and what needs an engine voice event
- [super_mod_nation_page_20261114.md](tools_ports/super_mod_nation_page_20261114.md): how the Super mod lists every nation (with flags) on the new-deck page
