# HAND-OVER for refresh: C3 builder B (2026-11-27 ~06:40)

The next session takes over **C3 builder B**: id block 25000-25999, G-era test builds, vgsim only.
- Never launch the game. Never install to I: or to the testers' pack. Say "checked by the tools".
- Heavy jobs go through `tools/lane.py`, one at a time, in a visible Terminal tab. Set `VGSIM_G_TEST=1`.
- Commit only when told.
- Commander session (may be refreshed too): "C3 commander (continued 2026-11-27)". g-engine is frozen until g-engine-2 starts.

Full set notes: `notes/sets/g_bt11_demonic_advent_g_td13_evil_eye_sovereign_20261127.md`. Read that first; this file is the summary.
Scripts: `output/c3_builder_b/scripts`. Run them from `Modding Stuff/tools`.
- Lane wrappers: `c3b_build.ps1`, `c3b_fights.ps1`, `c3b_audit.ps1`, `c3b_run.ps1`, `c3b_vgsim_tests.ps1`.
- Checks: `c3b_parts_precheck.py`, `c3b_row_scan.py`, `c3b_kw_markers.py`, `c3b_bt11_td13_probe.py`.

## Queue (commander's latest)
1. Finish G-BT11 + G-TD13: the open items below.
2. Re-import G-FC04 once g-engine's G guardian package lands. Notes: `notes/sets/g_fc04_g_fighters_collection_2017_20261127.md`.
3. BT07/047 + 050 heart fix in BT07's next rebuild: zone 0x360006.
4. G-BT13 is builder A's now. Ids **25800-25999 are FREE for BT13** (`g_ids_free.py 25800-25999` = free, checked 06:40). The commander has asked for this confirmation and has NOT received it yet.

## G-BT11 Demonic Advent: test build 0.1.4 in output/test_mods
- Ids: 25501-25604, SP S01-S36 = 25621-25656, Re:01-03 = 25661-25663.
- Build: clean. The only visual findings were the UPDATED stamps on S21 / Re:03, and those faces are now replaced by Cardfight-wiki scans (after the 0.1.4 build, so they show in the next build).
- **Collision WARNING line, to list in every build report:** `WARNING ui/cardillust/G-BT11/1024/G-BT11_102_ILLUST.tpc: hash collision ... illustration left out`. That makes it an INSTALL BLOCKER (on the board).
- Fights (run 06:04, name_parts ON): name_parts 0, coverage 346/346, negatives 17 checks / 0 failed, **6000 fights 0 crashes**, never completed 15, text gate PASSES (15 parked).
  - Unknown codes cond 733 ×9 / 393 ×4 come from other sets' cards in the opponent decks; the row scan shows none in BT11 / TD13.
- Gate line: `vgsim keyword gate: OPEN for keywords 46-99 / 200-255 (G test engine (gc1_kw_active))`.
- Keyword > 34 rows: 61 (Blaze 53, blazing 54, Darkness 55, Brave 57, Revelation 69; markers included).
- Verdicts: drafted 323 ok / 23 INEXACT from the 05:24 audit (0.1.1). **Re-audit + redraft needed** (`draft_verdicts.py --force`): 096 / 098 / 099 were re-shaped after that audit.
- Probe `c3b_bt11_td13_probe.py`: 8 checks, 7 OK, 4 of them negatives.
  - Passing: 302 rows normal / dominated, 099 ZTB / non-ZTB, 085 Amon / non-Amon, 020 normal hit.
  - FAIL 020 on a dominated hit is a vgsim gap: the dominated attack has no battle record, so cond 140 is false. Reported for g-engine; the row itself is exact.

