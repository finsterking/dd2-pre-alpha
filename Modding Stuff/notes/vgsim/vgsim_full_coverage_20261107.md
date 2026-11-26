# vgsim: every ability in the game (started 2026-11-07)

Top session (local_b3279087, relaying the user): "get vgsim playing the standard CPU decks correctly, then train standard
the way vintage was trained", widened to "then get vgsim to have all the abilities it should had them to begin with".
Done = an inventory of every code used by any loaded ability row, each "mirrored + tested" or "can't mirror: reason";
scenario + must-not-fire checks over every ability. Meanings from the exe (engine source for our numbers), never card text.
Order: codes the standard CPU decks need first, then the rest by use.

## Tools (all read-only on this project's VGDD2.exe, via the author's authors_repo/VGDD2-Fan-Mod/re/vgre.py)

- `python -E -X utf8 -m vgsim inventory` -> notes/vgsim_inventory_<date>.md: every code per dimension (kind, keyword,
  event, condition, cost, action, zone high / low, filter, select mode, duration), rows / cards / standard + vintage CPU
  decks using it, vgsim status (mirrored / inferred / missing), exe meaning; "rows fully covered" overall / std CPU / vin CPU.
- `python -E -X utf8 -m vgsim.exe_fire_sites` -> data/exe_fire_sites.json: every call of fire_event / fire_event_source /
  fire_event_list / event_core_walk with the event number (dx traced back), the function and the vtable class that owns it
  (or its callers' classes). 479 sites, 443 events, 16 computed.
- `python -E -X utf8 -m vgsim.exe_cases` -> data/exe_condition_cases.txt (each of the 364 condition kinds' case code,
  calls labelled) + data/exe_conditions.json (one-line summary per kind).
- data/exe_history_types.json: eFightTurnDataKind 0-99 names read from the exe (0x14079189c, 0x84-byte records).
- Result-list types (this ability's results, game+0x6b0+0x2540, writer 0x1400c7480 + wrappers 0x1400c7160 / 7330 / 7580 /
  7810, 0x1400f04d0, 0x1400f26c0, 0x140333bb0; type in dx): 0 AppendHand, 1 CostPayment (sub_14031e4b0), 2 Discard, 3
  Call / CallGuardian, 4 PutDrop / PutRideDeck, 5 Imprison / ReturnDeck, 7 CounterBlast, 8 Retreat, 0xB a select over the
  DECK chose (select_chosen_events 0x14031b4ca, select request flag +0x14 & 8), 0xC Call, 0xE / 0x1F PutSoul, 0x12
  Equipment, 0x13 Stand (0x14033db90), 0x18 Ride, 0x1A chosen / cost part paid, 0x1B chosen (0x14031b361, after
  sub_1402e0840), 0x1C / 0x1D Reveal (0x14033a480), 0x1E Unlock, 0x22 Look, 0x23 SoulCharge, 0x25 SoulBlast, 0x27 / 0x33
  AppendAdditional, 0x28 select_chosen_events, 0x29 / 0x2A PlayOrder, 0x2C Retreat, 0x2D Call, 0x2E CounterCharge, 0x31
  EnergyBlast, 0x34 OverDress, 0x35 GetCrest, 0x36 EnergyCharge.

## Baseline (2026-11-07 ~15:30, before any of this work)

rows fully covered: all 7154 / 14744 (48.5%), standard CPU decks (114) 650 / 1431 (45.4%), vintage CPU decks 324 / 330.
Missing codes overall: events 393, conditions 333, actions 361, zone high 98 / low 131, keywords 32, costs 27, select
modes 36, durations 24, filters 10; in the standard CPU decks: events 132, conditions 112, actions 118, zone high 46 / low
49, keywords 22, costs 10, modes 18, durations 10, filters 4; plus 40 hard-coded cards without a hand-written version.

## Code meanings read so far

- condition 76 = this ability's result list has type 0xB (a select over the deck chose cards): retail "if you searched
  your deck, shuffle your deck" (D-BT05/009 #1, D-BT07/069 #1, D-BT09/001 #0: step 1 cond 76 + action 12).
- History-query conditions (case calls history_query 0x14014f5b0): query +0 player = [ctx+4], +2 type (imm), compare r9
  and count [rsp+0x20] from the row ([rbp+0x6838] count_compare, [rbp+0x6840] count) or constants; result jumps to
  0x1402e3e97. 34 = type 7 OpponentRearguardRetreat <cmp> count; 218 = type 1 PersonaRide >= 1.

## Turn history (for the 68 history-query condition kinds)

- data/exe_history_conditions.json (parsed from the case dumps): kind -> history type, extra query fields (+0x10 flags),
  compare / count (row's count_compare + count, or ">= 1"), negated when the case ends in `xor al, 1` (9 vs 14 etc.).
- Lists: hist = game+0x6b0; turn history per player at hist+0x25F0 + player*0x28 (sub_14014f300: player 2 = both lists);
  history_query(hist, player, query, compare, count).
- history_record_match 0x140150910: record +0 type (== query +2); for each set query flag bit: 1 the source exists and its
  owner (+0xC) == query player, 2 ... != query player, 4 the source is on VC (0x14011a380), 8 record flags +0xBC8 & 1 (by
  an ability), 0x10 & 2 (by an effect), 0x20 & 4 (for a cost), 0x80 the source record +0x32C == 2 and +0x330 == 3 (a Set
  order), 0x100 +0x32C == 1 (a unit); 0x40 is not tested here (count side: each event separately). Query +0x18 = an exact
  source ability (record +0xBD0). Then the source-card (+0x20) and affected-card (+0x3C) filter blocks.

## Done in vgsim (2026-11-07 evening)

- Turn history: Game.hist(i, type, uid, flags, src) writes (type, card id, record flags, source) into Player.turn_hist
  (reset each turn like history); interp sets Game._hist_ctx = (1|4 cost / 1|2 effect, hist_source(f)) while paying a cost
  / resolving an effect. Records written: 1 PersonaRide, 3 SoulCharge, 5 CallFromNotHand, 6 / 7 / 8 Self / Opponent /
  Either RearguardRetreat, 12 SelfRearguardStand, 13 SelfUnitStand, 47 Stand, 14 DriveCheck, 15 DamageCheck, 16 Ride, 18 /
  19 / 20 put on the deck bottom, 24 soul from order zone, 27 AttackNum, 28 BoostNum, 29 SelfVanguardBoostNum, 30 soul from
  RC, 31 RC from soul, 32 VanguardAttack, 33 CenterUnitAttackNum, 38 Bind, 39 EntryVanguard, 41 RidePhaseEntryVanguard,
  49 Entry, 50 EntryRearguard, 51 / 52 from drop / deck, 53 / 54 main / battle phase, 55 ReturnHandRearguard, 70 PutSoul,
  71 EitherCardPutSoul, 73 RearguardAttackBattleDriveCheck, 77 EntryFromDeck, 85 EndPhaseSelfCardPutSoul, 86
  BattlePhaseCallFromSoul, 93 OpponentRearguardBind, 94 BackUnitAttackNum, 97 OpponentRearguardLeaveRC. The record WRITERS
  in the exe were not located (history_append has 9 sites, all wrappers); types written from the exe's type names.
- interp.HISTORY_CONDS (data/exe_history_conditions.json) + hist_count: 55 condition kinds mirrored generically (the
  table-driven test HistoryConditions covers each: no record -> off, a matching record -> on, another type / a battle
  record when the query wants "by an ability" -> off; negated kinds the other way).
- Entry-level conditions: the wrapper 0x1402df430 reads entry+0x28 as kind (word) + compare (word +0x2A), count dword
  +0x2C; vgsim passed the dword as the kind (0x10007 etc. = NOT IMPLEMENTED in 43 standard decks). Fixed in
  entry_cond_ok (and the option checks of kind 18).
- inventory after these: rows all 7279 / 14744, std CPU 663 / 1431, vin CPU 324 / 330.

## Next, ranked by what standard CPU decks MEET in play (114 decks x 6 greedy fights, scratch std_unknown.py)

CONT status actions (exe: effect case 0x1402f60dc, action -> status table 0x140802920, eAdditionalKind names in
data/exe_actions.json): 130 GetFriend (251k evaluations, 36 decks), 70 GetIntercept (44), 92 PersonaRideFromHand_NR_AN
(21), 236 TreatSpecifyCard (27), 99 Grade (30), 166 RidedTreatSpecifyCard (15), 19 GetBoost (31), 349 / 69 / 418 / 293 /
86 / 108 / 400 Power variants, 231 CanRideOnlySpecifyNameGrade3, 77 CannotRide, 343 CannotCallSelfVanguardNameNoSub, 376
CannotMoveOtherCircle, 363 AppendStartupAbility, 155 CannotAttacked_R_GradeLE, 158 AttackVanguardFromBCGradeGE.
Conditions: 4 (sub_140127580, 39 decks), 72 (sub_1402ec370, 50), 233 / 224 / 206 / 207 / 126 / 65 / 122 / 121 / 171
(sub_1402e1ed0 with a type), 288 / 139 / 131 (per_card_history), 84, 193 / 194 (sub_1402f0b40), 8, 112, 95, 143, 298,
148 / 93 / 19 / 69 (result list types 0x18 / 0xF / ...), 98, 87, 27, 276, 99, 293, 295, 208, 26, 115.
Then: "call without circle" (a call select vgsim cannot place: 28 decks), actions 77, 24 Imprison, 84 / 149 PutOrderZone,
190 Operation, 74, 348, 200 GetCrest, 143 Sing, 312, 264 Unattach, 118, 6 CounterCharge, 16 FinalRush, 53; costs 33 / 18.

## Then (same evening)

- Action 130 = status 62 GetFriend ("Friends", DZ-LBT01 Friend): CONT flag "friend" on the targets (this unit + its column
  partner, zone 0xC000A); condition 84 = a card the selector finds (zone 0 = this unit) has status 0x3E (0x1402ee6c0:
  build_card_query + target_collect + status test 0x140112a30). One CONT reads another's status (Amiicia #1), so
  Game._cont runs a second pass with the first pass's flags visible (cont_flags_during) when any "friend" exists.
- Actions 19 / 70 = statuses 13 GetBoost / 38 GetIntercept: Game.has_skill(uid, SK_BOOST / SK_INTERCEPT) = the card's
  skill or the status (CONT flag or an effect status until its duration ends); boost / intercept legality and the Lua
  host's IsSkill / intercept use it.
- Tests 220 OK (HistoryConditions, Statuses, Skills; every implemented code has a test).
- inventory: rows all 7423 / 14744 (50.3%), std CPU 678 / 1431 (47.4%), vin CPU 324 / 330. In play, the three most-met
  gaps (130: 251k evaluations, 70: 30k, 19: 7k) are gone.

## Open

- "+N power for each X" actions (69 imprisoned, 86 orders in bind, 108 Worlds, 293 dominated attacks, 349 AutoMOD, 400
  Sound Systems, 418 Set orders; all status 1 Power, amount = "for every N", amount2 = the value): the action -> status
  table 0x140802920 is only a dword per action; status_apply 0x1402f9c30 / FightActAppendAdditional have no per-action
  switch and no code compares the action with 0x15D / 0x1A2. The count's code is still to find (try: the effect act
  builder effect_act_build 0x1400ab600, or resolve_number 0x1403175e0 keyed by the action).
- Next in play: CONT 92 PersonaRideFromHand_NR_AN, 236 TreatSpecifyCard (amount = the card id it is also regarded as),
  99 Grade (amount = the grade), 166 RidedTreatSpecifyCard; conditions 4, 72, 233, 288, 206 / 207.

## Later (statuses, conditions, result list, per-X)

- Statuses mirrored (data/exe_status_kinds.json = all 238 eAdditionalKind names from the exe, 0x1407885a8): 99 Grade
  (Game.grade, CONTs off the field now apply: hand / soul / drop / trigger / bind / damage when the ability names that
  zone), 236 TreatSpecifyCard + 166 RidedTreatSpecifyCard (Game.names, filters 1 / 3, persona ride), 92
  PersonaRideFromHand_NR_AN (Game._persona_by_ride), 16 / 218 player statuses FinalRush / FinalBurst (Player.effects).
- Conditions: 4 = fighter status 10 or 111 (0x140127580); 72 = different card names among the selector's cards
  (0x1402ec370 -> 0x140316920); 35 filtered history kinds (exe_cases.filtered_history_conditions: sub_1402e1ed0 = one
  record, filter pairs on the record's card (+0x3C) or its source (+0x20), owner's or opponent's list via
  sub_140126e60); 12 result-list kinds generically (data/exe_result_conditions.json: sub_1402df470(player, type), the
  engine writes result types while a cost / effect runs: Game.result + _res_frame).
- Result types without a located writer (conditions using them stay unmirrored): 10, 0xF (condition 93), 0x10-0x12,
  0x14, 0x15, 0x17, 0x19, 0x1C (reveal: known writer, not wired yet), 0x1D, 0x1F, 0x29-0x2A, 0x2B, 0x2F-0x30.
- "For each X" (status Power etc.): per_x_amount 0x1402f6780 (named in names.txt) switches on the action (cases 32-422,
  data/exe_per_x_cases.txt via exe_cases.dump): query player = the ability's owner, query_add_zone(code), sometimes
  query_add_criterion(kind, value), then the effect's (replace, replace_value) pair (query_filter_pair on effect +0x74)
  and query_count. Zone codes there, matched with the cards' texts: 0x2A and 0xC the order zone (108 Worlds, 400 Sound
  Systems, 418 Set orders, 110 / 274 / 413 criterion 0xB value 3), 0x15 the AutoMOD gauge (349), 0x23 the Prison (69),
  0xA with criterion 9 + query flag +0x682 (86, texts say "order cards in your bind zone"). Not mirrored yet: the
  criterion kinds (query_add_criterion 0x14011bd30) need reading, and vgsim has no gauge / Prison zone.
