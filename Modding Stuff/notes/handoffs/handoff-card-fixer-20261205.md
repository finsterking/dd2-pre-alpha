# Card-fixer handoff 2026-12-05 ~17:00 (old session went red; user rule: red chat opens its own replacement)

Role: card-fixer for VGDD2 (Cardfight Vanguard Dear Days 2 modded). Own each fix end to end (find, fix, vgsim test, install on I:).
Commander = local_c5d1474b-aac4-478a-979b-b0cd25f0168c ("Commander: Dear Days 2 mod team"); report to it in one short line.
vgsim-lead = local_c5981195-eb92-43fc-83a6-931f3916dbc6 (exe RE / vgsim mirror; very useful, send it exe facts).
adopt-1332 (pack builder) is GONE: you build 1.8.45-T yourself. Play install I:\Dear Days 2 Author; workbench
I:\Dear Days 2 Modded\Modding Stuff. Never launch the game, never touch E:, nothing outward without the user's yes, never change the
author's cards unless the user asks. Python = C:\Python314\python.exe (-E -X utf8). Heavy jobs via tools/lane.py in a visible Terminal tab.
Running notes (detail): side-session-notes\local_53a7c664-74ab-4aa6-9e84-c86346cd7c25\card_fixer_20261205.md.

## 1. Running NOW (finish these)
- Terminal tab "card-fixer eot sets" (c5): bench_ggaps\rebuild_eot_20261205.ps1 (queue): g_eb02 0.1.11 DONE, g_tcb02 0.1.20 DONE,
  g_bt02 0.1.8 (running 16:40), g_bt08 0.1.28, g_bt09 0.1.22, g_rc01 0.1.7, g_fc03 0.1.22.
- Tab "card-fixer engine cf3" (c4): same script "cb03" -> g_cb03 0.1.16 DONE; now "more": g_eb02 0.1.12, g_chb02 0.1.12,
  g_fc04 0.1.7, pr06 0.1.12, g_fc02 0.1.9, g_bt13 0.1.12, g_chb03 0.1.9. Logs bench_ggaps\run_eot_<set>.log (UTF-16).
- 15 FINAL versions: g_eb02 0.1.12, g_tcb02 0.1.20, g_bt02 0.1.8, g_bt08 0.1.28, g_bt09 0.1.22, g_rc01 0.1.7, g_fc03 0.1.22,
  g_cb03 0.1.16, g_chb02 0.1.12, g_fc04 0.1.7, pr06 0.1.12, g_fc02 0.1.9, g_bt13 0.1.12, g_chb03 0.1.9 (+ g_eb02 0.1.11 superseded).
  run_set writes output/test_mods directly.
- After EACH: `python bench_ggaps\mod_vs_installed.py vintage_<set>` (built vs I: install). Allowed differences: the rows in
  tools\mod_pipeline\g_grants.py EOT_TARGETS / EOT_HOLD / ROW_SETS, plus install-time transforms (G-unit Stride row #0
  costs 65554->196635 + costs[1..]; GB rows' steps[0].conditions[0] kind 7 zone 0x470002 present only on I:), plus older-install
  drift (g_eb02 G-EB02/012 #1, S07 #1 step 3 CC = current source g_gaps_rows.py). Checked OK: g_eb02 0.1.11, g_tcb02, g_cb03.

## 2. Then build + install 1.8.45-T (you own it)
- Follow adopt-1332's steps: side-session-notes\...\adopt-1332_progress.md and output\addon\build_1_8_44.ps1,
  make_scripts_1_8_44.py, run_all_1_8_44.ps1, bugtests_1_8_44_T.ps1. Copy make_scripts_1_8_44.py -> *_1_8_45*, base
  _build_base_DZ-BT13.3.2, engines rebuilt from the shared tree (vt bump), user installs into _clean_base the same way adopt did.
- Before install: `tasklist` (game closed), no vgsim runs during the install, keep the 6-zip rule in Tester Pack.
- Bug in both packs -> refresh the testers' zip too (end-of-turn rows are in both).
- Then vgsim: test_user_bugs_20261201 / 20261205 / 20261205b + test_delete_stride_20261205 (VGSIM_POOL=author VGSIM_G_TEST=1).
  Expect Stationery Hero green after the install; Balaurl retire should go green too (G-unit retarget added); Kundalini open.
- Send the commander ONE line when it's on I:.

## 3. What is already DONE today (do not redo)
- I:\dinput8.dll = 23EE063E (16:05, Tristen 13.3.2 base, output\engines\card_fixer_20261205b, built by
  bench_ggaps\build_cf3_engine.ps1); old I:\dinput8.vt109.bak.dll. Contains: gc1.c Success fix (gc1_success_raise + dispatch on our
  computed power + "no raise seen" log), action 918 player fix, Chronojet P2 alt Stride, gunits.c gu_delete_heart (Stride over a
  deleted vanguard; engine/src + engine_g_test). Testers' vt110 CBA19E2F has gu_delete_heart too. Self-test 0 failed.
- 1.8.44-T installed on I: 15:45 by adopt-1332 (DZ-BT13.3.2 + queue-9 sets + bt17 0.1.16 + pr04 0.1.6).
- Keyword check: only Success was dead (fixed). Plan for end-of-turn rows: notes\sets\eot_rows_plan_20261205.md.
- vgsim tests added: tools\vgsim\tests\test_user_bugs_20261205b.py, test_delete_stride_20261205.py; bt16_mirror.py stride hook
  gated on game_features.DELETE_HEART_MARK.

## 4. Open (after the pack)
- Kundalini G-FC03/047 given row never started in game (replay 165938): cause open (owner had a face-down damage card).
- Ideal Ego Messiah G-EB03/009: #0 text-only (needs encoding: hand card -> RC as locked = action 241 + select mode 25);
  #1 lead from vgsim-lead: the lock cost resets the card (zone_change_status_reset, version +1).
- Excluded from the end-of-turn fix: G-CHB03/055 Styx, G-EB02/015 Meilleur (cost moves the card first), G-TCB02/041 Aribelly.
- G-BT05/004 #2 alt trigger = dead Super sub-event (event 499 / filter 9).
- Author's BT13/041 Abacus Bear + BT13/101 Telescope Rabbit have the 0x86 bug: only if the user asks.
- Super's FIX51.3: a unit called earlier in the same ability can't be hit by later 0x1b targets: scan our rows some time.
