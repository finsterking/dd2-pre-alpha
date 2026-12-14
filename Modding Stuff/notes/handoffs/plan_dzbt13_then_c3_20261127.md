# Plan: DZ-BT13.0.3 first, then finish C3 (2026-11-27, written by commander #3 for the user's final approval)

Package: `I:\Dear Days 2 Author Package\VGDD2-Fan-Mod-DZ-BT13.0.3` (extracted) + part1-3 zips.
Author notes: DZ-BT13 set (Fantome), 6 promos, new Legion + Fantome skill animations, deck-build search without accents,
Blastina + leftover custom cards banned from ranked, deck-build fixes (Crimson Moon / Regalis, dual-nation Animus), icon fixes.

## USER STANDING YES (2026-11-27)
"You have my yes to anything as long as it's an improvement; bugs we find later get fixed later."
Read as:
- Builds, id moves, engine ports and installs on **I:** need no extra ask.
- The **H:** testers zip is built and checked, but H: is not installed, matching the last answer "I: only".
- Still asked first: anything sent outside the PC (GitHub PR to the author, Discord), deleting the user's own files or saves, and touching the real game folder E:.
- Claude still never launches the game.

## Team (fresh chats, all in `I:\Dear Days 2 Modded`, no worktree)
| name | job |
|---|---|
| c3-commander-4 | runs the plan, only board writer, approves pushes, tells the user results |
| adopt-13 | phase 1 lead: clean base, diff 3.4 -> 13.0.3, packs 1.8.28-T / 1.8.28, install on I: |
| ids-sprites | id / number clash check + moves (author first), sprite sheets (badges, icons, faces, tabs) |
| g-engine-2 | only engine writer: our pieces onto his new engine source; then the C3 piece queue |
| bug-desk-3 | Magus declare fix, BT11/102 hash-collision writer fix, user bug reports |
| builder A-2 / builder B | C3 builders, start phase 2 work once phase 1's id moves have landed |
Lanes (tools/lane.py): 2 heavy + 2 light at once, RAM caps as before.

## Phase 1: DZ-BT13.0.3 (number 1)
1. Let bug-desk-2's running 1.8.27-T install on I: finish and check it (sha1 283a071f, save untouched, <= 6 zips).
2. **adopt-13:**
   - Build the clean base `Tester Pack\_clean_base_DZ-BT13.0.3`.
   - Diff it against 3.4: engine version + new hooks, card ids, name parts, badges, shop rows / packs, CPU recipes + AI ids, deck search + ranked ban list.
   - Write `notes/donors/donor_dzbt13_0_3_*.md`.
3. **ids-sprites** (the author's stuff always wins; ours is renumbered):
   - Numbers: card ids, name parts, conditions / actions / filters / events, badges, recipes, shop decks, against our vintage + G sets. Our own vintage BT13 set gets a special check.
   - Run test_number_clash, extended to his 13.0.3 source.
   - Move clashing ids and redo saves / decks with the convert step. The user's decks are kept.
   - Sprite sheets:
     - card-text badge sheet: his 50-54 / 60 plus his new ones; ours 55-59 / 63 move if needed, and both sheets must match
     - icon sheet (his icon fixes)
     - nation tabs
     - new Legion / Fantome skill animations (must not clash with our attack animations)
4. **g-engine-2:**
   - Port our engine pieces onto his new dinput8 source: deckfilter, csleeve, egalt, decl, perf, our G guard, etc.
   - Check his new deck search against our deckfilter.c.
   - Merge the G engine fork (engine_g_test lacks csleeve / egalt / pr04 / speed).
   - Self test 0 failed, sha1, add-on port-trap guards.
5. Fold in the hold-overs: vintage_pr06 0.1.6 (PR/0448 Gororo), G-BT02 0.1.5 (both packs, the user said keep).
6. Build 1.8.28-T (I:) + 1.8.28 testers (H:) on 13.0.3.
   - Checks: check_addon_build clean, name_parts 0, self test 0 failed, main suite by name, CPU regression (Tristen / Leon / Harvey vs the vintage CPUs).
   - Our customs follow his ranked ban rule (banned from ranked, still playable).
7. Install 1.8.28-T on I: (standing yes): backups, decks kept, sha1s read back, <= 6 zips. Report to the user what to look at in game.

## Phase 2: finish C3 (after phase 1)
- builder B:
  - G-BT11 0.1.4 + G-TD13 0.1.0: audit, probes, fights.
  - Show the vgsim event 302 fix with the full suite by name.
  - FC04 re-import after the G guardian package.
- builder A-2:
  - G-BT13 (ids 25800-25999, checked free AFTER phase 1's moves), Ultimate Stride recipe.
  - Rerun G-BT12 016 / 035 / 036 (event 302).
  - Review + commit its uncommitted end-phase edit (`engine.py _phase_end` + `test_endphase_unlock_20261127.py`).
- g-engine-2 queue:
  1. AUTO_KNOWN 950 template fix
  2. G guardian package (filter 919, event via discard_hook)
  3. Delete keyword
  4. end-phase answer
  5. D does-not-retire
  6. the ranked list
- G in-game test sheet (T1-T5): the user plays it on I:, then G pieces go into the add-on.
- Done = every C3 set built + vgsim-tested in order, every keyword working, installed on I:.

## Magus (the author asked)
**Not fixed yet.**
- Today: `declare.c` (ours, also in his engine source since 10.6.43).
  - Condition 1050 sorts the fighter's deck list by card id before the "choose a card from the deck" pick.
  - Action 520 records the pick and puts the order back; 1051 also restores.
  - It passes its self test on a fake fighter but was never confirmed in game, and testers still see the deck in order.
  - I:'s engine log has no declare lines yet, so we can't tell whether the sort runs on the list the pick screen reads, or whether the screen builds its list before 1050 runs.
- Fix the user picked: the pick shows **one copy of each card name, in a fixed order**, so neither the top card nor the copy counts show. Afterwards the full deck list is put back exactly, including the counts.
  - Hide / restore log lines go in, so one Magus game on I: proves it.
  - bug-desk-3 builds it in phase 1's engine port; then it goes to the author as a PR, but only on the user's OK, because sending is outward.
- The 3DS list (a "not in the deck" entry + G zone) is likely impossible inside the exe's deck pick: noted, not planned.
