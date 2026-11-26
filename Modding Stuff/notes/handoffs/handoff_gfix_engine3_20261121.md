# Handoff: gfix-engine-3 (2026-11-21, from ~15:45)

Replaces gfix-engine-2 (its handoff: handoff_gfix_engine2_round2_20261121.md = rules, numbers, open list; read it first).
Coordinator = local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1. Board + locks: side-session-notes/local_fc3a5f4e-.../gfix_board.md.

## Done
- **vt59** (Tristen's 1.8.17-T add-on engine) BUILT 16:22, output/addon/engine_vt59/dinput8.dll sha1 8F484ADD165A, selftest_vt59.log 0 failed.
  Script output/addon/build_engine_vt59.ps1 [nogfix] (nogfix -> engine_vt59_nogfix, VGDD2_ADDON_GFIX=0).
  - tools/addon/addon_gpieces.py: CONDS tristen += 1085-1092; numbers 950-957; piece "gfix round 2 zone lows" (0x1A4 after zonehigh_orig like 0xE4,
    0x1A0-0x1A3 after the 0xED line); 962 joined 958/959 in gc1_soul_dispatch; Dogetts piece (prototype + GC1_DOGETTS_COST macro before
    costsetup_orig, call after the dzbt12_e4 line); GFIX switch: Tristen profile prepends `#define DD2_GFIX 1` unless VGDD2_ADDON_GFIX=0.
  - tools/addon/make_addon_engine.py: ADDON_VERSION Tristen vt59 (testers stay vt58); SHOP_ROWS += (97, "VINTAGE-PR04", 300, 11).
  - Backups of both scripts before my edits: scratchpad (H:\claude\...\scratchpad\*.bak), not durable.
  - DD2_GFIX: before vt59 NO add-on build defined it -> every gfix hook/fire (954/955/958-962, 176/25/damage counts, Gear Groovy, Dogetts) was compiled
    OUT of vt56/vt57. Asked the coordinator to confirm ON (my recommendation) - answer pending at 17:00.
  - No hook clashes: only gc1.c hooks 0x140113220 / 0x140335682 / 0x14033332c in vt59 src.
  - Testers' vt58: no change (CB01/BT04 have no round-2 rows; gc1.c pinned to vt55).
- **action 119 answer** (board 16:55): status 59 is read only at query_can_be_called_site 0x14011cf65 on the CALLED card's list (r14+0x68), for both
  q+0x601 lists (main-phase call kind 6 + guard kind 13). Retail D-BT04/092 = CONT 119 on 0x230000 (self) -> per-card status. On a player card = nothing.
  Leyte G-CB01/020 = CONT on cards (id filter 20700) -> fine in both packs.
  Obtirandus exact = AUTHOR's action 701 -> status 596 (bang_e1.c; eff dispatch line `bang_e1_status_kind(action) > 0 -> status_apply`, so ACT rows
  with a duration build it too) on 0x26000E duration 4, pair 0. Not in engine_g_test (no bang_e1.c there).
- vgsim: engine.PLAYER_STATUS_ACTIONS 701 "rc_call_ban", Game.rc_call_banned (can_call normal + Game.call refuses, inside the try), can_call: 59 blocks
  guards too; interp effect branch a == 119 (cards: no_normal_call for the duration; player card: no effect), ACTIONS rows 119 / 701.
  Test vgsim.tests.test_call_bans_20261121 (2) + round2 + gfix = 27 OK. FULL SUITE NOT RUN after these edits (ask the checker / heavy lane).

## Done later (board 17:05-19:00)
- nogfix variant built (engine_vt59_nogfix, C2B2B78AB492, 0 failed) -> the OFF switch works.
- Maread: plain zone + mode 34 = NO sum limit (total mode only for 0x77 / ours 0xFA / 0xE3) -> re-encode 0x600E3 grade 4 cmp 2; vgsim mirrored.
- Flower Pistol: select 0 on 0x2E0000 works (43 retail rows), then 915.
- Sunshine Clear: cost (20, 1, 0x1000F, part) as retail D-LBT01/035 + shuffle 12; "grade >= 1" = the select's own grade field (ANDed with
  the 3-pair OR chain). Sets-a says Vert = game part 135, Rosa 479, Clear 480 (no new part needed).
- Liddy: mode-4 recipe is exact in effect (posted).
- PIECE action 961 -> status 594 (Progress Second): gc1.c end block + install in install_gc1 (DD2_GFIX) + self test; vgdd2_engine.c eff
  dispatch `|| action == 961` + status map `a == 961 -> 594`. engine_g_test built 18:54, 0 failed. vgsim engine CONT 961 (g_test) +
  interp._deck_ok on 39/40/41/105, test_deck_immune_20261121. addon_gpieces hunks added -> NEXT ADD-ON BUILD = vt60 (bump
  make_addon_engine ADDON_VERSION; vt59 stays as posted, sha 8F484ADD165A).
