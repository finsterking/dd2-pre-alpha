# How we train a vintage CPU AI (method from the GoldenKnight rounds, 2026-11-23/24)

Worked out on Tristen's GoldenKnight (recipe 297, AI 6297). Use the same steps for the other vintage CPUs.
Everything runs in vgsim (never the game). Details of that deck: memory note `tristen-taiyou-goldenknight`.

## Ground rules

- The game builds a fresh Lua state for every AI decision: no search in the game. A rule = table lookups and sums in a
  Lua patch (`tools/vgsim/ai_patches/*.lua`): wrap the `FightLuaUpdate_*` hook, call the original first, `pcall` the change.
- The game DRAWS its choice by weight: weights must be steep (1000 / 100 / 10 / 1), else the choice is near random.
- Think time must stay flat: every test prints "think time: N ms per decision" (plain AI about 0.8 ms).
- Check a new patch loads before any run (`lupa` `load`): a syntax error makes the AI lose every fight. A runtime error
  inside `pcall` is silent = "no effect": smoke-test once with a copy that prints `pcall`'s result (4 fights).
- Heavy runs: one at a time under `heavy.lock`, through `tools/capped.py`, in a visible Terminal tab. Env for G decks:
  `VGSIM_POOL=author` and `VGSIM_G_TEST=1`. `python -E -X utf8`, never `python3`.

## The three tests (weakest to strongest)