- Coverage now: rows all 7686 / 14744 (52.1%), std CPU 732 / 1431 (51.2%); tests 228 OK.

## Session 2 (2026-11-07 night, user: "keep working on it")

- Subject-history conditions (24 kinds, exe_cases.subject_history_conditions, data/exe_subject_history_conditions.json):
  sub_1402e1e70(query, compare, count) = history_query, or when count is 0 sub_14014f760 = any matching record; the
  row's subject block copied in as a filter pair. "Same time" types 35 / 36 (query flag 0x40) left out.
- New history writers: 2 PlayOrder, 34 SoulBlast (soul -> drop for a cost), 43 PutOrderZone, 44, 58, 59, 63 Discard,
  74 EnergyBlast, 37 CounterCharge, 90 EnergyCharge.
- Discards (discard_act 0x140331480, previous position hand): 372 this card; 22 during your turn; 363 your other card
  during your turn; 132 / 377 / 79 during your ride / main / battle phase. Fired from Game.move on hand -> drop.
- Ride act 0x14033aee0 (subject = the old vanguard, source = the new one): 85 / 101 rode upon by a grade 2 / 3 unit,
  5, 453 during your battle phase, 173 (grade compare), then 4 for the new one.
- Boost act 0x1400e4820 (the booster, source = the boosted unit): vanguard branch 41, 147 (your card), 164 (grade
  compare), 361 (your own vanguard); rear-guard branch 43, then 57 / 90 behind grade compares (not read); then 54, 7,
  360, 374.
