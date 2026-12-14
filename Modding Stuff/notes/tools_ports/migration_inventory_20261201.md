# Migration inventory: mods/ + modloader/ (2026-12-01, migration lead, READ ONLY so far)

Goal 2 of `notes/handoffs/plan-reset-20261201.md`: everything on the author's way, `mods/` (37 GB) and `modloader/` (6.5 GB)
go, `output/test_mods` stays. Nothing has been moved, copied, edited or deleted yet. This table is for the user's review.

How it was checked (by the tools, no game): folder sizes (`du`), each `mod.json` version vs `output/test_mods/<id>`, which
`sets/*/_data/build_mod(s).py` builds it, what `tools/addon/make_tester_addon.py` reads, what git tracks, and a **per card code
diff** of every `mods/<id>/data/cards.json` against the author's package `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.2.3\CARDS.txt`
(4162 codes). Tool list: a scan of every .py/.pyw/.ps1/.cmd/.bat/.sh under Modding Stuff, `modloader/` and the game root.

Labels: **OUR SOURCE** = only copy, must move into Modding Stuff. **REBUILDABLE** = a named builder makes it again (and still
runs once modloader/ is gone). **AUTHOR COPY** = every card code is in his DZ-BT13.2.3 package. **DEAD** = not needed.

## Short answer
- Only ~0.7 GB of the 43 GB is real source: `mods/shared` (engine C sources, `data/`, `resources/`, `assets_extra/`), the small
  `data/` + `resources/` of the 5 fighter / CPU mods, `skins.tsv/json`, and 3 files of `modloader/native`. Copy all of the small
  non-art parts of every mod (~660 MB) as insurance; they fit easily.
- 5 add-on inputs exist ONLY in `mods/` (no test_mods copy, add-on reads them from `mods/` today): `vintage_g_td01_td03`,
  `vintage_g_td04`, `vintage_g_td05` (whole built mods), `dzbt12` (only D-PR/1002) and `pr` (only D-PR/WO01EN). Plus
  `mods/shared/data/text_fixes.json`, `mods/shared/resources` (shop tables, `ui/common/icon` sheet).
- `modloader/cache` is made only by quick_install / build_presets (both die with the loader), yet 12 live tools read it,
  among them the add-on's whole CPU list (`addon_fighters.py` reads `modloader/cache/overrides`) and vgsim's card data.
  Those need a NEW SOURCE (or a frozen copy), not a path change. Checked: 234 of its 241 files are byte-equal to a file in
  `mods/*/resources` or the author's `data/packs/cpus`; the other 7 are tables build_presets MERGED (achievement.tbb,
  deck_recipe_standard/vintage.tbb, dlc.tbb, supply_list.mbb en + base, fight_token_card.tbb): derived, but only the loader
  can merge them again, and addon_fighters builds the CPU list from exactly those.
- Engine sources: git shows 15 modified + 6 UNTRACKED files (`cardfilter.c`, `csleeve.c`, `egalt.c`, `partalt.c`, `pr04.c`,
  `speed.c`): today `mods/shared/native` is their only copy. No `#include` reaches into `modloader/native`
  (`name_parts_en.c`, `fight_tables.c` are in the same folder), so the engine moves alone.
- Checked: both the Tristen (`run_1_8_38_T.ps1`) and testers' (`build_1_8_37.ps1`, `build_1_8_38.ps1`) pack scripts set
  `VGDD2_ADDON_FROM_TEST_MODS` for bt15, bt16, bt17, eb11, eb12, g_bt01, g_eb01, so those `mods/` copies are not pack inputs.

## mods/ folders

