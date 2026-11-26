# APPROX audit, 2026-11-11

Why: Maddan (BT16/013) was marked `APPROX` from the day he was made, and the user found the bug in game. This audit goes through
every `APPROX` note to sort the real bugs from the harmless ones. Nothing was changed: this file is the whole output.

Sources: `_close` / `_note` notes in the built specs (`sets/*/cards/**.json`, 102 notes on 87 printings) plus BT11/BT12
`hand_encodings.py` (29 notes). SP / L reprints share their base card's row, so they are listed under the base code.

## A. Dead notes: the author's rows replace ours (29 notes)

Every BT11 card with an APPROX note (022, 003, 060, 068, 006, 039, 088, 008, 018, 078, 081, 083) is in
`sets/bt11/_data/donor_1_13_rows.json`. Every BT12 card with one (002, 033, 067, 026, 029, 059, 019, 097, 009, 021, 048) is in
`sets/bt12/_data/donor_11_1_2.json`. The author's rows win over HAND, so these notes describe rows that are no longer shipped.
Action: none (optionally prune the notes).

## B. Probably already right in the game; the note (or vgsim) is wrong

| Cards | Note says | Finding |
|---|---|---|
| "Another unit in your middle column" on 17 printings: BT16/010 (S14), 011 (S03), 033; BT17/017, 019, 025, 027, 033, 051; EB11/005; EB12/001 (L01, S01); PR/0132, 0148EN, 0159, 0161 (`middle_column_attack`, zone 0x1000b) | a Legion mate is not a separate unit (checked in vgsim only) | The rules make the mate a vanguard (6.4.3.2), so with Legion the condition is always met. Exe: `query_zone_match` 0x14011bee0 case 1 accepts attached cards (the Maddan finding). The column test (0x14011d5df: flag +0x61F, then 0x140126260) compares the position word +0x20 of the two cards. So the game very likely counts the mate. **vgsim does not**: `engine.py` adds `side.legion` to zone "units" only in the per-X branch (line ~1331), not in conditions or selects. Fix vgsim, then drop the note. Not yet checked: that the mate's +0x20 is the VC circle (one oracle call). |
| EB12/005 Nyx #1 | 'same card name as a unit on VC' not checked | Stale: #1 is a text placeholder. The real rows are the hidden rows on Nyx #3 / Hemera #1 (event 193 on the card that leaves the soul = only Nyx / Hemera cards). |
| BT16/016 Aglovale | look at five, deck shuffled after | The printed text also shuffles. Exact. |
| BT16/003 (S04) Prominence Glare | event 256 = your OTHER unit | The card is on VC, so "other" never excludes anything. Exact. |
| BT16/044 Arc | 'put into the drop zone' = retired (71) | An opponent's rear-guard goes RC -> drop only by being retired. Exact in practice. |
| BT17/002 (S02), 027 | the player chooses the column, not a rear-guard | The same units are retired. Exact in effect. |
| "Called standing" on 12 printings: BT16/015, 021, 025; BT17/013, 016, 018, 020, 022, 024, 026; EB11/008 (S04); EB12/008 | the five are called standing | Guardians never stand or rest again. No visible difference. |
| BT16/100 Igo | 'same column as X' read as 'boosts X' | The boosted unit is the one in this unit's column. Same result whenever it can fire. |

## C. Exact fixes available with what we already know (do these first)

1. **PR/0135 Transformation Stealth Rogue, Kuzunoha** (Murakumo, grade 1). `lc_encodings.py:115`: the step 0 select (zone 0x30006)
   has no filter. Add filter 3 (different name from card id V) with Kuzunoha's id: `filters=1, filter=3, filter_value=<id>`. Rows
   like this are common, so it is safe.
