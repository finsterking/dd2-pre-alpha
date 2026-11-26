# vgsim: standard-format gaps (2026-11-09, eight passes)

Task: finish what vgsim lacks for STANDARD so standard mod cards and CPU decks are tested like vintage ones. No game
launch; meanings from the exe file (vgre.py) or our engine sources (`output/addon/engine/src`, README table) only.
Hard-coded cards (no ability rows) are written from the card text, as `hardcoded.py` already does.

**Not finished.** About 365 codes closed in eight passes; 71 still open in the static lists, 7 met in play.
All seven missing mechanics are in (Dominate with a shortcut: no guard step). Every open code is listed below with its reason.

## Numbers

| measure | start | after pass 1 | after pass 2 | now |
|---|---|---|---|---|
| rows covered, all | 13453 / 15446 | 13595 | 13909 | 14351 / 15849 (TD17 / BT17 rows were added meanwhile) |
| rows covered, standard CPU decks | 1223 / 1431 | 1246 | 1295 | 1300 |
| unknown codes, `codes --todo standard` | 218 | 185 | 141 | 131 |
| unknown codes, `codes --todo mods` | 161 | 146 | 96 | 91 |
| standard + mods merged (`todo.py`) | 358 | 305 | 218 | 204 |
| standard hunt (794 decks x 2): unknown codes met | 106 | 84 | 49 | 38 |
| ... hits on them | 30439 | 18646 | 810 | 372 |
| standard hunt crashes | 0 | 0 | 0 | 0 |
| all-format hunt (1334 decks x 1) crashes | - | 1 | 0 | 0 (1394 decks) |
| `vgsim force` all mods (now 5117 abilities) errors | 0 | 0 | 0 | 0 |
| four exe checks | 0 | 0 | 0 | 0 |

The hunt list is the real ranking: it counts codes the decks MEET in play, including "cont action N" (an action in
a CONT row that `_apply_cont` does not handle), which `codes --todo` never shows. Events never show there (an
unmirrored event just never fires). `runs/hunt` is resumable, so a re-run plays nothing: use `hunt_std.py`.

Pass 4 numbers: standard hunt 23 unknown codes / 232 hits, 0 crashes; all-format hunt (1394 decks) 0 crashes;
`codes --todo` standard 119, mods 73, merged 177; rows 14430 / 15849, standard CPU 1311 / 1431; force 5117
abilities 0 errors; four exe checks 0.

Pass 5 numbers (2026-11-10): standard hunt 9 unknown codes / 78 hits, 0 crashes; all-format hunt 0 crashes;
`codes --todo` standard 97, mods 68, merged 151 (action 38, condition 12, event 36, zone high 14, zone low 43,
duration 4, filter 4, select modes 0); rows 14521 / 15855, standard CPU 1330 / 1431; force 5123 abilities 0
errors; four exe checks 0.

Pass 6 numbers (2026-11-10): standard hunt 10 unknown codes / 78 hits, 0 crashes; all-format hunt 0 crashes;
`codes --todo` standard 64, mods 57, merged 110 (action 28, condition 12, event 33, zone high 9, zone low 20,
duration 4, filter 4); rows 14691 / 15855, standard CPU 1361 / 1431; force 5123 abilities 0 errors; four exe
checks 0.

Pass 7 numbers (2026-11-10): standard hunt 8 unknown codes / 59 hits, 0 crashes; all-format hunt 0 crashes;
`codes --todo` standard 47, mods 50, merged 89 (action 24, condition 6, event 26, zone high 9, zone low 20,
duration 1, filter 3); rows 14762 / 15855, standard CPU 1382 / 1431; force 5123 abilities 0 errors; four exe
checks 0.

Pass 8 numbers (2026-11-10): standard hunt 7 unknown codes / 56 hits, 0 crashes; all-format hunt 0 crashes;
`codes --todo` standard 43, mods 32, merged 71; rows 14859 / 15855, standard CPU 1386 / 1431; force 5123
abilities 0 errors; four exe checks 0.

Open list now: actions 0 36 57 158 192 193 215 227 228 229 267 282 297 308 321 350 410 450 490 491 501; conditions
146 223 241 257 280 335; zone highs 0x4F 0x6F 0x70 0x7B 0x81 0x8F; zone lows 0x17 0x26 0x35 0x47 0x4E 0x57 0x63
0x79 0x7E 0x81 0x85 0x91 0x9F 0xA4; duration 7; events 39 92 168 204 207 217 241 249 253 276 292 319 325 326 327 405
428 435 436 441 459 630; filter 12.

## Helper scripts (`tools/vgsim_std/`)

- `hunt_std.py [n] [all]` fresh hunt into `hunt_out` next to the script; crashes + unknown codes by hits.
- `force_std.py [regex]` `force.run_one` over every card of every standard CPU recipe (`vgsim force` = mod cards only).
- `todo.py out.json` standard + mods unknown codes merged, with the exe summaries of `vgsim/data`.
- `reswr.py callers.txt` result-list writer call sites -> result type (the callers of 0x1400c7480 and its wrappers).
- `ctx.py ADDR[:before[:after]]` compact disassembly around an address; `calls.py ADDR` a function reduced to calls /
  compares; `card.py CODE` every row of a card with its text.

## Closed (tests: `vgsim/tests/test_standard_gaps.py`, 41 tests)

Mechanics:

- **Hollow** (DZ-SS03): action 379, conditions 321-323, events 410-413.
- **Crests**: action 200, zone `Player.crests` (zone high 0x48); crest rows have no zone tag.
- **Gauges**: zone `Player.gauge`, `Inst.gauge_kind` = live card +0x58 (1 plant, 2, 3 AutoMOD, 4 regress), read by query
  zones 24 / 21 / 23 = zone highs 0x91 / 0x7E / 0x83. FightActPutGauge builders: 222, 223, 409 kind 1; 314 kind 2; 348
  kind 3; 366 kind 4. Conditions 301, 302; per-X 349; events 448 / 449; header circle 17 = {Gauge Zone}.