| Folder | MB | Label | Why / proof | Where it goes |
|---|---:|---|---|---|
| `shared/native/donor_bt10_111` (141 files: *.c, *.h, build.bat, dinput8.def) | 8 | **OUR SOURCE** | our engine; git: 15 modified + 6 untracked .c (only copy); runtime strings `modloader\cache\runtime\...` in cpuversion.c, deckfilter.c, fight_tables.c, lobbytag.c are game-side (files absent on the author install), no action; `make_addon_engine.py`, `addon_gpieces.py`, `lane.py` (bench push target), `build_engines.ps1`, 77 per-set `apply_same_shape.py` + 68 `vgsim_hunt_report.py` read it | `Modding Stuff/engine/src/` (ONLY after the commander says engine edits are frozen, after 1.8.39-T is packed) |
| `shared/native/dinput8_test.dll` | <1 | REBUILDABLE | `install_engines.py` / `build_engines.ps1` output; vgsim `interp.py` + `game_features.py` read it | output/engines (vgsim lead picks its new read path) |
| `shared/native/donor_bt10_111/vgdd2_engine.exp/.lib` | <1 | DEAD | link by-products | - |
| `shared/data` (text_fixes.json, shop_texts.json, lobby_tag.txt, vintage_flags.tpc) | 18 | **OUR SOURCE** | add-on reads text_fixes.json (Buddyfight rows); build_text_fixes / shop_texts / build_text_icons write them; git has an older copy | `Modding Stuff/source/shared/data/` |
| `shared/resources` (table, lua/fight_ai, ui, language, shader) | 114 | **OUR SOURCE** | NOT in git; hand-kept cumulative state written by merge_shared, add_cpu_*, add_deck, add_pack, build_fight_badges, renumber_*; add-on reads shop tables + icon sheet from it | `Modding Stuff/source/shared/resources/` |
| `shared/assets_extra` (sound/bgm: 18 DD1 BGM wavs) | 264 | **OUR SOURCE** (likely also AUTHOR COPY) | the author ships `data/dd1music/music.bin` (packed, not byte-compared); add_shop_tab + switch_port/dd1music read it | `Modding Stuff/source/shared/assets_extra/` (cheap; drop later if equal to his) |
| `shared/assets.lpkg(.0)` | 264 | REBUILDABLE | `make_shared_assets.py` from resources + assets_extra; only the loader mounts it | - |
| `shared/.assets.lpkg.0.2556.tmp` | ? | DEAD | crashed-write leftover | - |
| `fighters` (DD1 47-56, Misaki 57, Reverse Kai 61) | 964 | data+resources **OUR SOURCE**; art REBUILDABLE* | `data/characters.json` + `resources/table` are edited by add_cpu_*, vintage_cpu_easy, update_fighters; art built by make_custom_fighter / update_fighters from `sets/fighters/*` (+ DD1 art) | `source/fighters/fighters/` (data, resources, mod.json; 60 MB); art lpkg: keep a frozen copy until a rebuild is proven equal |
| `fighters/native` (engine logs + dinput8_test.dll) | <1 | DEAD | ModLoader game logs; vgsim `gamelog.py` / `autoplay.py` and studio read `vgdd2_engine.log` there: repoint to `I:\Dear Days 2 Author\vgdd2_engine.log` | - |
| `ex_fighters` (EX 63-93, Reverse 94-117, 151, 152) | 6472 | data+resources+fanchars.txt **OUR SOURCE**; art REBUILDABLE* | `build_ex_fighters.py` from `sets/fighters/ex_*`, `rv_*` + source art on B:/F: (needs those drives) | `source/fighters/ex_fighters/` (59 MB); art: frozen copy or rebuild |
| `dd2_rp_fighters` (Matt 58, Tristen 59, Hao 60, Harvey 62) | 554 | data+resources+fanchars.txt **OUR SOURCE**; art REBUILDABLE* | `build_rp_fighters.py` from `sets/fighters/*`; add_cpu_matt/tristen/hao/harvey write its tables; add-on reads characters.json | `source/fighters/dd2_rp_fighters/` (56 MB) |
| `updated_fighters` (data, decks, resources/lua) | 2 | **OUR SOURCE** | make_updated_fighters writes; add-on reads `data/versions.json`; git has 7 of its files | `source/fighters/updated_fighters/` |
| `own_cpu_ai` (data/own_ai.json, resources/lua) | 3 | **OUR SOURCE** | own_ai.py / make_updated_fighters write; add-on reads its lua | `source/fighters/own_cpu_ai/` |
| `skins` (lib 2.5 GB, reverse 2.0 GB, active 1.2 GB, skins.tsv, skins.json) | 5714 | tsv/json **OUR SOURCE**; packages REBUILDABLE* | `build_skins.py build` from ex_fighters + `sets/fighters/rv_*`; `active/` is a copy for the loader (DEAD) | `source/skins/` (tsv + json); packages: frozen copy of `reverse/` + `lib/` or rebuild |
| `collabs` | 587 | AUTHOR COPY | 90/90 codes in his package; `sets/collabs/_data/build_mod.py` rebuilds | `source/mods_small/<id>` (mod.json + data + compiled: pool.py, review_rows, vgsim read them); art -> backup drive |
| `customs` (TD08, TD09, D-IB01 Bomb) | 301 | AUTHOR COPY | 44/44 codes in his package | `source/mods_small/<id>` (mod.json + data + compiled: pool.py, review_rows, vgsim read them); art -> backup drive |
| `pr` (273 cards) | 1779 | **OUR SOURCE for 2 cards**, rest AUTHOR COPY | not in his package: D-PR/WO01EN (shipped by the add-on from `mods/pr`) and D-PR/9003; `sets/pr/_data/build_mod.py` rebuilds mods/pr | decision: commander/card fixer: build pr into `output/test_mods/pr`, or copy `mods/pr` there as is (exact same add-on bytes) |
| `dzbt12` (234 cards) | 1528 | **OUR SOURCE for 1 card**, rest AUTHOR COPY | only D-PR/1002 (Dinofest) is not his; the add-on reads it from `mods/dzbt12`; `shared_updates/` = old merge_shared input | same decision as `pr` (copy to test_mods as is is the exact path) |
| `dzbt09` (+ effects_v2, candidates, native) | 1918 | AUTHOR COPY (+ git history) | 253/253 codes his; effects_v2 / native = Oct 2026 loader research, all git-tracked (414 files), read only by `modloader/native/build_*.ps1` | `source/mods_small/dzbt09` (data + compiled; effects_v2 / native stay in git); art -> backup drive |
| `dzbt10`, `dzbt11`, `dzlbt02` | 1547 / 1945 / 1391 | AUTHOR COPY | all codes his (dzlbt02 incl. TGR+01..03) | `source/mods_small/<id>` (mod.json + data + compiled: pool.py, review_rows, vgsim read them); art -> backup drive |
| `vintage_bt10`..`vintage_bt14`, `vintage_td10_td11`, `vintage_eb06_eb09`, `vintage_eb07_eb08_td12`, `vintage_eb10`, `vintage_mt01` | ~5 900 | AUTHOR COPY | every code in his package (our PRs) | `source/mods_small/<id>` (mod.json + data + compiled: pool.py, review_rows, vgsim read them); art -> backup drive |
| `vintage_bt15`, `vintage_bt16`, `vintage_fc02` | 865 / 1175 / 589 | AUTHOR COPY | every code his; test_mods also has newer builds (0.1.29 / 0.1.23 / 0.3.29) | `source/mods_small/<id>` (mod.json + data + compiled: pool.py, review_rows, vgsim read them); art -> backup drive |
| `vintage_bt17`, `vintage_eb11`, `vintage_eb12`, `vintage_g_bt01`, `vintage_g_eb01` | 1181 / 283 / 275 / 745 / 255 | REBUILDABLE (already in test_mods) | not his; test_mods has the same codes at a newer version and the 1.8.38-T pack already takes them from there (`VGDD2_ADDON_FROM_TEST_MODS`) | - |
| `vintage_g_td01_td03`, `vintage_g_td04`, `vintage_g_td05` | 378 / 124 / 124 | **ONLY COPY of a shipped build** | not his; NO test_mods copy; add-on SETS reads `mods/<id>` (0.1.2 / 0.1.1 / 0.1.1); rebuildable from `sets/g_td0*` but a rebuild may differ | copy as is to `output/test_mods/<id>` (card fixer owns test_mods: needs its OK) |
| `vintage_g_bt02` | - | DEAD | folder gone from disk; git still tracks 2 files | - |
| `dz_tb_buddyfight` | - | DEAD here (PARKED) | not on disk (parked 2026-11-17 on `B:\Cardfight Vanguard\Buddyfight (parked)`); still named by the presets, both `decklog_import.py`, vgsim `tests/test_buddyfight.py` and engine comments | readers: drop or point at the B: copy |
| `README.md`, `desktop.ini` files | <1 | DEAD | loader docs / Explorer names | - |

