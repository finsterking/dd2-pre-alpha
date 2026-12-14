# Card-fixer handoff 2026-12-05 ~19:45 (2nd card-fixer chat went red; replaces handoff-card-fixer-20261205.md)

Role: card-fixer for VGDD2 (Cardfight Vanguard Dear Days 2 modded). Own each fix end to end (find, fix, vgsim test, install on I:).
Commander = local_c5d1474b-aac4-478a-979b-b0cd25f0168c (report in ONE short line). vgsim-lead = local_c5981195-eb92-43fc-83a6-931f3916dbc6.
Play install I:\Dear Days 2 Author (still 1.8.44-T + dinput8 23EE063E). Workbench I:\Dear Days 2 Modded\Modding Stuff.
Team rules: never launch the game, never touch E:, nothing outward without the user's yes, never change the author's cards unless
the user asks, commit nothing, heavy jobs via tools/lane.py in a visible Terminal tab, Python = C:\Python314\python.exe -E -X utf8,
short plain replies (user follows over Remote Control). Before reading big files use graphify (commander tip):
`C:/Python314/Scripts/graphify.exe query "<question>" --budget 1500` from I:\Dear Days 2 Modded.

## 1. NOW: finish 1.8.45-T (nothing installed yet)
- All 14 end-of-turn set rebuilds are DONE in output/test_mods and checked vs I: (0 unexpected): g_eb02 0.1.12, g_tcb02 0.1.20,
  g_bt02 0.1.8, g_bt08 0.1.28, g_bt09 0.1.22, g_rc01 0.1.7, g_fc03 0.1.22, g_cb03 0.1.16, g_chb02 0.1.12, g_fc04 0.1.7, pr06 0.1.12,
  g_fc02 0.1.9, g_bt13 0.1.12, g_chb03 0.1.9. Checker: H:\claude\claude\f8bf8e44a78c3aa1\ccb5c952-794c-45b3-bc58-41f322d32630\
  scratchpad\eot_check.py vintage_<set> (wraps bench_ggaps/mod_vs_installed.py; allows EOT rows, G-unit Stride cost, GB single
  gate, PART_REMAP, race +2; explained extra diffs = deliberate 12-03/04 source fixes in G-BT08/091, G-BT09/003/S01/029/060/S14,
  CC rule in G-BT13).
- Scripts: output/addon/make_scripts_1_8_45.py made *_1_8_45* from the 1_8_44 ones (run_all / go / chain / build / pack_install /
  install_i_1_8_45_T_on_13_3_2 / bugtests (+test_delete_stride_20261205) / chain_testers / checks_testers / cab / gates / scan).
  make_addon_engine.py bumped: vt111 (Tristen) / vt112 (testers), 1.8.45(-T).
- 1st run 19:00 FAILED at "pack tristen": effcolor.py anchor 0x. Cause: Tester Pack\_build_base_DZ-BT13.3.2 was written into at
  15:51 (~5,900 files, package.author.json, install-addon.exe, effcolor.py already patched: someone ran an add-on install against
  the build base; culprit NOT found - tell commander). Engine vt111 built OK 19:00 (check below). Bugtests 19:14 ran vs OLD
  1.8.44-T (6 fails, expected).
- RUNNING at handoff: base rebuild `output/addon/build_base_13_3_2.py` (robocopy /MIR 13.3.0 + 13.3.2 update + manifest check)
  in Terminal tab "card-fixer pack 1.8.45" (c3), heavy lane.