- **Songs**: action 143 FightActSing (history 17 + event 115), 149, condition 92.
- **Arms** (rules 17.7): zone `Player.arms`, `Game.arm` / `arms_of`; action 115, 113; events 99, 18, 383, 17; conditions
  17, 294; zone highs 0x12 (query zone 36), 0x27 (38), 0x36 now holds the Arms too; keywords 3 / 4. Arms orders are
  played from hand now (they were left out of the main-phase moves).
- **Infinity Eyes**: `Game.eyes`, conditions 292 / 293 / 295, zone high 0x50; Levidras (DZ-BT04/013) written in
  `hardcoded.py` with a new ACT helper (`ability_of` falls back to the hand-written rows).
- **Alchemagic** (7.44): a second order from the drop (action 30) or bind zone (303) resolves right after the first
  and is bound; actions 33 / 53; conditions 20 / 54 / 73.
- **Scout**: action 169, zone `Player.scout` (zone high 0x3D).
- **Same-time blasts**: conditions 103, 137, 158, 247 (`Player.same_time`, one entry per cost payment).
- **"Counts as two" costs**: actions 211, 68, 252, 260 (`interp.cost_weight`).

Single codes:

- FightActRetreat events 126, 127, 177, 323, 355, 367. `sub_1402d86f0` = the source is YOUR card, `sub_1402d8590` =
  your OPPONENT's; the old mirror read both as "yours" (191 / 367 fixed).
