# Commander handoff - C3 team (2026-11-27)

Second commander session went red (35+ exchanges). Read this first, then `notes/sets/g_era_status.md` (the board; only the
commander edits it; the 2026-11-26 / 11-27 block after the "OPEN commander item: G engine fork" paragraph is current), then
MEMORY.md. Older handoff: `handoff-commander-c3-20261126.md` (job, rules; still valid).

## The job
Build ALL of C3 (G 2017) as vgsim-tested TEST mods, every keyword working: G-RC01, G-TD11/12, G-CHB01/02, G-BT10, G-CHB03 + G-LD03,
G-FC04, G-CB05 + G-TD14, G-BT11 + G-TD13, G-BT12, G-CB06 + G-TD15, G-BT13. Commander approves pushes (bench fights + self test
0 failed + sha1 + main suite count), updates the board after each report, asks the USER before any install.

## Team (Remote Control on; all restarted after the PC freeze 2026-11-27 ~00:36)
| name | id | role |
|---|---|---|
| c2-builder (builder A) | local_b8da10cb-add4-4296-9cac-4699a65665dc | ids 24000-24999: RC01, CHB01/02, CHB03 + LD03, CB05 + TD14, BT12 |
| c2-checker (builder B) | local_17a74100-6aba-40dd-9f5f-b4a60660127b | ids 25000-25999: TD11/12, BT10, FC04, BT11 + TD13, CB06 + TD15, BT13 last |
| g-engine | local_9263e448-75fc-4df1-a1b5-e3be53d957b7 | ONLY engine writer (bench_genginee -> output/engines/engine_g_test) + ONLY writer of sets/g_bt01/_data/import_super.py (template) |
| bug-desk-2 | local_be114d8e-42c3-4953-bc3b-8bf01ec93e5d | user bugs, add-on packs, author adoption (old bug-desk local_9cb3100f went red) |
Tell all four your new session id first. They reply to whoever messages them.

## C3 progress (~30-35 %)
- Test builds done: G-RC01 0.1.1, G-TD11 0.1.2, G-TD12 0.1.1, G-CHB01 0.1.3 (7 INEXACT).
- In fix: G-CHB02 0.1.2 (name parts 003 / 045, 7 successful markers kind 1, 15373#3, 4 text-gate rows waiting on pieces
  Stride-by-effect + does-not-retire, negative S24 #3 = G-BT02/008 #3 same-column); G-BT10 0.1.6 (-> 0.1.7: Ritual 5 + 20
  never-completed / 19 text-only rows).
- First build only: G-CHB03 0.1.0, G-LD03 0.1.0. Not started: FC04, CB05, TD14, BT11, TD13, BT12, CB06, TD15, BT13.

## Open queues (what each helper is doing)
- **g-engine:** earlier-step piece (filter 913 | 0x100 IS, CL GC1_913_IS) PUSH OK'd: waiting for its sha1 + main suite 924 same
  6 + 0 errors + a fail-closed pack guard (engine without GC1_913_IS passes EVERY card on IS rows). FC03 0.1.18 (015 #1 chooser).
  802 re-audit: BT06 7, BT09 5, CB04 4, TD08 1, TD10 1. Piece order OK'd: grade +1 while paying Stride (data) -> "units called by
  this effect" -> Stride by an effect -> does-not-retire -> RC + drop select, one-heart Legion search, successful unit retired,
  nullify cannot be hit. Must stay off BT03 / 05 / 07 / 08 until builder B reports.
- **builder B:** chooser-256 fixes (G-BT03/002 #1, BT05/001 #1, BT07/009 #1 + S07, 020 #1 + S30, 042 #1, BT08/006 #2 + S04 #2,
  030 #2 whole-soul dump) -> test_mods + main runs; G-BT03 version -> bug-desk-2; 802 re-audit BT10 4 + BT08 1; then BT10 0.1.7.
- **builder A:** CHB02 rebuild (name parts, markers, 15373#3, 802 rows 2) -> G-BT02/008 #3 fix (test build only; G-BT02 INSTALLED,
  installed copy waits for the user) -> 802 rows CHB01 4 / CHB03 3 -> CHB03 + LD03.
- **bug-desk-2:** CPU Stride cost fix OK'd 2026-11-27 (Leon 6722: stride_cost gate never true in the game; "striding" flag +
  clear on cancel / step end / turn change + tests + CPU regression; see the board) -> building ->
   Kaisergrader wrong-code bug
  -> self test on output/addon/engine_3_4_check (10.6.211 + vt77) -> 1.8.27 / 1.8.27-T rebuild on DZ-BT12.3.4 (no clash) -> PR06
  items (PR/0578 #0 chooser + marker row 3, 802 rows 3).
- **USER INSTALL YES (2026-11-27, "u have my yes"):** 1.8.27-T on I: + 1.8.27 testers on H:, relayed with conditions (Stride plan
  OK'd + checked or ship without it and say so; self test 0 failed + sha1; check_addon_build clean; backups + user decks; max 6
  zips). Verify bug-desk-2's install report against those. USER YES 2026-11-27 ("Yes, add it"): G-BT02 0.1.5 (008 #3 filter
  917, DD2_GFIX) also goes into 1.8.27-T ONLY; testers keep the old G-BT02.

## Installed state
- I: dinput8 = vt76 G guard fix (sha1 5f979580; user CONFIRMED "Yes, I approved it"; backup dinput8.vt74.bak.dll). Badge: ours
  G Guardian = 63 (author 60 = Force).
- Nothing of C3 installed. G engine pieces (P3, P7, Ultimate Stride GU_ULTIMATE sha1 07d1e7c1..., 913 IS) are engine_g_test
  only; add-on gets them only after the user's in-game test (sheet notes/sets/g_ingame_test_sheet_20261126.md).

## Commander rules learned this round
- One writer per file: the template = g-engine; a set's hand rows = its owner (or whoever the commander hands it to).
- Any set RE-IMPORTED pulls the g_bt01 template (STATE_ROWS kind 0, chooser block, 913 maps, 802 flags) first.
- Helpers' messages queue while they're mid-turn: repeat key calls in short form if a reply shows they missed one.
- Private GitHub backup: finsterking/dd2-pre-alpha, `python "Modding Stuff/tools/backup/push_pre_alpha.py"` (memory
  dd2-pre-alpha-repo). Re-run it after big rounds.

## Still open from before
- Merge the G engine fork (engine_g_test lacks main's csleeve.c / egalt.c / pr04.c / speed.c) onto main before ANY G install.
- Main suite's 6 standing failures (engine parity x4, test_fc02_new Ciao, coverage condition 1093): who broke Ciao.
- Great Nature delayed retire PARKED (needs the user's before/after Legion test + tester log).
