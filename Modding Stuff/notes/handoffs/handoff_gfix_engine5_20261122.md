# Handoff: gfix-engine-5 (2026-11-22, from ~03:00)

Replaces gfix-engine-4 (handoff_gfix_engine4_20261121.md). Coordinator local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1.
- checker-4 = local_07e7eefc-39f0-4ce1-b89e-b7fa6d3a71d7, adoption = local_b21e06a9-9290-4fc4-8564-a5bb66609706
- sets-a = local_eecc1075-ac3f-473c-97fb-ba73082c8c92, sets-b-2 = local_dc632292-f0d9-4403-8e75-b26497c04cf5
- vgre wrapper (light lane): scratchpad vg.sh = a copy of engine-4's, at H:\claude\claude\f8bf8e44a78c3aa1\4b2d29a7-31e3-45ae-af0c-c0cf59f1be31\scratchpad\vg.sh

## Job 1 DONE (03:50)
Full: side-session-notes/.../gfix_engine5_move_flags_20261122.md. Board 03:25. Told: coordinator, checker-4, sets-a, sets-b-2.
- vgsim edits:
  - interp._purge_moved_chosen keeps purged0, and _ref_cards("chosen") reads the unpurged list 0 (0x89 store mode 0).
  - engine.Game.shuffle bumps the version of every deck card.
  - tests/test_gfix_engine4_20261121 class MoveFlagBit0: 8/8 OK. That run was BEFORE the shuffle edit; the full suite is not run.
- BT05 Time Leap x4: resolved with the purge on (nopurge.py, terminal c1).

## Job 2 Artiom: SOURCE DONE 05:10, not built (heavy.lock held by the donor install)
- gunits.c, new block under `#if DD2_G_TEST && DD2_GFIX` before install_gunits:
  - actions 963 (gu_art_place) / 964 (gu_art_drop), gu_art_pass, gu_art_drop_grants, install_gu_art, self_test_gu_art (7 checks).
  - The install and self-test calls are added.
- vgdd2_engine.c (engine_g_test):
  - forward decls + GU_ART_PASS / GU_ART_GRANTS macros before eff_hook;
  - 963 / 964 dispatch before the 960 line;
  - GU_ART_PASS in is_rearguard_hook;
  - GU_ART_GRANTS in append_act_hook.
- tools/addon/addon_gpieces.py: new PIECE "gfix-engine-5 heart place 963 / 964" with the same 4 hunks. Anchors checked in the vt61 src.
- cl /Zs compiles OK in all 3 configs (scratchpad zs.bat, terminal c1).
- vgsim: interp actions 963 / 964 + labels; test HeartPlace963 (2 tests). test_gfix_engine4 10/10 OK.
- Exe facts:
  - Unstride 0x1400f5bb0 walks the G unit's links (+0x3C / +0x48) via 0x140116ea0 -> 0x140135420 (heart flag test 0x1401185d0). It has no stored old-vanguard pointer.
  - effect_put_drop sends a non-rear-guard to FightActPutDrop (is_rearguard at 0x1402fd8da).
