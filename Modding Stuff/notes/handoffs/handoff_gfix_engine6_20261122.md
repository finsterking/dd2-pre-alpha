# gfix-engine-6 (2026-11-22, from ~10:30): open items from gfix-engine-5 / checker-4 / sets-a

Coordinator: local_7a87c196-a1eb-4a7b-80b3-e7c33658e07e. Locks: heavy.lock / light.lock in
side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\ (merge-224 recreated that folder after the reset).
My scratchpad: H:\claude\claude\f8bf8e44a78c3aa1\cc4329b1-c5d8-4abd-82e4-6f2e78636cda\scratchpad (vg.sh, zs.bat, suite6.ps1, build_queue.ps1).

## 1. Recipe 287 (73 KeyErrors): DONE
- G-TD01..03 were renumbered 287/286/285 -> 225/226/227 on 2026-11-20 (sets/g_td01_td03/_data/add_shop.py).
- 20 test files now use `ti.game((cdb.VINTAGE, 225, 225))`.
- carddb.AUTHOR_RECIPES maps 225/226/227 -> 166/167/168 (his ids, same as the old 287-285 entries; not re-checked in his pool).
- Shop: shop_buy rows 39-41 = deck index 139-141 -> recipes 225-227 in mods/shared AND the loader cache. Both recipe tables hold 225-227. Not a game bug.

## 2. Codes 963 / 964 without a test: DONE
`@ti.covers(("action", 963), ("action", 964))` on test_gfix_engine4_20261121.HeartPlace963.test_place_and_drop.

## 3. test_eb10 Darling: DONE, both copies right
- The loader runtime (modloader/cache/runtime) was rebuilt at 08:35 today, so the plain pool now holds EB10 0.1.3.
- test_eb10 passes in the plain pool and with VGSIM_EXTRA_MODS=vintage_eb10 (overlay rebuilt).
- EB10/027B has the same rows in both copies.
- Suite 10:35 (suite_20261122_1035.log): 867 run, OK, 13 skipped.

## 4. Balih action 965: BUILT (source + vgsim + set); engine DLL NOT built
- Exe facts:
  - Action 41 = effect_put_deck flags (0, 0, 0, 1): bottom, no reveal. Case 40 = top + reveal, 42 = bottom + reveal.
  - FightActReturnDeck update 0x1400f3640:
    - case 0 only drops cards that fail opp_move_allowed (0x140114c70);
    - case 1 (0x1400f3050) unlinks each moved card's own links (+0x3C / +0x48);
    - state 2 = FightActRemoveCard, state 5 = AppendCard.
  - It never checks the zone or whether the card is the vanguard. The heart is unlinked first (as 964 does), so the G unit and the placed card stay linked.
- gunits.c (`DD2_G_TEST && DD2_GFIX`, Artiom block):
  - gu_art_named (card_name_of + wcscmp, like lb_same_name);
  - gu_art_hearts(old, want): want 0 = all (964);
  - gu_art_out is shared by gu_art_drop (964 -> action 20) and the new gu_art_bottom (965 -> action 41, want = eff +0x6C; amount 0 = nothing);
  - self test: 3 new checks for 965.
