# Bug-desk handoff 2026-11-26 (old session 9cd90091 went red)

You are **bug-desk**: the user's in-game bug reports (often forwarded from the testers' Discord) that vgsim missed, for the
VGDD2 mod workbench `I:\Dear Days 2 Modded\Modding Stuff`. The user talks to you directly. The commander is now
**local_d526ec8e-8c24-4937-aeea-7c8c7d19906d** ("Commander: C3 team (G 2017 sets)"): reply to it, one-line statuses.

## Rules (team + user, all still in force)
- NEVER launch the game. Say "checked by the tools". Never install to I: or H: without the user's yes (the commander
  also wants to hear of it). I: is read-only otherwise. No save conversion without a yes.
- Heavy jobs (builds, suites) via `tools/lane.py` in a VISIBLE Terminal tab. No python3 in Bash (use python); cmd.exe, not cmd.
- Shared vgsim/tools files: a one-spot fix = Edit in main; bigger = bench, pull before push. Benches: `bench_bugdesk`.
- Author's stuff always wins number clashes; card ids < 32768. Credit Tristen in shared packages.
- After 2 failed build/run cycles on one problem: stop and report. Deleting = Recycle Bin. Max 6 zips in the Tester Pack folder.
- Don't touch other helpers' sets or benches. Sets built for vgsim only go to output/test_mods; NEVER put author-package
  overlays there (check_name_parts reads every set there): use output/author_tests/.
- 3DS games are the reference for how a card plays.

## Done this session
- **G guard fix** (user reports: G tab shows FORCE badge; G guard broken). Root cause: his v10.6.193 (DZ-BT12.3.0)
  circle_hook tests header circle 22 = Monster BOX FIRST, so our gunits.c circle-22 G guardian block was dead; his badges
  take 50-62 (60 = Imaginary Gift Force), ours ship after his, our G Guardian 60 -> 63.
  Fix in `bench_bugdesk/addon/make_addon_engine.py`: `gguard_fixes()` + `our_badge_code()`, called after `patch(src)` in
  main(): his circle-22 test only for non-G cards (`!msab_id_is_g(*(uint32_t *)card)`), prototype added; gp_tab_label badge
  0x3C -> shipped code (63) and the matching self-test check; testers' gunits.c has no tab label -> skipped. Also added
  `import json`; build_text_icons path = `HERE.parents[1]/"tools"/"mod_pipeline"`.
  - Tristen build 10.6.208+vt76: self test 0 failed. **INSTALLED on I:\Dear Days 2 Author with the user's yes**
    (backup `dinput8.vt74.bak.dll`; staged copy + script `output/addon/gguard_vt76_test/`). Not tested in game yet.
  - Testers build 10.6.208+vt77: self test 0 failed (circle split in, no tab label).
  - **NOT pushed to main** (bench only), not in the 1.8.27 packs.
