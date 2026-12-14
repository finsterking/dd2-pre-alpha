# Parked G rows -> real effects (2026-12-07 night, user: "everything should have an effect and if it needs engine do them all and do one more rebuild")

You are one of five family workers. The integrator (the session that started you) owns `output/engines/engine_g_test/gc1.c`,
`vgdd2_engine.c`, `tools/addon/*`, `notes/sets/g_parked_abilities.json`, every `_data/hand_encodings.py` and the final rebuild.
Ledger of all rows: `notes/handoffs/g_parked_20261207/LEDGER.md` (the integrator fills it from your reports).

## Your deliverable, per row of your family
1. **The card JSON row** in `Modding Stuff/sets/<set>/cards/<clan>/<file>.json` (abilities[idx]): a real encoding from the card TEXT
   (not from the Super's number). Prefer retail / existing mod numbers (by hand). Keep `text` / `text_jp`; drop `_fallback`;
   set `_note` (how it is encoded, exe facts with addresses) and `_close` ("exact" or "INEXACT: <the shortcut>"). An approximation
   marked INEXACT beats a text-only row. Hidden helper rows: append with `"_hidden": true` like existing cards
   (e.g. sets/g_bt14_*/cards/gear_chronicle/G-BT14_005_chronovisor_heritage.json rows #1/#2, written by
   notes/handoffs/g_text_only_20261207/stage_heritage_purge.py - read it: it is the model for JSON + engine + addon + vgsim).
   Do NOT edit hand_encodings.py, the parked file, or another family's cards.
2. **An engine piece only when the row cannot be encoded with existing numbers.** Put ALL your engine code in ONE new file
   `output/engines/engine_g_test/gx_<family>.c` (compiled only with DD2_G_TEST, `#ifdef DD2_G_TEST` around it is not needed: the
   file is #included inside the G test block). Give it: `static void install_gx_<family>(void)`, `static void self_test_gx_<family>(void)`
   (CHECK lines; the first CHECK of each piece is that piece's vgsim marker string), and dispatch functions the integrator wires:
   `gx_<family>_effect(action, ...)`, `gx_<family>_condition(ctx, kind, count, cmp)`, `gx_<family>_status_of(action)`,
   `gx_<family>_number(ctx, value)`, `gx_<family>_event(...)` as needed. Model on gc1.c (its helpers RVA, GUARDED, CHECK, elog,
   mid_hook, hook, FC_ID, card_owner, cq_* query helpers are visible: your file is included after gc1.c). Mid hooks: byte-check
   every site; never hook a site another piece hooks (grep engine_g_test, output/addon/engine_vt127/src and the author's
   `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.3.5\source\engine` for the address first).
   **Do not edit vgdd2_engine.c or gc1.c.** Put the exact lines the integrator must add (prototypes, `#include "gx_<family>.c"`
   after gc1.c, install / self-test calls, eff_hook / cond_hook / status_of_effect / number / event dispatch lines) in
   `notes/handoffs/g_parked_20261207/wire_<family>.md`, each with its anchor line from vgdd2_engine.c.
   **Compile** in a private copy: copy the whole `output/engines/engine_g_test` folder into your own scratch folder, apply your
   wire lines there, and compile it with a copy of `H:\claude\cc_check.bat` pointing at your copy (full flags) AND once with only
   `/DDD2_G_TEST /DGC1_913_IS` (the testers' flags). 0 errors, no warnings in your file.
3. **vgsim mirror** (vgsim must fail like the game). Make a vgsim bench: `cd "Modding Stuff/tools"; python -E -X utf8 lane.py bench
   new gx<family> vgsim` and work ONLY in `Modding Stuff/bench_gx<family>/vgsim`. Gate every engine-piece behaviour on a
   `game_features` marker (= your self-test CHECK string, see FS_CARD_MARK / GZ_DOWN_MARK there). Register each new number in
   interp's tables (CONDITIONS / ACTIONS / EVENTS / ...) and put `@ti.covers(...)` on a behaviour test. Prefer your own module
   `vgsim/gx_<family>.py` + one-line hooks in interp.py / engine.py (other workers edit those files too; the integrator merges).
4. **Tests**: one new file `vgsim/tests/test_gx_<family>_20261207.py` in your bench, red on main's vgsim / the current rows and
   green with your rows + mirror. To test rows before a rebuild, inject them (see `vgsim/tests/rowlab.py` and
   tests/test_g_gaps9_timings_20261201.py `rowlab.rows(...)`), or build the set: `python -E -X utf8 lane.py run heavy --who
   gx<family> --targets <set_dir> -- python -E -X utf8 capped.py --mb 6144 -- python -E -X utf8
   "..\sets\<set_dir>\_data\build_mods.py" <next patch version from output/test_mods/<mod>/mod.json>` (builds go to
   output/test_mods only; bump the patch each build). Also run `vgsim.row_reach` / text_row_gate on your cards (no new finding).

## Rules (project, user)
- NEVER start the game. Python = `C:/Python314/python.exe -E -X utf8`; heavy work through `tools/capped.py` / `tools/lane.py`
  (2 heavy 6 GB + 2 light 1.5 GB slots; builds heavy). No `python3`. Commit nothing.
- Exe facts come from the exe (`Modding Stuff/tools/re/vgdis.py callers|list ADDR`, the oracle `vgsim/oracle.py` emulator), never
  from the card text or the Super's intent. The Super mod's meaning of its numbers: `F:\DD2 Super Mod Data\engine_dll\decompiled\all_functions.c`
  (+ FIX57-64 notes there) - a hint, not a spec. Retail examples: `python -E -X utf8 -m vgsim codes ...`.
- Read first: memory files in `C:\Users\finst\.claude\projects\I--Dear-Days-2-Modded\memory\`: vgdd2-ability-patterns.md,
  vgdd2-data-formats.md, vgdd2-engine-conditions.md, vgdd2-engine-selectors.md, vgdd2-engine-triggers.md, exe-status-facts-20261207.md,
  vgsim-gaps-20261207.md, text-row-gate.md, g-user-bugs-20261201.md, keyword-gate-above-34.md, trigger-filters-anded.md;
  notes: `notes/sets/g_keywords_basics.md`, `notes/sets/g_text_only_vs_super_20261207.md`, `notes/sets/g_scan_20261207.md`.
- Key exe facts today: statuses are read with NO card except 17 kinds (a card filter in a status's replace pair is dead -
  vgsim.row_reach); circle 6 = hand, G zone circles are ours (22 G guard face down / 23 face up / 24 face down any time);
  the CONT collector walks every card; trigger filter pairs are ANDed; header keywords > 34 die unless opened (50-99, 146-255).
- Numbers: use ONLY your assigned ranges (below). Author first: if one of yours turns out to be used, report it, do not move.

## Report (your final message, also written to `notes/handoffs/g_parked_20261207/report_<family>.md`)
Per row: code#idx, how encoded (by hand / piece), exact or INEXACT, test name, red-then-green proof. Pieces: name, numbers,
hook sites (address + bytes checked), self-test marker strings, compile result (both flag sets). Files you changed (card JSONs,
gx_<family>.c, wire_<family>.md, bench_gx<family> vgsim files). Anything you could not do and why.

## Late notes (from the G Super-rows session, 2026-12-07 night)
- **Option selects** ("you may A or B", "CB1 or SB1", choose one of two effects) need the card spec's `"choices"` entry (the labels
  the game shows) - precedent: Huang-long G-TD09/001 in notes/handoffs/g_text_only_20261207/stage_gear.py; without it the option
  select shows nothing on the author install (memory g-user-bugs-20261201.md).
- gc1.c keeps the vt127 pieces (P2 table row, 918 drive, Heritage 1977 / 1097, 1976 trigger-zone key, Zeroth out-of-game, free
  Stride FS_CARD, circle 24): do not rely on changing them; read them as models.
- GC grants: the grant status is kind 47 (0x1400abb30(ability) returns it, tested at 0x1400ae38a); "the giver's record goes stale
  when it moves" is that session's INFERRED cause, not traced.
