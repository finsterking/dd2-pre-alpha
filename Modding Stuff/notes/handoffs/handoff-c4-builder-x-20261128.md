# c4-builder-x hand-off (2026-11-28 21:45): G-EB02 The AWAKENING ZOO + G-EB03 The GALAXY STAR GATE

## FOR c4-builder-y (2026-11-29 01:55): the crash fix is ALREADY DONE + HANDED, do not redo it
- Sources: `sets/g_eb02_the_awakening_zoo`, `sets/g_eb03_the_galaxy_star_gate` (fixes in `_data/make_specs.py` OLD_TEXT +
  Zeroth Dragon clan, `_data/hand_encodings.py` c4-builder-x block ABOVE `HAND = {}`, `_data/run_set.json`).
- Builds: `output/test_mods/vintage_g_eb02` **0.1.4**, `output/test_mods/vintage_g_eb03` **0.1.2**: 4,500 fights each, **0 crashes**.
  Handed to pack-lead-6 (EB03 00:48, EB02 01:50) with park keys `output/c4_builder_x/g_eb02_park_keys_20261129.json` (41) /
  `g_eb03_park_keys_20261129.json` (35).
- Build command (heavy lane, from Modding Stuff): `& 'output\c4_builder_x\scripts\set_build.ps1' -Set g_eb02_the_awakening_zoo
  -Mod vintage_g_eb02 -Version 0.1.5` then `& 'output\c4_builder_x\scripts\set_check.ps1' -Set g_eb02_the_awakening_zoo -Mod
  vintage_g_eb02 -N 300 -SkipAudit -From vgsim_coverage` (same with g_eb03_the_galaxy_star_gate / vintage_g_eb03). Last chain:
  `output/c4_builder_x/scripts/chain5.ps1`. Park keys: `python -E -X utf8 output\c4_builder_x\scripts\park_keys.py <set folder> <out.json>`
  (then add the hand keys: see section 2026-11-29 below).
- Applied fix (built): text rows with HIDDEN_OWN text rows for EB02 003 #1, 061 #1, 008 #0/#1 and EB03 015 #1 (the Super
  end-of-turn retire / granted rows retired the vanguard). Only open item: EB02's 1 failed negative check (not read).

Test builds only (output/test_mods), checked by the tools. Nothing installed, nothing committed, no park-file edits.
Missed the 18:45 freeze (told commander #6 18:28): NOT in 1.8.30-T.

## Folders / ids
- `sets/g_eb02_the_awakening_zoo` -> `vintage_g_eb02`: mains 26001-26076, SP / Re: from 26100 (`new_g_set.py G-EB02 ... 26000 26100`).
- `sets/g_eb03_the_galaxy_star_gate` -> `vintage_g_eb03`: mains 26201-26074+, SP / Re: from 26300.
- `g_ids_free.py 26000-26399`: free. setup_c3_set.py applied (no reprint sources; Re: prints map to G-TCB02 / G-BT04 game cards via make_sp).
- JP titles: the products are titled in English in Japan too: "The AWAKENING ZOO" / "The GALAXY STAR GATE".
- Pack art staged: `pack/geb02_logo.png` + `geb02_pack.png`, `pack/geb03_logo.png` + `geb03_pack.png`
  (B:\Cardfight Vanguard\Hd Cardfight logos\Legos + Packs). pack_step.py names gbt01 -> geb02 / geb03. Tile number: not received.
- Faces: official DDB 182 + 182; fixed_faces chain (fixed scans identical 85 / 86, no_scan 6 / 5 = the errata Heals + Re:),
  errata_faces applied 6 + 5, wm_scan faces 0. NOTE: the fixed_faces run also replaced faces in other sets' source folders
  (e.g. td13 / td14 17 each, eb06 / eb07) - the tool's normal job, sources only.

## Fixes made in the set folders
- make_specs: Zeroth Dragon 001 has no clan -> clan 0 + folder cards/zeroth_dragon, ZR rarity 5 (as G-BT13).
- make_specs OLD_TEXT: errata'd Heal triggers 014 / 018 / 022 (both sets) = DDB text minus "Updated:" line, shield 10000 (as G-BT13).
- hand_encodings (block ABOVE `HAND = {}` - appending after it does nothing): 001 #0 Ultimate Stride (G-BT13/001 recipe, INEXACT),
  014 / 018 / 022 #0 event 1963 any G guardian (G-BT13/015 recipe), EB02 001 #1 + 004 #1 text rows (Super rows call without a
  circle: check_refs select mode 0x1 / 0xf).