- 38 = FightBtlStartStep with battle number 1, no card: "at the beginning of your battle phase". 23 = a trigger unit
  revealed by your trigger check (FightActPhaseTriggerCheck, "your card" handler on the revealed card).
- Action 6 = FightActCounterCharge on the chosen damage cards (target 0x1B / 0x1C0000).
- CONT durations (duration_active 0x1403186c0, 24 cases on entry +0x7E): 6 = this card is the battle's booster
  (sub_14031a0a0), 5 = the same while the attacker is a vanguard; 3 / 4 / 7+ not read yet.
- Keywords: vgsim gates only active_kind 1 with keywords 26 (LB) and 10; every other keyword with active_kind 0 is a
  label (keyword 20 = the {i:34} icon, 9 Friend, 25 Overcharge, 8 Powerful, ...). Real mechanics vgsim does not have at
  all: overDress / X-overDress (2, 12), Deity Arms (3, 4), Stride Step (16, 31), Hollow (30), DressUp (19), Ritual N
  (22 active 1, 23 active 2), Ace Unit (32, 33), "{i:36}" restrictions (24). These need engine work, not code tables.
- Coverage: rows all 8224 / 14744 (55.8%), std CPU 809 / 1431 (56.5%), vin CPU 324 / 330. Tests 236 OK. Standard and
  vintage greedy fights with --check: 0 errors.
