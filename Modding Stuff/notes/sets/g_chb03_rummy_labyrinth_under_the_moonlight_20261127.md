# G-CHB03 Rummy Labyrinth Under the Moonlight = mod vintage_g_chb03 0.1.6 (C3 builder A, 2026-11-26/27) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_chb03. Folder sets/g_chb03_rummy_labyrinth_under_the_moonlight. Checked by
the tools only. 74 cards incl. SP / Re: prints, ids 24401-24502, 215 ability rows. Clans: Pale Moon, Granblue.

## How it is built
- Super rows + hand rows. Hollow = retail Hollow (action 379 + the scheduled end-of-turn retire, as DZ-SS03/002#0); magia
  marker filter 8 = 28; Hollow marker 30. 028 = PR/0392 (pr06's encoding, trigger filter 908 0x800 = from the drop zone).
- Hand rows: 002 / 004 (test event 916) / 006 (filter 908, 1011) / 007 / 008 (event 443 + Silver Thorn) / 009 / 012 / 013
  (event 412) / 014 / 017 / 023 / 030 / 031 / 035 / 036 / 037 / 040 / 045 (not in the Super pool: BT09/092#0) / 046 / 048 /
  049 / 053 / 054.
- 0.1.1 fixes: a delayed row held by a card that moved (or by a G unit) is lost in game, so 001 / 007 / 008 / 030 / 046 /
  049 / 053 use the GRANT_EOT pattern (action 88 gives the called unit its own end-of-turn row). 001's ACT grant and row 3 were
  rebuilt by hand (importer gap). 044 / 049 / 053 power through 0x1f0000 right after the call (check_refs).
- **0.1.4 (2026-11-27): 017 #1 step 1 had condition 45 ("this ability CALLED a card"), so it was never true: now gc1.c
  condition 1080 >= 1 (cards this ability put into the drop). The audit shows the +5000 after the soul goes to the drop.**
- **0.1.5 (2026-11-27): 020 #0 (Liza) had the importer's gc1.c 1074 ('previous position was an RC') for their 802 'placed due
  to your Workeroid's effect': never true after a placement from the soul (19 / 19 cancelled). Condition cleared: event 140
  alone (INEXACT: any placement from the soul). 029 #1 / 060 #2 keep 1074 (there 'retired from RC' is right; they complete).**

- **0.1.6 (2026-11-27, commander's close-out):**
  - Counter Charge in the retail shape (builder B's scan: the Super's CC = action 6 on the player, no select, flips nothing):
    013 #1 (step 1), 020 row 1, 039 #1 (step 0) = select 0x70003 + action 6 on 0x1b0000; 025 row 1 had CC + SC1 in one step:
    SC1 stays, the CC moves to its own step 1 (retail DZ-BT04/041 #1 step 1). Probe output/c3_builder_a/scripts/cc_probe2.py:
    all four flip one face-down damage card (2 -> 1; 0 face-down -> CC 0). Fights: 020 row 1 / 025 row 1 / 039 #1 completed
    16 / 25 / 125.
  - 802 rows (commander / g-engine 802 check): 029 #1 / 060 #2 'retired from RC due to the effect of the hollow ability'
    (their 802 count 2) had the importer's 1074 (any retire from RC): now event 412 (this hollowed unit retired) as 013 #1,
    INEXACT (any effect retiring a hollowed unit). 020 #0 (count 10) was fixed in 0.1.5.
  - **0.1.6: 14 decks, 4200 fights, 0 crashes, coverage 215 / 215, negatives 37 / 2 failed (006 #1 / S04 #1: checker artifacts),
    never completed 7, name parts 0, text gate 0.** Audit 215 = 195 ok / 20 INEXACT (+ 029 #1, 060 #2).

## Audit (audit_lines.py, VGSIM_G_TEST=1): 215 rows = 197 ok / 18 INEXACT (17 rows + S05 = 008's copy)
002 #1, 007 #1, 008 #1, 009 #1, 020 #0, 012 #0, 012 #1, 013 #1, 013 #2, 017 #1, 023 #1, 031 #0, 035 #1, 037 #1, 040 #1, 048 #1, 054 #1,
S05 #1. Labels in sets/.../_data/audit_verdicts.json (most: "+N once, not per card" and dropped Super counters).

## Fights (run_set --only vgsim --no-legion -n 300, from vgsim_coverage)
- 0.1.4: 14 decks, 4200 fights, 0 crashes, coverage 215 / 215, text gate 0, never completed 8, negatives 37 / 2 failed.
- **0.1.5: 14 decks, 4200 fights, 0 crashes, coverage 215 / 215, text gate 0, never completed 7, negatives 37 / 2 failed
  (the same checker gap), row checks 1 (028, false alarm).**
- Negatives 006 #1 / S04 #1 "a matching unit placed from the hand did not trigger it": CHECKER ARTIFACTS. The row is right
  (from the drop zone only, trigger filter 908 0x800); the checker stages a call from hand, not from the drop. The force / scenario
  gap is queued for bug-desk-2 after 1.8.27 (commander).
- Row check 028 #1 "event 2 fires for every RC placement": its trigger filter 908 0x800 limits it to from-drop (the audit:
  a hand call does not fire it). False alarm.
- Unknown codes = "delayed row held by a card that moved since: not run": the hollowed units had already left their circles
  before the end-of-turn retire (retired in battle etc.), so nothing is lost.
- Never completed (0.1.5): 014 #3 / S08 #3 (Nightrose VG: one Nightrose in its deck), 052 #0 / 055 #1 (grade 3+ Seven Seas
  VG: the deck's only one is the G unit Nightzeolla; probe output/c3_builder_a/scripts/chb03_sevenseas_probe.py shows the
  condition right), 017 #0 ("rides a grade 3 unit": a grade 3
  ridden on a grade 3), S03 #1, S07 #1 (SP prints not in the fight decks).
- name_parts: **0 findings** (whole check 2026-11-27, after vintage_pr04 0.1.4 took the corrected Chouchou text; BT12 0.1.2's own step 0 too).
- Header keyword > 34 (not 45): 0 rows. vgsim keyword gate: OPEN (G test engine).

## For g-engine
- Pieces: "+N for each card put into / retired" (017 / 023 / 031, 013 #2: per-count power), "reveal until a grade 1" (012 #1),
  "grade less than that unit" (012 #0), "put it on VC as a heart" (007), "cannot be put into soul by card effects" (035 / 037,
  their 935), "the card(s) put into the drop zone" (048 / 054), "if the soul-charged card has magia" (009).
- My own slip (not the importer): I used condition 45 for "if you did" after non-call steps (CHB03/017, CB05/032 / 043). 45 =
  "this ability called a card" only; the vgsim row check catches it. Fixed in CHB03 0.1.4 / CB05 0.1.1.
