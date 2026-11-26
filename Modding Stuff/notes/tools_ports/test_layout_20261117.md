# Test and check layout (plan, 2026-11-17)

PLAN ONLY: nothing moved or deleted yet. Every move/delete below gets a file list shown to the user first.

## What exists today (surveyed 2026-11-17)

| Kind | Where | Count | Called by |
|---|---|---|---|
| vgsim unit tests (unittest) | `tools/vgsim/tests/test_*.py` | 44 | by hand: `python -E -X utf8 -m unittest vgsim.tests.<name>` from `tools/` |
| install gates | `tools/mod_pipeline/check_refs_all.py`, `check_name_parts.py` | 2 | `quick_install.py` (lines 63/67, by `HERE` path), `run_set.py` |
| pipeline checks | `tools/mod_pipeline/check_leftovers.py`, `check_fighter_gtx.py`, `check_story_cut.py` | 3 | by hand |
| one-off checks | `tools/mod_pipeline/check_upstream_bt14.py`, `check_upstream_bt15.py`, `remove_gear_test.py` | 3 | nothing (done jobs) |
| AI / CPU checks | `tools/re/check_ai_rules.py`, `check_ai_table.py`, `check_updated_fighters_ai.py`, `cpu_deck_check.py`; `tools/vgsim/check_own_ai.py` | 5 | `cpu_deck_check` is IMPORTED by `make_updated_fighters.py`, `make_upstream_cpus.py`, `make_upstream_fan_cpus.py` |
| add-on checks | `tools/addon/check_addon_build.py`, `check_addon_fighters.py` | 2 | by hand |
| per-set checks | `sets/<set>/_data/check_refs.py`, `check_text_rules.py`, `dry_check.py` (bt13, bt15, g_bt02, g_bt03, ...) | 3 per set | by hand while building that set |
| per-set scratch | `sets/bt13/_data/check_lookups{,2,3}.py` | 3 | nothing |
| engine self-test logs | `output/engines/engine_10_6_*/selftest*.log` | 58 engine folders, 800 MB total | written by the engine build |
| vgsim-only set builds | `output/test_mods/<mod>` | 14 | vgsim (rule: test builds stay out of `mods/`) |
| empty | `output/test_engines` | 0 files | nothing |
| scratch experiments | `output/size_tricks_20261115/*_test.py`, `verify_scratch/` | 8 + folder | nothing (add-on 1.8.5 size work, done) |
| AI learn runs | `tools/vgsim/runs/learn/<deck>/test_<n>` | 26 decks, 785 MB | `vgsim.learn` |

Per-set copies are NOT identical: vs bt15, the g_bt02/g_bt03 `check_text_rules.py` differ by ~10 lines (likely set constants), `check_refs.py` by ~170 lines, bt13 by far more. So they are forks, not plain copies.

## Target layout

Keep the places code already depends on; add one runner and one index instead of moving everything.

```
tools/
  run_checks.py            NEW: one entry point (see below)
  vgsim/tests/             unchanged: unit tests (imports are vgsim.tests.*, moving breaks them)
  mod_pipeline/check_*.py  unchanged: install gates + pipeline checks (quick_install / run_set call them by path)
  re/cpu_deck_check.py     unchanged: imported by 3 make_* scripts
  re/check_ai_*.py         unchanged
  addon/check_addon_*.py   unchanged
  set_checks/              NEW, for sets built from now on: check_refs.py / check_text_rules.py / dry_check.py taking SET as an argument
sets/<set>/_data/          finished sets keep their frozen forks; new sets get no copies
output/
  test_mods/               only builds NOT yet in mods/
  engines/                 installed engine + its _src + the last 5 builds
  _archive/                everything retired, by topic + date
```

### `tools/run_checks.py`

- `quick`: `check_refs_all.py`, `check_name_parts.py --installed`, `check_leftovers.py` (what an install needs)
- `full`: quick + every `vgsim/tests/test_*.py` (unittest discover from `tools/`) + `check_addon_build.py` when a build dir is given
- runs through `tools/capped.py` (RAM cap) and one job at a time; prints a pass/fail table
- `quick_install.py` keeps its own two gates; it does not need the runner