## G-TD13 Evil Eye Sovereign: test build 0.1.0 in output/test_mods
- Ids 25701-25718. Fights (06:11): name_parts 0, coverage 26/26, negatives 2 / 0 failed, **900 fights 0 crashes**, never completed 3, text gate passes.
- Verdicts: 24 ok / 2 INEXACT. 001 #2 was set to ok by hand (it's the Stride reminder line).
- **OPEN, the next step:** G-TD13/002 is a G guardian in the trial-deck layout.
  - The template's `_g_units` gave it a Stride row on #0 and put STRIDE_TEXT over its call row #1. The scenario check showed a KeyError on 002 #2.
  - The fix IS WRITTEN at the end of `sets/g_td13_evil_eye_sovereign/_data/hand_encodings.py`: #0 = a text row, #1 = the importer's call row (event 311 + action 299).
  - Still to do: check that the file loads (the write was interrupted), rebuild **0.1.1**, then the fights. The 0.1.0 fights ran with the bug.
  - Tell g-engine-2 that `_g_units` in the g_bt01 template only skips G guardians whose #0 starts with [G Guardian].

## Shared edits (one spot each; the commander OK'd them as test-build edits)
- **vgsim event 302** (`tools/vgsim/engine.py`): `_attack_events` fires 302 only for a dominated attacker, and `dominated_attack` fires `302(player=by)`.
  - Exe evidence: case 0x1402d65f9 gates on card +0x320 bit 12, the bit `dominate_act_update` reads. Retail D-SS09/002#1.
  - Test: `tools/vgsim/tests/test_dominated_302_20261127.py` (2 OK).
  - `test_interp.AttackEvents` was updated (302 is no longer expected on a normal attack); that test plus the new two pass.
  - **Suite by name: the full run (967 tests) showed the 6 standing failures + AttackEvents. AttackEvents was then fixed, but the FULL suite was NOT rerun after that fix.**
    - Rerun it: `c3b_vgsim_tests.ps1 discover -s vgsim/tests -t .`.
    - Expected 6, by name: `built_addon_dlls_self_test`, `every_build_has_every_piece`, `engine_parity marker_check_bites` + `tristen_pieces`, `fc02 Ciao`, `interp Coverage` (cond 1093).
    - The commander wants the result sent BY NAME.
  - g-engine's follow-up notes (not done yet):
    - The gated line in `_attack_events` can never fire in vgsim; it can be deleted.
    - Update both docstrings: `dominated_attack` says "no attack events", and the `_attack_events` list names 302.
    - The commander asked for one more test, "D-SS09/002 still fires".
  - Builder A's replacement reruns G-BT12/016, 035 and 036.
- **`tools/donor_modtool/modtool.py`:** a new ILLUST whose path hash h1 hits a stock file is skipped with a WARNING; any other collision still raises. G-BT11/102: h1 0xD98AA8E4 = pack 44. Leave the writer fix alone (an owner comes later).
- **`output/test_mods/_test_name_part_not.h`:** not-lines for G-BT11/012 + S13 "Maiden of Divine Spring, Lien" and G-TD13/002 "Hermit".
  - The BT11 one turned name_parts RED for every set from 05:15 to 06:05, until the fix. The commander knows.
  - `c3b_parts_precheck.py` now judges with the main + test headers. Run it BEFORE any new set's build lands.

## Other open items
- Push rule (commander): only after bench fights, self test 0 failed, sha1, and the suite by name. Nothing pushed or committed.
- Parked rows (`notes/sets/g_parked_abilities.json`, 15 keys): BT11 002, 005, 018, 029, 033, 034, 037, 040, 064, 083, 104, plus the SP copies S03, S29, S30, S35. Each has its g-engine piece in the reason.
- Memory to update: `g-era-sets-run.md` (lessons below are not yet saved).

## Lessons from this round
- Cond 45 = "this ability CALLED a card", not "the step did something". Result conditions: 33 did not call, 80 put into soul, 132 stood, 28 put into the deck. "You may X. If you do" = the optional flag 0x10000.
- Super "bind the top card" = a select on 0x190001 (grade = how many). vgsim picks nothing there. Use look (9) + choose from 0x1A + bind (49).
- `make_specs` `zip()` drops a paragraph when EN and JP split differently (TD13/001).
- Trial-deck-layout G guardians break `_g_units` (TD13/002).
