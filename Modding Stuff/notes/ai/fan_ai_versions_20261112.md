# FAN AI versions of our fan fighters (2026-11-12) - INSTALLED on I:, not seen in game
User: "merge there ai in to our fan fighters mod" -> chose "Extra version": the author's fan CPU AI (DZ-LBT02.2.1
`data/packs/cpus/ai/brain.lua`, their AI 9100 for the Fenelle test CPU) as a second VERSION of each fan fighter; our trained
AI stays the first version.

## What it is
- `mods/updated_fighters/data/versions.json` `fan_ai`: per fighter + regulation, `recipes` = original -> copy id. Built by
  `tools/mod_pipeline/make_updated_fighters.py` (`fan_ai_versions`, `fan_brain`, `same_character`).
- Copy recipe = the original's header with field 0 = copy id, field 14 = AI 9000 + copy id; the fighter's live CPU-list row
  (modloader/cache/overrides achievement.tbb) is copied with the copies in its deck columns and APPENDED; cpu_versions.tsv
  gets `v group reg chara @ ORIGINAL`, `v ... <copy> FAN AI` and an `ai N` line per script (else cpuversion.c says the file
  is missing and the deck plays AI 0099).
- AI files: `fight_ai_9NNN.bla` = their brain.lua + {{INCLUDE}} modules as TEXT Lua (as their 9100), params as their Fenelle
  (LEVEL 4, balanced, HAND random, no learned table, empty plan), BASE = our own AI 6000 + original recipe embedded as
  bytecode; `fight_ai_var_9NNN.bla` = copy of our 6000 + recipe var file.
- One change to their code, in our build only: before the base runs, the fan AI's previous layer of FightLuaUpdate_* globals
  is hidden. Our ai_patches wrap the CURRENT globals, so on the game's rerun before every decision they wrapped the fan AI's
  last layer and layers piled up (their offline test: ride decision ran 7 times after 4 runs; with the fix 1).

| Fighter | reg | original -> copy (AI) |
|---|---|---|
| Chrono Shindou 47 | std | 247 -> 700 (9700) |
| Ren Suzugamori 50 | vin | 170 -> 701 (9701) |
| Misaki Tokura 57 | vin | 296 -> 702 (9702), 292 -> 704 (9704), 173 -> 705 (9705) |
| Matt 58 | std | 248 -> 706 (9706) |
| Tristen 59 | std | 294 -> 707 (9707) |
| Hao 60 | std | 295 -> 708 (9708) |
| Harvey 62 | std / vin | 249 -> 709 (9709), 293 -> 710 (9710) |
Kai 49 / Reverse Kai 61 left out: they are already one link group. 703 skipped (AI numbers ending in 3 = no triggers).

## Card knowledge: vgdd2_ai_cards.txt
Their brain reads every card through Fan.Card (aibridge.c, file next to VGDD2.exe). Their aicards.py reads only the archive,
which the ModLoader never changes, so `tools/mod_pipeline/make_ai_cards.py` builds it from the archive + the loader's
runtime rows with THEIR aicards / aitext / abilities / modtool (upstream clone first on sys.path; APP_DIR pinned to I:\app).
`--check`: retail lines equal their build_text except the 21 cards our loader overrides; 9849 cards (= vgsim), 16244
abilities. quick_install.py runs it after every install (never fatal). Testers: their installer writes it after installing
all cards (add-on cards included), so nothing extra.

## Checks (no game launch)
- Every script: no placeholder left, compiles as text in lupa Lua 5.3, embedded base loads as bytecode.
- Their offline tests (ai/tests/test_*.lua under lupa, each of our 10 scripts posing as 9001): abilities 19/19, battle
  planner 20/20, brain 135/136 (the miss: "no random number from the engine: the fixed hand" = HAND random by design).
- Live cache after quick_install: 10 recipes 700-710 with AI 9700-9710, 8 appended CPU-list rows, tsv lines, 20 AI files.
- vgsim: `fight standard 708 295 --p1 lua` runs, 0 errors, but vgsim has no Fan.* mirror, so the brain falls back to the
  base there: vgsim does NOT measure the FAN AI.

## Not done / not checked
- Never played in game. User check: F7 on each fighter shows FAN AI; `vgdd2_ai.log` next to the game has no "our code
  failed" / script errors.
- vgsim Fan.* mirror (hard rule 4 asks for it): not built; their brain needs Fan.Card / Get / Set / Notes / Random / Self.
- Their learned table and per-deck plans are off (as their Fenelle); LEVEL / PERSONALITY per fighter not tuned.

## The author's Fenelle test CPU on I: (2026-11-12, user: "Yes, add it") - INSTALLED, not seen in game
- versions.json `author_cpus`: [{"spec": "references/donor_dzlbt02_2_1/data/packs/cpus/fan_ai_test.json"}]; make_updated_fighters.py
  `author_cpus` builds it as their cpus.py does: recipe 280 header from Yuna's own CPU deck 126 (looks), their 50 cards + ride
  deck, AI 9100 = brain.lua over the game's AI 0099 with their params / plan (discard SR31, DZ-BT06/020, FR43), var = copy of
  0099; a NEW list row (40, standard, deck 280, unlock always) at the end, no version line. Needs dzlbt02 + pr.
- Offline tests on our 9100: same as the fan fighters (135/136, the random hand).
- Deck name: not set (their cpus.py also writes "Fan AI Test: Fenelle" into the deck-name table; ours shows the default).
- Add-on: addon_fighters.py skips author_cpus rows / recipes / AI files (testers have theirs from the author's package).
