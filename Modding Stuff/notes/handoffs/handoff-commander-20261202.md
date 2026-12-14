# Commander hand-off (night 2026-12-01 -> 12-02)

Read with: `plan-reset-20261201.md` (team, order, done, clean-up) and `handoff-reset-20261201.md` (the user's words, bugs 1-12).
Shared notes: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d`
(team_roster, phase1_status, card_fixer_status / _applied, migration notes, bug_* verdicts).

## Team (sessions, address by id)
- vgsim lead `local_67e82104-7434-4975-979c-c7aced54cdc9`: phase 1 done (13 tests, `tools/vgsim/tests/test_user_bugs_20261201.py`).
  Ordered next: test_mods overlay + engine DLL (fixes green BEFORE install), whole-pool name-part guard, then the replay oracle
  (game RNG proven reproducible).
- card fixer `local_29966985-7f49-4f43-828c-c7154bbc7748`: PACK-READY sent (card_fixer_applied_20261201.md). Engine FROZEN until the
  commander says the migration moved the engine sources. Next: read the trace after the user's next fight (bugs 3, 8, cost-28).
  Phase 4 (G audit report) only after goals 1 + 2.
- migration lead `local_acef5326-9191-40b8-93d4-1ac35ff9824b`: copy done (source/mods, loader_cache_frozen, engine/loader_ref,
  manifests), repoint.py dry runs ready (tools, sets, gsets). Waits for the commander's "1.8.39-T packed" -> one-step cut-over
  (re-sync mods -> source, copy engine/src, flip everything, proof: add-on equality, self test, vgsim suite, final grep).
  Removal needs the user's yes + a backup drive (43 GB will not fit the Recycle Bin).
- deck trainer `local_e0469a5d-120e-4e70-afd8-a8337b0ebcd6`: STARTED 2026-12-02 morning (the card sat unclicked all night: the
  commander's miss; the user asked for a new chat, so start it, never leave it as a card). 12 vintage decks for Tristen / Matt / Hao
  + AI training in vgsim, one fight at a time. Works in bench_rpdecks + output/rp_vintage_decks_20261202 (no mods/ / source/ writes
  during the cut-over); notes -> notes/ai/rp_vintage_decks_20261202.md; commander packs.

## Team changes 2026-12-02 afternoon
- vgsim lead -> vgsim lead 2 `local_8c0eb8a0-4f0f-4049-b431-d66e594dadbf` (handoff-vgsim-lead-20261202.md; 6/21 replays end-to-end).
- card fixer -> card-fixer-2 `local_146d3be0-e733-406d-8111-aa42c6e3500f` (owns pr06 MB/069 + PR/0583 grant 18 -> 88 too).
  Lane rule: ONE heavy slot for its run_set builds, the other stays free for the deck trainer.
- Migration lead + 13.2.4 session archived. 1.8.40-T (13.2.4) installed on I: 14:19.
- RP fighters Stride cut-ins / VS pictures / VS lines: background helper (user screenshots images/5-7), note
  notes/handoffs/rp_fighters_vs_cutins_20261202.md.
- ZIPS (user): build Tristen's -T AND testers' (on 13.2.4) ONCE, only after card-fixer-2 PACK-READY + deck trainer hand-over
  (12 decks 723-733 / AI 6723-6733 + fixed 6297) + RP fighter fix; ask both for status first.
- Face PR 21 open (1032 fixed faces in his repo); our 16 HD promo faces in sets/ (ship with the zips).

User answers 2026-12-02 night: Pentagonal Magus PR/0080EN is NOT AI (keep); rtk hook added to ~/.claude/settings.json
(PreToolUse Bash "rtk hook claude", needs a Claude Code restart); bug 8 Abd Salam CLOSED FOR NOW.

## OVERNIGHT PLAN 2026-12-02 -> 12-03 (user asleep: no clicks possible, standing yes for builds / I: install)
1. Wait for: deck trainer hand-over (12 decks 723-733 / AI 6723-6733 + fixed 6297, round 7+) AND the RP fighter helper
   (Stride cut-in / VS picture / VS lines, note rp_fighters_vs_cutins_20261202.md). card-fixer-2 is PACK-READY already.
   ~04:40 UTC final PACK-READY: + vintage_g_bt04 0.1.6, g_fc01 0.1.13, g_tb02 0.1.6 (test_mods only, all green, no more
   builds tonight; g_tb02 check_refs widened: effect 0 may use the previous step's call, like retail D-BT05/003).
   Deck trainer: round 7 (retire_pick.lua on every deck) running.
   PREPARED (not run): output/addon/make_scripts_1_8_41.py (bumps make_addon_engine: Tristen vt103 1.8.41-T, testers vt104
   1.8.41 on 13.2.4; writes *_1_8_41* from *_1_8_40* + chain_1_8_41_testers.ps1 build only, recycles the testers' 1.8.36 pair)
   and gates_1_8_41.py (race rows 127-133 = 28 + 16 HD promo faces vs sets png, diff < 4; on 1.8.40-T it FAILS as it should).
   Run order at packing: make_scripts_1_8_41.py -> go_1_8_41_T.ps1 (Tristen, installs on I:) -> chain_1_8_41_testers.ps1.
   addon_install.py unchanged since 11-30 = no exe step. The trainer's files must be wired in BEFORE make_scripts runs.
   ~00:45 local 12-03: trainer hand-over (11 decks 723-733 / AI 6723-6733 + 6297 stand_rested + pick_fix) PORTED
   (output/rp_vintage_decks_20261202/port/port_1_8_41.py: sets/fighters deck files, ai_patches lua, plan.json; RP_EXTRA /
   own_ai.DECKS / make_tristen_ai.NAMES edited). prep = 30 AI texts compile-checked, the 11 equal the trainer's copies.
   RP fighter helper DONE (note rp_fighters_vs_cutins_20261202.md; VS lines need an engine hook = proposal, not shipped).
   "packing" sent to card-fixer-2, trainer, vgsim lead 2. Engines vt103 (664DDF45...) + vt104 (C462DEF3...) self test 0 failed.
   NEW: RP_EXTRA decks ship in Tristen's RP DLC only (addon_fighters export_cpu): all 12 use Tristen-only G sets; the testers'
   1.8.36 DLC had shipped 297 without its cards. 01:00 go_1_8_41_T.ps1 running (tab "1.8.41 prep + engines").
   DONE: 1.8.41-T INSTALLED on I: 03:27:42 (vt103, F825-13A6, 16/16 bug tests); testers' 1.8.41 BUILT 03:56 (vt104, cab 5619 cards,
   preinstall 0 problems; not sent). 6 zips. "packed" sent ~04:20. Report notes/handoffs/pack_1_8_41_20261203.md.

## MORNING PUSH 2026-12-03 05:10 (user: "2 hours left till im fully up")
User: "make sure the cards are all fixed and vgsim now finds every bug before it gets to us and the ais are thinking like a
player would thats the point of the ai" (memory feedback-ai-plays-like-a-player) + "Yes, send it" (testers' 1.8.41: the user
sends it himself; Claude has no channel -> Testers Install\SEND-NOTE-1.8.41.txt written, H: NOT touched (H: = 13.2.3 + 1.8.35)).
Briefed at 05:15, hand-in 06:00: card-fixer-2 (every fixable card), vgsim lead 2 (whole-pool guards for every user bug class
over all sets, hits -> card-fixer-2), deck trainer (column_call2 + Fenrir picker + watch fights for non-human moves; Leon if time).
PREPARED: make_scripts_1_8_42.py (vt105 / vt106; all 13 scripts from 1.8.41; recycles 1.8.40-T + testers' 1.8.41).
Order at 06:00: wire hand-ins -> make_scripts_1_8_42 -> prep_engines_1_8_42 -> go_1_8_42_T (I:) + chain_1_8_42_testers -> checks.
make_tester_addon README line no longer says "the author's 10.6.152" (stale).

## 12-03 midday (user: "bad commander", too slow; 13.3.1 out at 11:43; "deck trainer only put one deck in")
- ONE-DECK BUG = commander's wiring: 12 RP rows replaced each other at install. Fixed: addon_fighters.fill_columns; I: hot-fixed
  12:45 (hotfix_rp_rows_1_8_41_T.py, rows 184-186 read back = 4 decks each incl. 297); gate #3 in gates_1_8_41.py.
- Adoption session local_83213539 (stopped once) resumed on DZ-BT13.3.1 (_clean_base_DZ-BT13.3.1 made 11:56): base check ->
  clashes (name part 521 his 'Fujin Raijin' vs our Luxury Wave) -> engine -> 1.8.42-T on 13.3.1 -> I:.
- Deck trainer: 60-min hard stop for player-like rules, hands over to the adoption session + commander.
- vgsim lead 2: hourly numbers; oracle 10/26 -> all 26; guards on the 13.3.1 base when ready.
- card-fixer-2: grade-low 20 + filter-pair 18 first, then the 97 parked.
- Deck trainer done (HANDOVER_1842 + 1842b to the adoption session: 11 decks player-like, Big Belly out) and ARCHIVED (red);
  replacement rp-watch-pass = local_a6764ead-e8af-4b58-ab98-ac2b134f83f6 (watch pass, 12 RP decks + Leon), reports to the commander.
- 12-03 afternoon: adoption session DELETED by the user after building 1.8.42-T (13.3.1, report pack_1_8_42_T_20261203.md);
  the user installed it on I: himself; the commander re-ran install-addon in place for the last step (clan logos) 16:5x:
  I: = DZ-BT13.3.1 + 1.8.42-T, vt105 14633AE4, fingerprint 86E9-7DC6, RP rows read back 4 per fighter. NOT in 1.8.42-T:
  trainer's HANDOVER_1842/1842b, g_bt11 0.1.13, EB11 0.1.11 (green, in test_mods) -> 1.8.43-T (commander builds; needs a
  separate clean build base: the user installs from _clean_base_DZ-BT13.3.1, so it holds the testers' add-on now).
  card-fixer-2 -> card-fixer-1203b local_4f7bfc0e (handoff-card-fixer-20261203.md). New: sleeves-decknames
  local_02dfbbb4 (custom sub sleeves + CPU deck-name labels, user "do both"). vgsim bug tests on 1.8.42-T NOT run yet.
- 12-03 night 1.8.43-T (commander builds, user asleep, game CLOSED 20:2x): build base _build_base_DZ-BT13.3.1
  (build_base_13_3_1.py: 13.3.0 download + our unzip of the 13.3.1 update in Tester Pack\_upd_13_3_1; 0 bad). AI port
  port_1_8_43.py applied (column_call2/4, floor11, fenrir_engine; 6297 + 3). make_scripts_1_8_43.py -> *_1_8_43*; prep +
  engines DONE 20:46 (vt107 6C63F603, vt108 3D629B71, self test 0, 11 tristen_ai texts = trainer's). NEXT: wait for
  card-fixer-1203b's Koralia PR/0343 pr06 fix (until ~21:45), then powershell -File output\addon\go_1_8_43_T.ps1 (installs
  on I:) + chain_1_8_43_testers.ps1 (build only; its testers' recycle is HELD) + bugtests_1_8_43_T.ps1; report
  notes/handoffs/pack_1_8_43_T_20261203.md + morning summary. Super mod list (F:\DD2 Super Mod Data\00_comparison) routed.
  Koralia fix did not land by 22:05 (pr06 still 0.1.10) -> next pack. 22:08 night_1_8_43.ps1 started; 22:58 STOPPED before the
  install (pack step) because the watch pass's HANDOVER_1843 arrived (+74 GK, +65 Leon G, +45 Blau; ride_boss = the user's
  "rode the 9k VG with Maelstrom in hand"): port_1_8_43b.py applied, night_1_8_43.ps1 now runs prep first; restarted in tab
  "1.8.43 night build" (c9): prep -> go_1_8_43_T (I: install) -> bugtests -> testers' chain -> testers' checks.
  DONE: 1.8.43-T INSTALLED on I: 03:19 (vt107, 1911-5E78, 16/16 bug tests, RP rows 4/fighter); testers' 1.8.43 built 03:41
  (5891 cards, 0 problems); 6 zips; "installed"/"packed" sent. Report notes/handoffs/pack_1_8_43_T_20261204.md.
  NEXT = 1.8.44-T: Koralia pr06, g_fc01 0.1.14, BT17/015 Tyrannoquake (card-fixer-1203b), Leon 6721 aqua_order + round 19
  (Super mod rules: ride_keep, gd_trim, guard_take) + stride_exact (vgsim lead -> watch pass), sleeves + deck names (local_02dfbbb4).
  Ritual X (kw 22 empty param) likely DEAD in game (Dragfall / Dragabyss): card-fixer proving, vgsim to close its gate.
- PATH trap 12-03: machine PATH has c:\devkitPro\msys2\usr\bin before C:\Python314 -> bare python = broken msys2; pin
  C:\Python314 (asked the user whether to reorder the system PATH, no answer yet).
2. Say "packing" to card-fixer-2 (freeze sets/, source/mods, output/test_mods) and the trainer.
3. Build 1.8.41-T (Tristen) + testers' 1.8.41, BOTH on DZ-BT13.2.4, from the 1.8.40 scripts (output/addon/*_1_8_40*,
   text replace). Testers' engine line in make_addon_engine.py moves off vt100/13.2.3 onto the 13.2.4 base. Gates:
   check_addon_build, preinstall check, check_rp_faceplates, G_RACES 127-133 rows in text_fixes_addon.json (missing in
   1.8.40-T), 16 HD promo faces, choices rows.
4. Install 1.8.41-T on I: (standing yes; only if the game is closed), self test, vgsim bug tests on I:.
5. Testers' zip: build only, into Tester Pack\Testers Install. 6-zip rule. Send nothing anywhere.
6. Report notes/handoffs/pack_1_8_41_20261203.md; "packed" to the team; morning summary for the user.

## In flight at hand-off
- 1.8.39-T DONE: installed on I: 2026-12-02 02:27:30 (rc 0, vt101 sha1 64047CD7...5916, self test 0 failed, 13/13 bug tests green
  on I:, g_bt09 0.1.20 whole). Report: `notes/handoffs/pack_1_8_39_T_20261202.md`.
- Migration lead got "1.8.39-T packed" (~02:50): cut-over + proof running. Card fixer HOLDS writes to sets/g_* + output/test_mods
  until the commander says the cut-over is done (engine freeze lifts then too).

## Done today by the commander
- Reset plan + team; bugs 8-12 logged; name-part remap fix (make_tester_addon.py:509, 14 rows); RP fighters -> ZERO
  (Matt 510, Tristen 509, Hao 531, Harvey 535; names kept; zero_skin_set `head_eyes` option; addon_fighters lets ZERO sets into
  the RP DLC only) installed on I: in 1.8.38-T at 19:32; safety copy of our engine sources
  (output/backups/engine_src_mods_shared_native_20261201); Nick Saraev skill + MCP server (user-level).

## Open questions for the user
Gearnext: could a different-named card really be turned face up? Pulsar's board? SPARKING asked "pay CB1?"? Taiten / Ascend
Grave: any face-up damage when tried? Backup drive for the 43 GB (at removal time).
Deck trainer (12-03): ship the "human-looking" rules that cost nothing in vgsim (column_call2 on GoldenKnight / Sisters / Bluish /
Luard, Fenrir's soul-blast picker)? Not in 1.8.41 (lists-test rule); on a yes the trainer prepares them for a later build.
RP fighters (12-03): OK that the AI-art leftovers moved out of sets/ (output/backups/rp_fighters_before_vs_20261202)? VS-line engine
hook (fighters 58+, also fixes his ZERO fighters, upstream candidate): build it?

## Clean-up list (phase 5, ask the user once, then Recycle Bin)
output/rp_zero_20261201 (scripts + DLC copy), output/backups/rp_fighters_before_zero_20261201 (once the user likes the ZERO
look), superseded output/addon/*_1_8_3[0-7]* chains, stale bench_* copies, old briefs in the shared notes folder.
NOT YET: source/loader_cache_frozen holds the ONLY copy of our Kai 691, Misaki 292/173/296, Reverse Kai 290/291 CPU decks
(migration lead, 2026-12-02). Keep it until they are saved as a real source under source/mods and make_upstream_fan_cpus +
addon_fighters.py:256 read that source (migration lead assigned).
  14:02 update: decks saved (source/mods/our_cpu_decks/data/recipes.json, no renumber: nothing ships them; if ever, 734+).
  STILL OPEN (migration lead session archived before it got this): addon_fighters' CPU list rows / AI files /
  cpu_versions.tsv + vgsim plain-pool card registry still read the frozen cache. Move them (byte-equal export_cpu, vgsim 6
  old fails, no add-on job running), grep the path to zero, THEN list the cache for clean-up.
- Deck trainer ids approved: recipes 723-733 / AI 6723-6733 (re-check vs the author's tables at hand-over).
- PR 20: conflicts fixed (ours relabelled 10.6.279/280, his 13.2.4 main merged in, self test 0 failed), pushed on the user's
  yes, MERGED by the author 2026-12-02 21:23 UTC.
- 1.8.40-T on DZ-BT13.2.4 INSTALLED on I: 14:19:41 (vt102, faceplates 4/4 match, 16/16 bug + name-part tests). Report:
  notes/handoffs/pack_1_8_40_T_20261202.md.
- Faces: our sets' sources = fixed scans; the AUTHOR's package has old faces for pre-11-27 PR sets (BT14/15, MT01, FC02...)
  + his own sets never got them. output/fixed_faces/author_faces_check.py -> author_faces_report.json. Route (PR vs our
  pack override) = user's call.
