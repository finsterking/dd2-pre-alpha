# Final handoff: C2 builder A (c2-sets-a-2), 2026-11-20 — for C3 builders

C2 builder A delivered five G sets as vgsim test mods in `output/test_mods`. All five are checker-clean and their verdicts are final:

| set | mod | version | verdicts |
|---|---|---|---|
| G-FC03 | `vintage_g_fc03` | 0.1.4 | 148 ok / 5 INEXACT |
| G-CB03 | `vintage_g_cb03` | 0.1.3 | 152 ok / 15 INEXACT |
| G-BT08 | `vintage_g_bt08` | 0.1.8 | 291 ok / 33 INEXACT |
| G-BT09 | `vintage_g_bt09` | 0.1.3 | 250 ok / 31 INEXACT |
| G-TD10 | `vintage_g_td10` | 0.1.0 | 23 ok |

I also rebuilt G-FC01 0.1.5 (the Nectaria ♥ fix, below). Nothing is installed or committed. The older handoff, `handoff_c2_sets_a_20261119.md`, has the per-set row lists.

## Builder recipe (one set)

1. **Scaffold.** Run `tools/mod_pipeline/new_g_set.py`. Then fetch the DingDongDB data and run `import_super.py` (Super drafts become `super_hand.json` / `super_rows.json`). Add every earlier G mod to the "with" list in `run_set.json`.
2. **Texts.** Fix the texts in `fix_texts.py` (EN_FIXES). Put old text for errata'd cards in `make_specs.py` (OLD_TEXT) and SP prints in `make_sp.py`. **Check the names for '?'** (see the DDB trap below).
3. **Rows.** Put hand rows in `_data/hand_encodings.py`:
   - The OWN layout is `{code: {paragraph: {"from", "set", "entries", "_note", "_close"}}}`. HIDDEN holds lists of hidden rows. OWN wins over `super_hand.json`, and `_with_remaps` applies the importer's remaps.
   - `"from"` names the source row: `"super:<id>#<n>"` or `"<SET>/<num>#<n>"`.
   - `"set"` takes plain field values only. **A row reference must go in `"entries"`**, for example `"steps[0].costs[0]": "BT01/010#0:steps[0].costs[0]"`. Putting one in "set" fails the build with `ValueError: invalid literal for int()`.
   - SP prints follow their main code's OWN entry, but give each SP its own OWN key anyway (as G-BT08/S10 has) so nothing is left to chance.
   - Hidden-row numbering skips empty paragraphs.
4. **Build.** Build only, while holding heavy.lock:
   ```
   run_set.py SET VER --no-legion --only build
   ```
   - Run it through `tools/capped.py` with `python -E -X utf8`, in a visible Terminal tab.
   - The lock file is `heavy.lock` in the coordinator's shared notes folder. Its content is `"<who> <what> <ISO time>"`, and a lock older than 30 minutes is stale.
   - Poll for the lock every 10 s. A 60 s poll keeps missing the gaps between other sessions' jobs.
   - The output goes to `output/test_mods/vintage_g_<code>/` (`mod.json` holds the version). The step logs are in `output/vgsim/<set>_vgsim/runs/<stamp>/`.
5. **Check.** Hand the build to the checker session, which runs the fights, hunts, audit and suite. Builders never run those themselves.
6. **Verdicts.**
   - Delete the stale keys from `audit_verdicts.json`, then run `tools/mod_pipeline/draft_verdicts.py SET_FOLDER`. It keeps the existing verdicts and redrafts only the deleted keys.
   - **Review every redrafted "ok:" line.** It sometimes quotes another card's log. Patch it with the checker's completion counts.
   - Mark a row INEXACT with its reason, for example "Stride step, not a main-phase ACT".
7. **Board.** Update the set's row on `notes/sets/g_era_status.md` with the version, the checker result and "verdicts FINAL x ok / y INEXACT". Add a short entry to your note in the shared notes folder.

## Lessons from C2

