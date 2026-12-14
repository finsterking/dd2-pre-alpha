# G-TD14 Debut of the Divas = mod vintage_g_td14 0.1.1 (C3 builder A, 2026-11-27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_td14. Folder sets/g_td14_debut_of_the_divas. Checked by the tools only.
20 cards (Bermuda Triangle trial deck, Chouchou), ids 24701-24726, SP S01 = 003. Abilities 26.

## How it is built
- Super rows + 22 hand encodings. Name parts: Chouchou = 506, Tirua = 509 (JP names keep the Latin "Chouchou"; the first build had
  シュシュ, corrected 2026-11-27, 0.1.1 is built with the right text).
- `_part_alias_rows`: the Super's own part 774 (Chouchou) -> our 506, and Super card ids in filters -> ours by code.
- Hand rows: 005 / 007 / 015 = gbt01.c event 913 + 0x103 (0x1030391, "your other rear-guard put into your deck"); 003 = 1002
  subject 3 / 1 (their 369 count 5 = ride phase); 012 their 802 count dropped; 011 #0 INEXACT (below).
- 002 Palffy = the standard G guardian (Stride row #0, G Guardian text #1, GC AUTO #2, hidden return row #3 = BT01/073#0 on circle
  9 with action 207).

## Audit (audit_lines.py on 0.1.1, VGSIM_G_TEST=1): 26 rows = 25 ok / 1 INEXACT
- 011 #0 INEXACT: discards one card, not "one or more cards with a total grade of 3 or more".

## Fights (run_set --only vgsim --no-legion -n 450, from vgsim_coverage)
- **0.1.1: 3 decks, 1350 fights, 0 crashes, coverage 26 / 26, negatives 3 / 0 failed, unknown codes none, text gate 0.**
- Never completed 2: 002 #2 / #3 (Palffy as a G guardian: the CPU never G-guarded with it in 1350 fights). Both resolve on the
  audit's forced board (shield +5000 at 3+ hand; back to the G zone face up). The scenario check errors on 002 #2 (KeyError None:
  it cannot stage a G guardian on GC): checker gap, not a row fault.
- name_parts: **0 findings** (whole check 2026-11-27, after vintage_pr04 0.1.4 took the corrected Chouchou text; BT12 0.1.2's own step 0 too).
- Header keyword > 34 (not 45): 0 rows. vgsim keyword gate: OPEN (G test engine).

## For g-engine
- 011 #0: "discard cards with a total grade >= 3" as an AUTO effect (cost 27 exists only as the Stride cost).