- Back-row attacks 121 / 67 (the exe's column table 0x140126260: your left = their right), 159, 155; card rules 189,
  389, 414 (RevolForm ride binds), 206 / 246 / 318 as CONT.
- Conditions 13, 15, 16, 29, 30, 44, 55, 94, 99 (`Card.m6c`, master +0x6C), 125, 151, 184, 201, 220, 245, 246, 270,
  286, 287, 298, 325. 55 / 125 / 201 read the trigger's source, now kept in the standby ctx (`src`, `src_vc`).
- Per-X: 293 / 295 (history 64 / 65), 387 (history 88), 309, 404, 405, 126; action 360.
- Events 53, 56, 231, 233, 285, 322, 446, 466.
- Our engine: Mental Pollution (430, 1020-1022, filter 100, event 470), Bomb markers (place 30, 221, 1008, number
  134), conditions 1026, 1100, 1101, 1120-1123, 1125, 1200; actions 458, 492, 503, 511, 560; filters 105, 122, 170;
  events 475, 477, 482, 540-542, 552, 560, 580-582, 610, 611, 614.

Pass 3:

- **Costs**: the switch in sub_1402ddfb0 is indexed by cost type - 1 and gives the pay kind; the pay table 0x14080b540
  ({pay kind, function} pairs) gives the act. 17 / 32 / 37 / 38 = pay kind 0xd (into the drop, a unit is retired), 21 =
  ReturnDeck with reveal, 26 = ReturnHand, 42 = discard up to N, 43 = PutSoul, 44 / 47 = PutGauge kind 4 / 1. Cost 18
  ("pay one of these") was known but raised "unknown" in the payable check, so those Stride rows could never be paid.
- Conditions 87 / 88 (history 40 RidedEntryVanguard, now written on every ride), 57.
- Per-X over this ability's own results: 104, 129, 249, 224, 347 (`interp.PER_RESULT`); 328, 97; actions 205, 40;
  191 as CONT.

Pass 4:

- **Dominate**: action 290 (stand + dominate), 291 (`Game.dominated_attack`: resolved at once, history 64 / 65);
  our 500 and 291 on your own unit = `Game.effect_attack`, a real battle that returns to the phase it started in.
- **Stride statuses**: 311 CannotStride, 312 free next stride (history 72), 341 EnableGBreak.
- **Bombs, the rest**: events 478 / 479 / 471, actions 443 / 444 (the Bomb is not a card in vgsim: `Game.call` and the
  end phase remove it where its own AUTO would).
- **Result-list writers**, all 55 types mapped by `reswr.py`: 0x2B AppendHand from the damage zone, 0xC a call in
  the battle phase, 0xD / 0x11 ReturnHand (from the soul / any), 0x14 Bind, 0x1F PutSoul, 0x2F PutGauge, 0x35
  GetCrest. Conditions 78, 79, 133, 166, 191, 227, 340.
- Statuses by name: 237, 245, 386, 145, 150, 271. Ours: events 476, 480, 612, 613; conditions 1012, 1110.

Pass 5:

- **Select modes** (the select decoder 0x140311530 and select_kind_setup are both indexed by mode - 1): 8 / 30 / 36
  multiply the count by soul / damage / the grade of select 0's last card, divided by `per`; 10 = N from each zone;
  23 = different grades; 25 = a card and its circle; 29 = one per filter pair; 44 = choose an ACT ability.
- Action 391 FightActAbilityActivate (the ability mode 44 chose, for free), 241 FightActPutLock; zone highs 0x8A,
  0x8B (result type 0x19 = FightActRemoval).
- Actions 43, 250, 82, 253, 117, 32; 126 / 150 / 236 as effects. Conditions 51, 117, 177, 203.
- Events 392, 447, 216, 97, 430, 387, 388.

Still met in play (9): action 321 (the per-X value comes from the generic first-switch path, not read), 282 (same
getter as 32, but "to match" may set, not add: not confirmed), 192 / 193 (an order card standing as a unit),
561 (ours); conditions 130 / 129 (record_has_name + a card-data version gate), 223 (history 25, which vgsim does not
write), 280.

Pass 6:

- **Zone lows from query flags.** `data/exe_zone_lows.json` already holds what each zone low writes into the query
  (the oracle ran them). `interp.FLAG_TESTS` gives each flag its per-card test, read from query_flag_checks
  0x14011ce50; `LOW_AUTO` then registers every low that is only a player switch + known flags (29 lows). New flags:
  0x609 not being attacked, 0x60b being attacked, 0x610 / 0x611 / 0x612 trigger type (1 or 3 / 0 / not 5), 0x618 no
  Sentinel keyword, 0x61e in front of this card (own side only), 0x636 grade 3 or 2, 0x638 grade 3 or 4.
- **Zone lows that compare with a result card** (`REF_LOWS`): 0x29, 0x33, 0x4C, 0x67, 0x89, 0x92. An empty list
  sets q+0x5fc = matches nothing; else the LAST record gives the name or the grade (some + 1).
- Zone highs 0x18, 0x3A, 0x37, 0x56, 0x58. Events 180, 44, 291.
- Statuses: 102, 147, 161, 162, 234, 417, 394, 279, 134, 62.

Open zone lows (20) and why: 0x28 / 0x7F walk a list at store +0x17f0 filtered by sub_140150d30 (which cards it
keeps is not read); 0x26 (column of the chosen card); 0x17 (in front, both players: sub_140126060 not read for the
other side); flags 0x616 (placed this turn: value at q+0x644), 0x624, 0x628, 0x632, 0x639, 0x641 (list-based
checks); 0x57, 0x7E, 0x81, 0xA4 (vanguard_of + criteria); ours 0xF3, 0xF9, 0xFA, 0xFD.

Pass 7:

- CONT durations 0x30000 / 0xD0000 / 0x130000 (duration_active cases 3 / 13 / 19); filter 32 (original card name).
- Conditions 0, 129, 130, 142, 170, 344.
- Close-step events 10 / 66 / 67 (the battle's drive-check cards, now kept in `Battle.drive_cards`), 142; boost
  events 90, 250; 308.
- Statuses 153, 154 / 337 (ride from the ride deck with SB / EB: its own move kind `ride_alt`, because the AIs read
  the third field of `ride_deck` as a card), 399.

Two attempts at actions 321 / 282 failed: per_x_amount returns the plain amount for 321 and this card's power for
282 (the same case as 32), so "per grade of that unit" and "to match" must come from somewhere else in the status
code. Left open.

Pass 8:

- Our engine: undercover gauge (zone high 0xF0 = gauge kind 2, which is what action 314 puts), zone lows 0xF2 / 0xF3 /
  0xF9 (`Inst.last_rc`), 0xFA / 0xFD table entries, actions 454 / 561 / 570, filters 114 / 140 (`Game.retire_batch`),
  event 481.
- Zone lows 0x28 / 0x7F: sub_140150d30 is only a "record still valid" test; 0x28 walks the store list at +0x17f0 (the
  cards paid for the cost), 0x7F the next list (the cards a select chose). Same name as the LAST card.
- Zone highs 0x32 (the battle's boosters), 0x6C (the units you dominate; marked inferred).
- Events 378 / 408 (a call over a unit, for the unit on that circle), 359 (marked inferred: its gate is not read).

Bug fixed: actions 132 / 167 rode a card for the ability's owner, not the card's owner. Stil Vampir (BT03/001) made
the opponent ride from their soul onto YOUR vanguard circle and crashed ("card 2 in soul and VC").

## Shortcuts taken (each marked in the code)

- Dominate: no guard step, no attack events, the target is picked by a rule (the vanguard if the attack hits it).
- Result type 6 (condition 51) has a writer in an unnamed act (0x1400f26c0); not mirrored.

- Arms: the vanguard's name is not compared with the Arms ability's name; action 113 allows any number of extra Arms.
- Alchemagic: statuses 17 / 25 are not used up; the partner's own costs are paid when its frame runs.
- Levidras' AUTO: your unit +10000, your opponent's -10000; the "give +10000 and draw" choice is not played.
- History 88 (per-X 387): one record per energy paid by an ACT; the writer is not disassembled.
- Result type 0x2F is written for every gauge put (condition 302 reads it); the writer is not disassembled.
- Event 552 from GC and 610 from the deck are not fired; action 511 stops selects, not costs; 560 ignores its filter.
- Crests: one copy per crest card.

## Open, with the reason

Met in the standard hunt (hits):

- actions 250 (status 126, trigger power lock by bind-zone icons), 236, 43 (status 21 AttackRearguardDriveCheck), 192 / 193, 241.
- action 82 (35), 321, 253, 282 / 32, 228, 117: per-X cases read but not understood (82 collects a query and allocates;
  32 / 282 call sub_1401173e0 on this card; 228 calls sub_140116da0; 117 uses criterion 10 = 3 on query zone 1).
- action 391 (32): FightActAbilityActivate (activates another ability).
- conditions 130 / 129 (record_has_name + a card-data version gate), 280, 117, 177, 203, 223; result-list types with
  no known writer: 51 (type 6), 78 (0xC), 79 (0xD), 166 (0x11), 133 (0x14), 227 (0x1F), 191 (0x2B), 340 (0x35).
- statuses with unread readers: actions 43, 245, 386, 237, 150, 192 / 193, 241, 145, 40.
- ours: condition 1110 (number 148), 1012, action 561.

Not met in the hunt, still in the static lists (`todo.py`):

- events (49): 10 / 66 / 67 / 142 (close step: sub_14014e2d0 / e3f0 loop a per-player battle list whose writer is
  unread), 90 / 250 / 292 (Boost: grade and card_state_23 gates), 319 (column + sub_1402d6bd0), 428 (a player test on
  r13w), 430 (a second ReturnHand site with 113 / 350, none mirrored), 435, the XOverDress site (44, 168, 180, 291,
  327, 405), PutSoul (97, 204, 216), Stand (325, 326, 436, 441), Call (378, 408), 387, 388, 392, 447, and the ones
  with no fire site found (39, 92, 217, 249, 253, 276, 459). Ours: 471, 476, 478-481, 613, 630.
- zone lows (43) and zone highs (15): list-building cases unread (0x4F has a code case, no zone list).
- select modes 8, 10, 23, 25, 29, 30, 36, 44; durations 7 and three high-half ones; filters 12, 32, 114, 140.
- zone high 0x4F (Noblesserose tokens or plant gauges) has a code case and no zone list: cost 32 on it finds no cards.
- actions: statuses 36, 57, 62, 102, 134, 147, 153, 154, 158, 161, 162, 215, 227, 229, 234, 267, 279, 297, 308, 337,
  350, 394, 399, 410, 417; ours 443, 444, 450, 454, 490, 491, 501, 570.
- conditions 142, 146, 170, 241, 257, 335, 344.

## Engine 10.6.131 in vgsim (2026-11-10)

vgsim reads the engine version from the installed `mods/shared/native/dinput8_test.dll` and already saw 10.6.131.
What the engines after the last mirrored one change for a fight, and what vgsim does now:

- 10.6.126 gunits.c (Stride in vintage): was already mirrored (`G_IN_VINTAGE`); only the stale "not installed" comment
  is fixed.
- 10.6.129 name parts (several Japanese spellings per part): already in `carddb.py` (cache version 12, another session).
- 10.6.130 grantbind.c: `interp.bind_owner` - a bind done by the AUTO that Exorcist Mage, Dan Dan (14229) gives counts
  as the placed "Dungaree" unit's effect (zone high 0x89). Gated on engine >= 130.
- 10.6.130 exfmt.c, the EXTREME format: a Vintage record holding a Standard card (`Game.is_extreme`). A fight with one
  runs Standard rules (`Game.reg` = Standard, `Game.extreme`), each deck keeps its own record: no ride deck, no Energy
  Generator and no energy for the Vintage record (`Player.deck_info.reg`), no G Assist, no Stride, and the Lua AI's
  GetRuleKind answers the deck's own regulation. An Extreme deck may meet a Standard or a Vintage deck. Gated on
  engine >= 130. Not mirrored: the deck check's "one over trigger" limit (a deck-building rule).
- 10.6.130 options / music / foil / result screen and 10.6.131 (a deleted vanguard can be looked at): view only.

Tests: `Engine131` in tests/test_standard_gaps.py (an Extreme deck plays a whole fight). Standard and all-format
hunts 0 crashes, four exe checks 0, force 0 errors.

**Name parts, settled 2026-11-10.** Under the 10.6.129 name rule ("a mod card with a Japanese name matches a mod part
only through name_part_mod_jp.h") vgsim matched none of 37 mod name parts (~350 rows in DZ-BT09, DZ-BT10, DZ-LBT02,
D-IB01). The user tested it in the game: Nannaclir (DZ-BT10/013) with "One Who Arrived at Paradise" rear-guards
turned Stray Garden on, so the game does match them. `carddb.py` now (cache version 13): cards of the author's sets
(`AUTHORS_MODS` = dzbt09, dzbt10, dzbt11, dzlbt02, the same list as check_name_parts.py) match on the English name,
and the loader's own parts 184-203 match on the English name for every mod card. Our own mods keep the stricter
rule. Test `AuthorsNameParts`; `test_mod_conditions` passes again.
Still unmatched under the stricter rule, not tested in the game: 238 Stark (EB08/034), 242 Land (BT11/052,
DZ-BT12/064, /073, /FR44), 257 Hermit (BT14/044), 403 Phantom (D-PR/1234), 410 Witch (BT17/051, D-PR/1364) and the
0x7F00 parts on mods/pr promos (Sybilt, Sperod, Daikaiser, Nutcrumbs, Titi, Nebula Knight, Serius). Short parts like
Land / Witch can be plain substrings that should not match; the mods/pr promos are the donor's cards and may deserve
the author's rule too.

## Pass nine (2026-11-10): the codes still met in play

- Actions 192 / 193 (statuses 94 TreatHaveSpecifyValueUnit / 95 TreatNormalUnit): an order card called as a unit
  (D-PR/500 Eingarten, D-BT07/042 Freischutz Maximum). `Inst.as_unit` + `Game.card()` give it the unit type and the
  stated original power until the duration ends or the called card leaves the field. Exe: card_unit_kind_is
  0x140117ef8 answers "unit" under status 95; the original-power getter 0x1401163a0 reads status 94's amount.
  Not mirrored: amount2 (critical, own reader sub_140112660; vgsim's critical is 1 anyway) and the CONT form of 193
  for a card in the deck (DZ-BT06/029, durations 0x16 / 0x17).
- Action 286: FightActRide on the opponent's VC (0x1403001a0), Stil Vampir BT03/001.
- Action 361: power + the original power of the cards this ability called (per_x second switch 0x1402f8878, result
  type 3), Blond Ezel BT06/004.
- Condition 223: no PutSelfOrderZone record (history 0x19) of the row's card this turn; the record is now written
  (FightActPutOrderZone 0x1400ef5d3).
- Condition 280 (sub_1402ebc90): this card is boosting an attacker that passes the row's subject pair.

Open list after this pass: actions 192, 193, 286, 361 and conditions 223, 280 are closed. Met in play now: action 321
(24 hits), action 282 (4), "call without circle" (4, all formats). Standard hunt 794 decks 0 crashes; all formats 1394
decks 0 crashes; four exe checks 0. Tests: `Pass9`.

## Pass ten (2026-11-10)

- Condition 257: as 223 with history 0x2b PutOrderZone (case 0x1402e6517, also negated).
- Condition 335: you went first (game +0x6a8 == you; condition 1 is the same compare with setne; the field is set
  with the first turn player in sub_1400dfd80).
- Condition 146 (sub_1402ed3e0): the query's last card (none: this card) is on a back row circle (sub_140125fc0:
  positions 2 / 5 / 6).
- Condition 241 (sub_1402e2760, negated): another card of yours with this card's name has a SelfRearguardRetreat
  record (history 6) this turn. The walk stops at the first card of yours that does not share the name (as the exe).
- Action 158 (status 78 AttackVanguardFromBCGradeGE): CONT, attack a vanguard of grade >= amount from the back row.
  The status reader is not read: meaning from the enum name.
- Action 491 (ours, status 511, README): no set orders without race `amount` (0 = 77) can be played, the granting
  card excepted. Set orders an effect puts into the order zone are not gated.

Left open on purpose: action 57 MoveHorizontal (a new move kind for players / the Lua AI, and which circle pairs
count is unread), actions 36 / 450 / 501 (column and extra-target battles need a new attack target kind in engine,
players, lua_ai and train), 308 / 297 / 410 / 490 (readers unread).
Static list after this pass: 61 lines in `todo.py`. Hunts as after pass nine (321, 282, "call without circle").
Tests: `Pass10`.

## Pass eleven (2026-11-10): attacks that also battle other units

`Game._also_battled` adds extra targets in front of the chosen one when an attack is declared (no new move or target
kind, so players / lua_ai / train are untouched):
- action 36 (status 20 AllBattleVerticalUnit, CONT): the other unit of the chosen target's column. Shortcut: the
  column is the chosen target's, not a free column choice; the status reader is not read (enum name + card text).
- action 450 (ours, status 498): the unit on the opponent's RC select 0 chose, when this unit attacks a vanguard.
- action 501 (ours, status 513): the marked units, on every attack of your "Superbia" (part 230) vanguard.
Units that cannot be attacked or are locked are skipped. Test `AlsoBattled` (a real attack holds both targets).

## Pass twelve (2026-11-10): five events

Fire sites read from the exe (several are missing from data/exe_fire_sites.json, whose scan did not see them; note
the file's top key is "events"):
- 207: FightActPutDrop 0x140333dc2, previous zone 9 = hand; dispatcher case 0x1402d5cad (this card, your turn).
- 241: 0x140334239, from RC (sub_14011a2a0) or hand, turn player's battle phase (phase 5).
- 276: placed events sub_140315350 at 0x1403155cf, from the deck (previous zone 8), the owner's turn.
- 459: 0x140315b0c, every placed unit; the dispatcher case 0x1402d60f2 wants the battle phase.
- 441: FightActStand 0x14033dd87 (by an ability), dispatcher case 0x1402d5418 (your unit in this unit's column).
Previous-zone codes seen: 8 deck, 9 hand, 0xA soul.
Still open among events: 325 / 436 / 326 (Stand; dispatcher cases 0x1402d58cb / 5bbb / 539a not mirrored), 39, 92,
217, 249, 253 (no fire site found by immediate search either: 253 has none at all), 168 / 327 / 405, 204, 292, 319,
428, 435, 630 (ours). Test `Events12`.

## Pass thirteen (2026-11-10): three more events

- 325 (FightActStand 0x14033dd28): dispatcher case 0x1402d58cb = sub_1402d86f0 (the source is your card) + the column
  test + sub_1402d7b10 ("your other card"). In SRC_YOUR_EVENTS, COLUMN_YOUR_EVENTS and OTHER_EVENTS.
- 436 (Stand 0x14033dd61 / dd74) and 435 (FightActRetreat 0x140338e94 / ea7): fired to both players; case
  0x1402d5bbb = your source, on VC, then the plain filter tail sub_1402d79a0 (as 238).
Test `Events13`. Zone low 0x17 (flag 0x61e "in front of", both players) was looked at and not finished: the test
sub_140126060 walks a position table at 0x14074e3f0 (2 1 1 2 / 5 3 4 6) and `_in_front` covers your own side only.

## Pass fourteen (2026-11-10): three zone lows

- 0x17 (both players, flag 0x61e "in front of this card"): `_in_front` now follows the exe's column chains
  (sub_140126060, table 0x14074e3f0: your back, your front, their front, their back; your left faces their right).
- 0x35 (flag 0x616): called to RC this turn. Live card +0x64 == the turn number the query builder copies from game
  +0x33dc to q+0x644. vgsim keeps `Inst.placed`, set in `Game.call` only (rides do not set it).
- 0x85 (a word write = flags 0x612 + 0x613): not an over trigger and not a heal trigger.
Position codes: 1 VC, 2 back centre, 3 / 4 the front RCs, 5 behind 3, 6 behind 4. Test `ZoneLows14`.

## Pass fifteen (2026-11-10): four zone lows through three query flags

query_flag_checks 0x14011ce50, new per-card tests in `FLAG_TESTS`:
- 0x628 (0x14011dc4c): the card shares a name with one of its owner's units (query zone 1 + cards_share_name).
  Lows 0x4E (alone) and 0x91 (+ 0x602 face up).
- 0x639 (0x14011e533): shares NO name with its owner's units (zones 2 / 14 / 3). Low 0x79.
- 0x624 (0x14011d99b): its grade is the grade of a card the running ability revealed (result type 0x1c; status
  0x85 extra grades not mirrored). Low 0x47 (the opponent's).
Test `ZoneLows15`. Zone lows still open: 0x26, 0x57, 0x63, 0x7E, 0x81, 0x9F, 0xA4; zone highs 0x4F, 0x6F, 0x70,
0x7B, 0x81, 0x8F.

## Pass sixteen (2026-11-10): three zone highs that read this turn's history

These highs have no case in zone_high_resolve (default 0x1400b8ea7); target_collect 0x1400b2790 handles them
(switch at 0x1400b28f1, value - 16) with a history query sub_14014ffa0:
- 0x6F (case 111, 0x1400b3d20): StandTarget records (history 0x30) whose source is this card = the units this
  card's abilities stood this turn. vgsim: `Player.stand_targets` (source, unit), written in `Game.stand`.
- 0x70 (case 112): EntryRearguardFromDrop (0x33) = your rear-guards placed from the drop this turn.
- 0x8F (case 143): EntryRearguard (0x32) = your rear-guards placed this turn.
Open: 0x7B and 0x81 (cases 123 / 129 read history 0x4b Select, which vgsim does not write), 0x4F.
Test `ZoneHighs16`.

## Pass seventeen (2026-11-10): zone highs 0x7B and 0x81

target_collect cases 123 / 129: this turn's Select records (history 0x4b) whose source is this card; 0x81 keeps only
the cards still on the field (sub_1401190b0). vgsim: `Player.select_targets` (source, card). Shortcut: the record is
written when an effect uses the chosen cards (target high 0x1B), not at the select itself. Inside the selecting
ability 0x7B returns its own selection (with the chosen circle, for a call). Test `ZoneHighs17`.
Open zone highs: 0x4F only.

## Pass eighteen (2026-11-10): zone lows 0x57 and 0x7E

- 0x57 (case 87, 0x1400b6ac3): the same name as your vanguard (vanguard_of + query_add_same_name) OR a Product order
  (criterion 0xC = 0xE).
- 0x7E (case 126): grade <cmp> the grade of the opponent's vanguard (vanguard_of the other player + sub_1400b1de0).
Left open: 0x81 and 0xA4 call cards_share_name / query_add_same_name with mode 3, whose meaning is not read (0x81:
flag 0x62f; 0xA4: flag 0x62d); 0x63 (flag 0x632), 0x9F (flag 0x641), 0x26 (flag 0x5FC + sub_14014cb40).
Test `ZoneLows18`.

## Pass nineteen (2026-11-10): zone lows 0x81 and 0xA4

The name routines take a mode (names.txt, card_has_name 0x1401257e0): 1 equal, 2 contains, 3 not equal, 4 not
contains. So:
- flag 0x62f (0x14011e052, cards_share_name mode 3): a different name from this card; flag 0x62d (0x14011e017): no
  keyword 0x11. Both in `FLAG_TESTS`.
- 0x81 (case 129): flag 0x62f + grade <cmp> your vanguard's grade (0x1400b600f).
- 0xA4 (case 164): a name not equal to your vanguard's (query_add_same_name mode 3) + flag 0x62d.
Open zone lows: 0x26, 0x63, 0x9F. Test `ZoneLows19`.

## Pass twenty (2026-11-10): events 168 and 405

Placed events sub_140315350: when the effect's source is on VC (trigger_source_on_vc_check) and the placed card is a
rear-guard (sub_14011a2a0), fire_event_source 0xa8 (168) and 0x195 (405) to the owner. 168: dispatcher "your card";
405: case 0x1402d5b5d = the column test, then the source-on-VC case 0x1402d5ae1. Test `Events20`.
Looked at, left open:
- 292 (FightActBoost 0x1400e4eba): fire_event_source per boosting unit; which of the two cards is the event card
  and which the source is not settled (r12 vs the list entry).
- 204 (FightActPutSoul 0x140335e8e): event_core_walk with the list at act +0x140; dispatcher case 0x1402d5d0a =
  trigger filters, your turn, sub_1402d6f00 (unread). Probably a counted event like 148 / 206.
- 428 (FightActMoveGuardian 0x140316108): fired only when the player equals r13w (unread).

## Pass twenty-one (2026-11-10): event 292

FightActBoost passes the same two card refs for every boost event: the event card ([rbp+0xb28], from r12) is the
booster and the second card ([rbp-0x70]) the boosted unit, as at 0x1400e4dd7 (event 250, already mirrored that way).
292 (0x1400e4eba) is fired with them once per boosted unit, with no gate. vgsim: `fire(292, booster,
fsub=attacker)` next to 134. Not mirrored: the same fire for boosts an effect adds (action 165). Test `Events21`.

## Pass twenty-two (2026-11-10): events 326 and 327

Both are fired to the OTHER player (register bp where the owner's events use di): 326 in FightActStand at
0x14033dea6 (every stand), 327 in the placed events at 0x140315ae7. Dispatcher case 0x1402d539a: grade, trigger
filters, sub_140126030 on the event card's position (1 / 3 / 4 = the front row), then sub_1402d8500 (not read).
vgsim: `fire(326 / 327, unit, player=1 - owner)` + a front-row gate in `_trigger_check`. Test `Events22`.

## Pass twenty-three (2026-11-10): 27 of the last 29

Open after this pass: actions 321 and 282 only (two attempts used on each: ask the user before a third).

### Zone codes
- **Low 0x26** (and its twin 0x1D): zone_low cases 38 / 29 (0x1400b7846 / 0x1400b77db) take the LAST card of select 0
  (sub_14014cb40(store, 0), entry +0xd0), make it the query's reference card and set flag 0x61f (its column). No
  card: flag 0x5fc. Case 38 also switches to the opponent. vgsim: `zone_cards`, with `_same_column`.
- **Low 0x63**: flag 0x632, tested at 0x14011e1ac: query zone 0x2a (order zone) of the card's owner, then
  cards_share_name mode 1 with each: a shared name drops the card. `FLAG_TESTS[0x632]`.
- **Low 0x9F**: flag 0x641, tested at 0x14011e97f: the card has a gauge of kind 1 (sub_140116da0(card, 1)) and the
  reference card (this card) is in its gauge list (sub_140116d10). `FLAG_TESTS[0x641]`.
- **High 0x4F**: no case in zone_high_resolve or target_collect; cost_req_candidates tests it by hand at
  0x1402dd337: query zone 3 with the name of card 0x1130 (Noblesserose), plus the fighter's gauges with an owner
  unit and kind 1 (+0x58 == 1). `_zone_cards`.

### Actions
- **57** status 27: the move list 0x140135980 adds the row neighbours (maps 0x140125e20 / 0x140125ec0: 2 <-> 5,
  2 <-> 6, 3 / 4 -> 1) when the player card or the card has the status; the destination test 0x140136110 allows
  position 2 (BC) only with the status and never the VC. So: BL <-> BC <-> BR. vgsim: moves ("swap", "HL" / "HR").
- **215** status 108: in the different-names count 0x140316920 (flag r8b, 1 from condition 72), a soul card of the
  counting player that the status covers adds its names WITHOUT the "already seen" test (0x140316a89 -> 0x140316ae3).
- **227** status 113: FightActCall 0x14032e94a: a called card with the name of card 0xb4a (Plant token,
  sub_140169080) and the status on the player -> FightActPutGauge(player, the first status giver, kind 1).
- **228** per_x second switch case 228 (0x1402f7ed4): sub_140116da0(this card, 0) = the gauges on THIS card, any
  kind (sub_1401351f0 skips the kind test for 0), / amount * amount2.
- **229** status 114: cost_req_extra 0x1402deca0 (cost types 7 / 19 / 29, zone high 3): the fighter's gauges that
  pass the cost's query join the candidates. A gauge paid this way goes to the drop zone.
- **267** status 136: card_extra_names -> 0x1403128b0: the names of the owner's soul cards (query zone 9) with name
  part 0x24 are added. vgsim reads the card's own CONT row in `Game.names` (as `_only_name` does), the deck is not
  a CONT holder.
- **297** status 161: guard confirm 0x14016bfc1: counts the cards from hand (position 9), notes a Sentinel
  (keyword 1) and the different grades; without a Sentinel the call is refused when the status value > the count or
  > the number of grades. vgsim calls guardians one at a time: each of the first N has a new grade.
- **308** status 166: only reader 0x1400abf8f in the ability's usable check: sub_140119f30(card, 0xa6, this
  ability's row) -> not usable. `Game.lost_ability` in `_trigger_check` and `_act_moves`.
- **350** status 194: 0x1403381e0 (call, the replaced unit): an entry whose source (+0x60) is the calling
  ability's card -> the unit goes to hand. Player flag `call_over_to_hand` = the CONT holders.
- **410** status 229: status_apply 0x1402f9cb5 skips a card of the other player that has it; the move gates
  0x140114e30 / f80 / 5030 / 5110 treat it like status 219; 0x140117d60 (query flag 0x606) like status 8.
  vgsim: `interp._affectable` in `targets`. Not mirrored: the opponent can still CHOOSE the unit.
- **490** ours (README): the status is stored and read in `Game.call` (origin Prison, frame card 99999). vgsim has
  no card 99999 and does not play the Prison's own ability, so the reader never fires yet.
- **0**: the dispatcher has no case 0. DZ-BT12/061 #0 has an empty effect row (no target, no action): a no-op.
- Side fix: player effects "until end of that battle" (until -1) were never removed; the battle close now does.

### Events
- **39**: damage step 0x1400d182d keeps 0x27 in r12: per booster, fired at 0x1400d1909 when the ATTACKER is a
  vanguard (after 28; 30 = r13 when the hit unit is a vanguard).
- **92**: close_step_events 0x1400d04cd: the target is a vanguard and its grade >= 3; to the attacker.
- **204**: FightActPutSoul 0x140335e77: event_core_walk once with the act's list. Dispatcher 0x1402d5d0a: trigger
  filters, your turn, one card of the list was a rear-guard (sub_1402d6f00 -> 0x14011a2a0), then the count compare
  (sub_1402d7670 cases 148, 204, 206, 263, 414, 427, 462 compare the list SIZE). `Game.soul_batch`.
- **217 / 253**: status_append 0x14032ae6c keeps 0xfd in ebx and 0xd9 in edi: status 0x6f (Final Burst) fires 217
  then 253, status 0xa (Final Rush) fires 253, to the status owner, event card = the effect's source.
- **249**: FightActAbilityOverDress state 6 (sub_140322fb0, 0x140323008), to the card's owner, the card itself.
- **319**: FightActRetreat 0x140338c60 / c70: to both players. Dispatcher 0x1402d5dba: your turn, column test
  0x140126260, the left position is front row (0x140126030), the card was a unit of either player (0x1402d6bd0).
- **428**: guardian placed events 0x1403160fd: only when the card's owner (di) is the act's player (r13w = the
  act's +0x194), so not when an opponent's effect puts your card on GC.
- **630** ours (README): rows 630-639 never match; `Game._extra_trigger_effect` runs the first {Drop} row of the
  checking player before the trigger's own effects (`_trigger_effects`, split from `_reveal`). One round only:
  vgsim has no status 53.

### Duration 7 and trigger filter 12
- **Duration 7**: the effect row's low duration word (+0x7c) is mapped by 0x1402f6710: 1 -> 4, 2 -> 3, 3 -> 9,
  4 -> 8, 5 -> 7, 6 -> 0xa, 7 -> 0xb, into the status record's +0x14 (status_build). FightActUpdateAdditional
  (0x14032bdb0 -> 0x140113070) removes the statuses of one end kind; trigger_check_update state 18 (0x1400ccb5b)
  makes one with kind 0xb. So 7 = until the end of the trigger check that ends next. `until_of` -> -2,
  `Game._check_end`.
- **Trigger filter 12**: record_filter_pairs case 12 (0x1400b204c): the event card has status 0x3e (a Friend).

### Checks after the pass
Tests 468, one known failure (`Coverage`: 299, 207, 906, 907, 908, condition 1067). Force 5123: no errors. The four
exe checks: 0. Hunts: see the hand-over note.

### New helper scripts (tools/vgsim_std)
`fires.py N ...` (fire sites of an event: `mov edx, N` + a fire call; an event with no hit is kept in another
register, search `BB / BD / BE / BF / 41 BC..BF <imm32>`), `calltargets.py`.

## Pass twenty-four (2026-11-10): actions 321 and 282 (third attempt, with the user's OK)

The two earlier attempts read per_x_amount only. The missing half is `status_amount_adjust` 0x140302340
(FightTableAbility vf40 `table_status_amount`): it runs PER TARGET at resolution, on the status value and amount2
(record +0x24), and has its own action cases after the switch (0x14030253a: 282, 302, 320, 321, 361).
- **282** (0x140302752, the code of 168): value - sub_1401173e0(target). The value is per_x's case of 32 = this
  card's power, so the target's power increases or decreases to this card's power.
- **321** (0x140302645): card_grade(target) / value * amount2 = + amount2 per `amount` grades of the TARGET.
- Also there, not open: 320 = minus the target's original power (sub_1401163a0); 302 / 361 = the sum of the original
  powers of this ability's result cards of type 0x2d / 3.
vgsim: `interp.effect` cases 282 and 321. Test `PerTarget24`. `todo.py` lists nothing now.
Lesson: an amount that depends on the TARGET is never in per_x_amount; look in status_amount_adjust.

## Pass twenty-five (2026-11-10): the two "not verified" points, settled from the files

**Event 249 and XoverDress.** The exe has two act classes: fight::FightActAbilityOverDress (update 0x140323180,
state 6 -> sub_140322fb0 fires 249) and fight::FightActAbilityXOverDress (update 0x1400c57b0). The second fires only
153 (0x1400c5bef, after the RC placed events 0x140315350) and never 249; the exe holds 0xf9 as an event in one place
only. vgsim: `Game.overdress` fires 249 for overDress and 153 for XoverDress. Test `test_placed_by_overdress`.

**Name parts 238 / 242 / 257 / 403 / 410 and the 0x7F00 parts.** No game look is needed: the two installs differ,
and both are readable.
- This game (ModLoader): `modloader/cache/runtime/name_parts.tsv` gives these parts plain English needles (Stark,
  Land, Hermit, Phantom, Witch) and mod cards carry English names (`dd2_modloader.cpp`, kDonorNameFragments comment;
  user tests "Raizer" / Phoenixraizer and Nannaclir). The stock contains-compare therefore says YES for every mod card
  whose English name holds the text, also by accident.
- The author's installer / tester add-on: Japanese names, matched through name_part_mod_jp.h, so the accidents do
  not match there.
- The accidental matches in THIS game (cards that count as something they are not):
  EB08/034 Starker Wind as "Stark" (238); BT14/044 Mystical Hermit as "Hermit" (257); D-PR/1234 Phantom Aria Demonic
  Lady, Flauros as "Phantom" (403); BT17/051 Witch Doctor of the Dead Sea, Negrobolt and D-PR/1364 WitchingVibrato,
  Lifel as "Witch" (410). The same through the engine's English text for retail parts (name_parts_en.c):
  EB07/025 Battle Sister, Maple as "Maple" (11), BT12/018 + S10 Miracle Pop, Eva as "Eva" (25), D-PR/1283 / 1284
  Verticalong Sorceress as "Vert" (135). Part 242 "Land" is used by no ability row.
- The 0x7F00 parts (Sybilt, Sperod, Daikaiser, Nutcrumbs, Titi, Nebula Knight, Serius) are used by no ability row
  (only by the loader's own hand-written abilities, which vgsim does not run): nothing to mirror.
- vgsim keeps its rule (both installs must say yes), so it answers "no" for the accidents: right for the card game
  and for the add-on, but NOT what this game does for those ten cards. `check_name_parts.py` knows the mod-part
  accidents (NOT_THE_PART) and skips them; the three retail-part ones are not in it. Fixed in engine 10.6.134
  (name_part_not.h, BUILT in output/engines/engine_10_6_134, not installed; notes/vgsim/name_parts_20261110.md); vgsim and the lint
  read the same list.

## Pass twenty-six (2026-11-10): the leftovers list

- **"call without circle"** (5 all-format hits, Granblue / Nightmist decks): BT06/031 Deadly Nightmare's ACT selects
  0x230000 with call mode 2 (the select picks the circle) and its call effect targets 0x230000 = this card, a plain
  card. Action 4 now takes the circle the step's select chose for that card. Test `Leftovers25`.
- **Coverage test**: tests added for actions 299, 207, 906, 907, 908 and condition 1067 (other sessions' codes). The
  suite passes with no failure for the first time.
- **Action 410**: the exe's effect executor sub_14030e470 drops a protected card from the target list (0x14030e4fa ->
  0x140117d60: status 8 / 229, owner differs), as vgsim's `_affectable`. Query flag 0x606 (0x14011d26e) would keep
  it out of a select, but no instruction writes 0x606 (byte, word, dword, movups and lea searches). So the opponent
  CAN choose it in the game too: not a shortcut any more.
- **Action 297**: vgsim forces the guards to continue until N grades are reached and lets a Sentinel lift it, which
  ends where the game's batch check ends (same pattern as status 22). Not changed.
- **Status 53 ActivateTrigger = action 95** (new, found here; `todo.py` missed it because no hunt deck holds its
  cards D-BT03/005, D-BT12/008, D-SS11/SEC11): a player status read only by trigger_check_update state 7
  (0x1400cbecf via 0x140133770, default 1): trigger effects resolve while the round counter +0x1a8 is below it.
  vgsim: `Game._trigger_round` / `_trigger_done`; event 630 now runs once per round. Shortcut: an over trigger is not
  repeated. Test `TriggerRounds25`.
- **Effect damage**: an ability's damage checks are now full trigger checks with trigger effects
  (`Game.queue_effect_damage`, driven by `_effect_check_step` in `_run` before the ability goes on). The old
  `effect_damage` (no trigger effects) stays for the dominate attack and test_codes_m3 (another session's).
  Shortcut: while a battle's own trigger check runs, the queued checks wait for it. Test `EffectDamage25`.
- **Action 490**: stopped after two attempts. Card 99999 is made in code (0x140137668, next to the player card) but
  has no ability rows in any table and no hard-coded ability class was found, so where the Prison's call ability
  comes from is not read. vgsim has no Prison call at all (a missing mechanic, not only action 490).

## Found, not fixed
- DZ-BT12/061 Impassive Brave Shooter #0 (our mod): the row has an empty effect (no target, no action) where the
  text gives "{AUTO}: when this unit is retired from GC, you may put this card into soul", and no condition for
  "the fourth battle this turn or more": the card is only {SHIELD}+10000 for EB3.
- DZ-BT04/002 Aelquilibra #1 step 1: rows are damage (action 26), then action 237 -10000 with duration 7. vgsim
  runs the effect damage's check at once and without trigger effects, so the status is applied after it and stays
  until the opponent's next trigger check ends. In which order the exe runs the two acts is not read.
- BT17 Phoenixraizer Drill-wing (user screenshot, 2026-11-10; mods/vintage_bt17 belongs to another session):
  (1) the printed face says BT17/007EN, the mod has Drill-wing as BT17/017 (id 12717) and Star-vader, Venom Dancer as
  BT17/007 (id 12707): one of the two numbers is wrong; (2) ability #1 selects `zone=0x30007` = any front row
  rear-guard, the text wants "with a unit in your back row of the same column": that part is not encoded.

- `force_std.py`: 3 errors "no vanguard" (D-BT12/040 #3, D-BT12/064 #3, D-PR/327 #2). The forced board sets an Arms
  card as the vanguard, or uses the vanguard as the event card. Real play has 0 crashes.
- The test "every implemented code has a test" fails on actions 299 and 207. Another session added them to
  `interp.py` without a test.
