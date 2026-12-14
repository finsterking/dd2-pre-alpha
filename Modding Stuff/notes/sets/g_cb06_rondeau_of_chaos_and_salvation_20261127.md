# G-CB06 Rondeau of Chaos and Salvation = mod vintage_g_cb06 0.1.2 (C3 builder A, 2026-11-27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_cb06. Folder sets/g_cb06_rondeau_of_chaos_and_salvation (new_g_set.py from the
current g_bt01 template + setup_c3_set.py). Checked by the tools only. Rebalanced to builder A from builder B's queue (commander).
Link Joker (Messiah, Star-vader, Deletor). 57 card files, 104 ability rows. Ids: mains 24893-24937 (001-045), S01-S08
24941-24948, Re:01-04 24961-24964 (make_sp SR_OFFSET 20). SGR prints of 001 / 002 are art variants (not separate cards). Faces
114 / 0 errors. **Not a Harmony set** (no keyword 46 / 47 rows).

## How it is built
- DingDongDB 57 codes; Super drafts 43 cards (43 imported, 19 + 2 hidden flagged). No new name parts (Star-vader 217, Deletor
  406, Я 273, Glendios 428 are ours; the importer remaps the Super's 546 / 691 / 678 / 707).
- Reprints of cards we build (reprints.py): 030 = G-BT03/082, 043 = G-BT05/076. Re:01 = G-BT05/007, Re:02 = G-RC01/008, Re:03 =
  G-BT03/019, Re:04 = G-BT05/018 (make_sp, mains by name: Re:02 is BT13/007 Chaos Breaker Dragon's Re: print, built from our G-RC01/008
  rows, not skipped as a game card). 010 = game BT13/015.
- vgsim overlay (run_set.json 'with') = the CB05 list (all G sets so far + vintage_pr + G-CB03).
- Hand rows:
  - 027 / 029 (hand CONT "discard as a grade 3 for a Star-vader / Deletor G unit's Stride"): map_833 = retail 206 amount 3 (DZ-SS02/009
    effect) with the vanguard condition; INEXACT: any G unit's cost (their replace filter on the G unit's name has no piece).
  - 009 #0 "placed on RC or unlocked": two triggers 2 + 231 (unlocked during your turn). INEXACT: vgsim fires 231 only for unlocks
    by effects (its end-phase unlock fires 242 only: engine question sent), and never in the opponent's turn.
  - 012 #0: event 231; their 1330 ("by your vanguard's effect or in your end phase") cleared. INEXACT and UNPROVEN: it never
    triggered in 2400 fights (same end-phase unlock gap).
  - 026 #1 "boosted a Glendios OR Я unit": the exe ANDs trigger filters (build check EXE-TFILT) -> two trigger records (0.1.1).
  - 035 #0 (0.1.2): their 557 = your opponent's end phase (1002 6 / 2); the importer had turned their 382 into 1011 "during your
    turn" (contradiction: 0 / 34 in 0.1.1) -> neutral; their 163 "if it is retired" (unknown to vgsim) -> 59 (Retreat result).
    Fights 0.1.2: 9 completed.
  - 037 #0 (0.1.2): their 163 "if you do" after the optional draw (unknown to vgsim) -> neutral (the row is 'may').
  - 14 text rows + hidden 011 row 2 / 025 row 1, all PARKED in notes/sets/g_parked_abilities.json with their pieces (below).

## Audit (audit_lines.py, VGSIM_G_TEST=1): 104 rows = 79 ok / 25 INEXACT (012 #0 also UNPROVEN)
002 #1, 003 #1, 004 #1, 005 #1, 007 #1, 008 #1, 009 #0, 011 #0 (grants the text row), 012 #0, 016 #2, 019 #1, 020 #0, 023 #0,
024 #0, 025 #0 (grants the text row), 026 #0, 027 #0, 029 #0, 038 #1, 045 #0, S01 #1, S02 #1, S03 #1, S05 #1, S06 #1.

## Fights (run_set --only vgsim --no-legion -n 300)
- 0.1.0: 8 decks, 2400 fights, 0 crashes, 104 / 104, negatives 5 / 0 failed (first run: name_parts blocked by builder B's FC04/042).
- **0.1.2: 8 decks, 2400 fights, 0 crashes, coverage 104 / 104, negatives 5 / 0 failed, row checks 0, unknown codes none,
  never completed 14, name parts 0, check_refs OK, text gate 0 unparked (19 parked).**
- Never completed / always cancelled: 013 #0 and 037 #0 ("your opponent has two or more locked cards", zone 0x10065): deck
  content, PROVEN by probe output/c3_builder_a/scripts/cb06_boost_lock_probe.py (013 +4000 / 037 draw-discard-+2000 with two locked
  cards, nothing with none); in fights rare while the locking rows 002-005 / 023 are text rows; 001 #1 (GB3 + Messiah heart); 026 #1 (CB1 with an Я card),
  012 #0, 014 #2 / S07 #2, 021, 025, 028, 039, Re:02, S02 #2, S04 #1 (cards rarely in the decks / costs).
- Header keyword > 34 (not 45): 0 rows. vgsim keyword gate: OPEN (G test engine).

## For g-engine (piece names as in the parks)
- **CB06-D: the Delete keyword** (Deletor): delete the vanguard, "your opponent's vanguard is deleted" (their cond 717), the delete
  event, vanish delete cost; rows 008 #1, 016 #2, 019 #1, 020 #0, 038 #1, 045 #0, hidden 025 row 1 (their 1307 / 1316-1323 /
  1332). Shared with builder B's G-BT11 / G-TD13 (Deletor sets).
- CB06-L1: the opponent puts cards on RC as locked cards, from hand / damage / drop (002 #1 their 911 + 991, 004 #1 1065 + 941,
  023 #0 994).
- CB06-L2: choose a locked card and a rear-guard per face-up G card, lock or unlock each; "if you unlocked" (003 #1, 992 / 890).
- CB06-L3: the opponent locks one rear-guard per face-up G card (005 #1, 1057).
- CB06-L4: cost "put a hand card on RC as a locked card" (024 #0, cost 990).
- CB06-L5: "if a unit was not retired by this card this turn" + "that unlocked unit" (007 #1).
- CB06-C: CONT target filter "units that do not belong to <<clan>>" (026 #0, their filter 9 0x3600000f).
- hidden 011 row 2 (their cond 1333).

## vgsim end-phase unlock fix (2026-11-27, no rebuild)
- g-engine RE: the exe's end_phase_unlock builds the same FightActUnlock as an effect (242 + 233 + 231). vgsim
  engine._phase_end now calls engine.unlock() (test tools/vgsim/tests/test_endphase_unlock_20261127.py). Recheck 0.1.2: 2400
  fights, 0 crashes; **012 #0 fires (36 / 36 completed, was never), 009 #0 104 completed (was 50)**. 012 is no longer UNPROVEN.
