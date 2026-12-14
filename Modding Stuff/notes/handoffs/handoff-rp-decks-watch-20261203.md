# Handoff: RP CPU decks, watch pass for non-human moves (2026-12-03)

From the RP vintage decks session (e238661c, status RED) to its replacement. Coordinator = Commander (local_d0f49b41-903a-46e0-8a43-ec1b9ecd9de2).

## Your task (commander, 2026-12-03)
"the watch.py pass for other non-human moves, all 12 decks + Leon 6720-6722, fixes for the next pack."
- 12 decks = the 11 RP decks (recipes 723-733 / AI 6723-6733) + Tristen's GoldenKnight (recipe 297 / AI 6297).
- Leon = recipes 720 / 721 / 722 (AI 6720-6722; see memory leon-anger-boil-g-deck, anime-fighter-cpus).
- Record fights (vgsim viewer pages), watch them like a player, list every move a human would not make, write a rule
  per blunder, test it. Acceptance (user rule, memory feedback-ai-plays-like-a-player): looks like a player AND paired
  862-list z > -2 vs the shipped stack. Hand the winners to the commander for the pack AFTER 1.8.42-T.

## State
- 1.8.41-T INSTALLED on I: (all 11 decks + 6297 stand_rested+pick_fix). Commander's row bug (one deck per fighter in game) fixed
  in addon_fighters.fill_columns for the next pack.
- 1.8.42-T (built by the 13.3.1 adoption session local_83213539): handed over output/rp_vintage_decks_20261202/port/
  HANDOVER_1842.md + HANDOVER_1842b.md. ai/plan_entries.json = the full 1.8.42 stacks of 6723-6733. 6297 gets
  + column_call2, column_call4, column_floor11 after pick_fix.
- 1.8.42 stacks (after deck_<d>_rows, deck_<d>, S = stride+gguard+guard_enough5+gk_ride+gk_guard_pg+ride_grade+stand_rested):
  Sisters pick_fix+column_call2+column_call4+column_floor11 | Big Belly gk_pick2+pick_fix | Fenrir fenrir_engine (picker only)
  | SPARKING gk_pick2+pick_fix+cc4f | Altmile pick_fix+cc4f | Kouen gk_pick2+gk_fill+pick_fix+cc4f | Claret
  gk_pick2+gk_fill+pick_fix+retire_pick+cc4f | Nubatama gk_pick2+gk_fill+pick_fix+cc4f | Blau gk_pick2+pick_fix+cc4f | Bluish
  gk_fill+pick_fix+retire_pick+column_call2+cc4f | Luard ability_rules+pick_fix+luard_engine+retire_pick+column_call2+cc4f
  (cc4f = column_call4+column_floor11). GoldenKnight: deck_goldenknight+stride+gguard+unite+guard_enough5+gk_ride+gk_guard_pg
  +boost_vanguard+gk_pick2+stand_rested+pick_fix+column_call2+column_call4+column_floor11.
- Baselines for the next round = the 1.8.42 stacks: they have NOT been run as one config; run them first (lists + field) under a
  fresh config name (e.g. "v42" / "gkv42"), then compare each new rule against that.

## Where things are
- Work only in `Modding Stuff/bench_rpdecks` (private vgsim copy; patches in bench_rpdecks/vgsim/ai_patches, CSVs in
  bench_rpdecks/vgsim/runs) and `Modding Stuff/output/rp_vintage_decks_20261202` (decks/, ai/, port/, watch/, tools/, logs/).
- tools/watch.py = records N fights per deck vs the install's vintage CPUs into watch/*.html + watch/index.html. Its BEST table
  still holds the 1.8.41 stacks: update it to the 1.8.42 stacks above first. It has no Leon entry: Leon runs as an installed
  recipe (gk_check uses env GK_RECIPE=720 + spec "lua" / "lua@patches"; see bench_rpdecks/vgsim/gk_check.py _deck/_spec).
- tools/train.ps1 <decks> <tests> "<cfg>=deck_THISDECK+..." -j 5 = heavy lane, run_tests.py (field 120 / lists 862 fights).
  tools/light.ps1 <script> [args] = light lane (set $env:RP_NO_I='1' while your heavy job holds I:). tools/gk.py <deck> <cfg>
  --lists 2 <patches> = one gk_check in-process. tools/pz.py DECK BASE NEW [...] = paired z. tools/diag_columns.py DECK EXTRA N
  = same seeds with / without a patch, counts attacks / calls / hits from fight logs + dumps flipped-fight logs (logs/diag_*).