### Naming rules from now on

- `test_*.py` = unittest, lives in `tools/vgsim/tests/`, nowhere else
- `check_*.py` = a script that checks data or a build and exits non-zero on failure
- anything else temporary (`*_test.py`, `verify_*`, `check_lookups2.py`) lives in `output/work/` and goes to `output/_archive/` when the job is done

## Migration list (each step: show the list, then do it)

Steps 1-4 DONE 2026-11-17:

1. `output/test_engines` was NOT empty: its `collab_nations/` test build (superseded by engine 10.6.182) -> `output/_archive/test_engines_collab_nations_20261117/`; folder removed.
2. One-offs -> `output/_archive/checks_retired_20261117/` (bt13 ones in `bt13_data/`): `check_upstream_bt14.py`, `check_upstream_bt15.py`, `remove_gear_test.py`, `check_lookups{,2,3}.py`. Only `make_upstream_bt14/15.py` docstrings still name the checkers.
3. `size_tricks_20261115/verify_scratch` (19.5 GB unpacked add-on install) DELETED on user's ok; the rest (scripts, results, `RESULTS.md`) -> `output/_archive/size_tricks_20261115/`.
4. `output/test_mods/vintage_mt01` (0.1.1, same as `mods/`) -> `output/_archive/test_mods_retired/`. The 13 G test builds stay (not in `mods/`).
5. `output/engines`: keep the installed engine (10.6.189 + `_src`) and the last 5 builds; archive or delete the rest (~800 MB). Ask which one the user wants: archive or delete.
6. `tools/vgsim/runs/learn`: keep the newest run per deck (and any a plan.json points to); ask before deleting the rest (~785 MB).
7. Write `tools/run_checks.py` with a quick self-test (runs `quick` against the installed state).
8. Write `tools/set_checks/` from the newest per-set fork (g_bt03), with the set constants as arguments; use it for the next set only. Old sets keep their forks.
9. Add a `## Tests and checks` section to `notes/INDEX.md` pointing here, and a line in the mod pipeline memory.

## output/ tidy (2026-11-17, DONE)

- A: 28 loose logs/txt -> `output/logs/`; `super_mod_nation_flags_20261114.png` -> `reports/`.
- B: 16 `output/<set>_vgsim` -> `output/vgsim/<set>_vgsim`; paths rewritten in 122 files under tools/, sets/, notes/ (338 hits, `run_set.py` line 139 included; `new_g_set.py` keeps working, it only swaps the folder name). `dz_tb_buddyfight_vgsim` followed after its fight run ended (6 more files, 11 hits): all 17 now in `output/vgsim/`.
- C: `aine_vs_20261117`, `ex_picks_grid`, `voice_preview_tetsu`, `zero_skin_sheets`, `zero_voices`, `fighter_examples`, `codex_tasks` -> `output/review/`. `voice_review`, `unit_ride_lines`, `super_dll_re` stay (tools write there by path).
- E: `output/README.md` rewritten.
- Backups pruned on user's word ("only keep the last 3"): newest 3 per kind kept, 1,073 folders / 6 GB DELETED (1,026 `before_custom_fighter_*`, 8 older `before_donor_*` incl. `bt12_0_0`, ...). `before_hidden_fighters` (13.7 GB, only one of its kind) kept.
- Engines: only 187, 188, 189 (+ `189_src`) kept, 55 folders DELETED (800 -> 55 MB). Engine 145's `selftest.exe` kept as `output/engines/selftest_upstream_145.exe`; `tools/addon/make_upstream_skins.py` points there.

Not planned: renaming or splitting `tools/vgsim/tests` (44 flat files, already named by topic: `test_rulings_*`, `test_g_*`); moving install gates out of `mod_pipeline`; touching `references/donor_*/.../ai/tests` (donor copies, read-only).
