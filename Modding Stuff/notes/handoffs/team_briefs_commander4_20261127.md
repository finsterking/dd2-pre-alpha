# Team briefs from commander #4 (2026-11-27)

Commander: **c3-commander-4**, session `local_550abfd4-9bf5-4711-b9a7-eec2b73f18cf`. Report to it with SendMessage (that exact id).
Plan (user-approved): `Modding Stuff/notes/handoffs/plan_dzbt13_then_c3_20261127.md`.

## Common rules (every helper)
- Read MEMORY.md first, then the plan, then your section below.
- Never launch the game. Only the commander edits the board `notes/sets/g_era_status.md`.
- The author's numbers always win clashes; ours get renumbered. The user's decks and saves are kept.
- Heavy jobs go through `tools/lane.py` (2 heavy 6 GB + 2 light 1.5 GB) in a visible Terminal panel tab.
- No python3 in Bash. No Japanese in PowerShell args. Deletes go to the Recycle Bin. At most 6 zips in Tester Pack.
- Commit nothing unless the commander says so.
- Standing user yes for builds, id moves, engine ports and I: installs. H: gets a built testers zip only, no install.
- Anything outward (PR to the author, Discord) needs the user's yes, asked through the commander.
- A push approval needs all of these:
  - bench fights
  - self test 0 failed
  - sha1
  - main suite compared BY NAME against the baseline (965 tests, 6 standing failures by name, 0 errors)