`*` REBUILDABLE* = the builder exists but needs `sets/fighters` plus source art on other drives, and nobody has proven a
rebuild equals the current art. Safe default: keep a frozen copy of those lpkg files (fighters + ex_fighters + rp + skins
reverse/lib = ~13 GB) on the backup drive, not in Modding Stuff.

## modloader/ folders

| Folder / file | MB | Label | Why | Where it goes |
|---|---:|---|---|---|
| `native/dd2_modloader.cpp` | <1 | **OUR SOURCE** (reference) | vgsim `carddb.py`, 77 per-set `apply_same_shape.py`, `switch_port/name_parts.py` + `stock_check.py` read it (name-part table) | `Modding Stuff/engine/loader_ref/` |
| `native/retail_fragment_english_all.h` | <1 | **OUR SOURCE** | English retail name parts; vgsim carddb reads it, `make_name_part_english.py` writes it | `engine/loader_ref/` |
| `native/card_text_markup.h` | <1 | **OUR SOURCE** | vgsim `visual.py` reads it | `engine/loader_ref/` |
| `native/donor_bt10_111_engines.h`, `donor_bt10_111_presets.h` | <1 | DEAD (keep in git) | loader pins; written by install_engines | - |
| `native/*` rest (keter_*, daikaiser_*, d_legion_*, build_*.ps1, speed_*) | 9 | DEAD (git keeps them) | Oct 2026 loader research; all git-tracked | - |
| `native/build`, `native/build_control` | 39 | DEAD | build output (gitignored) | - |
| `cache` (overrides, runtime: card_registry.bin, name_parts.tsv, tokens) | 241 | REBUILDABLE only by the loader -> needs NEW SOURCE | 12 live tools read it (list below); after the loader goes nothing can rebuild it | freeze `cache/overrides` + `cache/runtime` into `source/loader_cache_frozen/` until each reader has a new source |
| `presets` (26 presets) | 5779 | DEAD | quick_install output | - |
| `backups` (3 old caches) | 447 | DEAD | | - |
| `Launch-Set-Mods.ps1`, `set_mods.json`, `config.ini`, `skins.txt`, `preset_manifest.json`, `stale_presets.json`, `build_source.json`, `engine_build.json`, `dd2_modloader.log`, `dinput8_test.dll` | <1 | DEAD | loader state; game-root `Start-Set-Mods.cmd` calls Launch-Set-Mods.ps1 (dies too) | - |
| `schema/*.json`, `examples/effects.example.json` | <1 | DEAD (git keeps them) | used only by the loader effects pipeline | - |

