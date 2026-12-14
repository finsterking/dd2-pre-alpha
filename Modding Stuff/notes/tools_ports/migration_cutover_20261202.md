# Migration cut-over (2026-12-02 night, migration lead): mods/ + modloader/ -> Modding Stuff, DONE

Commander's go: "1.8.39-T packed" (installed on I:, engine vt101 64047CD7...5916). The plan is `migration_step2_20261201.md`.
Nothing was moved out of or deleted from mods/ or modloader/: that removal needs the user's yes and a backup drive.
Nothing committed, nothing sent outward (push_pre_alpha only dry-run).

## What was done
1. **Re-sync**: `copy_sources.py check --engine` before: only the 139 engine files differed (not copied yet). No other
   copied mods/ file changed tonight and none had gone missing. `copy --engine` then `check --engine`: **951 files, 0 different**.
   `Modding Stuff/engine/src` = mods/shared/native/donor_bt10_111 (139 files, no subfolders, .lib / .exp = build output, skipped).
2. **Snapshot for rollback** (git can't be used: the card fixer has uncommitted edits in the same tree): all 538 files the repoint
   changes, as they were before, in `H:\claude\claude\f8bf8e44a78c3aa1\03067b41-466d-49fb-a8a9-5b4644c46e03\scratchpad\cutover\snapshot\`
   (paths relative to Modding Stuff). Copy them back to undo.
3. **Repoint applied** (`tools/migrate/repoint.py`):
   | group | data pass | engine pass |
   |---|---|---|
   | tools (mine) | 54 of 56 | 9 of 9 |
   | sets (non-G) | 112 of 196 | 29 |
   | gsets (G; card fixer said idle 00:17 and holds writes) | 294 of 807 | 116 |
   | tools/addon (commander's go "flip everything") | 5 files: make_tester_addon, addon_fighters, addon_gpieces, make_addon_engine, stage_legion_heart | |
   The card fixer's uncommitted G files (6 hand_encodings.py, 63 card JSONs, g_era_add_choices_20261201.py) are not touched.
   Fixed by hand, the rules missed them: deck_import + super_deck_builder decklog_import `game / "mods"` (game is a variable),
   switch_port/name_parts.py (an engine path on a line the data pass skips).
4. **Change from the approved plan**: make_tester_addon `mod_dir` + stage_legion_heart got the plain root swap, NOT
   "test_mods only". mod_dir's 4 callers read only mod.json, compiled/ability_rows.bin and data/cards.json (no set art), and
   source/mods holds those for all 36 mods (`*/mod.json` lists identical). test_mods-only would have broken every set that
   exists only in mods/ (vintage_bt10-14, eb06-10, mt01, collabs, customs, dz*). The builds below prove the plain swap.
5. **push_pre_alpha.py**: `Modding Stuff/source/` added to INCLUDE_DIRS, with the mods/ rules mirrored (source/mods/dz*,
   /shared/, /skins/, loader_cache_frozen out; engine/ stays out). Dry run: 90 source/ files from the same 29 mods as its
   118 mods/ files.
6. **vgsim**: the vgsim lead got "flip now" after the engine copy (its name-part constant + root swap); its suite result: see Proof.
7. **selftest_exe app junction: kept** (decision 7). Its target `I:\Dear Days 2 Modded\app` is not part of mods/ or modloader/.
   Switching it to the author install is a different test target, not a path move: the author's VGDD2.exe is 6CE57A23... and the
   workbench exe that selftest_exe copies is 9011780B.... If wanted, that is a separate change.

## Proof
- **Add-on equality**: 1.8.39-T built twice into scratch (VGDD2_ADDON_OUT, same env as build_1_8_39.ps1 "pack tristen"):
  A before the repoint, B after it. **Vintage add-on 8226 / 8226 files, 0 different; RP DLC 17 / 17, 0 different; zip members
  0 different.** (A / B had no C3_READY; the full selection is the C3B row below.)
- **Full selection vs the shipped pack**: C3B = B + run_1_8_39_T.ps1's C3_READY (21 sets), compared with
  Tester Pack\Tristen's Install\VGDD2-Vintage-Addon-1.8.39-T: **12862 / 12862 files, 0 different; RP DLC 17 / 17, 0
  different** (sha256 per file). The new paths rebuild the shipped 1.8.39-T byte for byte.
- **Engine**: make_addon_engine from `Modding Stuff/engine/src` (tristen, GFIX=1) = **sha1 64047CD7E297495871447E47B6A64D7075515916,
  byte-identical to the shipped vt101**. Self test **0 failed**; the shipped vt101 through the same selftest_exe copy: 0 failed (control).
- **vgsim suite** (vgsim lead, after its flip, from its transcript): 1073 tests, **6 failed = the same 6 as before the move**
  (4 look for old engine build folders, the coverage check, the FC02 Ciao test); bug tests 13 / 13 green. vgsim now uses
  `I:\Dear Days 2 Author\dinput8.dll` as its engine (VGSIM_ENGINE_DLL overrides); its first run had 22 failures until that switch.
- **Shared name-part checker** (mod_pipeline/check_name_parts.py, used by vgsim): old paths (snapshot copy) and new paths both
  **0 findings**.
- **Final grep** (`.py/.ps1/.sh/.cmd` under tools/ and sets/, comments skipped): every .py compiles; 81 files still name mods/
  or modloader/ (84 before the 3 hand fixes). None is a live path on the author way (each one sorted below, script
  `scratchpad\cutover\final_grep.py`):
  - DEAD history (one-off adoptions / renumbers / old upstream PR builders): adopt_donor_* (24), renumber_* (6),
    make_upstream_bt14/15/16/fc02, match_donor_numbers, convert_dzbt12_ids, fix_raging_strike_type27, add_daiyusha_printings,
    add_dzbt12_0_1_cards, rebuild_dzbt12.sh, finish_bt11_pack.sh, install_engine_1_1_6.sh.
  - ModLoader-only tools (they die with the loader): build_presets, quick_install, preset_data, install_engines, apply_token_rows,
    check_refs_all, grant_free_cards, install_presets.ps1, make_name_part_english (writes modloader/native/retail_fragment_english_all.h).
  - Text only (docstrings / prints / dict keys): make_tester_addon 547, addon_fighters 11, make_ai_cards 4, cpu_deck_check 3,
    unlock_all_cards 1, build_skins, make_shared_assets 51, studio_server 591, sets bt16/bt17/eb11/eb12/fc02 build_mods.py line 6.
  - On purpose: addon_install.py (finds a ModLoader game in the user's folders), make_addon_engine 1223 (rewrites the author's
    skins path strings), tools/migrate (the copy tool itself).
  - vgsim (vgsim lead's): only word matches (`--todo mods`, slot "mods") + carddb docstring; its paths are already swapped.
  - **Still reading mods/<set> ART, left on purpose (step-2 note)**: vcc/* (4), switch_port/bake.py, mod_pipeline/replace_pack_art.py.
    source/mods keeps no set art, so these break when mods/ is removed: point them at output/test_mods (or the set's
    art folder) before step 4. switch_port/stock_check.py (parked Switch port) also reads modloader/set_mods.json.

## Step 4: removal (user yes 2026-12-02 morning: "yes backup drive is B://")
- Before it: the 6 set-art readers repointed (art packages -> `output/test_mods/<set>`: make_vcc_cards, patch_mod_faces,
  replace_pack_art, bake's vintage_* art; card data / shared -> `source/mods`: render_landscape, frieren_clean_faces, bake's
  shared/resources). Old copies of those 6 files: `scratchpad\cutover\snapshot_art`.
- **Backup**: `B:\Dear Days 2 Modded backup 20261202\{mods,modloader}` by robocopy (0 failed), then every file compared by
  sha256 with its original: **8385 files, 45.8 GB, 0 bad, no extras**.
- **Deleted**: `I:\Dear Days 2 Modded\mods` (1205 files, 36.3 GB) and `\modloader` (7180 files, 6.3 GB). A PC reset stopped
  the modloader delete halfway; it was finished after the reset (the backup was already verified).
- After the removal: check_name_parts 0 findings. **Engine** built by make_addon_engine from `engine/src` (clean 13.2.3
  base from the author's zips, into scratch): rc=0, self test **0 failed** (control vt101: 0 failed). sha1 E31896DA... is not
  vt101: by then the 13.2.4 adoption had moved the source on (engine/src/cardfilter.c 07:28, make_addon_engine vt102 11:20),
  so the new layout is already in use. **Full add-on rebuild after the removal: not possible yet**: make_tester_addon now
  wants the vt102 engine in output/addon/engine, which the adoption builds. The adoption's next pack is the first full
  add-on run without mods/. Any leftover mods/ or modloader/ read now fails loudly (FileNotFound) instead of silently
  reading stale files.
- Known breaks (the loader is gone): build_1_8_39.ps1 "prep" (quick_install.py), Start-Set-Mods.cmd and the other loader
  tools listed under "ModLoader-only" above; the selftest_exe junction still points at the workbench app (not removed).
- Found while proving: `Tester Pack\_clean_base_DZ-BT13.2.3` (the pack scripts' $pkg) was recycled at 10:06 by the
  commander's clean-up (it IS in the Recycle Bin; my first Recycle Bin search missed it); the proof used a fresh extract of the 13.2.3 zips instead.

## Next
- Step 4 (removal of mods/ 37 GB + modloader/ 6.4 GB): only on the user's yes + the backup drive they name. Before it: the
  6 art readers above, and the move of the cache readers off `source/loader_cache_frozen` (separate job).
- Rollback, if any tool misbehaves: copy the snapshot files back (step 2 above); the originals are still in mods/.

## Cache readers off loader_cache_frozen (2026-12-02, commander's go)
The frozen cache is from 2026-11-26 22:02 (runtime.json). The play install `I:\Dear Days 2 Author` (DZ-BT13.2.3 + add-on 1.8.39;
unchanged during the checks) is the new source: `re/cpu_deck_check.py` got `PLAY`, `play_read(rel)` and `play_mod_cards()`
(what card_registry.bin was: play archive master rows whose id retail lacks). Old copies: `scratchpad\cutover\before_cache\`.

| Tool | Now | Proof |
|---|---|---|
| mod_pipeline/make_tristen_ai.py | own AI files from `source/mods/own_cpu_ai` (own_ai.OUT), no quick_install | old vs new into scratch, same 13.2.3 author copy: 19 files + index **identical** (all 17 AIs byte-equal) |
| re/cpu_deck_check.py | `load_pool(play=True)` in its own run; default stays frozen (vgsim's plain pool) | Deck check sheet old vs new: 129 problem rows each, **identical**; pool 10207 -> 15213 cards (Upgrades sheet grows) |
| make_fighter_deck_sheet.py | cards + recipe / CPU list / name tables from the play install | runs: 210 standard + 65 vintage rows, 0 unknown cards |
| make_upstream_cpus.py, make_updated_fighters.py | `load_pool(play=True)`; FAN AI path returns early (versions.json fan_ai is empty, user 2026-11-21) | import + early return checked |
| deck_import + super_deck_builder decklog_import | registry read removed: their games (`I:\Dear Days 2 Author`, `F:\DD2 Super mod`) never had that file; the archive holds every card | 15213 cards, G-BT13 / DZ-BT13 / PR lookups ok |
| mod_pipeline/make_ai_cards.py | **retired** (exits with a message): the author's installer writes vgdd2_ai_cards.txt on the play install | only caller was quick_install (dead) |

Frozen vs play, what differs (all explained):
- Mod cards: frozen 3425, play 8431. 3323 same; 5083 only in play (G era, DZ-BT13, newer PR / D sets = stale cache);
  76 same code under a new id (PR 53, FC02 21, DZ-BT13 1, D-PR 1: the known renumbers); 25 same id, other row (the author's
  FC02 16, DZ-BT11 5, BT14 2, BT15 1, D-IB01 1: author first); 1 only frozen: D-PR/9003 (renumbered with a new code).
- Recipes: standard +9 in play, 247 / 281 differ; vintage +32 in play; 13 only frozen: 11 are in play under new ids (our shop
  / CPU decks renumbered: 226->167 ... 299->163), **691 Kai = the author's 271, 296 Misaki: no copy in play**; 170 / 173 /
  290 / 292 / 297 differ (the author's versions now hold those ids).
- CPU list (achievement): play +1 key (59, 2) = Tristen RP; 8 keys with other fields. Character names: 1 differs (152).

**Not moved, on purpose:**
- **make_upstream_fan_cpus.py** keeps reading the frozen vintage recipe table. The frozen cache holds the ONLY copy of our Kai 691 /
  Misaki 292 173 296 / Reverse Kai 290 291 decks (loader-side installs of 2026-11-10; mods/shared has older ones, the play install
  the author's). Its pool moved (`load_pool(play=True)`).
- addon/addon_fighters.py (commander): frozen = the whole merged CPU state (rows, recipes, AI files, versions); the play install
  can't stand in (it holds our own add-on). Diff sent: own AI 6000-6999 from own_cpu_ai, like make_tristen_ai.
- vgsim (carddb plain pool, load_pool default): vgsim lead's call; `load_pool(play=True)` is there for it.
- switch_port/name_parts.py: parked.

**Clean-up item, NOT deletable yet**: `Modding Stuff/source/loader_cache_frozen` (git-ignored). Before it can go: save our
CPU deck recipes (691, 292, 173, 296, 290, 291 and whatever addon_fighters ships from it) as a real source, move addon_fighters to
sources, and vgsim's plain pool off it.

## Our CPU decks saved as a source (2026-12-02, commander's task)
- `Modding Stuff/source/mods/our_cpu_decks/data/recipes.json`: every non-retail row of the frozen deck_recipe tables, in their
  order (standard 9: 247 248 249 294 295 432 280 281 282; vintage 25: 157-160 170 298 297 289 288 299 284 228 229 173 292 296 290
  291 720 721 293 225-227 691), row + deck as hex. Checked: every row equals the frozen one; retail ids + these = the frozen id set.
  Ids NOT renumbered yet (commander decides): 292 / 173 / 290 / 291 / 296 are also the author's ids (his decks differ, his stay),
  691 = his 271 by content. Some rows are not ours (280 = the author's Fenelle test); kept so the add-on check sees the same ids.
- `re/cpu_deck_check.our_recipes(reg)` reads it; **make_upstream_fan_cpus** now uses it (no frozen read left).
- **addon_fighters.export_cpu** (applied 14:02, no add-on job running; the 13.2.4 session told): recipes from the source; the "in no table" check
  = retail ids + source ids. **Proof: export_cpu old vs new byte-equal: main 187 / 187 files, RP DLC 4 / 4, 0 different.**
  Against the shipped 1.8.39-T cpu folder only cpu.json differs: Leon's 722 recipe + slot, which ADDON_EXTRA adds after
  export_cpu (the same for old and new).
- Still reading the frozen cache after this: addon_fighters' CPU list rows (achievement), AI files and cpu_versions.tsv; vgsim's
  plain pool; switch_port/name_parts (parked).
