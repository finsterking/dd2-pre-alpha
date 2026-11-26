# "Took nothing" on ability costs (2026-11-18)

Question: our own CPU AIs (0099 + ai_patches, AI 6000 + recipe) answer "took nothing" for ability COSTS; the author's fan AI never.
Does paying with the least valuable cards help?

## What the game does (traced, VGDD2.exe with authors_repo/.../re/vgre.py)
LuaCardList picks after a hook: 0x14013d100 -> (think+0x8f8c == 0) **0x1401395d0**. Weights sum > 0: a weighted DRAW
(r = rand[0, sum), call 0x1401397b8), not the highest weight. Sum <= 0: nothing if the pick is "up to" (+0x8f98), else a
15 x n fight_rand_b shuffle (0x1401399d4) = **random cards**. vgsim took argmax / the first card; reported to the C2 session,
which changed lua_ai.py (exe_card_pick) the same day. So in game an all-zero forced cost pays with random cards.

## Test: ai_patches/cost_cheap.lua
Only when every Cost weight <= 0 on the CPU's own ability: hand keeps shield, sentinels and the only next-ride card; rear-guards
rested first, then back row, low power; weights 1000 / 100 / 10 / 1 by rank (the game draws by weight).
vgsim/cross_patches.py (new BASE option), 15 own-AI decks, mirror vs greedy 100 + vs vintage CPUs 4 each:
- seed 97, old vgsim (first card): identical in 2700 of 2744 fights, no deck changed.
- seed 103, exe card pick (random): 1426 -> 1429 wins; differing fights only on 296 (42), s295 (46), s247 (26), 293 (8):
  296 -2, s295 +2, s247 +2, 293 +1. **No effect: not kept, not installed.**
Why: most all-zero costs choose between identical cards (Chrono: "hand Chronojet x3"). Chrono 247's ~49 cost picks per fight
come from its main phase hitting the 60-action cap (a loop, ~0.6 per fight), before and after the patch: that loop is the
real problem (not looked at yet).
