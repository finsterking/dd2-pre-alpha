# Donor DZ-BT13.5.1 adoption: analysis (2026-12-09, not built, not installed)

Status: analysis only. No build, no install, no mod file edited by this pass. Two files were not
written: the scratchpad diff lists (read-only agents). Stray H:\_none (3,261 B, a subagent's shell
redirect, 9:53) is still there; removal was blocked by the environment. Delete it by hand.

## Versions and bases
- Old base: `I:\Dear Days 2 Author Package\Tester Pack\_build_base_DZ-BT13.3.5` (package.json DZ-BT13.3.5).
- New: `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.5.0` (package.json and whatsnew say DZ-BT13.5.1;
  folder name is wrong). The `...update-from-DZ-BT13.3.0` folder is a delta, not a base.
- `...VGDD2-Fan-Mod-DZ-BT13.3.5` folder's package.json was changed on 12/8 to read 13.4.0. Do not use it as a base.
- 13.4.0 has no folder of its own; its changes are inside the 13.5.x tree (AI Lua all dated 12/8).
- Engine: ENGINE_VERSION 10.6.326 -> 10.6.343. Next add-on vt: vt142 (vt130-vt141 used).

## Data (13,830 -> 14,736 files; 0 removed)
- Cards: +903 (293 card JSON, 610 webp art under cards\art\DZ-TBP01_*); 18 changed.
- New set DZ-TBP01 (BanG Dream! Girls Band Party!): 293 codes. Ids 28401-28490 (001-090), 28501-28564 (091a-098h),
  28601-28666 (GPR01-66), 28701-28740 (GPR+01-40), 28751-28782 (H01a-H04h), 28791 (PGS01). Sort 160.
- Changed cards (stats/text unchanged; ability data and notes only): Suendi 11503 (+ 3 printings), Pinot Noir 12723 +
  BT17/S13, Haarbau Revenger 9527, Fianna 9501 + EB11/S01 (ACT rebuilt, v10.6.339), Robin Knight 12750,
  Dark Zodiac 12708 + BT17/S11, D-PR/1304 13919, D-PR/1322 13937, DZ-BT09/EX23 9073, DZ-BT07/EX24 19624,
  DZ-BT08/EX33 19733, DZ-BT08/EX41 19741. BT17/042 Blackboi: byte-identical, no change.
- Michelle sticker: DZ-TBP01/042 (card 28442, print 28642) is new in this set, so the old-vs-new diff cannot show
  the hand-ACT fix itself.
- New name parts 540-565; relations.json new tags 11487-11535; choice label ids in 2370-2471 and 3941-3998 not yet
  checked against the game's label table.
- 13.4.0 data: no change found. Text mode, diversity-bonus box and last-season table are in dinput8.dll.

## Source (engine)
- Counts: old 260 files, new 246; the drop is 24 `__pycache__` files. No .c/.h/.py removed or renamed.
- Changed engine files: vgdd2_engine.c (+18.7 KB, 7 new hook sites), season.c (+12.5 KB, 12 hook sites incl.
  0x14018bb8f), fastfwd.c (21 sites), ranked.c (2), replay.c (+580 B, result update), delete.c, optrows.c, markers.c,
  bang_e1, dzbt11_e2, faceview, fightdrag, monstrike_ab, musicrc. Added: codesearch.c, eb11.c, packtext.c,
  tbp_e1-e4.c, unmodded.c; .py: deckhabits.py, unmodded.py.
- Collision verdicts: take his whole file for all except replay.c (merge) and vgdd2_engine.c (anchor-patch, check
  anchors). Two hooks need a live test or disassembly: result-screen hook (replay.c 0x14018bb60 vs his 0x14018bb8f),
  and tbp_e4 addresses 0x1400ac6fe/0x1400ac704 near our gunits.c literal 0x1400ac715.
- HIS_REVIEWED pins in make_addon_engine.py already point at 13.5 files (replay.c 99ac746546f0, delete.c 4415ce537ca5).
  merged_his/replay.c was modified 12/9 07:50 this morning. Not me: check which session did it before touching it.
- Generated headers missing from both trees: bigrooms_sites.h, searchfold_table.h, landscape_table.h,
  season_titles.h, season_decks.h, ftmusic_table.h. Build pulls some from commit 4d314e82; confirm.

## Clashes that must be fixed before any build
1. **Shop row 84 (silent).** make_addon_engine.py:109 builds our shop rows as `84 + i`. The author sells DZ-TBP01 at
   row 84 (packs.json _about says so). THEIR_LAST_SOLD (row 83) still matches, so the build will not stop: row 84 shows
   twice. Fix: our rows start at 85; anchor on the DZ-TBP01 line; recount THEIR_SHOP_MAX (30).
2. **Card ids (our Hanamaru test sets).** G-THD01/02 use card ids 28401-28423 and 28431-28454
   ([[hanamaru-sets]]). DZ-TBP01 001-090 uses 28401-28490. If G-THD ships in this pack, ours moves (author first).
   Other ranges checked: DZ-TBP01 0 collisions with the author's own index; with ours not yet checked (grep timed out).
3. **Shop/cpus.** Our make_updated_fighters.py builds COMBOS.mates from learned.json without deckhabits, so the author's
   new column-pair mate bonus is empty in our CPUs (no crash). Use the author's cpus.py path or pass habits through.

## AI (Lua)
- 7 of 32 files changed (brain, brain_main, guard, mainphase + 3 tests). Our sim host lacks kind-161 answers:
  IsAdditional / GetAdditionalMaxValue / GetAdditionalMinValue answer only kind 22, so the new "different grades"
  guard branch never runs in vgsim. The engine enforces it (interp.py:4199, engine.py:4019). Fan.DeckMarks is missing
  (feature off). Older gaps (10 names) exist in 13.3.5 too. Fix in vgsim host, not in his cards.

## Installer and saves (13.4.0 unmodded mode)
- play-unmodded.bat runs `install.exe unmodded --launch`; play-modded.bat runs `install.exe modded --launch`.
- Unmodded writes `<game>\vgdd2_unmodded.txt`; the engine then loads `fanmod\backup\data.lpkg.orig` and saves to
  `Saved Games\VGDD2\UNMODDED`. unmodded is refused unless dinput8.dll contains the UTF-16 marker
  "vgdd2_unmodded.txt". Our 1.8.51-T add-on dll does not have it; the author's game dll does.
- I: game folder checked 12/9: flag absent (play install is in modded mode).
- **Rollback risk.** `install_i_1_8_51_T_on_13_3_5.ps1` hard-codes `$old = _build_base_DZ-BT13.3.5` and
  `robocopy $old $N /MIR` into the install folder. Reusing it would roll I: back to 13.3.5. It stops at line 63 today
  only because the add-on dll does not match. Write a new 13.5.x script; do not copy this one.
- Install must: (a) check the marker in dinput8.dll, (b) remove or warn about a leftover flag, (c) check
  `--save-dir` does not move the UNMODDED folder (unverified), (d) rerun the install-mode check against 13.5.0.
- The report named a play install folder "Install - DZ-BT13.5.0 + Tester Pack 1.8.52-T". Not verified (no Install*
  folder found at the top of the author package).

## Open (not done)
- Pinot Noir / Haarbau / Legion-fixed rows: confirm the add-on copies do not overwrite his fixes (REPLACE on "heart").
- Michelle sticker hand-ACT: runtime only (vgsim / in game).
- Choice label ids vs the game label table.
- Build 1.8.52-T (Tristen) and testers 1.8.52 with the fixes above; gates; then install (in place only; FRESH asks).
