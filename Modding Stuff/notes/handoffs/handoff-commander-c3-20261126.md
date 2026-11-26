# Commander handoff - C3 team (2026-11-26)

The old commander session (local_79615b7f..., "C2 cleanup then C3") went RED and handed off here. Read this first, then
`notes/sets/g_era_status.md` (the board; only the commander edits it), then MEMORY.md.

## The job
- User: finish C2 (DONE 2026-11-25), then build ALL of C3 (G 2017) as vgsim-tested TEST mods: G-RC01, G-TD11/12, G-CHB01/02,
  G-BT10, G-CHB03+G-LD03, G-FC04, G-CB05+G-TD14, G-BT11+G-TD13, G-BT12, G-CB06+G-TD15, G-BT13. The full pipeline: vgsim, engine work
  where needed, line-by-line testing, kill bugs early, EVERY keyword working 100%.
- You are the commander: you approve pushes from benches (3-way merge, only on your OK after bench fights + self test + main suite),
  update the board after each report, and ask the USER before any install.

## Team (all Remote Control on, auto mode)
| name | id | role |
|---|---|---|
| c2-builder | local_b8da10cb-add4-4296-9cac-4699a65665dc | C3 builder A, ids 24000-24999: RC01, CHB01/02, CHB03+LD03, CB05+TD14, BT12 |
| c2-checker | local_17a74100-6aba-40dd-9f5f-b4a60660127b | C3 builder B, ids 25000-25999: TD11/12 (DONE 0.1.2 / 0.1.1), BT10, FC04, BT11+TD13, CB06+TD15, BT13 last |
| g-engine | local_9263e448-75fc-4df1-a1b5-e3be53d957b7 | ONLY engine writer (bench_genginee/engine_g -> output/engines/engine_g_test) + C3 keywords |
| bug-desk | local_9cb3100f-03a0-44a2-8a9d-95cdccdb6e78 | user bug reports + add-on builds (1.8.27 / 1.8.27-T) + author donor adoption |
Every release report from a builder holds: version, audit counts, fights / crashes / coverage / negatives, rows waiting on
g-engine, the count of keyword > 34 rows, and the "vgsim keyword gate: OPEN|CLOSED" line.

## State at handoff
- **Keyword gate** (memory keyword-gate-above-34): the exe kills every ability with a header keyword above 34, and the author opens
  only 45. About 200 of our G rows (Rescue 56, Unite 59, Darkness 55, Brave 57, Bloom 52, Engorge 62, Charge 63, ...) never fired in
  game. The fix (46-99 + 200-255 tested as 0) is in main: the add-on (his ms3_kw_active, one line) and vgsim (gate OPEN for
  VGSIM_G_TEST=1 or for a DLL with the hook). In-game checklist: `notes/bugs/rescue_20261126.md` (222 rows, Rescue first).
- **1.8.27 / 1.8.27-T:**
  - Engines vt77 9C8EB522 (testers) / vt76 28088A96 (Tristen), self test 0 failed, Rescue WORKS on vt76 in vgsim.
  - The packs need a rebuild: TESTER_NUMBER was still 1.8.25 (fixed in main), and builder B's G-BT10 uses name part 488. **488-501 are
    RESERVED** for the add-on's PART_REMAP; c2-checker is moving it.
  - G-BT10 also FAILS name_parts (036 Tamanoi lacks ラブ, 014 Blockade Ganga lacks ブロケード), which stops every run_set. c2-checker
    has been told.
  - The Tester Pack folder is at 6 zips. NOTHING installed.
