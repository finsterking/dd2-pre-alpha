# CPU AI changes (vgsim/ai_patches) — INSTALLED 2026-11-07

Each `.lua` file is a change to the game's CPU AI, written as Lua that runs after the AI files (and again before every
think, because the game builds a fresh Lua state for each one). `plan.json` says which AI file gets which change;
`tools/mod_pipeline/ai_training.py` builds the overrides; the full story is notes/ai/ai_training_20261107.md.

| file | status | what |
|---|---|---|
| guard_budget4.lua | **installed, every CPU, standard + vintage** | at 4-5 damage, takes guardians back out of the CPU's own Guard answer when the rest could not stop the attacks still standing |
| boost_vanguard.lua | **installed, AI 0310 / 0810 / 1210** | calls a booster behind the vanguard instead of ending the main phase with that circle empty |
| ability_rules.lua | **installed (rules in plan.json)** | per-card rules by card id: yes / no (AUTO costs), act_no / act_yes (ACTs) |
| pick_rules.lua | **installed (picks in plan.json)** | picks for abilities the generic AI scores all 0 ("choose nothing") |
| raging_pick.lua | **installed, AI 0099 (vintage)** | Raging Form Dragon #0: ride the Raging Form from hand after paying |
| raging_order.lua | **installed, AI 6170 (2026-11-15)** | Raging Form ready: rear-guards attack before the vanguard; its retire cost takes rested units first (notes/ai/ren_raging_order_20261115.md) |
| wave_order.lua | **won the list test 2026-11-24 (Leon's Anger-boil G, AI 6722)**: 638 -> 694 of 844 (z 5.8) | Blue Wave decks (VGFIX_WAVE): rear-guard 1st, vanguard 2nd, Foivos 3rd, rear-guard 4th, vanguard 5th, Foivos 6th |
| wave_trigger.lua | not used (2026-11-24: 694 -> 682 of 844, z -2.1) | Blue Wave: the vanguard's drive triggers to a standing Foivos / front rear-guard |
| ride_grade.lua | **won the list test 2026-11-24 (Leon 721, Harvey 293)**: 721 426 -> 526 of 844 alone, 293 551 -> 649 (z 8.0 / 7.6) | below grade 3, ride a unit of the next grade when one is offered (no lower-grade ride) |
| stand_rested.lua | **won the list test 2026-11-24 (Leon 720)**: 349 -> 390 of 844 alone (z 4.2), +41 on top of gk_guard_pg (z 4.1) | a stand trigger stands a rested front unit (rear-guards first, most power) |
| gk_guard_pg.lua | **AI 6297; won the list test 2026-11-24 on 720 / 721 / 293** (z 7.9 / 8.2 / 6.4 alone) | no guardians on top of a perfect guard; a chosen sentinel goes alone |
| trigger_hit.lua | not used (lost on 9 decks, 146 z -3.4, 2026-11-15) | trigger power to the attacker when it turns a miss into a hit (drive checks left counted) |
| guard_at4.lua | candidate in learn.HABITS, never kept (2026-11-15) | 4+ damage, 5+ cards: add the smallest guard that stops a hit |
| guard_more.lua | not used: BLOOD 291 / 691 +11 % vs greedy (z 3.9 / 4.0 held out) but 291 vs CPU decks z -1.9 (2026-11-15) | guard_at4 from 3 damage / 4 cards, perfect guard from 4 damage |
| call_front.lua | not used (fires almost never; z 1.3, 2026-11-15; looser gates "call_front2" 2026-11-18: 74 up / 76 down over our 15 decks, worse vs CPUs, deleted) | call a grade 2+ attacker to an empty front circle instead of ending the main phase |
| no_guard_budget.lua | test only: guard_budget4 off loses (z -4.2) | switches guard_budget4 off |
| guard_budget.lua | superseded by guard_budget4 | 5 damage only |
| boost_g1.lua | not used (no gain) | boost with grade 1+ only |
| raging_rested.lua | not used (raging_pick wins) | Raging Form only after three rear-guards attacked |
| trigger_no_double_shield.lua | not used (no measured gain) | trigger hooks counted guardian shields twice |
| keep_guard_shield.lua | not used (no gain: 66.2 -> 66.4 %, 41 of 44 deck/seed runs identical, 2026-11-13) | Super mod AI agNeedForGuard: no call from hand that leaves less than 10000/20000/25000 shield at 3/4/5 damage |
| cost_cheap.lua | not used (no effect, 2026-11-18: 15 own-AI decks, 2,744 paired fights with vgsim's exe card pick: 1426 -> 1429 wins; most all-zero costs choose between identical cards, Chrono's thousands come from its main-phase loop) | AI weighted every Cost card 0: pay with the least valuable (hand keeps shield / sentinel / only next ride; rested, then back-row rear-guards), steep 1000/100/10/1 weights because the game draws by weight |
| front_list_copy.lua | not used (no effect with the game's fresh state per think) | CheckFrontCircle_G1Over list copy |

    cd "Modding Stuff/tools"
    python -E -X utf8 -m vgsim train --decks cpu --p1 lua@guard_budget4 --p2 greedy -n 100   # measure one change
    python -E -X utf8 -m vgsim.train_rules round2                                            # per-card rule search

`_exp/final_vintage_NNNN.lua` = the vintage version of each AI file (`ai_training.py export`); since the install, plain
`--p1 lua` already plays the trained AI (vgsim reads the installed files).

## Standard and vintage versions

Every AI file gets one block: `if Fight.GetRuleKind() == eRuleKind_Vintage then <vintage> else <standard> end`. The
standard version is guard_budget4 alone (it leaves any guard answer that holds G-zone cards alone, since vgsim cannot
test G guards). AI 0099 is shared by standard 248 / 249 / 294 / 295 and vintage 170 / 173 / 290 / 291 / 293.

## Own AI file per CPU deck (mod own_cpu_ai, installed 2026-11-07)

User: "each one should have its own ai none should share one", "as long as there seperate from the games current ai and can be
toggled off". The CPU decks we added shared AI 0099 (standard 248 / 249 / 294 / 295, vintage 170 / 173 / 290 / 291 / 293 / 691)
or retail 0098 (Chrono 247). With mod `own_cpu_ai` on, each plays its own pair fight_ai_6NNN.bla + fight_ai_var_6NNN.bla
(6000 + recipe) from `mods/own_cpu_ai/resources`, made by `tools/mod_pipeline/own_ai.py build` from the same base with only that
number's plan.json entries ("6170" raging_pick, "6291" / "6691" act_no BT06/094, "6294" Tristen's kept training).
build_presets.py, when the mod is on, writes the decks' AI field in that preset's recipe tables and the cpu_versions.tsv "ai"
lines; the shared tables are not touched, so off = 0099 / 0098 as before. In the launcher it is one switch with
Updated_Fighters ("CPU opponents"). Check: `python -E -X utf8 -m vgsim.check_own_ai` (each own file plays fight for fight
like the shared one did; Tristen's = shared + his training). After a plan.json change: `own_ai.py build`, then
`quick_install.py --changed own_cpu_ai` with the game closed.

## Install / undo

- Build: `python -E -X utf8 tools/mod_pipeline/ai_training.py build`, then `ai_training.py verify` (each built file must
  play exactly like the patches), then `ai_debug.py on|off <lupa folder>` for 0099, then `quick_install.py --changed
  shared` with the game closed. build_presets.py adds the files in ai_training_files.json to the shared mod's list.
- Undo: `ai_training.py remove` (deletes the 126 overrides), empty `vgsim/ai_patches/plan.json`'s entries and rebuild 0099
  with ai_debug.py, then quick_install. The 0099 file before the change is the retail wrapper ai_debug.py builds.
- AI 5032 (Updated_Fighters' Yuki) is not changed: it belongs to that mod.