- Next steps:
  1. When the lane frees: check the base log tail (Tester Pack\logs\build_base_13_3_2.log), `grep -c _recolor
     _build_base_DZ-BT13.3.2/source/effcolor.py` = 0, no data/package.author.json.
  2. tasklist (no VGDD2.exe), lane.py status all free, then in a visible tab:
     `powershell -NoProfile -ExecutionPolicy Bypass -File 'I:\Dear Days 2 Modded\Modding Stuff\output\addon\run_all_1_8_45.ps1'`
     (engine tristen -> scan -> pack -> gates -> recycles 1.8.43-T pair -> install on I: -> bugtests -> testers engine+pack
     (recycles testers' 1.8.44 pair, 6-zip rule) -> testers checks). Logs Tester Pack\logs\chain_1_8_45_T.log etc.
  3. Verify vt111: `grep -a -c "15000 -> 20000, not 20000 -> 25000" output/addon/engine_vt111/dinput8.dll` >= 1, selftest_vt111.log
     "self test: 0 failed", engine_vt111/src has gc1_success_raise + gu_delete_heart. Installed I:\dinput8.dll sha1 == engine_vt111.
  4. After install: eot_check on 2-3 sets now shows the EOT rows equal (proof they reached I:). Bugtests: Stationery Hero green
     expected, Balaurl retire green, Kundalini still open.
  5. SendMessage vgsim-lead "install done" (it PAUSED all vgsim runs for the install). Commander one line: 1.8.45-T on I: + what's
     open + the 15:51 build-base write + dead-text result (below).
- Engine change in this pack: engine_g_test/gc1.c gc1_success_after: Success read power AFTER the status landed and added the raise
  twice (vgsim-lead, I: log 16:38: Bigbelly +4000 on 9000 Tiger logged 13000->17000; drive +5000 fired Success 20000 at a true
  18000). Fix: if after < before + raise: before = read - raise, after = read. Self test updated (CHECK text above = vgsim-lead's gate).

## 2. Dead-text cards (commander task) = DONE, report it
vgsim-lead's list cut to 2: CEO Amaterasu (BT01/006 ...) and Sealed Blaze Sword, Prithivih (D-BT04/SP40, D-SD06/014). Neither in the
author's CARDS.txt nor in our sets = retail base-game cards (likely a native class vgsim-lead's scan missed). Ours 0, fixed 0.

## 3. Then: Super port (user 2026-12-05: "use as much of super as u can port just make sure its in our code not theirs")
- Plan: notes/tools_ports/super_port_plan_20261205.md (batches, rules: our ids / name parts / numbers only, re-implement engine from
  exe facts, vgsim red test first, small fixes straight to I:).
- Review: notes/tools_ports/super_vintage_usable_20261205.md. Row diff of the 132 changed imported G cards:
  notes/tools_ports/super_g_row_diff_20261205.md + .tsv: 54 REAL FIX rows (cond 19->160 x7, cond 890="unlocked N"->our 1085 x6,
  event 16->11, circle fixes, G-CB06/001/009/013, G-BT12/003 ...), 24 OUR EDIT, 12 NEEDS ENGINE, 248 noise. Scripts in the
  scratchpad above (dump_super.py, diff_rows.py, report.py).
- 12 NEEDS ENGINE (user asked; order: lock first): Super 1273 put hand card on RC locked (Ideal Ego Messiah G-EB03/009 #1, Myga
  Messiah /038 #0); Super 911 lock opp units (Chaos Breaker Close G-EB03/010 #1, Dubnium /039 #1); filter 9 0x54000000 (probably
  "locked", inferred: G-CB06/007 #1, /035 #0, G-TD15/005 #0); one-offs 0x29000000 G-BT05/001 #1 (FIX23-1), 0x6a000000 G-BT11/008 #1,
  0x20000303 + event 186 G-BT13/016 #0 (FIX20-9), 0x27000015 PR/0691 #0; Super action 492 G-BT14/011 #0 (ours 492 differs -> new).
- Zeroth Dragons (user asked): Gyze G-BT14/001 #1 #2 parked (whole card), Ultima /002 #1 parked (Super: mode 5 + op 39, only 998 left),
  Drachma G-BT13/001 #1 parked (1328 + Dominate queue 0x1400D4E6A), Dust /003 check FIX18-11 (no self-damage at opp 5). Stark,
  Megiddo, Zoa built.

## 4. Still open (from the 1st handoff)
Kundalini G-FC03/047 given row; Ideal Ego Messiah #0 (lock cost); excluded EOT: G-CHB03/055 Styx, G-EB02/015 Meilleur,
G-TCB02/041 Aribelly; G-BT05/004 #2 dead Super sub-event; author's BT13/041 + /101 0x86 bug (only if the user asks); FIX51.3 scan.
Memory to save later: build base can be written into by installs - check it clean before a pack.
