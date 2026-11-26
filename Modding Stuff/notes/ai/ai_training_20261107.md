# CPU AI training (2026-11-07)

## Part 2: trained and INSTALLED (user: "do what you think is best to improve it and make the best ai for the game possable")

The trained CPU AI is installed. 126 AI file overrides plus the rebuilt AI 0099 are in `mods/shared`, and quick install
ran with the game closed (pins OK).
- The installed files play exactly like the tested changes: 40 of 40 vgsim fights identical.
- Undo: tools/vgsim/ai_patches/README.md.
- Nothing is committed.

**Result (fresh seeds, 300 fights per vintage CPU deck against greedy):**

| | original CPU | trained CPU |
|---|---|---|
| vs greedy (6900 fights) | 62.2 % | 68.6 % |
| vs the look-ahead (690 fights) | 49.3 % | 54.5 % |

- Against greedy, 597 fights went from loss to win and 154 from win to loss (z 16.2). No deck got worse.
- Against the look-ahead: 61 losses → wins, 25 wins → losses.
- Biggest gains (wins in 300): 170 Mordred +80, 132 Basskirk +50, 137 Enigman Storm +49, 140 Gigarex +46,
  146 Phantom Blaster +35, 133 Amon +30, 141 Mandala Lord +29, 143 Soul Saver +26.
- Full table: tools/vgsim/runs/train/final_7/results.md.
- **Re-measured after the declined-cost fix** (vgsim now ends an AUTO when its step-0 cost isn't paid, as the exe
  does; see "Found on the way").
  - Fresh seeds (seed 8, 200 fights per deck): original 63.0 %, trained 69.4 % against greedy.
  - 382 losses became wins and 88 wins became losses (z 13.6). No deck got worse.
  - 291 Vermillion stays the weakest gain: 71 → 75, 38 / 34.
  - Table: tools/vgsim/runs/train/recheck_8_after_decline_fix.md.

**What went in** (tools/vgsim/ai_patches/plan.json).
- Every change was measured on its own deck in paired fights against greedy: the same shuffled fights, with and
  without it.
- The "tests" column gives the wins it added and the sign-test z of each test.
- The final check (seed 7, everything together, 300 fights per deck) comes on top: see the gains above.

| AI file | deck | change | tests (wins added, z) |
|---|---|---|---|
| every file, standard + vintage | all | guard_budget4: at 4-5 damage, keep shields for the attacks still standing | vintage seed 1: +38 in 2300, z 5.9 (40 → wins, 2 → losses); standard: +14 in 1140, z 3.5 (15 / 1) |
| 0310 / 0810 / 1210 | 132, 137, 141 | boost_vanguard: call a booster behind the vanguard instead of ending the main phase with that circle empty | per 100 fights, seed 1: +9 (z 2.5) / +9 (2.2) / +12 (2.6); seed 2: +12 (2.8) / +9 (1.9) / +7 (1.6) |
| 1110 | 140 Gigarex | never Chaos Dragon Dinochaos's ACT | round 1: +33 in 200 (5.2); seed 6: +54 in 300 (6.6) |
| 1810 | 146 Phantom Blaster | never Phantom Blaster Dragon's ACT | +25 (4.4); +31 (5.0) |
| 0810 | 137 Enigman Storm | never Cosmo Roar's ACT | +19 (4.0); +17 (3.2) |
| 1610 | 143 Soul Saver | never Pongal's ACT | +21 (2.7); +18 (2.2) |
| 1610 | 143 Soul Saver | Brugal's forerunner calls itself | seed 6 only: +28 in 300 (3.3) |
| 0410 | 133 Amon | never Hysteric Shirley's ACT | +10 (2.2); +15 (2.5) |
| 0910 | 138 Pacifica | Bermuda Triangle Cadet, Riviere's forerunner calls itself | seed 6 only: +17 in 300 (2.9); the final check gave this deck only +10 (z 1.5) |
| 0310 | 132 Basskirk | never pay Evil Shade's cost | round 2: +18 in 200 (3.4); seed 6: +12 in 300 (2.0) |
| 0099 (vintage) | 291 Vermillion | never Spark Kid Dragoon's ACT (it paid CB1 and its search took nothing) | +19 in 200 (2.2); +20 in 300 (1.9); both together z 2.8 |
| 0099 (vintage) | 170 Mordred | Raging Form Dragon #0: ride the Raging Form from hand after paying | seed 6 only: +90 in 300 (9.4) |

