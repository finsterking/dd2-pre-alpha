# vgsim + the exe: plan (2026-11-09, rewritten after the user's rule: NO game launches for testing)

User: "i want it all to be done in vgsim ... the only time i want the real game to boot is final testing and playing it!"
So the exe is used as a FILE: vgsim runs pieces of its code in Unicorn (vgsim/oracle.py, already does the zone-low grade table)
and compares the exe's answer with its own for every row of every mod card. No game, no AI, no player.

Dropped: in-game autoplay for card tests (the CPU AI only plays cards in its table), game logs from the user's fights.

## 1. Exe filter check (first, smallest)
Find the exe function that decides "does this card match this select / cost filter" (filter type + value pairs, grade + compare,
name part, clan; vgdd2-engine-selectors memory lists the filter types). Run it in Unicorn on a fake card made from the card master
row, for every select and cost entry of every mod card against every card in the database, and compare with vgsim's own match.
Catches the Menprius class (a filter the exe reads differently) for all sets at once, in minutes.

## 2. Exe trigger check
Same for the event matcher (which event codes and trigger fields make an AUTO fire, and on which zones): every mod trigger against
every event code. Catches the Thing Saver class (an ability that fires, or not, at the wrong moment).

## 3. Exe condition check
The condition dispatcher needs a board in memory. Build the few fields each condition kind reads (vgdd2-engine-conditions memory
lists the subject reads) from a vgsim board, kind by kind, starting with the kinds our mod rows use most. Every mod condition row is
then judged by the exe's code on boards vgsim generates.

## 4. Force the rare lines in vgsim
gamediff's coverage idea, inside vgsim: for each ability step that vgsim's fights never reach, build a board where it can fire
(the scenario checks already set up boards) and run it. Every step of every card runs at least once before the final test.

Each piece stops for review before the next. Rule: after two failed attempts on one piece, stop and report.

## Check 1 DONE (2026-11-09): `vgsim oracle selects [--mod MOD]` (oracle.py check_selects), run_set step vgsim_exe_selects
Runs the exe's build_card_query 0x1400b9740 (with zone_high_resolve, zone_low_qualifiers, query_filter_pair followed) in Unicorn on
every select / cost selector of every mod card, a marker grade 77 in the grade field: grade used = 77 handed to an exe helper
(resolver 0x1403175e0 or grade helper 0x1400b1de0). Flags a nonzero grade with a compare the exe never uses, and filter pairs that
add no criterion. Skipped as expected: filter types 100+ and zone lows 0xF2+ (our engine's). Proof: old Menprius row (zone low 1 +
grade 3) flagged, fixed row (low 9) and low 0x11 pass. 3529 selectors in ~seconds, no game.
Result: 3 findings, one bug: DZ-BT12/031 Blue Deathster, Klar Zielen (+ FR20, SR22), "search ... up to one grade 3 Strategy":
zone 0x380001 (low 1) with grade 3 compare 5 = the game ignores the grade (any grade Strategy). Not fixed yet.

## Check 2 scouting (2026-11-09, short pass): smaller than planned
- What each event means is already decoded from the exe (vgsim/data/exe_events.json, notes/vgsim/vgsim_exe_verify_20261107.md; dispatcher
  0x1402d5280, handlers this unit 0x1402d7920 / your card 0x1402d7aa0 / your other card 0x1402d7b10 / opponent's 0x1402d7a30).
- So check 2 = two parts: (a) a static lint, no emulation: a mod trigger with a grade or event high half on an event that does NOT
  honour it (the honoured-event list is in memory vgdd2-engine-triggers) = the row says more than the game does; (b) like check 1:
  run the trigger filter applier 0x1400b2510 in Unicorn on every mod trigger's filter pairs with a marker value and flag pairs
  the exe never turns into a test (skip our engine's filter types 100+).
- Start next session with (a) (minutes), then (b) by copying oracle.py selector_use.

## Check 2a DONE (2026-11-09): `vgsim oracle triggers [--mod MOD]` (oracle.py check_trigger_grades)
Static: a mod trigger with a grade or event high half on an event whose exe dispatcher case never reads it (GRADE_EVENTS list;
events 468+ are our engine's, skipped). 3298 mod triggers, 11 leads, all a high half on events retail never gives one (retail:
242/333/435 always high half 0), so the game ignores what the row asks for -> the ability may fire more often than its text:
- event 333, high half 258: DZ-BT09/008 #3 (+ FFR08, SR16, SEC03, EXS02), TD12/001 #4
- event 435, high half 257: DZ-BT09/046 #0 (+ FR14)
- event 242, high half 257: BT13/007 #0 (+ S07), BT13/081 #0
NOT fixed: each needs the card's intent read (what the high half was meant to limit); fix = a filter pair / step condition.
Not yet in run_set (add like vgsim_exe_selects). Next: check 2b (trigger filter pairs in Unicorn).

## Check 2b DONE (2026-11-09): `vgsim oracle trigfilters [--mod MOD]` (oracle.py check_trigger_filters)
record_filter_pairs 0x1400b1e20 switches on the trigger filter type through a jump table (types 0..0x1f, table image+0xb2490,
default case 0x1400b1f9c): read straight from the exe file. Not tested in triggers: types 9, 14 and 32+ (selects do support some
of them). Emulating it on a zero record failed first (it needs a live card), so the static table read is the method.
Result: 736 mod trigger filter pairs, 0 of an untested type. Not in run_set yet (neither is check 2a).

## Check 2a leads, read (2026-11-09, end of session, NOT fixed)
- BT13/007 Chaos Breaker Dragon #0 + S07, BT13/081 Palladium #0: event 242 ("a locked card is unlocked") has NO subject check in
  the exe; the ignored high half 0x101 was meant as "opponent's". LIKELY REAL: they also fire when YOUR locked card unlocks.
  Fix idea: a step condition that the triggering card is the opponent's (zone high 0x2e = the event card + an opponent's zone
  low, kind 5) - verify the zone low in vgsim / the exe selector check before installing.
- DZ-BT09/046 Danger Juggler #0 (+ FR14): event 435 checks source = your VG's ability (sub_1402d79a0); whether it checks
  "opponent's rear-guard" is unread. Read sub_1402d79a0 first.
- DZ-BT09/008 #3 (+ printings) / TD12/001 #4 Daikaiser hidden row: event 333's handler is already "your opponent's card";
  the high half 0x102 most likely changes nothing. Low priority.

## Correction (2026-11-09): the 11 check-2a leads are NOT bugs
High halves 0x101 (event card is the opponent's) and 0x102 (by this unit's ability) are OUR engine's trigger markers (since
engine v2, vgdd2_engine.c header; BT13 unlock targets in unlocktarget.c). The bare exe ignores them, our DLL reads them. The check
now skips them like filter types 100+ and events 468+: 0 leads. No card changed.

## Check 3 DONE (2026-11-09): `vgsim oracle conditions [--mod MOD]` (oracle.py check_conditions), run_set step vgsim_exe_conditions
Every condition kind 0..363 has a dispatcher case. Found DZ-BT12/015 Deeplands, Reguregnus Athanasios #2 (+ SR33, FFR15, SEC06):
zone 0x20001 with a grade = grade ignored, shield always +20000. Fixed to 0x20009, INSTALLED. All four exe checks now 0 findings.
