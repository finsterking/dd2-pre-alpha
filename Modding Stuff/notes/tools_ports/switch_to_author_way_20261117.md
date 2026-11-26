# Switching to the author's way (checklist, 2026-11-17)

User: "should we just change to the author's way ... make a checklist of everything we need to do ... but I want an organised
way for sets and stuff like we have for the mod loader".

Goal: one card source and one install format (the author's package + installer), so a set or fix is built once, shared once,
and testers play the same thing in the author's lobbies. Keep what makes our way good: sets switchable on/off, fast one-card
fixes, vgsim.

What the author's side is today (repo clone, 2026-11-15 = DZ-BT12.1.1; their latest package on B: is DZ-BT12.1.4):
- cards/<set>/ = one folder per set (specs + _data/registry.json for ids / labels / name parts), art in Git LFS.
- package/make_package.py builds the zip; package/fanmod_install.py = install.exe: install / status / uninstall / fps / cards /
  check. ALL OR NOTHING: no set choice. Every install rebuilds from the original game files (backups in <game>\fanmod\backup).
- modtool.py patches the game folder in place (data.lpkg, exe lobby tag); engine/ = their dinput8.dll source.
- Japanese card names in the install (our loader uses English names: the source of the two-installs name-part bugs).

---

## APPROVED PLAN (user, 2026-11-17) - this replaces "switch every set on/off" in Phase 1
The user does NOT load the game for this: Claude does all the work and all checks, without launching the game
(installs into a copy folder, vgsim, fingerprint / row checks, --save-dir sandbox save).

1. **Base = the author's package, always complete, one to one.** Second game folder `I:\Dear Days 2 Author` (copy of the
   untouched retail files from `I:\Dear Days 2 Modded`: app/ is retail, dates <= 2026-06). Same fingerprint as everyone.
