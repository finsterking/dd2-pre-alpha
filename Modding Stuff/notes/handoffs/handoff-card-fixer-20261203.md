# Card fixer handoff 2026-12-03 17:35 (old session local_41cee2f4 hit status red; the user asked for a new chat)

## Role
- You are the card-fixer for VGDD2. Commander: local_d0f49b41 ("Commander (reset 2026-12-01)"). Report to the commander.
- Workbench: I:\Dear Days 2 Modded\Modding Stuff. Play install: I:\Dear Days 2 Author (1.8.42-T installed 16:31 today, engine
  v10.6.293+vt105).
- You own:
  - sets/g_*
  - output/test_mods/*
  - output/engines/engine_g_test
  - tools/addon/addon_gpieces.py
  - notes/sets/g_parked_abilities.json
- You are the only engine writer (engine/src).
- NEVER edit tools/vgsim. It belongs to vgsim-lead-2, local_8c0eb8a0. Ask them for guards and mirrors.
- Notes folder (old session; read it, write your own status there or next to it):
  C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d
  - card_fixer_status_20261201.md: the bottom sections are today's.
  - card_fixer_tools/: read-only scan scripts:
    - gradelow_*, act26_ours.py, soulev_retail.py, pairscan.py
    - gc1ev_ours.py: rows on events 1958/1959/1962
    - eb11_diff.py

## Team rules (verbatim)
never launch the game; author's numbers win clashes; ids < 32768; heavy builds via tools/lane.py in a visible Terminal tab;
python -E -X utf8; no python3 in Bash; no Japanese in PowerShell args; keep each file's line endings; commit nothing; nothing
outward; deletes only to the Recycle Bin on the user's yes; credit Tristen; keep the user's email private.
- Commander: use one heavy slot only; keep the other free. Each fix needs its vgsim check green.
- PATH TRAP (new today): Bash and new terminal tabs resolve `python` to C:\devkitPro\msys2\usr\bin\python.exe, which dies
  ("Failed to import encodings").
  - Use C:/Python314/python in Bash.
  - In .ps1 scripts, start with `$env:PATH = 'C:\Python314;C:\Python314\Scripts;' + $env:PATH`. bench_ggaps/*.ps1 already do.

## Where it stands: finish these, in order
1. DONE: g_bt11_demonic_advent 0.1.13 (test_mods). It has two fixes:
   - G-BT11/014 action 26 -> 10 (the user's Chrono Dran Z bug: the chosen grade 1 was not added to hand).
   - G-BT11/043 + S26 soul row on retail event 403.
   The checks were re-run 16:42-17:24 (bench_ggaps/run_bt11_0113_recheck.log, UTF-16). All steps ok, 0 crashes in 13200 fights.
   - New noise, not from my rows: vgsim_checks 045 #0 / 099 #2, hunt S09 #1, never_fired 035 #2 / 093 #1.
   - Optional: confirm 043 is not in the never_fired list in that log.
2. DONE: EB11 0.1.11 built in source/mods (bench_ggaps/rebuild_eb11.py) and copied to output/test_mods/vintage_eb11 (robocopy
   17:34; mod.json says 0.1.11). eb11_diff.py vs the old 0.1.10 shows exactly 7 rows changed:
   - Rows: 9501/001#2, 9504/004#1, 9515/015, 9520/020, 9526/026, 9535/035, 9561/S01#2.
   - Each one: zone 0x3000E -> 0x30011, grade_compare 2 -> 5. Only ability_rows.bin + mod.json differ.
   - The pack uses the test_mods copy (VGDD2_ADDON_FROM_TEST_MODS; "packs": 0).
3. TODO: re-run the guards in the light lane, from tools/:
   & '../bench_ggaps/vgsim_race_grant.ps1' -ModsFile gmods_20261203.txt -Log guards_20261203b -Tests 'vgsim.tests.test_race_guard_20261202 vgsim.tests.test_grant_shape_20261202 vgsim.tests.test_text_numbers_guard_20261202 vgsim.tests.test_grade_low_guard_20261203 vgsim.tests.test_name_part_guard_20261201 vgsim.tests.test_user_bugs_20261201'
   - gmods_20261203.txt lists all vintage_g_* + vintage_pr06; ADD vintage_eb11 if the grade-low guard needs it.
   - Expected after EB11: the grade-low EB11 x11 failures are gone. Two old failures are expected:
     - race TD14/001 (the author's card)
     - filter-pair leftovers (vgsim-lead-2 to answer: PAIR_ALLOW, or clear them on the next rebuilds)
4. TODO: send the commander ONE PACK-READY line for 1.8.43-T. Content:
   - g_bt11_demonic_advent 0.1.13 (G-BT11/043+S26 soul row -> retail 403; 0.1.12's G-BT11/014 + G-BT14 Chrono Dran Z action 26->10
     already in 1.8.42-T)
   - eb11 0.1.11 (grade-low: "grade 0 rear-guards your opponent has" -> zone 0x30011 grade 0 ==, EB11 001/004/015/020/026/035/S01)
   - No 1958/1959 engine fix (see below)
   The commander said local_83213539 is preparing 1.8.43-T. That session id was NOT FOUND in the session list at 16:19; send to the
   commander, who routes it.

## Answered today (do not redo)
- Soul events 1958/1959: the fire code is the gc1.c install_gc1_rescue FightActPutSoul vf38 wrapper, compiled only under DD2_GFIX &&
  GC1_SOUL_EVENTS_ON.
  - addon_gpieces.py never defines GC1_SOUL_EVENTS_ON, so it is OFF in every vt. I: log line 202 confirms it.
  - 0 built rows use 1958/1959. g_bt08 0.1.27 (in 1.8.42-T) uses retail 222 (+ filter 8 = 69 for revelation).
  - Decision: keep the flag OFF (Spark Kid soul crash history, no user). The commander has been told.
- Event 1962 fires under DD2_GFIX (359 re-fire) and is live. Rows: G-BT08/041, G-BT12/018, G-BT13/043.
- Grade-low fixes built 2026-12-03:
  - g_rc01 0.1.6, pr06 0.1.10, g_chb01 0.1.11, g_cb06 0.1.10, g_bt13 0.1.11
  - action-26 fixes: g_bt11 0.1.12, g_bt14 0.1.11
  - all in 1.8.42-T except EB11
- Grade-low rule: the exe reads a selector's grade only for some zone lows (9, 0x11, 0x1B ...). Otherwise use grade filter
  pairs 18-23.
- Exe action 26 = damage to the chosen vanguard. "To hand" is action 10.

## Open / parked (not urgent)
- Filter-pair leftovers: awaiting vgsim-lead-2's answer.
- Magna Daibird G-EB03/015 + S09.
- 97 parked rows needing engine work.
- Bug 8 + the unplayed cost-28 scenario boards: the user plays those.
- bench_ggaps/HOLD_eb11.released.txt: the hold was lifted (renamed, not deleted).