- Next in play: CONT 349 / 69 / 418 (per-X, see "Open"), condition 288 / 139 / 131 (per_card_history = the LAST chosen
  card's own history), 193 / 194 (sub_1402f0b40), 8 (sub_1402f23a0 number), 112 (sub_1402f0d50); CONT 206, 260, 231
  (CanRideOnlySpecifyNameGrade3), 77 (CannotRide), 343, 376, 363.
- Card rules (unconditional CONTs that work in any zone, Game.card_rule): 231 only ridden from a grade 3 card with name
  part N (can_ride), 343 never ridden + called to RC / GC only with a name-part-N vanguard (can_ride / can_call, ride /
  call / guard moves), 376 CannotMoveOtherCircle (relocate / swap refuse), 363 AppendStartupAbility = a granted hidden
  ACT row like 18 / 88. Not done: 206 StrideCostDiscardGrade / 260 reveal-as-two (vgsim has no Stride, reveal costs
  count cards), 77 CannotRide (player status with duration 3, duration 3 not read).
- per_card_history 0x1402f1190 (conditions 31 113 131 139 172 223 232 288 305 311 314 333 338 345): builds the
  selector's cards (build_card_query + target_collect), then sub_1402e2970(ctx, list, query, compare, count); the case
  passes compare / count on the stack (often 0 / 0). Next step: read sub_1402e2970 (which card of the list, how count 0
  is treated), then records need the card instance (add uid to turn_hist records).
- End of round: tests 238 OK; rows all 8270 / 14744 (56.1%), std CPU 810 / 1431 (56.6%), vin CPU 324 / 330; greedy
  fights vintage 290-291 and standard 432-34 with --check: 0 errors.

## Session 3 (2026-11-08, user: "Keep going")

- per_card_history 0x1402f1190 -> sub_1402e2970: the LAST card of the selector's list (zone 0 = this unit); counts the
  matching records' entries about that exact card (live card + version); count 0 = at least one, else ecompare. 14
  kinds (31 113 131 139 172 232 278 288 305 311 314 333 338 345), all "at least one". Records now carry the card
  instance (turn_hist entries (type, cid, flags, source, uid)); history 75 Select is written per chosen card.
- Duration 3 = until end of this fight (D-BT13/014 Lianorn: "{i:35} state until end of this fight").
- {i:35} state = status 145 UnisonDress (card_state_35 0x1401193f0; action 275), conditions 193 / 194; condition 8 =
  number of the selector's cards + status 177 SelfUnitNumSelfMythiarqAbility (action 325: "counted as two" for a
  Mythiarq card's ability; sub_1402f2280); action 77 CannotRide = player status (effect, duration 3) or CONT pflag.
  {i:29} state (card_state_29, condition 112) also needs fighter-level checks tied to overDress: not done.
- ePosition names read from the exe (0x14076b7a8): 1 VC, 2-6 RCs, 7 GC, 8 deck, 9 hand, 10 soul, 11 drop, 12 damage,
  13 trigger, 14 bind, 15 out of game, 16 ride deck, 17 order zone, 18 generation zone, 19 crest, 20 Look, 21 token zone,
  22 fighter, 23 order area, 24 Prison, 25 Scout, 26 energy, 27-34 markers, 35 gauge.
- query_zone_physical 0x14011ef60 (query zone -> ePositions). per_x_amount's zone codes Z use case Z - 1 (checked
  against the cards' texts): 3 rear-guards, 9 soul, 0xA bind, 0xC order zone, 0x15 gauge (AutoMOD), 0x23 Prison, 0x2A
  order zone + Scout + Prison. query_criterion_eval 0x14011cb70: 9 card_unit_kind_is (2 = order), 11 order + card+4
  == v (order kind: 3 = Set), 12 order + card+8 == v (category), 13 trigger type, 2 name. per_x r13d = 2.
- Per-X mirrored (engine.PER_X_EXE): 86 / 304 face-up order cards in your bind zone (query +0x602 face-up), 418 / 110
  / 274 / 413 Set orders in your order zone; "for every N" = amount. Still open: 108 / 400 / 419 (criterion 12, the
  order category), 349 (gauge) and 69 (Prison): vgsim has no gauge / Prison zone; 293 / 240 / 334 (shared case).
- Order category (filter 6: 1 Prison, 2 World, 4 Gem, 6 Meteorite, ...) and unit race (filter 7: 12 Gear Dragon, 20
  Ghost, 41 Dinodragon, ...): not a separate master field; in the master row only the type byte 0x3C separates Worlds
  (10) and Prisons (9), so the game maps type -> category with a table still to find.
- Zone highs 0xA / 0x49 = your order zone; keyword labels (active kind 0) listed in coverage.KEYWORD; CONT 231 / 343
  accepted in the CONT pass (card rules).
- End of session 3: tests 245 OK, rows all 8653 / 14744 (58.7%), std CPU 869 / 1431 (60.7%), vin CPU 325 /
  330; greedy fights vintage + standard with --check: 0 errors.
- Next in play: CONT 349 / 69 (gauge, Prison zones), 206 / 260 (Stride step / reveal cost rules), condition 112
  ({i:29}), 143, 298, 98, 87, CONT 293 / 155, "call without circle" (28 decks), cost 33.

## Session 4 (2026-11-08, user: "keep going")

- Select modes: select_kind_setup 0x140311a50 (case = mode - 1, data/exe_select_mode_cases.txt) gives request kind 0x10
  ("choose a card, then the circle to call it to") for modes 2, 9, 13, 17, 20, 28, 31, 34, 37, 38, 39, 45, 46 (some
  with extra request flags not mirrored). vgsim called these without a circle in 28 standard decks; now CALL_MODES.
- Query filters (query_filter_pair 0x1400b9060, case = filter - 1, data/exe_filter_cases.txt) agree with vgsim's
  numbering; filter 6 = criterion 0xC (an order whose live card +8 = V, the order CATEGORY), filter 7 = criterion 7
  (race: master +0x30 / +0x34 / +0x38 contains V, sub_140049270). Races now loaded (Card.races, cache version 11).
  The category has no master field (only the type byte 0x3C separates a World from a Prison): carddb.ORDER_CATEGORY maps
  type -> category, read off the cards (each filter-6 value's texts name it: 1 Prison, 2 World, 4 Gem, 5 Song, 6
  Meteorite, 7 Arms, 8 Fox Art, 9 Research, 10 Base, 11 Magazine, 12 Cannonball, 13 Cursed Play, 14 Product, 15
  Maelstrom, 16 Calamity, 17 Strategy, 18 Smithy, 19 Arena, 20 Ultimate Skill, 21 Codex, 22 Tiding, 23 Sound System,
  24 Lunarite, 25 Blessing; types 14, 30, 37, 38 unresolved) -> marked "inferred".
- ORDER_TYPES now includes every category type, and every non-Blitz order type except Deity Arms (6) is playable in the
  main phase (before: only types 4 / 8, so Worlds, Prisons, Songs, Products ... never got played); every Set order
  (reminder text) goes to the order zone.
- Per-X 108 / 400 / 419 = order zone + category 2 / 0x17 / 0xF. Zone highs 0xA / 0x49 = your order zone.
- Worlds: condition 25 = every card in your order zone is a World (0x1402e0ea0); 26 / 27 = fighter_has_world 0x1401363a0
  (player status 0x12 Dark Night / 0x13 Abyssal Dark Night); actions 34 / 35 give them from the World CONT (the 1 vs 2+
  Worlds split is from the text: per_x_amount's default case shows no split). Second CONT pass also for these.
- Condition 98 = sum of the grades of the selector's cards <cmp> count (0x1402f1810).
- Costs: cost_type -> pay kind (0x1402ddfb0, data/exe_cost_cases.txt) -> act class table 0x14080b540 ((kind, builder)
  pairs): 1 CounterBlast, 2 SoulBlast, 4 PutSoul, 5 Reveal, 6 Rest, 8 Call, 9 / 0xA / 0x17 Bind, 0xB / 0xC / 0x10 / 0x11
  ReturnDeck, 0xE / 0xF PutDamageZone, 0x12 Scout, 0x13 ReturnHand, 0x14 FaceChange, 0x15 PutRideDeck, 0x16 Removal,
  0x18 Lock, 0x19 EnergyBlast, 0x1A Discard (default). Cost 18 = "pay one of these options" (the following entries carry
  entry condition 18 = option; only payable options are offered, ab_option); cost 33 = FightActRemoval (out of the game).
- End of session 4: tests 251 OK; rows all 9210 / 14744 (62.5%), std CPU 921 / 1431 (64.4%), vin CPU 327 / 330;
  greedy fights vintage + standard with --check: 0 errors.
- Next in play: CONT 349 (AutoMOD gauge zone) / 69 (Prison zone), 260 / 206 (Stride / reveal cost rules), conditions
  143 / 298 / 112 / 87 / 93, CONT 293 / 155 / 309, actions 190 (Operation), 24 (Imprison), 84 (PutOrderZone).

## Session 5 (2026-11-08, user: "we need to finish the rest of them, only 60% isn't all of it")

Remaining at the start: 5534 rows uncovered (3759 by one code). Missing codes: events 378, actions 333, conditions 195,
zone high 95 / low 131, costs 25, select modes 27, durations 21, keywords 14, filters 8, kind 1.

Zone machinery read from the exe (vgsim/exe_zones.py -> data/exe_zone_high.json, exe_query_zones.json, exe_zone_low.txt):
- zone_high_resolve 0x1400b8980: index = high - 1 (byte table 0x1400b8fc4, dword table 0x1400b8eb4); most cases
  `mov edx, Z` then tail-jump into query_add_zone(q, Z, -1). Query zone Z -> ePositions = query_zone_physical case
  Z - 1: 1 your units (VC + RC), 2 VC, 3 rear-guards, 4 GC, 5 hand, 6 deck, 7 drop, 8 damage, 9 soul, 10 bind, 11 ride
  deck, 12 order zone, 13 token, 15 energy, 16 generation zone, 17 crest, 18-24 gauges, 35 Prison, 37 fighter, 39 Scout,
  42 order zone + Scout + Prison. New highs from this: 0xB ride deck, 0xF bind, 0x11 Prison, 0x13 RC + GC, 0x14 RC +
  soul, 0x15 deck + hand, 0x16 drop + bind, 0x2A drop + order zone, 0x2F hand + soul, 0x33 hand + drop, 0x34 hand + RC
  + soul, 0x38 deck + drop, 0x39 soul + damage, 0x3D Scout, 0x45 soul, 0x47 generation zone, 0x48 crest, 0x53 ride deck,
  0x54 hand + soul + drop, 0x59 deck + soul + drop, 0x5A deck + hand + drop, 0x5E RC + drop, 0x60 VC + soul, 0x67 drop +
  damage (face-up flag), 0x71 deck + soul, 0x74 drop + order zone, 0x75 drop + damage, 0x77 RC + bind, 0x7D RC + hand,
  0x7E / 0x83 / 0x91 gauge, 0x90 soul + bind, 0x93 drop + order zone + Scout + Prison, 0x94 drop + bind.
- zone low qualifiers 0x1400b5f50: mostly query flags (q+0x5FC .. +0x641), "opponent's" = sub_140126e60, some criteria.
  query_flag_checks 0x14011ce50: flag -> per-card predicate. Read so far: 0x5FD / 0x5FE stand, 0x5FF rest, 0x602
  face-up, 0x603 face-down, 0x604 front row (position in {1, 3, 4}, sub_140126030), 0x605 back row ({2, 5, 6},
  sub_140125fc0), 0x60F {i:23} state, 0x618 / 0x62D has keyword, 0x619 {i:29} state, 0x61D other than the reference
  card, 0x61F same column as the reference, 0x62C / 0x62F shares a name with the reference, 0x633 locked (card+0x5C bit
  10), 0x636 / 0x638 grade compares. Low -> flags matches vgsim's known lows (7 front, 8 back, 6 other, 4 rest, 0xA
  column, 0xB other in column, 0xE opponent's).

### Session 5, part 2 (same day, after the context reset)

Start 9769 / 14744 rows (66.3%). Read from the exe and mirrored (each with @covers tests):
- **Card type table** 0x1406ad960 (40 rows x (base type, unit kind, sub kind, category)), read by 0x140048bf0 /
  0x140048cf0 / 0x140048d50 and copied to the live card +0 / +4 / +8 by 0x140119600. carddb.TYPE_TABLE replaces the
  inferred category table and the text test for Set orders (alt-art printings drop the reminder text): order kind
  (filter 5, criterion 11) = sub kind 1 normal / 2 blitz / 3 set; category (filter 6, criterion 0xC); types 13 -> 3,
  14 / 24 -> 8 Fox Art, 26 / 30 -> 16 Calamity, 37 -> 23 Sound System, 38 -> 24 Lunarite, 31 = set order, no category.
  Card.order_kind; is_set_order, filter 5, lua_ai order kind and the playable-order test use it.
- **Action 84 FightActPutOrderZone** (execute sub_1400ef020): events 13 / 163 this card, 20 a World, 151 not from the
  drop zone, 380 / 170 / 275 your card, 143 the Set order played from hand, 262 this card during your turn, 461 outside
  the battle phase (Game._order_zone_events, from Game.move to the order zone).
- **Action 190 FightActOperation** (0x1400ec0e0): 182 your card, 183 this card, 312 (fire_event_source), and for a
  Product (order category 14) 274 with the SOURCE as the event card + history 21 OperateSelfProduct (Game.operate).
- **"By your vanguard's ability" events** (dispatcher case 0x1402d58ff; 312 = 0x1402d63c5 + your battle phase): the
  event card is this card, the running effect's source (trigger_effect_source_check, a global) is your card on VC, and
  the trigger's filter / grade read the source (subject_this_card 0x1402d7920 gets the source as its filter card).
  Fire sites: 31 / 152 chosen (AbilityActivate), 399 chosen by an original ACT, 48 / 373 put into soul from RC, 356 put
  into soul, 69 / 245 stand, 202 / 301 retired, 122 retired for a cost, 131 discarded for a cost, 385 soul blasted for
  a cost. Every event fired with fire_event_source has its filter / grade on the source (engine.SOURCE_FIRED).
- **Dispatcher case groups applied generically** from data/exe_events.json: 0x1402d52d6 + 0x1402d5cad + 0x1402d57eb =
  this card (SELF_EVENTS); 0x1402d5404 + 0x1402d5ceb = your OTHER card; 0x1402d5386 = your opponent's card; 0x1402d583e
  / 0x1402d58b6 / 0x1402d57eb = the running effect's source is your card; 0x1402d5ae1 = the source is on VC;
  0x1402d545c = column + other; 0x1402d5418 / 0x1402d54e5 = column + your card.
- **Statuses** (action -> status table 0x140802920): 54 status 26 intercept from the back row, 93 status 52 a
  rear-guard attacker drive checks, 118 status 58 cannot be retired by the opponent's effects, 46 player status 22
  hand guardians only N or more at once (target low 0xE = the opponent), 187 / 188 critical / drive become N, 240
  power + amount2 per `amount` grades of select 0's last card (per_x second switch case 0x1402f7a5a), 246 status 124
  "this card becomes / is regarded as <card>" (a card rule in the zone its header names, Game.names).
- **attack_declared_events 0x1400cdad0**: the whole list (15 / 374 both players, 302, 25 / 150 / 178 / 50 / 452 for a
  vanguard, 62 / 83 for a rear-guard, 36 / 55 grade 0, 86 back row, 358 / 286 / 381 / 455 back center, 118 boosted
  (booster as filter card), 149 / 278 not boosted, 63 / 46 / 434). ecompare 0x1402c8220 modes: 0 always, 1 >=, 2 <=,
  3 >, 4 <, 5 ==, 6 !=. Position predicates: 0x140126030 front row {VC, FL, FR}, 0x140125fc0 back row {BC, BL, BR},
  0x140126010 center column {VC, BC}.
- **RC-placed events sub_140315350** ([card+0x12] previous position, +0x10 circle): 45 more events by origin (hand /
  drop / soul / bind / deck / order zone), circle, turn, phase and effect source (Game._rc_placed_events). Not
  mirrored yet: 44 (from Prison), 73, 180, 168 / 405 / 139 / 205 / 232 (record_in_zone), 291, 451 / 351 / 425 / 112 /
  327 (dispatcher helpers unread), 420 / 340 (placed by this unit / from deck this turn).
- Not mirrored on purpose: 141 CannotPlayBlitzFromHand (vgsim plays no Blitz orders yet: mechanic gap).
- After this part: tests 265 OK; rows all 10549 / 14744 (71.5%), std CPU 1037 / 1431, vin CPU 328 / 330; greedy fights
  vintage 290-291 + standard 432-34 with --check and lua-lua standard: 0 errors.
- (continued) **vanguard_placed_events 0x140315b80**: 145 / 184 (the OLD vanguard as event card, grade compare on it),
  282 (filter / grade on the old vanguard), 277 (from a {i:35} unit), 42, 321, 379, 404, 371, 82, 426, 341, 116, 159.
- **close_step_events 0x1400cffd0** (Game._close_events): 130 / 357 / 221 / 318 rear-guard attacker, 129 / 158
  vanguard attacker, per attacked unit 37 / 123 / 167 (hit) / 49 / 290 / 304 (not hit, opponent) / 305 (not hit,
  attacker on VC: vgsim fired it always before) / 417 / 299, per booster 121 / 160 / 21, boosted 107 / 347.
- **Play order** (sub_1403243a0): 72, 349 (your turn), 98 / 236 (normal order). **PutSoul** (sub_140335670): 48 /
  373 / 356 / 191 / 403 / 138 / 222 / 281 / 427 by an effect, 331 / 201 / 259 from RC, 264 from RC or hand, 203 from
  RC or deck, 212 / 368 from the deck. **445** "this unit leaves the RC" from every leaving act (10 fire sites).
- **CONT durations** (duration_active 0x1403186c0 high word): 2 = attacker (as 1), 7 = attacker while boosted
  (sub_14031a160), 10 = opponent's turn not in the end phase. Effect durations 5 / 6 / 7 and highs 3, 4, 11-23 unread.
- **Conditions** 49 (grade vs the opponent's same selector card), 85 (only clan N), 86 (attacks this turn, history
  0x1B per card), 100 (different grades), 152 (your battle phase), 161 (marker on this circle), 282 (a revealed card
  passes the subject pair).
- **Action 318** status 174 "this card is only from <<clan>>" (Game.only_clan, on demand in any zone); **zone lows**
  0x96 face down (ride deck) + grade, 0x53 only one clan, 0x90 face up + same name as this card, 0x32 other Friends.
- **Prison**: Player.prison holds the opponent's imprisoned cards (ePosition 24, zone high 0x11); action 24
  FightActImprison only with a Prison (order category 1) in the imprisoner's order zone, result type 5 (conditions
  48 / 230). Game.validate accepts the opponent's cards in a prison list.
- **Zone highs** 0x3B the unit this ability rode, 0x61 the cards soul blasted for this cost, 0x7F the cards this
  ability chose (inferred from the rows: the resolver's default case, no zone). **Select mode 27** = different names.
- Notes: in-game texts lose the minus sign of drive changes ("gets drive 1" = action 23 amount -1): vgsim keeps the
  row's signed amount. resolve_number 0x1403175e0 (amounts 99-122 = computed numbers) is used by 10 effect rows only:
  not mirrored yet.
- Now: tests 275 OK; rows all 11253 / 14744 (76.3%), std CPU 1082 / 1431, vin CPU 328 / 330; fights 0 errors.
- (continued) **Per attacked unit** at attack declaration: 93 (grade >= 3), 375 (vanguard attacker, grade on the
  attacked unit), vanguard attacked: 65, 84 / 248 (rear-guard / back row attacker), 370 (not boosted), 267, and to the
  defender 59 / 244 / 339 (by a rear-guard); every attacked unit: 398, 111, 100 (vgsim fired 100 only for a vanguard
  before). 68 = placed on RC during your main phase (sub_140315350, edx set before the branch), 76 = stood by your
  card's ability, 397 = retired during your battle phase, 134 = boosts (grade on the boosted unit).
- **Mod-engine conditions** from upstream engine/vgdd2_engine.c: 1000 / 1001 this turn's history (subject = type,
  subject_value = flags, +0x10000000 = your vanguard's name), 1009 / 1010 Stray Garden (action 445 = player status
  495), 1011 your turn.
- **Actions** 164 FightActRemoval (removed from the game), 182 FightActExchange (this unit and the target swap),
  45 / 367 power per card in your soul (per_x query zone 9); zone high 0x36 = VC (query zone 14).
- End of this part: tests 277 OK; rows all 11497 / 14744 (78.0%), std CPU 1099 / 1431 (76.8%), vin CPU 328 / 330;
  fights vintage 290-291 / standard 432-34 greedy and lua-lua with --check: 0 errors.
- Biggest left (single blockers, all cards): keyword 19 DressUp (28), select mode 3 "choose a column" (17), zone low
  0x58 (16), condition 208 (16), events 154 / 65-family / 186 / 206 / 244, zone lows 0x7F / 0x12 / 0x5 / 0x38 / 0x6D,
  conditions 1009-family / 115 / 247 / 89 / 93 / 231 / 99 / 178 / 170 / 298, cost 35, action 156, select modes 15 /
  20, then the mechanics vgsim lacks: overDress / XoverDress, Arms, Stride Step (G zone), gauges, Ritual, Blitz
  orders in the guard step, resolve_number 99-122.

### Session 6 (2026-11-08, user: "Keep going")

- **vgsim/exe_perx.py** (-> data/exe_perx_auto.json): decodes per_x_amount's plain cases (query zone + player + query
  flags + query criteria, formula count / amount * amount2). 45 power actions decoded; it reproduces every one decoded
  by hand before (86, 108, 110, 418, 419 ...). engine.PERX_AUTO loads the ones vgsim can count (30 new codes): query
  zones 1 units, 3 rear-guards, 7 drop, 8 damage, 9 soul, 10 bind, 12 order zone, 14 VC, 35 Prison, 42 order zone +
  Prison (+ Scout); criteria (query_criterion_eval 0x14011cb70) 1 grade (0x140125570: ecompare 1-6, 7 even, 8 odd), 6
  clan, 9 unit kind, 11 order kind, 12 category, 13 trigger type; flags 0x5fe stand, 0x5ff rest, 0x602 face up, 0x603
  face down, 0x614 Friend, 0x61d other than this card. Generation zone / gauges are left out (no vgsim zone).