- ROW for sets-a (Artiom #2 / Balih): ACT VC 1/turn, cost SB1 (Blue Wave card).
  - Step 0: look at 7, select up to 1 grade 3 "Blue Wave" -> action 963.
  - Then the shuffle.
  - Last step: action 964 (target ignored).
- Vanguard-ness: 963 needs your VC to be a G unit (live VC card); vgsim checks T_G.

## Job 2 Artiom (notes from before the build)
- Plan (advisor-checked):
  - a new action runs the native attach 263 in its own "heart mode" (separate state from g_dl_*, so no 483 / 908 / dl_mate_placed).
  - Drop BOTH the 141 and 142 appends.
  - On attach done: clear 0x2000, set 0x8000, face up, stand, card_link to the G unit, set the heart pointer (0x140119680) to the new card FIRST.
  - Then unlink the old hearts and clear their 0x8000 (as Unstride 0x1400f5bb0 does).
  - The row's next step uses native action 20 on an engine-filled list (the old hearts) -> drop.
- FIRST read FightActUnstride 0x1400f5bb0: does the end-of-turn vanguard come from the link list / heart pointer, or from a stored old-vanguard pointer? A stored pointer = rewrite it too, or pin it as the blocker.
- Check the author's 2.2.3 action numbers before taking a new one.

## Jobs 3-5 (05:45)
- Honoly + Kaiser: findings and recipes in side-session-notes/.../gfix_engine5_pieces_20261122.md. Both recipes sent to sets-a.
  - Honoly CB1 is NOT built. Path: request rewrite + swap FightActDiscard (0x1400c3800) to FightActCounterBlast.
  - Kaiser blocker NOT pinned. The next functions to read are 0x14012f3d0 / 0x14012ff50.
- vt62:
  - make_addon_engine ADDON_VERSION = vt62 (Tristen). Scripts: output/addon/build_engine_vt62.ps1, engine_g_test/build_g_test_locked5.ps1.
  - Chain output/addon/build_vt62_chain.ps1 is RUNNING in terminal tab c2 "gfix-engine-5 vt62 build". It waits until heavy.lock is gone (donor install), then builds both.
  - When done: read the self-test lines + sha1, then send the path + sha1 to coordinator / checker-4 / adoption. Also tell sets-a and sets-b-2.
  - Testers' vt58: needs NONE of this (963 / 964 are Tristen-only, DD2_GFIX; the vgsim edits are vgsim only).
## 06:15 vt62 BUILT
- output/addon/engine_vt62/dinput8.dll, sha1 EF6D2E7F38633E70E07E70E7BCCC8E146C4A504A, self test 0 failed. engine_g_test 06:03, 0 failed.
- Sent to: coordinator, checker-4, sets-a; board 06:10. The adoption session local_b21e06a9 no longer exists: not delivered, the coordinator has it.
- Shuffle bump CONFIRMED: FightActShuffle (update 0x14033c720) -> 0x1401370d0 (edx 0) -> card reset at 0x1401372b5.
- OPEN, before calling Artiom EXACT:
  - (a) 963's G-unit gate differs: the exe only needs a live vanguard, vgsim needs T_G. Check whether Balih's granted ACT can run under a non-G vanguard. If yes, add a gate in gunits.c and rebuild.
  - (b) Legion pair as the old hearts: does the leader's PutDrop trigger D-Legion's "leader leaves VC -> mate to soul" path (v9.5) before the mate is dropped? Add a vgsim Legion-pair test.
  - (c) Kaiser amount 1 = "no cost" is inferred from the cost-code shape. Check retail Phyllis D-LBT03/022's printed text.
- NOT RUN: the full vgsim suite after the shuffle bump + the chosen-ref + 963 / 964 edits -> checker-4.

## 06:40 follow-ups (coordinator / sets-a)
- vgsim carddb.py: cache_sources() + load_db staleness over the loader runtime, installed mods' cards.json and the overlay mods. tests/test_carddb_stale_20261122 3/3 OK.
- Darling copies:
  - The plain pool = the loader RUNTIME = installed EB10 0.1.2 (cross-step).
  - The overlay VGSIM_EXTRA_MODS=vintage_eb10 = the built mods/vintage_eb10 0.1.3 (one step).
  - Both verdicts are right for their own copy.
- Cropmaker call order:
  - Action 4 needs a same-select circle list (effect_call_act 0x1402fa78c-0x1402fa795).
  - Candidate: step 0 retire THEN 174 (own store game+0x6B0+0x2588, case 174 at 0x1402f59f3); step 1 zone 0x3F + 0x5001F call place 1.
  - OPEN: does the zone 0x3F read test versions? checker-4 to probe it.

## 06:50 sets-a wired: G-BT09 0.1.11 (Artiom 963 / shuffle / 964, EXACT), G-BT02 0.1.2 (Kaiser 184 amount 1 on the mate, ROUGH)
- NEXT PIECE (vt63) for the next engine session: action 965 for Balih G-BT04/035's granted ACT ("if placed, a Balih heart -> deck BOTTOM").
  - Same as gu_art_drop, but it filters the other hearts by the name of card id = effect amount, and sends them through the game's deck-bottom put (effect_put_deck 0x1402ffb40: check which action number puts to the bottom) instead of 20.
  - shortcut: no prompt, every matching heart goes.
  - Mirror it in vgsim (interp 965) + a test. Sets-a will wire it: whole-deck "Chronojet Dragon" search -> 963, shuffle, 965 (amount = Balih's id).
- Also open: Honoly CB1 piece, Kaiser mate-ACT blocker, Artiom open checks (a)(b)(c) above, the Cropmaker 174 / 0x3F probe (checker-4).

## 07:20 RED: handing off. State for gfix-engine-6
- carddb.load_db now WARNS (stderr) when the loader runtime ability_rows.bin is older than any mods/*/compiled/ability_rows.bin. The base pool is the runtime, so EB10 0.1.3 isn't in the plain pool until the loader is re-run.
- checker-4's suite suite_20261122_0606.log on the rebuilt cache: 868 run, 73 ERRORS + 2 FAIL.
  - 73 x KeyError 287: recipe 287 (G-TD01..03 trial deck) is gone from both recipe tables, and ~31 tests use ti.game((VINTAGE, 287, 287)) (incl. test_gfix_engine4 x8). Point them at a recipe that exists, or give vgsim its own copy of the 287 list. Also check the loader's shop decks 142-144.
  - FAIL test_eb10 Darling: checker-4 says mods/vintage_eb10 0.1.3 itself is still cross-step on the fresh cache. My overlay cache (11-21 21:25) showed ONE step: re-check with a rebuilt overlay (build-db) before trusting either.
  - FAIL "codes without a test: 963, 964": find the coverage test's registry of tested action codes and add 963 / 964 (the HeartPlace963 tests exist in test_gfix_engine4_20261121).
- Kaiser mate-ACT blocker: still unpinned. Next to read: 0x14012f3d0 / 0x14012ff50 (main_phase_requests cases). Honoly accepted as ROUGH by the coordinator (0x1400c3800).
- vt62 built + sent (adoption is now local_510ba753-fd49-47b2-8c54-ca259cfc2624, the coordinator gave it vt62).
- 07:30 carddb: VGSIM_PREFER_TEST_MODS=<m> (with VGSIM_EXTRA_MODS=<m>) loads output/test_mods/<m> over an installed mods/<m>; the cache key gets "_T_<m>". For checker-4's FC02 0.3.26 check. No unit test yet.
