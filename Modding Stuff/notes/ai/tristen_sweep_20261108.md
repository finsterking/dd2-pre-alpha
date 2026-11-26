# Tristen (recipe 294) vs every standard CPU deck, 2026-11-08

`python -E -X utf8 -m vgsim.tristen_sweep 40 13` (tools/vgsim/tristen_sweep.py). Kept AI (act_no Wolfuld Genius, picks
Grand Arms / Winston), both sides the CPU AI, 40 fights per deck, 113 standard decks that have a CPU AI. Table:
tools/vgsim/runs/train/tristen_sweep_13/results.md.

- Overall: 55.9 % (2,527 of 4,520 fights).
- Weakest: Seraph Snow 101 / 100 (0 / 15 %), Favrneel 43 (18 %), Eva 75 (22 %), Youthberk 104, Alden 123 (25 %).
- Strongest rows (95-100 %: 49, 88, 89, 94, 57, 59, 61) are NOT reliable: the opponent barely plays in vgsim (deck 94 makes 0
  calls a fight; standard coverage is 800 ability codes short). Do not tune against those rows.
- play_set_order.lua (tools/vgsim/ai_patches, NOT in plan.json): Machineries Factory was never played because
  make_ai_table.py rows a 0-shield grade 1 order like a perfect guard. With the patch it is played once a fight, but the gain
  is small: mirror vs greedy +18 (z 2.04, seed 3) and +6 (z 0.72, seed 5); vs standard CPUs +16 (z 1.31) and +14 (z 1.18).
- Next: look at the fights lost to 100 / 101 / 43 / 75 (play-by-play) for real mistakes; lethal hit with no shield 0.24 per fight.

## Leak hunt (2026-11-08, after the sweep)

Tools: `vgsim/_lostlog.py RUN OPP N` (replays the N-th recorded loss with the log), `vgsim/tristen_vs_look.py`,
`vgsim/tristen_patch.py PATCH` (kept training +/- one ai_patch: mirror vs greedy + 8 standard CPU decks, paired).
Note: a fight row's `seed` is already the combined seed (seed * 100003 + k); do not multiply again. A script that runs
run_jobs needs an `if __name__ == "__main__"` guard or the process pool dies.

- vgsim's look-ahead player on Tristen's deck vs 8 of the hardest CPU decks (30 fights each, same shuffles):
  look 102 / 240 (42 %), Lua AI 47 / 240 (20 %). So the Lua AI plays his deck well below what is possible.
- Differences per fight (look vs Lua): mulligan cards 0 vs 2.3; sets orders played 0.79 vs 0; boosters called to the front
  0.65 vs 2.2; non-booster called behind 0.10 vs 0.53; calls over an existing unit 0.52 vs 0; guards that stopped a hit 4.6 vs
  2.4; damage taken 5.0 vs 5.6.
- Tested and REJECTED: keeping the opening hand (no mulligan): mirror -20 wins (z -1.8), all CPUs -54 (z -3.0). The AI's
  mulligan is fine.
- Set order: small gain (see above), patch kept but not in plan.json.
- Not yet tested: call positions (the game's own MainPhase_SetPosition decides; retail logic, hard to patch blind), the
  card priority rows of his deck (make_ai_table.rows_for gives every card its grade-based prio / guardPrio / call / hand
  numbers, no per-card tuning), guard answers (guard_budget4 was only trained on vintage).

## Set order installed (2026-11-08) - what was wrong

- Machineries Factory's effect was never used by the CPU: the Lua AI answered "stop" at the search (all choice weights 0),
  so he played the order, looked at 7 cards and revealed nothing every time. vgsim does model set orders and their effects
  (greedy reveals an Armed Arms 94 / 130 times).
- Fix = play_set_order (plan "files" 6294) + picks D-BT11/047 #1 and #2 "best" (plan "picks" 6294).
  Paired on base AI file 99 (`lua:99@...`): mirror vs greedy 114 -> 135 (z 2.49) and 133 -> 166 (z 3.71); vs 8 standard CPU
  decks 288 -> 368 of 800 (z 6.81) and 312 -> 361 (z 4.16).
- TRAP: once own_cpu_ai is installed, deck s294 plays AI 6294 and its block already holds pick_rules / ability_rules wrappers
  (same global names), so a test patch layered on `lua` with the same names is silently skipped. Layer tests on `lua:99@...`.
  Every Tristen test done after ~09:11 on 2026-11-08 with plain `lua` as the base was invalid; the ones above are redone.
- Install state: ALL INSTALLED (own_cpu_ai reinstalled with the game closed, 2026-11-08); live AI 6294 reveals Armed Arms from Machineries Factory.
- Plan backup before the change: output/backups/plan_before_set_order_20261108.json.

## Armed Arms front row + persona ride (2026-11-08, user report after playing Tristen)
User: no persona ride, Armed Arms called to bad circles instead of standing in front for more attacks.
- vgsim: persona ride offered 16 times in 30 fights, taken 16 of 16 (needs a 2nd Grand Arms in hand while vanguard is Grand Arms; only 3 in the deck).
- vgsim: Armed Arms go front when a front circle is free; to BL/BR only when both front circles already hold G1s (Call_Card calls G1 boosters first). Retail Move swap fixes some. Machineries Factory #2 never fired in 8 fights.
- Tried armed_call.lua (Armed Arms called first), armed_pos.lua / armed_front.lua (front weights): paired vs base, mirror 135 -> 129 (z -2.1) / 100 (z -3.7); 8 CPUs 368 -> 366 / 280 (z -6.1). REJECTED, not in plan.json. persona_ride.lua written, untested, not installed.
- Not reproduced in vgsim; needs the real-game log (which turn, hand, which circles).
