# vgsim one-to-one with the exe: scoreboard (started 2026-12-04 night, commander)

The user said: "vgsim is supposed to be one to one with our exe, that's why we built it." Rule: vgsim fails wherever the game fails, and it offers exactly what the game offers (memory vgsim-must-fail-like-game).

## Scoreboard
| when | recordings to the end | softness items closed / open | strict tests |
|---|---|---|---|
| 12-04 17:55 | 1 / 3 (author pool) | 0 / 59 | none |
| 12-05 00:20 | (re-run, strict) | 5 / 54 | 4 / 4 pass |
| 12-05 15:00 (vgsim-lead) | 2 / 5 with a .vgx (164344 left early, 164553 all 337); stops 165938 #87 (parked), 085416 #189, 111835 #88 | replay gaps: 6 closed, 2 parked; softness list not started | test_oracle_20261204 8 OK (1 expected failure); plain suite 1095: the 6 old failures; author-pool modules: g_test change adds 0 failures, fixes ~17 |
| 12-05 16:30 (vgsim-lead) | 4 / 8 (164553 all 337, 111835 all 181, 164344 + 141740 left early); stops 165938 #166, 085416 #111 (parked) | replay gaps: 7 closed, 2 parked | test_oracle_20261204 10 OK (1 expected failure) |
| 12-05 17:30 (vgsim-lead) | 4 / 8 (same; each run uses the engine of its day) | softness 2 closed / 57 open (items 1 + 2) | test_softness_20261205 3 OK; plain suite 1099: the 6 old failures |
| 12-05 18:30 (vgsim-lead) | 4 / 8 (same) | softness: items 1, 2, 3, 6a closed | test_softness_20261205 6 OK; plain suite 1102: the 6 old failures; strict Lua A/B 8/8, 0 errors |
| 12-05 19:30 (vgsim-lead) | 4 / 8, now also matching every .vgx A line (abilities begun) | softness: 1, 2, 3, 6 (all three defaults), 7a (A lines) closed | test_softness_20261205 12 OK; plain suite 1106: the 6 old failures; strict Lua A/B 8/8, 0 errors |
| 12-05 21:00 (vgsim-lead) | 5 / 9 (163818 all 239 decisions, on vt109) | 163818: 7 gaps closed | see below |

**Pool trap:** vgsim's default pool is the OLD plain pool. Always set `VGSIM_POOL=author` (= I: as installed). With the plain pool the 3 newest recordings crash on missing ids (KeyError 25526 / 24257). Team checks already set it: the card guards and the AI training scripts both do.

## Replay stops (oracle_replay, author pool)
- `20261204-164344`: OK. The player left at decision 14, no difference.
- `20261204-164553` #117: request 22 ("ability source pick (card|NULL)") has no vgsim mapping. OPEN; a helper is on it.
- `20261204-165938` #65: the game asks slot 0 to guard (request 9); vgsim asks P2 about Sleepy Tapir's AUTO (ab_use). OPEN; a helper is on it.
- 00:35, strict: `164553` stopped with "FREEZE: Stride step reopened 10 times on turn 6". The .vgx shows the GAME's CPU opened the Stride select 51 times (#95-#195: picked Goddess of Investigation, Ishtar, cost 0x1e not paid, 50 times, then passed). The old silent cap of 10 hid that vgsim gap. A helper raised the cap to STRIDE_RETURNS = 50 to match the game. The same loop is a real in-game CPU AI bug, the one stride.lua targets; told ai-lead.
- `20261204-085333` (the crash fight): the .vgx is 0 bytes. It now reports "no .vgx decisions" instead of a silent pass.

### vgsim-lead, 2026-12-05 afternoon
On disk now: 7 recordings (the 12-01/12-02 ones are gone; the 2 `shared_*_Ranked` have no .vgx). The two stops above were already past.
- CLOSED `165938` #86: Balaurl #1 "choose all front-row units" (select mode 5). The game asks request 15 and the CPU answers with
  NO cards. oracle_replay now takes every candidate for an empty answer to a mode-5 select. INFERRED from the exe:
  select_kind_setup gives mode 5 kind 0xf + flag 0x296, which 0x140120e20 always asks; 0x14030e470 builds the list from all valid
  candidates when 0x140302840 says no order is needed. The order is asked only when the effect kinds include 0xb / 0xc / 0x10 /
  0x11 / 0x2f. Not proven by the recording. Test: `ChooseAllEmptyAnswer`.
