# G-RC01 Revival Collection = mod vintage_g_rc01 0.1.1 (C3 builder A, 2026-11-25/26) - vgsim testing only

**NOT installed.** Built to output/test_mods/vintage_g_rc01. Folder sets/g_rc01_revival_collection. Checked by the tools only.
EN-only release (2017): 50 cards + 12 SP (S01-S12 = 001-012). Ids 24001-24050, SP 24071-24082 (C3 block, g_ids_free.py: free).

## How it is built
- **41 reprints of cards we already build** (`_data/reprints.py` SOURCE): pr06 / pr05 / pr04 / pr promos, BT13-BT15, G-BT02 / BT03 / BT05 /
  EB01 / FC01, and the author's BT10 (006 / 021 / 022, authors_repo; the author's stuff first). These keep the source card's rows
  (printed + hidden), base, Japanese name and Japanese text. hand_encodings `_source_rows()` reads the source spec AT BUILD TIME, so a
  later fix to the source reaches G-RC01 on its next rebuild. The G-RC01 English text, stats, rarity, illustrator and face are its own.
- **7 game-card reprints** (005 BT05/005, 010 BT03/003, 019 EB01/002, 020 BT09/009, 023 BT07/017, 028 BT07/003, 048 BT04/005):
  make_specs `_reprint`, so apply_preview takes every row of the game card. 028 keeps BT07/003's unprinted row #1 in HIDDEN
  (apply_hand drops hidden rows that HIDDEN does not list: check_refs caught it).
- **2 new cards, hand rows**: 001 Holy Dragon, Sanctuary Guard Imperial and 013 Sanctuary Guard Arc (Royal Paladin). Name part
  Sanctuary Guard = 435 (G-FC01, already in g_era_parts.json). JP names: 001 = wiki kanji 神聖竜 サンクチュアリガード・インペリアル;
  013 has no official JP name: our transliteration サンクチュアリガード・アーク (holds the part).
- The Super mod has no G-RC01 cards (import_super: 0 drafts). Official EN faces: 62 downloaded, 0 errors. No errata texts (EN-only).
- make_specs: JP text falls back to the reprinted card's record (as G-SD01). make_sp: art_jp falls back to the EN face.
- Fixes: 026 Mike the Shipwright = 16-copies text row + stat deck_limit 16 (as G-BT06/042); 002 #1 = action 389; 045 Karen text
  slip "[[{CB:1}" (fix_texts).

## Shared-file changes (one-spot Edits in main)
- `tools/mod_pipeline/new_g_set.py`: the template swap used G-BT01's old ids (20100 / 20220); G-BT01 is now 31100 / 31220, so new
  sets came out with G-BT01's id base. Now replaced too (CHB01 / CHB02 came out right).