2. **BT16/053 Machine Gun Gloria** and **BT16/138 Cyclone Johnny** (Spike Brothers). 'Boosts a grade 1 or greater rear-guard' is
   not checked: event 43 is a src event, so a trigger filter tests the booster, not the boosted unit. Fix: add a step condition,
   kind 5 on the boosted unit (zone high 0x2B, already used as Johnny's effect target), filter 18 (grade >= 1). Not yet checked:
   that 0x2B resolves in a condition selector. Ask `vgsim oracle` or find a retail condition on 0x2b first.
3. **PR/0140 Magic Scientist, Tester Fox** (Great Nature, grade 3) #1. The text's second half "choose up to two cards from your
   drop zone and put them on the bottom of your deck" is left out. Retail has this step (drop -> deck bottom, up to two); add it
   behind the same name check. "During your end phase" stays approximate (see D).

## D. Real gaps that need engine work (most visible in the game first)

| Card | What goes wrong in the game | Direction |
|---|---|---|
| EB12/005 Nyx, EB12/006 Hemera (Genesis) | Once per turn is per copy: soul-blasting two Nyx gives +10000 / +2 critical (the text: once). Over-buff. | a shared per-ability "used this turn" flag across copies (engine), or a history condition on the vanguard |
| EB10/002 Duo Temptation, Reit (Bermuda Triangle, B/W, S02B/S02W) | Stands with any two Duo cards discarded; the text needs the same name. Over-permissive. | a cost / step check "same name as the first chosen" (zone low 0x1f after the discard, or engine) |
| BT16/006 (S08) Brawler, Big Bang Knuckle Buster (Narukami) | Battles all front row units instead of four chosen units (back row ones too). | engine: battle chosen units |
| FC02/014 Eradicator, Twin Thunder Dragon (Narukami) | Critical +2 when any unit was retired (the text: three or more). | a count on condition 59 / the result list (engine) |
| EB11/009 Etain (Shadow Paladin) | Can retire the attacker or its booster (the text: not attacking or boosting). | a battle-state filter (engine) |
| BT16/045 Fighting Dracokid, BT16/112 Haoka (Narukami) | Front row and "same column as the RC that card was on" are not checked. Over-permissive. | the left-circle column (vgsim tracks `left`; the game's 581 event has it) |
| BT16/008, 009, 113 (+S10, S11) Deletors (Link Joker) | The deleted vanguard stays face up and keeps its ACT abilities. | known delete.c limit (status 171) |
| BT17/009 (L05, S12) Blaster Joker (Link Joker) | The retired mate leaves at end of turn, not at once. | engine unattach now |
| BT17/044 Astro-reaper (Link Joker), BT17/084 Babysaurus (Tachikaze) | The mate's name does not count (vanguard name only). Under-powered. | zone low 0x2e for the mate (engine) |
| EB09/002 (S02) Cruel Dragon (Kagero) | Any rested grade 2+ Kagero vanguard in your main phase counts as having used the ACT. | engine delayed ride |
| PR/0140 Tester Fox | Fires during your whole turn, not only the end phase. | an end-phase condition (engine) |
| BT16/113 Squirm Deletor | The granted ability lasts to end of turn, not end of battle. | matters only if the unit attacks twice |

## E. Small, leave as they are

BT15/028 Arum (passes through the hand), BT16/056 Starless (the partner must be Aqua Force), BT16/002 (L03, S02) Thing Saver (the
hidden Legion row also fires for another effect's ride in the battle phase), BT17/042 Blackboi (any grade 3 Metalborg),
BT17/023 (S13) Pinot Noir (the three cards are an effect, not a cost), BT17/001 / 008 / 009 "same name as a unit on VC" = this card or
its mate (exact once in Legion), EB11/001 (S01) / 004 Fianna / Rias (retire before the call; Rias hits both vanguards),
EB11/006 / 014 Deirdre / Dana (exe-checked 2026-11-09), EB12/003 (S03) Brynhildr ('up to three' cannot stop early), EB12/010
Procyon (different names not enforced), FC02/021 Bunny Queen (separate RC not enforced), PR/0132 Malchidael, PR/0133 Asmodel,
PR/0134 Seimei, PR/0163 Great Daikaiser, PR/0164 Astaroth, FC02/005 Floral Magus.

## Done 2026-11-11 (user: "yes please")

- C1 Kuzunoha: select filter 3 = Kuzunoha's id (`lc_encodings.py`).
- C2 Gloria / Johnny: trigger filter 18 (grade >= 1). Checked in the exe: event 43 is fired with list = [the boosted
  attacker], and `subject_this_card` 0x1402d7920 runs `trigger_filter_apply` on that list. vgsim does the same (fsub filters).
- C3 Tester Fox: step 1 now also selects up to two drop cards (BT06/028#0's select, number 0x20002) and puts them on the deck
  bottom (EB03/028#0's action 41). "During your end phase" is still approximate.
- B row 1: the engine source confirms it (`CARD_ZONE(c)` = card +0x20; "zone 1 'units' already accepts attached units"), so the
  mate's column is the VC's. vgsim `interp._zone_cards` zone 1 now includes the mate (+ test). The `middle_column_attack` note
  says exact in all 6 sets (specs pick it up at their next build).
- New find from the full vgsim run: **FC02 Battle Sister, Gelee** (Oracle Think Tank, PR/0148EN) #1 drew 2 for "this unit + mate",
  then counted the mate again through 0x1000b, so it drew one card too many in the game. Now draws 1, plus 1 per other Battle
  Sister in the column (mate + back centre).

Installed: vintage_bt16 0.1.16 (Gloria, Johnny; BT16/L03 face re-patched), vintage_fc02 0.3.19 (Kuzunoha, Tester Fox, Gelee).
vgsim: 502 tests OK, visual 0 findings on both, describe shows none of the changed cards. Not seen in game.

## Engine pass 2026-11-11 evening (user: "then fix the engine if there are gaps"): engine 10.6.137

New module `mods/shared/native/donor_bt10_111/approxfix.c` (self test: fighters 0 failed, core only the known fan-character
check; 21 + 5 new checks), mirrored in vgsim (`interp.py`, tests `vgsim.tests.test_approxfix`):
- action 909 / condition 1068 / condition 1069 = turn slots (per player, per turn; 1069 = marked by THIS card).
  - EB12/005 Midnight Regalia, Nyx (Genesis): the hidden rows on every Nyx / Hemera share slot 1, so +5000 / +1 critical once per turn.
  - EB09/002 Cruel Dragon (Kagero): #1 marks slot 0 on itself, and the hidden ride needs that mark, so a second copy in the hand no longer rides.
- zone low 0xE0 = the same name as a unit on your VC (vanguard OR Legion mate; the game's 0x2E reads the vanguard only):
  BT17/044 Star-vader, Astro-reaper (Link Joker), BT17/084 Ancient Dragon, Babysaurus (Tachikaze).
- zone low 0xE1 = the opponent's, not attacking, boosting or attacked: EB11/009 Witch of Cursed Talisman, Etain (Shadow
  Paladin). Exe: the battle keeps the attacker at +8, the boosters at +0xBA0 (event 118's list), the attacked units at +0xBC8
  (what the game's 0x2C / 0x93 test); query flag +0x60B has one reader (0x14011d3e5), now a mid hook.

Data only (no engine): FC02/014 Twin Thunder counts both players' rear-guards (zone 0x30015) >= 3 before retiring them;
PR/0140 Tester Fox has condition 1022 (your end phase); EB10/002 Duo Temptation, Reit checks one name among the two chosen Duo
cards (engine 1064, retail DZ-BT01/050#1's choose-then-check shape) before [CB2], STAND, +3000 and the discard. The
Deletor notes were stale: delete.c already turns the card face down and locks its ACTs (10.6.110-111, 131).

Deferred, with reasons:
- BT16/006 Big Bang Knuckle Buster: battling chosen units changes the battle flow (target list + guard step).
- BT17/009 Blaster Joker mate leaving at once: the D-Legion unattach hooks are fragile (Switch Legion freeze still open).
- BT16/045 Fighting Dracokid, BT16/112 Haoka: "in the same column as the RC that card was on" needs the left RC fed into a
  select's column test (q+0x61F reads this card or the history's chosen column); front-row-left could go on marker 0x103.
- BT16/113 Squirm Deletor: the grant lasts to end of turn; it only differs if the unit attacks twice.
- Reit: two Duo cards with DIFFERENT names are not discarded (the printed text discards them for nothing).
The tester add-on's engine copy (output/addon/engine) is now behind (10.6.137 not in it); no add-on rebuild until the author's
DZ-LBT02.2.0 notes ([[addon-waits-for-lbt02-2-0]]).

## Round 2, engine 10.6.138 (user: "do the work on Big Bang Knuckle Buster, Blaster Joker's immediate unattach, Dracokid / Haoka's column check, and Squirm Deletor's battle-only duration")

Installed: engine 10.6.138 (core 1b7f8145, fighters 5c345a1f), vintage_bt16 0.1.17, vintage_bt17 0.1.10, vintage_bt13 0.1.21.
approxfix.c grew by: condition 1070, filters 901 / 902, trigger marker 0x104, and turn slot 3 (multi battle); dzbt11_e3.c's
attack-list hook (the author's status 513) calls approxfix_multibattle. Self test: fighters 0 failed, core only the fan-character check.
vgsim mirrors all of it (interp.py, engine.py), tests in vgsim.tests.test_approxfix.SecondRound; 511 tests pass.
- **BT16/113 Squirm Deletor**: #0 also marks oncebattle slot 2 (action 904); the hidden row #2 needs 1070 on it: the grant lasts
  the turn but only works in the battle of the drive check. (EB08/001 has the same text with duration 2 in vgsim; left as it was.)
- **BT16/006 Knuckle Buster**: its ACT chooses THREE of the opponent's rear-guards (select 0x3000e), action 909 slot 3 notes the
  unit, action 501 = status 513 on the chosen ones; the attack's own target is the fourth unit. Choice is made at the ACT, not at the
  attack, and only rear-guards can be chosen (the author's hook adds RC units only). The old hidden "battles all front row" row #3 is gone.
- **BT16/112 Haoka, BT16/045 Dracokid #2**: event 71 + marker 0x104 (your turn, the opponent's card left a front-row RC; the circle is
  noted per player) and select filter 902 (same column as the noted RC). One note per player: two retirements resolved out of order
  (mass retire) use the last circle.
- **BT17/009 Blaster Joker**: a select of the opponent's Legion mate (zone 0x2000e + filter 901), action 908 (noted for the drop zone),
  then the game's action 264 = FightActUnattach on the chosen list; the existing unattach hooks send a noted mate to the drop zone.
  UNTESTED IN GAME: effect-created unattach acts were never seen; their destination array (+0x180, 0xB8 dwords, base ctor) is zeroed so
  the hook's destination applies. If it misbehaves, drop the 264 effect (the end-phase fallback of 908 stays).
- **BT13/009 Danielle**: see danielle_20261111.md; reworked to the trigger-filter shape, header circle 19 unchanged.

## Lesson

Maddan's class (B row 1 here too) is "the game counts the Legion mate where vgsim does not". vgsim adds the mate for zone 1 only
in per-X counts. Making every zone-1 query in vgsim include it is the general fix, and it would turn the 17 middle-column notes
into exact rows.
