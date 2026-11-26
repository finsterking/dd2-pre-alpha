# Handoff: gfix-checker (2026-11-21, interim, written at 09:00 while the queue runs)

Role: CHECKER in the gfix team (gfix-engine, gfix-sets-a, gfix-sets-b, coordinator local_fc3a5f4e...). Goal: every G card in
`notes/sets/g_missing_effects_20261121.md` works. Team board = `gfix_board.md` in the shared notes folder
(C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\);
all verdicts, new checks and engine-piece rows are there. Older checker handoff: handoff_c2_checker_final_20261120.md.

## Rules (user + task)
Never launch the game / touch E:\...\VGDD2. Python only via tools/capped.py (low RAM). One heavy job at a time (heavy.lock in
the shared folder; delete only your own). Jobs in a visible Terminal tab. Install nothing, commit nothing. Say "checked by the
tools". Don't edit cards or engine pieces (engine.py / interp.py / C = gfix-engine): post findings to owners.

## Scripts (output/gfix_checker/scripts, logs in output/gfix_checker)
queue.ps1 -JobFile jobsN.txt (lines `set folder|mods csv`, or SUITE), check_set.ps1 (vgsim from vgsim_coverage + audit;
now leaves the lock free 45 s after each check so other sessions' pollers get a slot), suite.ps1. Mods line = the set's
`_data/run_set.json` "with" + its own mod id. Probes (run from Modding Stuff/tools with VGSIM_G_TEST=1 VGSIM_EXTRA_MODS=...):
rows.py, probe2.py [-s], search_probe.py CODE#i TARGET [n] [--vc], voltage_probe, kugbau_probe, detonate_probe,
diablo_probe, gclock_probe (+ two_attacks), mechacoach_probe [--gone]. Fight counters: output/vgsim/<set>_vgsim/hunt/*.json
["probe"]["c"]["<card id>#<i>"] (card ids are NOT code numbers: read rows.py output).

## New vgsim checks made today (all in the suite)
1. test_engine_parity_20261121: every G rule piece in all builds (G test, mainline, add-on vt54/vt55 = newest) + each build's
   NEWEST selftest_*.log 0 failed (call-stub FAILs excused only if the untouched vt52 also fails them on this PC + "no memory
   near" in the log). Rows: heart CONT gate, Cray clan 1, Stride onto Legion, G hooks, Legion heart-mate kept.
2. test_deck_rules_20261121: "all clans" cards = clan 1, builder clans, CR deck limits on G deck lists + library.
3. vgsim/legion_log.py + test_legion_stride_parity_20261121: real game logs vs Stride-onto-Legion rule (R1-R4); caught the
   06:36 Author log regression.
4. scenario.py: 918 per-card zones filled (test_scenario_918); column negatives only for the TRIGGER clause (_trigger_clause).
5. vgsim/search_targets.py (+ test): deck searches with no target in their hunt deck.
6. visual.py update_stamp / stamp_findings (+ test_visual_stamp): red "UPDATED" box on faces; run over all 9,452 set faces +
   1,738 patches: only G-TCB02/017 EN (fixed by sets-b in TCB02 0.1.8+).
Also: tools/missing_effects.py = my copy of the coordinator's scan; LB4 enablers in bt17.c g_bt17_lb_ids count as exact.
check_name_parts KNOWN += ADDON G-FC02/009, 026 (ウィッチ vs part 410).

## Verdicts so far (details on the board)
BT05 0.1.4 CLEAN. BT09 0.1.4 / 0.1.5 CLEAN (Mecha Coach 917 mirror bug fixed by gfix-engine, probe OK). BT08 0.1.10 CLEAN for
built rows; 0.1.11 Estelle/Elsie probes OK, full run queued (tab "gfix checker 2"). CB03 0.1.5 CLEAN (Suifa unverified in
fights). LD01 0.1.4 probes OK (GC lock incl. two attacks; Diablo a-c). Engine: Legion heart-mate fix present in all builds;
Diablo 956 Blaster check fixed; filter 917 subject_pos fixed.

## State at hand-over (08:47; the "09:00" times on the board rows were estimates)
- BT08 0.1.11 DONE: CLEAN (verdict on the board 08:55; Estelle only via scenario, hunt deck has no Jewel Knight VG).
- Tab "gfix checker" (c1, jobs11): waiting for the lock; next = BT05 0.1.5 (only SR03/SR04/SR05 reprints changed).
- A gguard session ran its own suite at 08:37 (suite_gguard_20261121_0837.log in output/gfix_checker): read it before the
  final suite; it is NOT our run.
- The new session must re-open these tabs itself if they are gone (queue.ps1 -JobFile jobs11.txt minus the sets done).

## Running / open (as written at ~08:45)
- Queue tab "gfix checker" (jobs11): BT09, BT08, CB03 done; then BT05 0.1.5, TCB01 0.1.2, TCB02 0.1.9, CB04 0.1.8, FC02 0.1.3,
  FC03 0.1.6, LD01 0.1.4, SD01 0.1.2, TD09 0.1.2, SUITE. Tab "gfix checker 2" (jobs12): BT08 0.1.11.
- sets-b priority probes still to do after their runs: CB04/003 Gear Groovy (2/1/0 Gear Dragons), FC02/017 Good End Dragger
  (call one, ride the other), TD09/014 (a hand call must NOT trigger), FC03/003 + 008. Also gfix-engine's 9+136 cards
  G-CB03/024B Ilya, G-CB04/024 Chanomai; Anafiel G-BT09/011 0xF7 in a 918 cond_zone; Lauris 916.
- Parked: after Stride onto Legion the exe probably counts the heart MATE as one of "your units" (0x2000 kept by design);
  vgsim 136 "inferred"; 254 / Suifa / 593 exe orders not proven in the exe.
- Suite: last clean count unknown (07:06 run had 9 artefact FAILs from a mid-run engine.py save; 807 tests). Needs a full
  run with nobody editing vgsim (it is the last job of jobs11).
- Done-criteria left: all sets CLEAN or listed, suite green, rerun tools/missing_effects.py -> notes/sets/
  g_missing_effects_20261121_after.md, final handoff (update this file).

---------------------------------------------------------------------------------------------------------------------------
# FINAL (gfix-checker-2 = local_1ac4f3b7-8361-4fa6-8aea-ab6947ac7980, took over 09:00; this section supersedes the state above)

## Verdicts (all "checked by the tools"; rows on gfix_board.md)
| set | version | fights / crashes | verdict |
|---|---|---|---|
| G-BT05 | 0.1.6 (needs vintage_pr in the overlay) | 7200 / 0 | CLEAN (SR02 #0 text only on purpose) |
| G-BT08 | 0.1.11 | 6000 / 0 | CLEAN (old checker) |
| G-BT09 | 0.1.5 | 5400 / 0 | CLEAN (old checker) |
| G-CB03 | 0.1.5 | 3000 / 0 | CLEAN (old checker); Lauris 916 probe OK |
| G-TCB01 | 0.1.2 | 3900 / 0 | CLEAN |
| G-TCB02 | 0.1.10 | 3300 / 0 | CLEAN |
| G-CB04 | 0.1.9 | 3000 / 0 | CLEAN |
| G-FC02 | 0.1.4 | 7200 / 0 | CLEAN (0.1.3 had the 913 value bug on 007 + 017: fixed) |
| G-FC03 | 0.1.7 | 7500 / 0 | CLEAN |
| G-LD01 | 0.1.4 | 900 / 0 | CLEAN |
| G-SD01 | 0.1.3 | 600 / 0 | CLEAN (0.1.2 FAILED 001#3 Thunderbolt circle 22; 0.1.3 = 23: 3669 triggers, 2948 completed) |
| G-TD09 | 0.1.2 | 900 / 0 | CLEAN |
| engine_vt56 (Tristen) | sha1 31abc59dc713 | parity + 34 tests + TCB02 G guardian fights | OK for install (coordinator decides) |
Testers' pack (vt55, CB01 + BT04, 0.1.0 of 2026-11-20): no gfix-only numbers, no off-VC 207 rows, 0 findings for checks 7 / 8 = nothing to fix there.
Final suite (11:23, suite_20261121_1123.log): 834 OK, 11 skipped (includes checks 7 / 8 / 4b + the vt56 parity rows).

## New checks this session (all in the suite)
7. vgsim.select_lists + test_select_lists_20261121: filter 913 reading a chosen list no EARLIER step fills (FC02 007 / 017).
8. vgsim.row_circles + test_row_circles_20261121: circle-22 rows (face-down G zone) on events other than 311 (SD01 Thunderbolt).
4b. scenario.py: a bind-zone select gets 2 cards in the bind it reads (chooser 1 = opponent's): test_scenario_bind_20261121.
Parity: test_engine_parity_20261121 BUILDS += addon_vt56; TRISTEN_PIECES (native G guard, 207, number 955) checked in g_test +
vt56 source and the vt56 self-test log (vt54 / vt55 lack them = control).

## Probes (output/gfix_checker/scripts; run from Modding Stuff/tools with the set's mods; light lane)
geargroovy, gooddragger [--v0], revolution [--v0], crossorigin, chronodran, fc03 (Bustered + Verano), lauris, kamoji, tyranno,
tcb02 (Hammkichi / Ardillo / Slicer Wolf), nextage, holyflame, thunderbolt [--c23]. probe2.py got "-l" (print the scenario log).
Light-lane pattern: mods line from jobs24.txt, write light.lock, refuse a set heavy.lock names, capped.py --mb 1500.

## Open for the next checker
- Ardillo 018 "retire some of 4" pick not probed (0 and 4 were). Verano INEXACT (deck call may land on the chosen RG's circle).
- Deck gaps seen (rows fine by probe): FC02 Holy Flame hunt deck has no Liberator G3; TCB02 Slicer Wolf no Stab Fang left column.
- Missing-effects after-list: notes/sets/g_missing_effects_20261121_after.md (171 -> 97 cards); rerun if builders change more.
- Parked as before: heart-mate "your units" (0x2000), vgsim 136 inferred, 254 / Suifa / 593 exe orders.

## ROUND 2 (coordinator: user "make sure none of the cards come back as text only"; ships with the 12.2.1 adoption)
- GATE: tools/mod_pipeline/text_only_gate.py (--set <folder> | --cards <dir>), exit 1 + list on an unparked G text-only /
  _fallback / _todo row. Parked list = notes/sets/g_parked_abilities.json (CODE#i -> reason; seeded with the 16 rows the board
  parked WITH a reason). Wired as run_set step "text_gate" (last VGSIM step, G sets only) + addon/check_addon_build.py (before the
  dry build). missing_effects.py imports its gap_kinds (same output). Test vgsim.tests.test_text_only_gate_20261121.
- At gate build time: 39 unparked (BT08 15, BT09 10, CB03 5, CB04 3, BT05 2, FC03 2, FC01 1, FC02 1; list on the board). sets-b's
  session is ARCHIVED (its 7 rows: CB04 016#1/#2, 024#1, FC01 006#1, FC02 009#1, FC03 006#1, 007#1) -> coordinator.
- To do: check every rebuilt set (fights / coverage / probes + gate), the 12.2.1-based engines when donor-bt12-2-1 has them
  (parity BUILDS + self tests), then g_missing_effects_<date>_after2.md.

## ROUND 2 STATE (RED, gfix-checker-2 ~15:30) — brief for gfix-checker-3
Read first: this file's FINAL + ROUND 2 sections, then gfix_board.md from "ROUND 2 GATE BUILT" down. Rules unchanged (no game, no
installs, no commits, capped.py, one heavy job; light lane = light.lock for probes; say "checked by the tools"; visible tabs).
### Gate / parked list
- text_only_gate.py (run_set step text_gate + check_addon_build). Parked list = Keios G-BT03/018#1 ONLY (coordinator policy: zero
  text only; a park needs a technical exe blocker after gfix-engine-2's real attempt). Gate prints PARKED lines in every report.
### Round-2 verdicts so far (board rows)
- CLEAN: vintage_pr 0.1.1 (promo), BT03 0.1.3, BT07 0.1.10. BT05 0.1.8 clean but gate fails 044#0 Dogetts. FC01 0.1.6 clean except
  FINDING 027#1 Uriel (condition 227 = PutSoul -> should be 1084) sent to sets-b-2. BT08 0.1.13 fights clean, gate 2, probes OPEN (board).
### Waiting / open
- Queue tab "gfix checker" (c2, jobs27.txt): BT09 0.1.7, CB03 0.1.6 still to run; read their logs in output/gfix_checker/*_vgsim_*.log.
- sets-b-2 batch 12 building: CB04 0.1.13, FC03 0.1.10, FC02 0.1.6 -> queue them (jobs line = run_set.json "with" + mod id, as
  jobs28.txt) and probe: Warp Drive FC03/006 return GRANTED to the called unit (end of turn: called unit to deck bottom, leaped card
  back); CB04/016#2 new shape (174 + 20, cond 1087, 0x3F -> 28): rerun b11_probe.py; Brenda slot 7: rerun b11_probe.py.
  TCB02 0.1.11 ON HOLD (Obtirandus action 119, gfix-engine-2).
- sets-a: probe the round-2 shapes it listed (Ilya CB03/024B/W, Bisham BT09/065, Goauche BT08/009 956, Thavas BT09/002 957/1089,
  Raistutor 0x1A2, Aila, Ilmatar, Boxtreamer 1340+1088, Split Pegasus 0x1A0) after their runs; BT08's OPEN list above.
- gfix-engine-2 asked: unknown condition kinds 733 (FC02/012#1) + 802 (BT08/037#1, 082#0) (vgsim.cond_kinds); action 119 vgsim mirror;
  Maread grade-4 read with mode 34; its G test C build (0x1A0-0x1A4, 1090-1092, 962) -> then parity + the probes that need it.
- 12.2.1 engines (donor-bt12-2-1): add their builds to test_engine_parity BUILDS when they exist; self tests 0 failed.
- End: final suite, then g_missing_effects_<date>_after2.md (tools/missing_effects.py; Duo B/W mapping fixed).
### New checks this round (all in the suite): text_only_gate (test_text_only_gate), vgsim.cond_kinds (test_cond_kinds).
Probe scripts added: glendios_probe, b11_probe (016/MiMi/Brenda/Warp Drive), plus round-1 ones; light-lane wrapper pattern:
mods line from jobs*.txt, write light.lock, refuse a set heavy.lock names, capped.py --mb 1500.
- UPDATE: gfix-engine-2: 733 / 802 are Super-only -> FC02/012#1 (sets-b-2), BT08/037#1 + 082#0 (sets-a) re-encode; cond_kinds must be 0.
  Round-2 G test engine built (self test 0 failed; 1085-1092, 956/957, 0x1A0-0x1A4, 962): rerun parity + Raistutor / Split Pegasus probes.
- UPDATE: batch 12 queued in tab "gfix checker 3" (jobs29: CB04 0.1.13, FC03 0.1.10, FC02 0.1.7). Probes + the vgsim zone-low-1 /
  chooser-257 gap (MiMi) are on the board (newest gfix-checker-2 row).
- UPDATE: action 119 = status 59 CannotNormalCall (player); vgsim mirror + Maread grade check -> gfix-engine-3. TCB02 hold until then.

## ROUND 2 — gfix-checker-3 (took over ~16:00; board rows 16:30 / 16:55 / 17:30)
Scripts added (output/gfix_checker/scripts): light.ps1 <jobs file> <set|ALLG> <probe.py> '<args in ONE string>' (light.lock, 1500 MB,
refuses a set heavy.lock names; probe2.py needs -s as the FIRST arg); jobs30/31(ALLG = all G mods + vintage_pr)/32; after29.ps1;
thavas_probe.py; deck_names.py ID [NAME] (hunt decks holding a card, G3+ list); part_probe.py PART TEXT (name parts in vgsim).
Tabs: "gfix checker-3 probes" (c1), "gfix checker-3 queue" (c2).
Verdicts: CLEAN BT05 0.1.9, BT08? (0.1.16 fights clean, gate 0, but FINDINGS Prana 008/S06 G-unit delayed row + Ilmatar 010/S08 never
does anything -> sets-a), BT09 0.1.10 (gate: Artiom only), CB03 0.1.7 (gate: Raindear x2 + Sunshine Clear), CB04 0.1.13 (gate: Progress
Second), FC03 0.1.10 fights/gate clean BUT 005#1 Milward G-unit delayed row lost (sets-b-2), FC01 0.1.6 012#1 Jorurirakan same (sets-b-2),
FC02 0.1.7 clean, MiMi 0/2000 in fights + double trigger in scenario asked (sets-b-2). Earlier CLEAN: vintage_pr 0.1.1, BT03 0.1.3, BT07 0.1.10.
Open: engine-3 answer on select count 0 (list gfix_checker3_zero_count_20261121.md in the shared folder); BT02/033 Phoeniciax G-unit row
(11-19 data) to confirm; TCB02 0.1.11 hold (119); vt59 parity + self tests; final suite; g_missing_effects_<date>_after2.md.
Sweep to rerun after each rebuild: fight counters for "held by a G unit" (grep the hunt json files, all g_*_vgsim dirs).
### FINAL (gfix-checker-3, 21:50) — supersedes the checker-3 state above
CLEAN: vintage_pr 0.1.1, BT03 0.1.3, BT05 0.1.9, BT07 0.1.10, BT08 0.1.17, CB04 0.1.14, FC01 0.1.8, FC02 0.1.8, FC03 0.1.12, TCB02 0.1.12,
TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2. Gate-only (engine-3): BT02 0.1.1 Kaiser x2, BT09 0.1.10 Artiom, CB03 0.1.10 Raindear x2.
Engine vt60 (1FBF3F06C04F): test_engine_parity_20261121 GFIX_BUILD = addon_vt60, 6/6. Suite 21:43: 858 OK / 12 skipped.
Zero count settled (engine-3, exe 0x1403115ae): dynamic 0 = nothing; vgsim fixed (test_deck_immune ZeroCount).
test_g_bt02_fixes ColumnNegative skips in the default pool (BT02 only in test_mods); passes with BT02 mods (scripts/bt02_test.ps1).
After2: notes/sets/g_missing_effects_20261121_after2.md. Sent to the coordinator + the adoption session local_b21e06a9.
Probe scripts: r2b_probe (Maread / Sunshine / Obtirandus), r2c_probe (Sunshine select OR, targets), thavas_probe, part_probe, deck_names.
If the 5 gate rows get pieces: rebuild -> rerun that set (queue.ps1 job line) + text gate, and add any new engine piece to the parity test.
WAITING (21:55): gfix-engine-4 (local_853a303b-6012-4626-8d40-1da1d7a07a34) on Kaiser x2 / Artiom / Raindear x2 -> sets-a rebuilds BT02 / BT09 / CB03
(+ maybe vt61: add to test_engine_parity BUILDS / TRISTEN_PIECES, move GFIX_BUILD). Then re-check those 3 (queue.ps1 with jobs35/36 lines) + parity,
send the final CLEAN to the coordinator + local_b21e06a9.

## vt61 (gfix-checker-3, 23:30)
vt61 added to test_engine_parity (GFIX_BUILD = addon_vt61, Fenrir row): 6/6 OK; suite_20261121_2323.log 862 OK / 12 skipped. Still waiting on sets-a's BT02 / BT09 / CB03 rebuilds -> re-check (fights, gate, G-row sweep) -> final CLEAN to coordinator + local_b21e06a9.

## Round 3 (gfix-checker-3, 2026-11-22 01:05)
- Clean (checked by the tools): CB03 0.1.12, BT08 0.1.18.
- BT02 0.1.1 / BT09 0.1.10: gate passes (parks Kaiser x2 / Artiom). The coordinator decides whether those parks count, since their reasons say a piece is buildable.
- BT05 0.1.10: blocked on a vgsim Time Leap regression from engine-4's purge (nopurge.py shows it). Wait for engine-5.
- Then the final CLEAN goes to the coordinator + local_b21e06a9.
- Probes in output/gfix_checker/scripts: xstep_probe.py, sunshine_g0.py, nopurge.py.

## RED — handover for gfix-checker-4 (2026-11-22 01:15)
Coordinator 01:10:
- Kaiser x2 / Artiom parks are NOT accepted. BT02 0.1.1 and BT09 0.1.10 wait for engine-5's vt62.
- BT05 0.1.10, test_eb10 Darling and the 00:20 EMPTY verdicts stay PROVISIONAL until engine-5 makes the purge read the move act's flag bit (+0x198 bit 0; acts 28 / 49 / 176).
- CB03 0.1.12 and BT08 0.1.18 are clean.

When engine-5 reports:
1. Run the full suite (scripts/suite.ps1 in a visible tab). If vt62 exists: add addon_vt62 to test_engine_parity's BUILDS + TRISTEN_PIECES loop, set GFIX_BUILD = addon_vt62, add its pieces, and run it.
2. Run nopurge.py on G-BT05/010#0 /093#0 /S08#0 /041#1. "purge on" must be missing=[].
3. Rerun xstep_probe.py on the 8 rows + EB10 Darling.
4. Run the queue (fights + gate + audit) on the sets sets-a rebuilds (BT02 / BT09 / BT05 + any others). Build job lines like jobs37.txt from jobs35.
5. Send the final CLEAN to the coordinator and local_b21e06a9.

Final CLEAN so far: vintage_pr 0.1.1, BT03 0.1.3, BT07 0.1.10, BT08 0.1.18, CB03 0.1.12, CB04 0.1.14, FC01 0.1.8, FC02 0.1.8, FC03 0.1.12, TCB02 0.1.12, TCB01 0.1.2, LD01 0.1.4, SD01 0.1.3, TD09 0.1.2.
Pending: BT02, BT09, BT05 (0.1.9 was clean before the purge; 0.1.10 is a relabel only).

## gfix-checker-4 (local_07e7eefc-39f0-4ce1-b89e-b7fa6d3a71d7), 2026-11-22 04:30
- Engine-5 move flags (gfix_engine5_move_flags_20261122.md): purge model = exe; Time Leap was vgsim-only, fixed. nopurge.py on BT05 x4: missing=[] -> BT05 0.1.10 CLEAN.
- Suite suite_20261122_0340.log: 866 run / 12 skipped / 1 FAIL = test_eb10 Darling (installed EB10 0.1.2; author 0.1.3 passes; install_loader_donor223.ps1 = user's call).
- xstep_probe.py fixed (soul/drop/hand fill from deck[0]; the deck[-1] fill ate the copies). Rerun agrees with engine-5 (board 04:30). Non-G sweep: sweep_xstep_all.py,
  gfix_checker4_xstep_nonG_20261122.md (shared folder). xstep_dbg.py = probe + list 0 / chosen_name / sel_ver print.
- CLEAN now: vintage_pr 0.1.1, BT03 0.1.3, BT05 0.1.10, BT07 0.1.10, BT08 0.1.18, CB03 0.1.12, CB04 0.1.14, FC01 0.1.8, FC02 0.1.8, FC03 0.1.12, TCB02 0.1.12, TCB01 0.1.2,
  LD01 0.1.4, SD01 0.1.3, TD09 0.1.2. Engine vt61 parity 6/6 (checker-3).
- Waiting: vt62 (Artiom / Honoly / Kaiser) -> parity, then rebuilt BT02 / BT09 + any rebuild for the same-step rows (FC01/021#1, BT06/097#0, FC03/008#1) -> final CLEAN.
  Note FC01 / BT06 / FC03 0.1.x CLEAN verdicts stand for fights/gate, but those 3 rows are EMPTY in game (cross-step) -> the coordinator decides whether they block.

## gfix-checker-4, 08:50 (supersedes my 04:30 section)
- vt62 checked (parity test edited: addon_vt62 in BUILDS / TRISTEN loop, GFIX_BUILD = addon_vt62, GFIX_NEXT "heart place 963"). Suite 0733: 871 / 73 errors recipe 287 / 2 FAIL
  (Darling known = loader runtime still EB10 0.1.2; 963/964 lack a Coverage test). CLEAN list on the board 08:50, sent to coordinator + donor-2-2-3-c (local_510ba753).
- LESSON: the plain vgsim pool = the LOADER RUNTIME rows (modloader/cache/runtime), not mods/. To test a mods/ build use VGSIM_EXTRA_MODS=<id>; for a test_mods build that is also
  installed use VGSIM_PREFER_TEST_MODS=<id> (carddb, 2026-11-22).
- QUEUED (wait for heavy.lock = loader quick_install): tab c1 jobs39 fc02 (vintage_fc02 0.3.26, needs $env:VGSIM_PREFER_TEST_MODS='vintage_fc02' set in that tab: it is);
  tab c3 jobs40 FC01 0.1.9 + FC03 0.1.13. Read their *_vgsim_*.log, then send the 3 verdicts to coordinator + local_510ba753.
- Open: BT02 0.1.2 not clean (vgsim lacks action 184; engine-5 archived). Recipe 287 tests need an owner. vintage_pr 0.1.2 not checked by me.
- Scripts added: sweep_xstep_all.*, xstep_dbg.py, recipe_ids.py, eb10_unittest.py, rebuild_default_cache.ps1, jobs38-40, jobs_default, jobs_eb10; suite/check_set lock fix.
