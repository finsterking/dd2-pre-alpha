# Final handoff: C2 builder B → C3 builders (2026-11-20)

C2 builder B finished G-BT07, G-TCB02, G-CB04 and G-TD09 (ids 23000-23999). All four are built build-only in `output/test_mods` and checked by the tools.
Nothing is installed or committed.
The full per-set detail is in `handoff_c2_sets_b_20261119.md`. This file is the recipe and the lessons a C3 builder needs.

## Final state
| Set | Mod | Version | Checker result | Verdicts |
|---|---|---|---|---|
| G-BT07 | vintage_g_bt07 | 0.1.9 | CHECKED: 6000 fights, 0 crashes, 300/300, negatives 35 / 0 failed | 295 ok / 3 INEXACT |
| G-TCB02 | vintage_g_tcb02 | 0.1.4 | CHECKED | 192 ok / 19 INEXACT |
| G-CB04 | vintage_g_cb04 | 0.1.5 | CHECKED: 3000 fights, 0 crashes, 118/118 (S14 = BT07/010 0.1.9 rows) | 107 ok / 12 INEXACT |
| G-TD09 | vintage_g_td09 | 0.1.1 | CHECKED | 22 ok / 1 INEXACT |

Still INEXACT on G-BT07:
- 039 #0 / #1: there is no per-name cap.
- 058 #0: the GC half.
- 104 #0 is "ok (unverified in fights)": the fight AI never sets up two Hyakko on RC; checker probe bt07_cost_probe.py covers it.

## Rules (binding, unchanged)
- Never launch the game.
- Never touch `E:\...\VGDD2`, `H:` or `I:\Dear Days 2 Author`.
- No install and no commit without the user's OK.
- Test mods go only in `output/test_mods`.
- Python only through `tools/capped.py`, as `python -E -X utf8`. Never `python3` in Bash.
- One heavy job at a time under `heavy.lock` in the team folder:
  - If it is under 30 min old, wait.
  - Otherwise write your own line, run, and delete only your own line.
  - Claim it with an atomic loop that polls every 0.3 s: `set -C; until [ ! -e "$L" ] && echo "<me> <job> <time>" > "$L"; do sleep 0.3; done`. A 2 s poll misses the other sessions' 1-2 s gaps.
- Jobs run in visible Terminal tabs.
- Engine pieces come only from the engine session, behind `#ifdef DD2_G_TEST`, and are mirrored in vgsim.
- Say "checked by the tools".

## Builder recipe (per set)
1. **Scaffold:** `new_g_set.py`, then the set's `_data/` scripts: `import_super.py`, `make_specs.py`, `fix_texts.py`, `fetch_images.py`, `make_sp.py`.
2. **Text and faces: old text wins.**
   - Errata'd G cards use their ORIGINAL printed text and effects.
   - Look for a scan in `B:\Cardfight Vanguard\Hd Cardfight logos\Updated Removed Erratas\<SET>\` (`index.csv` maps the old numbers to codes).
   - A scan's text beats DingDongDB and the wiki for both the text and the encoding. For wording-only errata, change the text only.
   - Codes on the scans were read from low-res strips, so on a missed lookup try 0/O and 1/I swaps.
   - Faces: use the real HD scans (wiki API EN/JP) before any VCC remake.
3. **Import the Super rows** (`import_super.py`), then fix them by hand in `_data/hand_encodings.py`. See "Importer lessons" below.
   - Before you encode a row, decode retail rows with `show_rows.py CODE#k`. Prefer to copy a retail step over inventing one.
4. **Build** from `Modding Stuff\tools` in PowerShell, holding the lock:
   ```
   python -E -X utf8 capped.py --mb 4000 -- python -E -X utf8 mod_pipeline\run_set.py <set_dir> <VER> --no-legion --only build *> ..\output\<x>_build.log
   ```
   - Grep the log for `check_refs OK`, `exe check` counts and `new:` lines. Any `Traceback` means the build failed.
   - Keep a small `build_<set>_<ver>.ps1` that releases the lock in `finally`, only when the lock line is yours. Templates are in `output/c2_sets_b/`.
