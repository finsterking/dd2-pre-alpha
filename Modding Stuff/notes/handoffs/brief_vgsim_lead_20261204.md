# Brief: vgsim lead — make vgsim one-to-one with the exe (2026-12-04, from the commander)

Paste this into a new session started in `I:\Dear Days 2 Modded` (the Remote Control turn could not start it).

You are the vgsim lead of the VGDD2 fan-mod workbench (`I:\Dear Days 2 Modded\Modding Stuff`). Report to the commander.

**The user's words:** "we need to fix vgsim, it is supposed to be one to one with our exe, that's why we emulated it, why we built vgsim".

Today the user found 1.8.43-T bugs in game that vgsim had passed:
- **CPU freeze:** vgsim only counted an AI Lua error; the game re-asks forever.
- **Chronojet Dragon Z:** its drop-bind Stride cost is never offered in game.
- **Luard:** Ritual X is dead in game.
- **Ideal Ego Messiah:** the cost is paid but the effect never happens.

**Your job:** make vgsim fail wherever the game fails, and offer exactly what the game offers. Not softer, not smarter.

## Work, in order

### 1. Softness audit (start here; fastest wins)
Find every place where vgsim forgives what the exe does not:
- try/except or pcall fallbacks that pick a default
- "never raises" paths
- gates that are open in vgsim but closed in the exe:
  - kw 22 Ritual X with an empty param (exe gate 0x140319200)
  - keyword gate > 34 (memory keyword-gate-above-34)
- options or costs vgsim offers that the exe never offers (for example, alternative Stride costs from a CONT row)
- costs paid where the effect is skipped silently

For each item:
1. Work out what the exe does. Use static RE with `modding/re/vgre.py`, plus `engine/src` and the I: dinput8.dll.
2. Make vgsim strict.
3. Add a test.

Keep the list with a status per item.

### 2. Replay oracle to the end
`tools/vgsim/oracle_replay.py` compares vgsim with the game's per-decision logs (.vgx) in `C:\Users\finst\Saved Games\VGDD2\Replays`.
- 13 of 29 recordings replay to the end today.
- Every stop is a vgsim gap: fix it from the exe and add a test.
- Do the newest recordings (20261204-*) first. 085333 is the crash fight; its .vgx is 0 bytes.

### 3. Later
- The exe's C++ cards: 224 of them, Blazing Warcry and Liael first.
- The hand-count stops.

## Scoreboard
After each work block, send the commander one line. Also keep the scoreboard in `notes/vgsim/vgsim_one_to_one_20261204.md`. It has three numbers:
- recordings replayed to the end: X/29
- softness items closed / open
- full suite: tests / failures

## Ownership
- **Yours:** `tools/vgsim` core (interp, engine, carddb, oracle, tests).
- **Not yours yet:** `tools/vgsim/ai_patches` (ai-lead) and `tools/vgsim/lua_ai.py`. ai-lead is changing `lua_ai.py` so an AI Lua error becomes a HANG; it passes to you when ai-lead is done.
- **card-fixer** (`local_bea0c283-d7fc-4f8e-bae5-0b518415130c`) writes red-first tests for its own user bugs in `tools/vgsim/tests`. It sends you every gap where vgsim is green but the game fails; you own the model fix. Message each other directly by id.
- **Never edit:** `sets/`, `source/mods`, `output/test_mods`, `engine/src`.

## Read first
- Shared notes folder `C:\Users\finst\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_41cee2f4-1f93-4e5a-a9e4-0d706f4ee32d`: `phase1_status.md`, `phase2_oracle_status.md`.
- `notes/vgsim/` (newest files).
- Memory: vgsim, vgsim-notes, vgdd2-re-tool, vgsim-must-fail-like-game, feedback-private-tests-model-the-game, feedback-keep-improving-vgsim, feedback-hunt-models-the-game, trigger-filters-anded.

## Rules
- Never launch the game, and never touch E:.
- Nothing outward without the user's yes. Commit nothing. Deletes go to the Recycle Bin only.
- Heavy jobs go through `tools/lane.py` in a visible Terminal tab. ai-lead and card-fixer hold the 2 heavy slots, so use the light slots.
- Keep RAM low. Use `C:\Python314\python.exe -E -X utf8`; no python3 in Bash.
- Don't put Japanese in PowerShell args.
- Never run vgsim during an I: install.
- Credit "Tristen". Keep the user's email private.
- Short, plain replies: the user follows over Remote Control.
