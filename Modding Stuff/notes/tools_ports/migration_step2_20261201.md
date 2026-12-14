# Migration step 2 (2026-12-01, migration lead): copy done, repoint ready, cut-over at the engine freeze

Inventory + labels: `migration_inventory_20261201.md`. Commander GO 2026-12-01 (user yes): COPY only, originals stay.

## Done
- **Copied** (originals untouched) by `tools/migrate/copy_sources.py copy`: 776 files, check = 0 different (check also lists files a copy has that the
  original lost, e.g. after remove_custom_fighter: proven with a probe file).
  - `Modding Stuff/source/mods/<id>`: the SAME shape as `mods/<id>` (changed from the inventory's source/shared +
    source/fighters split: one root = every tool repoints by changing only its root, sub-paths stay).
    - full: shared (minus native/, assets.lpkg*, .tmp), fighters (minus native/ logs), ex_fighters, dd2_rp_fighters,
      updated_fighters, own_cpu_ai, skins (minus active/). Fighter + skin art is copied too (~12 GB on I:) so the
      art builders keep working; git-ignored.
    - small (mod.json + data + compiled, NO art): the 19 author copies + pr, dzbt12, vintage_g_td01_td03/04/05 +
      the older builds of vintage_bt17/eb11/eb12/g_bt01/g_eb01, so `mods/*` scanners (make_mod_part_jp writes
      name_part_mod_jp.h from them!) read exactly today's inputs.
    - Lookup order stays today's: tools that try `mods/<set>` before test_mods keep doing so (bt15/bt16/fc02 are
      older in mods/ today too). Making sets test_mods-first is a behaviour change -> goes with decisions 2 / 4.
    - Parity proof: `*/mod.json`, `*/data/{cards,abilities}.json`, `*/compiled/{card,ability}_rows.bin` under mods/ and
      source/mods = the same 151 paths (diff empty).
    - After the cut-over, set writers (patch_rows, replace_mod_rows, build_text_fixes 64) write into these copies as
      they write into mods/ today: the source/mods set folders are NOT pristine author copies from then on.
  - `Modding Stuff/source/loader_cache_frozen/` <- modloader/cache/{overrides,runtime,runtime.bin,runtime.json} (git-ignored).
  - `Modding Stuff/engine/loader_ref/` <- dd2_modloader.cpp, retail_fragment_english_all.h, card_text_markup.h.
  - Manifest (path, size, sha256; '-' for files > 64 MB = size + mtime): `migration_manifest_20261201.tsv`.
  - `.gitignore`: 5 lines for source/mods art, skin packages, loader_cache_frozen.
- **NOT copied yet**: the engine (`mods/shared/native/donor_bt10_111`): the card fixer still edits it; a copy now would go
  stale. Safety copy already in `output/backups/engine_src_mods_shared_native_20261201`. Copied at the freeze.
