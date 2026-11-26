# active-memory handoff: VGDD2 CPU AI improvement + vgsim + Super mod AI

**Handoff #2** · 2026-11-15 · Lineage: #1 (2026-11-15): Ren Raging Form fix, learn rounds on all vintage CPU decks, vgsim fixes (multi-guard, learn test folders, verify), Super deck lists sorted, Super DLL tag table located; #2 (2026-11-15): Super static tags + Super AI emulated in vgsim, FAN AI brains running in vgsim (Fan bridge), ~15 vgsim host/recorder fixes, AI-file bug check, bug hunt over 3,761 Super lists, paired results (their AI, FAN brains, Gunsrod, srows), learn CPU gate; AUTO-ability RE trace started

## 0. Instructions for Claude (read first)

You are continuing work from a previous chat. That chat is gone; this file is the complete context and the source of truth.

1. Read this whole file before replying.
2. Follow sections 3 (Style), 4 (Hard rules) and 5 (Corrections) in every reply, for the rest of this chat. They override your defaults.
3. Use the values in section 8 exactly. Never round, re-estimate, or "correct" them.
4. Do not suggest anything listed in section 7 (Changed / rejected) again unless the user brings it up.
5. Code word: None active. If the user types /amcodeword, start every reply with the phrase they choose (default "Yes Boss!").
6. Your first reply: at most 5 lines covering the goal, the current state, and the next step (section 11). Mention any files from section 13 that were not attached. Ask the questions in section 12 if there are any. End with "Ready to continue with <next step>?" Then wait for the user's go.