2. **Tester pack = only what his package lacks** (today's add-on, missing-only rule). Installed on top. Testers test a set
   here BEFORE the GitHub PR; after he merges it, it leaves the pack. Rebuilt for each new author version.
3. **Private switches, just for us**: a small window with ticks: RP fighters (Matt / Tristen / Hao / Harvey) and each
   tester-pack set on/off. Online only matches people with the same ticks; all off = matches everyone (fighters are in his
   fingerprint).
4. **vgsim + test mods stay**: vgsim learns his card format + number map; test mods stay vgsim-only (output/test_mods).
   Fix loop = vgsim -> one-card build (dev folder) -> check.
5. **Order**: back up save -> make the folder -> install his newest package -> tester pack on that folder -> switches
   window -> vgsim on his format -> PRs (engine first, then sets in release order) -> retire the loader (sources kept).
Stops: the loader + presets, building in two formats. Stays: vgsim, test mods, tools, tester pack, RP fighters as an extra.
Test installs use `--save-dir` with a COPY of the save (the installer writes free copies + refresh rate into slot 0).

### Done 2026-11-17 (steps 1-2 of the order, no game launched)
- Save + deck library backup: `Modding Stuff/output/save_backups/20261117_before_author_way` (whole Saved Games\VGDD2).
- Test folder `I:\Dear Days 2 Author` = copy of the retail exe + dlls + app/ (exe byte-identical to the loader folder's).
- Package `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.1.4` = copy of B:'s folder with HIS package.json back
  (B:'s package.json has our add-on merged in: kept there as package.with-addon.json; package.author.json = his).
- Installed with the sandbox profile (`I:\Dear Days 2 Author\_sandbox_profile` = copy of Saved Games\VGDD2):
  ```
  $env:USERPROFILE='I:\Dear Days 2 Author\_sandbox_profile'
  python -X utf8 tools/capped.py --mb 8192 -- "<package>\install.exe" install --game "I:\Dear Days 2 Author" `
    --save-dir "I:\Dear Days 2 Author\_sandbox_profile\Saved Games\VGDD2\SAVELOAD" --no-pause
  ```
  18 min. 2525/2525 cards, 60/60 fighters, all 7795 package files current, engine installed, lobby tag dd2fan.65,
  **fingerprint FF65-E424**. Real save folder checked byte-identical to the backup afterwards. app/ grew 33 -> 55 GB.
- 2026-11-18: the user moved the test folder to DZ-BT12.1.5 themselves (update unzipped into
  `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.1.5`, install.exe run on the REAL save). FF65-E424 is 1.4 only.
- 2026-11-18 workshop clean-up (I:\Dear Days 2 Modded = the workshop; the game runs from I:\Dear Days 2 Author):
  git safe point 5770ba2b (text sources < 2 MB + old tracked deletions; first commit since 2026-09-16). Moved, NOT
  deleted, into `I:\_to_delete` (44 GB): 21 old donor copies (kept the 7 that live tools read: dzbt11_1_2, dzbt11_2_3,
  dzbt12_1_3, dzbt12_1_4, _upd_dzbt12_1_4, dzlbt02_0_0, dzlbt02_3_1), the loader's 66 stale presets (stale_presets.json
  now []), engines older than 10.6.196, output/_archive, loose AI logs. Two old handoffs -> notes/handoffs.
  Left for later: output/cache 532 MB, output/review 824 MB; app/ + modloader/ go when the loader retires.
- Next: step 3 = tester pack (missing-only add-on) built against **DZ-BT12.1.5**. Remove the old add-on leftovers
  (ADDON-README, install-addon.exe ...) from the 1.5 package folder first, or ignore them: never run them.

### Done 2026-11-18: step 3 = tester add-on 1.8.12 for DZ-BT12.1.5 (no game launched)
- **Leftovers**: the 1.5 folder is left as it is. `I:\Dear Days 2 Author Package\Tester Pack\Install - DZ-BT12.1.5 with Tester Pack`
  (was output/addon/author_1_5_clean) = a CLEAN COPY made from HIS manifest only
  (data/package.json `files` + package.json + install.exe + the unpacked blobs; scratchpad clean_copy.py logic): none of our
  old data/addon (9.6 GB incl. the old Fighter Pack 1.1.4), package.author/with-addon.json (1.4), addon_*.py, .pyc, ADDON-*,
  install-addon*. That copy is AUTHOR_PKG for the build AND the folder the add-on was extracted into and installed from.
- **Engine** `10.6.152+vt44` (their 10.6.152 + ours). make_addon_engine.py fixed: the vt41-vt43 pieces (ours 10.6.196-198:
  Legion mate hit events 24 / 268 / 14 / 209 / 29, gc1_live.c filters 906 / 909 + action 917, gpower.c event 912) were only
  hand-patched into output/addon/engine/src (and the vt43 subs sat AFTER the file write = dead code); now real hunks, checked
  equal to the hand-patched tree (backup output/addon/engine_vt43_handpatched_src). Their 10.6.152 Gadriel fix
  (approxfix.c, BT13/048) is carried into OUR approxfix.c copy (OUR_FILES replaced theirs and would have undone it).
  + our perf.c speed fixes (user: "can we have our speed mod?": 10.6.162 1 ms timer, no power throttling, exact GPU poll
  wait; no card rules, lobbies unaffected; OUR_FILES + 4 hunks). Self test 0 failed, perf checks ok. DD2_G_TEST not defined.
- **Add-on 1.8.12** (`I:\Dear Days 2 Author Package\Tester Pack\VGDD2-Vintage-Addon-1.8.12.zip`, 247.4 MB, not shared;
  user 2026-11-18: the finished pack lives there now, make_tester_addon.TESTER_DIR; build scratch stays in output/addon): 1015 cards = D-PR/1002 1, TD14 17,
  promos 2 (DZ-BT13/088, D-PR/WO01EN), FC02 + Legion Campaign promos 90, BT16 + TD16 181, EB10 86, EB11 43, EB12 43,
  BT17 + TD17 181, G-TD01-03 57, G-BT01 115, G-TD04 19, G-TD05 19, G-EB01 39, G-BT02 115, MT01 7. 24 REPLACEs (our hidden
  Halcion rows on his Reverse units), 9 packs (FC02 BT16 EB10 EB11 EB12 BT17 G-BT01 G-EB01 G-BT02), 9 decks (TD14 TD16 TD17
  G-TD01-05 MT01), CPU: our vintage rows for characters 1-18 + recipe 432, 176 AI files. 0 of our cards already in his 1.5.
- **Left out on purpose**: RP fighters Matt 58 / Tristen 59 / Hao 60 / Harvey 62 (1.8.11 still shipped them: addon_fighters
  RP_FIGHTERS now keeps them + their CPU rows / versions out; private extra, later); the fighter pack (his package has the EX
  fighters); Buddyfight (parked); DD2_G_TEST pieces. Add-on fighters = none (Misaki 57 / Reverse Kai 61 are his).
- Other fixes: make_tester_addon G_DECKS_LATE loop unpacked the tuple wrong (G-TD04 / G-TD05 never built before);
  addon_fighters finds the author CPU specs (fan_ai_test*.json) in the author package when the old references copy is gone.
- **Installed** on `I:\Dear Days 2 Author` with install-addon.exe from the clean copy, USERPROFILE = _sandbox_profile +
  --save-dir its SAVELOAD (full build 952 s). Real Saved Games\VGDD2 hashed before / after: unchanged (350 files).
  Author `status`: 3540/3540 cards, 60/60 fighters, 7795/7795 package files current, engine installed, lobby dd2fan.66.
  **Fingerprint A54E-1DCD** (status, final; the install printed BD8F-9FFB before the add-on's CPU / fighter-list steps).
  Author `check`: all 7795 files present and current. "Recoloured effects 10/12" = his installer without etcpak (streaks kept).
- Which 1.5: the package folder is his REBUILT 1.5 (GitHub 2f48b40, dd2fan.66, "multi-attacks for every deck"): its
  packs/cpus/ai brain / battle / mainphase / brain_main.lua equal 2f48b40, not the first 1.5 (bfd59b69).
- Build fix: make_tester_addon reads data/package.author.json when the given folder's package.json is an add-on merge
  (the install folder after an install), else every add-on card counted as "already in the author's package".
- New HD art (user's B:\Cardfight Vanguard\Hd Cardfight logos, 2026-11-18): G-BT02 logo (was a 512x256 crop) and the real
  G-EB01 pack (was the Codex-made one) swapped in (old ones in pack/_old_20261118); the other 7 packs' art was already the same.
  MT01's B: deck picture is landscape, ours kept. Our loader game still has the old two until its sets are rebuilt.
- Art ahead of time: tools/mod_pipeline/stage_set_art.py (rerun when more art arrives; never overwrites): 58 G-era logos /
  packs / deck boxes staged into sets/<g set>/pack (G-BT03-06 logos, G-BT04-06 / CB01-02 / CMB01 / FC01-02 / TCB01 packs,
  G-SD02 / G-TD06-08 / G-LD01-02 decks) or sets/_art_ready/<CODE> for sets with no folder yet (G-BT07-14, G-CB03-07,
  G-CHB01-03, G-EB02-03, G-FC03-04, G-TB01-02, G-TCB02, G-TD09-15, G-LD03). Non-G files there are the author's / ours already.
- check_addon_build (merged data of the install folder): **3540 / 3540 cards built, 6381 ability rows**, 0 errors.
- Logs: the first logs in output/addon were deleted by another session's clean-up mid-run (numbers above are from them);
  logs now go to `Tester Pack\logs`. Not seen in game (by rule).

### Done 2026-11-18: step 4 = vgsim on the author's format (no game launched)
- **`VGSIM_POOL=author`** (carddb.py): reads `I:\Dear Days 2 Author` (or `VGSIM_AUTHOR_GAME`) exactly like the Super pool
  reads its game: master rows, EN/JP names + texts, name parts, ability rows and CPU recipes from HIS installed archive
  (`build_super_db(game, pool)`), own cache `vgsim/cache/carddb_author.pkl`, rebuilt by itself when `app/data.lpkg*` is newer.
  `VGSIM_POOL=author python -E -X utf8 -m vgsim build-db` (from tools/): 10322 cards (= 6782 retail + 3540 package), 134 standard
  / 46 vintage recipes, 16605 ability rows. lua_ai.py reads the CPU AI files from his archive too (no overrides, no disk cache).
  Old mode (no VGSIM_POOL) unchanged.
- **Why the install, not the dry build**: his archive is what his installer wrote + what the game runs, and it has the CPU
  recipes and AI files (check_addon_build makes neither). Limit: a spec fix shows in vgsim only after a reinstall; the upgrade is
  to overlay check_addon_build's one-card output (mod format, `_extra_mod_cards`) on the author pool.
- **Card ids: no map needed.** Every code in both modes has the SAME id (0 moved, 0 clashes; FC02 / DZ-BT12 were already on his
  numbers in our cache). 287 codes only in old mode: Buddyfight DZ-TB01 / DZ-TB03 + 15 Buddyfight D-PR (parked). 192 ids only
  in author mode: G-BT02 115, G-EB01 39, G-TD04 19, G-TD05 19 (tester pack sets not in the loader game); the 7 of them with
  the same name + grade as an old-mode card are reprints (G-TD05 vs D-SS04 ...), not moved cards.
- **Recipe ids DID move** (his installer numbers the tester-pack decks): `carddb.AUTHOR_RECIPES` maps our ids in tests to his
  (same card list), used by load_deck only when the id is missing: 284->171 MT01, 285-287->168/167/166 G-TD03/02/01,
  288->165 TD17, 289->164 TD16, 291/691->271 BT09 Vermillion, 297/298/299->162/161/163 TD13/TD12/TD14, 701->270, 704->292,
  705->173. Not in his install: RP fighters' decks (248 249 293-296 706-710), standard 700 (two matches).
- **Rows**: 40 of the 10130 shared cards have different ability rows (list `output/vgsim/author_mode/rows_differ.txt`): G-BT01 15,
  BT13 13, BT15 6, D-PR 2, BT11 1, G-TD01-03 3. G-BT01 / G-TD01-03 are OUR sets: the tester pack ships other rows than the
  loader game (and its tests) had - check before the PR.
- **Full suite** (`python -E -X utf8 -m unittest discover -s vgsim/tests -t .`, logs `output/vgsim/author_mode/suite_*.txt`):
  old mode **701 run, 1 failed, 8 skipped** (Buddyfight trigger-order power, parked set); author mode **674 run, 5 not passing,
  6 skipped** (fewer tests: the Buddyfight cards are not in his pool; count not fully traced). Before the recipe map: 313
  errors, 311 of them recipes 291 / 287. The 5:
  - data differences: test_codes_m3 Sariel BT11/025 (his row 0 differs from ours: the damage card leaves with no Angel
    Feather found = our kind-5 fix is not in his row, PR candidate); test_bt13 Chatnoir (his BT13/020 has 6 rows, ours 5, and
    the test edits rows 3/4 by index).
  - old-mode test assumptions: test_lua_ai 0099_on_kai (his recipe 290 runs fan AI 9290, the test expects our 99 / 6290);
    test_standard_gaps AuthorsNameParts (filters on `card.mod`; the rule itself holds: part 197 matches 10 DZ-BT10 cards
    in author mode).
  - unexplained: test_fan_bridge (his brain 9170 kept no Fan.Set memory).
- Not done: engine_at_least still reads OUR workshop dinput8_test.dll (his add-on engine = his 10.6.152 + all our pieces, so
  our version number is the right gate for now); the 5 above are reported, not fixed. Author mode reads every card as
  mod=False, so the mod-card name rules (English needle, name_part_not.h / by_accident) never run there: a modelling limit.

### 2026-11-18 later: vgsim author mode, round 2 (no game launched)
- **Suites now**: old mode 702 run, 1 failed (Buddyfight, parked), 9 skipped; author mode 675 run, **1 failed** (Sariel BT11/025 =
  his row lacks our kind-5 fix: a PR item, kept failing on purpose), 7 skipped.
- **The 18 G-set row differences are NOT a bug**: our G specs copy DZ-BT06/005#0, and his DZ-BT06/005 row now carries
  "pay one of these: discard grade >= 3 OR remove a Primordial Heartblaze (DZ-BT09/018) from hand / drop" - Heartblaze's CONT
  ("when you would discard for the cost of Stride, if no card name is specified ... it can be paid with remove ...") put on
  every G unit, as his own G rows have it (31/31 G-BT0x, 7/7 G-EB, 5/5 G-TD). The tester pack matches him; the loader's
  11-13 G build is older. vgsim pays it: new test test_stride_events.HeartblazeStride (author mode; skips on the old row).
- **Fan AI**: in his install deck 701 (= his 270) runs our Ren AI 9170 (no Fan planner); his Fan.Set brains are standard
  recipes 280 / 281 (AI 9100 / 9101) -> test_fan_bridge uses s280 in author mode. That brain hit a vgsim host gap
  `PosCardList.GetKindCardNum` (33 calls a fight).
- **Host API vs the exe**: `authors_repo/.../packs/cpus/ai/LUA_API.md` lines 556-564 list all 532 exe Lua functions with
  addresses; vgsim had 387. Of the 58 missing names, 26 appear in some AI file of his install (Print 147 files = common.Print,
  already a no-op; the rest 1-8 files). Added (lua_ai.py, test_lua_ai.HostApi.test_fan_brain_calls): GetKindCardNum,
  GetCardNameTypeNum (RPosCardList keeps the exe bug: counts the AI's own zone), GetNation, GetAddPower,
  Fight/RFight GetEmptyRearguardCircleNum, GetDressOwnerNum (0: vgsim has no dress), CanStride (RFight = own, as the exe),
  IsBookingAddTurn. Still missing and used: GetAbilityCardId, GetReturnPosition, IsAbilitySelctIndex,
  CheckThisTurnFlag_Ability, IsExistsInfinityEyesMarker, GetBattleStep, IsPlayThisSong, IsEntryVanguard_AnyCard,
  CanPlayOrder, GetSubOrderKind, IsOperate, IsAddTurn, GetAdditionalNum / OwnerCardId,
  CheckThisTurn_SelectSelfAelquilibraAbility, GetGaugeCardIdFromOrderZone (answered 0 / false and counted as host_gaps).
- **Hunt in author mode**: hunt.py / bugreport.py keep their results per pool (`runs/hunt_author`). First sweep started
  13:12: his 190 CPU recipes x 100 greedy mirror fights, -j 3 (~18 s a deck, done 13:44, resumable):
  `VGSIM_POOL=author python -E -X utf8 -m vgsim hunt -n 100 -j 3 --only "^recipe_"`, then
  `VGSIM_POOL=author python -E -X utf8 -m vgsim bugreport --reg all --date 20261118_author`.
  **Result** (`notes/card_bug_report_20261118_author.md`): 19,000 fights, **0 crashes / broken states, 0 card-data findings,
  0 simulator gaps**. Coverage is thin: the recipes hold only a slice of each set (e.g. DZ-BT12 8 of 443 abilities fired,
  FC02 / EB10-12 / G-BT01-02 / G-EB01 none); the fully played sets are the trial decks (G-TD01-05, TD10-11, MT01). The
  "never fired" lines left are gates these decks never reach (LB / conditions), no errors.
  Fixed on the way: a Stride frame never told the hunt probe it started (engine._do_stride), so every G unit read "never in
  a zone where it works"; it now counts (G-TD01-05 #0: ~360 strides completed in 100 fights each; the 17 G decks re-run).
  Next for coverage: the list + generated decks (`hunt -n 100 -j 3` without --only: 1369 more decks, ~2.5 h).
- **Full coverage run + new bug detectors (2026-11-18 afternoon)**. Run outputs now go through `carddb.RUNS`
  (`runs/` in our mode, `runs/author/` in author mode: hunt, eager, force, scenario, cost_check ... never overwrite each other).
  New detectors in the hunt (hunt.py, tests vgsim.tests.test_hunt_checks), on top of crashes / zone checks / 1/Turn / CB-SB:
  1. endless fight: > 20,000 decisions in one fight (an ability loop) -> crash;
  2. missed loss: 6+ damage or an empty deck at a quiet main-phase point and the fight goes on -> crash;
  3. replay: fight 0 replayed after the other fights must end the same (state leaking between fights) -> crash;
  4. expired effect still on a card (an until-end-of-turn / battle bonus outliving it) -> on the last ability;
  5. a card in the deck / drop / soul / damage / bind kept a power / shield / critical / drive bonus (a move that skipped
     the "new card" reset) -> on the last ability;
  6. turn-limit draw (120 turns in a mirror: nobody could win) -> on the last ability;
  7. "cannot be used for the rest of that battle" resolved twice in one battle;
  8. one effect moved more cards than the biggest count the text prints (hunt.most_cards; open counts like all / each /
     equal to are skipped).
  Noise check, 6 decks x 20 fights: 0 crashes, 0 flags after fixing "#0" in vgsim's own "[hidden row given by #0]" label.
  `output/vgsim/author_mode/full_coverage.ps1` = hunt all 1559 decks (-j 12) -> eager -> force -> bugreport
  (`notes/card_bug_report_20261118_author_full.md`) -> scenario --all.

### 2026-11-18: one-card fix loop `tools/addon/fix_card.py CODE [--dry-run]` (no game launched)
- One command, three steps:
  1. A vgsim author-mode check of the installed card: each ability forced once, with the deck built around that card only (~2 s).
  2. Our spec in `sets/<set>/cards`, converted by `make_tester_addon.convert`, goes into the install folder's
     `data/addon/cards/<CODE>.json`. The installed spec's `name_parts` and `token` are kept, the art JPEG is written only when the source is newer, and `super_rows.json` is topped up.
     Then only that card is rebuilt in `I:\Dear Days 2 Author` with his `modtool.build_card` + `commit`. The setup is the same as `addon_install.run_theirs_here`: super rows, race3 and token rows.
     Textures are kept unless the card's art_key changed. The manifest entry keeps id / package, so install-addon still takes the in-place path. `aicards.write` runs again afterwards.
  3. His `status` (sandbox USERPROFILE + `--save-dir`), then the vgsim check again.
- It refuses to run while VGDD2.exe, install.exe / install-addon, fanmod_install / addon_install / modtool or another fix_card is running.
- Dry runs on 2026-11-18, with the game open and the hunt running, so read only: BT16/010 (plain), G-BT01/001 (`super:` row) and G-BT01/064 (choice labels 3324/3325) built cleanly, **~13 s each** end to end.
- Limits:
  - Only our tester-pack cards; the author's cards and `addon/replace` need a pack rebuild.
  - The shareable zip is not rebuilt.
  - Every fix appends ~6-10 rewritten tables to the mod pack until the next full install.
  - The vgsim check is force only. `describe` reads the loader's mods/, so it does not cover the tester-pack-only sets.
- **Real run, 2026-11-18 13:56**: BT16/010, after the game was closed and the hunt had finished. **120 s end to end**, against 8-10 min for an in-place install.
  Log: `Tester Pack\logs\fix_card_BT16_010.txt`.
  - vgsim 2 s, spec 13 s (importing make_tester_addon), build + commit + aicards 11 s.
  - His status took 85 s. The same status run again straight after took 6.5 s, so this was most likely the first read of the 29 GB mod pack right after it was written (not traced).
  - The vgsim re-check took 7 s, with the author cache rebuilt by itself.
  - Results: 6 game files written; fingerprint unchanged (F86A-92F0); 3540/3540 cards; all 7795 package files current.
  - The `custom_cards.json` entry kept its package + art_key.
  - The spec was unchanged, so this timed the build path itself. A changed spec takes the same path; only an art change renders faces again.
- Fix: the busy check now looks at the program name only. The first version matched a shell whose command line merely mentioned VGDD2.exe.

### 2026-11-18: first set PR = MT01: PUSHED (user: "Push and open PR") = https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/14
(head 5e815645, review requested from Shonagon-Sei, mergeable; PR text notes/upstream/pr_vintage_mt01_20261118.md)
- His main moved to **12f16d6b** (DZ-BT12.1.6.1: fan AI fixes, playmats; no cards / packs change). Worktree
  `authors_repo/wt-mt01`, branch **`vintage-mt01`**, commit **c63836ba**: cards/mt01 (7 specs + _data registry / coverage),
  art/mt01/printed (LFS), packs/mt01_deck.png (LFS), packs.json deck MT01. 18 files, +607. No engine change.
- Made by `tools/mod_pipeline/make_upstream_mt01.py` (reuses make_tester_addon.convert). Our MT01 rows were `super:` refs his
  installer cannot read: each became a retail `from` + `set` and is PROVED byte-equal with his build_ability (super ref vs
  converted, pristine retail archive) and equal to the rows installed in I:\Dear Days 2 Author (tester pack 1.8.12).
- **Deck index 132, not the tester pack's 140**: his deck_updates demands index = 100 + recipe row, so appended after TD13 (131)
  it can only be 132. Recipe 171 kept (bought recipe stays). OPEN QUESTION for the user: TD14 / TD16 / TD17 / G-TD01-05 are
  earlier in English order. Inserting them BEFORE MT01 later keeps release order but moves MT01's shop row (save bit 1900 + row:
  a bought marker would land on another deck); appending them AFTER keeps saves stable but breaks the order.
- The 10 base rows are the same in pristine retail and in his install, and none of them is in his cards/ or text_fixes.
- Follow-up after a merge: make_tester_addon hard-codes TD14-G-TD05 at deck indexes 132-139; with MT01 at 132 in his main his
  deck_updates rejects them, so that build must renumber and drop MT01 (missing-only).
- Checks: his `build-card cards/mt01 --dry-run` on the retail app (scratch runner, bundle map outside the branch): 7 cards,
  45 files built, nothing written; deck: 26 pristine vintage recipes + his 6 -> 132, 50 cards, all codes known, recipe unique.
  NOT run: make_package.py / installer `check` (they need a game with the cards installed / a built package).
- User 2026-11-18: EB10 Divas Duet is missing from his main mod too: its own PR next (before FC02 in release order).

### 2026-11-18: EB10 Divas Duet PR = https://github.com/Shonagon-Sei/VGDD2-Fan-Mod/pull/15 (PUSHED, user: "Push and open PR"; mergeable, review requested; text notes/upstream/pr_vintage_eb10_20261118.md)
- Worktree `authors_repo/wt-eb10`, branch **`vintage-eb10`** commit **0e0154a4** off his main 12f16d6b: cards/eb10 (70) +
  cards/eb10_sp (16) = 86 cards ids 16801-16968, art/eb10/printed EN + JP (LFS), packs.json EB10 tile 71 (D-PR-2025 / CUSTOM
  -> 72 / 73), engine v10.6.153 = g_extra_shop {71, "EB10", 200, 10} + EXTRA_SHOP_MAX 22 + README paragraph. 265 files.
- Made by `tools/mod_pipeline/make_upstream_eb10.py` (make_upstream_bt14's cards / packs / registry with EB10 values). No
  super: rows; the only engine number in the 128 rows is condition 1064 (diffnames.c, his since BT15). Name part: only 407
  "Duo" (our number; 404-406 stay free for FC02 / BT16, his build-card fills gaps with fillers).
- Checks: 128/128 rows built on the retail app equal the tester-pack rows installed in I:\Dear Days 2 Author; his
  build-card --dry-run 86 cards / 440 files; engine build.bat test in a scratch copy: 3457 ok, 1 failed = deck filter icon.tpc
  (needs the game's data.lpkg next to the dll, the known scratch-copy failure).

## Phase 0: safety first (before anything moves)
- [ ] Make a SECOND game folder for the author's way (a copy of the plain game, e.g. `I:\Dear Days 2 Author`). Never the Steam
      game (E:\...\VGDD2, off limits). Their tools patch the game folder in place, so it must not be our loader folder either.
- [ ] Leave `I:\Dear Days 2 Modded` (the loader install) exactly as it is until Phase 9: it is the fallback.
- [ ] Back up the save + deck library (Saved Games\VGDD2: save, DeckLibrary\library.bin). Note: both installs share that
      folder, and card ids differ between them for some sets (see Phase 6).
- [ ] Update the repo clone (`git fetch`, read only) and compare with their newest package (DZ-BT12.1.4 on B:).
- [ ] Rule changes to confirm with the user, then update memory: "never edit game files in place" becomes "only in the author
      test folder"; the add-on rules (port as you go, missing-only packs) end at Phase 9.

## Phase 1: organised sets in the author's installer (the user's must-have)
Their installer already rebuilds from the original files on every install, so "switch a set off" = reinstall without it.
- [ ] Set list: one entry per cards/<set> folder (+ fighters, CPU opponents, friends' fighters, EX/ZERO pack), grouped like
      our launcher: Vintage / Standard / G era / Collabs / Fighters / CPU. Labels from our Launch-Set-Mods.ps1 $labels.
- [ ] `install.exe sets` (show the list with on/off), `install.exe sets on X Y` / `off X Y`, saved in fanmod_settings.json
      (their file for "your settings" already exists), then the normal install with only the switched-on sets.
- [ ] Dependencies between sets (a set's cards used by another set's recipe / pack, e.g. MT01 reprints, G-TD decks + gunits)
      -> refuse or switch both.
- [ ] Shop packs / trial decks / deck builder tiles follow the switched-on sets (their packs/ list).
- [ ] Decks in the library that use a switched-off set: warn (their uninstall already checks fan cards in decks).
- [ ] A small window (like Start-Set-Mods.cmd) on top of the same commands.
- [ ] This is a change to THEIR installer -> PR to the author (ask the user first; ask the author if they want it). If they
      do not, the same thing as our own wrapper script around install.exe.

## Phase 2: fast fixes on the author's way (the user's worry: "rebuild and install each time")
- [ ] One-card fix loop: their `modtool build-card` rebuilds one card into the game in place (no full package). Check it on
      the test folder: fix spec -> build-card -> play. Time it.
- [ ] A small `fix_card.py CODE` of ours: spec -> build-card -> vgsim check of that card, one command.
- [ ] Full package build only when sharing.

## Phase 3: one card source, two outputs (no more hand ports)
- [ ] One generic exporter `export_set.py SET` (replaces make_upstream_bt13 / bt14 / bt15 / cpus / fighters): our sets/<set>
      specs -> their cards/<set> format, our engine numbers -> theirs, ids claimed in registry.json.
- [ ] A check per export: rows byte-identical to our mod build (as check_upstream_bt15.py did: 411 / 411).
- [ ] Decide where specs live from now on: in their repo (cards/<set>) and our sets/<set>/_data keeps only the build helpers.

## Phase 4: our sets the author does not have yet (one branch + PR each, in this order)
From the add-on's missing-only list (tools/addon/make_tester_addon.py SETS) + today's install:
- [ ] TD14 (inside vintage_bt15)        - [ ] FC02 + Legion Campaign promos   - [ ] BT16 + TD16
- [ ] EB10                              - [ ] EB11                            - [ ] EB12
- [ ] BT17 + TD17                       - [ ] MT01                            - [ ] our promos (pr: DZ-BT13/088, D-PR/WO01EN, D-PR/1002 ...)
- [ ] G-TD01..03                        - [ ] G-BT01                          - [ ] G-EB01
- [ ] G-TD04                            - [ ] G-BT02                          - [ ] G-TD05
- [ ] customs (TD08 + TD09 + Bomb fan cards: D-IB01, the user's own set) - ask the user if it goes to the author at all
- [ ] For each: ids / labels / name parts claimed in registry.json (their numbers win), pack art + HD logos, trial deck
      recipes, card faces (their art/ in LFS), CARDS.txt, then PR.

## Phase 5: engine (our pieces into their dinput8.dll)
Our additions they lack = the add-on's list (tools/addon/make_addon_engine.py OUR_FILES + hunks, now vt43), roughly:
- [ ] unlocktarget, eb09, legion, nounlock, oppbind, oncebattle, otherev, namesel, delete, approxfix, optrows, extraturn
- [ ] bt17.c, gbt01.c, gc1_live.c + gpower.c (10.6.198), gunits.c (G units in vintage)
- [ ] exfmt + vintrules (Vintage Rules), cpuversion + replay VERSION button, collabnat, abilitypool, dzbt10_e3, skins, fan files
- [ ] perf.c (our 10.6.162 timer / throttling fix) - not in the add-on yet
- [ ] NOT needed on their way: name_parts_en.c English matching + name_part_not.h (their install has Japanese names),
      fight_tables.c (loader only), our loader pins. G test pieces stay out (DD2_G_TEST).
- [ ] Number map: our action / event / condition / filter numbers vs theirs (they took some of ours already). One table,
      used by the exporter (Phase 3) and vgsim (Phase 7).
- [ ] Each as a PR with its self test (their engine/build.bat test).

## Phase 6: saves, decks, card ids
- [ ] List every card whose id differs between our install and theirs (our G sets 20000+, our DZ-BT12 numbering history, ...).
- [ ] Deck library: convert our decks (GB1 / GB2 / top_* / CPU decks) to their ids, add only, never overwrite user edits.
- [ ] Their installer gives 4 free copies of every fan card in save slot 0: check our cards land there.

## Phase 7: vgsim on the author's way
- [ ] vgsim reads rows from the author-format build (their specs + their engine numbers) instead of mods/<id>/data.
- [ ] "Installed game" mode checks their dinput8.dll + the test folder's exe (as it does for ours now).
- [ ] Name-part checks: Japanese install only (drop the English CASE rule once the loader is gone).
- [ ] Run the full suite + the four checks on the test folder before the switch.

## Phase 8: fighters, CPUs, AI, extras
- [ ] Fighters / CPUs: the author ships ours since DZ-BT12.1.3; check what is still ours only (EX / ZERO pack 63-152, skins,
      voices, ace ride lines, Updated_Fighters versions, trained AI own_cpu_ai).
- [ ] Friends' fighters (Matt / Tristen / Hao / Harvey): stay a private extra, always last ([[feedback-rp-fighters-last]]).
- [ ] AI debug logging OFF in anything shipped (found 2026-11-17: ai_debug.py "on" opens the log on every AI call: lag).

## Phase 9: the switch
- [ ] Play-test the author-way test folder (the user, in game): all sets on, then a few switched off, shop, decks, a CPU fight,
      an online room with another fan-mod player.
- [ ] Then: retire the loader install (archive mods/ build outputs + presets, keep the sources), retire the tester add-on
      (testers get the author's package), update memory / notes / tools README.

---

## Open questions
1. Does the author want per-set switching in their installer (Phase 1), or do we keep it as our own wrapper?
2. Does the author want all our sets (Phase 4) - especially the G era and the user's own D-IB01 / Bomb cards?
3. Which of our engine numbers clash with theirs (Phase 5) - needs the number map before any PR.
4. Disk space for a second game folder.

### 2026-11-18 listing: what else can go (READ-ONLY, nothing moved; sizes by directory sum)
Rule used: "live" = a script under Modding Stuff/tools names the path. Rebuild = by which script, if its source is still on disk.

| Folder | GB | What it is | Read by a live tool? | Rebuildable? | Verdict |
|---|---|---|---|---|---|
| analysis/extracted/Dear Days 2 images | 15.98 | image dump of the DD2 game (cards, characters, fx, fonts) | none found | yes, extract_images.py from the retail app | CAN GO |
| analysis/extracted/Dear Days 1 images | 15.33 | same dump of the DD1 game | none found | yes, extract_images.py, but needs the DD1 files / ROM again | CAN GO (only if the DD1 source stays somewhere) |
| analysis/extracted/Vanguard EX images | 3.84 | Switch EX dump; `characters/` = story sheets | YES: mod_pipeline/source_art.py, stage_vanguard_character.py | needs the Switch ROM + extract_images.py | KEEP |
| analysis/extracted/Vanguard EX audio | 1.05 | EX voices | YES: voices/apply_ex_vomap.py, stage_vanguard_character.py | needs the ROM + extract_audio.py | KEEP |
| analysis/extracted/*.rar (+ 10 loose scripts/csv) | 0.66 | audio archive + extract_*.py / name_audio.py / moves.csv | scripts are the rebuild tools | rar = copy of the EX audio | KEEP scripts; rar CAN GO once EX audio is safe |
| analysis/switch_port | 0.48 | Switch port reverse-engineering (ghidra projects, matches, vtables, switch_main_1_7_2.bin) | YES: tools/switch_port (xdis.py, vtables.py, propagate_calls.py) | slow (ghidra) | KEEP |
| output/backups/before_hidden_fighters_20261113_190014 | 13.36 | full copy of mods/ex_fighters before the skins work | none (notes only: fighter_skins_20261113.md says where) | the copy itself no; the fighters live in the game folder + the 63-99 sources | CAN GO if the user is happy with the skins; it was the "only one of its kind" kept on 11-17 |
| output/backups, all 24 others | 1.3 total | newest-3-per-kind backups, each <= 0.37 GB (voices, cut-ins, hd art, donor bt12, fc02 faces, deck order) | scripts only WRITE new ones | no | KEEP (small; they are the safety copies) |
| output/switch | 15.09 | baked Switch romfs mods (DD2 Mod Cards 10.93, Vintage Cards 4.04, DD1 Fight Music) | tools/switch_port bake.py / dd1music.py / verify.py WRITE here by default | yes, rerun bake.py | CAN GO if nothing is on the Switch from it; needs the user's word (it is the finished port output) |
| output/test_mods | 4.76 | vgsim-only G set builds | yes: vgsim test mods, kept by rule | yes, build_mods | KEEP |
| output/faces | 1.48 | face art work | not checked | probably | ask |
| output/review 0.80, cache 0.51 | 1.3 | noted 11-18 as "left for later" | not checked in detail | cache = yes | cache CAN GO; review ask |
| everything else under output | < 0.9 | addon, contrib, rom_research, engines, ... | live | - | KEEP |

Biggest wins, no risk to a live tool: Dear Days 2 images 16 GB + Dear Days 1 images 15 GB (both unused by any tool, 31 GB) and before_hidden_fighters 13 GB.
Total if all "CAN GO" rows go: about 74 GB (31 + 13.4 + 15.1 + ~0.5 cache + rar). Move into I:\_to_delete, never delete.
Not checked: notes were only grepped for the backup name; output/faces and review contents; the Switch ROM's location (decides whether the EX dump is rebuildable).
- 2026-11-18 MOVED (not deleted) into `I:\_to_delete` (~45 GB, user said "whatever you think can go"): analysis/extracted/Dear Days 2 images + Dear Days 1 images + Vanguard EX audio.rar (-> analysis_extracted), output/backups/before_hidden_fighters_20261113_190014 (-> output_backups), output/cache (-> output_cache). Left: output/switch (15 GB, needs the user's word), faces, review.

### 2026-11-18 evening: two G-BT02 bugs found by the user in game, why vgsim missed them, fixes (no game launched)
- **Phoeniciax G-BT02/033 #1** (Super row): the end-of-turn retire was scheduled on the G unit as "this card" (action 65 on
  0x23); in game nothing was retired. **Bigbelly G-BT02/008 + S07 #3** (Super row, granted): "an attack by a unit in the same
  column as this unit hits a vanguard" was kind 5 on the attacker zone 0x20000b; in game it drew for a rear-guard on the LEFT
  RC (the back-centre one had gone to the soul): **the game ignores a qualifier low on the attacker zone 0x20**.
- **Spec fixes** (sets/g_bt02.../cards/great_nature, NOT installed, NOT committed): Phoeniciax #1 gives each chosen RG hidden
  row #2 (action 88, BT08/039#1), #2 = event 70 on RC "retire this unit" (Chatnoir BT13/020 shape). Bigbelly #3 condition 1 =
  kind 5 on 0x1000a (your units in this unit's column, the game's column test) + filter 130 value 0 (is the attacker or its
  booster, bt12_e1.c). Built vgsim-only in output/test_mods/fix_g_bt02; tests vgsim.tests.test_g_bt02_fixes show the
  installed rows doing what the game did and the fixed rows doing what the text says (author pool + fix overlay).
  **INSTALLED 2026-11-18** (user: "Yes, install them"; game closed) with `tools/addon/fix_card.py G-BT02/033`, `/008`,
  `/S07`: ~30 s each, status 3540/3540 cards, all 7795 package files current, fingerprint now **33A9-2865** (was
  F86A-92F0; every card edit changes it, online matches need the same pack). Installed rows read back from his archive =
  the fixed ones; test_g_bt02_fixes passes on them. Not seen in game (by rule). fix_card's own vgsim step only forces
  each ability once: it said 0 failed for the OLD Bigbelly row too, so it cannot be the only check.
- **Why vgsim missed them, fixed**: scenario's default mode skipped G units (G zone); "If you do, at the end of turn" (no
  article) was never played to the end of the turn; an end-of-turn part that never ran was only a note (now a failure);
  vgsim retired Phoeniciax's units (now: a G unit's delayed row on 0x23 is lost, reported as a gap); the negative checks had no
  command line (now `scenario --negative`, no column check yet). vgsim's attacker zone 0x20 keeps ignoring its low (a change
  that applied it was reverted after the user's report).
- **New lint** `python -E -X utf8 -m vgsim.glint [CODE_REGEX]`: L1 G unit delayed row on 0x23, L2 attacker-zone qualifier,
  L3 given scheduler + 0x86, L4 end-of-turn text with no row that runs then. All 18 G releases (output/vgsim/author_mode/
  glint_all_g.txt) + the author install: the same L1 on G-BT03/032, G-BT05/002, G-FC01/008, /012, /014, G-TD06/001,
  G-TD07/001 (test sets: end-of-turn clean-ups of called / bound cards likely lost) and on the AUTHOR's DZ-SS02/017 Harri +
  /018 Lunatec (tell him); L2 also on his DZ-BT11/090 Snoop Sentient (0x200011, "for each grade of the attacking unit": check).
- Mistake: a `scenario --only` run overwrote the old-mode runs/scenario.json (untracked, regenerable: rerun `vgsim scenario`);
  --only now merges.

### 2026-11-18 late: author full-coverage results read line by line (no game launched)
- Run: 1559 decks x 100 fights (154,500 fights) + eager + forced + bug report (notes/card_bug_report_20261118_author_full.md)
  + scenario --all (2865 abilities, 120 with a printed effect missing: not yet read). 0 crashes / broken states.
- **The report hid its own findings**: behaviour flags (1/Turn twice, CB/SB overpaid, new INVARIANT detectors) are not in
  its summary table ("Card-data findings 0" means only that column). Read from runs/author/hunt directly:
  - REAL: **BT17/007 + BT17/S10 Venom Dancer** paid Counter Blast 2 for a printed CB1: spec set cost "0x20001" (= CB2;
    cost = amount << 16 | type). Specs fixed to 0x10001 and **INSTALLED 2026-11-18** (user: "Yes, install it";
    game closed) with fix_card BT17/007 + BT17/S10: status 3540/3540, all 7795 package files current, fingerprint now
    **0042-C28F**; the installed rows read back CB1 (0x10001).
  - false alarms of the checks, fixed in hunt.expectations: hidden rows that hold a GRANTED ability were judged by the
    parent's text (BT14/006 #3 "1/Turn twice", DZ-BT01/029 #1, EB10/003 #3 "moved 5 cards": the grant says "return all");
    only the first cost bracket was read (D-BT13/030 has two SB1 costs); G texts "[1/turn]" were never read as 1/Turn.
  - D-LBT03/014 #0 (flag set) resolved twice in a turn 5 times: most likely re-placed = a new card; not checked yet.
  - "cost paid, every effect found nothing" (794 abilities) not read yet: mostly "may" effects with no target.
- **textcheck holes** fixed: the CB/SB amount rule skipped every "[{CB:N}-card with ...]" / "-another card" cost (that is how
  Venom Dancer passed); "[1/turn]" before the colon was read as the cost (every G cost read as none) and never as 1/Turn;
  costs paid by the hidden row a paragraph schedules were not counted. After the fixes, CB/SB leftovers: ours BT17/007 + S10
  (fixed) and G-EB01/024 (text "{CB:1}" without the [ ] cost box: printed-text typo); the author's DZ-BT10/004 (SB4 different
  grades), DZ-BT11/014 (+SB1 not printed), D-PR/1404 ({i:9}), DZ-BT09/040 / EX03 / EXS03: list for him.
  1/Turn: G-BT02/012 + S10 #1 (no flag) = the known text-only placeholder (Legion mate ACT, INEXACT 2026-11-14), no bug.
- Delayed rows the game loses (vgsim gaps "delayed row ... lost / not run (as the game)"): our BT13 Fuuki, Kujikiricongo,
  Nightmist; BT14 Tranmy, Kagura Bloom, Grenjin, Melmy, White Lion; BT15 Mana; BT12 Ana, Maricica; BT11 Vulcan; EB07/08
  Caramel; the author's DZ-BT11 Selivant, Fortarna, DZ-BT12 Nocti Vagant, D-PR Marlean: each one's "at the end of ..."
  part likely does not happen in game. Not read card by card yet.

### 2026-11-18: plain "[1/turn]:" in G card texts -> {1/TURN} icon (no game launched)
- Cause: tools/vintage_text.py (DingDongDB -> markup, used by every G set's make_specs) never mapped "[1/turn]" (EN) or
  "【ターン1回】" (JP). Knock-on: the cost box after it ("[1/turn]:[Counter-Blast 1]") missed `_box` (lead "]" not "}") and
  came out as a bare "{CB:1}" in 15 texts (G-EB01/024 "printed-text typo" above was this). Fixed in vintage_text en()/jp()
  (self-check: `python -E -X utf8 tools/vintage_text.py`); vgsim textcheck now flags any plain [1/turn] / 【ターン1回】.
- Other plain brackets checked and left: [bind this card], [Arma Arms], [Legion 21000], [Damage Zone], [Limit Break] ... are
  printed words / costs, not missed icons. JP 【自】/【カウンターチャージ】 hits are body text naming ability types.
- Card specs converted (text + text_jp lines; 136 files, 15 cost boxes restored): G-BT02 17, G-BT03 13, G-BT04 21, G-BT05 13,
  G-CB01 13, G-CB02 3, G-CMB01 7, G-EB01 8, G-FC01 18, G-FC02 15, G-LD01 1, G-TCB01 5, G-TD04 2. Left: 56 `_text_jp_raw`
  source fields (dzbt12, not shown).
- Installed tester-pack cards affected: 27 (G-BT02 17, G-EB01 8, G-TD04 2). fix_card G-BT02/012 --dry-run clean. NOT
  installed yet: the game was open from I:\Dear Days 2 Author. Install with the game closed:
  from Modding Stuff: `foreach ($c in Get-Content output/addon/1turn_fix_codes_20261118.txt) { python -E -X utf8 tools/addon/fix_card.py $c; if ($LASTEXITCODE) { break } }`
  **INSTALLED 2026-11-18** (user: "Game closed, install"): all 27 fix_card runs ok, status 3540/3540 cards, all 7795 package
  files current, vgsim 0 failed, fingerprint now **AF42-1F15**. Proof: author pool (`VGSIM_POOL=author`, load_db(rebuild=True))
  = 0 installed cards with plain [1/turn], all 27 show {1/TURN}; installed specs data/addon/cards: 0 [1/turn] / 【ターン1回】.
  Trap: `vgsim textcheck` even in author mode reads the LOADER's mods/*/data/cards.json texts (its 27 hits = our unrebuilt
  loader mods, not the install), and the author cache is not marked stale by fix_card writes (it watches data.lpkg* only).
  Each fix_card appends ~6-10 tables to the mod pack (27 runs ~160-270) until a full reinstall; the other way is a rebuilt
  pack + one in-place install-addon (~10 min, bumps the pack version, also gives H: its zip).
  The 1.8.12 zip is not rebuilt (make_tester_addon) - needed before H:.

### 2026-11-18 night: G run + author scenario read line by line, checker gaps fixed (no game launched, nothing installed, nothing committed)
- **The G run** (`g_coverage.ps1`) had died after hunt + force (its tab was gone); its hunt predated the expectation fixes.
  Re-done by `output/vgsim/author_mode/g_rest_20261118.ps1`: old-mode scenario + force rebuilt in full, then G hunt (253 decks
  x 100, 0 crashes), force, scenario --all (1399 abilities), negative (154), bugreport `notes/card_bug_report_20261118_g_all.md`.
  Stale hunt files kept in `runs/hunt_g_stale_20261118` / `hunt_g_prefix_20261118`.
- **Report can no longer say 0** (bugreport.behaviour_flags): a "Behaviour flags (unread)" column + section in the summary and
  in every per-set file (INVARIANT, 1/Turn twice, CB/SB overpaid, once per battle twice, moved more cards, delayed rows the
  game drops). force --only now merges like scenario (it had replaced the old-mode force.json with G only).
- **Our real card bugs found + fixed in specs** (sets/*, durable through apply_hand via hand_encodings / tools/mod_pipeline/g_grants.py;
  G test mods rebuilt into output/test_mods only; tests vgsim.tests.test_g_grants_20261118, test_eb12_given_rows):
  - L1 G units (end-of-turn part held on the G unit, lost): G-BT03/032, G-BT05/002, G-FC01/008, G-FC01/014, G-TD06/001,
    G-TD07/001, + G-TD06/002 Classicgun (its given Time Leap row can go to the G vanguard).
  - Holder moved by its own cost (lost): G-BT03/080 Onifundo, G-BT03/081 Hiden Scroll, G-CB02/035 Mitros, G-TD06/014 Chrono
    Dran, G-BT05/101 Tick Tock Worker.
  - Shape for all 12: the scheduling effect = action 88 on 0x6B (units this ability called), until end of turn; the given row =
    event 70 on RC acting on this unit (Phoeniciax's installed shape); Time Leap via `time_leap(grant=True)`.
  - G-FC01/012 + /014: "and if you do not" step had the same kind-5 heart check as the "if" step (both ran / never alone):
    kind 6. G-FC01/008: their condition 227 kept ("If you do" after bind, "if you put a card this way"): ours 227 = put-into-soul
    results, never true -> 133 / 61 (vgsim bind now records result 0x14). G-BT04/082 + G-LD01/001: 227 with compare 0 = always
    true -> 61 >= 10 / 163 < 2.
  - EB12/002 + S02 #3, EB12/022 #1 (INSTALLED SET): given rows kept kind 1 / 2 = live on the card itself (Mint's +5000 to
    front-row Witch applied 110,373x in the author hunt with no SB6). Spec + hand_encodings kind 0. NOT built/installed (EB12
    builds into mods/; the author install needs `fix_card.py EB12/002`, `/S02`, `/022` with the user's OK).
  - Proven in vgsim: given rows end-of-turn behaviour for all 12 (unit test), the grant step in scenario for 8 (BT03/032, /080,
    /081, BT05/002, /101, FC01/008, TD06/001, TD07/001). Not reached by scenario boards: FC01/014 (deck has no copy of the
    heart), CB02/035 (Wave 3rd battle), TD06/014 (bind from RC). Classicgun's 0x6B inside a GIVEN row is unproven in game
    (0x86 is empty for given schedulers, Chatnoir).
- **Not fixed (needs a decision / engine piece)**: G-FC01/012 Jorurirakan (end-of-turn row acts on the OPPONENT's bound cards:
  nothing of ours holds it). "Held by a card that moved since" (vgsim drops the row when its holder moved later, modelled on
  Gadriel / BT15/079): ours BT13 Fuuki (269x), Kujikiricongo, Nightmist, BT14 Kagura Bloome, Grenjin, Tranmy, Melmy, White
  Lion, BT15 Mana, BT12 Maricica, Ana, BT11 Vulcan, EB07 Caramel, G-BT05 Clockfencer / Peryton / Fullsmile / Hellsgate,
  G-TD06/007, /011, G-FC02/042, G-FC02/043 Plegeton (90x: is a vanguard strided over "moved"? unproven: a user test in game
  would settle it). Grant shape fixes the called-unit ones; the damage-zone ones (Tranmy ...) need another holder.
- **Checker gaps fixed (each with a test in test_hunt_checks / test_g_bt02_fixes / test_g_grants_20261118)**: scheduled hidden rows
  read their giver's [1/turn] (G-BT03/015 false alarm); glint L5 (given row live), L6 (result count with compare 0), L7 (kind 5
  with a compare); scenario: player / battle statuses ("opponent cannot call to GC", 11 author misses), "put the rest" may be
  none (12), a locked card for "unlock" (8), library decks with cards the pool lacks (45 old-mode boards failed on G-BT02 ids),
  keyword-quoted grants ("Time Leap-{AUTO}" / "Magia-"); `scenario --negative` check 5 "a unit in another column attacks"
  (catches the old Bigbelly row, passes the fixed one; 29 G column texts could not be set up by it: "not checked").
- **Author scenario (120 lines, read)**: real = EB12/002, S02, 022 (above) + the placeholders already known (24 "no row":
  LB-4 enablers BT16/061 ..., Я CONTs BT15/006 / FC02/018, G-BT02/012 Legion mate ACT, Stride text paragraphs); the rest
  checker gaps (fixed classes above) or boards that miss a condition (conditional "Then, if ..." counter charges, harmony,
  4th battle, declare-a-name). His cards: notes/upstream/author_cards_that_look_wrong_20261118.md.
- **G scenario 208 lines, read**: 37 placeholders (known), 10 "printed AUTO is a CONT" = Engorge marker rows (empty, harmless),
  the rest board / conditional gaps. Leads NOT settled: G-TD07/008 (text {POWER}10000 on intercept, row gives shield 10000:
  printed-text or row?), G-FC02/012 (vgsim "condition 733 not implemented": a Super heart condition left unmapped?),
  G-TCB01/032 (paid, "call this card" from the drop did nothing), G-TD07/011 (0x79 "the rear-guard this unit boosted" empty
  at end of battle), G-FC01/026 (draws per returned card did not happen), G-BT04/062 / G-BT05/013 (top card to damage not seen),
  G-FC01/005 (action 254 not in vgsim). Hunt INVARIANT G-BT05/008 #2 (+2000 on a card already in soul / drop, 1-2x): vgsim
  gives power to an event card that left the circle; not changed.
- Old mode still has the OLD loader rows for G-BT02/008/033 and BT17/007 (the fixes went to the author install only), so the
  G report flags them: expected.
- **Suites (2026-11-18 night, logs output/vgsim/author_mode/suite_*_20261118_night.log)**: old mode 695 run, OK, 8 skipped;
  author mode 695 run, 1 failed (Sariel BT11/025, on purpose: his row lacks our kind-5 fix), 8 skipped; G pool (old + 12 G
  test mods, VGSIM_G_TEST=1) 709 run, OK, 2 skipped. Old-mode scenario rebuilt: 193 abilities, 0 board failures (was 45),
  12 misses = given-row boards / conditional parts / 1 known placeholder.
- **Later the same night**: scenario never compared "put ... to/on the bottom of your deck" end-of-turn parts, nor "at the
  end of YOUR turn" (regexes fixed): the grant step is now proven end to end for the 8 reached cards in
  test_g_grants_20261118.GrantStepInScenario (call + grant + the end-of-turn part, nothing missing). vgsim bind now records
  result 0x14, which changes retail D-BT08/034 / D-PR/1252 Crumstego: +10000 only when fewer than 3 cards were bound, as
  printed (it was always +10000); test test_hunt_checks.BindResultCounts. Old-mode suite drop explained: test_buddyfight
  (39 tests) skips as a module because mods/dz_tb_buddyfight is no longer there (parked set). The G scenario numbers above
  (208 misses) PREDATE these checker fixes; a rerun (g_scenario_again_20261118.ps1) was still going at the time of writing.
- **EB12/002, EB12/S02, EB12/022 INSTALLED 2026-11-18** (user: "yes, game closed, install them") with fix_card: ~22 s each,
  status 3540/3540 cards, all 7795 package files current, fingerprint now **9D41-97EB**; glint L5 on his archive: 0 EB12
  findings (rows read back kind 0); test_eb12_given_rows passes in author mode. Not seen in game (by rule). The G scenario
  rerun (g_scenario_again_20261118.ps1) was stopped to keep one heavy run at a time: rerun it for fresh G numbers.
- **G scenario rerun after the checker fixes**: 1399 abilities, **179 misses** (was 208). End-of-turn misses left: G-FC01/014
  (generated deck has no copy of the heart: board gap), G-BT02/033 (old loader row; fixed in the author install), and
  G-TD06/002 Classicgun, a real printed-text bug: our EN text lacked the closing `".` of its quoted Time Leap ability, so the
  in-game text never closed the quote. Fixed in the spec, G-TD06 test mod rebuilt (0.1.3); scenario now clean for it. The
  rest of the 179 are the classes listed above (placeholders 37, given-row boards, conditional parts).

### 2026-11-19: DZ-BT12.1.6.1 + Tester Pack 1.8.13 on I:\Dear Days 2 Author (checked by the tools; NOT on H:, nothing committed)
- `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT12.1.6.1` = the user's OLD package folder (1.4 / 1.5 with our old add-on
  leftovers) with the 1.6.1 update dropped in at 07:58 (its 10 update files = the zip's, sha256): never AUTHOR_PKG, never run
  its install-addon.exe. Author was still 1.5 before this.
- New clean AUTHOR_PKG + install folder `Tester Pack\Install - DZ-BT12.1.6.1 + Tester Pack 1.8.13`: HIS 1.6.1 manifest copied
  from the 1.5 clean copy + the 10 update files (scratchpad clean_copy_161.py) + the unpacked blobs; his `install.exe check`:
  all 7796 files current. TRAP: data/dd1faces/faces.json + data/dd1music/music.json are unpacked side files NOT in his
  manifest: without them status says "Sharper card pictures: not in this folder" (copied from the 1.5 folder afterwards).
- 1.6.1 = installer only (playmats.py, inactive: no `playmats` key; brain_main.lua Minerva fix), his engine unchanged.
  author_pyc re-extracted from his 1.6.1 install.exe: combos / deckbook / rankmeta CHANGED (old ones in author_pyc_1_5).
- Engine 10.6.152+vt47 (title only), self test 0 failed. install-addon.exe reused (addon_install.py unchanged since it).
- Add-on 1.8.13 (247.5 MB) + RP Fighters 1.8.13 (113.1 MB) in `Tester Pack\`: 1015 cards, 0 already in his package. Card specs +
  art byte-equal to the 1.5 install folder after all of 11-18's fix_card runs; CPU 3 recipes [432, 720, 721], 181 AI files.
  NEW: addon_fighters.export_cpu ships tools/addon/author_ai_fixes/*.bla (our fix_pack_ai wraps over HIS AI: 9170 Ren +
  raging_order), so a reinstall keeps it. Valid while his packs/cpus/tristen_ai is unchanged; else rewrap with fix_pack_ai.
- Installed with install-addon.exe (sandbox USERPROFILE + --save-dir, switches all on + RP on), in place, 975 s. Status:
  3540/3540 cards, 64/64 fighters, 7796/7796 files current, faces 4154/4154, **fingerprint 87D5-3BED** (install printed AA04-7C49
  before the CPU steps). Read back: 9170 = our wrap byte for byte, 6720 unchanged, vgdd2_cpu_versions.tsv identical,
  custom_cards.json only the package label changed. Real Saved Games\VGDD2: 364 files hashed before / after, unchanged.
  Backup of the pre-install state: output/addon/author_state_before_1_8_13. Logs: Tester Pack\logs\*_1_8_13.log.
- **H:\DD2 Tester pack INSTALLED 2026-11-19** (user: "Yes, install now"; game closed) from the same install folder, real profile / save
  as 1.8.12, visible Terminal tab, script output/addon/install_h_1_8_13.ps1: in place, rc 0, 554 s. Status: 3540/3540 cards,
  64/64 fighters, 7796/7796 files, faces 4154/4154, **fingerprint 2DD3-3A63** (I: = 87D5-3BED although dinput8.dll and VGDD2.exe
  hash the same: the card tables differ somewhere, NOT traced; matters only for I: vs H: online). 9170 on H: = our wrap,
  vgdd2_cpu_versions.tsv = I:'s; real Saved Games\VGDD2 364 files unchanged. Logs: Tester Pack\logs\install_H_1_8_13.log, status_H_1_8_13.log.