- **Repoint prepared, NOT applied**: `tools/migrate/repoint.py`
  - `data`: 46 of my tools, 82 lines, `mods/` root -> `Modding Stuff/source/mods` (lines naming native skipped).
    Dry run compiles. Left out on purpose: vcc/*, switch_port/bake.py, replace_pack_art.py (card ART in mods/<set>;
    source/mods has no set art -> they follow decision 2, test_mods). install_engines.py dies with the loader.
  - `engine`: 7 tools, 10 lines, `mods/shared/native/donor_bt10_111` -> `Modding Stuff/engine/src` (lane.py KINDS,
    build_engines.ps1, make_name_part_english, make_mod_part_jp, check_name_parts, gen_legion_ids, make_contrib_vintage,
    studio_server).

## Why not switched today (proposal sent to the commander)
My writers (add_deck, add_pack, merge_shared, add_cpu_*, build_text_fixes, shop_texts, make_custom_fighter / make_cpu_plate)
write mods/shared + mods/*fighters*; their readers are the add-on (commander), vgsim (vgsim lead) and the set builds
(merge_shared). Flipping only the writers = their next write misses 1.8.39-T silently.

**Cut-over (one step, after 1.8.39-T is packed = engine freeze):**
1. `copy_sources.py copy --engine` (re-sync + engine src -> `engine/src`) + `copy_sources.py check --engine` = 0 different.
   push_pre_alpha.py: add `Modding Stuff/source/` to INCLUDE_DIRS with the mirrored excludes (source/mods/dz*, /shared/,
   /skins/, loader_cache_frozen, author copies collabs/customs/vintage_*); NOT engine/ (his code). Today source/ is
   outside its allowlist, so nothing new goes up.
2. `repoint.py data --apply` + `repoint.py engine --apply` (mine); commander applies the add-on diff below; vgsim lead its own.
3. Proofs: grep (no live tool names mods/ or modloader/, DEAD list excluded), add-on rebuilt = current, engine self test
   0 failed, vgsim suite passes.

## The 12 modloader/cache readers: proposed new source (commander 2026-12-01: frozen copy now for all; new sources later)
The loader made `cache/` = retail + author + our mods merged. On the author way the same merged state is the archive of the
PLAY install `I:\Dear Days 2 Author` (author package + our add-on installed). A reader already exists:
`vgsim/carddb.build_super_db(AUTHOR_GAME, "author")` / `re/cpu_deck_check.load_pool()` (donor modtool, archive read-only,
temp home).

| Reader | Reads | Proposal |
|---|---|---|
| deck_import/decklog_import.py, super_deck_builder/decklog_import.py | runtime/card_registry.bin (code -> id) | author play-install archive via the carddb author pool; interim frozen |
| re/cpu_deck_check.py, mod_pipeline/make_ai_cards.py | runtime/card_registry.bin (+ runtime rows) | same |
| make_fighter_deck_sheet.py, make_upstream_fan_cpus.py, make_updated_fighters.py (LIVE_ACH) | overrides/table (deck_recipe, achievement) | tables from the play-install archive; interim frozen |
| mod_pipeline/make_tristen_ai.py | overrides/lua/fight_ai (what the add-on ships) | its own `--author` install compare already exists: point LIVE_AI at the add-on's output instead; interim frozen |
| switch_port/name_parts.py | runtime/name_parts.tsv + dd2_modloader.cpp | frozen + engine/loader_ref (Switch port is parked; nothing newer is needed) |
| addon/addon_fighters.py (commander) | overrides (whole CPU list) | commander's call (inventory decision 3): frozen now, or from the play-install archive |
| vgsim carddb / lua_ai / abilitypool (vgsim lead) | runtime, overrides, tokens | vgsim lead already moving them to the author archive (msg 2026-12-01) |

**Commander OK 2026-12-01**: interim = frozen for all, switched by `repoint.py data` at the cut-over (8 more of my
tools added: the 7 above + switch_port/name_parts; data tools now 54 of 56 files, all compile, no `modloader` left).
NEXT (after the cut-over, separate job): play-install archive for decklog_import x2, cpu_deck_check, make_ai_cards
and the table readers; make_tristen_ai -> the add-on's output; switch_port stays frozen; addon_fighters frozen
(commander); vgsim readers = vgsim lead. decklog_import `--game OTHER` then looks under OTHER\Modding Stuff (missing,
as modloader/ was missing there before).
Interim for every row: `source/loader_cache_frozen/<same subpath>` (frozen 2026-12-01; new cards/recipes after that are
missing there; that is the reason to move off it).

## Diffs for the owners (dry run of the same rules; apply at the cut-over)
**Commander, tools/addon:**
- data (11 lines): make_tester_addon 540 / 566 / 727 / 1048 / 1057, addon_fighters 48 / 222 / 355 / 584 / 592,
  stage_legion_heart 47: `GAME / "mods"` -> `GAME / "Modding Stuff" / "source" / "mods"`.
  **EXCEPT make_tester_addon 540 (`mod_dir`) and stage_legion_heart 47**: those read a SET's art (pr, dzbt12,
  vintage_g_td0*); source/mods keeps no set art -> point them at `output/test_mods` only, after decision 2 copies the
  5 sets there.
- engine (2 lines, at the freeze): addon_gpieces 411 geb01.c, make_addon_engine 56 OURS -> `Modding Stuff/engine/src`.
- addon_fighters 47 `LIVE = GAME / "modloader" / "cache"`: see the cache table.

**vgsim lead, tools/vgsim:** root rule `mods/` -> `Modding Stuff/source/mods`, engine -> `Modding Stuff/engine/src`.
Caught by the regex: hunt 31, tests/test_buddyfight 874 / 878, audit 24, engine 64, tests/test_engine_parity 24,
test_number_clash(_author) 13 / 14. Not caught (other spellings, check by hand): codebook, bugreport, textcheck, art,
shapes, tests/test_fc02_new, carddb, visual (-> engine/loader_ref/card_text_markup.h). Answers already sent: name-part
headers -> engine/src at the freeze; dd2_modloader.cpp / dinput8_test.dll / deck_recipe -> drop OK.

## Commander decisions (2026-12-01, after the plan OK)
- **2 done**: vintage_g_td01_td03, g_td04, g_td05, pr, dzbt12 copied AS IS into `output/test_mods/<id>` (new folder
  names only; desktop.ini skipped) by copy_sources.py; check covers them (812 files, 0 different). The commander
  changes make_tester_addon.mod_dir to test_mods-only at the flip.
- **3**: addon_fighters uses `source/loader_cache_frozen` now; rebuilding the CPU list from sources = later job.
- **4**: I repoint the per-set scripts. `repoint.py data|engine --group sets` (non-G) and `--group gsets` (G, ONLY at
  the freeze AND after the card fixer says its builds are idle). Dry run:
  | group | data pass | engine pass |
  |---|---|---|
  | tools (mine) | 54 of 56 files (incl. the frozen-cache readers) | 9 of 9 |
  | sets (non-G) | 112 of 196 files, 161 lines | 29 files |
  | gsets (G) | 294 of 807 files, 524 lines | 116 files |
  Both passes together: every rewritten .py compiles, and no line still names mods/ or modloader/ (residual scan).
  The data pass also sends `modloader/native/{dd2_modloader.cpp, retail_fragment_english_all.h, card_text_markup.h}`
  to `engine/loader_ref` (77 apply_same_shape.py). Behaviour kept: `build_mods.py --to-mods` then writes source/mods,
  and the "a test build must not sit in mods/" guard checks source/mods.
- **5**: the final grep excludes the DEAD history scripts (inventory tables: adopt_donor_*, renumber_*, old
  output/addon chain / run scripts, modloader's own scripts, install_engine_1_1_6.sh, finish_bt11_pack.sh ...) and the
  bench_* copies; the proof note will list every exclusion.
- **7**: selftest junction `output/addon/selftest_exe/app` stays on the workbench app `I:\Dear Days 2 Modded\app`
  (not part of mods/ or modloader/).
- **1**: backup drive: asked of the user at removal time, not now.

## Still open
- The cut-over itself: waits for the commander's "1.8.39-T is packed" (+ the card fixer's "builds idle" for gsets).
- Nothing is deleted or moved before the user's yes (step 4).