- Notes: notes/ai/rp_vintage_decks_20261202.md (every round, traps). Research per deck: side-session-notes/local_d0f49b41.../
  research_*.md. Memory: rp-vintage-decks, cpu-ai-training-method, feedback-ai-plays-like-a-player.

## Rules (team + user)
- NEVER launch the game; all testing in vgsim. Heavy runs only via lane.py in a VISIBLE Terminal tab (train.ps1 / light.ps1).
- Nothing outward, no commits, no deletes (list instead). Credit "Tristen". Ours only: no FAN AI versions.
- Don't write in sets/, source/mods, tools/vgsim (vgsim lead 2 owns it: report vgsim rule problems to the commander) or
  output/test_mods (card fixer). The commander ports into the packs.
- Only the paired lists test decides (z > -2 = ships if player-like; z >= 2 = real gain). Field numbers before/after 1.8.41-T
  do not compare (39 vintage CPU decks now, ours among them).

## Traps
- `python` in Bash / PowerShell now = C:\devkitPro\msys2\usr\bin\python.exe (broken). Use C:\Python314\python.exe;
  train.ps1 / light.ps1 pin it. `luac` is not on PATH.
- Windows file names ignore case: config names must differ in more than case (gk / GK overwrote each other).
- List names hold commas: never sum the CSVs with awk -F, (use pz.py).
- run_in_terminal takes literal lines only (no variables / parentheses); put logic in a .ps1.
- Lua hooks: calls from hand = FightLuaUpdate_Call_Position, calls by skills = FightLuaUpdate_AbilityCall_Position (Gold
  Paladin, Forerunner). The game draws by weight: set steep weights (1000 / 100 / 10 / 1). Fight.IsFirstAction() = turn 1.
- The AI attacks boosted columns first (Blau's battle-count skills need the vanguard late).

## User's in-game findings so far (all fixed)
Coel called to a front circle (column_call4: turn-1 Forerunner skill call); boss discarded after a search (pick_fix); stand
trigger on a standing unit (stand_rested); GB2 guard calling grade 3s to GC (pick_fix). "do the AIs only know how to rush and
pray" = wants columns, not lone front boosters.

## STATE 2026-12-04 (stop-and-save for the new Commander): nothing running, nothing half-done
- Shipped: HANDOVER_1842 + 1842b + 1843 are in 1.8.43-T (I: = DZ-BT13.3.1 + 1.8.43-T, vt107).
- Round 19 (pool 1.8.43-T, OLD stride.lua) DONE. Full table: output/rp_vintage_decks_20261202/port/HANDOVER_1844.md.
  f2 (final 1.8.43 stacks) = f1 on all 15 decks. ride_keep: 0 change everywhere (most likely never fires; unchecked).
  gd_trim: -8..+5, z > -2 except 6727 Altmile (z -2.3), sum -14. guard_take: 6720 -23 (z -2.3), sum -66, ship only on 6722
  (+14, z 1.7). Leon 720 attack order v3: -50 (z -4.1), DEAD after three versions.
- 1.8.44 candidates: 6721 + deck_r721 + aqua_order (accepted, round 17 z -0.1); 6722 + guard_take; gd_trim optional. Rule files are in
  bench_rpdecks/vgsim/ai_patches, NOT yet copied to output/.../ai.
- Crash 08:58 vs Matt Kouen 6728 (output/crash_20261204_0858): NOT a 1.8.43 rule. vgdd2_ai_debug.log shows
  FightLuaUpdate_StandTrigger asked 3402 times in a row. The retail Common_StandTrigger throws (function_trigger.lua:736 'SetWeight'
  arg #2 nil, on an AbilityList) after Vianne's stand trigger to Mighty Bolt Dragoon right after VBUSTER's ACT. stand_rested.lua
  (in since 1.8.42) calls the retail cur(...) without pcall, so the error escapes, no weights get set, the exe re-asks kind 14
  forever, then hangs. Fix: pcall(cur, ...) + weight-1 fallback in stand_rested (and in upto_pick / ride_keep, same bare cur()).
  Still to find: what is nil at line 736.
- Next steps: (1) the stand_rested fix + rebuild 6728 and every stack that has stand_rested; (2) round 20 = `lane.py bench pull`
  of the new shared stride.lua (vgsim lead 2), f3 = f2 with it for all 15 decks + the 1.8.44 adds, pass = no stack below z -2;
  6722 also needs `stride` (its installed AI doesn't load stride.lua); (3) check why ride_keep never fires; (4) fix watch.py BEST for
  Leon (installed AI only; r721 + deck_r721 + aqua_order).
- Traps: round logs are UTF-16 (grep needs iconv). vgsim probes outside train.ps1 load the plain pool (no G sets).