- Backups of gc1.c / vgdd2_engine.c before the 961 edit: scratchpad *.bak.

## 20:10 state (board 20:10)
- Sunshine Clear grade answer RETRACTED (low 1 never reads +0x20/+0x24); next: read the query builder order for zone low 9 + OR-joined pairs.
- Maread verified in the exe (select_kind_setup case 33 at 0x140311ca4: 0x11 record -> total mode, else none); vgsim mirrors it.
- Leyte verified from the built rows (CONT 119 on hand cards, id 20700) -> fine in both packs.
- vgsim action 42 added (revealed -> deck bottom) + test; test_interp GBT01 test_cannot_normal_call updated (59 blocks the guard list).
- Full suite 19:59: 855 run; only ERROR = test_g_bt02_fixes.ColumnNegative (file edited 16:23 by someone else) -> checker.
- ADDON_VERSION Tristen = vt60 (not built), script output/addon/build_engine_vt60.ps1.

## 20:40 state
- Coordinator CONFIRMED DD2_GFIX ON for Tristen. vt60 BUILT: output/addon/engine_vt60/dinput8.dll sha1 1FBF3F06C04F, 0 failed, = vt59 + 961 only
  (source diff). Sent to coordinator, checker-3, adoption session local_b21e06a9. Testers' vt58 unchanged.
- Gate: addon_gpieces.apply() stops a Tristen build with gfix off unless VGDD2_ADDON_GFIX_TEST_OFF=1.
- Flagged to coordinator: "keep DD2_G_TEST out" conflicts with every Tristen add-on since vt50/51; left as before, awaiting reply.
- Zero-count selects (exe select_number 0x140311530): raw count 0 = all; resolved 0 = nothing. vgsim fixed + test.

## 21:00 state + brief for gfix-engine-4 (this chat is near RED)
- Coordinator 20:50: keep DD2_G_TEST as since vt50/51 (shipped sets' G test pieces); do NOT add brand-new G-test-only code no shipped set uses without asking.
- checker-3: parity 6/6 with addon_vt59; told vt60 path/sha (GFIX_BUILD -> addon_vt60); BT02 suite error = pool effect (not a bug).
- sets-b-2: all 20 sets text-gate 0 (CB04 0.1.14 uses 961, part 469 Chronoscommand; TCB02 0.1.12 uses 701); both need vt60.
- Action 42 test: DONE (test_deck_immune_20261121 Action42). Coverage gap closed.
- Useful exe facts found this round (all in vgre): effect_dispatcher 0x1402f5140 deck-put cases 39/40/41/42/105 -> effect_put_deck 0x1402ffb40
  (r9 = target list +0xC/+0x18); select_number 0x140311530 (raw 0 = all, resolved 0 = none); select_kind_setup 0x140311a50 case 33 = mode 34
  (ability store type 0x11 -> total mode); query_can_be_called_site 0x14011cf65 (status 59 on the called card; bang_e1 hooks it for 596).
- Tools: vgre at authors_repo/VGDD2-Fan-Mod/re/vgre.py (`--exe "/i/Dear Days 2 Modded/VGDD2.exe"`, cmds func/dis -n/callers/switch --by-case/find);
  decode a test mod's rows: scratchpad leyte.py pattern (sys.path tools/re + tools + tools/donor_modtool; cdb._decode_ability(row,"mod",abilities)).
  NEVER `python -` with a heredoc in Bash (hangs); light lane = light.lock + capped.py --mb 1500; G test build = output/engines/engine_g_test/build_g_test_locked.ps1;
  add-on = output/addon/build_engine_vt60.ps1 (bump ADDON_VERSION to vt61 + new script for the next add-on change). gc1.c / vgdd2_engine.c are CRLF: use the Edit tool.

## Open (in this order; a park needs an exe address that blocks it after a real attempt)
0. Sunshine Clear (Vert 135 OR Rosa 479 OR Clear 480) AND grade >= 1: query builder criterion order / join semantics.
1. Honoly BT09/104 #0 CB1 at attack time (1092 exists), Dogetts deck top in any order (cost type read by the pay act),
   Raindear (event 499/46 "end of battle your drive check revealed a Raindear" + move RG to VC, drive -1), Fenrir (replace Revelation kw 69),
   Kaiser Crimson (legion.c mate ACT), Artiom (deck card onto VC as heart, FightActStride state 4).
2. Full vgsim suite after the can_call / Game.call / mode-34 / _deck_ok edits (ask the checker; baseline 783 OK).
3. vt60 add-on build with 961 once more pieces land; coordinator's DD2_GFIX ON/OFF answer.
