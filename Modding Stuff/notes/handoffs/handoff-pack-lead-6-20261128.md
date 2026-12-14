# handoff: pack-lead-6 (2026-11-28) — 1.8.30-T pack + install on I:

Commander #6 = local_72e4aa49-ef94-428c-91a6-d8cb984153a6. Base DZ-BT13.1.0 (user: 13.1.1 waits for the next pack).

## Done (pushed to main via bench_pack6, 3-way)
- `tools/addon/make_addon_engine.py`: vt84 (Tristen) / vt85 (testers, not built); TESTER 1.8.30-T / 1.8.30.
  - SHOP_ROWS: G-RC01 tile out (user bug 4); C3 now 103 G-CHB01 … 112 G-BT13; C4 113 G-EB02 (tab 10), 114 G-EB03 (10), 115 G-BT14 (9), 116 G-CB07 (10).
  - User bug 3: his `{72, "FC02", 200, 9}` moved to tab 10. His sort 1112 put it after every 10NN booster on the BT tab.
    On tab 10 it falls between EB12 1111 and G-EB01 1113, which is release order; our G-FC01..04 are on that tab too.
- `tools/addon/make_tester_addon.py`:
  - C4 entries: SETS, C3_MODS, C3_PACK_MOD, G_PACKS with sorts 1131 / 1132 / 1031 / 1133 and stems geb02 / geb03 / gbt14 / gcb07.
    JP titles are None, so the pack STOPS until a builder fills them. G-CB07 folder name assumed `g_cb07_divas_festa`.
  - Tiles numbered by position after the C3_READY filter. His modtool uses idx = len(rows), and addon_install checks it against addon.json "tiles".
  - VINTAGE-PR06 + G-RC01/001, /013, /S01 (Tristen, RC01 ready). The other 48 RC01 cards are reprints: 41 of our / his specs + 7 game cards.
  - `VGDD2_ADDON_OUT` = side output folder for dry runs.
- `tools/mod_pipeline/text_only_gate.py`: `VGDD2_PARKED_FILE` overrides the park file. The pack step freezes `Tristen's Install\g_parked_abilities_1.8.30-T.json`, and pack_install sets the env var.
- Scripts `output/addon/*_1_8_30*`:
  - build: the pack step freezes the park file.
  - run_1_8_30_T: C3_READY = the 1.8.29 list + vintage_g_bt13.
  - pack_install: recycles the 1.8.27-T pair.
  - install_i_1_8_30_T_on_13_1_0: reuses the "DZ-BT12.3.2 + 1.8.25-T" install folder; 1.8.29-T's folder is kept.
  - cab_1_8_30.py and scan_old_numbers_1_8_30.py.
- Engine vt84 built 19:02, self test 0 failed, sha1 6DB0D20ED80399698D013FB9C8C192DE9C7DEC2E (output/addon/engine_vt84).

## Final run (started 19:36:26, no C4)
- Tab "pack6 engine vt84" (c1): run_1_8_30_T.ps1 -> scan gate (0 old numbers) -> pack -> check_addon_build -> preinstall -> install -> status.
- Logs: `Tester Pack\logs\build_1_8_30-T.log`, `check_addon_build_1_8_30_T.log`, `preinstall_check_1_8_30_T.log`, `install_1_8_30_T.log`, `status_1_8_30_T.log`, `rotate_shop_bought_dry_1_8_30_T.log`.

## Run log (times from logs / lane locks)
- Pack 19:36:26 -> 20:36:11 (60 min): 3918 add-on cards; zip 846,118,921 B + RP 116,738,340 B; engine vt84 match; exe 36acdc0a.
  The badges line is correct (65-68, icons-6). Tiles 76-112. PR06 has the 3 RC01 cards. 1.8.27-T recycled: 6 zips.
- 20:36:29 the install script STOPPED before any check: the frozen park file was missing. Cause: a "\n" in build_1_8_30.ps1's Copy-Item path became a line break. FIXED.
  The copy was made by hand at 21:23 (live file unchanged since 14:46; sha1 1f7226ca).
- 21:28 restarted `install_i_1_8_30_T_on_13_1_0.ps1 -NoBackup` with VGDD2_PARKED_FILE set (tab c1). Waited on heavy.lock (c4-builder-y) until ~21:30. Save converts: "already converted". 18701 read-back 0.
  The old 12.3.2 install folder was renamed to "Install - DZ-BT13.1.0 + Tester Pack 1.8.30-T". check_addon_build started ~21:48.
- If the chat ends here: watch tab c1 for "GAME READY" / "DONE install_i_1_8_30_T". Read back status_1_8_30_T.log (cards 7900-ish / total, fighters 64/64), the dinput8 MATCH line, "real Saved Games differences 0", and the rotate dry-run (expect 0 moves).
  Then G-FC04/018 = E06E+chr(68) after the 1/Turn icon, G-FC04/029 starts E06E+chr(65) (icons-6). Send the RESULT to the commander.

## 1.8.30-T RESULT (sent): INSTALLED, GAME READY 00:08:11
- check 22:35:07-23:08:33 (33 min) 7896/7896, 14779 rows; preinstall 0 problems (its log is named preinstall_check_1_8_29_T.log, a sed slip); install ~23:09-00:08.
- vt84 MATCH; real save diff 0; rotate dry-run 0 changes. G-FC04/029 {i:65}, /018 {i:68}.

## 1.8.31-T (user: all of G tonight; commander does the shutdown)
- vt86 built 01:00:40, self test 0, sha1 BE2FE273 (title 1.8.31-T). make_addon_engine pushed (vt86 / 1.8.31).
- C4 JP titles filled in main G_PACKS from DingDongDB JP setName. icons-6 shop decks are in main make_tester_addon (G_DECKS_AFTER_MT01, gated on TESTER_VERSION != 1.8.30-T).
- Scripts *_1_8_31*: install reuses the "Install - DZ-BT13.1.0 + Tester Pack 1.8.29-T" folder; pack_install recycles the 1.8.29-T pair.
- Park merge: `output/addon/merge_c4_parks_1_8_31.py LIST...` (new keys only, backup). Dry run: BT14 79 + CB07 50 -> 313. WAITING for the commander's OK.
- Handed: BT14 0.1.2, CB07 0.1.0. EB02 / EB03 not green (x 22:24: 1,377 / 9 crashes). Asked the commander for a cut-off (my pick 02:15).
- To pack: merge parks -> remove unhanded C4 mods from run_1_8_31_T.ps1 C3_READY -> run it in tab c1.

## Not done / open
- No separate dry-run (time ran out). The adopt-13-b measure run (logs\measure_cab_1_8_29_T.log) stopped after 24 s: no timing data, so no content cache.
- C4: none handed by 19:10. Next pack: put the C4 mods into run_*_T C3_READY and fill the G_PACKS JP titles. The engine already has the rows.
- icons-6 (user bugs 1 + 2, Ultimate Stride badge): nothing received.
- Shop decks: our 13 deck rows are the same in 1.8.27-T and 1.8.29-T. The C3 trial decks G-TD11..15 / G-LD03 have no shop deck at all; likely the user's "missing shop decks" (decks helper).
- Testers' zip: not built (no C3 / C4 for testers).
