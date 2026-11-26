# active-memory handoff: CPU AI training (GoldenKnight, Leon, Harvey)

**Handoff #2** · 2026-11-24 · Lineage: #1 (2026-11-23): Tristen voice + GoldenKnight CPU built and installed (1.8.23-T), look-ahead data collected; #2 (2026-11-24): scoring table and five rules tested and dropped, deck variants found a real gain, trainer generalised, Leon / Harvey baselined + coached

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** make the custom CPU AIs of the fan mod (Cardfight!! Vanguard Dear Days 2, `I:\Dear Days 2 Modded`, workbench `Modding Stuff`) play smarter, measured in vgsim, at no cost to game performance. Now: train Leon's two vintage decks (recipes 720, 721) and Harvey's (vintage 293, later standard 249) the way GoldenKnight (recipe 297, AI 6297) was trained; and settle the GoldenKnight deck-list change with the user.
- **Done looks like:** per deck, a plain statement with numbers of which rules win the 844-fight deck list test; winners added to `tools/vgsim/ai_patches/plan.json`, pack built (build only), user asked before any install.
- **Why it matters / context:** user wants CPUs that "think like a human"; method note = `Modding Stuff/notes/ai/cpu_ai_training_method_20261124.md` (READ IT).

## 2. About the user (as relevant to this work)
- Owner of the mod; plays and tests in the game themself. Follows over Remote Control (may not see the next-step box). Not a programmer: wants results, numbers, and a yes/no question when a choice is theirs.

## 3. Style & communication
- **Language:** English.
- **Tone:** short, plain, direct. Lead with the result.
- **Reply length:** short; tables for numbers.
- **Formatting:** markdown; link Terminal tabs and files; no emojis needed.
- **Working style:** act without asking for routine steps; ask before installs and before changing the user's own deck list.
- **Avoid:** saying "no game launched" (say "checked by the tools"); long status dumps; hidden jobs.

