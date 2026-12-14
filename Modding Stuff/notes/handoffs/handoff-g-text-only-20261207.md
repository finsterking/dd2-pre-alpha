# Handoff: G text-only effects from Super rows + Gyze + Gear Chronicle bugs (2026-12-07, red-chat handoff)

Old session: 03d2482f (started by the DZ-BT13.3.5 patch session, which was deleted). Full work log, with every decision:
`notes/sets/g_text_only_vs_super_20261207.md` (read it first, top to bottom). Older Super FIX64 check:
`notes/tools_ports/super_fix64_20261207.md`. Gyze design: `notes/sets/g_gaps_plan_20261129.md` section 1.

## Rules the user / team set (apply all)
- Never start the game; the USER tests in game. vgsim only. Say "checked by the tools", not "no game launched".
- Python = `C:/Python314/python.exe`; heavy runs through `tools/capped.py --mb 3072` (set builds need `--mb 6144`).
- Author first: never use numbers inside the author's blocks (DZ-BT13: actions 920-979, events 950-1009, conditions 1500-1559,
  statuses 650-689, filters 260-292). Exception reviewed by the pack session: card 26400 uses his vgr_flip.c 975 / 1005 / 1555 / 1556.
- Set builds go to `output/test_mods` only (`sets/<set>/_data/build_mods.py <next minor>`), never `mods/`, never `--to-mods`.
- Builds / packs / I: installs belong to the PACK SESSION: now `local_01ebcc23-2dd8-45de-838f-5b593fd7df94` ("Pack session: Gyze fix
  install + 1.8.50-T"). While it says a pack / install is running, do NOT write `output/test_mods`, `sets/`,
  `notes/sets/g_parked_abilities.json`, `tools/addon/*`, or engine_g_test files it copies. Wait for its "install done".
- Another session, `local_4211bf78-c25f-435e-a9d3-8bdba7416006` (vgsim text-vs-row gate), was told the 4 Gear Chronicle cards
  below are OURS (one owner per fix). If it reports problems with them, it sends them to us.
- Before hooking an exe function: grep the AUTHOR's engine source (`I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.3.5\source\
  engine`) and `output/addon/engine_vtNNN/src` for the address, including byte checks (ms_layout_ok broke on 0x140119440 once).
- Shell trap: in Bash heredocs a `\\` reaches Python as `\`; build backslashes with `chr(92)` (it broke addon_gpieces.py once).
- Write `set` fields against the BUILT row / `sets/<set>/_data/super_rows.json`, never against carddb_super.pkl (our super_rows
  are an older Super version; Ultima went wrong that way). Always dump the built row after a build.
- vgsim must fail like the game: each new engine piece has a marker in `tools/vgsim/game_features.py` (its self-test line) and
  vgsim gates on `_gf.engine_piece(MARK)`.
- Test file for all of this: `tools/vgsim/tests/test_g_text_only_super_20261207.py` (32 tests OK). Run with
  `VGSIM_EXTRA_MODS=vintage_g_bt01,vintage_g_bt13,vintage_g_eb03,vintage_g_cb06,vintage_g_chb03,vintage_g_td15,vintage_g_eb02,vintage_g_bt12,vintage_g_bt14,vintage_g_cb07`.
  Known unrelated failures elsewhere: test_interp Coverage list; test_g_gaps_bt14 EventRows 055 Millius x2 (card-fixer's 12-06 spec).
- Compile check of the G engine (no link; engine_g_test cannot link alone since a 12-05 dzbt11_e4.c merge): run
  `H:\claude\cc_check.bat` (cl /c with the G test flags -> H:\claude\cc_check_vgdd2.obj). The real build is the pack session's
  add-on engine (make_addon_engine + tools/addon/addon_gpieces.py piece "g-text-only").

## State (installed on I: = DZ-BT13.3.5 + 1.8.50-T, engine vt125; a g_bt14 0.1.20 re-pack was being installed)
Engine pieces in vt125 (self tests pass): 1974 -> status 625 (cannot be locked 4 / put into soul 5), number 972 (Luard Ritual X),
1975 (trigger power / crit to all units, Ultima), 1976 Neon Gyze trigger replacement, Gyze Unstride kill, gunits.c Gyze gate 1096 +
mid hook at 0x1400f55f8 (Neon Gyze passes the Stride act's G unit test). Gyze swap DONE: 26400 Neon Gyze = G-BT14/001 deck card
(9 rows), 26401 Gyze = flip face G-BT14B/001; FLIP_PAIRS (26400, 26401).
User game results: Neon Gyze goes to the G zone OK; trigger power IS dropped; but the whole G zone turned face up -> fixed in
g_bt14 0.1.20 (row #5 gated "your vanguard is Neon Gyze"; row #0 target filter 9 -> 1). User has NOT yet tested 0.1.20.

## Open items, in order
1. **When the pack session says "install done"** (0.1.20 on I:):
   a. Apply the staged Gear fixes: `cd "Modding Stuff/sets"; C:/Python314/python.exe -X utf8 ../notes/handoffs/g_text_only_20261207/stage_gear.py`
      (Huang-long G-TD09/001 #1 / #2 = AUTO row super:14591#1 + 174; Gearnext G-BT12/009 + S07 #1 grant restored, #3 = super:16811#3
      remapped: heart Gear Dragon 0x360006 race 12, zone 0x7D race 129, 1094 count 0x2403). CHECK the race ids against the built
      rows first: in TEST MODS Zodiac Time Beast is race **127**, on I: 129 (Gear Dragon 12) - use what the set's other rows use.
   b. Rebuild g_td09 (now 0.1.3 -> 0.1.4) and g_bt12 (0.1.14 -> 0.1.15); dump the built rows; write vgsim tests (Huang-long:
      CB1, choose grade 1+ face-up bind card, option hand / call; Gearnext: ACT grants #3, #3 puts 3 ZTB to the deck bottom -> stand,
      drive -2); unpark G-BT12/009#3 / S07#3 if parked.
   c. Tell the pack session: new set versions + "engine needs a rebuild (vt126)" for the Chronojet Z fix below.
2. **Chronojet Dragon Z** (user: no cost prompt at the Stride): fix already in engine_g_test gc1.c (compile-checked): gc1_p2_offer
   falls back to the fight's ability table (gc1_p2_table_row, FightAbilityMgr 0x1400abd40, rows +0x75838 / count +0x7582C) and logs
   "P2 alt Stride cost: card N row #k: <why> -> taken from the fight's ability table". vgsim marker P2_TABLE_MARK.
   test_g_gaps_p2_rows_20261130 fixed (10/10). After the next install: read the log line to learn which check failed.
3. **Chronovisor Heritage G-BT14/005 #1 - USER APPROVED "Yes, build Heritage"** (still text only, parked). Text: [AUTO]: [Choose four
   other face up <Zodiac Time Beast> from your G zone, and turn them face down] When this unit is put into your G zone from (VC), you
   may pay the cost. If you do, you get an additional turn. Skip the ride phase of that additional turn, and at the beginning of the
   main phase, [Stride] this card on your (VC). Super FIX63 did it in their DLL (README `F:\DD2 Super Mod Data\changelog\
   FIX64_patch_20261206\README.txt`: cost 1033 interactive flip, SkipRidePhase mgr[0x33F1] = 1 set in p12r_after_turn_store after
   StartTurn, p12r_heritage_main strides it before main-phase pending abilities). Pieces we have: event 1955 (this card into the G
   zone from VC, circle 23), action 1957 (turn face down), the author's / our extraturn.c (action 910? check), gunits.c 1968 (Stride
   by an effect, builds FightActStride). Plan: AUTO on 1955 circle 23; "you may": select up to... exactly 4 other face-up ZTB in
   0x470002 (filter race) -> 1957; if 4 were turned (1094 or a count) -> extra turn (+ our new "skip ride phase" flag + a delayed
   "at the beginning of the main phase of that turn, 1968 this card"). New engine pieces need numbers 1977+ (check free), a self test,
   an addon_gpieces hunk, a vgsim mirror + marker, then the pack session's engine build. Read extraturn.c first.
4. Gyze leftovers (INEXACT, labelled): G2 bound Zeroth can move; G4 heart stays; calls not restricted; immunity partial; damage at
   main-phase start (event 58); no 186 / 300 for Neon Gyze. Wait for the user's 0.1.20 test before more Gyze work.
5. The remaining ~90 text-only G effects grouped by Super engine number: `output/g_text_only_20261207/families.tsv` (regenerate
   with `tools/g_text_only_list.py`). Next families planned: A938 count store, K990 done as data, A936 done via P2, then 1306, 1328
   (Drachma rebuilt as data, INEXACT), 1336, 998, 1003+1027, 1035, 1047, 1053, 1054, 1036, 1310, 833, 924 ...

## Session local_4e459603 ("G Super-rows work: Gear fixes + build Heritage"), 2026-12-07 from 14:50
- Waited for the pack session's go4 install (I: 0.1.20); staged everything meanwhile, nothing in sets / test_mods / addon / engine_g_test
  written before its "install done".
- stage_gear.py FIXED: Huang-long's row is super_rows key **14591#2** (#1 = the Stride row, kind 8); Gearnext ZTB race **127** (the
  cards' race2 in our sets; vgsim/carddb remaps per pool).
- New user bugs (2026-12-07 15:00, in this session):
  * **G-BT13/003 The Purge #2** drive wrong at GB3: row = drive -3 + 918 stat 23; the engine's 918-in-a-CONT handled stats 1-3
    only (status_of_effect + gc1_per_zone_perx) -> drive 0. vgsim modelled 23 without a gate (why missed). Fix: engine stat 23
    (marker PZ_DRIVE_MARK, vgsim gated).
  * **G-BT13/073 High Flame #1** free Stride did nothing: status 168 kept the Super's filter (replace 2 / value 2 = Overlord); the
    exe asks status 168 with NO card (0x140112a30(.., 0xA8, NULL, 1) at 0x1402df2ea cost count -> 0x63, 0x140322d75 use-up,
    0x1401465f3 UI), so a filtered status never matches. Fix: filter cleared (INEXACT: any G unit). vgsim free_stride now ignores
    filtered statuses (engine.py _do_stride).
- **Heritage design** (G-BT14/005): engine action **1977** = extraturn.c push + node flags byte 1 (node +0x29 -> game +0x33F1
  SkipRidePhase; read at 0x1400d8ecc: phase 4 after the draw) + note (player, card, TURN_NO + queued before + 1); condition **1097**
  = that card, that turn. Row #1: circle 23, event 1955; s0 count >= 4 face-up race 127 not named Heritage (filter 3) + 'you may'
  (0x20); s1 choose 4 (0x40001) -> 1957; s2 four chosen -> 1977 (target 0x230000). Hidden #2: circle 23, event 58, cond 1097,
  1968 on 0x230000. vgsim: interp 1977 / 1097 (HERITAGE_MARK), engine skip_ride_turns + G zone hears 58 (shortcut: 58 / 941 / 311).
- Staged script: `notes/handoffs/g_text_only_20261207/stage_heritage_purge.py` (data: High Flame, Heritage + hand_encodings
  mirror; engine_g_test gc1.c / vgdd2_engine.c; addon_gpieces CONDS 1097, 918 stat 23 hunk, 1977 hunk). Dry run: all 22 anchors
  match; engine part compile-checked on a scratch copy (cl /c, G test flags, 0 errors).
- Tests written in test_g_text_only_super_20261207.py: PurgeDrive918, HighFlameFreeStride, HeritageFlow, GearChronicleUserBugs
  (module default mods + vintage_g_td09). Not run yet (no vgsim during an install).
- 15:40 gate session (local_4211bf78): it rebuilt vintage_g_td09 **0.1.5** / vintage_g_bt12 **0.1.16** from the restored specs
  (rewritten as indent-2 JSON) -> our Gear builds are **0.1.6 / 0.1.17**. Its gate 4 flags G-BT12/009 #1 cost-only, G-TD09/001
  ability-missing, G-BT13/003 #2 918 CONT stat 23 (all ours, fixed by the stages). Sweep (ours): 312 + filter also on G-BT09/037 #0,
  G-CHB01/040 #0 (added to the stage, INEXACT any G unit); G-EB03/019 #1 Gaoield left for an exact engine piece. Rebuild list now:
  g_td09, g_bt12, g_bt13, g_bt14, g_bt09, g_chb01.
- 16:25 pack session "install done" (1.8.50-T + g_bt14 0.1.20 on I:, vt125). Its bug02 Chronojet Z red = the P2_TABLE_MARK gate only
  (forced present: OK); 0.1.20 did not touch G-BT14/014. Red run of the new tests: 7 failures (old rows). Then BOTH stages applied
  (sets, park file, engine_g_test gc1.c / vgdd2_engine.c, addon_gpieces.py) and build6.ps1 -> g_td09 0.1.6, g_bt12 0.1.17, g_bt13
  0.1.18, g_bt14 0.1.21, g_bt09 0.1.27, g_chb01 0.1.15 (0 failed). Built rows dumped (all as designed; Gearnext #3 / Heritage #2 are
  kind 0 like retail granted rows BT04/006#2). cc_check on the real tree: 0 errors.
- 16:40 user: Neon Gyze still "no power, nothing bound" (stand trigger, 0.1.20). Log: no "replaces" line at all. Cause: a trigger's
  status has NO granting card (+0 NULL), the 1976 once-per-trigger key started NULL, so 1976 never fired while the power was
  dropped. Fix (gc1.c): a NULL giver is keyed on the card in that player's trigger zone (ePosition 13, gc1_zone_card), no card ->
  fire every time; self test "1976: a trigger status without a granting card is keyed on the trigger zone card" = vgsim
  T1B_KEY_MARK (without it vgsim drops the power and binds nothing, like vt125). Needs vt126.
- 17:05 DONE this round: everything above handed to the pack session (GO sent; g_bt14 0.1.22 after the Neon circle-22 fix). Open:
  user's in-game test of vt126 / 1.8.51-T; follow-ups Zeroth "remove your G zone" and Gaoield exact (see the set log's last lines).
- 18:55 night: gc-grant review done (stage_gc_grant.py; 5 sets rebuilt; gate 4 gc-grant 0 NEW). Remaining gate-4 blockers belong to
  the Free Stride session (status-filter-dead x4). Pack session has my final list.
- 20:51 INSTALLED: 1.8.51-T on I: (vt127, sha1 76433C89...), gates 1-4 OK, bug tests: only the parked G-BT12/040 red, Chronojet bug02
  green. vt127 self-test log (output/addon/engine_vt127/selftest_vt127.log): ok 918 CONT drive, ok 1977 / 1097, ok 1976 trigger-zone
  key + twin drive, ok P2 table row. Waiting for the user's in-game test (Gear x4, Heritage, The Purge, High Flame + siblings, Neon
  Gyze bind, Zeroth G-zone removal, Gaoield). Log lines to read: "Gyze: Neon Gyze replaces player N's trigger [Power] increase
  (event 1976)", "g-text-only 1977: player N gets an additional turn (turn T) without its ride phase", "P2 alt Stride cost: ...".
