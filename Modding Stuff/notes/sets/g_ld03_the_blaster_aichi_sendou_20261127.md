# G-LD03 The Blaster "Aichi Sendou" = mod vintage_g_ld03 0.1.0 (C3 builder A, 2026-11-26/27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_ld03. Folder sets/g_ld03_the_blaster_aichi_sendou. Checked by the tools only.
18 cards (Royal Paladin legend deck), ids 24521-24538. Faces 36 / 0 errors.

## How it is built
- 009 Blaster Blade = the game card BT01/002 (make_specs `_reprint`, game rows). 018 Margal = G-TD02/019 (reprints.py; = game
  BT02/059 #0). Everything else from the Super mod's rows (20 imported).
- New name part **Saver = 505** (セイバー; 004 Blaster Blade Exceed "your G unit with Saver strides").
- vgsim: 002 #1's granted CONT (row 2: "this unit performs Twin Drive during its first battle") uses action 188 in a CONT;
  vgsim only modelled 188 as an AUTO effect (1125 'unknown cont action 188' in the 0.1.0 fights). One-spot mirror in
  tools/vgsim/engine.py (CONT 188: the drive becomes N, as the AUTO).

## Audit (audit_lines.py on 0.1.0): 29 rows = 29 ok / 0 INEXACT
- Every line read against the text; 006 #1 Gallatin -2000 without a Blaster (the minus is the game's private-use sign).

## Fights (-n 450)
- 0.1.0: 2 decks, 900 fights, 0 crashes, coverage 29 / 29, negatives 8 / 0 failed, never completed 0, text gate 0.
- **Rerun after the CONT-188 mirror (2026-11-27, 0.1.0, from vgsim_coverage): 2 decks, 900 fights, 0 crashes, coverage 29 / 29,
  negatives 8 / 0 failed, never completed 0, unknown codes none (the 1125 'unknown cont action 188' are gone), text gate 0.**
- name_parts: **0 findings** (whole check 2026-11-27, after vintage_pr04 0.1.4 took the corrected Chouchou text; BT12 0.1.2's own step 0 too).
- Header keyword > 34: none (the deck has no Super keyword rows).