5. **Hand off to the checker:** send the mod id, the version, exactly which rows changed and which rows are risky. The checker runs the fights, coverage, negatives and probes.
6. **Verdicts:**
   - From the checker's records in `output/vgsim/<set>_vgsim/audit/*.md`, rewrite `_data/audit_verdicts.json` (keep the dict sorted).
   - Every row gets `ok`, `ok (inferred: …)`, `ok (unverified: …; probe-checked)` or `INEXACT: <why>`.
   - Add a verdict for every new or hidden row (C2 missed one: BT07 068 #3).
7. **Board and notes:**
   - Update your rows in `notes/sets/g_era_status.md`: version, checker numbers, ok/INEXACT.
   - Append a timestamped line to your team note.
   - Versions: bump only the minor for a rebuild. Bump the major only when a new engine piece changes many rows.

## hand_encodings.py patterns
- An `OWN["CODE"] = [ {from, set, steps, clear, _note, _close} ]` entry:
  - `from`: `super:KEY#k` or a retail `CODE#k`.
  - `set`: dotted paths, e.g. `"steps[1].selects[0].zone": "0x500f7"`.
  - `steps`: `{"N": "RETAILCODE#k:step"}` copies one retail step into slot N.
  - `_close: "exact"` only when the row matches the card text.
- `HIDDEN` / `HIDDEN_OWN` hold the rows a card grants. Merge any added dict AFTER the importer's RESCUE update, or it gets overwritten.
- Delayed end-of-turn rows go in the `_DELAYED` table, in the retail shape (action 65 + its hidden row).
- `at(prefix, **kw)` writes several fields at once. `_with_remaps` applies the importer's flagged remaps.
- Self-check: import the file with `sys.path.insert(0, os.getcwd())` from the set's `_data`. Another set's `_data` first in the path loads the WRONG `hand_encodings`.

## Importer lessons (Super mod rows are not trustworthy)
- **Counter Charge:**
  - The Super mod writes CC as action 6 on target 1 with no select. That flips NOTHING.
  - Retail (all 226 rows) uses its own step: select zone `0x70003`, number `(N<<16)|1`, plus action 6 on target `0x1b0000`, ALONE in that step.
  - When a Super row shares the CC with other effects, split it into a new step: copy `DZ-BT04/041#1:1`, then keep the original step's condition or use kind 0.
  - C2 fixed 12 BT07 rows (0.1.8). Grep every new set for action 6 without a 0x70003 select.
- **Conditions copied from retail:** check what they mean in vgsim's `interp.py` condition table. One example: 104 means "this ability soul-blasted", not a general check.
- **A call needs select number mode 2** (`(N<<16)|2`), not mode 1. The engine session once suggested mode 1; it was wrong.
- **The opponent chooses:** chooser 257, plus lows keyed on the ability owner (0xEE / 0xEF). Do not also flip the side, or the query flips twice.
- **Trigger filters are ANDed.** There is no OR, so two triggers need two rows. The exe never reads a trigger's scope.
- **Time leap:** use the `_tl` / `time_leap.py` helpers. "Placed by time leap" = trigger filter 915 (value 0 = from the deck, 1 = from anywhere). Without it, any call counts.
- **Old-text faces** keep their old trigger: event 150 plus a VC name condition (`_old_trigger`).
- **Name parts:** every new name part must be declared in `name_part_mod_jp.h` and match the Japanese names. Test headers are in `output/test_mods/_test_name_part_*.h`.
- **SP reprints of other sets copy those rows at build time** (make_sp): CB04 S14 = BT07/010. Changing a row in one set changes the other set's rows too, so rebuild and recheck both, with a version bump.
- **Granted rows left out** by the importer: list them as INEXACT, don't hide them.
- **The step limit is 5.** When a split would need a 6th step, share the step and mark the verdict "ok (inferred: …)" (BT07 009 #1).

## G engine pieces C2 added (G test engine, gc1.c + vgsim)
- **Zone lows:**
  - 0xE7: same grade on your own side.
  - 0xEE / 0xEF: the opponent's cards of the chosen grade −1 / −2.
  - 0xF7: same name as any card chosen in select 0, used in a later step.
- **Events:**
  - 951: your vanguard becomes blazing.
  - 952: any card is bound.
  - 953: an opponent's RG goes to the drop by an effect.
  - Retail 74 / 120 / 210 / 256 cover placement on RC.
- **Conditions and filters:**
  - Condition 1084: cards this ability put into damage.
  - Filter 915: placed by time leap.
  - Filter 918: per-count stat, which the importer maps from 912.
- **Actions:**
  - 12 with target 14: shuffles the opponent's deck.
  - 347: adds a bonus per card put into the soul.
  - Action 951: CONT on your player card (0x260001) = status 591, Stride-cost discards count grade +3 and are bound (Chronofang 010 #0).
  - Action 953: ACT effect, no target = the vanguard's next CB4+/SB6+ ability this turn pays nothing (Hyakko 104 #0).

## Lessons on working with the team
- Report the exact counts once and check them first. C2 sent a wrong CB04 count and had to correct it.
- Ask the engine session before working around a piece that behaves oddly (the double flip, the call mode). One message saves a rebuild.
- After 2 failed build cycles on the same row, stop and ask; don't loop.