How the training ran:
- **Rule search:** tools/vgsim/train_rules.py.
  - Round 1 tested 32 candidates taken from the look-ahead's "same deck, two players" table.
  - Round 2 tested 101 candidates: every ACT and costed AUTO the CPU met at least 15 times in 2300 fights (perfect
    guards' costs left out).
  - A rule was kept at z ≥ 2, then tested again on seed 6. Two of the 9 fell below z 2 there:
    - Rough Seas Banshee's ACT on 132 (+1): dropped.
    - Spark Kid Dragoon's ACT on 291 (+20, z 1.9): kept on both rounds together, z 2.8.
  - A scan found the abilities the CPU pays for and then "chooses nothing". Their picks were tested once (seed 6), so
    they have less evidence than the rules.
- **Other files:** tools/mod_pipeline/ai_training.py builds the overrides. ai_debug.py appends the same block to AI
  0099. build_presets.py adds the files to the shared mod's list.
- **Many candidates lost badly, so the CPU's own choice stays:**
  - never using Golden Beast Tamer's ACT: -56;
  - Brutal Jack: -32;
  - always using Conroe's ACT: -20 / -25.

**Found on the way:**
- **Mordred's CPU threw its board away (real game too, same script).**
  - Raging Form Dragon #0 retires three rear-guards, then asks which Raging Form in hand to ride. The generic AI
    scored the hand cards 0 and rode nothing: 16 of 16 times in vgsim.
  - The same "scores 0, chooses nothing" problem affected Brugal, Riviere and Spark Kid Dragoon.
- **Raging Form card row: checked, the row is right and vgsim was wrong (fixed 2026-11-07).**
  - In the exe, an AUTO's step-0 cost is paid by `FightActAbilityResolveAbility` state 3 (0x1403261b0) before any
    step runs. If it is not paid (declined or unpayable), state 3 goes to state 6 and the whole ability ends, +10000
    included.
  - A cost in a later step is paid inside `FightActAbilityActivate` (state 4, 0x14031bd30). There, not paying skips
    only that step.
  - The retail data agrees: 504 retail AUTOs have a step-0 cost and later steps without a condition (for example
    BT01/025 "pay CB2; if you do, draw two, then return a card"). That only works if a decline ends the ability.
  - vgsim used to skip only the unpaid step, so a declined step-0 cost still gave the later steps for free. Now:
    `interp.py` (`whole = f.k == 0 and f.kind not in ("act", "order")`), tests in
    `test_rules.TestCostDecline`.
  - Re-checked afterwards: vintage card checks 1378 abilities, 0 flagged; 413 must-not-fire checks, 0 failed.
  - None of the installed AI rules depended on the old behaviour (Evil Shade's ability is one step).
- **Standard:**
  - Only guard_budget4 went in.
  - vgsim cannot yet play most standard decks right: Tristen's Silhouette (294) alone meets about 12 ability codes
    vgsim lacks.
  - A real standard training needs those first.

**In-game checks (you):**
1. Fight Taiji (Mordred, 170) until he is at 4 damage, holding a Raging Form with three Revenger rear-guards out.
   After his vanguard's battle he should retire the three, ride the Raging Form as stand, and attack again.
2. At 4-5 damage the CPU should stop over-guarding a vanguard attack when rear-guards are still to come.
3. The AI debug log is on (`vgdd2_ai_debug.log` next to the game) and shows each answer.

---

# Part 1: look-ahead player, measurements, proposed AI changes

Part 1 below was written before the install. Part 2 above supersedes its "not installed" notes.

## Results first

- **Look-ahead player built** (`tools/vgsim/lookahead.py`). It plays each candidate move out on copies of the fight,
  without seeing the opponent's hand or either deck order. It beats vgsim's greedy player 79 % in mirror fights.
- **Measuring the CPU first exposed four vgsim mirror bugs**, all checked against VGDD2.exe. They made the game's
  CPU look far weaker than it is: it went from 16 % to **62.8 %** against greedy (2300 vintage fights).
  - The old M3 result "the game's AI loses to greedy 7.6-22 %" came from these bugs.
  - Details are below and in notes/vgsim/vgsim_m3_20261106.md ("Corrections from the AI training session").
- **Game CPU vs the look-ahead, same deck:** 340 of 690 (49 %). **CPU decks vs your 34 library decks** (the
  look-ahead plays yours): the CPU wins 245 of 552 (44 %).
- **Two AI changes are proposed**, each measured on the same seeds with and without it:

| change | for | vintage, vs greedy | vintage, vs look-ahead | standard, vs greedy |
|---|---|---|---|---|
| guard_budget | every CPU, standard + vintage | 62.8 → 64.2 % (33 losses → wins, 2 wins → losses) | 49.3 → 50.9 % (11 / 0) | 38.7 → 39.6 % (11 / 1) |
| boost_vanguard | only 132 Basskirk (AI 0310), 137 Enigman Storm (0810), 141 Mandala Lord (1210) | +9 / +9 / +12 wins in 100 (seed 1); +12 / +9 / +7 (seed 2) | not run | not proposed |

## What was built

| file | what |
|---|---|
| `vgsim/lookahead.py` | LookaheadPlayer, determinize (deals the hidden cards again), evaluate (damage race, hand / shields, rear-guards, grade, CB, soul, deck), candidate pruning, coach() |
| `vgsim/train.py` | `vgsim train`: many fights in parallel (resumable), a Recorder of habits for both sides, the coach on the CPU's decisions (a flag must hold again on 12 fresh deals) |
| `vgsim/train_report.py` | report.md per run: win table with 95 % ranges, "same deck, two players" ability-use differences, counters, coach tables |
| `vgsim/ai_patches/*.lua` + README | proposed CPU AI changes as Lua, run after the AI files (`--p1 lua@name`), standard / vintage notes, install route |
| `vgsim/lua_ai.py` | the mirror fixes below, `patch=` and `fresh_state=` |
| tests | test_lookahead.py (15) + 9 in test_lua_ai.py (host fixes, fresh state, patches); the suite is 211, all pass (187 before) |
| `vgsim/train_rules.py`, `mod_pipeline/ai_training.py` (part 2) | the per-card rule search; building, verifying and removing the AI overrides |

```
cd "Modding Stuff/tools"
python -E -X utf8 -m vgsim fight vintage 290 290 --p1 look --p2 lua -n 20           # look-ahead in the normal runner
python -E -X utf8 -m vgsim train --decks cpu --p1 lua --p2 look -n 30 --coach 4      # every vintage CPU deck, coached
python -E -X utf8 -m vgsim train --pairs cross --decks cpu --vs mine --per 6 -n 4    # CPU decks vs your library decks
python -E -X utf8 -m vgsim train --decks cpu-std --p1 lua@guard_budget --p2 greedy   # a patch on the standard decks
```

The look-ahead's settings were tuned with 240 mirror fights against greedy on 8 decks:

| setting | win rate |
|---|---|
| width 6, 3 play-outs, every decision played to the end of its turn (default) | 79 % |
| 5 play-outs | 78 % |
| main and ride decisions one turn further | 75 % |
| every decision one turn further | 71 % |
| width 4, margin 0.3 | 73 % |
| heavier hand weights | 70 % |

A fight takes about 2 s; a game copy about 1.5 ms.

## vgsim mirror fixes (exe-checked; they change every earlier Lua-AI number)

1. **A fresh Lua state for every think.** FighterThinkAI vf51 (0x14013fb50) rebuilds the FightLua after each think
   (0x140173450). vgsim kept the common files' globals for the whole fight.
   - The common function CheckFrontCircle_G1Over removes circles from the global FrontCircleList. Because the list
     was never rebuilt, it shrank from 3 circles to 0 during a fight. The CPU's main-phase call logic then broke
     ("GetString_Position(nil)" errors in 1-4 % of fights).
   - With a fresh state per decision, that corruption is gone. The real game's log shows the same: Call_Card answers
     right after SelectMainPhase.
2. **A defender's power includes its guardians.** The card power function 0x1401173e0 adds the shield of a guardian
   on GC (status kind 4).
   - The real AI log agrees: after the CPU guards, the next Guard call returns all 0.
   - vgsim left the guardians out, so the CPU kept stacking guards (for example a perfect guard on top of 20000).
3. **GetGradeThisUnitOriginalAutoAbilityPutSoul answers 7 when nothing is looked for** (exe 0x140187740). vgsim
   answered 0, so the CPU's AddShield took 5000 off every grade 0 and it refused guards it could make.
4. **Host calls the CPU used but vgsim answered with 0:** LuaCard.GetGrade, LuaCard / LuaCardList.IsSkill,
   PosCardList.GetBasePower / IsDriveable / GetCritical, Fight.GetCounterChargeNum (INFERRED), GetDriveCheckNum, and
   Util.GetTriggerPowerupVal (was 10000; vintage is 5000).

## Win rates per vintage CPU deck (game AI = P1)

| deck | AI | vs greedy (100) | vs look-ahead mirror (30) | vs your decks (24) | lethal hits with no shield left / fight | main phases ended with empty circles + callable units / fight |
|---|---|---|---|---|---|---|
| 291 Dragonic Kaiser Vermillion "THE BLOOD" | 0099 | 38 % | 33 % | 38 % | 0.17 | 1.47 |
| 170 Illusionary Revenger, Mordred Phantom | 0099 | 39 % | 37 % | 21 % | 0.53 | 2.13 |
| 132 King of Demonic Seas, Basskirk | 0310 | 48 % | 33 % | 38 % | 0.27 | 1.23 |
| 137 Enigman Storm | 0810 | 49 % | 37 % | 12 % | 0.63 | 3.10 |
| 140 Ravenous Dragon, Gigarex | 1110 | 52 % | 30 % | 12 % | 0.50 | 1.40 |
| 143 Soul Saver Dragon | 1610 | 57 % | 37 % | 67 % | 0.47 | 2.53 |
| 146 Phantom Blaster Overlord | 1810 | 57 % | 43 % | 46 % | 0.30 | 2.47 |
| 142 Vortex Dragon | 1510 | 58 % | 50 % | 29 % | 0.40 | 1.77 |
| 138 Top Idol, Pacifica | 0910 | 60 % | 37 % | 50 % | 0.50 | 1.43 |
| 293 Demon Conquering Dragon, Dungaree "Unlimited" | 0099 | 61 % | 47 % | 54 % | 0.30 | 1.33 |
| 144 Soul Saver Dragon | 1612 | 63 % | 63 % | 50 % | 0.37 | 1.43 |
| 139 Maiden of Trailing Rose | 1010 | 65 % | 40 % | 29 % | 0.57 | 1.87 |
| 145 Dragonic Overlord the End | 1710 | 65 % | 60 % | 58 % | 0.27 | 2.07 |
| 135 General Seifried | 0610 | 66 % | 50 % | 71 % | 0.33 | 1.27 |
| 290 Star-vader, Chaos Breaker Dragon | 0099 | 67 % | 63 % | 58 % | 0.23 | 1.50 |
| 173 Goddess of the Sun, Amaterasu | 0099 | 69 % | 47 % | 38 % | 0.37 | 2.20 |
| 141 Covert Demonic Dragon, Mandala Lord | 1210 | 70 % | 73 % | 50 % | 0.27 | 1.90 |
| 136 Golden Beast Tamer | 0710 | 73 % | 43 % | 0 % | 0.33 | 1.33 |
| 134 Evil Armor General, Giraffa | 0510 | 74 % | 70 % | 46 % | 0.20 | 1.47 |
| 30 Future Knight, Llew | 0097 | 75 % | 63 % | 83 % | 0.27 | 1.70 |
| 131 Asura Kaiser | 0210 | 77 % | 60 % | 42 % | 0.20 | 1.37 |
| 133 Demon World Marquis, Amon | 0410 | 77 % | 60 % | 62 % | 0.30 | 2.07 |
| 130 Majesty Lord Blaster | 0110 | 85 % | 57 % | 67 % | 0.27 | 2.10 |

- The 30-fight and 24-fight columns are wide: about ±18 points.
- "vs your decks" means 6 of your library decks per CPU deck, picked at random, 4 fights each.
- Your decks that did best as the look-ahead's decks: Sanctuary of Light 14/16, BT15 The Яe-birth 7/8, EB06 Coral
  Prism 13/16.
- Weakest: Gancelot Zenith 0/4, Leo-pald Reverse 0/4, Grand Ezel Scissors 5/24.
- Run folders: `tools/vgsim/runs/train/` (base_lua_vs_greedy, vintage_mirror_lua_vs_look, vintage_cpu_vs_my_decks).

Habits per fight, CPU vs greedy, on the same decks (base_lua_vs_greedy):

| | CPU | greedy |
|---|---|---|
| attacks | 13.2 | 9.5 |
| attacks that cannot reach the target's power | 0.52 | 0.22 |
| main phases ended with empty circles + callable units | 1.83 | 1.10 |
| attacks guarded | 3.9 | 6.2 |
| guardians placed | 7.1 | 10.3 |
| cards sent back at the mulligan | 2.8 | 1.1 |

The mulligan figure is real game behaviour: the game's own AI log shows weight 100 = send back (it returns triggers
and spare grade 1s).

## Misplays found

1. **Guard economy at 5 damage (every deck).** The CPU guards a vanguard attack against two triggers, then runs out
   for the rear-guards still standing. Example, Asura Kaiser 131, fight 3, turn 11, the CPU at 5 damage:
   - The opponent's vanguard attack, 19000 vs 11000, was guarded with 10000 + 5000 (26000), then Brutal Jack added
     (31000).
   - A perfect guard (paying with the other perfect guard) stopped the next attack. Nothing was left for the
     12000 vs 11000 attack, and it lost.
   - Coach: "guard → no more guard" was flagged 37 times, mean gap 38.
   - Fixed by `guard_budget.lua` (installed as its 4-5 damage version, guard_budget4): with it, Brutal Jack stops the
     FR attack, Twin Blader the FL one, and the CPU survives.
2. **Unboosted vanguard / empty back row.** The CPU keeps its grade 0 / 1 units as shields and ends its main phase
   with the circle behind the vanguard empty. Example, Phantom Blaster 146, 5-5 damage, 8 cards in hand.
   - Coach flags: "end main phase → call to back" 31, "→ call to front" 16.
   - `boost_vanguard.lua` helps only some decks (below).
3. **Abilities the CPU uses very differently from the look-ahead** (same deck, uses / offers; at least 6 offers on
   each side, 30 or more points apart). The clearest "never":
   - 145 / 142: Lizard Soldier, Conroe's ACT (CB1 + retire: search a grade 1 or lower): 0/138 and 2/113, against
     82 % and 57 % for the look-ahead.
   - 146: Blaster Dark #1, Skull Witch Nemain #0 and Blaster Javelin #1: the CPU never pays their costs (0/7, 0/7,
     0/14), the look-ahead 86-100 %.
   - 142 / 145: Berserk Dragon's CB2 retire: 12 % and 43 %, against 100 %.
   - 141: Mandala Lord's own #1: 33 % against 92 %.
   - 137: Enigman Ripple #1: 15 % against 100 %.
   - 170: Revenger, Raging Form Dragon #1: 45 % against 93 %.

   Abilities the CPU uses much more than the look-ahead:
   - 132 Guiding Zombie's ACT: 100 % against 11 %.
   - 133 Hysteric Shirley: 100 % against 6 %.
   - 137 Cosmo Roar: 55 % against 3 %.
   - 140 Chaos Dragon, Dinochaos: 100 % against 8 %.
   - 146 Phantom Blaster Dragon's ACT: 100 % against 6 %.

   The full table is in vintage_mirror_lua_vs_look/report.md.
   - The look-ahead plays its rollouts with greedy moves, so it can undervalue long-term abilities.
   - Measured later (part 2, rule search; wins in 200 against greedy).
   - Kept, all "never use": Hysteric Shirley, Cosmo Roar, Dinochaos and Phantom Blaster Dragon's ACT.
   - Not kept:

     | candidate | result |
     |---|---|
     | Guiding Zombie never | +10, z 1.3 |
     | Conroe always | -20 / -25 |
     | Blaster Dark #1 always | +5 |
     | Skull Witch Nemain always | +1 |
     | Blaster Javelin always | -6 |
     | Berserk Dragon always | 0 / -1 |
     | Mandala Lord #1 always | -1 |
     | Enigman Ripple always | 0 |
     | Raging Form #1 always | 0 |
