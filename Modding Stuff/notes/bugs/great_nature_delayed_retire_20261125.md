> **PARKED 2026-11-25 (user: "we will come back to that")**: waiting for the before/after Legion test (Rabbit's ACT before
> and after Tester Fox Legions, plus retail Intelli-mouse BT02/080 while in Legion) and the tester's vgdd2_engine.log.
> Rows match retail and his package; no engine code path found; vgsim passes with and without Legion. Report 2
> (Barbtruc text) is done in source and rides in with the next add-on build.

# Great Nature "+X, retire at the end of the turn" not retiring (bug-desk, 2026-11-25)

Source: a tester's report on the Discord bug channel (NOT the user's own game; user 2026-11-25). Cards shown:
Telescope Rabbit BT13/101 (id 14931) and Magic Scientist, Tester Fox PR/0140 (id 32070). "+4000 lands, the retire never
happens." Status: **IN PROGRESS, root cause NOT found yet. Nothing changed, built or installed.**

## Conditions (review bug reports first)
- BT13/101 #1 ACT RC [CB1 & REST this unit]: one of your Great Nature RGs +4000 EOT; 65 on THIS unit (0x210000) schedules
  #2 (event 35, retire 0x860000). The status is held by the Rabbit, not by the chosen unit.
- PR/0140 #2 AUTO VC, attacks a vanguard: one of your RGs, you may +4000; 65 on THIS unit schedules #3 (event 35, retire
  0x860000). Held by Tester Fox on VC.

