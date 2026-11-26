# GUESS audit (2026-11-09): every "GUESS to test" row settled without the game

User: "do all the guessed effects, don't want guessed, want confirmed". Every `_close` that said GUESS in a set's
hand_encodings.py / lc_encodings.py (26 notes, BT11 to BT17) was checked against the exe (vgre disassembly, the Unicorn exe
checks `vgsim oracle selects|triggers|trigfilters|conditions`), retail rows of the same shape, or the engine source. No GUESS
note is left; each now reads "exe-checked 2026-11-09" with its evidence. Nothing was seen in game: "confirmed" here means
"the exe reads the row this way", not "watched on screen".

## One real bug found and fixed
- **EB11/006 Deirdre, EB11/014 Dana** ("your opponent chooses a grade 0 from their drop zone and calls it"): the select was
  zone 0x60011 with chooser 1. A chooser-1 select reads its zone from the CHOOSER's side (retail D-BT08/034 "your opponent
  chooses three cards from their drop" = 0x60001 chooser 1; D-BT06/045 0x11000e = your Prison), so low 0x11 ("opponent's +
  grade") pointed at the effect player's own drop zone. Now 0x60009 (low 9 = the grade compare on the chooser's own drop).
  vintage_eb11 0.1.5. EB12's copy of the helper is fixed too (no EB12 card uses it).

## Exe facts used
- **Exe checks**: all four pass for vintage_bt11, td10_td11, bt12, bt13, bt14, bt15, eb07_eb08_td12, fc02, eb11, eb12, bt17 =
  every selector (zone, filters, grade), trigger grade / high half, trigger filter pair and condition in those mods is read by
  the exe as written.
- **Zone low 4 = REST**: zone_low_qualifiers case 4 sets query +0x5ff; query_flag_checks 0x14011d253 tests it with card_is_rest
  (0x140119150), next to low 5 / +0x5fe / card_is_stand.
- **Zone low 0x1f**: 0x1400b60fe takes the LIVE card (record +0xd0) of the last record of select 0's chosen list and calls
  query_add_same_name_live: any zone high, and the name survives the card leaving the field.
- **Event 303** (your vanguard's drive check reveals): dispatcher case 0x1402d52f0 "your card (this one too)".
- **Actions take the effect's target list** (effect dispatcher 0x1402f5140, [rbp+0x11b0]): 10 (0x1402f9e50), 22 (0x1402ff500),
  132 / 167 (one handler 0x1403001a0, stand / rest flag), 136 (0x1402fa940), 137 / 319 (0x1402fd2f0): a chosen card works
  wherever retail uses a zone.
- **Costs**: every cost type takes its candidates from the cost selector (cost_req_candidates 0x1402dcd80).
- **Chooser 1**: the query is built for the chooser (see the bug above).
- **Drop-zone AUTOs**: retail D-BT04/110#0 (circle 9, select 0x230000, call) and D-BT06/008#1 (with [CB1]); events fired with the
  game's fire_event reach them.
- **Scheduled rows** carry costs in retail (D-BT07/015#1, D-BT09/014#2) and resolve on their own card.

## The rows
| Card | Question | Settled by |
|---|---|---|
| BT17/004 #1 Mega-flare | zone low 4 = REST | exe (card_is_rest) |
| BT17/052 Pinot Blanc | event 908 reaching the drop zone | retail drop-zone AUTO shape + fire_event |
| BT17/056 Tamara | zone low 0x1f on looked cards | exe (0x1400b60fe) |
| BT17/060 Heat Wing | event 303 while this unit is the vanguard | exe (dispatcher case) |
| EB11/001 Fianna #2 | zone low 0x2E on a cost zone | exe (cost selector) + selector check |
| EB11/006, 014 | chooser-1 select on the opponent's drop | **wrong, fixed** (see above) |
| EB11/024 Lifecher | kind 43 on zone 0x10001 | exe condition case + condition check |
| FC02/013 Kasumi Rogue | select on the event card, action 136 on a chosen card | retail BT07/001#0 + exe (136's handler) |
| FC02/023, PR/0159 | zone low 0x1f after the card left the field | exe (live card) |
| BT11 helper (event 30) | trigger grade 3+ | exe trigger check |
| BT11/025 | action 137 on a chosen card, step 1's condition | exe (137's handler) + condition check |
| BT11/004 | Counter Blast filtered by name part | exe (cost selector) |
| BT11/090 | ride (132) from the looked-at cards | exe (132 / 167 handler) |
| TD11/001 | two locks | built as two retail lock steps (the note was stale) |
| BT11/001 | damage zone select 0x70001 -> hand | selector check + exe (action 10) |
| BT12 helper (return to soul) | target 0x6b + action 22 | retail BT05/034#2 target + exe (action 22) |
| BT12/005 | count on zone 0x10066 | exe (0x1400b7d71) + condition check |
| BT12/004 | bind cost on the deck top | exe (cost selector, zone high 0x19) |
| BT13/008 | a cost on a scheduled row | retail scheduled rows with costs |
| BT13/029 | action 167 from the deck | exe (132 / 167 handler) |
| BT14/056 | "hits a vanguard" as "the opponent's vanguard is being attacked" | logic of the hit event + exe checks |
| BT15/007 Venus Luquier | sum-of-grades select with a fixed grade | superseded: engine zone low 0xFD (10.6.86), self test + vgsim |
| BT15/079 | scheduled row after a call from the soul | retail action 65 on this card |
| EB08/002 | event 307 with a name filter | exe trigger-filter check |

## Limits
- Several older notes were stale (the built row had already changed: TD11/001, BT15/007, BT11/025's action). The notes now
  match the built rows.
- APPROX notes are untouched: they are known, deliberate differences from the printed text, not guesses.
- vgsim's scenario check "resolved" the EB11 rows while they read the wrong drop zone: it compares what happens, not whose
  cards. The chooser rule is mirrored in vgsim (select_cands flips the owner), so the fights now use the opponent's drop zone.

## Result (2026-11-09 late)
vintage_eb11 0.1.5 INSTALLED (game closed, never started): 61 / 61 rows, scenario 0 flagged, 6,600 fights 0 crashes, exe selector
and condition checks 0; Deirdre's row completed 890 times and Dana's 1,130 in the fights. vgsim's card cache rebuilt (9,848 cards).