## 4. Hard rules (word for word where quoted)
1. NEVER launch the game; test only in vgsim.
2. Never install without asking the user. Build only until they say yes.
3. No impact on game performance: the game builds a fresh Lua state per AI decision, so no search in the game; rules = table lookups and sums; report the think-time line.
4. Heavy jobs one at a time under `heavy.lock` (folder `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_fc3a5f4e-b7cc-482c-8351-4412b70d8ee1\`), through `tools/capped.py --mb 6000`, in a visible Terminal tab linked in the reply; small read-only checks may use `light.lock` (1500 MB).
5. Never `python3` (it hangs); use `python -E -X utf8`.
6. G decks need env `VGSIM_POOL=author` AND `VGSIM_G_TEST=1` (the scripts set them).
7. The game DRAWS choices by weight: scores must be steep (1000 / 100 / 10 / 1).
8. Check every new `.lua` patch loads (lupa `load`) and smoke-test 4 fights with a copy that prints `pcall`'s result.
9. Other sessions work in this folder: touch only the files named here, commit nothing, switch no branch.
10. CPU decks keep their archetype (Leon stays Aqua Force Maelstrom / Tetra-drive, Harvey stays Dungaree). The GoldenKnight list is the user's own deck: propose changes, do not make them.
11. Author's stuff first; two AIs only (ours and his); no FAN AI versions of our CPUs.
12. `run_in_terminal` types literal command lines only: put scripting in a `.ps1` under `Modding Stuff/output/addon/` and run that.

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Called +4 / +5 points at 200 / 120 fights a lead (gk_callpos 68 vs 64, 78 vs 73) | Decide on the 844-fight list test only: it showed 628 vs 626 = no gain |
| 2 | Queued baselines for all seven custom CPUs | "train the leon npc and harvey then": only Leon and Harvey now |
| 3 | Reported "no new rule helps" and stopped | "so no new ideas on improving it?" then "do what you think is needed": keep looking for levers and act |

## 6. Decisions
| Decision | Why |
|---|---|
| A change ships only if it wins `gk_check --lists` (844 fights, paired per list, z about 2 or more) | two false wins in the small tests |
| GoldenKnight AI 6297 stays as installed; `plan.json` untouched | no rule beat it |
| Custom NPCs are trained with the same trainer via env `GK_RECIPE` | user: "train customs npcs the same way" |
| Leon (720, 721) and Harvey (293, then standard 249) first | user's call |

## 7. Changed / rejected
- ❌ `gk_score.lua` (look-ahead scoring table): mirror 54 % vs 64 %, field 57 % vs 73 %. Main-phase half alone 52 / 57, skill half alone 66 / 77 (noise).
- ❌ `gk_callpos.lua`: mirror 68, field 78, lists 628 vs 626 of 844 (z 0.13).
- ❌ On 6297: `trigger_no_double_shield+trigger_hit` 62 / 77, `trigger_no_double_shield` 63 / 76, `keep_guard_shield` 64 / 73, two skill rows (gk_skill, file deleted) 68 / 76 with callpos.
- ❌ Earlier hand rules (no gain): gk_mulligan, guard_lethal, gk_face, gk_count, gk_fill, gk_early, gk_call, ability_rules.
- Distilling the look-ahead with its own play-outs → rejected; if retried, score moves with OUR AI playing on through the opponent's next turn (`lookahead.py` plays greedy for both sides only to the end of the current turn).
- Baselines for standard 248 / 249 / 294 / 295 → stopped at 05:52, partial logs deleted; nothing measured for them.

## 8. Data & facts (exact)
Install: Tristen's pack 1.8.23-T, engine vt73, on `I:\Dear Days 2 Author` since 2026-11-23 21:36. GoldenKnight = recipe 297, AI 6297 = script 0099 + plan.json vintage files "6297": deck_goldenknight_rows, deck_goldenknight, stride, gguard, unite, guard_enough5, gk_ride, gk_guard_pg, boost_vanguard, gk_pick2 (+ all: guard_budget4).

| Deck (AI as installed) | Mirror vs greedy 200 | Field vs CPU decks own AI 120 | All 422 lists x2 = 844 | Think ms |
|---|---|---|---|---|
| GoldenKnight 297 | 64 % (129) | 73 % (88) | 74 % (626) | 0.8-0.9 |
| Harvey Dungaree "Unlimited" 293 (AI 6293) | 59 % (118) | 59 % (71) | 65 % (551) | 0.85 |
| Leon Maelstrom 720 (AI 6720) | 63 % (126) | 32 % (39) | 41 % (349) | 0.9-1.0 |
| Leon Tetra-drive 721 (AI 6721) | 65 % (130) | 47 % (56) | 50 % (426) | 0.85-0.94 |

GoldenKnight look-ahead ceiling in the mirror: 80 %. Room run (look-ahead overrules one kind, 100 mirror fights, plain 64): skills 71, guard 69 (70 one turn further), trigger 69, main 68 (65 one turn further), ride 66, attack 64.

GoldenKnight deck variants (same AI; files `tools/vgsim/runs/gk_decks/<name>.txt`):

| Variant | Lists 844 (paired z) | Field vs CPU AIs 240 |
|---|---|---|
| base (current list) | 626 = 74 % | 184 = 77 % |
| t_crit: 2 Gigantech Ringer + 4 Gerrie (stand) → 4 Rustless Knight of Speed Attack G-SD02/015 + 2 Air Raid Lion G-BT03/065 | 683 = 80.9 % (z 4.69) | 194 = 81 % |
| t_mix: stands → 3 G-SD02/015 + 3 Discerning Appraiser, Donnelly G-SD02/016 | 685 = 81.2 % (z 4.54) | 196 = 82 % |
| t_draw: stands → 4 G-SD02/016 + 2 Peeping Rabbit G-BT03/066 | 621 = 73.6 % (z -0.36) | not run |
| s_coel_g3: second Coel → 4th Grand Ezel Scissors BT14/S03 | 659 = 78.1 % (z 2.31) | not run |
| s_coel_bbs: second Coel → 4th Blaster Blade Spirit | 639 = 75.7 % (z 0.97) | not run |
| t_crit_g3: t_crit + s_coel_g3 | not run | 185 = 77 % |

List pool: 417 list files + 5 library decks = 422 vintage lists; 158 skipped (cards not in the author pool), 209 standard. GoldenKnight by source: games 77 %, older own lists 75 %, library 80 %, G-era test lists 63 %.

Coach findings, 16 fights each (full text: `tools/vgsim/runs/cpu_baseline/cpu_baseline_<recipe>.log`, section "== coach"):
- **293 Harvey:** ride a weak grade 1 as the grade 2 ride (Wyvern Guard Guld / Stormy / Resonance Hammer instead of a grade 2) x8; perfect guard added where no guard was better x7; re-ride Sealed Demon Dragon, Dungaree late (better pass) x2; ends main phase with empty circles x3; ACT Sealed Dungaree #0 where a call was better x2; guards with a 10000 shield where the perfect guard was better x2.
- **720 Leon Maelstrom:** ends main phase with Maelstrom in hand and an empty front circle (call it to FR) x4, gaps 15-40; guards where no guard was better x5; stand trigger to a standing unit instead of the rested one (stand + power the same rested unit) x5; attacks with a rear-guard where the vanguard first was better x3; deck has 8 stand + 4 draw + 4 heal, 0 critical.
- **721 Leon Tetra-drive:** wrong ride choice x11 (rides Light Signals Penguin Soldier at grade 2 time, Tidal Assault at grade 3 time with a grade 3 in hand); re-rides a grade 3 where passing was better x4; perfect guard where no guard was better x4; ACT Tetra-drive #1 where calling a booster to BC was better x3; ends main phase with BC empty x3; skill "yes" where "no" was better x3.
- `took_nothing` counts (AI answered nothing when asked): 293 Cost 244, AbilityTarget 58, StandTrigger 8; 720 AbilityTarget 184, StandTrigger 39; 721 AbilityTarget 463.

Patches these AIs already have (plan.json vintage files): 6293 guard_enough5; 6720 guard_enough5, no_reride3 (+ pick BT08/093 #1 best); 6721 guard_enough5 (+ rules).

## 9. People, terms & names
- **People:** Tristen = the user (fighter 59, deck GoldenKnight); Leon = anime fighter CPU (69), recipes 720 / 721; Harvey = friend's fighter (62), vintage 293, standard 249; Matt 248, Hao 295, Silhouette 294 = other custom CPUs (not now). "The author" = the upstream mod author (his stuff first).
- **Terms:** mirror = our AI vs greedy on the same deck; field = vs the install's CPU decks with their own AI; lists = vs every vintage deck list played by greedy (the deciding test); room run = look-ahead overrules one decision kind; coach = look-ahead names decisions it would change; greedy / look = vgsim players.
- **Names in use:** trainer `tools/vgsim/gk_check.py` (modes: plain = mirror, `--field N`, `--lists PER [patches] [opp] [filter]`, `--room N WORKERS groups`, `--coach N`, `--ceiling N`, `--baseline`, `--rows`; env `GK_RECIPE=293`, `GK_REG=standard`, `GK_DECK=<list file>`; with GK_RECIPE the AI is the installed script and a patch list goes ON TOP: `lua@a+b`). Scripts in `Modding Stuff/output/addon/`: `tristen_cpu_baseline.ps1 293 720 s249 ...`, `tristen_gk_round3.ps1`, `tristen_gk_lists.ps1`, `tristen_gk_decks.ps1`, `tristen_gk_deck_field.ps1`, `tristen_gk_room.ps1`, `tristen_gk_ablate.ps1`, `tristen_gk_field.ps1`, `build_1_8_23_T_chain.ps1 prep|pack`. Logs: `I:\Dear Days 2 Author Package\Tester Pack\logs\` (PowerShell Tee logs are UTF-16: read with `iconv -f UTF-16 -t UTF-8`).

## 10. Work state
| Item | Status | Version / location | Notes |
|---|---|---|---|
| GoldenKnight AI 6297 | final, installed | 1.8.23-T | unchanged this round |
| GoldenKnight deck change | proposal, not made | `runs/gk_decks/t_crit.txt`, `t_mix.txt` | needs the user's yes; deck source `sets/fighters/tristen/deck_goldenknight.txt`; card rows / deck patch may need the new cards |
| `gk_check.py` generalised | done | `tools/vgsim/gk_check.py` | round3 / ablate / field / room scripts do NOT pass GK_RECIPE yet: set `$env:GK_RECIPE` in a new small script (as `tristen_cpu_baseline.ps1` does) |
| Baselines 293 / 720 / 721 | done | `runs/cpu_baseline/*.log`, `runs/gk_lists_r293.csv`, `_r720.csv`, `_r721.csv` | these csv = the paired baselines for the lists test |
| Rules for Leon / Harvey | not started | - | see section 11 |
| Harvey standard 249 baseline | not started | - | `tristen_cpu_baseline.ps1 s249` |
| Training method note | done | `notes/ai/cpu_ai_training_method_20261124.md` | add the deck-variant result + Leon / Harvey findings |
| Memory notes | updated to round 3 | `tristen-taiyou-goldenknight`, `cpu-ai-training-method` | deck variants + Leon / Harvey NOT yet in memory: add |
| Locks | free | heavy.lock, light.lock absent at 05:55 | no job running |

## 11. Next steps
1. **Next action:** write the first rules for Leon 720 from the coach (a: do not end the main phase with a grade 3 in hand and an empty front circle; b: stand trigger = stand and power the same rested front unit; c: existing `gk_guard_pg`-style "no guard on top of a perfect guard / PG goes alone" + `boost_vanguard`), test each alone on mirror + field with `GK_RECIPE=720`, survivors on `--lists` against `runs/gk_lists_r720.csv`.
2. Same for 721 (ride choice: at grade N ride time pick a grade N unit, never a lower one when one is in hand; `no_reride3`; `boost_vanguard`) and 293 (ride choice, `no_reride3`, `gk_guard_pg`, `boost_vanguard`).
3. Look at `took_nothing` (AbilityTarget 463 on 721): the AI declines targets for skills; check which cards and whether a `picks` row in plan.json fixes it.
4. Room run per deck (`--room 60 3 attack,guard,main,trigger,skills,ride` with GK_RECIPE) only if the coach rules stall; attack order is the likely lever for Aqua Force.
5. Ask the user about the GoldenKnight list (section 12).
6. Winners → `plan.json` vintage files for 6720 / 6721 / 6293, `build_1_8_23_T_chain.ps1 prep` then `pack`, ASK before install. Update the method note and memory.
7. Then Harvey standard 249; the other custom CPUs only if the user asks.

## 12. Open questions ⚠️
- GoldenKnight deck: swap the 6 stand triggers (2 Gigantech Ringer, 4 Player of the Holy Pipe, Gerrie) for criticals (t_crit: 81 %) or 3 critical + 3 draw (t_mix: 81-82 %), or keep the user's list (74-77 %)? And the 4th Grand Ezel Scissors for the second Coel (78 % alone on lists; no gain on top of t_crit in the 240-fight field test; t_crit_g3 not run on lists)?
- Does "custom NPCs" also mean Matt 248, Hao 295, Silhouette 294 later? (Assumed yes, after Leon and Harvey.)

## 13. Re-attach checklist
Nothing to attach. Everything is on disk at the paths above.

---
<sub>Audit: 13/13 sections · 12 rules · 3 corrections · 60+ data points · secrets removed: none found · generated by active-memory</sub>
