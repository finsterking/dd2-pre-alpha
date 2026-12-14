# Hand-off: c4-builder-z, G-CB07 Divas' Festa (2026-11-28, 22:50 EST)

**vintage_g_cb07 0.1.1 BUILT for vgsim only, NOT in 1.8.30-T; for 1.8.31-T (user order 20:50)** (missed the 18:45 freeze: the light lane queue held the prep
~24 min and the heavy lane held the first build ~18:50-20:29). Next pack. Nothing installed, game never launched; checked by the tools.

## Hand-off line (brief format)
`G-CB07 0.1.1 HANDED (1.8.31-T)`: mod `output/test_mods/vintage_g_cb07`, set folder `sets/g_cb07_divas_festa`, 67 cards
(50 mains + 4 W + 12 SP + Re:01), rows: 151 covered (150 / 151 by vgsim coverage), 100 live (Super rows + hand fixes), 1 INEXACT live
(013 #1, see below), **50 parked** (text only, with SP copies), vgsim **11 decks, 3300 fights, 0 crashes**, negatives 3 / 0 failed,
park list `output/c4_builder_z/g_cb07_parked_20261128.txt` (+ `.json` = ready entries for notes/sets/g_parked_abilities.json,
NOT merged: no park edits after the freeze), JP title **歌姫の祝祭** (from memory: verify against ja.wikipedia as
g_c3_jp_titles_20261128.md), tile **116** (tab 10, sort 1133, pack-lead-6), art `sets/g_cb07_divas_festa/pack/gcb07_logo.png` + `gcb07_pack.png` (copied unchanged from B:\Cardfight Vanguard\Hd Cardfight logos\Legos\gcb07_logo.png and \Packs\gcb07.png); pack_step.py names fixed,
name parts added **521 Luxury Wave = ラグジュアリーウェーブ, 522 "Duo Memorial Days, Sheryl" = Duo 忘れえぬ日々 シェリル** (0.1.0 had 510 / 511 = the add-on's PART_REMAP targets 430-431 -> 510-511: moved 2026-11-29; g_new_parts.py now skips 510-520)
(g_era_parts.json + output/test_mods/_test_name_part_mod_jp.h; move to the shared header at install).

## Ids (checked free 2026-11-28 vs retail, author 13.1.0 / 13.1.1, all mods + test mods: g_ids_free.py)
- mains G-CB07/NNN = 26700 + N (26701-26750); W prints 017W / 022W / 027W / 045W = 26751-26754 (make_specs W_IDS)
- SP S01-S12 = 26761-26772; Re:01 = 26781 (make_sp: ID_BASE 26760, SR_OFFSET 20). Block 26782-26799 free.

## How it was built (recipe = C3 clan boosters)
1. `new_g_set.py G-CB07 g_cb07_divas_festa vintage_g_cb07 26700 26760` + `output/c3_builder_a/scripts/setup_c3_set.py` with
   reprint source 001 = G-BT13/002 (Megiddo, ours).
2. make_specs fixes: clanless Megiddo (clan 0 + folder "Zeroth Dragon", as G-BT13), rarity ZR, errata **020 Milena = printed
   text** (DDB text without "Updated: Shield, Trigger", shield 10000; face from the errata folder, read 2026-11-28).
3. Faces: 67 EN from `B:\Cardfight Vanguard\Cardfight Sets FIxed\G-CB07` (020 from Updated Removed Erratas) via
   `output/c4_builder_z/scripts/c4z_faces.py`; JP from fetch_images.py (134 images, 0 errors). vgsim_visual 0 findings.
4. import_super: 51 imported / 42 flagged, 13 hidden imported / 3 hidden flagged. hand_encodings.py adds: C3 builder A's
   `_part_alias_rows` (their parts 785 -> 521, 779 -> 522: 012 #1, 022B/W #0 live) and select mode 1 -> 2 on the three
   Super calls check_refs refused (014 #1, 016 #1, 035 #0). fix_texts: 013 "[Critical]" -> {i:12}.
5. Build + vgsim: `output/c4_builder_z/scripts/c4z_set.ps1 g_cb07_divas_festa vintage_g_cb07 0.1.0` (heavy lane).
   Logs: output/c4_builder_z/*.log; 0.1.1 build 01:39-01:42, vgsim 01:42-01:47 (2026-11-29, output/vgsim/g_cb07_divas_festa_vgsim/runs/).

## Open / for the next round
- **text_gate FAILS until the 50 parks are merged** (exactly the 50 rows of the park list). The pack lead merges the .json
  entries when CB07 goes into a pack.
- **name_parts step fails on G-BT14/047** (c4-builder-y's card: JP name lacks セイバー of part 505 "Saver"); told c4-builder-y.
  Not a CB07 finding; my vgsim run started after it (--from vgsim_coverage).
- 013 #1 (Glister Emeral) INEXACT: the Super row has no LB4 gate (vgsim row check: works with less damage).
- coverage 150 / 151: Re:01 #2 (keyword 147 marker row, from G-CB01/010) not counted.
- Never completed 10: 003 #2 / S02 #2 (condition), 008 #1 / S07 #1 / 025 #1 (trigger filter, Riviere names), 020 #0 (fires only
  when discarded for a G guardian), 021 #1, 026 #0 (cost unpayable 404 / 404: check), 044 #0, 046 #0. Mostly deck content.
- Engine numbers the parks wait for (counts): event 499 sub-events (010, 012, 031, 035, 041, 043, 045), cond 808 (002, 008,
  013, 017, 044, 045, 046), actions 1065 / 1029 / 1047 / 1049 / 1053-1056 / 1033 / 1036 / 1039 / 1024 / 1025 / 819 / 936 / 905,
  cond 369 / 1041, event 269, Riviere name parts 782-784 (Super / Top / Mermaid Idol, Riviere). Full list in the park file.
- Did not take any G-EB03 cards from c4-builder-x (time ran out).

## Close-out (2026-11-29 ~01:55)
- name_parts check: **0 findings** after c4-builder-y's not-line for G-BT14/047 (check_name_parts.py rerun by me).
- G-EB03: the commander said STOP at 01:20 (x handed EB03 0.1.2 at 00:48). I built nothing for EB03 and touched none of its files.
- CB07 title, art paths and parts 521/522 confirmed to pack-lead-6 in the 0.1.1 hand-off message. c4-builder-z stopped.

## 0.1.2 (2026-11-29 03:44-03:56, pack-lead-6's scan gate)
- 11 Super rows in super_rows.json held the pre-DZ-BT13 Harmony numbers (keyword 46 x2 / 47 x5, filter 8 value 47 x5): fixed with
  `renumber_author_1303.py` (only change repo-wide; backup output/backups/renumber_author_1303_20261129_034403) -> 146 / 147.
  The g_bt01 template importer does not do this map itself: a future set importing Harmony rows needs the same rerun.
- Build 03:50-03:51, vgsim 03:51-03:56: check_refs OK, 0 visual, name_parts 0, 11 decks 3300 fights 0 crashes, text_gate 0 unparked
  (50 parked, merged by pack-lead-6). Coverage 144 / 151: the 7 'keyword 147' rows = Harmony marker rows without steps (as G-CB05).
- scan_old_numbers_1_8_31.py tristen --wide (C3_READY=vintage_g_cb07): vintage_g_cb07 0 rows. The scan still lists
  vintage_g_bt01 (3 rows) / vintage_g_eb01 (1 row) with action 948 (inside his wide block 920-979): not CB07, not touched.
