# PR/0448 Thunder Elemental, Gororo: Stride-cost grade (bug-desk, 2026-11-27)

Card: grade 0, `{CONT}{Hand}{GB:1}: While you are paying the cost for Stride, this card gets grade 2.`

## Bug
The Super importer's old 833 shortcut built every "grade while paying the Stride cost" row as the grade-1 template (retail
Masquerade Bunny DZ-SS02/009#0: action 206 amount 3 = "counts as grade 3"), no Generation Break. Gororo counted as grade 3
with or without GB1.

## Fix (vintage_pr06 0.1.6, test_mods only; rides the next pack after 1.8.27)
sets/pr06_vintage_promos/_data/hand_encodings.py: HAND["PR/0448"][0] = retail 206 at the ABSOLUTE grade (amount 2) + header
keyword 15 (Generation Break 1). Compiled row 27393 #0: kind 1, circle 6 (hand), keyword 15, action 206 target 0x230000 amount 2.

## vgsim gap found on the way
interp.stride_grade read 206 from a hand CONT's first step but never ran the header keyword's gate (engine._gates_ok), so a
GB-gated row counted at GB0 too. Fixed (one line, g._gates_ok). Test: vgsim/tests/test_gororo_stride_grade_20261127.py
(GB0 -> 0, GB1 -> 2).

**INFERRED (in-game test sheet):** the exe's header-keyword gate (FightTableAbility vf 0xa0 -> 0x140319200, GB keywords via
0x140169670) is assumed to apply to this HAND CONT's status 206 the same as to any CONT. Not traced for hand CONTs. In-game
check: with 0 face-up G units, Gororo must NOT pay a Stride cost alone with two other grade 0-1 cards; with GB1 it counts as 2.

Scan 2026-11-27: of 56 Stride-grade 206 rows in output/test_mods and 9 in mods/, only PR/0448 has a header keyword: no other
set needs a re-run for this gate.
