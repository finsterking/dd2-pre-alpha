# Hand-off: Kaleb's Customs (2026-12-10, from session c18ae3e7 at status red)

The user (Tristen) is adding his friend Kaleb's custom decks GS-TD01 "The Wings That Guide Home" (Tetsugai + Gold Paladin...) and
GS-TD02 "Fist Of A Man's Truth" (Nova Grappler) as a private DLC on top of Tristen's pack on I: (I:\Dear Days 2 Author). Full plan,
piece table, every decision and Kaleb's answers: `Modding Stuff/notes/sets/kaleb_customs_plan_20261210.md` (read it first).
Memory: kaleb-customs-pack.md.

## State right now (16:50)

- **An I: install is RUNNING** in the old session's terminal tab "kaleb builds" (c4): `output/addon/install_i_1_8_53_T_on_13_5_3.ps1`
  (WITH its mirror backup, done: `I:\DD2 Author backup (before last install)` = I: BEFORE Kaleb = the rollback). It was in the
  add-on card check (`cab_1_8_53.py` -> `check_addon_build.py`, slow) and then runs the author's installer. Ends with
  "GAME READY ..." or "INSTALL FAILED (rc N)". Check: no powershell with `install_i_1_8_53_T_on_13_5_3` running;
  `I:\Dear Days 2 Author Package\Tester Pack\logs\install_1_8_53_T.log`; I:\Dear Days 2 Author\dinput8.dll sha256 must start
  E70FC431 (= output/addon/engine_vt144 = the Kaleb Tristen engine). DD2 Job Status (desktop icon) shows the job + its step.
- That install has Kaleb's two sets + engine pieces but NO shop decks yet.
- Pack built: `I:\Dear Days 2 Author Package\Tester Pack\Tristen's Install\VGDD2-Vintage-Addon-1.8.53-T` (1.8.53-T rebuilt with
  VGDD2_ADDON_KALEB=1; Tristen-only, never handed out). All gates passed (`tools/kaleb/check_kaleb_pack.ps1`).
- engine_vt144 = Kaleb engine (self test 0 failed, 24 kaleb checks); the pre-Kaleb one = `output/addon/engine_vt144_nokaleb_20261210`.
  Drift check: without Kaleb today's sources gave I:'s old dinput8 byte for byte (A0706A5C...).
- Test mods: kaleb_gstd01 0.1.7, kaleb_gstd02 0.1.13 (output/test_mods). vgsim: 42 Kaleb tests OK
  (`vgsim.tests.test_kaleb_points_20261210`, `..._tetsugai_...`, `..._xaccess_...`; run each module group alone, other modules
  overwrite VGSIM_EXTRA_MODS).

## Next steps (the user asked for all of this; "let me know when it's done")

1. Confirm the running install finished (GAME READY) and I:'s dinput8 is the Kaleb engine. If it FAILED: read the log, fix, and
   rerun `install_i_1_8_53_T_on_13_5_3.ps1 -NoBackup` (keep the pre-Kaleb backup).
2. **Shop decks with Kaleb's real ratios** (user 2026-12-10: the print-outs `C:\Users\finst\Downloads\TD01 Print Out.docx` /
   `TD02 Print Out.docx` = how many of each card; image counts matched to Kaleb's scans exactly):
   - TD01 main 50: 001 x2, 002 x2, 003 x2, 004 x1 (starter), 005 x2, 006 x4, 007 x3, 008 x2, 009 x4, 010 x4, 011 x4,
     012 x4, 013 x4, 014 x4, 015 x4, 016 x4. G zone: 017 x2, 018 x2, 019 x2, 020 x2 (G Order: NOT built yet -> leave out
     until piece G, so "+ 6 G units").
   - TD02 main 50: 001 x2, 002 x2, 003 x2, 004 x1 (starter), 005 x2, 006 x4, 007 x2, 008 x4, 009 x3, 010 x4, 011 x4,
     012 x4, 013 x4, 014 x4, 015 x4, 016 x4. G zone: 017 x2, 018 x2, 019 x2, 020 x2 (leave out for now), + 5 Point Counter
     markers (GS-MK/002, not built: no card yet).
   - Rewrite `sets/kaleb_gstd01_wings_that_guide_home/decks/gs_td01_kaleb.txt` and `sets/kaleb_gstd02_fist_of_a_mans_truth/
     decks/gs_td02_kaleb.txt` (format = the Touken G-TTD01 list: header with "50 main + N G units", `first: GS-TD0x/004`,
     "N CODE" lines). Box art already at `sets/kaleb_*/pack/gs-td0x_deck.png` (Kaleb's GSTD01/02.png).
   - make_tester_addon.py already appends both decks (after the Hanamaru block: recipes 206 / 207, clans Gold Paladin /
     Nova Grappler, only when Kaleb's sets are in SETS). g_deck checks "50 main + N G units".
3. Pack again + checks: `tools/kaleb/pack_kaleb_1_8_53_T.ps1` (copies engine_kaleb_tristen over engine_vt144 again: same bytes;
   builds `build_1_8_53.ps1 pack tristen` with the 1.8.53-T env + VGDD2_ADDON_KALEB=1, then the install gates). Run long jobs
   through `tools/run_logged.ps1 LABEL powershell -NoProfile -ExecutionPolicy Bypass -File <script>` so DD2 Job Status shows them.
4. Install: `output/addon/install_i_1_8_53_T_on_13_5_3.ps1 -NoBackup` (game closed; keep the pre-Kaleb backup).
5. Cards in the editor: `tools/addon/unlock_all.py` (= cards-free: every installed card 4+ copies; backs up the save; refuses while
   the game runs).
6. Tell the user it is ready (what works, what is still text-only), then update the plan note + memory kaleb-customs-pack.md.

## Still open later (not asked now)

- Piece G: G Orders (TD01/020, TD02/020): start face down, count toward the 16, are NOT units (no GB).
- Both 018 #1 ("during your vanguard's first battle this turn, +5000 / Triple Drive").
- 3 parked B rows (distinct printed clans count: TD01/001 #0, 017 #1; 017 #2 granted CONT).
- Tetsugai as a deck clan for One Clan (the author's clanfmt.c counts the printed clan only).
- Point Counter marker card GS-MK/002 (5 per TD02 deck in the print-out).
- "Called over a rear-guard": not answered by Kaleb (place 38 allows it now).

## Rules (user's standing ones)

Never launch the game (vgsim only); never touch E:\...\steamapps VGDD2; the author's numbers win any clash; Kaleb never in an author
PR; test mods stay in output/test_mods; builds / installs in visible terminal tabs + lanes (tools/lane.py); keep RAM low;
`C:/Python314/python` (never python3); no Japanese in PowerShell args; commit only when asked; credit Tristen; tell the user when a
run stops (watcher). A later 1.8.53-T rebuild WITHOUT VGDD2_ADDON_KALEB drops Kaleb's sets and engine pieces together.