4. **Trigger power after a guard (every deck, exe-based).** The trigger hooks add GetTotalShield_FromGCircle(_R) to
   a defender whose power already counts its guardians. After a guard, the CPU decides its vanguard cannot hit, even
   with the trigger, and gives the power to a rear-guard.
   - `trigger_no_double_shield.lua` fixes it.
   - Measured: no win-rate change (82 vs 78 changed fights), so it is a low-priority fix.
5. **A Move loop (deck 134, 1 fight in 460).** MainPhase_StateMove moves the unit on Gro_CallPos, the circle the CPU
   wants to call to.
   - With the back circle full, vgsim's swap never empties it, and the CPU asks 60 times.
   - The real log never shows this (29 Move picks, never the same unit twice in a row), so how the game moves there
     is still open (below).
   - This loop is where the coach's 85 "swap" flags come from.

Not a misplay: Kaguya's ACT in Amaterasu 173 is off on purpose in our AI 0099 rules ("the clan script gives this ACT
no value").

## Proposed AI changes (part 1; part 2 installed guard_budget4 and boost_vanguard with more rules)

Both are Lua that runs after the AI files. They are measured with `lua@name` on the same seeds as the baseline.

1. **guard_budget** (standard + vintage version: the same code, because it only reads the board).
   - It acts only at the last damage, and only removes guardians from the CPU's own Guard answer.
   - It removes them when the cards not chosen could not stop the attacks still standing.
   - It keeps the smallest part that stops this attack with one trigger to spare (vanguard attacks), else without.
   - A perfect guard counts with its discard cost.
   - Gain: +1.4 points vintage vs greedy, +1.6 vs look-ahead, +0.9 standard vs greedy.