- `tools/vgsim/interp.py` `targets()`: an effect target with zone low 9 now reads target_number / target_compare as the grade
  criterion. Basis: INFERRED from the layout (abilities.py: target_number / target_compare at 0x60 / 0x64 = a select's grade /
  grade_compare; g-engine's P1 note: the exe builds the target query from entry + 0x40 with build_card_query, the select layout)
  + 26 rows of this shape, none read wrong by it: D-BT02/DSR02#0 "all of your grade 3 units" (3, compare 5), DZ-BT08/103#0 /
  D-LBT03/003#0 "grade N or greater" (compare 1), D-TD01/018#0 "grade 1 or less" (compare 2) ... Not an exe trace of the reader.
  - Impact (`output/c3_builder_a/scripts/low9_grade_rows.py` over retail + mods/ + every output/test_mods build): **26 rows**,
    25 retail (D-BT01/044, D-BT02/DSR02, D-BT03/049, 093, 106, D-BT04/010 x2, D-BT09/010, D-LBT03/003, D-PR/356 x2, D-PR/402,
    D-SS03/T03, D-SS04/T01, D-SS05/003, D-SS09/T01, D-SS10/T01, D-TD01/018, DZ-BT02/061, DZ-BT04/080, DZ-BT08/103 x2, DZ-BT11/046,
    DZ-SS02/T01, DZ-SS03/T01) + G-RC01/013. No other G / promo test build has the shape, so no other set's vgsim result moves.
  - Pinned by `tools/vgsim/tests/test_target_low9_grade_20261126.py` (grade == 3, grade <= 1, no compare = all). It + the P1 and
    standard-gaps tests: 136 OK. Full suite before the test: 895 tests, 6 failures, none in this code (4 engine-parity add-on build
    folders, the code-coverage list, FC02 Ciao = the installed mods/vintage_fc02 0.3.25 still has the old event-162 row, as the
    test's own comment says). g-engine's bench vgsim is a private copy: its push must keep this hunk.

## Audit (audit_lines.py on 0.1.1, VGSIM_G_TEST=1): 139 rows = 132 ok / 7 INEXACT (5 rows + the S02 copies of two)
- Every row's forced record was read against its printed text (`output/c3_builder_a/scripts/audit_view.py`). The source sets of
  most copies (promos, BT13-BT15, BT10) have no audit file of their own, so these verdicts are the first line review of those rows.
- The 13 "row read; condition not met" drafts got a reason each (forced board short of a cost / gate / partner; whether it
  completed in fights). 022 #3: the forced board sets no attacking rear-guard as event 176's card (audit artifact, like event 916
  in C2); the row completed in fights. 026 #1: the header says "this into soul", the row's cost is zone 0x30006 + name filter
  (another Mike), right.
| row | label |
|---|---|
| 002 #0 Arc Saver Dragon (+ S02 #0) | text only: up to one card each from deck / soul / drop / damage, up to three in total, to separate RC (a four-zone select with a running total; Super action 905 has no mapping) |
| 002 #1 (+ S02 #1) | action 389 stops the normal call only; superior calls by other cards are not stopped. Probe `output/c3_builder_a/scripts/rc01_002_probe.py`: Arc Saver is not in the call list, a plain grade 3 is |
| 014 #1 Excite Battle Sister, Gelato | text only: look at N = your units with "Battle Sister": dynamic look count = g-engine P1 numbers 958-962 (bench, not pushed) |
| 017 #0 Raven-haired Ezel | text only: "placed on VC by riding from a grade 3+ unit with Ezel in its name" (ride-from events read the grade only) + "opponent cannot call other than grade 1 to GC" (74 + 281 untried) + LB5 |
| 033 #0 Dragon Knight, Rulen | the granted end-of-battle retire row is left out (Super row flagged) |

All 5 come from the pr06 promo sources (PR/0480, PR/0397, PR/0396, PR/0379), which have the same state. A fix there flows into G-RC01.
- 050 #0 Mirkka: exact row, but its piece pr04.c (history 370) is pushed and in no built engine: vgsim keeps it false (1172 of 1172 cancelled).
- 013 #0 caught the vgsim targets() gap: before the fix the grade 3 Arc gave itself +5000.

## Fights (run_set --only vgsim --no-legion -n 300)
- 0.1.0: 22 decks, 6600 fights, 0 crashes, 139 / 139.
- **0.1.1: 22 decks, 6600 fights, 0 crashes, coverage 139 / 139, negatives 37 checks over 32 abilities, 0 failed.**
- Never completed 16: deck / AI gates (007 #0 / #1 + S07, 025, 032 #1, 033, 037, 041 #1, 043 #0: GB / LB never reached; 026 #1
  needs two Mikes on RC; 004 #0 / S04 #0 cost unpayable; S01 #1 / #3 condition: no Sanctuary Guard heart in that deck; 050 #0 above).
- Text gate: FAILS on 4 unparked text-only rows (002 #0, S02 #0, 014 #1, 017 #0). Not parked: the policy needs a board post (commander).

## Header keyword > 34 (not 45) rows (commander 2026-11-26: dead in game until the keyword gate opens them)
- `output/c3_builder_a/scripts/kw_over34.py G-RC01` on 0.1.1: **6 rows** = 031 #0 Unite ACT (59), 032 #0 Blaze AUTO (53) + #2
  hidden (54), 044 #0 Harmony AUTO (46) + #2 hidden (47), 046 #2 hidden (47). All copied from pr06 rows. The 0.1.1 fights ran
  before bug-desk's vgsim gate (VGSIM_G_TEST=1 = OPEN there anyway), so no gate line was printed in those runs.

## For the commander / g-engine
- pr06 gaps found here (not fixed there): PR/0481 Mike has no deck_limit 16 (Super text row); PR/0480 #1 could use action 389 as here.
- Engine pieces: a four-zone "up to N in total" call select (002 #0); a ride-from NAME check + "only grade 1 to GC" (017 #0); P1 (014 #1).
- Scripts: output/c3_builder_a/scripts (lane_run.ps1, set_build.ps1, set_check.ps1, set_full.ps1); logs output/c3_builder_a/logs.
- Next (not started past this): G-CHB01 (ids 24101-24175, SP 24201+, Re: 24230+) and G-CHB02 (24251-24325, SP 24361+, Re: 24390+)
  folders are made (new_g_set.py) and their DingDongDB records fetched (96 / 106). Both have errata'd Re: / SP texts ("Updated",
  DDB "up" faces) to handle with OLD_TEXT + original faces.
