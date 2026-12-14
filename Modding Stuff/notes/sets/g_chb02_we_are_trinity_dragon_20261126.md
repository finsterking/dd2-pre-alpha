# G-CHB02 We Are!!! Trinity Dragon = mod vintage_g_chb02 0.1.4 (C3 builder A, 2026-11-26/27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_chb02. Folder sets/g_chb02_we_are_trinity_dragon. Checked by the tools only.
75 cards (ids 24251-24325) + SP S01-S27 (24361-24387, SR_OFFSET 30) + Re:01-04 (24391+; the Re: print of a game card,
Psychic Bird, is skipped as in G-CB03: the game has it). Clans: Oracle Think Tank, Dimension Police, Great Nature.

## How it is built
- DingDongDB 106 records, faces 212 / 0 errors (S17 / S27 errata "...up" faces -> the original printing's face).
- 1 reprint of a card we build: 039 = G-FC02/047 (reprints.py).
- Super drafts 103 + 22 hidden; 14 + 7 hidden flagged, 019 / 061 #1 have no Super row -> hand rows.
- New name part **Wakahirume = 504** (first 490, inside the reserved 488-501: moved). Daikaiser = our existing part 186 (no JP
  text in our table, so the importer missed it).

## Hand rows
| row | encoding |
|---|---|
| 001 #2 | 'draw until five' = five draws, each with the entry condition hand <= 4 |
| 003 #2 / #3 | test event 955 (into the G zone from VC); row 3 without their per-unit counters (INEXACT) |
| 008 #1 | number 954 (face-up G zone cards) as the call count (as G-BT08/004); row #2 through 0x1f0000 |
| 009 | the importer's Success marker collided with the Super's own rows 3-5 (vgsim IndexError): rows 3 (text, INEXACT), 4 (successful +4000), 5 (end of turn), 6 (marker) by hand; #0 grants 6 |
| 011 #0 | their 369 here = the opponent's end phase (1002 subject 6 / 2) |
| 014 #1 | two hearts = kind 7 on 0x360006 == 2; the one-heart Legion search left out (INEXACT) |
| 018 #3, 035 #1, 037 #0 | text rows: 'if hit, does not retire' / nullify 'cannot be hit' (INEXACT) |
| 021 #2 | successful = filter 8 203 |
| 028 | oracle = filter 8 61; granted row = retail action 281 amount 0 (as G-BT07/040) |
| 029 #2 | rest up to five + this unit +4000 (INEXACT) |
| 031 #2 | Daikaiser = 186 |
| 036 #2 | event 947 + cond 51 == 4 |
| 040 #1 / 070 #0 | 'a successful unit is retired': no piece, never fire (INEXACT) |
| 042 #1 | Honorary Professor 467; 'different name' not kept (INEXACT) |
| 045 #0 / 050 #0 / 059 #0 | 1011 / retail 332 / filter 909 |
| 051 #2 | the importer zeroed the first trigger pair: one pair, filter 8 61 (0.1.2) |
| 066 / 069 | their 924 = retail 21 until end of turn; 069's Honorary Professor check once (INEXACT) |
| 019 / 061 #1 | Stride by an effect: no row (INEXACT, text only) |
| markers | Oracle 61 on 13 cards, Burst 58 on 13 cards |

## Audit (audit_lines.py on 0.1.2, VGSIM_G_TEST=1): 281 rows = 262 ok / 19 INEXACT (15 rows + 4 SP copies)
INEXACT: 003 #3, 009 #1, 009 #3, 014 #1, 018 #1, 018 #3, 019 #0 (+ S11), 029 #2, 035 #1, 037 #0, 040 #1, 042 #1, 061 #1, 069 #0,
070 #0, S06 #1 / S09 #1 (copies of 009 / 018), S24 #3 (G-BT02/008's row, below). Labels in sets/.../_data/audit_verdicts.json.
- 003 #2 never completed: the forced board cannot move the card into the G zone and the fights never offered it (vgsim 'not
  in its zone' 4494): its test event 955 path is UNPROVEN in play (same as G-SD01/001 #3).

## Fights (run_set --only vgsim --no-legion -n 300, from vgsim_coverage)
- 0.1.0: 4200 fights 0 crashes (275 rows; vgsim IndexError on 009 #1, 3145 unknown 'condition 733' from 014 #1: fixed in 0.1.1).
- 0.1.1: 4200 fights 0 crashes, 280 / 281 (051 #2 filter 0).
- **0.1.2: 14 decks, 4200 fights, 0 crashes, coverage 281 / 281, negatives 8 checks over 6 abilities, 1 failed (S24 #3 =
  G-BT02/008 #3), never completed 4 (002 #1, 003 #2, 068 #0, S23 #1).** Text gate FAIL: 4 text-only rows (019, S11, 037, 061 #1),
  not parked (needs a board post).
- vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active)).
- **Header keyword > 34 (not 45): 59 rows** (Oracle 61: 20, Burst 58: 25, Success 66: 7, successful marker 203: 7).

## For the commander / g-engine
- G-BT02/008 #3 (Famous Professor, Bigbelly's granted row) does not check 'a unit in the same column as this unit': the
  negative check fails on the CHB02/S24 copy; G-BT02's own verdict ("row read") missed it. Not fixed (G-BT02 is not mine).
- Pieces: 'if hit, it does not retire' (018 / 037), nullify a sentinel's 'cannot be hit' (035), Stride by an effect (019 / 061),
  'grade +1 while paying the Stride cost' (009), the one-heart Legion-from-deck (014), a successful unit retired (040 / 070),
  per-unit counts (003, 029).

## 0.1.3 / 0.1.4 (2026-11-27, after the PC crash; commander's list)
- Name parts: 003 Fernyiges / 045 Berrymousse were English-only matches (JP フェルニゲーシュ holds no フェルン, べりーむーす is hiragana,
  not ベリー): test name_part_not lines. Whole check (all builds): **0 findings**.
- The 6 Success marker rows (keyword 203) are kind 0 now. "If successful" still works in play: probe
  output/c3_builder_a/scripts/marker_kind_probe.py = filter 8 / 203 False before the grant, True after a granted kind-0 marker.
  The scenario checks for 065 #2 / 067 #1 / S06 #1 ("successful units +N") no longer stage the state (checker artifact).
  021 #2 completes rarely either way (cost: retire two successful rear-guards).
- 003 row 3 (15373#3): select -65535 = all your rear-guards (forced record: all 4 retired), as printed; its SC had amount 0
  (their 905 counter supplied it): SC1 now. Still INEXACT: one draw / CC / SC, not one per retired unit.
- S24 #3 = G-BT02/008 #3, fixed in **G-BT02 0.1.5** (test build): "this unit in the attacker's column" = condition kind 5 on this
  unit with test filter 917. G-BT02 0.1.5: 16 decks, 4800 fights, 0 crashes, negatives 17 / 0 failed, coverage 188 / 190
  (012 action 184, as before). Installed copy untouched (waits for the user).
- **0.1.4: audit 281 = 263 ok / 18 INEXACT; 4200 fights, 0 crashes, coverage 281 / 281, negatives 8 / 0 failed, name parts 0,
  never completed 6; text gate 4 (019 + S11, 037, 061 #1: no pieces).** vgsim keyword gate: OPEN (G test engine).

## 0.1.5 (2026-11-27, commander's close-out)
- 802 rows: 040 #1 / 070 #0 ("a SUCCESSFUL unit is retired from RC", their 802 count 13 / 14). The importer's 1074 reads THIS
  card's previous position: right for 040 #1 (this unit is the one retired; it does fire: 6 in fights, so the old "never fires"
  label was wrong), but 070 #0 watches another unit, so it held only by chance (21 / 660). 070's condition is cleared (any of your
  units retired from RC). Both INEXACT: "successful" (the Success marker row leaves with the unit) / "by a card's effect" not
  checked. Fights: 040 #1 completed 6, 070 #0 completed 389.
- Text gate: 019 #0 + S11 #0 / 061 #1 (waiting g-engine piece 3, Stride by an effect) and 037 #0 (piece 4, does not retire) are
  PARKED in notes/sets/g_parked_abilities.json. Gate passes.
- **0.1.5: 14 decks, 4200 fights, 0 crashes, coverage 281 / 281, negatives 8 / 0 failed, row checks 0, never completed 6, name
  parts 0, text gate 0 unparked (4 parked). Audit 281 = 263 ok / 18 INEXACT.** vgsim keyword gate: OPEN.

## 0.1.6 / 0.1.7 (2026-11-27, template re-import + piece C)
- import_super.py = the current template (output/c3_builder_a/scripts/pull_template_importer.py; old copy .bak). The template now
  also drafts the SP prints and flags 040 #1 / 070 #0 itself (802 'successful'): those two rows are written in hand_encodings from
  the 0.1.5 drafts (0.1.7).
- **019 #0 / S11 #0 / 061 #1 = piece C, gunits.c action 968 (Stride by an effect, test build).** The template maps their 950 -> 968
  but still flags the rows ('numbers our cards never use: action 950', AUTO_KNOWN: reported to g-engine), so by hand: 968 amount 0;
  019's Super ids -> ours (Cath Palug 22173, Brahmananda 24258; Chatnoir = game 1858), Honorary Professor 467. Probe
  output/c3_builder_a/scripts/stride_effect_probe.py: 061 #1 strides Final Daimax with Great Daiyusha as the heart, 019 #0 strides
  Brahmananda with Chatsauvage as the heart (PROBE OK both). 019 INEXACT: 'you cannot Stride this turn' also follows when nothing was
  chosen. Parks for 019 / S11 / 061 removed.
- **0.1.7: 14 decks, 4200 fights, 0 crashes, coverage 281 / 281, negatives 8 / 0 failed, row checks 0, name parts 0, never completed 9,
  text gate 0 unparked (1 parked: 037, piece 4).** Audit 281 = 264 ok / 17 INEXACT. In fights 019 / S11 never trigger (the decks
  hold no game BT13/020 Chatnoir to ride from) and 061 #1 needs four Dimensional Robo rear-guards: the probes stand for them.