2. **boost_vanguard** (vintage, three decks only).
   - When the CPU is about to end its main phase with the circle behind the vanguard empty and 5+ cards in hand, it
     calls one booster there: grade 1 first, then the grade 0 with the smallest shield, never a perfect guard.
   - Measured on two seed sets, 100 fights each (seed 1, then seed 2):
     - 132: +9 and +12
     - 137: +9 and +9
     - 141: +12 and +7
     - 143: -8 and -4
     - 30: +6 and -9
     - 130: -5 and +2
   - All 23 decks together: +1.0 (not significant), so it goes only into AI 0310, 0810 and 1210.
   - Those files are vintage-only, so there is no standard version.

Install route (used in part 2), per `tools/vgsim/ai_patches/README.md`:
- AI 0099 (ours: 170, 173, 290, 291, 293, and standard 248, 249, 294, 295): add the Lua to the wrapper in
  `tools/mod_pipeline/ai_debug.py`.
- Retail files (0097, 0110-1810, 1612, and the standard fighters' files): an override
  `lua/fight_ai/fight_ai_NNNN.bla` that runs the retail bytecode, then the patch.
- Then the shared quick install with the game closed.

Dropped:
- front_list_copy: no effect once the game's fresh state per think is mirrored; all 2300 fights identical.
- trigger_no_double_shield: no measured gain (kept as an optional fix).

## Standard (rough)

- 114 standard CPU decks. The CPU wins 38.7 % against greedy and 29.2 % against the look-ahead (342 fights).
- vgsim still answers many standard-only calls with 0: Fight.CanActDivineSkillAbility (19234 times),
  PosCardList.GetReturnPosition, IsExistsInfinityEyesMarker, GetNation, GetCardNameTypeNum, IsPlayThisSong.
- About 800 standard ability codes are missing (see the M3 notes).
- Standard numbers are not reliable enough to tune decks yet. guard_budget was checked there only because it reads
  nothing standard-specific.

## Open checks in the real game

1. Where a think ends. vgsim gives a fresh state per vgsim decision; within a decision, only the fight_ai files run
   again before each call. The CPU's guard sequence (Guard called again after each placement) is assumed to be one
   think.
2. The Move loop. What does the game do when the CPU moves a front rear-guard and the circle behind it is full? A CPU
   that swaps back and forth would hang its main phase.
3. Fight.GetCounterChargeNum = the face-down damage count (inferred from its twin GetCounterNum).
4. guard_budget4 is installed. The AI debug log (`ai_debug.py on`, the installed mode) should show the Guard answers
   trimmed at 4-5 damage. The same log can confirm point 1.

## Next

- Tristen's standard AI (recipe 294, AI 0099): about 12 ability codes vgsim lacks come first (about a day), then
  training (about a day).
- The Raging Form card row (Part 2, "Card row to check").
- The look-ahead's own weak spots:
  - it attacks unboosted when a boost is possible (0.40 per fight);
  - it sometimes leaves a lethal hit unguarded while holding shield (0.08 per fight);
  - next tuning: more play-outs on guard decisions at 4-5 damage, and always boost.

## Tristen standard (2026-11-08; recipe 294 Grand Arms, Silhouette, AI 0099, standard block only)

vgsim plays the deck fully now (Attach / Unattach added, 33 / 33 rows). `python -E -X utf8 -m vgsim.train_tristen`
(tools/vgsim/train_tristen.py; runs in tools/vgsim/runs/train/tristen_*).

- Base (installed AI, mirror vs greedy): 21.7 % (65 / 300, seed 3). The CPU paid Grand Arms #1's SB 1 and then
  attached nothing (the generic AI scores the choice 0), and used Wolfuld Genius's ACT (retire it for a Machineries
  Factory from the drop) at every offer (361 uses / 314 offers).
