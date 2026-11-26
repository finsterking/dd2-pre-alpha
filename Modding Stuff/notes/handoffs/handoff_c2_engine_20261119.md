# Handoff: c2-engine (engine-pieces session of the C2 team), 2026-11-19 evening

Role: the ONLY session that edits the G test engine source (`Modding Stuff/output/engines/engine_g_test`) and vgsim's
`tools/vgsim/interp.py` / `engine.py` for new codes. Builders `c2-sets-a` (G-FC03, G-CB03, G-BT08, G-BT09 + TD10) and
`c2-sets-b` (G-BT07, G-TCB02, G-CB04 + TD09) ask for pieces; `c2-checker` owns vgsim checkers (scenario.py, force.py,
lua_ai.py, audits, hunt.py, describe.py) and runs fights / the suite. Coordinator: the "C2 sets compatibility" session.
Shared team notes (read first): `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\
local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\` (`team_plan_20261119.md` = lock order + requests, `c2_engine_queue_20261119.md`).
Nothing of this session is running now; heavy.lock is not held by c2-engine.

## Standing rules (all binding)
- G engine code ONLY behind `#ifdef DD2_G_TEST` in engine_g_test (plain build byte-identical). Live code (mainline
  `mods/shared/native/donor_bt10_111` + add-on via `tools/addon/make_addon_engine.py` hunks) only for the user's own bug fixes.
