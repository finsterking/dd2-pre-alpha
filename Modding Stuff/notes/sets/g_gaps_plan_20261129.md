# G gaps plan: every text-only G ability, grouped by the piece it needs (g-gaps lead, 2026-11-29)

User 2026-11-29: "we cant play it unless its built", "get an agent to do those 372 cards".
Input: `notes/sets/g_parked_abilities.json` (388 keys, 377 of them in `output/not_built_20261129.json`), 193 INEXACT rows after.
Work files (scratch, rebuildable): `H:\claude\claude\f8bf8e44a78c3aa1\30946025-c923-4c38-afb5-151f324d99ee\scratchpad\`
`parked_rows.tsv` (key, name, Super numbers, reason), `parked_texts.json` (+ printed text), `super_row.py` (decoded Super rows),
`decode_A.md` / `decode_B.md` (what each Super number means, by two helper agents; INFERRED from text + rows unless it says DLL).
Bench: `bench_ggaps` (vgsim + engine + addon + `engine_g` = copy of output/engines/engine_g_test, base in `.base_engine_g`).

Legend: **data** = a hand row with numbers our engine / the exe already has (no C); **map** = importer map (their number ->
ours, then re-import); **piece** = new engine code (gc1.c / gunits.c behind DD2_G_TEST + own flag, add-on hunk, vgsim mirror).
New numbers: 19xx (actions / events), never inside one of the author's "Numbers of" blocks (his 13.1.2: actions 920-979,
events 950-1009, conditions 1500-1559, statuses 650-689, filters 260-292, places 86-96, keywords 46 / 47).

## 1. Gyze, Neon Gyze and the six Zeroth Dragons (first: the deck is unplayable without them)

### 1.1 Facts checked in the sources
- The author's flip model (vgr_flip.c, his 10.6.231+): ONE card object; `g_vgrb_pairs {front, back}`; the FRONT id is the deck
  card and carries the rows of BOTH faces (gated by his conditions 1555 "shows its back face" / 1556 "does not"); his action
  975 flips a FRONT face that is on a circle to its BACK id in place (name / grade / power / type follow the id), fires his
  events 1005 / 1007; `vgrb_on_insert` turns a BACK face that is put anywhere but a circle back into its front.
- The real card G-BT14/001 is exactly that shape: Neon Gyze = the face it starts with (main deck, grade 0), Gyze = the face it
  flips to on VC, and Gyze never leaves the VC ("your units do not return to the G zone").
- Today's data is the other way round (commander 2026-11-29, view-only): pair {26401 Gyze front, 26400 Neon Gyze back}, Gyze is
  a G-deck card (copies 4) with a plain Stride row and NO abilities; Neon Gyze has copies 0 and four text rows.
- The Super mod (their ids 17519 Neon Gyze / 17520 Gyze): Neon Gyze #0 AUTO event 5 (ridden) -> their 995 (to the G zone);
  #1 / #2 CONT circle 6 (G zone) their 989 amount 0 / 1; #3 kind-8 row, their cond 734 count 1, cost discard 1 same name
  (zone 0x40057). Gyze #0 AUTO placed -> select 5 race-37 cards of the bind zone -> their 996; #1 CONT their 989 amount 2;
  #2 AUTO their event 499 0x7800031e (start of your turn) -> their 1066. All of it is DLL code: nothing to import.
- Zeroth Dragons' Ultimate Stride (ours, built): kind-8 row, cost 0x4002E discard 1 (same name as your vanguard), gate
  "kind 7 on 0x470002 >= 3" read by gunits.c GU_ULTIMATE. Event 1955 "this card is put into the G zone from VC" (gc1.c, DD2_GFIX,
  in the Tristen add-on; vgsim fires it in `_stride_end`) and the exe's action 164 FightActRemoval both exist; G-SD01/001 #3
  already uses 1955 on circle 23 (G zone).
- Exe statuses that fit Gyze's CONT as they are (action -> status table 0x140802920): 77 CannotRide (44) / 371 SkipRidePhase
  (204), 389 CannotCallNotThisCardAbility (215), 119 CannotNormalCall (59), 159 CannotAttacked (79), 14 CannotChoice (8),
  203 ChangeBasePower (103), 262 TreatGrade (133), 201 CanStride (101), 403 status 227 "trigger ... AppendAll".
- Zone high 0x33 = hand + drop, 0x47 = G zone (low 1 all, 2 face up, 6 other than this card).

### 1.2 "When it returns to the G zone, remove your G zone" (six dragons, 13 prints) - **data**
2026-12-07: the exe puts removed G units back into the G zone face up -> gc1.c card_valid_in_zone piece (g_text_only_vs_super_20261207.md, last section).
Hidden AUTO row on each Zeroth Dragon: `from BT01/073#0`, circle 23, event 1955, effect action 164 on 0x470001 (every card of
your G zone, the dragon itself too). vgsim: `_stride_end` -> 1955 -> 164 (both exist). Rows: G-BT13/001, 002; G-EB02/001;
G-EB03/001; G-BT14/002, 003, SR01-SR06; G-CB07/001 (#0 of each stops being INEXACT).

### 1.3 The dragons' "placed on VC" abilities
| dragon (prints) | steps | needs |
|---|---|---|
| Megiddo G-BT13/002, G-BT14/SR05, G-CB07/001 #1 | CB2; choose up to 5 cards from hand or drop; call to separate RC; +5000; they get "end of the battle this unit attacked: exchange with another rear-guard" | **data**: select zone 0x33 (their 905 -7 only adds the drop to the next select), grant by 363, hidden row = Super #2 |
| Zoa G-EB02/001, G-BT14/SR06 #1 | CB2; draw 1; call 1 from hand; it gets CONT "cannot be chosen, power 99999" + AUTO "deals damage to a vanguard -> the opponent loses" | **data**: call with a circle select, 14 + 203 (ChangeBasePower 99999), their 424 kept |
| Stark G-EB03/001, G-BT14/SR03 #1 | CB2; drive -2; does not rest when it attacks; up to 3 attacks | **piece** (small): their 687 "does not rest when attacking, N attacks" = a stand at the end of its battle while it attacked < 3 times (hidden row, native cond 454) -> may be data; decide in the bench |
| Ultima G-BT14/002, SR01 #1 | CB2; search 4; shuffle; call 2 to separate RC; rest on the deck top in any order; your trigger effects choose all of your units | **piece** T1 (trigger effects: "all of your units", their 998) + their 1040 (rest on top in any order) |
| Dust G-BT14/003, SR04 #1 | CB2; the opponent's vanguards and rear-guards lose all abilities, grade and power become 1; damage <= 4: deal 1 | **piece** D1 "lose all abilities" on a unit until end of turn (their 1050) + 262 TreatGrade 1 + 203 power 1 + retail 26 |
| Drachma G-BT13/001, G-BT14/SR02 #1 | CB2; retire every opponent's unit (vanguard too), bind them; the opponent picks 3 hand cards, discards 2, rides 1 as stand (no hand: from soul; neither: loses) | **piece** R1 "forced ride" (their 1328): never leaves the VC empty: bind rear-guards, the opponent's select + discard + FightActRide, then the old vanguard goes soul -> bind |

### 1.4 Gyze / Neon Gyze as a real double-faced card - PROPOSAL (needs the commander's OK before any build)
Reverse the pair and the two cards' roles in ONE change (the old trap "never reverse" only holds while Gyze is the G-deck card):
- 26400 Neon Gyze = the real card: front face, main deck, grade 0, in the pack (copies 4), carries every row of both faces.
- 26401 Gyze = the back face: copies 0, deck_limit 0, in no pack / deck / CPU recipe; only ever seen on the VC.
- FLIP_PAIRS becomes {26400 front, 26401 back}; the CARD DATA Flip button keeps working (Neon Gyze <-> Gyze).
Play flow and what each step needs:
1. Ridden -> "put this card into your G zone (does not count as Generation Break)": AUTO event 5 + **piece** G1: move this card
   from the soul to your G zone FACE DOWN (face down = the exe's GB count and our number 954 skip it; the exe's Stride step
   offers face-down G zone cards, which is what step 4 needs).
2. CONT [G zone] "your trigger effects' Power increase becomes: bind up to one Zeroth Dragon from your G zone face up":
   **piece** T1 (same trigger piece as Ultima): while the owner's G zone holds a front-face 26400, a trigger effect's power
   grant is dropped and event 19xx "your trigger's power was replaced" is fired; Neon Gyze's row on that event = select up to
   one race-37 card of 0x470001 and bind it face up (native bind).
3. CONT [G zone] "the Zeroth Dragons in your bind zone cannot move": **piece** G2 in the zone-insert hook, by card id (a bound
   race-37 card of that player stays), off again once Neon Gyze has left the G zone (so Gyze's own call works).
4. Ultimate Stride - Gyze: kind-8 row on 26400 (cost: discard 1 with your vanguard's name, as the dragons). **piece** G3 =
   GU_ULTIMATE gate for this card: your vanguard is grade 3 AND five different-name race-37 cards in your bind zone. The exe's
   own Stride then puts the card on the VC. AUTO "placed on VC" (cond 1556): remove every other card of your circles, soul and G
   zone (164; **piece** G4: the heart is unlinked the way the exe's Unstride does it, then removed, so Gyze is a 30000 vanguard
   with no heart and no Unstride at end of turn), then the author's action 975 on this unit (-> 26401), which fires his 1005.
5. Gyze AUTO "placed on VC: call five Zeroth Dragons from your bind zone to separate RC" = AUTO on his event 1005, cond 1555.
6. Gyze CONT [VC] (cond 1555): 77 / 371 (no ride), 389 (no call but by this card's ability), 159 on your rear-guards (cannot be
   attacked), **piece** G5 "units do not return to the G zone" (no Unstride for this player) + "cannot be affected by anything
   other than this card and your guardians" (every effect's target list loses this player's units unless the source is this
   card or one of their guardians; eff_hook).
7. Gyze AUTO [VC] "start of your turn: 1 damage per Zeroth Dragon on your RC" = **data**: five steps "N+ race-37 rear-guards ->
   deal 1 damage" (retail 26, the Rescue shape).
vgsim: flip pairs + his 975 / 1005 / 1555 / 1556 are NOT in vgsim yet (his D-VGR01 Mira is not simulated): mirrored with G1-G5.
Open points for the commander: (a) OK to reverse FLIP_PAIRS together with the data swap (codes: Neon Gyze takes G-BT14/001,
Gyze becomes G-BT14B/001; ids stay)? (b) saved decks that hold 26401 in the G deck (keep-user-edits rule): the insert hook turns
it into Neon Gyze in the G zone face... it would still Ultimate Stride, but the deck editor hides back ids: a check of the save
is wanted before the swap ships. (c) Everything exe-side here is checked by the tools only until the user plays it.

## 2. The other parked rows by piece (from decode_A.md / decode_B.md; counts = parked keys, SP / reprint twins counted)
Proven in bench_ggaps since the first draft: the Zeroth "remove your G zone" row and Dust's row (5 tests,
`bench_ggaps/vgsim/tests/test_g_gaps_zeroth_20261129.py`, rows in `tests/zeroth_rows.py`, built with the real build tool by
`tests/rowlab.py`). Dust is **data** after all: 203 (power becomes 1) + 197 / 300 (CONT / AUTO lost) + 205 (grade becomes 1).

### 2.1 No engine code: about 230 of the 373 rows (decoders' estimate, NOT yet tested row by row)
| group | what | rows | how |
|---|---|---|---|
| M1 | their cond 369 count 4 "during your turn" (5 = ride phase, 0 = opponent's turn) | 22 | **map** -> our 1011 / 1002 / 1340, re-import |
| M2 | their cond 808 "this ability's results" in COUNTED shapes (2+, ==, <) for called / put into drop / into soul / into deck / bound / rode | ~25 | **map** -> retail counted kinds 61 / 133 / 235 / 148 + ours 1080 / 1090 / 1085, count + compare kept |
| M3 | event 499 carrier values that already have an event: 0x2FA 41 / 42 -> 944 / 945, 0x2FC 9 / 12 / 21 -> 1961 / 1955 / 1962, carrier in filter slot 2 / 3; timings 765 766 780 781 783 784 786-789 795, 0x2FA 7 / 8 / 12 / 14, 0x2FC 16 / 24 / 28 -> retail events | ~35 | **map** for the catalogue, **data** (hand rows) for the rest |
| M4 | filter 9 forms: 0x28000002 face down -> 911, 0x2A state -> filter 8, 0x02 position -> 907 / cond 269, 0x69 power == -> 26 + 27, zone low 0x68 -> 0xED, 0x6A -> zone high 0x30; conds 890 -> 1085, 1340 -> 1077, 1344 -> 1080, 892 Wave mask -> 1125, 802 causes 4 / 6 / 9 / 10 / 17 / 20 -> retail events 199 / 367 / 181 + filters | ~40 | **map** / **data** |
| M5 | their 905 select helper where the exe has the form: -7 "in total from zones" -> zone highs 0x33 / 0x5E / 0x7D or two selects (10), -10 any card on a circle (5), -4 / -6 same name -> zone lows 0x1F / 0x55 / 0xF7 (~10), hi 2 -> place 37, 938 hi 0 -> map_938_count (5) | ~31 | **map** / **data** |
| M6 | plain twins: 914 -> retail 281 / 74 (5), 1065 = the Harmony row (6), 921 -> 308 / 411 (5), 964 -> 907 + 26, 979 -> 1963, 983 -> 1944, 902 -> 915, 1025 -> 73 + 71, 1300 -> 918 stat 5, 1029 -> retail ride 167, Dust, Megiddo, Zoa | ~35 | **data** |
| M7 | earlier-step references 0x29xxxxxx by hand with filter 913 IS / zone lows (all but G-CB07/009) | ~12 | **data**, each checked in vgsim (our lists are purged of moved cards) |
| M8 | Link Joker lock recipes CB06-L1 / L2 / L3 / L5 (the G-BT05/007 recipe: facedown.c 902 + call + 242, chooser 1) | ~12 | **data**, vgsim check |
| M9 | name parts 773 Blademaster, 787 Honorary Professor, 741 Hyakki; whole card names by id (781-784, 789); LB4 enabler ids (G-CB05/S52) | ~12 | **data** |

Traps: their conds 1001 / 1013 / 1061 / 1340 are ALSO our numbers with other meanings (map by name, never pass); the Super's
late rows use zone low 2 on VC for "the opponent's" (ours 0xE) and 0xc0002 for the opponent's damage zone (ours 0x7000E), and
their action 262 is not the grade change (ours 205); their newest rows have slips (G-EB02/037, G-CB07/031 / 035 / 017): the
printed text wins.

### 2.2 Engine pieces, by rows unlocked
| piece | basic steps | rows | base to extend |
|---|---|---|---|
| **R** this ability's results | 1. every move an ability makes leaves a result record (act type, card, side). 2. count the records of one act type (soul charge, soul blast, rest, lock, stand, heal, return to hand, discard, move to GC) for you or the opponent, with an optional filter on the card. 3. use the count as a condition, a select count, a per-count stat or an effect amount | ~35 | gc1.c store kinds (950, 1080-1090), numbers 952 / 955 / 956, action 918 |
| **P2** alternative Stride cost | 1. a card on VC / RC / in hand says "you may pay <this cost> for the Stride of <those G units>". 2. the Stride step offers it beside the normal cost. 3. paying it Strides as usual | 15 (their 936) + 4 (1036, 1309, 1053) | gunits.c E22 Sebreeze (second kind-8 row), 1951 |
| **P11** select rules | "N or more with the same name / grade" (5), lowest / highest power (2), grade sum <= / >= a number (3), grade <= the bound card's (1) | 11 | select query hooks |
| **P6** open circles | a number = a player's open RCs (all / back row / per two) for per-count power and shield | 10 | 918 number mode |
| **P8** circles and columns | choose circles and move everything on them (3), a column the opponent cannot call to (2), column stand / intercept limits (2), call to the chosen RC's column (1) | 9 | places 37-39, zone lows 0xE4 / 0x1A4 |
| small events / turn flags | the opponent shuffles by their own effect, any unit stands by an effect, placed in this unit's row, your vanguard becomes engorged, a unit in this column is retired, four units in harmony; turn flags 891 / 1341 / 814 | 9 | otherev.c, the 1075 pattern |
| **D / G / W / S / V** | this unit is put into your deck from RC (5); this card is put face up into your G zone (3); the state a unit had when it left (2); caused by your card, filter on ANY source card (3); placed on VC from a grade 3 (2) | 15 | 913 / 1950 / 1955 pattern, 1026 |
| **P9 / P10** | gets the opponent's vanguards' names / clans / races, a race, the soul's names (4); current power of another unit, double the boosted unit's power, per critical (4) | 8 | 915, 1944 |
| **P7** number as an effect amount | soul charge / draw / damage "as many as" a count | 6 | 918 stat 5 |
| **P5** locked-card cost | cost "put a hand card on RC as a locked card" (their cost 990), "cannot be locked", unlock-this-turn flag | 6 | facedown.c 902, lockpick.c |
| **P3** GC limits by moved cards | the opponent cannot call to GC the grades of the cards this effect bound / revealed, or below a count | 5 | retail 281 / 74 |
| **T1** trigger effects | your trigger effects' power is replaced (Neon Gyze); your trigger effects go to all your units (Ultima) | 4 | trigger check acts (0x1400cb720 states 8-13 = one act class per trigger type), statuses 120 / 126 / 227 |
| **P12** attacks and phases | no rest when attacking + up to 3 attacks (Stark, 2); extra main + battle phase (1); extra turn that Strides (1) | 4 | extraturn.c 910, 1968 |
| one card each | Drachma forced ride (2), 1035 gain a soul card's abilities (2), 1054 gain a heart's ability (2), 1055 / 1056, 1051, 982, 988, 1329, 1336 (2), 1306 (3), 819, 435 | ~18 | - |

### 2.3 Order of work
1. Gyze + Zeroth Dragons (section 1): data rows now; T1 + G1-G5 once the commander OKs the design.
2. Importer maps M1-M5 in the template `sets/g_bt01/_data/import_super.py`, pulled into the 2017 set copies, re-import, diff
   super_hand row by row (G-BT10, G-BT11, G-CB05, G-BT12, G-CB06, G-FC04, G-BT13, G-EB02, G-EB03, G-BT14, G-CB07, G-RC01, trial
   decks). Biggest unlock, no C.
3. Piece R, then P2, P11, P6, P8, the small events, the rest.
4. Hand data rows M6-M9 per set by helper agents in parallel with 2-3 (rows + forced tests in a bench; builds stay on the
   heavy lane, one set at a time).
5. The 193 INEXACT rows with the same pieces.
