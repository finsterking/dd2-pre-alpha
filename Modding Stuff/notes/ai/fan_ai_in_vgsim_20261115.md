# FAN AI brains running in vgsim (2026-11-15)

Offline work only: nothing installed and nothing launched.

## What was wrong
- The FAN decks 701/702/704/705/710 play AI 97NN (the author's brain.lua over the deck's own AI). In vgsim they failed to load: `fight_ai_97NN.bla` is Lua **source**, and vgsim loaded AI files in binary-only mode (`"b"`). Fixed: `"bt"`.
- With that fixed, the brain still did nothing of its own. It runs its planners only when the engine's `Fan` table exists (`PLANNERS_OK = engine >= 10.6.85`), and vgsim had no `Fan`, so every decision fell back to the embedded game script. Every earlier vgsim number for the FAN fighters was the base AI's, not the brain's.

## What vgsim has now
- `tools/vgsim/fan_bridge.py` is the engine's `Fan` table (aibridge.c in `authors_repo/VGDD2-Fan-Mod/engine`), registered in every AI Lua state as the game does:
  - `Get`/`Set`: per fight and player, with the C limits.
  - `Card`: from `vgdd2_ai_cards.txt`, same table layout.
  - `Self`, `Random` (the player's own generator, so runs are reproducible), `Version` "10.6.177", and `Log` (kept in `player.fan_log`).
  - `CanUse`: vgsim's checks of zone, lost ability, Limit Break gates, 1/Turn, and step conditions plus costs. **INFERRED** mapping of the exe's vf19 / vf2+vf29.
  - `Notes`: the notebook. Public zones, own cards, cards seen moving (a hook on `Game._move`); a hidden card leaving a hidden zone makes the notes there unsure. Not modelled: effect reveals/looks and deck positions.
- Host API added or fixed in `lua_ai.py` (meanings from `packs/cpus/ai/LUA_API.md`):
  - `HasPersonaIcon` (LuaCardList, PosCardList); `AbilityList.IsAdditionalAbility` / `IsSentinel` / `GetAccessIndex`.
  - `Fight.GetPhaseCnt` (decisions in this phase; RFight answers 0); `CheckName` (INFERRED: same English or Japanese name); `CanActDivineSkillAbility` (true, since vgsim has no Divine Skill).
  - `Command.GetMainPhaseCardListSize` and `IsExistCatdInMainPhaseCardList`: real main-phase lists. **The second used to answer false always.**
  - `Command.IsUpTo`: an optional pick; guard and mulligan.
  - `PosList.GetSide`: always own side, since vgsim's position lists hold only own circles.
  - **`GetAccessIndex` is now the card instance** (uid) on all lists. LuaCard and PosCardList used to answer the list position. LUA_API.md: "compare to see if two lists hold the same physical card".
- These host fixes reach every AI, not only FAN: retail scripts use `GetAccessIndex` (6 scripts) and `IsExistCatd…` (2). Earlier learn and train results were made with the old answers.

- Found by the first paired runs (later the same day):
  - **`ReturnPosList.GetIndex(pos)`** answered pos itself instead of "index among circles already chosen in this command, or −1" (LUA_API.md 5.2). Every circle looked taken, so the FAN brain gave all weights −1 on AbilityCall_Position: 204 fallbacks in 160 games. 20 retail scripts use it too. Now `GetSize`/`GetPosition`/`GetIndex` over the circles already chosen.
  - **`Command.GetSelectMainPhase`** was missing. Exe 0x140173f40 reads fighter +0x14, which SelectMainPhaseType (0x14012ebc0) sets to its **eMainPhaseSelect** argument; LUA_API.md's "eSelectMainPhase" is wrong there. It now keeps that value for the Call/Move hooks that follow.
  - The first FAN results (701 z −2.06 / −2.11, 702 −0.24 / −2.53, seed 31) were made with both bugs and do not count. Re-run with seed 32.

## Checks
- 15 games (5 FAN decks × 3 vs greedy): 0 errors, 0 host gaps, 0 fallbacks; the brain's own memory keys appear (`atk_target`, `seen_best`, `rode` …), and its log shows the guard planner's odds.
- `vgsim.tests.test_fan_bridge`: 3 tests (number text, ability layout, a FAN game clean with drive-checked cards known in the notebook).

## Guessed host answers checked in VGDD2.exe (2026-11-15)
- `GetTriggerPowerupVal` (0x140177e90 → 0x1401270d0): the checked trigger's printed trigger power plus statuses 0x22/0x78, **0 outside a check**. vgsim said 10000 there; fixed.
- `GetRearguardCircleNum` = 5 (0x140084390). `GetRearguardCirclePosition(i)`: table 0x14074df9a = 2..6; i ≥ 5 answers 1.
- `CanActDivineSkillAbility`: fighter +0x9a2c < 1. `CheckName`: the game's name test 0x1401257e0, so vgsim now uses `g.names()`.
- `GetCounterChargeNum`: damage-zone cards not face up (card_is_face_up 0x1401184f0).
- `GetSelectMainPhase`: fighter +0x14, as set by SelectMainPhaseType.
- Still guessed:
  - The ability weight's start value. The AUTO list builder 0x14013e910 zeroes entries, so the game starts at 0 where vgsim uses 1; that change waits until the game's AUTO pick is traced.
  - The multi-guard order, the AUTO order, and the reload model.
- **Open RE job (the AUTO question):**
  - LUA_API.md says `FightLuaUpdate_AutoAbility` (hook 26, request 25) is called with the list of **waiting** AUTO abilities (prepare 0x14013e910). That makes it the AI's choice of which AUTO resolves next.
  - vgsim instead uses that hook for "pay this optional AUTO cost?" and assumes the game has no AI hook on AUTO order. Its weight starts at 1 where the exe starts it at 0.
  - Trail so far: request switch 0x1401483e0, jump table 0x1401493b0, case 25 at 0x1401491de (shared UI path: think vf +0x198 with 0x2c). The AI answer comes from FighterThinkAI's own virtual function, still to trace, plus how it reads the AbilityList weights (does 0 count?).
  - Settle that, then fix vgsim's hook use, its weight start, and the AUTO order together.

## Result: FAN brain vs its base AI (seed 32, clean bridge, `runs/train/super_compare_32`)
Each FAN deck plays as P1 with its brain (`lua` = AI 97NN) and with the base AI it wraps (`lua:6NNN`), on the same seeds. 80 fights vs greedy and 80 vs CPU decks per deck:

| FAN | base | vs greedy (base → brain) | z | vs CPU decks | z |
|---|---|---|---|---|---|
| 701 Ren | 6170 | 58 → 39 | −3.53 | 59 → 39 | −3.43 |
| 702 | 6296 | 65 → 36 | −4.77 | 48 → 26 | −4.02 |
| 704 | 6292 | 63 → 42 | −4.04 | 52 → 33 | −3.21 |
| 705 | 6173 | 62 → 36 | −4.60 | 38 → 20 | −3.29 |
| 710 | 6293 | 57 → 47 | −1.89 | 48 → 39 | −1.62 |

- FAN side health in those 800 fights: 0 errors, 0 fallbacks, 0 host gaps.
- `Fan.CanUse` audit (12 FAN games): its answers match vgsim's legal ACT moves every time.
- So in vgsim the FAN versions play clearly weaker than our trained own AIs they replace. Not ruled out: brain logic that leans on game behaviour vgsim models differently; the notebook has no effect reveals.
- The brains are the author's work. Report the result; do not change them.

## Next
- Paired runs: FAN brain vs its base AI (6170 etc.) and vs the CPU decks.
- Then re-check our kept learn rules under the corrected host answers.