| Test | Command | Fights | Use |
|---|---|---|---|
| Mirror vs greedy | `python -m vgsim.gk_check 200 patchA+patchB` | 200 | quick screen (2.5 min) |
| Field vs the vintage CPU decks, their own AI | `python -m vgsim.gk_check --field 120 patches` | 120 | quick screen (2 min) |
| Every vintage deck list (decks/*.txt, from_games, library) | `python -m vgsim.gk_check --lists 2 patches` | 844 | the deciding test (11 min) |

- `--lists` writes `runs/gk_lists.csv` (per list); keep the baseline copy (`runs/gk_lists_shipped.csv`) and compare
  list by list (same seeds = paired). Paired z under 2 = no gain.
- **Lesson (cost us two false wins):** +4 / +5 points at 200 / 120 fights is luck. gk_callpos scored 68 vs 64 and 78 vs 73
  in the small tests and 628 vs 626 of 844 in the deciding one. Ship only on the 844-fight test.
- Scripts (set env + lock, log to `Tester Pack\logs`): `output/addon/tristen_gk_round3.ps1 patchlist ...` (mirror + field
  for each patch list on top of the shipped one), `tristen_gk_lists.ps1 [full patch list]`, `tristen_gk_decks.ps1 name ...`
  (deck variants, see below).

## Finding what to fix

1. **Ceiling:** `gk_check --ceiling 40` = the look-ahead player with the same deck in the mirror (GoldenKnight: 80 % vs
   our 64 %). The gap is the most a rule AI could still win.
2. **Coach:** `gk_check --coach 16` = the look-ahead names decisions it would make differently, by shape, with examples.
   Good for finding habits (GoldenKnight round 1: guards on top of a perfect guard, re-rides).
3. **Room per decision kind:** `gk_check --room 100 3 attack,guard,main,trigger,skills,ride` (`tristen_gk_room.ps1`) = our
   AI plays, the look-ahead overrules ONE kind of decision. The win rate over the plain AI = what a perfect rule for that
   kind could win; the overruled decisions land in `runs/gk_room/<kind>.jsonl` (ours -> better, gap). Do this BEFORE
   writing rules for a kind. GoldenKnight: no kind gave more than +7, so no single rule could.
4. **Losses by opponent:** `runs/gk_lists.csv`: which sources / lists it loses to (GoldenKnight: G-era test lists 63 %).

## What worked, what did not

- Worked (round 1, +30 points mirror, +46 field): rules for plain blunders a human never makes, found by watching
  fights and by the coach: no guardians on top of a perfect guard, ride the boss / no re-ride, Stride at all (the game
  never strides without a `FightLuaUpdate_Stride` hook), G guard, steep Stride / pick scores, boost the vanguard.
- Did not work: mulligan, lethal guard, face attacks, count / fill / early / call rules, trigger power patches, keep
  shield in hand, skill-call placement (all noise in the tests).
- Did not work: distilling the look-ahead into a table (`vgsim/gk_learn.py` records gap = act minus stop per decision,
  `vgsim/gk_fit.py` fits a logistic sum per kind + per-skill means, `ai_patches/gk_score.lua`). The fitted main-phase rule
  ("one more call after Stride") LOST 10-16 points. Why: `lookahead.py` plays greedy for both sides only to the end of
  the current turn, so it never sees the cost of a thin hand in the opponent's turn. A rule right for the searcher is
  wrong for the rule AI. If this is tried again: score moves with OUR AI playing on, through the opponent's next turn.
- The fit itself is a useful check even when the patch loses: on the held-out seed it shows how often the rule and the
  current AI agree with the look-ahead per kind (guard: AI 78 %, rule 61 % -> drop the guard rule before testing).

## Order of work for another vintage CPU

1. Baseline: mirror 200, field 120, lists 844; note think time.
2. Make sure the deck's mechanics run at all (Stride / G guard / Legion / Limit Break hooks, card rows for cards the AI
   script does not know: `super_decks.deck_fix`, `gk_check --rows`).
3. Coach 16 fights -> write rules for the plain blunders only; test each alone (mirror + field), then the survivors on lists.
4. Room run -> only if one kind shows +10 or more, look at its jsonl for a pattern and write one rule.
5. Stop when the room run is flat. After that the deck list is the lever (variants in `runs/gk_decks/`, env `GK_DECK`,
   `tristen_gk_decks.ps1`), then personality / difficulty settings.

## Round 2026-11-24: Leon 720 / 721, Harvey 293 (the method works on other CPUs)

List test, 844 fights, paired per list (baselines `runs/gk_lists_r<recipe>_base.csv`, each run kept as
`runs/gk_lists_r<recipe>_<config>.csv`; compare any two with `output/addon/paired_lists.py`):

| Deck | Before | Shipped rules (on top of its AI) | After | Mirror / field before -> rule alone |
|---|---|---|---|---|
| Leon 720 Maelstrom | 349 (41 %) | ride_grade + stand_rested + gk_guard_pg | 570 (68 %) | stand_rested 126/39 -> 134/44 |
| Leon 721 Tetra-drive | 426 (50 %) | ride_grade + gk_guard_pg | 607 (72 %) | ride_grade 130/56 -> 157/60 |
| Harvey 293 Dungaree | 551 (65 %) | ride_grade + gk_guard_pg + no_reride3 + stand_rested | 750 (89 %) | ride_grade 118/71 -> 141/82 |

- Each added rule beat the stack before it (paired z 2.3 to 8.9). Think time unchanged (0.84-1.01 ms).
- `ride_grade.lua` (new): below grade 3, ride the next grade when one is offered. The biggest single lever found so far
  (+98 to +100 of 844 alone). The installed AIs often rode a grade 1 as the grade 2 ride.
- `stand_rested.lua` (new): a stand trigger stands a rested front unit. `gk_guard_pg` (GoldenKnight's) won on all three.
- Dropped: `call_front` / `g3_call` on 720 (reach the hook, never fire: identical numbers), `boost_vanguard` (mixed),
  `no_reride3` on 721 (field 56 -> 48).
- Lesson: on a CPU nobody has trained yet the plain blunders are worth far more than on GoldenKnight; screen every
  existing patch (one config each, `output/addon/tristen_cpu_screen.ps1 720=a,b,c 721=...`), then lists on the
  survivors and their stacks (`tristen_cpu_lists.ps1 720=a/a+b ...`).
- Building: plan.json `vintage.files`, then `output/addon/build_1_8_24_T.ps1` (prep + pack + `check_cpu_rules_built.py`,
  which proves the rules are in the built AI files; vgsim reads the installed archive, so it cannot).

## Limits of the tools today

- `gk_check.py` takes any installed recipe (env `GK_RECIPE`, `GK_REG`; a patch list goes on top of its installed AI).
  `--lists` with a recipe overwrites `runs/gk_lists_r<recipe>.csv`: keep the `_base` copy (the lists script does).
- vgsim's took_nothing samples do not name the skill that asked (AbilityTarget on 721: random own rear-guard picks).
- Mirror: our AI always goes first (`first=k % 2` and `me = k % 2`); field and lists swap seats properly.
- `--lists` opponents are played by greedy, not by a CPU AI or a human.
- 158 of the 575 vintage list files are skipped (cards not in the author pool).