- **Author DZ-BT12.3.3 + 3.4** (overnight 2026-11-26; downloads in `I:\Dear Days 2 Author Package\`: 3.4 parts 1-3 +
  update-from-12.1.0 zips):
  - 3.3 = AI damage-deny fix, Alfred AI, "Tristen Fixes (Penta Magus, Legion)" = OUR PRs, so drop our overrides.
  - 3.4 = AI fixes, Blastina marker GC badge fix, multi-marker badge fix, install error fix, Neo fix.
  - bug-desk is adopting 3.4 and rebuilding 1.8.27(-T) on it. It reports the clash list first.
- **NEW user in-game bugs (2026-11-26, sent to bug-desk):**
  1. G guard tab icon shows a FORCE badge.
  2. "my g-guard is broken all together".
  3. The CPU paid its Stride cost with Valeos (G2) + Plato (G1) + Dracokid (G0). Possibly the known hand dump (stride.lua fix not
     installed), or his new AI.
  - Likely cause: the user installed his 3.3/3.4 over Tristen's Install on I:, replacing our dinput8 vt74 and badges.
  - bug-desk checks I: read-only first.
- **g-engine:**
  - P1-P5 pushed. P3 PUSHED 2026-11-26: engine_g_test sha1 49a5bcde9493b0b5ea733fc996bc5124be75f019 (/DGC1_P3, -T only after the
    user's test, sheet `notes/sets/g_ingame_test_sheet_20261126.md` T2a-T2c). Main suite 909 tests, the same 6 standing failures.
    TCB02 0.1.15: 3300 fights, 0 crashes, 227/227.
  - Engorge re-proven with the gate OPEN (TCB01 3900 fights, 207/207).
  - Queue: P7 (BT05/007 + S05 only, flag GC1_P7) -> the gunits.c gu_heart_row_off stopgap that blocks TCB01/023 #4 Hokagecongo
    (369 -> 0) + CB04/016 #3 -> keyword sweep -> P6 -> Rapt / Thuria -> Honoly.
  - **Keyword sweep:** Dominate (13 rows: G-BT11/12, G-TD13) and the "rush ability" (G-BT10, 7) are missing from
    `notes/sets/g_keywords_basics.md`. Ultimate Stride / Zeroth were not found in the C3 Super texts (`H:\claude\c3_texts.tsv`).
  - USER: "dominate, ritual, magia and hollow all exist in the game already in standard", so REUSE the standard cards' rows. Don't
    build engine pieces. Check that our Ritual / magia rows match the standard encoding.
- The board edit for P3 / name parts / 3.3-3.4 / keyword gap was NOT written (interrupted). Write it first.

## Open commander items
- Merge the G engine fork (output/engines/engine_g_test lacks main's csleeve.c / egalt.c / pr04.c / speed.c) back onto main
  before ANY G install.
- Main suite has 6 standing failures (engine parity x4, test_fc02_new Ciao, coverage condition 1093): find out who broke Ciao.
- Great Nature delayed retire: PARKED. It needs the user's before/after Legion test + the tester log
  (`notes/bugs/great_nature_delayed_retire_20261125.md`).
- USER QUESTION, not answered yet: "is it possible to make our own private github for tristen's stuff? name it dd2 pre alpha?"
  Yes, with `gh repo create --private`. Before creating it, ASK: what goes in (Tristen's pack source / add-on tools / notes?), which
  GitHub account, and never push the author's files or user private data. Creating it is outward-facing and needs a clear yes on
  those details.

## Rules (from memory; all still apply)
- NEVER launch the game; the user tests in game. Say "checked by the tools".
- Never install to I: or H: without the user's yes. Never touch E:\...\steamapps\common\VGDD2.
- Test sets go in output/test_mods, never mods/. G test pieces sit behind DD2_G_TEST.
- Author's stuff always wins on any clash. Card ids stay below 32768.
- Heavy jobs go through tools/lane.py in visible Terminal tabs.
- No python3 in Bash. Use cmd.exe, not bare cmd. Keep RAM low and C: free.
- Tester packs ship missing pieces only. Credit Tristen. Max 6 zips per folder.
- Version naming <Latest Booster>.<Major>.<Minor>.
- Keep the user's in-game edited decks.
- Red chat -> new session with full handoff + Remote Control ON, then turn off and ARCHIVE the old one.