## Not in scope (stays)
- `I:\Dear Days 2 Modded\app` (33.8 GB, the workbench game copy's app) is NOT inside mods/ or modloader/, so the junction
  `output/addon/selftest_exe/app` keeps working after the removal. NOT checked: whether that app is still pure retail and
  whether selftest.exe reads app/ at all. The plan's step 8 says "repoint it"; see decision 7.
- `output/test_mods` stays (user).

## Where the new paths would be (proposal, for the commander's OK)
```
Modding Stuff/engine/src/            <- mods/shared/native/donor_bt10_111 (*.c *.h build.bat dinput8.def)   [after 1.8.39-T]
Modding Stuff/engine/loader_ref/     <- modloader/native/dd2_modloader.cpp, retail_fragment_english_all.h, card_text_markup.h
Modding Stuff/source/shared/         <- mods/shared/{data,resources,assets_extra,mod.json}
Modding Stuff/source/fighters/<id>/  <- mods/{fighters,ex_fighters,dd2_rp_fighters,updated_fighters,own_cpu_ai} minus assets.lpkg*
Modding Stuff/source/skins/          <- mods/skins/skins.tsv, skins.json
Modding Stuff/source/loader_cache_frozen/ <- modloader/cache/{overrides,runtime} (frozen; readers move off it one by one)
Modding Stuff/source/mods_small/<id>/ <- every other mod's mod.json + data/ + compiled/ (~30 MB, insurance)
output/test_mods/<id>                <- vintage_g_td01_td03, vintage_g_td04, vintage_g_td05, pr, dzbt12 (exact copies)
backup drive                         <- everything else (art lpkg, presets) until the user says delete
```
One helper `tools/paths.py` (SOURCE, ENGINE_SRC, LOADER_REF, FROZEN_CACHE) so every tool repoints by one import, not 100
hand edits. vgsim (vgsim lead) and the add-on (commander) can import it or copy the constants.

## Decisions needed
1. **User**: the backup drive for the 43 GB (needs >= 44 GB free; 43 GB will not fit the Recycle Bin). Nothing is deleted before your yes.
2. **Commander + card fixer**: copy `vintage_g_td01_td03`, `g_td04`, `g_td05`, `pr`, `dzbt12` as is into `output/test_mods`
   (card fixer owns test_mods), then `make_tester_addon.mod_dir` reads only test_mods (commander's file). Exact copies keep the
   rebuilt add-on byte-equal.
3. **Commander**: `addon_fighters.py` takes the add-on's whole CPU list from `modloader/cache/overrides`. Use the frozen copy
   now, or rebuild the CPU list from `source/shared/resources` + `source/fighters/*` (bigger job)? Also: the add-on imports
   `make_cpu_plate` + `make_custom_fighter` (mine), which read `mods/fighters` + `mods/ex_fighters`; their path move must land
   in the same step as the add-on equality check.
4. **Owner gap**: the per-set scripts in non-G `sets/*/_data` (bt11..bt17, eb06..eb12, fc02, mt01, pr*, collabs, dzbt*) have
   no owner in the plan; G sets = card fixer. Who repoints them? (I can, if the commander says so.)
5. **Commander**: agree the step-3 "no live tool references mods/" grep EXCLUDES the DEAD history scripts listed below
   (adopt_donor_*, renumber_*, old output/addon chain/run scripts, modloader's own scripts) and the `bench_*` copies (private
   stale clones of tools/addon + engine, 528 hits; not repointed).
6. **vgsim lead**: carddb / lua_ai / abilitypool / interp / game_features / gamelog read loader paths (their list below).
7. **Commander**: selftest junction: keep it on the workbench app (works, out of scope), or check what selftest.exe reads
   first and repoint? (Not to `I:\Dear Days 2 Author\app`: that holds the author's patched data.)

## Per-set script templates (sets/*/_data, ~800 files, grouped by template)
| Template | Copies | What it names | Action |
|---|---:|---|---|
| `build_mods.py` | 78 | writes `mods/<MOD_ID>` (older vintage builds) or test_mods (`--test-mods`); 6 also run merge_shared into mods/shared | PATH MOVE: target test_mods only; merge_shared into source/shared |
| `apply_same_shape.py` | 77 | reads `modloader/native/dd2_modloader.cpp`, `mods/*/mod.json`, engine src | PATH MOVE (loader_ref, engine/src, test_mods) |
| `check_refs.py` | 77 | `mods/` scan | PATH MOVE |
| `review_rows.py` | 72 | `mods/<id>/compiled/ability_rows.bin` fallback | PATH MOVE (test_mods) |
| `pool.py` | 71 | `mods/*/data/abilities.json` (encoding pool) | PATH MOVE (test_mods + source/mods_small) |
| `vgsim_checks.py`, `vgsim_coverage.py`, `vgsim_fights.py` | 68 each | `mods/<id>` fallback | PATH MOVE |
| `vgsim_hunt_report.py` | 68 | engine src | PATH MOVE |
| `pack_step.py` | 61 | `mods/shared/resources` | PATH MOVE |
| `quick_fix.py` | 13 | `mods/<id>/mod.json` | PATH MOVE |
| `check_text_rules.py` | 10 | `mods/<id>/compiled/ability_rows.bin` | PATH MOVE |
| `add_shop.py`, `build_mod.py`, `add_collab_rates.py`, `pick_codes.py`, `build_list.py`, `make_specs.py`, `make_contrib.py` | 1-4 | mods/shared, mods/pr, mods/dzbt12 ... | PATH MOVE or DEAD (author's sets) |

## Tool list (tools/**, output/addon, modloader/; generated by a path scan, then classified)
Action: **PATH MOVE** = same data, new folder. **NEW SOURCE** = reads `modloader/cache` (only the loader makes it).
**DEAD** = one-shot history or part of the loader itself: excluded from the step-3 grep, not repointed.
W? = the script writes files somewhere (heuristic; whether into mods/ is checked when it is repointed).
Not counted: prose hits (`mods/all`, `mods/face_down/...`) and the `run_1_8_*_T.ps1` scripts (`$mods` = test_mods).
Other hits: game-root `Start-Set-Mods.cmd` (loader launcher, DEAD); `tools/lane.py` KINDS["engine"] = mods/shared/native
(bench push target, PATH MOVE); `tools/addon/addon_install.py` only checks a folder for `modloader` to refuse a ModLoader
install (keep as a guard); `.claude/launch.json` names no mods/ path; .c/.h/.json under tools: only graphify cache hits.

### Owner: migration lead (127 files)

| Action | File | W? | mods/ or modloader/ paths it names |
|---|---|---|---|
| DEAD (one-shot history) | `tools/install_engine_1_1_6.sh` | R | modloader/native/build_standalone.ps1, modloader/native/donor_bt10_111_engines.h, mods/fighters/native/dinput8_test.dll, mods/shared/native/dinput8_test.dll, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/add_daiyusha_printings.py` | W | modloader/ |
| DEAD (one-shot history) | `tools/mod_pipeline/add_dzbt12_0_1_cards.py` | W | modloader/, mods/shared/resources/table |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_2.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_5.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_5_build.py` | W | mods/dzbt10, mods/pr/data/cards.json |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_6.py` | W | mods/pr |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_8.py` | W | mods/dzbt11, mods/pr |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_0_9.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_11_2_0.py` | W | mods/dzbt11, mods/pr, mods/pr/mod.json |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_1_10.py` | W | modloader/, mods/, mods/shared/resources |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_1_11.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_1_13.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_0_0.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_0_0_build.py` | W | mods/dzbt12, mods/shared/resources/table |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_0_1.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_1_3.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_1_3_cards.py` | W | modloader/, mods/, mods/dzbt10, mods/dzbt11 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_1_4.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_1_4_cards.py` | W | modloader/, mods/, mods/dzbt11, mods/dzbt12 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_bt12_1_7_cards.py` | W | modloader/, mods/, mods/dzbt11, mods/dzbt12 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_dzbt11.py` | W | modloader/Launch-Set-Mods.ps1, modloader/set_mods.json, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02.py` | W | mods/, mods/dzbt12, mods/dzlbt02, mods/pr, mods/pr/mod.json |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_1.py` | W | modloader/, mods/, mods/dzbt09 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_1_1.py` | W | mods/dzlbt02, mods/pr, mods/shared/native |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_2_0.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_3_0.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_3_0_build.py` | W | mods/dzbt12 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_3_1.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/adopt_donor_lbt02_3_2.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/convert_dzbt12_ids.py` | W | mods/, mods/**/*.bla, mods/dzbt12, mods/dzbt12/data/cards.json, mods/fighters, mods/updated_fighters |
| DEAD (one-shot history) | `tools/mod_pipeline/finish_bt11_pack.sh` | R | modloader/native/donor_bt10_111_engines.h, mods/fighters/native/dinput8_test.dll, mods/shared/native/dinput8_test.dll, mods/shared/native/donor_bt10_111, mods/vintage_bt11 |
| DEAD (one-shot history) | `tools/mod_pipeline/fix_raging_strike_type27.py` | W | mods/dzbt12 |
| DEAD (one-shot history) | `tools/mod_pipeline/make_upstream_bt14.py` | W | mods/, mods/shared, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/make_upstream_bt15.py` | W | mods/vintage_bt15/mod.json |
| DEAD (one-shot history) | `tools/mod_pipeline/make_upstream_bt16.py` | W | mods/shared, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/make_upstream_eb10.py` | W | mods/shared |
| DEAD (one-shot history) | `tools/mod_pipeline/make_upstream_fc02.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/match_donor_numbers.py` | W | mods/, mods/dzbt12, mods/shared/native/donor_bt10_111, mods/shared/resources |
| DEAD (one-shot history) | `tools/mod_pipeline/rebuild_dzbt12.sh` | W | mods/dzbt12, mods/dzbt12/mod.json, mods/dzbt12/shared_updates |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_author_227.py` | W | mods/, mods/**/*.bla, mods/ex_fighters, mods/fighters, mods/shared/native/donor_bt10_111, mods/updated_fighters |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_author_230.py` | W | mods/, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_cond_1013.py` | W | mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_fc02_dzbt12.py` | W | mods/, mods/fighters/data/characters.json, mods/shared/native/donor_bt10_111, mods/shared/resources, mods/shared/resources/table, mods/updated_fighters/data/recipes.json |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_parts_lbt02.py` | W | mods/ |
| DEAD (one-shot history) | `tools/mod_pipeline/renumber_recipe.py` | W | mods/shared/resources |
| DEAD with the loader | `tools/apply_token_rows.py` | W | modloader/, modloader/cache, modloader/presets/*/cache, mods/ |
| DEAD with the loader | `tools/install_presets.ps1` | W | modloader/, modloader/presets |
| DEAD with the loader | `tools/mod_pipeline/build_presets.py` | W | modloader/, modloader/Launch-Set-Mods.ps1, modloader/cache, modloader/cache/runtime, modloader/cache/runtime/tokens, modloader/presets, mods/, mods/ex_fighters, mods/shared/data/lobby_tag.txt, mods/skins/active, mods/ski |
| DEAD with the loader | `tools/mod_pipeline/check_refs_all.py` | R | modloader/set_mods.json, mods/, mods/shared/resources |
| DEAD with the loader | `tools/mod_pipeline/grant_free_cards.py` | W | modloader/set_mods.json, mods/, mods/*/data/cards.json |
| DEAD with the loader | `tools/mod_pipeline/preset_data.py` | R | mods/, mods/own_cpu_ai/data/own_ai.json, mods/own_cpu_ai/resources, mods/updated_fighters/resources |
| DEAD with the loader | `tools/mod_pipeline/quick_install.py` | W | modloader/, modloader/presets, modloader/stale_presets.json |
| DEAD with the loader | `tools/mod_pipeline/unlock_all_cards.py` | W | modloader/cache/runtime/card_registry.bin |
| DEAD with the loader | `tools/preset_progress.pyw` | R | modloader/, modloader/presets, modloader/presets.new, mods/ |
| NEW SOURCE (reads modloader/cache or native) | `tools/deck_import/decklog_import.py` | W | modloader/cache/runtime/card_registry.bin, mods/, mods/dz_tb_buddyfight |
| NEW SOURCE (reads modloader/cache or native) | `tools/make_fighter_deck_sheet.py` | W | modloader/cache/overrides |
| NEW SOURCE (reads modloader/cache or native) | `tools/mod_pipeline/make_ai_cards.py` | W | modloader/cache/runtime |
| NEW SOURCE (reads modloader/cache or native) | `tools/mod_pipeline/make_tristen_ai.py` | W | modloader/cache/overrides/lua |
| NEW SOURCE (reads modloader/cache or native) | `tools/mod_pipeline/make_upstream_fan_cpus.py` | R | modloader/cache/overrides |
| NEW SOURCE (reads modloader/cache or native) | `tools/re/cpu_deck_check.py` | W | modloader/cache/runtime/card_registry.bin, mods/*/data/abilities.json, mods/shared/resources, mods/shared/resources/table |
| NEW SOURCE (reads modloader/cache or native) | `tools/super_deck_builder/decklog_import.py` | W | modloader/cache/runtime/card_registry.bin, mods/ |
| NEW SOURCE (reads modloader/cache or native) | `tools/switch_port/name_parts.py` | R | modloader/cache/runtime/name_parts.tsv, modloader/native/dd2_modloader.cpp, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/backup/push_pre_alpha.py` | R | modloader/backups, modloader/cache, modloader/presets, mods/shared, mods/skins |
| PATH MOVE | `tools/lane.py` | W | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/lookup_card_names.py` | W | mods/ |
| PATH MOVE | `tools/make_mod_part_jp.py` | W | mods/, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/make_name_part_english.py` | W | modloader/native/retail_fragment_english_all.h, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/add_cpu_chrono.py` | W | mods/fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_deck.py` | W | mods/, mods/fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_hao.py` | W | mods/dd2_rp_fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_harvey.py` | W | mods/dd2_rp_fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_kai_reverse.py` | W | mods/fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_matt.py` | W | mods/dd2_rp_fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_cpu_tristen.py` | W | mods/dd2_rp_fighters/resources/table, mods/shared/resources/table |
| PATH MOVE | `tools/mod_pipeline/add_deck.py` | W | mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/add_pack.py` | W | mods/, mods/<mod>/data/cards.json, mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/add_shop_tab.py` | W | mods/shared/assets.lpkg, mods/shared/assets_extra |
| PATH MOVE | `tools/mod_pipeline/ai_debug.py` | W | mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/ai_training.py` | W | mods/shared/resources/lua |
| PATH MOVE | `tools/mod_pipeline/build_engines.ps1` | R | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/build_ex_fighters.py` | W | mods/, mods/ex_fighters/fanchars.txt |
| PATH MOVE | `tools/mod_pipeline/build_fight_badges.py` | W | mods/shared, mods/shared/resources/ui |
| PATH MOVE | `tools/mod_pipeline/build_rp_fighters.py` | R | mods/dd2_rp_fighters, mods/fighters |
| PATH MOVE | `tools/mod_pipeline/build_skins.py` | W | modloader/Launch-Set-Mods.ps1, modloader/skins.txt, mods/dd2_rp_fighters/data/characters.json, mods/ex_fighters, mods/ex_fighters/assets.lpkg, mods/ex_fighters/assets.lpkg.skins, mods/fighters/assets.lpkg, mods/fighters/ |
| PATH MOVE | `tools/mod_pipeline/build_text_fixes.py` | W | mods/, mods/shared/data/text_fixes.json, mods/shared/resources, mods/shared/resources/<path>. |
| PATH MOVE | `tools/mod_pipeline/build_text_icons.py` | W | mods/shared/data/vintage_flags.tpc, mods/shared/resources/ui |
| PATH MOVE | `tools/mod_pipeline/check_name_parts.py` | R | mods/, mods/*, mods/<id>/data/cards.json, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/compare_donor_package.py` | W | mods/, mods/<id> |
| PATH MOVE | `tools/mod_pipeline/g_ids_free.py` | R | mods/, mods/* |
| PATH MOVE | `tools/mod_pipeline/g_new_parts.py` | W | mods/ |
| PATH MOVE | `tools/mod_pipeline/gen_legion_ids.py` | W | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/install_engines.py` | W | modloader/native/donor_bt10_111_engines.h, mods/, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/make_ai_table.py` | W | mods/, mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/make_contrib_vintage.py` | W | mods/, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/mod_pipeline/make_cpu_art.py` | R | mods/fighters, mods/fighters/assets.lpkg |
| PATH MOVE | `tools/mod_pipeline/make_cpu_plate.py` | W | mods/ex_fighters, mods/fighters/data/characters.json, mods/fighters/resources |
| PATH MOVE | `tools/mod_pipeline/make_custom_fighter.py` | W | mods/, mods/<mod>, mods/fighters, mods/fighters/mod.json, mods/fighters/resources |
| PATH MOVE | `tools/mod_pipeline/make_mod.py` | W | mods/<id>, mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/make_shared_assets.py` | R | mods/shared, mods/shared/assets.lpkg, mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/make_updated_fighters.py` | W | modloader/cache/overrides/table, mods/, mods/own_cpu_ai/data/own_ai.json, mods/own_cpu_ai/resources/lua, mods/shared/resources/table, mods/updated_fighters, mods/updated_fighters/data/versions.json |
| PATH MOVE | `tools/mod_pipeline/make_upstream_cpus.py` | W | mods/own_cpu_ai/resources/lua, mods/shared/resources/lua |
| PATH MOVE | `tools/mod_pipeline/merge_shared.py` | W | mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/own_ai.py` | W | mods/own_cpu_ai, mods/shared/resources/lua |
| PATH MOVE | `tools/mod_pipeline/patch_fighter_ui.py` | W | mods/ex_fighters, mods/ex_fighters/assets.lpkg.0 |
| PATH MOVE | `tools/mod_pipeline/patch_rows.py` | W | mods/ |
| PATH MOVE | `tools/mod_pipeline/relip_fighters.py` | W | mods/, mods/dd2_rp_fighters, mods/fighters |
| PATH MOVE | `tools/mod_pipeline/remove_custom_fighter.py` | W | mods/fighters |
| PATH MOVE | `tools/mod_pipeline/replace_mod_rows.py` | W | mods/ |
| PATH MOVE | `tools/mod_pipeline/replace_pack_art.py` | R | mods/, mods/<mod>/assets.lpkg |
| PATH MOVE | `tools/mod_pipeline/run_set.py` | W | mods/, mods/<m> |
| PATH MOVE | `tools/mod_pipeline/shop_texts.py` | W | mods/shared/data/shop_texts.json, mods/shared/resources |
| PATH MOVE | `tools/mod_pipeline/splice_card_rows.py` | W | mods/, mods/*/data/cards.json |
| PATH MOVE | `tools/mod_pipeline/update_fighters.py` | W | mods/fighters |
| PATH MOVE | `tools/mod_pipeline/vintage_cpu_easy.py` | W | mods/fighters, mods/fighters/resources/table |
| PATH MOVE | `tools/re/check_updated_fighters_ai.py` | R | mods/updated_fighters |
| PATH MOVE | `tools/switch_port/bake.py` | W | mods/, mods/shared/resources, mods/vintage_* |
| PATH MOVE | `tools/switch_port/dd1music.py` | W | mods/shared/assets_extra/sound |
| PATH MOVE | `tools/switch_port/fighters.py` | R | mods/*/compiled/card_rows.bin, mods/fighters, mods/shared/resources |
| NEW SOURCE (reads modloader/set_mods.json, dies with the loader) | `tools/switch_port/stock_check.py` | W | modloader/native/dd2_modloader.cpp, modloader/set_mods.json, mods/, mods/*/mod.json |
| PATH MOVE | `tools/vcc/frieren_clean_faces.py` | W | mods/dzbt11/data/cards.json |
| PATH MOVE | `tools/vcc/make_vcc_cards.py` | W | mods/, mods/pr |
| PATH MOVE | `tools/vcc/patch_mod_faces.py` | W | mods/ |
| PATH MOVE | `tools/vcc/render_landscape.py` | W | mods/ |
| PATH MOVE | `tools/vgsim_std/todo.py` | W | mods/ |
| PATH MOVE | `tools/vgsim_studio/studio_server.py` | W | mods/, mods/fighters/native/vgdd2_engine.log, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/voices/unit_ride_lines.py` | W | mods/fighters |

### Owner: commander (26 files)

| Action | File | W? | mods/ or modloader/ paths it names |
|---|---|---|---|
| DEAD (old pack script) | `output/addon/build_updated_fighters_1_7.ps1` | W | mods/updated_fighters, mods/updated_fighters/* |
| DEAD (old pack script) | `output/addon/build_updated_fighters_2_2_1.ps1` | W | mods/updated_fighters, mods/updated_fighters/* |
| DEAD (old pack script) | `output/addon/donor223_jobs.ps1` | W | mods/<id>/assets.lpkg.0, mods/updated_fighters, mods/updated_fighters/resources/lua |
| DEAD (old pack script) | `output/addon/install_loader_donor223.ps1` | W | modloader/cache/overrides/lua, mods/updated_fighters, mods/vintage_eb10, mods/vintage_eb10/mod.json |
| DEAD (old pack script) | `output/addon/rebuild_1_8_28_sets.py` | W | mods/, mods/<mod> |
| DEAD (one-shot history) | `output/addon/renumber_227_chain.ps1` | W | mods/*/data/cards.json, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `output/addon/renumber_227_finish.ps1` | W | mods/vintage_fc02, mods/vintage_g_bt01/data/cards.json, mods/vintage_g_td01_td03/data/cards.json, mods/vintage_g_td04/data/cards.json, mods/vintage_g_td05/data/cards.json |
| DEAD (one-shot history) | `output/addon/renumber_227_resume.ps1` | W | mods/*/data/cards.json |
| DEAD (one-shot history) | `output/addon/renumber_230_chain.ps1` | W | mods/*/data/cards.json, mods/shared/native/donor_bt10_111 |
| DEAD (one-shot history) | `output/addon/renumber_230fix_chain.ps1` | W | mods/*/data/cards.json, mods/shared/native/donor_bt10_111, mods/vintage_g_eb01/mod.json |
| NEW SOURCE (reads modloader/cache or native) | `tools/addon/addon_fighters.py` | W | modloader/cache, modloader/cache/overrides, mods/dd2_rp_fighters/data/characters.json, mods/own_cpu_ai, mods/own_cpu_ai/resources/lua, mods/shared/resources, mods/skins/skins.tsv, mods/updated_fighters/data/versions.json |
| PATH MOVE | `tools/addon/addon_gpieces.py` | W | mods/shared/native/donor_bt10_111 |
| KEEP (guard: refuses a folder that has modloader/) | `tools/addon/addon_install.py` | W | modloader/ |
| PATH MOVE | `tools/addon/make_addon_engine.py` | W | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/addon/make_tester_addon.py` | W | mods/, mods/<mod>, mods/dzbt12, mods/shared, mods/shared/data/text_fixes.json, mods/shared/resources, mods/shared/resources/ui |
| PATH MOVE | `tools/addon/stage_legion_heart.py` | W | mods/, mods/<id> |
| false hit ($mods = test_mods) | `output/addon/run_1_8_29_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_30_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_31_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_32_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_33_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_34_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_35_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_36_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_37_T.ps1` | R | mods/$m/mod.json |
| false hit ($mods = test_mods) | `output/addon/run_1_8_38_T.ps1` | R | mods/$m/mod.json |

### Owner: vgsim lead (22 files)

| Action | File | W? | mods/ or modloader/ paths it names |
|---|---|---|---|
| NEW SOURCE (reads modloader/cache or native) | `tools/vgsim/abilitypool.py` | R | modloader/cache/runtime/tokens |
| NEW SOURCE (reads modloader/cache or native) | `tools/vgsim/carddb.py` | W | modloader/cache/overrides, modloader/cache/overrides/table, modloader/cache/runtime, modloader/cache/runtime/card_registry.bin, modloader/native/dd2_modloader.cpp, modloader/native/retail_fragment_english_all.h, mods/, m |
| NEW SOURCE (reads modloader/cache or native) | `tools/vgsim/lua_ai.py` | W | modloader/cache |
| PATH MOVE | `tools/vgsim/art.py` | W | mods/<id>/assets.lpkg |
| PATH MOVE | `tools/vgsim/audit.py` | W | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/vgsim/autoplay.py` | W | mods/fighters/native/vgdd2_engine.log |
| PATH MOVE | `tools/vgsim/bt16_mirror.py` | R | mods/shared/native/donor_bt10_111, mods/vintage_bt16 |
| PATH MOVE | `tools/vgsim/bugreport.py` | W | mods/<id> |
| PATH MOVE | `tools/vgsim/codebook.py` | R | mods/ |
| PATH MOVE | `tools/vgsim/engine.py` | W | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/vgsim/game_features.py` | R | mods/fighters/native/dinput8_test.dll, mods/shared/native/dinput8_test.dll |
| PATH MOVE | `tools/vgsim/gamelog.py` | R | mods/fighters/native/vgdd2_engine.log |
| PATH MOVE | `tools/vgsim/hunt.py` | W | mods/, mods/<id>/data/cards.json |
| PATH MOVE | `tools/vgsim/interp.py` | W | mods/shared/native/dinput8_test.dll |
| PATH MOVE | `tools/vgsim/shapes.py` | R | mods/vintage_bt16/data/cards.json |
| PATH MOVE | `tools/vgsim/tests/test_buddyfight.py` | W | mods/, mods/dz_tb_buddyfight, mods/shared/resources |
| PATH MOVE | `tools/vgsim/tests/test_engine_parity_20261121.py` | R | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/vgsim/tests/test_fc02_new.py` | W | mods/vintage_fc02 |
| PATH MOVE | `tools/vgsim/tests/test_number_clash_20261127.py` | R | mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/vgsim/tests/test_number_clash_author_20261127.py` | R | mods/, mods/shared/native/donor_bt10_111 |
| PATH MOVE | `tools/vgsim/textcheck.py` | W | mods/<id>/data/cards.json |
| PATH MOVE | `tools/vgsim/visual.py` | R | modloader/native/card_text_markup.h |

### Owner: - (13 files)

| Action | File | W? | mods/ or modloader/ paths it names |
|---|---|---|---|
| DEAD with the loader | `modloader/Launch-Set-Mods.ps1` | W | modloader/skins.txt, mods/, mods/skins, mods/skins/skins.json |
| DEAD with the loader | `modloader/native/build_d_legion_pair_test.ps1` | R | mods/dzbt09/native/d_legion |
| DEAD with the loader | `modloader/native/build_daikaiser_attack_stage.ps1` | W | modloader/cache, modloader/config.ini, mods/dzbt09/native/d_legion, mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_daikaiser_persona_state_test.ps1` | R | mods/dzbt09/native/d_legion |
| DEAD with the loader | `modloader/native/build_daikaiser_stage.ps1` | W | modloader/cache, modloader/config.ini, mods/dzbt09/native/d_legion, mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_donor_v17_modloader_bridge.ps1` | R | mods/dzbt09/native/d_legion, mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_donor_v20_modloader_bridge.ps1` | R | mods/dzbt09/native/d_legion, mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_fighters_engine.ps1` | W | mods/fighters/native/dinput8_test.dll, mods/shared/native/dinput8_test.dll, mods/shared/native/donor_bt10_111 |
| DEAD with the loader | `modloader/native/build_keter_ezel_ride_stage.ps1` | R | mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_keter_job11_stage.ps1` | R | mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_keter_job4_stage.ps1` | R | mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
| DEAD with the loader | `modloader/native/build_soul_to_drop_ledger_test.ps1` | R | mods/dzbt09/native/d_legion |
| DEAD with the loader | `modloader/native/build_standalone.ps1` | R | mods/dzbt09/native/d_legion, mods/dzbt09/native/mental_pollution, mods/dzbt09/native/soul_to_drop |
