# Ready for the author's big patch (written 2026-12-04 night, commander)

The user expects a large author release soon and wants it adopted fast. The last adoption (13.3.0 + 13.3.1, 2026-12-03) is the template:
- memory: donor-dzbt13-3-1-adopted
- report: `pack_1_8_42_T_20261203.md`

## Order (target: playable on I: within ~2 hours of the download)
1. **Hold the team.** Send "packing" to card-fixer + ai-lead: hold writes to `output/test_mods`, keep the heavy lanes free.
2. **Clean base.** Copy the newest `output/addon/clean_base_13_3_1.py` to `clean_base_<new>.py`. Base = his full download + update, into `Tester Pack\_clean_base_<new>`. Check 0 bad files.
3. **Probe clashes first** (`output/addon/probe_theirs.py`). Author first: on any clash ours moves. Check:
   - card ids (ours: G 31001+, Touken 29001+, FC02/PR 32001+; ids < 32768)
   - shop pack rows (SHOP_ROWS) and shop decks free_index / recipes (ours 148-156 / 190-205)
   - races (add-on RACE_REMAP; ours ship 129-135)
   - name parts (PART_REMAP; ours 488-501, 531-539)
   - text badges (his 50-64; the modtool caps badges at 63)
   - condition / event / number blocks (ours +1000 in his DZ-BT13 blocks; Legion cond 1093; number 971)
   - keyword gate (`ms3_kw_active`)
   - CPU rows 57+ (RP fighters ALWAYS last)

   For each clash use a renumber script like `tools/mod_pipeline/renumber_author_1331.py`, with an id map + a save move tag.
4. **Engine.** Diff his engine files against ours. His files win (egalt / csleeve / vintrules / optrows are his). Re-apply our pieces with make_addon_engine. TRAP: his package omits generated headers (landscape_table.h, season_titles.h, season_decks.h); fetch them from his git.
5. **Pack.** Copy `output/addon/make_scripts_1_8_43.py` -> `make_scripts_<ver>.py` (base = the new `_build_base`). Run through `output/addon/with_py.ps1` in a visible Terminal tab. Then:
   - the self-test
   - the vgsim bug tests on the author pool (`VGSIM_POOL=author`)
   - `check_rp_faceplates.py`
   - RP CPU rows (4 decks per fighter)
6. **Install on I:.** Only with the game closed (tasklist). Keep the 6-zip rule in the Tester Pack folder.
7. **AI.** Port our AI into his `data/packs/cpus/tristen_ai` layout (memory feedback-tristen-ai-folder).

## Before he ships (done tonight if 1.8.44-T lands)
- 1.8.44-T is the base we carry over, with every fix of tonight in it.
- `make_scripts_1_8_44.py` exists, so the next copy starts from it.
- vgsim default pool: the team's tests already use `VGSIM_POOL=author`. Re-run the oracle on his new pool right after install.