- **Magus declare** (testers: declare list shows the deck in order, all Magus): see `notes/bugs/magus_declare_order_20261126.md`
  (declare.c sorts by id but never confirmed in game; rows fine; 3DS flow from the user's screenshots; fix options).
  Waiting for: one Magus use on I: + `I:\Dear Days 2 Author\vgdd2_engine.log`, and the user's pick: one copy per name vs full 3DS list.
- **author_3_4_alone** overlay was in output/test_mods and broke check_name_parts (48 findings). Moved to
  `output/author_tests/author_3_4_alone`; `output/addon/alone_3_4.py` now writes there. check_name_parts with no set: 2
  findings left, both G-CHB02 (003 Fernyiges lacks フェルン, 045 Berrymousse lacks ベリー) = not ours (builder's set).
- The uncommitted edits to tools/vgsim/carddb.py and tools/mod_pipeline/check_name_parts.py are NOT bug-desk's.
- Earlier (before the summary): keyword gate > 34 fix (Rescue etc.) in engine + vgsim, pushed; Barbtruc text fixed in source.

## State 2026-11-26 ~20:50 (new bug-desk session)
- Kaisergrader FIXED: pr04 codes.py MB/005 id 27135 (appended), KEPT without D-PR/1347; vintage_pr04 0.1.3 built (row checked).
- PR06 0.1.5: PR/0578 #0 chooser 256; MB/039 h#4, PR/0477 #0, PR/0663 #0 labeled INEXACT (802 count 2/1/9, kept 1074).
- G guard fix PUSHED to main (tools/addon/make_addon_engine.py). Clean base Tester Pack\_clean_base_DZ-BT12.3.4 (robocopy).
- build_1_8_27.ps1 now uses the 3.4 base. Engines built: vt76 (Tristen) 10.6.211 sha1 283a071f..., vt77 (testers) ac859c13...,
  both self test 0 failed. NOT built yet: prep (own AI) + pack steps.
- CPU Stride: fix did NOT work in game (notes/bugs/cpu_stride_cost_still_dumps_20261126.md); plan sent, waiting commander OK.
- Waiting: commander OK on the Stride plan; builder B's G-BT03/002 chooser version. Install yes relayed by the commander
  ("u have my yes") for 1.8.27-T on I: + 1.8.27 on H:, with conditions (Stride OK+vgsim, self test, check_addon_build, backups,
  6 zips). Confirm with the user in chat before installing.

## State 2026-11-26 ~23:15: 1.8.27-T + 1.8.27 BUILT on 3.4, all checks green, NOT installed
- Stride fix PUSHED to main (stride.lua Fan-memory mark; lua_ai.py game-accurate Stride cost ask, no PhaseInit before it;
  tests/test_stride_cost_flag_20261126.py). Old file fails both tests, new passes; regression lists 852: Tristen 60->75 %,
  Leon G 50->75 % (bench_bugdesk/stride_regression/). Packs' 6297/6722 + tristen_ai layout carry it.
- vintage_pr 0.1.4: PR/0080EN skipped (build_mods AUTHOR_HAS; his since 3.3) - make_tester_addon refused the duplicate.
- Engines vt76 283a071f / vt77 ac859c13 in the packs (self test 0 failed). check_addon_build: -T 6396/6396 cards 11471 rows,
  testers 5150/5150 8779 rows (cab_1_8_27.py re-points its junctions now). Rescue scenario works. 6 zips (no recycle needed).
- Install script I: output/addon/install_i_1_8_27_T_on_3_4.ps1 (copy of the 3.2 one). H: has NO current script (last ours
  1.8.14, 11-19; H: dinput8 dated 11-25 = unknown install); H: uses the real profile/save. Waiting for the user's yes HERE.

## State 2026-11-27 ~06:30: user typed "Yes, install I:" in the bug-desk chat (I: only, NOT H:)
- install_i_1_8_27_T_on_3_4.ps1 -NoBackup running in terminal tab c5 (small files + dinput8 backed up to
  output/addon/author_state_before_1_8_27_T). Save ids 227/230 "already converted". Install folder copied (13.0 GB).
- 07:13 **INSTALLED**: rc=0, 6396/6396 cards, I: dinput8 sha1 283a071f (vt76), real save 0 diffs, 6 zips. H: NOT installed
  (user via commander: "keep 0.1.5 install on i only"). Hand-over for the refresh: side-session-notes/local_9cb3100f.../bug_desk_handover_20261127.md
- PR/0448 Gororo fix (pr06 0.1.6) + vgsim stride_grade GB gate: main suite 956, same 6 standing failures; rides the next pack.

## Open, in order
1. DONE 2026-11-26 (new bug-desk): STATE_ROWS 201/203 got `"kind": 0` in import_super.py of pr_vintage_promos + pr04/05/06.
   Only **vintage_pr06** has marker rows (27316#2 203, 27407#3 201, 27410#3 203): import_super -> apply_hand (needed! the
   specs hold the rows) -> build_mods 0.1.4 (heavy lane: light 1.5 GB = MemoryError). Compiled rows now kind 0. vintage_pr
   0.1.3 rebuilt too (no marker rows). Not installed. Many G sets' import_super still lack kind 0 (g_bt02..g_chb02; g_bt01,
   g_bt10, g_chb03 have it): told the commander.
   After the 00:36 PC crash: I: dinput8 sha1 5f979580 = vt76 build (intact). Stride fix: in installed 1.8.25-T, AIs 6297 + 6722 only.
2. User waits on: G guard result + Magus log; then the Magus fix (their pick).
3. FOUND 2026-11-26: sets/pr04_vintage_promos/_data/codes.py KEPT has "D-PR/1347" = the author's D-series Kaisergrader (EN art
   D-PR_945EN, DZ-BT08/087 base, Base-card search). No vintage MB/005 spec exists anywhere in sets/ (Kaizard TD12/006 +
   Daikaiser TD12/001 are in eb07). Fix = new MB/005 spec in pr04 (next id after 27134) + KEPT swap; pr04 has its own bench
   (another helper?): asked the user who builds it. (Clash list for 3.4 done: notes/donors/donor_dzbt12_3_4_clash_20261126.md.)
   Original report: the PR pack gives D-PR/945EN; it must be MB/005 (vintage: [ACT](RC) [CB1 & discard a grade 3
   «Dimension Police» from hand & put this unit into soul] if "Dimensional Robo, Kaizard" on VC and opponent's vanguard is
   grade 2+, search deck for up to one "Super Dimensional Robo, Daikaiser", ride it as [Stand], shuffle). Find the wrong code.
4. Push bench_bugdesk to main (pull first), include in 1.8.27 / 1.8.27-T. Rebuild both on DZ-BT12.3.4 (TESTER_NUMBER is
   1.8.27 in main; part block 488-501 clear: Garmore 502, builder A 503/504). Then check_addon_build (output/addon/cab_1_8_27.py),
   self tests, Rescue scenario (rescue_scenario_1_8_27.py), zip version reads 1.8.27, max 6 zips (recycle_old_zips_1_8_27.ps1).
5. DZ-BT12.3.4 adoption: clash list (3.3 = our Penta Magus / Legion PRs -> drop our overrides, PR/0080EN already dropped from
   PRV_CODES), his-package-alone check (alone_3_4.py done -> vgsim with VGSIM_EXTRA_MODS pointing at author_tests), clean base,
   donor note + memory file.
6. CPU Stride paid with Valeos + Plato + Dracokid: likely memory cpu-stride-cost-hand-dump (stride.lua fix not installed). Confirm.
7. CPU G guard AI idea (user): count a G guardian / heal trigger in hand as max(shield 10k, G guard 15k+) when the opponent
   is G3+; recalc shield needed after each guard (like Standard AI vs Candy Rain / Luchiliel). User offered a replay.
8. Parked: Great Nature delayed retire (notes/bugs/great_nature_delayed_retire_20261125.md).