## Checked so far
1. Rows as installed match the retail rows they copy, word for word (raw 7144-byte diff), in all three installs: I:\Dear Days 2 Author
   (DZ-BT12.3.2 + 1.8.25-T, vgsim VGSIM_POOL=author), the testers' DZ-BT12.3.1 + 1.8.25, and our source. Only differences:
   card id / row index, `amount` (2 / 3), Rabbit's extra CB cost (REST moved to cost[1]), Fox's select (0x30001, no clan
   filter) and circle (VC only). Ids in the installs are 32070 / 32071 (vgsim's plain cache still has the old 30070).
2. `amount` > index+1 alone is not the cause: retail has scheduler #1 -> #2 (BT07/001, BT07/002, BT07/028, BT08/020) and
   BT09/013 #0 -> #2 (same table, BT09, as both cards). The ability table / base is irrelevant (rows found by card id).
3. exe target 0x86 (target_collect case 0x1400b44a4): `[ctx+8]` = this ability's slot in the fight's 512-slot ability pool
   (mgr+0x108 + slot*0x320, 0x1402f3380); when `[ctx+0x18]` is set (a derived / delayed ability) the key is `[ctx+0x40]` =
   the PARENT ability's slot; it walks event history type 0x4b for that key and intersects with the ability object's list
   at +0x70. So 0x86 = "cards the scheduling ability object chose": no card id / row number in it.
4. Status walk 0x140118e30: a card's statuses (live+0x18 -> +0x74 count, +0x80 entries 0x2b8) carry an ability handle at
   +0x58 (mgr lookup 0x1402f3330): the delayed ability object is made when 65 runs and referenced by the status on the
   holder. If the holder leaves its zone the status (and the retire) goes with it: retail behaviour, vgsim already models
   it (engine.py _fire_delayed "delayed row held by a card that moved since: not run (as the game)").
5. Author's engine hook "ability pool: row lookup (empty mod rows)" (abilitypool.c) only drops kind-1 rows with no steps;
   these hidden rows are kind 0 with one step: not affected. No "all 512 ability slots" line in either engine log on I:.

## Update (commander, 2026-11-25): the WHOLE effect never fired (no +4000 either)
Static checks, all normal: Rabbit's ACT = kind 3 circle RC, costs CB1 (zone 0, cost 0x10001 = retail BT02/057#0) + REST
this unit (= retail BT02/080#0); select 0x30001 clan 24 (Rabbit is clan 24). Fox #2 = kind 2 VC event 12 (attacks a VG),
flags 0x10000 (optional, as retail BT07/003#0; the activate prompt is not a choice-table row), select 0x30001 any RG
(retail Intelli-mouse uses the same zone). ability_table / base: rows are found by (card id, index) in one flat list
(lookup 0x1402f42f0), the table is irrelevant; base BT09/091 / BT09/013 only give type / set number / layout.
Not explainable from the data. Candidates that fit "the card has no abilities at all": (a) the fight's 512-slot ability
pool full (abilitypool.c logs "ability pool: all 512 ability slots of this fight are in use"; the CPU side is made
first, so the player's last cards lose theirs); (b) a CPU-side report (costed abilities are off unless the AI script
turns them on; the card needs DeckCardTbl / ComPrioList / UniquePrioList rows). Asked the commander for the tester's raw
report, side (player / CPU), pack and vgdd2_engine.log.

## Update 2 (commander): his package ALONE, cost paid, then nothing (no +4000, no retire)
Field (screenshots): Tester Fox on VC IN LEGION with Researcher Fox; Rabbit + a grade 1 on the back row; front RCs empty.
- His clean DZ-BT12.3.2 specs (`_clean_base_DZ-BT12.3.2/data/cards`) = our sets/ source, row for row (only his stats
  write nation/clan as names). Installed pool: all 451 Zoo cards clan 23/24/25 (Rabbit 24), so the clan filter matches.
- Target 0x1b0001 (+4000) is not a record index: retail uses it with one CB (BT02/039, BT07/028) and two costs (BT02/011).
- [CB1, REST this unit] ACT = retail D-BT07/023 / D-SS01/025. Select low 1 includes this unit (low 6 = other).
- vgsim probe on that field (scratchpad probe_field.py, VGSIM_POOL=author, no Legion): ACT offered, CB1 + rest paid,
  select offers Rabbit and the grade 1, +4000 lands, retired at the end of the turn, for both targets.
- **Lead**: the only thing the field has that vgsim's probe and the retail cards' usual play do not is an ACTIVE D-Legion.
  Both failing effects select "one of your rear-guards" (zone 0x30001) while the vanguard is in Legion; the D-Legion engine
  changes rear-guard queries (attached mate flag 0x2000 excluded from is-rear-guard, zone tags in selector-built queries).
  Unproven: no Legion fight with these cards in any engine log on this PC. Deciding test in game (user, his package):
  Rabbit's ACT once BEFORE Fox Legions and once after, and one retail "choose one of your rear-guards" card (e.g.
  Intelli-mouse BT02/080) while in Legion. Works before / fails after = engine (his D-Legion code), not the rows.

## Update 3: Legion code read, vgsim with Legion. NO code path found
Read our engine (mods/shared/native/donor_bt10_111 = his legion code from the FC02 PR) for anything that changes rear-guard
queries while the VC is in Legion:
- legion.c: only event 483 / cond 1093 / event 908 / cond 1066. No query, select or chooser code.
- vgdd2_engine.c D-Legion: is_rearguard_hook (0x14011a2a0) only returns 1 for the PENDING mate during its own attach act
  (adds a card, never removes one); zonematch_hook (0x14011bee0) rewrites only zone 2 entries tagged DL_ZONE_MARK (VC ->
  zone 1 for the mate), zone 3 untouched; any_match_hook tags VC zones only; status_value_hook only status 141.
- legionname.c: names for zone lows 0x2E / 0x46 only. legiondrive.c: drive only. markers.c qlist_guard: skips a card only
  when a query list is full, and logs "card query: result list full" (not in any log here).
So nothing in the engine empties or skips a zone 0x30001 select because of a Legion.
vgsim models Legion (Game.legion: the mate in its own "legion" zone, not on an RC). Screenshot field WITH Legion (Researcher
Fox the mate, scratchpad probe_field_legion.py, VGSIM_POOL=author): Rabbit's ACT offered, select Rabbit / the grade 1,
+4000, retired at the end of the turn: same as without Legion. No red test written: nothing yet says what the game does
differently, and a red test on a guess would encode the guess.
The Legion lead stays the user's before/after test; if Legion does NOT matter, the next suspects are outside the rows:
the tester's own install (which package, the engine log), or the report itself (which unit was chosen, which turn).

## Report 2: G-BT03/029 Ascendant Liberator, Barbtruc (DONE in source, not built)
The row (Super 5466) triggers on "placed on RC FROM YOUR DECK" = JP 「山札から(R)に登場した時」; the EN print drops it.
Kept the row; EN text now "When this unit is placed on {RC} from your deck, you may pay the cost. ..." in
sets/g_bt03_sovereign_star_dragon/cards/gold_paladin/G-BT03_029_ascendant_liberator_barbtruc.json, and as an EN_FIXES pair
in that set's _data/fix_texts.py (so a re-run keeps it). Scan of every G set (sets/g_*/cards: JP 山札から{RC|VC}に登場 more
often than EN "from your deck"): Barbtruc is the only one. Ship: the add-on reads sets/*/cards, so the next
make_tester_addon build (Tristen's -T and the testers' zip) carries it; no set rebuild needed for the text. Not built yet.

## Open
- Need the tester's report text / screenshots: was the holder (Rabbit / Tester Fox) still on its circle at the end of
  the turn? Typical Great Nature turn: one delayed retire retires another card that holds a second delayed retire (e.g.
  Fox's retire hits the Rabbit), so the Rabbit's retire is lost with it. That is the game's own limit (retail too), not a
  row bug. A fix would be the "action 909 + always-on row with condition 1069" shape (Gadriel) so the retire does not depend
  on the holder staying.