- **vgsim/exe_dispatch.py** (-> data/exe_event_gates.json): the trigger dispatcher's turn / phase gates. A case is
  [event card != null] + turn test (holder owner vs game+0x33d8) + optional phase test (game+0x33e0) + a jump to a base
  rule (0x1402d52d6 this, 52f0 yours, 5404 other, 5386 opponent's). 52 gates decoded; engine.EVENT_GATES applies them
  in _trigger_check for every event. Hand-read: 0x1402d61f1 / 61b4 (348 / 191 / 367 / 403: your turn, source yours,
  this card), 6408 (362: your turn, source, your card), 572e (240 ...: the holder is the running effect's source).
- **Act event lists**: FightActRetreat sub_1403389e0 (71 / 88 / 89 / 108 / 329 / 415 / 332, by an effect 199 / 188 /
  396 / 96, cost 34), FightActStand sub_14033db90 (by an ability 33 / 95 / 125 / 181 / 235 / 293 rear-guard; always 194
  / 78 / 460 / 297), discard_act (280 / 384 / 348 by an ability, 353 / 362 / 106 / 386), FightActBind sub_1400e34e0
  (407 / 431 / 440 by your vanguard, 240 / 320 / 464 from RC, 128, 334, 382 / 450), FightActCall sub_140330640 (200 /
  324 / 444: called onto an RC with a unit; fired before the old unit is retired), FightActPhaseTriggerCheck
  0x1400cb040 (23 / 225 / 104 / 32 on DRIVE checks only: vgsim fired 23 on damage checks too before).
- Tools (scratchpad): fireops.py (each fire with its player / card / source operands), ev_groups.py (missing events
  grouped by the exe function that fires them), perx_scan.py.
- (session 6, continued) FightActPutDrop sub_140333bb0 from the order zone: 208 / 75 / 313. soul_blast_act: event
  value = the NUMBER of cards blasted (event_core_walk) for 148 / 206 / 462 (the trigger's grade field compares it:
  engine.COUNT_EVENTS), 211 per trigger unit. FightActPutOrderZone writes results 0xA (each card) and 0xF (from the
  hand): conditions 93 (result 0xF) and 178 (count of 0xA). Result-count kinds (sub_1402df4e0(player, type, count,
  compare)): 51 6, 61 0x24, 110 0x1A, 116 0x11, 133 0x14, 163 8, 178 0xA, 227 0x1F, 235 0xE; mirrored where the type is
  written per card (8, 0x24, 0xA, 0xE). Condition 204 = orders played this turn (fighter +0x9a10), 115 = all different
  names (inferred from the rows).
- Zone lows 4 / 5 rest / stand, 0x12 the opponent's in this unit's column (q+0x61f), 0x38 back row + grade, 0x6D the
  opponent's face up, 0x58 without keyword 17 (q+0x62d) + grade; query flag 0x618 = no Sentinel (keyword 1), 0x62d =
  without keyword 17.
- Statuses: 72 GetTripleDrive (base drive 3), 63 CannotBoost, 79 CannotAttackVanguard, 298 CannotRetreat (by card
  effects), 300 LostAutoAbility, 197 LostContAbility (from effects); player statuses (engine.PLAYER_STATUS_ACTIONS,
  Game.pstatus) 292 CannotNormalRide, 74 guardians grade >= N, 144 no Sentinels to GC, 140 no normal units to GC,
  344 CannotPlayOrder, 202 no ride of grade >= N passing the pair; 191 CannotPlay (card rule).
- Now: tests 291 OK; rows all 11877 / 14744 (80.6%), std CPU 1141 / 1431 (79.7%), vin CPU 328 / 330; fights 0 errors.
  2106 uncovered rows miss exactly one code (about 900 codes in all). The next big blocks are mechanics: overDress
  ({i:23}: 170 uncovered rows on its cards; select mode 0 dress rows, event 154 "becomes originalDress", zone high
  0x50 = query zone 44 positions 28-32 (originalDress zones), keywords 2 / 12, actions 81 / 66 / 510), Stride Step
  (G zone, keywords 31 / 16, costs 27 / 31, ability kind 8), gauges, Arms (action 115), Blitz orders.

### Session 7 (2026-11-08, user: "Keep going") -- overDress

- **overDress / XoverDress mirrored.** Keyword 2 = overDress ({i:23}): its CONT row's selects (mode 0 = a target
  definition, no prompt) list the units it may stack on, any one of them; keyword 12 = XoverDress ({i:29}): one
  distinct unit per select (mode 33 = `per` or more with different names). Player.dress holds originalDress cards,
  each one's pos = its outerDress unit (so circle moves need nothing). Main phase moves ("overdress", card, unit) /
  ("xoverdress", card, units) next to the calls (Game.dress_moves); Game.overdress: the targets become originalDress
  (FightActAppendDressOwner sub_14032d200, event 154 each), the card is called onto the first target's circle (the
  placement events of a call from hand) and gets the {i:23} / {i:29} state (statuses state23 / state29 =
  card_state_23 0x140118fb0 / card_state_29 0x140119550); XoverDress fires 153. A unit leaving the field takes its
  originalDress to the SAME zone (AppendCard's originalDress loop 0x14032c8fd, per the engine source dzbt11_e4.c),
  or to the drop with mod status 514 (action 510: bit 1 not to the drop, bit 2 deck / bind). Greedy players overDress
  whenever they can. Smoke over all 34 overDress / XoverDress cards: 0 failures.
- Codes: conditions 2 / 3 (one exe case: the selector's last card, or this card, is in the {i:23} state) and 112
  ({i:29}), zone lows 0x1E / 0x40 ({i:23} / {i:29} state), zone highs 0x10 (this unit's originalDress, query zone 34)
  and 0x42 / 0x68 (this card's outerDress, query zone 40), actions 81 (make originalDress), 66 (overDress by an effect;
  its Arms use is not mirrored), 510 / 512 (mod engine), events 8 / 185 ({i:23} / {i:29} unit attacks a vanguard),
  224, 271, 153, 154. CONT rows of originalDress cards apply (zone-less CONT works in the dress zone: "this card's
  outerDress get ...").
- Mod-engine conditions from upstream engine/*.c: 1002 / 1003 phase, 1004 / 1005 this card's history, 1019 cards paid
  for this cost, 1022 your end phase, 1025 history with the filters on the SOURCE card, 1102 / 1103 this card's latest
  record, 1124 option picked. Fix: condition 1000's filter pairs now go to hist_count as (block, filter, value).
- Infinity Eyes markers (zone high 0x50 = query zone 44, conditions 292-295, ~42 rows) are placed only by Levidras's
  hard-coded ability (no rows): left until that ability is mirrored.
- Now: tests 296 OK; rows all 12054 / 14744 (81.8%), std CPU 1154 / 1431 (80.6%), vin CPU 328 / 330; fights 0 errors.
  Remaining by mechanic (uncovered rows whose text names it): Stride / G zone ~216, Arms ~123, markers ~107, gauges
  ~87, Ritual ~64, DressUp ~60, Blitz ~53.

### Session 8 (2026-11-08, user: "can u finsh the rest?") -- keyword gates, Stride Step, long tail

- **Keyword gates per the exe switch 0x140319200** (FightTableAbility vf 0xa0 -> 0x1403191f0): 2 / 12 / 33 never
  (overDress rows), 15 / 16 / 31 / 29 Generation Break 1 / 2 / 3 / value (0x140169670: face-up G units in the G zone,
  + 1 while the vanguard is a G unit), 22 Ritual (kind 1: grade 1 cards in the drop >= value, 0x14016a1d0), 23 (kind 2:
  GB value + Ritual extra), 5 / 6 all face-up bind cards odd / even grades, 20 / 32 once per fight (fighter +0x9a2c /
  +0x9a30), 26 Limit Break, 10 {i:27}; the rest open. coverage.KEYWORD follows it.
- **Stride Step** (rules 6.5 / 6.6 / 9.8 / 18.6): phase "stride_step" after the ride step; only with player status
  CanStride (action 201) and both vanguards grade 3+ (or yours at the start of the turn). Ability kind 8 = the stride
  skill: its cost (cost 27 = discard cards whose grades total >= N; action 206 counts a card as grade 3) or option 1;
  the G unit goes on VC face up, the vanguard becomes its heart (zone "heart"; name + power from the heart: a G unit's
  negative power = heart + (-power - 1)), history 69, events 1 / 119 / 230 + the VC placement events, 186 / 300 for a
  G unit (FightActStride 0x1400f5550), 187 per discarded card. End phase: the G unit returns to the G zone face up.
  Costs 28 (turn a G-zone card face up) and 31 (put cards that were in the ride deck into the ride deck face up), zone
  low 0x5B (a card that was in the ride deck, q+0x62e).
- **Choosers**: a select with chooser 1 is the OPPONENT's query (select_cands flips the player; zone low 0x18 then
  changes nothing): Corner Citrus 0x60001 "from their drop", D-BT06/045 0x11000e = your Prison. vgsim had the
  opponent pick from your side before.
- Select mode 3 = choose a column (select_kind_setup case 2: request kind 0x13 + flag 0x281; the options come with the
  column covering the most cards first); zone lows 0x22 / 0x3F read it (0x3F = the other player's, zone_low kind 63).
  Action 176 = FightActMoveGuardian (the rear-guard moves to GC and guards the attacked unit; both GCs retire at the
  end of the battle).
- Conditions: 77 (the query's last card, or this card, is a unit on RC: sub_1401190b0), 89 / 91 (critical / base
  critical <cmp> count, sub_1402ec570), 90 (a critical status whose source is not a trigger, sub_1402eed30: trigger
  criticals are now stat "crit_t"), 327 (persona ride icon), result-list conditions written inline in the dispatcher
  (208 CounterBlast, 242 not chosen, 261 CounterCharge, 284 / 336 SoulBlast, 328 EnergyBlast; 202 / 264 a trigger
  unit soul charged / discarded, pair (4, 2)).
- Zone lows 0x42 (a different name from your vanguard + grade, query_add_same_name mode 3), 0x9B (persona ride icon
  q+0x62a + face down), 0xF1 (mod engine: only while your vanguard has a clan icon).
- Events 272 / 284 (a card discarded for the ride deck's cost; 272 when riding a grade 3: FightActPhaseUseRideDeck
  0x1400dcc10). Player statuses 76 NotPayRideDeckCost (action 156: that card rides from the ride deck with no
  discard; AIs take the free ride) and 77 NextDecreasePayCB (action 157, used up by the CB it reduced); unit status 97
  (action 195: its printed AUTO abilities cost CB less). Action 502 + dynamic number 160 (dzbt11_e3.c: a choice of
  several options; condition 1124 reads the remembered list).
- **target_collect 0x1400b2790** (the effect / select zone highs that are not query zones): a case "mov eax, T; jmp
  0x1400b33fd" = this ability's result-list cards of type T (interp.RESULT_HIGHS: 0x31 call, 0x35 soul charge, 0x3E
  boost, 0x44 moved to GC, 0x57 stand, 0x5C unlock). Others mirrored: 0x76 (your vanguard + its heart), 0x4A (cards on
  the RCs a select mode 0x15 chose), 0x2C (the attacking unit), 0x69 (GC + front row), 0x52 / 0x72 (chosen / event
  card + this card / unit), 0x73 (drop), 0x79 (the boosted unit ONLY on RC: record_in_zone 2 -- vgsim returned the
  vanguard, so DZ-BT10/029 Barwell bounced it and 4 generated DZ-BT10 decks crashed with "no vanguard").
- **Blitz orders** are played now: the defending player may play one from hand in the guard step (10.5.1.2.5; order
  limit, grade; Game.play_order shared with the main phase), status 220 CannotPlayBlitzFromHand (action 141) stops it,
  condition 221 = a blitz order this battle. Order limits reset for BOTH players each turn (they reset only for the
  turn player before); status 117 TotalCanOrderPlay (action 233) raises the limit. The greedy guard plays a blitz order
  first when 10000+ is needed. Player.crest is a flag, so zone lists skip non-list attributes (zone 0x48 crashed).
- Also: FightActBoost (action 165: units with Boost boost the attacker too, Battle.extra_boosters), FightActFaceChange
  (142), costs 24 (SB with different grades), 35 (bind face down), 48 (retire one or more, up to N); actions 168 (power
  to N), 203 (ChangeBasePower, CONT + effect), 47 / 225 (per originalDress / per marker: per_x second switch
  0x1402f777d / 0x1402f7ebc); conditions 12, 77, 89-91, 143 (Final Burst), 183 (on GC), 196 / 197 (the opponent's
  vanguard placed by an ability, history 0x27 on the opponent), 327; zone lows 0x15 / 0x78 (both players), 0x36, 0x39,
  0x5C, 0x64 / 0x65 (locked) on more highs; select modes 15 (same name) and 20 (different grades); events 135 / 136 /
  179 (placed on VC by a keyword 11 ability).
- Checks: tests OK (~330); fights vintage 290-291 / standard 432-34 greedy and lua with --check 0 errors; hunt over all
  783 standard decks x4: 0 crashes after the 0x79 fix.
- **Now: rows all 12718 / 14744 (86.3%), std CPU 1218 / 1431 (85.1%), vin CPU 328 / 330.** 1688 uncovered rows miss
  one code, 272 two, 76 three or more.
- Left (biggest first; why): Infinity Eyes markers (zone high 0x50, conditions 292-295, 42 rows: placed only by
  Levidras's hard-coded ability, needs markers as cards with owner + side), status 196 InterceptNotActivateAutoAbility
  (354) with zone low 0x8c (q+0x63c list check), Arms (action 115, zone highs 0x12 / 0x27 / 0x62), Scout (169, zone
  0x3D has no list), gauges (222 / 223 / 366, zone 0x88), same-time SB / EB conditions (103 / 137 / 158 / 247: the
  history value + query flag 0x40 not read yet), result type 0x2B (condition 191: no writer found), condition 99 (master
  +0x6C needs a carddb field), DressUp (filter 32), events 378 / 408 (FightActCall's per-pair loop not read), zone lows
  0x7F / 0x28 / 0x29 (list-building cases), conditions 298 / 124 / 231 / 170 / 177, actions 389 / 212 / 454.
- From the BT16 session's hand-over (codes it had only in bt16_mirror.py): event 310 (FightRidePhase fires it to the
  opponent after event 9, 0x1400dd4c4), CONT action 292 on a card (PR/0092: that card cannot be normal ridden), action
  296 (per_x 0x1402f71ca: per card with name part 0x72 in soul). Told that session to drop its 310 / 203 / duration 6
  copies from bt16_mirror.py. Not done: CONT action 121 (status 61 CanAtkSameVerticalOpponentBC). Rows 12722 / 14744.

### Session 9 (2026-11-08, user: "yes" = add Arms, then train Tristen's standard deck only)

- **Attach mirrored (rules 6.9, 9.11.6, 13.12):** action 263 = FightActAttach (attach_effect 0x1402f9ff0, flags 0x280:
  the card keeps its stand / rest state): your rear-guards go to the vanguard's circle as attached units (Player.attached,
  pos = the vanguard uid). The vanguard gets their power (6.9.3.5) and every ability (6.9.3.4: abilities_of + AUTO
  triggers); the attached units cannot attack or be attacked and their own abilities do not work. Action 264 =
  FightActUnattach (unattach_update 0x1400e2ff0): the chosen attached unit to the chosen open RC as {STAND} (select mode
  7 over a zone = pick the card, then the circle). End phase: attached units to RCs at rest (an open one first, else the
  weakest rear-guard is retired). A vanguard leaving VC (move, ride, stride) sends its attached units to RCs (13.12).
  Zone highs 0x62 (attached to this unit) / 0x78 (attached to your vanguard). Actions 37 / 38 (double power / critical,
  Eldobreath's over trigger text).
- Fix: a select skipped by its entry condition now leaves its slot empty (Fire Regalis #3 step 4 "called" the revealed
  card with no circle when its grade test failed).
- Tristen's deck (standard 294 Grand Arms, Silhouette): 33 / 33 rows covered; greedy mirror 100 fights + lua fights with
  --check: 0 errors. Standard CPU decks: 248 Greedon Masques 21 / 26, 249 Alestiel 25 / 33, 295 Shojodoji 30 / 32.