- CLOSED `164553` #230 + `085416` #144 (one gap): event 1963 ("discarded for the cost of calling a G guardian", gc1.c) and
  filter 919 are in the INSTALLED DLL, but vgsim gated them on VGSIM_G_TEST. 085416: both Dragon Dancer, Tara (G-BT13/018) rows
  were missing from the waiting list. Both are now gated on `game_features.engine_piece(GC1_GGUARD_MARK)` (the DLL self-test line).
  Tests: `GGuardCostEvent1963` (2).
- PARKED `165938` #87: the game boosts with Mikesaburo (record 23) from BC, but vgsim had retired it at the end of turn 5.
  Sleepy Tapir #0 picked it (#64); its delayed #2 row (A #68) retired NOTHING in game (record 23 boosts at #87 / #121 / #173,
  and record 24 lives on). Target 0x86 = history records of type 0x4B (written by select_chosen_events 0x14031b250, read in
  target_collect 0x1400b44a4 with key [inst+8], mode 2) found nothing. Why is not traced yet: the key compare in
  sub_14014ffa0 is next. The row is the author's card. vgsim's own table already marks 0x86 "inferred".
- CLOSED: G test pieces were off in author mode. The I: DLL is a DD2_G_TEST build (gc1.c, tleap, gpower, clanfmt, gbt01),
  but `g_test()` read only VGSIM_G_TEST, so `VGSIM_POOL=author` alone modelled a game without them. When VGSIM_G_TEST is
  unset and a DLL is modelled, `g_test()` now follows that DLL's "(gc1.c)" self-test lines; an explicit VGSIM_G_TEST still
  wins. Test: `test_g_test_follows_the_author_dll`. **Effect on team runs:** author-mode runs without VGSIM_G_TEST now
  have the G pieces on (= the game).
- CLOSED `111835` #78: zone_change_status_reset 0x140168ad0 (callers: move_apply_flags = FightActAppendCard with act +0x198
  bit 0, append-return, lock, unlock, sub_1400d78d0) keeps statuses 15 / 35 (delayed rows) and 94 / 95 when a card changes
  zone. `_fire_delayed` now keeps a row whose holder moved LATER into a zone the event walk reaches (only the soul is proven;
  the other zones are INFERRED). The same-resolution "stale" case (Gadriel, BT15/079 / 080 / 069 / 071 in the 11-15 recheck)
  is unchanged. Rewrote the synthetic tests test_donor_recheck DelayedRows and test_gadriel HolderGap: soul runs, deck lost.
  Test: `ZoneChangeStatusReset.test_delayed_row_kept_in_the_soul`.
- PARKED `085416` #111 (expected failure `test_granted_blazing_row_not_listed`): Nadel's granted #3 (event 1951) is not
  listed in game when Accend's Blaze makes the vanguard blazing. NOT the move: the main-phase move is FightActExchange
  0x1400e8f20, which does not call zone_change_status_reset (I tried a swap reset first, then reverted it). Next: gc1.c's
  1951 dispatch to a granted row ("checked by the tools, not seen in game").
- 085416 #148 (Tara cost): AGD #1's select "grade 1 or less REST rear-guard" uses filter 912; vgsim offered a standing unit
  while 912 was G-test gated. Closed by the g_test change (the replay passes it).
- CLOSED `111835` #73: Success (event 946) is not raised by trigger power. Two drive-check +5000 took Greybelly 13000 -> 23000
  and the game listed no Success row. INFERRED: the engine sees status-append acts only. Test: `SuccessNotFromTriggerPower`.
