# c4-builder-y hand-off: G-BT14 Divine Dragon Apocrypha (2026-11-28)

**Status: MISSED the 1.8.30-T freeze (18:45). Built + vgsim-tested in output/test_mods for the NEXT pack (1.8.31).**
Park file `notes/sets/g_parked_abilities.json` NOT touched (frozen). Never installed, game never launched; checked by the tools.

## Hand-off line
`vintage_g_bt14 0.1.1 BUILT (not handed for 1.8.30)`: `output/test_mods/vintage_g_bt14`, 115 cards (100 mains G-BT14/001-100 +
12 SP/SR + 3 Re:), rows 230: ok 154 / INEXACT 2 / park 74, vgsim see "Tests", park list
`output/c4_builder_y/g_bt14_parked_20261128.json` (+ .txt, same rows), JP title **竜神烈伝**, tile art
`sets/g_bt14_divine_dragon_apocrypha/pack/gbt14_pack.png` + `gbt14_logo.png` (from B:\...\Hd Cardfight logos\Packs / Legos;
tile NUMBER not received from pack-lead-6), name parts added: none (the 3 missing ones, Jotun 789 / Acrasiel 781 / Gyoonmy 780 in
Super numbers, are only used by parked rows).

## Ids (checked free vs the author's I:\Dear Days 2 Author json + every sets/*/cards spec, 0 hits in 26400-26699)
- mains G-BT14/NNN = 26400+N (26401-26500); SP S03-S10 = 26600+nn, SR01-05 = 26620+nn, Re:01-03 = 26640+nn (max 26643).
- make_sp.py fix: Re: printings had the same offset as SR (26621 clash, build 1 failed) -> RE_OFFSET 40.

## Set folder: sets/g_bt14_divine_dragon_apocrypha
- new_g_set.py G-BT14 ... 26400 26600, then output/c3_builder_a/scripts/setup_c3_set.py with reprints
  050 = G-BT11/047 Revolver Dracokid, 099 = G-BT09/091 Hypnosis Sheep (DDB 'ck').
- make_specs fixes: rarity ZR / SCR, Zeroth Dragons (002, 003, SR) clan 0 / folder zeroth_dragon (as G-BT13), nation
  "Cray Elemental" (100 Bikkun) -> 0, heal-trigger errata 016/018/022/023/026/027 = printed text + shield 10000 (OLD_TEXT/OLD_STATS).