- vgdd2_engine.c (engine_g_test): forward declaration + `if (action == 965)` dispatch after 964.
- addon_gpieces.py: the same 2 lines added to the existing piece, renamed "gfix-engine-5 heart place 963 / 964 (gunits.c, vt62) + 965 (next vt after vt63)".
- cl /Zs: OK in all 3 configs (GFIX, GTEST-NOGFIX, MAINLINE).
- **vt63 (merge-224's 1.8.18-T engine) was built BEFORE this edit.** 965 is for the NEXT Tristen vt build. At that build:
  - add "965" to test_engine_parity_20261121 (GFIX_NEXT / TRISTEN_PIECES);
  - read the self-test lines.
- vgsim:
  - interp `a in (964, 965)`: 965 keeps only the hearts whose printed name == db[amount].name and moves them to deck_bottom (RES_TO_DECK); label 965 added.
  - tests/test_gfix_engine6_20261122.HeartBottom965 (3 tests: named heart -> bottom then Unstride, other name stays a heart, amount 0).
- Set: sets/g_bt04_soul_strike_against_the_supreme/_data/hand_encodings.py (end of file):
  - #1 keeps the importer's 363 amount 2, with its clear dropped;
  - HIDDEN row 2 from super:6015#2: CB1, deck search up to 1 (filter 1 = name of card 300, Chronojet Dragon), 963 + shuffle; step 1 = 965 amount 20775 (this card).
    - The engine matches that id first and other printings by printed name.
    - 304 was dropped: a retail-vs-mod name string compare could miss on a JP / EN or spacing difference that vgsim cannot see.
  - Built: output/test_mods/vintage_g_bt04 0.1.2 (0.1.1 had amount 304); run_set build, all steps ok. vgsim_shapes has one new UNSEEN: action 363 target 0x1b0000 on #1 (the grant).
  - Scenario `--only G-BT04/035`: 2 resolved, 0 missing.
  - End-to-end probe (scratchpad balih_e2e.py, G overlay + VGSIM_G_TEST=1): the granted row 2 is offered on the G unit; CB1 paid; Chronojet becomes the heart; Balih goes to deck[0] (the bottom); Chronojet is the vanguard after _stride_end.
    - Side note: the ACT move appears twice in legal_moves (same tuple). Not looked into.
- shortcut: every matching heart goes, with no prompt ("choose one" in the text; after a Stride there is one Balih heart). If a heart that does not match stays, Unstride brings back both.

## 5a. Kaiser mate-ACT blocker: NOT pinned (engine-5's leads were wrong)
- main_phase_requests 0x14012e950 has a switch at 0x14012e9a8, cases 0-6:
  - case 0 (inline), case 2 = 0x14012f3d0, case 3 = 0x14012f680 and case 6 = 0x14012ff50 all query zone 5 = the hand (data/exe_query_zones.json; case 3 also drop + soul). engine-5's 0x14012f3d0 / 0x14012ff50 are hand lists, not the field ACT list.
  - case 1 = 0x14012f160: query zone 1, then per card the gate sub_140169a40, then the ACT collector sub_1401686a0 (marks +0x62b2).
- The gate's first test is circle_kind_is(fighter, card +0x20, 2), and circle_kind_is is an EQUALITY test (`cmp r10w, si; sete`; kind 1 = VC, 2 = RC). The fail path 0x140169c5d returns 0.
  - So case 1 is the REAR-GUARD ACT list. Vanguard ACTs come in another way.
  - Unchecked: the "zone 1" / "zone 5" labels rest on exe_query_zones.json, whose key 1 says "GC".
- NEXT to read: how VC ACTs reach the collector.
  - sub_1400e88a0 (called from sub_1400e8f20) calls the gate, the collector AND vanguard_of.
  - sub_14012bac0 (called from sub_1401277e0 = the per-card ACT row walker that cases 2 / 6 use) calls the collector.
  - sub_1401473e0 (from sub_140146ff0) calls the collector.
  - Then work out whether that path walks only vanguard_of (the mate never reached) or refuses an attached card (flag 0x2000).
  - No fix is suggested until that is read.

## 5b. Cropmaker 174 / zone 0x3F probe: PINNED, vgsim fixed
- Path: target_collect 0x1400b2790, case 63 (0x1400b371e) -> sub_1400bfa90(mode 2, slot 0) -> sub_1400b26c0, which reads the 174 store (ctx +0xD80 +0x1808 = game+0x6B0+0x2588) through store_card_mode_check 0x140150d30.
- Mode 2 = "not moved": record +0xC == the live card's +0x60 version. So **0x3F drops a remembered card that moved after 174**. Cases 64 / 65 = slots 1 / 2, mode 2.
- For BT06 0.1.12 Cropmaker (retire THEN 174, step 1 reads 0x3F): the drop copies are stored after the retire, so they pass. The order works as long as nothing moves them between the two steps.
- vgsim did NOT test the version:
  - interp action 174 now keeps `remembered_ver`;
  - `_zone_cards` hi 0x3F drops a card whose version changed;
  - test Remembered3F.
  - The unlock_noted path (10.6.94) is unchanged: no stored version, so it always passes.
  - interp line ~457 (mod engine zone lows 0xF2 / 0xF3: the column of remembered[0]) is our engine's own read and was left as is. The `slots` readers (places 20-29) are not changed; exe cases 64 / 65 (slots 1 / 2, mode 2) are not mirrored separately.
  - Re-check after the change: scenario BT15/031 resolved (retire, call, lock); G-BT06/097 Cropmaker (BT06 0.1.12, G overlay) resolved (retire, call, +3000), 0 missing.
  - BT06 0.1.12's checker verdict was made on the old vgsim: re-run its fights.

## Not done
- Full suite after the 965 + 0x3F edits: suite_20261122_1056.log, 871 run, OK, 13 skipped.
- No fights or text gate run on G-BT04 0.1.1: checker job.
- Artiom open checks (a)(b)(c) from engine-5: not touched.

## Second round (coordinator, 11:00-12:00)
- Lock path for everyone: side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\heavy.lock / light.lock.
- (a) G-FC01/005 Turbo heart scaling: DONE, vintage_g_fc01 0.1.10 in test_mods. Details: notes/sets/g_fc01_turbo_hearts_20261122.md.
- (b1) vgsim engine._attach_rule models the exe's attached-card rule check (sub_1400d5290) against unattach_hook keeping a heart Legion mate.
  - engine.LEGION_HEART_CHECK_SKIP = gunits.c gu_lg_check_cb (in vt61b / vt63 / engine_g_test).
  - With the flag False, vgsim raises "FREEZE: ...", which hunts report as a crash.
  - Tests: LegionRuleCheck.
- (b2) describe concept "per heart card": the text "for each of your heart cards" needs a kind 7 condition on zone high 0x36 in the row. Tests: PerHeartConcept.
- Suite 11:23: 877 run, OK, 13 skipped.
- (c) Checker runs (run_set --only vgsim --no-legion, 300 fights/deck):
  - G-BT04 0.1.2: 6300 fights, 0 crashes, coverage 205/205, negatives 0 failed, text gate 0.
    - "New" scenario finding: G-BT04/002 #1 and SR06 #1, resolved but missing=['stand'].
    - It is not new behaviour: the last runs (11-13) errored on the same row ("716 cards in no zone"); now it resolves.
    - Row = Super 5982#1: step 0 action 207 (into the G zone) -> step 1 select VC, stand. None of my edits touch it.
    - Likely scenario set-up (the vanguard is already standing). Open for the checker.
  - G-BT06 0.1.12 (re-run on the new vgsim): 7800 fights, 0 crashes, 285/285, negatives 0 failed, 0 new findings, text gate 0.

## Item 6: gc1.c 958 / 959 soul-hook crash
- The facts did not pin the faulting instruction statically. The raw crash log rotated away: both vgdd2_engine*.log on I:\Dear Days 2 Author are from after the switch-off.
- Ruled out:
  - the mid-hook stub's register save / restore (Regs layout and rsp balance checked);
  - the compiled callback in vt62: gc1_soul_act keeps rec in rbx, i in rdi, n in rsi, so it doesn't match the crash registers; gc1_resolving_keyword clobbers only rax / rcx;
  - an overlapping hook on put_soul_events;
  - guard_filter (it catches every code, C++ too, so an exception under fire_event would have logged a FAULT).
- Fix, independent of the exact cause: no game code runs from a stub any more.
  - The 0x140335682 mid hook is removed.
  - FightActPutSoul vf38 (put_soul_update 0x140336410, vtable 0x1406e8818 slot 38 = 0x1406e8948) is wrapped (gc1_put_soul_upd).
  - After an update that ran state 5 (put_soul_events' only caller, 0x14033679c; state = +0x11C ? +0x114 : +0x110), gc1_soul_act fires 958 / 959 under GUARDED from a normal C frame.
  - Order change: 958 / 959 now fire after the game's own soul events of that act. vgsim fires them per card on the move; the trigger order goes through the standby queue (the player's choice).
- Still behind `GC1_SOUL_EVENTS_ON`, which is OFF by default.
  - To turn it on for a vt build: `#define GC1_SOUL_EVENTS_ON` (or /DGC1_SOUL_EVENTS_ON).
  - cl /Zs OK in 4 configs (GFIX, GFIX + SOUL_ON, GTEST-NOGFIX, MAINLINE). 3 new self-test CHECKs ("958 wrapper: ...").
- If it ever crashes again with this, the fault is now inside GUARDED / exe frames and will log a FAULT line with exe return addresses.
- Risk note: every mid hook whose callback calls deep game code (fire_event etc.) runs that code from a stub without unwind info. Other gc1 mid hooks (put damage 954, Rescue 944 / 945, ...) do this and have not crashed, but they carry the same risk.

## Final (gfix-engine-6, 2026-11-22 ~12:15): STOPPED on the coordinator's order
- Coordinator decision: GC1_SOUL_EVENTS_ON stays OFF for this vt63 / 1.8.18-T install (the user approved installing what was tested; no untested hook goes in). The vf38 wrapper waits for a separate test build.
- The G-BT04 002 #1 / SR06 #1 'stand' scenario line stays open for the checker.
- vgsim mirror of tools/addon/patch_legion_heart_pick_auto_20261122.py (gunits.c gu_heart_row_off):
  - engine.LEGION_HEART_AUTO_OFF = True: in _trigger_check, an AUTO of a heart that is the Legion pair's leader or mate (Player.legion_hearted) does not trigger, so the hidden heart-pick row (186 -> 948) never asks and the rule pick stands.
  - Tests: LegionHeartAutoOff (stopgap on = refused for both hearts + heart = rule pick; off = not refused for that reason).
  - The older HeartPick948 tests still pass: they call action 948 directly.
- Final suite suite_20261122_1153.log: 879 run, 2 FAIL, both explained.
  - test_heart_rows_20261120 expected the 948 row to fire: renamed test_legion_heart_row_948_off. It now checks no fire with the stopgap and a fire without it. That module + test_gfix_engine6 are 18/18 OK.
  - test_engine_parity_20261121.test_gfix_next_in_g_test: someone added 965 to the expected G test pieces. The last engine_g_test self-test log predates the 965 source. It clears when engine_g_test is rebuilt (merge-224's vt63 chain); no code fix.
- Open for a next session: Kaiser mate-ACT (leads in 5a), the vf38 soul wrapper test build, the BT04 'stand' line, and Artiom checks (a)(b)(c) from engine-5.