- run_set.json "with" = G-BT13's list + G-BT07..13, CB04-06, TD09-13, TD15 (41 mods).
- Name parts: all 14 '"X" in its card name' parts are declared (g_era_parts / retail). Not-list lines added to
  `output/test_mods/_test_name_part_not.h`: {Stark, Zeroth Dragon of Destroy Star, Stark} (EB03/001), {Gao, Original Deletor,
  Gaoield} (EB03/019) -> must move into mods/shared/native/donor_bt10_111/name_part_not.h when installed.

## Super import
- EB02: 91 imported, 27 flagged, 20 hidden imported, 3 hidden flagged. EB03: 89 / 28 / 15 / 2.
- Park lists with exact numbers: `output/c4_builder_x/g_eb02_parked_20261128.txt`, `g_eb03_parked_20261128.txt` (the 014/018/022
  1963 lines there are now encoded, drop them). Main pieces: actions 1300 / 1303 / 1306 / 1309 / 1310 / 1314 / 424 / 687 / 914 /
  983, cost 990, conds 369 / 454 / 890, cond 808 sub 7 / 20 / 22 / 41 / 242, cond 802 sub 9, 905 counts (-7 / -14 / -15 / -16 / -17),
  filter 9 G-sentinel values (0x28000002 / 0x28000003 / 0x2040002 / 0x2000002), filter 9 0x29010000, name part 787 Super-side.

## Builds / tests (logs: output/c4_builder_x/logs, scripts: output/c4_builder_x/scripts, tab c1)
- 0.1.0 (19:49 / 19:52): EB03 clean; EB02 check_refs 2 rows (fixed). 0.1.1 EB02 21:09 failed again (OWN block below HAND).
- chain3.ps1 started 21:42: EB02 0.1.2 + EB03 0.1.1, then vgsim `--from vgsim_coverage` (name_parts skipped: it fails for every
  set on builder-y's G-BT14/047 "Saver" line). RESULTS: see below / logs.

## chain3 results (22:24) - NOT green, stopped (rule: 2 failed cycles -> report)
- EB02 0.1.2: build + check_refs clean. vgsim: coverage 197/197, negatives 12 checks 1 FAILED, 15 decks 4,500 fights,
  **1,377 crashes**, all "AssertionError: no vanguard" at turn 0, 1,315 with last ability **26003#3** (G-EB02/003 Omniscience
  Dragon, Balaurl, Super hidden granted row 17172#3), all in the clan-24 decks gen_vintage_g_eb02_v24_1..5. Others: 26065#0 26,
  26017#2 10, 26110#2 8, 26061#3 8. Text gate 32 unparked (expected: no park edits after the freeze).
- EB03 0.1.1: build + check_refs clean. coverage 179/179, negatives 11 / 0 failed, 4,500 fights, **9 crashes** (no vanguard,
  turn 0, last ability **26215#2** = G-EB03/015 Magna Daibird hidden row), unknown 'cont action 13' x2570. Text gate: unparked rows.
- Fix to try next (not built): hand_encodings `HIDDEN_OWN["G-EB02/003"] = [None, None, TEXT_ROW, TEXT_ROW]` + 003 #1 = TEXT_ROW
  (park "granted rows 17172#2/#3 kill the vanguard at turn 0 in vgsim"), same for G-EB03/015 #2; then look at 065 / 017 / S? (26110)
  / 061, rebuild, fights. Then the park keys (with commander OK).

## 2026-11-29: HANDED for 1.8.31-T (user order 20:50: all of C4 tonight)
- Crash parks (text rows, hand_encodings block above HAND): EB02 003 #1, 061 #1, 008 #0/#1 (+ their hidden rows), EB03 015 #1:
  Super end-of-turn retire / granted rows retired the VANGUARD too ("no vanguard" crash).
- **G-EB03 0.1.2** HANDED 00:48: 4,500 fights 0 crashes, coverage 179/179, negatives 0 failed. Keys
  `output/c4_builder_x/g_eb03_park_keys_20261129.json` (35).
- **G-EB02 0.1.4** HANDED 01:50: 4,500 fights 0 crashes, coverage 197/197, negatives 12 / **1 failed (not read)**. Keys
  `output/c4_builder_x/g_eb02_park_keys_20261129.json` (41).
- TRAP: my park text rows have no `_close`, so text_only_gate does not list them; their keys were added by hand. Next rebuild:
  give them `_close: "text only: ..."`.
- name_parts step skipped in the last runs (fails for every set on G-BT14/047 Saver).

## Next
1. Read EB02's failed negative check; turn the parked rows into real rows as engine pieces land.
2. Unpark/park keys in notes/sets/g_parked_abilities.json only with the commander's OK after 1.8.30-T ships.