- **The DDB '?' trap.** DingDongDB's English records can replace ♥ (and possibly other symbols) with '?'. G-FC01/021 had "Legendary PR?ISM-Duo, Nectaria", while its Japanese name had the ♥.
  - That broke PR♥ISM name checks in vgsim and in ModLoader installs, which match English names. The author/tester install, which matches Japanese names, was fine.
  - Fix it in three places: the spec, the set's `dingdongdb.json`, and an EN_FIXES line in `fix_texts.py`, so a refetch keeps the fix.
  - Before each build, grep the new set's names and texts for `?`.
- **Name parts.**
  - A new name part (204+) must be declared, or it becomes a null string. It must also be in `name_part_mod_jp.h`, and each card's name must match it in Japanese.
  - In vgsim, a retail part (<184) on a mod card matches only if it is in BOTH the Japanese and the English name.
  - ModLoader registers English names only (case sensitive). The author/tester installer uses Japanese names. So check that both names carry the part.
- **Delayed rows (action 65)** run on the card that holds the status. A G unit, or a G guardian that goes back to the G zone (Maja, G-BT08/018), loses the status before the row is due.
  - Fix: hold it on the called unit (65 on 0x1f0000, the card just called). The hidden row then acts on 0x210000 (this unit).
  - Never put a delayed row on 0x23 held by a G unit.
- **Counter Charge from the Super importer** is action 6 on target 1 with no select in its step, which flips nothing. Fix it to the retail shape (DZ-BT01/013 #1): select zone 0x70003, number `(N << 16) | 1`, then action 6 on 0x1b0000, alone in its step. A CC that shares a step moves to a new last step (`"steps": {n: "DZ-BT04/041#1:1"}`) that copies the old step's condition.
  - The helper `_cc_fix` is at the end of CB03's and BT08's `hand_encodings.py` (G-BT07 has its own `_CC_ALONE` / `_CC_SPLIT` code).
  - After each build, scan every new set for action 6 on target 1.
- **The DDB dash.** DDB text uses the U+2010 dash ("Rescue 2‐"), so regexes should match `[-‐]`.
- **Engine pieces** come only from the engine session, behind `DD2_G_TEST`, and every piece is mirrored in vgsim. Ask for the exact numbers before you encode. The new numbers used in C2:
  - E22 = a second kind-8 Stride row (Sebreeze; DZ-BT06/005#0 with its costs swapped);
  - action 950 = +amount × cards retired this resolution;
  - number 952 = your cards retired this resolution;
  - 918 CONT = stat × amount2 per card found by the cond selector;
  - action 952 = Pichan's "lose Resist": status 8 of every unit in this unit's column is skipped this turn (G-BT08/104 #0).
- **Keyword markers.** A row has one keyword slot. When it holds GB1/GB2 (15/16), "a card with the X ability" (filter 8 = X) cannot see that card. Add a hidden no-effect marker row with the keyword (`D-BT05/039#1` + `keyword`, see BT08's Brave 57 / Bloom 52 / Darkness 55 loop). In BT08, 007's Darkness cost found only 034 until 0.1.8.
- **Hunt and fight readings.**
  - "cancelled (condition false)" also covered an unpayable step-0 cost; the checker has relabelled it.
  - A gate that is rare in the game (CB03's Duo-vanguard gates, whose only Duo G unit is Nectaria) can show low counts. That is not a row bug.
  - The checker's deck generator now gives a second G-zone copy to G units whose cost names their own card.
  - When a new miss appears on an unrelated card (BT08 014 Vertha / S29 Nightrose), compare it with the previous run before you treat it as a regression. Those two were deck noise.
- **vgsim probes.**
  - Use `ti.game((cdb.VINTAGE, 287, 287))`, which has a G zone; `ti.V` has none.
  - After editing state by hand (for example flipping a G card), reset `g._cc = None` (the CONT cache).
  - Run probes with `VGSIM_G_TEST=1` and `VGSIM_EXTRA_MODS=<every earlier G mod>`, under `capped.py --mb 3000` and the lock.
  - Examples: `output/c2_checker/scripts/sebreeze_probe.py`, and the Elly probe (CB03/011, 9000 → 11000).
