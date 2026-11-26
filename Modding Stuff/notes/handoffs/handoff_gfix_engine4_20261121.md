# Handoff: gfix-engine-4 (2026-11-21, from ~21:10)

Replaces gfix-engine-3 (handoff_gfix_engine3_20261121.md, section "21:00 state"). Coordinator local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1.
Board + locks: side-session-notes/local_fc3a5f4e-.../gfix_board.md. vgre wrapper (light lane, takes light.lock): scratchpad vg.sh.

## Settled (source edited, NOT built yet)
- **Dogetts G-BT05/044 #0 -> EXACT (vt61 piece change).** cost_setup 0x1400b0aa0 ends with cost_pay_kinds 0x1402ddfb0 which appends
  (entry index, pay kind) qwords at out+0x2B8 (count out+0x2B4, max 10). Cost type 11 -> pay kind 0xC, type 10 -> 0xB. Pay builders
  (table 0x14080b540) 0xB = 0x14031fd00, 0xC = 0x140320000: identical FightActReturnDeck code except `bts r15d, 0xb` (flag 0x800 = top) at
  0x14031fe1d. gc1_dogetts_cost_setup(entry, out, index) now also rewrites this entry's pair 0xC -> 0xB -> the four cards go on TOP,
  in chosen order. Edited: engine_g_test/gc1.c (+ 2 new self-test lines), vgdd2_engine.c macro GC1_DOGETTS_COST(e, o, i),
  tools/addon/addon_gpieces.py hunk. vgsim: interp._dogetts_out + pay_entry deck_top when n == 4 and a Dogetts is out.
- **Sunshine Clear G-CB03/026 #0 -> EXACT recipe, no engine change.** build_card_query 0x1400b9740 loops [sel+4] filter pairs from sel+8
  with no cap -> pair 4 = the row's grade / grade_compare slot (sel+0x20 type word + join word, sel+0x24 value). query_criteria_chain
  0x14011ca90 = strict left fold: acc = c0; acc = (join of PREVIOUS criterion == 2) ? acc | ci : acc & ci. Zone low 1 = default case of
  zone_low_qualifiers (no criterion). Filter 18 = grade >= (query_filter_pair case 17 -> 0x14011aeb0 cmp 1).
  Recipe: filters 4; (0x20002,135) (0x20002,479) (2,480) then grade = 18, grade_compare = 1. vgsim: _pairs reads 4 pairs, _grade_ok
  skips when filters >= 4. With filters <= 3 the exe does NOT read the grade field on low 1 (vgsim _grade_ok still enforces it on any
  plain zone = vgsim too lenient, checker sweep wanted).

- **Fenrir G-BT08/001 #1 -> EXACT (vt61 piece).** gc1.c install_gc1_fenrir: detour table_ability_can_trigger 0x1400b0270 (18 bytes).
- vgsim tests: tests/test_gfix_engine4_20261121.py (Dogetts top/bottom, 4th pair, Fenrir veto) 4 OK; + round2 / gfix / codes_m3 = 81 OK.
  Full suite NOT run (checker asked).

## 23:05 BUILT
- engine_g_test (build_g_test_locked4.ps1) 22:58: self test 0 failed, hook "table_ability_can_trigger (Fenrir revelation veto) installed".
- add-on vt61: output/addon/engine_vt61/dinput8.dll sha1 1661A12FA35EEE6D032E3E8BABC9635D11FCB668, selftest_vt61.log 0 failed.
  make_addon_engine ADDON_VERSION Tristen vt61; script output/addon/build_engine_vt61.ps1. Testers' vt58 unchanged.

## Not exact (board post 23:05 has the addresses)
- Honoly #0: native pay-to-attack status 0xB7 (action 336) = unit_can_attack 0x140117b40 -> attack_discard_request 0x140130ef0, asked
  per unit BEFORE the target, discard only. Next piece candidate: CB1 rewrite (INEXACT on target).
- Raindear x2: PARK (close_step_events fires with the attacker's record; only FightActRide puts an RC unit on VC). ROUGH recipe offered.
- Kaiser x2: PARK, mate ACT never offered; cost half native (statuses 0x5B / 0xCE). Blocker address NOT pinned (ACT collector not found:
  main_phase_requests 0x14012e950 subs 0x14012f160 (query zone 1 incl. attached) / f3d0 / f680 / fd70 / ff50 surveyed).
- Artiom #2: path = action 441 attach + gunits heart conversion (0x1400f51cf mid hook recipe), without dl_mate_placed fires. Next session.

## 23:50 vgsim chosen-list fix (coordinator / donor-2.2.3b 21:45 gap) - DONE
- Exe: ability_select_state 0x14031a780 before EVERY select: chooser, chosen_lists_purge_moved 0x14014cd80 (call 0x14031a8ac), then the query.
- vgsim interp: chosen_name reads the live f.sel[0]; _purge_moved_chosen before each select; f.ctx["sel_ver"] = version per chosen card.
- Tests: test_gfix_engine4_20261121 6/6 (ChosenListsLive on D-LBT01/045 + purge). test_interp etc. 233/234 (Coverage fails only on a subset run).
- Sweep: output/gfix_checker/sweep_0x1f_engine4_utf8.txt (60 cross-step rows, 8 at risk; board 23:50). Script sweep_0x1f_engine4.ps1.
- LEFT: other sel_frozen readers in interp (filter 913 ~l.297, l.239/304, l.3322 action 236-style, l.3337 time leap) still use the frozen
  list; by the same exe rule they should be live. Change + rerun the suite carefully (FC02/017 Good End Dragger uses 913 in one step).

## BRIEF for gfix-engine-5 (this chat is at RED). Order = coordinator 23:5x. Fold all into vt62 (= vt61 + new pieces).
1. Artiom G-BT09/020 #2 (+ G-BT04/035 Balih granted ACT): new action: chosen deck card -> attached under the VC like action 441 (D-Legion
   attach) but WITHOUT dl_mate_placed's 483 / 908 fires / D-Legion mark, then heart conversion as gunits.c's Stride mid hook 0x1400f51cf
   (face up, stand, FC flag 0x8000, card_link to the G unit, heart pointer card+0xE4 via setter 0x140119680), then "if one or more placed,
   put all OTHER hearts into the drop" (unlink, clear 0x8000 as FightActUnstride 0x1400f5bb0 does, PutDrop). vgsim mirror (Game.stride
   hearts list) + self test + vgsim test. "Needs an in-game test" is NOT a park reason (coordinator).