- CLOSED `165938` #87 + `111835` #88 (one rule): the RETIRE of a delayed end-of-turn row retired nobody in every game
  seen, whatever its target: BT13/020 (11-10), Sleepy Tapir #2 (0x86), Bigbelly #3 ("this unit" 0x21 on the called
  Koala), Stationery Hero #3 (0x86). The draw half ran. NARROWED 18:45 after card-fixer's retail count:
  `interp.delayed_retire_lost` skips action 15 only for target 0x86, or for 0x21 in a row held by another card than its
  scheduler. Retail 0x21 self-held (D-BT08/016 Maple + 14) and 0x7b / 0x6b / 0x6f still retire. Test:
  `DelayedRetireShapes`. Kundalini #166 = card-fixer's exe read: duration-1 grants expire at end-phase state 12, before
  the state-14 event pass (open question to them: state 9 fires 35/45 earlier). INFERRED, 4 of 4; the exe cause is not traced (retire_allowed 0x140115110 / the status-held row's source
  record). Test: `DelayedRowRetiresNothing` (2). test_g_gaps_eb02 Ocelot ×2 + Stationery changed to "the unit stays".
  Card-side meaning: every "at the end of that turn, retire that unit" drawback is a no-op in game (told card-fixer).
- PARKED `165938` #166: Kundalini #1 gave Mikesaburo "{AUTO}: at the end of each turn, retire this unit, CC1" until end of
  turn (#151-#152). At the end of turn 10 the game never started it (no request, no A line); vgsim fires 45 before it
  expires the grant. The exe end step (sub_1400d9f20: per player 35 then 45, then 70 once) was read; where the
  "until end of turn" statuses expire is not found yet (sub_1400dac20 states 4/5 = unlock / sub_1400da350). Note: the exe
  fires event 70 AFTER 35/45, while vgsim fires 70 first. Not changed (no recording difference yet).
- Seen in test runs: test_g_gaps_eb02 Balaurl is red after card-fixer's AZ918_CTX_MARK gate (918 dead on the I: DLL),
  so it's card-fixer's to fix. test_gadriel Lint fails with and without the G pieces (already failing before this work).
- CLOSED softness 1 (ask_single): a game with a Lua AI player now has `g.ask_single = True` from that player's first
  decision (lua_ai.LuaAIPlayer._start), so the CPU's hook runs on one-option prompts as in the exe. The handlers choked on
  the added ("no",) move: lua_ai `_ab_cost` (IndexError) and players.GreedyPlayer `_ab_cost`. Both now filter to cost moves.
  A/B: 8 strict Lua-vs-Lua fights (691v290, 297v691), off and on: 8 done, 0 errors, 0 fallbacks either way.
  Test: `test_softness_20261205.AskSingle`.
- CLOSED softness 2 (Counter Blast): cost type 1 is now offered as a choice (cost_options: N of the face-up damage cards),
  and pay_entry pays the chosen cards. The oracle answers it with the recorded cards; the CPU uses its Cost hook (CBCost
  column). Tests: `CounterBlastAsked` (2); test_rules one_order test now answers the CB prompt. Strict A/B again 8/8, 0 errors.
- Engine drift: the I: install of 2026-12-05 15:33 put in vt109 (v10.6.307, card-fixer's 918 fix). The recordings ran on
  vt107, so oracle_replay.OLD_ENGINE now maps them to `dinput8.vt107.bak.dll`; without it, 111835 stopped at #110 (918
  power raised a Success the game never had). One of my author-mode runs may have overlapped that install; the reruns
  after it are clean.
- CLOSED softness 3 (rival-field circle call): lua_ai `_ab_circle` no longer answers a circle on the OTHER side itself (it
  took FL / FR quietly). The hook runs as for any circle select; a Lua error there = AIHang in strict mode (the game's re-ask
  freeze). INFERRED: no rival-side branch traced in the exe. Test: `RivalFieldCall`.
- CLOSED softness 6a (filter defaults, exe read): two switches. query_filter_pair 0x1400b9060 (selects / costs / conditions)
  handles 0-12, 14-22, 25-33, and its default (13, 23, 24, > 33) adds NO criterion. record_filter_pairs 0x1400b1e20 (trigger
  pairs) handles 0-8, 10-13, 15-31, and its default (9, 14, > 31) is FALSE (0x1400b1f9c). `filter_ok(..., record=False)`
  mirrors both; `_trig_filters_ok` passes record=True. Card side: on I: there are 18 condition, 5 cost and 5 select rows
  with filter 13 (nation), plus 2 select rows with 23 (G-CHB03/029 #1), that check nothing in game. Test: `FilterDefaults` (2).
- Open from item 6: unknown zone = [] (interp ~966) and unknown compare op = True (cmp): not checked against the exe yet.
- CLOSED softness 6 rest (exe read): ecompare 0x1402c8220's default (op > 6) is FALSE, so vgsim's `cmp` now returns False there
  (0 rows on I: use such an op; event_grade_compare also goes through ecompare). zone_high_resolve 0x1400b8980's default
  (high > 0x95) adds no zone, so vgsim's [] already matched (pinned). Tests: `CompareDefault`, `ZoneDefault`.
- CLOSED softness 7a (oracle compares abilities): `interp.note_began` records (owner, card) each time a step enters its
  effects, the same moment fightlog.c writes a .vgx A line (FightActAbilityActivate entering state 7).
  `oracle_replay._began_differs` compares the multisets up to every decision.
  - Not counted, as in the game: the Stride skill, and the G guardian's textless return row (action 207).
  - Energy Generator printings (511, D-PR/1199 ...) count as one card. shortcut: the player's printing is not read from
    the recording.
  - vgsim may run up to 2 decisions AHEAD, since it pays a lone-candidate cost without asking.
  - 164553 and 111835 still replay to the end with every A line matched. Test: `OracleComparesAbilities`.
  - Still open from 7: end-state compare, requests 1 / 2 / 18 skipped.
- PARTLY CLOSED softness 8 (host stubs): Fight/RFight.GetLoseDamageNum now reads status 55 LoseDamageNum (the engine's own
  loss check; was always 6), and GetGaugeNum counts the gauge zone (was always 0). INFERRED from the API names (the author's
  GUARD_PROTOCOL.md: "normally 6"); exe functions not traced. Test: `HostStubs`. Still constant: GetDressOwnerNum (vgsim
  has no dress), GetPositionStandTrigger, IsNotAttacked, GetAdditional* outside GuardianCallLowerLimit.
- card-fixer's notes for the record: (a) the DLL's recpair_hook answers trigger filters 100, 900-903, 905-912, 915, 918
  and 920; vgsim has a branch for each, so "unknown = false" only hits the others. (b) FightEndPhase: state 3 Unstride
  runs BEFORE the end-step events (state 9: 35 then 45, then 70), and duration-1 grants expire only at state 12, so the
  Kundalini #166 cause is still open. (c) Dead in game among our rows: trigger filter 9 (G-BT05/004 #2, S02, G-BT06/048 #0,
  077 #0), 33 (G-BT09/032 #1, G-CB03/040 #1), select 23 (G-BT13/094 #2, G-CHB03/029 #1). card-fixer is fixing them.
- STARTED softness 9 (native cards). The exe has 191 `fight::FightAbility_<SET>_<NUM>_<n>` classes for 84 card codes.
  79 of those do nothing in vgsim (no rows, not in hardcoded.py). Priority list by installed decks: `native_cards_20261205.md`
  (tool `python -m vgsim.native_cards --md`). The other ~150 row-less names with ability text have NO native class, so
  they are dead in game too, and vgsim doing nothing for them is right.
  - DONE: DZ-SS01/004 Elementaria Sanctitude (Blitz order, 10 decks), read from FightAbility_DZ_SS01_004_03:
    - vf29 0x14009aa60: playable only with no non-Energy-Generator card in your crest zone.
    - vf33 0x14009b840: cost [discard 1], waived when the OPPONENT's crest zone holds a non-EG card.
    - vf36 / 39 / 42: choose one of your units, "cannot be hit" until end of battle, then remove this card.
    - In vgsim: hardcoded `_order` + `sanctitude_play.playable`; `_order_ok` / `play_order` read hardcoded kind-4 rows.
      shortcut: "your units" = VC + RCs.
    - Tests: `NativeSanctitude` (3). Strict Lua fights 294v295 / 283v282: 0 errors from it.
  - DONE: DZ-BT01/005 Steam Gunner, Tizkar (9 decks). #0 = the shared "GC / ride-deck discard: CB1 or EB3, draw";
    #2 = FightAbility_DZ_BT01_005_2: vf43 step 0 "you may SC1", vf39 step 1 status 13 Boost + Power 5000 until end of
    turn. The persona condition and the cost come from constructor data, taken from the text. `.live` = persona ride +
    cost payable. Test: `NativeTizkar` (2).
  - PARTLY: DZ-SS11/012 King of Knights, Alfred (5 decks). #3 = FightAbility_DZ_SS11_012_03 vf36: stand 2 Royal
    Paladin rear-guards when the opponent's VC is grade >= 3, else 1. #1 (CONT power / crit) and #2 (ACT search + next
    CB cut) are not modelled yet. `for_card` now matches by name only for row-less cards (retail BT01/001 Alfred keeps
    its rows). Test: `NativeAlfredStand`. shortcut: hardcoded CBs still auto-pay.
- vt109 (installed 15:33) changed Success: trigger power now raises event 946 ("got a [Power] increase from a trigger
  effect" -> "Success ... (event 946)" in the engine log of fight 163818). vgsim: `add_mod` lets trigger power fire 946
  only when the DLL has `SUCCESS_TRIGGER_MARK` (vt107 recordings keep the old behaviour). 163818 is parked at #68
  (expected failure `SuccessFromTriggerPowerVt109`): Crayon Tiger is 4000 lower in vgsim before the trigger.
  - DONE: DZ-BT01/008 Bullet of Creation, Pansmermia (2 decks): #0 shared draw; #2 = FightAbility_DZ_BT01_008_2
    (persona search for a grade 3+ unit with another name than the VG or a set order, shuffle, then discard only if a
    card was revealed: store kind 0x1c). DZ-BT01/052 Dragritter, Yumna (2 decks): event 292 boost, opponent <= 2
    rear-guards, CB1 + EB2, draw, +5000 until end of battle (class overrides vf28 / 29 / 33 / 39 / 42; text-based).
    Tests: `NativePansmermiaYumna` (2). 163818 Crayon Tiger: the engine log shows no other raise between the +4000
    (13000 -> 17000) and the trigger (18000 -> 23000); still parked.
  - CORRECTION 12-05 evening: the native set is bigger than the RTTI class names. The per-set factories called by
    hardcoded_ability_create switch on 185 card ids, and some classes have no type name of their own (DZ-BT01/053
    Kudenmusubi, D-BT13/002 Bliorvis ...). `native_cards.factory_ids()` reads them with vgre, and the inventory now says
    93 native names, 84 not in vgsim. My earlier "~150 dead cards" was wrong too (it counted icon-only texts): only 2
    names have ability text, no rows and no native code. They are CEO Amaterasu (BT01/006 ...) and Sealed Blaze Sword,
    Prithivih (D-BT04/SP40, D-SD06/014, retail Arms: probably a path not yet seen). List for card-fixer: shared notes
    `dead_text_cards_20261205.md`.
  - How to read one: `native_cards.vtable_of("DZ_SS01_004_03")` (RTTI name -> vtable); the class's own slots map to FightTableAbility vf29
    conditions, 33 cost_setup, 36 select_setup, 38 effect targets, 39 status_build, 42 effect dispatch (vtable 0x140802630).
  - Seen on the way (not mine, AI paused): deck 282 Reguregnus (AI 9102) hits strict "60 main-phase actions" in 2 of 4
    fights vs 283, with or without the Sanctitude change.
- Strict mode: removed the FREEZE at 50 Stride reopens. In 164553 the step closed after 50 returns (#195), so the game does not
  hang there. INFERRED game-side cap (the exe site was not traced). Note for ai-lead: strict no longer flags a Stride loop.

### 163818 (vt109, the user's 16:38 fight): replays to the end after 7 fixes, 2026-12-05 evening
The vt109 engine log on I: (vgdd2_engine.log) logs every Success power raise and every retire. It worked as a second
oracle for power and field state, which the .vgx does not carry.
1. vt109's Success hook reads ONE RAISE LATE: its "before" is the true power after, and the raise counts twice during
   dispatch. Logs: "13000 -> 17000 (event 946)" then "no raise seen (13000 -> 13000)". Success 20000 fired at 18000
   (an engine bug; card-fixer told). vgsim mirrors it when the DLL has SUCCESS_TRIGGER_MARK. Trigger power counts on vt109.
   Test `SuccessFromTriggerPowerVt109`.
2. Costs that put cards on the BOTTOM of the deck: the answer's first card ends lowest. The oracle keeps `forced_pay` as
   an ordered list, and pay_entry pays in the answer's order (#80, the Legion cost before the search shuffle). Test
   `BottomCostOrder`.
3. A "choose all" (mode 5) select answered with NO cards chooses NOTHING (#106 Balaurl: no hit-draw, 2 draws in 3 rows).
   The 165938 "takes all" inference was wrong. vgsim's mode-5 ask offers stop.
4. Action 254 (status 128 "battle VC + up to N RCs"): the ATTACKER chooses the RCs. New 5-tuple attack moves
   ('attack', a, 'VC', boost, rcs); the oracle maps multi-target answers (#133: BL + VC).
5. Event 40 "your vanguard's attack hits" fires once PER unit hit (#140-#143).
6. A delayed row's retire on 0x21 held by another card DOES retire on v10.6.307 (engine log at the end of turn 5: "retire
   batch 26: card 31319"); on v10.6.293 (111835) it did not. `delayed_retire_lost` gates on
   `game_features.modelled_version()` < 307 (per DLL, so the oracle's engine-of-the-day switch works). 0x86 retires
   nothing on both.
7. Oracle: an A line's index is the holder card's LIVE-list index (its own non-template rows, then appended status rows
   in the order they came; resolved ones stay). `_live_index_move` maps it to vgsim's waiting list (#212-#215: three rows
   held on Artistic Ocelot).

### 12-06 morning (1.8.46-T / vt113 on I:, Touken alpha bugs)
- Zone high 0x2B (the boosted unit): target_collect case 43 (0x1400b34de) appends sub_14014e0a0's card AFTER the query,
  unfiltered, like 0x20 (interp UNFILTERED_HIS). Why missed: the 0x2B note said "inferred", never traced. Touken B1/B4.
- Row-vs-text scans for bugs vgsim played like the game (tests/test_touken_alpha_20261206.py): B2 action 54 is not
  attack-from-back, B5 the gc1.c Taroutachi list, B7 event 269 on RC, B9 206 ignores names, B11 CC on target 1.
- OPEN: B6 (mode-20 select with an exact count from the drop: vgsim calls, game calls nothing) and B8/12/14/15/16 (918:
  vgsim gives the stat, game does not; a DD2_TRACE_WAKA engine log would name the failing check).
- oracle_replay OLD_ADDONS: older recordings get the add-on's spec values from before an install (old "set", else the shipped
  Super row); OLD_ENGINE + vt111 for recordings before 2026-12-06 01:58. 6 of 9 replay to the end again.
- test_gb_shape_20261206 + the 1095 pool check: green on 1.8.46-T.

### 12-05 night (after 1.8.45-T / vt111 went on I:)
- OLD_ENGINE: recordings before 2026-12-05 22:18 replay on `output/addon/author_state_before_1_8_45_T/dinput8.dll`
  (sha1 23ee063e, the vt109/vt110 build with the late Success reading). 163818 still replays to the end.
- PARKED STOPS SOLVED (both vt107): an AUTO row given by action 88 never starts once the GIVER has left the place it gave
  from (Nadel #3: Nadel gave from BR, then swapped to FR; Kundalini #2: the G guardian left the GC). Accend #4 (giver on an
  unmoved VC) starts. `Engine.grant_alive` + `interp` notes the giver's zone/pos at the grant. INFERRED (exe site not
  traced). 165938 now replays to the end (208 decisions); 085416 gets from #111 to #189.
- 085416 #189 (open): Gurguit G-BT10/006 #1 steps 2-3 ("if you called a unite unit") ran in game after it called Carinus
  G-BT13/067. Their condition is kind 5 zone 0x6B filter 8 = 59 (card_has_keyword 0x1401177e0 -> vf3 = exact header
  keyword at +0x60). In today's data only Gurguit Helios and Salonius have a keyword-59 row; Carinus has 0 / 15 / 0. So
  the data that morning probably differed (1.8.44-T / 1.8.45-T changed rows since). Next: check the author's history for
  G-BT13/067 rows, or oracle_replay._old_rows.
- CORRECTION (filters): query_filter_pair switches on type - 1 (dec eax); vgre prints that index as "case N" (no bias
  for dec). Checked on 5 / 6 / 7 (labels 4 / 5 / 6 -> criteria 0xb / 0xc / 7). So the no-criterion types are 0, 14, 24,
  25 and > 34, NOT 13 / 23 / 24 as I wrote this afternoon: filter 13 (nation) and 23 (grade) work again. The trigger
  path (record_filter_pairs, no bias) stays 9 / 14 / > 31 = false.
- Native cards: 25 done (+ Triumph Dragon DZ-SD01/001, Flare Cosmor DZ-SS07/011). The CONT cache key holds the booster.

### Open, 12-05 late
- Success late reading: DONE. The mirror is off when the DLL has `SUCCESS_FIXED_MARK` (card-fixer's self-test text in
  the fixed gc1.c, vt111+ / 1.8.45-T). TODO when vt111 is installed: add the vt110 backup to oracle_replay.OLD_ENGINE so
  163818 and the other 12-05 afternoon recordings keep replaying on their own engine.
- Both parked stops share one shape (vt107): a kind-0 AUTO row given by action 88 until end of turn, circle RC, that the
  game never starts. 085416 #111: Nadel #3 (event 1951) given to Nadel itself, then moved BR -> FR. 165938 #166:
  Kundalini #2 (event 45) given by a G guardian on GC to Mikesaburo. vgsim fires both. Checked and ruled out: the move
  (FightActExchange keeps statuses; its sub_1401686a0 only collects records), the expiry order (state 12 comes after the
  first event pass). Next idea: the exe may check a given row's circle against the GIVER's position.
- Strict AIHang vs the ai_debug wrapper: DONE. Files built with tools/mod_pipeline/ai_debug.py wrapped() (0099, our 62xx /
  67xx AIs) xpcall every FightLuaUpdate_* hook in game: the error is logged, the list stays as it was, no freeze
  (vgdd2_ai_debug.log lines 40282 / 50773). `LuaAIPlayer.wrapped` (read from the files: the wrapper's constants) turns
  AIHang off for those, except the instruction limit. Retail ai_training overrides (1101, 3000) and 6247 are not
  wrapped: retail 3000's RezaelCallList error (deck 112, 8/8) stays an AIHang = a likely freeze in game (the AI lead's
  call). Tests: test_strict_20261205 (2 new).

## Strict mode (VGSIM_STRICT=1), done 2026-12-05 00:15
- `lua_ai.py`:
  - An AI hook error raises AIHang, and so does the Lua instruction limit (= the game re-asks forever / freezes).
  - A Python bug inside a decision handler re-raises.
  - Tests: `tests/test_strict_20261205.py`, 4 tests, all pass. The old fallback tests (`test_lua_ai.Failures`) still pass with strict off.
- `engine.py`:
  - MAIN_ACTION_CAP (60 main-phase actions) raises FREEZE in strict mode.
  - The Stride step reopening 10 times raises FREEZE ("the game has no cap").
- `oracle_replay.py`: strict is on by default. A missing or empty .vgx is a failure, not a pass.
- **Shortcut:** strict is opt-in for training runs while ai-lead's 1.8.44-T round 20 runs, so its numbers stay comparable. After the pack, make it the default in `lua_ai.strict()`. Before shipping any AI: run the final AI stack once with VGSIM_STRICT=1. Any AI HANG blocks that rule.

## Why vgsim missed the user's bugs (gates audit, 2026-12-05 ~01:00)
- **Kouen freeze:** an AI Lua error was only counted (`lua_ai.call` "never raises"). FIXED in strict mode.
- **Chronojet Z alt Stride cost:**
  - The engine's `gc1_p2_stride_cost` returns at once when `hb_layout(ab,0) != 0` (Heartblaze patch, 639 of 655 Stride rows; `bench_ggaps/engine_g` gc1.c:4567 = the installed v10.6.293 source).
  - vgsim ran Heartblaze FIRST and then the alternative cost (`engine.py:4443`), so it offered the cost the game never offers.
  - `test_user_bugs_20261201.py:173-195` calls `_do_stride` directly, skipping the offer path.
  - TODO (commander): mirror the engine order, gated on the DLL; the test must go through `_stride_moves`. Waiting on card-fixer's gc1.c change.
- **Luard Ritual X:** it was never encoded. #0 is text only (INEXACT), and there's no P2 row. vgsim "passed" only because no test asserted the effect.
- **Ideal Ego Messiah #0:** no steps (NEEDS P5, cost 990), so it's unimplemented in our pool. The Super FIX55-3 report is about their pool.
- Other flags from the gates audit:
  - `kw_gate_open()` is True whenever VGSIM_G_TEST=1, whatever the DLL has.
  - `_gates_ok` treats "the rest" as open without exe citations.
  - The choice-row gate is skipped when `g.choice_rows` is None (plain pool).
  - Type-18 "pay one of" costs never check for a fight_ability_select row (the engine gives no options without it).
  - `engine/src` is OLDER than the installed engine; `bench_ggaps/engine_g` matches the DLL.

## Softness audit (59 sites, 2026-12-04 Explore audit): the next ones to close, in order
1. DONE 12-05 (see above). **ask_single is off outside the oracle** (`engine.py` 5057/5165, `interp.py` 3188/3238/3324/3343/2832). vgsim auto-answers one-option prompts, so the AI hook the game would call never runs. Fix: `ask_single = True` whenever a LuaAIPlayer plays.
2. DONE 12-05 (see above). **Counter Blast is never asked** (`interp.py` 2395/2425/2443). vgsim pays the first N face-up damage cards itself; the game asks request 17, and the Cost hook uses the CBCost column.
3. DONE 12-05. **Rival-field circle call** skips the AI hook (`lua_ai.py` 1739).
4. **`__vgsim_gapfn`** answers false / 0 for any AI API name vgsim lacks (`lua_ai.py` 899). The game would error "attempt to call a nil value". This needs the exe's real API name list first.
5. **An illegal AI answer falls back to moves[0]** (`lua_ai.py` 1197). Not verified what the exe does.
6. DONE 12-05 (filters, zone, compare op). **Unknown filter type = True** (`interp.py` 356), unknown zone = [] (966), unknown compare op = True (120).
7. abilities DONE 12-05 (end state / req 1-2-18 open). **oracle_replay never compares abilities** (the .vgx "A" lines), never checks the end state, and skips requests 1 / 2 / 18 (items 24-32).
8. PARTLY DONE 12-05 (lose damage, gauge). **Constant host stubs** in `lua_ai.py` 527-737, e.g. `GetLoseDamageNum` is always 6.
9. IN PROGRESS 12-05: 23 native cards done from their text (Sanctitude, Tizkar, Alfred #3, Pansmermia, Yumna, 5 D-BT13 dragons + Walbrigia, Kudenmusubi, Kageichi, Spinoassaulter, Kitenraiz, Karaleor, Lattice, Baldareid, Vyrgilla). New: hand-written CONTs (`hardcoded._cont`, `Ability.hard_cont` read by `engine._cont_pass`); the CONT cache key now holds the booster too (a "while boosting" CONT was stale). Not done: Vyrgilla's ACT (ride-deck reveal cost). **hardcoded.py**: about 200 native-code cards run from hand-written text (approximate).

The full table (file:line, what is swallowed, the fallback, the counter) is in the audit report. Copy it here when there's time.