- Install NOTHING without the user's OK (relayed approvals: confirm directly with AskUserQuestion when in doubt). Never touch
  E:\...\VGDD2 (real game), H:\DD2 Tester pack (testers' copy), or mods/ for test builds. I:\Dear Days 2 Author is the
  user's play folder: only with an explicit OK. Never launch the game.
- Test set builds go to `output/test_mods` (G set build_mods default; `--to-mods` only at install time).
- Python only via `tools/capped.py --mb N -- python -E -X utf8 ...` (RAM cap; never python3 in Bash).
- One heavy job at a time: shared `heavy.lock` (write your name + time, delete when done; others may wait/steal after 30 min).
  Builds of the engine and focused unit tests are fine without the lock; set rebuilds / fights / suite / tester-pack builds need it.
- Jobs > 1 min in a visible Terminal panel tab (mcp__terminal__run_in_terminal). Every engine change mirrored in vgsim with a test
  the same turn. After 2 failed build cycles on one problem: stop and rethink. `cmd.exe` by full path.
- Engine build (G test): PowerShell `$env:CL = '/DDD2_G_TEST'; & 'C:\Windows\System32\cmd.exe' /c '"<engine_g_test>\build.bat"';
  $env:CL = ''` then `.\build\selftest.exe '<engine_g_test>\dinput8.dll' 'I:\Dear Days 2 Modded\VGDD2.exe' '<..>\build\selftest.log'`
  (expect "0 failed"). RESET $env:CL afterwards: once it leaked into a live build (rebuilt clean).
- Live engines: `tools/mod_pipeline/build_engines.ps1 -OutputDirectory output/engines/engine_10_6_NNN` (core fails only the known
  "fan characters" line); add-on: `make_addon_engine.py "I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.1.6.1" <out>`.
- Number claims: log each in `notes/sets/g_era_engine_backlog.md` (all of today's entries are at its end).

## Done today (all checked by the tools; G pieces not seen in game)
G test engine `gc1.c` (+ dispatch lines in engine_g_test/vgdd2_engine.c, one line in engine_g_test/dzbt11_e4.c) + vgsim mirrors:
- numbers 951 (face-up G zone, same name as this card), 952 (your cards this resolution retired), 953 (your bind zone count),
  954 (all face-up G zone cards); conditions 1082 (all retired this resolution), 1083 (action 947's per-turn sum); action 947
  (power + amount x your soul, summed per card per turn); filter 913 (NOT chosen in select N; use in a LATER step).
- Rescue (G-BT07): FightActPutDrop per-card hook 0x140333c91 -> event 944 (your card damage->drop, any cause), 945 (this card),
  950 (this card deck->drop); filter 914 (put into drop by a keyword-56 row this turn; keyed on card object + turn; no act flag:
  FightActHeal's PutDrop child has flags 0). Damage zone = ePosition 12 (8 = deck). Rescue damage = retail action 26 (zone
  target 0x20001 is fine, retail D-BT11/002).
- Success (G-TCB02): event 946 (your RG power crosses N: trigger filter 26 value or trigger grade; status-append before/after),
  action 949 amount 0 -> event 947 (becomes successful), amount 2 -> events 948 (this unit becomes charging) + 949 (your OTHER RG).
- zone low 0xE7 (0xE5 on YOUR side, no +1); action 918 now also in a CONT (status_of_effect + per-x hook; amount = stat |
  per << 8, amount2 per step, counting block = the effect's cond_* fields with cond_kind 0).
vgsim-only fixes (exe-checked): Resist / action 14 per unit (select_cands); event 45 fired (35 then 45 per player) + named;
zone 0x25 honours low 0xE; filter 33; action 330 (BC attacks a vanguard, INFERRED); CONT action 146; event 139 fired when an
ability places a unit on RC (gate INFERRED) + named; delayed rows 25/65 run on each held target (exe: ability_is_original reads
ability+0x18 = the status holder); G guardians only hear 311 while gunits.c gb_available holds (engine.gguard_available).
LIVE fix (user bug report "pick the heart"): Stride onto a vanguard in Legion: gunits.c mid hook 0x1400f51cf (mate becomes a heart
too), action 948 (chosen card = the G unit's heart; CPU via FighterThinkAI vtable 0x140763a88 keeps the rule pick: higher power,
tie leader), unstride return log hook 0x1400f5bb0, dl_active_mate ignores 0x8000 hearts. Hidden heart row added at BUILD time to
every Legion leader: `tools/mod_pipeline/g_grants.py` LEGION_HEART_ROW / legion_heart_row (called by donor_build.build_specs and
make_tester_addon.add_legion_heart_row): event 186, zone 0x360000 + FILTER 19 <= 3 (the exe ignores selector grade there),
choose one -> 948. Engines: live 10.6.200 (output/engines/engine_10_6_200, NOT in the loader), add-on vt49 (output/addon/engine_vt49).
INSTALLED (user OK): Tester Pack 1.8.15 on I:\Dear Days 2 Author ONLY = 1.8.14 + vt49 + heart row on 121 cards of vintage_bt15,
bt16, bt17, eb11, eb12, fc02, g_bt01, g_bt02, g_eb01 (G-BT03 deliberately excluded via VGDD2_ADDON_HEART_MODS). Real save
unchanged; backups output/addon/author_state_before_1_8_15 + engine_vt48_backup_1_8_14. Memory: tester-pack-1-8-15.md.
Output-only rebuild of 17 Legion mods (old row shape, grade field): output/legion_heart_948 (tools/mod_pipeline/rebuild_legion_heart.py)
- superseded by the filter-19 row; rebuild before any loader install.

## Open / next steps (in order)
1. E22 Sebreeze (G-FC03/049 #1, user APPROVED "yes it has my ok"): NOT built. Plan (go/no-go checked): a second kind-8 Stride row
   on 049 (cost CB2 & discard 1; step-0 conditions grade 3 VG / 0 face-up G / 1081; a header keyword marker). gunits.c (DD2_G_TEST):
   0x140166c10's fighter-wide "both vanguards grade 3+" test (cmp [vg+0x2c],3 at 0x140166d41 / 0x140166d4b) also passes when the
   opponent's VG is grade 2 and a marked card can activate (the function's per-card loop calls the row's own can-activate, r10);
   the Stride step's list (gunit_stride_list_hide / think 0x16) shows only marked cards then. Native after that. INEXACT timing
   (Stride step, not main-phase ACT). vgsim: `_stride_moves` + the marked row's cost. Tell c2-sets-a + send the checker a 049 check.
2. Builder B 12: opponent-side Time Leap with a grade offset (G-BT07/010 #1 -2, G-CB04/035 #0 -1; Super 904 amount -N amount2 1),
   tleap.c family run by the opponent. 13: search up to N cards with the same name as EACH of up to M chosen units (G-BT07/039 #0,
   G-TCB02/005 #0). 15: "placed on RC from deck DUE TO TIME LEAP" mark (G-CB04/006 #0, 011 #0, 012 #2, 023 #0; time_leap.py step n+1
   calls with action 4 from 0x50089 after 914). Lower: blazing event (kw-54 grant), any card bound (both), Doskin 069, Nadel 068 #1,
   Chronofang 010, Hyakko 104, item 8 "this ability put a card into the damage zone" (050).
3. Builder A: BT08/036 #0 per-retire power (retail 224 counts PutDrop type 4, retires are type 8: a small per-x piece);
   left text-only by answer: BT08 068 / 008 / 001 / 042 / 096 / 025 / 030 / 031 / 066 / 081 / 091 / 098 / 099 / 104, BT09 002 /
   004 / 009 / 020 / 024 / 028 / 029 / 065 / 080 / 104, CB03 C3-c/d/f/g/h/i, BT09 001 #2 (VMAX battles).
4. engine_g_test vs mainline: engine_g_test carries G-only dispatch lines (951-954, 947, 948-950 events, 1082-1083, 913, 914,
   918 CONT, 946/947/949, 0xE7) and dzbt11_e4.c's 918 per-x line that mainline lacks; mainline has 10.6.200 (gunits.c + 948 +
   dl_active_mate) which engine_g_test also has. On any resync KEEP both sides.
5. Waiting on the user: H: Tester Pack, live 10.6.200 into the loader + the 9 mods via build_mods --to-mods (needs the filter-19 row
   rebuild), PR upstream.
6. Unconfirmed / INFERRED to keep an eye on: action 330 semantics; event 139 gate; Resist = status 8 only blocks the opponent's
   selects; end-of-battle timing (exe close step 0x1400d0a20 resolves before the battle reset, vgsim matches).

## Files / tools touched today
engine_g_test: gc1.c, gunits.c, vgdd2_engine.c, dzbt11_e4.c. Mainline: mods/shared/native/donor_bt10_111/gunits.c, vgdd2_engine.c
(ENGINE_VERSION 10.6.200). tools/addon: make_addon_engine.py (ADDON_VERSION vt49, TESTER_VERSION 1.8.15, 2 hunks),
make_tester_addon.py (VGDD2_ADDON_MOD_OVERRIDE, add_legion_heart_row, VGDD2_ADDON_HEART_MODS), stage_legion_heart.py (new).
tools/mod_pipeline: g_grants.py (LEGION_HEART_ROW), donor_build.py (calls legion_heart_row), rebuild_legion_heart.py (new).
vgsim: interp.py, engine.py; tests test_c2_keywords_20261119, test_g_fc03_requests_20261119, test_stride_legion_20261119,
test_gguard_gate_20261119, test_g_bt07_rescue_20261119, test_g_tcb02_success_20261119, test_g_cont_per_zone_20261119,
test_event45_20261119, test_checker_gaps_20261119; edited test_interp (bracing ladder), test_g_magia_count_20261118 (0xE7).
Scripts: output/addon/build_1_8_15.ps1, install_i_1_8_15.ps1. Notes: notes/sets/g_era_engine_backlog.md (all entries), g_keywords_basics.md.
Terminal tabs: c1 (G test builds), c2 (Tester Pack 1.8.15 build / install). Nothing committed (user's rule).

## Update 2026-11-19 late (c2-engine-2, took over)
DONE (checked by the tools, nothing installed or committed):
- E22 Sebreeze: gunits.c (DD2_G_TEST) hooks 0x140166c10 (whole) + 0x140115710 (return addresses 0x1400dde43 state 4 /
  0x1401289b8 think list filter -> row n = 1) + the Stride list keeps only cards whose 2nd kind-8 row can activate. Marker = a
  second kind-8 row (no number). vgsim engine.sebreeze_board / _stride_moves ("stride", u, 1) / _do_stride; test
  test_sebreeze_e22_20261119. Builder A has the row shape (049 #1 = kind 8 after #0, cost CB2 & discard 1); checker checks 049.
- B12: zone lows 0xEE / 0xEF in gc1.c (dispatch line in vgdd2_engine.c next to 0xE5-0xE7). vgsim G_REF_LOWS. test_b12_opp_leap_20261119.
- B13: live 0xF7, vgsim chosen_name 0xF7 added. test_b13_each_name_20261119.
- Build helper: output/engines/engine_g_test/build_g_test.ps1 (sets + resets $env:CL, runs the self test; run_in_terminal cannot
  take variables, so run it with powershell -File). Terminal tab "c2-engine-2 build".
- Builder A answered: action 65 holds a delayed row on a non-self target (status holder) = yes.
NEXT (in order): [B15 DONE: filter 915] B15 "placed on RC from deck due to time leap" mark (G-CB04/006 #0, 011 #0, 012 #2, 023 #0; time_leap.py step
n+1 call from 0x50089 after 914) -> B8 "this ability put a card into the damage zone" (G-BT07/050) -> A BT08/036 per-retire
(retail 224 counts PutDrop type 4; retires are type 8) -> B lower items (blazing event, any card bound, Doskin 069, Nadel 068 #1,
Chronofang 010 #0 cost, Hyakko 104). engine_g_test vs mainline resync: also keep 0xEE/0xEF + the gunits.c E22 block.
Note: test_interp Coverage.test_every_implemented_code_has_a_test fails when only a SUBSET of tests is run (by design); full suite = checker.
