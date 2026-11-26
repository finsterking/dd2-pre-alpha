# CPU AI learning loop (vgsim.learn), 2026-11-11

User: "for ai training after each game look at what it did wrong make a note and improve with each game it plays, this
will make the ai learn and grow the more it plays."

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim.learn --deck 296 --games 40       # vintage recipe id, or s<id> for standard
    python -E -X utf8 -m vgsim.learn --deck 296 --report         # rewrite notebook.md only
    python -E -X utf8 -m unittest vgsim.tests.test_learn

What one run does (tools/vgsim/learn.py, reuses train.play_one / run_jobs, train_rules.paired, train_vintage5.merge_lua):

1. Rounds of `--batch` (10) games: the deck's own Lua AI (the file vgsim reads + what the notebook kept) vs `--p2`
   greedy, mirror deck (`--vs` for another), coach on the CPU side (look-ahead findings with gap >= 1, re-checked on fresh deals).
2. After each game the mistakes go into `tools/vgsim/runs/learn/<deck>/notebook.json` + `notebook.md`:
   empty "up to" picks (new `Recorder.empty_picks`: an ab_select that stopped with nothing taken while cards were
   offered), and coach findings (ab_use yes/no, ACT used / skipped, picks that stopped, board habits).
3. A mistake seen in `--min-seen` (2) games turns into a change: picks "best", rules no / yes / act_no / act_yes, or an
   existing patch (end main with an empty back circle -> boost_vanguard, over-guard -> guard_enough5; skipped when the AI
   already has it). Up to `--per-round` (4) per round.
4. Each change: `-n` (200) paired fights vs the current AI on seed set 31, kept at sign test z >= 2 and then z >= 1.5 on
   seed set 37. Kept = into the notebook (the next games play with it) and into `vgsim/ai_patches/plan.json` for that
   AI number. A rejected change is tried again once its mistake has shown up in twice as many games.
5. The notebook carries over between runs: run it again and it keeps learning from where it stopped.

Not automatic: the game install. Own AI 6NNN: `mod_pipeline/own_ai.py build on`, then `quick_install.py --changed
own_cpu_ai` with the game closed. Shared AI files: `ai_training.py build` + `verify`, then `quick_install.py --changed shared`.
When the AI file vgsim reads changes (install / rebuild), the notebook's kept list is taken as "in the file now" and cleared
(otherwise it would be applied twice). The run prints a warning when the AI number is shared with other decks.

Later the same day: re-tries move both seed sets by 100 (a retry on the same seeds only repeated its result), a change that
altered no fight is never retried, and a new mechanism reaches old notes (a note takes the newest mapping each time it shows
up). New patch `ai_patches/no_reride3.lua` (late "ride, better no ride"): with a grade 3+ vanguard, grade 3 ride weights -> 0.

Limits: mistakes with no mechanism (ride timing, trigger power, attack order, cost choice) are noted but not turned into
changes; act_yes only matters where the AI declined an offered ACT.

## First run: 296 Misaki Yggdrasil (AI 6296), 40 games

Two runs (40 + 20 games, logs runs/learn/296_run1.log / 296_run2.log): 42 of 60 won vs greedy, 0 crashes, no empty
picks left (the 2026-11-11 picks fix holds). 10 changes tested on 200 paired fights each, none kept:
boost_vanguard closest (132 -> 140, 14 lost->won / 6 won->lost, z 1.79; tried again on seeds 131/137 once seen in 16
games, 14 so far); act_yes EB12/016 #1 Pray Angel hurts (z -2.71), act_no EB12/005 #0 Nyx hurts (z -3.14), act_yes
EB12/001 / EB12/005 change nothing (the AI already uses them when the coach would). plan.json untouched.
Most-noted mistake: "ride, better no ride" (15 games, late re-rides of Nyx / Yggdrasil over a grade 3). Patch no_reride3
tested 125 vs 132 of 200 (z -1.35): the coach's advice does not hold in the paired fights, not kept.

## vgsim Studio

AI Lab: "AI learning" card (pick a CPU deck, games, Start learning = `vgsim.learn` job) and a notebooks table (games, won %,
won per round, tested, learned, Notebook button opens notebook.md). Console: learn, never (abilities never completed),
check_own_ai. Server: `learn_notebooks` API, COMMANDS entries may name a `module` (run as `-m <module>`). The AI Lab's old
"Coming next" roadmap (lookahead / coach / AI mod, all built) is gone. Undo: ui/app.js.before_learning.

## Chain run (all eight own-AI vintage decks)

296 +20 games, the others 30 each (logs runs/learn/<deck>_chain.log), 0 crashes. Two changes KEPT, in plan.json, NOT installed:
- 6173 (173 Misaki Tsukuyomi): picks BT03/071 #0 "best" (Goddess of the Crescent Moon, Tsukuyomi: its pick took nothing)
  122 -> 129 of 200, z 2.33, confirm z 1.94.
- 6170 (170 Mordred Phantom): guard_enough5 (stop over-guarding) 138 -> 147, z 2.50, confirm z 2.31.
Nothing kept for 296, 292, 290, 293, 691, 291 (won 54/80, 16/30, 19/30, 19/30, 11/30, 11/30 vs greedy).
INSTALLED 2026-11-11 (own_ai.py build on + quick_install.py --changed own_cpu_ai): the installed 6173 / 6170 play the
learned versions fight for fight (40 of 40 each on the test seeds). Not yet seen in the game.
