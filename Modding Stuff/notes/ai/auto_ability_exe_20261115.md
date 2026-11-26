# AUTO abilities and the CPU AI in VGDD2.exe (2026-11-15)

Traced with `authors_repo/VGDD2-Fan-Mod/re/vgre.py` (VGDD2.exe Steam 1.7.2). Settles the "AUTO question" from
`fan_ai_in_vgsim_20261115.md`. Addresses are not in names.txt (that file lives in the author's upstream clone).

## How a request reaches a Lua hook
- Request switch 0x1401483e0 (think+0x278 = request kind). Each case calls the thinker's vf51 (+0x198) with a
  "kind"; FighterThinkAI vf51 = **0x14013fb50**: a 0x34-pair table (kind -> hook index) on its stack, special
  remaps for kinds 0x10 / 0x1d / 0x20 / 0x2f, pending hook at think+0x6d94, then 0x14013f500 (prepare lists per
  hook, switch hook-9) and 0x14013e110 -> 0x14013d100 (run `FightLuaUpdate_<name>`, name table 0x140765850,
  0x31 bytes each, runner 0x1401730a0) -> 0x14013d3d0 (read the answer, switch hook-2).
- Hook indexes: 26 AutoAbility, 27 ConfirmAbility, 28 Cost, 42 SelectWindow, 43 AlchemagicCheck, 48 CostSelect
  (full list 0..49 in the name table).
- Kinds that matter here: **0x19 -> 26 AutoAbility** (request **16**, 0x140141ce0), 0x24 -> 27 ConfirmAbility
  (request 18, answer always result 0x13), **0x21 -> 42 SelectWindow** and 0x1a -> 42 SelectWindow,
  0x1c / 0x1e -> 28 Cost, 0x20 -> 48 CostSelect, 0x1f -> 43 AlchemagicCheck.
- The old note said "request 25 = AutoAbility": wrong. Request 25 passes kind 0x2c (-> 32 AbilitySelect).

## FightLuaUpdate_AutoAbility = which waiting AUTO resolves next
- Request 16 candidates = the waiting AUTOs of the request (request +0x338 count, +0x340 cards, +0x4db0 waiting index).
- List builder 0x14013e910: one 0x28-byte AbilityList entry per candidate (+0 card, +8 ability index,
  +0xc **mandatory** byte = ability vf+0x88, +0x10 SetWeightAbility value = 0, +0x14 / +0x18 granted source).
  think+0x8f90 = +0x8f94 = 1 (pick one), +0x8f98 = 1 if **no** entry is mandatory.
- vf+0x88 = 0x1400afed0 -> 0x1400abe70: kind 2 (AUTO), no N/Turn limit (row flags low half 1/2/3 = vf23-25),
  keyword (row +0x18) not 20 / 32, step-0 cost count (step +0xf4, vf+0x58 0x1400afe10) == 0. So "mandatory" =
  an AUTO without a cost and without a per-turn limit (the "may" flag 0x10000 is not tested).
- Weights: `AbilityList.SetWeight` (0x140174240) writes the shared weight array think+0x8f08 (count +0x8f14, data
  +0x8f20), sized to the candidate count and zeroed by 0x14013e5b0. No pseudo entry here.
  `AbilityList.SetWeightAbility` (0x1401828c0) writes entry +0x10. **Nothing in the pick reads +0x10**: it is
  only read back by GetWeightAbility. Both start at 0.
- After the hook (hooks 10 StartupAbility and 26 AutoAbility, 0x14013d320):
  1. 0x14013c8c0: if some entry is activatable and no weight among the first n-1 is > 0, drop the
     non-activatable entries (with their weights).
  2. 0x140139bc0 (think+0x8f8c == 0; else 0x14013bb70): sum = all weights. If sum > 0: r = rand[0, sum) on
     FightRand fighter+0xa10 (0x1401539a0); walk i = 0..: stop at the first i with r <= w[i], else r -= w[i].
     So entry i wins with w[i] + 1 of the rolls when it is first, an off-by-one. Negative weights add to r.
     If sum <= 0: no pick when nothing is activatable; else shuffle (15 x n swaps, fight_rand_b) and take the first
     = a **uniform random** activatable entry.
  3. Answer reader 0x14013de70: picked entry -> waiting index -> result 0x11.
  4. No answer: 0x140141ce0 takes the **first** mandatory waiting AUTO (result 0x11), none -> 0x1e.
  5. The asker 0x14031ce00 (FightActAbilityAutoAbility vf38 0x14031d000, state 0) raises request 16 for a lone
     waiting AUTO too. Result 0x11 -> state 2 (resolve it); anything else -> state 3: 0x1401368e0(list, 0) resizes
     the player's waiting list to 0 = **every waiting AUTO of that player is dropped**.
- So: with a mandatory AUTO waiting, the hook only orders (weight 0 = lower chance to go first, a random mandatory
  one when no weight > 0). With only optional AUTOs waiting (cost or N/Turn) and no weight > 0, all of them are
  **dropped**: weight 0 declines a lone costed AUTO (the old vgsim model was right for that case).
  The author's FAN brain `auto_decide` ("weight 0 = declined") holds for the same cases.

## "Pay this cost?" = SelectWindow
- Cost payment asks request 17 (0x1401420d0), sub-states think+0x110: 0 start (0x140141450 -> 1 Alchemagic check or
  3), 3 = 0x140146420 (cost_request_build; cost kind 0x26 -> 6 CostSelect; request +0x1876 flag off -> 4 Cost
  directly, no question; else -> 7), **7 = 0x140145e20 SelectWindow (kind 0x21)**: answer 0 = yes -> 4 (Cost per
  card) if ability_costs_payable, else result 0x1e; answer 1 = no (think+0x6d86 = 1 -> back to 3), 8 = pay (0x12).
- vgsim before this: AUTO "cost/optional" asked AutoAbility (decline when every weight <= 0), AUTO order had no
  hook (first waiting). Both to be aligned with the exe (status at the end of this note).

## Not traced (marked INFERRED in vgsim)
- Hardcoded abilities (no step rows in vgsim) count as mandatory unless they ask a cost question.
- Dropping several: vgsim answers "no" at each dropped AUTO's cost / optional question; one that asks nothing
  (N/Turn or keyword 20/32 without cost or "may") still resolves in vgsim.
- Which AUTO "you may" questions without a cost reach SelectWindow (select mode 0x20 -> kind 0x1d is remapped in
  0x14013fb50 by request+4): vgsim keeps SelectWindow for them, as for ACTs.

## Status (2026-11-15, end of day)
- vgsim `lua_ai.py` aligned: `exe_ability_pick` (the draw above, the AI player's own rng), AUTO order now calls
  AutoAbility, `abil_wa` starts at 0, AUTO cost / optional -> SelectWindow. Tests: 672 OK (10 skipped),
  `test_exe_ability_pick` + `test_auto_cost_is_select_window` replace the old weight-0-declines test.
- Retail (AI 0099): `Common_AbilityActive` -> SetWeight(i, GetWeightAbility(i)) after `AutoAbility_Special` sets 1;
  `Common_SelectWindow` -> Command.SetIndex(SelectWindow_Special(cardEnum, 0)). So retail declines through
  SelectWindow_Special. Our AUTO "no" rules gate AutoAbility_Special (ability_rules.lua, hao_auto.lua,
  raging_rested.lua, ai_debug.py 0099 gate): that DOES decline in game when no mandatory AUTO waits beside it
  (first version of this note said "no decline in game": wrong, before state 3 was traced).
- `ai_patches/sw_gate.lua` (VGFIX_RULES yes/no on SelectWindow_Special), installed AI vs + sw_gate, seed 61,
  run in the FIRST vgsim version (AutoAbility never declined; superseded, redo in the corrected model):
  decks 132,146,291,292,691 (`runs/train/super_compare_61`), 0 errors:
  vs greedy 144 -> 147 (8 up / 5 down, z +0.83); vs CPU decks 118 -> 126 (12 / 4, z +2.00).
  Flips: 291 14, 691 11, 292 4; 132 (AI 310, BT02/051 #0) and 146 (1810 yes-rules) unchanged in all 80 fights.
  Below the keep bar vs greedy (z >= 2): candidate only, nothing built or installed.
- Corrected vgsim (same day): `mandatory_auto`, lone waiting AUTO asks AutoAbility before its cost question,
  `_auto_order` drop-all; StartupAbility uses the exe draw too (its ACT list sets +0x8f98, so every weight <= 0 =
  no ACT, as before; only highest-weight -> weighted draw changed). `ai_patches/act_argmax.lua` = old ACT model
  for paired tests. Tests 672 OK.

## Results in the corrected model (2026-11-15)
- ACT pick, `lua@act_argmax` (old) vs `lua` (exe draw), all 30 vintage CPU decks, seed 62, 40 + 40 fights each
  (`runs/train/super_compare_62`), 0 errors: vs greedy 759 -> 759 (0 / 0), vs CPU decks 605 -> 605 (2 / 2);
  13 of 2,400 paired games changed at all. The draw almost never differs from the highest weight in practice.
- sw_gate redo (seed 61, decks 132,146,291,292,691; first-model run kept in `super_compare_61_firstmodel`):
  vs greedy 149 -> 148 (0 / 1, z -1.00), vs CPU decks 126 -> 125 (1 / 2, z -0.58). The installed AutoAbility gates
  already decline: sw_gate **rejected**.
- FAN brain vs base AI, seed 32 again, 40 + 40 fights per deck (`runs/train/super_compare_32`, first-model run in
  `super_compare_32_oldmodel`), 0 errors / fallbacks / host gaps:

| FAN | base | vs greedy (base -> brain) | up / down | z | vs CPU decks | up / down | z |
|---|---|---|---|---|---|---|---|
| 701 | 6170 | 25 -> 19 | 3 / 9 | -1.73 | 31 -> 17 | 3 / 17 | -3.13 |
| 702 | 6296 | 34 -> 17 | 1 / 18 | -3.90 | 24 -> 16 | 4 / 12 | -2.00 |
| 704 | 6292 | 29 -> 21 | 2 / 10 | -2.31 | 27 -> 13 | 4 / 18 | -2.98 |
| 705 | 6173 | 32 -> 18 | 0 / 14 | -3.74 | 20 -> 8 | 2 / 14 | -3.00 |
| 710 | 6293 | 30 -> 26 | 4 / 8 | -1.15 | 24 -> 22 | 6 / 8 | -0.53 |

  Same picture as before: the FAN brains play weaker than the trained base AIs in vgsim.

## Next-gain search (same day)
- AI 0099 is not used by any CPU deck in game (every vintage / standard CPU recipe has its own AI file), so the Super
  always-on gain on unknown decks (z +8.35 / +7.29) would not reach the CPUs testers fight. Not pursued.
- Learn notebooks, all 26 decks summed (gap): guard too much 7,347; too little 6,183; end main with callable units
  5,921 (back) + 4,773 (front); re-ride 3,743; trigger power to a standing unit instead of the attacker 2,688.
- `ai_patches/power_attacker.lua` (own turn: trigger power always to the attacker), all 30 vintage decks, seed 63,
  40 + 40 each (`runs/train/super_compare_63`), 0 errors: vs greedy 882 -> 796 (38 / 124, z -6.76), vs CPU decks
  579 -> 509 (59 / 129, z -5.11); worse on 26 decks. **Rejected**: retail Common_PowerUp (attacker only while it
  is below the target's power, shields included) is better; the coach's trigger notes are noise.
- Guard: guard_enough5 already in plan.json for most decks; guard_more / guard_lethal / no_guard_budget / guard_at4
  rejected before. Main-phase calls: boost_vanguard / call_front rejected before.