- Round 1 (seed 3, 300 each): act_no Wolfuld Genius #1 z 3.06; the 8 rule candidates from the run's counts no gain;
  attaching alone (pick Grand Arms #1) z -3.89: attached units do not attack unless #2 / Winston bring one back.
- Kept: **act_no DZ-BT06/032 #1 + picks "best" for DZ-BT12/008 #1 / #2 and D-PR/775 #1** (attach, then bring one back
  to attack): seed 3 65 -> 96 / 300 (z 3.85), seed 5 84 -> 127 / 400 (z 4.51); against the other standard CPU decks
  (both sides the CPU AI, seed 7, 150 each): 222 -> 284 / 600 (z 4.76; 34 Rorowa 41 -> 52, 248 Greedon 73 -> 81, 249
  Alestiel 57 -> 76, 295 Shojodoji 51 -> 75).
- Vintage untouched: the change goes to plan.json "standard" (rules / picks for AI 99); with it the vintage block of
  AI 0099 and every other AI file's blocks are byte-identical (checked with ai_training.version_source).
- NOT installed. To install (game closed): add to ai_patches/plan.json "standard": "rules": {"99": [["act_no",
  "DZ-BT06/032", 1]]}, "picks": {"99": [["DZ-BT12/008", 1, "best"], ["DZ-BT12/008", 2, "best"], ["D-PR/775", 1,
  "best"]]}, then `ai_training.py build`, `ai_training.py verify`, ai_debug.py for 0099, `quick_install.py --changed
  shared`.