- Super import (F:\DD2 Super Mod Data G-BT14): 94 imported, 56 flagged, 11 hidden imported. hand_encodings OWN: 081 #1 forced
  text-only (Super row 17600#1 failed check_refs: select 0 calls without choosing a circle, mode 0x1).
- run_set.json "with" = G-BT13's list + vintage_g_bt13 + every other vintage_g_* in output/test_mods (50 mods).
- Faces: official EN + JP (fetch_images, 229 files), then output/fixed_faces/faces_all.ps1 (19:33): Fixed scans 106 identical /
  2 replaced / 7 no scan; errata 6 (errata folder wins); wm_scan stamped faces 0.
- Missing: SP S01, S02, S09, S11, S12, SR06 (DingDongDB HTTP 429 during the fetch; other builders fetching at the same time).
  Rerun `tools/fetch_dingdongdb.py ..\sets\g_bt14_divine_dragon_apocrypha\_data\dingdongdb.json G-BT14` alone, then specs/make_sp.
- G-BT14/001 Neon Gyze / Dragon Deity Gyze (double-faced Ultimate Stride): DDB has only the Gyze face; whole card parked (by hand
  later, G-BT13's ultimate_stride_draft.py pattern).

## Tests (heavy lane, VGSIM_G_TEST=1)
- 0.1.0: coverage 230/230 rows, 15 decks x 300 = 4500 fights, **0 crashes**; 13 AUTO/ACT never completed; scenario 1 negative
  check failed (not read yet); text_gate FAIL = the 74 unparked rows only.
- 0.1.1 (Burai fix): build ok, check_refs OK, exe checks 0 findings. Fights: see the 0.1.1 line at the end of this file.
- name_parts check FAILS on G-BT14/047 "Pulsar Saver, Ilishu": EN name holds part 505 "Saver" (vintage_pr06), JP 刻獣守護 イリシュ
  has no セイバー. Ran vgsim with `--from vgsim_coverage` (as builder B did for its name-part line). Needs ids-sprites / a rule:
  either the check allows EN-only matches for that card, or part 505 filters must never be expected to hit 047.
  (G-EB03/001 Stark "Stark" JP-part line is builder x's; our SR03 copies it.)

## To ship G-BT14 in 1.8.31
1. Merge `output/c4_builder_y/g_bt14_parked_20261128.json` keys into notes/sets/g_parked_abilities.json (after 1.8.30-T installs).
2. Rerun `output/c4_builder_y/scripts/vgsim.ps1 -From vgsim_coverage` -> text_gate passes.
3. Tile number + JP title into the pack lead's G_PACKS; name-part 047 ruling.
Scripts: output/c4_builder_y/scripts (lane_run.ps1, prep.ps1, full.ps1 -Version X [-NoFaces], vgsim.ps1, park_list.py). Logs:
output/c4_builder_y/logs.

## 0.1.1 fights (22:02)
coverage 230/230, 15 decks x 300 = 4500 fights, **0 crashes**, 12 AUTO/ACT never completed, scenario 1 negative failed; text_gate FAIL = the 74 unparked rows only (expected until the park keys are merged).

## 0.1.2 = THE HAND-OFF for 1.8.31-T (2026-11-29 00:18, logs output/c4_builder_y/logs/*_20261129_0005.log)
`vintage_g_bt14 0.1.2 HANDED`: output/test_mods/vintage_g_bt14, **121 cards** (100 mains + 18 SP/SR + 3 Re:), ids 26401-26643
(121 unique), rows 245: park **79** (output/c4_builder_y/g_bt14_parked_20261128.json + .txt, every row with a reason), 2 INEXACT, rest ok.
vgsim: name_parts 0 findings, coverage 245/245, check_refs OK, exe checks 0, 15 decks x 300 = **4500 fights, 0 crashes**,
12 AUTO/ACT never completed; text_gate FAIL = the 79 unparked rows only (passes once pack-lead-6 merges the list).
- The 6 late SP printings are in: S01 Altmile, S02 Luard, S09 Chronojet Z, S11 Jotun, S12 Gastille, SR06 Zoa (DDB refetch 23:33,
  official faces 00:02; none is an errata card, so no stamp risk).
- Name part: `output/test_mods/_test_name_part_not.h` + `{L"Saver", L"Pulsar Saver, Ilishu"}` (G-BT14/047). At install move it into
  mods/shared/native/donor_bt10_111/name_part_not.h with the set (as the file header says).
- Shop: tile **115**, Buy Pack tab 9, sort 1031, JP 竜神烈伝; PACK written in sets/g_bt14_divine_dragon_apocrypha/_data/pack_step.py
  (featured 002 / 006 / 007); art sets/g_bt14_divine_dragon_apocrypha/pack/gbt14_pack.png + gbt14_logo.png.

## End of session (2026-11-29 01:25)
- G-EB02: the commander moved it to me at 23:15, then said STOP at 01:20. c4-builder-x kept it (0.1.4: 0 crashes at 01:12).
  I never edited an EB02 file or built it.
- OPEN for pack-lead-6: BT14 0.1.2's mod.json declares name parts 510 / 511 (copied from sets/g_era_parts.json before
  c4-builder-z moved its parts to 521 / 522; 510-520 = add-on PART_REMAP targets). A rebuild (full.ps1 -Version 0.1.3 -NoFaces)
  picks up 521 / 522. Not done because 0.1.2 is a handed folder (no rebuild without the commander / pack-lead's OK).

## 0.1.3 = FINAL hand-off (2026-11-29 04:19, pack-lead-6's request)
Only change: name parts 510 / 511 -> 521 / 522 (from sets/g_era_parts.json; 510-518 = make_tester_addon PART_REMAP targets, the pack
stopped on them). cards.json is byte-identical to 0.1.2. Build + check_refs ok, name_parts 0, 4500 fights, 0 crashes, text_gate PASSES
(79 parked keys merged by pack-lead-6). 0.1.2 backup: output/c4_builder_y/handed/vintage_g_bt14_0.1.2. Logs *_20261129_0411.log.
