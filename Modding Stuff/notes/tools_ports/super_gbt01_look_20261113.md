# The Super mod's G-BT01 (looked at 2026-11-13)

Read only (`vgsim/cache/carddb_super.pkl`, built from `F:\DD2 Super mod`). Scripts were scratch, not kept.

## What is there
- 121 G-BT01 printings: 86 units, 19 triggers, 16 G units (type 22; 5 are SP reprints, G-BT01/S01..S08). 105 have text, 102 have ability rows; no card with text lacks rows.
- 83 of the 102 use only event / condition / cost / action numbers our own cards already use. None of the 102 use a number that only
  OUR mod cards use (no clash with our custom ranges).
- 19 need numbers our engine has not got: action 833 (5 cards), event 499 (4), condition 392, condition 748 and actions 460 / 818 / 821 / 848 / 950 / 951 (3 each), actions 817 / 975 (2).

## Played in vgsim (Super pool, greedy vs greedy)
- Only 68 of their 11,560 lists hold 6+ G-BT01 cards (one holds 25+). 272 fights: 0 crashes, all finished.
- 45 G-BT01 cards played, 36 with abilities; only 2 hit "not implemented": G-BT01/006 Dragonic Overlord "The X" and
  G-BT01/039 Ruin Disposal Dragon (condition 392). The other 34 ran, which says nothing yet about doing the RIGHT thing.
- The other 76 G-BT01 cards are in none of those decks: not played.

## Their G-TD01-03 rows vs ours (both built)
- 26 of 40 cards identical, 14 differ. Examples:
  - G-TD01/001 Mystery-flare: they have the "when this strides" AUTO; ours has two empty CONT rows instead.
  - G-TD01/006 Amber: the condition is 44 in theirs, 5 in ours.
  - G-TD03/004 Full Bloom: they put the shuffle in the same step; ours puts it in a separate step.
  - G-TD02/018 Healing Pegasus: ours has a hidden row, they have none.
- So their rows are a useful second opinion: check each difference against the card text and the exe before taking either side.

### All 14 checked (2026-11-13): no row of ours changed
- "if this unit is boosted" (Amber, Knight of Twin Sword, Gladiolus): ours = condition 5 on zone 0x32 (a unit boosting in this
  battle, on an RC), theirs = condition 44 (this card is the boosted attacker, retail D-BT02/088). For an RC attacker these are the same test.
  Ours also sets flag 0x10000 like retail optional-cost rows (BT06/005); theirs doesn't.
- Altmile front row: ours = front-row rear-guards (0x3/7) + this unit (0x21); theirs = all front-row units (0xC/7, retail DZ-BT02/007).
  Same units: the CONT is on {VC}, so "this unit" is the vanguard.
- "Same card name as that unit" (Arborea, Ahsha, Full Bloom, Gladiolus, Daybreak): ours = action 174 + condition 159 / zone low
  0x7F, Ahsha 0x10082 and Full Bloom 0xE2. These are the exe-checked forms (oracle, engine 10.6.143). Theirs uses other zone lows: keep ours.
- Gunnergear / Millius ACT: we pay the cost in step 0 and search in step 1; theirs does both in one step. Same play.
- Gablade / Arborea Stride: theirs adds Stride rows with their own numbers (condition 748, actions 848 / 950 / 951). We Stride from
  row #0 (gunits.c). Their numbers mean nothing to our engine.
- Heal triggers Uluru / Pegasus: ours have one empty hidden row (retail heal triggers have none). Harmless, left as is.
- **Real gap: G-TD01/001 Mystery-flare Dragon's extra-turn AUTO.** Ours is still TEXT ONLY: there's no retail extra-turn action
  (schedule B2). Their row shows the shape:
  - event 14 (attack hits), on VC;
  - reveal the top 4 (action 8, zone 0x1E0000);
  - condition 100 = 4+ different grades among them (retail DZ-BT07/112 uses it for the soul);
  - CB4;
  - their action 369 = extra turn;
  - shuffle.
  Our engine had no extra-turn action (369 is an EVENT number with us). DONE 2026-11-13: engine 10.6.149 action 910 reuses
  the game's own extra-turn push (retail Liael=Odium, 0x140090f50); vintage_g_td01_td03 0.1.1 encodes the row. Both INSTALLED 2026-11-13, not seen
  in game yet (see notes/sets/g_td01_td03_20261112.md).

## Use
When we build G-BT01:
1. Take their rows as the draft for the 83 cards.
2. Run our vgsim checks (describe / visual / oracle) on every row.
3. Encode the 19 by hand, or add their numbers to our engine.
Also take their EN/JP text and name parts.
