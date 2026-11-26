# Mod pipeline (rebuilt 2026-10-27, proven on DZ-BT10)

The tools that made mods/<id>/ and modloader/presets/ this morning were never committed and were removed
in the cleanup. Rebuilt in `Modding Stuff/tools/mod_pipeline/`:

| file | what |
| --- | --- |
| `donor_build.py` | runs the donor's modtool (`tools/donor_modtool/` = package DZ-BT10.1.2 source/) on card specs IN MEMORY: archive opened read-only, home/backups in a scratch folder, no commit, no save edit |
| `make_mod.py` | specs -> mods/<id>/: compiled/card_rows.bin (spec order), compiled/ability_rows.bin (by card id), data/cards.json, data/abilities.json, assets.lpkg(.0) (every built 2NBF texture + `--extra-assets` pack art), mod.json |
| `preset_data.py` | per preset: card_registry.bin (DCR1; texts = cards.json en, abilities wrapped by `dd2_card_text.normalize_ability_text`, '' -> null), ability_rows.bin (all enabled mods' rows sorted by card id, stable), dlc.tbb / supply_list.tbb (shared full version, keep game rows + enabled mods' rows; tile/deck owner = mod with cards '<code>/...', CUSTOM = D-IB01's mod) |
| `build_presets.py` | every combination (binary order, last group = lowest bit): overrides (shared order list + fighters order list, then generated token table), runtime/ files, runtime.bin (overrides sorted by path), runtime.json (overrides in list order), preset_manifest.json, loader header donor_bt10_111_presets.h; pending abilities = donor `engine_features()` |
| `dd2_card_registry.py`, `dd2_card_text.py`, `build_mod_lpkg.py` | restored from git HEAD (the old pipeline's helpers) |

## Proofs (all byte-identical)
- donor modtool build of the 236 DZ-BT10 specs: card rows 236/236, ability rows 459/459 in order, textures
  1180/1180 = mods/dzbt10. make_mod.py output = mods/dzbt10 except DZ-BT10/T02 (new in 1.1.2) and the 5
  pack-art files (pack step, not card build).
- build_presets.py --no-tokens: 64 presets x all files (2400) + preset_manifest.json + loader header =
  the state before today's token-row change (backup output/backups/before_token_rows_20261027_131415).

## Shared merge (added 2026-10-27)
- `make_mod.py` builds with the shared choice table + labels (jp tbb/mbb, en mbb) served in place of the
  game's (`donor_build.overlay_files`), so new label numbers continue after every mod's labels (the donor's
  auto labels start at max used + 1); the result goes to `<mod>/shared_updates/`.
- `merge_shared.py MOD_DIR` copies shared_updates over mods/shared/resources and replaces the mod's
  dlc.tbb rows with (1, id, copies) per card with copies.
- Proofs: DZ-BT10 dlc rows merge back byte-identical (235 rows); with DZ-BT10's 29 choice rows removed
  from a shared copy, the merged table has the same 225 choice entries with the same jp/en label texts
  (label NUMBERS of the auto-labelled printings differ: harmless). Shared choice table = donor full build
  of all 612 specs + the 16 Heartblaze patch rows (labels 230/231).

## Still manual for a new mod (to build during DZ-BT12)
- pack tile / pack_list / rates / shop_buy / logos (donor build-packs), trial-deck recipes.
- name parts: loader `kDonorNameFragments` (dd2_modloader.cpp) is hard-coded 184-203 -> new parts need a
  loader change (or make it data-driven).
- token rows: `tools/apply_token_rows.py` TOKENS list is hard-coded.
- a sold booster needs an engine shop row (g_extra_shop) like DZ-BT10's {58, ...}.
- Launch-Set-Mods.ps1 `$groups`/`$labels`; install = copy built presets + manifest, rebuild the loader with
  the new header, refresh modloader/cache for the current selection.