## 1. Mission
- **Goal:** Make the Vanguard Dear Days 2 (VGDD2) CPU AIs play smarter (testers mocked them: "our ais are makeing bad moves and are playing dum", "people are makeing fun of our ai's and how there not smart"), and improve vgsim (our own Vanguard simulator) on both sides: making it match the real game (bug finding) and training better AIs. Use the "Super" mod's AI where it helps.
- **Done looks like:** measurable vgsim win gains (paired tests vs greedy AND vs the CPU decks), vgsim answering like the real exe, no hidden fallbacks or errors in AI runs.
- **Context:** Project root `I:\Dear Days 2 Modded`; work folder `I:\Dear Days 2 Modded\Modding Stuff` (tools in `Modding Stuff/tools`, vgsim in `tools/vgsim`). Persistent memory in `C:\Users\finst\.claude\projects\I--Dear-Days-2-Modded\memory\` (MEMORY.md index; `super-dll-tags.md`, `fan-ai-in-vgsim.md`, `ren-raging-order.md`). Notes index `Modding Stuff/notes/INDEX.md`.

## 2. About the user (as relevant to this work)
- Modder of VGDD2 (fan mod, vintage sets); credits as Tristen in shared packages. Has testers playing the tester add-on. Writes informally, many typos; gives short directives ("keep going", "next part").
- Has RE tools in `E:\ReverseEngineering` (Ghidra 12.1.3 at `E:\ReverseEngineering\ghidra_12.1.3_PUBLIC`, IDA Pro 9.1, x64dbg, Cutter, ProcessMonitor, devkitPro).
- Plays a separate Super mod install at `F:\DD2 Super mod`; has OK to use everything from it (cards, decks, AI, art). Standard-format AIs are the original author's work ("they do standard"); we do vintage.
- May work over Remote Control (may not see the next-step box): closing messages must stand alone.

## 3. Style & communication
- **Language:** English.
- **Tone:** direct, plain; results as numbers (wins base → new, lost→won / won→lost, z).
- **Reply length:** short status lines while working; at the end: what changed, what failed, what is not done or not verified.
- **Formatting:** markdown, tables for results; file paths as links.
- **Working style:** do the work, test in vgsim, report. Run the cheapest test that answers the question first; big sweeps only when a cheap one says they are worth it. One heavy job at a time, in the background.
- **Avoid:** installing or launching anything without the user's OK; claiming untested things work; claiming a list is "finished" when items are only started.

## 4. Hard rules (word for word)
1. "do more ai work wity out installing anything ro the game till i give an ok" + "do not install anything unless i tell u too this should be all offline work" (NO installs, NO quick_install, NO install_engines until the user says ok).
2. Memory rules: never launch the game for tests (vgsim only); Python via `python -E -X utf8` (no `python3`); RAM: `-j 6` max, one heavy job at a time; never two quick_installs at once; real Steam game at `E:\...\steamapps\common\VGDD2` is off limits.
3. User on Super mod: "if we need to we will decompile the super mod to get to there "ai"" and "then decomple and reverse engerare there dll".
4. Changes must be checked vs greedy AND vs the CPU decks (z rules: keep needs z ≥ 2, confirm z ≥ 1.5, and now CPU gate z > −1).

## 5. Corrections log
| # | Claude did | The user wanted |
|---|---|---|
| 1 | Planned to test only vs greedy | Check vs CPU decks too (guard_more won vs greedy, lost vs CPUs) |
| 2 | Labeled Super deck files by guessed nation names | Plain numbers / verified names only; sorted by clan/nation, tier-first |
| 3 | Ran quick_install while the Buddyfight session was rebuilding | Never race another session's builds; check processes first |
| 4 | Was about to keep working toward installs | "do not install anything unless i tell u too this should be all offline work" |
| 5 | Started a 44,000-fight / 75-min sweep | "why dose it take 75 mins we cant even use all the decks yet" → run the cheap deciding test first (the 7-min all-switches-off run answered it) |
| 6 | Status read like the whole improvement list was done | "so u finished all of this" → give an honest per-item status (done / running / not started) |

## 6. Decisions
| Decision | Why |
|---|---|
| Super AI in vgsim = emulate the DLL's own chunk writer (Unicorn), not a Python port | exact by construction; checked: 1,000/1,000 rows match super_tags |
| FAN AI brains get the engine's `Fan` table in vgsim (`fan_bridge.py`), in every AI state | mirrors upstream engine/aibridge.c; without it the brain plays its base AI |
| `learn` keeps a change only if it also does not lose to the CPU decks (z > −1) | correction #1; `--no-cpu-gate` to skip |
| Standard AI name bugs reported to the author, not fixed | standard is the author's domain |
| `gunsrod_fix.lua` is a candidate for AI 0110, not installed | correctness fix, 0 flips |
| Install order when the user OKs (from #1) | `install_engines` 10.6.178 FIRST, then `quick_install.py --changed shared dz_tb_buddyfight` |

## 7. Changed / rejected
- ❌ Porting their (Super) rule areas onto our trained CPU decks: leave-one-out of 12 areas = 0 flips in 24,000 fights
- ❌ Their raw DLL table numbers instead of our card_tags rows (`lua+srows`): z −7.91 / −6.17
- ❌ Per-area leave-one-out on unknown decks (44,000 fights): stopped; the all-switches-off run showed their switchable rules add nothing there
- "Attack below the target's power is the biggest shared weakness" → measurement artefact: real rear-guard cases 0.01/fight
- "Deck 130 errors come from their AF_DeckFix adding rows" → wrong (AF_Added nil); AI 0110's own Gunsrod bug
- "Every CPU deck card must have a row (deck 130 lacks some)" → no CPU deck lacks rows; the real bug was missing eCardName names
- vgsim `GetTriggerPowerupVal` 10000 outside a check → exe says 0 (fixed)
- First FAN results (seed 31) → invalid (two vgsim bugs); re-run seed 32 counts
- From #1: ❌ trigger_hit.lua, ❌ guard_at4.lua (candidate), ❌ guard_more.lua, ❌ call_front.lua, ❌ guard_lethal.lua, ❌ no_guard_budget, ❌ "battle ended with attackers left"

## 8. Data & facts (exact)
**Super AI (their layer) results, paired, same seeds:**
| Run | setting | base wins | variant wins | lost→won | won→lost | z |
|---|---|---|---|---|---|---|
| ours `lua` vs `lua+superall` (25 vintage CPU decks, seed 21) | greedy | 681 | 677 | 97 | 101 | −0.28 |
| same | cpu | 592 | 570 | 85 | 107 | −1.59 |
| `lua` vs `lua+srows` (100 vintage Super lists, seed 51) | greedy | 996 | 801 | 206 | 401 | −7.91 |
| same | cpu | 775 | 629 | 207 | 353 | −6.17 |
| `lua` vs `lua+super` (same 100 lists = unknown decks) | greedy | 996 | 1203 | 411 | 204 | +8.35 |
| same | cpu | 775 | 956 | 399 | 218 | +7.29 |
| `lua+super` vs all switches off | greedy | 1203 | 1201 | 93 | 95 | −0.15 |
| same | cpu | 956 | 975 | 110 | 91 | +1.34 |
- Their gain on unknown decks comes from always-on parts: `agRows` reworking ComPrioList during play on top of `AF_DeckFix`, shield wrapper (`shieldwrap`), `GetKillPrio` wrapper. Not traced which one.
- As shipped (`AiFixGate=1`) their main AI only runs when the deck holds a unit the AI file does not know.

**FAN brain vs its base AI (seed 32, 80 fights per setting):**
| FAN | base | vs greedy (base → brain) | z | vs CPU decks | z |
|---|---|---|---|---|---|
| 701 Ren | 6170 | 58 → 39 | −3.53 | 59 → 39 | −3.43 |
| 702 | 6296 | 65 → 36 | −4.77 | 48 → 26 | −4.02 |
| 704 | 6292 | 63 → 42 | −4.04 | 52 → 33 | −3.21 |
| 705 | 6173 | 62 → 36 | −4.60 | 38 → 20 | −3.29 |
| 710 | 6293 | 57 → 47 | −1.89 | 48 → 39 | −1.62 |
- FAN side health: 0 errors / fallbacks / gaps in 800 fights; `Fan.CanUse` matched vgsim legal ACTs 100%.

**Other:**
- Gunsrod fix (deck 130, seed 31): 57 → 57 vs greedy, 51 → 51 vs CPU (0 flips).
- Bug hunt (3,761 Super lists, seed 41): 0 crashes, 0 hook errors; 33 cost-pick fallbacks (fixed), 9 guard "done" not legal (left), 1 Move.
- Attack counters (48 mirror fights): old 0.77/player-fight → VC below 0.49 (normal) / RG below 0.01.
- Super DLL: `output/super_dll_re/super_dinput8.dll` (sha1 967706c4…, = F:\DD2 Super mod\dinput8.dll), base 0x2b5e90000, writer FUN_2b60c4210 (rva 0x234210), caller rva 0x237af0. Card table in exe: `g_card_data` 0x140bfd220, entry = +0x10 + id×0x128 (E+0x10 master row, E+0x40 name, E+0x60..0x98 text cols 4–11).
- Ini defaults (VGDD2Mod.ini sets no AiGood*/AiPm* key): all 1 except AiGoodTransplant 0, AiPmLbTake 0, AiGoodVarPct 100.
- Id map: 3 of 2,674 CPU-deck cards have no Super match.
- FAN brain → base AI: 701→6170, 702→6296, 704→6292, 705→6173, 710→6293.
- Exe-checked host answers: GetTriggerPowerupVal 0x140177e90 (0 outside check); GetRearguardCircleNum 5 (0x140084390), Position table 0x14074df9a = 2..6, i≥5 → 1; CanActDivineSkillAbility fighter+0x9a2c < 1; CheckName name test 0x1401257e0; GetCounterChargeNum = damage not face up (0x1401184f0); GetSelectMainPhase = fighter+0x14 (eMainPhaseSelect value).
- AUTO trail: AUTO list builder 0x14013e910 zeroes 0x28-byte entries (+0x10 weight) at 0x14013ebd7; request switch 0x1401483e0, jump table 0x1401493b0, case 25 at 0x1401491de (shared UI path: think vf +0x198 with 0x2c).

## 9. People, terms & names
- **People:** testers (play the tester add-on; fought the MAIN Ren, deck 170 / AI 6170; "they dont have the other eone" = no FAN AI 701); "the author" = original mod author (standard sets, FAN brains, upstream repo); Super mod author (their "aigood*" AI).
- **Terms:** greedy = vgsim's simple player; paired test = same seeds with/without, z = (up−down)/sqrt(up+down); unknown decks = Super-pool lists (`sd:<id>`) played by generic AI 0099; FAN brain = author's brain.lua AI 97NN; "gate" = their AF_DeckFix need() check.
- **Specs (train.make_player):** `lua`, `lua:NNNN`, `lua@patch+patch`, `lua+super` (shipped gate), `lua+superall` (gate open), `lua+superall~area~area` / `lua+super~area` (AG_Sw areas off), `lua+srows` (their row numbers in our deck fix).
- **Commands:** `python -E -X utf8 -m vgsim.super_compare [-n 40] [--per 4] [-j 6] [--seed S] [--decks a,b] [--base SPEC] [--new SPEC,SPEC]` (→ `vgsim/runs/train/super_compare_<seed>/`); `-m vgsim.ai_hunt [--reg vintage|standard|all] [--limit N] [-j 6] [--seed 41]`; `-m vgsim.ai_table_gaps`; `-m vgsim.super_tags`; `-m vgsim.super_ai ids 1,5`; `-m vgsim.learn --deck N [--no-cpu-gate]`; tests `-m unittest discover -s vgsim/tests -t .` (671 OK, 10 skipped).

## 10. Work state
| Item | Status | Location | Notes |
|---|---|---|---|
| Super static tags | done, verified vs emulated DLL | `tools/vgsim/super_tags.py`, `output/super_dll_re/super_tags.json/.lua` | 20,557 ids |
| Super AI in vgsim | done | `tools/vgsim/super_ai.py` (DllEmu, deck_chunk, table_rows) | printing-class hooks e7c0/b8 not emulated |
| Paired driver | done | `tools/vgsim/super_compare.py` | |
| FAN brains in vgsim | done | `tools/vgsim/fan_bridge.py`; `lua_ai.py` loads `"bt"` | notebook lacks effect reveals |
| Host API fixes | done | `tools/vgsim/lua_ai.py` | GetAccessIndex=uid, main-phase lists, IsUpTo, ReturnPosList, GetSelectMainPhase, GetPhaseCnt, HasPersonaIcon, CheckName, … |
| Recorder fixes | done | `tools/vgsim/train.py` | VC/RG attack split, guard battles, samples in res["lua"] |
| AI-file bug check | done | `tools/vgsim/ai_table_gaps.py` → `vgsim/runs/ai_table_gaps/report.md` | 0110 Gunsrod + 9 standard AIs |
| Gunsrod fix | candidate, not in plan.json, not installed | `tools/vgsim/ai_patches/gunsrod_fix.lua` | |
| Bug hunt | done | `tools/vgsim/ai_hunt.py` → `runs/train/ai_hunt_41/report.md` | cost-pick fix applied |
| learn CPU gate | done | `tools/vgsim/learn.py` | |
| Tests | pass | `tests/test_super_tags.py`, `test_super_ai.py`, `test_fan_bridge.py` | 671 OK |
| AUTO-ability RE | started | trail in `notes/ai/fan_ai_in_vgsim_20261115.md` | next action |
| Exe oracle upgrade (follow calls) | not started | `tools/vgsim/oracle.py` | big |
| From #1: 8 shared AI changes + engine 10.6.178 | built, NOT installed | `mods/shared`, `output/engines/engine_10_6_178` | live card_registry.bin not pinned since 14:20 → don't launch until full install |
| Notes | current | `notes/ai/super_dll_tags_20261115.md`, `super_ai_in_vgsim_20261115.md`, `fan_ai_in_vgsim_20261115.md`, `ai_file_bugs_20261115.md` | INDEX.md updated |

## 11. Next steps
1. **Next action:** settle the AUTO-ability question in VGDD2.exe: find FighterThinkAI's vtable function that answers request 25 / hook `FightLuaUpdate_AutoAbility`, and how it reads the AbilityList weights (does weight 0 count; is it the choice of which waiting AUTO resolves next?). Then align vgsim together: `lua_ai._ab_use` hook use, `Ctx.abil_wa` start value (1 now, exe builder zeroes it), AUTO order. Paired-test the change vs greedy AND CPU decks.
2. Then the other guessed answers: multi-guard order, reload model.
3. Exe oracle upgrade (`oracle.py`: follow calls with stubbed imports, like `super_ai.DllEmu`).
4. Optional (user's call): find which always-on part of their AI carries the +8.35 / +7.29 on unknown decks (cheap ~7-min runs), for our AI 0099.
5. When the user OKs installs: engine 10.6.178, then quick_install --changed shared dz_tb_buddyfight; Gunsrod fix into AI 0110 via plan/build.

## 12. Open questions ⚠️
- Install OK? Still pending (engine 10.6.178 + quick_install + Gunsrod candidate).
- Bring their always-on AI parts to our AI 0099 in game? Needs engine work (prelude generation); user's call, not asked yet.

## 13. Re-attach checklist
- Nothing to attach. Everything is on disk (paths above). Super AI Lua dump also at `F:\DD2 Super Mod Data\features\cpu_ai_lua\dll_0031df80.lua` + `dll_0038fbc0.lua`. Handoff #1 archived at `Modding Stuff/notes/handoffs/handoff-vgdd2-ai_1.md`.

---
<sub>Audit: 13/13 sections · 4 rules · 6 corrections · 60 data points · secrets removed: none found · generated by active-memory</sub>
