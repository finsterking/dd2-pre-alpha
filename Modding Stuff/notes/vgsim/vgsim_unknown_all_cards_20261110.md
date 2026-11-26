# vgsim: unknown codes over EVERY card (2026-11-10)

The hunts and `todo.py` only see cards that are in a deck vgsim plays (CPU recipes, deck lists, generated mod decks).
This list runs `coverage.collect` over every card in the cache instead. Raw data: `tools/vgsim_std/unknown_all_cards.json`
([kind, code, card codes, formats]).

## Summary

| Format | Unknown codes | Printings blocked | Distinct card names |
|---|---|---|---|
| Standard (retail D / DZ) | 350 | 685 of 5559 | 382 |
| Vintage (retail) | 22 | 38 of 1223 | 32 |
| Our mods | 1 | 1 of 3066 | 1 |

- 257 of the 372 codes are used by only one or two printings (often one card and its alt-art). Only 4 codes are used
  by 10 or more printings.
- Most affected sets: DZ-BT04 (67 printings), DZ-BT03 (64), DZ-BT06 (61), DZ-BT05 (53), DZ-BT07 (51), DZ-BT08 (45),
  D-BT13 (44), D-BT06 (39), D-BT10 (38), D-LBT03 (37).
- The one mod code: **filter 900** on BT17/017 Phoenixraizer Drill-wing (vintage_bt17, another session's mod). Not
  in vgsim; probably a new engine filter from bt17.c.
- Vintage: 22 codes on 32 cards, mostly events (BT04/076, BT05/071, BT07/001, BT07/067, BT08/031 ...).

## Codes that block the most cards

| Code | Printings | Example |
|---|---|---|
| action 354 | 18 | DZ-BT04/020, DZ-BT04/023 |
| zone low 0x8c | 18 | DZ-BT04/020, DZ-BT04/023 |
| condition 124 | 12 | D-BT07/015, D-BT07/FFR15 |
| condition 231 | 10 | DZ-BT02/056, DZ-BT02/FR30 |
| zone high 0x46 | 9 | D-BT12/005, D-BT12/FFR05 |
| condition 291 | 8 | DZ-BT04/067, DZ-BT04/076 |
| action 212 | 8 | D-BT08/041, D-BT08/FR14 |
| zone high 0x51 | 8 | D-BT09/016, D-BT09/DSR02 |
| zone low 0x72 | 8 | D-BT13/039, D-BT13/042 |
| condition 56 | 7 | D-BT04/053, D-BT07/086 |
| condition 254 | 7 | DZ-BT03/029, DZ-BT03/FR20 |
| action 123 | 7 | D-LBT01/006, D-LBT01/060 |
| action 254 | 7 | D-BT11/002, D-BT11/FFR02 |
| action 283 | 7 | D-LBT04/010, D-LBT04/FFR10 |
| zone high 0x87 | 7 | BT07/016, BT09/001 |

## How to go on

Rank by cards, not codes: the first 15 codes above cover about 140 printings; the 257 one-card codes are a long tail.
Each code still needs its meaning read from the exe, a test with @covers, and a hunt deck that holds the card
(vgsim's hunts never play these cards today, so a fix is not checked in play until a deck has them).

## Vintage pass (2026-11-10): 18 of 22 closed

Closed from the exe, each with a @covers test (tests/test_standard_gaps.py: VintageEvents26, VintageActions26):
- Events 389 / 394 / 416 (FightActPutDrop 0x140333bb0 for a card that was a rear-guard: your end phase 389 to your
  other cards, your opponent's turn 394, your battle phase 416), 346 (FightActRest 0x140337739: a rear-guard rests;
  shortcut: the booster's rest is not FightActRest's attack case, no 346 there), 343 (damage step 0x1400d1955:
  attacker and hit unit are vanguards, to the booster, source = attacker), 314 (0x1400d1610: your other unit's attack
  hits a vanguard), 418 (FightActBoost 0x1400e4eea: a unit of the battle's target list +0xbc8 is on VC), 419 (trigger
  check 0x1400cb39d: the vanguard's drive check, to the battle's boosters; grade compare), 311 (was fired already,
  only not registered).
- Actions 51 (per_x 0x1402f7797: cards this ability put into the drop zone, result type 4), 364 / 384 (per_x
  0x1402f74b8: your rear-guards with this card's name; 364 = critical), 381 (per_x 0x1402f8a0c: the original power
  of the cards this ability retired, type 8), 383 (status 210 NoDamage: damage step 0x1400d256e skips the
  attacker's damage), 385 (status 211 AllBattle: 0x14014dfba, the attack battles every opponent unit).
- Zone lows 0x94 (case 148: the opponent's front row + the grade criterion 0x1400b1de0; now accepted by _low_auto)
  and 0x86 (case 134: the same name as the last card this ability put into the deck, type 0x24).

Stopped after two attempts each (reason written):
- **Action 302** (EB01/005): status_amount_adjust 0x14030267e sums the original power of the ability's result cards
  of type 0x2D (flag 0x10). The only writer of 0x2D found (mov r8d, 0x2d at 0x1400ea667) belongs to FightActImprison's
  update, not to the call from soul the card does. Which act writes 0x2D for that call is not read.
- **Zone high 0x87** (BT07/016, BT09/001, BT09/010, BT09/021: delayed rows "put that unit into soul / deck"):
  zone_high_resolve and target_collect 0x1400b2790 both take their default (no zone, no special case), so in what was
  read the target list is empty. Where a delayed ability gets its "that unit" list is not read.
- **Action 388 + select mode 43** (BT08/100, BT09/097, BT09/100): mode 43 = select_kind_setup case 42, an ability
  select (request kind 0x22) with flag +0x2a0, which sub_140167db0 turns into ability kind 1 (mode 44's +0x2a2 = kind 3
  = ACT, as vgsim has it). Action 388 (0x140300400) copies a status record of the chosen ability into a new
  FightActAppendAdditional; what that status does is not read.
- **Select mode 42** (BT06/021): select_number case 41 multiplies the count by your RC units passing query criterion
  6 (sub_14011c5a0, value 0, mode 4) divided by `per`; criterion 6 branches on game +0x6a4 (the regulation?) and is
  not read further.

## Standard pass 1 (2026-11-10): 15 of the top codes closed

Each read from the exe, each with a @covers test (Standard27, StandardConditions27, Standard27b, Standard27c):
- **Action 354** = player status 196 InterceptNotActivateAutoAbility: table_ability_can_trigger 0x1400b02b1 refuses an
  AUTO of a card with live +0x5C bit 0x100 (it intercepted) while its owner has the status.
- **Zone low 0x8C** (case 140): the opponent + flag 0x63c (0x14011e6a5): the card is in this battle's record list of
  kind 6 (sub_14014dd20). Kind 6 is refreshed by both guardian acts; vgsim reads it as "units that intercepted this
  battle", from status 196's reader. Marked inferred: the record's append was not found.
- **Conditions**: 124 (sub_1402df980: the first store record 0x27 = the value of a status this ability gave, written
  by FightActAppendAdditional 0x14032bc3f; vgsim notes every add_mod while a frame resolves), 291 (fighter +0x9a2c
  == 0 = no keyword-20 ability used this fight, vgsim's once_per_fight[20]), 56 (a card of the selector, else this
  card, is standing), 254 (the selector's last card, else this card, is a vanguard), 231 (history 0x43 Reveal, flags
  0xd, source name part 0x4b fixed in the exe, + the row's subject pair; FightActReveal now writes history 0x43).
- **Action 283**: per_x 0x1402f8127, the opponent's open front-row RCs. **Action 123**: player status 9 PlayOrder,
  +amount orders this turn, added up (marked inferred: the reader of status 9 was not read).
- **Cost 25** = pay kind 0x12 (pay table -> 0x140320c40, FightActScout); **event 141** fired by FightActScout per
  card (0x1400f4607). New `Game.scout`, also used by action 169.
- **Action 212** = status 106 CanPlayFromSoul from the order's own CONT row: the order is offered from the soul.
- **Zone low 0x72**: query flag 0x62e (0x14011e036: sub_1401174a0 == 0x10, the card's home is the ride deck) + the
  grade criterion; vgsim's ride_deck_cards set.

Not done in this pass (not attempted to the end, no failed attempt): zone highs 0x46 (query zone 41 through
sub_140126160) and 0x51 (flag 0x637 through sub_1401273f0), action 254 (status 128: VC + N chosen RCs battle,
needs a choice at the attack), then the long tail.

Seen on the way, not ours: test_lua_ai RealAI.test_ai_5032_on_updated_yuki fails because AI file 5032 is no longer
installed (fight_ai_var_5032.bla neither an override nor in the archive): another session's install change.

## Standard pass 2 (2026-11-10): 8 more

Each read from the exe, each with a @covers test (Standard28, Standard28b, Standard28c):
- **Event 105**: RC placed events 0x1403153d4, the previous position is not 9 (hand): 74 to the other player and 105.
- **Event 229**: FightActReveal 0x14033a519, per revealed normal unit (card +0x324 == 1, +0x328 == 1), fired with the
  effect source; dispatcher 0x1402d5971: the source is your card on VC (the trigger filter reads it).
- **Action 324**: unit status 176 CannotMoveGuardianCircleFromRearguardCircle = cannot intercept.
- **Action 277**: status 146 from the card's own CONT: normal call only to RCs with a Dragontree marker.
- **Action 317**: per_x 0x1402f83cf: history 2 PlayOrder with card filter 6 = 0x15 (Codex) this turn.
- **Zone lows 0x4D / 0x62** (cases 77 / 98): sub_1400b2610 = the store list +0x1830, the ability's triggering card:
  the same name / grade + 1 with the row's compare. **0x41**: flag 0x621 (0x14011d7b7): not in this card's column.

Looked at, not closed:
- Conditions 141 / 153 ask the result list (sub_1402df470) for types 0x15 / 0x19; the `mov r8d, 0x15 / 0x19` sites
  found (FightActOperation, FightActPutOrderZone) feed sub_1400c52e0, the TURN-HISTORY writer, not the result
  list, so the result writers of these two types are still unknown. (A writer-table script built on the wrong
  assumption was deleted.)
- Zone low 0x5E (case 94): criterion 10 with the value of store record 0x28 (sub_14014cab0); what record 0x28 holds
  is not read.
- Zone highs 0x46 / 0x51 and action 254: not started.

## Standard pass 3 (2026-11-10): 7 more

Each with a @covers test (Standard29, Standard29b):
- **Zone lows 0x3A / 0x49**: query flags 0x617 / 0x625 (0x14011d742 / 0x14011dae7): sub_140116a90 = the card's
  originalDress count (fighter sub_140134a00) >= 1 / >= 2.
- **Condition 348** (0x1402e4621): condition 124's call negated. **269** (0x1402e4165): this card is your vanguard.
- **Action 316**: player status 173 CannotPlayOrderNotCodexOrder: only Codex orders (category 0x15).
- **Event 209** (damage step 0x1400d150c): fire_event_source per vanguard hit, the hit unit as the second card (grade
  compare on it).
- **Condition 339** (0x1402e3c30): the number of your RCs with a marker <cmp> count. Marked inferred: the position
  group 0x10 given to sub_140120040 was read as "with your markers" from the card, the helper itself not read.

Looked at, not closed: condition 334 (result type 0x34, writer unknown), zone low 0x45 (store record value + grade
criterion, record kind not read), action 198 (status 100 CannotGetContAbility, reader not read), zone high 0x4c,
actions 235 / 185 / 226 and select modes 24 / 6 / 19 (declaration and over-trigger acts: bigger pieces).