- Shared notes folder for big findings and hand-overs: `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_f3cccadf-a6e7-4476-acba-bf3de21d999c`.
- **GATE OPEN 2026-11-27 ~12:35: phase 1 GO** (bug-desk-2's RESULT verified by the commander). adopt-13 / ids-sprites / g-engine-2 / bug-desk-3
  may build and use heavy lanes. Builders stay on light lanes until phase 1's id moves land and the commander sends GO.
- (old gate text) Phase 1 starts only after bug-desk-2's running 1.8.27-T install on I: reports its RESULT line. Until the commander sends GO:
  - Read-only prep is fine: reading, planning, reading the author package.
  - No builds, no writes to `Tester Pack` or I: install folders, no heavy lanes.
  - Builders may use light lanes for vgsim-only work (see their sections).

## adopt-13 (phase 1 lead)
Plan Phase 1 steps 2, 5, 6 and 7. Recipe = the newest donor notes in `notes/donors/` (DZ-BT12.3.x) + bug-desk's hand-over
`side-session-notes\local_9cb3100f-03a0-44a2-8a9d-95cdccdb6e78\bug_desk_handover_20261127.md`.
1. Clean base `Tester Pack\_clean_base_DZ-BT13.0.3` from `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.0.3`.
2. Diff it against 3.4: engine version + new hooks, card ids, name parts, badges, shop rows / packs, CPU recipes + AI ids, deck search, ranked ban list.
3. Write `notes/donors/donor_dzbt13_0_3_adopted_20261127.md`. Send the number lists to ids-sprites and the engine diff to g-engine-2.
4. After ids-sprites and g-engine-2 report done:
   - Fold in vintage_pr06 0.1.6 (PR/0448 Gororo) and G-BT02 0.1.5 (both packs).
   - Build 1.8.28-T (I:) + 1.8.28 testers (H:, built only).
   - Checks: check_addon_build clean, name_parts 0, self test 0 failed, main suite by name, CPU regression (Tristen / Leon / Harvey vs the vintage CPUs).
   - Our customs follow his ranked ban rule (banned from ranked, still playable).
5. Install 1.8.28-T on I::
   - backups
   - decks kept
   - sha1s read back
   - <= 6 zips
   - report a RESULT line + what the user should look at in game

## ids-sprites
Plan Phase 1 step 3. Author first, always.
- Clash check against our vintage + G sets for: card ids, name parts, conditions / actions / filters / events / status, badges, recipes, CPU AI ids, shop decks.
  - Give our vintage BT13 set a special check: same set code as his new Fantome set.
  - Extend `test_number_clash` to his 13.0.3 source and run it.
- Move what clashes. Redo saves and decks with the convert step, keeping the user's decks.
- Re-check G-BT13's planned ids 25800-25999 AFTER the moves and tell builder A-2 + the commander.
- Sprite sheets:
  - card-text badge sheet: his 50-54 / 60 plus any new ones; ours 55-59 / 63 move if needed; both sheets must match (memory text-badge-codes)
  - icon sheet: his icon fixes
  - nation tabs
  - new Legion / Fantome skill animations: must not clash with our attack animations
- Report each move list to adopt-13 and the commander.

## g-engine-2 (only engine writer; declare.c belongs to bug-desk-3)
1. Read the hand-over `side-session-notes\local_c5dad974-6c64-4704-8761-99302faba6d6\g-engine_20261125.md`, section "HAND-OVER 2026-11-27 ~02:00", and the last sections of `notes/sets/c2_inexact_by_piece_20261125.md`.
2. Phase 1 (after GO), plan step 4:
   - Port our engine pieces onto his new dinput8 source: deckfilter, csleeve, egalt, decl, perf, G guard, etc.
   - Check his new accent-free deck search against our deckfilter.c.
   - Merge the G engine fork (engine_g_test lacks csleeve / egalt / pr04 / speed).
   - Merge bug-desk-3's declare.c.
   - Exit bar: self test 0 failed, sha1, add-on port-trap guards.
3. Phase 2 queue, in order, bench first, push on the commander's OK:
   1. AUTO_KNOWN 950 template fix
   2. G guardian package (filter 919, event via discard_hook + fire_event_src; test_number_clash over every number space + the author's source)
   3. Delete keyword
   4. answer builder A's end-phase question (does the end-phase path skip state 5 / 231?)
   5. D does-not-retire
   6. the ranked list
- You also own the G in-game test sheet `notes/sets/g_ingame_test_sheet_20261126.md` (T1-T5).

## bug-desk-3 (takes over from bug-desk-2 `local_be114d8e-42c3-4953-bc3b-8bf01ec93e5d`)
1. Read `side-session-notes\local_9cb3100f-03a0-44a2-8a9d-95cdccdb6e78\bug_desk_handover_20261127.md` and `notes/handoffs/handoff-bug-desk-20261126.md`.
   Wait for bug-desk-2's RESULT line (the 1.8.27-T install on I:) before touching anything on I:.
2. Magus declare fix (user's pick: ONE copy per name, fixed order, so the top card and copy counts stay hidden):
   - declare.c: decl_restore puts the full deck list back, counts included.
   - elog hide / restore lines.
   - Self test on a fake fighter.
   - Background: `notes/bugs/magus_declare_order_20261126.md`.
   - Hand the file to g-engine-2 for the 13.0.3 port, so it rides in 1.8.28.
   - A PR to the author only on the user's OK, asked through the commander.
3. The BT11/102 ILLUST hash collision (h1 0xD98AA8E4 vs stock pack 44): `modtool.py` now skips it with a WARNING, which is an install blocker for G-BT11. Make the archive writer hold two entries per h1, or prove the game's lookup.
4. User bug reports, then the vgsim harness items in the hand-over.

## builder A-2 (C3 builder A replacement)
1. Read `side-session-notes\local_c5dad974-6c64-4704-8761-99302faba6d6\c3-builder-a_handover_20261127.md` (old brief + rules + Ultimate Stride recipe).
2. Allowed now, light lane / vgsim only:
   - Review the UNCOMMITTED end-phase edit (`tools/vgsim/engine.py _phase_end` + `test_endphase_unlock_20261127.py`) and report it. The commander decides the commit.
   - DDB fetch for G-BT13.
   - Once builder B's 302 suite-by-name is in: rerun G-BT12 016 / 035 / 036 (event 302).
3. After the commander's GO (phase 1 id moves landed and ids-sprites re-confirmed 25800-25999 free): build G-BT13 (mod vintage_g_bt13) as a vgsim TEST build in ids 25800-25999 with the Ultimate Stride recipe. Release report as in the hand-over.

## builder B-2 (replacement: old builder B `local_17a74100` no longer exists, 2026-11-27 ~12:20)
- Read `notes/handoffs/handoff_c3_builder_b_20261127.md` + `side-session-notes\local_c5dad974-6c64-4704-8761-99302faba6d6\c3-builder-b_20261126.md`.
  Your scripts are in `output/c3_builder_b/scripts`.
- G-BT11 0.1.4 + G-TD13 0.1.1: audit, probes, fights. The TD13/002 fix is written; rebuild as 0.1.1.
- Show the vgsim event 302 fix with the full suite by name.
- FC04 re-import after the G guardian package.
- Light lanes only during phase 1.