2. Honoly G-BT09/104 #0 CB1: native pay-to-attack = status 0xB7 (action 336, Sagitta): unit_can_attack 0x140117b40 status_list_has 0xB7 ->
   attack_discard_request 0x140130ef0 builds a cost request (pay pair kind 3 discard at req+0x2B8, count req+8 = status_sum 0xB7, query zone 5
   hand) -> also called from attack_think_step 0x140144a5d. Piece: a marker amount (or a new status) -> rewrite that request to pay kind 1
   (CounterBlast) with the face-up damage cards as candidates; give it from Honoly's CONT to all RGs while 1092 >= 4. Target blocker to
   write down: the gate is per UNIT in unit_can_attack (before any target is chosen), so an RC attack would pay too -> keep INEXACT label.
3. Kaiser Crimson G-BT02/012 + S10 #1: pin WHERE the mate's ACT is left out of the main-phase ACT list (main_phase_requests 0x14012e950;
   subs 0x14012f160 uses query zone 1 = units incl. attached, then 0x140169a40 circle_kind_is(pos, 2); f3d0 / f680 / fd70 / ff50 not read;
   request builder 0x1401277e0 has 49 kinds). Meanwhile sets-a: ROUGH cost half with native statuses 0x5B / 0xCE ("original ACT cost
   becomes", cost_request_build, ability_is_original 0x140118e30) on the vanguard so it is not text only.
4. Raindear: park facts with addresses are on the board 23:05 (close_step_events 0x1400d01d5 / 0x1400d022d / 0x1400d0271 fire 10 / 66 / 67
   with the attacker's record; only FightActRide 132 0x1402f5f2c / 167 0x1402f58a7 puts an RC unit on VC; FightActMove 75 0x1402f55f4 RC only).
5. Build vt62: copy output/addon/build_engine_vt61.ps1 -> vt62, bump make_addon_engine ADDON_VERSION (Tristen), engine_g_test via
   build_g_test_locked4.ps1 pattern; send path + sha1 to coordinator, checker-3 (local_add328c3...), adoption (local_b21e06a9...).

## 00:05 (2026-11-22) after checker-3's suite 23:53 (864 run, 1 FAIL) - for gfix-engine-5, FIRST
- FAIL test_eb10 Darling (EB10/027B #1, installed set): step 1 picks a Duo RG + returns it to hand, step 2 0x3001F "all with the same name"
  -> now empty (purge), only the chosen unit returns. If the purge reading holds, vgsim = game: update the test expectation and get the EB10
  row (the author's set now?) rebuilt in the same-step shape (name source select 0, 0x1F search select 1 of ONE step). Confirm first:
- OPEN exe question: the version (+0x60) bumps only in zone_change_status_reset 0x140168ad0, called by move_apply_flags when the move act's
  flags +0x198 bit 0 is set (callers 0x1400d79b3 / 0x1400d7aa3 in sub_1400d78d0). Read which acts set bit 0: ReturnHand (28, Darling / FC01/021),
  FightActMoveGuardian (176, vtable 0x140805208; TCB02/010 + S07 RC->GC), call / PutSoul. vgsim bumps version on every zone change
  (engine.py Inst reset ~l.415) and NOT on the 176 move -> align vgsim to the flag bit, then re-run checker-3's xstep probe
  (side-session-notes/gfix_checker3_xstep_probe_20261122.md: EMPTY in game FC01/021#1, BT06/097#0, PR/0159#1).
- Non-G vintage sets need the same 0x1F sweep: scratchpad sweep1f.py filters codes to G-/PR; drop that filter (script copy:
  output/gfix_checker/sweep_0x1f_engine4.ps1 runs it).
- 01:05 checker-3: the purge also breaks Time Leap in vgsim. G-BT05/010#0, 093#0, S08#0, 041#1 (the given row): step 0 binds (49), then
  step 1's 0x89 grade+1 call finds nothing. With the purge off (output/gfix_checker/scripts/nopurge.py) all 4 resolve. Read act 49's
  +0x198 bit 0 together with 28 / 176. Also check whether vgsim's Time Leap mirror reads f.sel[0] live, while tleap.c's action 914
  (tleap_remember) copies select 0 when the action runs and so is never purged. If so, that is a vgsim-only bug: make the mirror read its
  own remembered copy. Add a Time Leap test to test_gfix_engine4_20261121.
